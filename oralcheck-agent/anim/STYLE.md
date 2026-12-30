# OralCheck animation house style

Animated reels for Instagram, 1080 x 1920, 30 fps, 25 to 40 seconds. Started
26 Oct 2026 after Ian's note that animation gets views (his 3D skull reel,
immersive if not very accurate, doubled his average reel views) and that reels
drive site traffic. Two samples set the style: `gauze.html` (2D) and
`zoom.html` (3D). `anim.py` voices, renders and mixes them.

## Rules from Ian, 23 Dec 2026 (these win over anything below)

- **No more illustrated reels.** The drawn plates and flat animations are
  retired for new work. New reels are photoreal (`photoreal/kit.py`): our own
  Blender blueprint for the anatomy, an image model for the look, Kling only
  where something has to transform, free camera moves for the rest.
- **Keep the feed varied.** Ian, 25 Dec, on what he meant by "a new angle": "i
  dont want every reel on my account to be a picture of a tongue or something
  else". So look at the last few covers and do not repeat the main object or the
  place. It is not a ban on returning to a topic that works, with a fresh picture.
- **More engaging, a touch more clickbait, never false.** The hook opens a
  question people need answered ("There's one white spot you can't scrape
  off"), the video answers it, and the source supports it as worded.
- **Something happens on every line.** The picture acts out the words.
- **Real sound effects** (`~/oralcheck-sfx`, public domain), under the voice.
- **Sound from now on** (Ian, 30 Dec): real recordings and music from Openverse,
  and the earshot repo (github.com/Leonxlnx/earshot) to make missing effects and
  to listen back to the mix. Prefer CC0; open each sound's source page to check
  the licence, and credit it in the caption when the licence asks. Music stays
  faint under the voice. Set up 30 Dec: `earshot` is a command on the Mac, with the
  `earshot` and `real-sound` skills. Files go in `~/oralcheck-sfx/reels` with a line
  in SOURCES.txt; load them with `real()` in `photoreal/kit.py`, music with `bed=`.
  `gums.py` (`sound2`, `bed`, `remix`) is the example. Read the licence on the
  sound's own page: earshot's first music pick there had been deleted.
- **End on the tap:** our Instagram page, a tap on the link, the site opening.
  **Mix the grid** (Ian, 24 Dec): the posts shown on the phone must be varied,
  not all tongues. Change `photoreal/ui/profile.html` before the next reel.
- **Topics people already care about** (Ian, 24 Dec): current events, things
  older people think about, then loop back to the mouth. Pitch a numbered list,
  let him pick, and record the picks and passes so later pitches get closer.
- **Get people talking** (Ian, 24 Dec): end on one easy question with a side to
  take ("Would you still take it?"). Myth-busters ask "Which myth should we
  check next?" Pin our own first comment and reply to everyone in the first
  hour. No "comment YES" bait, never ask for symptoms, and never word a
  question so it nudges anyone off a prescribed drug.
- **Myth-busters** (Ian, 24 Dec): 45 to 60 seconds, calm and declaratory, warns
  people off these videos, a little dry humor. Blur the account name, go after
  the claim. Mostly mouth claims. Show the study passage, then answer the best
  counterargument.
- **Voices** (Ian, 27 Dec): Daniel for stories and myth-busters, the house voice
  on Thursdays. Daniel (ElevenLabs v4 on
  fal, stability .35), a British narrator with a nature-documentary feel: warm,
  slow, some wonder, dry when it is funny. A style, never a clone of a real
  person. He found Kokoro George robotic and flat. Odd words go in `SAY` in
  `photoreal/kit.py`, in IPA. Ian caught "ozemPIC"; it is o-ZEM-pik.
- **Two videos a week**, Thursday and Saturday, 10am Central. Every reel gets a
  `pin` in `photoreal/register.py`: the comment Telegram sends Ian to pin.
- **If a line names an action, film the action** (Ian, 24 Dec: the shaken
  still of a brush was "horrible, its not actually brushing"). Brushing,
  wiping, pouring and the like get a Kling clip. Free moves are for looking.
- **The phone is a 3D model at iPhone size** (`blender/phone/phone.py`), with
  real iPhone screens (`photoreal/ui/shoot.py`). Reuse it; it costs nothing.
- **Label it.** "AI illustration", small, top left corner, and Meta's own AI
  label (`ai_label` in the calendar).
- **Live captions on every reel** (Ian, 25 Dec). DM Serif Display in warm white,
  each word rising in as it is said. Stressed words change font: heavy Source
  Sans 3 in a brand colour, one to three a line. `render()` does all of this.
- **Highlights use the brand colours, nothing else.** Coral `#e8634a` for the
  danger or the number that matters; teal for the thing to do (`#4fb3b6` on dark,
  `#0d7377` on white). Boxes, rings, marker swipes, needles, glows: same two.
- **Keep Blender shots moving** (Ian, 25 Dec). The camera never parks and
  something in the scene acts: teeth fall, a lid slides, bottles land, the phone
  keeps turning. Blender is free, so spend the motion there first.
- **Budget: $20 of fal a month** (Ian, 25 Dec), all of it, voices included.
  Saturday, the big one: up to **$3.25** (4 stills, 3 Kling clips, a Daniel read).
  Thursday, the light one: up to **$1** (2 stills, 1 clip, the rest Blender and
  pictures we already own, house voice). Four of each is $17, which leaves $3 for
  redos and a fifth weekend. `photoreal/gen.py` refuses a call that would pass
  the month, or the reel's own limit. Log voices in `photoreal/spend.log` too.

## Ideas first

An animation is only as good as its question. Before building one:

- **Read what has already been posted** (`ideas.json`, `used_topics.json`,
  `calendar/calendar.json`). The feed has run the stadium comparison, the
  two-week sore, survival by stage, HPV vs tobacco, what the dentist checks
  and the self-exam walkthrough. A new reel needs a new angle, not a re-skin.
- **Lead with a question people already half-wonder** ("why does my dentist
  grab my tongue?"), a what-if, a zoom, a ranking or a guess. The first line
  is the hook and the subject is already moving on frame 0.
- **Every claim has a checked source** and the source is on screen. Facts come
  from `topics.py` or `src/lib/seerStats.ts`, or a primary source checked on
  the day (NIDCR, ACS, CDC, NCI). Never more specific than the source: ACS
  says "almost all" are squamous cell, so the reel says "almost all", not
  "9 in 10".

## The look

| | |
|---|---|
| Ground | warm paper `#f5f3f0`, never pure white or black |
| Subject | teal `#0d7377`; only the thing being talked about is teal |
| Accent | coral `#e8634a`, at most one beat per reel, for the thing that matters |
| Context | clay: ivory bone, white teeth, pale pink-white soft tissue, matte |
| Type | DM Serif Display for titles, labels and numbers; Source Sans 3 in sentence case for captions and everything small. No monospace, no uppercase tracking (Ian, 26 Oct: the mono chrome looked "so claude code") |
| Faces | none. No skin, no eyes: realism with a face is what read as uncanny |

**2D** uses the illustrated plates (`reel2d/plate_*.svg`). Movement in a flat
drawing comes from the camera (the SVG viewBox) and from 2.5D tricks: a copy
of a part laid behind it and shifted becomes its side wall when it turns.

**3D** uses three.js with clay materials, soft ambient occlusion, a
transparent background over the paper, and teal for the subject. Two worlds
can cross-fade (the jaw model, then a cell-scale block), which is what makes
a powers-of-ten zoom feel continuous.

## The frame (`house.css`, `house.js`)

The brand mark at the top left (no step counter, no rule, no eyebrow), the
stage band (y 230 to 1230), a **readout** in serif for the number that carries
the idea (field of view, a step), word-synced captions at y 1270, a slim
progress line, the source and licence line, and the end card with the address.
A label (a teal sentence-case line over a serif title) with a solid dot and a
thin leader line marks the subject. Scenes draw only the stage. The calendar
reels (`reel2d/scene.html`) use the same frame.

## The first three seconds

**Updated 30 Nov 2026 (Ian, from the 29 Nov reach audit):** during the hook the
picture fills the whole screen (`cleanOpen` in `house.js`) with nothing else on it:
no brand mark, series tag, progress line, footer or sources. When the hook ends the
picture settles into its band and the frame fades in. Sources sit in the caption and
on the end card, never on the running frame. The hook is at most eight words, in the
viewer's own words ("Stick out your tongue. See a white coat?"); the answer is held
for the end; the picture changes every 1 to 2 seconds; every video gives a reason to
send it, usually out loud ("Send this to the friend who vapes").

Added 20 Nov 2026 after the Instagram audit (`docs/audits/2026-11-20-instagram-growth.md`):
reels were losing about 80% of viewers inside three seconds, and their first
frame was a still plate under a mostly grey caption.

- **The hook is on screen in full at frame 0**, large (DM Serif, 82 to 112 px by
  length), centred over the caption band, with the word being spoken in teal
  (`#hook` in `house.css` and `reel2d/scene.html`). Captions take over when the
  first line ends.
- **The stage is moving at frame 0.** Illustrated reels open close in on a part
  of the plate chosen from the hook's own text and pull back over 1.6 s; nothing
  turns teal for it. Animated scenes start part-drawn, never empty.
- **No two reels in a row open on the same picture.** The script writer no
  longer opens on the whole-mouth overview.
- **The first line is the claim, not the topic.** "No pain, no problem" had the
  best skip rate (66%); topic sentences ran 82 to 86%.
- **No people.** No faces, and no hands (Ian, 20 Nov).

## Formats (samples, 20 Nov 2026)

Ian found the reels "all look the same" and chose four formats to test under
one named series (working name "Mouth Notes", `anim.SERIES`, shown top right
with the format and episode). Tone: calm with a little wit, no scare tactics.

| Format | Scene | Shape |
|---|---|---|
| Guess, then reveal | `quiz.html` | three pictured options, a 3-second countdown asking for a letter in the comments, the answer takes the coral beat |
| Levels | `levels.html` | items climb a ladder, each with its figure as a range on a log scale, so overlapping ranges look overlapping |
| How it works | `hpvclear.html` | one mechanism, from the mouth down to cells and back; cells and virus are an illustration, words not counts on the readout |
| Read it (silent) | `silent.html` | no voice; big type down a flow line, a small drawing per card, music and the cut sounds only (`anim.build_silent`) |

Quiz pictures are plate stills (`reel2d.still`) saved in `anim/q/`.

## Motion

- Ease out (quartic). No bounce, no spin for its own sake.
- Nothing holds still for more than about a second; the camera always drifts.
  (The 21 Sept reel review found scenes freezing for 5 s, a likely cause of
  the 83.7% skip rate.)
- One idea per line, one move per line. A cut gets the soft "glide" sound; the
  end card gets the low tone; labels get the tap.
- Numbers count, scales move on a log scale, labels hold one side per line.

## Honesty on screen

- Drawings of signs carry "Illustration for education, not a real case. Not
  reviewed by a clinician." (`foot` / `foot_on` in the script).
- Cell-scale scenes are illustrations: the credit says the number of cells is
  not to scale. Cells carry dark edges so each one reads as its own shape.
- A 2D turn shows its side face only on the trailing side (clip it), never as
  a second outline behind; a 3D jaw that opens must split the gum mesh at the
  bite, or the upper gum swings down and reads as a second tongue.
- The plates and the jaw model are CC BY-SA, so the licence line is always on.

## Making a new one

1. Pick the question; check the facts; write 5 or 6 lines of at most about 14
   words each in `anim.SCRIPTS`, each with a `key` and an `eyebrow`.
2. Write `anim/<name>.html`: import `house.js`, draw the stage in
   `window.render(t)` keyed to the shot start times, end with `frame(t)`.
3. Preview silently with fake timings before spending on voice, then
   `python anim.py <name> out.mp4`.
