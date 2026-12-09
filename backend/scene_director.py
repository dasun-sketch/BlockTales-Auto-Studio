from __future__ import annotations

import re
from typing import Any


_ACTION_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("RUN", (r"\b(?:run|runs|ran|running)\b", r"\brush(?:es|ed|ing)?\b", r"\brace(?:s|d|ing)?\b", r"\bsprint(?:s|ed|ing)?\b")),
    ("WALK", (r"\bwalk(?:s|ed|ing)?\b", r"\bapproach(?:es|ed|ing)?\b", r"\bfollow(?:s|ed|ing)?\b", r"\bstep(?:s|ped|ping)?\b")),
    ("SIT", (r"\bsit(?:s|ting)?\b", r"\bsat\b", r"\bseated\b")),
    ("STAND", (r"\bstand(?:s|ing)?\b", r"\bstood\b")),
    ("PICK_UP", (r"\bpick(?:s|ed)? up\b", r"\bgrab(?:s|bed|bing)?\b", r"\bcollect(?:s|ed|ing)?\b")),
    ("OPEN", (r"\bopen(?:s|ed|ing)?\b", r"\buncover(?:s|ed|ing)?\b")),
    ("POINT", (r"\bpoint(?:s|ed|ing)?\b", r"\baccus(?:e|es|ed|ing)\b", r"\bgesture(?:s|d|ing)?\b")),
    ("JUMP", (r"\bjump(?:s|ed|ing)?\b", r"\bleap(?:s|ed|ing)?\b", r"\bglide(?:s|d|ing)?\b")),
    ("FALL", (r"\bfall(?:s|en|ing)?\b", r"\bcollapse(?:s|d|ing)?\b", r"\bstumble(?:s|d|ing)?\b")),
    ("PUNCH", (r"\bpunch(?:es|ed|ing)?\b", r"\bhit(?:s|ting)?\b", r"\bstrike(?:s|s|d|ing)?\b", r"\bslam(?:s|med|ming)?\b")),
    ("HUG", (r"\bhug(?:s|ged|ging)?\b", r"\bembrace(?:s|d|ing)?\b")),
    ("CHEER", (r"\bcelebrat(?:e|es|ed|ing)\b", r"\bcheer(?:s|ed|ing)?\b", r"\bapplaud(?:s|ed|ing)?\b")),
    ("CRY", (r"\bcr(?:y|ies|ied|ying)\b", r"\bsob(?:s|bed|bing)?\b", r"\bweep(?:s|ing)?\b")),
    ("SHOCK", (r"\bshock(?:ed|s|ing)?\b", r"\bscream(?:s|ed|ing)?\b", r"\byell(?:s|ed|ing)?\b", r"\bshout(?:s|ed|ing)?\b", r"\bgasp(?:s|ed|ing)?\b")),
    ("FEAR", (r"\bafraid\b", r"\bterrifi(?:ed|es|ying)\b", r"\bpanic(?:s|ked|king)?\b")),
    ("LAUGH", (r"\blaugh(?:s|ed|ing)?\b", r"\bgiggl(?:e|es|ed|ing)\b")),
    ("DODGE", (r"\bdodg(?:e|es|ed|ing)\b", r"\bevade(?:s|d|ing)?\b")),
    ("SHRUG", (r"\bshrug(?:s|ged|ging)?\b",)),
    ("TURN", (r"\bturn(?:s|ed|ing)?\b", r"\bspin(?:s|ning)?\b")),
    ("LOOK", (r"\blook(?:s|ed|ing)?\b", r"\bnotice(?:s|d|ing)?\b", r"\bspot(?:s|ted|ting)?\b", r"\bwatch(?:es|ed|ing)?\b", r"\bstare(?:s|d|ing)?\b")),
)

_CAMERA_FRAMING_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("LOW_ANGLE", (r"\blow[- ]angle\b", r"\bworm.s.eye\b")),
    ("OVERHEAD", (r"\boverhead\b", r"\bbird.s.eye\b", r"\baerial\b")),
    ("OTS", (r"\bover.the.shoulder\b",)),
    ("CLOSE_UP", (r"\bclose.?up\b", r"\bcloseup\b")),
    ("WIDE", (r"\bwide\b", r"\bestablishing\b")),
)

_CAMERA_MOVE_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("TRACKING", (r"\btracking\b", r"\bfollow cam\b")),
    ("PUSH_IN", (r"\bpush.?in\b", r"\bdolly in\b", r"\bzoom in\b", r"\bpunch in\b")),
    ("PULL_OUT", (r"\bpull.?out\b", r"\bdolly out\b")),
    ("PAN", (r"\bpan\b",)),
    ("TILT", (r"\btilt\b",)),
    ("ORBIT", (r"\borbit\b",)),
)


def _first_match(text: str, rules: tuple[tuple[str, tuple[str, ...]], ...]) -> str | None:
    for token, patterns in rules:
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns):
            return token
    return None


def compile_scene_director(scene: dict[str, Any], cast: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Compile story prose into a conservative, deterministic action and camera cue plan.

    This is a compatibility layer for the offline story writer. Explicit typed events and
    authored shots always take precedence over heuristic inference.
    """
    cast_by_id = {str(item.get("id")): item for item in (cast or []) if item.get("id")}
    actor_ids = [str(value) for value in scene.get("characters", []) if str(value)]
    if not actor_ids:
        actor_ids = list(cast_by_id)[:1] or ["BT-001"]

    narration = str(scene.get("narration", "") or "")
    action_text = str(scene.get("action", scene.get("visual", "")) or "")
    dialogue = scene.get("dialogue", []) if isinstance(scene.get("dialogue", []), list) else []
    duration = max(3.0, min(30.0, float(scene.get("duration", 8) or 8)))

    explicit = scene.get("action_events")
    if isinstance(explicit, list) and explicit:
        action_events = explicit[:24]
    else:
        source = action_text + " " + " ".join(str(item.get("line", "")) for item in dialogue if isinstance(item, dict))
        action_events = []
        candidates: list[tuple[int, str, str]] = []
        for token, patterns in _ACTION_RULES:
            matches = [match for pattern in patterns for match in re.finditer(pattern, source, re.IGNORECASE)]
            if matches:
                match = min(matches, key=lambda item: item.start())
                candidates.append((match.start(), token, match.group(0)))
        candidates.sort(key=lambda item: item[0])
        planned_actions = candidates[:4]
        action_span = max(0.5, min(2.8, duration / max(1, len(planned_actions))))
        for sequence_index, (_, token, matched_text) in enumerate(planned_actions):
            actor = actor_ids[min(sequence_index, len(actor_ids) - 1)]
            action_events.append({
                "actor_id": actor,
                "action": token,
                "start_seconds": round(sequence_index * action_span, 2),
                "duration_seconds": round(action_span, 2),
                "intensity": 1.0,
                "source_text": matched_text,
            })
        if not action_events:
            action_events.append({
                "actor_id": actor_ids[0],
                "action": "TALK" if dialogue else "IDLE",
                "start_seconds": 0.0,
                "duration_seconds": round(duration, 2),
                "intensity": 0.5,
                "source_text": "dialogue" if dialogue else "default idle",
            })

    authored_shots = scene.get("shots")
    shots: list[dict[str, Any]] = []
    if isinstance(authored_shots, list) and authored_shots:
        for index, shot in enumerate(authored_shots[:12]):
            if not isinstance(shot, dict):
                continue
            framing = str(shot.get("framing", scene.get("camera", "medium")) or "medium")
            movement = str(shot.get("movement", "") or "")
            combined = framing + " " + movement
            shots.append({
                "shot": int(shot.get("shot", index + 1) or index + 1),
                "framing": _first_match(combined, _CAMERA_FRAMING_RULES) or "MEDIUM",
                "camera_action": _first_match(movement, _CAMERA_MOVE_RULES) or _first_match(framing, _CAMERA_MOVE_RULES) or "LOCKED",
                "subject_action": str(shot.get("action", action_text) or action_text)[:500],
                "duration_seconds": max(0.5, min(30.0, float(shot.get("duration", duration) or duration))),
                "hold_seconds": max(0.0, min(3.0, float(shot.get("hold", 0) or 0))),
            })
    if not shots:
        camera = str(scene.get("camera", "medium shot") or "medium shot")
        shots = [{
            "shot": 1,
            "framing": _first_match(camera, _CAMERA_FRAMING_RULES) or "MEDIUM",
            "camera_action": _first_match(camera, _CAMERA_MOVE_RULES) or "LOCKED",
            "subject_action": action_text[:500],
            "duration_seconds": round(duration, 2),
            "hold_seconds": 0.0,
        }]

    # Keep the shot timeline inside the scene duration used by the capture helper.
    total_shot_time = sum(item["duration_seconds"] for item in shots)
    if total_shot_time > duration and total_shot_time > 0:
        scale = duration / total_shot_time
        for item in shots:
            item["duration_seconds"] = round(max(0.5, item["duration_seconds"] * scale), 2)
        adjusted_total = sum(item["duration_seconds"] for item in shots)
        if adjusted_total > duration:
            shots[-1]["duration_seconds"] = round(max(0.5, shots[-1]["duration_seconds"] - (adjusted_total - duration)), 2)
    elif total_shot_time < duration:
        shots[-1]["duration_seconds"] = round(shots[-1]["duration_seconds"] + (duration - total_shot_time), 2)

    return {
        "scene_id": str(scene.get("id", scene.get("position", "scene"))),
        "duration_seconds": round(duration, 2),
        "actors": [{"actor_id": actor_id, "name": cast_by_id.get(actor_id, {}).get("name", actor_id)} for actor_id in actor_ids],
        "actions": action_events,
        "shots": shots,
        "audio": {
            "dialogue": [item for item in dialogue if isinstance(item, dict)][:12],
            "sfx": [str(value)[:120] for value in scene.get("sfx", [])[:12]] if isinstance(scene.get("sfx", []), list) else [],
        },
    }
