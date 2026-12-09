# Roblox Studio capture helper

This Windows helper captures the separate Roblox Play Solo game client, not the Studio editor window, and writes a portrait H.264 MP4.

## Requirements

- Windows 10/11
- Roblox Studio with the BlockTales Scene Builder plugin installed
- BlockTales backend running at http://127.0.0.1:8000
- FFmpeg installed and available on PATH

## Workflow

1. Generate and save the story in BlockTales.
2. In Studio, use the BlockTales toolbar button, enter the numeric project ID, and choose Generate Roblox Scenes.
3. Wait for Workspace > BlockTalesGenerated, then save the place with Ctrl+S.
4. Press F5 to start Play Solo.
5. From the repository root, run:

```powershell
python tools/roblox_capture.py --project-id 12
```

Replace 12 with the project ID. The helper waits for the separate Roblox game window, sizes it to a portrait-friendly viewport, captures the scene sequence using FFmpeg, stops the Studio test session, then automatically uploads the capture with curl.exe so BlockTales can add narration and captions.

Optional arguments: --api, --ffmpeg, --output, and --wait-seconds. The default output directory is exports/roblox/.

## Limitations

- Scene generation and the initial Play Solo start still require user interaction in Studio. Roblox Studio does not expose a stable supported plugin API for silently starting Play Solo from an ordinary plugin.
- The helper depends on Windows exposing a separate Roblox game-client window and FFmpeg gdigrab supporting window-title capture. Studio updates or title changes may require adjustments.
- Runtime validation on the target Windows laptop is still required. Test a short capture before relying on long sessions.
- This helper creates the raw Roblox video. Narration/audio mixing and caption finishing are still handled by the BlockTales finishing pipeline.

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/projects/12/roblox-capture" -F "file=@exports/roblox/blocktales_12_CAPTURE.mp4"
```

Replace the project ID and filename. The response contains the final export filename and download URL; the finished video also appears in the Exports list. The API enforces a 400 MB upload limit and checks the MP4 container header.
