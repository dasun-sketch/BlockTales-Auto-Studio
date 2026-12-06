from __future__ import annotations

import json
import os
import re
import urllib.request


def is_configured() -> bool:
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())


def _has_rook_first_person(scenes: list[dict]) -> bool:
    """Reject online drafts that drift into detached third-person narration."""
    pronouns = re.compile(r"\b(i|i'm|i’ve|i'd|i'll|me|my|mine|we|we're|we've|our|us)\b", re.I)
    return all(pronouns.search(str(scene.get("narration", ""))) for scene in scenes)


def generate_with_openrouter(title: str, concept: str, story_type: str) -> dict | None:
    """Optional online first-person ROOK story generation."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return None
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
    kind = "real-life" if story_type == "real_life" else "fictional"
    prompt = (
        "Create a concise YouTube Shorts story plan for the BlockTales channel. "
        "Return ONLY valid JSON with keys: logline, hook, narration, disclaimer, scenes. "
        "scenes must be an array of exactly five objects with keys position, beat, narration, visual, duration. "
        "Use beats HOOK, SETUP, CONFLICT, TURN, PAYOFF. Narration should be natural aloud and suitable for a 35–60 second Short. "
        "MANDATORY POV: ROOK himself tells the entire story directly to the viewer in FIRST PERSON. "
        "Every one of the five scene narration fields MUST contain first-person language such as I, me, my or we. "
        "Write like popular Roblox story Shorts: conversational, personal, emotionally engaging, with ROOK saying things like "
        "'I thought...', 'I went...', 'I couldn't believe...', 'Then I realised...'. "
        "Never narrate ROOK from outside as 'ROOK did...' or 'he went...'. ROOK is the narrator and protagonist. "
        "Keep all five beats in ROOK's own voice, not a detached documentary voice. "
        "The recurring protagonist is ROOK, a block-style character. "
        f"Story type: {kind}. Title: {title}. Concept: {concept}. "
        "For real-life topics, ROOK is only the storyteller and must not pretend to have witnessed or personally experienced the real event. "
        "Use honest framing such as 'I came across this story'. Do not invent facts, names, dates or quotes; mark unknown details for verification."
    )
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a careful Roblox Shorts storyteller writing entirely in ROOK's first-person voice. Output valid JSON only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.75,
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://127.0.0.1:5173",
            "X-Title": "BlockTales Auto Studio",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=35) as response:
            payload = json.loads(response.read().decode("utf-8"))
        raw = payload["choices"][0]["message"]["content"].strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        result = json.loads(raw)
        scenes = result.get("scenes")
        if not isinstance(scenes, list) or len(scenes) != 5:
            return None
        if not _has_rook_first_person(scenes):
            return None
        for index, scene in enumerate(scenes):
            scene["position"] = index + 1
            scene.setdefault("duration", max(5, min(14, round(len(scene.get("narration", "").split()) / 2.4))))
            scene.setdefault("visual", "Block-style cinematic scene with ROOK on screen.")
        result.setdefault("disclaimer", "AI-assisted first-person ROOK draft. Review all details before publishing.")
        result.setdefault("logline", concept)
        result.setdefault("hook", scenes[0].get("narration", ""))
        result["narrator"] = "ROOK"
        result["point_of_view"] = "first_person"
        result["narration"] = " ".join(scene.get("narration", "").strip() for scene in scenes)
        return result
    except Exception:
        return None
