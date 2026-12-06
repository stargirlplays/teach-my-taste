# The method

teach-my-taste rests on one claim: **taste you only say out loud gets lost, and taste you write as checkable rules compounds.**

## 1. Start with the brief

Every taste file begins with section 0: what you make, who it is for, and where it is used. A prompt that fits the use (copy space for a template backdrop, a clear hero for a listing) beats a prettier prompt that doesn't.

## 2. Write prompts a photographer could shoot

Five craft rules are built into the kit. They are fixed, and `check` scores against them.

| Rule | Why it works |
| --- | --- |
| Describe only what a camera captures | Image models draw nouns. Story and mood words give them nothing to draw. |
| One fact per sentence, each said once | Repeated or stacked facts get over-weighted or mixed together. |
| Leave unwanted things out, never write negatives | Naming a thing, even to ban it, puts it in the prompt. |
| Describe light by its visible effect | "Soft shadows, one side brighter" is something you can see. "Studio lighting" is a label. |
| Name exact shades | Image tools mute colors, so "pink" often comes back salmon. |

## 3. Split rules into two kinds

- **Craft rules** are the same for everyone. They live in the kit.
- **Taste rules** are yours. They live in your taste file: palette, light stories, poses, styling, era, and the leave-out list.

Taste rules win over the kit's defaults on taste. Craft rules 1 to 3 always apply. The brief for the image beats both. This order is written in section 8 of the taste file so you can change it.

## 4. Check in code where you can

A sentence in a long file gets skipped. A check that runs every time does not. So `lint` finds, with no model: negative words, either-or choices, story and reason words, unnamed colors, over-long sentences, and anything on your leave-out list. `check` adds those findings to the model's request as facts, then runs the same checks on the rewrite and warns if it still breaks them.

## 5. Learn from corrections

A correction is taste the system did not have. The `learn` command turns it into a rule, under these constraints:

1. Every rule traces to your words or your edit.
2. A reason you did not give is marked *inferred* until you confirm it.
3. The rule is written at the level that would have prevented the mistake on a different image.
4. If an existing rule already covers it, the old rule gets stricter instead of a duplicate being added.
5. The proposal is a diff. You approve it with `--apply`.
6. A correction seen twice is flagged as a candidate rule.

## 6. Keep the file short

When a new rule replaces an old one on the same point, delete the old line. A taste file that only grows becomes a file the model skims.
