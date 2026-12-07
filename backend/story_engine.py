from __future__ import annotations
import math, re

ROOK_CAST = [
 {"id":"BT-001","name":"ROOK","role":"protagonist and first-person narrator","personality":"observant, funny under pressure, loyal, imperfect and emotionally honest","visual_identity":"white/silver messy hair, black hoodie with crimson emblem, charcoal pants, white sneakers","voice_direction":"natural young male conversational storyteller; intimate, expressive, never robotic"},
 {"id":"BT-002","name":"MILO","role":"ROOK's best friend","personality":"confident, funny, impulsive, loyal, hides worry behind jokes","visual_identity":"blocky Roblox teenager, warm brown hair, teal zip-up jacket, dark trousers, white trainers","voice_direction":"brighter young male voice, quick timing and playful reactions"},
 {"id":"BT-003","name":"JAYDEN","role":"classmate whose assumptions cause conflict","personality":"popular, quick to judge, insecure about being embarrassed","visual_identity":"blocky Roblox teenager, dark curls, red varsity jacket, black jeans","voice_direction":"smooth casual young male voice, defensive when challenged"},
 {"id":"BT-004","name":"MS. REED","role":"their class teacher","personality":"fair, perceptive, calm under pressure","visual_identity":"Roblox adult woman, dark bob haircut, blue blouse and charcoal trousers","voice_direction":"warm mature female voice, firm and grounded"}
]

def _clean(value):
    return re.sub(r"\s+", " ", value or "").strip()

def _scene(position, beat, narration, location, action, camera, dialogue, sfx, duration, characters=None):
    return {"position":position,"beat":beat,"narration":narration,"visual":action,"location":location,
            "action":action,"camera":camera,"dialogue":dialogue,"sfx":sfx,"duration":duration,
            "characters":characters or ["BT-001"],
            "shots":[{"shot":1,"framing":camera,"action":action,
            "movement":"natural character blocking, expressive reactions, cut on action","duration":duration}]}

def build_story(title, concept, story_type="fiction"):
    title = _clean(title) or "The Money Everyone Thought Milo Stole"
    subject = (_clean(concept) or "the money everyone thought Milo stole").rstrip(".")
    if story_type == "real_life":
        lines = [
          ("HOOK",f"In this town, everyone had an opinion about {subject}. But the first version I heard was missing a detail that changed the whole story."),
          ("SETUP","I wanted to understand what had actually happened, so I went back to the original reports instead of repeating the posts everyone was sharing."),
          ("PROBLEM","Some details were confirmed, but other claims came from people repeating what somebody else had said. The difference mattered more than I expected."),
          ("ESCALATION","I compared the dates, checked who was being quoted, and separated direct evidence from speculation. The popular version was much simpler than the facts."),
          ("TWIST","One verified detail changed the context. It did not prove every rumour wrong, but it showed why the first explanation was incomplete."),
          ("CLIMAX","I rebuilt the timeline using only information that could be supported, and left the unanswered parts unanswered."),
          ("PAYOFF","So that's what we can actually say. The confirmed story is worth understanding without adding details nobody can prove.")
        ]
        disclaimer = "Real-life topic retold by ROOK as a storyteller, not an eyewitness. Verify all claims and sources before publication."
        locations = ["Blocktown neighbourhood street","ROOK's bedroom desk","town library","school library table","community noticeboard","ROOK's desk","Blocktown street"]
        actions = ["ROOK hears neighbours discussing the topic while walking home.","ROOK checks original reporting on his phone at his desk.","ROOK compares two accounts and writes down the differences.","ROOK reads source material at a library table.","ROOK spots a documented detail that changes the context.","ROOK arranges confirmed facts into a clear timeline.","ROOK explains the supported conclusion directly to the viewer."]
        dialogue = [[] for _ in lines]
        cast = [ROOK_CAST[0]]
    else:
        lines = [
          ("HOOK","At my school, everyone thought Milo had stolen the money for our class trip. I knew he hadn't—but I was the only person willing to say it."),
          ("SETUP","The money had been in an envelope in Ms. Reed's classroom. By lunch, it was gone. There were thirty students in that room, but somehow everyone had already decided Milo was guilty. He'd been the last one near the teacher's desk."),
          ("PROBLEM","Milo kept saying he hadn't touched it. Jayden laughed and asked why he was getting so defensive. I told him to shut up, which probably didn't help. Then Ms. Reed said if the money wasn't found by the end of the day, the trip would be cancelled."),
          ("ESCALATION","I checked the classroom, the hallway and even the lost-property box. Milo barely spoke to me. When I finally caught up with him outside the canteen, he said, 'You believe them too, don't you?' I didn't know what to say. That hurt more than I expected."),
          ("TWIST","After school, I went back to return a book. I noticed the envelope sticking out of a pile of worksheets on Ms. Reed's desk. It hadn't been stolen at all. Someone had collected the papers and accidentally carried it with them."),
          ("CLIMAX","I ran to the staff room and found Ms. Reed checking the envelopes. The money was all there. Jayden went quiet when she told the class what happened. I expected Milo to make a huge scene, but he just picked up his bag and walked out."),
          ("PAYOFF","I caught him by the school gate and apologised for not standing up for him sooner. He shrugged and said, 'You did eventually.' We still went on the trip. But the next time everyone starts blaming someone, I'm asking for proof first. And honestly, Jayden still owes Milo an apology.")
        ]
        disclaimer = "Original fictional story set in an everyday Roblox-style town. Characters and events are fictional."
        locations = ["Blocktown Secondary School classroom","school corridor at lunchtime","classroom doorway","school canteen courtyard","teacher's desk after school","school staff room and hallway","school gate at sunset"]
        actions = [
          "ROOK stands beside MILO as classmates whisper and point across an ordinary classroom.",
          "Students pack their bags while ROOK notices the empty place where the class-trip envelope had been.",
          "JAYDEN challenges MILO in front of classmates; ROOK steps between them.",
          "ROOK searches the corridor and lost-property shelf, then finds MILO sitting alone outside the canteen.",
          "ROOK returns a library book and spots a familiar envelope beneath a stack of worksheets.",
          "ROOK rushes into the staff room as MS. REED checks the recovered class-trip money.",
          "ROOK catches MILO at the school gate; the two friends walk home together as the school day ends."
        ]
        dialogue = [
          [],
          [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"Funny how Milo was the last one at the desk.","emotion":"accusing"}],
          [{"speaker_id":"BT-002","speaker":"MILO","line":"I didn't take anything. Why would I?","emotion":"hurt"},{"speaker_id":"BT-001","speaker":"ROOK","line":"Maybe stop accusing him when you don't know what happened.","emotion":"defensive"}],
          [{"speaker_id":"BT-002","speaker":"MILO","line":"You believe them too, don't you?","emotion":"disappointed"}],
          [{"speaker_id":"BT-001","speaker":"ROOK","line":"Wait... that's the envelope.","emotion":"surprised"}],
          [{"speaker_id":"BT-004","speaker":"MS. REED","line":"It's all here. Nobody stole anything. We owe Milo an apology.","emotion":"relieved"}],
          [{"speaker_id":"BT-001","speaker":"ROOK","line":"I should've stood up for you sooner. I'm sorry.","emotion":"sincere"},{"speaker_id":"BT-002","speaker":"MILO","line":"You did eventually. Just don't make me wait that long next time.","emotion":"forgiving"}]
        ]
        cast = ROOK_CAST
    cameras = ["establishing wide then push-in on ROOK","natural classroom two-shot and insert","medium group shot then reaction close-up","tracking shot through school with quiet two-shot","close-up on envelope then ROOK reaction","quick tracking shot into staff room then group reaction","warm wide two-shot at school gate"]
    scenes=[]
    for i,(beat,line) in enumerate(lines):
        involved = ["BT-001"]
        if story_type != "real_life" and i in (0,2,3,6): involved.append("BT-002")
        if story_type != "real_life" and i in (1,2): involved.append("BT-003")
        if story_type != "real_life" and i == 5: involved.append("BT-004")
        scenes.append(_scene(i+1,beat,line,locations[i],actions[i],cameras[i],dialogue[i],
            ["school ambience","distant students"] if i not in (4,5) else ["paper rustle","footsteps"],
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
