import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class CsvCommands(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "样例.csv"
        self.source.write_text("组,甲,乙\n A ,1,NA\nA,1,NA\nB,0,3\nB,,4\n",
                               encoding="utf-8-sig")

    def invoke(self, tool, *args, source=None, fail=False):
        path = self.root / tool
        result = subprocess.run([sys.executable, str(SCRIPTS / (tool + ".py")),
                                 str(source or self.source), *args, "-o", str(path)],
                                capture_output=True, text=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return path

    def test_clean_keeps_distinct_observations(self):
        clean = self.invoke("clean", "--normalize-missing")
        self.assertEqual(clean.read_text(encoding="utf-8-sig").splitlines(),
                         ["组,甲,乙", "A,1,", "A,1,", "B,0,3", "B,,4"])
        profile = self.invoke("describe", source=clean).read_text(encoding="utf-8")
        self.assertIn("| 甲 | 数值 | 3 | 1 | 25.0% | 2 | 0 | 1 |", profile)

    def test_deduplicate_and_exclusive_output(self):
        clean = self.invoke("clean", "--deduplicate")
        original = clean.read_bytes()
        self.assertEqual(len(original.splitlines()), 4)
        self.invoke("clean", fail=True)
        self.assertEqual(clean.read_bytes(), original)

    def test_melt_preserves_blanks(self):
        path = self.invoke("melt", "--columns", "乙", "甲")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[1], [" A ", "乙", "NA"])
        self.assertEqual(rows[-1], ["B", "甲", ""])

    def test_percent_excludes_missing(self):
        path = self.invoke("crosstab", "--rows", "组", "--cols", "甲", "--percent")
        text = path.read_text(encoding="utf-8")
        self.assertIn("| A | 100.0% | 0.0% | 2 |", text)
        self.assertIn("| B | 0.0% | 100.0% | 1 |", text)

    def test_markdown_order_and_escaping(self):
        self.source.write_text('x,y\n"<img>|a\nb",012\nc,d\n', encoding="utf-8")
        path = self.invoke("table", "--columns", "y", "x", "--limit", "1")
        text = path.read_text(encoding="utf-8")
        self.assertIn("| 012 | &lt;img&gt;&#124;a<br>b |", text)
        self.assertEqual(len(text.splitlines()), 3)

    def test_invalid_inputs_leave_no_output(self):
        for tool, args in [("melt", ["--columns", "甲", "甲"]),
                           ("table", ["--columns", "丙"]),
                           ("crosstab", ["--rows", "组", "--cols", "组"])]:
            self.assertFalse(self.invoke(tool, *args, fail=True).exists())
        for text in ["", "a,a\n0,1\n", "a,b\n0\n", "a,b\n1,2,3\n"]:
            self.source.write_text(text, encoding="utf-8")
            self.assertFalse(self.invoke("describe", fail=True).exists())
