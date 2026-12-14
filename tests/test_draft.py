import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from draft import render, summarize


class ReportTests(unittest.TestCase):
    def test_grouped(self):
        data = io.StringIO("group,x\nA,0\nB,NA\nA,6\nA,3\nA,11\nB,\n")
        groups = summarize(data, "x", "group")
        self.assertEqual(groups["A"].metrics(), (5, 4.5, 0, 11))
        self.assertEqual(groups["B"].missing, 2)
        self.assertEqual(groups["B"].metrics(), (None,) * 4)
        self.assertIn("有效 4　·　缺失 2", render(groups, "x", "group"))

    def test_single_column(self):
        groups = summarize(io.StringIO('x\n0\n0\n""\n'), "x")
        self.assertEqual(groups["全部"].missing, 1)
        self.assertIn("width:0.0%", render(groups, "x"))

    def test_signed_scale(self):
        groups = summarize(io.StringIO("g,x\nA,-4\nB,2\n"), "x", "g")
        html = render(groups, "x", "g")
        self.assertIn("left:0.0%;width:50.0%", html)
        self.assertIn("left:50%;width:25.0%", html)

    def test_html_escaping(self):
        data = io.StringIO('g,<x>\n"<script>,a",2\n,1\n')
        html = render(summarize(data, "<x>", "g"), "<x>", "g")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;,a", html)
        self.assertIn("&lt;x&gt;", html)
        self.assertIn("（分组为空）", html)

    def test_invalid_input(self):
        for text in ["", "x\n", "y\n1", "x,x\n1,2", "x\n1,2", "x\ninf", "x\nabc"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                summarize(io.StringIO(text), "x")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "数据.csv"
            source.write_text("组,值\n甲,3\n乙,4\n", encoding="utf-8-sig")
            target = root / "报告.html"
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] / "draft.py"),
                   str(source), "--value", "值", "--group", "组", "-o", str(target)]
            subprocess.run(cmd, check=True, capture_output=True)
            html = target.read_text(encoding="utf-8")
            self.assertIn("有效 2", html)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), html)


if __name__ == "__main__":
    unittest.main()
