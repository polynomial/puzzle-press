"""Regressions at the solver / mesh / native project boundaries."""

import json
import unittest
from pathlib import Path

from mesh import PRINTS, validate, write_plate
from models import CORD, PLATES
from replay import check_cord, check_duet, check_loom, check_route
from verify import studio_project, verify


class Collection(unittest.TestCase):
    def setUp(self):
        self.w = json.loads(Path("build/answers.json").read_text())

    def test_a1_matches_every_source_triangle(self):
        for name, model in PLATES.items():
            with self.subTest(name=name):
                verify(PRINTS / "a1" / f"{name}-a1.3mf", model())

    def test_embedded_profiles_follow_the_file(self):
        import shutil
        import tempfile

        with tempfile.TemporaryDirectory(dir="build") as folder:
            download = Path(folder) / "download.3mf"
            shutil.copyfile(PRINTS / "a1/fit-key-a1.3mf", download)
            self.assertTrue(studio_project(download))
            shutil.copyfile(PRINTS / "fit-key.3mf", download)
            self.assertFalse(studio_project(download))

    def test_broken_triangle_seam(self):
        key = PLATES["fit-key"]()[0]
        with self.assertRaisesRegex(AssertionError, "seam"):
            validate(key.faces[1:], 1)

    def test_overlapping_parts(self):
        key = PLATES["fit-key"]()[0]
        with self.assertRaises(AssertionError):
            write_plate("invalid", [key, key])

    def test_gap_in_slide_sequence(self):
        moves = self.w["slides"]
        with self.assertRaises(AssertionError):
            check_route([moves[0], moves[-1]])

    def test_repeated_bead(self):
        snake = self.w["snake"]
        self.assertEqual(len(snake), len(CORD))
        snake[-1] = snake[0]
        with self.assertRaises(AssertionError):
            check_cord(snake)

    def test_wrong_notch_direction(self):
        self.w["loom"][0] ^= 1
        with self.assertRaises(AssertionError):
            check_loom(self.w["loom"])

    def test_cube_order_cannot_start_on_top(self):
        self.w["order"].reverse()
        with self.assertRaises(AssertionError):
            check_duet(self.w)


if __name__ == "__main__":
    unittest.main()
