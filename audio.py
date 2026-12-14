"""Original, copyright-free background music for Food Facts Daily videos.

make_soundtrack(path, duration, transitions, seed) writes a 44.1 kHz stereo WAV:
an upbeat plucked (mandolin-like) chord pattern, bass, light kick and hats,
a soft 'whoosh' at each text change, and a fade-out at the end.
The seed picks the key, tempo and chord progression so every video sounds different.
"""
import hashlib
import wave
import numpy as np

SR = 44100

PROGRESSIONS = [
    [0, 9, 5, 7],   # I  vi IV V
    [0, 5, 7, 5],   # I  IV V  IV
    [9, 5, 0, 7],   # vi IV I  V
    [0, 7, 9, 5],   # I  V  vi IV
]
MAJOR = {0, 5, 7}


def _chord(root, minor):
    third = 3 if minor else 4
    return [root, root + third, root + 7, root + 12]


def _pluck(freq, dur, rng, bright=0.5):
    """Karplus-Strong plucked string, computed a period at a time."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    out = np.zeros(n + p + 1)
    out[:p] = rng.uniform(-1, 1, p) * 0.9
    decay = 0.996
    i = p
    while i < n + p:
        j = min(i + p, n + p)
        prev = out[i - p:j - p]
        prev2 = out[i - p - 1:j - p - 1] if i - p - 1 >= 0 else np.concatenate(([0.0], out[i - p:j - p - 1]))
        out[i:j] = decay * (bright * prev + (1 - bright) * 0.5 * (prev + prev2))
        i = j
    sig = out[p:p + n]
    env = np.ones(n)
    a = min(n, int(0.003 * SR))
    env[:a] = np.linspace(0, 1, a)
    return sig * env


def _sine(freq, dur, attack=0.01, release=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / attack) * np.exp(-t / max(release, 1e-3))
    return np.sin(2 * np.pi * freq * t) * env


def _kick(dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 22) + 45
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 14)


def _hat(rng, dur=0.05):
    n = int(dur * SR)
    noise = rng.uniform(-1, 1, n)
    noise = np.diff(np.concatenate(([0], noise)))  # crude high-pass
    return noise * np.exp(-np.arange(n) / SR * 90)


def _whoosh(rng, dur=0.45):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    noise = rng.uniform(-1, 1, n)
    # moving-average low-pass whose width shrinks, so it sweeps upward
    out = np.zeros(n)
    k = 40
    cs = np.cumsum(np.concatenate(([0], noise)))
    for w, a, b in [(k, 0, n // 3), (k // 2, n // 3, 2 * n // 3), (k // 4, 2 * n // 3, n)]:
        idx = np.arange(a, b)
        lo = np.maximum(0, idx - w)
        out[a:b] = (cs[idx + 1] - cs[lo]) / (idx + 1 - lo)
    env = np.sin(np.pi * t) ** 2
    return out * env * 3.0


def _add(buf, sig, start, gain=1.0):
    s = int(start * SR)
    if s >= len(buf):
        return
    e = min(len(buf), s + len(sig))
    buf[s:e] += sig[:e - s] * gain


def make_soundtrack(path, duration, transitions=(), seed="food-facts"):
    h = int(hashlib.md5(str(seed).encode()).hexdigest(), 16)
    rng = np.random.default_rng(h % (2 ** 32))
    key = 55.0 * 2 ** ((h % 7 + 3) / 12)          # A-based key, varies per video
    bpm = 96 + (h // 7) % 22                       # 96-117 bpm
    prog = PROGRESSIONS[(h // 131) % len(PROGRESSIONS)]
    beat = 60.0 / bpm
    n = int(duration * SR)
    music = np.zeros(n)
    drums = np.zeros(n)
    fx = np.zeros(n)

    def hz(semi, octave=2):
        return key * (2 ** octave) * 2 ** (semi / 12)

    b = 0
    t = 0.0
    while t < duration:
        bar = int(b // 4)
        root = prog[bar % len(prog)]
        chord = _chord(root, root not in MAJOR)
        step = b % 4
        # plucked arpeggio in eighth notes
        for half in (0, 1):
            note = chord[(step * 2 + half) % len(chord)]
            _add(music, _pluck(hz(note, 2), beat * 1.5, rng, bright=0.55), t + half * beat / 2, 0.32)
        # strum the full chord at the top of each bar
        if step == 0:
            for k, note in enumerate(chord[:3]):
                _add(music, _pluck(hz(note, 1), beat * 3, rng, bright=0.4), t + k * 0.012, 0.18)
            _add(music, _sine(hz(root, 0), beat * 2, release=beat * 1.2), t, 0.55)
        if step == 2:
            _add(music, _sine(hz(root, 0), beat * 2, release=beat * 1.0), t, 0.45)
        # drums: kick on 1 and 3, hats on off-beats
        if step in (0, 2):
            _add(drums, _kick(), t, 0.5)
        _add(drums, _hat(rng), t + beat / 2, 0.12)
        b += 1
        t += beat

    for tt in transitions:
        if 0 < tt < duration:
            _add(fx, _whoosh(rng), max(0, tt - 0.3), 0.35)

    mix = music + drums + fx
    # gentle fade in/out
    fi = int(0.05 * SR)
    fo = int(1.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.2)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.75
    # light stereo width: delay one side by 8 ms
    d = int(0.008 * SR)
    left = mix
    right = np.concatenate((np.zeros(d), mix[:-d])) * 0.9 + mix * 0.1
    st = np.stack([left, right], axis=1)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


if __name__ == "__main__":
    import sys
    make_soundtrack(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 17.0, (3.6, 7.6, 11.6, 14.5), sys.argv[3] if len(sys.argv) > 3 else "test")


def _saw(freq, dur, harmonics=12):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, harmonics + 1):
        s += ((-1) ** (k + 1)) * np.sin(2 * np.pi * freq * k * t) / k
    return s * (2 / np.pi)


def make_tension(path, duration, seed="challenge"):
    """Tense, driving electronic track for challenge videos: minor key, pulsing bass, 4-on-the-floor."""
    h = int(hashlib.md5(str(seed).encode()).hexdigest(), 16)
    rng = np.random.default_rng(h % (2 ** 32))
    bpm = 124 + h % 8
    beat = 60.0 / bpm
    root = 55.0 * 2 ** ((h % 5) / 12)  # A1..C#2
    prog = [0, 8, 3, 10]  # i  VI  III  VII (minor)
    n = int(duration * SR)
    bass = np.zeros(n); pad = np.zeros(n); drums = np.zeros(n)
    t = 0.0; b = 0
    env8 = None
    while t < duration:
        bar = b // 4; r = prog[bar % 4]
        # pulsing 8th-note bass
        for half in (0, 1):
            f = root * 2 ** (r / 12) * (2 if half else 1)
            note = _saw(f, beat / 2 * 0.9, 8)
            e = np.exp(-np.arange(len(note)) / SR * 9)
            _add(bass, note * e, t + half * beat / 2, 0.32)
        # pad chord on each bar
        if b % 4 == 0:
            for semi in (0, 3, 7):
                f = root * 4 * 2 ** ((r + semi) / 12)
                d = beat * 4
                tt = np.arange(int(d * SR)) / SR
                env = np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.5)
                _add(pad, np.sin(2 * np.pi * f * tt) * env * 0.5 + 0.25 * np.sin(2 * np.pi * f * 1.005 * tt) * env, t, 0.09)
        # drums: kick every beat, clap on 2 & 4, 16th hats
        _add(drums, _kick(), t, 0.75)
        if b % 2 == 1:
            _add(drums, _hat(rng, 0.12) * 1.5, t, 0.22)
        for q in range(4):
            _add(drums, _hat(rng, 0.03), t + q * beat / 4, 0.07 if q % 2 else 0.04)
        b += 1; t += beat
    mix = bass + pad + drums
    # riser over the last 2 seconds
    rl = int(min(2.0, duration / 3) * SR)
    noise = rng.uniform(-1, 1, rl) * np.linspace(0, 1, rl) ** 2 * 0.08
    mix[-rl:] += noise
    fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.3); mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.75
    d = int(0.006 * SR)
    st = np.stack([mix, np.concatenate((np.zeros(d), mix[:-d]))], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    return path
