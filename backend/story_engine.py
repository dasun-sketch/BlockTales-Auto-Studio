from __future__ import annotations
import math, re

ROOK_CAST = [
 {"id":"BT-001","name":"ROOK","role":"protagonist and first-person narrator","personality":"observant, funny under pressure, loyal, imperfect and emotionally honest","visual_identity":"white/silver messy hair, black hoodie with crimson emblem, charcoal pants, white sneakers","voice_direction":"natural young male conversational storyteller; intimate, expressive, never robotic"},
 {"id":"BT-002","name":"MILO","role":"ROOK's best friend","personality":"confident, funny, impulsive, loyal, hides worry behind jokes","visual_identity":"blocky Roblox teenager, warm brown hair, teal zip-up jacket, dark trousers, white trainers","voice_direction":"brighter young male voice, quick timing and playful reactions"},
 {"id":"BT-003","name":"JAYDEN","role":"neighbour and source of conflict","personality":"charming in public, defensive when questioned, desperate to protect his reputation","visual_identity":"blocky Roblox teenager, dark curls, red varsity jacket, black jeans","voice_direction":"smooth casual young male voice, becomes tense when cornered"},
 {"id":"BT-004","name":"MRS. PARKER","role":"adult neighbour who knows more than she says","personality":"direct, observant, protective of the neighbourhood","visual_identity":"middle-aged Roblox woman avatar, short auburn hair, beige cardigan and dark skirt","voice_direction":"warm mature female voice, firm and grounded"}
]

def _clean(value):
    return re.sub(r"\\s+", " ", value or "").strip()

def _scene(position, beat, narration, location, action, camera, dialogue, sfx, duration, characters=None):
    return {"position":position,"beat":beat,"narration":narration,"visual":action,"location":location,
            "action":action,"camera":camera,"dialogue":dialogue,"sfx":sfx,"duration":duration,
            "characters":characters or ["BT-001"],
            "shots":[{"shot":1,"framing":camera,"action":action,
            "movement":"natural character blocking, expressive reactions, cut on action","duration":duration}]}

def build_story(title, concept, story_type="fiction"):
    title = _clean(title) or "The House at the End of Maple Street"
    subject = (_clean(concept) or "the abandoned house at the end of Maple Street").rstrip(".")
    if story_type == "real_life":
        lines = [
          ("HOOK",f"In this town, everyone was talking about {subject}. I thought it was just another rumour, until I found the one detail nobody could explain."),
          ("SETUP","I started checking where the story came from, who was actually involved, and what had been confirmed. The first version I heard left out something important."),
          ("PROBLEM","The accounts did not all match. A dramatic post was being shared as fact, but the original information told a more complicated story."),
          ("ESCALATION","I compared the available reporting and looked for the details that could be independently verified. Every time I thought I had the full picture, another gap appeared."),
          ("TWIST","Then I found the detail that changed how I understood the story. It was documented, not just repeated in comments."),
          ("CLIMAX","I put the confirmed timeline together and separated it from the claims that still had no reliable evidence."),
          ("PAYOFF","So here's what actually holds up: the verified facts are already interesting enough. I am not going to invent the rest just to make the ending bigger.")
        ]
        disclaimer = "Real-life story narrated by ROOK as a storyteller, not an eyewitness. Verify all claims and sources before publication."
        locations = ["Blocktown neighbourhood","ROOK's bedroom desk","town library","local street","community noticeboard","ROOK's desk","Blocktown street"]
        actions = ["ROOK hears neighbours discussing the story and checks the original source on his phone.","ROOK opens articles and notes, comparing dates and names.","ROOK notices two versions of the same event contradict each other.","ROOK walks through town while reviewing reliable reports on his phone.","A close-up reveals a documented detail that changes the timeline.","ROOK organises confirmed facts and marks unverified claims separately.","ROOK puts his phone down and addresses the viewer with the verified conclusion."]
        dialogue = [[] for _ in lines]
        cast = [ROOK_CAST[0]]
    else:
        lines = [
          ("HOOK",f"In this town, everyone knew to stay away from {subject}. I thought people were exaggerating... until I saw my best friend walk straight inside."),
          ("SETUP","I was supposed to meet Milo after school. We usually stopped at the corner shop, bought the cheapest snacks we could find, and argued about absolutely nothing. But that afternoon, he wasn't at our usual spot. I spotted his bike outside the old house instead."),
          ("PROBLEM","I called him. No answer. Then I heard my phone buzz. It was a message from Milo: 'Don't tell anyone I'm here.' Before I could reply, the front door slowly opened by itself. I swear, I nearly dropped my phone."),
          ("ESCALATION","I went in and found his backpack on the stairs, his shoes beside the kitchen door, and a half-finished drink on the table. It looked like someone had been expecting him. Then I heard footsteps upstairs. I called his name, but the footsteps stopped."),
          ("TWIST","A woman stepped out of the hallway. It was Mrs. Parker, the neighbour who had supposedly moved away months ago. She looked at me and said, 'You're late. Milo has been waiting for you.' That was when I realised this wasn't a random visit. Milo had planned to come here."),
          ("CLIMAX","I ran upstairs. Milo was locked in a bedroom, trying to force the window open. He told me Jayden had tricked him into coming here because he wanted the phone Milo had found. I grabbed a metal lamp, smashed the old door latch, and pulled him out just as Mrs. Parker started climbing the stairs."),
          ("PAYOFF","We escaped through the back garden and ran all the way to the corner shop. I thought we were safe, until Milo showed me the phone. It had a video recorded inside that house... and I was in it. The weird part? The video was dated three days before I ever went there. So tell me how someone already knew I'd come.")
        ]
        disclaimer = "Original fictional story set in an everyday Roblox-style town. Characters and events are fictional."
        locations = ["Maple Street after school","corner shop and quiet residential road","front porch of the old house","old house kitchen and staircase","upstairs hallway","locked bedroom","corner shop exterior at dusk"]
        actions = [
          "Wide establishing view of an ordinary Roblox neighbourhood after school; ROOK spots MILO's bike outside the house everyone avoids.",
          "ROOK waits by the corner shop, checks his phone and notices MILO's bike; show ordinary town life continuing around him.",
          "Phone close-up shows MILO's warning text; the front door creaks open while ROOK hesitates on the porch.",
          "ROOK enters the lived-in house, notices the abandoned backpack and drink, then slowly looks up as floorboards creak.",
          "MRS. PARKER appears at the top of the stairs; ROOK freezes as she reveals MILO expected him.",
          "ROOK finds MILO behind a locked bedroom door, breaks the latch with a lamp and escapes with him through the back garden.",
          "The friends catch their breath outside the corner shop; MILO shows ROOK the old video with a date that makes no sense."
        ]
        dialogue = [
          [],
          [{"speaker_id":"BT-002","speaker":"MILO","line":"Don't tell anyone I'm here.","emotion":"urgent"}],
          [{"speaker_id":"BT-001","speaker":"ROOK","line":"Milo? Mate, what are you doing in there?","emotion":"worried"}],
          [{"speaker_id":"BT-001","speaker":"ROOK","line":"Milo? I'm coming upstairs.","emotion":"cautious"}],
          [{"speaker_id":"BT-004","speaker":"MRS. PARKER","line":"You're late. Milo has been waiting for you.","emotion":"calm"}],
          [{"speaker_id":"BT-002","speaker":"MILO","line":"Jayden sent me here. He wants the phone. Just get me out!","emotion":"panicked"},{"speaker_id":"BT-001","speaker":"ROOK","line":"Move! We're leaving. Now!","emotion":"urgent"}],
          [{"speaker_id":"BT-002","speaker":"MILO","line":"That video was recorded three days ago. Look at who's standing behind you.","emotion":"shaken"}]
        ]
        cast = ROOK_CAST
    cameras = ["establishing wide then fast push-in","natural two-shot and phone insert","phone close-up then slow push toward doorway","tracking shot through interior with suspenseful reaction close-ups","low-angle reveal then ROOK reaction","handheld-style tracking and fast action cuts","wide two-shot then insert on phone screen"]
    actions = locals().get("actions")
    scenes=[]
    for i,(beat,line) in enumerate(lines):
        involved = ["BT-001"]
        if i in (1,2,5,6) and story_type != "real_life": involved.append("BT-002")
        if i == 4 and story_type != "real_life": involved.append("BT-004")
        scenes.append(_scene(i+1,beat,line,locations[i],actions[i],cameras[i],dialogue[i],
            ["street ambience","subtle room tone"] if i not in (2,5) else ["door creak","footsteps","impact"],
            max(8,min(22,math.ceil(len(line.split())/2.35))),involved))
    scenes[0]["cast"]=cast
    scenes[0]["production_format"]="animated_roblox_story"
    scenes[0]["target_duration_seconds"]=90
    narration = " ".join(x for _,x in lines)
    return {"title":title,"story_type":story_type,"narrator":"ROOK","point_of_view":"first_person",
            "world_style":"everyday_real_life_in_roblox","logline":subject,"hook":lines[0][1],
            "narration":narration,"disclaimer":disclaimer,"cast":cast,
            "production_format":"animated_roblox_story","target_duration_seconds":90,"scenes":scenes}

def validate_story(story):
    errors=[]
    scenes=story.get("scenes",[])
    if len(str(story.get("narration","")).split())<100: errors.append("Narration is too short for a developed story; aim for at least 160 words.")
    if len(scenes)<6: errors.append("An animated mini-story needs at least six scenes.")
    if any(not str(s.get("narration","")).strip() for s in scenes): errors.append("Every scene needs narration.")
    if story.get("point_of_view","first_person")!="first_person": errors.append("BlockTales stories must use ROOK's first-person point of view.")
    if not any(s.get("cast") for s in scenes): errors.append("Add a character cast bible before production.")
    if any(not s.get("location") or not s.get("action") for s in scenes): errors.append("Every scene needs a location and a visible action.")
    if not str(story.get("hook","")).strip(): errors.append("Every story needs a distinct opening hook.")
    return errors
