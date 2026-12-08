# Target: grok-imagine

Grok Imagine image models from xAI. Optional. The CLI's `imagine` command uses this target.

## Settings
- label: Grok Imagine (xAI)
- params: none
- warm-words: flag
- length: 50-100 words

## How this target reads prompts
- Prose that describes one photograph. [1]
- A prompt that leads with mood, film stock or a list of things to avoid gives a styled scene whose subject is a stand-in. [1]

## Wording rules
- Open with one sentence naming the subject, its form, what holds it, and the setting. [1]
- Name each key element in the form it takes, with a count and where the eye enters. State the viewpoint once and repeat it in the same words in the composition sentence. [1]
- Order: subject, details and focal point, art direction (color fields and two or three named props), light, color, composition. [1]
- Describe the material. "Brushed steel with fine horizontal grain" gives the model a surface to draw. [1]
- Keep a constraint only when it is a count or a specific object, and pair it with what you want: "one stainless spoon resting on the saucer". [1]
- State texture once, physically. Repeated texture words get painted onto the wrong surface. [1]
- Name the light source, direction and hardness, and ask for exposure bright enough to read the subject. [1]
- For edits, lead with the one to three changes, then one sentence keeping the same subject, angle, crop and prop placement. An edit that opens with "keep everything" barely moves. [1]

## Sources
- [1] https://docs.grok.com/developers/model-capabilities/images/prompting-guide

## Unverified
- The kit's default image model name is taken from xAI's model list. Confirm it before a live run. [TBD]
