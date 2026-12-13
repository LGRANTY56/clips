"""'Pause on the right frame' challenge video.

A card in the middle changes every STEP seconds ("TRY AGAIN", "NOPE"...). For a few frames
it shows the winning card with a hidden fact. Gentle background footage; overlays change
text, not full-screen brightness, to avoid strobing.

usage: python3 make_pause_challenge.py spec.json out.mp4
spec = {"name": ..., "clip": "<pexels id or path>", "fact_title": "YOU GOT IT!",
        "fact": "Sea otters hold hands while they sleep", "hook": "PAUSE ON THE GREEN",
        "duration": 12, "reward_at": 7.3, "reward_frames": 4, "step": 0.2}
"""
import json, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_reel import pexels, run, W, H, FPS, BOLD
from audio import make_soundtrack, SR

EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines

def card(kind, text, sub=None):
    """Rounded card 900 wide. kind: 'miss' or 'win'."""
    img = Image.new("RGBA", (W, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (40, 170, 80, 235) if kind == "win" else (30, 30, 30, 215)
    f1 = ImageFont.truetype(BOLD, 96 if kind == "miss" else 84)
    f2 = ImageFont.truetype(BOLD, 62)
    lines = wrap(d, text, f1, 760)
    sublines = wrap(d, sub, f2, 760) if sub else []
    h = 200 + len(lines) * 110 + len(sublines) * 78 + (40 if sub else 0)
    y0 = (900 - h) // 2
    d.rounded_rectangle((90, y0, W - 90, y0 + h), 48, fill=col)
    em = emoji("✅" if kind == "win" else "❌", 120)
    img.paste(em, ((W - em.size[0]) // 2, y0 + 30), em)
    y = y0 + 170
    for ln in lines:
        tw = d.textlength(ln, font=f1)
        d.text(((W - tw) / 2, y), ln, font=f1, fill=(255, 255, 255))
        y += 110
    if sub:
        y += 30
        for ln in sublines:
            tw = d.textlength(ln, font=f2)
            d.text(((W - tw) / 2, y), ln, font=f2, fill=(255, 245, 200))
            y += 78
    return img

def banner(text, size=80, fill=(255, 214, 64)):
    img = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BOLD, size)
    lines = wrap(d, text, f, W - 140)
    y = (260 - len(lines) * int(size * 1.15)) // 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=fill, stroke_width=9, stroke_fill=(0, 0, 0))
        y += int(size * 1.15)
    return img

def main(spec_path, out):
    s = json.load(open(spec_path))
    dur = float(s.get("duration", 12))
    step = float(s.get("step", 0.2))
    rew_t = float(s.get("reward_at", dur * 0.6))
    rew_n = int(s.get("reward_frames", 4))
    rng = random.Random(s.get("name", "x"))
    src = s["clip"] if os.path.exists(str(s["clip"])) else pexels(str(s["clip"]))
    work = f"/tmp/pc_{s.get('name','x')}"; os.makedirs(work, exist_ok=True)
    # background: crop to 9:16, darken + soften so the card reads
    bg = os.path.join(work, "bg.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(s.get("start", 1)), "-t", f"{dur:.2f}", "-i", src, "-an",
         "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=6:1,eq=brightness=-0.12:saturation=1.2",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", bg])
    misses = s.get("misses", ["TRY AGAIN", "NOPE", "TOO SLOW", "MISSED IT", "NOT THIS ONE", "ALMOST", "KEEP GOING", "WRONG FRAME"])
    miss_cards = [card("miss", m) for m in misses]
    win = card("win", s.get("fact_title", "YOU GOT IT!"), s.get("fact"))
    hook = banner(s.get("hook", "PAUSE ON THE GREEN ✅".replace(" ✅", "")), 86)
    foot = banner(s.get("footer", "Comment what you found 👇".replace(" 👇", "")), 56, (255, 255, 255))
    arrow = emoji("👇", 90)
    nfr = int(dur * FPS)
    rew_f0 = int(rew_t * FPS)
    proc_in = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", bg, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = out[:-4] + ".tmp.mp4"
    wav = os.path.join(work, "a.wav")
    proc_out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                                 "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    # audio first (ticks on each card change + music)
    make_soundtrack(wav, dur + 0.1, [], seed=s.get("name", "x"))
    with wave.open(wav) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32767
    a *= 0.45
    t = np.arange(int(0.03 * SR)) / SR
    tick = (np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 180)).astype(np.float32) * 0.35
    k = 0.0
    while k < dur:
        i0 = int(k * SR)
        e = min(len(a), i0 + len(tick)); a[i0:e] += tick[:e - i0, None]
        k += step
    ding_t = np.arange(int(0.35 * SR)) / SR
    ding = (np.sin(2 * np.pi * 1318 * ding_t) + 0.5 * np.sin(2 * np.pi * 1975 * ding_t)) * np.exp(-ding_t * 9) * 0.3
    i0 = int(rew_t * SR); e = min(len(a), i0 + len(ding)); a[i0:e] += ding[:e - i0, None]
    a = np.clip(a, -1, 1)
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    # frames
    order = list(range(len(miss_cards)))
    cur_card, last_slot = None, -1
    for fi in range(nfr):
        raw = proc_in.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        img = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
        ts = fi / FPS
        slot = int(ts / step)
        if rew_f0 <= fi < rew_f0 + rew_n:
            c = win
        else:
            if slot != last_slot:
                choice = rng.choice([o for o in order if miss_cards[o] is not cur_card] or order)
                cur_card = miss_cards[choice]; last_slot = slot
            c = cur_card
        img.alpha_composite(hook, (0, 230))
        img.alpha_composite(c, (0, 520))
        img.alpha_composite(foot, (0, 1430))
        img.alpha_composite(arrow, ((W - arrow.size[0]) // 2, 1640 + int(10 * np.sin(ts * 6))))
        proc_out.stdin.write(img.convert("RGB").tobytes())
    proc_out.stdin.close(); proc_in.stdout.close()
    if proc_out.wait() != 0:
        sys.exit("encode failed")
    os.replace(tmp, out)
    print("done", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
