"""'What's the right amount?' poll: 5 numbered versions from least to most, hold, then end card.
usage: python3 make_rate.py spec.json out.mp4
spec: {"kind": "toast"|"tea", "title": "How do you like\\nyour toast?", "seed": "...", "voice": ["..."],
       "hold": 9, "total": 12, "prompt": "Comment your number"}
"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import make_soundtrack

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(BOLD, s)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ramp(stops, t):
    t = min(max(t, 0), 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return lerp(stops[i], stops[i + 1], t - i)


def toast(level, w, h, rnd):
    """level 0..1 from barely warm to burnt"""
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    mask = Image.new("L", im.size, 0); md = ImageDraw.Draw(mask)
    W2, H2 = im.size
    r = W2 * 0.26
    md.ellipse([0, 0, 2 * r, 2 * r], fill=255); md.ellipse([W2 - 2 * r, 0, W2, 2 * r], fill=255)
    md.rectangle([r * 0.55, r * 0.35, W2 - r * 0.55, r * 1.5], fill=255)
    md.rounded_rectangle([W2 * 0.04, r, W2 * 0.96, H2], radius=int(W2 * 0.07), fill=255)
    crumb = ramp([(242, 222, 182), (226, 176, 96), (176, 104, 42), (92, 52, 22), (34, 22, 16)], level)
    crust = ramp([(206, 150, 82), (176, 106, 44), (120, 66, 26), (60, 34, 16), (20, 14, 10)], level)
    body = Image.new("RGBA", im.size, crust + (255,))
    inner = mask.filter(ImageFilter.MinFilter(int(W2 * 0.07) | 1))
    # toasting is darker towards the middle
    yy, xx = np.mgrid[0:H2, 0:W2]
    cx, cy = W2 / 2, H2 * 0.55
    dist = np.sqrt(((xx - cx) / (W2 / 2)) ** 2 + ((yy - cy) / (H2 / 2)) ** 2)
    shade = (1 - np.clip(dist, 0, 1)) * (0.18 if level > 0.1 else 0.05)
    base = np.array(crumb, np.float32)[None, None, :] * (1 - shade[..., None])
    noise = np.random.default_rng(rnd.randint(0, 10**6)).normal(0, 7, (H2 // 6 + 1, W2 // 6 + 1))
    noise = np.kron(noise, np.ones((6, 6)))[:H2, :W2]
    arr = np.clip(base + noise[..., None], 0, 255).astype(np.uint8)
    crumb_img = Image.fromarray(arr, "RGB").convert("RGBA")
    d = ImageDraw.Draw(crumb_img)
    pore = lerp(crumb, (0, 0, 0), 0.25)
    for _ in range(int(W2 * H2 / 2200)):
        x, y = rnd.uniform(0, W2), rnd.uniform(0, H2); s = rnd.uniform(2, 7) * S / 2
        d.ellipse([x - s, y - s * 0.7, x + s, y + s * 0.7], fill=pore)
    body.paste(crumb_img, (0, 0), inner)
    im.paste(body, (0, 0), mask)
    return im.resize((w, h), Image.LANCZOS)


def tea(level, w, h, rnd):
    """level 0..1 from black tea to mostly milk; a white mug seen from slightly above"""
    S = 3
    W2, H2 = w * S, h * S
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    mw = W2 * 0.78; x0 = W2 * 0.04; top = H2 * 0.12; bot = H2 * 0.96; eh = mw * 0.30
    # handle
    d.ellipse([x0 + mw - mw * 0.12, top + (bot - top) * 0.25, x0 + mw + mw * 0.30, top + (bot - top) * 0.75], outline=(228, 228, 232), width=int(mw * 0.09))
    # body
    d.rectangle([x0, top + eh / 2, x0 + mw, bot - eh / 2], fill=(246, 246, 248))
    d.ellipse([x0, bot - eh, x0 + mw, bot], fill=(246, 246, 248))
    # side shading
    for i in range(30):
        a = i / 30
        d.line([x0 + mw * (0.82 + 0.18 * a), top + eh / 2, x0 + mw * (0.82 + 0.18 * a), bot - eh * 0.2], fill=lerp((246, 246, 248), (200, 200, 208), a), width=int(mw * 0.008) + 2)
    d.ellipse([x0, top, x0 + mw, top + eh], fill=(236, 236, 240))
    rim = mw * 0.05
    liquid = ramp([(48, 22, 8), (110, 56, 22), (168, 104, 56), (204, 156, 104), (232, 206, 168)], level)
    d.ellipse([x0 + rim, top + rim * 0.6, x0 + mw - rim, top + eh - rim * 0.3], fill=liquid)
    hl = lerp(liquid, (255, 255, 255), 0.25)
    d.ellipse([x0 + mw * 0.22, top + eh * 0.28, x0 + mw * 0.42, top + eh * 0.44], fill=hl)
    return im.resize((w, h), Image.LANCZOS)


DRAW = {"toast": toast, "tea": tea}


def poster(spec, out_png):
    rnd = random.Random(spec.get("seed", "rate"))
    img = Image.new("RGBA", (W, H), (250, 248, 252, 255)); d = ImageDraw.Draw(img)
    f = F(70)
    for i, line in enumerate(spec["title"].split("\n")):
        d.text((W / 2, 250 + i * 88), line, font=f, fill=(20, 20, 20), anchor="mm")
    n = 5; draw = DRAW[spec["kind"]]
    iw, ih = (300, 330) if spec["kind"] == "toast" else (300, 300)
    pos = [(W / 2 - 340, 640), (W / 2, 640), (W / 2 + 340, 640), (W / 2 - 170, 1110), (W / 2 + 170, 1110)]
    for k, (cx, cy) in enumerate(pos):
        if spec["kind"] == "tea":
            cx -= 30
        it = draw(k / (n - 1), iw, ih, rnd)
        sh = Image.new("RGBA", it.size, (0, 0, 0, 0)); sh.putalpha(it.split()[3].point(lambda v: v // 4))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        img.alpha_composite(sh, (int(cx - iw / 2 + 8), int(cy - ih / 2 + 14)))
        img.alpha_composite(it, (int(cx - iw / 2), int(cy - ih / 2)))
        d.text((cx + (20 if spec["kind"] == "tea" else 0), cy + ih / 2 + 52), str(k + 1), font=F(66), fill=(20, 20, 20), anchor="mm")
    img.convert("RGB").save(out_png)


def main(spec_path, out):
    s = json.load(open(spec_path))
    tmp = "/tmp/rate_" + s.get("seed", "x"); os.makedirs(tmp, exist_ok=True)
    hold, total = s.get("hold", 9.0), s.get("total", 12.0)
    handle = s.get("handle", "@thefoodfactsdaily"); prompt = s.get("prompt", "Comment your number")
    poster(s, f"{tmp}/p.png")
    wm = Image.new("RGBA", (W, 50), (0, 0, 0, 0))
    ImageDraw.Draw(wm).text((W / 2, 25), handle, font=F(30), fill=(0, 0, 0, 70), anchor="mm"); wm.save(f"{tmp}/wm.png")
    ec = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ec)
    d.text((W / 2, 880), prompt, font=F(70), fill="white", anchor="mm")
    d.text((W / 2, 990), handle, font=F(48), fill=(255, 205, 130), anchor="mm"); ec.save(f"{tmp}/end.png")
    if s.get("music", True):
        make_soundtrack(f"{tmp}/m.wav", total + 0.3, [], s.get("seed", "rate"))
    else:  # voice only, so the user can add their own sound in the Instagram/TikTok app
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(total + 0.3), f"{tmp}/m.wav"], check=True)
    ys = [1500, 400, 1700, 1400]
    fc = ["[0:v]format=rgba,loop=-1:1,trim=duration=%.2f,setpts=N/FRAME_RATE/TB,zoompan=z='1+0.00012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d[b]" % (total, W, H, FPS)]
    last = "b"
    for i, y in enumerate(ys):
        fc.append(f"[{last}][1:v]overlay=0:{y}:enable='between(t,{i*3},{i*3+3-0.001})'[w{i}]"); last = f"w{i}"
    fc.append(f"color=c=black@0.72:s={W}x{H}:r={FPS}:d={total},format=rgba,fade=t=in:st={hold}:d=0.5:alpha=1[dk]")
    fc.append(f"[{last}][dk]overlay[dd]")
    fc.append(f"[2:v]format=rgba,fade=t=in:st={hold+0.2}:d=0.5:alpha=1[e]")
    fc.append("[dd][e]overlay,format=yuv420p[v]")
    sh = lambda c: subprocess.run(c, check=True)
    sh(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/p.png",
        "-framerate", str(FPS), "-loop", "1", "-t", str(total), "-i", f"{tmp}/wm.png",
        "-framerate", str(FPS), "-loop", "1", "-t", str(total), "-i", f"{tmp}/end.png",
        "-i", f"{tmp}/m.wav", "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "3:a", "-t", str(total),
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", f"{tmp}/base.mp4"])
    cur = f"{tmp}/base.mp4"
    if s.get("voice"):
        sh([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "add_voiceover.py"), cur, f"{tmp}/vo.mp4"] + s["voice"])
        cur = f"{tmp}/vo.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", cur, "-c:v", "copy", "-af", ("loudnorm=I=-14:TP=-1.5:LRA=11" if s.get("music", True) else "volume=1.6,loudnorm=I=-11:TP=-1:LRA=7"), "-ar", "44100",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out); print("done", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
