# BlockTales production workflow

## 1. Create and approve a story
1. Create a project in Story Studio and choose fiction or real-life draft.
2. Generate a five-beat story with the optional OpenRouter provider or local fallback.
3. **ROOK narrates every story in first person.** The script should sound like ROOK speaking directly to the viewer: "I thought...", "I went...", "I couldn't believe...", "Then I realised...". Avoid detached narration such as "ROOK walked..." or "He discovered...".
4. Edit the logline, hook, narration and scene visual directions while preserving ROOK's voice.
5. Save the script. Review every line and approve it for production.
6. For real-life topics, ROOK is the storyteller, not a claimed eyewitness. Independently verify sources, identities, dates, permissions and factual claims. The generator is not a fact-checker.

## 2. Prepare the recurring character
1. Open Character Studio.
2. Upload approved ROOK (BT-001) front and expression/pose images.
3. Keep the hair, hoodie, emblem, face and proportions consistent.
4. The current renderer composites these images as scene foregrounds; it does not rig them into skeletal animation. The procedural stand-in receives a subtle four-frame looping idle sway while the camera moves.

## 3. Produce narration and video
1. Generate the Windows SAPI narration WAV in Voice Studio. The generated narration is the same first-person ROOK script saved in Story Studio.
2. Listen to the file and correct awkward wording or pronunciation in the script.
3. Render a project directly in Video Studio, or assign approved projects to a batch.
4. Queue the batch. The local persistent worker renders one project at a time.
5. Monitor the queue in Batch Manager. Live FFmpeg progress is displayed while a render runs. Pause holds remaining jobs after the current render; resume continues the queue. Failed jobs can be retried.
6. Preview the MP4 inside Video Studio, then download it if you want to review it in another player.

## 4. Export profile
- Vertical 720 × 1280
- 30 FPS
- H.264 video, AAC audio
- Scene timing apportioned from narration length
- Each render receives a unique filename so earlier exports are retained

## 5. Publish with explicit approval
1. Configure YouTube Data API v3 and a Google Desktop OAuth client.
2. Upload the client JSON in Publishing and connect the channel.
3. Select the exact export and check the title, description, tags and visibility.
4. Declare whether the video is made for kids. Choose accurately for each upload; this setting affects YouTube's audience classification.
5. If scheduling, keep the upload private and choose the scheduled time.
6. Tick the approval checkbox and type PUBLISH.
7. Verify the uploaded video in YouTube Studio.

Production approval does not approve publishing. The app never automatically publishes a public video.

## Current technical boundaries
- The visual renderer creates procedural block-world scene cards with camera movement and a subtle looping four-keyframe idle sway for the procedural ROOK stand-in. It is a lightweight 2.5D-style composition, not a full 3D Roblox scene renderer, a skeletal character rig, or gameplay capture.
- Uploaded ROOK artwork is composited, not automatically animated.
- Voice quality depends on the Windows SAPI voice installed on the computer.
- OpenRouter is optional; free model availability and quotas are not guaranteed. Online drafts are discarded if any scene fails the first-person ROOK voice check, then the local first-person draft is used.
- Rendering is local and sequential to protect modest hardware. Queue records persist in SQLite and interrupted running jobs are re-queued at the next backend startup.

## 6. Back up your work
1. Open Settings.
2. Choose Download full backup.
3. Store the ZIP archive somewhere separate from the laptop.
4. The archive includes the database, exports and assets. It excludes OAuth tokens, OAuth client secrets and API keys; reconnect YouTube and restore your local .env settings separately.
