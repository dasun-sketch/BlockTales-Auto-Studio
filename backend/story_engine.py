from __future__ import annotations
import math, re

ROOK_CAST = [
 {"id":"BT-001","name":"ROOK","role":"protagonist and first-person narrator","personality":"curious, brave when it matters, occasionally sarcastic, emotionally honest","visual_identity":"white/silver messy hair, black hoodie with crimson emblem, charcoal pants, white sneakers","voice_direction":"natural young male conversational delivery"},
 {"id":"BT-002","name":"MILO","role":"best friend and comic relief","personality":"quick-talking, loyal, impulsive, jokes when nervous","visual_identity":"blocky avatar, warm brown hair, teal jacket, dark trousers","voice_direction":"brighter, quicker, playful reactions"},
 {"id":"BT-003","name":"THE KEEPER","role":"mysterious antagonist","personality":"calm, cryptic, observant","visual_identity":"tall blocky silhouette, dark coat, pale glowing eyes","voice_direction":"lower, slower, controlled delivery"},
]

def _clean(value):
    return re.sub(r"\s+", " ", value or "").strip()

def _scene(position, beat, narration, location, action, camera, dialogue, sfx, duration):
    return {"position":position,"beat":beat,"narration":narration,"visual":action,"location":location,
            "action":action,"camera":camera,"dialogue":dialogue,"sfx":sfx,"duration":duration,
            "characters":["BT-001"],"shots":[{"shot":1,"framing":camera,"action":action,
            "movement":"cinematic push or tracking move; cut on action","duration":duration}]}

def build_story(title, concept, story_type="fiction"):
    title = _clean(title) or "The Last Block"
    subject = (_clean(concept) or "a hidden door beneath Blocktown").rstrip(".")
    if story_type == "real_life":
        lines = [
          ("HOOK",f"I came across a story about {subject}, and one detail made me stop scrolling. I had to find out what really happened."),
          ("SETUP","At first, it sounded like an ordinary situation. But the people involved were facing a decision that could change everything."),
          ("PROBLEM","The situation became more complicated when new information came to light. Suddenly, the obvious answer did not make sense anymore."),
          ("ESCALATION","I kept looking for reliable accounts, because the small details mattered and I did not want to repeat a claim that was not supported."),
          ("TWIST","The most surprising part was not the rumour people kept repeating. It was the detail that could actually be checked."),
          ("CLIMAX","Once I compared the available accounts, I could separate what was confirmed from what was still uncertain."),
          ("PAYOFF","And that is the part worth remembering: a dramatic story is only as good as the facts behind it. I would rather tell you what we know than make up an ending."),
        ]
        disclaimer = "Real-life topic narrated by ROOK as a storyteller, not an eyewitness. Verify all claims, sources, identities, dates and permissions before publication."
    else:
        lines = [
          ("HOOK",f"I was halfway through an ordinary day in Blocktown when I found {subject}. And trust me, I should have left it alone."),
          ("SETUP","I called my best friend Milo because he is the one person who never backs down from a mystery. He took one look and said, 'Please tell me you are not touching that.'"),
          ("PROBLEM","Obviously, I touched it. The lights went out, every exit locked, and a message appeared with my username on it. Milo stopped joking immediately."),
          ("ESCALATION","We tried the front door, the tunnel and even the old service lift. Nothing worked. Then a voice came through the speakers and told me I had one minute to choose who got out."),
          ("TWIST","I was ready to blame the Keeper, but I noticed the message was using an old password only Milo and I knew. Someone had been watching us long before we arrived."),
          ("CLIMAX","I told Milo to run while I stayed behind and pulled the emergency lever. The whole room shook. For one second, I thought I had made the worst decision of my life."),
          ("PAYOFF","The doors opened. Milo was safe, and the Keeper was gone. I thought it was over until my phone lit up with one last message: 'Good choice, ROOK. Round two starts tomorrow.' Bro... I am not sleeping tonight."),
        ]
        disclaimer = "Original fictional Roblox-style mini-story told in ROOK's first-person voice. Character names and events are fictional."
    dialogue = [[],
      [{"speaker_id":"BT-002","speaker":"MILO","line":"Please tell me you are not touching that.","emotion":"nervous"}],
      [{"speaker_id":"BT-002","speaker":"MILO","line":"Rook? This is not funny.","emotion":"worried"}],
      [{"speaker_id":"BT-003","speaker":"THE KEEPER","line":"One minute. Choose who gets out.","emotion":"calm_threat"}],
      [{"speaker_id":"BT-002","speaker":"MILO","line":"How does it know that password?","emotion":"fear"}],
      [{"speaker_id":"BT-001","speaker":"ROOK","line":"Run! I'll get the door!","emotion":"urgent"}],
      [{"speaker_id":"BT-003","speaker":"THE KEEPER","line":"Good choice, ROOK. Round two starts tomorrow.","emotion":"cryptic"}]]
    locations = ["Blocktown street","abandoned underground entrance","security corridor","locked service tunnel","control room","emergency chamber","Blocktown exit"]
    actions = [
      "ROOK discovers a strange entrance under the town; reveal the impossible detail before explaining it.",
      "ROOK calls MILO; Milo arrives and reacts to the entrance with visible concern.",
      "The lights cut out; doors slam shut; a username message appears on a screen.",
      "ROOK and MILO test separate exits; the service lift fails and warning lights activate.",
      "A close-up reveals the old shared password; ROOK turns toward MILO, suspicious and frightened.",
      "ROOK pulls the emergency lever while MILO escapes; sparks and a strong physical reaction.",
      "The friends reach safety; a phone notification reveals the next threat."]
    cameras = ["fast push-in close-up","two-shot medium framing","wide reveal then reaction close-up","tracking shot through the tunnel","slow clue insert and reaction close-up","low-angle action shot with quick cut","wide resolution then phone insert"]
    scenes=[]
    for i,(beat,line) in enumerate(lines):
        scenes.append(_scene(i+1,beat,line,locations[i],actions[i],cameras[i],dialogue[i],
            ["impact","room tone"] if i in (2,5) else ["ambience"],max(7,min(18,math.ceil(len(line.split())/2.35)))))
    scenes[0]["cast"]=ROOK_CAST
    scenes[0]["production_format"]="animated_roblox_story"
    scenes[0]["target_duration_seconds"]=90
    return {"title":title,"story_type":story_type,"narrator":"ROOK","point_of_view":"first_person",
            "logline":subject,"hook":lines[0][1],"narration":" ".join(x for _,x in lines),
            "disclaimer":disclaimer,"cast":ROOK_CAST,"production_format":"animated_roblox_story",
            "target_duration_seconds":90,"scenes":scenes}

def validate_story(story):
    errors=[]
    scenes=story.get("scenes",[])
    if len(str(story.get("narration","")).split())<100: errors.append("Narration is too short for a developed animated story; aim for at least 100 words.")
    if len(scenes)<6: errors.append("An animated mini-story needs at least six scenes.")
    if any(not str(s.get("narration","")).strip() for s in scenes): errors.append("Every scene needs narration.")
    if story.get("point_of_view","first_person")!="first_person": errors.append("BlockTales stories must use ROOK's first-person point of view.")
    if not any(s.get("cast") for s in scenes): errors.append("Add a character cast bible before production.")
    if any(not s.get("location") or not s.get("action") for s in scenes): errors.append("Every scene needs a location and a visible action.")
    return errors
