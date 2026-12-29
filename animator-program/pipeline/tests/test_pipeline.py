"""Pipeline tests. Run from animator-program/:

    python3 -m unittest discover -s pipeline/tests -v
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
ANIMATOR = PIPELINE.parent
sys.path.insert(0, str(PIPELINE))

from ri_pipeline.beats import (  # noqa: E402
    collect_unresolved,
    generate_all,
    merge_sheet,
    write_beats,
)
from ri_pipeline.cast import load_cast  # noqa: E402
from ri_pipeline.compile import compile_production  # noqa: E402
from ri_pipeline.fountain import parse_fountain  # noqa: E402
from ri_pipeline.library import ActionLibrary  # noqa: E402
from ri_pipeline.locations import load_locations  # noqa: E402
from ri_pipeline.paths import POSES_DIR, PRODUCTIONS_DIR, RIGS_DIR  # noqa: E402


SAMPLE = """Title: SAMPLE — NOT CANON

INT. SAMPLE STAGE - DAY

[[shot: two-shot]]
[[location: sample-stage]]

DIG and IAU stand on the sample stage.

DIG
[[action: DIG raise]]
Hello from the sample.

IAU
(fold)
Sample reply.
"""


class FountainTests(unittest.TestCase):
    def test_parses_scene_action_character_dialogue_parenthetical_notes(self):
        play = parse_fountain(SAMPLE, "sample.fountain")
        self.assertEqual(play.title_page.get("Title"), "SAMPLE — NOT CANON")
        self.assertEqual(len(play.scenes), 1)
        scene = play.scenes[0]
        self.assertTrue(scene.heading.startswith("INT. SAMPLE STAGE"))
        kinds = [type(el).__name__ for el in scene.elements]
        self.assertIn("Note", kinds)
        self.assertIn("Action", kinds)
        self.assertIn("Dialogue", kinds)
        dialogue = [el for el in scene.elements if type(el).__name__ == "Dialogue"]
        self.assertEqual(dialogue[0].character, "DIG")
        self.assertEqual(dialogue[1].parenthetical, "fold")
        self.assertIn("Sample reply", dialogue[1].text)


class BeatTests(unittest.TestCase):
    def setUp(self):
        self.cast = load_cast()
        self.locations = load_locations()
        self.library = ActionLibrary()

    def test_sample_makes_one_two_shot_with_two_characters(self):
        play = parse_fountain(SAMPLE)
        sheets, issues = generate_all(play, self.cast, self.locations, self.library)
        self.assertEqual(issues, [])
        shot = sheets[0]["shots"][0]
        self.assertEqual(shot["framing"], "two-shot")
        names = [c["name"] for c in shot["characters"]]
        self.assertEqual(names, ["Dig", "Iau"])
        actions = {c["name"]: c["action"] for c in shot["characters"]}
        self.assertEqual(actions["Dig"], "raise")
        self.assertEqual(actions["Iau"], "fold")

    def test_unknown_character_action_location_are_reported_with_the_beat(self):
        text = """
INT. NOWHERE ROOM - NIGHT

ZORP
Hello.

DIG
[[action: DIG moonwalk]]
Hi.
"""
        play = parse_fountain(text)
        sheets, issues = generate_all(play, self.cast, self.locations, self.library)
        kinds = {i.kind for i in issues}
        self.assertIn("location", kinds)
        self.assertIn("character", kinds)
        self.assertIn("action", kinds)
        for i in issues:
            self.assertTrue(i.shot)
            self.assertGreaterEqual(i.scene, 1)

    def test_medium_rare_dialogue_ok_depiction_refused(self):
        voice = """
INT. SAMPLE STAGE - DAY

[[location: sample-stage]]

MEDIUM RARE
Stay on the radio.
"""
        play = parse_fountain(voice)
        sheets, issues = generate_all(play, self.cast, self.locations, self.library)
        self.assertFalse(any(i.kind == "voice_only" for i in issues))
        self.assertEqual(sheets[0]["shots"][0]["characters"], [])
        self.assertTrue(sheets[0]["shots"][0]["dialogue"][0]["voice_only"])

        depicted = """
INT. SAMPLE STAGE - DAY

[[location: sample-stage]]

MEDIUM RARE walks to the counter.
"""
        play = parse_fountain(depicted)
        sheets, issues = generate_all(play, self.cast, self.locations, self.library)
        self.assertTrue(any(i.kind == "voice_only" for i in issues))

    def test_regenerate_keeps_writer_edits(self):
        play = parse_fountain(SAMPLE)
        sheets, _ = generate_all(play, self.cast, self.locations, self.library)
        generated = sheets[0]
        previous = json.loads(json.dumps(generated))
        current = json.loads(json.dumps(generated))
        current["shots"][0]["duration"] = 9.5
        current["shots"][0]["characters"][0]["placement"] = "right"
        merged, notes = merge_sheet(generated, current, previous)
        self.assertEqual(merged["shots"][0]["duration"], 9.5)
        self.assertEqual(merged["shots"][0]["characters"][0]["placement"], "right")
        self.assertTrue(any("duration" in n for n in notes))


class CompileTests(unittest.TestCase):
    def test_compile_sample_two_characters(self):
        work = ANIMATOR / "studio" / "productions" / "_test_compile"
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        (work / "screenplay.fountain").write_text(SAMPLE, encoding="utf-8")
        play = parse_fountain(SAMPLE, "screenplay.fountain")
        sheets, issues = generate_all(play)
        self.assertEqual(issues, [])
        write_beats(work, sheets, merge=False)
        written, issues = compile_production(work, draft=False)
        self.assertEqual(issues, [])
        self.assertEqual(len(written), 1)
        doc = json.loads(written[0].read_text())
        self.assertEqual(len(doc["characters"]), 2)
        self.assertEqual(doc["framing"], "two-shot")
        shutil.rmtree(work)

    def test_compile_refuses_unresolved(self):
        work = ANIMATOR / "studio" / "productions" / "_test_unresolved"
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        text = "INT. NOWHERE ROOM - DAY\n\nZORP\nHi.\n"
        (work / "screenplay.fountain").write_text(text, encoding="utf-8")
        play = parse_fountain(text)
        sheets, _ = generate_all(play)
        write_beats(work, sheets, merge=False)
        written, issues = compile_production(work, draft=False)
        self.assertEqual(written, [])
        self.assertTrue(issues)
        shutil.rmtree(work)


class StudioLayoutTests(unittest.TestCase):
    def test_default_paths_exist(self):
        self.assertTrue(RIGS_DIR.is_dir())
        self.assertEqual(len(list(RIGS_DIR.glob("*.rig.v2.json"))), 34)
        cast = load_cast()
        for color, rig in (("BLUE", "yni-blue"), ("GREEN", "yni-green"),
                           ("RED", "yni-red"), ("YELLOW", "yni-yellow")):
            entry = cast.lookup(color)
            self.assertIsNotNone(entry)
            self.assertEqual(entry.rig, rig)
            self.assertTrue((POSES_DIR / f"{rig}.yaml").exists())
        self.assertTrue((POSES_DIR / "dig.yaml").exists())
        self.assertTrue((PRODUCTIONS_DIR / "sample-not-canon" / "screenplay.fountain").exists())
        mr = cast.lookup("MEDIUM RARE")
        self.assertIsNotNone(mr)
        self.assertTrue(mr.voice_only)
        self.assertIsNone(mr.rig)


if __name__ == "__main__":
    unittest.main()
