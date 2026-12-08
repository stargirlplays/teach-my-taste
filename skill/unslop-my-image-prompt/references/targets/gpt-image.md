# Target: gpt-image

GPT Image models from OpenAI, used in ChatGPT and through the API.

## Settings
- label: GPT Image (ChatGPT, OpenAI API)
- params: none
- warm-words: flag
- length: 60-120 words

## How this target reads prompts
- Instruction-following. Detailed prompts work, and a short labeled structure is fine for complex scenes. [1][2]
- Quality, size, background and output format are API fields, not prompt words. [1]
- For photorealism, plain camera and composition terms steer the look more reliably than "8K" or "ultra-detailed". The word "photorealistic", "real photograph" or "iPhone photo" helps set the overall look. Detailed camera specs are read loosely. [2]

## Wording rules
- Order the prompt: scene or background, subject, key details, constraints. State what the image is for (listing photo, template backdrop). [2]
- Be concrete about materials, shapes, textures and the medium. Use film grain or similar only when you want it. [2]
- Give framing, viewpoint and angle, and describe light by its visible effect. [2]
- For people, spell out face shape, hair (length, color, texture, parting) and outfit (garment, fabric, color). Without them the model drifts toward one default look: the same face, the same hair, beige styling. [3]
- For edits, say "change only X" and "keep everything else the same", and repeat the keep list on each iteration. [2]
- Put exact in-image text in quotes. [2]
- OpenAI's own examples use explicit exclusions such as "no watermark". The kit still flags negatives. State the wanted result instead, for example "plain unmarked background".
- Iterate with one change per round. [2]

## Sources
- [1] https://developers.openai.com/api/docs/guides/image-prompting
- [2] https://developers.openai.com/cookbook/examples/multimodal/image-gen-models-prompting-guide (OpenAI Cookbook, GPT image prompting fundamentals)
- [3] Owner craft note, not in OpenAI's docs. [TBD: verify]

## Unverified
- GPT Image can add a warm cast and visible noise. Owner observation, not in OpenAI's docs. [TBD: verify]. Until then, describe light by its visible effect and name the grain you want.
