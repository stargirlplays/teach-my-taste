# Unslop My Image Prompt

Paste an image prompt. Get back a better one, without the generic AI clichés.

## Before and after

**Before** (fails)
```
Stunning cinematic portrait of a beautiful woman, 8k, masterpiece, ultra detailed, golden hour glow, hand on hip, no blur
```

**After** (passes)
```
A woman stands by a tall window, photographed from the waist up. Her left hand rests on the windowsill. Daylight from the window lights one side of her face. She wears a long navy coat with a high collar.
```

Cut: "8k", "masterpiece", "ultra detailed", "hand on hip", "no blur". Added: where the light comes from, where her hand rests, what she's wearing.

## What it does

- Spots the generic AI clichés in an image prompt, like "8k", "masterpiece" or "hand on hip".
- Rewrites the prompt for the image tool you use: Midjourney, GPT Image, Nano Banana, Firefly, Seedream, FLUX, Ideogram or Grok Imagine.
- Learns from your fixes if you want. It suggests a rule only after you keep making the same fix, and saves it only when you say yes.

It works with no setup and needs no API key.

## Install

```bash
npx skills add stargirlplays/unslop-my-image-prompt
```

Or copy the folder [`skill/unslop-my-image-prompt`](skill/unslop-my-image-prompt) into your AI's skills folder: `~/.claude/skills/` for Claude Code, `.cursor/skills/` for Cursor, or `~/.agents/skills/` for Codex. In Grok Bot, send the bot the link to that folder's `SKILL.md` and ask it to save the skill.

## Use

Say it in your own words, for example:

- "Unslop this image prompt for Midjourney: ..."
- "My image came out looking generic. Fix the prompt."
- "Check this prompt: ..."

[How it works](docs/HOW-IT-WORKS.md): more examples, scoring, and setting up your own style.

## Credits

- The part that learns from your fixes is adapted from [Emil Kowalski's learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) (MIT).
- The cliché check adapts [heydamir/unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0). The name nods to their term "unslop". This is a separate project.

## License

MIT. See [LICENSE](LICENSE).
