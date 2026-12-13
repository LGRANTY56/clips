import subprocess, sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONTS = {}
def font(sz):
    if sz not in FONTS: FONTS[sz] = ImageFont.truetype(BOLD, sz)
    return FONTS[sz]

# Each video: accent colour, beats [(start, end, size, text)], *word* = highlighted
DUR = 17.0
OUTRO = 14.5
LEFT, RIGHT = 90, 170  # TikTok UI covers the right edge
TOP_Y, MID_Y = 520, 900

def layout(text, size, maxw):
    f = font(size)
    words, hl = [], False
    for tok in text.split(" "):
        start = tok.startswith("*"); end = tok.endswith("*") and len(tok) > 1 or (tok == "*")
        w = tok.strip("*")
        on = hl or start
        words.append((w, on))
        if start and not tok.endswith("*"): hl = True
        if tok.endswith("*") and not (start and len(tok.strip("*")) == len(tok) - 2 and not hl): hl = False
        if start and tok.endswith("*") and len(tok) > 2: hl = False if not hl or True else hl
    # fix multiword highlight state properly
    out, hl = [], False
    for tok in text.split(" "):
        s, e = tok.startswith("*"), tok.endswith("*")
        w = tok.strip("*")
        if s: hl = True
        out.append((w, hl))
        if e: hl = False
    space = f.getlength(" ")
    lines, cur, curw = [], [], 0
    for w, h in out:
        ww = f.getlength(w)
        if cur and curw + space + ww > maxw:
            lines.append((cur, curw)); cur, curw = [], 0
        curw = curw + (space if cur else 0) + ww
        cur.append((w, h, ww))
    if cur: lines.append((cur, curw))
    return lines, f, space

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def bg_frame(c1, c2, t, blobs):
    yy = np.linspace(0, 1, H)[:, None]
    base = (np.array(c1)[None, None] * (1 - yy[..., None]) + np.array(c2)[None, None] * yy[..., None])
    base = np.broadcast_to(base, (H, W, 3)).astype(np.float32).copy()
    return base

def make_blob_layer(accent):
    # soft glow circles, precomputed large, panned over time
    L = Image.new("RGB", (W, H + 600), (0, 0, 0))
    d = ImageDraw.Draw(L)
    for cx, cy, r, a in [(200, 500, 380, 0.35), (900, 1300, 460, 0.28), (600, 2000, 360, 0.3)]:
        col = tuple(int(c * a) for c in accent)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    L = L.filter(ImageFilter.GaussianBlur(160))
    return np.asarray(L).astype(np.float32)

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_EMOJI = {}
def emoji_img(ch, size):
    key = (ch, size)
    if key not in _EMOJI:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        bb = im.getbbox() or (0, 0, 160, 160)
        im = im.crop(bb)
        sc = size / max(im.size)
        _EMOJI[key] = im.resize((max(1, int(im.size[0] * sc)), max(1, int(im.size[1] * sc))), Image.LANCZOS)
    return _EMOJI[key]

def render(v, out):
    """v2 style: short (~9-10s), big food emoji, hook fully visible on the first frame, no outro."""
    accent = v["accent"]
    base = bg_frame(*v["bg"], 0, None)
    blobs = make_blob_layer(accent)
    maxw = W - LEFT - RIGHT
    beats = v["beats"]
    dur = float(v.get("duration", beats[-1][1] + 0.3))
    pre = [(s, e, layout(txt, sz, maxw)) for s, e, sz, txt in beats]
    emo = v.get("emoji")
    emo_by_beat = v.get("emojis") or [emo] * len(beats)
    tmp = out[:-4] + ".tmp.mp4"
    wav = out[:-4] + ".tmp.wav"
    from audio import make_soundtrack
    make_soundtrack(wav, dur, [b[0] for b in beats[1:]], seed=v.get("name", out))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-shortest",
           "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(dur * FPS)
    handle = v.get("handle", "@thefoodfactsdaily")
    for i in range(n):
        t = i / FPS
        off = int(300 + 280 * math.sin(t * 0.5))
        arr = np.clip(base + blobs[off:off + H], 0, 255).astype(np.uint8)
        img = Image.fromarray(arr)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((LEFT, 250, W - LEFT, 262), 6, fill=(70, 70, 70))
        d.rounded_rectangle((LEFT, 250, LEFT + (W - 2 * LEFT) * min(1, t / dur), 262), 6, fill=accent)
        d.text((LEFT, 290), handle, font=font(36), fill=(235, 235, 235))
        bi = max([k for k, (s, e, _) in enumerate(pre) if s <= t] or [0])
        s0 = pre[bi][0]
        # emoji: big, bobbing, pops on each new beat
        ch = emo_by_beat[min(bi, len(emo_by_beat) - 1)]
        if ch:
            pop = 1.0 + 0.18 * max(0.0, 1 - (t - s0) / 0.25) if bi > 0 else 1.0
            size = int(420 * pop)
            em = emoji_img(ch, 420)
            if pop != 1.0:
                em = em.resize((int(em.size[0] * pop), int(em.size[1] * pop)), Image.BILINEAR)
            cx, cy = (W - RIGHT + LEFT) // 2, 640 + int(14 * math.sin(t * 3.2))
            img.paste(em, (cx - em.size[0] // 2, cy - em.size[1] // 2), em)
            d = ImageDraw.Draw(img)
        s, e, (lines, f, space) = pre[bi]
        k = 1.0 if bi == 0 else ease((t - s) / 0.18)
        lh = int(f.size * 1.2)
        total = lh * len(lines)
        y0 = 1180 - total // 2 + int((1 - k) * 40)
        for li, (words, lw) in enumerate(lines):
            x = LEFT
            for w, h, ww in words:
                col = accent if h else (255, 255, 255)
                col = tuple(int(c * k) for c in col)
                d.text((x + 4, y0 + li * lh + 5), w, font=f, fill=(0, 0, 0))
                d.text((x, y0 + li * lh), w, font=f, fill=col)
                x += ww + space
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
        os.remove(wav)
    else:
        sys.exit("ffmpeg failed for " + out)

def still(v, t, path):
    # quick single-frame preview via same code path
    global DUR
    pass

if __name__ == "__main__":
    import json
    # usage: python3 make_video.py spec.json out.mp4
    spec = json.load(open(sys.argv[1]))
    spec["accent"] = tuple(spec["accent"]); spec["bg"] = tuple(tuple(c) for c in spec["bg"])
    spec["beats"] = [tuple(b) for b in spec["beats"]]
    render(spec, sys.argv[2])
    print("done", sys.argv[2])
