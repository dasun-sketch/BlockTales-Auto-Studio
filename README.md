# BlockTales Auto Studio

**Every Block Has a Story.**

Release: **0.7.0**

A local-first production workspace for developing original Roblox-style animated mini-stories. Designed for Windows laptops with modest hardware, sequential rendering, offline fallbacks, and explicit publishing approval.

## Production features

- React + Vite creator interface and FastAPI local API.
- SQLite project library for ideas, scripts, scenes, batches, exports and upload history.
- Hybrid story generation: optional OpenRouter model with an offline template fallback.
- **First-person ROOK narration by default:** every story is told directly by ROOK using an "I / me / my" voice, like a personal Roblox story Short. Online drafts that drift into detached third-person narration are rejected in favour of the local first-person fallback.
- Character-led story packages with a persistent cast bible, first-person ROOK narration, attributed character dialogue, scene locations/actions, camera directions, shot lists and sound-effect cues.
- Hybrid online story writing validates the cast and stageable storyboard; offline fallback supplies a seven-beat mini-story template.
- ROOK (BT-001) character reference library with one-step reference-sheet import (front, side, back, idle and action crops), transparent-background extraction, safe pose/expression replacement, plus a built-in procedural stand-in with beat-specific idle, surprised, angry and happy poses.
- Selectable Windows SAPI narrator with per-project voice, speaking-rate and volume settings; voice choices are used for both WAV previews and final MP4 renders.
- Standalone hybrid 2.5D animated scene renderer: location-specific school/home/forest/basement/library/town environments, multiple persistent Roblox-proportion cast avatars, procedural walk/run/jump movement, eight animated keyframes per scene, cinematic framing, narration captions and FFmpeg H.264/AAC export. No Roblox Studio window capture is required for the primary renderer.
- Narration-aware scene timing and uniquely named export versions, so re-renders do not overwrite older files.
- Persistent sequential render queue with job history, automatic recovery of interrupted jobs, pause/resume, retry for failed jobs, duplicate-render protection, and live FFmpeg progress.
- In-studio MP4 preview and export review before download or publishing.
- Portable full-project backup download covering the SQLite database, exports and character assets; external credentials are intentionally excluded.
- Safe ROOK asset replacement and per-slot deletion.
- Story-based YouTube metadata drafts for editable titles, descriptions, hashtags and tags.
- YouTube Desktop OAuth connection, private/unlisted/public upload options, and private scheduled uploads.
- Separate production approval and publishing approval. No automatic public upload.
- GitHub Actions checks for backend tests and frontend production build.

## Roblox Studio scene generation (experimental)

BlockTales now includes an optional local Roblox Studio plugin that reads a saved story manifest and builds staged 3D block-world scenes for each beat. It creates simple cast stand-ins, location dressing, scene labels, camera anchors and a Play Solo camera sequence.

- Plugin source: `roblox-plugin/BlockTalesSceneBuilder.plugin.lua`
- Setup and limitations: [Roblox Studio bridge](docs/ROBLOX_STUDIO_BRIDGE.md)
- Local manifest API: `GET /api/roblox/manifest/{project_id}`

**Capture bridge:** `tools/roblox_capture.py` captures the separate Roblox Play Solo client on Windows through FFmpeg `gdigrab`; `POST /api/projects/{project_id}/roblox-capture` then adds the saved narration, scene-synced captions, portrait crop and final MP4 export. See [Roblox capture workflow](docs/ROBLOX_CAPTURE.md). Studio scene generation and starting Play Solo still require user interaction, and the capture helper has not yet been runtime-tested on the target laptop. Characters remain lightweight block rigs with camera-led staging rather than polished R15 animation.

## Important production boundaries

This is a functioning creator studio, not a cloud rendering farm. It is optimized for one local render at a time to avoid overwhelming lower-spec laptops.

- **2.5D maturity:** current renderer composes scene cards and uses camera movement. It is not a fully rigged 3D/2.5D character animation system, and it does not create authentic Roblox gameplay footage.
- **ROOK artwork:** uploaded images are used as reference/pose images. They are not automatically rigged. Supply approved ROOK artwork to avoid the geometric placeholder.
- **Voice acting:** the current audio engine still synthesizes the combined ROOK narration using one selected Windows SAPI voice. Supporting-character dialogue is stored as attributed performance direction, but is not yet separately voice-cast or lip-synced.
- **Real-life stories:** generated drafts are not fact-checked. ROOK narrates as a storyteller and must not imply he witnessed a real event; verify sources, identities, dates, permissions and claims before publication.
- **Online AI:** OpenRouter requires your own API key. Model availability and free quotas are controlled by the provider and are not guaranteed.
- **YouTube:** requires a Google Cloud project, YouTube Data API v3 and a Desktop OAuth client JSON. Google API quota and consent-screen policies apply.
- **Queue operation:** queued jobs persist in SQLite and resume after a normal backend restart. The current render is allowed to finish when a batch is paused. Closing Windows or forcibly terminating FFmpeg can interrupt the active job; it is recovered and retried on the next backend start.
- **Backups:** use Settings → Download full backup. The archive includes the database, exports and assets but deliberately excludes OAuth tokens, OAuth client secrets, .env and API keys. Reconnect external services after restoring a backup.

## Requirements

- Windows 10 x64
- Python 3.10+
- Node.js 18+
- FFmpeg installed and available on PATH
- A Windows speech voice for offline SAPI narration

## Install and run

Clone the repository:

~~~powershell
git clone https://github.com/dasun-sketch/BlockTales-Auto-Studio.git
cd BlockTales-Auto-Studio
~~~

Run the guided setup and launcher from the project root:

~~~powershell
.\setup.bat
.\start_studio.bat
~~~

The studio opens at http://127.0.0.1:5173. API documentation is at http://127.0.0.1:8000/docs.

## First production workflow

1. Create a project and describe the story concept.
2. Generate a complete ROOK-led mini-story. Review the cast bible, character dialogue, scene locations, actions, camera directions and sound cues. Edit the narration so it sounds natural aloud.
3. Save and approve the script for production.
4. Upload ROOK reference images in Character Studio.
5. Generate a narration WAV and listen to it.
6. Render one project directly in Video Studio, or add approved projects to a batch.
7. In Batch Manager, queue approved projects. The persistent worker processes one video at a time.
8. Review the exported MP4 before publishing.
9. Connect YouTube and complete the separate upload approval flow.

See [Production workflow](docs/PRODUCTION_WORKFLOW.md) for the full checklist.

## Optional online story AI

Open the .env file in the repository root and set your own OPENROUTER_API_KEY. OPENROUTER_MODEL defaults to openrouter/free. Leave the key blank to use the local first-person template generator. Online drafts are accepted only when each beat contains first-person narration. Never commit your .env file.

## YouTube publishing setup

1. Open [Google Cloud Credentials](https://console.cloud.google.com/apis/credentials) and create or select a project.
2. Enable **YouTube Data API v3**.
3. Configure the OAuth consent screen. If the app is in Testing mode, add your Google account as a test user.
4. Create an OAuth Client ID with application type **Desktop app**, then download its JSON file.
5. In BlockTales Studio → Publishing, upload that JSON and click **Connect YouTube**.
6. Select an export, review its metadata and visibility, explicitly declare whether the video is made for kids, tick the approval checkbox, and type **PUBLISH** before uploading.

OAuth client secrets are stored under the ignored secrets/ folder and the token is stored under ignored data/. Do not share these files or commit them.

## FFmpeg

Install FFmpeg from a trusted Windows distribution and add its bin directory to PATH. Confirm in a new terminal:

~~~powershell
ffmpeg -version
~~~

## Local data

- SQLite database: data/blocktales.db
- Render working files: data/render_work/
- MP4 exports: exports/
- Standalone narration WAVs: exports/audio/
- ROOK assets: assets/characters/rook/
- OAuth credentials: secrets/ and data/

Use Settings → Download full backup to create a portable archive. Keep .env and OAuth files private; they are not included in backups.

## Default production profile

| Setting | Default |
|---|---|
| Channel | BlockTales |
| Tagline | Every Block Has a Story. |
| Mascot / narrator | ROOK · BT-001 |
| Story POV | First person, told by ROOK |
| Visual direction | Hybrid Roblox-style 2.5D animated scenes |
| Story AI | Hybrid online + local fallback |
| Narration | Windows SAPI |
| Publishing | Explicit approval required |
| Export | 720 × 1280 · 30 FPS · H.264/AAC |
| Processing | One render at a time |

## Security

The backend binds to localhost by default. Do not expose it to the public internet without authentication, CSRF protections and an appropriate deployment configuration. Keep API keys, OAuth client JSON and OAuth tokens out of source control.
