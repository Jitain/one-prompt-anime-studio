# Scene Breakdown

## Purpose
Turn a beat sheet into numbered, generator-ready vertical anime clips. Each scene communicates one clear action and joins smoothly to the next. Aim for 4–8 seconds per scene. The opening hook's key visual event begins within its first 2 seconds; the final scene ends on a cliffhanger or viewer-choice call to action.

## Inputs
Read the story bible and beat sheet, then read `schema/scene.schema.json`. Its exact required fields are `scene` (integer), `beat` (hook, escalation, twist, climax or cta), `duration_s` (number above zero, maximum 8), `characters` (non-empty array of names), `setting`, `action`, `camera`, `image_prompt`, `motion_prompt`, `narration` and `sfx_cue` (strings). It rejects extra properties. Dialogue/voice-over goes in `narration`; sound effects/music go in `sfx_cue`.

## Outputs
Return ordered records with all eleven fields. State runtime as the sum of `duration_s`. Include one action, prompts, narration (empty if none) and a concrete sound cue.

## Rules
**One action:** One scene is one 4–8 second clip with one primary action and a clear start/end state. A small reaction may accompany it, but do not combine unrelated events. The hook event starts within 2 seconds of clip one; the whole hook is not a 2-second scene.

**Split and merge:** Split a beat containing several actions, locations or reveals. Merge a tiny glance or pause only when it shares the neighbouring beat's moment and dramatic purpose. Never merge unrelated events just to reduce scene count.

**Honest runtime:** Add every duration and write the equation, e.g. “4 + 5 + 6 + 5 = 20 seconds”. For a 60–90 second target, adjust the list until the sum is in range.

**Dialogue timing:** Allow roughly 2–3 spoken words per second, often less for drama. Read lines aloud with pauses; shorten or split lines that crowd the action. Silence is valid.

**Transitions:** Cut on continuing action, match similar shapes or directions, or cliffhanger on a reveal. Preserve geography, eyelines and screen direction.

**Continuity ledger:** Track character positions, clothing, held objects and prop states. Update only when action changes them; a pocketed key cannot reappear on the floor.

**Schema discipline:** Number `scene` from 1 without gaps; use allowed `beat` values and valid JSON. Include a named character. Required text fields cannot be blank except `narration`.

## Method
1. Read the story bible, beat sheet and schema fields.
2. Mark the five beat types and intended viewer response.
3. Convert beats into visible actions. Split when action/focus changes; merge only dependent micro-beats.
4. Assign 4–8 seconds per scene. Start the hook event within 2 seconds; reserve the final scene for cliffhanger or choice CTA.
5. Fill all eleven fields; keep action, camera and both prompts aligned.
6. Check narration at roughly 2–3 words per second, allowing pauses.
7. Track continuity and choose cut-on-action, match-cut or cliffhanger transitions.
8. Sum every duration, validate the records and remove extra keys.

## QA checklist
- FAIL if the schema was not read or a field name differs from its required name.
- FAIL if a required field is missing, mistyped or blank where prohibited.
- FAIL if beat is not hook, escalation, twist, climax or cta.
- FAIL if numbering does not start at 1 and increase sequentially.
- FAIL if duration_s is zero, negative or above 8, or a clip is outside 4–8 seconds.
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

**Runtime:** 4 + 5 + 6 + 5 = **20 seconds**.