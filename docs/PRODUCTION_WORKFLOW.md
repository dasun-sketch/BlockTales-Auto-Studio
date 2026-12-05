# BlockTales production workflow

## Implemented local MVP path
1. Create a project in Story Studio.
2. Generate a structured five-beat draft with the local template engine.
3. Edit the narration and scene descriptions.
4. Save the script and scene plan to SQLite.
5. Generate narration with the Windows system speech engine (pyttsx3 / SAPI).
6. Render a vertical 720×1280, 30 FPS MP4 using Pillow scene cards and FFmpeg.
7. Review the export manually.

## Important asset limitation
The renderer currently draws a temporary geometric character stand-in. It is not the final ROOK model and does not claim to be a production-quality Roblox 2.5D character. Character Studio will need the approved ROOK pose/face artwork to replace this placeholder.

## Real-life stories
The local template is a structure helper, not a fact-checker. Real-life stories must be researched and every factual statement verified by the creator before publishing.

## Publishing
No upload occurs in this build. YouTube OAuth credentials, channel selection, privacy defaults, scheduling and a final approval confirmation must be implemented before publishing is enabled.
