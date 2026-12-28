# -*- coding: utf-8 -*-
"""C-61 의 시험. 평가 반복 16바퀴의 반영이다(docs/reviews/2026-12-24-review-loop-16.md).

  cd goethe-lang
  python3 -m unittest tests.test_c61_review_fixes

출력째로 지키는 것은 적합성 사례 c61-* 이다. 여기서는 판정과 결과의 값, 그리고 자료의 작은 변형을 본다.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, errors, read

from goethe_lang import registry  # noqa: E402

ROOT = conformance.GOETHE_LANG
FIX = os.path.join(ROOT, "tests", "fixtures")
C61, C59 = os.path.join(FIX, "c61"), os.path.join(FIX, "c59")
EXAMPLES = os.path.join(ROOT, "docs", "proposals", "goethe-2-examples")
DOCS = os.path.join(ROOT, "docs")
LEDGER = conformance.LEDGER


def copy(test, src, *names):
    return Copy(test, names, src)


def power(test):
    return copy(test, os.path.join(EXAMPLES, "power"), "power.goethe", "power.world", "charge.goethe")


def ward(test):
    c = copy(test, os.path.join(EXAMPLES, "ward"), "ward.goethe", "ward.world", "is_fever.goethe", "watch.goethe")
    shutil.copy(os.path.join(C61, "ward_sparse.world"), c.dir)
    return c


def dial(test, *names):
    c = copy(test, C59, "dial.goethe", "dial.world")
    for n in names:
        shutil.copy(os.path.join(C61, n), c.dir)
    return c


def messages(res):
    return [d["message"] for d in res["diagnostics"]]


class QuestionsNeedACheckedSpecTest(unittest.TestCase):
    """오류 1: 기능의 questions 는 check 를 통과하지 못하는 진술에서 변이를 만들지 않는다."""

    def asked(self, c):
        return c.run("questions", "charge.goethe", "--world", "power.world")

    def test_a_broken_statement(self):
        c = power(self)
        ok = self.asked(c)
        self.assertEqual(ok["exit"], 0)
        self.assertTrue(ok["mutants"] and ok["open"])
        for old, new, code in (("in Full: battery.level equals 100", "in Full: battery.level equals 90", "invariant-broken"),
                               ("| 12 | Full           | Tick         | ignored |\n", "", "closure-gap"),
                               ("battery.level equals 0  ", "battery.level equals 10 ", "guard")):
            with self.subTest(code=code):
                c = power(self)
                if old not in read(c.path("charge.goethe")):
                    self.fail(old)
                if new:
                    c.edit("charge.goethe", old, new)
                else:
                    c.edit("charge.goethe", "  " + old, new)
                check = c.run("check", "charge.goethe", "--world", "power.world")
                res = self.asked(c)
                self.assertEqual((check["exit"], res["exit"]), (1, 1))
                self.assertEqual(codes(res)[0], "spec-not-checked")
                self.assertEqual(codes(res)[1:], codes(check))
                self.assertFalse(res.get("open") or res.get("excluded"))

    def test_the_state_limit(self):
        """원본의 탐색이 상태 상한에 걸리기만 한 것은 진술이 틀린 것이 아니다. 예전처럼 truncated(종료 코드 2)로 멈춘다
        (적합성 c03-json-questions-truncated). 다른 오류가 함께 있으면 spec-not-checked 다."""
        limit = ("charge.goethe", "--world", "power.world", "--max-states", "3")
        c = power(self)
        self.assertEqual(c.run("check", *limit)["exit"], 1)
        res = c.run("questions", *limit)
        self.assertEqual((res["exit"], codes(res)), (2, ["truncated"]))
        c.edit("charge.goethe", "  | 12 | Full           | Tick         | ignored |\n", "")
        res = c.run("questions", *limit)
        self.assertEqual((res["exit"], codes(res)[0]), (1, "spec-not-checked"))
        c = copy(self, os.path.join(EXAMPLES, "basket"), *os.listdir(os.path.join(EXAMPLES, "basket")))
        res = c.run("questions", "cart_quantity.goethe", "--world", "basket.world", "--max-states", "2")
        self.assertEqual((res["exit"], len(res["as_sites"])), (2, 2))    # 단위를 바꿔 붙인 식의 자리는 그래도 보인다(결정 170)


class WithinStateTest(unittest.TestCase):
    """오류 2: within 의 조건에서 대상이 아닌 엔티티의 상태도 is one of 로 견준다."""
    COND = "visit.locker.state is one of Free, Broken"

    def gym(self):
        return copy(self, C61, "gym.goethe", "gym.world", "leave_gym.goethe")

    def check(self, cond):
        c = self.gym().edit("leave_gym.goethe", self.COND, cond)
        return c.run("check", "leave_gym.goethe", "--world", "gym.world")

    def test_the_same_meaning_has_the_same_verdict(self):
        for cond in (self.COND, "either (visit.locker.state equals Free) or (visit.locker.state equals Broken)",
                     "for every locker in lockers: locker.state is one of Free, Broken",
                     "for some locker in lockers: locker.state is one of Free, Broken",
                     "visit.state is one of In, Out"):
            with self.subTest(cond=cond):
                self.assertEqual(self.check(cond)["exit"], 0)

    def test_a_name_that_is_not_a_state_stays_an_error(self):
        for cond in ("visit.locker.state is one of Free, Brokn", "for every locker in lockers: locker.state is one of Free, In",
                     "visit.state is one of In, Free", "visit.state is one of In, Outt"):
            with self.subTest(cond=cond):
                self.assertEqual(self.check(cond)["exit"], 2)

    def test_a_condition_that_fails_still_fails(self):
        res = self.check("visit.locker.state is one of Broken")
        self.assertEqual(res["exit"], 1)
        self.assertNotIn("within-unknown-state", codes(res))

    def test_fmt_needs_no_exception(self):
        """fmt 는 within 에서만 is one of 로 바꿔 쓰지 않는 예외를 두지 않는다. 바꾼 글도 통과하고 다시 돌려도 그대로다."""
        c = self.gym().edit("leave_gym.goethe", self.COND, "either (visit.locker.state equals Free) or (visit.locker.state equals Broken)")
        res = c.run("fmt", "leave_gym.goethe", "--world", "gym.world")
        self.assertEqual(res["exit"], 0)
        self.assertIn(self.COND, res["text"])
        c.write("leave_gym.goethe", res["text"])
        self.assertEqual(c.run("check", "leave_gym.goethe", "--world", "gym.world")["exit"], 0)
        self.assertEqual(c.run("fmt", "leave_gym.goethe", "--world", "gym.world")["text"], res["text"])


class DivisorTest(unittest.TestCase):
    """오류 3: 값의 목록에 0 이 없는 one of 수 타입으로 나눈다."""

    def check(self, turn="integer, one of -1, 1", value="n divided by turn rounded down to 1"):
        c = copy(self, C61, "turns.goethe", "turns.world", "flip.goethe")
        c.edit("turns.goethe", "integer, one of -1, 1", turn).edit("flip.goethe", "n divided by turn rounded down to 1", value)
        return c.run("check", "flip.goethe", "--world", "turns.world")

    def test_values_without_zero(self):
        for turn in ("integer, one of -1, 1", "integer, one of -5, -1, 2", "integer, one of -2, -1", "integer, one of 1, 2"):
            with self.subTest(turn=turn):
                self.assertEqual(self.check(turn)["exit"], 0)

    def test_zero_in_the_list_fails(self):
        for turn in ("integer, one of -1, 0, 1", "integer, one of 0, 1", "integer, between -1 and 1 inclusive"):
            with self.subTest(turn=turn):
                res = self.check(turn)
                self.assertEqual(res["exit"], 1)
                self.assertTrue(any("0 일 수 있" in m for m in messages(res)), messages(res))

    def test_the_other_verdicts_stay(self):
        """나누는 수가 식이면 그 식이 가질 수 있는 값(결정 178)을 본다. 거기에 0 이 있거나 셀 수 없는 식이면 지금처럼 실패한다. 담는
        자리의 한계는 그대로 본다."""
        self.assertEqual(self.check(value="n divided by (turn times 2) rounded down to 1")["exit"], 0)
        self.assertEqual(self.check(value="n divided by (turn + 1) rounded down to 1")["exit"], 1)
        self.assertEqual(self.check(value="n divided by (turn divided by 1 rounded down to 1) rounded down to 1")["exit"], 1)
        self.assertEqual(self.check(value="(n times 2) divided by turn rounded down to 1")["exit"], 1)
        self.assertEqual(self.check(value="remainder of n by turn")["exit"], 0)

    def test_the_range_holds_every_result(self):
        """"타입으로 확인"이라고 하면 실제로 나오는 값이 모두 결과 타입에 든다(값을 모두 세어 견줌). 0 이 없는 목록이면 담기지 않는
        것도 0 의 탓이 아니다."""
        ops = {"n divided by turn rounded down to 1": lambda n, t: n // t, "n divided by turn rounded up to 1": lambda n, t: -(-n // t),
               "remainder of n by turn": lambda n, t: n % abs(t)}
        for lo, hi in ((-5, 5), (0, 5), (-4, 3), (2, 6), (-6, -1)):
            for turn in ((-1, 1), (-3, 2), (-2, -1, 4), (-7, 5), (-4, -2), (2, 9)):
                for text, op in ops.items():
                    with self.subTest(n=(lo, hi), turn=turn, op=text):
                        c = copy(self, C61, "turns.goethe", "turns.world", "flip.goethe")
                        c.edit("turns.goethe", "one of -1, 1", "one of " + ", ".join(map(str, turn)))
                        c.edit("turns.goethe", "between -5 and 5", f"between {lo} and {hi}")
                        res = c.edit("flip.goethe", "n divided by turn rounded down to 1", text).run(
                            "check", "flip.goethe", "--world", "turns.world")
                        fits = all(lo <= op(n, t) <= hi for n in range(lo, hi + 1) for t in turn)
                        self.assertFalse(any("0 일 수 있" in m for m in messages(res)))
                        if res["exit"] == 0:
                            self.assertTrue(fits)
                        else:
                            self.assertEqual((res["exit"], codes(res)), (1, ["no-basis"]))


class SinceGapTest(unittest.TestCase):
    """16-1 의 답 (가)(결정 322): 명제만 인용한 since 에서도 requires 의 값이 정해지지 않는 선언된 입력을 늘 알린다."""

    REQUIRES = "either (Low(n: n) equals yes) or (Low(n: n) equals no)"

    def gap(self):
        return copy(self, os.path.join(C61, "gap"), "digit.goethe", "digit.world", "low.goethe", "cut.goethe", "rest.goethe")

    def run_rest(self, c, name="rest"):
        return c.run("check", name + ".goethe", "--world", c.path("digit.world"))

    def test_any_statement_tells_the_gap(self):
        """Low 는 5 에서 값을 내지 않고 범위는 5 를 열지 않는다. 보이는 명제(Cut.I2)와 모자란 명제(Cut.I1)의 판정이 같다."""
        for basis, how in (("Cut.I1", "explored"), ("Cut.I2", "cited"), ("Cut.I1, Cut.I2", "cited")):
            with self.subTest(basis=basis):
                res = self.run_rest(self.gap().edit("rest.goethe", "since Cut.I1", "since " + basis))
                self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
                self.assertIn("requires: 입력 (n 5)", errors(res)[0]["message"])
                self.assertEqual(res["places"]["checked"][0]["how"], how)

    def test_every_way_back_to_the_opened_inputs(self):
        """탐색으로 물러나는 다른 두 까닭(예·아니오의 결과, 가짓수의 상한)에서도, guard 를 함께 적은 목록에서도 같다."""
        c = self.gap()
        c.write("big.goethe", "function Big(n: N) : yes or no     uses Digit  grammar: 2\nunapproved\n\nrequires\n  none\n\n"
                              "gives\n  n at least 5\n\nalways\n  I1  result equals yes exactly when n at least 5\n"
                              "      requires checked\n")
        text = read(c.path("rest.goethe"))
        kind = text.replace(": N     ", ": yes or no     ").replace("n - Cut(n: n) since Cut.I1", "(Big(n: n) equals yes) since {}Big.I1")
        many = text.replace("(n: N)", "(n: N, a: N, b: N, c: N, d: N)").replace("since Cut.I1", "since {}Cut.I1")
        for why, body, gives in (("kind", kind, "(Big"), ("too-many", many, "n - Cut")):
            for guard in ("", "guard, "):
                with self.subTest(why=why, guard=guard):
                    c.write("rest.goethe", body.format(guard).replace("  " + gives, ("  when n at least 0: " if guard else "  ") + gives))
                    res = self.run_rest(c)
                    self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
                    self.assertEqual(res["places"]["checked"][0]["why"], why)

    def test_without_a_gap_it_passes(self):
        c = self.gap().edit("low.goethe", "when n more than 5: no", "when n at least 5: no")
        res = self.run_rest(c)
        self.assertEqual((res["exit"], res["places"]["checked"][0]["how"]), (0, "explored"))

    def test_the_gap_is_told_once_and_conditions_are_still_seen(self):
        """갈래가 여럿이어도 requires 의 빈틈은 한 번만 알리고, 앞의 갈래가 requires 를 다 보았어도 guard 가 든 갈래의 조건은 본다."""
        two = "  when n less than 5: n - Cut(n: n) since Cut.I1\n  when n at least 5: n - Cut(n: n) since "
        plain = "  n - Cut(n: n) since Cut.I1"
        for last in ("Cut.I1", "guard, Cut.I2"):
            with self.subTest(last=last):
                res = self.run_rest(self.gap().edit("rest.goethe", plain, two + last))
                self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
        c = self.gap().edit("rest.goethe", self.REQUIRES, "n at least 0")
        c.edit("rest.goethe", plain, "  when Low(n: n) equals no: n - Cut(n: n) since Cut.I1\n"
                                     "  when Low(n: n) equals yes: n - Cut(n: n) since guard, Cut.I2")
        res = self.run_rest(c)
        self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
        self.assertIn("갈래 2 의 조건: 입력 (n 5)", errors(res)[0]["message"])

    def test_the_caller_fails_with_it(self):
        """부르는 쪽이 빈틈에 닿지 않게 불러도 부른 단위의 근거를 함께 보므로 callee-basis 다(결정 280)."""
        c = self.gap()
        shutil.copy(os.path.join(C61, "gap", "use.goethe"), c.dir)
        res = self.run_rest(c, "use")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))


class StopTest(unittest.TestCase):
    """오류 4: 두 입력이 Traceback 으로 끝나지 않는다."""

    def test_an_implementation_that_deletes_itself(self):
        c = copy(self, C61, "turns.goethe", "turns.world", "flip.goethe", "flip_gone.py", "gym.goethe", "gym.world",
                 "leave_gym.goethe", "leave_gone.py")
        for argv in (("flip.goethe", "--impl", "flip_gone.py", "--world", "turns.world"),
                     ("leave_gym.goethe", "--impl", "leave_gone.py", "--world", "gym.world", "--walks", "5", "--length", "5")):
            with self.subTest(unit=argv[0]):
                text = read(c.path(argv[2]))
                res = c.run("test", *argv)
                self.assertEqual((res["exit"], res["diagnostics"]), (0, []))
                self.assertFalse(os.path.exists(c.path(argv[2])))
                self.assertEqual(res["evidence"]["impl_hash"],       # 해시는 띄울 때의 파일의 것이다
                                 hashlib.sha256(text.encode("utf-8")).hexdigest()[:12])

    def ledger(self, c, edit):
        path = c.path(LEDGER)
        old = json.loads(read(path))
        new = edit(old)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(new, fh, ensure_ascii=True)
        return read(path)

    def test_a_lone_surrogate_in_the_ledger(self):
        def key(d):
            items = d["IsFever"]["items"]
            items["I\ud800"] = items.pop("I1")
            return d

        def value(d):
            d["IsFever"]["items"]["I1"]["checked"] = "checked up to \udfff"
            return d

        def unit(d):
            d["Other\ud800"] = d["IsFever"]
            return d
        for edit in (key, value, unit):
            for command, name in (("check", "is_fever"), ("audit", "is_fever"), ("check", "watch"), ("audit", "watch")):
                with self.subTest(edit=edit.__name__, command=command, name=name):
                    c = ward(self)
                    self.assertEqual(c.run("check", "is_fever.goethe", "--world", "ward.world")["exit"], 0)
                    text = self.ledger(c, edit)
                    res = c.run(command, name + ".goethe", "--world", "ward.world")
                    self.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]))
                    self.assertEqual(read(c.path(LEDGER)), text)        # 장부는 고치지 않는다

    def test_a_pair_is_a_character(self):
        c = ward(self)
        c.run("check", "is_fever.goethe", "--world", "ward.world")
        self.ledger(c, lambda d: dict(d, **{"Other\U0001f321": d["IsFever"]}))
        self.assertEqual(c.run("check", "is_fever.goethe", "--world", "ward.world")["exit"], 0)
        self.assertIn("Other\U0001f321", json.loads(read(c.path(LEDGER))))


class DiffRowSinceTest(unittest.TestCase):
    """오류 6: 표의 does 와 emits 의 since 가 바뀐 것은 변경이다."""

    def diff(self, *edits, name="charge.goethe", c=None, world="power.world"):
        c = c or power(self)
        text = read(c.path(name))
        for a, b in edits:
            self.assertIn(a, text)
            text = text.replace(a, b)
        return c.write("new.goethe", text).run("diff", name, c.path("new.goethe"), "--world", world)

    def test_both_cells(self):
        res = self.diff(("since guard", "since guard, I1"))
        self.assertEqual((res["exit"], res["changed"]), (0, True))
        got = [(d["code"], d["params"]["id"], d["params"]["clause"], d["params"]["before"], d["params"]["after"])
               for d in res["diagnostics"]]
        self.assertEqual(got, [("clause-changed", "lifecycle #3", "Charged.level 의 since", "guard", "guard, I1"),
                               ("clause-changed", "lifecycle #3", "battery.level 의 since", "guard", "guard, I1"),
                               ("clause-changed", "lifecycle #7", "battery.level 의 since", "guard", "guard, I1")])

    def test_the_same_basis_is_the_same(self):
        self.assertFalse(self.diff()["changed"])
        old = power(self).edit("charge.goethe", "increases by 10 since guard", "increases by 10 since guard, I1")
        res = self.diff(("increases by 10 since guard, I1", "increases by 10 since I1, guard"), c=old)
        self.assertEqual((res["exit"], res["changed"]), (0, False))      # 차례는 뜻이 없다
        res = self.diff(("| 3  | Charging", "| 30 | Charging"))          # 행의 번호도 뜻이 없다
        self.assertEqual((res["exit"], res["changed"]), (0, False))

    def test_reactions(self):
        c = dial(self, "half_set.goethe").edit("half_set.goethe", "always\n  none", "always\n  I1  for every gauge in gauges: "
                                               "gauge.level at most 9\n      requires checked")
        res = self.diff(("since guard", "since guard, I1"), name="half_set.goethe", c=c, world="dial.world")
        self.assertEqual((res["exit"], res["changed"]), (0, True))
        self.assertEqual(res["diagnostics"][0]["params"]["id"], "reactions #1")

    def test_an_added_or_removed_row_changes_no_basis(self):
        """한쪽에만 있는 행의 근거는 바뀐 것이 아니다. 행을 나누며 근거를 뺀 것은 바뀐 것이다."""
        high = "  | 1 | Set | n at least 5 | gauge.level becomes n - 5 since guard | Shown(value: 1) |\n"
        text = read(os.path.join(C61, "half_set.goethe")).replace("n at most 4  | nothing", "n at most 4  | gauge.level becomes n")
        self.assertIn(high, text)
        c = dial(self, "half_set.goethe").write("half_set.goethe", text)
        c.write("less.goethe", text.replace(high, ""))
        for old, new in (("half_set.goethe", "less.goethe"), ("less.goethe", "half_set.goethe")):
            with self.subTest(old=old):
                res = c.run("diff", old, c.path(new), "--world", "dial.world")
                self.assertEqual((res["exit"], res["changed"]), (1, True))      # 한쪽이 check 를 통과하지 못한다
                self.assertNotIn("clause-changed", [d["code"] for d in res["diagnostics"]])
        nine = high.replace("n at least 5", "n at least 9")
        middle = high.replace("| 1 | Set | n at least 5", "| 3 | Set | n between 5 and 8 inclusive")
        res = self.diff((high, nine + middle), name="half_set.goethe", c=c, world="dial.world")
        self.assertEqual((res["exit"], res["changed"]), (0, False))
        res = self.diff((high, nine + middle.replace("n - 5 since guard", "0")), name="half_set.goethe", c=c, world="dial.world")
        self.assertEqual((res["exit"], [d["params"]["clause"] for d in res["diagnostics"] if d["code"] == "clause-changed"]),
                         (0, ["gauge.level 의 since"]))


class AuditCalledUnitsTest(unittest.TestCase):
    """오류 7: 기능의 audit 의 부른 단위에 승인 줄과 열거가 닿지 않는 경계를 적는다."""

    def calls(self, c, world="ward_sparse.world"):
        self.assertEqual(c.run("check", "watch.goethe", "--world", world)["exit"], 0)
        res = c.run("audit", "watch.goethe", "--world", world)
        return res, res["reliance"]["calls"]

    def test_the_same_two_as_a_function(self):
        c = ward(self)
        res, (call,) = self.calls(c)
        self.assertEqual((call["name"], call["approval"]), ("IsFever", "unapproved"))
        self.assertEqual([e["missing"] for e in call["edges"]], [[374, 375]])
        c.write("mild.goethe", "function Mild(temp: Temp) : yes or no      uses Ward  grammar: 2\nunapproved\n\nrequires\n  none\n\n"
                               "gives\n  IsFever(temp: temp) equals no\n\nalways\n  none\n")
        one = c.run("audit", "mild.goethe", "--world", "ward_sparse.world")["reliance"]
        self.assertEqual(call["edges"], one["calls"][0]["edges"])       # 함수의 audit 과 같은 경계다
        self.assertEqual(self.calls(ward(self), "ward.world")[1][0]["edges"], [])

    def test_the_verdict_stays(self):
        """부른 단위가 unapproved 인 것과 닿지 않는 경계는 알림이고 판정에 들지 않는다."""
        c = ward(self).edit("watch.goethe", "unapproved", "approved: human, 6 questions")
        res, (call,) = self.calls(c)
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(call["approval"], "unapproved")

    def test_a_stale_approval_record_is_not_told(self):
        """부른 단위의 승인 기록이 낡은 것은 적지 않는다(PR #212 의 남은 질문 7의 답)."""
        c = ward(self).edit("is_fever.goethe", "unapproved", "approved: human, 0 questions")
        c.write("is_fever.approval", "approved by: tester\ndate: 2026-12-24\nquestions: 0\nhash: 000000000000\n")
        self.assertIn("approval-stale", codes(c.run("audit", "is_fever.goethe", "--world", "ward.world")))
        res, (call,) = self.calls(c)
        self.assertEqual(call["approval"], "approved: human, 0 questions")
        self.assertNotIn("000000000000", json.dumps(res, ensure_ascii=False))

    def test_a_unit_this_world_does_not_open(self):
        """이 범위가 입력 타입을 열지 않으면 경계를 보지 못했다고 적는다."""
        c = ward(self)
        c.write("watch.goethe", read(c.path("watch.goethe")).replace("temp: temp) equals yes", "temp: 380) equals yes")
                .replace("temp: temp) equals no ", "temp: 380) equals no ").replace("temp: patient.last", "temp: 380"))
        c.edit("ward.goethe", "event Reading(patient, temp: Temp)", "event Reading(patient, temp: Warm)")
        c.edit("ward.goethe", "entity Patient", "type Warm is integer decidegC, between 340 and 420 inclusive\n\nentity Patient")
        c.edit("watch.goethe", read(c.path("watch.goethe"))[read(c.path("watch.goethe")).index("examples"):], "examples\n  none\n")
        c.edit("ward_sparse.world", "values Temp", "values Warm")
        res = c.run("audit", "watch.goethe", "--world", "ward_sparse.world")
        call = res["reliance"]["calls"][0]
        self.assertEqual((call["edges"], call["unexamined"]), (None, "values"))

    def test_a_unit_with_too_many_inputs(self):
        """범위가 입력 타입을 열었어도 열거할 입력이 상한을 넘으면 그렇다고 적는다."""
        c = dial(self)
        c.edit("dial.goethe", "type Small is", "type Wide is integer, between 0 and 999 inclusive\ntype Small is")
        c.edit("dial.world", "  values Small", "  values Wide: all\n  values Small")
        c.write("both.goethe", "function Both(a: Wide, b: Wide) : yes or no      uses Dial  grammar: 2\nunapproved\n\nrequires\n"
                               "  none\n\ngives\n  a at least b\n\nalways\n  none\n")
        c.write("half_set.goethe", read(os.path.join(C61, "half_set.goethe")).replace("n at least 5 |", "Both(a: n, b: 5) equals yes |")
                .replace("n at most 4  |", "Both(a: n, b: 5) equals no |").replace("n - 5 since guard", "0"))
        call = c.run("audit", "half_set.goethe", "--world", "dial.world")["reliance"]["calls"][0]
        self.assertEqual((call["name"], call["edges"], call["unexamined"]), ("Both", None, "limit"))


class RowSinceReceivedTest(unittest.TestCase):
    """앞 PR이 넘긴 것: since guard 의 근거를 확인한 값에 범위가 연 받은 값을 함께 적는다. --json 의 키는 그대로다."""

    def test_the_line(self):
        c = dial(self, "half_set.goethe")
        self.assertEqual(c.run("check", "half_set.goethe", "--world", "dial.world")["exit"], 0)
        got = c.run("audit", "half_set.goethe", "--world", "dial.world")["reliance"]["since"]
        self.assertEqual([set(s) for s in got], [{"places", "refs", "how"}] * 2)
        out = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py"), "audit", "half_set.goethe",
                              "--world", "dial.world"], cwd=c.dir, capture_output=True, text=True, encoding="utf-8").stdout
        self.assertIn("근거 guard, 탐색으로 확인(도달한 값과 Set.n 의 열거한 값에서)", out)


class WordsTest(unittest.TestCase):
    """오류 8, 10, 11의 검사기의 글."""

    def prop(self, text):
        c = dial(self, "iff_and.goethe")
        body = read(c.path("iff_and.goethe"))
        start = body.index("(gauge.level at least 5) exactly when")
        return c.write("iff_and.goethe", body[:start] + text + body[body.index("\n", start):]).run(
            "check", "iff_and.goethe", "--world", "dial.world")

    def test_exactly_when_takes_one_piece_on_each_side(self):
        a, b, d = ("(gauge.level at least %d)" % n for n in (5, 4, 3))
        guide = registry.lookup("expr-syntax").parts["exactly-and"]
        for text in (f"{a} exactly when {b} and {d}", f"{a} and {b} exactly when {d}", f"({a} exactly when {b} and {d})"):
            with self.subTest(text=text):
                res = self.prop(text)
                self.assertEqual(res["exit"], 2)
                self.assertIn(guide, messages(res)[0])
        for text in (f"{a} exactly when ({a} and {b})", f"({b} and {a}) exactly when {a}"):
            with self.subTest(text=text):
                self.assertEqual(self.prop(text)["exit"], 0)
        self.assertIn("해석되지 않은 부분이 남음", messages(self.prop(f"{a} exactly when {b} exactly when {d}"))[0])

    def test_either_tells_how_to_write_a_call(self):
        parts = registry.lookup("expr-syntax").parts
        for k in ("either-form", "either-atom"):
            self.assertIn("(<부름> equals yes)", parts[k])
            self.assertNotIn("not, 부름임", parts[k])

    def test_a_yes_or_no_call_as_a_value(self):
        """조건은 값으로 넘기지 않는다는 까닭을 적는다. 다른 종류의 값에는 붙이지 않는다. 함수와 결정표의 부름은 이제 담는다(결정 421, C-77. 전에는
        조건과 같은 오류였다)."""
        why = registry.lookup("expr-kind").parts["condition-value"]
        for name in ("calm.goethe", "rest.goethe"):
            self.assertTrue(os.path.exists(os.path.join(C61, name)))
        for arg, told in (("IsFever(temp: temp)", None), ("(temp at least 375)", True), ("temp", False)):
            with self.subTest(arg=arg):
                c = ward(self)
                for name in ("calm.goethe", "rest.goethe"):
                    shutil.copy(os.path.join(C61, name), c.dir)
                c.edit("rest.goethe", "hot: IsFever(temp: temp)", "hot: " + arg)
                res = c.run("check", "rest.goethe", "--world", "ward.world")
                if told is None:
                    self.assertEqual((res["exit"], codes(res)), (0, []))
                    continue
                self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]))
                self.assertEqual(why in messages(res)[0], told)
        for place, old, new in (
                ("does", "patient.last becomes temp | Recorded(temp: temp)                         |\n  | 3",
                 "patient.hot becomes {} | Recorded(temp: temp) |\n  | 3"),
                ("emits", "Recorded(temp: temp), Cleared()", "Recorded(temp: temp), Cleared(hot: {})")):
            for value, told in (("(temp at least 375)", True), ("IsFever(temp: temp)", False)):
                with self.subTest(place=place, value=value):
                    c = ward(self).edit("ward.goethe", "  last  : Temp (changes)", "  last  : Temp (changes)\n  hot   : yes or no (changes)")
                    if place == "emits":
                        c.edit("ward.goethe", "event Cleared(patient)", "event Cleared(patient, hot: yes or no)")
                    c.edit("ward.world", "last 365", "last 365, hot no").edit("watch.goethe", old, new.format(value))
                    c.edit("watch.goethe", "\n  state    : ", "\n  state    : Patient.hot, ")
                    res = c.run("check", "watch.goethe", "--world", "ward.world")
                    says = "조건은 담지 않습니다" if place == "does" else why        # becomes 뒤의 비교는 구문을 읽을 때 막는다
                    self.assertEqual(bool([m for m in messages(res) if says in m]), told, messages(res))
                    self.assertEqual("expr-kind" in codes(res), told, messages(res))

    def test_the_guides(self):
        self.assertIn("(test, questions)", registry.GUIDE["spec-not-checked"].result)
        allowed = " ".join(registry.GUIDE["sub-basis"].allowed)
        self.assertIn("`values` 줄을 초안으로 내어 사람의 확정을 받는다", allowed)

    def test_the_approval_command_names_all_three_kinds(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "write_approval.py"), "--help"], capture_output=True,
                             text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8", COLUMNS="200")).stdout
        self.assertEqual(out.count("기능, 함수, 결정표 파일"), 2)

    def test_a_log_names_the_cell_and_the_rows(self):
        c = ward(self)
        for name in ("watch_ranges.goethe", "watch_375.jsonl"):
            shutil.copy(os.path.join(C61, name), c.dir)
        res = c.run("monitor", "watch_ranges.goethe", c.path("watch_375.jsonl"), "--world", "ward_sparse.world")
        self.assertEqual(res["exit"], 2)
        self.assertIn("Normal × Reading: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)", messages(res)[0])

    def test_a_skipped_step_names_the_cell_and_the_rows(self):
        """test 가 건너뛴 걸음의 주의도 칸과 겹친 행을 적는다. 겹침은 탐색의 포화된 횟수 밖에서만 난다."""
        c = dial(self, "half_set.goethe").edit("half_set.goethe", "n at least 5 | gauge.level becomes n - 5 since guard |",
                                               "n at least 5 | gauge.level becomes 0 |")
        c.edit("half_set.goethe", "n at most 4 ", "either (n at most 4) or ((count of Shown(gauge)) equals 5) ")
        c.write("half_set.py", "class Service:\n    def __init__(self, world):\n        self.level = {'g1': 0}\n\n"
                               "    def handle(self, event, gauge, n):\n        if n >= 5:\n            self.level[gauge] = 0\n"
                               "        return [('Shown', gauge, {'value': 1 if n >= 5 else 0})]\n\n"
                               "    def observe(self):\n        return {'Gauge.level': dict(self.level)}\n")
        res = c.run("test", "half_set.goethe", "--impl", "half_set.py", "--world", "dial.world", "--walks", "50", "--length", "20")
        self.assertEqual((res["exit"], codes(res), [d["code"] for d in res["warnings"]]),
                         (0, [], ["count-over-cap", "saturated"]))
        self.assertIn("reactions × Set: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)", res["warnings"][1]["message"])


if __name__ == "__main__":
    unittest.main()
