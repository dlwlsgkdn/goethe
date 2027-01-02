# -*- coding: utf-8 -*-
"""평가 반복 9바퀴의 반영(C-50). 프로젝트 세션이 main ae525e7 에서 한 평가의 오류 1~11.

  cd goethe-lang
  python3 -m unittest tests.test_c50_review_fixes

판정과 종료 코드는 그대로다. 오류 1, 2는 포화된 횟수(Model.CAP)를 읽은 판정에 알림을 붙이는 것(공허함, '조건이 정확히
하나만', 기한, test 의 불일치, monitor 의 위반, 담는 자리의 한계와 lint 의 count-over-cap), 오류 3, 4는 말없이 지나던 것의
주의(예시의 건너뛴 걸음, monitor 의 impossible 행. 앞의 것은 C-106 부터 충돌이다, 결정 486), 오류 5, 6, 8, 9, 10은 글, 오류 7은 예시 폴더의 시험, 오류 11은 Python
클래스의 길의 두 결함(시간 제한 뒤에 남는 자식 프로세스, 대조 사이에 남는 상태로 난 죽음)이다. 발견의 목록과 처리는
docs/reviews/2026-12-16-review-loop-9.md 에 있다. 출력째로 지키는 것은 적합성 사례 c50-* 이다. C-50의 독립 검토가 찾은
것(포화의 알림이 빠진 자리, 빈 항목의 글, Python 클래스의 길의 시간 제한과 자식 프로세스)의 시험도 여기 있다.

C-51(평가 반복 9바퀴의 설계 변경 9-1의 답 (가), 결정 250)부터 test 의 무작위 실행과 monitor 는 횟수를 상한 없이 센다.
그래서 위의 '판정과 종료 코드는 그대로다' 는 test 의 무작위 실행과 monitor 에는 맞지 않는다. 포화된 횟수 탓에 test 의
불일치와 monitor 의 위반으로 나던 다섯(SaturatedCellTest 의 test_the_test_mismatch, test_monitor_on_a_right_log,
ReviewSaturatedTest 의 test_monitor_after_a_saturated_value, test_monitor_deadline, test_monitor_stops_on_a_saturated_guard)은
이제 통과(종료 코드 0)를 지킨다. 포화의 알림이 남는 자리(check 와 test 의 전수 대조)는 tests.test_c51_review_answers 가 본다.
"""
import os
import shutil
import sys
import tempfile
import time
import unittest
import uuid
from unittest import mock

from tests import conformance
from tests import test_c48_review_fixes, test_c49_review_fixes
from tests.test_c42_review_fixes import Copy, cli, codes, read
from tests.test_c48_review_fixes import plain

from goethe_lang import adapter, impl  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
C50 = os.path.join(conformance.HERE, os.pardir, "fixtures", "c50")
ADAPTER = os.path.join(conformance.HERE, os.pardir, "fixtures", "c18", "cart_adapter")

SAT = "포화된 횟수 {} 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"


def folder(test, example=None, names=(), fixture=None, more=()):
    """예시 폴더(example)의 파일 names 와 tests/fixtures/c50/<fixture> 의 파일 more 를 한 사본에 둔다."""
    c = Copy(test, names, os.path.join(EXAMPLES, example) if example else conformance.PROTOTYPE)
    for name in more:
        shutil.copy(os.path.join(C50, fixture, name), c.path(name))
    return c


def counter(test, fixture="counter-fit", more=("count_up_down.goethe",)):
    """포화한 횟수로 값을 정하는 카운터. 예시 E2(아홉째 걸음이 한계를 넘음)까지 둔 것은 fixture="counter" 다(ExampleStepTest)."""
    return folder(test, "counter", ("counter.goethe", "counter.world"), fixture, more)


def desk(test):
    return folder(test, fixture="desk", more=("desk.goethe", "issue.goethe", "desk.world", "good.jsonl"))


def basket(test, *more):
    """장바구니 수량의 사본에 tests/fixtures/c50/impl 의 구현 more 를 둔다."""
    return folder(test, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"), "impl", more)


def check(c, feature, world):
    return cli.run(["check", c.path(feature), "--world", c.path(world)])


def found(res, code, severity=None):
    return [d for d in res["diagnostics"] if d["code"] == code and (severity is None or d["severity"] == severity)]


def run_test(c, py, *more):
    return cli.run(["test", c.path("cart_quantity.goethe"), "--world", c.path("basket.world"), "--impl", c.path(py)]
                   + list(more))


class SaturatedCellTest(unittest.TestCase):
    """오류 1: 표의 when, does, emits 칸이 읽는 count of 는 3에서 멈춘 수다(model.py 의 CAP). 그 수로 정한 필드 값, 내보낸 값,
    행의 선택이 실제와 달라질 수 있는데, 고치기 전에는 그 판정에 포화의 알림이 없었다. 판정과 종료 코드는 그대로다."""

    def test_lint_reads_the_does_and_emits_cells(self):
        res = check(counter(self), "count_up_down.goethe", "counter.world")
        self.assertEqual([d["message"] for d in found(res, "count-over-cap")],
                         ["lifecycle #1: 사건 횟수는 3 에서 멈추므로(포화) does 칸이 횟수 Incremented 을(를) 읽어 정한 "
                          "값과 그 값의 한계 확인은 실제 횟수와 다를 수 있습니다"])
        res = check(desk(self), "issue.goethe", "desk.world")
        self.assertIn("reactions #1: 사건 횟수는 3 에서 멈추므로(포화) emits 칸이 횟수 Issued 을(를) 읽어 정한 값과 그 값의 "
                      "한계 확인은 실제 횟수와 다를 수 있습니다", [d["message"] for d in found(res, "count-over-cap")])

    def test_lint_reads_counts_against_fields(self):
        res = check(desk(self), "issue.goethe", "desk.world")
        field = [d for d in found(res, "count-over-cap") if d["params"].get("form") == "field"]
        self.assertEqual([d["message"] for d in field],
                         [f"reactions #{n}: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Issued 을(를) 필드와 견주는 'less than' "
                          "비교는 실제 횟수와 다를 수 있습니다" for n in (1, 2)])

    def test_counts_bound_by_an_assumption_are_left_out(self):
        """가정이 상한 아래로 묶은 받는 사건(lint.bounded_events)의 횟수는 포화하지 않으므로 칸의 주의도 내지 않는다(행의
        조건과 같은 규칙). 3행의 does 칸이 Decrement 의 횟수를 읽게 하고, 가정이 있을 때와 없을 때를 견준다."""
        def run(assumption):
            c = counter(self)
            c.edit("count_up_down.goethe", "counter.value decreases by 1 since guard",
                   "counter.value becomes ((count of Decrement(counter)) + 1) since guard")
            if assumption:
                c.edit("count_up_down.goethe", "assumes\n  none",
                       "assumes\n  A1  Decrement: only after Incremented, at most 2 in total\n      if broken: drop")
            res = check(c, "count_up_down.goethe", "counter.world")
            self.assertNotEqual(res["exit"], 2, res["diagnostics"])  # 읽기에서 멈추지 않고 lint 와 탐색까지 갔다
            self.assertTrue(res["examples"])
            return [d["location"]["row"] for d in found(res, "count-over-cap")]
        self.assertEqual(run(False), ["1", "3"])
        self.assertEqual(run(True), ["1"])

    def test_the_false_pass_gets_a_limit_note(self):
        """다시 내는 법 a: 실제 횟수로는 아홉 걸음에 값이 한계 5를 넘어 6이 되는데 탐색은 통과한다. 판정은 그대로 통과다."""
        res = check(counter(self), "count_up_down.goethe", "counter.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        notes = [d for d in found(res, "saturated") if d["params"].get("form") == "limit"]
        self.assertEqual(len(notes), 1, res["diagnostics"])
        self.assertEqual(notes[0]["message"], "lifecycle #1: 담는 자리의 한계 확인이 포화된 횟수 Incremented(c1) 을(를) "
                                              "읽었습니다. 실제 횟수로는 다음 시나리오에서 Counter(c1).value 의 값 6 이(가) "
                                              "Number 의 한계 0~5 밖입니다")
        self.assertEqual(notes[0]["trace"], [["Increment", "c1"]] * 4 + [["Decrement", "c1"], ["Increment", "c1"]]
                         + [["Decrement", "c1"]] * 2 + [["Increment", "c1"]])

    def test_the_vacuous_row(self):
        """다시 내는 법 b: 실제 횟수로는 Register 여섯 번째에 2행이 쓰이는데 공허함이 포화의 알림 없이 났다."""
        res = check(desk(self), "issue.goethe", "desk.world")
        self.assertEqual(res["exit"], 1)
        (d,) = found(res, "vacuous")
        self.assertEqual((d["who"], d["params"]["form"]), ("reactions #2", "saturated"))
        self.assertEqual(d["message"], "공허함: 이 행에 도달하는 시나리오가 없습니다. " + SAT.format("Issued(d1)"))

    def test_a_vacuous_row_the_real_counts_cannot_reach_keeps_its_text(self):
        res = check(folder(self, fixture="box", more=("box.goethe", "push.goethe", "box.world")), "push.goethe",
                    "box.world")
        (d,) = found(res, "vacuous")
        self.assertEqual(d["message"], "공허함: 이 행에 도달하는 시나리오가 없습니다")

    def test_exactly_one_guard(self):
        """Push 마다 Pushed 를 둘 내보내는 반응 표. 세 번째 Push 에서 포화된 횟수로는 조건이 0개, 실제로는 1개 성립한다."""
        res = check(folder(self, fixture="box", more=("box.goethe", "push.goethe", "box.world")), "push.goethe",
                    "box.world")
        self.assertEqual(res["exit"], 1)
        (d,) = found(res, "guard")
        # C-59(평가 반복 15바퀴의 오류 2): 글의 머리에 칸(reactions 표는 표의 이름 × 사건)을 적는다
        self.assertEqual(d["message"], "reactions × Push: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다. "
                         + SAT.format("Pushed(b1)"))
        self.assertEqual(d["trace"], [["Push", "b1"]] * 3)

    def test_the_test_mismatch(self):
        """다시 내는 법 c: 표를 그대로 옮긴 구현이 C-50 에서는 불일치(사건 11개의 반례, 포화의 알림)로 나왔다. C-51(9-1의 답
        (가), 결정 250)부터 무작위 실행이 횟수를 상한 없이 세어 걸어 통과한다(종료 코드 1에서 0)."""
        c = counter(self, "counter-impl", ("count_up_down.goethe", "counter_impl.py"))
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertIsNone(res.get("mismatch"))

    def test_a_real_mismatch_keeps_its_text(self):
        c = counter(self, "counter-impl", ("count_up_down.goethe", "counter_impl.py"))
        c.edit("counter_impl.py", "self.value[c] -= 1", "self.value[c] -= 2")
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 1)
        self.assertNotIn("포화", res["mismatch"]["message"])

    def test_monitor_on_a_right_log(self):
        """바른 로그가 C-50 에서는 포화된 횟수 탓에 위반(알림이 붙음)으로 나왔다. C-51(결정 250)부터 monitor 가 횟수를 상한
        없이 세어 위반이 없다(종료 코드 1에서 0)."""
        c = desk(self)
        res = cli.run(["monitor", c.path("issue.goethe"), c.path("good.jsonl"), "--world", c.path("desk.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual([d for d in res["diagnostics"] if d["severity"] == "error"], [])

    def test_monitor_on_a_wrong_log_keeps_its_text(self):
        c = desk(self)
        c.edit("good.jsonl", '"number": 1}', '"number": 2}')
        res = cli.run(["monitor", c.path("issue.goethe"), c.path("good.jsonl"), "--world", c.path("desk.world")])
        self.assertEqual(res["exit"], 1)
        first = [d for d in res["diagnostics"] if d["severity"] == "error"][0]
        self.assertTrue(first["message"].startswith("t=1s: 진술에 없는 출력 Issued(d1, number: 2)"), first["message"])
        self.assertNotIn("포화", first["message"])


class WithinTest(unittest.TestCase):
    """오류 2: within 의 조건이 포화된 횟수를 읽어 난 거짓 위반에 알림이 없고 글이 타이머를 짚었다. 같은 식을 always 에
    두면 붙는 알림을 기한의 줄에도 붙인다. 판정(종료 코드 1)은 그대로다."""

    TAIL = "포화된 횟수 Login(s1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다"

    def login(self):
        return folder(self, fixture="login", more=("session.goethe", "login.goethe", "session.world"))

    def test_the_deadline_line(self):
        res = check(self.login(), "login.goethe", "session.world")
        self.assertEqual(res["exit"], 1)
        (d,) = found(res, "within")
        self.assertEqual(d["message"], "LoggedIn(s1) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 "
                                       "않습니다 (s1 의 상태 In). " + self.TAIL)
        self.assertEqual(d["trace"], [["Login", "s1"]] * 4)

    def test_the_same_expression_in_always(self):
        c = self.login()
        text = read(c.path("login.goethe"))
        start = text.index("  L1  within 30 minutes of LoggedIn(session): ")
        end = text.index("delegated")
        body = text[start:end].replace("within 30 minutes of LoggedIn(session): ", "for every session in sessions: ")
        text = text[:start] + "  none\n\n" + text[end:]
        c.write("login.goethe", text.replace("always\n  none\n", "always\n" + body.rstrip("\n") + "\n", 1))
        res = check(c, "login.goethe", "session.world")
        bad = [d for d in res["diagnostics"] if d["severity"] == "error"]
        self.assertEqual(len(bad), 1, res["diagnostics"])
        self.assertTrue(bad[0]["message"].endswith(self.TAIL), bad[0]["message"])

    def test_a_real_miss_keeps_its_text(self):
        c = self.login()
        c.edit("login.goethe", "equals (count of Login(session))", "equals ((count of Login(session)) + 1)")
        (d,) = found(check(c, "login.goethe", "session.world"), "within")
        self.assertNotIn("포화", d["message"])
        self.assertEqual(d["trace"], [["Login", "s1"]])



class ReviewSaturatedTest(unittest.TestCase):
    """C-50의 독립 검토가 찾은 포화의 알림의 빈 곳(S-1, S-2, S-3, S-5, S-6). 판정과 종료 코드는 그대로다."""

    def test_rows_behind_a_saturated_row(self):
        """S-1: 2행의 조건만 포화된 횟수를 읽고, 3, 4행은 2행을 지나야 닿는다. 그 행들의 공허함에도 알림을 붙인다. 고치기
        전에는 2행에만 붙었다."""
        c = folder(self, fixture="light", more=("light.goethe", "down.goethe", "light.world"))
        res = check(c, "down.goethe", "light.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([(d["who"], d["message"]) for d in found(res, "vacuous")],
                         [(f"lifecycle #{n}", "공허함: 이 행에 도달하는 시나리오가 없습니다. " + SAT.format("Tick(l1)"))
                          for n in (2, 3, 4)])

    def test_monitor_after_a_saturated_value(self):
        """S-1(monitor): 필드의 값이 포화된 횟수로 정해진 뒤의 걸음은 그 걸음이 횟수를 읽지 않아도 실제와 달라졌다(C-50 은
        위반에 알림을 붙였다). C-51(결정 250)부터 실제 횟수로 걸어 위반이 없다(종료 코드 1에서 0)."""
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "count-five", ("count_five.goethe", "log.jsonl"))
        res = cli.run(["monitor", c.path("count_five.goethe"), c.path("log.jsonl"), "--world", c.path("counter.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual([d for d in res["diagnostics"] if d["severity"] == "error"], [])

    def test_monitor_deadline(self):
        """S-3: C-50 은 monitor 의 기한 위반에 check 의 기한 줄과 같은 알림을 붙였다(form saturated). C-51(결정 250)부터
        실제 횟수로 걸어 기한의 조건이 성립한다(종료 코드 1에서 0). check 의 기한 줄의 알림(WithinTest)은 그대로다."""
        c = folder(self, fixture="login", more=("session.goethe", "login.goethe", "session.world", "log.jsonl"))
        res = cli.run(["monitor", c.path("login.goethe"), c.path("log.jsonl"), "--world", c.path("session.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(found(res, "deadline-missed"), [])

    def test_monitor_stops_on_a_saturated_guard(self):
        """S-6(monitor 의 반): C-50 은 조건이 포화된 횟수를 읽어 '정확히 하나만' 이 깨져 로그의 해석이 멈춘 줄에 알림을
        붙였다(종료 코드 2). C-51(결정 250)부터 실제 횟수로 걸어 조건이 정확히 하나만 성립한다(종료 코드 2에서 0)."""
        c = folder(self, fixture="box", more=("box.goethe", "push.goethe", "box.world", "log.jsonl"))
        res = cli.run(["monitor", c.path("push.goethe"), c.path("log.jsonl"), "--world", c.path("box.world")])
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_a_real_guard_error_is_shown(self):
        """S-2: 포화로 난 것과 실제로 나는 것이 한 열쇠(상태와 사건)로 묶이면 실제로 나는 것을 보인다. 고치기 전에는 먼저
        찾은 포화의 것(Push 세 번)만 보였다."""
        res = check(folder(self, fixture="bump", more=("box.goethe", "push.goethe", "box.world")), "push.goethe",
                    "box.world")
        self.assertEqual(res["exit"], 1)
        (d,) = found(res, "guard")
        # C-59(평가 반복 15바퀴의 오류 2): 칸과 겹친 행을 적는다
        self.assertEqual(d["message"], "reactions × Push: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)")
        self.assertEqual(d["trace"], [["Bump", "b1"]] * 4 + [["Push", "b1"]])

    def test_a_real_deadline_miss_is_shown(self):
        """S-2(기한): Glitch 세 번이면 실제 횟수로도 기한의 조건이 깨진다. 그 시나리오를 알림 없이 보인다."""
        (d,) = found(check(folder(self, fixture="glitch", more=("session.goethe", "login.goethe", "session.world")),
                           "login.goethe", "session.world"), "within")
        self.assertNotIn("포화", d["message"])
        self.assertEqual(d["trace"], [["Login", "s1"]] + [["Glitch", "s1"]] * 3)

    def test_between_and_a_field(self):
        """S-5: 'between … and <필드>' 도 'at most <필드>' 처럼 본다. 고치기 전에는 between 에 주의가 없었다."""
        c = desk(self)
        c.edit("issue.goethe", "always\n  none",
               "always\n  I1  for every desk in desks: (count of Issued(desk)) between 0 and desk.last inclusive\n"
               "      requires checked")
        res = check(c, "issue.goethe", "desk.world")
        field = [d["message"] for d in found(res, "count-over-cap") if d["params"].get("form") == "field"]
        self.assertIn("I1: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Issued 을(를) 필드와 견주는 'between … and' 비교는 실제 "
                      "횟수와 다를 수 있습니다", field)

class ExampleStepTest(unittest.TestCase):
    """오류 3: 예시의 걸음이 타입의 한계를 넘으면 그 걸음을 말없이 건너뛰고 expect 를 판정했다. C-50 은 그 예시의 줄에 걸음
    번호와 값을 적은 주의(example-step-skipped)를 내고 판정(예시의 통과)은 그대로 두었다. C-106(결정 486)부터는 그 까닭을
    적은 충돌이고 종료 코드는 1 이다."""

    def test_the_step_without_a_value(self):
        res = check(counter(self, "counter"), "count_up_down.goethe", "counter.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([(e["id"], e["ok"]) for e in res["examples"]], [("E1", True), ("E2", False)])
        (d,) = found(res, "example-conflict")
        self.assertEqual((d["params"]["form"], d["params"]["detail"]),
                         ("unanswered", "9번째 걸음 Increment(c1) 의 값이 정해지지 않습니다: Counter(c1).value 의 값 6 이(가) Number 의 "
                                        "한계 0~5 밖입니다"))
        self.assertEqual((d["severity"], d["location"]["statement"]), ("error", "E2"))

    def test_it_is_printed_under_the_example(self):
        c = counter(self, "counter")
        code, out, _ = plain(c.dir, "check", "count_up_down.goethe", "--world", "counter.world")
        self.assertEqual(code, 1, out)
        tail = out[out.index("[4/4]"):]
        self.assertIn("⇒  c1.value equals 2 (이 예시를 확인하지 못합니다: 9번째 걸음 Increment(c1) 의 값이 정해지지 않습니다: ", tail)
        self.assertEqual(tail.count("9번째 걸음"), 1)      # 같은 걸음을 두 번 말하지 않는다


class ImpossibleRowTest(unittest.TestCase):
    """오류 4: monitor 가 impossible 행에 닿은 걸음을 말없이 지났다. log-no-row 처럼 주의 log-impossible-row 로 적는다.
    판정(위반 없음, 종료 코드 0)은 그대로다."""

    def test_the_evaluation_repro(self):
        c = folder(self, "gate", ("gate.goethe", "pass_turnstile.goethe", "gate.world"), "gate", ("log.jsonl",))
        c.edit("pass_turnstile.goethe", "| 7 | Unlocked | Empty | ignored |", "| 7 | Unlocked | Empty | impossible since I2 |")
        res = cli.run(["monitor", c.path("pass_turnstile.goethe"), c.path("log.jsonl"), "--world", c.path("gate.world")])
        self.assertEqual(res["exit"], 0)
        (d,) = found(res, "log-impossible-row")
        self.assertEqual(d["severity"], "warning")
        self.assertEqual(d["message"], "로그 3번째 줄의 수신 사건 Empty(t1) 이(가) lifecycle #7 의 impossible 행에 닿아 상태와 "
                                       "횟수를 바꾸지 않았습니다. 진술은 이 걸음이 일어나지 않는다고 적었습니다. 시각은 지난 것으로 봅니다")

    def test_an_ignored_row_says_nothing(self):
        c = folder(self, "gate", ("gate.goethe", "pass_turnstile.goethe", "gate.world"), "gate", ("log.jsonl",))
        res = cli.run(["monitor", c.path("pass_turnstile.goethe"), c.path("log.jsonl"), "--world", c.path("gate.world")])
        self.assertEqual(found(res, "log-impossible-row"), [])


class EmptyItemTest(unittest.TestCase):
    """오류 5: on 칸과 in 칸의 빈 항목이 빈 이름을 찍었다. 빈 항목이라는 것을 말하는 글로 고친다. 종료 코드는 그대로다."""

    def test_a_trailing_comma_in_a_lifecycle_on_cell(self):
        c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "| 1 | Active | Increment ", "| 1 | Active | Increment, ")
        res = check(c, "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["unknown-received"]))
        self.assertEqual(found(res, "unknown-received")[0]["message"],
                         "lifecycle #1: on 칸의 쉼표 앞이나 뒤에 사건이 없습니다. on 칸에는 observes 의 수신 사건을 쓰거나, "
                         "여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")

    def test_a_trailing_comma_in_a_reactions_on_cell(self):
        c = folder(self, "bank", ("bank.goethe", "move_money.goethe", "bank.world"))
        c.edit("move_money.goethe", "| 2 | Save     |", "| 2 | Save,    |")
        res = check(c, "move_money.goethe", "bank.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-name"]))
        self.assertEqual(found(res, "row-name")[0]["message"],
                         "reactions #2: 이름 amount 을(를) 묶을 수 없습니다. on 칸의 쉼표 앞이나 뒤에 사건이 없습니다. on 칸에는 "
                         "받는 사건을 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")

    def test_a_blank_in_cell(self):
        c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "| 1 | Active | Increment", "| 1 |  | Increment")
        res = check(c, "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"]))
        self.assertEqual(found(res, "unknown-state")[0]["message"],
                         "lifecycle #1: in 칸이 비었습니다. in 칸에는 Counter.state 의 상태(Active) 가운데 하나를 씁니다")

    def test_an_unknown_name_keeps_its_text(self):
        c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "| 1 | Active | Increment ", "| 1 | Active | Increment, Bump ")
        (d,) = found(check(c, "count_up_down.goethe", "counter.world"), "unknown-received")
        self.assertIn("Bump", d["message"])
        self.assertNotIn("쉼표", d["message"])

    BANK_ROW2 = "| 2 | Save     | not (amount at most wallet.checking) |"

    def bank(self):
        return folder(self, "bank", ("bank.goethe", "move_money.goethe", "bank.world"))

    def test_a_blank_on_cell_in_a_row_with_carried_names(self):
        """T-1(독립 검토): 쉼표 없이 빈 on 칸은 쉼표의 글을 받지 않는다. 묶이지 않는 이름의 예전 글 그대로다."""
        c = folder(self, "lamp", ("lamp.goethe", "set_brightness.goethe", "lamp.world"))
        c.edit("set_brightness.goethe", "| 1 | Off, On | Brighten  |", "| 1 | Off, On |           |")
        res = check(c, "set_brightness.goethe", "lamp.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-name"]))
        message = res["errors"][0]["message"]
        self.assertTrue(message.startswith("lifecycle #1: 이름 amount 은(는) 이 행에서 묶이지 않습니다"), message)
        self.assertNotIn("쉼표", message)

    def test_a_typo_next_to_a_trailing_comma(self):
        """T-1: 쉼표 뒤가 빈 행이라도 어느 사건도 싣지 않는 이름(오타)은 예전 글로 그 이름을 짚는다."""
        c = self.bank()
        c.edit("move_money.goethe", self.BANK_ROW2, "| 2 | Save,    | not (amout at most wallet.checking)  |")
        res = check(c, "move_money.goethe", "bank.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-name"]))
        message = res["errors"][0]["message"]
        self.assertTrue(message.startswith("reactions #2: 이름 amout 은(는) 이 행에서 묶이지 않습니다"), message)
        self.assertNotIn("쉼표", message)

    def test_a_trailing_comma_in_a_reactions_row_without_names(self):
        """T-2: 이름을 쓰지 않는 반응 표의 행은 closure 가 알린다. 고치기 전에는 표의 이름을 lifecycle 로 적었다."""
        c = self.bank()
        c.edit("move_money.goethe", self.BANK_ROW2, "| 2 | Save,    | wallet.checking less than 0           |")
        (d,) = found(check(c, "move_money.goethe", "bank.world"), "unknown-received")
        self.assertEqual(d["message"], "reactions #2: on 칸의 쉼표 앞이나 뒤에 사건이 없습니다. on 칸에는 observes 의 수신 "
                                       "사건을 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")

    def test_blank_on_cells_in_a_reactions_table(self):
        c = self.bank()
        c.edit("move_money.goethe", self.BANK_ROW2, "| 2 |          | wallet.checking less than 0           |")
        c.edit("move_money.goethe", "| 4 | Withdraw | not (amount at most wallet.savings)  |",
               "| 4 |          | wallet.savings less than 0            |")
        res = check(c, "move_money.goethe", "bank.world")
        self.assertEqual([d["message"] for d in found(res, "unknown-received")],
                         [f"reactions #{n}: on 칸이 비었습니다. on 칸에는 observes 의 수신 사건을 씁니다" for n in (2, 4)])

    def test_each_empty_item_is_told_once(self):
        """T-9: 빈 항목이 여럿이거나 in 칸에 상태가 여럿인 행도 같은 줄을 한 번만 낸다. 고치기 전에는 두 번 냈다."""
        c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "| 1 | Active | Increment ", "| 1 | Active | Increment,, ")
        self.assertEqual(len(found(check(c, "count_up_down.goethe", "counter.world"), "unknown-received")), 1)
        c = folder(self, "lamp", ("lamp.goethe", "set_brightness.goethe", "lamp.world"))
        c.edit("set_brightness.goethe", "| 7 | Off     | SwitchOff | ignored |", "| 7 | Off, On | SwitchOff, | ignored |")
        self.assertEqual(len(found(check(c, "set_brightness.goethe", "lamp.world"), "unknown-received")), 1)


class TextTest(unittest.TestCase):
    """오류 6: 글 넷. 판정과 종료 코드는 그대로다."""

    def test_an_instance_without_fields_gets_no_brackets(self):
        c = folder(self, "access", ("access.goethe", "pin_lock.goethe", "access.world"))
        code, out, _ = plain(c.dir, "questions", "pin_lock.goethe", "--world", "access.world")
        self.assertEqual(code, 0, out)
        self.assertNotIn(": ]", out)
        self.assertNotIn("의 주문 내용: ]", out)

    def test_a_field_left_unwritten(self):
        c = folder(self, fixture="lamp", more=("lamp.goethe", "press.goethe", "lamp.world"))
        res = check(c, "press.goethe", "lamp.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["world-field"]), res["diagnostics"])
        self.assertIn("lamp l1: (필드 level 을(를) 적지 않아 검사기가 값 0 을 두었는데, 0 이(가) Level 의 한계 1~3 밖입니다. "
                      "이 필드의 값을 적습니다)", res["errors"][0]["message"])

    def test_a_written_field_keeps_its_text(self):
        c = folder(self, fixture="lamp", more=("lamp.goethe", "press.goethe", "lamp.world"))
        c.edit("lamp.world", "lamp l1:", "lamp l1: level 0")
        res = check(c, "press.goethe", "lamp.world")
        message = [d["message"] for d in res["diagnostics"] if d["severity"] == "error"][0]
        self.assertNotIn("적지 않아", message)
        self.assertIn("필드 level 의 값 0 이(가) Level 의 한계 1~3 밖입니다", message)

    def test_is_not_is_advised_for_numbers_too(self):
        for sym in ("!=", "≠", "<>"):
            with self.subTest(sym=sym):
                c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
                c.edit("count_up_down.goethe", "counter.value at most 5", f"counter.value {sym} 6")
                (d,) = found(check(c, "count_up_down.goethe", "counter.world"), "expr-syntax")
                self.assertIn(f"(비교를 기호 '{sym}' 로 쓰지 않음. 'A is not B' 로 씀)", d["message"])

    def test_is_not_works_on_numbers(self):
        c = folder(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "counter.value at most 5", "counter.value is not 6")
        self.assertEqual(check(c, "count_up_down.goethe", "counter.world")["exit"], 0)

    def test_observed_values_are_shown_as_json(self):
        """어댑터가 보낸 값은 JSON 의 표기로 보인다(tests/test_c18_adapter.py 의 Client.test_observed_values_keep_their_kind
        가 불일치의 줄째로 본다). Python 클래스의 값은 예전 그대로다."""
        self.assertEqual(impl.shown_value({"c1": 1.0, "ok": True, "no": None}, as_json=True),
                         '{"c1": 1.0, "ok": true, "no": null}')
        self.assertEqual(impl.shown_value({"c1": 1.0, "ok": True}), "{'c1': 1.0, 'ok': True}")


class LedgerTest(unittest.TestCase):
    """오류 7: README 의 명령대로 예시 폴더에서 check 를 돌리면 장부(.goethe-evidence.json)가 생겨 C-48, C-49 의 폴더 시험이
    실패했다. 시험이 점으로 시작하는 파일을 빼고 견준다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c50-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.examples = os.path.join(self.dir, "goethe-2-examples")
        shutil.copytree(EXAMPLES, self.examples)

    def run_case(self, module, case):
        result = unittest.TestResult()
        with mock.patch.object(module, "EXAMPLES", self.examples):
            case("test_the_folders").run(result)
        return result

    def test_the_folders_after_check(self):
        for d, f in (("watch", "run_stopwatch"), ("bell", "mute_doorbell")):   # README 의 명령(C-49, C-48 의 예제)
            here = os.path.join(self.examples, d)
            res = cli.run(["check", os.path.join(here, f + ".goethe"), "--world", os.path.join(here, d + ".world")])
            self.assertEqual(res["exit"], 0, res["diagnostics"])
            self.assertTrue(os.path.exists(os.path.join(here, ".goethe-evidence.json")))
        for name in os.listdir(self.examples):
            here = os.path.join(self.examples, name)
            if os.path.isdir(here):
                with open(os.path.join(here, ".goethe-evidence.json"), "w", encoding="utf-8") as fh:
                    fh.write("{}")
        for module, case in ((test_c48_review_fixes, test_c48_review_fixes.EightExamplesTest),
                             (test_c49_review_fixes, test_c49_review_fixes.FiveExamplesTest)):
            with self.subTest(case=case.__name__):
                result = self.run_case(module, case)
                self.assertTrue(result.wasSuccessful(), result.failures + result.errors)

    def test_another_file_still_fails(self):
        with open(os.path.join(self.examples, "watch", "notes.txt"), "w", encoding="utf-8") as fh:
            fh.write("x")
        result = self.run_case(test_c49_review_fixes, test_c49_review_fixes.FiveExamplesTest)
        self.assertFalse(result.wasSuccessful())


class DocsTest(unittest.TestCase):
    """오류 1, 2, 8, 9: 문서가 검사기와 다르게 읽히던 것."""

    def test_saturation_notes_in_the_human_guide(self):
        # 오류 2: '기한에는 붙지 않습니다'였다. 오류 1: 행의 조건과 does, emits 칸이 읽은 포화의 알림을 적는다.
        text = read(os.path.join(DOCS, "guide-human.md"))
        self.assertNotIn("기한에는 붙지 않습니다", text)
        self.assertIn("불변식이나 기한이 그렇게 깨지면(그 시나리오를 실제 횟수로 다시 세면 성립하면) 오류 줄에 \"포화된 횟수 … "
                      "을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다\"가 붙습니다.", text)
        # C-51(결정 250)부터 test 의 무작위 실행과 monitor 는 상한 없이 세어, 알림은 test 의 전수 대조의 불일치에만 남는다
        self.assertIn("행의 조건과 `does`, `emits` 칸이 포화된 횟수를 읽어 난 `공허함`, `조건이 정확히 하나만`, `test`의 전수 "
                      "대조의 불일치에는 \"… 실제 횟수로는 다를 수 있습니다\"가 붙고", text)
        self.assertIn("예시와 `test`의 무작위 실행, `monitor`는 3에서 멈추지 않고 실제 횟수로 세므로 포화가 없습니다(결정 247, 250).",
                      text)

    def test_saturation_rows_in_the_ai_guide(self):
        # 오류 1, 2: 8절의 할 일. 알림이 붙은 판정을 행이나 기한을 고쳐 없애지 않게 한다.
        rows = {}
        for line in read(os.path.join(DOCS, "guide-ai.md")).splitlines():
            cells = line.split(" | ")
            if line.startswith("| ") and len(cells) >= 4:
                rows[cells[1]] = line
        self.assertIn("기한의 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 타이머를 더하거나 참인 기한을 지우거나 약하게 "
                      "고치지 말고 9절의 보고에 적는다.", rows["`timer-exit`, `within`"])
        self.assertIn("오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 행을 지우지 말고 9절의 보고에 적는다.",
                      # C-52(결정 254), C-54 가와 나, C-85(결정 450)가 그 행에 코드를 더함
                      rows["`vacuous`, `unreached-cells`, `statement-uncompared`, `function-vacuous`, `decision-vacuous`"])
        self.assertIn("오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 조건을 고치지 말고 9절의 보고에 적는다.",
                      rows["`guard`"])      # C-54 다(결정 259)가 guard-pair 를 지움
        self.assertIn("불일치 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 구현을 진술에 맞추지 말고 사람에게 알린다.",
                      rows["`test-mismatch`"])
        self.assertIn("횟수를 필드와 견주는 문장과 횟수를 읽어 값을 정하는 `does`, `emits` 칸도 실제와 다를 수 있고, 담는 자리의 "
                      "한계 확인과 불변식이 포화된 횟수를 읽은 거짓 통과는, 실제 횟수로 한계를 넘거나 불변식이 깨지는 시나리오를 찾으면 그 "
                      "시나리오와 함께 알린다.",      # 불변식은 C-64(결정 334의 4)
                      rows["`count-over-cap`, `saturated`"])

    def test_duplicate_example_ids_stop_check_and_diff(self):
        text = read(os.path.join(DOCS, "guide-human.md"))
        self.assertNotIn("`check`는 주의만 냅니다", text)
        self.assertIn("번호가 겹친 예시는 읽을 때의 오류(종료 코드 2)라 `check`와 `diff`가 거기서 멈춥니다.", text)
        c = folder(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        shutil.copy(c.path("cart_quantity.goethe"), c.path("old.goethe"))
        c.append("cart_quantity.goethe", "\n  E1  trace: Add(c1, amount: 1)\n      expect: c1.quantity equals 1\n")
        res = check(c, "cart_quantity.goethe", "basket.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["duplicate-statement-id"]))
        res = cli.run(["diff", c.path("old.goethe"), c.path("cart_quantity.goethe"), "--world", c.path("basket.world")])
        self.assertEqual((res["exit"], codes(res)), (2, ["duplicate-statement-id"]))

    def test_decision_248_item_9(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        item = [x for x in text.splitlines() if x.startswith("9. ") and "`handle`과 `observe`" in x]
        self.assertEqual(len(item), 1, item)
        self.assertTrue(item[0].startswith("9. 한 요청에 여러 걸음을 싣지 않는다. `handle`과 `observe`의 두 줄은 함께 보낼 "
                                           "수 있다"), item[0])

    def test_the_protocol_takes_crlf_replies(self):
        self.assertIn("검사기는 `\\r\\n`으로 끝난 답도 받는다", read(os.path.join(DOCS, "adapter-protocol.md")))

    @unittest.skipUnless(adapter.GROUPS, "어댑터를 실행 파일로 띄우는 길은 POSIX 에서만 본다")
    def test_an_adapter_answering_with_crlf(self):
        c = folder(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        c.write("crlf_adapter", "#!%s\n# -*- coding: utf-8 -*-\nimport sys\nsys.stdout.reconfigure(newline='\\r\\n')\n"
                "with open(%r, encoding='utf-8') as fh:\n    exec(compile(fh.read(), %r, 'exec'))\n"
                % (sys.executable, ADAPTER, ADAPTER))
        os.chmod(c.path("crlf_adapter"), 0o755)
        res = cli.run(["test", c.path("cart_quantity.goethe"), "--world", c.path("basket.world"), "--impl",
                       c.path("crlf_adapter"), "--walks", "5"])
        self.assertEqual(res["exit"], 0, res["diagnostics"])


class LoadingTimeoutTest(unittest.TestCase):
    """오류 10: 이름이 .py 로 끝나는 어댑터 프로그램은 Python 클래스로 불러오다 시간 제한에 걸려 까닭 없는 impl-timeout 으로
    끝났다. 불러오는 동안 걸렸으면 그 까닭과 안내를 붙인다. 가르는 법과 종료 코드(2)는 그대로다."""

    def test_an_adapter_named_py(self):
        c = folder(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        shutil.copy(ADAPTER, c.path("cart_adapter.py"))
        with mock.patch.object(impl, "IMPL_TIMEOUT", 3):
            res = run_test(c, "cart_adapter.py")
        self.assertEqual((res["exit"], codes(res)), (2, ["impl-timeout"]))
        message = res["errors"][0]["message"]
        self.assertTrue(message.startswith("구현이 시간 제한 3초 안에 대조를 끝내지 못했습니다. "), message)
        self.assertIn("cart_adapter.py 을(를) Python 클래스로 불러오는 중이었습니다", message)
        self.assertIn("어댑터 프로그램이면 다른 이름(예: 확장자 없음)으로 둡니다(docs/adapter-protocol.md 1절)", message)

    def test_a_slow_handle_keeps_its_text(self):
        mark = reaped(self)
        c = basket(self, "spawn_service.py")
        with mock.patch.object(impl, "IMPL_TIMEOUT", 3), mock.patch.dict(os.environ, {"C50_MARK": mark}):
            res = run_test(c, "spawn_service.py")
        self.assertEqual((res["exit"], codes(res)), (2, ["impl-timeout"]))
        self.assertNotIn("불러오는 중", res["errors"][0]["message"])


def marked(mark):
    """명령줄에 mark 가 든 프로세스의 pid 들(/proc 을 읽는다. /proc 이 없는 곳에서는 빈 목록)."""
    out = []
    if not os.path.isdir("/proc"):
        return out
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(os.path.join("/proc", pid, "cmdline"), "rb") as fh:
                if mark.encode() in fh.read().split(b"\0"):
                    out.append(int(pid))
        except OSError:
            pass
    return out


def kill_marked(mark):
    for pid in marked(mark):
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def reaped(test):
    """시험마다 새 표시를 만들고, 시험이 끝나면 그 표시가 든 프로세스를 끝낸다. 고치기 전의 코드에서 돌려도 자식이 다음
    시험에 남지 않게 한다(C-50의 독립 검토가 찾음. 예전의 고정된 표시는 600초짜리 프로세스를 남겼다)."""
    mark = "c50-" + uuid.uuid4().hex
    test.addCleanup(kill_marked, mark)
    return mark


def left(mark):
    """표시 mark 가 든 프로세스가 2초 안에 모두 끝나지 않으면 남은 pid 들."""
    out = marked(mark)
    for _ in range(20):
        if not out:
            break
        time.sleep(0.1)
        out = marked(mark)
    return out


class PythonClassPathTest(unittest.TestCase):
    """오류 11: Python 클래스의 길의 결함 둘(PR #185 가 넘김)."""

    @unittest.skipUnless(adapter.GROUPS and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서 본다")
    def test_no_child_is_left_after_a_timeout(self):
        """handle 이 자식 프로세스를 띄우고 멈추면 impl-timeout 뒤에도 자식이 남았다. 어댑터처럼 프로세스 그룹을 끝낸다."""
        mark = reaped(self)
        c = basket(self, "spawn_service.py")
        with mock.patch.object(impl, "IMPL_TIMEOUT", 3), mock.patch.dict(os.environ, {"C50_MARK": mark}):
            res = run_test(c, "spawn_service.py")
        self.assertEqual(codes(res), ["impl-timeout"])
        self.assertEqual(left(mark), [])

    @unittest.skipUnless(adapter.GROUPS and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서 본다")
    def test_no_child_is_left_after_a_normal_end(self):
        """대조가 제대로 끝난 뒤에도 구현이 띄운 자식을 끝낸다(C-50의 독립 검토 D1-5. 고치기 전에는 남았다)."""
        mark = reaped(self)
        c = basket(self, "spawn_ok_service.py")
        with mock.patch.dict(os.environ, {"C50_MARK": mark}):
            res = run_test(c, "spawn_ok_service.py", "--walks", "5")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(left(mark), [])

    def test_a_restart_gets_no_loading_text(self):
        """끝난 뒤 다시 띄운 프로세스가 불러오는 동안 시간 제한에 걸려도 'Python 클래스로 불러오는 중' 의 글을 붙이지 않는다.
        이미 한 번 불러와 돌았다(C-50의 독립 검토 D1-2). 다시 띄운 프로세스의 첫 답이 시간 제한에 걸린 것으로 흉내 낸다.
        종료 코드(2)는 그대로다."""
        class Late(impl.ImplProcess):
            made = 0

            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                Late.made += 1
                self.late = Late.made > 1

            def receive(self):
                if self.late:
                    self.late = False
                    self.close()
                    raise GoetheError("impl-timeout", seconds=impl.IMPL_TIMEOUT)
                return super().receive()

        with mock.patch.object(impl, "ImplProcess", Late):
            res = run_test(basket(self, "limit_service.py"), "limit_service.py")
        self.assertGreater(Late.made, 1)
        self.assertEqual((res["exit"], codes(res)), (2, ["impl-timeout"]))
        self.assertNotIn("불러오는 중", res["errors"][0]["message"])

    def test_a_timeout_in_the_confirmation_keeps_the_mismatch(self):
        """반례를 새 프로세스에서 확인하는 동안 시간 제한에 걸려도 이미 찾은 불일치(종료 코드 1)와 그 글을 그대로 둔다(C-50의
        독립 검토 D1-1. 고치기 전에는 impl-timeout, 종료 코드 2가 되었다). 확인이 시간 제한에 걸린 것으로 흉내 낸다."""
        confirm = impl.Runner.confirm

        def late(runner, steps):
            def send(key, item):
                raise GoetheError("impl-timeout", seconds=impl.IMPL_TIMEOUT)
            with mock.patch.object(runner, "send", send):
                return confirm(runner, steps)

        with mock.patch.object(impl.Runner, "confirm", late):
            res = run_test(basket(self, "limit_service.py"), "limit_service.py")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual(res["mismatch"]["params"]["actual"], "구현의 프로세스가 끝났습니다 (종료 코드 9)")

    def test_a_death_that_needs_earlier_runs(self):
        """모듈의 전역 변수로 부름을 세어 37번째에 끝나는 구현. 적은 반례를 새 프로세스에서 한 번 확인하고 다시 나지 않으면
        '대조 사이에 남는 상태가 의심됩니다' 를 붙인다. 판정(종료 코드 1)은 그대로다."""
        res = run_test(basket(self, "global_service.py"), "global_service.py")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual(res["mismatch"]["params"]["actual"],
                         "구현의 프로세스가 끝났습니다 (종료 코드 9). 이 반례만 새 프로세스에 넣었을 때는 끝나지 "
                         "않았습니다. 대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다")

    def test_a_death_the_counterexample_repeats(self):
        res = run_test(basket(self, "limit_service.py"), "limit_service.py")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual(res["mismatch"]["params"]["actual"], "구현의 프로세스가 끝났습니다 (종료 코드 9)")


if __name__ == "__main__":
    unittest.main()
