# Assemble & QA

## Purpose
Turn generated scene clips into a coherent vertical cut and catch technical or story defects before delivery.

## Inputs
Validated scene JSON, rendered per-scene MP4 clips, narration/music/SFX assets and target platform.

## Outputs
FFmpeg assembly script; ordered output; QA checklist and fix list.

## Rules
Validate scene order and runtime first. Confirm every clip matches its scene duration and is no longer than 8 seconds. Normalize to 720×1280, 30 fps and consistent audio. Check safe margins, captions, continuity, action readability, jump-scare count and peaks. Never claim a render succeeded without running it.

## Mini example
For a five-scene cut, verify scene-01.mp4 through scene-05.mp4 exist, run the emitted script, then watch once muted for visual clarity and once audio-only for intelligibility and peak balance.
