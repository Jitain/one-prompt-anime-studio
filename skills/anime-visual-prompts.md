# Anime Visual Prompts

## Purpose
Write one image prompt and one matching motion prompt for every scene in a vertical anime story. Consecutive clips should feel like one production: recognisable characters, stable style and story-accurate details. Target 720x1280 (9:16), with one 4–8 second clip per scene.

## Inputs
Use the story bible, character sheet, scene breakdown, beat intention and location/prop notes. Record each character's exact hair shape/colour, eye colour, outfit, footwear and distinctive accessories. Also record the fixed style phrase, recurring locations and important prop states. Use the character-sheet reference image whenever the generator supports it; never rely on memory from a previous prompt.

## Outputs
Create a self-contained image prompt and compatible motion prompt per scene. The image prompt states identity, visible action, setting, camera/composition, lighting/mood, exact style phrase and negatives. The motion prompt animates that same action without inventing another story event.

## Rules
**Identity lock:** Repeat exact hair, eyes, outfit and accessory descriptors every time a character appears. Do not paraphrase them. Keep “short wavy ink-black hair, amber eyes, rust-red hooded jacket, brass compass pendant” verbatim in every relevant prompt. Use the character-sheet reference and never invent costume changes or new features.

**Style lock:** Choose one phrase for the whole story, such as “original hand-painted cinematic anime, clean expressive linework, textured cel shading”. Paste it verbatim into every prompt. Do not vary synonyms, rendering method or realism. Do not imitate a living artist, studio, franchise or existing character.

**Vertical composition:** Specify 9:16, 720x1280. State shot size and subject placement. Keep faces, hands and story-critical props inside safe margins. Leave uncluttered top or bottom space for subtitles and interface overlays; do not place clues or important expressions there. Keep the narrow frame readable.

**Camera and lighting:** Name shot size, angle and movement, e.g. “medium close-up, eye-level, locked camera” or “low-angle wide shot, slow push-in”. Use at most one restrained camera move in a 4–8 second clip. Choose motivated lighting that reinforces the beat: cold window light for uncertainty, warm lantern light for safety, sharp backlight for a reveal. Preserve screen direction and eyelines across shots.

**Literal story match:** Every visible element must belong to the beat or established continuity. Do not add generic flowers, crowds, neon, moons or attractive scenery for decoration. Keep location, time, weather, props, costume and prop state consistent. If a character picks up a key, it cannot reappear on the floor next scene.

**Negatives:** Forbid likely errors: extra/duplicate characters, readable text, captions, logos, watermarks, deformed hands, extra fingers, missing accessories, outfit/hair changes, style changes and cropped story-critical details.

Use this order: **subject + action + setting + camera + lighting + style + negatives**. Be concrete; “beautiful” and “epic” are not visual instructions.

## Method
1. Identify the one thing viewers must notice.
2. Copy exact character descriptors and style phrase from the story bible.
3. Describe the action, setting and only props required by the beat.
4. Choose shot size, angle, one camera move and subject placement; reserve subtitle-safe space.
5. Match lighting to the beat and location.
6. Add targeted negatives and write motion for the same action.
7. Compare adjacent scenes; fix identity, prop, location and screen-direction mismatches.

## QA checklist
- FAIL if 9:16 / 720x1280 is absent.
- FAIL if recurring hair, eyes, outfit or accessory descriptors change or are omitted.
- FAIL if an available character-sheet reference is ignored or contradicted.
- FAIL if the exact style phrase is missing or altered.
- FAIL if shot size, angle or placement is unclear, or subtitles cover a critical detail.
- FAIL if several incompatible camera moves are requested.
- FAIL if lighting conflicts with the beat or setting.
- FAIL if decorative elements are unsupported by the story.
- FAIL if adjacent scenes disagree about costume, location, prop state or screen direction.
- FAIL if relevant negatives omit extra characters, text, watermarks or malformed hands.
- FAIL if image and motion prompts depict different actions.
- FAIL if copyrighted IP or personal details appear.

## Mini example
Original character Nera Vale: short wavy ink-black hair, amber eyes, rust-red hooded jacket, dark charcoal trousers and brass compass pendant. Style lock: “original hand-painted cinematic anime, clean expressive linework, textured cel shading”.

**Weak:** “A cool anime girl finds a compass in a mysterious alley, dramatic lighting, beautiful background.”

**Fixed:** “Nera Vale, short wavy ink-black hair, amber eyes, rust-red hooded jacket, dark charcoal trousers and brass compass pendant, crouches to lift the same brass compass from a rain puddle in the established narrow stone alley; medium close-up, slightly low eye-level, Nera centre-left, face and hand visible, compass in middle third, clear lower subtitle space; amber street-lantern reflection on wet stones, cool blue night fill for an uneasy mood; vertical 9:16, 720x1280; original hand-painted cinematic anime, clean expressive linework, textured cel shading; no extra characters, signs, flowers, text, logos, watermarks, deformed hands, extra fingers, missing pendant, outfit or hairstyle changes, or style drift.” Motion: “Over six seconds, Nera closes her right hand around the compass and lifts it; the puddle ripples once as the camera gently pushes in.”