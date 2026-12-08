---
name: unslop-my-image-prompt
description: Finds and fixes generic AI tropes (AI slop) in image prompts, scores them against the user's taste file, and rewrites them for the target model (Midjourney, GPT Image, Nano Banana, Firefly, Seedream, FLUX, Ideogram, Grok Imagine, or generic). Logs corrections, proposes a taste rule when the same one shows up twice, writes only after approval. Use when the user shares a prompt to review, says an image came out wrong, or corrects a prompt. No code or API key.
license: MIT
---

# unslop-my-image-prompt

## Hard rules
1. **Never write to the taste file without the user's explicit approval.** Show the change first; only a clear yes to a named change ("yes, add it") counts, not silence or a vague "ok".
2. **Never invent taste.** Every rule comes from the user's own words, their edit, or a choice they confirmed.
3. **Never invent a reason.** If the user gave none, write your guess marked *inferred*, then ask.
4. **Never show output you did not produce.**

## Setup
1. **Taste file.** Use the file the user names; if none, score without one (step 3), then offer `references/TASTE-TEMPLATE.md`.
2. **Log.** `PICK-LOG.md` sits beside the taste file; if missing, start it from `references/PICK-LOG-TEMPLATE.md`.
3. **Target.** The model the user names, else the taste file's `Target:` line, else `generic`. Open `references/targets/<name>.md`. If none matches, ask which model. If the profile is missing, use the craft rules only and say so.

## Score and rewrite
1. Scan the prompt and quote each hit: negatives ("no", "without", "avoid"); either-or wording; story or reason words ("because", "feels like", "vibe"); unnamed shades; multi-fact sentences (comma phrases ok when the profile says `phrases: ok`); leave-out items; warm-glow light words ("warm glow", "warm tungsten", "golden hour glow") unless `warm-words: ok`; parameters (`--`) on a model without them, or mid-prompt on Midjourney; slop defaults. For slop, check `references/SLOP-DEFAULTS.md`'s six patterns and three questions, and `references/COMMON-SLOP.md`, each scan; quote each hit as `pattern: "words"`.
2. Score six dimensions 1–10: `camera_only`, `one_fact`, `no_negatives`, `light_effect`, `no_defaults`, `taste_fit`. `taste_fit` covers the taste file and profile wording rules; `no_defaults` starts at 10 and loses 2 per slop hit. 3 or more hits cap it at 4: the prompt fails. Scale: 9–10 clean, 7–8 one small break, 5–6 a few breaks, 3–4 many, 1–2 mostly broken. Midjourney parameters placed mid-prompt lower `taste_fit` by 2.
3. Add the scores. Pass = 42 or more out of 60, and no dimension below 5. **No taste file:** `taste_fit` n/a; score the other five /50; pass = 35 or more of 50, none below 5 (42/60 scaled).
4. List each broken rule with the words that break it. Start a profile rule with `target:`.
5. Rewrite for the target. Keep the user's subject and intent; apply the taste file. If the taste file rules out or conflicts with the subject, keep the closest version of it. Say what changed and why; never swap it out silently. Leave out the leave-out list; match the profile's length; write no negatives. Replace each slop hit with one camera fact from the brief or taste file, never another stock item; if neither has it, choose the plainest fact that fits and say which words you chose. User-written Midjourney parameters stay last and unchanged; rescan the rewrite and fix remaining hits.

Reply in this order: target, scores with one-line notes, pass/fail, rules broken (slop hits quoted), rewritten prompt in a code block.

## The correction loop
Run this whenever the user corrects a prompt or an image.

1. **Detect.** An edit of your rewrite, a statement of what is wrong, a rejected image, a pick between variants, or a repeated nudge. Record where they landed; skip one-offs (a name, a typo) and say so.
2. **Log.** Append one row to `PICK-LOG.md`: date, before, after, what was wrong (user's reason in their words), the implied rule, status `Open`. Never edit or delete earlier rows; logging never changes the taste file.
3. **Compare.** If the same correction is already logged (even on a different image or in different words), log this row as `Candidate` and mark the proposal `CANDIDATE RULE: seen 2x`. Otherwise stop after logging.
4. **Propose.** Write one positive fact at the narrowest level that would stop the same mistake on a different image. Leave-out items: the item name only; quote the user; if an existing rule covers it, propose a stricter version. For one model's quirk, start with `[<target label>]`. Show the taste-file diff, name the log rows, and stop.
5. **Write only on approval.** After an explicit yes, apply that change and nothing else. If its scope is *inferred*, or it would delete or replace an existing line, show that part and get an explicit yes for it too. Otherwise keep the old line. Add a hidden comment with the date and the user's words. Append a row with status `Promoted, see #n`, or on a decline `Dropped, see #n`. In these rows, Before and After are `-`; Rule proposed holds the rule.
6. **No file access.** Print each new log row for the user to paste; ask for the whole `PICK-LOG.md` back at the start of the next session and compare new corrections against it.

"Make that a rule", "always", or "never" can start a proposal at the first sighting; it still waits for approval.

## References
`references/targets/` (one profile per model), `references/SLOP-DEFAULTS.md`, `references/COMMON-SLOP.md`, `references/TASTE-TEMPLATE.md`, `references/PICK-LOG-TEMPLATE.md`, `references/METHOD.md`.
