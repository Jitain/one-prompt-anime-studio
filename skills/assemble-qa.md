# Assemble & QA

## Purpose
Assemble generated per-scene clips into one coherent vertical cut and catch technical or story defects before delivery. Scene order, timing, continuity, action, narration, captions, and sound must form one experience. A QA label is not evidence: the actual render must be opened, watched, and listened to. Never report success based only on a command completing.

## Inputs
Use validated scene JSON, one generated clip per scene, narration and caption assets, music, SFX, and output settings. Inspect JSON fields `scene`, `beat`, `duration_s`, `narration`, and `sfx_cue`. Use `studio.py validate` and `studio.py assemble`. Clips are named per scene; match each filename to its `scene` identifier. Target output is vertical 720x1280 at 30 fps.

## Outputs
Deliver one assembled video, an actual-render verification record, and a fix list with severity, defect, correction, and recheck result. Keep scene order and runtime traceable to JSON. Record measured duration and resolution, not just requested settings. If rendering or inspection cannot be completed, say so and do not call the output verified.

## Rules
Validate JSON first. Check scene order, total runtime, hook timing, and climax placement. Confirm every scene has the correct clip and none is missing or duplicated. Generated clips often run long: trim each to its declared `duration_s`. If a clip has no audio track, add a silent track before concatenation so inconsistent streams do not break assembly.

Normalize clips to 720x1280 and 30 fps. Keep audio levels consistent, avoid clipped peaks, and make narration intelligible over music and SFX. Captions stay inside safe margins and avoid faces, clues, props, and essential action. Every beat needs real motion: a static background or still-image carousel is a FAIL, not a video beat.

Run three QA passes. Watch muted for visual story clarity and readable action. Listen audio-only for distinct voices, acted feelings, masking, and the ending. Then watch the full cut to confirm sound and picture reinforce each other and captions synchronize.

Extract a contact sheet or sample frames. Check identity continuity in character design, clothing, hair, props, and spatial details unless a story change is intended. Check literal story match: a scripted discovery must be visible, not replaced by unrelated imagery. Verify motion in every beat, including transitions and the final scene. The hook lands within two seconds; the cliffhanger or ending is clean. Check for duplicate or out-of-order scenes.

Open the final file and inspect actual duration and resolution. Compare measured duration with the sum of `duration_s` values, allowing only a documented transition policy. Confirm playback reaches the end without black gaps, frozen frames, missing-track silence, clipped peaks, or a truncated final word.

## Method
1. Run `studio.py validate` on the scene JSON. Resolve schema errors and review `scene`, `beat`, `duration_s`, `narration`, and `sfx_cue`. Confirm order, runtime, hook timing, and climax placement.
2. Make a scene-to-clip checklist. Locate the named clip for every scene, open or probe it, and confirm it depicts the right beat. Stop for missing, unreadable, unexpectedly short, or mismatched clips.
3. Prepare clips for concatenation. Trim overlong footage to `duration_s`; normalize to 720x1280 and 30 fps. Add a silent audio track where one is absent so inputs have compatible streams.
4. Run `studio.py assemble` with validated data and prepared clips. Capture the result, locate the output, and open it. A successful process exit is not media verification.
5. Watch muted. Follow cause and effect; check hook, transitions, motion, captions, and whether each scene communicates its `beat`.
6. Listen audio-only. Check speaker identity, acted emotion, pronunciation, dialogue continuity, narration, music/SFX balance, peaks, and final word. Then review the full audiovisual cut.
7. Extract contact-sheet frames. Compare characters, clothing, props, and locations across scenes. Flag static beats and visuals that contradict the narration.
8. Measure final duration and resolution. Compare duration with the sum of `duration_s` values and verify clean playback to the end.
9. Write a severity-ranked fix list. Correct the source or clip, rerun assembly, and re-QA the changed section and affected transitions.

## QA checklist
- [ ] FAIL if a required clip is missing, shorter than its scene, or longer than `duration_s` after preparation.
- [ ] FAIL if audio is unexpectedly silent, clipped, or narration is masked by music/SFX.
- [ ] FAIL if captions leave safe margins or obscure faces, props, clues, or action.
- [ ] FAIL if character identity or signature props drift without a story reason.
- [ ] FAIL if a beat is static, a still-image carousel, or lacks meaningful motion.
- [ ] FAIL if visuals do not match narration, dialogue, or the intended beat.
- [ ] FAIL if a scene is duplicated, missing, or out of order.
- [ ] FAIL if measured duration differs from the sum of `duration_s` beyond the documented transition policy.
- [ ] Confirm hook timing, climax placement, and a clean ending.
- [ ] Confirm the output was opened, watched muted, heard audio-only, and reviewed in full.
- [ ] Confirm 720x1280, 30 fps, and playback through the final frame.
- [ ] Confirm fixes were reassembled and the changed part re-QA'd.

## Mini example
A five-scene original cut follows Niko finding a brass token, asking a station keeper about its mark, seeing the same mark on a locked gate, hearing a voice beyond it, and deciding whether to open it.

| Scene | Check | Result |
|---|---|---|
| scene-01 | Hook, token discovery, clip present | Pass |
| scene-02 | Keeper dialogue matches beat | Pass |
| scene-03 | Mark visible and motion present | Fail: clip exceeds `duration_s` |
| scene-04 | Voice clear over gate SFX | Pass |
| scene-05 | Choice and cliffhanger end cleanly | Pass |

Fix scene-03 by trimming it to its declared `duration_s`, then rerun `studio.py assemble`. Reopen the output, inspect the transition and contact-sheet frames, and measure total runtime against all five declared durations. The defect remains open until the corrected render has actually been watched.