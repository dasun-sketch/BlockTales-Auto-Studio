# Hybrid production engine

BlockTales' primary production path is a standalone, local 2.5D renderer. Roblox Studio is optional and is not involved in generating the primary MP4.

## What happens when you click Generate complete Short

1. The API loads the selected project.
2. If the project has no saved script, it generates one using the configured OpenRouter provider or the offline story template fallback.
3. It validates the saved story and scene plan.
4. Windows SAPI generates the ROOK narration WAV.
5. The cinematic renderer creates eight distinct keyframes for each scene. Environments are selected from the scene location/action (school, home, forest, basement, library or town). Up to three cast avatars are staged per scene using persistent character IDs and per-character palettes.
6. FFmpeg combines the keyframes and narration into a 720×1280, 30 FPS H.264/AAC MP4.
7. The export is registered in the existing project library.

Endpoint: `POST /api/projects/{project_id}/produce`

The endpoint generates a script only when no saved script exists. If a saved script exists, it renders that saved version. Save edits in Story Studio before using the button.

## Rendering profile

- Output: 720 × 1280 portrait, 30 FPS
- Video: H.264, ultrafast preset, yuv420p
- Audio: AAC, 128 kbps
- Scene renderer: Pillow, RGB keyframes written sequentially
- Keyframes: 8 per scene, composed into the FFmpeg timeline
- Render concurrency: one job at a time
- GPU: not required by the primary renderer
- External runtime requirement: FFmpeg on PATH
- Narration: Windows SAPI via pyttsx3

## Current visual scope

The renderer creates original Roblox-proportion block avatars, scene-specific illustrated sets, procedural character movement, camera-led framing, and on-screen narration captions. It is a 2.5D illustrated animation system, not a full 3D game engine or a capture of actual Roblox gameplay. The characters are procedural sprites, not skeletal 3D rigs. Distinct character voice acting, lip sync, authored SFX/music mixing, and automated scene-level visual quality scoring are not yet implemented.

The optional Roblox Studio plugins remain experimental and are not required for the main video pipeline.

## Hardware guidance

The renderer does not require a dedicated GPU. It writes each keyframe to disk rather than retaining a full animation in memory. The existing sequential queue should be used on 8 GB systems. Rendering speed depends on CPU, storage, narration length and FFmpeg availability; test a short story before queueing batches.

## Validation

The automated tests verify renderer frame dimensions, RGB output, scene variation and animation-frame variation. CI can validate Python and frontend builds, but only a local Windows smoke test can verify the installed SAPI voice, FFmpeg encoder availability, actual render time and MP4 playback on the target laptop.
