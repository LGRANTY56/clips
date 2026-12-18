"""Food Facts Daily reel maker v3: real stock footage + AI voiceover + bold word-by-word captions + music.

usage: python3 make_reel.py spec.json out.mp4

spec = {
  "name": "bolognese-myth",
  "voice": "en_US-joe-medium",            # piper voice in VOICE_DIR (commercial-safe: joe CC0, cori public domain)
  "segments": [
     {"text": "What the voiceover says.", "clip": "path/or/pexels-id", "start": 1.0},
     ...
  ],
  "hook_text": "optional big title shown for the first ~1.8s",
  "hook_y": 300, "end_text": "optional question held for the last 2.5s", "end_y": 200
}
Clips: a local .mp4 path, or a Pexels video id (downloaded from videos.pexels.com).
"""
import json, os, re, subprocess, sys, wave, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.environ.get("VOICE_DIR", "/home/claude/voices")
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
CLIP_DIR = os.environ.get("CLIP_DIR", "/home/claude/reel/clips")

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("command failed: " + " ".join(cmd[:6]) + "\n" + r.stderr[-1500:])
    return r.stdout

def pexels(id_):
    os.makedirs(CLIP_DIR, exist_ok=True)
    out = os.path.join(CLIP_DIR, f"{id_}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        return out
    for q in ["hd_1080_1920", "uhd_2160_3840", "hd_720_1280", "hd_1920_1080", "uhd_3840_2160", "uhd_4096_2160", "hd_2048_1080", "hd_1280_720", "uhd_1440_2560"]:
        for f in [25, 30, 24, 50, 60, 29]:
            u = f"https://videos.pexels.com/video-files/{id_}/{id_}-{q}_{f}fps.mp4"
            c = subprocess.run(["curl", "-s", "-o", "/dev/null", "-I", "-m", "8", "-w", "%{http_code}", u], capture_output=True, text=True).stdout
            if c == "200":
                run(["curl", "-s", "-m", "300", "-o", out, u])
                return out
    sys.exit(f"could not find a downloadable file for Pexels video {id_}")

_KOKORO = None
KOKORO_DIR = os.environ.get("KOKORO_DIR", "/home/claude/kokoro")

def tts(text, voice, out):
    """voice 'kokoro:<name>' uses Kokoro-82M (Apache-2.0, natural-sounding); otherwise a piper voice name."""
    global _KOKORO
    if voice.startswith("kokoro:"):
        import soundfile as sf
        from kokoro_onnx import Kokoro
        if _KOKORO is None:
            _KOKORO = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
        name = voice.split(":", 1)[1]
        lang = "en-gb" if name.startswith("b") else "en-us"
        a, sr = _KOKORO.create(text, voice=name, speed=1.08, lang=lang)
        a = (np.clip(a, -1, 1) * 32767).astype(np.int16)
        sf.write(out, a, sr, subtype="PCM_16")
        return len(a) / sr
    model = os.path.join(VOICE_DIR, voice + ".onnx")
    p = subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", out, "--length-scale", "0.92", "--sentence-silence", "0.05"],
                       input=text, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("piper failed: " + p.stderr[-800:])
    with wave.open(out) as w:
        return w.getnframes() / w.getframerate()

def probe_dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())

def caption_chunks(text, dur, max_words=3):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[.,!?;:]$", w):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    weights = [sum(len(x) + 2 for x in c) for c in chunks]
    tot = sum(weights)
    t, out = 0.0, []
    for c, wgt in zip(chunks, weights):
        d = dur * wgt / tot
        out.append((t, t + d, " ".join(c)))
        t += d
    return out

def draw_caption(text, path, size=92, highlight=False):
    f = ImageFont.truetype(BOLD, size)
    img = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    text = text.upper()
    # wrap to width
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 200 and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    y = (520 - len(lines) * int(size * 1.15)) // 2
    fill = (255, 214, 64) if highlight else (255, 255, 255)
    for ln in lines:
        tw = d.textlength(ln, font=f)
        x = (W - tw) / 2
        d.text((x, y), ln, font=f, fill=fill, stroke_width=10, stroke_fill=(0, 0, 0))
        y += int(size * 1.15)
    img.save(path)

def main(spec_path, out):
    spec = json.load(open(spec_path))
    name = spec.get("name", "reel")
    voice = spec.get("voice", "en_US-joe-medium")
    work = os.path.join("/tmp", "reel_" + name)
    os.makedirs(work, exist_ok=True)
    seg_files, caps, t0 = [], [], 0.0
    for i, s in enumerate(spec["segments"]):
        wav = os.path.join(work, f"vo{i}.wav")
        d = tts(s["text"], voice, wav) + 0.12
        clip = s["clip"]
        src = clip if os.path.exists(str(clip)) else pexels(str(clip))
        cd = probe_dur(src)
        st = min(float(s.get("start", 0.5)), max(0.0, cd - d - 0.1))
        seg = os.path.join(work, f"seg{i}.mp4")
        # crop to 9:16, slow push-in, normalise fps
        vf = (f"fps={FPS},scale={W*1.12:.0f}:{H*1.12:.0f}:force_original_aspect_ratio=increase,crop={W*1.12:.0f}:{H*1.12:.0f},"
              f"zoompan=z='min(1+0.0025*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
              f"eq=saturation=1.15:contrast=1.05,format=yuv420p")
        run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{st:.2f}", "-t", f"{d:.3f}", "-i", src, "-an", "-vf", vf,
             "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", seg])
        seg_files.append((seg, wav, d))
        for a, b, txt in caption_chunks(s["text"], d - 0.12):
            caps.append((t0 + a, t0 + b, txt))
        t0 += d
    total = t0
    # join video
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{v}'\n" for v, _, _ in seg_files))
    vid = os.path.join(work, "video.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    # join voice
    vo = os.path.join(work, "vo.wav")
    pcs = []
    sr = None
    for _, w_, d in seg_files:
        with wave.open(w_) as w:
            sr = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        pad = int(d * sr) - len(a)
        pcs.append(np.concatenate([a, np.zeros(max(0, pad), dtype=np.int16)]))
    with wave.open(vo, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(pcs).tobytes())
    # music
    sys.path.insert(0, HERE)
    from audio import make_soundtrack
    mus = os.path.join(work, "music.wav")
    starts = np.cumsum([0] + [d for _, _, d in seg_files])[1:-1]
    make_soundtrack(mus, total + 0.2, list(starts), seed=name)
    # captions as overlays
    inputs, filters, last = [], [], "[0:v]"
    hook = spec.get("hook_text")
    k = 1
    if hook:
        hp = os.path.join(work, "hook.png"); draw_caption(hook, hp, size=110, highlight=True)
        inputs += ["-i", hp]
        filters.append(f"{last}[{k}:v]overlay=0:{int(spec.get('hook_y', 300))}:enable='between(t,0,{min(1.8, total):.2f})'[v{k}]"); last = f"[v{k}]"; k += 1
    end = spec.get("end_text")  # optional question held on screen for the last 2.5s
    if end:
        ep = os.path.join(work, "end.png"); draw_caption(end, ep, size=110, highlight=True)
        inputs += ["-i", ep]
        filters.append(f"{last}[{k}:v]overlay=0:{int(spec.get('end_y', 200))}:enable='gte(t,{max(0, total - 2.5):.2f})'[v{k}]"); last = f"[v{k}]"; k += 1
    for j, (a, b, txt) in enumerate(caps):
        cp = os.path.join(work, f"cap{j}.png")
        draw_caption(txt, cp, highlight=(j % 3 == 0))
        inputs += ["-i", cp]
        filters.append(f"{last}[{k}:v]overlay=0:1050:enable='between(t,{a:.3f},{b:.3f})'[v{k}]"); last = f"[v{k}]"; k += 1
    na = k
    filters.append(f"[{na}:a]volume=1.6[voa];[{na+1}:a]volume=0.22[mua];[voa][mua]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    tmp = out[:-4] + ".tmp.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid] + inputs + ["-i", vo, "-i", mus,
         "-filter_complex", ";".join(filters), "-map", last, "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", "-t", f"{total:.3f}", tmp])
    os.replace(tmp, out)
    print(f"done {out} ({total:.1f}s)")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
