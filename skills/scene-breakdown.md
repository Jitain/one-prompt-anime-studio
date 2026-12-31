# Scene Breakdown

## Purpose
Turn a beat sheet into a numbered list of short, generator-ready vertical anime clips. Each scene should communicate one clear action and join smoothly to the next. Aim for 4–8 seconds per scene. The opening hook's key visual event must begin within its first 2 seconds; the final scene should end on a cliffhanger or a clear viewer-choice call to action.

## Inputs
Read the story bible and beat sheet, then read `schema/scene.schema.json` before drafting. Its exact required fields are: `scene` (integer sequence number), `beat` (hook, escalation, twist, climax or cta), `duration_s` (number greater than zero, maximum 8), `characters` (non-empty array of names), `setting`, `action`, `camera`, `image_prompt`, `motion_prompt`, `narration` and `sfx_cue` (strings). The schema rejects additional properties. Do not replace these with informal names such as id, visual, dialogue or sound. Put spoken dialogue and voice-over in `narration`; put sound effects/music cues in `sfx_cue`. There are no separate dialogue or sound fields.

## Outputs
Return scene records in story order with all eleven schema fields and no extras. State the total runtime and show the sum of the individual `duration_s` values. Each record needs a beat category, duration, characters, setting, one visible action, camera direction, image and motion prompts, narration (empty string if none) and a concrete sound cue.

## Rules
**One action per clip:** One scene is one 4–8 second clip. Give it one primary action with a clear start and end state. A small reaction may accompany it, but do not combine unrelated events. The hook's important visual event must start within 2 seconds of the first clip; do not make the whole hook a 2-second scene.

**Split or merge thoughtfully:** Split a beat that contains several actions, locations or information reveals into separate scenes. Merge a tiny glance or pause into a neighbouring beat only when they share the same moment and dramatic purpose. Never merge unrelated events just to reduce scene count.

**Runtime arithmetic:** Total runtime is the sum of all scene durations. Write it explicitly, for example, “4 + 5 + 6 + 5 = 20 seconds”. Do not multiply scene count by an assumed average. If the requested target is 60–90 seconds, adjust the scene list until the actual sum falls in that range; never claim a runtime the arithmetic does not support.

**Dialogue timing:** As a sanity check, conversational narration often needs about 2–3 words per second, and dramatic delivery may need less. A 5-second scene cannot comfortably carry a dense 30-word line plus complex action. Read dialogue aloud, leave room for pauses and sound, then shorten or split it if needed. Silence is allowed.

**Transitions:** Cut on action when movement continues across the edit; use a match cut when shape, direction or composition links two moments; use a cliffhanger cut to carry a reveal or threat forward. Preserve geography, eyelines and screen direction so viewers can follow the action.

**Continuity ledger:** Track who is present and where they are, what each person holds, what they wear, and the location/state of important props. Update the ledger only when the scene action changes something. The next scene inherits that state: a key pocketed in one scene cannot be back on the floor in the next.

**Schema discipline:** Number `scene` from 1 upward without gaps. Use only allowed `beat` values. Keep `duration_s` above zero and no greater than 8. Include at least one named character. Required text fields must be non-empty; `narration` may be an empty string. Keep every record valid JSON when serialising.

## Method
1. Read the story bible and beat sheet, then inspect the schema's required fields and allowed beat values.
2. Mark the hook, escalation, twist, climax and CTA moments; state what each moment should make the viewer understand or feel.
3. Turn each beat into visible actions. Split when the main action or dramatic focus changes; merge only dependent micro-beats.
4. Assign each scene 4–8 seconds. Make the hook event start within 2 seconds and reserve the final scene for a cliffhanger or choice CTA.
5. Fill all eleven fields. Keep action, camera, image prompt and motion prompt aligned.
6. Check narration against duration at roughly 2–3 words per second, allowing pauses.
7. Maintain the continuity ledger and choose a cut-on-action, match cut or cliffhanger cut between scenes.
8. Add every duration and state the exact runtime equation. Validate against the schema and remove extra keys.

## QA checklist
- FAIL if the schema was not read or any field name differs from its exact required name.
- FAIL if a required field is missing, has the wrong type or is blank where prohibited.
- FAIL if beat is outside hook, escalation, twist, climax or cta.
- FAIL if scene numbering does not start at 1 and increase sequentially.
- FAIL if duration_s is zero, negative or greater than 8, or the intended clip falls outside 4–8 seconds.
- FAIL if a scene contains multiple unrelated primary actions or a long beat was not split.
- FAIL if tiny dependent beats are separated without a dramatic reason.
- FAIL if the hook's key event does not begin within the first 2 seconds.
- FAIL if narration cannot be spoken naturally in the available time.
- FAIL if stated runtime differs from the sum of duration_s values.
- FAIL if a cut breaks geography, screen direction or prop continuity without a story reason.
- FAIL if the last scene has no cliffhanger or clear choice CTA.
- FAIL if copyrighted IP/franchises or personal details appear.

## Mini example
Original characters: Mira, a mapmaker in a mustard-yellow coat with a teal satchel, and Orin, a caretaker with close-cropped silver hair and a moss-green apron. They are in an old glasshouse.

| Scene | Beat | Duration | Action and camera | Narration / sound |
|---|---|---:|---|---|
| 1 | hook | 4s | A blue light appears inside Mira's closed satchel; tight insert, quick push-in. | “It was inside her bag.” / sharp chime |
| 2 | escalation | 5s | Mira opens the satchel and the light rises above her palm; medium close-up, gentle tilt up. | “Mira had not put it there.” / fabric rustle, hum |
| 3 | twist | 6s | Orin steps from behind the gate holding an identical light; over-shoulder, slow pan to Orin. | “The caretaker had one too.” / gate creak, low pulse |
| 4 | cta | 5s | Both lights point toward a dark stair beneath the glasshouse; low wide shot, locked camera. | “Which one should she follow?” / rising tone, cut to silence |

**Runtime:** 4 + 5 + 6 + 5 = **20 seconds**. In the JSON record for scene 1, map these directly: `scene: 1`, `beat: "hook"`, `duration_s: 4`, `characters: ["Mira"]`, `setting: "old glasshouse aisle"`, `action: "a blue light appears inside Mira's closed satchel"`, `camera: "tight insert, quick push-in"`, `image_prompt` describes that vertical frame, `motion_prompt` animates the light appearing, `narration: "It was inside her bag."`, and `sfx_cue: "sharp chime"`. Use the same mapping for the other three scenes.