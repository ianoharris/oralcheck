"""Voice the captions of a Remotion reel and lay out its timing from the voice.

    python3.11 voice.py mouthful      # writes public/voice/mouthful_*.wav and src/timing/mouthful.json
    python3.11 voice.py pouch

Each scene has a minimum length (so the pictures still get their time) and its caption lines, read in order with a
short gap. A scene lasts at least as long as its lines plus a breath. The compositions read the JSON for scene lengths,
when each caption starts and how fast its words appear, so the words land with the voice.
Voice: fal Kokoro (the same voice as the other reels, oralcheck_agent._fal_tts), sped to reel2.VOICE_TEMPO.
"""
import json, subprocess, sys, pathlib, datetime

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import oralcheck_agent as A  # noqa: E402
import reel2  # noqa: E402

FPS = 30
LEAD, GAP, TAIL = 0.15, 0.3, 0.55

REELS = {
    "mouthful": [
        ("hook", 2.5, ["Name a bone in your face. Go."]),
        ("answers", 7.0, ["Everyday answers score a little.", "The real term scores a lot."]),
        ("rarer", 3.5, ["The rarer your answer, the deeper it goes.", "Points come from what everyone answers."]),
        ("seven", 3.0, ["Seven prompts a day. Thirty seconds each."]),
        ("dayone", 3.0, ["Mouthful is live. A new seven every day."]),
        ("end", 4.0, ["Send this to the friend who thinks they know teeth."]),
    ],
    "pouch": [
        ("hook", 2.5, ["Pouch under your lip right now?"]),
        ("photo", 2.0, ["Ever had a sore mouth from one?"]),
        ("sits", 3.7, ["It sits in one spot, right against your gum."]),
        ("sores", 4.3, ["Reported most in studies: sores right where it sits."]),
        ("also", 5.0, ["Also reported: dry mouth and blisters on the gums."]),
        ("unknown", 3.7, ["And cancer? Nobody knows yet.", "Pouches are too new for long-term studies."]),
        ("check", 3.3, ["Check the spot where it sits.", "A sore that lasts two weeks? Get it looked at."]),
        ("end", 3.5, ["Send this to the friend who pouches."]),
    ],
}


def dur(path: str) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def main(name: str):
    out_dir = HERE / "public" / "voice"; out_dir.mkdir(parents=True, exist_ok=True)
    (HERE / "src" / "timing").mkdir(exist_ok=True)
    scenes, t, chars = [], 0.0, 0
    for sname, minimum, lines in REELS[name]:
        cur, ls = LEAD, []
        for j, text in enumerate(lines):
            raw = A._fal_tts(text)
            chars += len(text)
            wav = out_dir / f"{name}_{sname}_{j}.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"atempo={reel2.VOICE_TEMPO}", "-ar", "44100", str(wav)], check=True)
            d = dur(str(wav))
            ls.append({"text": text, "file": f"voice/{wav.name}", "start": round(cur * FPS), "dur": round(d * FPS),
                       "at": round(t + cur, 3)})
            cur += d + GAP
        length = max(minimum, cur - GAP + TAIL)
        scenes.append({"name": sname, "from": round(t * FPS), "dur": round(length * FPS), "lines": ls})
        t += length
    timing = {"fps": FPS, "total": round(t * FPS), "scenes": scenes}
    (HERE / "src" / "timing" / f"{name}.json").write_text(json.dumps(timing, indent=1))
    with open(HERE / "fal_spend.log", "a") as f:
        f.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ} kokoro-tts {name}_{chars}chars est $0.005\n")
    print(name, "total", round(t, 2), "s;", [(s["name"], round(s["dur"] / FPS, 2)) for s in scenes])


if __name__ == "__main__":
    main(sys.argv[1])
