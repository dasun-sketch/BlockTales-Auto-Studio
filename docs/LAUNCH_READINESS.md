# BlockTales launch readiness

## Baseline inspected

Repository: `dasun-sketch/BlockTales-Auto-Studio`  
Baseline branch: `main`  
Baseline commit inspected: `91f7ad657448dac859ba93f12d362f9bef43391f`  
Working branch: `feat/production-ready-launch`

The current repository is already a functioning local-first creator studio foundation: React/Vite UI, FastAPI backend, SQLite project library, hybrid story generation, character/scene planning, Windows SAPI narration, Pillow/FFmpeg MP4 rendering, sequential batch queue, export review, thumbnail generation, and YouTube OAuth upload with explicit approval.

## Launch blockers to verify

- [ ] Actual local install succeeds on the target Windows 10 machine.
- [ ] FFmpeg is installed and discoverable.
- [ ] A full story can be generated, edited, saved and approved.
- [ ] Narration WAV can be generated and heard.
- [ ] A final MP4 renders and plays with audio.
- [ ] The MP4 is watched end-to-end; visual quality and pacing are acceptable.
- [ ] Thumbnail and metadata are reviewed.
- [ ] YouTube OAuth is configured and tested with a Private upload first.
- [ ] The user explicitly approves any public or scheduled upload.
- [ ] A backup is created before launch.

## Important scope reality

The baseline renderer is procedural Pillow imagery with a ROOK stand-in, four lightweight motion keyframes, camera movement and FFmpeg encoding. It does not capture Roblox gameplay, produce a fully rigged 3D animation, create independent character voices, or lip-sync dialogue. The current voice implementation uses one selected Windows SAPI voice for combined narration.

A production-ready first release must not hide these limitations. The immediate practical goal is a reliable 2.5D story pipeline with a rights-cleared asset intake path, not a high-end 3D engine that overwhelms an 8 GB integrated-graphics laptop.

## Day-one release definition

A launch candidate is complete only when it can:
1. Create and save an original story project.
2. Produce an editable beat/scene plan.
3. Generate and preview narration.
4. Assemble a vertical MP4.
5. Save an export and thumbnail.
6. Produce editable YouTube metadata.
7. Require a separate explicit approval before YouTube upload.
8. Pass a real end-to-end test on the target computer.

A dashboard-only success is not a release.
