# teach-my-taste

A self-improving taste kit for image prompts, built on the [xAI Grok API](https://docs.x.ai).

You write your taste down once, in a plain markdown file. The kit checks every image prompt against it, rewrites the prompt so a camera could capture it, and turns each correction you make into a proposed new rule. The file gets better every time you use it.

Made by Millennium Dream Design, a one-person shop that makes AI images and Canva templates. The kit grew out of a real problem: AI image tools keep making the same mistakes, and you keep fixing them by hand.

## What it does

- **Taste file.** A fill-in template with sections for subject and use, palette, light, poses, styling, era, a leave-out list and rule priority.
- **`check`.** Scores a prompt from 1 to 10 on five things (camera only, one fact per sentence, no negatives, light by visible effect, fit to your taste file). Lists the rules it breaks. Returns a rewritten prompt.
- **`learn`.** Takes a correction (the prompt before, the prompt after, or a note on what was wrong) and proposes taste-file changes as a diff. Nothing is written to your taste file until you add `--apply`. If the same correction shows up twice, it is flagged as a candidate rule.
- **`imagine`.** Optional. Makes a test image from the rewritten prompt with the Grok image API.
- **`lint`.** Free and offline. Catches negatives, either-or choices, story words, unnamed colors and anything on your leave-out list, with no API call.

## The method

Four ideas, all in `docs/METHOD.md`:

1. **Describe only what a camera captures.** No story, no mood words, no reasons.
2. **One fact per sentence.** Say each thing once.
3. **Leave unwanted things out, never write negatives.** "No people" puts people in the image. Leave them out instead. Your leave-out list is checked in code, not left to the model.
4. **Describe light by its visible effect.** "Soft shadows, one side of the face brighter" beats "window light".

A fifth idea runs the learning loop: **only your own words change your taste.** The model proposes, you approve, and every rule keeps the words that created it.

## Quick start

You need Python 3.9 or newer and an xAI API key from [console.x.ai](https://console.x.ai).

```bash
git clone https://github.com/stargirlplays/teach-my-taste.git
cd teach-my-taste
pip install -e .          # installs `requests` and the `tastekit` command
export XAI_API_KEY=...    # never commit this

# 1. Try the demo (a made-up shop, Saltmarsh Paper Co.)
tastekit check @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md

# 2. See exactly what would be sent, with no key and no network
tastekit check @examples/sample-prompt.txt --taste examples/saltmarsh-taste.md --dry-run

# 3. Make your own taste file and fill it in
tastekit init --out my-taste.md
tastekit check "your prompt here" --taste my-taste.md
```

You can also run it without installing: `python -m tastekit check ...` from the repo folder.

`check` exits 0 on a pass and 1 on a fail, so you can use it in scripts. Add `--json` for machine-readable output.

### Models

The chat model defaults to `grok-4.7` and the image model to `grok-imagine-image-2.0`, the current recommendations on [docs.x.ai/docs/models](https://docs.x.ai/docs/models) as of December 2026. Change them with `--model` and `--image-model`, or the env vars `TASTEKIT_MODEL` and `TASTEKIT_IMAGE_MODEL`. Point at another OpenAI-compatible server with `--base-url` or `XAI_BASE_URL`.

## How the learn loop works

```
you fix an image prompt  ->  tastekit learn  ->  proposed diff  ->  you read it  ->  --apply
                                   |
                                   +-> PICK-LOG.md gets one row per proposal
```

```bash
# Give it the prompt before and after your fix, plus a note if you have one
tastekit learn --taste my-taste.md \
  --before @before.txt --after @after.txt \
  --note "Starfish again. It reads as a souvenir shop."

# Happy with the diff? Run it again with --apply to write the changes
tastekit learn --taste my-taste.md --note "Starfish again..." --apply
```

What it will and will not do:

- **Only your taste.** Every proposed rule must quote something you said or changed. It does not add rules because they sound like good practice.
- **No made-up reasons.** If you gave no reason, the proposal says the reason is *inferred* so you can confirm or fix it.
- **Narrowest rule that helps.** A rule should stop the mistake on a different image, not just this one.
- **Stricter, not duplicated.** If a rule already covers it, the proposal tightens the old rule rather than adding a second one.
- **Propose, then stop.** Without `--apply`, your taste file is not touched. `--dry-run` shows the request and writes nothing at all, not even the log.
- **Repeats become rules.** The log is a markdown table. If a new correction matches an earlier one by word overlap, the proposal is flagged `CANDIDATE RULE: seen 2x`. Two strikes is the signal that a note should become a rule.
- **Every rule keeps its receipt.** Applied rules get a hidden comment with the date and your words, so you can see later where a rule came from.

Try it on the demo copy so you don't change the example: `cp examples/saltmarsh-taste.md /tmp/demo.md`, then `tastekit learn --taste /tmp/demo.md --note @examples/sample-correction.md`.

## Files

```
tastekit/        the Python package (check, learn, imagine, lint)
templates/       TASTE-TEMPLATE.md, the blank taste file
examples/        a made-up taste file, pick log, sample prompt and correction
docs/METHOD.md   the method in plain English
tests/           unit tests, no API key needed
```

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests use a mocked API. They need no key and make no network calls.

## Privacy

Your taste file and pick log are plain files on your machine. They are sent to the Grok API only when you run `check`, `learn` or `imagine` without `--dry-run`. The `.gitignore` keeps `my-taste.md` and `PICK-LOG.md` out of git. Keep your real taste file private if it holds your shop's competitive edge, and share the method instead.

## Known limits

- The score comes from a language model, so it can vary between runs. The local checks (negatives, leave-out list, either-or, long sentences) run in code and do not vary.
- Repeat detection is word overlap, not understanding. It misses a correction worded very differently.
- `--aspect-ratio` on `imagine` is passed through as `aspect_ratio`. [TBD: confirm the parameter name against the live API.]
- `imagine` has not been run against the live image API in this repo's test suite.

## Credits

The method for judging images is original. The file layout borrows ideas from three open projects that cover websites and writing, not images:

- [anthropics/skills, frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design): name the subject, audience and job first; treat a field's default "tells" as a list to avoid rather than a rule; plan first, then review the plan.
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill): one design system per piece of work, real references over invented ones, and a finish gate that checks output before it ships.
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT): a thin core file with separate references, a short quick-check list, and scoring 1 to 10 on a few dimensions against a pass line.

## License

MIT. See `LICENSE`. Copyright (c) 2026 Millennium Dream Design.
