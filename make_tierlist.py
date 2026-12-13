"""Animated food tier list (S-F) with voiceover.

usage: python3 make_tierlist.py spec.json out.mp4
spec = {"name": "...", "title": "RATING FOODS", "voice": "kokoro:af_heart",
        "intro": "Rating foods. You won't agree with number two.",
        "outro": "Where would you put sushi? Comment below.",
        "items": [{"emoji": "🍕", "name": "Pizza", "tier": "S", "line": "Pizza. Obviously S tier."}, ...]}
"""
import json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_reel import tts, W, H, FPS, BOLD
from audio import make_soundtrack, SR

EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
TIERS = ["S", "A", "B", "C", "D", "E", "F"]
TCOL = {"S": (255, 90, 90), "A": (255, 160, 70), "B": (255, 214, 90), "C": (120, 210, 110),
        "D": (90, 170, 255), "E": (170, 120, 255), "F": (150, 150, 150)}
BOARD_Y, ROW_H, LABEL_W, SLOT = 770, 138, 150, 126

_em = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _em:
        f = ImageFont.truetype(EMOJI, 109)
        im = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        s = size / max(im.size)
        _em[k] = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    return _em[k]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def board_base(title):
    img = Image.new("RGBA", (W, H), (18, 18, 22, 255))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BOLD, 84)
    tw = d.textlength(title, font=f)
    d.text(((W - tw) / 2, 150), title, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    fl = ImageFont.truetype(BOLD, 88)
    for i, t in enumerate(TIERS):
        y = BOARD_Y + i * ROW_H
        d.rectangle((40, y, W - 40, y + ROW_H - 8), fill=(34, 34, 40))
        d.rectangle((40, y, 40 + LABEL_W, y + ROW_H - 8), fill=TCOL[t])
        lw = d.textlength(t, font=fl)
        d.text((40 + (LABEL_W - lw) / 2, y + 18), t, font=fl, fill=(20, 20, 20))
    return img

def main(spec_path, out):
    s = json.load(open(spec_path))
    voice = s.get("voice", "kokoro:af_heart")
    work = f"/tmp/tier_{s.get('name','x')}"; os.makedirs(work, exist_ok=True)
    # voice clips and timeline
    segs = []
    t = 0.2
    def add(text, kind, item=None):
        nonlocal t
        wav = os.path.join(work, f"v{len(segs)}.wav")
        d = tts(text, voice, wav)
        segs.append((t, d, wav, kind, item))
        t += d + (0.15 if kind == "item" else 0.3)
    add(s["intro"], "intro")
    for it in s["items"]:
        add(it["line"], "item", it)
    add(s["outro"], "outro")
    dur = t + 0.6
    # audio mix
    music = os.path.join(work, "m.wav")
    make_soundtrack(music, dur, [], seed=s.get("name", "x"))
    with wave.open(music) as w:
        mix = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32767 * 0.18
    drops = []
    for st, d, wav, kind, item in segs:
        with wave.open(wav) as w:
            sr = w.getframerate()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
        if sr != SR:
            v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v)
        i0 = int(st * SR); e = min(len(mix), i0 + len(v)); mix[i0:e] += (v[:e - i0] * 1.4)[:, None]
        if kind == "item":
            drops.append(st + d * 0.62)
    pt = np.arange(int(0.12 * SR)) / SR
    pop = (np.sin(2 * np.pi * (600 + 900 * pt / 0.12) * pt) * np.exp(-pt * 30) * 0.35).astype(np.float32)
    for dt in drops:
        i0 = int((dt + 0.3) * SR); e = min(len(mix), i0 + len(pop)); mix[i0:e] += pop[:e - i0, None]
    mix = np.clip(mix, -1, 1)
    wav_out = os.path.join(work, "mix.wav")
    with wave.open(wav_out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # slots
    counts = {k: 0 for k in TIERS}
    plan = []
    for (st, d, wav, kind, item), dt in zip([x for x in segs if x[3] == "item"], drops):
        tier = item["tier"]
        idx = counts[tier]; counts[tier] += 1
        x = 40 + LABEL_W + 20 + idx * SLOT
        y = BOARD_Y + TIERS.index(tier) * ROW_H + 10
        plan.append(dict(item=item, t_in=st, t_drop=dt, x=x, y=y))
    base = board_base(s.get("title", "RATING FOODS"))
    fname = ImageFont.truetype(BOLD, 70)
    fsmall = ImageFont.truetype(BOLD, 54)
    tmp = out[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav_out, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    big_y = 440
    for fi in range(n):
        ts = fi / FPS
        img = base.copy()
        d = ImageDraw.Draw(img)
        for k, pl in enumerate(plan):
            if ts < pl["t_in"]:
                continue
            small = emoji(pl["item"]["emoji"], 104)
            if ts >= pl["t_drop"] + 0.3:
                img.alpha_composite(small, (pl["x"], pl["y"] + (ROW_H - 8 - 104) // 2))
                continue
            if ts < pl["t_drop"]:
                # presenting: big, popping in, with name
                pop = 1 + 0.25 * max(0.0, 1 - (ts - pl["t_in"]) / 0.18)
                size = int(220 * pop)
                em = emoji(pl["item"]["emoji"], 190).resize((int(size*190/220), int(size*190/220)), Image.BILINEAR)
                img.alpha_composite(em, ((W - em.size[0]) // 2, big_y - em.size[1] // 2 + 20))
                nm = pl["item"]["name"].upper()
                tw = d.textlength(nm, font=fname)
                d.text(((W - tw) / 2, big_y + 115), nm, font=fname, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            else:
                # flying into its row
                a = ease((ts - pl["t_drop"]) / 0.3)
                sx, sy = W / 2, big_y + 20
                tx, ty = pl["x"] + 56, pl["y"] + (ROW_H - 8) / 2 - 10
                size = int(190 + (104 - 190) * a)
                em = emoji(pl["item"]["emoji"], size)
                cx, cy = sx + (tx - sx) * a, sy + (ty - sy) * a - 120 * np.sin(np.pi * a)
                img.alpha_composite(em, (int(cx - em.size[0] / 2), int(cy - em.size[1] / 2)))
        if ts >= segs[-1][0]:
            msg = "WHAT WOULD YOU CHANGE?"
            tw = d.textlength(msg, font=fsmall)
            d.text(((W - tw) / 2, 1770), msg, font=fsmall, fill=(255, 214, 64), stroke_width=5, stroke_fill=(0, 0, 0))
        elif ts < segs[1][0]:
            msg = "YOU WON'T AGREE WITH #2"
            tw = d.textlength(msg, font=fsmall)
            d.text(((W - tw) / 2, 330), msg, font=fsmall, fill=(255, 214, 64), stroke_width=5, stroke_fill=(0, 0, 0))
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("encode failed")
    os.replace(tmp, out)
    print("done", out, round(dur, 1), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
