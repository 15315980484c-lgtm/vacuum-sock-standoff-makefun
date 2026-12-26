"""Tests for the wordless vacuum-vs-sock standoff picture."""
import os
import struct
import tempfile
import unittest

import main


class TestEntry(unittest.TestCase):
    def test_canvas_is_1024_square(self):
        c = main.render()
        self.assertEqual((c.w, c.h), (1024, 1024))
        self.assertEqual(len(c.px), 1024 * 1024 * 3)

    def test_png_header_and_size(self):
        c = main.render()
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "entry.png")
            size = c.save_png(path)
            with open(path, "rb") as f:
                data = f.read()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", data[16:24]), (1024, 1024))
        self.assertLessEqual(size, 1024 * 1024)
        self.assertEqual(size, len(data))

    def test_scene_has_both_duelists(self):
        c = main.render()

        def pixel(x, y):
            i = (y * c.w + x) * 3
            return tuple(c.px[i:i + 3])

        # vacuum shell (left) is pale grey, sock leg (right) is warm white,
        # rug between/below them is deep red: three distinct regions.
        self.assertNotEqual(pixel(300, 700), pixel(750, 600))
        self.assertNotEqual(pixel(512, 900), pixel(300, 700))
        # many distinct colours: a detailed scene, not a blank fill
        colours = {tuple(c.px[i:i + 3]) for i in range(0, len(c.px), 3 * 997)}
        self.assertGreater(len(colours), 12)

    def test_main_never_crashes(self):
        main.main()  # writes /output/entry.png or falls back, never raises


if __name__ == "__main__":
    unittest.main()
