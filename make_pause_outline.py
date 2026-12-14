"""'Only 1% can pause at the right time' outline challenge.

A red outline sits on screen. A food (emoji sprite) flies through the scene and matches the
outline exactly on one frame (at T). Then an end card with the handle.

usage: python3 make_pause_outline.py spec.json out.mp4
spec = {"name": "...", "clip": "<pexels id or path>", "start": 1, "emoji": "🍕",
        "handle": "@thefoodfactsdaily", "T": 4.2, "duration": 10}
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_reel import pexels, run, W, H, FPS, BOLD
from audio import make_soundtrack, SR

EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)

def outline_of(sprite, width=9, color=(230, 20, 20)):
    a = sprite.split()[3].point(lambda v: 255 if v > 40 else 0)
    pad = width * 3
    big = Image.new("L", (a.size[0] + 2 * pad, a.size[1] + 2 * pad), 0)
    big.paste(a, (pad, pad))
    grown = big.filter(ImageFilter.MaxFilter(width * 2 + 1))
    shrunk = big.filter(ImageFilter.MaxFilter(3))
    ring = ImageChops.subtract(grown, shrunk)
    out = Image.new("RGBA", big.size, color + (0,))
    out.putalpha(ring)
    return out, pad

def title(handle_text=None):
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BOLD, 74)
    parts = [("Only ", (255, 255, 255)), ("1%", (255, 200, 40)), (" can pause", (255, 255, 255))]
    tw = sum(d.textlength(p, font=f) for p, _ in parts)
    x = (W - tw) / 2
    for p, c in parts:
        d.text((x, 40), p, font=f, fill=c, stroke_width=7, stroke_fill=(0, 0, 0))
        x += d.textlength(p, font=f)
    l2 = "at the right time!"
    d.text(((W - d.textlength(l2, font=f)) / 2, 130), l2, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
    return img

def ease_in(x): return x ** 3
def ease_out(x): return 1 - (1 - x) ** 3

def main(spec_path, out):
    s = json.load(open(spec_path))
    dur = float(s.get("duration", 10))
    T = float(s.get("T", 4.2))
    t0, t1, tend = 0.6, T + 1.1, float(s.get("end_card_at", dur - 2.2))
    src = s["clip"] if os.path.exists(str(s["clip"])) else pexels(str(s["clip"]))
    work = f"/tmp/po_{s.get('name','x')}"; os.makedirs(work, exist_ok=True)
    bg = os.path.join(work, "bg.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(s.get("start", 1)), "-t", f"{dur:.2f}", "-i", src, "-an",
         "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=saturation=1.1",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", bg])
    base_size = int(s.get("size", 620))
    sprite = emoji(s.get("emoji", "🍕"), base_size)
    ring, pad = outline_of(sprite)
    target = (int(s.get("tx", W * 0.40)), int(s.get("ty", H * 0.56)))     # centre at T
    start = (int(W * 0.95), int(H * 0.30)); end = (int(-W * 0.35), int(H * 1.05))
    def state(t):
        if t <= T:
            u = ease_in(max(0.0, (t - t0) / (T - t0)))
            x = start[0] + (target[0] - start[0]) * u; y = start[1] + (target[1] - start[1]) * u
            sc = 0.18 + 0.82 * u; ang = 35 * (1 - u)
        else:
            u = ease_out(min(1.0, (t - T) / (t1 - T)))
            x = target[0] + (end[0] - target[0]) * u; y = target[1] + (end[1] - target[1]) * u
            sc = 1.0 + 0.5 * u; ang = -40 * u
        return x, y, sc, ang
    head = title()
    handle = s.get("handle", "@thefoodfactsdaily")
    fh = ImageFont.truetype(BOLD, 58)
    fq = ImageFont.truetype(BOLD, 64)
    # audio: music + whoosh at T + soft ding at end card
    wav = os.path.join(work, "a.wav")
    make_soundtrack(wav, dur + 0.1, [T + 0.25], seed=s.get("name", "x"))
    p_in = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", bg, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = out[:-4] + ".tmp.mp4"
    p_out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    hit_frame = round(T * FPS)
    for fi in range(n):
        raw = p_in.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        t = fi / FPS
        if fi == hit_frame:
            t = T  # land exactly on the outline on this frame
        img = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
        img.alpha_composite(ring, (target[0] - sprite.size[0] // 2 - pad, target[1] - sprite.size[1] // 2 - pad))
        if t0 <= t <= t1:
            x, y, sc, ang = state(t)
            sp = sprite.resize((max(1, int(sprite.size[0] * sc)), max(1, int(sprite.size[1] * sc))), Image.BILINEAR)
            if abs(ang) > 0.5:
                sp = sp.rotate(ang, resample=Image.BILINEAR, expand=True)
            img.alpha_composite(sp, (int(x - sp.size[0] / 2), int(y - sp.size[1] / 2)))
        img.alpha_composite(head, (0, 120))
        if t >= tend:
            k = min(1.0, (t - tend) / 0.3)
            dark = Image.new("RGBA", (W, H), (10, 10, 14, int(200 * k)))
            img.alpha_composite(dark)
            d = ImageDraw.Draw(img)
            q = "Did you get it?"
            d.text(((W - d.textlength(q, font=fq)) / 2, 820), q, font=fq, fill=(255, 255, 255, int(255 * k)))
            d.text(((W - d.textlength(handle, font=fh)) / 2, 940), handle, font=fh, fill=(255, 200, 40, int(255 * k)))
        p_out.stdin.write(img.convert("RGB").tobytes())
    p_out.stdin.close(); p_in.stdout.close()
    if p_out.wait() != 0:
        sys.exit("encode failed")
    os.replace(tmp, out)
    print("done", out, "hit frame", hit_frame)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
