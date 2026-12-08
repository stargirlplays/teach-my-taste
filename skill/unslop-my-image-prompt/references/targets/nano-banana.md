# Target: nano-banana

Nano Banana, the Gemini image models from Google (Gemini app, AI Studio, Gemini API).

## Settings
- label: Nano Banana (Gemini image models)
- params: none
- warm-words: flag
- length: 20-80 words

## How this target reads prompts
- Conversational. It takes an image plus a text instruction, and it matches the original image's style, lighting and perspective on edits. [1][2]
- Google's guide treats editing as a separate skill: the prompt says what changes and what stays. [3]
- Editing is the main use named by DeepMind: tweak details, reframe, upscale quality, or change the whole look. [4]

## Wording rules
- When an image already exists, write a short edit instruction. Template: "Using the provided image, change only the [element] to [description]. Keep everything else exactly the same, preserving the original style, lighting and composition." [1][2]
- Lead with the one to three changes. Keep the instruction under about 40 words. (The word count is this kit's choice.)
- For a new image, write a specific descriptive sentence or two, then state the purpose. [1][2]
- Be hyper-specific about the subject and materials. Give context and intent. [1][2]
- Use camera language for composition: wide-angle shot, macro shot, low-angle perspective, 85mm portrait lens. [2]
- Describe the wanted scene positively. Google calls this "semantic negative prompts": "an empty, deserted street" instead of "no cars". [2]
- If the aspect ratio must not change on an edit, say so in the prompt. [2]
- Iterate with small follow-ups. If a character drifts after many edits, start a new conversation with a full description. [1][2]

## Sources
- [1] https://aistudio.google.com/docs/image-generation
- [2] https://developers.googleblog.com/en/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/
- [3] https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana
- [4] https://deepmind.google/models/gemini-image/prompt-guide/

## Unverified
- "Best for small edits and upscaling an existing image" is the owner's experience. DeepMind lists editing and upscaling among its uses but does not rank them. [TBD: verify]
