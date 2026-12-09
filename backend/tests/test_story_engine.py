import unittest
from backend.story_engine import build_story, validate_story, ROOK_CAST
from backend.ai_provider import _has_rook_first_person, _validate_story_payload

class StoryEngineTests(unittest.TestCase):
    def test_character_bible_and_staged_scenes(self):
        story=build_story("Hidden Door","a hidden door appears under the school","fiction")
        self.assertEqual(len(story["scenes"]),7)
        self.assertEqual(story["narrator"],"ROOK")
        self.assertEqual(story["point_of_view"],"first_person")
        self.assertEqual(story["cast"],ROOK_CAST)
        self.assertGreaterEqual(len(story["narration"].split()),100)
        self.assertTrue(all(s["location"] and s["action"] and s["camera"] for s in story["scenes"]))
        self.assertTrue(all("shots" in s and "dialogue" in s for s in story["scenes"]))
        self.assertEqual(validate_story(story),[])
    def test_offline_generator_uses_the_supplied_premise(self):
        secret=build_story("The Hidden Door","a hidden door appears under the school","fiction")
        rank=build_story("Worst Rank","I got the worst rank in the school competition","fiction")
        friend=build_story("The Rumour","my best friend was blamed for the missing money","fiction")
        self.assertIn("hidden door appears under the school",secret["narration"].lower())
        self.assertIn("worst rank in the school competition",rank["narration"].lower())
        self.assertIn("best friend was blamed for the missing money",friend["narration"].lower())
        self.assertNotEqual(secret["narration"],rank["narration"])
        self.assertNotEqual(rank["narration"],friend["narration"])
        self.assertEqual(validate_story(secret),[])
        self.assertEqual(validate_story(rank),[])
        self.assertEqual(validate_story(friend),[])

    def test_real_life_draft_has_warning(self):
        story=build_story("A true event","a rescue during a storm","real_life")
        self.assertIn("verify",story["disclaimer"].lower())
        self.assertIn("not an eyewitness",story["disclaimer"])
        self.assertEqual(validate_story(story),[])
    def test_online_requires_first_person_every_scene(self):
        scenes=[{"narration":"I found the clue."} for _ in range(6)]
        self.assertTrue(_has_rook_first_person(scenes))
        scenes[2]["narration"]="He ran away."
        self.assertFalse(_has_rook_first_person(scenes))
    def test_online_requires_cast_and_stageable_scenes(self):
        good={"cast":[{"id":"BT-001"},{"id":"BT-002"}],"hook":"At my school, something strange happened that changed everything before lunch that day.","scenes":[{"narration":"I saw it. "*30,"location":"town","action":"I ran."} for _ in range(7)]}
        self.assertTrue(_validate_story_payload(good))
        good["cast"]=[]
        self.assertFalse(_validate_story_payload(good))
    def test_validation_rejects_missing_action(self):
        story=build_story("Test","a mystery")
        self.assertEqual(validate_story(story),[])
        story["scenes"][0]["action"]=""
        self.assertIn("Every scene needs a location and a visible action.",validate_story(story))

if __name__=="__main__": unittest.main()
