"""Add a voiceover (Kokoro af_heart by default) to an existing video, ducking its audio.
usage: python3 add_voiceover.py in.mp4 out.mp4 "line one" "line two" ...  (lines are spoken back to back from 0.2s)
"""
import os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_reel import tts, run
def main(src, out, lines, voice=os.environ.get("VOICE", "kokoro:af_heart")):
    work = "/tmp/addvo"; os.makedirs(work, exist_ok=True)
    pcs, sr, t = [], None, 0.2
    for i, ln in enumerate(lines):
        w = os.path.join(work, f"l{i}.wav"); d = tts(ln, voice, w)
        with wave.open(w) as f:
            sr = f.getframerate(); a = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16)
        pcs.append(a); pcs.append(np.zeros(int(0.18 * sr), dtype=np.int16))
    vo = np.concatenate([np.zeros(int(0.2 * sr), dtype=np.int16)] + pcs)
    vw = os.path.join(work, "vo.wav")
    with wave.open(vw, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(vo.tobytes())
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", vw, "-filter_complex",
         "[0:a]volume=0.45[m];[1:a]volume=1.7,aresample=44100[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    print("done", out, round(len(vo) / sr, 1), "s of voice")
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
