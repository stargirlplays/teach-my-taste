---
name: teach-my-taste
description: Checks and rewrites text-to-image prompts against the user's own taste file, written for a named image model (Midjourney, GPT Image, Nano Banana, Firefly, Seedream, FLUX, Ideogram, Grok Imagine, or generic). Also turns the user's corrections into proposed taste-file rules. Use when the user shares an image prompt to review or improve, says an image came out wrong, corrects a prompt, or asks to build or update their taste file. Needs no code and no API key.
license: MIT
---

# teach-my-taste

Two jobs: `check` a prompt, and `learn` from a correction. The user's taste file holds the rules. A target profile holds the wording the image model needs.

## Setup
1. **Taste file.** Ask for the user's markdown taste file. If they have none, offer `references/TASTE-TEMPLATE.md` and help them fill it in with their own words. Never invent taste.
2. **Target model.** Use the model the user names. Otherwise use the `Target:` line in the taste file. Otherwise use `generic`. Open `references/targets/<name>.md`. If the name has no file, list the files in `references/targets/` and ask.
3. Open `references/METHOD.md` only when a craft rule is unclear.

## Check
1. Scan the prompt for these, quoting each hit:
   - negatives ("no", "without", "avoid"), either-or wording, story or reason words ("because", "feels like", "vibe")
   - color words with no exact shade, sentences with more than one fact (comma-separated phrases are normal when the profile says `phrases: ok`)
   - anything on the taste file's leave-out list
   - warm-glow light wording ("warm glow", "warm tungsten", "golden hour glow"), unless the profile says `warm-words: ok`
   - parameters (words starting with `--`) in a model that has none, or in the middle of a Midjourney prompt
2. Score five dimensions from 1 to 10: `camera_only`, `one_fact`, `no_negatives`, `light_effect`, `taste_fit`. `taste_fit` covers the taste file and the target profile's wording rules.
3. Add the five scores yourself. Pass means 35 or more out of 50 and no dimension below 5.
4. List each broken rule with the words in the prompt that break it. Start a profile rule with `target:`.
5. Write the rewrite for the target. Keep the user's subject and intent, apply the taste file, leave out everything on the leave-out list, use the profile's length, and write no negatives. Midjourney parameters the user wrote stay unchanged, in order, at the very end. Scan the rewrite with step 1 and fix what it still trips.

Reply in this order: target, scores with a one-line note each, pass or fail, rules broken, rewritten prompt. Put the rewrite in a code block so it pastes cleanly.

## Learn
Input: a prompt before and after the user's fix, a note on what was wrong, or both.
1. Find what the user removed, added or changed.
2. Write each proposed rule as one positive fact at the narrowest level that would stop the same mistake on a different image. For a leave-out item, write the item name only.
3. If an existing rule already covers it, propose a stricter version of that rule. Do not add a duplicate.
4. Quote the user's words for every proposal. If they gave no reason, write your guess and mark it *inferred*, and ask them to confirm.
5. Skip one-offs (this image's subject, a typo) and say why.
6. If the cause is one model's quirk, start the rule with `[<target label>]`.
7. Read `PICK-LOG.md` beside the taste file. If the same correction is already there, mark the proposal `CANDIDATE RULE: seen 2x`.
8. Show a diff of the taste file and stop. Write nothing until the user approves each change.
9. After approval, apply the edit and append a row to `PICK-LOG.md`. When a new rule replaces an old one on the same point, delete the old line.

## References
- `references/targets/` holds one profile per image model: how it reads prompts, wording rules, sources.
- `references/TASTE-TEMPLATE.md` is the blank taste file.
- `references/METHOD.md` explains the craft rules.
