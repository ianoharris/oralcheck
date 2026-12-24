"""Cut photoreal clips to a voice, with word-synced captions. Run: python3.11 photoreal/assemble.py
Clips and lines are in SHOTS. A shot shorter than its line holds its last frame while the picture keeps pushing in
toward `focus`, so nothing freezes. House fonts; the keyword is teal; 'AI illustration' stays on screen.
"""
import pathlib, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); O = H / "out"
import align, oralcheck_agent as A
FPS, W, HT = 24, 1080, 1920
SHOTS = [("zoom_kling.mp4", "White tongue? It's usually just debris, caught between tiny bumps.", {"debris"}, (.5, .5), .10, 0.0),
         ("scrape_kling.mp4", "It scrapes right off. A white patch that's still there after two weeks? Get it checked.", {"patch", "two", "weeks", "checked"}, (.85, .505), .85, 0.9)]
TEAL, WHITE = (111, 214, 214), (250, 247, 240)
F = ImageFont.truetype(str(H.parent / "fonts/DMSerifDisplay-Regular.ttf"), 84); S = ImageFont.truetype(str(H.parent / "fonts/SourceSans3-Regular.ttf"), 32)
norm = align.norm
def frames(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(O / p), "-vf", f"fps={FPS},scale={W}:{HT}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, HT, W, 3)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
wavs, plan, t = [], [], 0.0
for k, (clip, line, keys, focus, push, skip) in enumerate(SHOTS):
    wav = O / f"voice_{k}.wav"
    if not wav.exists(): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", A._fal_tts(line), "-ar", "48000", str(wav)], check=True)
    d = A._media_duration(str(wav)); heard = align._heard(str(wav)); ws = line.split(); times = [None] * len(ws)
    import difflib
    for a, b, n in difflib.SequenceMatcher(None, [norm(w) for w in ws], [h[2] for h in heard], autojunk=False).get_matching_blocks():
        for i in range(n): times[a + i] = heard[b + i][:2]
    for i in range(len(ws)):                                              # fill anything not heard
        if times[i] is None: p = times[i - 1][1] if i else 0.05; times[i] = (p, p + .25)
    chunks, cur = [], []                                                  # up to 3 words, breaking at punctuation
    for w, tm in zip(ws, times):
        cur.append((w, tm[0]))
        if len(cur) == 3 or w[-1] in ".?,": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    lead = .15; plan.append(((clip, skip), keys, focus, push, chunks, t, lead, max(d + lead + (.35 if k + 1 < len(SHOTS) else .9), 4.0))); wavs.append((wav, t + lead)); t += plan[-1][-1]
print("total", round(t, 2), [round(p[-1], 2) for p in plan])
out = O / "test_v1.mp4"; cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(FPS), "-i", "-"]
for w, _ in wavs: cmd += ["-i", str(w)]
cmd += ["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.05:d={t}:seed=2"]
fc = "".join(f"[{i + 1}:a]adelay={int(s * 1000)}:all=1[v{i}];" for i, (_, s) in enumerate(wavs)) + f"[{len(wavs) + 1}:a]lowpass=f=420,volume=0.35,afade=t=in:d=0.6,afade=t=out:st={t - .7}:d=0.7[n];" + "".join(f"[v{i}]" for i in range(len(wavs))) + f"[n]amix=inputs={len(wavs) + 1}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-t", f"{t:.3f}", "-movflags", "+faststart", str(out)]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for clip, keys, (fx, fy), push, chunks, t0, lead, L in plan:
    V = frames(clip[0])[round(clip[1] * FPS):]; N = round(L * FPS)
    for n in range(N):
        im = Image.fromarray(V[min(n, len(V) - 1)]); tt = n / FPS - lead
        z = 1 + push * ease((n / FPS - 2.6) / (L - 2.6))
        if z > 1.001:
            w, h = W / z, HT / z; x = min(max(fx * W - w / 2, 0), W - w) * 1.0; y = min(max(fy * HT - h / 2, 0), HT - h); im = im.resize((W, HT), Image.BICUBIC, box=(x, y, x + w, y + h))
        # darken the top so the words always read, then the words
        a = np.asarray(im).astype(np.float32); g = np.clip((760 - np.arange(HT)) / 420, 0, 1)[:, None, None]; im = Image.fromarray((a * (1 - .72 * g)).astype(np.uint8)); dr = ImageDraw.Draw(im)
        c = next((c for i, c in enumerate(chunks) if c[0][1] - .06 <= tt and (i + 1 == len(chunks) or tt < chunks[i + 1][0][1] - .06)), chunks[0] if n == 0 or tt < chunks[0][0][1] else None)
        if c:
            sp = F.getlength(" "); tw = sum(F.getlength(w) for w, _ in c) + sp * (len(c) - 1); x = (W - tw) / 2
            for w, s in c:
                on = tt >= s - .06 or (t0 == 0 and c is chunks[0])       # the hook is on screen in full from frame 0
                if on: dr.text((x, 330), w, font=F, fill=TEAL if norm(w) in keys else WHITE)
                x += F.getlength(w) + sp
        dr.text((64, 1470), "AI illustration", font=S, fill=(236, 232, 224), stroke_width=3, stroke_fill=(40, 30, 30))
        ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print("wrote", out)
