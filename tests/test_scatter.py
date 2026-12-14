import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from scripts.scatter import read_points, render


class ScatterTests(unittest.TestCase):
    def test_overlap_and_missing(self):
        data = io.StringIO("x,y,g\n-1,0,A\n-1,0,A\n-1,0,B\nNA,1,A\n0,,B\n")
        points, skipped = read_points(data, "x", "y", "g")
        self.assertEqual(skipped, 2)
        self.assertEqual(points[(-1, 0)], {"A": 2, "B": 1})
        tree = ElementTree.fromstring(render(points, skipped, "x", "y", "g"))
        self.assertEqual(len(tree.findall(".//{*}g/{*}path")), 2)

    def test_negative_and_escaping(self):
        data = io.StringIO("x&,y,g\n-5,1,<script>\n0,-1,A&B\n3,5,C\n")
        points, skipped = read_points(data, "x&", "y", "g")
        svg = render(points, skipped, "x&", "y", "g")
        self.assertIn("&lt;script&gt;", svg)
        self.assertIn("A&amp;B", svg)
        self.assertIn(">0</text>", svg)
        ElementTree.fromstring(svg)

    def test_bad_data(self):
        for row in ("1,inf", "2,text", "NA,NA", "1,2,3"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                read_points(io.StringIO("x,y\n" + row), "x", "y")

    def test_cli(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "散点.svg"
            cmd = [sys.executable, str(root / "scripts/scatter.py"), str(root / "examples/lunch.csv"),
                   "--x", "等候分钟", "--y", "满意度", "--group", "窗口", "-o", str(target)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertIn("有效 11", target.read_text(encoding="utf-8"))
            ElementTree.parse(target)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
