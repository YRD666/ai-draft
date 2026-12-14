import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.outline import outline
from scripts.references import references

ROOT = Path(__file__).resolve().parents[1]


class WritingTests(unittest.TestCase):
    def test_outline(self):
        self.assertEqual(
            outline("## 甲 ###\n#### 乙\n### 丙\n    # 注释\n# 丁\n"),
            "- 甲\n  - 乙\n  - 丙\n- 丁\n",
        )

    def test_fences(self):
        text = "# 开头\n````py\n```\n# 注释\n````\n~~~\n# 忽略\n~~~~\n## 结尾"
        self.assertEqual(outline(text), "- 开头\n  - 结尾\n")
        with self.assertRaises(ValueError):
            outline("正文\n```\n# 代码")

    def test_references(self):
        rows = '题名,作者,链接\n"One, two",,https://example.org/\n三,李,\n'
        self.assertEqual(references(io.StringIO(rows)),
                         "## 参考文献\n\n1. One, two · <https://example.org/>\n2. 李 · 三\n")

    def test_bad_references(self):
        for data in ("作者\n甲", "题名\n", "题名,作者\n,甲", "题名\n甲,乙",
                     "题名,链接\n甲,file:///local"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                references(io.StringIO(data))

    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            for tool, sample in [("outline", "paper.md"), ("references", "references.csv")]:
                target = Path(folder) / (tool + ".md")
                cmd = [sys.executable, str(ROOT / "scripts" / (tool + ".py")),
                       str(ROOT / "examples" / sample), "-o", str(target)]
                subprocess.run(cmd, capture_output=True, check=True)
                first = target.read_bytes()
                self.assertTrue(first)
                self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
                self.assertEqual(target.read_bytes(), first)
