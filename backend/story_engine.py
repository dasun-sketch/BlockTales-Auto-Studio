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
        lower = subject.lower()
        if any(word in lower for word in ("door", "secret", "hidden", "mystery", "mysterious", "disappear", "missing room")):
            lines = [
              ("HOOK",f"At my school, the whole mystery started with one thing: {subject}. The strange part was that someone had written my name on the other side."),
              ("SETUP","I showed Milo after the final bell. He laughed and said it was probably an old storage space, but the handle was warm and we could hear a phone ringing behind it."),
              ("PROBLEM","Before I could open it, Jayden appeared and told us the room had been sealed for years. He said students who went inside always got blamed when something went missing. That was a pretty specific warning."),
              ("ESCALATION","Milo wanted to leave. I wanted answers. We checked the hallway noticeboard, found an old photograph of the same doorway, and noticed one student had been carefully cut out of the picture."),
              ("TWIST","Inside was not a monster or a secret laboratory. It was an old student radio room, full of recordings and letters. One recording explained why the room had been closed: someone had taken the blame for a mistake that was never theirs."),
              ("CLIMAX","I recognised the name on the letter. It belonged to Ms. Reed, who had been a student here. I could have posted the recording and embarrassed her, but instead I took the letter to her and let her explain."),
              ("PAYOFF","She thanked us for bringing it back. Milo said the whole mystery was just a very dramatic lost-and-found. Maybe he was right. But the next morning, a new note appeared on the door. This time it had Milo's name on it.")
            ]
            locations = ["Blocktown school basement corridor","empty school hallway after class","sealed classroom doorway","old noticeboard near the library","hidden student radio room","school staff room","basement door the next morning"]
            actions = ["ROOK discovers a concealed door with his name written on it.","ROOK and MILO test the warm handle as a phone rings behind the door.","JAYDEN steps into the hallway and warns them away.","ROOK studies an old school photograph and spots the doorway.","ROOK opens the radio room and finds labelled tapes and a letter.","ROOK gives the letter to MS. REED instead of sharing it publicly.","ROOK and MILO return to find a new note addressed to MILO."]
            dialogue = [
              [],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"If a door is hiding in the school basement, maybe it wants to stay hidden.","emotion":"nervous"}],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"You two really don't know what happened in there?","emotion":"warning"}],
              [{"speaker_id":"BT-001","speaker":"ROOK","line":"Look at the photograph. That door was here the whole time.","emotion":"focused"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"Please tell me that's not our names on those tapes.","emotion":"uneasy"}],
              [{"speaker_id":"BT-004","speaker":"MS. REED","line":"I wondered if anyone would ever find that room again.","emotion":"surprised"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"Nope. Your mystery. I'm not opening another door.","emotion":"comedic"}]
            ]
            cast = ROOK_CAST
            disclaimer = "Original fictional mystery set in a Roblox-style school. Characters and events are fictional."
        elif any(word in lower for word in ("rank", "competition", "contest", "challenge", "tournament", "last place", "worst")):
            lines = [
              ("HOOK",f"The whole school was talking about this: {subject}. I thought it would be my chance to prove everyone wrong. Instead, I got the lowest score in the entire school."),
              ("SETUP","Everyone laughed when the results went up. Milo tried to cheer me up, but Jayden had already posted the ranking on the classroom board with my name circled in red."),
              ("PROBLEM","I wanted to quit before the final round. Ms. Reed told me the score was not the same thing as my ability, but I was too embarrassed to listen. I decided I would win by doing something nobody expected."),
              ("ESCALATION","I practised every afternoon and copied the techniques of the top students. The more I copied them, the worse I performed. Milo finally asked why I was trying to become someone else."),
              ("TWIST","I watched the recording of my first attempt and noticed the one part everyone had laughed at was also the only part nobody else could do. I had been hiding my best skill because it looked different."),
              ("CLIMAX","In the final round, I ignored the usual routine and built my whole performance around that skill. The room went quiet. Even Jayden stopped smiling. I did not get the highest score, but the judges changed the ranking after reviewing the rules."),
              ("PAYOFF","I finished in the top three, and Milo said that was still better than the bottom one. He was right. I had spent the whole week trying to beat everyone else, when I should have been learning what made my own work different.")
            ]
            locations = ["school competition hall","classroom results board","empty school stage","community practice room","school media room","final competition stage","school courtyard after the results"]
            actions = ["ROOK sees his name at the bottom of the competition ranking.","JAYDEN points at the result while MILO tries to comfort ROOK.","ROOK stands alone on the empty stage, considering quitting.","ROOK practises repeatedly while MILO watches from the doorway.","ROOK pauses a recording and notices an unusual detail in his performance.","ROOK performs confidently as the judges compare the final entries.","ROOK and MILO leave the hall together with the updated results."]
            dialogue = [
              [],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"I didn't know the scoreboard went that low.","emotion":"mocking"},{"speaker_id":"BT-002","speaker":"MILO","line":"Ignore him. One bad score isn't your whole story.","emotion":"supportive"}],
              [{"speaker_id":"BT-004","speaker":"MS. REED","line":"A ranking tells you where you placed today, not what you can become.","emotion":"calm"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"Why are you copying them? You're not supposed to be them.","emotion":"honest"}],
              [{"speaker_id":"BT-001","speaker":"ROOK","line":"Wait. That's the part I should have kept.","emotion":"realising"}],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"Okay... I didn't expect that.","emotion":"surprised"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"Top three. I'm framing the screenshot.","emotion":"playful"}]
            ]
            cast = ROOK_CAST
            disclaimer = "Original fictional school competition story. Characters and events are fictional."
        elif any(word in lower for word in ("stole", "stolen", "money", "betray", "betrayed", "accused", "blamed", "friend")):
            lines = [
              ("HOOK",f"Everyone blamed my best friend after this: {subject}. I knew there was more to the story, but I waited too long to defend him."),
              ("SETUP","By lunchtime, the whole school had picked a side. Milo kept saying he had done nothing, while Jayden repeated the same accusation every time someone asked."),
              ("PROBLEM","I wanted to believe Milo, but the evidence looked bad. Ms. Reed gave us until the end of the day to find out what really happened or the class event would be cancelled."),
              ("ESCALATION","I checked the classroom, the corridor and the lost-property shelf. Milo finally asked if I believed everyone else more than I believed him. I had no answer, and that hurt more than the accusation."),
              ("TWIST","I found a detail everyone had ignored: the missing item had been moved before Milo even entered the room. The timeline did not fit the story people were telling."),
              ("CLIMAX","I showed Ms. Reed what I had found. She checked the records and confirmed Milo could not have done it. Jayden went quiet, and I realised I had helped the rumour spread by staying silent."),
              ("PAYOFF","I apologised to Milo at the school gate. He forgave me, but he also told me not to wait until the truth was convenient. Next time, I would ask for proof before joining the crowd.")
            ]
            locations = ["Blocktown school classroom","school corridor at lunchtime","classroom doorway","school canteen courtyard","school records desk","school staff room","school gate at sunset"]
            actions = ["ROOK stands beside MILO as classmates whisper and point.","JAYDEN repeats the accusation while MILO tries to explain.","ROOK watches the argument grow as MS. REED announces the deadline.","ROOK searches the corridor and finds MILO sitting alone.","ROOK compares the timeline with a sign-out sheet and spots a contradiction.","ROOK presents the evidence to MS. REED as JAYDEN listens.","ROOK apologises to MILO at the school gate."]
            dialogue = [
              [],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"He was the last one near it. What else are we supposed to think?","emotion":"accusing"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"I didn't take anything. Why won't anyone listen?","emotion":"hurt"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"You believe them too, don't you?","emotion":"disappointed"}],
              [{"speaker_id":"BT-001","speaker":"ROOK","line":"This was moved before Milo even got here.","emotion":"realising"}],
              [{"speaker_id":"BT-004","speaker":"MS. REED","line":"The timeline proves Milo wasn't responsible.","emotion":"firm"}],
              [{"speaker_id":"BT-001","speaker":"ROOK","line":"I should have stood up for you sooner. I'm sorry.","emotion":"sincere"},{"speaker_id":"BT-002","speaker":"MILO","line":"Just don't make me wait that long next time.","emotion":"forgiving"}]
            ]
            cast = ROOK_CAST
            disclaimer = "Original fictional friendship drama set in a Roblox-style town. Characters and events are fictional."
        else:
            lines = [
              ("HOOK",f"Our neighbourhood started arguing about one thing: {subject}. I thought it would be harmless, until one small detail changed everything."),
              ("SETUP","At first, everyone treated it like a joke. Milo made fun of my theory, Jayden said I was overthinking it, and I nearly dropped the whole thing."),
              ("PROBLEM","But the same strange detail kept appearing in places where it should not have been. When I asked people about it, their answers did not match."),
              ("ESCALATION","I followed the clues through the neighbourhood and asked the people who were actually involved. Each answer made the situation more confusing, and Milo started to think I was wasting everyone's time."),
              ("TWIST","The clues were connected, but not in the way I expected. Someone had been trying to fix a problem quietly, and our assumptions had made it look like something much worse."),
              ("CLIMAX","I brought everyone together and showed them the order in which the events had happened. The person responsible finally explained what they were trying to do, and we had to decide whether to help or keep blaming them."),
              ("PAYOFF","We fixed the problem together. Jayden admitted he had jumped to conclusions, and Milo said I should probably investigate fewer things before breakfast. I laughed, but I kept the first clue. Just in case.")
            ]
            locations = ["Blocktown neighbourhood street","corner shop after school","apartment courtyard","neighbourhood walkway","community noticeboard","town meeting room","street at sunset"]
            actions = ["ROOK notices an unusual detail connected to the project premise.","ROOK explains the idea to MILO and JAYDEN outside a shop.","ROOK finds the same clue in a second location.","ROOK questions neighbours while MILO grows impatient.","ROOK discovers the clues point to a misunderstood attempt to help.","ROOK lays out the timeline for the neighbours.","ROOK and MILO walk home after the neighbourhood problem is resolved."]
            dialogue = [
              [],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"You know you could just ask someone instead of investigating everything.","emotion":"teasing"}],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"That is the exact same mark. How is that possible?","emotion":"confused"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"If this turns out to be nothing, you're buying lunch.","emotion":"impatient"}],
              [{"speaker_id":"BT-001","speaker":"ROOK","line":"Wait. They weren't hiding it. They were trying to fix it.","emotion":"realising"}],
              [{"speaker_id":"BT-003","speaker":"JAYDEN","line":"I think we owe them an apology.","emotion":"ashamed"}],
              [{"speaker_id":"BT-002","speaker":"MILO","line":"Next time, can we have one normal afternoon?","emotion":"playful"}]
            ]
            cast = ROOK_CAST
            disclaimer = "Original fictional neighbourhood story. Characters and events are fictional."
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
