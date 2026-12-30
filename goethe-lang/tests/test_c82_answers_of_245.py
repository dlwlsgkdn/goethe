# -*- coding: utf-8 -*-
"""C-82 의 시험. PR #245 의 남은 질문 넷에 소유자가 준 답이다(결정 439~443).

  cd goethe-lang
  python3 -m unittest tests.test_c82_answers_of_245

줄째로 빈 received 와 emitted 는 읽을 때의 오류다(439). test 의 불일치는 이 걸음이 바꾸지 않는 필드의 있어야 할 값을 적는다(440). 타이머만
깨진 자리의 글은 타이머라고 적는다(441). 출력째로 지키는 것은 적합성 사례 c82-* 이다.
"""
import os
import re
import shutil
import unittest

from tests.test_c42_review_fixes import Copy, read
from tests.test_c63_review_fixes import FIX, ROOT, shell
from tests.test_c77_owner_rules import said
from tests.test_c78_review_loop_21 import Sample

from goethe_lang import registry        # noqa: E402  (tests 가 prototype 을 경로에 넣는다)

C81, C82 = os.path.join(FIX, "c81"), os.path.join(FIX, "c82")
PROTOTYPE = os.path.join(ROOT, "prototype")


class Case(Sample):
    """C-81 의 시험 자료에 C-82 의 것을 더한 사본."""

    HOME = C81
    WORLD = "small.world"

    def setUp(self):
        super().setUp()
        for n in sorted(os.listdir(os.path.join(C82, self.FOLDER))):
            shutil.copy(self.source(n), self.c.path(n))

    def source(self, fn):
        mine = os.path.join(C82, self.FOLDER, fn)
        return mine if os.path.exists(mine) else super().source(fn)


class BlankLineTest(Case):
    """남은 질문 1(결정 439): observes 의 received 와 emitted 의 콜론 뒤가 줄째로 빔."""

    FOLDER = "jars"
    RECEIVED, EMITTED = "  received : Drop\n", "  emitted  : Dropped\n"
    HAVE = "observes 의 {} 가 비었습니다. "

    def test_received(self):
        for line in ("  received :\n", "  received:\n", "  received :   \n", "  received :   -- 나중에\n"):
            with self.subTest(line=line):
                self.one(self.run_on("drop.goethe", (self.RECEIVED, line)), 2,
                         self.HAVE.format("received") + "'received : Drop' 이라고 적습니다")

    def test_emitted(self):
        for line in ("  emitted  :\n", "  emitted:\n", "  emitted  :   -- 나중에\n"):
            with self.subTest(line=line):
                self.one(self.run_on("drop.goethe", (self.EMITTED, line)), 2,
                         self.HAVE.format("emitted") + "'emitted : Dropped' 이라고 적습니다")

    def test_nothing_to_write(self):
        """적을 사건이 표에 없으면 줄을 빼라고만 하고, 그대로 하면 통과한다."""
        res = self.run_on("emitted_nothing.goethe")
        self.assertNotIn("'emitted :", self.one(res, 2, "없으면 emitted 줄을 뺍니다"))
        self.assertEqual(said(self.run_on("emitted_nothing.goethe", ("  emitted  :\n", ""))), (0, []))
        rows = [ln + "\n" for ln in read(self.source("emitted_nothing.goethe")).split("\n") if re.match(r"  \| \d", ln)]
        bare = [("  emitted  :\n", ""), ("state    : Visitor.state, Jar.coins", "state    : none")] + [(r, "") for r in rows]
        res = self.run_on("emitted_nothing.goethe", (self.RECEIVED, "  received :\n"), *bare)
        self.assertNotIn("'received :", self.one(res, 2, "없으면 received 줄을 뺍니다"))
        self.assertEqual(said(self.run_on("emitted_nothing.goethe", (self.RECEIVED, ""), *bare)), (0, []))

    def test_following_the_text(self):
        """글이 보인 줄을 그대로 적으면 그 오류가 사라지고, 줄을 적었을 때의 답과 같다."""
        whole = said(self.run_on("drop.goethe"))
        for name in ("received", "emitted"):
            with self.subTest(line=name):
                text = self.one(self.run_on(f"{name}_blank.goethe"), 2, "이라고 적습니다")
                line = re.search(r"'(\w+ : [^']+)' 이라고", text).group(1)
                blank = re.search(rf"^  {name} *:$", read(self.c.path(f"{name}_blank.goethe")), re.M).group(0)
                self.assertEqual(said(self.run_on(f"{name}_blank.goethe", (blank + "\n", f"  {line}\n"))), whole)

    def test_the_lines_left_out(self):
        """줄을 통째로 뺀 기능의 답은 전 그대로다."""
        self.assertEqual(said(self.run_on("drop.goethe", (self.EMITTED, "")))[0], 1)
        self.c.write("drop.goethe", read(os.path.join(C81, "jars", "drop.goethe")))
        code, codes = said(self.run_on("drop.goethe", (self.RECEIVED, "")))
        self.assertEqual((code, "unknown-received" in codes, "observes-empty" in codes), (1, True, False))

    def test_every_line_blank(self):
        res = self.run_on("drop.goethe", (self.RECEIVED, "  received :\n"), (self.EMITTED, "  emitted  :\n"),
                          ("state    : Visitor.state, Jar.coins", "state    :"))
        self.assertEqual(said(res), (2, ["observes-empty"] * 3))

    def test_every_command(self):
        for argv in (("questions",), ("expand",), ("audit",), ("fmt",)):
            with self.subTest(command=argv[0]):
                res = self.c.run(*argv, "received_blank.goethe", "--world", self.WORLD) if argv[0] != "fmt" else self.c.run("fmt", "received_blank.goethe")
                self.assertEqual(said(res), (2, ["observes-empty"]))


class BlankLineAloneTest(unittest.TestCase):
    """빈 줄 하나에 오류 하나다. 그 줄에 적었어야 할 사건을 쓰는 예시, 가정, 타이머, 행마다 오류를 덧붙이지 않는다."""

    NAME = "place_order.goethe"

    def tried(self, *edits):
        c = Copy(self, ("commerce.goethe", "small.world", self.NAME))
        for old, new in edits:
            c.edit(self.NAME, old, new)
        return said(c.run("check", self.NAME))

    def test_place_order(self):
        text = read(os.path.join(PROTOTYPE, self.NAME))
        lines = {n: re.search(rf"^  {n} *:.*\n", text, re.M).group(0) for n in ("received", "emitted")}
        for name, line in lines.items():
            with self.subTest(line=name):
                self.assertEqual(self.tried((line, f"  {name} :\n")), (2, ["observes-empty"]))
        self.assertEqual(self.tried(*[(ln, f"  {n} :\n") for n, ln in lines.items()]), (2, ["observes-empty"] * 2))


class StepStillTest(Case):
    """남은 질문 2(결정 440): 이 걸음에서 그대로여야 하는 필드가 틀리면, 이 기능이 다른 걸음에서 바꾸는 필드라도 있어야 할 값을 적는다."""

    FOLDER = "tills"
    STILL = "이 걸음이 바꾸지 않는 필드는 걸음 앞의 값 그대로여야 합니다: "

    def tried(self, fault):
        self.c.write("made.py", f"import service\n\n\nclass Service(service.Service):\n    FAULT = {fault!r}\n")
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "made.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 1, out + err)
        return out

    def test_a_field_another_step_changes(self):
        """signs 는 2행만 바꾼다. 1행의 걸음과 무시하는 걸음에서는 그대로여야 한다."""
        for fault in ({"Unlock": {"Shop.signs": 4}}, {"Lock": {"Shop.signs": 4}}):
            with self.subTest(fault=fault):
                self.assertIn(self.STILL + "Shop.signs {'s1': 0}\n", self.tried(fault))

    def test_the_state_field(self):
        """무시하는 걸음의 글에는 상태가 없으므로, 구현이 상태를 바꾸면 있어야 할 상태를 적는다."""
        out = self.tried({"Lock": {"Shop.state": "Open"}})
        self.assertIn("진술이 요구하는 것: 무시", out)
        self.assertIn(self.STILL + "Shop.state {'s1': 'Shut'}\n", out)

    def test_a_field_this_step_changes(self):
        """이 걸음이 바꾸는 필드의 값은 진술이 요구하는 것의 줄에 있다. 그대로여야 한다고 적으면 틀린 말이 된다."""
        self.c.write("made.py", "import service\n\n\nclass Service(service.Service):\n    def handle(self, event, shop):\n"
                                "        open_ = self.seen['Shop.state'][shop] == 'Open'\n        out = super().handle(event, shop)\n"
                                "        if event == 'Lock' and open_:\n            self.seen['Shop.signs'][shop] = 5\n        return out\n")
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "made.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 1, out + err)
        self.assertIn("signs 0 → 1", out)
        self.assertNotIn(self.STILL, out)

    def test_the_value_before_the_step(self):
        """범위의 값이 아니라 걸음 앞의 값이다. 한 번 잠근 뒤의 signs 는 1 이다."""
        self.c.write("made.py", "import service\n\n\nclass Service(service.Service):\n    def handle(self, event, shop):\n"
                                "        out = super().handle(event, shop)\n        if event == 'Unlock':\n"
                                "            self.seen['Shop.signs'][shop] = 0\n        return out\n")
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "made.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 1, out + err)
        self.assertIn(self.STILL + "Shop.signs {'s1': 1}\n", out)

    def test_right(self):
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "service.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 0, out + err)


class AlertOwnerTest(Case):
    """남은 질문 3(결정 441): monitor 가 판정한 경보가 타이머의 것이면 타이머라고 적는다."""

    FOLDER, WORLD = "lend", "lend.world"
    TIMER = "  timer T1 : Expire: only after Started, at most 2 in total; if broken: emit Alarm\n"
    NONE = "assumes\n  none\n"
    A1 = "assumes\n  A1  Expire: only after Started, at most 1 in total\n      if broken: emit Alarm\n      requires monitored\n"
    ROW = "  | 4 | Idle | Expire | impossible since {} |\n"

    def watched(self, *edits):
        """timer_alarm.goethe 를 고친 진술로 로그를 본 주의의 글."""
        self.run_on("timer_alarm.goethe", *edits)
        res = self.c.run("monitor", "timer_alarm.goethe", self.c.path("expire.jsonl"), "--world", self.WORLD)
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        return [d["message"] for d in res["warnings"] if d["code"] in ("log-no-row", "log-impossible-row")]

    def test_a_timer(self):
        for edits in ((), ((self.ROW.format("T1"), ""),)):
            with self.subTest(edits=edits):
                text, = self.watched(*edits)
                self.assertIn("상태는 그대로이고 타이머의 경보 Alarm(u1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다", text)

    def test_an_assumption(self):
        text, = self.watched((self.NONE, self.A1), (self.TIMER, ""), (self.ROW.format("T1"), self.ROW.format("A1")))
        self.assertIn("상태는 그대로이고 가정의 경보 Alarm(u1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다", text)

    def test_both(self):
        text, = self.watched((self.NONE, self.A1))
        self.assertIn("상태는 그대로이고 가정 A1, 타이머 T1 의 경보 Alarm(u1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다", text)

    def test_only_the_one_that_alarms(self):
        """경보를 내지 않는 문장도 함께 깨졌으면, 경보의 임자만 적는다."""
        quiet = self.TIMER.replace("; if broken: emit Alarm", "")
        text, = self.watched((self.NONE, self.A1), (self.TIMER, quiet))
        self.assertIn("그대로이고 가정의 경보", text)


class TimerWordTest(Case):
    """결정 443의 4: 같은 갈래로 가정이라고만 적던 글 둘. 읽지 못한 타이머의 줄과 audit 의 가정 줄."""

    FOLDER, WORLD = "lend", "lend.world"

    def test_an_unread_timer(self):
        res = self.run_on("timer_alarm.goethe", ("Expire: only after Started, at most 2 in total", "Expire: only after Started"))
        self.assertTrue([d for d in res["errors"] if d["message"].startswith("T1: 타이머의 형식을 해석하지 못했습니다")], res["errors"])

    def test_audit(self):
        code, out, err = shell(self.c, "audit", "both_alarm.goethe", "--world", self.WORLD)
        self.assertRegex(out, r"(?m)^  가정      A1, 타이머 T1$")
        trust = self.c.run("audit", "both_alarm.goethe", "--world", self.WORLD)["trust"]
        self.assertEqual((trust["assumptions"], trust["timers"]), (["A1", "T1"], ["T1"]))
        self.run_on("both_alarm.goethe", (AlertOwnerTest.TIMER, ""))
        self.assertNotIn("timers", self.c.run("audit", "both_alarm.goethe", "--world", self.WORLD)["trust"])

    def test_no_form_for_a_timer_says_assumption(self):
        """진단의 꼴 가운데 이름이 timer 인 것은 타이머라고 적는다."""
        seen = [(code, e.forms["timer"]) for code, e in registry.ENTRIES.items() if "timer" in (e.forms or {})]
        self.assertGreaterEqual(len(seen), 2)
        for code, text in seen:
            with self.subTest(code=code):
                self.assertRegex(text.replace("opaque 는 가정에만 씁니다", ""), "타이머")
                self.assertNotIn("가정의 형식", text)


if __name__ == "__main__":
    unittest.main()
