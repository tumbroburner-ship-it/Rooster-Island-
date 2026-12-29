"""Idle motion, hit timing, chase math, and sequence QC."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PIPELINE))

from ri_pipeline.motion import hit_keys, idle_keys, reaction_keys, wheel_degrees  # noqa: E402
from ri_pipeline.sequence_qc import qc_sequence  # noqa: E402


class MotionTests(unittest.TestCase):
    def test_idle_is_offset_and_varies(self):
        a = idle_keys(2.0, 0, fps=12)
        b = idle_keys(2.0, 1, fps=12)
        self.assertNotEqual(a[3]["pose"], b[3]["pose"])
        self.assertNotEqual(a[0]["pose"], a[6]["pose"])
        self.assertEqual(a[0]["idle"], "breathe")
        self.assertEqual(b[0]["idle"], "shift")

    def test_hit_has_four_phases_and_a_short_strike(self):
        keys = hit_keys(24)
        phases = [k["phase"] for k in keys]
        self.assertEqual(phases[:4], ["ready", "wind-up", "strike", "impact"])
        strike = next(k for k in keys if k["phase"] == "strike")
        wind = next(k for k in keys if k["phase"] == "wind-up")
        self.assertLessEqual(strike["t"] - wind["t"], 2.0 / 24.0 + 1e-6)
        recover = next(k for k in keys if k["phase"] == "recovery")
        impact = next(k for k in keys if k["phase"] == "impact")
        self.assertGreater(recover["t"] - impact["t"], strike["t"] - wind["t"])
        self.assertGreater(recover["pose"]["upperarm_R"], 0)

    def test_reaction_is_head_then_torso_then_feet(self):
        keys = reaction_keys(24, contact_t=1.0)
        self.assertEqual([k["phase"] for k in keys[:4]], ["contact", "head", "torso", "feet"])
        self.assertIn("head", keys[1]["pose"])
        self.assertNotIn("torso", keys[1]["pose"])
        self.assertIn("torso", keys[2]["pose"])
        self.assertIn("thigh_L", keys[3]["pose"])

    def test_wheels_match_ground_speed(self):
        # One circumference of travel is one full turn.
        radius = 10.0
        self.assertAlmostEqual(wheel_degrees(2 * 3.141592653589793 * radius, radius), 360.0, places=4)


class SequenceQcTests(unittest.TestCase):
    def test_qc_flags_split_stage_weak_camera_and_screen_flip(self):
        root = Path("/tmp/ri-qc-fixture")
        if root.exists():
            import shutil
            shutil.rmtree(root)
        (root / "beats").mkdir(parents=True)
        (root / "render" / "shots").mkdir(parents=True)
        (root / "beats" / "scene-01.yaml").write_text(
            "scene: 1\nheading: TEST\nshots:\n"
            "- id: '1.1'\n  duration: 2\n  travel: right\n  characters:\n"
            "  - name: BLUE\n    action: sing\n"
            "- id: '1.2'\n  duration: 2\n  travel: left\n  characters:\n"
            "  - name: BLUE\n    action: sing\n",
            encoding="utf-8",
        )
        shot = {
            "shot_id": "1.1",
            "duration": 2.0,
            "size": [1280, 720],
            "camera": "push-in-soft",
            "formation": None,
            "framing": "wide",
            "background": "stage.png",
            "characters": [{
                "id": "yni-blue-1",
                "name": "BLUE",
                "action": "rest",
                "intended_action": "sing",
                "placement": {"scale": 0.3, "offset": [400, 200]},
                "keys": [{"t": 0.0, "pose": {}}, {"t": 2.0, "pose": {}}],
            }],
            "split_screen": {
                "layout": "split-2x2",
                "panels": [{
                    "size": [630, 350],
                    "background": "stage.png",
                    "characters": [{
                        "placement": {"scale": 0.25, "offset": [200, 40]},
                    }],
                }],
            },
        }
        (root / "render" / "shots" / "scene-01-shot-1-1.json").write_text(json.dumps(shot), encoding="utf-8")
        report = qc_sequence(root)
        kinds = {item["kind"] for item in report["findings"]}
        self.assertIn("dropped-action", kinds)
        self.assertIn("frozen", kinds)
        self.assertIn("split", kinds)
        self.assertIn("screen-direction", kinds)

    def test_layer_qc_flags_prop_order_and_missing_parts(self):
        from ri_pipeline.layer_qc import check_character_layers
        bad = {
            "name": "BLUE",
            "rig": "yni-blue",
            "keys": [{"t": 0.0, "layers": "hold"}],
            "layer_states": {
                "hold": {
                    "order": [
                        "tail", "thigh_R", "thigh_L", "shin_R", "shin_L", "torso",
                        "upperarm_R", "upperarm_L", "forearm_R", "forearm_L", "show-bass", "head",
                    ],
                    "props": [{"name": "show-bass", "after": "forearm_L"}],
                }
            },
        }
        kinds = {item["kind"] for item in check_character_layers("1.1", bad)}
        self.assertIn("layer-prop", kinds)

        missing = {
            "name": "BLUE",
            "rig": "yni-blue",
            "keys": [{"t": 0.0, "layers": "rest"}],
            "layer_states": {"rest": {"order": ["torso", "head"], "props": []}},
        }
        kinds = {item["kind"] for item in check_character_layers("1.1", missing)}
        self.assertIn("layer-missing", kinds)


if __name__ == "__main__":
    unittest.main()
