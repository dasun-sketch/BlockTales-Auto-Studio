# BlockTales Cinematic Roblox Builder

This is the cinematic production plugin. It is separate from the original BlockTales Scene Builder so the original working plugin remains available as a fallback.

## What this version builds

- One Workspace scene folder per saved story scene.
- Reusable school, home, forest, prison/basement and town environment dressing.
- Articulated R6-proportion actors built from Parts and Motor6D joints, with persistent actor IDs and character palettes.
- Local playback cues for idle, talk, walk, run, point, shock, cheer, wave, cry, punch, sit, jump, fall, hug, pick-up/open, look/turn, shrug, dodge, laugh and fear poses.
- Per-scene camera framing and locked, tracking, push-in, pull-out, pan, tilt and orbit movement cues.
- Scene labels and a compact JSON director timeline attached to each scene.

The builder uses the local API at `http://127.0.0.1:8000`. It does not upload the story or place to a remote service.

## Install without losing the original plugin

1. Start BlockTales with `start_studio.bat` and leave it running.
2. Open Roblox Studio.
3. In the Plugins tab, use **Plugin Management / Create New Plugin** (wording may vary by Studio version), or use the local-plugin workflow you used for the original BlockTales plugin.
4. Create a separate plugin named **BlockTales Cinematic Builder**.
5. Copy the complete contents of `roblox-plugin/BlockTalesCinematicBuilder.plugin.lua` into its plugin script and save it as a local plugin.
6. In Studio, open **Game Settings → Security** and enable **Allow HTTP Requests**.
7. Make sure the saved BlockTales project has a generated and saved script.
8. Click **Build Cinematic** in the **BlockTales Cinematic** toolbar.
9. Enter the numeric project ID and click **BUILD CINEMATIC SCENES**.
10. Wait for the success message, then press **Play** (F5) to preview the scene timeline.

Generated content appears under `Workspace > BlockTalesCinematicGenerated`. The older plugin generates `Workspace > BlockTalesGenerated`; do not confuse the two.

## Capture and finish the Short

After the scenes are built:

1. Save the Roblox place with Ctrl+S.
2. Press F5 and wait until the separate Roblox game client appears.
3. From PowerShell opened at the BlockTales repository root, run:

```powershell
python tools/roblox_capture.py --project-id YOUR_PROJECT_ID
```

4. Keep the capture window visible and do not interact with Roblox during capture.
5. The helper captures the game client, stops Play Solo, uploads the raw MP4 to the local API, adds generated narration and phrase-level captions, and registers the finished video in Exports.

Install FFmpeg and ensure `ffmpeg.exe` is on PATH before capture. A short test project is recommended before capturing a full story.

## Honest limitations

- This is a procedural block-character animation system, not a professional motion-capture or marketplace animation library.
- The current offline story director infers a limited number of actions from the action description. Explicit authored `action_events` and `shots` take precedence.
- Dialogue is represented in the scene timeline, but the current finishing pass generates the saved narrator track; it does not yet synthesize distinct per-character dialogue voices or mix authored SFX/music stems.
- Capture still requires the user to start Play Solo with F5. The helper automates window capture and the finishing upload, but Roblox Studio does not expose a reliable supported plugin API for starting Play Solo silently.
- Window discovery and FFmpeg `gdigrab` are Windows-dependent and must be smoke-tested on the target machine. If the Roblox client window is not found, start F5 manually and rerun the helper.
- Automated checks cover Python/backend and frontend code. They cannot prove the Roblox plugin will execute correctly in Studio; the target-machine preview is still required.
