#!/usr/bin/env python3
"""Put a finished photoreal reel (photoreal/out/<name>.mp4) into the posting calendar, AI label on.
    python3 photoreal/register.py white_tongue [--approve "why"]
"""
import json, shutil, sys
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
import post_calendar as P
CTA = "\n\nFree, private, two-minute risk check: link in our bio, or oralcheck.org"
NOTE = "\n\nAI illustration for education, not a real case, and not reviewed by a clinician."
REELS = {
    "white_tongue": dict(id="2026-12-26_in_whitetongue", when="2026-12-26T16:00:00+00:00", topic="white_tongue", title="White tongue: the one white spot you can\u2019t scrape off",
        hook="There's one white spot you can't scrape off.",
        caption=("There\u2019s one white spot you can\u2019t scrape off.\n\nA white tongue is usually debris, bacteria and dead cells caught between the tiny bumps on top. Mouth breathing, "
                 "tobacco and alcohol can all build it up, and gently brushing or scraping your tongue helps clear it.\n\nA white patch that won\u2019t wipe or scrape away is different. Look along both "
                 "sides of your tongue and underneath it. If one is still there after two weeks, have a dentist or doctor look. Most of these patches aren\u2019t cancer, and an exam is how you find out."
                 "\n\nSend this to a friend who scrapes their tongue.\n\nSources: Cleveland Clinic, White Tongue; American Cancer Society, Leukoplakia: When to Get White Patches in Your Mouth Checked."),
        hashtags=["whitetongue", "tonguescraping", "oralhealth", "oralcancer", "oralcheck"]),
    "first_sip": dict(id="2026-12-31_in_firstsip", when="2026-12-31T16:00:00+00:00", topic="alcohol_acetaldehyde", title="First sip: what one sip of liquor starts in your mouth",
        hook="This starts after one sip of liquor.",
        caption=("This starts after one sip of liquor.\n\nBacteria and enzymes in your mouth turn alcohol into acetaldehyde, a chemical that can damage DNA. In a small study of eight people, one sip of "
                 "40% alcohol raised it in saliva to levels considered carcinogenic almost instantly, and it stayed up for at least ten minutes.\n\nOne sip isn\u2019t a diagnosis. Risk builds with how much and how "
                 "often you drink, smoking on top multiplies it, and drinking less brings the risk of mouth cancer down.\n\nHappy New Year. Send this to your crew.\n\nSources: Food and Chemical Toxicology 2011;"
                 "49:2103; National Cancer Institute, Alcohol and Cancer Risk; IARC Handbook 20A, 2023. Molecules, cells and DNA are not to scale."),
        hashtags=["newyearseve", "alcohol", "oralhealth", "dna", "oralcheck"]),
}
def main(name, approve=None):
    r = REELS[name]; src = HERE / "out" / f"{name}.mp4"; cal = P.load(); now = datetime.now().astimezone()
    e = next((x for x in cal["entries"] if x["id"] == r["id"]), None)
    if e is None:
        e = {"id": r["id"], "date": r["id"][:10], "network": "instagram", "media_type": "reel", "when": r["when"], "status": "planned", "idea": {}}
        cal["entries"].append(e); cal["entries"].sort(key=lambda x: x.get("when") or x["date"])
    folder = P.CAL_DIR / r["id"]; folder.mkdir(parents=True, exist_ok=True); shutil.copy2(src, folder / "reel.mp4"); caption = r["caption"] + CTA + NOTE
    (folder / "manifest.json").write_text(json.dumps({"id": r["id"], "created_at": now.isoformat(), "pillar": "education", "media_type": "reel", "hook": r["hook"], "caption": caption,
        "hashtags": r["hashtags"], "files": ["reel.mp4"], "slides": [], "status": "pending"}, indent=2, ensure_ascii=False))
    e["idea"].update(title=r["title"], hook=r["hook"], topic=r["topic"], series="Photoreal", media_type="reel", brief=f"Photoreal reel, oralcheck-agent/photoreal/{name}.py")
    e.update(status="built", folder=r["id"], version=(e.get("version") or 0) + 1, uploaded=False, hook=r["hook"], caption=caption, hashtags=r["hashtags"], files=["reel.mp4"], ai_label=True)
    e.setdefault("notes", []).append(f"{now:%d %b %Y}: built, photoreal/{name}.py.")
    if approve: e.update(status="approved", approved_at=now.isoformat()); e["notes"].append(f"{now:%d %b %Y}: approved, {approve}")
    P.save(cal); print(r["id"], e["status"], e["when"])
if __name__ == "__main__": main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--approve" else None)
