#!/usr/bin/env python3
"""
Put reels rendered with Remotion (remotion/out/<file>.mp4) into the calendar as "built", so the Studio shows them for
review. Same manifest shape as register_episodes.py. An entry that does not exist yet is created (id, date, time).

    python register_remotion.py pouch mouthful
"""
import json, shutil, sys
from datetime import datetime, date
from pathlib import Path

import post_calendar as P

HERE = Path(__file__).parent
CTA = "\n\nFree, private risk check: oralcheck.org"

REELS = {
    "pouch": dict(
        id="2027-02-25_in_mn22", file="pouch_gums_v4_audio.mp4", topic="nicotine_pouches", series="Mouth Notes",
        title="Mouth Notes: nicotine pouches and your gums", hook="Pouch under your lip right now?",
        caption=("Mouth Notes: nicotine pouches and your gums.\n\n"
                 "A nicotine pouch sits in one spot, between your lip and your gum. A 2024 systematic review of the "
                 "research found changes in the lining where the pouch sits were common among users. In one study, about "
                 "half of users reported mouth lesions and more than a third a sore mouth; dry mouth and blisters on the "
                 "gums were reported too. Pouches are new, so their long-term effects on the mouth, cancer included, are "
                 "not known yet, and the researchers call it a concern.\n\n"
                 "If you use them, check the spot where the pouch sits. A sore or patch that lasts two weeks gets looked at."
                 "\n\nSource: What is the impact of nicotine pouches on oral health: a systematic review, BMC Oral Health "
                 "2024. Illustration for education, not to scale."),
        hashtags=["nicotinepouches", "nicotine", "oralhealth", "mouthnotes", "oralcheck"]),
    "mouthful": dict(
        id="2026-12-03_in_mouthful", file="mouthful_launch_v2_audio.mp4", topic="mouthful_launch", series="Interactive",
        when=P._at(date(2026, 12, 3), 9), title="Mouthful launch: day one starts today",
        hook="Name a bone in your face. Go.",
        caption=("Mouthful is live, and day one starts today.\n\n"
                 "Seven prompts about your mouth every day, 30 seconds each. The everyday answer scores a little. The "
                 "real term, or the answer hardly anyone gives, scores a lot: jawbone is 1 point, mandible is 6. Points "
                 "come from what everyone answers, so the rarer your answer, the more it is worth.\n\n"
                 "Free, no sign-up, in English, Spanish and Portuguese. Play today's seven at "
                 "oralcheck.org/interactive/mouthful and send your score to a friend."),
        hashtags=["mouthful", "dailygame", "trivia", "oralhealth", "oralcheck"]),
}


def main(only):
    cal = P.load()
    now = datetime.now().astimezone()
    for key, r in REELS.items():
        if only and key not in only:
            continue
        src = HERE / "remotion" / "out" / r["file"]
        if not src.exists():
            print("not rendered yet:", key); continue
        e = next((x for x in cal["entries"] if x["id"] == r["id"]), None)
        if e is None:
            e = {"id": r["id"], "date": r["id"][:10], "network": "instagram", "media_type": "reel", "when": r["when"],
                 "status": "planned", "idea": {}}
            cal["entries"].append(e)
            cal["entries"].sort(key=lambda x: x.get("when") or x["date"])
        folder = P.CAL_DIR / r["id"]; folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, folder / "reel.mp4")
        caption = r["caption"] + (CTA if key != "mouthful" else "")
        (folder / "manifest.json").write_text(json.dumps(
            {"id": r["id"], "created_at": now.isoformat(), "pillar": "education", "media_type": "reel", "hook": r["hook"],
             "caption": caption, "hashtags": r["hashtags"], "files": ["reel.mp4"], "slides": [], "status": "pending"},
            indent=2, ensure_ascii=False))
        e.setdefault("idea", {}).update(title=r["title"], hook=r["hook"], topic=r["topic"], series=r["series"],
                                        media_type="reel", brief=f"Remotion reel ({r['file']}), oralcheck-agent/remotion.")
        e.update(status="built", folder=r["id"], version=(e.get("version") or 0) + 1, uploaded=False, hook=r["hook"],
                 caption=caption, hashtags=r["hashtags"], files=["reel.mp4"])
        e.setdefault("notes", []).append(f"{now:%d %b %Y}: built with Remotion in a Claude session.")
        print("registered:", r["id"])
    P.save(cal)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
