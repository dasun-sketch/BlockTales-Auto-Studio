# BlockTales Auto Studio

**Every Block Has a Story.**

A local-first creator workspace for Roblox-inspired YouTube Shorts, built for Windows 10 laptops with modest hardware.

## What works in this build

- React + Vite web interface
- FastAPI local backend and SQLite persistence
- Project library: create, list, update status and delete projects
- Hybrid story generation: optional OpenRouter model via local `.env` key, with offline template fallback
- Local story draft generator with a five-beat narrative structure
- Script editor: logline, hook and narration
- Scene planner: edit per-scene narration and visual direction
- ROOK asset library: upload and preview PNG/JPEG/WebP references by pose/expression slot
- Manual script approval and sequential rendering of approved batch items
- Windows SAPI narration through pyttsx3 (requires an installed Windows speech voice)
- Lightweight scene-card image generation with Pillow
- FFmpeg vertical MP4 renderer (720×1280, 30 FPS, H.264/AAC)
- Local export library and MP4 download endpoint
- YouTube Desktop OAuth connection, upload, privacy selection and private scheduled publishing (requires your own Google Cloud OAuth client)
- Production batch records and project assignment endpoint
- GitHub Actions checks for Python tests and frontend build

## Honest current limitations

- Online story assistance is optional and requires your own OpenRouter API key. Without it, the local template generator is used. Provider availability and free-model quotas are not guaranteed.
- Real-life story drafts are not fact-checked. Verify sources, dates, identities and claims before publishing.
- The renderer uses an uploaded ROOK front image when available (otherwise a geometric stand-in) and applies a simple camera zoom to scene cards. Rigged character animation, layered parallax and the final 2.5D Roblox production engine are not implemented.
- ROOK's final pose/face assets are not bundled yet.
- Batch rendering is manually started and runs synchronously, one approved project at a time. It is not an unattended background queue with pause/resume.
- YouTube publishing requires a Google Cloud project with YouTube Data API v3 enabled and a Desktop OAuth client JSON. It is never automatic: every upload requires a checkbox approval and typing PUBLISH.

## Requirements

- Windows 10 x64
- Python 3.10+
- Node.js 18+
- FFmpeg installed and available on PATH
- A Windows speech voice (for offline SAPI narration)

## Install and run

Clone the repository:

```powershell
git clone https://github.com/dasun-sketch/BlockTales-Auto-Studio.git
cd BlockTales-Auto-Studio
```

For a guided Windows setup, double-click `setup.bat`, then `start_studio.bat`. Or use the manual commands below.\n\nCreate the Python environment and install backend dependencies. The setup script also creates a local `.env` file from `.env.example`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open a second PowerShell window, then run the frontend:

```powershell
cd BlockTales-Auto-Studio\frontend
npm install
npm run dev
```

Open the local URL shown by Vite (normally http://127.0.0.1:5173). API documentation is at http://127.0.0.1:8000/docs.

## Optional online story AI\n\nOpen `.env` in the repository root and set `OPENROUTER_API_KEY` to your own key. `OPENROUTER_MODEL` defaults to `openrouter/free`. Leave the key blank to use the offline local template engine. Never commit your `.env` file.\n\n## YouTube publishing setup\n\n1. Open [Google Cloud Credentials](https://console.cloud.google.com/apis/credentials) and create or select a project.\n2. Enable **YouTube Data API v3** for that project.\n3. Configure the OAuth consent screen. If the app is in Testing mode, add your Google account as a test user.\n4. Create an OAuth Client ID with application type **Desktop app**, then download its JSON file.\n5. In BlockTales Studio → Publishing, upload that JSON and click **Connect YouTube**. Complete Google sign-in in the browser window.\n6. Select a rendered export, review its metadata and visibility, tick the approval checkbox, and type **PUBLISH** before uploading.\n\nOAuth client secrets are stored under the ignored `secrets/` folder and the token is stored under ignored `data/`. Do not share these files or commit them. YouTube API quota and Google verification policies apply.\n\n## FFmpeg

Install FFmpeg using a trusted Windows distribution and add its `bin` directory to your Windows PATH. Confirm in a new terminal:

```powershell
ffmpeg -version
```

## Data and output

- SQLite database: `data/blocktales.db`
- Render working files: `data/render_work/`
- MP4 exports: `exports/`
- Standalone narration WAVs: `exports/audio/`

All are local. Back up the `data` and `exports` folders if you want to preserve your projects and finished videos.

## Design and production defaults

- Channel: BlockTales
- Tagline: Every Block Has a Story.
- Main character: ROOK (BT-001)
- Visual direction: 2.5D
- Story AI direction: hybrid (local fallback first in this MVP)
- Publishing: explicit user approval
- Export: 720×1280, 30 FPS, H.264/AAC
- Processing target: sequential, one render at a time

## Safety

The backend binds to localhost by default. Do not expose it to the public internet without adding authentication and appropriate security controls. No upload is performed by the application.
