# Roblox Studio production bridge

This integration makes Roblox Studio the 3D scene builder for BlockTales. It is an opt-in scene-generation path; the existing lightweight renderer remains available.

## What it does

- Reads a validated, saved BlockTales script from the local API.
- Builds one staged Roblox environment per story beat.
- Adds block-style cast stand-ins using the project cast IDs, location dressing, camera anchors, scene labels, action notes, narration notes and per-scene durations.
- Installs a LocalScript camera director that moves through the generated scenes during Play Solo.
- Rebuilds the generated folder on each run, so repeated generations do not stack duplicate stages.

## Install the Studio plugin

1. Start BlockTales Auto Studio on the same Windows computer.
2. In Roblox Studio, create a new local plugin from the Plugins menu.
3. Open the plugin's source script and replace its contents with `roblox-plugin/BlockTalesSceneBuilder.plugin.lua`.
4. Save the plugin and restart Studio if it does not appear.
5. In Roblox Studio, open **Game Settings → Security** and enable **Allow HTTP Requests**. This is required for the plugin to read the local BlockTales API.
6. Keep BlockTales running at `http://127.0.0.1:8000`.
7. Generate and save a story in BlockTales. Note its numeric project ID.
8. Open the **BlockTales** toolbar button, enter the project ID, and choose **Generate Roblox Scenes**.
9. Press **Play** in Studio to preview the camera sequence.

The plugin only calls the local BlockTales API. It does not upload the story or place to a remote service.

## Current maturity / limitations

This is a first functional scene-builder bridge, not yet a one-click MP4 renderer. It creates staged 3D block-world sets and a camera sequence, but:
- Characters are lightweight block-part stand-ins, not rigged R15/R6 character packages. Their limbs do not yet perform authored animation clips.
- Natural-language actions are stored as scene direction; this version does not yet translate every verb into bespoke character choreography.
- The camera director runs in Play Solo, but this plugin does not automatically launch Play Solo, capture the viewport, or produce the final MP4.
- The existing BlockTales FFmpeg renderer still produces the MP4. It does not yet ingest a Roblox Studio recording.

Those capture and animation steps are deliberately not represented as complete. A reliable next stage needs a tested Studio play/capture controller and viewport-only capture on the target Windows machine; capturing the whole Studio window would produce an unacceptable Short with editor chrome around the game.

## Troubleshooting

- **Connection failed:** make sure the BlockTales backend is running and that the API health check at `http://127.0.0.1:8000/api/health` responds.
- **HTTP request blocked:** enable Allow HTTP Requests in Studio Game Settings → Security.
- **Project not found / no manifest:** generate and save the script first; use its project ID, not its title.
- **Generated scene missing:** inspect Workspace → BlockTalesGenerated after clicking Generate Roblox Scenes.
- **Camera does not move:** use Play (not Run) so the StarterPlayer LocalScript executes. Check Output for LocalScript errors.
