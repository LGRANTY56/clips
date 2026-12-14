"""'Pause when they all match' puzzle (top/bottom halves swapping between 4 outlines).

Four outlines in a diamond. Each food is cut into a top and bottom half. Every STEP seconds the
halves fly (spinning) to new outlines. Pieces sit exactly in outlines only on the boundary frame,
and every piece is in its own outline on exactly ONE boundary frame.

usage: python3 make_pause_match.py spec.json out.mp4
spec = {"name": "...", "emojis": ["🧁","🍦","🍔","🍓"], "handle": "@thefoodfactsdaily",
        "duration": 15, "step": 0.5, "win_step": 17, "header": "PAUSE WHEN THEY ALL MATCH"}
"""
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_reel import W, H, FPS, BOLD
from make_pause_outline import emoji, outline_of
from audio import make_soundtrack

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def main(spec_path, out):
    s = json.load(open(spec_path))
    ems = s.get("emojis", ["🧁", "🍦", "🍔", "🍓"])
    dur = float(s.get("duration", 15)); step = float(s.get("step", 0.5))
    end_at = float(s.get("end_card_at", dur - 2.5))
    rng = random.Random(s.get("name", "x"))
    size = int(s.get("size", 330))
    slots = [(W // 2, 700), (W // 2 - 280, 1010), (W // 2 + 280, 1010), (W // 2, 1320)]
    sprites = [emoji(e, size) for e in ems]
    rings = [outline_of(sp, width=6, color=(220, 30, 30)) for sp in sprites]
    tops, bots = [], []
    for sp in sprites:
        h2 = sp.size[1] // 2
        tops.append((sp.crop((0, 0, sp.size[0], h2)), sp.size))
        bots.append((sp.crop((0, h2, sp.size[0], sp.size[1])), sp.size))
    n_steps = int(end_at / step) + 1
    win = int(s.get("win_step", int(n_steps * 0.6)))
    ident = list(range(4))
    def derange_partial():
        # random arrangement that is never fully correct (top and bottom both identity)
        return rng.sample(ident, 4)
    tops_at, bots_at = [], []
    for k in range(n_steps + 1):
        if k == win:
            tops_at.append(ident[:]); bots_at.append(ident[:]); continue
        while True:
            a, b = derange_partial(), derange_partial()
            ok = not (a == ident and b == ident)
            # avoid near-misses right next to the win so it stays hard but fair
            if ok and (a != (tops_at[-1] if tops_at else None)):
                break
        tops_at.append(a); bots_at.append(b)
    # tops_at[k][slot] = which food's top half sits in `slot` at boundary k
    fh = ImageFont.truetype(BOLD, 66)
    header = s.get("header", "PAUSE WHEN THEY ALL MATCH")
    handle = s.get("handle", "@thefoodfactsdaily")
    wav = f"/tmp/pm_{s.get('name','x')}.wav"
    make_soundtrack(wav, dur + 0.1, [win * step], seed=s.get("name", "x"))
    tmp = out[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    base = Image.new("RGBA", (W, H), (236, 245, 251, 255))
    d0 = ImageDraw.Draw(base)
    lines = header.split("|") if "|" in header else [header]
    y = 260
    for ln in lines:
        d0.text(((W - d0.textlength(ln, font=fh)) / 2, y), ln, font=fh, fill=(30, 30, 40)); y += 80
    for i, (ring, pad) in enumerate(rings):
        cx, cy = slots[i]
        base.alpha_composite(ring, (cx - sprites[i].size[0] // 2 - pad, cy - sprites[i].size[1] // 2 - pad))
    def piece_pos(kind, food, t):
        table = tops_at if kind == "top" else bots_at
        k = int(t // step); u = (t - k * step) / step
        k = min(k, n_steps - 1)
        a = table[k].index(food); b = table[k + 1].index(food)
        (ax, ay), (bx, by) = slots[a], slots[b]
        e = ease(u)
        x = ax + (bx - ax) * e; y = ay + (by - ay) * e - 120 * math.sin(math.pi * e) * (1 if kind == "top" else -0.6)
        ang = (360 if (food + (kind == "top")) % 2 else -360) * e if a != b else 0
        return x, y, ang
    n = int(dur * FPS)
    for fi in range(n):
        t = fi / FPS
        # snap exactly onto a boundary when this frame is the closest one to it
        kb = round(t / step)
        if abs(t - kb * step) < 0.5 / FPS:
            t = kb * step
        img = base.copy()
        tt = min(t, end_at)
        for food in range(4):
            for kind, pieces in (("bot", bots), ("top", tops)):
                piece, full = pieces[food]
                x, y, ang = piece_pos(kind, food, tt)
                # the piece's offset from the sprite centre
                oy = -full[1] / 4 if kind == "top" else full[1] / 4
                pc = piece
                if abs(ang) % 360 > 0.5:
                    pc = piece.rotate(ang, resample=Image.BILINEAR, expand=True)
                    r = math.radians(ang); ox, oy2 = oy * math.sin(r), oy * math.cos(r)
                else:
                    ox, oy2 = 0, oy
                img.alpha_composite(pc, (int(x + ox - pc.size[0] / 2), int(y + oy2 - pc.size[1] / 2)))
        if t >= end_at:
            k = min(1.0, (t - end_at) / 0.3)
            img.alpha_composite(Image.new("RGBA", (W, H), (40, 40, 44, int(215 * k))))
            d = ImageDraw.Draw(img)
            q = "Did you get it?"
            d.text(((W - d.textlength(q, font=fh)) / 2, 900), q, font=fh, fill=(255, 255, 255, int(255 * k)))
            d.text(((W - d.textlength(handle, font=fh)) / 2, 1010), handle, font=fh, fill=(255, 200, 40, int(255 * k)))
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("encode failed")
    os.replace(tmp, out)
    print("done", out, "win at", round(win * step, 2), "s = frame", round(win * step * FPS))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
