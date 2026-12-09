# BlockTales Cinematic Production Blueprint

Status: implementation specification, not a claim that the production engine is complete.

## Reference set reviewed

Seven unique YouTube Shorts were analyzed:
- mIbhFweIa8s — high-concept lifespan rule, floating counters, grandma reveal and fast comedy outro.
- vYmRHtYpob4 — school rank ceremony, unusual Z rank, escalating monster set-piece and cliffhanger.
- oVdaSiCxZqU — zombie-world survival tests, disguise, repeated test locations and reveal.
- nC5t0Q08MZg — time-freeze rule, frozen background staging, montage and family payoff.
- y8XXLGHaGaM — social/fantasy caste world, outcast protagonist, forbidden zone and belonging reveal.
- EwcvmXdPNjA — wolf/sheep prejudice story, prison breakout, action choreography and hero resolution.
- cBVEdgrH-q4 — underdog power reversal, shadow army, boss fight, counters and cliffhanger.

These are design references, not assets or scripts to reproduce. New stories, character designs, dialogue, set layouts and shot sequences must be original.

## Repeated production principles

Across the supplied sample, the strongest transferable techniques are:

1. **A legible rule or conflict immediately.** Establish the story's unusual rule, social problem or danger in the opening seconds with a visual that makes the premise understandable without waiting for exposition.
2. **A real sequence of beats.** Use a clear hook, setup, escalation, reversal/reveal, climax and payoff. A montage should add information or raise stakes rather than fill time.
3. **Classic blocky character silhouettes with expressive posing.** Use articulated R6-style proportions, distinctive outfits/accessories, face-state changes and readable body language. A rig must perform the action; storing an action sentence is not animation.
4. **Purpose-built environments.** Use a small reusable set library (school/classroom, home/bedroom/living room, street/town, forest, prison/basement, fantasy/portal) with story-specific props and dressing. Reuse is fine; generic scenery for every scene is not.
5. **Shot variety with continuity.** Establish geography with wides, use medium two-shots for interaction, close-ups for reactions and inserts for clues/props. Use tracking for movement, low angles for scale/threat, overheads for spatial clarity, and deliberate push-ins for reveals.
6. **Fast but intelligible editing.** Use short shots for exposition and action, allow dialogue and emotional reveals to breathe, and tighten shot length toward a climax. Cut on actions, sound cues and meaningful changes.
7. **Designed sound and captions.** Narration, character dialogue, ambience, music and event-specific effects need separate timeline cues. Captions must be readable, vertically safe and synchronized to speech; use word/phrase emphasis sparingly.
8. **A payoff and a clean ending.** Resolve the central promise, then optionally use an original final gag or cliffhanger. Do not force a meme insert into every story.

## Target output profile

- Primary format: 9:16 vertical.
- Default low-resource render: 720x1280 at 30 FPS, H.264/AAC.
- Optional high-quality profile: 1080x1920 at 30 FPS, subject to measured device performance.
- Default duration target: 60–100 seconds; allow shorter and longer stories when the narrative warrants it.
- Safe areas: reserve upper space for floating counters/labels and lower-third space for captions.
- Quality should be judged on action readability, shot continuity, composition, pacing, voice clarity and render stability, not polygon count.

## Required production architecture

### 1. Story package and typed scene graph

The saved story needs a validated, versioned production manifest. Each scene should contain:
- stable scene ID and beat purpose;
- location/template ID and lighting/time-of-day preset;
- actor IDs and exact starting positions / screen direction;
- action events expressed as typed commands, not only natural-language prose;
- prop IDs and interaction events;
- dialogue lines with speaker, emotion, voice preset and timing;
- shot list with framing, angle, camera move, start/end target, duration and hold;
- SFX/music cues with event time, duration and gain;
- caption text and timing metadata.

Natural-language action descriptions remain for humans, but the renderer consumes typed actions such as WALK_TO, TURN_TO, SIT, STAND, POINT, WAVE, REACT_SHOCK, REACT_ANGRY, PICK_UP, DROP, RUN, FALL, HIT, DODGE, CELEBRATE and custom story-specific events. Unsupported actions must produce a visible validation warning rather than silently becoming static poses.

### 2. Character system

- Generate real articulated blocky rigs with a root, Humanoid, Motor6D joints and stable actor IDs.
- Keep character identity persistent across scenes: body proportions, outfit palette, hair/accessories and face identity.
- Provide a small tested animation library: idle, walk, run, turn, sit, stand, talk, point, shrug, surprise, fear, anger, sadness, laugh, fall, stumble, punch, dodge, carry, pick-up, celebrate.
- Compose action sequences from reusable clips and keyed poses. Add facial state changes and simple mouth-open/closed dialogue beats.
- Dialogue must be attributed to the correct actor. The narrator remains separate from character dialogue.

### 3. Environment and prop system

Build reusable low-poly, modular sets with clear silhouettes and story props. Location selection must change the actual set geometry and dressing. Provide deterministic lighting presets (day, sunset, night, interior warm, dramatic/portal) and a lightweight VFX library (dust, impact, sparkle, smoke, portal glow, shockwave, debris). Keep asset budgets configurable for low-spec devices.

### 4. Camera director

- Parse scene shot lists and produce a timeline of cuts.
- Support locked-off, push-in, pull-out, pan, tilt, truck, orbit, tracking, over-the-shoulder, POV, low-angle, overhead and reaction close-up.
- Each move must specify start, end, duration, easing, target and what remains fixed.
- Maintain screen direction and scene geography across cuts.
- Avoid random camera motion. Every shot must have a story purpose and a clear subject/action.

### 5. Audio and captions

- Keep narration, character dialogue, ambience, music and SFX as separate stems.
- Support per-character voice presets when installed Windows voices are available; otherwise clearly fall back to one narrator voice.
- Align captions against generated audio. If exact word alignment is unavailable, mark phrase timing as approximate rather than claiming word-level synchronization.
- Generate readable ASS/SRT captions with safe margins, high contrast, optional active-word emphasis and scene-specific on-screen labels.
- Mix narration above music, duck music under speech and place effects on the event timeline.

### 6. Capture and export

- Keep the existing Pillow renderer as a fast preview/fallback, not as the premium 3D final renderer.
- Roblox Studio remains the native 3D scene editor/render route; the plugin should build scenes and the capture helper should be tested on the target Windows machine.
- The capture route must verify the actual game-client window, frame dimensions, duration, frame rate and output file before finalization.
- Provide a one-click local workflow after Roblox Studio is open: submit render request, have the plugin build the project scene, start Play Solo through a tested local controller where possible, capture, mix audio/captions, validate MP4 and register export.
- If a supported, reliable Studio automation route cannot be established, clearly expose the remaining manual step rather than pretending the workflow is fully automatic.

## Reference skills and intended use

- [Anthropic webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing): Playwright-based local UI reconnaissance, regression tests, screenshots and console diagnostics.
- [cinematic-skills](https://github.com/AustinZ21/cinematic-skills): shot-director workflow for executable camera instructions and sequence review. The still-to-film depth renderer is optional inspiration, not a replacement for articulated 3D actors.
- [threejs-skills](https://github.com/CloudAI-X/threejs-skills): current Three.js API, animation, asset pipeline and performance reference. Use selectively for preview/editor components or a future alternate renderer; do not add Three.js merely for decoration.
- [rea-video](https://github.com/JuneYaooo/rea-video): video reverse-engineering/report workflow. Use as a development/research tool, not a runtime dependency.
- [claude-video / Watch](https://github.com/bradautomates/claude-video): timestamped video frames and transcript workflow. Use as a development/research tool, not a runtime dependency.

## Low-resource constraints

Target machine class includes an older dual-core laptop with integrated graphics and 8 GB RAM. Therefore:
- no mandatory local large language or video-generation models;
- sequential rendering only;
- low-poly geometry, instancing/merged static geometry, bounded textures and particles;
- disable expensive shadows/post-processing by default;
- expose a Low profile first and benchmark before enabling higher settings;
- do not make 1080p/60 FPS the default;
- keep the existing deterministic offline story fallback and local SAPI voice path.

## Acceptance gates

A production build is not complete until all of these pass:

1. **Story validity:** every scene has a location, actors, visible action, shot list, dialogue/SFX cues and supported action tokens.
2. **Animation:** two or more actors can perform different actions in the same scene; no cast member is only a static placeholder.
3. **Environment:** at least five distinct reusable sets are visually distinct and include appropriate props and lighting.
4. **Camera:** a sample story contains wides, dialogue coverage, inserts, reaction close-ups and at least one motivated moving shot; camera cuts follow the manifest.
5. **Audio:** narration is audible, dialogue attribution is correct, music is ducked under speech, and event SFX land on their cues.
6. **Captions:** caption timing is checked against the rendered audio and stays inside the vertical safe area.
7. **Capture:** a complete local render produces a valid portrait MP4 with verified duration, dimensions, FPS and audio.
8. **Regression:** backend tests, frontend production build, browser workflow tests and a target-Windows Studio smoke test pass.
9. **Safety:** no public upload occurs without the separate publishing approval.

## Known current gap

The experimental plugin in the initial bridge builds generic Part-based scenery and static, anchored body parts. It records action descriptions as StringValues and runs a single camera anchor per scene. The capture helper depends on Windows window-title discovery and FFmpeg gdigrab. These are prototypes and must not be described as the finished animation/render system.
