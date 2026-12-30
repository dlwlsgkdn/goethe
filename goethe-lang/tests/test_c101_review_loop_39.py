# -*- coding: utf-8 -*-
"""C-101 의 시험.

26-1 의 답(결정 475): 감사는 기본 크기(--walks 2000 --length 60)로 돌린 기능의 test 만 tested 로 친다. 줄인 test 는 전처럼 받고 기록하지만, 결과 줄이
감사가 치지 않는다고 말한다. 고정 자료는 fixtures/c101/pail 이다. 불변식 I1(담근 횟수는 세 번까지)은 탐색이 횟수를 3에서 멈춰 세어 놓치고 긴 실행에서만 깨진다.
결정 476: 넘긴 칸에서 깬 가정이 요구한 경보를 견주는 출력으로 읽지 못하면, monitor 는 그 출력이 빠졌다고 하지 않고 그 줄에서 멈춘다. 고정 자료는
fixtures/c101/harbor 다. 경보 Shout 와 Horn 은 첫 엔티티 인자가 대상(배)이 아니라 부두다.
평가 반복 39바퀴의 글 셋: monitor 는 opaque 가정이 있으면 이 로그가 시험한 것만 지켜졌다고 하고(39-1), check 는 타이머와 within 문장 가운데 없는 것만
없다고 하고(39-2), 결정 기록의 대체 관계는 두 쪽에서 서로 가리킨다(39-3). 앞의 둘의 고정 자료는 fixtures/c101/kettle 이다.

  cd goethe-lang
  python3 -m unittest tests.test_c101_review_loop_39
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder
from tests.test_c97_review_loop_35 import BROKEN, MISSING, STOP, STOPPED, TOLD, UNEXPECTED, VIOLATED, log
from goethe_lang import cli
from goethe_lang.ledger import RUN_MAX

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FULL = (RUN_MAX["walks"], RUN_MAX["length"])
NOT_COUNTED, OVERWRITES = "감사는 이 증거를 tested 로 치지 않습니다", "장부에는 마지막 test 의 기록만 남습니다."


class DefaultSizeTest(unittest.TestCase):
    """결정 475. LOOSE 의 I1(예순 번까지)은 기본 크기의 실행이 깨지 못한다."""
    LOOSE = ("at most 3\n", "at most 60\n")

    def start(self, loose):
        self.c = folder(self, "pail", "c101")
        if loose:
            self.c.edit("dip_bucket.goethe", *self.LOOSE)
        self.assertEqual(self.on("check")["exit"], 0)

    def on(self, command, *more):
        return self.c.run(command, "dip_bucket.goethe", "--world", "yard.world", *more)

    def sized(self, walks, length, *more):
        return self.on("test", "--impl", "dip_impl.py", "--walks", str(walks), "--length", str(length), *more)

    def judged(self):
        """감사의 (종료 코드, I1 의 판정, tested 의 무효의 까닭들)."""
        res = self.on("audit")
        return (res["exit"], *[r["status"] for r in res["rows"] if r["statement"] == "I1"],
                [d["message"] for d in res["voids"] if d["code"] == "tested-void"])

    def test_the_table(self):
        """크기마다 test 는 통과하고 기록한다. 감사는 기본 크기만 친다. 까닭은 실제로 돌린 크기와 기본 크기를 함께 적는다."""
        for walks, length, why in ((0, 60, "하지 않았습니다"), (2000, 0, "하지 않았습니다"), (1, 2, "줄였습니다"), (1999, 60, "줄였습니다"), (2000, 59, "줄였습니다"), (*FULL, None)):
            with self.subTest(walks=walks, length=length):
                self.start(loose=True)
                res = self.sized(walks, length)
                self.assertEqual((res["exit"], "I1" in res["evidence"]["statements"]), (0, True))
                line = cli.render(res).strip().split("\n")[-1]
                exit, status, voids = self.judged()
                if why is None:
                    self.assertEqual((exit, status, voids), (0, "met", []))
                    self.assertTrue(line.endswith("에 묶어 기록했습니다."), line)
                    continue
                self.assertEqual((exit, status, len(voids)), (1, "unmet", 1))
                for text in (f"--walks {walks} --length {length}", "--walks 2000 --length 60"):
                    self.assertIn(text, voids[0])
                    self.assertIn(text, line)
                self.assertIn(why, voids[0])
                self.assertIn("기본 크기(--walks 2000 --length 60)로 다시 돌려야", voids[0])
                self.assertIn(NOT_COUNTED, line)
                self.assertTrue(line.endswith(OVERWRITES), line)

    def test_the_finding(self):
        """26-1: 기본 크기로는 깨지는 불변식을 한 걸음짜리 실행으로 돌려 충족으로 만들던 것."""
        self.start(loose=False)
        self.assertNotIn("I1", self.sized(*FULL)["evidence"]["statements"])
        self.assertEqual(self.judged(), (1, "unmet", []))
        self.assertIn("I1", self.sized(1, 2)["evidence"]["statements"])
        self.assertEqual(self.judged()[:2], (1, "unmet"))

    def test_the_last_run_is_the_one_kept(self):
        """기본 크기로 돌린 뒤 줄여 돌리면 줄인 기록만 남아 미달이 되고, 다시 기본 크기로 돌리면 충족이다."""
        self.start(loose=True)
        for size, want in ((FULL, (0, "met")), ((1, 2), (1, "unmet")), (FULL, (0, "met"))):
            self.assertEqual(self.sized(*size)["exit"], 0)
            self.assertEqual(self.judged()[:2], want)

    def test_the_seed_does_not_matter(self):
        self.start(loose=True)
        self.assertEqual(self.sized(*FULL, "--seed", "7")["exit"], 0)
        self.assertEqual(self.judged(), (0, "met", []))

    def test_a_function_has_no_size(self):
        """함수와 결정표의 test 는 열거한 입력을 모두 부르고 무작위 실행이 없어, 크기를 적어도 결과 줄과 감사가 전과 같다."""
        c = folder(self, "tub", "c99")
        base = ("half.goethe", "--world", "small.world")
        self.assertEqual(c.run("check", *base)["exit"], 0)
        res = c.run("test", *base, "--impl", "half_impl.py", "--walks", "1", "--length", "2")
        self.assertEqual(res["exit"], 0)
        self.assertNotIn(NOT_COUNTED, cli.render(res))
        res = c.run("audit", *base)
        self.assertEqual((res["voids"], [e.split(",")[0] for e in res["rows"][0]["evidence"]]), ([], ["checked up to tub", "tested 5 cases"]))

    def test_the_documents_say_the_size(self):
        for name in ("guide-ai.md", "guide-human.md", "cheatsheet.md", os.path.join("language", "12-evidence.md"), os.path.join("language", "appendix-c-commands.md")):
            with self.subTest(name):
                self.assertTrue("기본 크기" in read(os.path.join(DOCS, name)))


CAST, MOOR, SHOUT, HORN = "in Cast boat=a", ["in Dock boat=a", "out Moored boat=a"], "out Shout quay=q boat=a", "out Horn quay=q boat=a"
WAVE = "in Wave boat=a"
# (경우, 로그, 고치기 전의 종료 코드와 발견, 종료 코드와 발견, 멈춘 줄, 견주지 않은 출력). 고치기 전의 것은 0034415f 의 검사기로 본 것이고, 시험은 뒤의 것을 본다.
# 넘긴 칸의 CAST 는 A1 을 깨어 Shout 하나를 요구한다
ONE = (("handled", 1, 0),)
ROWS = (
    ("요구한 경보가 나옴", [CAST, SHOUT], (1, [BROKEN, MISSING]), (2, [BROKEN, STOP]), 2, ()),
    ("요구한 경보가 빠짐", [CAST], (1, [BROKEN, MISSING]), (1, [BROKEN, MISSING]), None, ONE),
    ("다른 배의 경보", [CAST, "out Shout quay=q boat=b"], (1, [BROKEN, MISSING]), (2, [BROKEN, STOP]), 2, ()),
    ("요구한 것이 빠지고 다른 출력이 나옴", [CAST, "out Moored boat=a"], (1, [BROKEN, MISSING]), (1, [BROKEN, MISSING]), None, (("handled", 1, 1),)),
    ("요구하지 않은 경보가 넘긴 칸 뒤에", MOOR + [CAST, SHOUT], (0, []), (0, []), None, (("handled", 1, 1),)),
    ("요구한 경보가 늦게, 견주는 걸음 뒤에", [CAST] + MOOR + [SHOUT], (2, [BROKEN, MISSING, STOP]), (2, [BROKEN, MISSING, STOP]), 4, ()),
    ("요구한 경보가 늦게, 요구하지 않는 넘긴 칸 뒤에", [CAST, "in Dock boat=b", "out Moored boat=b", "in Cast boat=b", SHOUT], (1, [BROKEN, MISSING]), (1, [BROKEN, MISSING]), None, (("handled", 2, 1),)),
    ("opaque 가정의 경보가 넘긴 칸 뒤에", [CAST, HORN], (1, [BROKEN, MISSING]), (1, [BROKEN, MISSING]), None, ONE + (("opaque", None, 1),)),
    ("받지 않는 사건 뒤의 경보", MOOR + [WAVE, SHOUT], (0, []), (0, []), None, (("unreceived", 1, 1),)),
    ("견주는 걸음의 진술에 없는 경보", MOOR + [SHOUT], (2, [STOP]), (2, [STOP]), 3, ()),
)


class HandedAlarmTest(unittest.TestCase):
    """결정 476. 위반이 아닌 자리를 위반이라고 하지 않고(원칙 8), 읽지 못한 줄에서 멈춘다."""

    def setUp(self):
        self.c = folder(self, "harbor", "c101")

    def on(self, command, *more):
        return self.c.run(command, "moor_boat.goethe", "--world", "small.world", *more)

    def run_log(self, items):
        self.c.write("x.jsonl", log(items))
        return self.on("monitor", self.c.path("x.jsonl"))

    def test_the_table(self):
        for title, items, _, want, line, skipped in ROWS:
            with self.subTest(title):
                res = self.run_log(items)
                self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD + (STOP,)]), want, res["errors"])
                self.assertEqual(tuple((x["kind"], x.get("steps"), x["outputs"]) for x in res.get("skipped", ())), skipped)
                if line:
                    err = res["errors"][-1]
                    self.assertEqual((err["location"]["line"], err["params"]["why"]), (line, "out-params"))

    def test_an_alarm_that_can_be_read_is_compared(self):
        """첫 엔티티 인자가 대상인 경보는 전처럼 견준다(결정 461)."""
        self.c.edit("harbor.goethe", "event Shout(quay, boat)", "event Shout(boat)")
        for items, want in (([CAST, "out Shout boat=a"], [BROKEN]), ([CAST], [BROKEN, MISSING]), ([CAST, "out Shout boat=b"], [BROKEN, MISSING])):
            res = self.run_log(items)
            self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD]), (1, want))

    def test_the_same_for_a_timer_and_an_alarm_left_out_of_emitted(self):
        """if broken 에 적은 사건은 emitted 에 빠뜨렸어도 이 기능의 것이다. 타이머를 깬 넘긴 칸도 같다."""
        a1 = "  A1  Cast: only after Moored, at most 1 in total\n      if broken: emit Shout\n      requires monitored\n"
        for title, edits in (("emitted", ((" Moored, Shout, Horn", " Moored, Horn"),)),
                             ("timer", ((a1, ""), ("  state    : Boat.state\n", "  state    : Boat.state\n  timer T1 : Cast: only after Moored, at most 1 in total; if broken: emit Shout\n")))):
            with self.subTest(title):
                self.setUp()
                for old, new in edits:
                    self.c.edit("moor_boat.goethe", old, new)
                for items, exit, found in (([CAST, SHOUT], 2, [BROKEN, STOP]), ([CAST], 1, [BROKEN, MISSING]), (MOOR + [CAST, SHOUT], 0, [])):
                    res = self.run_log(items)
                    self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD + (STOP,)]), (exit, found), res["errors"])

    def test_the_words(self):
        said = cli.render(self.run_log([CAST, SHOUT]))
        self.assertIn("멈추기 전까지 본 위반 1건", said)
        self.assertNotIn("진술이 요구한 출력이 없습니다", said)

    def test_the_audit_keeps_the_violation_and_the_stop(self):
        """가정을 깬 것은 남고, 끝까지 대조하지 못한 것도 말한다. 어느 쪽이든 감사는 전처럼 실패한다(결정 466, 469)."""
        self.assertEqual(self.on("check")["exit"], 0)
        self.run_log([CAST, SHOUT])
        res = self.on("audit")
        self.assertEqual((res["exit"], sorted(x for x in codes(res) if x in (VIOLATED, STOPPED))), (1, sorted([VIOLATED, STOPPED])))


LIGHT, WHISTLE, BOILED = "in Light pot=a", "out Whistle pot=a", "+50 in Boiled pot=a"
ALL, TESTED = "가정과 기한이 지켜졌습니다.", "이 로그가 시험한 가정과 기한이 지켜졌습니다."
A1 = "  A1  opaque: the stove is level\n      if broken: emit Smoke\n      requires assumed\n"


class ClosingLineTest(unittest.TestCase):
    """39-1. 지켜졌다는 말은 그 로그가 시험한 것까지다(원칙 8)."""

    def closing(self, items, *edits):
        c = folder(self, "kettle", "c101")
        for old, new in edits:
            c.edit("boil_pot.goethe", old, new)
        res = c.write("x.jsonl", log(items)).run("monitor", "boil_pot.goethe", c.path("x.jsonl"), "--world", "small.world")
        self.assertEqual(res["exit"], 0, res["errors"])
        return cli.render(res), res

    def test_the_table(self):
        kept = [LIGHT, WHISTLE, BOILED, "+40 " + LIGHT]
        bare = (A1, "  none\n")
        for title, items, edits, all_, opaque in (
                ("opaque 가정", kept, (), False, ["A1"]), ("그 경보가 나온 로그", kept[:2] + ["out Smoke pot=a"] + kept[2:], (), False, ["A1"]),
                ("if broken 이 없는 opaque 가정", kept, (("      if broken: emit Smoke\n", ""),), False, ["A1"]), ("가정이 없음", kept, (bare,), True, None)):
            with self.subTest(title):
                said, res = self.closing(items, *edits)
                self.assertEqual((TESTED in said, ALL in said), (not all_, True))
                self.assertEqual(res.get("opaque"), opaque)

    def test_a_timer_that_the_log_did_not_test(self):
        """기한은 시험했지만 타이머의 사건이 없는 로그. 타이머도 바깥에 대한 가정이라, 시험하지 못했으면 모두 지켜졌다고 하지 않는다."""
        said, res = self.closing([LIGHT, WHISTLE, "+90 " + LIGHT], (A1, "  none\n"), ("equals Hot", "is one of Boiling, Hot"))
        self.assertEqual(res["timers"], {"exercised": [], "unexercised": ["T1"]})
        self.assertIn(TESTED, said)
        self.assertIn("타이머 T1: 이 로그에는 이 타이머를 시험하는 사건이 없습니다", said)


class ExitTest(unittest.TestCase):
    """39-2. 머물 수 없는 상태에는 타이머와 within 문장이 모두 있어야 한다. 없는 것만 없다고 한다."""

    def test_the_table(self):
        c = folder(self, "kettle", "c101")
        neither = read(c.path("heat_pot.goethe"))
        cut = re.search(r"(?m)^  L1 .*\n.*\n", neither).group(0)
        c.write("cold_pot.goethe", neither.replace("feature HeatPot ", "feature ColdPot ").replace(cut, "  none\n"))
        for name, form, said, unsaid in (("warm_pot", "no-within", "에 within 문장이 없습니다. 타이머만으로는", "타이머와"), ("heat_pot", "no-timer", "에 타이머가 없습니다. within 문장만으로는", "타이머와"),
                                         ("cold_pot", None, "에 타이머와 within 문장이 없습니다", "만으로는"), ("boil_pot", None, None, None)):
            with self.subTest(name):
                res = c.run("check", name + ".goethe", "--world", "small.world")
                found = [d for d in res["diagnostics"] if d["code"] == "no-exit"]
                self.assertEqual((res["exit"], len(found)), (1, 1) if said else (0, 0))
                for d in found:
                    self.assertEqual((d["params"].get("form"), d["params"]["state_list"]), (form, ["Boiling"]))
                    self.assertIn("머물 수 있다고 선언하지 않은 상태 Boiling " + said, d["message"])
                    self.assertNotIn(unsaid, d["message"])


class DecisionLinkTest(unittest.TestCase):
    """39-3. 앞의 결정을 바꾼 결정과 바뀐 결정이 서로 가리킨다."""

    def test_both_sides(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        part = {int(m.group(1)): m.group(2) for m in re.finditer(r'(?s)<a id="d(\d+)"></a>\n(.*?)(?=<a id="|\Z)', text)}
        for new, old in ((439, 327), (439, 256), (112, 9), (112, 76), (331, 323), (381, 78), (381, 345), (384, 229), (384, 231), (475, 245), (475, 249), (476, 461), (476, 468), (476, 474)):
            with self.subTest(new=new, old=old):
                self.assertTrue(f"(#d{old})" in part[new] and f"(#d{new})" in part[old])


if __name__ == "__main__":
    unittest.main()
