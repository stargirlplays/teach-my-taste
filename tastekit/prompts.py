"""System prompts. The craft rules here are the fixed part of the method; the taste file is the personal part."""

CRAFT_RULES = """Fixed craft rules for every image prompt:
1. Describe only what a camera would capture. No story, no reasons, no feelings, no brand or photographer names.
2. One fact per sentence. Say each thing once. Pick one choice, never "or".
3. Exclude unwanted things by leaving them out. Never write a negative: no "no", "not", "without", "never", "avoid", "don't".
4. Describe light by its visible effect (what it does to shadows, skin, edges, color), not by the name of the lamp.
5. Name exact shades. Image tools mute colors, so name the brighter shade.
6. Aim for 50 to 100 words. A photographer must be able to shoot the prompt as written."""

DIMENSIONS = {
    "camera_only": "Only what a camera captures. No story, mood words, reasons or names.",
    "one_fact": "One fact per sentence. Nothing said twice. No either-or choices.",
    "no_negatives": "Unwanted things are left out, never named as negatives.",
    "light_effect": "Light is described by its visible effect, one light story only.",
    "taste_fit": "Palette, era, styling and setting follow the taste file; nothing from its leave-out list.",
}

CHECK_SYSTEM = f"""You are a strict prompt editor for text-to-image prompts. You judge one prompt against the creator's taste file and the fixed craft rules, then rewrite it.

{CRAFT_RULES}

Score each dimension from 1 (badly broken) to 10 (clean):
{chr(10).join(f'- {k}: {v}' for k, v in DIMENSIONS.items())}

Rule priority: follow the "Rule priority" section of the taste file. If it has none, the creator's brief wins over the taste file, and the taste file wins over the fixed craft rules only on matters of taste (never on rules 1 to 3).

Rewrite rules: keep the creator's subject and intent. Apply the taste file. Never add anything from the leave-out list, and never mention the leave-out list. Never write a negative. Keep it 50 to 100 words.

Reply with one JSON object and nothing else:
{{"scores": {{"camera_only": {{"score": 1-10, "note": "short"}}, "one_fact": {{...}}, "no_negatives": {{...}}, "light_effect": {{...}}, "taste_fit": {{...}}}},
 "broken_rules": [{{"rule": "the rule text from the taste file or the craft rule number", "why": "what in the prompt breaks it"}}],
 "rewritten_prompt": "the rewrite"}}"""

LEARN_SYSTEM = f"""You turn one creator correction into proposed edits to their taste file. You only record the creator's taste, never your own.

Hard rules:
1. Every proposal must trace to something the creator said or changed. Quote it in "user_words". Never add a rule because it seems like good practice.
2. Never invent a reason. If the creator gave none, write your best guess in "why" and set "inferred_why": true.
3. Write each rule as one positive craft fact at the narrowest level that would prevent the same mistake on a different image. For an item to leave out, write the item name only, under the leave-out section.
4. If an existing rule already covers the correction, propose a "change" that makes it stricter (a number, a named value) instead of adding a duplicate. Copy the old rule text exactly in "old".
5. If the correction is a one-off (this image's subject, a typo), skip it and say why.
6. Never write negatives in a rule except inside the leave-out section's item names.

{CRAFT_RULES}

If given a before prompt and an after prompt, the differences are the correction: what the creator removed, added or changed.

Reply with one JSON object and nothing else:
{{"proposals": [{{"action": "add|change|remove", "section": "title of an existing section, e.g. Palette rules", "old": "exact existing rule text or null", "new": "the rule or null", "why": "reason", "inferred_why": false, "user_words": "what the creator said or changed"}}],
 "skipped": [{{"what": "...", "why": "..."}}]}}"""


def target_block(target) -> str:
    """Extra system text for a target model profile (a tastekit.targets.Target)."""
    if target.params == "suffix":
        params = (
            "Parameters are tokens that start with --. Keep every parameter the creator wrote, unchanged and in the same "
            "order, at the very end of the prompt after all description text, one space before the dashes, with no "
            "punctuation after them. Never place a parameter inside the description."
        )
    else:
        params = "Write plain text only. Do not add parameter flags or any model-specific syntax."
    return f"""

TARGET MODEL: {target.label}
The rewritten_prompt must be paste-ready for this model. Follow the profile below.
- Fixed craft rules 1 to 3 win over the profile if they disagree.
- Score the profile's wording rules inside taste_fit. When a prompt breaks one, add a broken_rules entry whose rule starts with "target:".
- Length for this target is {target.length}. This replaces the 50 to 100 word guide above.
- {params}
- Output the prompt only, with no label, quotes or commentary.

PROFILE
{target.text}"""


def check_system(target=None) -> str:
    return CHECK_SYSTEM if target is None else CHECK_SYSTEM + target_block(target)


def learn_system(target=None) -> str:
    if target is None:
        return LEARN_SYSTEM
    return LEARN_SYSTEM + (
        f"\n\nTARGET MODEL: {target.label}. If the correction is caused by this one model's quirk, start the rule with "
        f"[{target.label}]. Otherwise write rules that hold for any model."
    )
