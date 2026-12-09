# BlockTales launch readiness

## Baseline inspected

Repository: `dasun-sketch/BlockTales-Auto-Studio`  
Baseline branch: `main`  
Baseline commit inspected: `91f7ad657448dac859ba93f12d362f9bef43391f`  
Working branch: `feat/production-ready-launch`

The current repository is already a functioning local-first creator studio foundation: React/Vite UI, FastAPI backend, SQLite project library, hybrid story generation, character/scene planning, Windows SAPI narration, Pillow/FFmpeg MP4 rendering, sequential batch queue, export review, thumbnail generation, and YouTube OAuth upload with explicit approval.

## 0.8.0 branch additions

- Premise-aware offline fiction archetypes replace the repeated single-plot fallback.
- Footage Library stores local clips with source, creator, rights, license and attribution metadata.
- Scene Studio can assign owned, permissioned or licensed clips to scenes; FFmpeg crops/loops or trims them for vertical output.
- Scene-synced captions are burned into the render from approved narration text.
- Reference and production skill pack, format presets, OBS capture guide and Windows smoke-test checklist are included.
- Batch queue validation now checks the saved story hook.

GitHub Actions passed backend unit tests (including footage library and caption overlay tests) and the frontend production build on commit 666e76fe8cd0b197cbe9a766f63243466e0d01f5. The final changelog-only correction does not change runtime code. The Windows end-to-end render and YouTube OAuth flow remain untested on the target laptop.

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

The renderer combines procedural Pillow imagery with a ROOK stand-in, four lightweight motion keyframes, camera movement, scene-synced burned-in captions and optional imported gameplay clips. The footage library does not capture Roblox gameplay; the user must record or obtain rights-cleared clips. Assigned source audio is not mixed into the final export. The studio does not produce fully rigged 3D animation, independent character voices or lip sync. The current voice implementation uses one selected Windows SAPI voice for combined narration.

A production-ready first release must not hide these limitations. See [Windows launch smoke test](WINDOWS_LAUNCH_SMOKE_TEST.md) for the required target-machine verification. The immediate practical goal is a reliable 2.5D story pipeline with a rights-cleared asset intake path, not a high-end 3D engine that overwhelms an 8 GB integrated-graphics laptop.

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
