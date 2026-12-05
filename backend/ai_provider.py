def is_configured() -> bool:
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())


from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def generate_with_openrouter(title: str, concept: str, story_type: str) -> dict | None:
    """Optional online story generation. Returns None when no API key is configured."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return None
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
    kind = "real-life" if story_type == "real_life" else "fictional"
    prompt = (
        "Create a concise YouTube Shorts story plan for the BlockTales channel. "
        "Return ONLY valid JSON with keys: logline, hook, narration, disclaimer, scenes. "
        "scenes must be an array of exactly five objects with keys position, beat, narration, visual, duration. "
        "Use beats HOOK, SETUP, CONFLICT, TURN, PAYOFF. Narration should sound natural when read aloud, "
        "be suitable for a 35–60 second Short, and avoid unsupported claims. "
        "The recurring protagonist is ROOK, a block-style character. "
        f"Story type: {kind}. Title: {title}. Concept: {concept}. "
        "For real-life topics, do not invent facts, names, dates or quotes; mark unknown details for verification."
    )
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a careful short-form story editor. Output valid JSON only."},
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
        for index, scene in enumerate(scenes):
            scene["position"] = index + 1
            scene.setdefault("duration", max(5, min(14, round(len(scene.get("narration", "").split()) / 2.4))))
            scene.setdefault("visual", "Block-style cinematic scene.")
        result.setdefault("disclaimer", "AI-assisted draft. Review all details before publishing.")
        result.setdefault("logline", concept)
        result.setdefault("hook", scenes[0].get("narration", ""))
        result["narration"] = " ".join(scene.get("narration", "").strip() for scene in scenes)
        return result
    except (urllib.error.URLError, TimeoutError, KeyError, ValueError, TypeError, IndexError):
        return None
