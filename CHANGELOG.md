# Changelog

## 0.8.0 — 2026-12-09

- Replaced the repeated offline fiction fallback with premise-aware seven-beat archetypes for mystery, competition, friendship/conflict and general premises.
- Added a local footage library with source, creator, rights status, license and attribution metadata.
- Added per-scene assignment of owned, permissioned or licensed clips and a lightweight FFmpeg 9:16 crop/loop/trim path.\n- Added narration-derived, scene-synced burned-in captions with high-contrast styling.
- Added a Footage Library UI and scene-level gameplay clip selector.
- Added tests for footage listing, local-path privacy, assigned-asset deletion protection and unassigned-asset deletion.
- Added original BlockTales production skills for reference analysis, shot direction, 2.5D scene planning, footage rights and format presets.
- Documented the supplied YouTube references, a sample video breakdown, OBS capture guidance and the Windows launch smoke test.
- Fixed batch queue validation to include the saved story hook when checking approved scripts.

## Unreleased
- Reworked story generation around original character-led Roblox mini-stories with ROOK as first-person narrator.
- Added reusable ROOK/MILO/antagonist cast bible, character personality and visual identity descriptions, voice direction, scene locations, visible actions, camera framing, shot lists, attributed dialogue and sound-effect cues.
- Added strict validation for first-person narration, cast metadata, story length and stageable scene actions.
- Added cast bible and scene-by-scene storyboard review panels to Story Studio.
- Documented current audio and visual production limitations accurately.

## 0.7.0
- Added a subtle looping four-keyframe idle sway to procedural ROOK during scene playback.
- Thumbnail generation now uses uploaded ROOK pose art when available, with the procedural stand-in as fallback.
- Added story-based YouTube metadata drafts with editable title, description and tags.
- Added real-life story verification reminder to generated metadata.
- Added one-click 1280×720 YouTube thumbnail generation from saved project title and story hook.
- Added a thumbnail preview and download in Video Studio.
- Added backend coverage for thumbnail dimensions and JPEG output.
- Kept thumbnail rendering lightweight with Pillow; no 3D runtime or external service required.

## 0.6.0

- Added beat-aware procedural ROOK poses and expressions for the built-in character stand-in.
- Added selectable Windows SAPI voices, male-voice preference when available, and per-project speaking-rate and volume controls.
- Persisted narrator settings in SQLite with an additive migration for existing projects.
- Applied the selected narrator settings to both preview WAVs and final MP4 renders.
- Added live FFmpeg progress reporting to the persistent render queue.
- Added in-studio MP4 preview and full-project ZIP backups.
- Added safe ROOK asset replacement/deletion and cache-aware previews.
- Prevented duplicate batch renders and tightened project approval/deletion checks.
- Required an explicit YouTube made-for-kids audience declaration before upload.
- Improved YouTube token validity reporting and OAuth client validation.

## 0.5.0

- Added selectable narrator voice and per-project voice settings.
- Added live render queue progress, backup downloads and in-app export review.
- Added safer project and character asset management.

## 0.4.0

- Added persistent sequential rendering, batch pause/resume/retry, export preview and project backup.
