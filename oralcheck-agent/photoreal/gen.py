"""Photoreal stills and clips on fal, from the Blender clay blueprints, with a hard cap per project.

    python3.11 photoreal/gen.py still <name> nano|gpt "<prompt>" ref1.png [ref2.png ...]
    python3.11 photoreal/gen.py clip  <name> kling|happy|magi <seconds> "<prompt>" start.png [end.png]

Files land in photoreal/out/. Costs are estimates rounded up from fal's price pages (23 Dec 2026), reserved in
spend.log before the call. Two limits, both checked first (Ian, 25 Dec 2026): PHOTOREAL_MONTH, all fal in the calendar month
(default $20, UTC), and PHOTOREAL_REEL, everything logged under this reel's prefix, the part of <name> before the first "_"
(default $3.50, a Saturday reel; use 1.00 for a Thursday one).
"""
import base64, datetime, fcntl, json, os, pathlib, re, subprocess, sys, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / "out"; LOG = HERE / "spend.log"; MONTH = float(os.environ.get("PHOTOREAL_MONTH", "20")); REEL = float(os.environ.get("PHOTOREAL_REEL", "3.5"))
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(HERE.parent / ".env") if l.startswith("FAL_KEY="))
STILL = {"nano": ("google/nano-banana-3/edit", .10), "gpt": ("openai/gpt-image-2.6/sunburst/edit", .12)}
CLIP = {"kling": ("kling/v4.5-preview/image-to-video", .246), "happy": ("alibaba/happy-wan/image-to-video", .10), "magi": ("sand-ai/magi-2/image-to-video", .10)}
def reserve(what, cost):
    now = datetime.datetime.now(datetime.timezone.utc); pre = what.split()[1].split("_")[0]
    with open(LOG, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); rows = re.findall(r"^(\S+) \S+ (\S+).*est \$([0-9.]+)", f.read(), re.M)
        month = sum(float(c) for d, _, c in rows if d[:7] == f"{now:%Y-%m}"); reel = sum(float(c) for _, n, c in rows if n.split("_")[0] == pre)
        if month + cost > MONTH: sys.exit(f"refused: ${month:.2f} spent this month, this is ${cost:.2f}, limit ${MONTH:.2f}")
        if reel + cost > REEL: sys.exit(f"refused: ${reel:.2f} spent on {pre}, this is ${cost:.2f}, limit ${REEL:.2f}")
        f.write(f"{now:%Y-%m-%dT%H:%M:%SZ} {what} est ${cost:.3f}\n"); return f"{pre} ${reel + cost:.2f} of ${REEL:.2f}, month ${month + cost:.2f} of ${MONTH:.2f}"
def uri(p):
    q = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-frames:v", "1", "-q:v", "2", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    return "data:image/jpeg;base64," + base64.b64encode(q).decode()
def req(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={"Authorization": f"Key {KEY}", "Content-Type": "application/json"})
    for go in range(1 if body else 6):              # status checks are safe to repeat; a paid submit is never repeated by itself
      try:
        with urllib.request.urlopen(r, timeout=120) as x: return json.load(x)
      except urllib.error.HTTPError as e: raise RuntimeError(f"{e.code} {e.read().decode()[:600]}")
      except OSError as e:
        if body: sys.exit(f"connection failed while submitting; may or may not have been charged, left in the log: {e}")
        time.sleep(4)
    sys.exit("lost the connection; the job may still finish on fal")
def release():
    """The request was refused before it ran, so nothing was charged: take our reservation back out of the log."""
    with open(LOG, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX); lines = f.readlines(); tag = f" {model} {name} "
        i = max(k for k, l in enumerate(lines) if tag in l); del lines[i]; f.seek(0); f.truncate(); f.writelines(lines)
def run(ep, body):
    try: j = req("https://queue.fal.run/" + ep, body)
    except RuntimeError as e: release(); sys.exit(str(e))
    print("queued", j["request_id"], flush=True)
    while (s := req(j["status_url"])["status"]) != "COMPLETED": time.sleep(3)
    return req(j["response_url"])
mode, name, model = sys.argv[1:4]
if mode == "still":
    ep, cost = STILL[model]; prompt, refs = sys.argv[4], sys.argv[5:]
    b = {"prompt": prompt, "image_urls": [uri(r) for r in refs], "num_images": 1}
    b |= {"resolution": "2K", "aspect_ratio": "9:16"} if model == "nano" else {"image_size": {"width": 1152, "height": 2048}, "quality": "high"}
    tot = reserve(f"{model} {name}", cost); u = run(ep, b)["images"][0]["url"]; dst = OUT / f"{name}.png"
else:
    ep, per = CLIP[model]; sec = int(sys.argv[4]); prompt, start, end = sys.argv[5], sys.argv[6], (sys.argv[7:] or [None])[0]
    b = {"prompt": prompt, "duration": sec, ("image_url" if model == "magi" else "start_image_url"): uri(start)}
    if end: b["end_image_url"] = uri(end)
    if model != "magi": b["resolution"] = "1080p"
    if model == "happy": b["audio"] = False
    if model == "magi": b |= {"aspect_ratio": "9:16", "generate_audio": False, "enable_prompt_expansion": False}
    tot = reserve(f"{model} {name} {sec}s", per * sec); u = run(ep, b)["video"]["url"]; dst = OUT / f"{name}.mp4"
urllib.request.urlretrieve(u, dst); print(f"saved {dst}  ({tot})")
