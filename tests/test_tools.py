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

    def tool(self, *args):
        return run("review", self.root, *args, minimal=True)

    def link(self, q, topic, minutes, *args):
        self.tool("link", q, "--topic", topic, "--minutes", minutes, "--rule", "方向",
                  "--source", "作业P5", "--basis", "明示", *args)

    def test_notes_and_aliases(self):
        self.record("A", "独立做对")
        path = self.review / "progress.md"
        with path.open("a", encoding="utf-8") as f:
            f.write("\n我的手写笔记\n")
        self.record("B", "已掌握")
        self.record("C", "迁移通过")
        data = path.read_text(encoding="utf-8")
        self.assertEqual(data.count("| 时间 | 题号"), 1)
        self.assertTrue(data.endswith("我的手写笔记\n"))
        self.assertFalse(self.resume("--ready", "--new-session"))
        self.assertEqual([v["status"] for v in self.resume()], ["独立完成", "独立完成", "变式通过"])

    def test_linked_learning_map(self):
        self.link("A", "定积分", 7)
        self.link("B", "几何面积", 3, "--variant-of", "A")
        self.record("A", "跟做", "--cause", "正负抵消")
        self.record("B", "变式通过")
        self.record("旧题", "卡住")
        m = json.loads(self.tool("map"))
        a, b = m["rules"]["方向"]
        self.assertEqual((a["last_error"], a["source"], a["basis"]), ("正负抵消", "作业P5", "明示"))
        self.assertEqual((b["variant_of"], b["status"]), ("A", "变式通过"))
        self.assertEqual(m["unlinked"][0]["question"], "旧题")

    def test_budget_replan(self):
        self.link("C", "几何", 5, "--priority", 3)
        self.link("A", "零点", 2, "--priority", 1)
        self.link("B", "定积分", 6, "--needs", "A", "--priority", 5)
        def plan(minutes):
            return json.loads(self.tool("route", "--minutes", minutes, "--reserve", 2))
        m = plan(10)
        self.assertEqual([v["question"] for v in m["plan"]], ["A", "B"])
        self.assertIn("C", m["deferred"])
        self.record("A", "独立完成")
        self.record("B", "提示后做对")
        self.assertEqual([v["question"] for v in plan(7)["plan"]], ["C"])
        self.record("C", "跟做")
        self.assertEqual([r["question"] for r in self.resume("--ready", "--new-session")], ["B", "C"])
        self.assertEqual(plan(2)["plan"], [])

    def test_exam_is_blind(self):
        self.link("私有A", "板块一", 4, "--stem", "题干甲")
        self.link("私有B", "板块二", 3, "--stem", "题干乙")
        self.link("私有C", "板块一", 2, "--stem", "题干丙", "--variant-of", "私有A")
        self.record("私有C", "跟做")
        raw = self.tool("exam", "--minutes", 8, "--count", 3)
        self.assertNotRegex(raw, "板块|方向|作业|私有|提示|明示|题干丙")
        sheet = json.loads(raw)
        self.assertEqual(set(sheet["questions"]), {"题干甲", "题干乙"})
        run("review", self.root, "exam", "--minutes", 8, ok=False)
        key = json.loads(self.tool("submit"))
        self.assertEqual(key["question_ids"], [{"题干甲":"私有A", "题干乙":"私有B"}[s]
                                                for s in sheet["questions"]])
        self.assertFalse(key["overtime"])
        run("review", self.root, "submit", ok=False)
        self.assertEqual(len(self.resume()), 1)

    def test_exam_can_fit_two_in_place_of_one(self):
        self.link("A", "第一章", 8, "--priority", 5, "--stem", "甲题")
        self.link("B", "第二章", 4, "--stem", "乙题")
        self.link("C", "第三章", 4, "--stem", "丙题")
        self.record("A", "独立完成")
        self.assertEqual(set(json.loads(self.tool("exam", "--minutes", 8))["questions"]), {"乙题", "丙题"})
        self.tool("submit")
        self.assertEqual(json.loads(self.tool("exam", "--minutes", 8, "--practiced"))["questions"], ["甲题"])

    def test_legacy_migration(self):
        self.record("Q1", "跟做")
        path = self.review / "progress.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| 跟做 |", "| 迁移通过 |"), encoding="utf-8")
        self.assertFalse(self.resume("--ready", "--new-session"))
        self.link("Q1", "应用", 4, "--priority", 4)
        self.link("Q1", "应用", 6, "--priority", 5)
        rows = json.loads(self.tool("map"))["rules"]["方向"]
        self.assertEqual([(r["minutes"], r["status"]) for r in rows], [(6, "变式通过")])

    def test_priority_cycle_and_clock(self):
        from practice import route, exam_event
        from datetime import datetime
        items = {q: dict(priority=2, minutes=5, needs=[other]) for q, other in (("A", "B"), ("B", "A"))}
        self.assertFalse(route(items, [], 30, 5)["plan"])
        log = [["开考", "2026-12-20T20:30:00+08:00", "2026-12-20T20:40:00+08:00", "A B"]]
        _, result = exam_event(log, datetime.fromisoformat("2026-12-20T20:40:01+08:00"))
        self.assertTrue(result["overtime"])
        self.assertEqual(result["seconds"], 601)

    def test_cross_caption_and_repeat(self):
        (self.root / "末课.srt").write_text(
            "1\n00:00:00,000 --> 00:00:01,000\n期末\n\n2\n00:00:01,000 --> 00:00:03,000\n肯定要考\n",
            encoding="utf-8")
        hit = list(find(self.root, "末课.srt", "期末肯定要考"))[0]
        self.assertEqual(hit["at"], "00:00:00,000~00:00:01,000")
        path = self.root / "讲义.txt"
        path.write_text("MTTF and mttf\n", encoding="utf-8")
        matches = list(find(self.root, path.name, "Mttf"))
        self.assertEqual([m["hit"] for m in matches], [1, 2])
        run("sources", self.root, "MTTF", path.name, "--at", "L1", "--save", "A", "推断", ok=False)
        run("sources", self.root, "错写", path.name, "--also", "mttf", "--at", "L1",
            "--hit", "2", "--save", "A", "推断")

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
            z.writestr("ppt/slides/_rels/slide7.xml.rels",
                       '<rels><r Type="demo/notesSlide" Target="../notesSlides/notesSlide2.xml"/></rels>')
            z.writestr("ppt/notesSlides/notesSlide2.xml", "<n><p><t>本题易错</t></p></n>")
        self.assertEqual(list(find(self.root, "期末.pptx", "路程"))[0]["at"], "P1")
        self.assertEqual(list(find(self.root, "期末.pptx", "本题易错"))[0]["at"], "P1-备注")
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
    def test_more_math(self):
        for a, b in [("(x**2+1)**2", "x**4+2*x**2+1"), ("log(e)", "1"),
                     ("atan(tan(pi/4))", "pi/4"), ("limit(sin(x)/x,x,0)", "1"),
                     ("x**(-1)", "1/x"), ("x**(1/2)", "sqrt(x)")]:
            self.assertEqual(check(a, b)["status"], "match")
        self.assertEqual(check("sqrt(x**2)", "x")["counterexample"]["at"], "x=-1")
        self.assertFalse(check("x/x*sqrt(x)**2", "x")["counterexample"])
        with self.assertRaises(ValueError):
            check("limit(1/x,x,0)", "0")
        with self.assertRaises(ValueError):
            check("((x**20)**20)**20", "0")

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
