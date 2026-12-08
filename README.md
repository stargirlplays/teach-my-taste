# teach-my-taste

An agent skill that scores image prompts against your taste file, rewrites them for the model you use, and turns your corrections into new rules.

[![License: MIT](https://img.shields.io/badge/license-MIT-24292f?style=flat)](LICENSE)
[![Agent skill](https://img.shields.io/badge/agent-skill-24292f?style=flat)](skill/teach-my-taste/SKILL.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-3776AB?style=flat)](https://www.python.org/downloads/)

A taste file is a markdown document with your palette, light, styling, era and a leave-out list. A target profile holds the wording one image model needs. The skill scores a prompt against both and returns a rewrite ready to paste. When you correct a prompt, it logs the change. The same correction twice becomes a proposed rule. Nothing is written to the taste file until you approve it.

The skill runs on the agent you already use. No API key. No tool names. An optional Python CLI is also in this repo if you want the same loop from a terminal.

## Install the skill

Copy `skill/teach-my-taste` into your agent's skills folder. The folder is self-contained.

```bash
git clone https://github.com/stargirlplays/teach-my-taste.git
```

| Agent | Where the folder goes |
| --- | --- |
| Claude Code | `~/.claude/skills/teach-my-taste` for every project, or `.claude/skills/teach-my-taste` in one project |
| Cursor | `.cursor/skills/teach-my-taste` in your project, or `~/.cursor/skills/teach-my-taste` for every project |
| Codex | `~/.agents/skills/teach-my-taste` for every project, or `.agents/skills/teach-my-taste` in one repo |
| Grok Bot | Send the bot the link to [`skill/teach-my-taste/SKILL.md`](skill/teach-my-taste/SKILL.md) and ask it to save the skill |

Then ask in your own words, for example: "Check this prompt against my taste file for Midjourney." You can also name it directly: `/teach-my-taste` in Claude Code, `$teach-my-taste` in Codex.

## Targets

Name the image model in your request, or set it once with a `Target:` line in your taste file. The default is `generic`.

| Target | Model | Profile highlights |
| --- | --- | --- |
| `generic` (default) | Any | Plain camera-fact prose, no parameter syntax |
| [`gpt-image`](targets/gpt-image.md) | GPT Image (ChatGPT, OpenAI API) | Scene, subject, details, constraints. Face, hair and outfit spelled out for people |
| [`nano-banana`](targets/nano-banana.md) | Nano Banana (Gemini image models) | Short edit instructions: change only X, keep the rest |
| [`firefly`](targets/firefly.md) | Adobe Firefly | Plain descriptive phrases, no command words, no parameters |
| [`seedream`](targets/seedream.md) | Seedream (ByteDance) | Natural sentences, not keyword lists. Quoted text |
| [`midjourney`](targets/midjourney.md) | Midjourney | Short prompt, parameters (`--ar`, `--style raw`, `--sref`) kept last and unchanged |
| [`flux`](targets/flux.md) | FLUX (Black Forest Labs) | Medium, subject, setting, light, framing. No negative field |
| [`ideogram`](targets/ideogram.md) | Ideogram | Main idea first, quoted text early, lettering by weight and shape |
| [`grok-imagine`](targets/grok-imagine.md) | Grok Imagine (xAI) | Prose for one photograph |

Each profile is a markdown file with settings, how the model reads prompts, wording rules, linked vendor sources, and an `Unverified` list. Edit a profile or add a new file to `targets/`, then run `python scripts/sync_skill.py`.

## Quick start

1. Copy [`templates/TASTE-TEMPLATE.md`](templates/TASTE-TEMPLATE.md) and fill in the sections in your own words. Set a `Target:` line if you always write for one model.
2. Put a `PICK-LOG.md` beside it (start from [`templates/PICK-LOG-TEMPLATE.md`](templates/PICK-LOG-TEMPLATE.md)).
3. Ask your agent to check a prompt against that file.

The method is written out in [docs/METHOD.md](docs/METHOD.md):

1. Describe only what a camera captures.
2. One fact per sentence.
3. Leave unwanted things out. Do not name them as negatives.
4. Describe light by its visible effect.
5. Name exact shades.

Craft rules 1 to 3 outrank a target profile. When a vendor's guide suggests mood words, the rewrite still names what a camera sees.

## Detection test

A cliche prompt run through the skill's scoring steps. This is a detection test only. It does not show the correction loop below.

This run used the fictional Saltmarsh Paper Co. taste file in [`examples/saltmarsh-taste.md`](examples/saltmarsh-taste.md) and the `generic` profile. An agent applied the skill steps itself. No API call. No CLI.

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
  no_negatives    3/10  "no clutter"
  light_effect    2/10  "soft golden hour glow" is a label, not a visible effect
  taste_fit       2/10  Pastel pink and beige clash with sea-glass / terracotta / oatmeal; no coastal brief; no plain copy space
  total 12/50, pass line 35: FAIL (below 5: camera_only, one_fact, no_negatives, light_effect, taste_fit)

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
A quiet coastal morning table, photographed from chest height. The horizon sits in the lower third. Overcast light fills the room with almost no shadow and true colors. A pale oatmeal linen cloth covers a low wooden table. One terracotta ceramic cup sits on the cloth and casts a soft edge. A folded sea-glass green napkin rests beside it. Warm cream wall fills the top third of the frame. Fine film grain is visible in the shadows.
```

A second sample (beach wedding backdrop) and its offline lint output live in [`examples/sample-prompt.txt`](examples/sample-prompt.txt) and the lint block under Optional: CLI.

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

A demo correction is in [`examples/sample-correction.md`](examples/sample-correction.md).

## Optional: CLI

A Python package in this repo runs the same loop from a terminal. The judge is Grok, through the xAI API. You need Python 3.9+ and an xAI API key from [console.x.ai](https://console.x.ai).

```bash
git clone https://github.com/stargirlplays/teach-my-taste.git
cd teach-my-taste
pip install -e .
export XAI_API_KEY=...
```

You can also run without installing: `python -m tastekit check ...` from the repo folder. The chat model defaults to `grok-4.7`. Change it with `--model` or `TASTEKIT_MODEL`. Point at another OpenAI-compatible server with `--base-url` or `XAI_BASE_URL`.

| Command | What it does |
| --- | --- |
| `init` | Copy the blank taste-file template. Default output is `my-taste.md`. |
| `targets` | List the image models that have a profile. |
| `lint` | Offline checks: negatives, either-or wording, story or reason words, unnamed colors, over-long sentences, the leave-out list, and the target's rules. No API call. |
| `check` | Score a prompt on five dimensions, each out of 10. Pass line 35/50, no dimension below 5. Lists broken rules and returns a rewrite for the target. |
| `learn` | Propose taste-file changes from a correction. Writes the file only with `--apply`. Appends a row to `PICK-LOG.md`. Flags a correction seen twice as a candidate rule. |
| `imagine` | Optional. Make a test image with Grok Imagine from a checked prompt. Use `--raw` to skip the check. |

`lint`, `check` and `learn` take `--target`. `check` exits 0 on a pass and 1 on a fail. Add `--json` for machine-readable output. Add `--dry-run` to print the exact API request and send nothing.

```bash
tastekit init --out my-taste.md
tastekit lint @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md
tastekit check @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md --target midjourney
```

`lint` against [`examples/saltmarsh-taste.md`](examples/saltmarsh-taste.md) on the beach sample (a real run, no API):

```
Target: Generic
48 words, 3 sentences
Local findings:
  - [warm-cast] "golden hour" can cast yellow in some image models; describe the visible effect of the light
  - [negative] "no" in: A dreamy, beautiful beach wedding backdrop with absolutely no people, golden hour glow, and a seagull flying by.
  - [story-or-reason] "feels like" in: The sky is pink and blue and it feels like a magical vibe.
  - [either-or] "maybe" in: Glowing lanterns hang from driftwood signs, maybe with an anchor, because it should remind you of summer.
  - [story-or-reason] "because" in: Glowing lanterns hang from driftwood signs, maybe with an anchor, because it should remind you of summer.
  - [unnamed-shade] "pink" has no exact shade name
  - [leave-out-item] "Seagulls" is on the leave-out list
  - [leave-out-item] "Anchors" is on the leave-out list
  - [leave-out-item] "Driftwood signs" is on the leave-out list
```

`check` and `learn` call the xAI API. They have not been verified against a live key in this repo. Scores from those commands can vary between runs. `lint` and the local checks inside `check` are deterministic.

```bash
tastekit learn --taste my-taste.md --target midjourney \
  --before @before.txt --after @after.txt \
  --note "Starfish again. It reads as a souvenir shop."
# Write the approved diff
tastekit learn --taste my-taste.md --target midjourney --before @before.txt --after @after.txt \
  --note "Starfish again. It reads as a souvenir shop." --apply
```

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests use a mocked API. They need no key and make no network calls.

## Known limits

- Repeat detection is word overlap, so a differently worded correction may not match.
- The warm-glow rule (light words like "warm glow" and "warm tungsten" can cast yellow) is a craft note, not a vendor guideline. Midjourney is exempt.
- Some profile lines are marked `[TBD]` in each file's `Unverified` list. Those points are not confirmed against vendor docs.
- `--aspect-ratio` on the optional `imagine` command is sent as `aspect_ratio`. [TBD: confirm the parameter name against the live API.]
- CLI `check`, `learn` and `imagine` have not been verified against the live xAI API.

## Repository map

```
skill/teach-my-taste/  the agent skill (main product)
targets/               one profile per image model
templates/             blank taste file and blank pick log
examples/              fictional Saltmarsh Paper Co. taste file, sample prompt, sample correction
docs/METHOD.md         the method
tastekit/              optional Python package
scripts/sync_skill.py  copies targets/, the templates and the method into the skill folder
tests/                 unit tests, no API key needed
```

## Credits

The file layout borrows ideas, not code, from projects that cover websites and writing, not images:

- [anthropics/skills, frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Apache 2.0): name the subject, audience and job first; treat a field's default tells as a leave-out list; plan first, then review the plan.
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) (MIT): one design system per piece of work, real references, and a finish gate that checks output before it ships.
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT): a thin core file with separate references, a short quick-check list, and scoring 1 to 10 on a few dimensions against a pass line.

The correction loop (detect, log, propose on a repeat, write only on approval) is adapted from [emilkowalski/skills learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) (MIT, Copyright (c) 2026 Emil Kowalski). That skill is for UI design rules in DESIGN.md. This kit applies the same loop to image-prompt taste files and a pick log. No text was copied.

The target profiles summarize each vendor's public prompting guide. The sources are linked in each profile file.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Millennium Dream Design.
