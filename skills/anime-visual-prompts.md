# Anime Visual Prompts

## Purpose
Write one self-contained image prompt and one matching motion prompt for every scene in a vertical anime story. The goal is continuity: consecutive clips should look like one production, with recognisable characters, a stable visual style and story-accurate details. Target 720x1280 (9:16) and a 4–8 second clip per scene.

## Inputs
Use the story bible, character sheet, scene breakdown, beat intention and established location/prop notes. Before prompting, record each character's exact hair shape and colour, eye colour, outfit, footwear and distinctive accessories. Record the single style phrase, recurring locations, important props and their current state. Use the character sheet reference image whenever the generator supports reference images; do not rely on memory from a previous prompt.

## Outputs
Create an image prompt and a compatible motion prompt for each scene. Each image prompt states character identity, visible action, setting, camera/composition, lighting/mood, the exact style phrase and negative constraints. The motion prompt animates that same action during the clip without adding a new story event.

## Rules
**Identity lock:** Repeat the exact hair, eyes, outfit and accessory descriptors every time a character appears. Do not shorten or paraphrase them between scenes. For example, keep “short wavy ink-black hair, amber eyes, rust-red hooded jacket, brass compass pendant” verbatim. Use the character sheet reference and never invent costume changes or new features.

**Style lock:** Choose one named phrase for the whole story, such as “original hand-painted cinematic anime, clean expressive linework, textured cel shading”. Paste it verbatim into every prompt. Do not change synonyms, rendering method or realism level from shot to shot. Do not request imitation of a living artist, studio, franchise or existing character.

**Vertical composition:** Specify 9:16, 720x1280. State shot size and subject placement (for example, medium shot, subject centre-left). Keep faces, hands and story-critical props inside safe margins. Leave uncluttered space near the top or bottom for subtitles and interface overlays. Do not place a clue or important expression in that reserved space. Keep the narrow frame simple and readable.

**Camera:** Name shot size, angle and movement: “medium close-up, eye-level, locked camera” or “low-angle wide shot, slow push-in”. Use at most one restrained camera move in a 4–8 second clip. Avoid stacking zooms, pans and orbits. Preserve screen direction and eyelines across adjacent scenes.

**Lighting and story match:** Choose a motivated light source and mood that reinforce the beat: cold window light for uncertainty, warm lantern light for safety, or sharp backlight for a reveal. Describe direction and softness. Every visible element must be supported by the beat or continuity. Do not add generic flowers, crowds, neon, moons or pretty scenery just to decorate the image.

**Continuity and negatives:** Keep location layout, time, weather, props, costume and prop state consistent. If a character picks up a key, it must not reappear on the floor in the next scene. Forbid likely errors: extra or duplicate characters, readable text, captions, logos, watermarks, deformed hands, extra fingers, missing accessories, outfit/hair changes, style changes and cropped story-critical details.

Use this prompt order: **subject + action + setting + camera/composition + lighting/mood + style + negatives**. Be concrete; vague praise such as “beautiful” or “epic” is not a visual instruction.

## Method
1. Identify the single thing the viewer must notice in the scene.
2. Copy exact character descriptors and the style-lock phrase from the story bible.
3. Describe the visible action, setting and only the props required by the beat.
4. Choose shot size, angle, one camera move and subject placement; reserve subtitle-safe space.
5. Match lighting to the beat and established time/location.
6. Add targeted negatives, then write a motion prompt for the same action.
7. Compare with the previous and next scenes; fix identity, prop, location and screen-direction mismatches.

## QA checklist
- FAIL if 9:16 / 720x1280 framing is absent.
- FAIL if a recurring character's hair, eyes, outfit or accessory descriptors change or are omitted.
- FAIL if an available character-sheet reference is ignored or contradicted.
- FAIL if the exact style phrase is missing or altered.
- FAIL if shot size, angle or subject placement is unclear, or subtitles would cover a critical detail.
- FAIL if the clip asks for several incompatible camera moves.
- FAIL if lighting conflicts with the beat or setting.
- FAIL if decorative elements are unsupported by the story.
- FAIL if adjacent scenes disagree about costume, location, prop state or screen direction.
- FAIL if likely errors such as extra characters, text, watermarks or malformed hands are not forbidden.
- FAIL if image and motion prompts depict different actions.
- FAIL if any prompt uses copyrighted IP or personal details.

## Mini example
Original character Nera Vale: short wavy ink-black hair, amber eyes, rust-red hooded jacket, dark charcoal trousers and brass compass pendant. Style lock: “original hand-painted cinematic anime, clean expressive linework, textured cel shading”.

**Weak:** “A cool anime girl finds a compass in a mysterious alley, dramatic lighting, beautiful background.”

**Fixed:** “Nera Vale, short wavy ink-black hair, amber eyes, rust-red hooded jacket, dark charcoal trousers and brass compass pendant, crouches to lift the same brass compass from a rain puddle in the narrow stone alley established in the previous scene; medium close-up, slightly low eye-level angle, Nera centre-left, face and hand fully visible, compass in the middle third, clear lower subtitle space; soft amber street-lantern reflection on wet stones, cool blue night fill for an uneasy mood; vertical 9:16, 720x1280; original hand-painted cinematic anime, clean expressive linework, textured cel shading; no extra characters, signs, flowers, text, logos, watermarks, deformed hands, extra fingers, missing pendant, outfit or hairstyle changes, or style drift.” Motion: “Over six seconds, Nera closes her right hand around the compass and lifts it slowly; the puddle ripples once as the camera gently pushes in.”