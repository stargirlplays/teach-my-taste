# Target: seedream

Seedream image models from ByteDance, available through BytePlus ModelArk.

## Settings
- label: Seedream (ByteDance)
- params: none
- warm-words: flag
- length: 40-100 words

## How this target reads prompts
- Natural language that is coherent: subject, action, environment. Add style, color, light or composition when aesthetics matter. [1]
- Newer versions understand prompts well, so concise and precise beats stacking ornate adjectives. [1]

## Wording rules
- Write sentences, not keyword lists. Recommended: "A girl in a lavish dress walking under a parasol along a tree-lined path." Avoid: "Girl, umbrella, tree-lined street." [1]
- State the application and type when there is one ("a logo for a gaming company"). [1]
- Use precise style keywords or a reference image for a style. [1]
- Put in-image text in double quotation marks. [1]
- For edits, write concise unambiguous instructions, avoid vague pronouns, and name what stays unchanged. Example: "Dress the tallest panda in pink Peking Opera costume, keeping its pose unchanged." [1]
- No parameter flags. Describe light by its visible effect.

## Sources
- [1] https://docs.byteplus.com/en/docs/modelark/seedream-4-0-5-0-prompt-guide (Seedream 4.0-4.5 prompt guide, updated 2026-12-05)

## Unverified
- The guide covers Seedream 4.0 and 4.5. Guidance for 5.x versions covers other tasks. [TBD: confirm the same text-to-image advice holds for 5.5]
