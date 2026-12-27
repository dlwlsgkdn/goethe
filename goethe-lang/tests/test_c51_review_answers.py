# -*- coding: utf-8 -*-
"""평가 반복 9바퀴의 설계 변경과 예제에 소유자가 2026-12-16에 답한 것의 반영(C-51).

  cd goethe-lang
  python3 -m unittest tests.test_c51_review_answers

(가) 9-1의 답 (가), 결정 250: test 의 무작위 실행과 monitor 는 사건의 횟수를 상한 없이 센다(결정 247이 예시에 쓴
     Model.uncapped() 의 길). test 의 전수 대조(탐색한 상태마다 한 걸음)는 예전처럼 포화된 횟수로 걷고 알림도 그대로다.
     그래서 쓸모가 없어진 C-50의 알림(test 의 무작위 실행의 불일치, monitor 의 위반)은 없앴다.
(나) 9-2의 답 (가), 결정 251: lifecycle 머리줄의 resting: 의 빈 항목과 빈 목록, 콜론 없는 resting, observes 의 state 줄의
     모르는 이름, 어휘에도 observes 에도 없는 사건의 count of 는 읽을 때의 오류(종료 코드 2)다. 어휘에 있지만 observes 에
     없는 사건은 예전처럼 주의다.
(다) 186-3의 답 (가), 결정 252: 장부에 손으로 적은 음수 walks, length 는 ledger-syntax(종료 코드 2)다.
(라) 결정 253: 예제 셋(구독 요금제 43, 물탱크와 펌프 44, 별점 평균 46).

출력째로 지키는 것은 적합성 사례 c51-* 이다. 판정이 바뀐 C-50의 사례와 시험은 tests/test_c50_review_fixes.py 의 머리에
적었다.
"""
import json
import os
import shutil
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, codes, read
from tests.test_c46_review_fixes import COMMANDS, FORMS, Folder, ledger_of
from tests.test_c47_review_fixes import reason
from tests.test_c48_review_fixes import plain

from goethe_lang import ledger, registry  # noqa: E402
from goethe_lang.model import Model  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C50 = os.path.join(FIXTURES, "c50")
C51 = os.path.join(FIXTURES, "c51")


def folder(test, example=None, names=(), fixture=None, more=(), base=C51):
    """예시 폴더(example)의 파일 names 와 tests/fixtures/<base>/<fixture> 의 파일 more 를 한 사본에 둔다."""
    c = Copy(test, names, os.path.join(EXAMPLES, example) if example else conformance.PROTOTYPE)
    for name in more:
        shutil.copy(os.path.join(base, fixture, name), c.path(name))
    return c


def counter(test, fixture=None, feature=None, more=()):
    """카운터 예시의 사본. feature 를 주면 tests/fixtures/c51/<fixture>/<feature> 를 count_up_down.goethe 로 둔다."""
    c = folder(test, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
    if feature:
        shutil.copy(os.path.join(C51, fixture, feature), c.path("count_up_down.goethe"))
    for name in more:
        shutil.copy(os.path.join(C51, fixture, name), c.path(name))
    return c


def gate(test, feature=None):
    c = folder(test, "gate", ("gate.goethe", "gate.world", "pass_turnstile.goethe"))
    if feature:
        shutil.copy(os.path.join(C51, "state", feature), c.path("pass_turnstile.goethe"))
    return c


def check(c, feature, world):
    return cli.run(["check", c.path(feature), "--world", c.path(world)])


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def warnings(res, code=None):
    return [d for d in res["diagnostics"] if d["severity"] == "warning" and (code is None or d["code"] == code)]


SAT = "포화된 횟수 {} 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"
EMPTY = ("lifecycle 머리줄의 resting: 의 쉼표 앞이나 뒤에 상태가 없습니다. resting: 에는 Counter.state 의 상태(Active) "
         "가운데 머물 수 있는 것을 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")
BLANK = ("lifecycle 머리줄의 resting: 이 비었습니다. resting: 에는 Counter.state 의 상태(Active) 가운데 머물 수 있는 것을 "
         "씁니다")


# ───────────────────────────── (가) 9-1: 상한 없이 걷기 ─────────────────────────────

class UncappedTestWalkTest(unittest.TestCase):
    """(가) test 의 무작위 실행은 횟수를 상한 없이 센다. 표를 그대로 옮긴 구현(C-50 의 counter-impl)이 C-50 에서는 사건 11개의
    반례(포화된 Incremented 를 읽은 does 칸)로 불일치였다. 이제 통과한다."""

    def test_the_counter_impl_passes(self):
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "counter-impl",
                   ("count_up_down.goethe", "counter_impl.py"), base=C50)
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertIsNone(res.get("mismatch"))

    def test_a_real_mismatch_is_still_found(self):
        """상한 없이 걸어도 실제로 틀린 구현은 그대로 잡는다(포화의 알림 없이)."""
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "counter-impl",
                   ("count_up_down.goethe", "counter_impl.py"), base=C50)
        c.edit("counter_impl.py", "self.value[c] -= 1", "self.value[c] -= 2")
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 1)
        self.assertNotIn("포화", res["mismatch"]["message"])

    def test_the_exhaustive_comparison_keeps_its_note(self):
        """전수 대조(탐색한 상태마다 한 걸음)는 예전처럼 포화된 횟수로 걷는다. 표를 그대로 옮긴 구현이라도 Report 가 실제
        횟수 4를 내면 진술은 포화된 3을 요구해 불일치이고, 그 줄에 C-50 의 알림이 그대로 붙는다(c51-test-exhaustive-saturated)."""
        c = folder(self, fixture="report", more=("counter.goethe", "count_report.goethe", "counter.world",
                                                  "report_impl.py"))
        res = cli.run(["test", c.path("count_report.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("report_impl.py")])
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual(res["mismatch"]["message"], "불일치 발견  (가장 짧은 반례, 사건 5개). "
                         + SAT.format("Incremented(c1)"))
        self.assertEqual(res["mismatch"]["trace"], [["Increment", "c1"]] * 4 + [["Report", "c1"]])

    def test_the_uncapped_model_is_not_shared(self):
        """Model.uncapped() 는 상한 없는 사본을 내고 원래 모형의 기억(memo)을 나눠 쓰지 않는다(결정 247의 전제). 기억의 열쇠에
        상한이 들어가지 않으므로 test 의 무작위 실행은 이 사본에 따로 기억을 준다(impl.compare_all 의 real.memo = {}. 그 길은
        test_the_counter_impl_passes 와 c50-test-saturated 가 지킨다)."""
        from goethe_lang import syntax
        c = counter(self)
        vocab, feat, world = syntax.load(c.path("count_up_down.goethe"), c.path("counter.world"))[:3]
        m = Model(vocab, feat, world)
        m.memo = {("열쇠",): "포화된 수로 셈한 값"}
        u = m.uncapped()
        self.assertEqual(m.CAP, 3)
        self.assertEqual(u.CAP, float("inf"))
        self.assertIsNone(u.memo)
        self.assertEqual(m.memo, {("열쇠",): "포화된 수로 셈한 값"})

    def test_steps_the_statement_cannot_take_are_told(self):
        """상한 없이 걸으면 탐색이 닿지 않은 상태에서 진술이 다음 상태를 정하지 못하는 걸음에 닿는다(Report 가 일곱 번째부터
        Reported 의 n 이 한계 밖). 그 걸음은 견줄 기대가 없어 건너뛰지만, 그 수와 처음 시나리오를 saturated 의 꼴 walk 의
        주의로 알린다(C-51 의 독립 검토, c51-test-walk-undefined). 판정은 그대로 통과다. 예전에는 말없이 건너뛰었다."""
        c = folder(self, fixture="walk-undefined", more=("counter.goethe", "count_report.goethe", "counter.world",
                                                          "report_impl.py"))
        res = cli.run(["test", c.path("count_report.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("report_impl.py"), "--walks", "200", "--length", "30"])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        ws = [w for w in warnings(res, "saturated") if w["params"].get("form") == "walk"]
        self.assertEqual(len(ws), 1, res["diagnostics"])
        self.assertGreater(ws[0]["params"]["count"], 0)
        self.assertEqual([s[0] for s in ws[0]["trace"]].count("Report"), 7)
        self.assertTrue(ws[0]["message"].endswith("Reported 의 n 의 값 6 이(가) Number 의 한계 0~5 밖입니다"),
                        ws[0]["message"])

    def test_the_counter_impl_is_told_too(self):
        """C-50 의 counter-impl 도 실제 횟수로는 Counter.value 가 6이 되어 한계 밖인 걸음에 닿는다. 이제 그 주의가 붙는다
        (c50-test-saturated). 판정은 그대로 통과다."""
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "counter-impl",
                   ("count_up_down.goethe", "counter_impl.py"), base=C50)
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        ws = [w for w in warnings(res, "saturated") if w["params"].get("form") == "walk"]
        self.assertEqual(len(ws), 1)
        self.assertTrue(ws[0]["message"].endswith("Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다"))

    def test_a_crash_in_a_walk_is_told_with_real_counts(self):
        """무작위 실행에서 구현이 예외를 낸 걸음의 반례는 그 실행을 정한 상한 없는 모형으로 다시 걸어 적는다(impl.compare_all
        의 broke(…, m=real)). 다섯째 Increment 에서 예외를 내는 구현이면 '진술이 요구하는 것' 이 실제 횟수의 값(value 3 → 5)
        이다. 고치기 전에는 포화된 횟수로 셈한 값(value 3 → 4)이었다(C-51 의 독립 검토)."""
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "counter-impl",
                   ("count_up_down.goethe", "counter_impl.py"), base=C50)
        c.edit("counter_impl.py", "            if self.value[c] < 4:\n",
               "            if self.value[c] < 4:\n                if self.incremented[c] == 4:\n"
               "                    raise RuntimeError('fifth increment')\n")
        res = cli.run(["test", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--impl",
                       c.path("counter_impl.py")])
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual([s[0] for s in res["mismatch"]["trace"]].count("Increment"), 5)
        self.assertIn("value 3 → 5", res["mismatch"]["params"]["expected"])

    def test_no_notice_when_every_step_is_defined(self):
        """진술이 모든 걸음을 정하면 그 주의는 없다(문서 승인의 구현, c06-approval-test)."""
        c = folder(self, fixture="approval", more=("approval.goethe", "approve_doc.goethe", "document_service.py",
                                                    "small.world"), base=FIXTURES)
        res = cli.run(["test", c.path("approve_doc.goethe"), "--world", c.path("small.world"), "--impl",
                       c.path("document_service.py"), "--walks", "200"])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual([w for w in warnings(res, "saturated") if w["params"].get("form") == "walk"], [])


class UncappedMonitorTest(unittest.TestCase):
    """(가) monitor 는 횟수를 상한 없이 센다. C-50 에서 포화된 횟수 탓에 위반으로 나던 바른 로그 넷이 이제 위반이 없다
    (c50-monitor-saturated, c50-monitor-deadline-saturated, c50-monitor-guard-saturated 의 판정이 바뀜)."""

    def run_monitor(self, c, feature, log, world):
        return cli.run(["monitor", c.path(feature), c.path(log), "--world", c.path(world)])

    def test_right_logs_pass(self):
        cases = (
            (("counter", ("counter.goethe", "counter.world"), "count-five", ("count_five.goethe", "log.jsonl")),
             ("count_five.goethe", "log.jsonl", "counter.world")),
            ((None, (), "desk", ("desk.goethe", "issue.goethe", "desk.world", "good.jsonl")),
             ("issue.goethe", "good.jsonl", "desk.world")),
            ((None, (), "login", ("session.goethe", "login.goethe", "session.world", "log.jsonl")),
             ("login.goethe", "log.jsonl", "session.world")),
            ((None, (), "box", ("box.goethe", "push.goethe", "box.world", "log.jsonl")),
             ("push.goethe", "log.jsonl", "box.world")),
        )
        for (example, names, fixture, more), argv in cases:
            with self.subTest(fixture=fixture):
                c = folder(self, example, names, fixture, more, base=C50)
                res = self.run_monitor(c, *argv)
                self.assertEqual(res["exit"], 0, res["diagnostics"])
                self.assertEqual(errors(res), [])
                self.assertNotIn("포화", json.dumps(res, ensure_ascii=False))

    def test_a_wrong_log_is_still_a_violation(self):
        c = folder(self, None, (), "desk", ("desk.goethe", "issue.goethe", "desk.world", "good.jsonl"), base=C50)
        c.edit("good.jsonl", '"number": 1}', '"number": 2}')
        res = self.run_monitor(c, "issue.goethe", "good.jsonl", "desk.world")
        self.assertEqual(res["exit"], 1)
        first = errors(res)[0]
        self.assertTrue(first["message"].startswith("t=1s: 진술에 없는 출력 Issued(d1, number: 2)"), first["message"])
        self.assertNotIn("포화", first["message"])

    def test_an_at_most_assumption_can_break(self):
        """상한 3 에서는 '많아야 N 번(N≥4)' 의 가정이 깨지지 않았다(센 수가 3 에서 멈춤). 실제 횟수로 세면 다섯째 Decrement 에서
        깨진다. 고치기 전에는 그 걸음에서 '진술이 요구한 출력이 없습니다' 였다(종료 코드는 둘 다 1). c51-monitor-at-most."""
        c = counter(self, "at-most", "count_guarded.goethe", ("log.jsonl",))
        res = self.run_monitor(c, "count_up_down.goethe", "log.jsonl", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["assumption-broken"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["message"], "t=18s Decrement(c1): 가정 A1 이(가) 깨진 것이 관측되었습니다")

    def test_a_step_the_statement_cannot_take_stops_the_log(self):
        """상한 없이 세면 C-50 counter-impl 의 진술은 Counter.value 가 6이 되는 걸음(한계 0~5 밖)에서 다음 상태를 정하지 못한다.
        monitor 는 그 줄에서 log-syntax 의 undefined(종료 코드 2)로 멈춘다(예전부터 있던 길). 고치기 전에는 포화된 횟수로 걸어
        포화의 알림이 붙은 발견 둘(종료 코드 1)이었다(C-51 의 독립 검토, c51-monitor-undefined)."""
        c = folder(self, "counter", ("counter.goethe", "counter.world"), "counter-impl", ("count_up_down.goethe",),
                   base=C50)
        shutil.copy(os.path.join(C51, "monitor-undefined", "log.jsonl"), c.path("log.jsonl"))
        res = self.run_monitor(c, "count_up_down.goethe", "log.jsonl", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["log-syntax"]), res["diagnostics"])
        self.assertTrue(errors(res)[0]["message"].endswith("Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다"),
                        errors(res)[0]["message"])

    def test_no_count_over_cap_on_monitor(self):
        """monitor 는 횟수를 상한 없이 세므로 lint 의 count-over-cap 주의를 내지 않는다. check 는 예전처럼 낸다."""
        c = folder(self, None, (), "desk", ("desk.goethe", "issue.goethe", "desk.world", "good.jsonl"), base=C50)
        self.assertTrue(warnings(check(c, "issue.goethe", "desk.world"), "count-over-cap"))
        res = self.run_monitor(c, "issue.goethe", "good.jsonl", "desk.world")
        self.assertEqual(warnings(res, "count-over-cap"), [])

    def test_the_saturated_notices_are_gone(self):
        """쓸모가 없어진 C-50 의 알림 넷을 등록부에서 뺐다. 전수 대조의 불일치와 check 의 알림은 남는다."""
        for code in ("missing-output", "unexpected-output", "deadline-missed"):
            with self.subTest(code=code):
                self.assertNotIn("saturated", registry.lookup(code).forms)
        self.assertNotIn("guard-count-saturated", registry.lookup("log-syntax").parts)
        self.assertIn("saturated", registry.lookup("test-mismatch").forms)
        for code in ("vacuous", "guard", "within"):
            with self.subTest(code=code):
                self.assertIn("saturated", registry.lookup(code).forms)
        self.assertNotIn("포화된 횟수", " ".join(registry.lookup("missing-output").guide.allowed))
        self.assertIn("포화된 횟수", " ".join(registry.lookup("test-mismatch").guide.allowed))


# ───────────────────────────── (나) 9-2: 읽을 때의 오류 ─────────────────────────────

class RestingTest(unittest.TestCase):
    """(나) resting: 의 빈 항목과 빈 목록, 콜론 없는 resting 은 읽을 때의 오류(종료 코드 2)다. 고치기 전에는 빈 항목을 말없이
    버렸고(빈 목록은 머무는 상태가 없는 표), 콜론 없는 resting 은 머리줄의 뒤를 버려 머무는 상태가 없는 표가 되었다."""

    def test_empty_items(self):
        for name, n in (("trailing", 1), ("leading", 1), ("double", 1)):
            with self.subTest(fixture=name):
                res = check(counter(self, "resting", name + ".goethe"), "count_up_down.goethe", "counter.world")
                self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"] * n), res["diagnostics"])
                (d,) = errors(res)
                self.assertEqual((d["params"]["form"], d["message"]), ("resting-empty", EMPTY))
                self.assertEqual(d["kind"], "syntax")

    def test_an_empty_item_next_to_a_typo(self):
        """빈 항목과 모르는 상태가 함께 있으면 둘을 따로 알린다(in 칸의 빈 항목과 같음)."""
        c = counter(self)
        c.edit("count_up_down.goethe", "resting: Active", "resting: Activ, ")
        res = check(c, "count_up_down.goethe", "counter.world")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([d["params"].get("form") for d in errors(res)], ["resting", "resting-empty"])

    def test_the_empty_list(self):
        res = check(counter(self, "resting", "blank.goethe"), "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"]), res["diagnostics"])
        (d,) = errors(res)
        self.assertEqual((d["params"]["form"], d["message"]), ("resting-blank", BLANK))

    def test_no_colon(self):
        res = check(counter(self, "resting", "colon.goethe"), "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["message"],
                         "lifecycle: 새 꼴의 lifecycle 머리줄은 머무는 상태를 'resting: <상태>, …' 로 적습니다. resting "
                         "바로 뒤에 콜론을 붙입니다: 'lifecycle Counter.state resting Active'")

    def test_no_resting_at_all(self):
        """주인이 답하지 않은 두 경우의 하나: 머리줄에 resting 이 아예 없음. 제안 문서의 부록 문법(lifecycle = "lifecycle"
        Path "resting:" states …, states 는 상태 하나 이상)을 가장 좁게 따라 오류다(PR 의 남은 질문). 고치기 전에는 머무는
        상태가 없는 표였다."""
        res = check(counter(self, "resting", "missing.goethe"), "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["message"],
                         "lifecycle: 새 꼴의 lifecycle 머리줄은 대상 뒤에 머무는 상태를 'resting: <상태>, …' 로 "
                         "적습니다: 'lifecycle Counter.state'")

    def test_a_state_field_named_resting(self):
        """상태 필드의 이름이 resting 이어도 그 머리줄은 resting 이 없는 머리줄이다. 콜론을 붙이라는 글이 아니다(C-51 의 독립
        검토. 대상의 경로 뒤의 글에서만 resting 을 찾는다)."""
        c = counter(self, "resting", "missing.goethe")
        c.edit("counter.goethe", "  state : one of Active", "  resting : one of Active")
        c.edit("count_up_down.goethe", "lifecycle Counter.state", "lifecycle Counter.resting")
        res = check(c, "count_up_down.goethe", "counter.world")
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertIn("lifecycle: 새 꼴의 lifecycle 머리줄은 대상 뒤에 머무는 상태를 'resting: <상태>, …' 로 적습니다: "
                      "'lifecycle Counter.resting'", [d["message"] for d in errors(res)])

    def test_right_headers_are_as_before(self):
        for header in ("resting: Active", "resting:Active", "resting:  Active  "):
            with self.subTest(header=header):
                c = counter(self)
                c.edit("count_up_down.goethe", "resting: Active", header)
                self.assertEqual(check(c, "count_up_down.goethe", "counter.world")["exit"], 0)

    def test_a_typo_keeps_its_text(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "resting: Active", "resting: Activ")
        res = check(c, "count_up_down.goethe", "counter.world")
        (d,) = errors(res)
        self.assertEqual(d["params"]["form"], "resting")
        self.assertIn("Activ", d["message"])


class ObservedStateTest(unittest.TestCase):
    """(나) observes 의 state 줄의 모르는 이름(어휘에 없는 엔티티, 그 엔티티에 없는 필드, '<엔티티>.<필드>' 꼴이 아닌 이름)은
    읽을 때의 오류 state-undeclared(종료 코드 2)다. 고치기 전에는 말없이 받았다(이 줄은 diff 만 읽는다)."""

    def test_unknown_names(self):
        res = check(gate(self, "unknown.goethe"), "pass_turnstile.goethe", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["state-undeclared"] * 2), res["diagnostics"])
        self.assertEqual([(d["params"].get("form"), d["message"]) for d in errors(res)], [
            ("field", "observes 의 state 에 적은 Turnstile.bogus 의 bogus 은(는) Turnstile 에 없는 필드입니다. state 에는 "
                      "Turnstile 의 필드(state, held) 가운데 이 기능이 바꾸는 것을 'Turnstile.<필드>' 로 씁니다"),
            (None, "observes 의 state 에 적은 Nope.x 의 Nope 은(는) 어휘 Gate 에 없는 엔티티입니다. state 에는 어휘의 "
                   "엔티티(Turnstile)의 필드를 '<엔티티>.<필드>' 로 씁니다")])
        for d in errors(res):
            self.assertEqual((d["location"]["section"], d["location"]["line"]), ("observes", 10))
            self.assertEqual(d["kind"], "syntax")

    def test_a_bare_name(self):
        res = check(gate(self, "bare.goethe"), "pass_turnstile.goethe", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["state-undeclared"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["message"], "observes 의 state 에 적은 'held' 은(는) '<엔티티>.<필드>' 꼴이 "
                                                    "아닙니다. state 에는 어휘 Gate 의 필드를 '<엔티티>.<필드>' 로 씁니다")

    def test_a_name_written_twice_is_told_once(self):
        c = gate(self)
        c.edit("pass_turnstile.goethe", "Turnstile.held", "Turnstile.held, Nope.x, Nope.x")
        res = check(c, "pass_turnstile.goethe", "gate.world")
        self.assertEqual(codes(res), ["state-undeclared"])

    def test_none_means_nothing_changes(self):
        """state : none 은 바꾸는 필드가 없다는 말이다. 바꾸는 필드가 있는 기능에 적은 것을 C-51 은 예전처럼 받았고, C-72 부터
        빠뜨린 필드의 오류다(결정 398). 바꾸는 필드가 없는 기능의 것은 적합성 사례 c52-observes-state-none 이 본다."""
        c = folder(self, "dispenser", ("dispenser.goethe", "dispenser.world", "issue_ticket.goethe"))
        text = read(c.path("issue_ticket.goethe"))
        start = text.index("  state    : ")
        end = text.index("\n", start)
        c.write("issue_ticket.goethe", text[:start] + "  state    : none" + text[end:])
        res = check(c, "issue_ticket.goethe", "dispenser.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["state-missing"]), res["diagnostics"])

    def test_the_examples_name_known_fields(self):
        """저장소의 새 꼴의 예시(예제 스물여섯. C-52가 넷을 더해 서른, C-55가 넷을 더해 서른넷, C-56이 셋을 더해 서른일곱, C-57이
        함수를 부르는 기능 하나(waterbill/ 의 BillWater)를 더해 서른여덟, C-54 다가 제안 문서 8절의 자판기(vend/ 의 Vend)를 더해
        서른아홉, C-58 이 결정표를 부르는 기능 하나(parcel/ 의 TakeParcel)를 더해 마흔, C-59 가 예제 78~81 의 기능 넷(power/
        의 ChargeBattery, cafe/ 의 ServeCoffee, park/ 의 SellTicket, match/ 의 BestOfThree)을 더해 마흔넷, C-61 이 셋(ward/ 의 WatchFever,
        umbrella/ 의 BorrowUmbrella, bottle/ 의 TakeBack)을 더해 마흔일곱, C-63 이 셋(outlet/ 의 ShareStrip, auction/ 의 SellLot, dose/
        의 TakePill)을 더해 쉰)는 모두 아는 필드와 사건만 적는다. 판정이 바뀌지 않는다.
        2단계의 함수 파일(C-54 가의 basics/, weather/, C-57 의 school/, carpark/, waterbill/ 의 Tariff)과 함수·결정표 파일(C-54 나의
        shop/, C-58 의 parcel/ 의 ParcelFee, cinema/, game/, C-59 의 cafe/, park/, match/ 와 C-61 의 ward/, bottle/, loan/, market/ 의 함수와 결정표, C-63 의 clock/ 의 함수)은 기능이 아니라 건너뛴다(tests/test_c54_function.py, tests/test_c54_decision.py)."""
        from goethe_lang import function, syntax
        n = 0
        for d in sorted(os.listdir(EXAMPLES)):
            here = os.path.join(EXAMPLES, d)
            if not os.path.isdir(here):
                continue
            for f in sorted(os.listdir(here)):
                if function.first_word(os.path.join(here, f)) in ("function", "decision"):
                    continue
                if f.endswith(".goethe") and f != d + ".goethe":
                    with self.subTest(example=d, feature=f):
                        vocab, feat, _ = syntax.load(os.path.join(here, f), os.path.join(here, d + ".world"))
                        self.assertEqual(syntax.check_observed_state(vocab, feat), [])
                        self.assertEqual(syntax.check_count_events(vocab, feat), [])
                        n += 1
        self.assertEqual(n, 50)


class CountUndeclaredTest(unittest.TestCase):
    """(나) count of 가 어휘에도 observes 에도 없는 사건을 세면 읽을 때의 오류 count-undeclared(종료 코드 2)다. 고치기 전에는
    lint 의 count-unknown-event 주의만 냈다(그 횟수는 늘 0). 어휘에 있지만 observes 에 없는 사건은 예전처럼 그 주의다."""

    def test_the_invariant(self):
        res = check(counter(self, "count", "zap.goethe"), "count_up_down.goethe", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["count-undeclared"]), res["diagnostics"])
        (d,) = errors(res)
        self.assertEqual(d["message"], "I2: count of Zap 의 Zap 은(는) 어휘 Counter 에도 observes 에도 없는 사건입니다. "
                                       "count of 에는 어휘에 선언한 사건이나 observes 에 적은 사건을 씁니다")
        self.assertEqual((d["location"]["section"], d["location"]["statement"], d["location"]["line"]),
                         ("always", "I2", 23))
        self.assertEqual(d["kind"], "syntax")

    def test_in_the_vocabulary_but_not_observed_is_a_warning(self):
        c = counter(self, "count", "zap.goethe")
        shutil.copy(os.path.join(C51, "count", "counter_zap.goethe"), c.path("counter.goethe"))
        res = check(c, "count_up_down.goethe", "counter.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual([d["message"] for d in warnings(res, "count-unknown-event")],
                         ["I2: count of Zap 의 사건 Zap 이(가) observes 에 없어서 그 횟수는 늘 0 입니다"])

    def test_every_place(self):
        """lint 의 count-unknown-event 가 보는 자리마다 같은 오류다: 불변식(test_the_invariant), 기한, 예시의 expect, 행의 조건,
        does 칸, emits 칸, 내보내는 사건의 어휘 effect:(test_a_vocabulary_effect)."""
        def run(c, feature="count_up_down.goethe", world="counter.world"):
            res = check(c, feature, world)
            self.assertEqual(res["exit"], 2, res["diagnostics"])
            self.assertEqual(set(codes(res)), {"count-undeclared"}, res["diagnostics"])
            return [d["params"]["where"] for d in errors(res)]

        c = counter(self)
        c.edit("count_up_down.goethe", "| counter.value less than 5       |",
               "| (counter.value less than 5) and ((count of Zap(counter)) equals 0) |")
        c.edit("count_up_down.goethe", "| not (counter.value less than 5) |",
               "| not ((counter.value less than 5) and ((count of Zap(counter)) equals 0)) |")
        self.assertEqual(run(c), ["lifecycle #1", "lifecycle #2"])

        c = counter(self)
        c.edit("count_up_down.goethe", "counter.value decreases by 1 since guard",
               "counter.value becomes ((count of Zap(counter)) + 0) since guard")
        self.assertEqual(run(c), ["lifecycle #3"])

        c = counter(self)
        c.append("count_up_down.goethe", "\nexamples\n  E1  trace: Increment(c1)\n      expect: (count of Zap(c1)) equals 0\n")
        self.assertEqual(run(c), ["E1"])

        c = counter(self)
        c.edit("count_up_down.goethe", "within\n  none",
               "within\n  W1  within 1 minutes of Incremented(counter): (count of Zap(counter)) equals 0\n"
               "      requires checked")
        self.assertEqual(run(c), ["W1"])

        c = folder(self, "dispenser", ("dispenser.goethe", "dispenser.world", "issue_ticket.goethe"))
        c.edit("issue_ticket.goethe", "| dispenser.upcoming increases by 1 since guard | Issued(number: dispenser.upcoming) |",
               "| dispenser.upcoming increases by 1 since guard | Issued(number: ((count of Zap(dispenser)) + 1) as "
               "tickets) |")
        self.assertEqual(run(c, "issue_ticket.goethe", "dispenser.world"), ["reactions #1"])

    def test_a_vocabulary_effect(self):
        """내보내는 사건의 어휘 effect: 가 모르는 사건을 세면 그 자리(어휘의 줄)를 가리킨다."""
        c = folder(self, "water", ("water.goethe", "water.world", "fill_tank.goethe"))
        c.edit("water.goethe", "  effect: tank of pump.tank level increases by 10",
               "  effect: tank of pump.tank level increases by ((count of Zap(pump)) + 10)")
        res = check(c, "fill_tank.goethe", "water.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["count-undeclared"]), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual((d["params"]["where"], d["location"]["role"]), ("Filled 의 effect", "vocabulary"))

    def test_an_event_only_in_observes_is_as_before(self):
        """observes 의 emitted 에만 적은 내보내는 사건(결정 190, 227)은 그 기능의 사건이라 예전처럼 받는다(가장 좁은 꼴, PR 의
        남은 질문). 시제품의 어휘는 C-67 부터 PaymentRequested 를 선언하므로(결정 380) 그 줄을 지우고 본다."""
        c = Copy(self, ("commerce.goethe", "place_order.goethe", "small.world"))
        c.edit("commerce.goethe", "event PaymentRequested(order)\n", "")
        self.assertNotIn("event PaymentRequested", read(c.path("commerce.goethe")))
        self.assertIn("PaymentRequested", read(c.path("place_order.goethe")))
        c.edit("place_order.goethe", "always\n", "always\n  I9  for every order in orders: (count of PaymentRequested(order)) "
                                                 "at least 0\n      requires checked\n")
        res = check(c, "place_order.goethe", "small.world")
        self.assertNotIn("count-undeclared", codes(res), res["diagnostics"])

    def test_the_c03_fixture(self):
        """tests/fixtures/c03_lint.goethe 의 I4 는 'PaymentRequest' 라는 오타로 어휘에도 observes 에도 없는 사건을 세어 주의만
        냈다. 이제 오류이므로 결정 214, 225 의 선례대로 오타를 PaymentRequested 로 고쳤다(c03-lint 의 주의 넷이 셋)."""
        text = read(os.path.join(FIXTURES, "c03_lint.goethe"))
        self.assertIn("count of PaymentRequested(order)", text)
        self.assertNotIn("count of PaymentRequest(order)", text)


# ───────────────────────────── (다) 186-3: 장부의 음수 ─────────────────────────────

class LedgerNegativeTest(unittest.TestCase):
    """(다) 장부에 손으로 적은 음수 walks, length 는 ledger-syntax(종료 코드 2)다. 2001 같은 위 한계 너머(결정 245)와 같은
    길이다. 고치기 전에는 감사가 tested 를 무효로 보고 그 값을 다시 돌리는 줄(이 장부로는 `--walks -5 --length 3`, 지시가 적은 재현에서는 `--length 10`)을 냈다."""

    def test_negative_values_in_the_ledger(self):
        for form in FORMS:
            name = FORMS[form]["name"]
            for key, value in (("walks", -5), ("length", -1), ("walks", -2001)):
                for c in COMMANDS:
                    with self.subTest(form=form, key=key, value=value, command=c):
                        w = Folder(form)
                        self.addCleanup(w.remove)
                        led = ledger_of(form)
                        led[name]["tested_impl"][key] = value
                        w.put(led)
                        self.assertEqual(reason(self, w.run(c), (form, key, c)),
                                         f"기능 {name} 의 tested_impl 의 {key} {value} 이(가) 0 보다 작습니다(test 의 "
                                         f"--{key} 는 음수를 받지 않습니다)")
                        self.assertEqual(w.ledger(), led)

    def test_zero_is_read(self):
        """0 은 test 가 받는 값이라 예전처럼 읽는다(감사는 tested 를 무효로 판정. tests/test_c47_review_fixes.py)."""
        w = Folder("old")
        self.addCleanup(w.remove)
        led = ledger_of("old")
        led["PlaceOrder"]["tested_impl"]["walks"] = 0
        w.put(led)
        self.assertEqual(ledger.ledger_load(w.path("place_order.goethe"), "PlaceOrder"), led)

    def test_seed_and_max_states_are_not_judged_by_sign(self):
        """음수를 오류로 하는 것은 test 가 음수를 받지 않는 walks 와 length 뿐이다(결정 249)."""
        for key in ("seed", "max_states"):
            with self.subTest(key=key):
                w = Folder("old")
                self.addCleanup(w.remove)
                led = ledger_of("old")
                led["PlaceOrder"]["tested_impl"][key] = -5
                w.put(led)
                self.assertEqual(ledger.ledger_load(w.path("place_order.goethe"), "PlaceOrder"), led)

    def test_the_audit_line_is_gone(self):
        """C-50 이 남긴 감사의 글: 음수를 다시 돌리라는 줄이 더는 나오지 않는다(사람용 출력)."""
        w = Folder("old")
        self.addCleanup(w.remove)
        led = ledger_of("old")
        led["PlaceOrder"]["tested_impl"]["walks"] = -5
        w.put(led)
        code, out, err = plain(w.dir, "audit", "place_order.goethe")
        self.assertEqual(code, 2, out + err)
        self.assertNotIn("--walks -5", out + err)
        self.assertIn("walks -5 이(가) 0 보다 작습니다", out + err)


# ───────────────────────────── (라) 예제 셋 ─────────────────────────────

THREE = {  # 폴더: (기능 파일, 예제 번호, 상태 수, 전이 수). 프로젝트 세션이 5d0646d 의 사본에서 잰 수(소유자가 2026-12-16에 값을 확인)
    "billing": ("manage_plan", 43, 7, 42), "water": ("fill_tank", 44, 20, 160), "review": ("rate_product", 46, 28, 140),
}


class ThreeExamplesTest(unittest.TestCase):
    """(라): 평가 반복 9바퀴의 예제 셋을 원고 그대로 넣었다. 기존 예시의 관례(폴더 이름은 어휘 이름의 소문자, <폴더>.world,
    머리 주석 두 줄, README 의 표, 적합성 사례 c51-example-<폴더>)를 따른다. 원고 그대로 check 를 통과하고 상태와 전이의 수가
    프로젝트 세션이 잰 것과 같다. 예제 42와 45는 넣지 않았다."""

    def test_the_folders(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        for d, (f, n, _, _) in THREE.items():
            with self.subTest(folder=d):
                here = os.path.join(EXAMPLES, d)
                files = [x for x in os.listdir(here) if not x.startswith(".")]
                self.assertEqual(sorted(files), sorted([d + ".goethe", f + ".goethe", d + ".world"]))
                vocab = read(os.path.join(here, d + ".goethe")).splitlines()
                self.assertEqual(vocab[0].split()[:2], ["vocabulary", d.capitalize()])
                self.assertIn(f"(평가 반복 9바퀴의 반영 C-51, 예제 {n})", vocab[2])
                self.assertTrue(vocab[3].startswith("-- "))
                self.assertEqual(read(os.path.join(here, d + ".world")).splitlines()[0], "world small")
                self.assertIn(f"docs/proposals/goethe-2-examples/{d}/{f}.goethe --world "
                              f"docs/proposals/goethe-2-examples/{d}/{d}.world", readme)
                self.assertIn(f"`c51-example-{d}`", readme)
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c51-example-{d}")))

    def test_they_pass_as_written(self):
        for d, (f, _, states, edges) in THREE.items():
            with self.subTest(folder=d):
                c = Copy(self, (d + ".goethe", f + ".goethe", d + ".world"), os.path.join(EXAMPLES, d))
                code, out, _ = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)
                self.assertNotIn("주의", out)

    def test_the_numbers_the_owner_confirmed(self):
        """소유자가 2026-12-16에 원고 그대로 확인한 수 타입의 한계와 범위의 값."""
        water = read(os.path.join(EXAMPLES, "water", "water.goethe"))
        self.assertIn("type Litres is integer L, between 0 and 40 inclusive, step 10", water)
        review = read(os.path.join(EXAMPLES, "review", "review.goethe"))
        for line in ("type Stars is integer stars, one of 1, 2, 3, 4, 5",
                     "type Total is integer stars, between 0 and 15 inclusive",
                     "type Votes is integer votes, between 0 and 3 inclusive",
                     "type Tenth is integer tenths, between 10 and 50 inclusive"):
            self.assertIn(line, review)
        self.assertEqual(read(os.path.join(EXAMPLES, "billing", "billing.world")),
                         "world small\n  values Plan: all\n  account a1: plan Monthly, auto_renew no\n")
        self.assertEqual(read(os.path.join(EXAMPLES, "water", "water.world")),
                         "world small\n  tank k1: level 0\n  pump p1: tank k1\n  pump p2: tank k1\n")
        self.assertEqual(read(os.path.join(EXAMPLES, "review", "review.world")),
                         "world small\n  values Stars: all\n  product p1: total 0, votes 0\n")

    def test_the_readme_counts(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("기능 서른일곱이다. 서른일곱 모두", readme)   # C-52가 넷을, C-55가 넷을, C-56이 셋을 더함(예전에는 스물여섯)
        self.assertNotIn("스물셋", readme)
        self.assertIn("예제 42와 45는 넣지 않았다", readme)


# ───────────────────────────── 기록 ─────────────────────────────

class DecisionTest(unittest.TestCase):
    """결정 250~253 은 소유자가 직접 정했다."""

    def test_the_decisions(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in (250, 251, 252, 253):
            with self.subTest(n=n):
                self.assertIn(f'<a id="d{n}"></a>', text)
                body = text.split(f'<a id="d{n}"></a>', 1)[1].split('<a id="d', 1)[0]
                self.assertIn("누가: 사용자가 직접 정했다", body)
                self.assertIn("2026-12-16", body)

    def test_the_review_record(self):
        text = read(os.path.join(DOCS, "reviews", "2026-12-16-review-loop-9.md"))
        self.assertIn("C-51", text)
        for n in (250, 251, 252, 253):
            self.assertIn(f"결정 {n}", text)


if __name__ == "__main__":
    unittest.main()
