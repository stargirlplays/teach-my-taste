# teach-my-taste

An agent skill and a command-line tool that check image prompts against your taste file and rewrite them for the image model you use. They also turn your corrections into new rules.

[![License: MIT](https://img.shields.io/badge/license-MIT-24292f?style=flat)](LICENSE)
[![Agent skill](https://img.shields.io/badge/agent-skill-24292f?style=flat)](skill/teach-my-taste/SKILL.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-3776AB?style=flat)](https://www.python.org/downloads/)

A taste file is a markdown document with your palette, light, styling, era and a leave-out list. A target profile holds the wording one image model needs. `check` scores a prompt against both and returns a rewrite that is ready to paste. `learn` turns a correction into a proposed diff for the taste file, and writes nothing until you approve it.

|  | Skill | CLI |
| --- | --- | --- |
| Runs in | Grok Bot, Claude, Cursor, Codex | Your terminal |
| Needs | Nothing beyond the agent | Python 3.9+ and an xAI API key |
| Judge and rewriter | The agent you are talking to | Grok, through the xAI API |
| Free offline check | By eye, from the skill's checklist | `lint` |

## Targets

Pick the image model with `--target`, or set it once with a `Target:` line in your taste file. The default is `generic`. The table is ordered by how widely each model is used, from web traffic and public preference rankings in late 2026.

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
| [`grok-imagine`](targets/grok-imagine.md) | Grok Imagine (xAI) | Prose for one photograph. Used by the optional `imagine` command |

Each profile is a markdown file with settings, how the model reads prompts, wording rules, linked vendor sources, and an `Unverified` list. Edit a profile or add a new file to `targets/`, then run `python scripts/sync_skill.py`.

## Install

### Skill

Copy the `skill/teach-my-taste` folder into your agent's skills folder. The folder is self-contained.

```bash
git clone https://github.com/stargirlplays/teach-my-taste.git
```

| Agent | Where the folder goes |
| --- | --- |
| Claude Code | `~/.claude/skills/teach-my-taste` for every project, or `.claude/skills/teach-my-taste` in one project |
| Cursor | `.cursor/skills/teach-my-taste` in your project |
| Codex | `~/.codex/skills/teach-my-taste` or `~/.agents/skills/teach-my-taste` |
| Grok Bot | Send the bot the link to [`skill/teach-my-taste/SKILL.md`](skill/teach-my-taste/SKILL.md) and ask it to save the skill |

Then ask your agent in your own words, for example: "Check this prompt against my taste file for Midjourney." You can also name it directly: `/teach-my-taste` in Claude Code, `$teach-my-taste` in Codex.

### CLI

```bash
git clone https://github.com/stargirlplays/teach-my-taste.git
cd teach-my-taste
pip install -e .
export XAI_API_KEY=...
```

You can also run commands without installing: `python -m tastekit check ...` from the repo folder. Get an xAI API key at [console.x.ai](https://console.x.ai). The chat model defaults to `grok-4.7`. Change it with `--model` or `TASTEKIT_MODEL`. Point at another OpenAI-compatible server with `--base-url` or `XAI_BASE_URL`.

## Commands

| Command | What it does |
| --- | --- |
| `init` | Copy the blank taste-file template (`templates/TASTE-TEMPLATE.md`). Default output is `my-taste.md`. |
| `targets` | List the image models that have a profile. |
| `lint` | Offline checks: negatives, either-or wording, story or reason words, unnamed colors, over-long sentences, the leave-out list, and the target's rules (warm-glow light words, parameter placement). No API call. |
| `check` | Score a prompt on five dimensions, each out of 10. The pass line is 35/50, and no dimension may be below 5. The target's wording rules count inside `taste_fit`. Lists broken rules and returns a rewrite for the target. |
| `learn` | Propose taste-file changes from a correction. Writes the file only with `--apply`. Appends a row to `PICK-LOG.md`. Flags a correction seen twice as a candidate rule. |
| `imagine` | Optional. Make a test image with Grok Imagine from a checked prompt. Use `--raw` to skip the check. |

`lint`, `check` and `learn` take `--target`. `check` exits 0 on a pass and 1 on a fail. Add `--json` for machine-readable output. Add `--dry-run` to print the exact API request and send nothing.

## Quick start

```bash
# Copy a blank taste file, fill in the sections, and set its Target line
tastekit init --out my-taste.md

# Offline check (no key), using the fictional Saltmarsh Paper Co. taste file
tastekit lint @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md

# Score and rewrite for Midjourney
tastekit check @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md --target midjourney

# Same prompt for GPT Image
tastekit check @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md --target gpt-image
```

### Example

The sample prompt in [`examples/sample-prompt.txt`](examples/sample-prompt.txt):

```
A dreamy, beautiful beach wedding backdrop with absolutely no people, golden hour glow, and a seagull flying by. The sky is pink and blue and it feels like a magical vibe. Glowing lanterns hang from driftwood signs, maybe with an anchor, because it should remind you of summer.
```

`lint` against [`examples/saltmarsh-taste.md`](examples/saltmarsh-taste.md) reports this (a real run, no API):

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

The two `check` blocks below are example output. They were not produced by a live Grok call.

`--target generic`

```
TARGET  Generic

SCORES
  camera_only     3/10  Mood and story words: dreamy, beautiful, magical vibe
  one_fact        4/10  Stacked facts; "maybe with an anchor" is an either-or
  no_negatives    2/10  "no people"
  light_effect    3/10  "golden hour glow" is a label, not a visible effect
  taste_fit       2/10  Seagulls, anchors and driftwood signs are on the leave-out list
  total 14/50, pass line 35: FAIL (below 5: camera_only, one_fact, no_negatives, light_effect, taste_fit)

RULES BROKEN
  - Leave out: Seagulls, Anchors, Driftwood signs
  - Craft rule 1: "dreamy", "beautiful", "magical vibe" and "remind you of summer" are not camera facts
  - Craft rule 3: "no people"
  - target: Describe light by its visible effect. "golden hour glow" names a time of day

REWRITTEN PROMPT
A quiet beach, photographed from chest height. The horizon sits in the lower third. Low sun from the right throws long soft shadows and a pale edge of light on every object. The sky fades from warm cream to pale sea-glass green. An empty stretch of sand fills the top third of the frame. A pale oatmeal linen cloth lies on a low wooden table in the foreground. One small terracotta ceramic bowl sits on the cloth and casts a shadow. Fine film grain is visible in the shadows.
```

`--target midjourney`, with `--ar 3:4 --style raw` added to the end of the sample prompt. The parameters come back unchanged and last:

```
TARGET  Midjourney

REWRITTEN PROMPT
Quiet beach table, linen cloth in pale oatmeal, one terracotta ceramic bowl, sea-glass green water behind, low sun from the right, long soft shadows, fine film grain, empty sky above --ar 3:4 --style raw
```

## How it works

Craft rules are fixed in the kit and scored by `check`. Taste rules live in your file. The target profile sets the wording. The method is written out in [docs/METHOD.md](docs/METHOD.md):

1. Describe only what a camera captures.
2. One fact per sentence.
3. Leave unwanted things out. Do not name them as negatives.
4. Describe light by its visible effect.
5. Name exact shades.

Craft rules 1 to 3 outrank a target profile. When a vendor's guide suggests mood words, the rewrite still names what a camera sees.

`learn` proposes, you approve:

```bash
tastekit learn --taste my-taste.md --target midjourney \
  --before @before.txt --after @after.txt \
  --note "Starfish again. It reads as a souvenir shop."

# Write the approved diff
tastekit learn --taste my-taste.md --target midjourney --before @before.txt --after @after.txt \
  --note "Starfish again. It reads as a souvenir shop." --apply
```

- Every proposed rule quotes something you said or changed.
- A reason you did not give is marked *inferred*.
- If a rule already covers the point, the proposal tightens the existing line.
- A correction caused by one model's quirk is written as a rule that starts with that model's name.
- Without `--apply`, the taste file is not touched. `--dry-run` shows the request and writes nothing, including the log.
- A new correction that matches an earlier one by word overlap is flagged `CANDIDATE RULE: seen 2x`.
- Applied rules get a hidden comment with the date and your words.

A demo correction is in [`examples/sample-correction.md`](examples/sample-correction.md). Copy the example taste file before trying `--apply` on it:

```bash
cp examples/saltmarsh-taste.md /tmp/demo.md
tastekit learn --taste /tmp/demo.md --note @examples/sample-correction.md
```

The skill follows the same steps with no code. It reads your taste file and the target profile, scores by hand, and shows a diff before it writes anything.

Taste files and pick logs stay on your machine. The CLI sends them to the Grok API only when you run `check`, `learn` or `imagine` without `--dry-run`. `.gitignore` already excludes `my-taste.md` and `PICK-LOG.md`.

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests use a mocked API. They need no key and make no network calls.

## Known limits

- Scores can vary between runs. `lint` and the local checks inside `check` are deterministic.
- Repeat detection is word overlap, so a differently worded correction may not match.
- The warm-glow rule (light words like "warm glow" and "warm tungsten" can cast yellow) is a craft note, not a vendor guideline. Midjourney is exempt.
- Some profile lines are marked `[TBD]` in each file's `Unverified` list. Those points are not confirmed against vendor docs.
- `--aspect-ratio` on `imagine` is sent as `aspect_ratio`. [TBD: confirm the parameter name against the live API.]
- `check`, `learn` and `imagine` have not been verified against the live xAI API.

## Repository map

```
skill/teach-my-taste/  the agent skill (SKILL.md plus a references/ folder)
targets/               one profile per image model
tastekit/              Python package
templates/             blank taste file
examples/              fictional Saltmarsh Paper Co. taste file, sample prompt, sample correction
docs/METHOD.md         the method
scripts/sync_skill.py  copies targets/, the template and the method into the skill folder
tests/                 unit tests, no API key needed
```

## Credits

The method for judging images is original. The file layout borrows ideas, not code, from three projects that cover websites and writing, not images:

- [anthropics/skills, frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) (Apache 2.0): name the subject, audience and job first; treat a field's default tells as a leave-out list; plan first, then review the plan.
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) (MIT): one design system per piece of work, real references, and a finish gate that checks output before it ships.
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT): a thin core file with separate references, a short quick-check list, and scoring 1 to 10 on a few dimensions against a pass line.

The target profiles summarize each vendor's public prompting guide. The sources are linked in each profile file.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Millennium Dream Design.
