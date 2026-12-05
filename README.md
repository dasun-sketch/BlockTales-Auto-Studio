# BlockTales Auto Studio

**Every Block Has a Story.**

A local-first production workspace for creating Roblox-inspired YouTube Shorts. The application is designed for a modest Windows laptop: one active job at a time, lightweight tooling, and no local large-language-model requirement.

## Phase 1 status

This first implementation provides:
- React + Vite dashboard
- FastAPI local API
- SQLite persistence for projects and production batches
- Project and batch creation/listing
- Health and studio overview endpoints
- Dark charcoal, off-white and restrained crimson interface

Not implemented yet: story generation, ROOK assets, scene rendering, narration, FFmpeg exports, YouTube publishing. These are planned phases, not current capabilities.

## Requirements

- Windows 10 x64
- Python 3.10+
- Node.js 18+
- npm

## Run the backend

Open PowerShell in the repository:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## Run the frontend

In a second PowerShell window:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite (normally http://localhost:5173).

The frontend expects the API at http://127.0.0.1:8000. Set `VITE_API_URL` if you need a different local URL.

## Data location

SQLite database: `data/blocktales.db` (created automatically on first backend start).

## Safety and publishing

Publishing is intentionally not automated in Phase 1. Future upload/scheduling actions will require explicit user approval.

## Project direction

- Brand: BlockTales
- Mascot: ROOK (BT-001); permanent appearance rules are documented in the project plan, but no model assets are included yet.
- Visual production: lightweight 2.5D
- Story AI: hybrid online assistance + local fallback
- Publishing: approval required
- Initial export target: 720x1280, 30 FPS, H.264/AAC
- Batch processing: sequential, one job at a time
