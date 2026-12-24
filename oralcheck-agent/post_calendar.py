"""
A posting calendar: weeks of posts built up front, reviewed once, released on schedule.

The weekly flow (Monday ideas, pick in Telegram, review in Telegram) depended
on Ian answering within GitHub's 6-hour job limit, and twice in October it ran
out of time and lost the week. The calendar replaces it: a batch of posts is
planned, written and rendered in one sitting, Ian reviews the lot on one page,
and a small daily job hands each approved post to Publora a few days before
its date. Publora's plan holds three scheduled posts at a time, so the drip
never schedules further ahead than that allows.

    python post_calendar.py plan --start 2026-10-26 --weeks 10    # dates, formats, topics, ideas
    python post_calendar.py build                                  # render every post (resumable)
    python post_calendar.py drip                                   # daily: schedule what is due
    python post_calendar.py publish                                # half-hourly: post due Instagram posts

Everything lives in calendar/: calendar.json (the plan and each post's status)
and one folder per post with its media and manifest. Statuses:
planned -> built -> approved | redo | cut -> scheduled (Publora) | posted (Meta).
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

log = logging.getLogger("oralcheck.calendar")

HERE = Path(__file__).parent
CAL_DIR = HERE / "calendar"
CAL_FILE = CAL_DIR / "calendar.json"
CT = ZoneInfo("America/Chicago")

# Ian's followers are most active 9am to noon Central on Mondays, Tuesdays and
# Thursdays (22 Oct 2026), so every regular post goes out at 10am on one of
# those days. Holiday posts keep their own date and time.
IG_HOUR_CT = 10
LI_HOUR_CT = 10
DRIP_DAYS = 3            # schedule a post this many days before it goes out
RELEASE = "calendar-2026-fall"   # GitHub release holding approved posts' media for CI
REPO = "ianoharris/oralcheck"
# Instagram goes straight to Meta when IG_DIRECT=1 (a repo variable), and
# Publora keeps LinkedIn. Off until the Meta token has passed `meta_ig.py check`.
PUBLISH_LATE_HOURS = 6   # a post this late is left for a decision, not sent

# Awareness days pinned to a date in the window, with the topic that fits.
PINNED = {
    "great-american-smokeout": ("quitting", "Great American Smokeout"),
    "dental-hygiene-month": ("dentist_screening", "National Dental Hygiene Month"),
    "new-year-screening": ("monthly_self_exam", "New Year"),
}


def load() -> dict:
    if CAL_FILE.exists():
        return json.loads(CAL_FILE.read_text())
    return {"entries": []}


def save(cal: dict) -> None:
    CAL_DIR.mkdir(parents=True, exist_ok=True)
    CAL_FILE.write_text(json.dumps(cal, indent=2))


def _at(day: date, hour: int) -> str:
    """A Central-time wall clock time, stored as UTC (so DST is handled)."""
    return datetime(day.year, day.month, day.day, hour, tzinfo=CT).astimezone(timezone.utc).isoformat()


def plan_dates(start: date, weeks: int) -> list[dict]:
    """Three posts a week: Instagram Monday and Thursday, LinkedIn Tuesday.

    Each week carries one reel (Instagram only, alternating Monday and
    Thursday), and the other two slots alternate carousel and image, so the
    batch comes out 10 reels, 10 carousels, 10 images over ten weeks.
    """
    monday = start - timedelta(days=start.weekday())
    out = []
    for w in range(weeks):
        wk = monday + timedelta(weeks=w)
        reel_first = w % 2 == 0
        ig_post = "carousel" if w % 2 == 0 else "image"
        li_post = "image" if w % 2 == 0 else "carousel"
        out.append({"date": wk, "network": "instagram", "media_type": "reel" if reel_first else ig_post})
        out.append({"date": wk + timedelta(days=1), "network": "linkedin", "media_type": li_post})
        out.append({"date": wk + timedelta(days=3), "network": "instagram", "media_type": ig_post if reel_first else "reel"})
    for e in out:
        e["when"] = _at(e["date"], IG_HOUR_CT if e["network"] == "instagram" else LI_HOUR_CT)
        e["date"] = e["date"].isoformat()
    return out


def plan(start: date, weeks: int) -> dict:
    import content_calendar
    import ideas
    import oralcheck_agent as A
    import topics

    slots = plan_dates(start, weeks)
    ledger = ideas.load_ledger()
    assigned = topics.plan_slots(ledger, [s["media_type"] for s in slots])
    if len(assigned) != len(slots):
        raise RuntimeError(f"planned {len(assigned)} topics for {len(slots)} dates")

    # Awareness days: move the fitting topic onto the post nearest the day.
    end = date.fromisoformat(slots[-1]["date"])
    events = [e for e in content_calendar.upcoming(within_days=(end - start).days + 7, today=start)
              if e["slug"] in PINNED]
    for ev in events:
        day = date.fromisoformat(ev["date"])
        k = min(range(len(slots)), key=lambda i: (abs((date.fromisoformat(slots[i]["date"]) - day).days),
                                                  slots[i]["media_type"] == "reel"))
        topic, name = PINNED[ev["slug"]]
        j = next((i for i, a in enumerate(assigned) if a["topic"] == topic), None)
        if j is not None and j != k and assigned[j]["media_type"] == assigned[k]["media_type"]:
            assigned[j], assigned[k] = assigned[k], assigned[j]
        elif j is None or assigned[j]["media_type"] != assigned[k]["media_type"]:
            fresh = topics.plan_slots({"ideas": []}, [slots[k]["media_type"]], seed=k)
            if fresh:
                assigned[k] = {**fresh[0], "topic": topic, "pillar": topics.TOPICS[topic]["pillar"]}
        # A topic moved onto another slot may not suit that slot's shape (the
        # first run put quitting into a two-week-rule timeline, and the post
        # came out about sores). Give it a shape its tags can carry.
        shapes = topics.SHAPES[assigned[k]["media_type"]]
        need = shapes.get(assigned[k]["shape"], {}).get("needs")
        if need and need not in topics.TOPICS[topic]["tags"]:
            assigned[k]["shape"] = next(n for n, sh in shapes.items()
                                        if sh["needs"] is None or sh["needs"] in topics.TOPICS[topic]["tags"])
        assigned[k]["event"] = {"slug": ev["slug"], "name": name, "date": ev["date"]}
        if day.weekday() == 3 and slots[k]["network"] == "instagram":   # Smokeout is a Thursday: post on the day
            slots[k]["date"] = day.isoformat()
            slots[k]["when"] = _at(day, IG_HOUR_CT)

    # Write every idea: one model call per format, events written on their own.
    entries = []
    by_media: dict[str, list[int]] = {}
    for i, a in enumerate(assigned):
        if not a.get("event"):
            by_media.setdefault(a["media_type"], []).append(i)
    written: dict[int, dict] = {}
    common = dict(api_key=A.ANTHROPIC_API_KEY, model=A.CONTENT_MODEL, system_prompt=A.SYSTEM_PROMPT,
                  pillar_briefs=A.PILLAR_BRIEFS, ledger=ledger)
    for media, idxs in by_media.items():
        got = ideas.generate_ideas(len(idxs), calendar_events=[], slots=[assigned[i] for i in idxs], **common)
        by_topic = {g["topic"]: g for g in got}
        for i in idxs:
            if assigned[i]["topic"] in by_topic:
                written[i] = by_topic[assigned[i]["topic"]]
    for i, a in enumerate(assigned):
        if a.get("event"):
            ev = next(e for e in events if e["slug"] == a["event"]["slug"])
            got = ideas.generate_ideas(1, calendar_events=[{**ev, "days_until": 0}], slots=[a], **common)
            if got:
                written[i] = got[0]
                written[i]["calendar_ref"] = a["event"]["slug"]
    missing = [i for i in range(len(slots)) if i not in written]
    if missing:
        log.warning("%d slot(s) came back without an idea; retrying them once.", len(missing))
        for i in missing:
            got = ideas.generate_ideas(1, calendar_events=[], slots=[assigned[i]], **common)
            if got:
                written[i] = got[0]

    for i, s in enumerate(slots):
        idea = written.get(i)
        if not idea:
            raise RuntimeError(f"no idea for {s['date']} {s['media_type']}")
        entries.append({
            "id": f"{s['date']}_{s['network'][:2]}_{s['media_type']}",
            **s, "status": "planned",
            "idea": {k: idea.get(k) for k in ("title", "hook", "brief", "topic", "shape", "hook_style",
                                               "tone", "pillar", "media_type", "calendar_ref", "slug")},
            "event": assigned[i].get("event"),
        })
    cal = {"created": datetime.now(timezone.utc).isoformat(), "start": start.isoformat(),
           "weeks": weeks, "entries": entries}
    save(cal)

    # The ledger records these as used, so the rotation keeps moving after the batch.
    ledger = ideas.record_suggested(ledger, [{**e["idea"], "media_type": e["media_type"]} for e in entries])
    for rec in ledger["ideas"][-len(entries):]:
        rec["status"] = "selected"
    ideas.save_ledger(ledger)
    return cal


# Mouth Notes episodes still to be built, in order (docs/MOUTH_NOTES.md, season 2).
# extend() puts them on Mondays and Thursdays; Wednesday gets a carousel or image and
# Saturday a short reel, both written from the topic rotation.
MN_QUEUE = [
    ("vlp", "Mouth Notes: the HPV vaccine is a virus with nothing inside", "hpv_vaccine"),
    ("quit", "Mouth Notes: your mouth after you quit, the curve", "quitting"),
    ("furry", "Mouth Notes: why does your tongue look furry?", "lookalikes"),
    ("geotongue", "Mouth Notes: why your tongue has a map", "lookalikes"),
    ("biopsy3d", "Mouth Notes: how a biopsy is taken", "biopsy"),
    ("wbc", "Mouth Notes: a white blood cell vs HPV", "hpv_is_common"),
    ("vaping", "Mouth Notes: a year of vaping, what is known and what is not", "tobacco_all_forms"),
    ("saliva", "Mouth Notes: how much spit you make, and why dry mouth matters", "monthly_self_exam"),
    ("multiply", "Mouth Notes: why about 15 times is multiplication, not addition", "tobacco_plus_alcohol"),
]


def extend(start: date, weeks: int) -> int:
    """Append `weeks` weeks at four Instagram posts a week (Ian, 22 Nov 2026), without
    touching existing entries: Mouth Notes Monday and Thursday (MN_QUEUE, then open
    Mouth Notes slots), a carousel or image Wednesday, a short reel Saturday. Wednesday
    and Saturday ideas come from the topic rotation and the idea writer, as plan() does."""
    import ideas
    import oralcheck_agent as A
    import topics

    cal = load()
    have = {e["id"] for e in cal["entries"]}
    ig_days = {e["date"] for e in cal["entries"] if e["network"] == "instagram" and e["status"] != "cut"}
    monday = start - timedelta(days=start.weekday())
    mn_used = {e["idea"].get("scene") for e in cal["entries"] if e["idea"].get("series") == "Mouth Notes"}
    queue = [q for q in MN_QUEUE if q[0] not in mn_used]
    n_mn = sum(1 for e in cal["entries"] if e["idea"].get("series") == "Mouth Notes")
    slots, written_slots = [], []
    for w in range(weeks):
        wk = monday + timedelta(weeks=w)
        for d in (0, 3):
            day = wk + timedelta(days=d)
            if day.isoformat() in ig_days:
                continue
            n_mn += 1
            scene, title, topic = queue.pop(0) if queue else (None, "Mouth Notes: open slot (pick from the idea bank)", None)
            eid = f"{day.isoformat()}_in_mn{n_mn:02d}"
            if eid in have:
                continue
            cal["entries"].append({"id": eid, "date": day.isoformat(), "network": "instagram", "media_type": "reel",
                "when": _at(day, IG_HOUR_CT), "status": "planned",
                "idea": {"title": title, "hook": "", "brief": "Mouth Notes, season 2 (docs/MOUTH_NOTES.md).", "topic": topic,
                         "shape": "mouth_notes", "hook_style": "statement", "tone": "calm", "pillar": "education",
                         "media_type": "reel", "calendar_ref": None, "slug": eid, "series": "Mouth Notes", "scene": scene},
                "notes": ["22 Nov 2026: extend(), four posts a week."]})
        wed = wk + timedelta(days=2)
        sat = wk + timedelta(days=5)
        if wed.isoformat() not in ig_days:
            slots.append({"date": wed.isoformat(), "network": "instagram", "media_type": "carousel" if w % 2 == 0 else "image", "when": _at(wed, IG_HOUR_CT)})
        if sat.isoformat() not in ig_days:
            slots.append({"date": sat.isoformat(), "network": "instagram", "media_type": "reel", "when": _at(sat, IG_HOUR_CT), "short": True})
    ledger = ideas.load_ledger()
    assigned = topics.plan_slots(ledger, [s["media_type"] for s in slots])
    common = dict(api_key=A.ANTHROPIC_API_KEY, model=A.CONTENT_MODEL, system_prompt=A.SYSTEM_PROMPT,
                  pillar_briefs=A.PILLAR_BRIEFS, ledger=ledger)
    got = ideas.generate_ideas(len(assigned), calendar_events=[], slots=assigned, **common)
    by_topic = {g["topic"]: g for g in got}
    added = 0
    for s_, a in zip(slots, assigned):
        idea = by_topic.get(a["topic"])
        eid = f"{s_['date']}_in_{'short' if s_.get('short') else s_['media_type']}"
        if not idea or eid in have:
            continue
        cal["entries"].append({"id": eid, "date": s_["date"], "network": "instagram", "media_type": s_["media_type"], "when": s_["when"],
            "status": "planned", "idea": {k: idea.get(k) for k in ("title", "hook", "brief", "topic", "shape", "hook_style",
                                                                    "tone", "pillar", "media_type", "calendar_ref", "slug")},
            "notes": ["22 Nov 2026: extend(), four posts a week." + (" Short reel (about 12 s)." if s_.get("short") else "")]})
        written_slots.append({**idea, "media_type": s_["media_type"]}); added += 1
    cal["entries"].sort(key=lambda e: e["when"])
    save(cal)
    ledger = ideas.record_suggested(ledger, written_slots)
    for rec in ledger["ideas"][-len(written_slots):]:
        rec["status"] = "selected"
    ideas.save_ledger(ledger)
    return added


def _fix_tag(tag: str) -> str:
    """The writer misspells its most common tag (29 Nov 2026: earlydection, earlyddetection, earldetection)."""
    import re
    return "earlydetection" if re.fullmatch(r"ear\w*det\w*", tag) else tag


def build(only: str | None = None) -> None:
    """Render every planned post. Resumable: built posts are skipped."""
    import os
    os.environ.setdefault("REEL_NO_FALLBACK", "1")   # retry a failed 3D reel, never swap in the classic one
    import oralcheck_agent as A

    cal = load()
    for e in cal["entries"]:
        if only and e["id"] != only:
            continue
        if e["status"] not in ("planned", "redo"):
            continue
        if e["idea"].get("shape") == "mouth_notes":
            continue          # animated episodes are scripted and rendered with anim.py, in a Claude session
        log.info("Building %s: %s", e["id"], e["idea"]["title"])
        idea = dict(e["idea"])
        if e["status"] == "redo" and e.get("review_note"):
            idea["brief"] += ("\n\nThe last version of this post was sent back with this note. "
                              f"Address it: {e['review_note']}")
        try:
            manifest = A._queue_idea(idea)
        except Exception as exc:  # noqa: BLE001
            log.exception("Build failed for %s (%s); it stays planned.", e["id"], exc)
            e["error"] = str(exc)[:300]
            save(cal)
            continue
        src = A.QUEUE_DIR / manifest["id"]
        dst = CAL_DIR / e["id"]
        if dst.exists():
            shutil.rmtree(dst)
        shutil.move(str(src), str(dst))
        e.update(status="built", folder=e["id"], version=(e.get("version") or (1 if e.get("folder") else 0)) + 1, uploaded=False, hook=manifest.get("hook"), caption=manifest.get("caption"),
                 hashtags=[_fix_tag(h) for h in manifest.get("hashtags", [])], files=manifest.get("files", []))
        e.pop("error", None)
        save(cal)
        log.info("Built %s", e["id"])
    studio_sync(quiet=True)


# ---- OralCheck Studio (the posting app on the PC hub, oralcheck-agent/studio/) ----------
STUDIO_HOST = "ianoharris@ianspc"
STUDIO_HOME = "oralcheck-studio"
PHOTO_INBOX = HERE / "assets" / "photos_from_ian" / "studio"   # gitignored with its parent


def studio_sync(quiet: bool = False) -> bool:
    """Copy built media to the Studio, and the photos Ian dropped in back to the Mac.

    Media and photos never go through git (the repo is public). Best effort: the
    PC may be asleep, and a build must not fail over it."""
    import subprocess
    cmds = [
        ["rsync", "-az", "--timeout=30", "--exclude=calendar.json", "--exclude=review/", "--exclude=*__*",
         f"{CAL_DIR}/", f"{STUDIO_HOST}:{STUDIO_HOME}/repo/oralcheck-agent/calendar/"],
        ["rsync", "-az", "--timeout=30", f"{STUDIO_HOST}:{STUDIO_HOME}/photos/", f"{PHOTO_INBOX}/"],
    ]
    PHOTO_INBOX.mkdir(parents=True, exist_ok=True)
    ok = True
    for c in cmds:
        r = subprocess.run(c, capture_output=True, text=True)
        if r.returncode != 0:
            ok = False
            if not quiet:
                log.warning("Studio sync step failed (%s): %s", c[-1], r.stderr.strip()[-300:])
    return ok


def studio_queue(remote: bool = False) -> str:
    """What Ian has asked for in the Studio: redos, answered questions, new photos.
    remote=True reads GitHub's copy (git fetch, no merge), for the session-start hook."""
    import subprocess
    if remote:
        subprocess.run(["git", "fetch", "-q", "origin", "master"], cwd=HERE, capture_output=True, timeout=20)
        r = subprocess.run(["git", "show", "origin/master:oralcheck-agent/calendar/calendar.json"], cwd=HERE,
                           capture_output=True, text=True)
        cal = json.loads(r.stdout) if r.returncode == 0 else load()
    else:
        cal = load()
    out = []
    redo = [e for e in cal["entries"] if e["status"] == "redo"]
    for e in redo:
        out.append(f"REDO  {e['date']}  {e['idea']['title']}\n      note: {e.get('review_note') or '(none)'}")
    for e in cal["entries"]:
        for a in e.get("asks", []):
            if a.get("answer") is not None and not a.get("handled"):
                out.append(f"ANSWER  {e['date']}  {e['idea']['title']}\n      {a['q']} -> {a['answer']}")
            if a.get("kind") == "photo" and a.get("files") and not a.get("handled"):
                out.append(f"PHOTOS  {e['date']}  {e['idea']['title']}\n      {a['q']}: {len(a['files'])} file(s) in "
                           f"{PHOTO_INBOX.relative_to(HERE)}/{e['id']}/")
    return "\n".join(out) if out else "Studio queue is empty."


def _gh(*args: str) -> None:
    import subprocess
    subprocess.run(["gh", *args], check=True, cwd=HERE)


def upload_approved() -> int:
    """Put approved posts' media and manifests on the release CI downloads from.

    Media stays out of git: ten weeks of reels and carousels is ~100 MB, and
    a release keeps it out of every clone's history. Only approved posts go up.
    Asset names are "<entry id>__<file name>".
    """
    import subprocess
    cal = load()
    exists = subprocess.run(["gh", "release", "view", RELEASE], cwd=HERE, capture_output=True).returncode == 0
    if not exists:
        _gh("release", "create", RELEASE, "--title", "Posting calendar, autumn 2026",
            "--notes", "Media for approved calendar posts. Used by .github/workflows/calendar.yml.")
    n = 0
    for e in cal["entries"]:
        if e["status"] != "approved" or e.get("uploaded"):
            continue
        folder = CAL_DIR / e["folder"]
        staged = []
        for f in ["manifest.json", *[x for x in e.get("files", []) if x != "preview.jpg"]]:
            tmp = folder / f"{e['id']}__{f}"
            shutil.copy(folder / f, tmp)
            staged.append(str(tmp))
        try:
            _gh("release", "upload", RELEASE, *staged, "--clobber")
        finally:
            for t in staged:
                Path(t).unlink(missing_ok=True)
        e["uploaded"] = True
        save(cal)
        n += 1
    return n


def _current(e: dict, manifest: dict) -> dict:
    """The manifest with the calendar's caption and hashtags, which are the ones edited last. On 24 Dec 2026 First sip
    went out with its old New Year caption because the edit was made here and the poster read the manifest."""
    return {**manifest, **{k: e[k] for k in ("caption", "hashtags") if e.get(k)}}


def _ensure_media(e: dict) -> Path:
    """The post's folder, downloading it from the release when absent (CI)."""
    folder = CAL_DIR / (e.get("folder") or e["id"])
    if (folder / "manifest.json").exists():
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    _gh("release", "download", RELEASE, "--pattern", f"{e['id']}__*", "--dir", str(folder), "--clobber")
    for f in folder.iterdir():
        if f.name.startswith(e["id"] + "__"):
            f.rename(folder / f.name.split("__", 1)[1])
    return folder


def drip(now: datetime | None = None, dry_run: bool = False) -> list[str]:
    """Schedule approved posts that are due within DRIP_DAYS. Returns their ids."""
    import telegram_review as T

    now = now or datetime.now(timezone.utc)
    cal = load()
    done = []
    for e in cal["entries"]:
        if e["status"] != "approved":
            continue
        if ig_direct() and e["network"] == "instagram":
            continue          # `publish` sends these at their time
        when = datetime.fromisoformat(e["when"])
        if when < now:
            log.warning("%s was approved but its date has passed; leaving it for a decision.", e["id"])
            continue
        if when - now > timedelta(days=DRIP_DAYS):
            continue
        if dry_run:
            log.info("Would schedule %s for %s on %s", e["id"], e["when"], e["network"])
            continue
        # One post that cannot be fetched or scheduled must not stop the rest:
        # on 26 Oct the first approved post's media was missing from the
        # release and the whole run died, so nothing was scheduled at all.
        try:
            folder = _ensure_media(e)
            manifest = _current(e, json.loads((folder / "manifest.json").read_text()))
            media = [folder / f for f in manifest["files"] if f != "preview.jpg"]
            gid = T.post_via_publora(manifest, media, when=when, networks=[e["network"]])
        except Exception as exc:  # noqa: BLE001
            log.error("Could not schedule %s: %s", e["id"], exc)
            T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID,
                 text=f"Could not schedule {e['idea']['title']} ({e['date']}): {exc}")
            continue
        e.update(status="scheduled", publora_id=gid, scheduled_at=now.isoformat())
        save(cal)
        T.record_slot(when)
        done.append(e["id"])
        log.info("Scheduled %s (%s) for %s", e["id"], e["network"], e["when"])
        if e["media_type"] == "reel":
            T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID,
                 text=(f"Reel scheduled for {when.astimezone(CT):%a %d %b, %-I%p} CT: {e['idea']['title']}.\n"
                       "Once it is live, share it to your Story with a link sticker to oralcheck.org."))
    return done


def ig_direct() -> bool:
    import os
    return os.environ.get("IG_DIRECT", "") == "1"


def due_for_instagram(cal: dict, now: datetime) -> tuple[list[dict], list[dict]]:
    """Approved Instagram posts whose time has come: (send now, too late to send)."""
    due, late = [], []
    for e in cal["entries"]:
        if e["network"] != "instagram" or e["status"] != "approved" or e.get("publish_attempts", 0) >= 3:
            continue
        when = datetime.fromisoformat(e["when"])
        if when > now:
            continue
        (late if now - when > timedelta(hours=PUBLISH_LATE_HOURS) else due).append(e)
    return due, late


def _send(e: dict) -> str:
    """Publish one calendar post to Instagram. Returns the Instagram media id."""
    import meta_ig as M
    folder = _ensure_media(e)
    manifest = _current(e, json.loads((folder / "manifest.json").read_text()))
    files = [f for f in manifest["files"] if f != "preview.jpg"]
    caption = M.full_caption(manifest)
    kind = e["media_type"]
    if kind in ("reel", "animated"):
        import telegram_review as T
        url = M.release_url(REPO, RELEASE, f"{e['id']}__{files[0]}")
        return M.post_reel(url, caption, cover=T._extract_cover_frame(folder / files[0]), ai=bool(e.get("ai_label")))
    if kind == "carousel":
        return M.post_carousel([folder / f for f in files], caption)
    return M.post_image(folder / files[0], caption)


def publish(now: datetime | None = None, dry_run: bool = False) -> list[str]:
    """Send approved Instagram posts whose time has come, straight to Meta.
    Instagram's API cannot schedule, so this runs every half hour. A failure
    leaves the post approved and tries again next run, three times at most."""
    import telegram_review as T
    if not ig_direct():
        log.info("IG_DIRECT is off; Instagram still goes through Publora.")
        return []
    now = now or datetime.now(timezone.utc)
    cal = load()
    due, late = due_for_instagram(cal, now)
    for e in late:
        if not e.get("late_warned"):
            log.warning("%s is over %dh late; not sending it.", e["id"], PUBLISH_LATE_HOURS)
            T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID,
                 text=f"Not posted: {e['idea']['title']} was due {e['when']} and is too late to send automatically.")
            e["late_warned"] = True
            save(cal)
    sent = []
    for e in due:
        if dry_run:
            log.info("Would publish %s (%s) now", e["id"], e["media_type"]); continue
        try:
            mid = _send(e)
        except Exception as exc:  # noqa: BLE001
            e["publish_attempts"] = e.get("publish_attempts", 0) + 1
            e["publish_error"] = str(exc)[:500]
            save(cal)
            log.error("Publishing %s failed (attempt %d): %s", e["id"], e["publish_attempts"], exc)
            T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID,
                 text=f"Instagram post failed (attempt {e['publish_attempts']} of 3): {e['idea']['title']}\n{exc}")
            continue
        e.update(status="posted", ig_media_id=mid, posted_at=datetime.now(timezone.utc).isoformat())
        e.pop("publish_error", None)
        save(cal)
        sent.append(e["id"])
        log.info("Posted %s to Instagram (%s)", e["id"], mid)
        if e["media_type"] in ("reel", "animated"):
            T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID,
                 text=(f"Reel is live: {e['idea']['title']}.\n"
                       "Share it to your Story with a link sticker to oralcheck.org."))
            if e.get("pin_comment"):          # Ian, 24 Dec 2026: the comment to pin, in its own message so it copies cleanly
                T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID, text="Paste this as the first comment, then pin it. Reply to anyone who answers in the first hour:")
                T.tg("sendMessage", chat_id=T.TELEGRAM_CHAT_ID, text=e["pin_comment"])
    return sent


REVIEW_DIR = CAL_DIR / "review"


def _review_media(e: dict, out: Path) -> list[dict]:
    """Small review copies of a built post's media. Returns [{type, src, poster?}]."""
    import subprocess
    from PIL import Image

    folder = CAL_DIR / e["folder"]
    # Keyed by version: a rebuilt post must not show its old video (the copy
    # below is skipped when it already exists).
    rel = f"m/{e['id']}/v{e.get('version', 1)}"
    dest = out / rel
    dest.mkdir(parents=True, exist_ok=True)
    items = []
    for n, f in enumerate(x for x in e.get("files", []) if x != "preview.jpg"):
        src = folder / f
        if src.suffix == ".mp4":
            vid, poster = dest / f"{n}.mp4", dest / f"{n}.jpg"
            if not vid.exists():
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", "scale=540:-2",
                                "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k",
                                "-movflags", "+faststart", str(vid)], check=True)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", str(src), "-frames:v", "1",
                                "-vf", "scale=540:-2", str(poster)], check=True)
            items.append({"type": "video", "src": f"{rel}/{n}.mp4", "poster": f"{rel}/{n}.jpg"})
        else:
            img = dest / f"{n}.jpg"
            if not img.exists():
                im = Image.open(src).convert("RGB")
                # 1080 wide, the size Instagram shows: at 540 the page read as
                # blurry on a phone and the slides looked broken (Ian, 26 Oct)
                im.thumbnail((1080, 1350))
                im.save(img, "JPEG", quality=85)
            items.append({"type": "image", "src": f"{rel}/{n}.jpg"})
    return items


def review_page() -> Path:
    """Write calendar/review/: index.html plus review copies of every built post."""
    cal = load()
    out = REVIEW_DIR
    out.mkdir(parents=True, exist_ok=True)
    posts = []
    for e in cal["entries"]:
        when = datetime.fromisoformat(e["when"]).astimezone(CT)
        posts.append({
            "id": e["id"], "date": e["date"], "label": f"{when:%a %-d %b} \u00b7 {when:%-I%p}".replace("AM", "am").replace("PM", "pm"),
            "week": (date.fromisoformat(e["date"]) - timedelta(days=date.fromisoformat(e["date"]).weekday())).isoformat(),
            "network": e["network"], "format": e["media_type"], "title": e["idea"]["title"],
            "hook": e.get("hook") or e["idea"].get("hook", ""), "caption": e.get("caption", ""),
            "hashtags": e.get("hashtags", []), "event": (e.get("event") or {}).get("name"),
            "built": e["status"] not in ("planned",), "v": e.get("version", 1), "media": _review_media(e, out) if e.get("folder") else [],
        })
    template = (HERE / "calendar_review.html").read_text()
    (out / "index.html").write_text(template.replace("/*__POSTS__*/[]", json.dumps(posts, ensure_ascii=False)))
    return out


def apply_decisions(rows: list[dict]) -> dict:
    """Copy review-page decisions ({id, decision, note}) onto the calendar."""
    cal = load()
    by_id = {e["id"]: e for e in cal["entries"]}
    counts: dict[str, int] = {}
    for r in rows:
        e = by_id.get(r.get("id"))
        # Scheduled and posted posts are past review. Re-applying the page's old
        # "approve" to a posted one flipped it back to approved (found 5 Nov
        # 2026 on the 3 Nov image), which could have published it twice.
        if not e or e["status"] in ("scheduled", "posted") or r.get("decision") not in ("approve", "redo", "cut"):
            continue
        if (r.get("v") or 1) != e.get("version", 1):
            continue  # a decision about a version that has since been rebuilt
        e["status"] = {"approve": "approved", "redo": "redo", "cut": "cut"}[r["decision"]]
        e["review_note"] = (r.get("note") or "").strip()
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    save(cal)
    return counts


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--start", required=True); p.add_argument("--weeks", type=int, default=10)
    b = sub.add_parser("build"); b.add_argument("--only")
    d = sub.add_parser("drip"); d.add_argument("--dry-run", action="store_true")
    pu = sub.add_parser("publish"); pu.add_argument("--dry-run", action="store_true")
    sub.add_parser("review")
    sub.add_parser("upload")
    ex = sub.add_parser("extend"); ex.add_argument("--start", required=True); ex.add_argument("--weeks", type=int, default=9)
    sub.add_parser("studio-sync"); q = sub.add_parser("queue"); q.add_argument("--remote", action="store_true")
    args = ap.parse_args()
    if args.cmd == "studio-sync":
        print("synced" if studio_sync() else "sync incomplete (see warnings)"); return
    if args.cmd == "queue":
        print(studio_queue(args.remote)); return
    if args.cmd == "plan":
        cal = plan(date.fromisoformat(args.start), args.weeks)
        for e in cal["entries"]:
            print(f"{e['date']}  {e['network']:9s} {e['media_type']:8s} {e['idea']['title']}")
    elif args.cmd == "build":
        build(args.only)
    elif args.cmd == "review":
        print(review_page())
    elif args.cmd == "upload":
        print(f"uploaded {upload_approved()} post(s)")
    elif args.cmd == "extend":
        print(f"added {extend(date.fromisoformat(args.start), args.weeks)} Wednesday and Saturday post(s)")
    elif args.cmd == "publish":
        print(publish(dry_run=args.dry_run))
    else:
        print(drip(dry_run=args.dry_run))


if __name__ == "__main__":
    sys.exit(main())
