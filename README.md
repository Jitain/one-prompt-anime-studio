# One Prompt Anime Studio — prompt-to-video upgrade

One prompt in, a finished vertical (720×1280) anime reel out: story scenes,
scene clips, narration, burned-in captions and final assembly in a single
command. No watermark on any path.

```bash
# Fully offline, no API key (template story + local renderer + flite TTS)
python studio.py create "A night guard finds wet footprints in a lift that
  stops on a floor that does not exist" --outdir out

# Best quality: Gemini writes scenes + narrates, Veo generates the clips
export GEMINI_API_KEY=...            # Google AI Studio key, Veo access
python studio.py create "your prompt" --outdir out --backend veo

# Use a Gemini Pro / Flow subscription instead of an API key (guided):
python studio.py create "your prompt" --outdir out --backend flow
# -> writes out/clips/FLOW-PROMPTS.md; generate each clip in Flow, save as
#    scene-01.mp4 ... in out/clips/, re-run the same command to finish.
```

Output folder: `final.mp4`, `scenes.json`, `captions.srt`, `clips/`,
`audio/`, `prompt.txt`.

## Pipeline stages (each also a standalone command)

| Stage | Command | Options |
|---|---|---|
| Prompt → scenes | `prompt` | `--llm auto\|gemini\|openai\|template` |
| Scenes → clips | `generate` | `--backend local\|veo\|flow` |
| Narration | `narrate` | `--tts auto\|gemini\|openai\|flite\|none` |
| Captions | `captions` | writes timed `.srt` from narration |
| Assembly | `assemble` | trims clips, pads narration, burns captions |
| Everything | `create` | all of the above, one prompt |
| Check | `validate` | scene timing/structure rules |

`auto` picks Gemini if `GEMINI_API_KEY` is set, else OpenAI if
`OPENAI_API_KEY` is set, else the built-in template / flite.

## Keys, costs and honest limits

- **No key needed** for the default path. Requirements: Python 3.9+,
  FFmpeg (with libflite + libass), Pillow for the local renderer
  (`pip install pillow`).
- **Local renderer** is a procedural stylised-2D anime renderer (layered
  silhouettes, weather, hero figure, camera push-in). It always works and
  never watermarks, but it is **not** AI-generated footage and will not
  match Gemini/Veo visual quality. Use it for drafts, timing tests and
  zero-cost runs. Render time is roughly 1–2 minutes for a 25s reel on a
  small VM.
- **Template story writer** produces a fixed 6-beat structure
  (hook/escalation/escalation/twist/climax/cta, 25s) in horror, action or
  romance, seeded by your premise. For a story that truly follows your
  prompt's specifics, use an LLM key.
- **Veo (`--backend veo`)** needs a Google AI Studio `GEMINI_API_KEY` with
  Veo access and quota/billing. A Gemini Pro subscription and its Flow
  credits are a **separate** product and do not grant API access — that is
  what `--backend flow` (guided, manual download per clip) is for.
  Model is configurable: `VEO_MODEL` (default
  `veo-3.1-fast-generate-preview`; preview model IDs change — check
  Google's docs if generation starts failing). Veo clip lengths are
  4/6/8s; assembly trims to scene duration. Character consistency across
  independently generated clips is not guaranteed.
- **Gemini TTS** (`GEMINI_TTS_MODEL`, default
  `gemini-2.5-flash-preview-tts`, voice `Kore`) and **OpenAI TTS**
  (`OPENAI_TTS_MODEL`, default `gpt-4o-mini-tts`) need their keys and are
  billed per use. **flite** is free and offline but robotic; it is the
  fallback so narration never blocks a render.
- **LLM scene writing**: `GEMINI_TEXT_MODEL` (default `gemini-2.5-flash`)
  or `OPENAI_MODEL` (default `gpt-4o-mini`).
- Keys are read from environment variables only. Never commit a key.

## Scene contract

Same as before: each scene has `scene, beat, duration_s, characters,
setting, action, camera, image_prompt, motion_prompt, narration, sfx_cue`.
Hook ≤3s, every scene ≤8s, exactly one climax starting at 70–85% of the
runtime. Existing `scenes.json` files (e.g. the two examples) work with
`generate` / `narrate` / `captions` / `assemble` unchanged.

## Dream Scroller mode (`dream.py`) — takes over @dream.scroller generation

One prompt -> story beats (hook/counter HUD/cliffhanger) -> dense timed-beat
Flow prompts (character lock) -> import Flow clips -> acted TTS (Aria/Helio
distinct voices) -> original SFX -> small bottom subs + HUD -> assemble ->
cover/caption/comment/alignment pack -> QA gates (contact sheet, audio
gate, predictor score).

```bash
python dream.py plan "brother titans, seal breaking" --title "VAJRA vs KAAL-AGNI" --part 2 --outdir out
# ONLY manual step: generate 4 clips in Google Flow (Pro credits have no API)
# from out/FLOW-PROMPTS.md (Veo 3.1 Lite, 9:16, 8s, watermark off), download.
python dream.py import-clips --outdir out --from ~/Downloads
python dream.py pack --outdir out
python dream.py qa --outdir out
# or all at once when clips already exist:
python dream.py all "prompt" --title T --outdir out --from CLIPDIR
```

Output pack: `reel.mp4`, `cover.jpg`, `caption.txt`, `comment.txt`,
`alignment.md`, `contact.jpg`, `QA.md`, `beats.json`, `FLOW-PROMPTS.md`.
Sample: `sample-part2/` (VAJRA Part 2 built end-to-end from Flow fixture clips).
Tests: `python -m pytest test_dream.py` (or run functions directly).
