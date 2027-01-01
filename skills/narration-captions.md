# Narration & Captions

## Purpose
Write acted narration and dialogue, with captions carrying emotion, subtext, or information the image cannot communicate. Speech reveals what a character wants, fears, remembers, or discovers; it is not a readout of visible action. “I can't go back” gives a running character stakes; “I am running” only labels the picture. Treat speech, silence, and captions as one performance.

## Inputs
Use the story bible, character descriptions, scene order, audience, language, visual plan, pronunciation notes, and approved voice references. The scene JSON schema in `schema/scene.schema.json` defines `narration`, `duration_s`, `sfx_cue`, `beat`, and `characters`. Use `characters` to identify speakers, `beat` for the dramatic job, `duration_s` as the timing limit, and `sfx_cue` to plan sound around speech.

## Outputs
Produce scene-by-scene narration strings, attributed dialogue, performance directions, pronunciation locks, and caption text with hold timing. Keep the script aligned with scene JSON and preserve empty narration strings for intentional silence. Include a sample plan for approval before the full render. Captions faithfully represent the spoken language.

## Rules
Lock one distinct, natural voice identity per character before writing. Never build a cast by pitch-shifting one voice for everyone. Distinguish speakers through cadence, texture, accent, rhythm, and emotional range, then keep each identity stable. Write dialogue as one continuous conversation or unfolding story, not disconnected headlines or half-dialogues. Each reply responds to, challenges, or develops what came before.

Act the feeling required by each scene's `beat`: a hook creates curiosity; escalation increases pressure; a twist changes understanding; a climax carries consequence; and a call to action feels earned. Mark stress on important words and pauses where a performer must think, hesitate, or let a revelation land. Lock character and place-name pronunciation; add phonetic spellings for tricky names in script notes and reuse them consistently.

Plan around 2–2.5 spoken words per second. Check every line against `duration_s`, leaving breathing room for emotion and pauses. Trim words rather than speeding up. The hook lands within the first two seconds and is identical in speech, on-screen text, and caption. Intentional silence is an empty `narration` string; do not fill every pause.

Use one thought per caption. Render small, movie-style subtitles near the bottom inside safe margins. Hold each long enough to read—about one second per 3–4 words minimum—and longer when needed. Never cover faces, essential props, clues, or key action. Keep captions legible over changing backgrounds.

Keep music and SFX below narration. No cue may mask a word, consonant, or emotional pause. Audio stays clean through the ending, without a silent tail or clipped last word. Choose a language, such as English or Hinglish, and keep it consistent unless a deliberate character reason requires otherwise. Subtitles match the spoken language and meaning.

Sample-first gate: before the full render, produce a 15–20 second sample in the final voices, delivery, mix, and caption style. Get it approved. If it fails, fix the voice, script, pronunciation, or performance and make another sample. Do not render the full project anyway.

## Method
1. Map every speaking turn to a character in `characters`. Select a distinct natural voice for each and compare them side by side.
2. Read the story. For every `beat`, note what the audience should feel or learn. Draft connected dialogue in story order, giving each speaker a clear intention.
3. Write the hook once and copy its exact wording into speech, on-screen text, and caption.
4. Draft `narration` to add subtext or unseen information. Mark stress and pauses, add phonetic name notes, and use an empty string for deliberate silence.
5. Estimate duration at 2–2.5 words per second. Read each line aloud against `duration_s`; shorten crowded lines rather than rushing.
6. Split speech into one-thought captions. Allow about one second per 3–4 words, then check safe margins against faces, props, clues, and action.
7. Mix `sfx_cue` and music beneath the voice. Listen for quiet consonants, pauses, and the final word.
8. Render the 15–20 second sample in final voices and collect approval before full production.

## QA checklist
- [ ] FAIL if delivery is monotonous, emotionally flat, or a plain readout of visible action.
- [ ] FAIL if two characters share a voice identity or one voice is merely pitch-shifted.
- [ ] FAIL if a locked character or place name is mispronounced.
- [ ] FAIL if a line does not fit `duration_s` with breathing room.
- [ ] FAIL if a caption is unreadable, overflows, leaves safe margins, or covers a face or key action.
- [ ] FAIL if narration only describes what the image already shows.
- [ ] FAIL if dialogue does not connect as one continuous story.
- [ ] FAIL if SFX/music masks speech, audio ends early, the final word is clipped, or a silent tail remains.
- [ ] Confirm the hook is identical in speech, on-screen text, and caption and lands within two seconds.
- [ ] Confirm intentional silence uses an empty `narration` string.
- [ ] Confirm the approved sample is 15–20 seconds and uses final voices and mix.

## Mini example
Mira, a courier, finds a sealed letter addressed in her own handwriting. Visual: she holds it under a streetlamp.

Weak: “Mira looks at the letter.” This only repeats the image.

Fixed acted line: “I never sent this… so who knows my name?” Pause to let fear arrive; stress “who” to turn the question outward. Caption: “I never sent this… so who knows my name?” Hold 2.5 seconds, bottom-centred inside safe margins and clear of Mira's face and the envelope. The line introduces impossible knowledge and a threat the image cannot explain.