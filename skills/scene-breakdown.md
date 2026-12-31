# Scene Breakdown

## Purpose
Turn a beat sheet into numbered, generator-ready vertical anime clips. Each scene communicates one clear action and joins smoothly to the next. Aim for 4–8 seconds per scene. The opening hook's key visual event begins within its first 2 seconds; the final scene ends on a cliffhanger or viewer-choice call to action.

## Inputs
Read the story bible and beat sheet, then read `schema/scene.schema.json`. Its exact required fields are: `scene` (integer sequence number), `beat` (hook, escalation, twist, climax or cta), `duration_s` (number above zero, maximum 8), `characters` (non-empty array of names), `setting`, `action`, `camera`, `image_prompt`, `motion_prompt`, `narration` and `sfx_cue` (strings). It rejects additional properties. Do not substitute id, visual, dialogue or sound. Put spoken dialogue/voice-over in `narration`, and sound effects/music cues in `sfx_cue`; there are no separate dialogue or sound fields.

## Outputs
Return ordered scene records with all eleven fields and no extras. State total runtime and show the sum of `duration_s`. Each record includes beat, duration, characters, setting, one action, camera, image and motion prompts, narration (empty string if none) and a concrete sound cue.

## Rules
**One action:** One scene is one 4–8 second clip with one primary action and a clear start/end state. A small reaction may accompany it, but do not combine unrelated events. The hook event starts within 2 seconds of clip one; do not make the entire hook a 2-second scene.

**Split and merge:** Split a beat containing several actions, locations or reveals into separate scenes. Merge a tiny glance or pause into a neighbouring beat only when they share the same moment and dramatic purpose. Never merge unrelated events to reduce scene count.

**Honest runtime:** Total runtime is the sum of all scene durations. Write it explicitly, e.g. “4 + 5 + 6 + 5 = 20 seconds”. Do not multiply scene count by an assumed average. For a 60–90 second target, adjust the list until the actual sum is in range.

**Dialogue timing:** Conversational narration often needs about 2–3 words per second; dramatic delivery may need less. A 5-second scene cannot comfortably carry 30 words plus complex action. Read lines aloud, allow pauses and sound, then shorten or split. Silence is valid.

**Transitions:** Cut on action when movement continues; use a match cut when shape, direction or composition links moments; use a cliffhanger cut to carry a reveal or threat forward. Preserve geography, eyelines and screen direction.

**Continuity ledger:** Track who is present and where, what each person holds and wears, and the location/state of important props. Update only when action changes something. The next scene inherits the new state: a pocketed key cannot reappear on the floor.

**Schema:** Number `scene` from 1 without gaps. Use only allowed `beat` values. Keep `duration_s` above zero and at most 8; include at least one named character. Required text fields cannot be blank, except `narration`, which may be empty. Serialised records must be valid JSON.

## Method
1. Read the story bible, beat sheet and schema; note required fields and allowed beat values.
2. Mark hook, escalation, twist, climax and CTA moments, and the intended viewer response.
3. Convert beats into visible actions. Split when action/focus changes; merge only dependent micro-beats.
4. Assign 4–8 seconds per scene. Start the hook event within 2 seconds; reserve the final scene for cliffhanger or choice CTA.
5. Fill all eleven fields. Keep action, camera and both prompts aligned.
6. Check narration at roughly 2–3 words per second, allowing pauses.
7. Maintain the continuity ledger and choose cut-on-action, match-cut or cliffhanger transitions.
8. Sum every duration and validate the records; remove extra keys.

## QA checklist
- FAIL if the schema was not read or a field name differs from its required name.
- FAIL if a required field is missing, has the wrong type or is blank where prohibited.
- FAIL if beat is not hook, escalation, twist, climax or cta.
- FAIL if numbering does not start at 1 and increase sequentially.
- FAIL if duration_s is zero, negative or above 8, or the intended clip is outside 4–8 seconds.
- FAIL if a scene has unrelated primary actions or a long beat was not split.
- FAIL if tiny dependent beats are separate without dramatic reason.
- FAIL if the hook event does not begin within the first 2 seconds.
- FAIL if narration cannot be spoken naturally in the available time.
- FAIL if stated runtime differs from the sum of duration_s.
- FAIL if a cut breaks geography, screen direction or prop continuity without story reason.
- FAIL if the last scene lacks a cliffhanger or clear choice CTA.
- FAIL if copyrighted IP/franchises or personal details appear.

## Mini example
Original characters: Mira, a mapmaker in a mustard-yellow coat with a teal satchel, and Orin, a caretaker with close-cropped silver hair and a moss-green apron. Setting: old glasshouse.

| Scene | Beat | Duration | Action and camera | Narration / sound |
|---|---|---:|---|---|
| 1 | hook | 4s | Blue light appears inside Mira's closed satchel; tight insert, quick push-in. | “It was inside her bag.” / sharp chime |
| 2 | escalation | 5s | Mira opens the satchel; light rises above her palm; medium close-up, tilt up. | “Mira had not put it there.” / fabric rustle, hum |
| 3 | twist | 6s | Orin steps from behind the gate holding an identical light; over-shoulder, pan to Orin. | “The caretaker had one too.” / gate creak, low pulse |
| 4 | cta | 5s | Both lights point toward a dark stair; low wide shot, locked camera. | “Which one should she follow?” / rising tone, silence |

**Runtime:** 4 + 5 + 6 + 5 = **20 seconds**. Scene 1 maps directly to schema: `scene: 1`, `beat: "hook"`, `duration_s: 4`, `characters: ["Mira"]`, `setting: "old glasshouse aisle"`, `action: "a blue light appears inside Mira's closed satchel"`, `camera: "tight insert, quick push-in"`, `image_prompt` describes that vertical frame, `motion_prompt` animates the light appearing, `narration: "It was inside her bag."`, and `sfx_cue: "sharp chime"`. Use the same field mapping for the remaining scenes.