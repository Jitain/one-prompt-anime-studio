# Story Bible

## Purpose
Establish a compact, authoritative source of truth before writing prompts or shots. The bible protects character identity, world logic and emotional tone across independently generated 4–8 second clips in a vertical 720x1280 reel. Treat it as continuity data, not a prose synopsis: downstream scenes must be able to consult it and reproduce the same story world.

## Inputs
One-prompt premise and storyline; genre, audience and tone; intended part/runtime; character descriptions or references; known locations, props, abilities, relationships and content boundaries. Separate facts supplied by the brief from creative proposals and unresolved details.

## Outputs
A logline and thematic promise; character identity cards; relationship and knowledge map; world rules and limits; recurring location and prop records; visual/audio motifs; immutable continuity anchors; and an explicit unknowns list.

## Rules
- Invent original characters and settings only. Never borrow recognisable franchise designs, names or lore.
- Give each important character a reproducible silhouette, face/hair, palette, clothing baseline, voice quality, movement signature, motivation and contradiction. Prefer observable details over vague adjectives.
- Mark traits as **locked**, **variable by scene**, or **unknown**. A scene may change a variable only when the change is shown and recorded.
- Define world rules with both capability and limit. Do not grant a new power, exception or piece of history merely to solve a later beat.
- Keep recurring locations and props recognisable through stable geometry, materials, colours, wear and ownership.
- Record uncertainty literally as “unknown”, “not established” or “confirm with author”. Never fill gaps with confident invented facts. If a missing fact blocks a scene, flag the dependency.
- Keep the bible concise, prompt-ready and internally consistent. Update it only when the story explicitly establishes a change.

## Method
1. **Extract canon:** read the premise and storyline once for explicit facts. List characters, relationships, places, objects, abilities, chronology and stated outcomes. Tag each item as supplied, inferred or proposed.
2. **Lock character identity:** create one card per character. Specify age range only if known or needed; otherwise mark unknown. Record stable facial structure, hair, skin/fur/material description where relevant, body proportions, silhouette, signature clothing, palette, voice and movement. Add two or three visual identifiers that remain readable in a vertical medium shot. Do not use mood, lighting or temporary damage as identity traits.
3. **Separate state from identity:** list scene-variable states such as wet hair, torn sleeve, injury, disguise, carried item or emotional posture. State the trigger and persistence rule: for example, a torn cuff stays torn until a repair is shown. Never silently reset state between clips.
4. **Define relationships and knowledge:** record what each character wants from the others, what they believe, what they know, and what they do not know yet. Keep audience knowledge separate from character knowledge to prevent accidental premature reactions.
5. **Write world rules:** use concise “can / cannot / cost / evidence” statements. Include limits, triggers and consequences for magic, technology, creatures, institutions or physics. If a rule is uncertain, label it and avoid building a decisive beat on it.
6. **Anchor places and props:** give recurring locations a stable layout, entry points, landmarks, lighting source and material palette. Give important props a shape, scale, colour, condition, owner and last-known position. Track hand-offs, breakage and loss.
7. **Set tone and motifs:** define emotional range, humour level, violence intensity, pacing texture, colour/light approach and sound vocabulary. Choose a small set of repeatable motifs and state what they mean; do not let style override story clarity.
8. **Publish continuity invariants:** finish with a short “must never change unless shown” list covering identity, world limits, chronology, geography, possessions, injuries, costume state and established facts. Pass this block into every scene prompt.

## QA checklist — fail conditions
- **Fail** if a character trait, appearance, voice or motivation contradicts an earlier scene or locked card.
- **Fail** if a supposedly permanent feature changes without an explicit story event.
- **Fail** if a power, technology or world rule appears without a defined trigger, limit or cost.
- **Fail** if a recurring location changes layout or a prop changes owner/state without a shown transition.
- **Fail** if a character knows information they have not learned.
- **Fail** if an unknown is silently converted into canon, or a proposal is presented as supplied fact.
- **Fail** if the bible relies on vague descriptors that cannot guide visual generation, or is too bloated to reuse.

## Mini example
**Premise:** A courier must return a brass tide-key to a lighthouse before the sea forgets the coastline.

**Character cards:** Sella, the courier, is a short, wiry young adult with a blunt black bob, one pale streak over the left temple, amber eyes, a moss-green rain cape and a square canvas satchel. Her voice is low and economical; she checks exits before speaking. Locked: hair, streak, eye colour, cape design and cautious habit. Variable: cape wetness, satchel contents and fatigue. Her goal is to return the key; her fear is that the route will erase her memory. Orin, the lighthouse keeper, is tall and narrow-shouldered, with a shaved head, round copper spectacles and a cream knit collar. He speaks gently but avoids direct answers. His exact age and past connection to Sella are **unknown**.

**World rules:** The tide-key opens the lighthouse lens only at low tide. Each use erases one remembered landmark from the coastline, not from a person's mind. It cannot restore a landmark. The mechanism gives a visible blue pulse before a memory is lost. No character can predict which landmark will vanish.

**Anchors:** The lighthouse stair spirals clockwise around a black iron post; a cracked blue tile marks the third landing. The key is palm-length, tarnished brass, crescent-toothed, initially carried in Sella's right hand. The satchel remains cross-body over her left shoulder. Tone is wistful mystery, restrained dialogue, wind and bell motifs; no comic relief during memory loss.

**Unknowns:** Why Orin knows Sella's route; whether the coastline can be remembered by drawing it; the town's name. Do not invent answers until the storyline establishes them.

**Continuity hand-off:** Preserve Sella's left-temple streak, cape and satchel orientation, key condition/hand, clockwise stair layout, blue pulse rule and each erased landmark. A later scene may show a soaked cape or dropped key, but must show the event and update its state.