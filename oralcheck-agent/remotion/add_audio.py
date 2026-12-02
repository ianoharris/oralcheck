"""Give a rendered Remotion reel its sound: a generated music bed (fal stable-audio, the same model as the other
reels, about $0.01) and the house sound effects (reel3d.SFX: soft tap, air glide, low settle tone), mixed to -14 LUFS.

    python3.11 add_audio.py pouch
    python3.11 add_audio.py mouthful
"""
import json, os, subprocess, sys, tempfile, urllib.request, datetime, pathlib

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import reel3d  # noqa: E402

KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(HERE.parent / ".env") if l.startswith("FAL_KEY="))

REELS = {
    "pouch": dict(
        video="pouch_gums_v3.mp4", total=28.0,
        prompt=("slow cinematic ambient pad, warm analog texture, subtle low pulse, gentle curiosity, no vocals, "
                "calm and grounded, medical documentary"),
        # cuts, camera moves along the section, the sores, the blisters, the ring, the end card
        events=[("glide", 2.35), ("glide", 4.35), ("glide", 6.9), ("tap", 9.2), ("glide", 12.1), ("tap", 14.0),
                ("glide", 17.1), ("glide", 21.1), ("tap", 21.85), ("glide", 24.35), ("settle", 24.6)]),
    "mouthful": dict(
        video="mouthful_launch.mp4", total=23.0,
        prompt=("light playful upbeat lo-fi beat, plucky marimba and soft muted claps, warm bass, cheerful puzzle game "
                "feel but understated, steady tempo, no vocals"),
        # answers landing on the probe, then each cut, "day one" lands, end card
        events=[("tap", 2.9), ("tap", 3.9), ("tap", 4.9), ("tap", 5.9), ("tap", 6.9), ("glide", 9.35), ("tap", 10.2),
                ("glide", 12.85), ("tap", 13.5), ("tap", 13.7), ("tap", 13.9), ("glide", 15.85), ("settle", 16.15),
                ("glide", 18.85)]),
}


def music(prompt: str, seconds: int, workdir: str) -> str:
    req = urllib.request.Request("https://fal.run/fal-ai/stable-audio", data=json.dumps({"prompt": prompt, "seconds_total": seconds}).encode(),
                                 headers={"Authorization": f"Key {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        url = json.load(r)["audio_file"]["url"]
    out = os.path.join(workdir, "bed.wav")
    urllib.request.urlretrieve(url, out)
    with open(HERE / "fal_spend.log", "a") as f:
        f.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ} stable-audio music_{seconds}s est $0.010\n")
    return out


def main(name: str):
    r = REELS[name]
    wd = tempfile.mkdtemp(prefix=f"aud_{name}_")
    total = r["total"]
    bed = music(r["prompt"], int(total) + 4, wd)
    sfx = reel3d._sfx_track(r["events"], total, wd)
    video = HERE / "out" / r["video"]
    out = HERE / "out" / r["video"].replace(".mp4", "_audio.mp4")
    mix = (f"[1:a]atrim=0:{total},volume=0.55,afade=t=in:d=0.6,afade=t=out:st={total - 1.6}:d=1.6,aformat=channel_layouts=stereo[m];"
           f"[2:a]aformat=channel_layouts=stereo,volume=1.6[s];[m][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", bed, "-i", sfx, "-filter_complex", mix,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total),
                    "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1])
