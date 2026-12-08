# Common slop cliches

Use this list on every scan, with or without a taste file. It lists the phrases people paste into image prompts by habit. [SLOP-DEFAULTS.md](SLOP-DEFAULTS.md) covers the defaults a model adds when a prompt leaves a gap, such as the beige luxury room or the hand on a hip. This list covers the words the prompt itself brings in.

## How hits are counted

- Each phrase is one hit. The same phrase twice counts once.
- A word that fills a slot in a longer phrase counts once ("cinematic lighting" is one hit, not two).
- A hit counts toward `no_defaults` like any other slop hit. One exception: a phrase marked "(mood)" or "(light)" is a mood word or a light label. It is quoted here, but scored in `camera_only` or `light_effect`, as SLOP-DEFAULTS.md says.
- A phrase the user's brief or taste file asks for by name is not a hit.
- A phrase inside a Midjourney parameter, like `--no blur`, is not a hit.

## Quality boosters

| Phrase | What to do instead |
| --- | --- |
| 8k, 4k, 16k, UHD, ultra HD | Cut it. Size is a setting in the tool, not words in the prompt. |
| masterpiece, best quality, award-winning, high quality, top quality | Cut it. Describe one thing that makes the picture good. |
| trending on artstation, artstation, behance | Cut it, or name the artist or movement you mean. |
| ultra detailed, highly detailed, intricate details, insanely detailed, hyperdetailed | Name one detail that matters: the weave of the fabric, the grain of the wood. |
| hyperrealistic, photorealistic, ultra realistic | Say the medium instead, like "35mm film photograph". If the target profile accepts "photorealistic" as a medium, keep it. |
| sharp focus, crisp details, high resolution | Say what is in focus and what is soft, like "the face sharp, the background soft". |
| unreal engine, octane render, cinema 4d, ray tracing, v-ray | Cut it for a photo. For a 3D look, name the material and how the light hits it. |
| professional photography, studio quality, shot on DSLR | Name the lens, the camera height or the light. |
| perfect, flawless, flawless skin, perfect face | Cut it, or describe the skin as it is, with visible texture. |
| stunning (mood), breathtaking (mood), ethereal (mood), epic (mood), amazing (mood), beautiful (mood), gorgeous (mood) | Cut it and describe what makes it so. |
| cinematic (mood), cinematic lighting (light) | Say where the light comes from and what it does to the shadows. |
| volumetric lighting (light), god rays (light), light rays (light) | Say where the beams come from and what they land on, like "low sun through the window, a stripe of light across the floor". |

## Overused subjects and scenes

| Phrase | What to do instead |
| --- | --- |
| cyberpunk city at night, neon-lit streets, neon rain | Name one street, one sign, one surface that is wet. |
| a lone figure, a silhouette against the sunset | Say who it is, seen how, and where they stand. |
| fantasy castle on a cliff, floating islands | Name the stone, the age of the building and the weather. |
| glowing orb, energy ball, magical particles, sparkles, glitter | Cut it, or name one light source in the scene. |
| cosmic, nebula, galaxy, outer space background | Name the color and texture of the background, or leave it plain. |
| majestic (mood), mystical (mood), magical (mood), otherworldly (mood) | Cut it and name the thing that gives that feeling. |
| futuristic, sci-fi | Name the material and the shape, like brushed steel panels or a curved glass wall. |
| vibrant colors, vivid colors, rich colors, bold colors | Name the exact shades. |
| dynamic pose, action shot | Say what the body is doing, like "mid-stride, coat swinging behind". |
| symmetrical composition, centered composition | Say where the subject sits in the frame and what is around it. |
| glitch art | Keep it only if the brief asks for the effect. Otherwise cut it. |
