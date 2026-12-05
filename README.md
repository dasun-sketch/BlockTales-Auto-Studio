# BlockTales Auto Studio

**Every Block Has a Story.**

A local-first creator workspace for Roblox-inspired YouTube Shorts, built for Windows 10 laptops with modest hardware.

## What works in this build

- React + Vite web interface
- FastAPI local backend and SQLite persistence
- Project library: create, list, update status and delete projects
- Local story draft generator with a five-beat narrative structure
- Script editor: logline, hook and narration
- Scene planner: edit per-scene narration and visual direction
- Windows SAPI narration through pyttsx3 (requires an installed Windows speech voice)
- Lightweight scene-card image generation with Pillow
- FFmpeg vertical MP4 renderer (720×1280, 30 FPS, H.264/AAC)
- Local export library and MP4 download endpoint
- Production batch records and project assignment endpoint
- GitHub Actions checks for Python tests and frontend build

## Honest current limitations

- The local story generator is a template-based fallback, not a connected generative AI model. A hybrid online provider adapter is a future integration.
- Real-life story drafts are not fact-checked. Verify sources, dates, identities and claims before publishing.
- The current renderer uses designed scene cards and a geometric ROOK stand-in. It is not the final animated 2.5D Roblox production engine.
- ROOK's final pose/face assets are not bundled yet.
- Batch records work, but there is no unattended batch worker/queue runner yet.
- YouTube OAuth upload and scheduling are not enabled. Publishing remains manual and approval-controlled.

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

Create the Python environment and install backend dependencies:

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

## FFmpeg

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
