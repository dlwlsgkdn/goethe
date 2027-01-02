# -*- coding: utf-8 -*-
"""평가 반복 14바퀴의 반영(C-58): 오류 넷의 고침, 소유자의 답(14-1, 14-2, 200-2, 200-7, 202-8, 202-2), 앞 PR 이 넘긴 글과 도구,
예제 셋.

  cd goethe-lang
  python3 -m unittest tests.test_c58_review_fixes

(가) 오류 1(결정 280 의 2): 결과가 열거나 예·아니오인 값의 자리도 부름이 들면 부른 단위의 check 에 기댄다고 적는다(how call).
     오류 2: 언어 안내서가 곱셈, 나눗셈, 나머지, 음수를 적을 수 없다고 하지 않는다.
     오류 3: guide-ai.md 가 함수 파일과 결정표 파일의 꼴과 고르는 법을 적고, README 가 그 파일의 check 를 적는다.
     오류 4: since 를 적지 못하는 자리(조건, 머리, 칸, requires, always)의 나눗셈은 since 를 적으라고 하지 않는다.
(나) 14-1(결정 292): 거절이 있고 살피는 식이 둘 이상인 규칙의 글에 고칠 길을 적는다. 14-2(결정 293): 기능의 두 표의 머리 행을
     본다. 200-2(결정 294): requires 가 있는 함수의 부름도 since guard, I1 을 받는다. 200-7(결정 295): 리터럴은 살피는 식으로
     세지 않는다. 202-8, 202-2(결정 296).
(다) PR #200 의 남은 질문 3(결정표의 결과 칸의 글)과 4(부름을 인자째로 적는 글), PR #202 가 넘긴 글, PR #201 이 넘긴
     selftest 의 기다림.
(라) 결정 297: 예제 셋(택배 요금 70, 영화 관람료 71, 가위바위보 72). 결정 298(selftest 의 기다림)과 299(PR #200 의
     남은 질문 3, 4)는 C-58 의 지시(프로젝트 세션)가 정한 것이다.

출력째로 지키는 것은 적합성 사례 c58-* 이다. 고정 자료는 tests/fixtures/c58/ 에 있다.
"""
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, read
from tests.test_c57_review_fixes import check, messages, place, problems, text

GOETHE_LANG = conformance.GOETHE_LANG
REPO = os.path.dirname(GOETHE_LANG)
DOCS = os.path.join(GOETHE_LANG, "docs")
LANGUAGE = os.path.join(DOCS, "language")
PROPOSAL = os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C54 = os.path.join(FIXTURES, "c54")
C57 = os.path.join(FIXTURES, "c57")
C58 = os.path.join(FIXTURES, "c58")

# C-59(PR #205 의 남은 질문 3 의 답 (가), 결정 304): 결정표도 거절하므로 function-choice 가 결정표의 거절 칸을 안내한다.
# 예전의 글은 "거절은 식 하나로 가르는 함수에 두고 나머지를 거절 없는 결정표로 빼 부릅니다"였다(결정 292 의 1)
REFUSE_SPLIT = "거절은 결정표의 result 칸에 'refused <사유>' 로 적고 결정표의 머리줄에 refuses <사유> 를 적습니다"


def folder(test, name, *more):
    """c58/<name> 의 파일 모두와 more(경로)를 둔 사본."""
    src = os.path.join(C58, name)
    c = Copy(test, sorted(os.listdir(src)), src)
    for path in more:
        place(c, path)
    return c


def meter(test, *paths):
    """c57/calls 의 어휘 Meter 와 범위에 paths 의 파일들을 더한 사본."""
    c = Copy(test, ("meter.goethe", "meter.world"), os.path.join(C57, "calls"))
    for path in paths:
        place(c, path)
    return c


# ───────────────────────────── 오류 1: 결과가 열거나 예·아니오인 값의 부름 ─────────────────────────────

class EnumCallTest(unittest.TestCase):
    """부름이 든 값의 자리는 결과의 종류와 상관없이 부른 단위의 check 에 기댄다(결정 280 의 2). 고치기 전에는 결과가 열거나
    예·아니오이면 부른 값도 "결과 타입의 값입니다"(how kind)였다(평가의 재현: UseHalf)."""

    def checked(self, name):
        res = check(folder(self, "calls"), name, "grades.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        return res["places"]["checked"]

    def test_an_enum_result(self):
        self.assertEqual(self.checked("use_half.goethe"),
                         [{"branch": "gives", "line": 7, "how": "call", "calls": ["함수 LetterOf", "함수 Half"],
                           "type": "Letter"}])

    def test_a_yes_no_result(self):
        self.assertEqual(self.checked("use_pass.goethe"),
                         [{"branch": "gives", "line": 7, "how": "call", "calls": ["함수 IsPass", "함수 Half"],
                           "type": "yes or no"}])

    def test_a_decision(self):
        got = self.checked("pick_letter.goethe")
        self.assertEqual([c["how"] for c in got], ["call", "kind", "kind"])
        self.assertEqual(got[0]["calls"], ["함수 LetterOf", "함수 Half"])

    def test_a_value_without_a_call_is_still_kind(self):
        self.assertEqual({c["how"] for c in self.checked("letter_of.goethe")}, {"kind"})

    def test_the_text(self):
        out = text(folder(self, "calls"), "check", "use_half.goethe", "--world", "grades.world")
        self.assertIn("통과  gives 의 값: 부른 함수 LetterOf, 함수 Half 의 check 에 기댐 (결과 타입 Letter 의 값)", out)
        self.assertNotIn("결과 타입의 값입니다", out)

    def test_a_failing_callee_is_still_told(self):
        """부른 단위의 [2/3] 이 실패하면 지금처럼 callee-basis 이고 그 자리를 통과로 적지 않는다."""
        c = folder(self, "calls")
        c.edit("half.goethe", "  score divided by 2 rounded down to 1", "  score + 1")
        res = check(c, "use_half.goethe", "grades.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        self.assertEqual(res["places"]["checked"], [])


# ───────────────────────────── 오류 4: since 를 적지 못하는 자리의 나눗셈 ─────────────────────────────

class DivisorPlaceTest(unittest.TestCase):
    """since 를 적지 못하는 자리의 나눗셈은 since 근거가 없다고 하지 않고 고칠 길을 적는다. 판정은 그대로다(requires 는 근거가
    되지 않음, 196-10 (나)). 고치기 전에는 "나누는 수 m 이(가) 0 일 수 있는데 since 근거가 없습니다"였다."""

    GUIDE = ("나누는 수 m 이(가) 0 일 수 있습니다. {where} 에는 since 를 적지 못하므로, 나누는 수를 0 이 될 수 없는 타입의 "
             "입력으로 받거나 'larger of m and 1' 처럼 0 이 되지 않는 식으로 적습니다")

    def divisor(self, name, edit=None, values=None):
        c = folder(self, "divisor")
        if edit:
            c.edit(name, *edit)
        if values:
            c.edit("smalls.world", "  values Small: 0, 1, 4, 5, 9", values)
        return check(c, name, "smalls.world")

    def told(self, res, where, n):
        self.assertEqual(res["exit"], 1)
        self.assertEqual(codes(res), ["no-basis"] * n)
        for m in messages(res):
            self.assertTrue(m.endswith(self.GUIDE.format(where=where)), m)
            self.assertNotIn("since 근거가 없습니다", m)

    def test_a_branch_condition(self):
        self.told(self.divisor("f.goethe"), "함수의 when 갈래의 조건", 2)

    def test_a_decision_head(self):
        self.told(self.divisor("d.goethe"), "결정표의 머리 행의 식", 1)

    def test_a_decision_cell(self):
        res = self.divisor("d.goethe", ("| 3 | more than 0 | more than 0         |",
                                        "| 3 | more than 0 | more than (9 divided by m rounded down to 1) |"))
        self.assertIn("no-basis", codes(res))
        self.assertTrue(any(m.endswith(self.GUIDE.format(where="결정표의 칸")) for m in messages(res)), messages(res))

    def test_requires_and_always(self):
        """범위의 값에 0 이 있으면 [1/3] 이 열거한 입력에서 0 으로 나누는 것을 먼저 알리므로, 0 을 뺀 범위로 [2/3] 을 본다."""
        res = self.divisor("f.goethe", ("requires\n  m at least 1", "requires\n  (remainder of n by m) at most 9"),
                           "  values Small: 1, 4, 5, 9")
        self.assertTrue(any(m.endswith(self.GUIDE.format(where="함수의 requires")) for m in messages(res)), messages(res))
        res = self.divisor("f.goethe", ("always\n  none",
                                        "always\n  I1  (remainder of n by m) at most 9\n      requires checked"),
                           "  values Small: 1, 4, 5, 9")
        self.assertTrue(any(m.endswith(self.GUIDE.format(where="함수의 always 의 명제")) for m in messages(res)),
                        messages(res))

    def test_divided_by_in_a_branch_condition(self):
        """고정 자료의 조건은 나머지(remainder of)다. 나눗셈(divided by)도 같은 글이다(독립 검토가 찾은 시험의 빈자리)."""
        res = self.divisor("f.goethe", ("  when (remainder of n by m) equals 0: 1\n  when (remainder of n by m) more than 0: 2",
                                        "  when (n divided by m rounded down to 1) equals 0: 1\n"
                                        "  when (n divided by m rounded down to 1) more than 0: 2"))
        self.told(res, "함수의 when 갈래의 조건", 2)

    def test_a_decision_always(self):
        res = self.divisor("d.goethe", ("always\n  none",
                                        "always\n  I1  (remainder of n by m) at most 9\n      requires checked"),
                           "  values Small: 1, 4, 5, 9")
        self.assertTrue(any(m.endswith(self.GUIDE.format(where="결정표의 always 의 명제")) for m in messages(res)),
                        messages(res))

    def test_a_value_without_branches(self):
        """갈래 없는 gives 의 값에도 since guard 를 적지 못한다(그렇게 적으면 함수 파일을 읽지 못함). 그래서 그 자리도 고칠 길을
        적는다(독립 검토가 찾은 오류 4 의 빈자리)."""
        c = folder(self, "divisor")
        c.edit("smalls.world", "  values Small: 0, 1, 4, 5, 9", "  values Small: 1, 4, 5, 9")
        c.write("nb.goethe", "function NB(n: Small, m: Small) : Small         uses Smalls  grammar: 2\nunapproved\n\n"
                             "requires\n  none\ngives\n  n divided by m rounded down to 1\nalways\n  none\n")
        self.told(check(c, "nb.goethe", "smalls.world"), "함수의 갈래 없는 gives 의 값", 1)
        c.edit("nb.goethe", "n divided by m rounded down to 1", "n divided by m rounded down to 1 since guard")
        self.assertEqual(check(c, "nb.goethe", "smalls.world")["exit"], 2)

    def test_a_compound_divisor(self):
        """겹친 나누는 수는 원문의 꼴로 적고 고칠 길의 식에서는 괄호로 묶는다. 그 식대로 고치면 통과한다(독립 검토. 예전 글은
        '식' 이라 'larger of 식 and 1' 이었음)."""
        res = self.divisor("f.goethe", ("  when (remainder of n by m) equals 0: 1\n  when (remainder of n by m) more than 0: 2",
                                        "  when (remainder of n by (m - 1)) equals 0: 1\n"
                                        "  when (remainder of n by (m - 1)) more than 0: 2"),
                           "  values Small: 2, 4, 5, 9")
        self.assertTrue(any(m.endswith("나누는 수 m - 1 이(가) 0 일 수 있습니다. 함수의 when 갈래의 조건 에는 since 를 적지 "
                                       "못하므로, 나누는 수를 0 이 될 수 없는 타입의 입력으로 받거나 'larger of (m - 1) and 1' "
                                       "처럼 0 이 되지 않는 식으로 적습니다") for m in messages(res)), messages(res))
        c = folder(self, "divisor")
        c.edit("smalls.world", "  values Small: 0, 1, 4, 5, 9", "  values Small: 2, 4, 5, 9")
        c.edit("f.goethe", "(remainder of n by m) equals", "(remainder of n by (larger of (m - 1) and 1)) equals")
        c.edit("f.goethe", "(remainder of n by m) more", "(remainder of n by (larger of (m - 1) and 1)) more")
        self.assertEqual(check(c, "f.goethe", "smalls.world")["exit"], 0)

    def test_a_value_keeps_the_since_text(self):
        res = self.divisor("f.goethe", ("  when (remainder of n by m) more than 0: 2",
                                        "  when (remainder of n by m) more than 0: 9 divided by m rounded down to 1"))
        self.assertTrue(any(m.endswith("나누는 수 m 이(가) 0 일 수 있는데 since 근거가 없습니다") for m in messages(res)),
                        messages(res))

    def test_the_suggested_expression_passes(self):
        res = self.divisor("f.goethe", ("  when (remainder of n by m) equals 0: 1\n  when (remainder of n by m) more than 0: 2",
                                        "  when (remainder of n by (larger of m and 1)) equals 0: 1\n"
                                        "  when (remainder of n by (larger of m and 1)) more than 0: 2"))
        self.assertEqual((res["exit"], codes(res)), (0, []))


# ───────────────────────────── 14-1, #200-4: 선택 규칙의 글 ─────────────────────────────

class ChoiceTextTest(unittest.TestCase):
    """거절이 있는 함수의 function-choice 의 글에 고칠 길을 적는다(14-1 의 답 (다)와 (마), 결정 292). 판정은 그대로다. 부름은
    인자째로 적는다(PR #200 의 남은 질문 4). C-59(결정 304)부터 결정표도 거절하므로 그 길은 결정표의 거절 칸이고, 결정표의
    refuses, refused 는 받는다(decision-refuses 가 어긋남을 본다)."""

    def test_a_refusing_function(self):
        res = check(meter(self, os.path.join(C58, "choice", "refuse_two.goethe")), "refuse_two.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-choice"]))
        d = res["diagnostics"][0]
        self.assertEqual((d["params"]["form"], d["params"]["exprs"]), ("refuses", "m, n"))
        self.assertTrue(d["message"].endswith("결정표로 씁니다(결정 118, 134). " + REFUSE_SPLIT), d["message"])

    def test_a_function_without_refusal_has_no_form(self):
        res = check(meter(self, os.path.join(C57, "choice", "pair.goethe")), "pair.goethe")
        self.assertEqual(codes(res), ["function-choice"])
        self.assertNotIn("form", res["diagnostics"][0]["params"])
        self.assertNotIn("거절", messages(res)[0])

    def test_the_decision_texts(self):
        """C-59(결정 304): 결정표의 머리줄의 refuses 와 칸의 refused 를 받는다. 이 자료는 한쪽만 적어 decision-refuses(종료
        코드 1)다. 예전에는 둘 다 decision-form(종료 코드 2)이었다."""
        for name, piece in (("refuses.goethe", "결정표 Split: 머리줄이 refuses Empty 을(를) 적었는데 그 사유로 거절하는 행이 없습니다"),
                            ("refused_cell.goethe", "결정표 Split: 행 1 이(가) refused Empty 을(를) 내는데 머리줄의 refuses 에 그 사유가 없습니다")):
            with self.subTest(name=name):
                res = check(meter(self, os.path.join(C58, "decision", name)), name)
                self.assertEqual((res["exit"], codes(res)), (1, ["decision-refuses"]))
                self.assertIn(piece, messages(res)[0])

    def test_the_guidance_can_be_followed(self):
        """거절은 식 하나로 가르는 함수에 두고 나머지를 거절 없는 결정표로 빼 부르면 통과한다."""
        c = meter(self, os.path.join(C58, "decision", "refuses.goethe"))
        c.edit("refuses.goethe", ": Small, refuses Empty ", ": Small ")
        c.write("refuse_one.goethe", "function RefuseOne(n: Small, m: Small) : Small, refuses Empty   uses Meter  grammar: 2\n"
                "unapproved\n\nrequires\n  none\ngives\n  when m equals 0: refused Empty\n"
                "  when m more than 0: Split(n: n, m: m)\nalways\n  none\n")
        res = check(c, "refuse_one.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_calls_are_written_with_their_arguments(self):
        res = check(meter(self, os.path.join(C57, "choice", "is_big.goethe"),
                          os.path.join(C58, "choice", "two_calls.goethe")), "two_calls.goethe")
        self.assertEqual(codes(res), ["function-choice"])
        self.assertEqual(res["diagnostics"][0]["params"]["exprs"], "IsBig(n: n), IsBig(n: m)")
        self.assertIn("살피는 식은 IsBig(n: n), IsBig(n: m)(2개)", messages(res)[0])

    def test_compound_expressions_are_written_out(self):
        c = meter(self, os.path.join(C57, "choice", "pair.goethe"))
        c.edit("pair.goethe", "  when n more than 4: 2", "  when (remainder of n by 2) more than 4: 2")
        self.assertEqual(check(c, "pair.goethe")["diagnostics"][0]["params"]["exprs"], "n, m, remainder of n by 2")


# ───────────────────────────── 200-7: 리터럴은 살피는 식이 아님 ─────────────────────────────

class LiteralTest(unittest.TestCase):
    """정수 리터럴과 열거 값은 살피는 식으로 세지 않고, 비교의 왼쪽이 리터럴이면 오른쪽을 센다(200-7 의 답 (가), 결정 295).
    고치기 전에는 when 0 equals n 이 0, n 둘이라 function-choice 였다. yes, no 는 비교의 왼쪽에 적지 못한다(결정 161)."""

    def test_a_number_on_the_left(self):
        res = check(meter(self, os.path.join(C58, "choice", "zero_left.goethe")), "zero_left.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_an_enum_value_on_the_left(self):
        res = check(meter(self, os.path.join(C58, "choice", "mode_left.goethe")), "mode_left.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_other_side_is_still_counted(self):
        c = meter(self)
        c.write("mix.goethe", "function Mix(n: Small, m: Small) : Small     uses Meter  grammar: 2\nunapproved\n\nrequires\n"
                "  none\ngives\n  when 0 equals n: 0\n  when (n more than 0) and (4 at least m): 1\n"
                "  when (n more than 0) and (m more than 4): 2\nalways\n  none\n")
        res = check(c, "mix.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-choice"]))
        self.assertEqual(res["diagnostics"][0]["params"]["exprs"], "n, m")


# ───────────────────────────── 200-2: requires 와 since guard, I1 ─────────────────────────────

def halve(test, name, folder="c57/requires"):
    c = Copy(test, ("meter.goethe", "meter.world", "halve.goethe", "spread.goethe"), os.path.join(C54, "calls"))
    return place(c, os.path.join(FIXTURES, folder, name))


class RequiresListTest(unittest.TestCase):
    """기능에서 requires 가 있는 함수의 부름도 since guard, I1 처럼 guard 가 든 근거 목록을 받는다(200-2 의 답 (가), 결정 294.
    거절할 수 있는 함수의 결정 287 과 같음). 고치기 전에는 requires-since 의 꼴 guard-list(종료 코드 1)였다."""

    def test_accepted(self):
        res = check(halve(self, "halve_list.goethe"), "halve_list.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_reached_requires_is_still_found(self):
        """guard 가 requires 를 받치지 못하면(n 1 에서 Halve 의 requires 가 거짓) 목록이어도 탐색이 그 부름을 잡는다. 두 행 모두
        닿게 두어 공허함이 종료 코드를 대신 채우지 않게 한다."""
        c = halve(self, "halve_list.goethe")
        c.edit("halve_list.goethe", "| 1 | Set | (remainder of n by 2) equals 0       |",
               "| 1 | Set | n at most 4                          |")
        c.edit("halve_list.goethe", "| 2 | Set | not ((remainder of n by 2) equals 0) |",
               "| 2 | Set | not (n at most 4)                    |")
        res = check(c, "halve_list.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["negative-reached"]))
        self.assertIn("함수 Halve 을(를) requires 가 거짓인 입력 (n 1) 으로 불렀습니다", messages(res)[0])

    def test_other_orders_and_places(self):
        """근거의 차례(since I1, guard)와 자리(emits 칸)가 달라도 받는다."""
        c = halve(self, "halve_list.goethe")
        c.edit("halve_list.goethe", "since guard, I1", "since I1, guard")
        res = check(c, "halve_list.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        c = halve(self, "halve_list.goethe")
        c.edit("halve_list.goethe", "| gauge.level becomes Halve(n: n) since guard, I1 | Shown(value: 0) |",
               "| nothing | Shown(value: Halve(n: n) since guard, I1) |")
        c.edit("halve_list.goethe", "      expect: g1.level equals 2", "      expect: g1.level equals 0")
        res = check(c, "halve_list.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_since_a_statement_alone_is_still_refused(self):
        res = check(halve(self, "halve_statement.goethe"), "halve_statement.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["requires-since"]))

    def test_the_form_is_gone(self):
        from goethe_lang import registry
        self.assertNotIn("guard-list", registry.lookup("requires-since").forms)


# ───────────────────────────── #200-3: 결정표의 결과 칸 ─────────────────────────────

class YesNoCellTest(unittest.TestCase):
    """결과가 yes or no 인 결정표의 결과 칸에 yes, no 를 적은 오류의 글에 한 문장을 더했다(PR #200 의 남은 질문 3). C-59(PR #205
    의 남은 질문 2 의 답 (가), 결정 303)부터 그 칸의 yes, no 를 값으로 받는다(예전에는 expr-kind 셋, 종료 코드 2)."""

    def test_the_sentence(self):
        res = check(meter(self, os.path.join(C58, "decision", "yes_no.goethe")), "yes_no.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))


# ───────────────────────────── 14-2: 기능의 표의 머리 행 ─────────────────────────────

class HeadRowTest(unittest.TestCase):
    """새 꼴의 기능의 두 표는 머리 행의 열의 이름과 차례를 본다(14-2 의 답 (가), 결정 293). 틀리면 읽을 때의 오류(row-form,
    종료 코드 2)다. 고치기 전에는 머리 행을 읽지 않아 둘 다 통과했다."""

    def head(self, name, want):
        c = folder(self, "header", *[os.path.join(C54, "calls", n) for n in ("meter.goethe", "meter.world", "halve.goethe")])
        res = check(c, name, "lamp.world" if name == "swapped_head.goethe" else "meter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]))
        self.assertIn("정해진 머리 행 '%s' 과(와) 다릅니다" % want, messages(res)[0])
        return res

    def test_lifecycle(self):
        res = self.head("swapped_head.goethe", "| # | in | on | when | next | does | emits |")
        self.assertEqual(res["diagnostics"][0]["location"]["line"], 13)

    def test_reactions(self):
        self.head("reactions_head.goethe", "| # | on | when | does | emits |")

    def test_an_empty_cell_is_shown(self):
        """머리 행 끝의 빈 칸도 글에 보인다(독립 검토: 예전 글은 칸을 빈칸으로 이어 끝의 빈 칸이 보이지 않았음)."""
        c = folder(self, "header")
        lines = read(c.path("swapped_head.goethe")).split("\n")
        self.assertTrue(lines[12].lstrip().startswith("| # |"), lines[12])
        lines[12] = "  | # | in | on | when | next | does | emits | |"
        c.write("swapped_head.goethe", "\n".join(lines))
        res = check(c, "swapped_head.goethe", "lamp.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]))
        self.assertIn("머리 행 '| # | in | on | when | next | does | emits |  |' 이(가)", messages(res)[0])

    def test_the_example_passes(self):
        c = Copy(self, ("lamp.goethe", "lamp.world", "set_brightness.goethe"), os.path.join(EXAMPLES, "lamp"))
        self.assertEqual(check(c, "set_brightness.goethe", "lamp.world")["exit"], 0)


# ───────────────────────────── 오류 2, 3 과 문서 ─────────────────────────────

class LanguageGuideTest(unittest.TestCase):
    """오류 2: 언어 안내서의 여섯 곳이 검사기가 받는 곱셈(times), 나눗셈(divided by … rounded … to …), 나머지
    (remainder of … by …), 음수 리터럴을 없다고 하지 않는다. 14장은 '곱셈'을 기호 * 로 좁혔다. 6장 4절의 * 상자는 그대로다."""

    def setUp(self):
        self.ch6 = read(os.path.join(LANGUAGE, "06-conditions.md"))
        self.ch14 = read(os.path.join(LANGUAGE, "14-mistakes.md"))
        self.limits = read(os.path.join(LANGUAGE, "appendix-d-limits.md"))

    def test_the_old_claims_are_gone(self):
        for old in ("소수와 음수는 적을 수 없습니다", "곱셈과 나눗셈은 없습니다", "곱셈, 나눗셈은 없습니다",
                    "`or`, 곱셈, 나눗셈, 소수, 음수는 없습니다"):
            self.assertNotIn(old, self.ch6)
        self.assertNotIn("| `or`, 곱셈, 나눗셈, 소수, 음수 |", self.limits)
        self.assertNotIn("나눗셈이 없으므로", self.limits)
        self.assertNotIn("`or`, 기호, `if`, 곱셈 |", self.ch14)

    def test_the_new_text(self):
        self.assertIn("- 정수: `0`, `1`, `172800`, `-300`. 음수는 숫자에 `-`를 바로 붙여 적습니다.", self.ch6)
        self.assertIn("곱셈은 `<식> times <식>`, 나눗셈은 `<식> divided by <식> rounded <방향> to <단위>`, 나머지는 "
                      "`remainder of <식> by <식>`, 두 수 가운데 큰 쪽과 작은 쪽은 `larger of <식> and <식>`, `smaller of <식> and <식>`으로 "
                      "적습니다", self.ch6)
        self.assertIn("`or`, 소수, 기호 `*`와 `/`는 없습니다.", self.ch6)
        self.assertIn("`+`와 `-`끼리는 괄호 없이 이어 쓰지만, 그 밖의 연산을 다른 연산과 섞거나 셈을 비교와 함께 쓰면 괄호로 "
                      "묶습니다", self.ch6)
        self.assertIn("| `해석되지 않은 부분이 남음` | 곱셈의 `*` 같은 기호, 찾은 인스턴스에 바로 붙인 필드 |", self.ch14)
        self.assertIn("| 앞에 `either`가 없는 `or`, 소수, 기호 `*`와 `/` | | 식에 없습니다. 둘 가운데 적어도 하나(둘 다여도 참)는 `either … or`(6장 5절), "
                      "곱셈은 `times`", self.limits)

    def test_what_the_text_says_is_what_the_checker_does(self):
        """글이 적은 꼴을 검사기가 받고, 없다고 적은 기호와 소수는 받지 않는다(5장의 램프 어휘 위에서)."""
        c = Copy(self, ("lamp.goethe", "lamp.world", "set_brightness.goethe"), os.path.join(EXAMPLES, "lamp"))
        src = read(c.path("set_brightness.goethe"))
        old = "  I1  for every dimmer in dimmers: dimmer.state equals Off exactly when dimmer.level equals 0\n"
        self.assertIn(old, src)

        def with_always(cond):
            c.write("s.goethe", src.replace(old, "  I1  for every dimmer in dimmers: %s\n" % cond))
            return check(c, "s.goethe", "lamp.world")

        for cond in ("(dimmer.level times 2) at most 200", "(dimmer.level divided by 25 rounded down to 1) at most 4",
                     "(remainder of dimmer.level by 25) equals 0", "dimmer.level at least -1",
                     "(dimmer.level + 25 - 25) at most 100"):
            with self.subTest(cond=cond):
                self.assertEqual(with_always(cond)["exit"], 0)
        # 괄호의 규칙(독립 검토): + 와 - 끼리만 괄호 없이 잇고, 셈을 비교와 함께 쓰거나 다른 연산과 섞으면 괄호가 필요하다
        for cond in ("(dimmer.level * 2) at most 200", "dimmer.level at least 0.5", "dimmer.level + 25 at most 125",
                     "(dimmer.level times 2 + 1) at most 201"):
            with self.subTest(cond=cond):
                self.assertEqual(with_always(cond)["exit"], 2)


class GuideAiTest(unittest.TestCase):
    """오류 3: guide-ai.md 4절이 함수 파일과 결정표 파일의 꼴과 규칙(고르는 법, 거절, 예·아니오 결과, since, 부름)을 적고,
    10절은 4절을 가리킨다. README 의 명령 표와 '지금 되지 않는 것' 이 그 파일의 check 를 적는다."""

    def setUp(self):
        self.ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.four = self.ai[self.ai.index("## 4. 기능 파일의 형식"):self.ai.index("## 5. 조건식의 문법")]
        self.ten = self.ai[self.ai.index("## 10. 지금 지원하지 않는 것"):self.ai.index("## 11. 참고할 파일")]

    def test_section_four(self):
        for piece in ("function <이름>(<입력>: <타입>, …) : <결과 타입>, refuses <사유>     uses <어휘 이름>  grammar: 2",
                      "decision <이름>(<입력>: <타입>, …) : <결과 타입>, refuses <사유>     uses <어휘 이름>  grammar: 2",
                      "  | # | <살펴볼 식> | <살펴볼 식> | result           |",
                      "(`function-choice`)", "(`decision-choice`)", "견줄 대상을 왼쪽에 둔다",
                      "`0 equals n`은 `n`을 센다",
                      # C-59(결정 303, 304): 결정표도 거절하고, 예·아니오 결과에 yes, no 를 그대로 적는다
                      "결정표의 `result` 칸 `refused <사유>`로 적는다(결정 304)",
                      "결정표의 `result` 칸에는 `yes`나 `no`를 그대로 적거나 조건",
                      "`larger of <식> and 1`", "기능과 함수와 결정표는 같은 폴더에서 같은 어휘를 쓰는 함수와 결정표를",
                      "`since guard, I1`", "(`| # | in | on | when | next | does | emits |`, `| # | on | when | does | emits |`. "
                      "다르면 `row-form`)"):
            with self.subTest(piece=piece[:40]):
                self.assertIn(piece, self.four)

    def test_section_ten_points_to_four(self):
        self.assertIn("함수 파일과 결정표 파일(4절)은 `monitor`를 받지 않고", self.ten)     # C-54 마가 다른 명령을 받게 했다
        self.assertNotIn("절 `requires`·`gives`·`always`", self.ten)

    def test_the_readme(self):
        readme = read(os.path.join(GOETHE_LANG, "README.md"))
        self.assertIn("함수 파일과 결정표 파일(`check <함수>`, `check <결정표>`)에는", readme)
        self.assertIn("- **함수 파일과 결정표 파일은 `monitor`를 받지 않습니다.**", readme)     # C-54 마


class ProposalTest(unittest.TestCase):
    """14-1 의 답(결정 292)과 200-7 의 답(결정 295)을 제안 문서 7절에 적고, PR #202 가 넘긴 design.md 와
    project-session.md 의 낡은 이유를 고쳤다."""

    def test_section_seven(self):
        text = read(PROPOSAL)
        seven = text[text.index("## 7. decision: 결정표"):text.index("## 8. feature")]
        for piece in ("견줄 대상을 왼쪽에 둡니다(결정 292)", "`0 equals n`은 `n`. 결정 295",
                      # C-59(결정 304)가 결정 292 의 1 을 대체했다
                      "나머지를 거절 없는 결정표로 빼 부르라던 결정 292의 1은 결정 304가 대체했습니다"):
            self.assertIn(piece, seven)

    def test_the_old_reason_is_gone(self):
        for path in (os.path.join(DOCS, "design.md"), os.path.join(DOCS, "work", "project-session.md")):
            with self.subTest(path=os.path.basename(path)):
                body = read(path)
                self.assertNotIn("그 칸은 `G`와 `not G`의 짝이기 때문이다.", body)
                self.assertIn("그 칸은 명제를 적는 자리가 아니기 때문이다(결정 120.", body)


class DecisionsTest(unittest.TestCase):
    """결정 292~299, 대체 관계(199 → 259, 285 의 2 → 294, 284 의 2 → 295), 예제의 README 와 자판기의 범위의 주석."""

    def test_the_decisions(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in range(292, 300):
            with self.subTest(n=n):
                self.assertIn('<a id="d%d"></a>\n#### %d. ' % (n, n), text)
                self.assertIn("| [%d](#d%d) | " % (n, n), text)
        self.assertIn("272~320", text.split("\n")[17])      # C-59 가 300~310 을, C-54 마가 311 을, 바가 312~317 을, C-61 이 318~320 을 더했다
        section = text[text.index('<a id="d292"></a>'):text.index('<a id="d300"></a>')]
        self.assertEqual(section.count("누가: 사용자가 직접 정했다"), 6)
        self.assertEqual(section.count("누가: C-58의 지시(프로젝트 세션)"), 2)
        self.assertIn("2는 [결정 259](#d259)로 대체되었다(C-58이 적음)", text)
        self.assertIn("2026-12-21에 [결정 294](#d294)가 2를 대체했다", text)
        self.assertIn("2026-12-21에 [결정 295](#d295)가 2를 리터럴에서 좁혔다", text)

    def test_the_examples_readme_and_the_vend_world(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertNotIn("I1이 `Idle`에서 요구하는 0). 초안이며 소유자가 확인한다.", readme)
        self.assertIn("소유자가 2026-12-21에 그대로 확인했다([결정 296](../../decisions.md#d296))", readme)
        self.assertIn("## 평가 반복 14바퀴의 결정표와 기능(C-58)", readme)
        world = read(os.path.join(EXAMPLES, "vend", "vend.world"))
        self.assertIn("소유자가 2026-12-21 에 그대로 확인했다", world)


# ───────────────────────────── 결정 297: 예제 셋 ─────────────────────────────

class ExamplesTest(unittest.TestCase):
    """예제 70, 71, 72 가 원고가 적은 수로 통과한다(출력째로는 c58-example-*)."""

    CASES = (("parcel", "parcel_fee.goethe", "열거한 입력 18가지가 저마다 행 하나에 맞습니다 (행 6개)"),
             ("parcel", "take_parcel.goethe", "도달 가능한 상태 114개, 전이 2052개를 모두 확인했습니다"),
             ("cinema", "ticket.goethe", "열거한 입력 16가지가 저마다 행 하나에 맞습니다 (행 6개)"),
             ("game", "judge.goethe", "열거한 입력 9가지가 저마다 행 하나에 맞습니다 (행 7개)"))

    def test_the_counts(self):
        for d, f, want in self.CASES:
            with self.subTest(file=f):
                src = os.path.join(EXAMPLES, d)
                c = Copy(self, sorted(os.listdir(src)), src)
                res = check(c, f, d + ".world")
                self.assertEqual(res["exit"], 0)
                self.assertIn(want, text(c, "check", f, "--world", d + ".world"))


# ───────────────────────────── 결정 298: selftest 의 기다림 ─────────────────────────────

class SelftestWaitTest(unittest.TestCase):
    """PR #201 이 넘긴 것: 브라우저 selftest 의 쪽의 기다림은 30분이고, check.sh 의 그 검사는 60분까지 기다린다."""

    def test_the_wait(self):
        src = read(os.path.join(REPO, "goethe-playground", "tools", "selftest_browser.py"))
        self.assertIn('page.wait_for_function("document.documentElement.dataset.selftest", timeout=30 * 60 * 1000, '
                      'polling=1000)', src)
        self.assertNotIn("timeout=15 * 60 * 1000", src)
        self.assertIn('func="selftest", cost=150, min_timeout=60)', read(os.path.join(REPO, "scripts", "check.py")))


if __name__ == "__main__":
    unittest.main()
