# Scene Breakdown

## Purpose
Turn a beat sheet into a numbered, generator-ready scene list in which each scene is one short vertical anime clip with one clear dramatic action. A scene is not simply a paragraph split at a convenient sentence. It is a visual unit that can be generated, understood on a phone and joined cleanly to the next unit. Aim for 4–8 seconds per scene, keep the first hook visually active within its first 2 seconds, and make the final scene create a cliffhanger or clear choice for the viewer.

## Inputs
Read the beat sheet and story bible first, then read `schema/scene.schema.json` before drafting. The schema is authoritative: it requires exactly these fields and rejects additional properties: `scene` (positive integer sequence number), `beat` (one of hook, escalation, twist, climax, cta), `duration_s` (number greater than zero and no more than 8), `characters` (non-empty array of names), `setting`, `action`, `camera`, `image_prompt`, `motion_prompt`, `narration` and `sfx_cue` (strings). Do not substitute informal names such as id, visual, dialogue or sound. Put spoken dialogue and voice-over in `narration`; put sound effects or music cues in `sfx_cue`. The schema does not define separate dialogue or music fields.

## Outputs
Return scene records in story order, each containing all eleven schema fields and no extras. The scene list should state its total runtime and show the arithmetic used to calculate it. Every record needs a beat category, duration, named characters, concrete setting, one visible action, camera direction, a self-contained image prompt, a compatible motion prompt, narration (empty string when none) and a useful sound cue. Keep prompts consistent with the character sheet and visual style lock.

## Rules
**One scene equals one clip.** Give each scene 4–8 seconds and one primary action that can be read without explanation. A scene may include a small reaction or environmental motion, but do not stack several plot events into one clip. The opening hook's key visual event must begin within the first 2 seconds of its clip; do not make a two-second scene, because the scene duration should still satisfy the 4–8 second production target and schema maximum.

**Split long beats.** If a beat contains a discovery, argument, chase and reveal, split it into separate scenes at natural changes in action, information or emotional focus. Give each clip a clear start and end state. Do not cram a long exchange into one scene by speeding up dialogue or camera movement.

**Merge tiny beats.** If a beat is only a glance, a short pause or a single reaction with no independent dramatic value, combine it with a neighbouring beat when they share the same place, moment and action. Keep the resulting scene focused. Do not merge unrelated events merely to reduce scene count.

**Keep runtime honest.** Add the actual `duration_s` values: total runtime = sum of scene durations. State the calculation explicitly, for example, “5 + 5 + 6 + 4 = 20 seconds”. Do not estimate by multiplying scene count by an assumed average when durations differ. If the target runtime is 60–90 seconds, revise the number and length of scenes until the sum is inside that range; never claim a target that the arithmetic does not support.

**Check speech against time.** As a practical sanity check, conversational narration often needs roughly 2–3 words per second, and dramatic delivery may need less. A 5-second clip should not carry a dense 30-word sentence plus a complex visual action. Read the line aloud at the intended pace, leave room for pauses and sound, and shorten or split it if it cannot fit naturally. Do not force dialogue into every scene.

**Connect the cuts.** Choose transitions deliberately. Cut on action when a movement continues across the edit; use a match cut when shapes, direction or composition link two moments; use a cliffhanger cut when a reveal or threat should carry into the next episode or CTA. Maintain geography, eyelines and screen direction so the viewer can follow who is where.

**Track continuity.** Keep a continuity ledger across the scene list: who is present, where each person stands, what each person is holding, what they are wearing, and the state/location of every important prop. Update the ledger only when the action changes it. The next scene must inherit the new state. For example, after a character pockets a key, do not show it on the floor in the next shot.

**Respect the schema.** Use only the eleven exact fields, correct data types and allowed beat values. `scene` starts at 1 and increases by one; `duration_s` must be greater than zero and at most 8; `characters` must contain at least one non-empty name; required text fields must not be blank. Use an empty string for narration when there is no speech. Give `sfx_cue` a concrete cue rather than omitting it.

## Method
1. Read the story bible and beat sheet, then inspect `schema/scene.schema.json`. List its required fields and allowed beat values before writing.
2. Mark the hook, escalation, twist, climax and CTA beats. Decide what the viewer should understand or feel at the end of each beat.
3. Convert each beat into visible actions. Split a beat whenever the place, time, dramatic focus or primary action changes; merge only tiny dependent reactions.
4. Assign one 4–8 second duration to each scene. Make the hook event visible within the first two seconds of scene one, and reserve a final scene for a cliffhanger or viewer choice CTA.
5. Fill the schema fields in order. Write one action, one camera description and generator-ready image/motion prompts that agree with the action.
6. Check narration word count against duration at roughly 2–3 words per second, allowing pauses and sound. Rewrite crowded lines.
7. Build the continuity ledger and inspect every cut. Record character position, clothing, held objects, prop state and setting; choose cut-on-action, match cut or cliffhanger cut where appropriate.
8. Sum every duration_s value and write the exact runtime equation. Validate the records against the schema and remove every extra property.

## QA checklist
- FAIL if the schema was not read or the output uses fields other than the exact eleven required names.
- FAIL if a required field is missing, blank where prohibited, or has the wrong type.
- FAIL if beat is not hook, escalation, twist, climax or cta.
- FAIL if scene numbering does not start at 1 and increase sequentially.
- FAIL if any scene duration is 8 seconds or more, zero, negative, or outside the intended 4–8 second clip range.
- FAIL if a scene contains multiple unrelated primary actions or a long beat has been compressed instead of split.
- FAIL if tiny dependent beats remain separate without a clear dramatic or visual reason.
- FAIL if the opening hook's key event does not start within the first 2 seconds.
- FAIL if the narration cannot be spoken naturally in the available time at a sensible pace, or leaves no room for the action.
- FAIL if the stated total runtime does not equal the sum of all duration_s values.
- FAIL if a transition breaks screen direction, location geography, character position or prop continuity without an intentional story change.
- FAIL if the final scene has neither a meaningful cliffhanger nor a clear choice/call to action.
- FAIL if characters or stories use copyrighted IP/franchises, or records contain personal details.

## Mini example
Original story: Mira, a young mapmaker with a mustard-yellow coat and a teal satchel, follows a tiny blue light through an old glasshouse. Orin, a quiet caretaker with close-cropped silver hair and a moss-green apron, guards its locked gate.

| Scene | Beat | Duration | Action and camera | Narration / sound |
|---|---|---:|---|---|
| 1 | hook | 4s | In the glasshouse aisle, a blue light appears inside Mira's closed satchel; tight insert, quick push-in. | “It was inside her bag.” / sharp chime |
| 2 | escalation | 5s | Mira opens the satchel and the light rises above her palm; medium close-up, eye-level, gentle tilt up. | “Mira had not put it there.” / fabric rustle, soft hum |
| 3 | twist | 6s | Orin steps from behind the gate and holds up an identical blue light; over-shoulder from Mira, slow pan to Orin. | “The caretaker had one too.” / gate creak, low pulse |
| 4 | cta | 5s | The two lights point toward a dark stair beneath the glasshouse; low wide shot, locked camera, leave the stair unresolved. | “Which one should she follow?” / rising tone, cut to silence |

**Runtime:** 4 + 5 + 6 + 5 = **20 seconds**.

For schema records, Scene 1 has `scene: 1`, `beat: "hook"`, `duration_s: 4`, `characters: ["Mira"]`, `setting: "old glasshouse aisle"`, and `action: "a blue light appears inside Mira's closed satchel"`. Its `camera` is “tight insert, quick push-in”; `image_prompt` describes Mira, the satchel and blue light in the fixed vertical anime style; `motion_prompt` animates the light appearing; `narration` is “It was inside her bag.”; and `sfx_cue` is “sharp chime”. Apply the same exact field mapping to the other scenes.