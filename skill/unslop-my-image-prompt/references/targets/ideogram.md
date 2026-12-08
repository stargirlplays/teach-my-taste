# Target: ideogram

Ideogram, in its Image app and API.

## Settings
- label: Ideogram
- params: none
- warm-words: flag
- length: 40-100 words

## How this target reads prompts
- Ideogram tries to draw every detail you name. Leave a detail out and the model picks one. An extra word you did not need may show up. [1]
- There is no hidden syntax. Weights like ::1 and flags like --ar and --style are read as ordinary words. [1]
- Aspect ratio, image count, quality and seed belong in the app's settings. [1]

## Wording rules
- Write in sentences. They tell the model how things relate. [1]
- Describe what can be seen. Put the main idea first. [1]
- Say what you want. "An empty street" beats "a street with no people". [1]
- Put exact in-image words in quotation marks, early in the prompt, and say where they sit. Keep them short. [2]
- Describe the lettering by weight, shape and mood, not by a font name. [2]
- Magic Prompt rewrites and expands a short prompt. Turn it off to use the wording exactly. [1]
- Keep the scene simple when text must be clean. [2]
- Change one thing at a time between runs. [1]

## Sources
- [1] https://docs.ideogram.ai/prompting/prompting
- [2] https://docs.ideogram.ai/prompting/text-in-images

## Unverified
- Ideogram also accepts structured JSON prompts on newer models. This profile covers plain-language prompts only. [TBD: add JSON notes]
