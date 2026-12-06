# Target: flux

FLUX 3 Image from Black Forest Labs, offered through BFL's API and many hosting sites.

## Settings
- label: FLUX (Black Forest Labs)
- params: none
- warm-words: flag
- length: 40-120 words

## How this target reads prompts
- The prompt carries everything you want to control. FLUX 3 Image has no negative_prompt, guidance or seed field. [1]
- A short prompt works and is expanded into a detailed description before generating. Write more only for details you want to control. [1]

## Wording rules
- Describe the finished image in sentences that explain relationships: who holds what, what stands behind what, where the light comes from. [1]
- Suggested order: image type and medium, subject and action, setting, light, framing and detail. Put first whatever matters most. [2]
- Name the light's source, direction, quality and color, as something that happens in the scene. [2]
- Name the style concretely: a medium, an era, a film stock. Skip quality tags such as "masterpiece". [2]
- Write only what is visible. Every phrase should name something you could point to in the frame. [1]
- Put exact in-image text in quotes and say where it goes. [1]
- Leave unwanted things out. There is no negative field to catch them. [1]
- Bounding boxes, when used, go at the very end of the prompt. Skip them unless a layout is needed. [1]

## Sources
- [1] https://docs.bfl.ai/guides/prompting_unified_basics
- [2] https://docs.bfl.ml/guides/prompting_unified_building

## Unverified
- Earlier FLUX versions (FLUX.1, Dev, Schnell) may read prompts differently, for example with a negative field or a token limit. This profile covers FLUX 3 Image only. [TBD: add notes per older version]
