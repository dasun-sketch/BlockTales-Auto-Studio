from __future__ import annotations
import json, os, re, urllib.request

def is_configured():
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())

def _has_rook_first_person(scenes):
    pronouns = re.compile(r"\b(i|i'm|i’ve|i'd|i'll|me|my|mine|we|we're|we've|our|us)\b", re.I)
    return len(scenes) >= 6 and all(pronouns.search(str(s.get("narration", ""))) for s in scenes)

def _is_game_mechanics_story(result):
    text = " ".join([str(result.get("narration", ""))] + [str(s.get("narration", "")) for s in result.get("scenes", [])]).lower()
    disallowed = [
      r"\b(username|server|respawn|obby|quest|npc|admin|glitch|round two|level up)\b",
      r"\b(locked every exit|all exits locked|one minute to choose|choose who gets out)\b",
      r"\b(message appeared with my username|message with my username)\b"
    ]
    return any(re.search(pattern, text) for pattern in disallowed)

def _validate_story_payload(result):
    scenes = result.get("scenes")
    narration = " ".join(str(s.get("narration", "")) for s in scenes) if isinstance(scenes,list) else ""
    hook = str(result.get("hook", "")).strip()
    return (isinstance(scenes, list) and len(scenes) >= 7 and _has_rook_first_person(scenes)
            and len(narration.split()) >= 160 and len(hook.split()) >= 12
            and isinstance(result.get("cast"), list) and len(result["cast"]) >= 2
            and all(s.get("location") and s.get("action") for s in scenes)
            and not _is_game_mechanics_story(result))

def generate_with_openrouter(title, concept, story_type):
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key: return None
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
    kind = "real-life topic retelling" if story_type == "real_life" else "fictional everyday-life drama"
    prompt = (
      "Write a highly engaging Roblox animated story for BlockTales. This is a human-life drama that takes place in an ordinary town built in Roblox. "
      "The characters are people living normal lives in that world, not players playing a game. Roblox is ONLY the visual setting and animation medium. "
      "Use everyday places and situations: school, homes, family dinners, friendships, neighbours, shops, jobs, birthdays, money problems, misunderstandings, crushes, arguments, secrets, kindness, jealousy and consequences. "
      "Do not use game mechanics or game vocabulary as plot devices: no servers, usernames, respawning, admins, obbies, quests, NPCs, glitches, rounds, levels, timed escape rooms, locked-exit puzzles or mysterious game systems. "
      "Do not turn an ordinary-life story into a supernatural mystery unless the premise explicitly asks for supernatural fiction. "
      "ROOK is the main character and tells the entire story directly to the viewer in natural first-person past tense, as if recounting something that happened to him. "
      "The first spoken line MUST be a strong standalone hook beginning with a specific framing such as 'In this town...', 'At my school...', 'On my street...', 'Everyone in our neighbourhood...', or an equally compelling original opening. "
      "The hook introduces a concrete human conflict or unusual social situation immediately. Never begin with 'I was having a normal day' or a slow routine description. "
      "Aim for 180-260 spoken words, 7-9 scenes, about 60-100 seconds. Build believable motivations, escalating social/emotional stakes, a surprising but logical reveal, a decisive action and a satisfying payoff. "
      "Make it sound spoken: contractions, varied sentence lengths, vivid specific details, natural reactions, occasional humour. Avoid generic filler and artificial cliffhanger clichés. "
      "Create 3-5 recurring cast characters with id, name, role, personality, visual_identity and voice_direction. ROOK must be BT-001 with white/silver messy hair, black hoodie with crimson emblem, charcoal pants and white sneakers. "
      "Give supporting characters distinct voices and dialogue that changes the situation. Keep dialogue separate from ROOK narration. "
      "Return ONLY JSON keys: logline, hook, narration, disclaimer, cast, target_duration_seconds, scenes. "
      "Each scene must include position, beat, narration (ROOK first person), location (ordinary real-world place in Roblox), action (clear visible physical action), visual, camera, characters (cast IDs), dialogue (speaker_id/speaker/line/emotion), sfx, duration, shots (shot/framing/action/movement/duration). "
      "Story type: " + kind + ". Title: " + title + ". Premise: " + concept + ". "
      "For real-life topics, ROOK is a storyteller not an eyewitness; stick to verifiable facts, do not invent quotes or details, and distinguish uncertainty."
    )
    body = json.dumps({"model":model,"messages":[
      {"role":"system","content":"You are a top-tier short-form drama writer and animation showrunner. Write compelling, emotionally grounded human-life stories staged in a Roblox version of everyday life. Roblox is the setting, never the plot mechanic. Return valid JSON only."},
      {"role":"user","content":prompt}],"temperature":0.88}).encode("utf-8")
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
