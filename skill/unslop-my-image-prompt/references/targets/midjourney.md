# Target: midjourney

Midjourney, on midjourney.com and Discord.

## Settings
- label: Midjourney
- params: suffix
- phrases: ok
- warm-words: ok
- length: 15-60 words

## How this target reads prompts
- Short, simple prompts work best. Long lists and detailed instructions can confuse it. [1]
- Short prompts let Midjourney's default style fill in the gaps. Include details that matter to you. [1]
- Parameters are a separate layer. They always go at the end of the prompt, after the description. [2]

## Wording rules
- Write a short phrase that names what you want to see, for example "Colored pencil illustration of bright orange California poppies". [1]
- Use exact numbers ("three cats") and collective nouns. [1]
- Describe what you want. For exclusions, use the --no parameter, not "no cake" in the text. [1][2]
- Keep parameters at the end, one space before each pair of dashes, with no commas or periods in the parameter block. [2]
  - Examples: --ar 2:3, --style raw, --raw, --sref <URL or code>, --sw 0 to 1000, --stylize or --s 0 to 1000 (default 100). [2][3][4]
  - --ar takes no decimals. Use 139:100 instead of 1.39:1. [5]
- With --sref, keep the text prompt simple and avoid style words that fight the reference. A text prompt is still needed. [3]
- Never move or drop a parameter the user wrote. Keep the user's parameters, in their order, at the end.
- Warm-glow light wording is fine for this model.

## Sources
- [1] https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics
- [2] https://docs.midjourney.com/hc/en-us/articles/32859204029709-Parameter-List
- [3] https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference
- [4] https://docs.midjourney.com/hc/en-us/articles/32196176868109-Stylize
- [5] https://docs.midjourney.com/hc/en-us/articles/31894244298125-Aspect-Ratio

## Unverified
- --style raw: Midjourney's Parameter List names Raw Mode --raw. The kit also accepts "--style raw" as a parameter. [TBD: confirm the current spelling per version]
- Warm-glow light words ("warm glow", "warm tungsten") are fine in Midjourney. This is an owner observation and is not in Midjourney's docs. [TBD: verify]
