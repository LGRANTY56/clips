"""One-step maker for the challenge/game formats (the account's main format from 15 Dec 2026).
usage: python3 make_challenge.py spec.json out.mp4
spec["type"]: "outline" | "match" | "orbit" | "find" | "hide" | "tier"
Common optional keys:
  "voice":  ["line", ...]            spoken back to back from 0.2 s (Kokoro af_heart)   [outline/match/orbit/find]
  "banner": {"text": "Comment LIT if you did it 🔥", "y": 1330, "until": 11.5}   comment prompt  [outline/match/orbit]
Type keys: see specs/*.json examples. hide/find/tier specs are passed straight to their makers.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from audio import make_tension
from make_find import emoji

W = 1080
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def banner_png(text, path):
    f = ImageFont.truetype(BOLD, 56)
    tail = None
    if " " in text and not text.rsplit(" ", 1)[1].isascii():
        text, tail = text.rsplit(" ", 1)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = d0.textlength(text, font=f) + (76 if tail else 0)
    bw, bh = int(tw + 80), 110
    im = Image.new("RGBA", (W, bh + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = (W - bw) // 2
    d.rounded_rectangle([x0 + 6, 10, x0 + bw + 6, bh + 10], 26, fill=(0, 0, 0, 140))
    d.rounded_rectangle([x0, 2, x0 + bw, bh + 2], 26, fill=(255, 214, 0), outline="black", width=5)
    d.text((W / 2 - tw / 2, bh / 2 + 2), text, font=f, fill="black", anchor="lm")
    if tail:
        e = emoji(tail); e = e.resize((60, int(60 * e.size[1] / e.size[0])), Image.LANCZOS)
        im.alpha_composite(e, (int(W / 2 + tw / 2 - 62), int(bh / 2 + 2 - e.size[1] / 2)))
    im.save(path)


def main(spec_path, out):
    s = json.load(open(spec_path)); typ = s["type"]
    tmp = f"/tmp/chal_{typ}"; os.makedirs(tmp, exist_ok=True)
    base = f"{tmp}/base.mp4"
    if typ in ("outline", "match", "orbit", "tier"):
        json.dump(s, open(f"{tmp}/spec.json", "w"), ensure_ascii=False)
        sh([sys.executable, os.path.join(HERE, f"make_pause_{typ}.py" if typ != "tier" else "make_tierlist.py"), f"{tmp}/spec.json", base])
    elif typ == "hide":
        from make_hide import build
        build(out, **s.get("args", {})); print("done", out); return
    elif typ == "find":
        from make_find import build
        build(base, **s.get("args", {}))
    else:
        sys.exit("unknown type " + typ)
    if typ == "tier":
        os.replace(base, out); print("done", out); return
    cur = base
    if typ in ("outline", "match", "orbit"):  # tense music in place of the maker's soundtrack
        d = dur(cur); make_tension(f"{tmp}/m.wav", d + 0.2, s.get("name", typ))
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", cur, "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "160k", "-shortest", f"{tmp}/music.mp4"]); cur = f"{tmp}/music.mp4"
    if s.get("banner"):
        b = s["banner"]; banner_png(b["text"], f"{tmp}/b.png")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", cur, "-i", f"{tmp}/b.png", "-filter_complex",
            f"[0:v][1:v]overlay=0:{b.get('y', 1560)}:enable='lt(t,{b.get('until', 99)})',format=yuv420p[v]",
            "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-c:a", "copy", f"{tmp}/ban.mp4"])
        cur = f"{tmp}/ban.mp4"
    if s.get("voice"):
        sh([sys.executable, os.path.join(HERE, "add_voiceover.py"), cur, f"{tmp}/vo.mp4"] + list(s["voice"])); cur = f"{tmp}/vo.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", cur, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out); print("done", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
