# Target: generic

Plain camera-fact prose that any text-to-image model can read. Use this when the model is unknown or changes from job to job. It is the default.

## Settings
- label: Generic
- params: none
- warm-words: flag
- length: 50-100 words

## How this target reads prompts
- Plain sentences. Each sentence states one thing a camera could capture.
- No parameter flags, weights or model-specific syntax.

## Wording rules
- Open with the subject and where it sits, then framing, then light, then color, then texture and grain.
- Describe light by its visible effect on shadows, edges and color. Warm-glow style words ("warm glow", "warm tungsten", "golden glow") can push some models toward a yellow cast, so say what the light does instead.
- Name exact shades.
- Leave unwanted things out instead of writing negatives.
- Put settings such as aspect ratio and image count in the tool's own controls, not in the prompt.

## Sources
- None. These are the kit's own craft rules (docs/METHOD.md).
- The warm-glow rule is an owner craft note. No model vendor documents it. [TBD: verify per model]
