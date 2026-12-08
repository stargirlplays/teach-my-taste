# Slop defaults

A slop default is a choice an image model makes when the prompt does not. The prompt names a type ("a woman", "a luxury room", "a prop") and the model fills in its average. The result looks like everything else.

Check every prompt against the six patterns below. Quote each hit as `pattern: "words"`.

## Three questions that catch what the lists miss

The examples are not complete. A phrase that fails any question is a hit, even if no example names it.

1. **Drop-in.** Would the phrase fit unchanged into hundreds of unrelated prompts?
2. **Job.** What does this detail do for this picture: era, place, status, contrast or story? If nothing, it is filler.
3. **Swap.** Is it a stock-photo item standing in for an AI default? That is still a default.

## How hits are counted

- One phrase is one hit. The same phrase twice counts once.
- A hit the user's brief or taste file asks for by name is not a hit.
- Mood words ("dreamy", "stunning", "cinematic") and light labels ("golden hour glow") are scored in `camera_only` and `light_effect`. Do not count them here.
- With several prompts, also say when the same hit shows up in more than one.
- `no_defaults` starts at 10 and loses 2 per hit. 3 or more hits cap it at 4, so the prompt fails.

## How to fix a hit

- Replace it with one camera fact: shape, material, size, position, light effect or framing. Take it from the user's brief or taste file.
- Never swap in another stock item.
- If neither source has the fact, pick the plainest one that fits the subject and tell the user which words you chose.
- If the detail does no job, cut it.

## 1. Default people

- **Hits:** a person made of age plus hair ("woman in her forties with short gray hair"); a face listed by parts (oval face, almond eyes, straight brows); one odd feature added to seem unique (freckles, gap teeth); "aesthetic girl" with nothing else; a slight closed-lip smile or blank stare on every face; turning to look back at the lens; hand on hip, hand in hair, chin on hand, crossed arms, head tilt; a hand resting on a nearby branch, rail or door only to place it.
- **Test:** Could the phrase describe thousands of different people? Does the framing show what the body is doing?
- **Why:** The model draws its average face and a stock pose.
- **Fix with:** where the person sits in frame and how large, the silhouette of the clothes, what the hands hold, where the eyes point. Or leave the person out and make an object the subject.

## 2. Default settings

- **Hits:** beige luxury interior, white studio, empty loft, hotel lobby, rooftop terrace, café, marble bathroom; arches, columns, fluted walls, tall windows or checkerboard floors added as backdrop; a place named by type only ("a restored palazzo", "a private club"); a lifestyle flatlay or "morning routine" scene.
- **Test:** Would the setting fit behind any subject? Does the prompt give its walls, floor, windows or layout?
- **Why:** Naming a type gives the model nothing to build, so it draws the most common one.
- **Fix with:** the room's structure: wall material, floor, ceiling height, window size and position, what sits in the foreground.

## 3. Default props

- **Hits:** the lifestyle kit (coffee cup, notebook and pen, phone, keys, stack of books, candle); luxury shorthand (champagne glass, perfume bottle, lipstick on a mirror tray, earrings on a velvet dish); filler decor (vase, tray, bowl of fruit, dried branches, fresh flowers); story props (sealed envelope, phone face down, receipt in a paperback); a convertible parked beside the subject; an object that floats, has the wrong scale or is not touched by the hand; a sculptural chair added to look editorial.
- **Test:** Is the item there because the picture needs it, or because the surface looked empty?
- **Why:** Props are the cheapest way to fill a frame, so every model reaches for the same few.
- **Fix with:** one hero object: its shape, material, size, where it rests and the shadow it casts.

## 4. Default styling

- **Hits:** an outfit written as color plus fabric plus garment ("mustard corduroy overshirt over white tee"); the uniform (satin slip dress, oversized blazer, jacket draped on the shoulders, sheer overlay); the jewelry kit (layered gold chains, hoops, stacked rings, pearls); a bag named by its label with no design ("a Chanel bag"); sunglasses indoors; silk, velvet, marble, brass or patent used to mean "expensive"; one loud accent color on a bag or shoe for pop; every color in the frame repeated on the subject; the same glossy nude lip and coral blush on every face.
- **Test:** Does the prompt say how the item is cut, hangs or fits, or only what it is called?
- **Why:** A name with no cut gets the most average version.
- **Fix with:** silhouette, length, fit, how the fabric folds or catches light. One statement piece, everything else plain.

## 5. Default finish

- **Hits:** poreless, airbrushed skin; a teal-and-orange or amber wash over the whole frame; bloom, flare, haze or glow stacked on for effect; a showy trick with no link to the subject (radial blur, double exposure, light trails); strands of hair flying with no wind; soft diffused light mixed with hard flash.
- **Test:** Does the scene need this effect, or is it there to make a weak image look finished?
- **Why:** These are the signature looks of generated images. They mark the picture as generated.
- **Fix with:** what the light does to shadows and edges, visible skin texture such as pores, and one grain or sharpness fact.

## 6. Fake realism and filler detail

- **Hits:** chips, scratches, stains, yellowing or clutter added to look real; a stock-photo item traded for an AI default (a wooden spoon across a pot, a receipt tucked in a paperback); a detail that is more specific but does no job (orange-handled scissors, a brass elevator panel); one bright color on one object for pop; old-world words nobody asked for (grand, salon, Victorian, leaded glass, mouldings); detail too small to see at the framing (shoe soles, stitching in a wide shot); several lines on a background that is barely in frame; objects that make no sense together (an unplugged lamp that glows).
- **Test:** What job does the detail do? If none, it is filler. Would it still be there in a different image?
- **Why:** It adds words and weight without adding anything to see.
- **Fix with:** cut it, or use a fact that does a job in this picture.

## Credit

The idea of naming slop as signs with a test, and several of the default choices above (generic luxury rooms, filler decor, stacked jewelry, glossy nude makeup, sunglasses indoors, floating props, effect pile-ups), come from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (@heydamir), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), through an image-prompt adaptation of it. Changes: reworded, regrouped into six patterns, and turned into a scored check with a fail rule. Keep this credit with the file.
