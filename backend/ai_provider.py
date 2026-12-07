from __future__ import annotations
import json, os, re, urllib.request

def is_configured():
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())

def _has_rook_first_person(scenes):
    pronouns = re.compile(r"\b(i|i'm|i’ve|i'd|i'll|me|my|mine|we|we're|we've|our|us)\b", re.I)
    return len(scenes) >= 6 and all(pronouns.search(str(s.get("narration", ""))) for s in scenes)

def _validate_story_payload(result):
    scenes = result.get("scenes")
    return (isinstance(scenes, list) and _has_rook_first_person(scenes)
            and len(" ".join(str(s.get("narration", "")) for s in scenes).split()) >= 100
            and isinstance(result.get("cast"), list) and len(result["cast"]) >= 2
            and all(s.get("location") and s.get("action") for s in scenes))

def generate_with_openrouter(title, concept, story_type):
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return None
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
    kind = "real-life" if story_type == "real_life" else "fictional"
    prompt = (
        "Create an original Roblox animated mini-story for BlockTales. Return JSON only with keys logline, hook, narration, disclaimer, cast, target_duration_seconds, scenes. "
        "Write a complete 90-150 second story (170-260 spoken words): cold open, clear goal, escalating obstacles, meaningful twist, decisive climax, emotional/funny payoff. "
        "Avoid generic filler, repeated transitions, redundant phrases and plot-summary language. Write for the ear with varied sentences, contractions, natural reactions and concrete details. "
        "ROOK is protagonist and narrates directly to the viewer in first person throughout. Every scene narration must sound like ROOK saying I/me/my. Never describe ROOK from outside. Use slang sparingly. "
        "Create 3-5 cast members with id, name, role, personality, visual_identity, voice_direction. ROOK must be BT-001 with white/silver messy hair, black hoodie with crimson emblem, charcoal pants, white sneakers. "
        "Create 7-10 scenes, each with position, beat, narration, location, action, visual, camera, characters (cast IDs), dialogue (speaker_id/speaker/line/emotion), sfx, duration, shots (shot/framing/action/movement/duration). "
        "Dialogue is short and character-specific. Describe visible, stageable actions. "
        f"Story type: {kind}. Title: {title}. Concept: {concept}. "
        "For real-life topics ROOK is a storyteller, not an eyewitness; do not invent facts, names, dates or quotes. Keep dialogue separately attributed from ROOK narration."
    )
    body = json.dumps({"model": model, "messages": [
        {"role": "system", "content": "You are a professional animated short-film writer, storyboard artist and character director. Create original shootable Roblox-style stories. Return JSON only."},
        {"role": "user", "content": prompt}], "temperature": 0.82}).encode("utf-8")
    request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                 "HTTP-Referer": "http://127.0.0.1:5173", "X-Title": "BlockTales Auto Studio"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = json.loads(response.read().decode("utf-8"))
        result = json.loads(payload["choices"][0]["message"]["content"].strip())
        if not _validate_story_payload(result):
            return None
        rook = next((c for c in result["cast"] if c.get("id") == "BT-001"), None)
        if not rook or "ROOK" not in rook.get("name", "").upper():
            return None
        result["narrator"] = "ROOK"
        result["point_of_view"] = "first_person"
        result["production_format"] = "animated_roblox_story"
        result["narration"] = " ".join(str(s.get("narration", "")).strip() for s in result["scenes"])
        result["scenes"][0]["cast"] = result["cast"]
        result["scenes"][0]["production_format"] = "animated_roblox_story"
        return result
    except Exception:
        return None
