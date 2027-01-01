# -*- coding: utf-8 -*-
"""C-106 의 시험: 진술이 답하지 않는 걸음이 있는 예시(결정 486).

예시의 사건열에는 타입의 값이면 범위의 values 에 없는 값도 적을 수 있다. 그런 값의 걸음은 탐색이 보지 못하므로, 거기에 맞는 행이 없거나 둘 이상이거나
표가 impossible 이라고 해도 탐색은 말하지 않는다. 예전에는 기능의 check 도 그 걸음을 말없이 지나가, 상태가 우연히 맞으면 "통과 E1" 이라 하고 증거를
남겼다. 이제 까닭과 몇째 걸음인지를 적은 충돌이고, 종료 코드 1 이며, 증거를 남기지 않는다. 값이 정해지지 않는 걸음은 전처럼 주의다(C-50).

고정 자료는 fixtures/c106/dial 이다. 눈금(got)이 0~9 인 등에서 범위는 0, 3, 9 만 열고, 예시는 7 을 넣는다.

  cd goethe-lang
  python3 -m unittest tests.test_c106_example_steps
"""
import os
import unittest
from unittest import mock

from tests.test_c94_review_loop_32 import folder
from goethe_lang.errors import GoetheError, WDViolation

E1 = "trace: Go(a, got: 7)"
GAP = "표에 1번째 걸음 Go(a, got: 7) 에 맞는 행이 없습니다"
TWIN = "표에 1번째 걸음 Go(a, got: 7) 에 맞는 행이 둘 이상입니다(#1, #2)"
NEVER = "표의 #2 이(가) 1번째 걸음 Go(a, got: 7) 은(는) 일어나지 않는다고 합니다(impossible)"
OPEN = (("gap", GAP), ("twin", TWIN), ("never", NEVER))
LOG = '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Go", "args": {"lamp": "a", "got": 7}}\n'
SERVICE = """class Service:
    def __init__(self, world):
        self.s = {i: "Dim" for i in world["entities"]["Lamp"]}

    def observe(self):
        return {"Lamp.state": self.s}

    def handle(self, event, i, /, got):
        if self.s[i] == "Dim" and got <= 3:
            self.s[i] = "Lit"
        return []
"""


class StepTest(unittest.TestCase):
    def setUp(self):
        self.c = folder(self, "dial", "c106")

    def check(self, name, *more):
        """(종료 코드, 예시의 충돌들의 (번호, 꼴, 까닭), 증거를 남겼는가)."""
        ledger = self.c.path(".goethe-evidence.json")
        if os.path.exists(ledger):
            os.remove(ledger)
        res = self.c.run("check", name + ".goethe", *more)
        self.assertEqual(res["errors"], [])
        got = [(d["params"]["id"], d["params"].get("form"), d["params"].get("detail")) for d in res["diagnostics"] if d["code"] == "example-conflict"]
        self.assertEqual([x["ok"] for x in res["examples"]], [x["id"] not in [g[0] for g in got] for x in res["examples"]])
        self.assertEqual(res["evidence"] is not None, res["exit"] == 0)
        self.assertEqual(os.path.exists(ledger), res["exit"] == 0)
        return res["exit"], got

    def test_the_three_steps_without_an_answer(self):
        """맞는 행이 없음, 둘, impossible. 예전에는 셋 다 종료 코드 0 이고 증거를 남겼다."""
        for name, why in OPEN:
            with self.subTest(name):
                self.assertEqual(self.check(name), (1, [("E1", "unanswered", why)]))
        self.assertEqual(self.check("whole"), (0, []))

    def test_the_words_and_the_place(self):
        res = self.c.run("check", "gap.goethe")
        d = res["examples"][0]["diagnostic"]
        self.assertEqual(d["message"], f"E1  Go(a, got: 7)  ⇒  a.state equals Dim (이 예시를 확인하지 못합니다: {GAP})")
        self.assertEqual((d["severity"], d["location"]["section"], d["location"]["statement"]), ("error", "examples", "E1"))
        self.assertIsNotNone(d["location"]["line"])

    def test_the_answer_does_not_matter(self):
        """expect 가 거짓이어도 까닭은 걸음이다. 진술이 답하지 않았으므로 expect 를 판정하지 않는다."""
        self.c.edit("gap.goethe", "a.state equals Dim", "a.state equals Lit")
        self.assertEqual(self.check("gap"), (1, [("E1", "unanswered", GAP)]))
        self.c.edit("gap.goethe", "got: 7", "got: 9")
        self.assertEqual(self.check("gap"), (1, [("E1", None, None)]))

    def test_the_first_such_step_is_told(self):
        self.c.edit("gap.goethe", E1, "trace: Go(a, got: 9), Go(a, got: 5), Go(a, got: 7)")
        self.assertEqual(self.check("gap"), (1, [("E1", "unanswered", "표에 2번째 걸음 Go(a, got: 5) 에 맞는 행이 없습니다")]))

    def test_a_value_outside_the_scope_is_still_allowed(self):
        """범위의 values 에 없는 값을 적는 것 자체는 받는다. 그 값의 걸음에 답이 있으면 그대로 돌린다."""
        for got, state in ((4, "Dim"), (2, "Lit")):
            with self.subTest(got=got):
                c = self.c = folder(self, "dial", "c106")
                c.edit("whole.goethe", "got: 7", f"got: {got}").edit("whole.goethe", "a.state equals Dim", f"a.state equals {state}")
                self.assertEqual(self.check("whole"), (0, []))

    def test_what_the_statement_answers(self):
        """ignored, handled by, 깨진 가정이 impossible 행이나 빈 칸에 닿은 것은 진술이 정한 답이다. 깨진 가정을 표대로 처리하다 맞는 행이 없으면 답이 없다."""
        self.assertEqual(self.check("early"), (0, []))      # A1 을 깨고 impossible since A1 에 닿음: 경보를 내고 상태는 그대로다
        self.c.edit("early.goethe", "  | 1 | Dim      | Go   | impossible since A1 |\n", "")
        self.assertEqual(self.check("early")[1], [])        # 행이 하나도 없는 칸. 탐색이 닿지 않으므로 둔다
        self.c.edit("whole.goethe", E1, "trace: Go(a, got: 0), Go(a, got: 7)").edit("whole.goethe", "a.state equals Dim", "a.state equals Lit")
        self.assertEqual(self.check("whole"), (0, []))      # 둘째 걸음은 ignored 다
        self.c.edit("whole.goethe", "| Go   | ignored |", "| Go   | handled by Night |")
        self.assertEqual(self.check("whole"), (0, []))
        self.assertEqual(self.check("burst"), (1, [("E1", "unanswered", GAP)]))
        self.c.edit("burst.goethe", "emit Siren", "emit Siren, drop")
        self.assertEqual(self.check("burst"), (0, []))      # 버린 사건은 표에 닿지 않는다

    def test_a_value_that_is_not_determined_is_still_a_warning(self):
        """값이 정해지지 않는 걸음은 C-50 이 정한 대로 주의이고 판정은 그대로다(PR 의 남은 질문)."""
        res = self.c.run("check", "over.goethe", "--world", self.c.path("low.world"))
        self.assertEqual((res["exit"], [d["params"]["k"] for d in res["diagnostics"] if d["code"] == "example-step-skipped"]), (0, [1]))

    def test_an_example_that_is_not_judged_has_no_skipped_warning(self):
        """주의의 글은 'expect 를 판정했습니다' 이므로 판정하지 않은 예시에는 적지 않는다."""
        self.c.edit("over.goethe", "| any  ", "| got is not 7 ").edit("over.goethe", "trace: Go(a, got: 8)", "trace: Go(a, got: 8), Go(a, got: 7)")
        res = self.c.run("check", "over.goethe", "--world", self.c.path("low.world"))
        self.assertEqual([(d["code"], d["params"].get("detail")) for d in res["diagnostics"] if d["location"].get("section") == "examples"],
                         [("example-conflict", "표에 2번째 걸음 Go(a, got: 7) 에 맞는 행이 없습니다")])


    def test_an_expect_without_a_value_keeps_its_own_form(self):
        """걸음에는 답이 있고 expect 의 값이 정해지지 않는 것은 전부터 있던 다른 꼴이다(C-76). 까닭을 담는 목록은 하나이므로 두 꼴이 함께 돈다."""
        for error in (WDViolation("zero", a=1), GoetheError("unknown-instance", kind="lamp", name="z")):
            with self.subTest(type(error).__name__), mock.patch("goethe_lang.explore.ev", side_effect=error):
                self.assertEqual(self.check("whole"), (1, [("E1", "undefined", str(error))]))


class OtherCommandTest(unittest.TestCase):
    """예시를 다시 돌리거나, 범위의 values 밖의 값으로 행을 찾는 다른 명령."""

    def setUp(self):
        self.c = folder(self, "dial", "c106")
        self.c.write("service.py", SERVICE).write("log.jsonl", LOG)

    def test_questions_do_not_start(self):
        for name, why in OPEN:
            with self.subTest(name):
                res = self.c.run("questions", name + ".goethe")
                self.assertEqual((res["exit"], [d["params"]["detail"] for d in res["conflicts"]], res.get("open")), (1, [why], None))

    def test_a_mutant_is_not_answered_by_an_example_that_it_cannot_confirm(self):
        """원본은 7 을 켜진 등에서 받아 무시한다. 1행의 다음 상태를 Dim 으로 바꾼 변이에서는 그 걸음에 맞는 행이 없다. 예시는 그 변이를 물리친 적이 없으므로
        질문을 거두지 않는다."""
        res = self.c.run("questions", "route.goethe")
        self.assertEqual((res["exit"], res["answered"]), (0, []))
        self.assertIn(("lifecycle #1 의 다음 상태", "Lit → Dim"), [(x["target"], x["change"]) for x in res["open"]])

    def test_diff_checks_both_statements(self):
        """두 진술이 모두 답하지 않는 걸음은 새로 잃은 답이 아니라 충돌의 절에는 없고, 자체 검사가 저마다 적는다. 예전에는 '동치' 였다."""
        os.mkdir(self.c.path("new"))
        for name in ("dials.goethe", "small.world", "gap.goethe"):
            with open(self.c.path(name), encoding="utf-8") as fh:
                self.c.write("new/" + name, fh.read())
        res = self.c.run("diff", "gap.goethe", self.c.path("new/gap.goethe"))
        self.assertEqual((res["exit"], res["changed"], res["conflicts"]), (1, False, []))
        self.assertEqual([(d["code"], d["params"]["detail"]) for d in res["self_check"]], [("example-conflict", GAP)] * 2)

    def test_diff_sees_a_broken_step_that_lost_its_row(self):
        """drop 없는 가정을 깬 걸음도 표대로 처리하므로, 새 표에 맞는 행이 없어지면 잃은 답이다."""
        with open(self.c.path("burst.goethe"), encoding="utf-8") as fh:
            self.c.write("before.goethe", fh.read().replace("got equals 9   ", "got more than 3"))
        res = self.c.run("diff", "before.goethe", self.c.path("burst.goethe"))
        self.assertEqual((res["exit"], [(d["params"]["form"], d["params"]["detail"]) for d in res["conflicts"]]), (1, [("unconfirmed", GAP)]))

    def test_audit_does_not_keep_old_evidence(self):
        """예전의 check 가 남긴 증거는 감사가 check 를 다시 돌려 무효로 한다. 예전의 답은 run_example 이 참을 돌려준 것이다."""
        with mock.patch("goethe_lang.check.run_example", return_value=True):
            self.assertEqual(self.c.run("check", "gap.goethe")["exit"], 0)
        self.assertEqual([d["code"] for d in self.c.run("audit", "gap.goethe")["voids"]], ["checked-void"])

    def test_monitor_and_test_as_before(self):
        """로그의 값은 범위가 열지 않아도 된다. 맞는 행이 하나가 아니면 그 줄에서 멈추고(2), impossible 이면 주의다. test 는 범위가 연 값만 넣는다."""
        for name, code, told in (("gap", 2, "log-syntax"), ("twin", 2, "log-syntax"), ("never", 0, "log-impossible-row"), ("whole", 0, None)):
            with self.subTest(name):
                res = self.c.run("monitor", name + ".goethe", self.c.path("log.jsonl"))
                codes = [d["code"] for d in res["diagnostics"]]
                self.assertEqual(res["exit"], code)
                if told:
                    self.assertIn(told, codes)
        res = self.c.run("test", "gap.goethe", "--impl", self.c.path("service.py"), "--walks", "20", "--length", "5")
        self.assertEqual((res["exit"], res["exhaustive"]), (0, 6))      # 상태 둘에 값 0, 3, 9


if __name__ == "__main__":
    unittest.main()
