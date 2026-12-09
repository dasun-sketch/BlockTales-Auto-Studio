import unittest

from backend.scene_director import compile_scene_director


class SceneDirectorTests(unittest.TestCase):
    def test_compiles_supported_actions_and_actor_ids(self):
        scene = {
            "position": 2,
            "duration": 8,
            "characters": ["BT-001", "BT-002"],
            "action": "ROOK runs toward MILO, then points at the open classroom door.",
            "dialogue": [{"speaker_id": "BT-002", "line": "Wait for me!"}],
            "camera": "low-angle tracking shot",
            "sfx": ["footsteps", "door creak"],
        }
        cast = [
            {"id": "BT-001", "name": "ROOK"},
            {"id": "BT-002", "name": "MILO"},
        ]

        plan = compile_scene_director(scene, cast)

        self.assertEqual(plan["scene_id"], "2")
        self.assertEqual([item["actor_id"] for item in plan["actors"]], ["BT-001", "BT-002"])
        self.assertEqual(plan["actions"][0]["action"], "RUN")
        self.assertIn("POINT", [item["action"] for item in plan["actions"]])
        self.assertEqual(plan["shots"][0]["framing"], "LOW_ANGLE")
        self.assertEqual(plan["shots"][0]["camera_action"], "TRACKING")
        self.assertEqual(plan["audio"]["sfx"], ["footsteps", "door creak"])


    def test_compiles_emotion_and_secondary_action_cues(self):
        plan = compile_scene_director({
            "duration": 9,
            "characters": ["BT-001", "BT-002"],
            "action": "ROOK panics, dodges the sign, turns toward MILO, then laughs.",
            "camera": "wide tracking shot",
        })
        actions = [event["action"] for event in plan["actions"]]
        self.assertIn("FEAR", actions)
        self.assertIn("DODGE", actions)
        self.assertIn("TURN", actions)
        self.assertIn("LAUGH", actions)


    def test_inferred_actions_keep_the_order_of_the_story_sentence(self):
        plan = compile_scene_director({
            "duration": 8,
            "characters": ["BT-001"],
            "action": "ROOK laughs, then runs toward the gate, then points at the sign.",
        })
        self.assertEqual(
            [event["action"] for event in plan["actions"]],
            ["LAUGH", "RUN", "POINT"],
        )
        for current, following in zip(plan["actions"], plan["actions"][1:]):
            self.assertLessEqual(
                current["start_seconds"] + current["duration_seconds"],
                following["start_seconds"] + 0.01,
            )

    def test_explicit_action_events_take_precedence(self):
        explicit = [{"actor_id": "BT-002", "action": "WAVE", "start_seconds": 1.0}]
        plan = compile_scene_director({
            "duration": 6,
            "characters": ["BT-001", "BT-002"],
            "action": "ROOK runs away.",
            "action_events": explicit,
            "camera": "medium close-up",
        })
        self.assertEqual(plan["actions"], explicit)

    def test_missing_action_uses_safe_idle_or_talk_fallback(self):
        idle = compile_scene_director({"duration": 5, "characters": ["BT-001"], "action": "A quiet room."})
        talk = compile_scene_director({
            "duration": 5, "characters": ["BT-001"],
            "action": "A quiet room.",
            "dialogue": [{"speaker_id": "BT-001", "line": "Hello."}],
        })
        self.assertEqual(idle["actions"][0]["action"], "IDLE")
        self.assertEqual(talk["actions"][0]["action"], "TALK")


if __name__ == "__main__":
    unittest.main()
