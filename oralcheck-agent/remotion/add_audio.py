"""Give a rendered Remotion reel its sound: the voice reading each caption (from voice.py, placed at its time) over a
faint, calm ambient bed (fal stable-audio, no melody, no beat), mixed to -14 LUFS. No music, no sound effects
(Ian, 2 Dec 2026: "just do it quiet with an audio saying the caption, no music and faint background calm sound").

    python3.11 add_audio.py pouch
    python3.11 add_audio.py mouthful
"""
import json, subprocess, sys, tempfile, urllib.request, datetime, pathlib

HERE = pathlib.Path(__file__).parent
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(HERE.parent / ".env") if l.startswith("FAL_KEY="))
VIDEOS = {"pouch": "pouch_gums_v4.mp4", "mouthful": "mouthful_launch_v3.mp4"}
AMBIENT = ("very quiet calm ambient room tone, soft air and a distant warm pad, no melody, no rhythm, no drums, "
           "no vocals, still and peaceful")
AMBIENT_GAIN = 0.12


def ambient(seconds: int, out: str) -> str:
    req = urllib.request.Request("https://fal.run/fal-ai/stable-audio", data=json.dumps({"prompt": AMBIENT, "seconds_total": seconds}).encode(),
                                 headers={"Authorization": f"Key {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        urllib.request.urlretrieve(json.load(r)["audio_file"]["url"], out)
    with open(HERE / "fal_spend.log", "a") as f:
        f.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ} stable-audio ambient_{seconds}s est $0.010\n")
    return out


def main(name: str):
    t = json.loads((HERE / "src" / "timing" / f"{name}.json").read_text())
    total = t["total"] / t["fps"]
    lines = [l for s in t["scenes"] for l in s["lines"]]
    wd = tempfile.mkdtemp(prefix=f"aud_{name}_")
    bed = ambient(min(47, int(total) + 4), f"{wd}/bed.wav")
    video = HERE / "out" / VIDEOS[name]
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-stream_loop", "-1", "-i", bed]
    parts = [f"[1:a]atrim=0:{total:.3f},volume={AMBIENT_GAIN},afade=t=in:d=1.5,afade=t=out:st={total - 2:.2f}:d=2,aformat=channel_layouts=stereo[bed]"]
    for k, l in enumerate(lines):
        cmd += ["-i", str(HERE / "public" / l["file"])]
        ms = int(l["at"] * 1000)
        parts.append(f"[{k + 2}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[v{k}]")
    labels = "[bed]" + "".join(f"[v{k}]" for k in range(len(lines)))
    parts.append(f"{labels}amix=inputs={len(lines) + 1}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    out = HERE / "out" / VIDEOS[name].replace(".mp4", "_audio.mp4")
    subprocess.run(cmd + ["-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                          "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1])
