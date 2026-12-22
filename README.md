# One Prompt Anime Studio

Turn one premise and a storyline into a production-ready anime visual-story plan. The toolkit structures original characters, dramatic beats, scene prompts, motion direction, narration and sound cues for an external video generator. **Google Flow / Gemini is the default generation target**; this repository does not call an AI service or require API keys.

## Pipeline

```mermaid
flowchart TD
  A[One prompt + storyline] --> B[Story bible]
  B --> C[Beat sheet]
  C --> D[Scene breakdown]
  D --> E[Anime visual prompts]
  D --> F[Fight choreography]
  D --> G[Horror jump-scare design]
  E --> H[Narration + captions]
  F --> H
  G --> H
  H --> I[Scene JSON]
  I --> J[Validate timing + structure]
  J --> K[Generate clips in Google Flow / Gemini]
  K --> L[Assemble with emitted FFmpeg script]
  L --> M[QA: continuity, pacing, audio, framing]
```

## Quickstart

Requires Python 3.9+ and FFmpeg only when rendering the final video. The CLI itself uses only the Python standard library.

```bash
# Validate either complete example
python studio.py validate examples/last-shadow-duel/scenes.json
python studio.py validate examples/mummy-ka-voice-note/scenes.json

# Emit a shell script expecting scene-01.mp4, scene-02.mp4, ...
python studio.py assemble examples/last-shadow-duel/scenes.json

# Choose a different output script and final filename
python studio.py assemble examples/mummy-ka-voice-note/scenes.json --script build-horror.sh --output horror-final.mp4
```

Run the emitted script from the directory containing the rendered clips. Each clip should be rendered at **720p vertical (720×1280), 9:16**, with a maximum duration of **8 seconds**. The default external generator target is Google Flow / Gemini. Generate one clip per scene using that scene's `image_prompt` and `motion_prompt`; preserve the listed character designs, setting and action.

## Scene contract

Each scene object contains exactly the required production fields:

| Field | Meaning |
| --- | --- |
| `scene` | Positive scene number, in sequence |
| `beat` | `hook`, `escalation`, `twist`, `climax`, or `cta` |
| `duration_s` | Positive seconds; maximum 8 |
| `characters` | Array of original character names |
| `setting` | Location and atmosphere |
| `action` | Visible dramatic action |
| `camera` | Framing, lens feel and movement |
| `image_prompt` | Still-image prompt for the scene |
| `motion_prompt` | Motion and temporal direction |
| `narration` | Spoken narration or empty string |
| `sfx_cue` | Sound-design cue |

The hook is the one intentional timing exception to the normal 4–8 second scene target: it must be **3 seconds or less** to land immediately. All other scenes should be 4–8 seconds. The climax must begin between 70% and 85% of the complete runtime. The CLI checks this aggregate timing rule; JSON Schema handles per-scene shape and bounds.

## Toolkit

- `skills/`: eight focused prompt-design and production skills, each with purpose, inputs, outputs, rules and an example.
- `schema/scene.schema.json`: JSON Schema for scene records.
- `studio.py`: dependency-free validator and FFmpeg script emitter.
- `examples/`: two complete, validated original stories.

## Production principles

- Original characters and settings only; do not borrow existing franchises, characters, signature designs or story worlds.
- Vertical 9:16 is the default. Compose faces, silhouettes, action and captions for a phone screen.
- Keep each generated scene at or below 8 seconds; split complex action into readable shots.
- Treat image and motion prompts as complementary: the first defines a stable frame, the second defines change over time.
- Horror jump scares are deliberate punctuation, not constant noise. The horror example uses no more than two.
- Review continuity, readable action, safe framing, caption timing and audio peaks before publishing.

## CLI behavior

`validate` exits non-zero with actionable errors when required fields, beat names, durations, hook timing, sequence numbers or climax placement are invalid. `assemble` validates first, then writes a portable Bash script that normalizes the scene clips to 720×1280 at 30 fps and concatenates them in order. It does not generate video or invoke a remote model.
