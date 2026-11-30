#!/usr/bin/env python3
"""
Put rendered Mouth Notes episodes (anim/samples/mn/<scene>.mp4) into their calendar slots as "built", with the
caption, hashtags and a manifest, so the Studio shows them for review. Episodes rendered in a Claude session
(29 Nov 2026: season 2, 1 to 22 Feb 2027). Skips any scene whose video is not there yet.

    python register_episodes.py            # every episode below that has a video
    python register_episodes.py furry geo  # only these
"""
import json, shutil, sys
from datetime import datetime
from pathlib import Path

import post_calendar as P

HERE = Path(__file__).parent
CTA = "\n\nFree, private risk check: oralcheck.org"
ILL = "Illustration for education, not to scale."

EPISODES = {
    "furry": dict(
        id="2027-02-01_in_mn15", topic="tongue", title="Mouth Notes: why does your tongue look furry?",
        hook="Why does your tongue look furry? Blame thousands of tiny cones.",
        caption=("Mouth Notes, how it works: why your tongue can look furry.\n\n"
                 "The top of your tongue is covered in tiny cones called filiform papillae. They give it its rough texture "
                 "and carry no taste buds. Normally their tips shed and your saliva carries them away. When that slows, "
                 "dead cells, food and bacteria collect between them: a coated tongue. Sometimes the cones keep growing, up "
                 "to 18 millimeters, which is hairy tongue, and it can turn yellow, brown or black. Smoking, coffee, some "
                 "antibiotics and a dry mouth are common triggers. Both are harmless, and gently brushing or scraping your "
                 "tongue can help.\n\nThe exception: a white patch that will not scrape off, or one that lasts two weeks, "
                 "gets checked.\n\nSources: DermNet, Hairy tongue; Medscape, Hairy Tongue; Brigham and Women's Hospital, "
                 f"Coated and hairy tongue; StatPearls, tongue anatomy. {ILL} Real photo used with permission."),
        hashtags=["tongue", "hairytongue", "oralhealth", "mouthnotes", "oralcheck"]),
    "geo": dict(
        id="2027-02-04_in_mn16", topic="harmless_lookalikes", title="Mouth Notes: why your tongue has a map",
        hook="Why does your tongue have a map on it?",
        caption=("Mouth Notes, how it works: geographic tongue.\n\n"
                 "In geographic tongue, patches of the top of the tongue lose their tiny cones (filiform papillae). The bare "
                 "spots look smooth and red, with pale borders, and the map moves: patches heal in one place and appear in "
                 "another over days and weeks. About 3 in 100 adults have it. It is harmless, and it is not cancer.\n\n"
                 "Its look-alike, fissured tongue, has deep grooves instead. Also harmless; brushing the top of the tongue "
                 "keeps food out of the grooves.\n\nWhat is not harmless: a red or white patch that stays in one place for "
                 "two weeks. That gets checked.\n\nSources: Cleveland Clinic Journal of Medicine, Benign migratory glossitis; "
                 "worldwide meta-analysis of geographic tongue prevalence (2022); Cleveland Clinic and DermNet, Fissured "
                 f"tongue. {ILL} Real photo used with permission."),
        hashtags=["geographictongue", "tongue", "oralhealth", "mouthnotes", "oralcheck"]),
    "biopsy": dict(
        id="2027-02-08_in_mn17", topic="biopsy", title="Mouth Notes: how a biopsy is taken, and where the piece goes",
        hook="What happens to the little piece they take in a biopsy? Let's follow it.",
        caption=("Mouth Notes, how it works: where a biopsy sample goes.\n\n"
                 "The area is numbed and a small piece of the patch is taken. In the lab it is set in a wax block, cut into "
                 "very thin slices, stained with dye, and examined under a microscope by a pathologist. The question is "
                 "whether abnormal cells have stayed in the lining, above a thin boundary called the basement membrane "
                 "(dysplasia: not cancer, but a warning sign), or broken through it into the tissue below (cancer). The "
                 "report usually reaches your doctor within about ten days.\n\nNo photo and no eye can see that line, which "
                 "is why a biopsy is the only way to know.\n\nSources: American Cancer Society, Tests for oral cavity and "
                 f"oropharyngeal cancers; National Cancer Institute, Pathology Reports. {ILL}"),
        hashtags=["biopsy", "oralcancer", "oralhealth", "mouthnotes", "oralcheck"]),
    "hpvhide": dict(
        id="2027-02-11_in_mn18", topic="hpv_is_common", title="Mouth Notes: how HPV hides from your immune system",
        hook="HPV is very good at hiding from your immune system. Here is how.",
        caption=("Mouth Notes, how it works: how HPV hides.\n\n"
                 "HPV infects only the cells of a lining and never travels in the blood. It does not burst the cells it "
                 "infects, so there is little inflammation to raise the alarm, and it can take months for the immune system "
                 "to notice. Usually it does: 9 in 10 infections clear within two years. When one lasts, it can cause "
                 "cancer years or even decades later, including at the back of the throat. The vaccine helps because its "
                 "antibodies catch the virus before it gets inside a cell.\n\nA sore throat, ear pain on one side, or a "
                 "neck lump that lasts two weeks gets checked.\n\nSources: Stanley, Clinical Microbiology Reviews 2012 "
                 f"(epithelial responses to HPV); CDC, About HPV and Cancers Caused by HPV. {ILL}"),
        hashtags=["hpv", "immunesystem", "oralcancer", "mouthnotes", "oralcheck"]),
    "vape": dict(
        id="2027-02-15_in_mn19", topic="tobacco_all_forms", title="Mouth Notes: a year of vaping, what is known and what is not",
        hook="A year of vaping and your mouth: what is known, and what is not.",
        caption=("Mouth Notes, how it works: vaping and your mouth.\n\n"
                 "Known: the aerosol is not just water vapor. It can carry nicotine, flavorings, metals such as nickel, tin "
                 "and lead, and some cancer-causing chemicals. It usually has fewer harmful chemicals than cigarette smoke, "
                 "which is not the same as none. Studies link vaping to gum inflammation and gum disease, though most are "
                 "short and small. Nicotine is highly addictive.\n\nNot known yet: the long-term risk, including for mouth "
                 "cancer.\n\nThe CDC says young people should not vape at all; for adults who smoke, it may only help as a "
                 "complete swap. Whatever you use, a sore or patch that lasts two weeks gets checked.\n\nSources: CDC, "
                 "Health Effects of Vaping; Yang et al., systematic review of e-cigarettes and oral health (2020). "
                 f"{ILL} Real photo used with permission, product name removed."),
        hashtags=["vaping", "oralhealth", "gumhealth", "mouthnotes", "oralcheck"]),
    "spit": dict(
        id="2027-02-18_in_mn20", topic="dry_mouth", title="Mouth Notes: how much spit you make, and why dry mouth matters",
        hook="Your mouth makes about two to six cups of spit a day.",
        caption=("Mouth Notes, the math: saliva.\n\n"
                 "Most adults make about 0.5 to 1.5 liters of saliva a day, roughly 2 to 6 cups. It washes food away, keeps "
                 "germs in check, and carries calcium and phosphate that keep teeth strong. When it runs low, chewing, "
                 "swallowing and talking get harder, and tooth decay and mouth infections get easier.\n\nDry mouth is not a "
                 "normal part of aging. Hundreds of medicines can cause it, as can radiation to the head and neck and "
                 "conditions such as Sjögren's disease and diabetes. Sip water, chew sugar-free gum, cut back on caffeine, "
                 "and skip tobacco and alcohol. If your mouth stays dry, ask your dentist or doctor why.\n\nSources: "
                 "National Institute of Dental and Craniofacial Research, Dry Mouth; Cleveland Clinic, Saliva."),
        hashtags=["drymouth", "saliva", "oralhealth", "mouthnotes", "oralcheck"]),
    "mult": dict(
        id="2027-02-22_in_mn21", topic="tobacco_plus_alcohol", title="Mouth Notes: smoking and drinking, more than adding up",
        hook="Smoking and drinking together do not just add up. Here is the math.",
        caption=("Mouth Notes, the math: smoking and drinking together.\n\n"
                 "In a pooled analysis of 17 studies (more than 11,000 head and neck cancer cases), people who smoked more "
                 "than a pack a day but never drank had about 4 times the odds of mouth, throat or voice box cancer of "
                 "people who did neither. People who had 3 or more drinks a day but never smoked had about 2 times. If "
                 "those simply added, doing both would be about 5; if they multiplied, about 8. Measured, it was about 14. "
                 "In the same data, less of either one meant much lower odds.\n\nSource: Hashibe et al., Cancer "
                 "Epidemiology, Biomarkers and Prevention 2009 (INHANCE consortium), head and neck cancer odds ratios."),
        hashtags=["oralcancer", "smoking", "alcohol", "mouthnotes", "oralcheck"]),
}


def main(only):
    cal = P.load()
    now = datetime.now().astimezone()
    done = []
    for scene, ep in EPISODES.items():
        if only and scene not in only:
            continue
        src = HERE / "anim" / "samples" / "mn" / f"{scene}.mp4"
        if not src.exists():
            print("not rendered yet:", scene); continue
        e = next(x for x in cal["entries"] if x["id"] == ep["id"])
        folder = P.CAL_DIR / ep["id"]; folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, folder / "reel.mp4")
        caption = ep["caption"] + CTA
        manifest = {"id": ep["id"], "created_at": now.isoformat(), "pillar": "education", "media_type": "reel",
                    "hook": ep["hook"], "caption": caption, "hashtags": ep["hashtags"], "files": ["reel.mp4"],
                    "slides": [], "status": "pending"}
        (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
        e["idea"].update(title=ep["title"], hook=ep["hook"], topic=ep["topic"], scene=scene, series="Mouth Notes",
                         brief=f"Mouth Notes, season 2. Scene '{scene}' in anim.py; sources in the scene file and the caption.")
        e.update(status="built", folder=ep["id"], version=(e.get("version") or 0) + 1, uploaded=False, hook=ep["hook"],
                 caption=caption, hashtags=ep["hashtags"], files=["reel.mp4"])
        e.setdefault("notes", []).append(f"{now:%d %b %Y}: built in a Claude session (scene {scene}).")
        done.append(ep["id"])
    P.save(cal)
    print("registered:", done)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
