"""'Pause when both land on their line' timing challenge.

Two foods orbit with different periods. Each touches its own coloured line once per orbit.
Both touch at the same time on exactly one frame (time T). A timer runs in the middle.

usage: python3 make_pause_orbit.py spec.json out.mp4
spec = {"name": "...", "left": "🍏", "right": "🍅", "T": 9.1, "periods": [1.3, 1.7],
        "duration": 14, "handle": "@thefoodfactsdaily", "header": "PAUSE WHEN BOTH|LAND ON THEIR LINE"}
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_reel import W, H, FPS, BOLD
from make_pause_outline import emoji
from audio import make_soundtrack

def main(spec_path, out):
    s = json.load(open(spec_path))
    dur = float(s.get("duration", 14)); T = float(s.get("T", 9.1))
    pl, pr = s.get("periods", [1.3, 1.7])
    end_at = float(s.get("end_card_at", dur - 2.5))
    size = int(s.get("size", 150))
    L = emoji(s.get("left", "🍏"), size); R = emoji(s.get("right", "🍅"), size)
    cy = 1000
    # pads: left green, right red
    padL = (70, 330, cy); padR = (W - 330, W - 70, cy)
    # orbit centres and radii, chosen so the lowest point of each orbit sits on its pad
    rL, rR = 200, 200
    cL = ((padL[0] + padL[1]) / 2, cy - size / 2 - rL + rL)   # centre placed so bottom point = pad top
    cL = ((padL[0] + padL[1]) / 2 + 40, cy - size / 2 - rL)
    cR = ((padR[0] + padR[1]) / 2 - 40, cy - size / 2 - rR)
    def pos(c, r, period, t, sign, ex):
        # angle pi/2 (bottom, in screen coords) at t == T + k*period
        a = math.pi / 2 + sign * 2 * math.pi * (t - T) / period
        # ellipse, bottom point exactly over the pad centre
        x = c[0] + ex * r * math.cos(a) - ex * r * math.cos(math.pi / 2)
        y = c[1] + r * math.sin(a) + 0 * r
        return x, y + r * 0 + 0
    def posL(t):
        a = math.pi / 2 + 2 * math.pi * (t - T) / pl
        return cL[0] + rL * math.cos(a), cL[1] + rL * (1 + math.sin(a)) - rL * 0 + 0
    def posR(t):
        a = math.pi / 2 - 2 * math.pi * (t - T) / pr
        return cR[0] + rR * math.cos(a), cR[1] + rR * (1 + math.sin(a))
    # check: at t=T, a=pi/2 -> y = c_y + 2r ; set c_y so that equals pad top - size/2
    cL = (cL[0], cy - 6 - L.size[1] / 2 - 2 * rL); cR = (cR[0], cy - 6 - R.size[1] / 2 - 2 * rR)
    fh = ImageFont.truetype(BOLD, 62)
    ft = ImageFont.truetype(BOLD, 92)
    handle = s.get("handle", "@thefoodfactsdaily")
    header = s.get("header", "PAUSE WHEN BOTH|LAND ON THEIR LINE")
    base = Image.new("RGBA", (W, H), (16, 14, 20, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((padL[0], cy - 6, padL[1], cy + 6), 6, fill=(40, 220, 80, 255))
    gd.rounded_rectangle((padR[0], cy - 6, padR[1], cy + 6), 6, fill=(240, 50, 50, 255))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    base.alpha_composite(glow)
    d0 = ImageDraw.Draw(base)
    reveal = s.get("reveal")
    if reveal:
        rv = emoji(reveal, 300)
        dim = rv.copy(); a = dim.split()[3]
        g = Image.new("RGBA", rv.size, (70, 66, 72, 255)); g.putalpha(a)
        base.alpha_composite(g, ((W - rv.size[0]) // 2, 210))
        lit = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        halo = Image.new("RGBA", rv.size, (255, 200, 60, 255)); halo.putalpha(a)
        lit.alpha_composite(halo, ((W - rv.size[0]) // 2, 210))
        lit = lit.filter(ImageFilter.GaussianBlur(28))
        lit.alpha_composite(rv, ((W - rv.size[0]) // 2, 210))
    else:
        y = 170
        for ln in header.split("|"):
            d0.text(((W - d0.textlength(ln, font=fh)) / 2, y), ln, font=fh, fill=(240, 240, 240)); y += 78
    wav = f"/tmp/po_{s.get('name','x')}.wav"
    make_soundtrack(wav, dur + 0.1, [], seed=s.get("name", "x"))
    tmp = out[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n = int(dur * FPS); hit = round(T * FPS)
    for fi in range(n):
        t = fi / FPS
        if fi == hit:
            t = T
        tt = min(t, end_at)
        img = base.copy()
        if reveal and fi == hit:
            img.alpha_composite(lit)
        d = ImageDraw.Draw(img)
        secs = int(tt); fr = int((tt - secs) * FPS)
        timer = f"{secs:02d}:{fr:02d}"
        d.text(((W - d.textlength(timer, font=ft)) / 2, cy - 58), timer, font=ft, fill=(60, 200, 255))
        for sp, fn in ((L, posL), (R, posR)):
            x, y = fn(tt)
            sh = Image.new("RGBA", sp.size, (0, 0, 0, 0))
            img.alpha_composite(sp, (int(x - sp.size[0] / 2), int(y - sp.size[1] / 2)))
        if t >= end_at:
            k = min(1.0, (t - end_at) / 0.3)
            img.alpha_composite(Image.new("RGBA", (W, H), (8, 8, 10, int(215 * k))))
            d = ImageDraw.Draw(img)
            q = s.get("end_question", "Did you get it?")
            d.text(((W - d.textlength(q, font=fh)) / 2, 900), q, font=fh, fill=(255, 255, 255, int(255 * k)))
            d.text(((W - d.textlength(handle, font=fh)) / 2, 1010), handle, font=fh, fill=(255, 200, 40, int(255 * k)))
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("encode failed")
    os.replace(tmp, out)
    print("done", out, "hit frame", hit)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
