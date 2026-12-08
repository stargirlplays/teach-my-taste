# How it works

The details behind [Unslop My Image Prompt](../README.md): examples, scoring, the taste file, the image models, and credits.

An agent skill that finds and fixes the generic AI tropes in image prompts, scores each prompt (against your taste file if you have one), rewrites it for the model you use, and turns your corrections into new rules.

[![License: MIT](https://img.shields.io/badge/license-MIT-24292f?style=flat)](../LICENSE)
[![Agent skill](https://img.shields.io/badge/agent-skill-24292f?style=flat)](../skill/unslop-my-image-prompt/SKILL.md)

## Before and after

Three example prompts, scored with the skill's rules and no taste file, so each is out of 50 instead of 60. Pass is 35 of 50, with no score below 5.

**Portrait**

Before:
```
Stunning cinematic portrait of a beautiful woman, 8k, masterpiece, ultra detailed, golden hour glow, hand on hip, no blur
```
After:
```
A woman stands by a tall window, photographed from the waist up at eye level. Her left hand rests on the windowsill. She looks out at the street. Daylight from the window lights one side of her face and leaves a soft shadow on the other. She wears a long navy coat with a high collar. Her skin shows natural texture. The wall behind her is plain warm gray.
```
**FAIL 20/50 → PASS 48/50.** Caught: 8k, masterpiece, ultra detailed, hand on hip, no blur, golden hour glow, mood words.

**Product shot**

Before:
```
Luxury perfume bottle product shot, hyperrealistic, octane render, 8k, award-winning, cinematic lighting, vibrant colors
```
After:
```
A clear glass perfume bottle stands centered on a pale oak table, photographed straight on at table height. The bottle is rectangular, with a brushed steel cap and a thin amber liquid inside. Soft window light from the left makes a long shadow to the right and a bright edge on the glass. The background is a plain warm ivory wall.
```
**FAIL 21/50 → PASS 47/50.** Caught: hyperrealistic, octane render, 8k, award-winning, vibrant colors, cinematic lighting.

**Scene**

Before:
```
Breathtaking cyberpunk city at night, neon rain, a lone figure walking, volumetric lighting, highly detailed, epic, no cars
```
After:
```
A narrow street in a rain-soaked city at night, seen from street level. One person in a long dark coat walks away from the camera. The person is small in the middle of the frame. A single red neon sign above a noodle shop lights the wet pavement. Its reflection stretches toward the camera. Steam rises from a vent on the left. The buildings on both sides are dark concrete with small lit windows.
```
**FAIL 22/50 → PASS 47/50.** Caught: cyberpunk city at night, neon rain, a lone figure, highly detailed, volumetric lighting, breathtaking, epic.

These are examples that show the scoring. They are not a recorded run.

A taste file is a markdown document with your palette, light, styling, era and a leave-out list. A target profile holds the wording one image model needs. A slop check flags the choices image models make when a prompt does not decide them. The skill scores a prompt against all three and returns a rewrite ready to paste. When you correct a prompt, it logs the change. The same correction twice becomes a proposed rule. Nothing is written to the taste file until you approve it.

The skill runs on the agent you already use. No API key.

## Install the skill

Copy `skill/unslop-my-image-prompt` into your agent's skills folder. The folder is self-contained.

```bash
git clone https://github.com/stargirlplays/unslop-my-image-prompt.git
```

| Agent | Where the folder goes |
| --- | --- |
| Claude Code | `~/.claude/skills/unslop-my-image-prompt` for every project, or `.claude/skills/unslop-my-image-prompt` in one project |
| Cursor | `.cursor/skills/unslop-my-image-prompt` in your project, or `~/.cursor/skills/unslop-my-image-prompt` for every project |
| Codex | `~/.agents/skills/unslop-my-image-prompt` for every project, or `.agents/skills/unslop-my-image-prompt` in one repo |
| Grok Bot | Send the bot the link to [`skill/unslop-my-image-prompt/SKILL.md`](../skill/unslop-my-image-prompt/SKILL.md) and ask it to save the skill |

Then ask in your own words, for example: "Check this prompt against my taste file for Midjourney." You can also name it directly: `/unslop-my-image-prompt` in Claude Code, `$unslop-my-image-prompt` in Codex.

## Quick start

**Paste a prompt, get a fix.** No setup. Paste any image prompt and ask, for example: "Unslop this image prompt for Midjourney." The skill checks it against the common slop cliches in [COMMON-SLOP.md](COMMON-SLOP.md) and the six slop patterns in [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md), scores it, and returns a rewrite ready to paste.

With no taste file, `taste_fit` is n/a. The other five scores are out of 50, and the pass line is 35 of 50: the usual 42 of 60, scaled down. After the rewrite, the skill offers the taste file template.

**Make it yours (optional):**

1. Copy [`templates/TASTE-TEMPLATE.md`](../templates/TASTE-TEMPLATE.md) and fill in the sections in your own words. Set a `Target:` line if you always write for one model.
2. Put a `PICK-LOG.md` beside it (start from [`templates/PICK-LOG-TEMPLATE.md`](../templates/PICK-LOG-TEMPLATE.md)).
3. Ask your agent to check a prompt against that file. With a taste file, the score is out of 60 and the pass line is 42.

The method is written out in [METHOD.md](METHOD.md):

1. Describe only what a camera captures.
2. One fact per sentence.
3. Leave unwanted things out. Do not name them as negatives.
4. Describe light by its visible effect.
5. Name exact shades.

Craft rules 1 to 3 outrank a target profile. When a vendor's guide suggests mood words, the rewrite still names what a camera sees.

## Slop check

Image models fill gaps with defaults: the same beige luxury room, the same gold hoops, the same hand on the hip. The skill checks every prompt against six patterns in [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md):

1. Default people
2. Default settings
3. Default props
4. Default styling
5. Default finish
6. Fake realism and filler detail

Each pattern has a test, a reason and what to write instead. Three questions catch what the examples miss: would the phrase fit hundreds of other prompts, what job does the detail do, and is it a stock item standing in for an AI default.

The skill also checks the common cliches people paste in by habit, such as "8k", "masterpiece" and "trending on artstation", listed with what to write instead in [COMMON-SLOP.md](COMMON-SLOP.md). Both lists count toward the same score.

Every hit is quoted. Each hit takes 2 points off the `no_defaults` score. Three or more hits fail the prompt. The rewrite replaces each hit with a camera fact from your brief or taste file, not with another stock item. A hit your brief or taste file asks for by name is not counted.

## Detection test

A cliche prompt run through the skill's scoring steps. This is example output, not a recorded run. It does not show the correction loop below.

The example uses the fictional Saltmarsh Paper Co. taste file in [`examples/saltmarsh-taste.md`](../examples/saltmarsh-taste.md) and the `generic` profile. An agent applied the skill steps itself. No API call. The slop hits and the `no_defaults` score were added by applying the updated steps to the same prompt.

**Before**

```
A dreamy luxury lifestyle flatlay of an aesthetic girl morning routine, soft golden hour glow, pastel pink and beige vibes, maybe with a Chanel bag or a latte art heart, no clutter, because it should feel elevated and intentional.
```

**Scores** (agent reasoning)

```
TARGET  Generic

SCORES
  camera_only     2/10  Mood and story words: dreamy, luxury lifestyle, aesthetic, vibes, elevated, intentional
  one_fact        3/10  Stacked facts; "maybe with a Chanel bag or a latte art heart" is either-or
  no_negatives    8/10  One small break: "no clutter"
  light_effect    2/10  "soft golden hour glow" is a label, not a visible effect
  no_defaults     4/10  4 slop hits, so the score is capped at 4 (see below)
  taste_fit       2/10  Pastel pink and beige clash with sea-glass / terracotta / oatmeal; no coastal brief; no plain copy space
  total 21/60, pass line 42: FAIL (below 5: camera_only, one_fact, light_effect, no_defaults, taste_fit)

SLOP HITS
  default people:  "aesthetic girl"
  default settings: "morning routine" flatlay
  default props:   "latte art heart"
  default styling: "Chanel bag" (a label, no design)

RULES BROKEN
  - Craft rule 1: "dreamy", "luxury lifestyle", "aesthetic", "vibes", "elevated", "intentional", "because it should feel" are not camera facts
  - Craft rule 2: stacked facts; either-or ("maybe with a Chanel bag or a latte art heart")
  - Craft rule 3: "no clutter"
  - Craft rule 4 / target: "soft golden hour glow" names a time of day, not the light's effect
  - Craft rule 5: "pastel pink" and "beige" have no exact shade
  - Taste brief: coastal scenes / still lifes, people small or out of frame, plain copy space; this prompt centers a person and a fashion bag
  - Palette: lead is sea-glass green with terracotta and warm oatmeal, not pastel pink / beige
```

**After**

```
A morning table beside a window with a view of the sea, photographed from chest height. A girl sits small at the side of the frame, seen from behind. The top third of the frame is plain warm cream wall for text. A pale oatmeal linen cloth covers the low wooden table. One terracotta ceramic cup sits on the cloth in front of her. A folded sea-glass green napkin rests beside the cup. Overcast morning light is even across the table, with almost no shadow and true colors. Fine film grain is visible in the shadows.
```

Subject change: your prompt centers a girl doing a morning routine. The taste file keeps people small or out of frame, so she stays in the rewrite, small and seen from behind. The Chanel bag and the latte art were slop hits. They are replaced by one terracotta cup and a sea-glass green napkin, the hero object and partner color the taste file asks for.

Slop rescan of the rewrite: no hits.

A second sample prompt (beach wedding backdrop) is in [`examples/sample-prompt.txt`](../examples/sample-prompt.txt).

## The correction loop

1. You correct a prompt or reject an image.
2. The agent appends one row to `PICK-LOG.md` (date, before, after, what was wrong, why).
3. The same correction a second time is marked Candidate and proposed as a rule.
4. The proposal is a diff of the taste file. Nothing is written yet.
5. Only your explicit yes writes the rule. Then the log gets a Promoted row.

- Every proposed rule quotes something you said or changed.
- A reason you did not give is marked *inferred*.
- If a rule already covers the point, the proposal tightens the existing line.
- A correction caused by one model's quirk is written as a rule that starts with that model's name.
- Taste files and pick logs stay on your machine.

A demo correction is in [`examples/sample-correction.md`](../examples/sample-correction.md).

## Targets

Name the image model in your request, or set it once with a `Target:` line in your taste file. The default is `generic`.

| Target | Model | Profile highlights |
| --- | --- | --- |
| `generic` (default) | Any | Plain camera-fact prose, no parameter syntax |
| [`gpt-image`](../targets/gpt-image.md) | GPT Image (ChatGPT, OpenAI API) | Scene, subject, details, constraints. Face, hair and outfit spelled out for people |
| [`nano-banana`](../targets/nano-banana.md) | Nano Banana (Gemini image models) | Short edit instructions: change only X, keep the rest |
| [`firefly`](../targets/firefly.md) | Adobe Firefly | Plain descriptive phrases, no command words, no parameters |
| [`seedream`](../targets/seedream.md) | Seedream (ByteDance) | Natural sentences, not keyword lists. Quoted text |
| [`midjourney`](../targets/midjourney.md) | Midjourney | Short prompt, parameters (`--ar`, `--style raw`, `--sref`) kept last and unchanged |
| [`flux`](../targets/flux.md) | FLUX (Black Forest Labs) | Medium, subject, setting, light, framing. No negative field |
| [`ideogram`](../targets/ideogram.md) | Ideogram | Main idea first, quoted text early, lettering by weight and shape |
| [`grok-imagine`](../targets/grok-imagine.md) | Grok Imagine (xAI) | Prose for one photograph |

Each profile is a markdown file with settings, how the model reads prompts, wording rules, linked vendor sources, and an `Unverified` list. Edit a profile or add a new file to `targets/`, then run `python scripts/sync_skill.py`.

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests check the skill files and the target profiles. They make no network calls.

## Known limits

- The same correction counts as a repeat on a different image or in different words.
- The warm-glow rule (light words like "warm glow" and "warm tungsten" can cast yellow) is a craft note, not a vendor guideline. Midjourney is exempt.
- Some profile lines are marked `[TBD]` in each file's `Unverified` list. Those points are not confirmed against vendor docs.

## Repository map

```
skill/unslop-my-image-prompt/  the agent skill (main product)
targets/               one profile per image model
templates/             blank taste file and blank pick log
examples/              fictional Saltmarsh Paper Co. taste file, sample prompt, sample correction
docs/METHOD.md         the method
docs/SLOP-DEFAULTS.md  the six slop patterns, their tests and fixes
docs/COMMON-SLOP.md    the common slop cliches, and what to write instead
scripts/sync_skill.py  copies targets/, the templates, the method and the slop files into the skill folder
tests/                 checks for the skill files and target profiles
```

## Credits

The file layout borrows ideas, not code, from projects that cover websites and writing, not images:

- [anthropics/skills, frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Apache 2.0): name the subject, audience and job first; treat a field's default tells as a leave-out list; plan first, then review the plan.
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) (MIT): one design system per piece of work, real references, and a finish gate that checks output before it ships.
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT): a thin core file with separate references, a short quick-check list, and scoring 1 to 10 on a few dimensions against a pass line.

The correction loop is adapted from [emilkowalski/skills learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) (MIT, Copyright (c) 2026 Emil Kowalski). That skill turns UI design corrections into rules in DESIGN.md. Taken from it, as ideas and wording patterns, not files:

- the kinds of correction to watch for: an edit, a rejection, a pick between variants, a repeated nudge, and recording where the user landed
- never invent a reason: a guessed reason is marked *inferred* and confirmed first
- propose a rule, then stop, and write only on an explicit yes
- write the rule at the narrowest level that prevents the mistake on a different case
- make an existing rule stricter instead of adding a duplicate
- a hidden comment with the date and the user's words on each written rule

The slop check in [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md) adapts [heydamir/unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (@heydamir), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Taken from it: the idea of naming slop as signs, each with a test, and several default image choices (generic luxury rooms, filler decor, stacked jewelry, glossy nude makeup, sunglasses indoors, floating props, effect pile-ups), reached through an image-prompt adaptation of that project. Changes: the wording is rewritten, the signs are grouped into six patterns, and each pattern feeds a score and a fail rule. That file keeps its credit and stays an adaptation of CC BY 4.0 material. The rest of the repo is MIT.

The name unslop-my-image-prompt nods to the term "unslop" from heydamir/unslop. This is a separate project.

New in this kit: the image-prompt scoring and rewrite, the `no_defaults` score and the three-hit fail rule, the five craft rules, the target profiles, the append-only pick log that proposes a rule only on a repeat, and the taste file template.

The target profiles summarize each vendor's public prompting guide. The sources are linked in each profile file.

## License

MIT. See [LICENSE](../LICENSE). Copyright (c) 2026 Millennium Dream Design. [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md) also carries the CC BY 4.0 credit above.
