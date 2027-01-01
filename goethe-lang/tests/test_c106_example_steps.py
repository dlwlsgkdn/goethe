# -*- coding: utf-8 -*-
"""C-106 의 시험: 진술이 답하지 않는 걸음이 있는 예시(결정 486).

예시의 사건열에는 타입의 값이면 범위의 values 에 없는 값도 적을 수 있다. 그런 값의 걸음은 탐색이 보지 못하므로, 거기에 맞는 행이 없거나 둘 이상이거나
표가 impossible 이라고 해도 탐색은 말하지 않는다. 예전에는 기능의 check 도 그 걸음을 말없이 지나가, 상태가 우연히 맞으면 "통과 E1" 이라 하고 증거를
남겼다. 이제 까닭과 몇째 걸음인지를 적은 충돌이고, 종료 코드 1 이며, 증거를 남기지 않는다. 값이 정해지지 않는 걸음도 같다(C-50 은 주의만 냈다).

RefusedTest 는 그렇게 어긋난 예시가 있는 진술로는 test 가 구현을 돌리지 않는 것(결정 487)을 본다. 자료는 fixtures/c106/refuse 다.

MutantTest 와 UnitMutantTest 는 questions 가 변이만 답하지 못하는 예시로 질문을 거두지 않는 것(결정 486의 4, 평가 반복 50바퀴의 50-1)을, MemoTest 는
변이들이 나눠 쓰는 사전을 비워도 출력이 같은 것을 본다. 자료는 fixtures/c106/pour 와 fixtures/c106/refill 이다. UnkeptTest 는 지금 진술이 답하지 않는 걸음을
묻는 질문에 그 사정을 적는 것(결정 486의 5)을 본다. 자료는 fixtures/c106/early 다.

고정 자료는 fixtures/c106/dial 이다. 눈금(got)이 0~9 인 등에서 범위는 0, 3, 9 만 열고, 예시는 7 을 넣는다.

  cd goethe-lang
  python3 -m unittest tests.test_c106_example_steps
"""
import os
import shutil
import unittest
from unittest import mock

from tests.test_c42_review_fixes import Copy
from tests.test_c48_review_fixes import plain
from tests.test_c94_review_loop_32 import FIXTURES, folder
from goethe_lang import questions
from goethe_lang.errors import GoetheError, WDViolation

E1 = "trace: Go(a, got: 7)"
GAP = "표에 1번째 걸음 Go(a, got: 7) 에 맞는 행이 없습니다"
TWIN = "표에 1번째 걸음 Go(a, got: 7) 에 맞는 행이 둘 이상입니다(#1, #2)"
NEVER = "표의 #2 이(가) 1번째 걸음 Go(a, got: 7) 은(는) 일어나지 않는다고 합니다(impossible)"
OVER = "1번째 걸음 Go(a, got: 8) 의 값이 정해지지 않습니다: Ring 의 sum 의 값 10 이(가) Lev 의 한계 0~9 밖입니다"
OPEN = (("gap", GAP), ("twin", TWIN), ("never", NEVER))
LOG = '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Go", "args": {"lamp": "a", "got": 7}}\n'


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

    def test_a_value_that_is_not_determined(self):
        """담는 자리의 한계를 넘는 걸음. 어느 식이 왜 정해지지 않는지와 몇째 걸음인지를 남긴다. 예전에는 주의(example-step-skipped, C-50)와 함께 통과했다."""
        self.assertEqual(self.check("over", "--world", self.c.path("low.world")), (1, [("E1", "unanswered", OVER)]))
        res = self.c.run("questions", "over.goethe", "--world", self.c.path("low.world"))
        self.assertEqual((res["exit"], [d["params"]["detail"] for d in res["conflicts"]]), (1, [OVER]))
        self.c.edit("over.goethe", "assumes\n  none", "assumes\n  A1  Go: only after Open, at most 9 in total\n      if broken: emit Siren\n      requires monitored")
        self.c.edit("over.goethe", "received : Go", "received : Open, Go").edit("over.goethe", "emitted  : Ring", "emitted  : Siren, Ring")
        self.c.edit("over.goethe", "  | 3 | Lit      | Go   | ignored |", "  | 3 | Lit      | Go   | ignored |\n  | 4 | Dim, Lit | Open | ignored |")
        self.assertEqual(self.check("over", "--world", self.c.path("low.world")), (1, [("E1", "unanswered", OVER)]))      # 깨진 가정을 표대로 처리하는 걸음

    def test_the_same_step_is_told_once(self):
        """탐색도 같은 행에서 한계를 넘으면 그 행의 오류와 그 예시의 충돌이 한 번씩이다. 예시 쪽의 글은 충돌 하나뿐이다."""
        res = self.c.run("check", "over.goethe")
        told = [(d["code"], d["severity"]) for d in res["diagnostics"] if d["severity"] != "note" and "한계 0~9 밖" in d["message"]]
        self.assertEqual(told, [("negative-reached", "error"), ("example-conflict", "error")])

    def test_the_first_of_mixed_steps_is_told(self):
        """값이 정해지지 않는 걸음과 맞는 행이 없는 걸음이 함께 있으면 앞의 것을 말한다."""
        self.c.edit("over.goethe", "| any  ", "| got is not 7 ")
        for trace, detail in (("Go(a, got: 8), Go(a, got: 7)", OVER), ("Go(a, got: 7), Go(a, got: 8)", GAP)):
            with self.subTest(trace):
                c = self.c
                c.edit("over.goethe", "trace: Go(a, got: 8)", "trace: " + trace)
                self.assertEqual(self.check("over", "--world", c.path("low.world")), (1, [("E1", "unanswered", detail)]))
                c.edit("over.goethe", "trace: " + trace, "trace: Go(a, got: 8)")

    def test_an_expect_without_a_value_keeps_its_own_form(self):
        """걸음에는 답이 있고 expect 의 값이 정해지지 않는 것은 전부터 있던 다른 꼴이다(C-76). 까닭을 담는 목록은 하나이므로 두 꼴이 함께 돈다."""
        for error in (WDViolation("zero", a=1), GoetheError("unknown-instance", kind="lamp", name="z")):
            with self.subTest(type(error).__name__), mock.patch("goethe_lang.explore.ev", side_effect=error):
                self.assertEqual(self.check("whole"), (1, [("E1", "undefined", str(error))]))


class OtherCommandTest(unittest.TestCase):
    """예시를 다시 돌리거나, 범위의 values 밖의 값으로 행을 찾는 다른 명령."""

    def setUp(self):
        self.c = folder(self, "dial", "c106")
        self.c.write("log.jsonl", LOG)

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

    def test_diff_sees_a_step_that_lost_its_value(self):
        """새 표에서 값이 정해지지 않게 된 걸음도 잃은 답이다. 새 진술의 그 예시는 그 절에서 말했으므로 자체 검사에 거듭 적지 않는다."""
        self.c.edit("over.goethe", "a.state equals Dim", "a.state equals Lit")
        with open(self.c.path("over.goethe"), encoding="utf-8") as fh:
            self.c.write("before.goethe", fh.read().replace("(got + 2)", "(got + 1)"))
        res = self.c.run("diff", "before.goethe", self.c.path("over.goethe"), "--world", self.c.path("low.world"))
        self.assertEqual((res["exit"], [(d["params"]["form"], d["params"]["detail"]) for d in res["conflicts"]]), (1, [("unconfirmed", OVER)]))
        self.assertEqual(res["self_check"], [])

    def test_audit_does_not_keep_old_evidence(self):
        """예전의 check 가 남긴 증거는 감사가 check 를 다시 돌려 무효로 한다. 예전의 답은 run_example 이 참을 돌려준 것이다."""
        with mock.patch("goethe_lang.check.run_example", return_value=True):
            self.assertEqual(self.c.run("check", "gap.goethe")["exit"], 0)
        self.assertEqual([d["code"] for d in self.c.run("audit", "gap.goethe")["voids"]], ["checked-void"])

    def test_monitor_as_before(self):
        """로그의 값은 범위가 열지 않아도 된다. 맞는 행이 하나가 아니면 그 줄에서 멈추고(2), impossible 이면 주의다."""
        for name, code, told in (("gap", 2, "log-syntax"), ("twin", 2, "log-syntax"), ("never", 0, "log-impossible-row"), ("whole", 0, None)):
            with self.subTest(name):
                res = self.c.run("monitor", name + ".goethe", self.c.path("log.jsonl"))
                codes = [d["code"] for d in res["diagnostics"]]
                self.assertEqual(res["exit"], code)
                if told:
                    self.assertIn(told, codes)


class RefusedTest(unittest.TestCase):
    """예시가 어긋난 진술로는 구현을 돌리지 않는다(결정 487). 사람이 답한 것과 어긋난 진술에 맞는 구현은 증거가 아니다."""

    def setUp(self):
        self.c = folder(self, "dial", "c106")
        os.remove(self.c.path("ledger.json"))
        for name in ("lamp_service.py", "fee.goethe", "fee.py", "wrong.goethe"):
            shutil.copy(os.path.join(FIXTURES, "c106", "refuse", name), self.c.path(name))

    def run_test(self, name, *more, impl="lamp_service.py", at=()):
        return self.c.run("test", name + ".goethe", "--impl", self.c.path(impl), *(at or ("--walks", "20", "--length", "5")), *more)

    def refused(self, res, conflicts):
        self.assertEqual((res["exit"], res["spec_ok"], res["refusal"]["code"]), (1, False, "spec-not-checked"))
        self.assertEqual([(d["params"]["id"], d["params"].get("form"), d["params"].get("detail")) for d in res.get("conflicts", ())], conflicts)
        self.assertEqual([d["code"] for d in res["diagnostics"] if d["severity"] == "error"], ["spec-not-checked"] + ["example-conflict"] * len(conflicts))
        self.assertNotIn("impl_output", res)                            # 구현을 불러오지 않았다
        self.assertEqual((res["evidence"], res["mismatch"]), (None, None))
        self.assertFalse(os.path.exists(self.c.path(".goethe-evidence.json")))

    def test_a_feature(self):
        """답이 없는 걸음(맞는 행이 없음, 둘, impossible, 값이 정해지지 않음)과 거짓인 expect. 예시가 맞는 진술은 전처럼 대조한다."""
        for name, why in OPEN:
            with self.subTest(name):
                self.refused(self.run_test(name), [("E1", "unanswered", why)])
        self.refused(self.run_test("over", "--world", self.c.path("low.world")), [("E1", "unanswered", OVER)])
        self.refused(self.run_test("wrong"), [("E1", None, None)])
        res = self.run_test("whole")
        self.assertEqual((res["exit"], res["spec_ok"], res["exhaustive"]), (0, True, 6))      # 상태 둘에 값 0, 3, 9
        self.assertIsNotNone(res["evidence"])

    def test_every_such_example_in_order(self):
        self.c.edit("gap.goethe", E1 + "\n      expect: a.state equals Dim", E1 + "\n      expect: a.state equals Dim\n  E2  trace: Go(a, got: 0)\n      "
                    "expect: a.state equals Lit\n  E3  trace: Go(a, got: 0)\n      expect: a.state equals Dim")
        self.refused(self.run_test("gap"), [("E1", "unanswered", GAP), ("E3", None, None)])

    def test_the_same_words_for_the_three_units(self):
        """기능, 결정표, 함수가 같은 차례로 말한다: 거절의 글, 그 아래에 check 와 같은 충돌의 줄들."""
        pool = folder(self, "tools", "c54")
        os.remove(pool.path("room.goethe"))                           # 같은 함수 Room 의 맞는 진술
        runs = ((self.c, ("test", "gap.goethe", "--impl", "lamp_service.py"), ("check", "gap.goethe"), "E1  Go(a, got: 7)"),
                (self.c, ("test", "fee.goethe", "--world", "small.world", "--impl", "fee.py"), ("check", "fee.goethe", "--world", "small.world"), "E2  Fee("),
                (pool, ("test", "room_answer.goethe", "--world", "pool.world", "--impl", "room_ok.py"),
                 ("check", "room_answer.goethe", "--world", "pool.world"), "E1  Room("))
        for c, test, check, first in runs:
            with self.subTest(test[1]):
                code, out, err = plain(c.dir, *test)
                head, *rest = out.strip("\n").split("\n")
                self.assertEqual((code, head, err), (1, "진술 자체가 check 를 통과하지 못합니다. 먼저 check 를 실행해 고쳐야 합니다.", ""))
                self.assertTrue(rest[0].startswith("  충돌  " + first), rest)
                shown = plain(c.dir, *check)[1]
                self.assertIn("\n".join(rest), shown)
                self.assertFalse(os.path.exists(c.path(".goethe-evidence.json")))

    def test_other_failures_are_left_to_check(self):
        """닫힘 검사나 탐색부터 통과하지 못하면 예전처럼 한 줄이다. 예시의 충돌만 적으면 그것만 고치면 되는 것으로 읽힌다."""
        self.refused(self.run_test("over"), [])                       # small 은 9 를 열어 탐색이 한계를 넘는다
        self.c.edit("gap.goethe", "got at most 3", "got at most 2")
        self.refused(self.run_test("gap"), [])                        # 값 3 의 칸이 비었다

    def test_an_example_of_something_not_there(self):
        """범위에 없는 개체를 가리키는 예시는 check 처럼 그 오류로 멈춘다(2). 그 범위에서는 예시를 돌려 볼 수 없다."""
        self.c.edit("whole.goethe", E1, "trace: Go(b, got: 7)")
        told = [[(d["code"], d["message"]) for d in res["errors"]] + [res["exit"]] for res in (self.run_test("whole"), self.c.run("check", "whole.goethe"))]
        self.assertEqual(told[0], told[1])
        self.assertEqual(told[0][-1], 2)

    def test_a_cited_statement_that_is_false(self):
        """expect 가 그 값에서 거짓인 명제를 인용하면(결정 407) check 가 실패하므로 test 도 돌리지 않는다."""
        c = folder(self, "depot", "c74")
        shutil.copy(os.path.join(FIXTURES, "c106", "refuse", "cite_one.goethe"), c.path("cite_one.goethe"))
        res = c.run("test", "cite_one.goethe", "--world", c.path("depot.world"), "--impl", self.c.path("lamp_service.py"))
        want = [(d["code"], d["message"]) for d in c.run("check", "cite_one.goethe", "--world", c.path("depot.world"))["diagnostics"] if d["severity"] == "error"]
        self.assertEqual((res["exit"], [(d["code"], d["message"]) for d in res["conflicts"]]), (1, want))
        self.assertEqual([code for code, _ in want], ["cited-false"])

    def test_audit_of_old_evidence(self):
        """예전에 남긴 tested 는 무효이고, 구현이 틀렸다고 하지 않는다. 구현이 정말 어긋난 것과 글이 다르다."""
        with mock.patch("goethe_lang.impl.failing_examples", return_value=[]), mock.patch("goethe_lang.check.run_example", return_value=True):
            self.assertEqual([self.c.run("check", "gap.goethe")["exit"], self.run_test("gap", at=("--walks", "2000"))["exit"]], [0, 0])
        voids = self.c.run("audit", "gap.goethe")["voids"]
        self.assertEqual([d["code"] for d in voids], ["checked-void", "tested-void"])
        self.assertIn("진술이 check 를 통과하지 못해 구현 lamp_service.py 을(를) 다시 대조하지 않았습니다", voids[1]["message"])

    def test_audit_of_an_implementation_that_differs(self):
        """예시가 맞는 진술에서 구현이 어긋난 것은 전과 같은 글이다."""
        self.assertEqual([self.c.run("check", "whole.goethe")["exit"], self.run_test("whole", at=("--walks", "2000"))["exit"]], [0, 0])
        with mock.patch("goethe_lang.evidence._test_apart", return_value={"exit": 1, "spec_ok": True, "diagnostics": []}):
            voids = self.c.run("audit", "whole.goethe")["voids"]
        self.assertEqual([(d["code"], "다시 대조하지 않았습니다" in d["message"]) for d in voids], [("tested-void", False)])


def asked(res):
    """questions 의 결과: (종료 코드, {답한 변이: 예시들}, [묻는 변이]). 변이는 (바꾼 자리, 바꾼 것)이다."""
    def key(x):
        return x["target"], x["change"]
    return res["exit"], {key(x): x["examples"] for x in res["answered"]}, [key(x) for x in res["open"]]


DOES, NEXT = "lifecycle #1 의 does cup.n", ("lifecycle #1 의 다음 상태", "Lit → Dim")
MORE, LESS, BACK = (DOES, "양 → 양 + 1"), (DOES, "양 → 양 - 1"), (DOES, "increases by → decreases by")
LINE = ("lifecycle #1 의 조건 '(cup.n + k) at most 9', lifecycle #2 의 조건 '(cup.n + k) more than 9'", "at most → less than (이웃한 갈래도 함께 옮김)")


class MutantTest(unittest.TestCase):
    """원본은 예시의 걸음마다 답하고 변이만 답하지 못한다. 그 걸음을 지나간 뒤의 expect 가 참으로 남아도 거짓이 되어도 사람이 그 변이를 물리친 것이 아니다."""

    def pour(self, trace="Fill(c1, k: 2)", expect="c1.state equals Shut"):
        c = folder(self, "pour", "c106")
        c.edit("pour.goethe", "Fill(c1, k: 2)\n      expect: c1.state equals Shut", f"{trace}\n      expect: {expect}")
        self.assertEqual(c.run("check", "pour.goethe")["exit"], 0)
        return asked(c.run("questions", "pour.goethe"))

    def test_false_after_an_undefined_step(self):
        """평가의 재현. 양을 하나 늘린 변이는 7 + 3 이 한계를 넘어 그 걸음의 값이 없고, 지나간 뒤의 상태가 Open 이라 expect 가 거짓이다. 예전에는 그 변이를
        '이미 답한 변이' 로 세고 질문을 3개만 냈다."""
        code, answered, open_ = self.pour()
        self.assertEqual((code, answered, len(open_)), (0, {LINE: ["E1"]}, 4))
        self.assertIn(MORE, open_)

    def test_true_after_an_undefined_step(self):
        _, answered, open_ = self.pour(expect="c1.n at least 7")
        self.assertEqual((answered, MORE in open_), ({BACK: ["E1"]}, True))

    def test_an_answered_step_still_refutes(self):
        """모든 걸음에 변이의 답이 있으면 전과 같다. 상태가 정해졌는데 expect 의 값만 정해지지 않는 것(6 - 7)도 사람이 답한 것과 다르다."""
        _, answered, _ = self.pour("Fill(c1, k: 0)", "(c1.n - 7) equals 0")
        self.assertEqual((answered[MORE], answered[LESS]), (["E1"], ["E1"]))

    def test_the_other_steps_without_an_answer(self):
        """1행의 다음 상태를 Dim 으로 바꾼 변이에서만 7 의 걸음에 맞는 행이 없거나, 둘이거나, impossible 이다. 셋 다 지나간 뒤의 expect 는 거짓이다."""
        none, i1 = "always\n  none", "always\n  I1  for every lamp in lamps: lamp.state is one of Dim, Lit\n      requires checked"
        for name, edits in (("no-row", ()), ("overlap", (("got at most 3 ", "got at most 7 "), ("got equals 9 ", "got at least 7 "))),
                            ("impossible", ((none, i1), ("  | 3 | Lit      | Go   | ignored |", "  | 3 | Lit      | Go   | ignored |\n  | 6 | Dim      | Go   | impossible since I1 |")))):
            with self.subTest(name):
                c = folder(self, "dial", "c106")
                for old, new in edits + (("(count of Open(a)) equals 0", "a.state equals Lit"),):
                    c.edit("route.goethe", old, new)
                self.assertEqual(c.run("check", "route.goethe")["exit"], 0)
                _, answered, open_ = asked(c.run("questions", "route.goethe"))
                self.assertEqual((NEXT in answered, NEXT in open_), (False, True))

    def test_the_question_itself_can_be_answered(self):
        """가정을 깬 걸음은 탐색이 넣지 않으므로, 변이의 답이 없는 걸음이 그대로 질문이 된다. 그 시나리오를 예시로 답하면 그 질문은 없어진다. 없어지지 않으면 사람이
        답해도 같은 것을 되풀이해 묻는다. 그 시나리오가 아닌 예시는 그 변이를 물리친 것이 아니다."""
        c = folder(self, "refill", "c106")
        res = c.run("questions", "refill.goethe")
        self.assertEqual(asked(res)[1][MORE], ["E1"])
        example = "  E1  trace: Fill(c1, k: 3)\n      expect: c1.n equals 9"
        c.edit("refill.goethe", example, "  none")
        (q,) = [x for x in c.run("questions", "refill.goethe")["open"] if (x["target"], x["change"]) == MORE]
        self.assertEqual((q["trace"], q["mutant"]),
                         ([["Fill", "c1", {"k": 3}]], "값이 정해지지 않음: Cup(c1).n 의 값 10 이(가) Num 의 한계 0~9 밖입니다"))
        for trace, closed in (("Fill(c1, k: 3), Ready(c1), Ready(c1)", False), ("Fill(c1, k: 3), Fill(c1, k: 9)", True), ("Ready(c1), Fill(c1, k: 8)", False)):
            with self.subTest(trace):
                d = folder(self, "refill", "c106")
                d.edit("refill.goethe", example, f"  E1  trace: {trace}\n      expect: {'c1.n equals 1' if 'Ready(c1), Ready' in trace else 'c1.n equals 9'}")
                self.assertEqual(d.run("check", "refill.goethe")["exit"], 0)
                self.assertEqual(MORE in asked(d.run("questions", "refill.goethe"))[1], closed)

    def test_a_value_that_the_table_does_not_read(self):
        """질문의 시나리오는 표가 읽는 값만 적고, 예시는 어휘가 선언한 값을 모두 적는다. 읽지 않는 값이 더 있어도 같은 시나리오다."""
        c = folder(self, "refill", "c106")
        c.edit("tank.goethe", "event Fill(cup, k: Num)", "event Fill(cup, k: Num, lot: Num)")
        c.edit("refill.goethe", "Fill(c1, k: 3)", "Fill(c1, k: 3, lot: 5)")
        self.assertEqual(asked(c.run("questions", "refill.goethe"))[1][MORE], ["E1"])


class UnitMutantTest(unittest.TestCase):
    """함수와 결정표. 범위가 열지 않은 입력에 답한 예시에서만 그럴 수 있다(연 입력이면 그 변이는 기각된다)."""

    def questions(self, name, *edits):
        c = folder(self, "pour", "c106")
        for old, new in edits:
            c.edit(name, old, new)
        self.assertEqual(c.run("check", name, "--world", "wide.world")["exit"], 0)
        return asked(c.run("questions", name, "--world", "wide.world"))

    def test_a_value_beyond_the_bound(self):
        """larger of 로 바꾼 변이의 값 12 는 Num 의 한계를 넘어 정해지지 않는다. 예전에는 물리친 것으로 세어 묻지 않았다."""
        for name, n in (("top.goethe", 1), ("pick.goethe", 4)):
            with self.subTest(name):
                code, answered, open_ = self.questions(name)
                self.assertEqual((code, answered, len(open_)), (0, {}, n))
                self.assertIn("smaller of → larger of", [change for _, change in open_])

    def test_an_answer_that_differs(self):
        """변이가 다른 값을 내는 입력(범위 안이든 밖이든)의 예시는 전과 같이 물리친다."""
        for call, want in (("n: 3, k: 4", 7), ("n: 7, k: 1", 8)):
            with self.subTest(call):
                edits = (("n: 7, k: 5", call), ("result equals 9", f"result equals {want}"))
                self.assertEqual(self.questions("top.goethe", *edits), (0, {("gives 의 값", "smaller of → larger of"): ["E1"]}, []))


class UnkeptTest(unittest.TestCase):
    """지금 진술이 답하지 않는 걸음을 묻는 질문. 가정을 깬 걸음은 탐색이 넣지 않으므로 check 를 통과한 진술에도 답이 없을 수 있다. 그 걸음이 든 예시는 충돌이라
    진술을 고치기 전에는 답을 예시로 남길 수 없다. 질문이 그렇게 적고, 남길 수 있는 다른 시나리오가 있으면 그것으로 묻는다(C-66 과 같음)."""
    NOTE = "현재 진술이 이 걸음에 답하지 않아, 진술을 고친 뒤에 답을 예시로 남길 수 있습니다"
    LESS5, MORE5 = ("lifecycle #1 의 조건 'cup.n less than 5'", "less than → at most"), ("lifecycle #2 의 조건 'cup.n more than 5'", "more than → at least")
    DOWN = "lifecycle #1 의 does cup.n"

    def ask(self, name, *edits, world=None):
        """(복사한 폴더, {(대상, 괄호 앞의 변경): 질문}, 답한 변이들). 그 진술은 check 를 통과한다."""
        c = folder(self, "early", "c106")
        for old, new in edits:
            c.edit(name + ".goethe", old, new)
        world = ("--world", (world or name) + ".world")
        self.assertEqual(c.run("check", name + ".goethe", *world)["exit"], 0)
        res = c.run("questions", name + ".goethe", *world)
        self.assertEqual(res["exit"], 0)
        return c, {(q["target"], q["change"].split(" (")[0]): q for q in res["open"]}, [(x["target"], x["change"]) for x in res["answered"]]

    def test_no_row_two_rows_and_no_value(self):
        both = (("less than 5", "at most 5"), ("more than 5", "at least 5"))
        for what, name, edits, key, trace in (
                ("0개가 성립", "gap", (), self.LESS5, [["Fill", "c1"]]),
                ("2개가 성립", "gap", both, ("lifecycle #1 의 조건 'cup.n at most 5'", "at most → less than"), [["Fill", "c1"]]),
                ("값이 정해지지 않음", "swap", (), (self.DOWN, "decreases by → increases by"), [["Fill", "c1", {"k": 4}]])):
            with self.subTest(what):
                _, open_, _ = self.ask(name, *edits)
                q = open_[key]
                self.assertIn(what, q["current"])
                self.assertEqual((q["trace"], q.get("recordable"), q.get("note")), (trace, False, self.NOTE))

    def test_the_line_in_the_text(self):
        c = folder(self, "early", "c106")
        code, out, _ = plain(c.dir, "questions", "gap.goethe", "--world", "gap.world")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("[둘 다 아님]\n    " + self.NOTE + "\n"), 2, out)

    def test_another_scenario_that_can_be_kept(self):
        """양을 바꾼 두 변이는 Fill(c1, k: 4) 에서 먼저 갈리는데 거기에는 지금 진술의 값(3 - 4)이 없다. 지금 진술이 답하는 Fill(c2, k: 0) 으로 묻는다."""
        _, open_, _ = self.ask("swap")
        for change in ("양 → 양 + 1", "양 → 양 - 1"):
            q = open_[self.DOWN, change]
            self.assertEqual((q["trace"], "recordable" in q, "note" in q), ([["Fill", "c2", {"k": 0}]], False, False))

    def test_an_answer_to_the_other_scenario_closes_it(self):
        """바꿔 물은 시나리오에 변이의 답이 없을 때도(9 + 1) 그것을 적은 예시가 답이다. 먼저 갈린 시나리오로만 보면 같은 질문이 되풀이된다."""
        key = (self.DOWN, "양 → 양 - 1")
        _, open_, answered = self.ask("swap")
        self.assertIn("값이 정해지지 않음", open_[key]["mutant"])
        _, open_, answered = self.ask("swap", ("examples\n  none", "examples\n  E1  trace: Fill(c2, k: 0)\n      expect: c2.state equals Shut"))
        self.assertEqual((key in open_, key in answered), (False, True))

    def test_the_note_is_what_check_says(self):
        """질문의 시나리오를 예시로 적으면, 그 말이 있는 것만 check 의 충돌이다."""
        for name in ("gap", "swap"):
            _, open_, _ = self.ask(name)
            self.assertEqual({q.get("recordable", True) for q in open_.values()}, {True, False})
            for key, q in open_.items():
                with self.subTest(name, key=key):
                    steps = ", ".join(f"{e}({o}, k: {args[0]['k'] if args else 9})" if e == "Fill" else f"{e}({o})" for e, o, *args in q["trace"])
                    c = folder(self, "early", "c106")
                    c.edit(name + ".goethe", "examples\n  none", f"examples\n  E1  trace: {steps}\n      expect: c1.n at least 0")
                    res = c.run("check", name + ".goethe", "--world", name + ".world")
                    self.assertEqual(res["exit"] == 0, q.get("recordable", True), steps)

    def test_an_earlier_step(self):
        """답이 없는 걸음이 낸 경보를 뒤의 행이 세면, 그 걸음을 지나서야 갈린다. 그 시나리오의 예시도 충돌이므로 그 걸음 뒤로 가지 않는 시나리오로 묻는다."""
        seen, unkept = [], questions.unkept

        def spy(m1, m2, hit):
            seen.append(([x[0] for x in hit[0]], unkept(m1, m2, hit)))
            return seen[-1][1]
        with mock.patch.object(questions, "unkept", spy):
            _, open_, _ = self.ask("late", world="gap")
        self.assertIn((["Fill", "Ready"], self.NOTE.replace("이 걸음", "1번째 걸음")), seen)
        q = open_["lifecycle #4 의 does cup.n", "cup.n 을(를) 바꾸지 않음"]
        self.assertEqual(([x[0] for x in q["trace"]], "recordable" in q), (["Ready", "Fill", "Fill", "Ready"], False))


class MemoTest(unittest.TestCase):
    """변이들이 나눠 쓰는 사전(questions.MEMO_MAX)은 셈을 아끼려는 것뿐이다. 변이마다 비워도, 한 번도 비우지 않아도 출력이 같다."""

    def run_with(self, limit, c, name, *more):
        """(결과, 변이의 모형을 만들 때마다의 사전의 크기)."""
        sizes, real = [], questions.Model

        def model(*args, **kw):
            sizes.append(len(kw["memo"]))
            return real(*args, **kw)
        with mock.patch.object(questions, "MEMO_MAX", limit), mock.patch.object(questions, "Model", model):
            return c.run("questions", name, *more), sizes[1:]

    def test_the_same_output(self):
        shop = Copy(self, ("commerce.goethe", "place_order.goethe", "small.world"))
        for c, name in ((folder(self, "pour", "c106"), "pour.goethe"), (folder(self, "refill", "c106"), "refill.goethe"),
                        (folder(self, "dial", "c106"), "route.goethe"), (shop, "place_order.goethe")):
            with self.subTest(name):
                kept, grown = self.run_with(float("inf"), c, name, "--world", "small.world")
                emptied, none = self.run_with(0, c, name, "--world", "small.world")
                self.assertEqual((kept["exit"], kept), (0, emptied))
                self.assertEqual((set(none), grown == sorted(grown), grown[-1] > 0), ({0}, True, True))

    def test_emptied_only_over_the_limit(self):
        c = folder(self, "pour", "c106")
        _, grown = self.run_with(float("inf"), c, "pour.goethe")
        _, at = self.run_with(grown[3], c, "pour.goethe")
        self.assertEqual(at[:4], grown[:4])     # 한도와 같은 것은 넘은 것이 아니다
        self.assertIn(0, at[4:])
        self.assertGreaterEqual(questions.MEMO_MAX, 100000)     # 작은 진술은 거의 비우지 않는다


if __name__ == "__main__":
    unittest.main()
