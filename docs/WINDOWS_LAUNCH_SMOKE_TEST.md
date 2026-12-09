# Windows launch smoke test — BlockTales 0.8.0

This checklist verifies the actual Windows installation. GitHub Actions passing does not replace this test.

## 1. Update safely

In PowerShell, open the existing BlockTales repository folder. First check for local edits:

```powershell
git status
```

Commit or back up any uncommitted work before switching branches. Then:

```powershell
git fetch origin
git switch feat/production-ready-launch
git pull origin feat/production-ready-launch
```

If Git says the branch does not exist locally, the switch command should create it from origin. Do not delete your existing data, exports, .env or secrets folder.

## 2. Check prerequisites

```powershell
py --version
node --version
ffmpeg -version
```

The project requires Python 3.10+, Node.js 18+ and FFmpeg on PATH. Run setup only if dependencies are missing or changed:

```powershell
.\setup.bat
```

Then start the studio:

```powershell
.\start_studio.bat
```

Open http://127.0.0.1:5173. API documentation is available at http://127.0.0.1:8000/docs.

## 3. Smoke-test one short project

1. Create a new project with a simple, specific premise (for example, a hidden door appears under the school).
2. Generate the story. Confirm that the narration uses the premise and that the seven beats are distinct.
3. Edit one line, save the script, and approve it.
4. Open Voice Studio, generate a narration WAV, and play it.
5. Open Footage Library and import a short MP4/MKV gameplay clip that you recorded yourself. Set rights status to Owned.
6. Open Scene Studio and assign that clip to one scene. Leave another scene unassigned to verify the procedural fallback.
7. Render the project in Video Studio. Wait for FFmpeg to finish.
8. Play the MP4 from beginning to end with sound. Check vertical crop, motion, narration sync, captions, scene transitions and the ending.
9. Review the thumbnail and metadata.
10. Do not upload publicly during the smoke test. If testing YouTube OAuth, use Private visibility and approve the upload explicitly.

## 4. If rendering fails

- Check the backend terminal for the exact FFmpeg error.
- Run `ffmpeg -version` in a new PowerShell window.
- Confirm the selected clip plays in a normal media player.
- Try a shorter 5–10 second clip under 100 MB.
- Temporarily remove the clip assignment and render the procedural scene to isolate the footage path.
- Keep the render working directory and logs until the issue is diagnosed.

## 5. Launch gate

Do not call the studio production-ready until one full MP4 has been rendered and watched on the target Windows laptop. Do not connect or upload to YouTube until the Google OAuth flow has been tested and the user has reviewed the exact video and metadata.
