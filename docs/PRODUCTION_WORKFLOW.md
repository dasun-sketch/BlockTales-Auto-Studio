# BlockTales production workflow

## Creative development
1. Create a project with a premise and story type.
2. Generate a character-led mini-story with ROOK narrating in first person. Without OpenRouter, the local generator selects a premise-aware story archetype.
3. Review the cast bible: stable character IDs, roles, personalities, visual identities and voice directions.
4. Review every scene's location, visible action, camera framing, shot list, attributed dialogue and sound-effect cues.
5. Edit the narration and approve the script only when it sounds natural when spoken aloud.

## Story quality rules
- Open with an event, question or consequence, not a generic introduction.
- ROOK speaks in natural first person, using contractions and varied sentence lengths.
- Avoid repeated transition phrases, redundant restatements and generic plot summaries.
- Supporting characters should have distinct goals and ways of speaking.
- Dialogue should reveal personality or change what happens.
- Every scene needs a concrete location and visible action.
- Escalate the conflict, make the twist understandable, give ROOK a consequential choice and resolve the emotional question.
- Real-life stories must not imply ROOK witnessed the event; verify factual claims.

## Production
1. Upload approved ROOK reference images.
2. Generate the available ROOK narration WAV and listen for pronunciation.
3. Render the current lightweight vertical preview, inspect it and adjust the script.
4. Generate story-based metadata and review the title, description and tags.
5. Use the persistent sequential batch queue for approved projects.
6. Review every export before publishing.
7. YouTube publishing requires separate explicit approval.

## Current limitations
- The production bible stores attributed dialogue and voice direction, but current audio synthesis only renders combined ROOK narration in one Windows SAPI voice. Supporting character lines are not separately voice-cast or lip-synced.
- Video rendering combines procedural Pillow scene composition with optional imported gameplay clips. It is not a full Roblox 3D scene renderer or a multi-character animation system; imported clip audio is not mixed into the final export.
- Full 3D animation requires character rigs, animation assets and capable rendering hardware. The current 8 GB Intel HD 5500 laptop is intended for story development, voice previews and lightweight rendering, not complex local 3D scenes.
- OpenRouter and YouTube integrations require the user's own credentials and authorization.
