"""Extended pipeline tests: score sections, split-screen, voice, runpod."""

from __future__ import annotations

import json
import shutil
import sys
import unittest
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
ANIMATOR = PIPELINE.parent
sys.path.insert(0, str(PIPELINE))

from ri_pipeline.audio_wav import synth_click_track, synth_placeholder_line  # noqa: E402
from ri_pipeline.camera import ease, resolve_move, window_at  # noqa: E402
from ri_pipeline.paths import PRODUCTIONS_DIR  # noqa: E402
from ri_pipeline.runpod import run_job  # noqa: E402
from ri_pipeline.score import (  # noqa: E402
    build_section_grid,
    duration_from_timing,
    manual_grid,
    run_score,
)
from ri_pipeline.split import load_layouts, panel_boxes  # noqa: E402
from ri_pipeline.voice import add_take, current_take_path, replace_line  # noqa: E402
from ri_pipeline.yamlio import dump_yaml  # noqa: E402


def _work(name: str) -> Path:
    path = PRODUCTIONS_DIR / name
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


class ScoreSectionTests(unittest.TestCase):
    def test_manual_grid_and_section_tempo_change(self):
        work = _work("_test_score_sections")
        try:
            track = work / "score" / "click.wav"
            synth_click_track(track, bpm=100, bars=2, beats_per_bar=4)
            sections = [
                {"id": "ballad", "start": 0.0, "end": 2.4, "bpm": 100},
                {"id": "strut", "start": 2.4, "end": 4.8, "bpm": 120},
            ]
            grid = build_section_grid(track, sections, duration=4.8, default_beats_per_bar=4)
            self.assertTrue(grid["bpm_varies"])
            self.assertEqual(grid["sections"][0]["bpm"], 100)
            self.assertEqual(grid["sections"][1]["bpm"], 120)
            shot = {"section": "strut", "duration_beats": 4}
            seconds = duration_from_timing(shot, grid)
            self.assertAlmostEqual(seconds, 2.0, places=3)
            result = run_score(work, attach=track, sections=sections)
            self.assertEqual(result["grid"]["source"], "sections")
            self.assertTrue((work / "score" / "beat-grid.yaml").exists())
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def test_manual_bpm_fallback(self):
        grid = manual_grid(120, duration=2.0, beats_per_bar=4, first_beat=0.0)
        self.assertEqual(grid["source"], "manual")
        self.assertGreaterEqual(len(grid["beats"]), 4)
        self.assertAlmostEqual(grid["beats"][1] - grid["beats"][0], 0.5, places=5)


class SplitAndCameraTests(unittest.TestCase):
    def test_split_2x2_has_four_even_panels(self):
        layouts = load_layouts()
        boxes = panel_boxes(layouts["split-2x2"])
        self.assertEqual(len(boxes), 4)
        for _x, _y, w, h in boxes:
            self.assertEqual(w % 2, 0)
            self.assertEqual(h % 2, 0)

    def test_camera_push_in_zooms(self):
        move = resolve_move("push-in")
        start = window_at(move, 0.0)
        end = window_at(move, 1.0)
        self.assertGreater(end["zoom"], start["zoom"])
        self.assertAlmostEqual(ease("linear", 0.25), 0.25)


class VoicePunchInTests(unittest.TestCase):
    def test_replace_one_line_leaves_the_other(self):
        work = _work("_test_voice")
        try:
            beats = work / "beats"
            beats.mkdir()
            dump_yaml(beats / "scene-01.yaml", {
                "scene": 1,
                "heading": "INT. SAMPLE STAGE - DAY",
                "shots": [{
                    "id": "1.1",
                    "dialogue": [
                        {"id": "1.1.d1", "character": "Sample A", "line": "One"},
                        {"id": "1.1.d2", "character": "Sample B", "line": "Two"},
                    ],
                }],
            })
            a = work / "a.wav"
            b = work / "b.wav"
            punch = work / "punch.wav"
            synth_placeholder_line(a, 300)
            synth_placeholder_line(b, 340)
            synth_placeholder_line(punch, 520)
            add_take(work, "1.1.d1", a)
            add_take(work, "1.1.d2", b)
            before_b = current_take_path(work, "1.1.d2").read_bytes()
            replace_line(work, "1.1.d1", punch)
            after_b = current_take_path(work, "1.1.d2").read_bytes()
            self.assertEqual(before_b, after_b)
            self.assertEqual(current_take_path(work, "1.1.d1").read_bytes(), punch.read_bytes())
        finally:
            shutil.rmtree(work, ignore_errors=True)


class RunpodSafetyTests(unittest.TestCase):
    def test_dry_run_does_not_need_approval(self):
        work = _work("_test_runpod")
        try:
            (work / "screenplay.fountain").write_text("Title: SAMPLE\n", encoding="utf-8")
            plan = run_job(work, "animate", dry_run=True, approve=False, backend_name="mock")
            self.assertEqual(plan["status"], "dry-run")
            log = json.loads((work / "runpod" / "last-run.json").read_text())
            self.assertNotIn("pod_id", log)
            dumped = json.dumps(log)
            self.assertNotIn("secret-value", dumped)
            self.assertIn("environment only", dumped)
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def test_execute_without_approve_refuses(self):
        work = _work("_test_runpod_refuse")
        try:
            (work / "screenplay.fountain").write_text("Title: SAMPLE\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                run_job(work, "animate", dry_run=False, approve=False, backend_name="mock")
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def test_mock_stops_pod_even_on_failure(self):
        work = _work("_test_runpod_fail")
        try:
            (work / "screenplay.fountain").write_text("Title: SAMPLE\n", encoding="utf-8")
            with self.assertRaises(Exception):
                run_job(
                    work, "animate", dry_run=False, approve=True,
                    backend_name="mock", fail_after_start=True,
                )
            log = json.loads((work / "runpod" / "last-run.json").read_text())
            self.assertTrue(log.get("stopped"))
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def test_spend_cap_refuses(self):
        work = _work("_test_runpod_cap")
        try:
            (work / "screenplay.fountain").write_text("Title: SAMPLE\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                run_job(
                    work, "animate", dry_run=True, max_minutes=120, max_usd=0.1, usd_per_hour=1.0
                )
        finally:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
