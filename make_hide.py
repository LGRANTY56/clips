"""'Pick a number to hide' game: top-down house, 10 numbered spots, a hungry mouse hunts them.
usage: python3 make_hide.py out.mp4
"""
import sys, os, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio import make_tension, SR, _add
from make_find import emoji

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HALL_X = 470
WALL = (52, 46, 44)

# rooms: (x0,y0,x1,y1, floor colour, label)
ROOMS = [
    (60, 330, 410, 780, (214, 222, 228), "Kitchen"),
    (530, 330, 1020, 900, (196, 160, 118), "Living room"),
    (60, 780, 410, 1130, (190, 222, 232), "Bathroom"),
    (530, 900, 1020, 1320, (205, 170, 128), "Dining room"),
    (60, 1130, 410, 1700, (176, 150, 188), "Bedroom"),
    (530, 1320, 1020, 1700, (132, 186, 104), "Garden"),
]
# spots: number -> (x, y)
SPOTS = {1: (150, 450), 2: (330, 680), 3: (700, 440), 4: (920, 760), 5: (180, 950),
         6: (750, 1120), 7: (300, 1400), 8: (930, 1050), 9: (150, 1620), 10: (820, 1560)}
FURNITURE = [("🍳", 140, 380, 70), ("🥘", 250, 380, 60), ("🧂", 340, 500, 44), ("🛋️", 900, 450, 120), ("📺", 620, 600, 80),
             ("🪴", 980, 860, 60), ("🛁", 300, 860, 110), ("🚽", 120, 1080, 70), ("🍽️", 760, 980, 90),
             ("🪑", 880, 1180, 66), ("🛏️", 260, 1250, 150), ("🧸", 120, 1450, 60), ("🌳", 620, 1400, 110),
             ("🌻", 980, 1640, 60), ("🌷", 640, 1650, 50), ("🧺", 980, 1380, 60)]


def font(s):
    return ImageFont.truetype(BOLD, s)


def paste_emoji(img, ch, x, y, size, rot=0, alpha=1.0):
    e = emoji(ch)
    sc = size / max(e.size)
    e = e.resize((max(1, int(e.size[0] * sc)), max(1, int(e.size[1] * sc))), Image.LANCZOS)
    if rot:
        e = e.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1:
        a = e.split()[3].point(lambda v: int(v * alpha)); e.putalpha(a)
    img.alpha_composite(e, (int(x - e.size[0] / 2), int(y - e.size[1] / 2)))


def number(d, n, x, y, grey=False):
    f = font(64)
    fill = (150, 150, 150) if grey else (225, 30, 40)
    d.text((x, y), str(n), font=f, fill=fill, anchor="mm", stroke_width=6, stroke_fill="white")


def base_map(title):
    img = Image.new("RGBA", (W, H), (18, 18, 20, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90):
        d.line([x, 0, x, H], fill=(48, 48, 54), width=2)
    for y in range(0, H, 90):
        d.line([0, y, W, y], fill=(48, 48, 54), width=2)
    # house shadow + hall floor
    d.rectangle([70, 345, 1035, 1715], fill=(0, 0, 0, 160))
    d.rectangle([410, 330, 530, 1700], fill=(222, 206, 180))
    for x0, y0, x1, y1, col, _ in ROOMS:
        d.rectangle([x0, y0, x1, y1], fill=col)
        # floor texture
        if col[1] > 200 and col[2] > 200:  # tiles
            for tx in range(x0, x1, 50):
                d.line([tx, y0, tx, y1], fill=tuple(c - 14 for c in col), width=1)
            for ty in range(y0, y1, 50):
                d.line([x0, ty, x1, ty], fill=tuple(c - 14 for c in col), width=1)
        elif col[1] < 180 and col[0] < 150:  # grass
            rnd = random.Random(1)
            for _ in range(500):
                gx, gy = rnd.randint(x0, x1), rnd.randint(y0, y1)
                d.line([gx, gy, gx + rnd.randint(-3, 3), gy - 8], fill=(104, 160, 80), width=2)
        else:  # floorboards
            for ty in range(y0, y1, 34):
                d.line([x0, ty, x1, ty], fill=tuple(c - 18 for c in col), width=2)
    # walls
    def wall(x0, y0, x1, y1):
        d.rectangle([x0 - 7, y0 - 7, x1 + 7, y1 + 7], fill=WALL)
    wall(60, 330, 1020, 330); wall(60, 1700, 1020, 1700); wall(60, 330, 60, 1700); wall(1020, 330, 1020, 1700)
    wall(60, 780, 410, 780); wall(60, 1130, 410, 1130); wall(530, 900, 1020, 900); wall(530, 1320, 1020, 1320)
    # hall-side walls with door gaps where the mouse walks in
    for xw, side in ((410, "L"), (530, "R")):
        gaps = sorted(y for n, (x, y) in SPOTS.items() if (x < HALL_X) == (side == "L"))
        y = 330
        for g in gaps:
            if g - 55 > y:
                wall(xw, y, xw, g - 55)
            y = g + 55
        wall(xw, y, xw, 1700)
    # front door gap at bottom of hall
    d.rectangle([425, 1693, 515, 1708], fill=(222, 206, 180))
    for ch, x, y, s in FURNITURE:
        paste_emoji(img, ch, x, y, s)
    # title box
    f = font(60)
    lines = title.split("\n")
    bw = max(d.textlength(l, font=f) for l in lines) + 120
    bh = 80 * len(lines) + 30
    x0 = (W - bw) / 2; y0 = 110
    d.rounded_rectangle([x0 + 8, y0 + 10, x0 + bw + 8, y0 + bh + 10], 28, fill=(0, 0, 0, 160))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 28, fill="white", outline="black", width=5)
    for i, l in enumerate(lines):
        tail = None
        if " " in l and not l.rsplit(" ", 1)[1].isascii():
            l, tail = l.rsplit(" ", 1)
        lw = d.textlength(l, font=f) + (70 if tail else 0)
        d.text((W / 2 - lw / 2, y0 + 55 + 80 * i), l, font=f, fill="black", anchor="lm")
        if tail:
            paste_emoji(img, tail, W / 2 + lw / 2 - 30, y0 + 55 + 80 * i, 62)
    return img


def crumbs(img, x, y, seed):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 58) * rnd.random() ** 0.3
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r; s = rnd.uniform(5, 15)
        d.ellipse([cx - s, cy - s * 0.8, cx + s, cy + s * 0.8], fill=rnd.choice([(196, 130, 60), (230, 170, 80), (170, 100, 40), (240, 200, 110)]))
    d.ellipse([x - 26, y - 20, x + 26, y + 20], fill=(206, 60, 40, 200))  # tomato smear
    img.alpha_composite(lay)


def paper(img, x, y, seed):
    """torn wrapping-paper scraps + ribbon (for non-food things that get snatched)"""
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cols = [(210, 40, 50), (30, 140, 70), (240, 200, 60), (250, 250, 250), (40, 90, 200)]
    for _ in range(18):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(8, 62)
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r; s = rnd.uniform(9, 20)
        pts = [(cx + math.cos(b) * s * rnd.uniform(0.5, 1.2), cy + math.sin(b) * s * rnd.uniform(0.5, 1.2))
               for b in [rnd.uniform(0, 6.28) for _ in range(4)]]
        pts.sort(key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
        d.polygon(pts, fill=rnd.choice(cols), outline=(60, 30, 30))
    for k in range(2):
        a0 = rnd.uniform(0, 6.28)
        d.arc([x - 40 + k * 10, y - 34, x + 30 + k * 10, y + 30], math.degrees(a0), math.degrees(a0) + 150, fill=(255, 215, 60), width=7)
    img.alpha_composite(lay)


def route(a, b):
    """mouse walks via the hall: a -> hall at a.y -> hall at b.y -> b"""
    return [a, (HALL_X, a[1]), (HALL_X, b[1]), b]


def walk_pos(pts, t, speed):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    dist = t * speed
    for p, q in segs:
        L = math.dist(p, q)
        if dist <= L:
            f = dist / L if L else 1
            return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f), (q[0] - p[0], q[1] - p[1]), False
        dist -= L
    return pts[-1], (0, 0), True


def path_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def build(out, order=(8, 3, 5, 10, 1, 7, 4, 6), title="Pick a number to\nhide your pizza 🍕", hunter="🐭",
          handle="@thefoodfactsdaily", seed="hide", thing="pizza", hunter_name="hungry mouse",
          action="CHOMP!", mess="crumbs", intro=None, outro=None,
          reveals=None, box="🎁", end_top=None, end_big=None, end_sub=None, speed=None):
    """reveals (optional, 'pick a present' variant): {"<n>": ["<emoji>", "LABEL"], ...}: each visited box is
    drawn as `box`, then opens to show its emoji + label (the label replaces `action`). end_* override the end card."""
    tmp = "/tmp/hide_" + seed; os.makedirs(tmp, exist_ok=True)
    survivors = [n for n in SPOTS if n not in order]
    reveals = {int(k): v for k, v in (reveals or {}).items()}
    COUNT = 5.0; SPEED = float(speed or 520.0); SNIFF = 0.7; CHOMP = 0.9
    if reveals:
        SNIFF = 0.45; CHOMP = 1.0
    # timeline
    events = []  # (t_start, t_arrive, t_chomp, t_done, pts, n)
    t = COUNT + 0.4; pos = (HALL_X, 1760)
    for n in order:
        pts = route(pos, SPOTS[n]); dur = path_len(pts) / SPEED
        events.append((t, t + dur, t + dur + SNIFF, t + dur + SNIFF + CHOMP, pts, n))
        t += dur + SNIFF + CHOMP; pos = SPOTS[n]
    hunt_end = t
    exit_pts = route(pos, (HALL_X, 1780)); exit_dur = path_len(exit_pts) / SPEED
    END = hunt_end + exit_dur + 0.2
    TOTAL = END + 4.5

    base = base_map(title)
    wm = Image.new("RGBA", (W, 60), (0, 0, 0, 0))
    ImageDraw.Draw(wm).text((W / 2, 30), handle, font=font(32), fill=(255, 255, 255, 150), anchor="mm")
    wm_spots = [(0, 1745), (0, 70), (0, 1780)]

    # pre-render map states (after k chomps)
    states = []
    cur = base.copy()
    def with_numbers(img, eaten):
        im = img.copy(); d = ImageDraw.Draw(im)
        for n, (x, y) in SPOTS.items():
            if n not in eaten:
                if reveals:
                    paste_emoji(im, box, x, y, 112)
                number(d, n, x, y)
        return im
    eaten = []
    states.append(with_numbers(cur, eaten))
    for i, n in enumerate(order):
        (paper if mess == "paper" else crumbs)(cur, *SPOTS[n], seed=n); eaten.append(n)
        if n in reveals:
            x, y = SPOTS[n]; em, lab = reveals[n]
            paste_emoji(cur, em, x, y - 8, 92)
            dd = ImageDraw.Draw(cur)
            dd.text((x - 52, y - 58), str(n), font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(30, 30, 30))
            lf = font(34); lx = min(W - 20 - dd.textlength(lab, font=lf) / 2, max(20 + dd.textlength(lab, font=lf) / 2, x))
            dd.text((lx, y + 58), lab, font=lf, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(30, 30, 30))
        states.append(with_numbers(cur, eaten))

    end_card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(end_card)
    d.text((W / 2, 760), end_top or "The survivors are", font=font(70), fill="white", anchor="mm")
    s_txt = end_big or "  &  ".join(str(n) for n in survivors)
    d.text((W / 2, 900), s_txt, font=font(170), fill=(255, 205, 60), anchor="mm", stroke_width=8, stroke_fill=(120, 20, 20))
    d.text((W / 2, 1080), end_sub or "Comment your number", font=font(60), fill="white", anchor="mm")
    d.text((W / 2, 1180), handle, font=font(46), fill=(255, 200, 120), anchor="mm")

    nframes = int(round(TOTAL * FPS))
    sfx_times = []
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{tmp}/v.mp4"],
                         stdin=subprocess.PIPE)
    cfont = font(330)
    for fi in range(nframes):
        t = fi / FPS
        k = sum(1 for e in events if t >= e[2])
        im = states[k].copy(); d = ImageDraw.Draw(im)
        # hunter
        hp = None; flip = False; wob = 0; scale = 1.0
        if t < COUNT:
            n = 5 - int(t)
            ph = t - int(t)
            s = 1 + 0.25 * max(0, 1 - ph * 4)
            col = [(255, 140, 40), (255, 200, 40)][n % 2]
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            f = font(int(330 * s))
            od.text((W / 2, 1000), str(n), font=f, fill=col + (235,), anchor="mm", stroke_width=12, stroke_fill=(40, 20, 10))
            im.alpha_composite(ov)
        else:
            ev = None
            for e in events:
                if e[0] <= t < e[3]:
                    ev = e; break
            if ev:
                if t < ev[1]:
                    hp, dv, _ = walk_pos(ev[4], t - ev[0], SPEED); flip = dv[0] > 0
                    wob = math.sin(t * 28) * 8
                elif t < ev[2]:
                    hp = SPOTS[ev[5]]; wob = math.sin(t * 40) * 14  # sniffing
                else:
                    hp = SPOTS[ev[5]]; ph = (t - ev[2]) / CHOMP
                    scale = 1 + 0.35 * math.sin(min(1, ph * 3) * math.pi)
                    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                    a = int(255 * min(1, (1 - ph) * 3))
                    act = (reveals[ev[5]][1] + "!") if ev[5] in reveals else action
                    af = font(int(70 + 30 * min(1, ph * 4))); hw = od.textlength(act, font=af) / 2 + 40
                    od.text((min(W - hw, max(hw, hp[0])), hp[1] - 120), act, font=af,
                            fill=(255, 230, 60, a), anchor="mm", stroke_width=7, stroke_fill=(150, 20, 20, a))
                    im.alpha_composite(ov)
            elif t < hunt_end + exit_dur and t >= hunt_end:
                hp, dv, _ = walk_pos(exit_pts, t - hunt_end, SPEED); flip = dv[0] > 0; wob = math.sin(t * 28) * 8
            elif t < hunt_end:  # between events (shouldn't happen)
                hp = None
        if hp:
            e = emoji(hunter); sz = int(110 * scale)
            e = e.resize((sz, int(sz * e.size[1] / e.size[0])), Image.LANCZOS)
            if flip:
                e = e.transpose(Image.FLIP_LEFT_RIGHT)
            e = e.rotate(wob, expand=True, resample=Image.BICUBIC)
            sh = Image.new("RGBA", e.size, (0, 0, 0, 0)); sh.putalpha(e.split()[3].point(lambda v: v // 3))
            im.alpha_composite(sh, (int(hp[0] - e.size[0] / 2 + 6), int(hp[1] - e.size[1] / 2 + 8)))
            im.alpha_composite(e, (int(hp[0] - e.size[0] / 2), int(hp[1] - e.size[1] / 2)))
        # watermark hops
        wy = wm_spots[int(t // 4) % len(wm_spots)][1]
        im.alpha_composite(wm, (0, wy - 30))
        if t >= END:
            a = min(1, (t - END) / 0.6)
            dk = Image.new("RGBA", (W, H), (0, 0, 0, int(190 * a)))
            im.alpha_composite(dk)
            ec = end_card.copy(); ec.putalpha(ec.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(ec)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait()

    # ---- audio: music + countdown ticks + chomps + voice
    from make_reel import tts
    n = int((TOTAL + 0.3) * SR)
    make_tension(f"{tmp}/m.wav", TOTAL + 0.3, seed)
    with wave.open(f"{tmp}/m.wav") as w:
        m = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    mix = np.zeros((n, 2), np.float32); mix[:len(m)] += m[:n] * 0.32
    rng = np.random.default_rng(3)
    def put(sig, t0, g):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if i < n:
            mix[i:j] += (sig[:j - i] * g)[:, None]
    tt = np.arange(int(0.08 * SR)) / SR
    tick = np.sin(2 * np.pi * 1400 * tt) * np.exp(-tt * 60)
    for i in range(5):
        put(tick, i, 0.6)
    ct = np.arange(int(0.25 * SR)) / SR
    chomp = rng.uniform(-1, 1, len(ct)) * np.exp(-ct * 18) * (np.sin(2 * np.pi * 9 * ct) > -0.3)
    chomp = np.convolve(chomp, np.ones(20) / 20, "same") * 3
    for e in events:
        put(chomp, e[2], 0.55); put(chomp, e[2] + 0.18, 0.4)
        put(np.sin(2 * np.pi * 900 * tt[:1200] * (1 + tt[:1200] * 8)) * np.exp(-tt[:1200] * 30), e[1], 0.15)  # sniff squeak
    import soundfile as sf
    lines = [(0.15, intro or f"Pick a number to hide your {thing}. The {hunter_name} is coming!"),
             (END + 0.4, outro or "Only %s survived! Comment your number." % " and ".join(str(s) for s in survivors))]
    for t0, text in lines:
        dur = tts(text, "kokoro:af_heart", f"{tmp}/vo.wav")
        a, sr = sf.read(f"{tmp}/vo.wav", dtype="float32")
        if sr != SR:
            a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
        put(a, t0, 1.25)
    mix = np.clip(mix, -1, 1)
    sf.write(f"{tmp}/a.wav", mix, SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/v.mp4", "-i", f"{tmp}/a.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
    print("total", round(TOTAL, 1), "survivors", survivors, "end", round(END, 1))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        im = with_ = base_map("Pick a number to\nhide your pizza 🍕"); d = ImageDraw.Draw(im)
        for n, (x, y) in SPOTS.items():
            number(d, n, x, y)
        crumbs(im, *SPOTS[8], seed=8); paste_emoji(im, "🐭", 700, 1120, 110)
        im.convert("RGB").resize((540, 960)).save(sys.argv[1])
    else:
        import json
        spec = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
        build(sys.argv[1], **spec)
