"""Validate native autosave checkpoint placement and safe load destinations."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCATIONS = ("hearth", "yard", "kiln", "fen", "spire", "bench", "den", "arcade")


class AutosaveTests(unittest.TestCase):
    def test_safe_menu_checkpoints(self):
        for name in LOCATIONS:
            with self.subTest(scene=name):
                scene = json.loads(
                    (ROOT / "project/scenes" / name / "scene.gbsres").read_text()
                )
                events = scene["script"]
                if name != "arcade":
                    loop = next(e for e in events if e["command"] == "EVENT_LOOP")
                    events = loop["children"]["true"]
                index = next(
                    i for i, e in enumerate(events) if e["command"] == "EVENT_MENU"
                )
                save = events[index - 1]
                self.assertEqual(save["command"], "EVENT_SAVE_DATA")
                self.assertEqual(save["args"]["saveSlot"], 0)
                self.assertEqual(save["children"]["true"], [])
                load = save["children"]["load"]
                self.assertEqual(len(load), 1)
                self.assertEqual(load[0]["command"], "EVENT_SWITCH_SCENE")
                self.assertEqual(load[0]["args"]["sceneId"], scene["id"])


if __name__ == "__main__":
    unittest.main()
