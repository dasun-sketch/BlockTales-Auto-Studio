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


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def build_story(title: str, concept: str, story_type: str = "fiction") -> dict:
    title = _clean(title) or "The Last Block"
    concept = _clean(concept) or "a player discovers a strange door hidden beneath the town"
    subject = concept.rstrip(".")
    if story_type == "real_life":
        scenes = [
            ("HOOK", f"What really happened when {subject}?"),
            ("CONTEXT", f"It began with a situation that seemed ordinary: {subject}."),
            ("PROBLEM", "Then one detail changed everything, and the people involved had to make a difficult decision."),
            ("TURN", "The key moment came when the full context finally became clear."),
            ("ENDING", "That is why the details matter. Before sharing a real story, verify names, dates and sources."),
        ]
        disclaimer = "Real-life draft: verify every factual claim and source before publication."
    else:
        scenes = [
            ("HOOK", f"Nobody in Blocktown expected this: {subject}."),
            ("SETUP", f"ROOK was just trying to get through an ordinary day when the mystery appeared: {subject}."),
            ("CONFLICT", "Every clue led to another locked door. The clock was running out, and the whole server was watching."),
            ("TURN", "Then ROOK noticed the one detail everyone else had ignored. The problem was not what it first seemed."),
            ("PAYOFF", "ROOK made one final move. The mystery was solved—but one tiny clue suggested the next adventure had already begun."),
        ]
        disclaimer = "Fictional story draft. ROOK is a placeholder character until the approved character model is installed."

    narration = " ".join(line for _, line in scenes)
    return {
        "title": title,
        "story_type": story_type,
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
        "HOOK": "Close-up, dramatic camera push-in, bold opening caption.",
        "CONTEXT": "Wide establishing shot of a block-style town; introduce ROOK.",
        "SETUP": "Medium shot; show the goal and a clear location.",
        "CONFLICT": "Low-angle shot; use stronger shadows and a moving background layer.",
        "PROBLEM": "Fast sequence of two simple shots; emphasise the obstacle.",
        "TURN": "Slow push-in on the clue; hold a short beat before the reveal.",
        "PAYOFF": "Wide final shot; resolve the question and leave a clean end frame.",
        "ENDING": "Final hero composition with room for a closing caption.",
    }
    return visuals.get(beat, "Medium shot with a readable caption and clear subject.")


def validate_story(story: dict) -> list[str]:
    errors = []
    if len(story.get("narration", "").split()) < 35:
        errors.append("Narration is very short; add more detail before export.")
    if len(story.get("scenes", [])) < 3:
        errors.append("A short needs at least three scenes.")
    if any(not scene.get("narration", "").strip() for scene in story.get("scenes", [])):
        errors.append("Every scene needs narration.")
    return errors
