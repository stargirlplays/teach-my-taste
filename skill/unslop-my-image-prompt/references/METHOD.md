# The method

A taste file is a set of checkable rules. Scoring a prompt means testing it against those rules and the image model's wording profile. Learning means turning your corrections into new rules, one approved change at a time.

## 1. Start with the brief

Every taste file begins with section 0: what you make, who it is for, and where it is used. `taste_fit` includes whether the prompt serves that use, such as copy space for a template backdrop or a clear hero for a listing.

## 2. Write prompts a photographer could shoot

Five craft rules apply to every prompt.

| Rule | Why it works |
| --- | --- |
| Describe only what a camera captures | Image models draw nouns. Story and mood words give them nothing to draw. |
| One fact per sentence, each said once | Repeated or stacked facts get over-weighted or mixed together. |
| Leave unwanted things out, never write negatives | Naming a thing, even to ban it, puts it in the prompt. |
| Describe light by its visible effect | "Soft shadows, one side brighter" is something you can see. "Studio lighting" is a label. |
| Name exact shades | Image tools mute colors, so "pink" often comes back salmon. |

## 3. Split rules into two kinds

- **Craft rules** are the same for everyone. They live in this method.
- **Taste rules** are yours. They live in your taste file: palette, light stories, poses, styling, era, and the leave-out list.

Taste rules win over the craft defaults on taste. Craft rules 1 to 3 always apply. The brief for the image beats both. This order is written in section 8 of the taste file so you can change it.

## 4. Check by rule where you can

Most breaks are visible by scanning for them: negative words, either-or choices, story and reason words, color names with no exact shade, sentences with more than one fact, and anything on your leave-out list. Scan first, quote each hit, then score.

Slop defaults are checked the same way, against the six patterns in [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md). Each hit lowers the `no_defaults` score. Three or more hits fail the prompt. The rewrite swaps each hit for a camera fact, never for another stock item.

## 5. Score on one scale

Every score uses the same scale, so two agents land on the same number.

| Score | Meaning |
| --- | --- |
| 9–10 | Clean. No break in this dimension. |
| 7–8 | One small break. |
| 5–6 | A few breaks. |
| 3–4 | Many breaks. |
| 1–2 | Mostly broken. The dimension is missing or wrong throughout. |

- `no_defaults` keeps its own rule: start at 10, lose 2 per slop hit, and 3 or more hits cap it at 4.
- Midjourney parameters placed mid-prompt lower `taste_fit` by 2, once, however many parameters there are.
- Pass = 42 or more out of 60, and no dimension below 5.
- With no taste file, `taste_fit` is n/a. Score the other five out of 50. Pass = 35 or more of 50, and no dimension below 5. That is 42 of 60, scaled down. A broken profile wording rule is still listed, but not scored.

## 6. Keep the user's subject

The rewrite keeps the user's subject and intent. If the taste file rules out or conflicts with the subject, keep the closest version of that subject that the taste file allows, and tell the user what changed and why. Never swap the subject out silently. Example: the user asks for a girl doing a morning routine, and the taste file keeps people small or out of frame. Keep the morning-routine table, make the girl small or seen from behind, and say so.

## 7. Learn from corrections

When you fix a prompt or reject an image, that fix is a rule the kit should know. The loop:

1. **Detect.** You edit a prompt, reject an image, pick one variant over another, or nudge the same thing more than once.
2. **Log.** Each correction becomes one new row in `PICK-LOG.md`: date, before, after, what was wrong, and why. The log is append-only.
3. **Repeat.** The same correction a second time is marked Candidate and surfaced as a proposed rule.
4. **Propose.** The proposal is a diff of the taste file. Nothing is written yet.
5. **Approve.** Only your explicit yes writes the rule. Then the log gets a Promoted row.

If the proposal's scope is *inferred*, or writing it would delete or replace an existing line, that part needs its own explicit yes. Otherwise the old line stays.

Constraints on every proposed rule:

- It traces to your words or your edit.
- A reason you did not give is marked *inferred* until you confirm it.
- It sits at the narrowest level that would have prevented the mistake on a different image.
- If an existing rule already covers the point, the old rule gets stricter. No duplicate is added.

## 8. Keep the file short

When a new rule replaces an old one on the same point, the old line goes only if the user gives an explicit yes to removing it. Show the line that would go. If the user does not confirm, keep it. A taste file that only grows is one the model may skim.

## 9. Write for the model that will read it

Taste is yours and stays the same across models. Wording is not. Each image model reads prompts a little differently, so each has a profile in `targets/`: how it reads a prompt, wording rules, and the vendor docs the rules come from.

- Scoring counts the profile's wording rules inside `taste_fit`. The rewrite is ready to paste into that model.
- Craft rules 1 to 3 outrank a profile. If a vendor suggests mood words, the rewrite still names what a camera sees.
- Midjourney parameters (`--ar`, `--style raw`, `--sref`) are never reworded. They stay unchanged, at the end.
- Set the model by naming it in the request, or once in the taste file with a `Target:` line. The default is `generic`.
- A profile marks anything it could not verify as `[TBD]`.
