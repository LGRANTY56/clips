"""'Only 1% can find X' hidden-object video: dense pile of food emoji, one target hidden.
usage: python3 make_find.py out.mp4 [seed]
"""
import sys, math, random, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import make_tension

W, H, FPS = 1080, 1920, 30
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_cache = {}


def emoji(ch):
    if ch not in _cache:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        _cache[ch] = im.crop(im.getbbox())
    return _cache[ch]


def scene(target, decoys, others, seed, out_png, hide_box=(80, 520, 1000, 1700)):
    rnd = random.Random(seed)
    bg = Image.new("RGB", (W, H), (245, 214, 170))
    d = ImageDraw.Draw(bg)
    # checked tablecloth
    for y in range(0, H, 90):
        for x in range(0, W, 90):
            if (x // 90 + y // 90) % 2 == 0:
                d.rectangle([x, y, x + 89, y + 89], fill=(236, 196, 150))
    # target position
    tx = rnd.randint(hide_box[0], hide_box[2]); ty = rnd.randint(hide_box[1], hide_box[3])
    tsize = 62
    pool = decoys * 3 + others
    items = []
    # dense jittered grid so the whole frame is covered
    step = 46
    for gy in range(-20, H + 20, step):
        for gx in range(-20, W + 20, step):
            x = gx + rnd.uniform(-20, 20); y = gy + rnd.uniform(-20, 20)
            if math.hypot(x - tx, y - ty) < 44:
                continue
            items.append((rnd.random(), x, y, rnd.choice(pool), rnd.randint(52, 76), rnd.uniform(-35, 35)))
    items.append((0.5, tx, ty, target, tsize, rnd.uniform(-25, 25)))
    items.sort()
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for _, x, y, ch, s, rot in items:
        e = emoji(ch)
        sc = s / max(e.size)
        e2 = e.resize((max(1, int(e.size[0] * sc)), max(1, int(e.size[1] * sc))), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        px, py = int(x - e2.size[0] / 2), int(y - e2.size[1] / 2)
        a = e2.split()[3].point(lambda v: v * 0.35)
        sh = Image.new("RGBA", e2.size, (60, 30, 10, 0)); sh.putalpha(a)
        shadow.alpha_composite(sh, (max(0, px + 4), max(0, py + 5))) if px + 4 >= 0 and py + 5 >= 0 else None
        layer.alpha_composite(e2, (px, py)) if px >= 0 and py >= 0 else layer.paste(e2, (px, py), e2)
    img = bg.convert("RGBA")
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3)))
    img.alpha_composite(layer)
    img.convert("RGB").save(out_png)
    return tx, ty


def header(img_png, line1, line2, target, out_png):
    img = Image.open(img_png).convert("RGBA")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BOLD, 64)
    w1 = d.textlength(line1, font=f)
    e = emoji(target).resize((70, int(70 * emoji(target).size[1] / emoji(target).size[0])), Image.LANCZOS)
    arrow = "  →  "
    w2 = d.textlength(line2 + arrow, font=f) + e.size[0]
    bw = int(max(w1, w2)) + 70
    x0 = (W - bw) // 2; y0 = 190
    d.rounded_rectangle([x0 + 8, y0 + 10, x0 + bw + 8, y0 + 200 + 10], 30, fill=(0, 0, 0, 120))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + 200], 30, fill="white", outline="black", width=5)
    d.text((W / 2, y0 + 55), line1, font=f, fill="black", anchor="mm")
    lx = (W - w2) / 2
    d.text((lx, y0 + 145), line2 + arrow, font=f, fill="black", anchor="lm")
    img.alpha_composite(e, (int(lx + d.textlength(line2 + arrow, font=f)), int(y0 + 145 - e.size[1] / 2)))
    img.convert("RGB").save(out_png)


def text_png(path, text, size, fill=(255, 255, 255, 170)):
    f = ImageFont.truetype(BOLD, size)
    im = Image.new("RGBA", (W, size + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W / 2 + 2, size / 2 + 12), text, font=f, fill=(0, 0, 0, 120), anchor="mm")
    d.text((W / 2, size / 2 + 10), text, font=f, fill=fill, anchor="mm")
    im.crop(im.getbbox()).save(path)


def end_card(path, handle, prompt):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(BOLD, 60); f2 = ImageFont.truetype(BOLD, 56)
    d.text((W / 2, 880), prompt, font=f1, fill="white", anchor="mm")
    d.text((W / 2, 1010), handle, font=f2, fill=(255, 200, 120), anchor="mm")
    im.save(path)


def build(out, seed="cookie", target="🍪", name="the Cookie",
          decoys=("🥯", "🍩", "🥮", "🧇", "🥞", "🍘", "🫓", "🥧"),
          others=("🍕", "🍔", "🌭", "🍟", "🧀", "🥐", "🍞", "🥨", "🍰", "🧁", "🍫", "🍬", "🍭", "🍯", "🥜", "🌰", "🥔", "🍠", "🍊", "🍋", "🍑", "🍞", "🥖"),
          hold=10.0, total=14.0, handle="@thefoodfactsdaily", prompt="Found it? Comment where 👇"):
    tmp = "/tmp/find_" + str(seed); os.makedirs(tmp, exist_ok=True)
    tx, ty = scene(target, list(decoys), list(others), seed, f"{tmp}/scene.png")
    header(f"{tmp}/scene.png", "Only 1% can find", name, target, f"{tmp}/frame.png")
    text_png(f"{tmp}/wm.png", handle, 34)
    end_card(f"{tmp}/end.png", handle, prompt.replace(" 👇", ""))
    make_tension(f"{tmp}/music.wav", total + 0.2, seed)
    # watermark hops every 2 s (anti-repost), like the reference
    spots = [(700, 440), (90, 1500), (640, 1180), (120, 820), (600, 1720)]
    fc = ["[0:v]format=rgba,loop=-1:1,trim=duration=%.2f,setpts=N/FRAME_RATE/TB[b]" % total]
    last = "b"
    for i, (x, y) in enumerate(spots):
        fc.append(f"[{last}][1:v]overlay={x}:{y}:enable='between(t,{i*2},{i*2+2-0.001})'[w{i}]"); last = f"w{i}"
    fc.append(f"color=c=black@0.75:s={W}x{H}:r={FPS}:d={total},format=rgba,fade=t=in:st={hold}:d=0.6:alpha=1[dk]")
    fc.append(f"[{last}][dk]overlay[dd]")
    fc.append(f"[2:v]format=rgba,fade=t=in:st={hold+0.3}:d=0.6:alpha=1[ec]")
    fc.append(f"[dd][ec]overlay,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/frame.png",
           "-framerate", str(FPS), "-loop", "1", "-t", str(total), "-i", f"{tmp}/wm.png",
           "-framerate", str(FPS), "-loop", "1", "-t", str(total), "-i", f"{tmp}/end.png",
           "-i", f"{tmp}/music.wav", "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "3:a",
           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
           "-t", str(total), "-movflags", "+faststart", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)
    print("target at", tx, ty)
    return tx, ty


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "cookie")
