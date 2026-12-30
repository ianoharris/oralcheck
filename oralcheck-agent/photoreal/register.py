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
        pin="Do you brush your tongue, scrape it, or honestly never think about it?",
        hashtags=["whitetongue", "tonguescraping", "oralhealth", "oralcancer", "oralcheck"]),
    "first_sip": dict(id="2026-12-31_in_firstsip", when="2026-12-24T16:00:00+00:00", topic="alcohol_acetaldehyde", title="First sip: what one sip of liquor starts in your mouth",
        hook="This starts after one sip of liquor.",
        caption=("This starts after one sip of liquor.\n\nBacteria and enzymes in your mouth turn alcohol into acetaldehyde, a chemical that can damage DNA. In a small study of eight people, one sip of "
                 "40% alcohol raised it in saliva to levels considered carcinogenic almost instantly, and it stayed up for at least ten minutes.\n\nOne sip isn\u2019t a diagnosis. Risk builds with how much and how "
                 "often you drink, smoking on top multiplies it, and drinking less brings the risk of mouth cancer down.\n\nHappy holidays. Send this to your crew.\n\nSources: Food and Chemical Toxicology 2011;"
                 "49:2103; National Cancer Institute, Alcohol and Cancer Risk; IARC Handbook 20A, 2023. Molecules, cells and DNA are not to scale."),
        pin="Be honest: did you know alcohol could do this in your mouth?",
        hashtags=["holidays", "alcohol", "oralhealth", "dna", "oralcheck"]),
    "ozempic": dict(id="2026-12-31_in_ozempic", when="2026-12-31T16:00:00+00:00", topic="glp1_mouth", title="What is Ozempic doing to your mouth?",
        hook="What is Ozempic doing to your mouth?",
        caption=("What is Ozempic doing to your mouth?\n\nA 2026 study of side effect reports sent to the FDA found a signal for dry mouth with semaglutide, the drug in Ozempic and Wegovy, and taste changes with several drugs like it. "
                 "Reports can\u2019t show that a drug was the cause, or how often it happens.\n\nVomiting is better measured. In Wegovy\u2019s adult trials (2.4 mg) it was 24%, against 6% on placebo. On Ozempic, at lower doses, it was 5% to 9%. "
                 "If it happens to you, rinse with water, a baking soda rinse or milk, and don\u2019t brush right away.\n\nNobody has shown these drugs ruin teeth. A 2026 review called the risk of tooth erosion \u201cplausible but unquantified.\u201d "
                 "Don\u2019t stop a prescribed medicine on your own. Tell your dentist you take it, and ask your prescriber about side effects.\n\nShould doctors warn people about this? Tell us below.\n\n"
                 "Sources: Massarotto et al., JDR Clin Trans Res 2026; Werner et al., J Dent Res 2026; FDA labels for Wegovy and Ozempic; American Dental Association, Dental Erosion. The enamel close-up is not to scale."),
        pin="Should doctors bring this up before prescribing it? Yes or no, and why?",
        hashtags=["ozempic", "wegovy", "drymouth", "oralhealth", "oralcheck"]),
    "radium": dict(id="2027-01-02_in_radium", when="2027-01-02T16:00:00+00:00", topic="radium_water", title="The water that cost a man his jaw",
        hook="This water cost a man his jaw.",
        caption=("This water cost a man his jaw.\n\nRadithor was radium dissolved in water, sold in the 1920s for a dollar a bottle. Eben Byers started it on a doctor\u2019s suggestion and drank roughly 1,000 to 1,500 bottles. "
                 "The body handles radium like calcium and stores it in bone. He lost his teeth and most of his jaw, and died in 1932.\n\nThe jug in last September\u2019s viral video is not the same product. Old jugs like it mostly give off radon gas, "
                 "while Radithor had radium dissolved in it, a far bigger dose. What hasn\u2019t changed is the promise: \u201charmless.\u201d\n\nRadiation does treat cancer, when it is measured, aimed and given by specialists.\n\nA loose tooth in an adult is "
                 "usually gum disease, and it can also be a sign of mouth cancer. Either way, have a dentist look.\n\nWhat\u2019s the worst health advice you\u2019ve ever been given?\n\nSources: Oak Ridge Associated Universities, Museum of Radiation and Radioactivity; "
                 "Macklis, JAMA 1990;264:614; American Cancer Society, Signs and Symptoms of Oral Cavity Cancer. The glow is for effect. Jaw model: Z-Anatomy, CC BY-SA 4.0."),
        pin="I\u2019ll go first: \u201cjust put aspirin on the tooth.\u201d What\u2019s yours?",
        hashtags=["radium", "medicalhistory", "mythbusting", "oralhealth", "oralcheck"]),
    "bp": dict(id="2027-01-07_in_bp", when="2027-01-07T16:00:00+00:00", topic="bp_dry_mouth", title="Can blood pressure pills dry out your mouth?",
        hook="Can blood pressure pills dry out your mouth?",
        caption=("Can blood pressure pills dry out your mouth?\n\nThe National Institutes of Health says medicines for high blood pressure often cause dry mouth. The research behind that is thin: a 2020 review of 13 studies, all of them low quality, "
                 "could not show that people on these drugs have more dry mouth, or say which drugs do it.\n\nIt still matters, because saliva protects your teeth, and a dry mouth raises the risk of cavities.\n\nKeep taking your medicine, and never stop it on your own. "
                 "Sip water, chew sugar-free gum, and tell your dentist or doctor if your mouth went dry after a new pill.\n\nSend this to someone with a pill organizer.\n\nSources: National Institute of Dental and Craniofacial Research, Dry Mouth; Ram\u00edrez Mart\u00ednez-Acitores et al., "
                 "Int J Environ Res Public Health 2020;17:2478; American Dental Association, Xerostomia. One in four is our math from CDC Data Brief 511: 47.7% of US adults have high blood pressure, and 51.2% of them take medicine for it."),
        pin="Does your pharmacist ever mention dry mouth, or do you find out yourself?",
        hashtags=["bloodpressure", "drymouth", "medication", "oralhealth", "oralcheck"]),
    "gums": dict(id="2027-01-09_in_gums", when="2027-01-09T16:00:00+00:00", topic="gum_germ_alzheimers", title="A gum disease germ, found in Alzheimer\u2019s brains",
        hook="A gum disease germ, found in Alzheimer\u2019s brains.",
        caption=("A gum disease germ, found in Alzheimer\u2019s brains.\n\nIn a 2019 study, a toxic enzyme made by the bacterium P. gingivalis turned up in 49 of 54 brain samples from people with Alzheimer\u2019s. It also turned up in 26 of 50 samples from people without dementia, though the amounts were lower.\n\n"
                 "The company behind that study then tested a drug that blocks the enzymes, in 643 people with Alzheimer\u2019s. Overall it did no better than placebo. The company reported slower memory decline in a smaller group who had the germ in their saliva, so a second trial is testing that idea now.\n\n"
                 "That makes it a link, not a proven cause, and nobody has shown that treating your gums prevents Alzheimer\u2019s. Gum disease does cost people teeth, and it is largely preventable. If your gums bleed, see a dentist.\n\nHas a dentist ever told you about this?\n\n"
                 "Sources: Dominy et al., Science Advances 2019;5:eaau3333; GAIN trial, NCT03823404; STAT, Oct 26, 2021; LHP588 trial, NCT06847321; Demmer et al., J Periodontal Res 2026; CDC, About Periodontal (Gum) Disease. Brain and jaw models: Z-Anatomy, CC BY-SA 4.0. The glowing specks are for effect, and nothing is to scale."),
        pin="Be honest: how long has it been since your last cleaning?",
        hashtags=["alzheimers", "gumdisease", "brainhealth", "oralhealth", "oralcheck"]),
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
    e.update(status="built", folder=r["id"], version=(e.get("version") or 0) + 1, uploaded=False, hook=r["hook"], caption=caption, hashtags=r["hashtags"], files=["reel.mp4"], ai_label=True, pin_comment=r["pin"])
    e.setdefault("notes", []).append(f"{now:%d %b %Y}: built, photoreal/{name}.py.")
    if approve: e.update(status="approved", approved_at=now.isoformat()); e["notes"].append(f"{now:%d %b %Y}: approved, {approve}")
    P.save(cal); print(r["id"], e["status"], e["when"])
if __name__ == "__main__": main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--approve" else None)
