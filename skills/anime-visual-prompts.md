# Anime Visual Prompts

## Purpose
Create one clear image-generation prompt and one matching motion/video prompt for every scene in a vertical anime story. The output should look like consecutive shots from the same original production, not a collection of unrelated attractive pictures. A prompt is successful when the viewer can recognise the character, understand the scene's single story action, read the composition on a phone, and see continuity with the shots before and after it. Work for a 720x1280 frame (9:16) and a short 4–8 second clip.

## Inputs
Use the story bible, character sheet, scene breakdown, beat intention, setting notes and any established visual references. Before writing prompts, collect each character's exact identifying descriptors: name, hair shape and colour, eye colour, outfit pieces and colours, footwear, and distinctive accessories. Also note the fixed visual style phrase, recurring locations, important props, character positions and current prop state. If a character sheet reference image exists, treat it as the identity anchor for every prompt featuring that character; do not assume the generator will remember an earlier scene.

## Outputs
Produce one self-contained image prompt and one motion prompt per scene. Each image prompt must repeat the character identity details needed in that frame, the exact style-lock phrase, vertical composition, visible action, setting, camera framing, lighting and negative constraints. The motion prompt should describe only movement that can happen during that scene's 4–8 seconds: subject movement, environmental movement and camera movement. Keep the two prompts consistent with the scene record and with each other.

## Rules
**Lock character identity.** Repeat the same exact hair, eyes, outfit and accessory descriptors in every prompt where the character appears. Do not shorten “short wavy ink-black hair, amber eyes, rust-red hooded jacket, brass compass pendant” to “dark-haired girl” later. Refer to the character sheet reference whenever the tool supports it. Do not add costume changes, scars or accessories unless the story explicitly introduces them.

**Lock the style.** Choose one concise named style phrase for the whole story, such as “original hand-painted cinematic anime, clean expressive linework, textured cel shading”. Paste that phrase verbatim into every prompt. Do not swap synonyms, change rendering methods or drift into photorealism between scenes. The phrase describes a broad original look; do not request imitation of a living artist, studio, franchise or existing character.

**Compose for a phone.** Specify a vertical 9:16 frame at 720x1280. State where the subject sits (for example, centre-left in the middle third), what remains visible, and whether the shot is close, medium or wide. Keep faces, hands and story-critical props inside safe margins. Leave clear negative space near the top or bottom for subtitles and interface overlays; do not put an eye, clue or important action there. Avoid crowding the narrow frame with unnecessary scenery.

**Use precise camera language.** Name shot size, angle and movement. Examples include “medium close-up, eye-level, locked camera”, “low-angle wide shot, slow push-in”, or “over-shoulder close-up, gentle pan right”. For a 4–8 second clip, describe one restrained camera move at most. Do not combine a whip pan, orbit, zoom and crane move in one short shot. Keep screen direction and eyelines consistent with adjacent scenes.

**Match lighting to the beat.** Choose a motivated source and mood: cold window light for uncertainty, warm lantern light for safety, a sharp backlight for a reveal, or a brief flash for impact. Describe direction, softness and palette. Escalation can tighten contrast; a tender beat can soften it. Lighting must support the story emotion rather than decorate it at random.

**Make every detail literal.** Every visible character, object, weather effect and background feature must belong to the scene beat or established continuity. Do not add generic cherry blossoms, neon signs, crowds, dramatic moons or decorative ruins simply because they look attractive. If the beat is a character discovering a wet footprint in a quiet corridor, show that footprint and corridor; do not replace the clue with a spectacular unrelated skyline.

**Protect continuity.** Carry the same location layout, time-of-day, weather, prop design and prop state across consecutive scenes unless the beat changes them. If a character picks up a key, the next shot must not show it still on the floor. Preserve clothing, hand occupancy, screen direction and relative positions. State the continuity detail explicitly when a generator might otherwise reset it.

**Forbid common errors.** Include negatives appropriate to the shot: no extra characters, no duplicate character, no readable text, no captions, no logos or watermarks, no deformed hands or extra fingers, no missing accessories, no outfit or hair changes, no style change, no unintended props, no cropped face or story-critical object. Avoid overloading the negative list with contradictions; forbid the likely failure modes.

Use this reliable prompt order: **subject and identity + action + setting + camera and composition + lighting and mood + exact style phrase + negatives**. Put the most important information first. Write concrete visible descriptions, not vague praise such as “beautiful”, “epic” or “high quality”.

## Method
1. Read the scene's beat, action and continuity notes. Identify what the viewer must notice in this single frame.
2. Copy the character's canonical descriptors from the character sheet. Include every visible character and no unlisted extras.
3. Copy the story's style-lock phrase exactly. Do not rewrite it for variety.
4. Describe the action as a visible pose or change, then name the location and only the props or environmental details required by the beat.
5. Choose a shot size, angle and one camera movement. Place the subject and important prop within vertical safe margins, reserving subtitle space.
6. Select lighting that reinforces the beat and remains plausible for the location and time.
7. Add targeted negatives. Write the image prompt, then derive a short motion prompt that animates the same action without inventing a second event.
8. Compare the prompt with the previous and next scene. Correct any identity, prop, location, screen-direction or state mismatch.

## QA checklist
- FAIL if the frame is not specified as vertical 9:16 / 720x1280.
- FAIL if a recurring character's exact hair, eyes, outfit or accessory descriptors are missing or changed.
- FAIL if an available character-sheet reference is ignored or contradicted.
- FAIL if the style phrase is missing, paraphrased or replaced by a different visual style.
- FAIL if the shot has no clear size, angle or composition, or places critical details in subtitle-safe margins.
- FAIL if the camera instructions demand several incompatible moves in one 4–8 second clip.
- FAIL if lighting contradicts the setting or weakens the intended story beat.
- FAIL if any visible element is decorative invention rather than something supported by the beat or continuity.
- FAIL if consecutive scenes disagree about location, prop position/state, costume, screen direction or who is holding what.
- FAIL if extra characters, text, logos, watermarks, malformed hands or unintended style changes are not forbidden where relevant.
- FAIL if image and motion prompts describe different actions or characters.
- FAIL if any prompt uses copyrighted characters, franchises or imitation instructions, or includes personal details.

## Mini example
Original character: Nera Vale has short wavy ink-black hair, amber eyes, a rust-red hooded jacket, dark charcoal trousers and a brass compass pendant. The fixed style phrase is “original hand-painted cinematic anime, clean expressive linework, textured cel shading”.

**Weak prompt:** “A cool anime girl finds a compass in a mysterious alley, dramatic lighting, beautiful background.”

**Fixed prompt:** “Nera Vale, short wavy ink-black hair, amber eyes, rust-red hooded jacket, dark charcoal trousers and brass compass pendant, crouches to lift the same brass compass from a shallow rain puddle in the narrow stone alley established in the previous scene; medium close-up from a slightly low eye-level angle, Nera placed centre-left with her face and hand fully inside frame, compass clearly visible in the middle third, clean dark space along the lower edge for subtitles; one soft amber street-lantern reflection crosses the wet stones while cool blue night fill keeps the mood uneasy; vertical 9:16, 720x1280; original hand-painted cinematic anime, clean expressive linework, textured cel shading; no extra characters, no added signs or flowers, no readable text, no logo or watermark, no deformed hands or extra fingers, no missing pendant, no outfit or hairstyle changes, no style drift.” Motion: “Over six seconds, Nera's right hand closes around the compass and lifts it slowly; the puddle ripples once, camera makes a gentle push-in, no other action.”