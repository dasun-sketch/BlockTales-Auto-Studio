# Footage sourcing for BlockTales

BlockTales uses YouTube links to study reference styles. A reference URL is not a license to reuse that creator's footage, audio, characters, dialogue or edits.

## Recommended launch workflow

1. Record original Roblox gameplay specifically for BlockTales.
2. Create reusable clips: walk, run, turn, jump, chase, classroom/hallway movement, reaction, reveal and establishing shots.
3. Store original captures in the local footage folder.
4. Import clips into Footage Library and record source and rights information.
5. Assign each clip to matching scenes in Scene Studio.
6. Keep the original source file; the renderer works from the local library copy.

## Recording with OBS Studio

Keep the first capture session lightweight:

1. Add Game Capture for the Roblox window. If it fails, use Window Capture.
2. Set Output (Scaled) Resolution to 1280×720 and Common FPS Value to 30. OBS recommends 720p/30 as a sensible starting point and notes that 60 fps can be significantly more demanding.
3. Use a hardware encoder only if OBS exposes one and a short test recording plays smoothly. Otherwise use a faster software preset and lower output resolution if the game stutters.
4. Keep the avatar and important action near the center of the frame. BlockTales crops landscape clips to vertical 9:16.
5. Record 10–20 second takes with a few seconds of handles before and after the action.
6. Mute game music and voice chat for the first workflow. BlockTales currently uses generated narration and does not mix source gameplay audio into the final export.

Roblox's current Terms require you to have the rights needed for content you provide. Do not record or publish third-party copyrighted material, private information, or music without the relevant rights. Review the [Roblox Terms of Use](https://www.roblox.com/termsofuse) and [OBS recording guide](https://obsproject.com/kb/OBS-Studio-Overview) before capture.

## Recording options

- Roblox gameplay: record gameplay you control with OBS.
- Roblox Studio: use only if it runs reliably on the target computer; it is not a launch dependency.
- Licensed stock: use only for generic inserts where the license permits monetized YouTube use. Preserve attribution and license records.

## Never do this

- Do not download the supplied reference Shorts and use them as scene footage, audio or a base for edits.
- Do not use reposted clips with unclear ownership.
- Do not import music or sound effects without clear usage rights.
- Do not use assets marked non-commercial or editorial-only for monetized uploads unless you have separate permission.

## Current app capability and limitation

The 0.8.0 branch adds a local footage library with source/rights metadata and per-scene clip assignment. The renderer converts assigned clips to lightweight frames, crops them to 9:16 and loops or trims them to the scene duration. It does not capture gameplay automatically, synthesize new Roblox gameplay, provide a full 3D animation compositor, or mix source clip audio into the final video.
