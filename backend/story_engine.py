from __future__ import annotations

import math
import re

STRUCTURE = [
    ("HOOK", "Open with a surprising moment that makes the viewer ask a question."),
    ("SETUP", "Introduce the character, place and goal."),
    ("CONFLICT", "Make the goal difficult with a clear obstacle."),
    ("TURN", "Reveal an unexpected choice or piece of information."),
    ("PAYOFF", "Resolve the central question with a memorable final beat."),
]

FIRST_PERSON_RULE = (
    "ROOK is the on-screen storyteller and speaks directly to the viewer in first person. "
    "Write as ROOK saying I, me, my and we where natural. Every scene must sound like ROOK "
    "personally telling the story, not an outside narrator describing ROOK as 'he' or 'ROOK'."
)


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def build_story(title: str, concept: str, story_type: str = "fiction") -> dict:
    title = _clean(title) or "The Last Block"
    concept = _clean(concept) or "I discovered a strange door hidden beneath the town"
    subject = concept.rstrip(".")
    if story_type == "real_life":
        scenes = [
            ("HOOK", f"I need to tell you about {subject}. The ending is not what you would expect."),
            ("CONTEXT", f"I came across this real story, and it began with an ordinary situation: {subject}."),
            ("PROBLEM", "As the details unfolded, I learned that one decision changed everything for the people involved."),
            ("TURN", "The detail that changed how I understood the story was easy to miss at first."),
            ("PAYOFF", "That is why I want you to hear the full context. I still need verified sources for every name, date and claim before this story is published."),
        ]
        disclaimer = "Real-life story draft narrated by ROOK. ROOK is the storyteller, not a claimed real-world witness. Verify every factual claim, source, name and date before publication."
    else:
        scenes = [
            ("HOOK", f"I thought this was going to be a normal day in Blocktown, but then I discovered something impossible: {subject}."),
            ("SETUP", "My first instinct was to walk away, but I knew I had to find out what was hiding there."),
            ("CONFLICT", "I followed every clue, but each one led me to another locked door. The clock was running out, and the whole server was watching me."),
            ("TURN", "Then I noticed the one detail everyone else had ignored. I realised the problem was not what I had first thought."),
            ("PAYOFF", "I made one final move, and the mystery was solved. But just before I left, I spotted one tiny clue that told me my next adventure had already begun."),
        ]
        disclaimer = "Fictional first-person story told by ROOK."
    narration = " ".join(line for _, line in scenes)
    return {
        "title": title,
        "story_type": story_type,
        "narrator": "ROOK",
        "point_of_view": "first_person",
        "logline": subject,
        "hook": scenes[0][1],
        "narration": narration,
        "disclaimer": disclaimer,
        "scenes": [
            {"position": index + 1, "beat": beat, "narration": line,
             "visual": _visual_for(beat, line), "duration": max(5, min(14, math.ceil(len(line.split()) / 2.4)))}
            for index, (beat, line) in enumerate(scenes)
        ],
    }


def _visual_for(beat: str, line: str) -> str:
    visuals = {
        "HOOK": "Close-up of ROOK facing the viewer; dramatic camera push-in and bold opening caption.",
        "CONTEXT": "Wide establishing shot of a block-style town; show the location ROOK is describing.",
        "SETUP": "Medium shot of ROOK moving toward the goal; keep the environment readable.",
        "CONFLICT": "Low-angle shot of ROOK facing the obstacle; stronger shadows and a moving background layer.",
        "PROBLEM": "Fast sequence of two simple shots; show the obstacle from ROOK's perspective.",
        "TURN": "Slow push-in on the clue, then ROOK's reaction; hold before the reveal.",
        "PAYOFF": "Wide final shot with ROOK in frame; resolve the question and leave a clean end frame.",
        "ENDING": "Final ROOK hero composition with room for a closing caption.",
    }
    return visuals.get(beat, "Medium shot with ROOK visible, readable captions and a clear subject.")


def validate_story(story: dict) -> list[str]:
    errors = []
    narration = story.get("narration", "")
    if len(narration.split()) < 35:
        errors.append("Narration is very short; add more detail before export.")
    if len(story.get("scenes", [])) < 3:
        errors.append("A short needs at least three scenes.")
    if any(not scene.get("narration", "").strip() for scene in story.get("scenes", [])):
        errors.append("Every scene needs narration.")
    if story.get("point_of_view", "first_person") != "first_person":
        errors.append("BlockTales stories must use ROOK's first-person point of view.")
    return errors
