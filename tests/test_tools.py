import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parents[1] / "last72" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check import check
from sources import find


def run(tool, *args, minimal=False, ok=True):
    cmd = [sys.executable, "-B", "-X", "utf8"]
    if minimal:
        cmd.append("-S")
    p = subprocess.run([*cmd, str(SCRIPTS / (tool + ".py")), *map(str, args)],
                       capture_output=True, encoding="utf-8", timeout=25)
    if (p.returncode == 0) != ok:
        raise AssertionError((p.stdout, p.stderr))
    return p.stdout


class Course(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "高等 数学"
        self.root.mkdir()
        self.review = self.root / "review"

    def record(self, *args):
        run("review", self.root, "record", *args, minimal=True)

    def resume(self, *args):
        return json.loads(run("review", self.root, "resume", *args, minimal=True))

    def test_manual_notes_survive(self):
        self.review.mkdir()
        path = self.review / "progress.md"
        path.write_text("我的旧记录", encoding="utf-8")
        run("review", self.root, "init")
        self.assertEqual(path.read_text(encoding="utf-8"), "我的旧记录")
        self.record("Q1", "分段卡住", "--step", "会写 |v|", "--cause", "a < b")
        self.assertTrue(path.read_text(encoding="utf-8").startswith("我的旧记录"))
        self.assertEqual(self.resume()[0]["step"], "会写 |v|")
        self.assertEqual(self.resume()[0]["last_error"], "a < b")

    def test_delayed_retry_and_history(self):
        self.record("Q1", "跟做", "--cause", "把路程当位移")
        self.assertFalse(self.resume("--ready"))
        self.assertEqual(self.resume("--new-session", "--ready")[0]["question"], "Q1")
        self.record("Q2", "独立完成")
        self.record("Q2", "独立完成")
        self.assertFalse(self.resume("--ready"))
        self.record("Q3", "独立完成")
        self.assertEqual([r["question"] for r in self.resume("--ready")], ["Q1"])
        self.record("Q1", "独立完成")
        self.assertFalse(self.resume("--ready"))
        self.assertEqual(self.resume()[-1]["last_error"], "把路程当位移")

    def test_custom_schedule(self):
        self.record("Q1", "独立完成", "--due", "2001-01-01T09:00")
        self.record("Q2", "自拟变式", "--due", "2099-01-01T09:00+08:00")
        self.assertEqual([r["question"] for r in self.resume("--new-session", "--ready")], ["Q1"])

    def test_transcript_and_text(self):
        (self.root / "末课.srt").write_text("1\n00:10:00,000 --> 00:10:02,000\n注意路程\n", encoding="utf-8")
        (self.root / "作业.md").write_text("第一章\nQ1 求路程", encoding="utf-8")
        hits = json.loads(run("sources", self.root, "路程", "作业.md", "末课.srt", minimal=True))
        self.assertEqual([h["at"] for h in hits["hits"]], ["L2", "00:10:00,000"])
        run("sources", self.root, "路程", "末课.srt", "--at", "00:10:00,000", "--save", "Q1", "推断")
        path = self.review / "plan.md"
        before = path.read_text(encoding="utf-8")
        self.assertIn("推断 | 末课.srt | 00:10:00,000 | 注意路程", before)
        run("sources", self.root, "必考", "作业.md", "--at", "L2", "--save", "Q1", "明示", ok=False)
        self.assertEqual(before, path.read_text(encoding="utf-8"))

    def test_outside_and_unreadable(self):
        (self.root.parent / "other.txt").write_text("secret", encoding="utf-8")
        (self.root / "录音.mp3").touch()
        data = json.loads(run("sources", self.root, "secret", "../other.txt", "录音.mp3"))
        self.assertFalse(data["hits"])
        self.assertEqual(len(data["unchecked"]), 2)
        self.assertFalse(self.review.exists())

    def test_slide_order_and_missing_slide(self):
        with ZipFile(self.root / "期末.pptx", "w") as z:
            z.writestr("ppt/presentation.xml", '<p xmlns:r="urn:r"><sldIdLst><sldId r:id="r2"/></sldIdLst></p>')
            z.writestr("ppt/_rels/presentation.xml.rels", '<rels><r Id="r2" Target="slides/slide7.xml"/></rels>')
            z.writestr("ppt/slides/slide7.xml", "<s><p><r><t>路</t><t>程</t></r></p></s>")
        self.assertEqual(list(find(self.root, "期末.pptx", "路程"))[0]["at"], "P1")
        with self.assertRaises(ValueError):
            list(find(self.root, "期末.pptx", "路程", "P7"))

    @unittest.skipUnless(all(importlib.util.find_spec(m) for m in ("pypdf", "reportlab")), "PDF extras")
    def test_pdf_pages(self):
        from reportlab.pdfgen.canvas import Canvas
        pdf = Canvas(str(self.root / "例题.pdf"))
        pdf.showPage()
        pdf.drawString(10, 200, "velocity")
        pdf.save()
        self.assertEqual(list(find(self.root, "例题.pdf", "velocity"))[0]["at"], "P2")


class Calculation(unittest.TestCase):
    def test_without_sympy(self):
        for expr, expected, status in [("0.1+0.2", "0.3", "match"), ("2*4", "0", "different"),
                                       ("diff(x**2,x)", "2*x", "unknown"), ("1/0", "0", "unknown")]:
            self.assertEqual(json.loads(run("check", expr, expected, minimal=True))["status"], status)

    def test_unsupported(self):
        for expr in ("__import__('os')", "x.__class__", "1**100000", "1//2"):
            self.assertEqual(json.loads(run("check", expr, "1"))["status"], "unknown")

    @unittest.skipUnless(importlib.util.find_spec("sympy"), "SymPy")
    def test_math_and_domain(self):
        for t, displacement, distance in [(4, 0, 8), (3, -3, 5)]:
            self.assertEqual(check(f"integral(2*t-4,t,0,{t})", str(displacement))["status"], "match")
            self.assertEqual(check(f"integral(abs(2*t-4),t,0,{t})", str(distance))["status"], "match")
        self.assertEqual(check("diff(sin(x)**2,x)", "sin(2*x)")["status"], "match")
        self.assertIn("x != 0", check("x/x", "1")["conditions"])
        self.assertEqual(check("(x+1)**2", "x**2+1")["counterexample"]["at"], "x=1")


if __name__ == "__main__":
    unittest.main()
