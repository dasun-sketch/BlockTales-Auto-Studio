from __future__ import annotations
import json, os, re, urllib.request

def is_configured():
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())

def _has_rook_first_person(scenes):
    pronouns = re.compile(r"\\b(i|i'm|i’ve|i'd|i'll|me|my|mine|we|we're|we've|our|us)\\b", re.I)
    return len(scenes) >= 6 and all(pronouns.search(str(s.get("narration", ""))) for s in scenes)

def _validate_story_payload(result):
    scenes = result.get("scenes")
    narration = " ".join(str(s.get("narration", "")) for s in scenes) if isinstance(scenes,list) else ""
    hook = str(result.get("hook", "")).strip()
    return (isinstance(scenes, list) and len(scenes) >= 7 and _has_rook_first_person(scenes)
            and len(narration.split()) >= 160 and len(hook.split()) >= 12
            and isinstance(result.get("cast"), list) and len(result["cast"]) >= 2
            and all(s.get("location") and s.get("action") for s in scenes))

def generate_with_openrouter(title, concept, story_type):
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key: return None
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
    kind = "real-life topic retelling" if story_type == "real_life" else "fictional everyday-life drama"
    prompt = (
      "Write a highly engaging Roblox animated story for BlockTales. The setting is a believable REAL-WORLD-LIKE TOWN rendered entirely in Roblox. "
      "People live ordinary lives there: homes, schools, families, friendships, shops, jobs, hospitals, police, parties, neighbourhood gossip, relationships, money, rivalries and everyday routines. "
      "Never make the plot about game mechanics, servers, usernames, respawning, game admins, obbies, quests, NPCs or glitches unless specifically requested by the premise. "
      "It should feel like a real-life story that happens to be acted by Roblox avatars in Roblox-built locations. "
      "ROOK is the main character and tells the entire story directly to the viewer in natural first-person past tense, as if recounting something that happened to him. "
      "The first spoken line MUST be a strong standalone hook beginning with a specific framing such as 'In this town...', 'At my school...', 'On my street...', 'Everyone in our neighbourhood...', or an equally compelling original opening. "
      "The hook must introduce a concrete mystery, conflict, secret, danger or unusual social situation and create an unanswered question immediately. No generic 'I was having a normal day' openings. "
      "Aim for 180-260 spoken words, 7-9 scenes, about 60-100 seconds. Give the story a clear personal stake, specific details, believable character motivations, escalating events, a surprising but logical reveal, a decisive action and a satisfying or unsettling payoff. "
      "Narration must sound spoken, not like a book summary: contractions, varied sentence lengths, vivid details, natural reactions, occasional humour. Avoid bland filler, repetitive transitions, overexplaining and artificial dramatic clichés. "
      "Create 3-5 recurring cast characters with id, name, role, personality, visual_identity and voice_direction. ROOK must be BT-001 with white/silver messy hair, black hoodie with crimson emblem, charcoal pants and white sneakers. "
      "Give supporting characters distinct voices, believable relationships and dialogue that changes the situation. "
      "Return ONLY JSON keys: logline, hook, narration, disclaimer, cast, target_duration_seconds, scenes. "
      "Each scene must include position, beat, narration (ROOK first person), location (ordinary real-world place in Roblox), action (clear visible physical action), visual, camera, characters (cast IDs), dialogue (speaker_id/speaker/line/emotion), sfx, duration, shots (shot/framing/action/movement/duration). "
      "Keep character dialogue separate from ROOK's narration. First-person narration in every scene. "
      f"Story type: {kind}. Title: {title}. Premise: {concept}. "
      "For real-life topics, ROOK is a storyteller not an eyewitness; stick to verifiable facts, do not invent quotes or details, and distinguish uncertainty."
    )
    body = json.dumps({"model":model,"messages":[
      {"role":"system","content":"You are a top-tier short-form drama writer and animation showrunner. Your scripts should sound like compelling personal stories told by a real person, staged in a Roblox version of everyday life. Be specific, surprising, emotionally grounded and concise. Return valid JSON only."},
      {"role":"user","content":prompt}],"temperature":0.92}).encode("utf-8")
    request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=body,
      headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json",
      "HTTP-Referer":"http://127.0.0.1:5173","X-Title":"BlockTales Auto Studio"},method="POST")
    try:
      with urllib.request.urlopen(request,timeout=45) as response: payload=json.loads(response.read().decode("utf-8"))
      raw=payload["choices"][0]["message"]["content"].strip()
      if raw.startswith("```"): raw=raw.split("\n",1)[1].rsplit("```",1)[0].strip()
      result=json.loads(raw)
      if not _validate_story_payload(result): return None
      rook=next((c for c in result["cast"] if c.get("id")=="BT-001"),None)
      if not rook or "ROOK" not in rook.get("name","").upper(): return None
      result["narrator"]="ROOK"; result["point_of_view"]="first_person"
      result["world_style"]="everyday_real_life_in_roblox"
      result["production_format"]="animated_roblox_story"
      result["narration"]=" ".join(str(s.get("narration","")).strip() for s in result["scenes"])
      result["scenes"][0]["cast"]=result["cast"]
      result["scenes"][0]["production_format"]="animated_roblox_story"
      return result
    except Exception:
      return None
