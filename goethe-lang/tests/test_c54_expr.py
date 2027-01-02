# -*- coding: utf-8 -*-
"""2단계의 라. 식과 조건(C-54 라, 제안 문서 17.3 의 라와 할 일 7).

  cd goethe-lang
  python3 -m unittest tests.test_c54_expr

- either … or 와 괄호 규칙(10절, 결정 117, 부록의 cond): 'either <묶음> or <묶음>' 을 조건 자리에서 받는다. 묶음은 괄호로
  묶은 조건, not, 부름이다(부록의 atom). 정확히 두 항을 잇고, 다른 조건과 잇거나 not, whenever, exactly when 의 항으로 쓰려면
  괄호로 묶는다. either 없는 or 는 지금처럼 '해석되지 않은 부분이 남음'이다. 옛 꼴(Parser)은 그대로다.
- 결정 260의 1: 결과 타입이 yes or no 인 부름(어휘의 정의, 함수, 결정표)에 equals yes, equals no 를 붙인 조건을 받는다.
  쪽을 바꾼 꼴, is not yes·no, 예·아니오 값끼리의 견주기, 예·아니오의 상수를 조건으로 쓴 것은 결정 260의 3 대로 지금처럼
  오류다. 맨 부름은 바부터 오류다(결정 260의 2. tests/test_c54_switch.py).
- 결정 262: 읽는 자리에서 엔티티 타입의 필드를 한 겹 거치는 경로(booking.room.taken)를 읽는다. 가장 좁게 두었다: 두 겹과
  어휘의 정의의 본문(결정 103)은 지금처럼 unknown-field(꼴 path)이고, 갱신의 대상(효과의 대상)은 지금처럼 오류다.
  examples 의 expect 는 C-59(PR #205 의 남은 질문 5, 결정 305)부터 한 겹을 읽는다(예전에는 오류). 목록의 항목이 범위에 없는 인스턴스를 가리키면 unknown-instance 다.
- 5-3 의 (가): count of 는 더하고 빼고 견줄 때(between 을 포함) 리터럴처럼 상대의 단위를 받는다. 담는 자리, times,
  divided by, remainder of, larger of, smaller of 에서는 지금처럼 단위 없는 수다.

출력째로 지키는 것은 적합성 사례 c54-expr-* 이다. 고정 자료는 tests/fixtures/c54/expr/ 에 있다.
"""
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, errors
from tests.test_c54_decision import check as dc_check, dc, grid

from goethe_lang import registry, syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402

FIX = os.path.join(conformance.HERE, os.pardir, "fixtures")
EXPR = os.path.join(FIX, "c54", "expr")
LODGE = ("lodge.goethe", "lodge.world")
FB = "for every booking in bookings: "


def lodge(test, name):
    """어휘 Lodge 와 범위 lodge 와 기능 name 의 사본. PathTarget 의 어휘에는 효과의 대상이 한 겹인 사건 Tallied 가 더 있다(어느
    기능이든 그 어휘를 읽으면 오류라 따로 둔다. 결정 403, C-73)."""
    c = Copy(test, LODGE + (name,), EXPR)
    if name == "path_target.goethe":
        with open(os.path.join(EXPR, "tally", "lodge.goethe"), encoding="utf-8") as fh:
            c.write("lodge.goethe", fh.read())
    return c


def run(test, name, edit=None):
    c = lodge(test, name)
    if edit:
        c.edit(name, *edit)
    return c.check(name, "--world", "lodge.world")


def with_statement(test, stmt, name="hold.goethe"):
    """기능 name 의 always 끝에 문장 I9 를 더해 돌린다."""
    return run(test, name, ("\nwithin\n", f"  I9  {stmt}\n      requires checked\n\nwithin\n"))


def passes(test, res):
    test.assertEqual(codes(res), [], res["diagnostics"])
    test.assertEqual(res["exit"], 0, res["diagnostics"])


def messages(res):
    return {d["location"].get("statement") or d["location"].get("line"): d["message"] for d in errors(res)}


def parse(text, grammar=2):
    return syntax.parse_expr(text, [], grammar=grammar)


def reason(text, grammar=2):
    try:
        parse(text, grammar)
    except GoetheError as err:
        d = err.diagnostics[0]
        return str(d.params.get("reason")), d.params.get("pos")
    return None


def part(key, **kw):
    return str(registry.part("expr-syntax", key, **kw))


A, B, C = "(a equals 1)", "(b equals 2)", "(c equals 3)"


class EitherParseTest(unittest.TestCase):
    """10절의 괄호 규칙과 부록의 cond: either 의 두 항은 묶음(괄호, not, 부름)이고 정확히 둘이다."""

    def test_the_form(self):
        self.assertEqual(parse(f"either {A} or {B}")[0], "or")
        self.assertEqual(parse(f"either not {A} or f(x: a)")[0], "or")
        self.assertEqual(parse("either f(x: a) or g(y: b)")[0], "or")
        self.assertEqual(parse(f"either (either {A} or {B}) or {C}")[0], "or")
        self.assertEqual(parse(f"for every x in xs: either {A} or {B}")[0], "forall")

    def test_with_parentheses_it_mixes(self):
        for text in (f"{C} and (either {A} or {B})", f"(either {A} or {B}) and {C}", f"not (either {A} or {B})",
                     f"whenever (either {A} or {B}): {C}", f"whenever {C}: (either {A} or {B})",
                     f"(either {A} or {B}) exactly when {C}", f"{C} exactly when (either {A} or {B})"):
            with self.subTest(text=text):
                self.assertIsNone(reason(text))

    def test_operands_are_groups(self):
        got = reason("either a equals 1 or b equals 2")
        self.assertEqual(got, (part("either-atom"), 4))
        self.assertEqual(reason(f"either {A} or b equals 2")[0], part("either-atom"))

    def test_mixing_needs_parentheses(self):
        for text in (f"either {A} or {B} or {C}", f"either {A} or {B} and {C}", f"either {A} and {B} or {C}",
                     f"{C} and either {A} or {B}", f"not either {A} or {B}", f"whenever either {A} or {B}: {C}",
                     f"whenever {C}: either {A} or {B}", f"either {A} or {B} exactly when {C}",
                     f"{C} exactly when either {A} or {B}"):
            with self.subTest(text=text):
                self.assertEqual(reason(text)[0], part("either-mix"))

    def test_either_as_a_term(self):
        self.assertEqual(reason("a equals either (b) or (c)")[0], part("either-form"))
        self.assertNotIn("not-yet", registry.lookup("expr-syntax").parts)

    def test_or_without_either(self):
        """either 없는 or 는 C-113(평가 반복 60바퀴)부터 either 를 쓰라는 글이다. 예전에는 '해석되지 않은 부분이 남음'이었다. 판정은 그대로다."""
        for text in ("a equals 1 or b equals 2", f"{A} or {B}"):
            with self.subTest(text=text):
                self.assertEqual(reason(text)[0], part("either-form"))

    def test_either_and_or_as_names(self):
        for text in ("either.credit at most 3", "either equals 1", "or.credit at most 3",
                     "for every either in xs: (either.credit at most 3) and (or.credit at most 3)"):
            with self.subTest(text=text):
                self.assertIsNone(reason(text))

    def test_a_bound_name_either(self):
        """이름이 either 인 묶은 변수나 매개변수가 있어도 'either <묶음> or <묶음>' 은 either … or 다(독립 검토의 발견. 고치기
        전에는 그 자리에서 이 꼴을 호출로 읽어 바로 이 꼴로 쓰라는 either-form 을 냈다)."""
        text = "for every either in xs: either (either.credit at most 3) or (either equals 1)"
        self.assertEqual(parse(text)[0], "forall")
        self.assertEqual(syntax.parse_expr(f"either (either at least 1) or {B}", [], grammar=2, bound=("either",))[0],
                         "or")
        passes(self, with_statement(self, "for every either in bookings: either (either.paid equals 0) or "
                                          "(not (either.paid equals 0))"))
        c = grid(self).write("pick.goethe", "function Pick(either: Small, k: Small) : Small     uses Grid  grammar: 2\n"
                                            "unapproved\n\nrequires\n  either (either at least 1) or (k equals 0)\n"
                                            "gives\n  k\nalways\n  none\n")
        res = dc_check(c, "pick.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_a_call_named_either(self):
        """either( 뒤에 '<이름>:' 이 오면 호출이다(괄호로 묶은 조건은 '<이름>:' 으로 시작하지 못함)."""
        self.assertEqual(parse("either(x: a) at most 3")[0], "cmp")

    def test_the_old_form_is_as_before(self):
        self.assertIsNotNone(reason(f"either {A} or {B}", grammar=1))
        self.assertIsNotNone(reason(f"{A} or {B}", grammar=1))


class EitherTest(unittest.TestCase):
    """either … or 를 읽는 자리(문장, when 칸, 정의의 본문, sum of 의 where)와 판정."""

    def test_the_fixtures_pass(self):
        for name in ("hold.goethe", "either_ok.goethe"):
            with self.subTest(name=name):
                passes(self, run(self, name))

    def test_the_paren_rule(self):
        res = run(self, "either_paren.goethe")
        self.assertEqual(res["exit"], 2)
        got = messages(res)
        want = {"I1": "either-atom", "I2": "either-mix", "I3": "either-mix", "I4": "either-mix", "I5": "either-mix",
                "I6": "either-mix", "I7": "either-form", "I8": "either-form", "I9": "either-form", "I10": "either-mix"}
        self.assertEqual(sorted(got), sorted(want))
        for sid, key in want.items():
            with self.subTest(statement=sid):
                self.assertIn(f"({part(key)})", got[sid])
        self.assertEqual(set(codes(res)), {"expr-syntax"})

    def test_either_is_evaluated(self):
        """두 항이 모두 거짓이면 거짓이다(b1 을 맡고 값을 치른 뒤)."""
        res = with_statement(self, FB + "either (booking.paid equals 0) or (booking.state equals Open)")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertIn("invariant-broken", codes(res))
        passes(self, with_statement(self, FB + "either (booking.paid equals 0) or (booking.state equals Held)"))

    def test_the_terms_are_conditions(self):
        """두 항의 종류를 본다(조건 자리). 수와 맨 예·아니오 값은 조건이 아니다."""
        for stmt, why in (("either (booking.paid) or (booking.paid equals 0)", "booking.paid 은(는) 조건이 아닙니다"),
                          ("either (booking.room.taken) or (booking.paid equals 0)",
                           "booking.room.taken 은(는) 예·아니오 값이라 그대로 조건이 되지 않습니다"),
                          ("either (yes) or (booking.paid equals 0)", "yes 은(는) 조건이 아닙니다")):
            with self.subTest(stmt=stmt):
                res = with_statement(self, FB + stmt)
                self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]))
                self.assertIn(why, errors(res)[0]["message"])

    def test_a_when_cell(self):
        """표의 when 칸: G 와 not G 의 짝으로 쓴 either … or(독립 검토가 위치마다의 시험이 없다고 한 것)."""
        g = "either (free(room: room of booking.room) equals yes) or (booking.paid more than 0)"
        c = lodge(self, "hold.goethe")
        c.edit("hold.goethe", "| free(room: room of booking.room) equals yes |", f"| {g} |")
        c.edit("hold.goethe", "| free(room: room of booking.room) equals no  |", f"| not ({g}) |")
        passes(self, c.check("hold.goethe", "--world", "lodge.world"))

    def test_a_function_branch(self):
        """함수의 when 갈래: 겹치지 않고 덮으면 통과하고, 겹치면 지금처럼 function-overlap 이다."""
        g = "either (n at most 2) or (n at least 7)"
        fn = ("function Band(n: Small) : Small     uses Grid  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n"
              "  when {a}: 0\n  when {b}: 1\nalways\n  none\n")
        c = grid(self).write("band.goethe", fn.format(a=g, b=f"not ({g})"))
        res = dc_check(c, "band.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])
        c.write("band.goethe", fn.format(a=g, b="n at least 2"))
        res = dc_check(c, "band.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["function-overlap"]), res["diagnostics"])

    def test_a_decision_head(self):
        """결정표의 머리에 둔 either … or 는 조건의 머리라 칸에 yes, no, any 를 적는다."""
        c = grid(self)
        dc(c, "band.goethe", "decision Band(n: Small, l: Level) : Small",
           ["| # | either (n at most 2) or (n at least 7) | l | result |", "| 1 | yes | any | 0 |",
            "| 2 | no | Low | 1 |", "| 3 | no | Mid | 2 |", "| 4 | no | High | 3 |"])
        res = dc_check(c, "band.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_a_define_result(self):
        c = lodge(self, "hold.goethe")
        c.append("lodge.goethe", "\ndefine bad(booking) : Won\n  is either (booking.paid equals 0) or "
                                 "(booking.nights equals 0)\n")
        res = c.check("hold.goethe", "--world", "lodge.world")
        self.assertEqual(codes(res), ["define-result"])


class YesNoCallTest(unittest.TestCase):
    """결정 260의 1: 결과 타입이 yes or no 인 부름에 equals yes, equals no 를 붙인 조건."""

    def test_the_fixture_passes(self):
        """hold.goethe: when 칸, always 문장, examples 의 expect."""
        passes(self, run(self, "hold.goethe"))

    def test_it_is_evaluated(self):
        """held(booking: …) equals no 는 Held 가 아닐 때만, equals yes 는 Held 일 때만 참이다."""
        res = with_statement(self, FB + "(held(booking: booking) equals no) exactly when (booking.state equals Held)")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        passes(self, with_statement(self, FB + "(held(booking: booking) equals no) exactly when "
                                               "(booking.state equals Open)"))
        passes(self, with_statement(self, FB + "(held(booking: booking) equals yes) exactly when "
                                               "(booking.state equals Held)"))

    def test_an_example_expect(self):
        res = run(self, "hold.goethe", ("expect: held(booking: b2) equals no", "expect: held(booking: b2) equals yes"))
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertIn("example-conflict", [d["code"] for d in res["diagnostics"]])

    def test_the_other_forms_stay_errors(self):
        """결정 260의 3: 쪽을 바꾼 꼴과 is not(yesno-call), 예·아니오 값끼리(yesno), 상수(condition)는 지금처럼 오류다.
        부름을 수와 견주는 것(compare)도 지금처럼 오류다."""
        res = run(self, "yesno_call_errors.goethe")
        self.assertEqual(res["exit"], 2)
        got = messages(res)
        call = ("예·아니오를 내는 부름은 yes 나 no 와는 '<부름> equals yes' 나 '<부름> equals no' 로만 견줍니다(결정 260). "
                "부름끼리는 equals 와 is not 으로 견줍니다(결정 275)")
        path = "예·아니오 값은 '<경로> equals yes' 나 '<경로> equals no' 로만 견줍니다(결정 161)"
        want = {"I1": call, "I2": call, "I3": call, "I4": path, "I5": path, "I6": path,
                "I7": "yes 은(는) 조건이 아닙니다", "I8": "no 은(는) 조건이 아닙니다", "I9": "held(…)"}
        self.assertEqual(sorted(got), sorted(want))
        for sid, text in want.items():
            with self.subTest(statement=sid):
                self.assertIn(text, got[sid])
        # 조건에 붙인 equals yes 는 읽을 때(식의 해석)의 오류다
        res = with_statement(self, FB + "(booking.paid equals 0) equals yes")
        self.assertEqual(codes(res), ["expr-kind"])
        self.assertIn("equals 와 is not 이 견주는 항이 아닙니다", errors(res)[0]["message"])

    def test_a_function_call(self):
        """함수의 부름도 같다(제안 문서 부록의 덧붙임: 예·아니오 값은 입력, 함수나 결정표의 부름)."""
        c = Copy(self, ("grades.goethe", "grades.world", "half.goethe", "is_pass.goethe", "use_pass.goethe"),
                 os.path.join(FIX, "c58", "calls"))
        for cmp in ("equals yes", "equals no"):
            with self.subTest(cmp=cmp):
                c.write("use_pass.goethe", "function UsePass(score: Score) : yes or no    uses Grades  grammar: 2\n"
                        "unapproved\n\nrequires\n  none\ngives\n"
                        f"  IsPass(score: Half(score: score)) {cmp}\nalways\n  none\n")
                res = c.check("use_pass.goethe", "--world", "grades.world")
                self.assertEqual(codes(res), [], res["diagnostics"])
        c.write("use_pass.goethe", "function UsePass(score: Score) : yes or no    uses Grades  grammar: 2\n"
                "unapproved\n\nrequires\n  none\ngives\n  IsPass(score: Half(score: score)) is not yes\nalways\n  none\n")
        self.assertEqual(codes(c.check("use_pass.goethe", "--world", "grades.world")), ["expr-kind"])

    def test_a_decision_call(self):
        """결정표의 부름도 같다. 결과 타입이 yes or no 인 결정표를 부르는 함수의 갈래."""
        c = grid(self)
        dc(c, "is_big.goethe", "decision IsBig(n: Small, l: Level) : yes or no",
           ["| # | n | l | result |", "| 1 | at most 4 | any | n equals 4 |", "| 2 | more than 4 | Low | n at least 7 |",
            "| 3 | more than 4 | Mid | n at least 6 |", "| 4 | more than 4 | High | n at least 5 |"])
        self.assertEqual(codes(dc_check(c, "is_big.goethe")), [])
        fn = ("function UseBig(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\nrequires\n  none\n"
              "gives\n  when IsBig(n: n, l: l) equals yes: 1\n  when IsBig(n: n, l: l) {b}: 0\nalways\n  none\n")
        c.write("use_big.goethe", fn.format(b="equals no"))
        res = dc_check(c, "use_big.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])
        c.write("use_big.goethe", fn.format(b="is not yes"))
        self.assertIn("expr-kind", codes(dc_check(c, "use_big.goethe")))

    def test_a_decision_head(self):
        """부름을 머리에 둔 열: 칸의 equals yes, equals no 는 받는다. 칸의 yes, no 는 C-59(PR #205 의 남은 질문 1 의 답 (A),
        결정 302)부터 equals yes, equals no 로 읽어 받는다(예전에는 decision-form)."""
        c = grid(self).write("big.goethe", "function Big(n: Small) : yes or no     uses Grid  grammar: 2\nunapproved\n\n"
                                           "requires\n  none\ngives\n  n at least 5\nalways\n  none\n")
        rows = ["| 3 | any | Mid | 2 |", "| 4 | any | High | 3 |"]
        dc(c, "callhead.goethe", "decision CallHead(n: Small, l: Level) : Small",
           ["| # | Big(n: n) | l | result |", "| 1 | equals yes | Low | 1 |", "| 2 | equals no | Low | 0 |"] + rows)
        res = dc_check(c, "callhead.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])
        dc(c, "callhead.goethe", "decision CallHead(n: Small, l: Level) : Small",
           ["| # | Big(n: n) | l | result |", "| 1 | yes | Low | 1 |", "| 2 | no | Low | 0 |"] + rows)
        res = dc_check(c, "callhead.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])


class PathTest(unittest.TestCase):
    """결정 262: 읽는 자리에서 엔티티 타입의 필드를 한 겹 거치는 경로."""

    def test_the_fixture_passes(self):
        """hold.goethe: when 칸(booking.room.rate), does 의 값, always, sum of. 정의에는 room of booking.room 을 넘긴다."""
        passes(self, run(self, "hold.goethe"))

    def test_the_value_is_read(self):
        res = with_statement(self, FB + "booking.room.rate equals 800")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        passes(self, with_statement(self, FB + "booking.room.rate at least 800"))
        passes(self, with_statement(self, "b2.room.taken equals yes"))

    def test_the_value_follows_the_state(self):
        """참조가 가리키는 인스턴스의 바뀌는 필드는 그 상태의 값이다(서랍의 total 은 CreditAdded 의 효과로 바뀜)."""
        c = Copy(self, ("shop_step.goethe", "shop_step.world"), os.path.join(FIX, "c37"))
        till = os.path.join(FIX, "c49", "path", "till_step.goethe")
        with open(till, encoding="utf-8") as fh:
            c.write("till_step.goethe", fh.read())
        res = c.check("till_step.goethe", "--world", "shop_step.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])
        c.edit("till_step.goethe", "machine.drawer.total at most 3000", "machine.drawer.total equals 0")
        res = c.check("till_step.goethe", "--world", "shop_step.world")
        self.assertEqual(res["exit"], 1, res["diagnostics"])

    def test_two_steps_stay_an_error(self):
        """가장 좁게 한 겹만 읽는다. 두 겹은 지금처럼 unknown-field(꼴 path)이고 둘째 겹을 알린다."""
        res = run(self, "path_deep.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-field"]))
        d = errors(res)[0]
        self.assertEqual(d["params"], {"name": "open", "form": "path", "path": "booking.room.wing", "entity": "Wing",
                                       "lookup": "wing"})

    def test_the_route_of_the_message_passes(self):
        """두 겹의 글이 알리는 길(정의에 wing of booking.room.wing 을 넘김)은 한 겹을 읽으므로 통과한다."""
        c = lodge(self, "path_deep.goethe")
        c.append("lodge.goethe", "\ndefine opened(wing) : yes or no\n  is wing.open equals yes\n")
        c.edit("path_deep.goethe", "(booking.room.wing.open equals yes)",
               "(opened(wing: wing of booking.room.wing) equals yes)")
        res = c.check("path_deep.goethe", "--world", "lodge.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_an_example_expect_stays_an_error(self):
        """C-59(PR #205 의 남은 질문 5, 결정 305)부터 expect 도 한 겹을 읽어 통과한다(이름은 옛 것을 남겼다. 예전에는
        example-expect, 종료 코드 2). 두 겹은 지금처럼 오류다(tests/test_c59_review_fixes 의 ExpectPathTest)."""
        res = run(self, "path_expect.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), errors(res))

    def test_an_update_target_stays_an_error(self):
        """갱신의 대상(쓰는 자리)은 결정 262 가 다루지 않는다. 효과의 대상 booking.room.wing 은 지금처럼 오류다."""
        res = run(self, "path_target.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-field"]))
        self.assertEqual(errors(res)[0]["params"]["path"], "booking.room")

    def test_the_key_of_an_update_target_stays_an_error(self):
        """갱신의 대상 안의 조회의 열쇠(wing of booking.room.wing)도 대상의 일부라 가장 좁게 지금처럼 오류다."""
        c = lodge(self, "path_target.goethe")
        c.edit("lodge.goethe", "  effect: booking.room.wing.tally increases by 1",
               "  effect: wing of booking.room.wing tally increases by 1")
        res = c.check("path_target.goethe", "--world", "lodge.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-field"]))
        self.assertEqual(errors(res)[0]["params"]["path"], "booking.room")

    def test_an_effect_value_reads_the_path(self):
        """효과의 값은 읽는 자리라 한 겹을 읽는다. room of booking.room owed 가 booking.room.rate(r1 은 800)씩 늘어 넷째에
        Won 의 한계 3000 을 넘는다(그 값을 읽었다는 증거)."""
        c = lodge(self, "path_target.goethe")
        c.edit("lodge.goethe", "  rate  : Won\n", "  rate  : Won\n  owed  : Won (changes)\n")
        c.edit("lodge.goethe", "  effect: booking.room.wing.tally increases by 1",
               "  effect: room of booking.room owed increases by booking.room.rate")
        c.edit("path_target.goethe", "\n  state    : ", "\n  state    : Room.owed, ")
        res = c.check("path_target.goethe", "--world", "lodge.world")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertNotIn("unknown-field", codes(res))
        self.assertIn("Room(r1).owed 의 값 3200", " ".join(d["message"] for d in res["diagnostics"]))

    def test_a_define_body_stays_an_error(self):
        """어휘의 정의는 인자로 받은 개체의 필드만 읽으므로(결정 103) 정의의 본문의 한 겹은 지금처럼 unknown-field(꼴 path)
        이고, 글은 그 엔티티를 받는 정의를 두는 길을 알린다(독립 검토의 발견. 결정 262 의 2 의 가장 좁은 꼴)."""
        c = lodge(self, "hold.goethe")
        c.append("lodge.goethe", "\ndefine vacant(booking) : yes or no\n  is booking.room.taken equals no\n")
        c.edit("hold.goethe", "\nwithin\n", "\n  I9  for every booking in bookings: vacant(booking: booking) equals yes\n"
                                            "      requires checked\n\nwithin\n")
        res = c.check("hold.goethe", "--world", "lodge.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-field"]), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual((d["params"]["form"], d["params"]["path"]), ("path", "booking.room"))
        self.assertIn("어휘에 Room 을(를) 받는 정의를 두고 room of booking.room 를 그 인자로 넘겨 읽습니다", d["message"])

    def test_a_list_item_reference(self):
        """목록의 항목의 참조 필드를 거치는 한 겹(l.product.price). 범위에 없는 인스턴스를 가리키면 범위의 그 줄의
        unknown-stock 이다(독립 검토의 발견, 결정 416. 범위를 읽을 때 목록의 항목의 참조는 보지 않음. 처음에는 KeyError 로 멈췄다)."""
        names = ("stall.goethe", "stall.world", "missing.world", "pick.goethe")
        c = Copy(self, names, os.path.join(EXPR, "items"))
        passes(self, c.check("pick.goethe", "--world", "stall.world"))
        res = c.check("pick.goethe", "--world", "missing.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-stock"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["message"], "범위 missing 의 Order o1 이(가) 범위에 없는 Product zz 을(를) 가리킵니다. "
                                                    "l.product 이(가) 그 이름으로 찾습니다")

    def test_a_missing_field_behind_a_reference(self):
        """참조 필드 뒤의 없는 필드는 가리키는 엔티티에서 찾다 '알 수 없는 필드' 로 끝난다. 고치기 전에는 한 겹 경로가
        아예 읽히지 않아 'booking.room 의 값은 Room 의 인스턴스 이름이라 …' 의 꼴 path 안내를 냈다(판정은 같음)."""
        for stmt, name in ((FB + "booking.room.zzz equals 0", "zzz"), (FB + "booking.paid.zzz equals 0", "zzz")):
            with self.subTest(stmt=stmt):
                res = with_statement(self, stmt)
                self.assertEqual(codes(res), ["unknown-field"])
                self.assertEqual(errors(res)[0]["message"], f"알 수 없는 필드: {name}")


class CountTest(unittest.TestCase):
    """5-3 의 (가): count of 는 더하고 빼고 견줄 때 리터럴처럼 상대의 단위를 받는다."""

    def test_the_fixture_passes(self):
        """hold.goethe 의 I7(견줌)과 I8(뺌)."""
        passes(self, run(self, "hold.goethe"))

    def test_add_subtract_compare(self):
        for stmt in ("booking.nights at most (count of Extend(booking))",
                     "(count of Extend(booking)) at least booking.nights",
                     "((count of Extend(booking)) - booking.nights) at least 0",
                     "(booking.nights + (count of Hold(booking))) at least 0",
                     "((count of Extend(booking)) + (count of Hold(booking)) + booking.nights) at least 0",
                     "(((count of Extend(booking)) + 1) - booking.nights) at least 0",
                     "booking.nights between 0 and (count of Extend(booking)) inclusive",
                     "booking.paid at least ((count of Pay(booking)) - (count of Pay(booking)))"):
            with self.subTest(stmt=stmt):
                res = with_statement(self, FB + stmt)
                self.assertNotIn("unit-mismatch", codes(res), res["diagnostics"])
                self.assertNotEqual(res["exit"], 2, res["diagnostics"])

    def test_other_places_are_as_before(self):
        """담는 자리와 times, divided by, larger of, smaller of, remainder of 에서는 지금처럼 단위 없는 수다."""
        for stmt in ("(larger of (count of Extend(booking)) and booking.nights) at most 3",
                     "(smaller of (count of Extend(booking)) and booking.nights) at most 3",
                     "((count of Extend(booking)) times 1) at most booking.nights",
                     "(remainder of booking.nights by 2) at most ((count of Extend(booking)) times 1)",
                     "(remainder of (count of Extend(booking)) by booking.nights) at most 3",
                     "booking.nights at most (sum of (count of Extend(b)) for b in bookings)"):
            with self.subTest(stmt=stmt):
                res = with_statement(self, FB + stmt)
                self.assertEqual(codes(res), ["unit-mismatch"], res["diagnostics"])
        # 단위 없는 수로 나누면 몫은 nights 라 nights 와 더한다(count of 가 nights 를 받는다면 몫은 단위가 없어 어긋남)
        res = with_statement(self, FB + "((booking.nights divided by ((count of Extend(booking)) + 1) rounded down to 1) "
                                        "+ booking.nights) at most 6")
        self.assertNotIn("unit-mismatch", codes(res), res["diagnostics"])
        res = run(self, "hold.goethe", ("booking.nights increases by 1 since guard",
                                        "booking.nights becomes count of Extend(booking) "))
        self.assertEqual(codes(res), ["unit-mismatch"], res["diagnostics"])


if __name__ == "__main__":
    unittest.main()
