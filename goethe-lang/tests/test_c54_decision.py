# -*- coding: utf-8 -*-
"""2단계의 나. 결정표(C-54 나, 제안 문서 7절과 17.3).

  cd goethe-lang
  python3 -m unittest tests.test_c54_decision

- 결정표 파일(머리줄 'decision <이름>(<입력>: <타입>, …) : <결과 타입>     uses <어휘>  grammar: 2')을 check 가 읽는다.
  행마다 칸의 조건을 모두 이은 조건 하나와 result 하나로 펼친다(8절 "핵심 꼴로 펼치기"). 판정은 함수와 같다.
- 선택 규칙: 식 하나만 살피고 행이 다섯 이하인 결정표는 오류다(결정 118, 134).
- 칸은 '<비교> <항>', 'is one of …', 값 하나, any, 그리고 결정표의 칸에 한해 'between A and B inclusive'(3-2 의 (가))다. 머리가
  조건이면 칸은 yes, no, any 다(2-2 의 (가)).
- 소유자의 답(사용자가 2026-12-19 에 정함): 범위에 values 줄이 없는 예·아니오와 이름 붙은 열거 타입의 입력은 선언된 전체로
  연다(196-3). 넓은 타입에서 since guard 의 조건이 단순한 비교이면 그것으로 입력의 구간을 좁혀 구간으로 확인한다(196-9).
  거절할 수 있는 함수의 부름은 since 로 거절 갈래에 닿지 않음을 보이면 받는다(196-1).

출력째로 지키는 것은 적합성 사례 c54-decision-*, c54-wide-*, c54-refusing-*, c54-example-shipping, c54-example-discount 이다.
고정 자료는 tests/fixtures/c54/decision/, wide/, calls/ 에, 예시는 docs/proposals/goethe-2-examples/shop/ 에 있다.
"""
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, errors

from goethe_lang import function, ledger, syntax  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
SHOP = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples", "shop")
C54 = os.path.join(conformance.HERE, os.pardir, "fixtures", "c54")


def grid(test, *names):
    return Copy(test, ("grid.goethe", "grid.world") + names, os.path.join(C54, "decision"))


def wide(test, *names):
    return Copy(test, ("wide.goethe", "wide.world") + names, os.path.join(C54, "wide"))


def meter(test, *names):
    return Copy(test, ("meter.goethe", "meter.world", "spread.goethe") + names, os.path.join(C54, "calls"))


DC = """{head}     uses Grid  grammar: 2
unapproved

table
{table}
always
  {always}
"""


def dc(c, name, head, table, always="none"):
    """사본 c 에 어휘 Grid 를 쓰는 결정표 파일 name 을 둔다. table 은 표의 줄의 목록이다."""
    return c.write(name, DC.format(head=head, always=always, table="\n".join("  " + t for t in table)))


FEE_HEAD = "decision Fee(n: Small, l: Level) : Small"


def check(c, name, world="grid.world"):
    return c.check(name, "--world", world)


def where(res, section):
    return [p for p in res[section]["problems"]]


class ExamplesTest(unittest.TestCase):
    """2절의 Shipping 과 7절의 할인을 레코드 없이 옮긴 결정표가 check 를 통과한다(17.3 의 나의 완료 조건)."""

    def run_example(self, name):
        c = Copy(self, ("shop.goethe", "shop.world", name), SHOP)      # 예시 폴더에 장부를 남기지 않는다(C-60)
        return c.check(name, "--world", "shop.world")

    def test_shipping_passes(self):
        res = self.run_example("shipping.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(res["function"], "Shipping")

    def test_discount_passes(self):
        res = self.run_example("discount.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(res["decision"], "Discount")
        # Amount 의 values 7개 × CouponKind 의 선언된 전체 3개(values 줄이 없음, 196-3)
        self.assertEqual(res["rows"]["inputs"], 21)
        self.assertEqual(res["rows"]["declared"], [{"input": "kind", "type": "CouponKind",
                                                    "values": ["NoCoupon", "Rate", "Fixed"]}])
        self.assertEqual(res["evidence"]["statements"], ["I1"])     # 결정 316(C-60). 예전에는 evidence 가 None 이었다

    def test_shipping_as_single_expression_table_is_an_error(self):
        """같은 규칙을 식 하나만 살피는 결정표로 쓰면 오류다(결정 118)."""
        c = Copy(self, ("shop.goethe", "shop.world"), SHOP)
        with open(os.path.join(C54, "decision", "shipping_table.goethe"), encoding="utf-8") as fh:
            c.write("shipping_table.goethe", fh.read())
        res = check(c, "shipping_table.goethe", "shop.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-choice"]))
        self.assertIn("net 하나", errors(res)[0]["message"])


class ChoiceTest(unittest.TestCase):
    """선택 규칙(결정 118, 134). 살피는 식은 any 가 아닌 칸이 있는 머리의 식이다."""

    def test_six_rows_on_one_expression_pass(self):
        res = check(grid(self, "tiers.goethe"), "tiers.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(res["rows"]["branches"], 6)

    def test_five_rows_on_one_expression_fail(self):
        c = grid(self)
        dc(c, "five.goethe", "decision Five(n: Small) : Small",
           ["| # | n | result |", "| 1 | 0 | 0 |", "| 2 | 1 | 1 |", "| 3 | 2 | 1 |", "| 4 | 3 | 2 |",
            "| 5 | at least 4 | 3 |"])
        self.assertEqual(codes(check(c, "five.goethe")), ["decision-choice"])

    def test_a_column_of_any_is_not_examined(self):
        c = grid(self)
        dc(c, "lazy.goethe", FEE_HEAD,
           ["| # | l | n | result |", "| 1 | any | less than 5 | 0 |", "| 2 | any | at least 5 | 1 |"])
        res = check(c, "lazy.goethe")
        self.assertEqual(codes(res), ["decision-choice"])
        self.assertIn("n 하나", errors(res)[0]["message"])

    def test_two_expressions_with_few_rows_pass(self):
        res = check(grid(self, "fee.goethe"), "fee.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_same_expression_twice_is_one(self):
        """세는 것은 열이 아니라 식이다. 같은 식을 두 열에 적어도(괄호로 감싼 것도 같은 식) 살피는 식은 하나다(독립 검토
        semantics-1)."""
        c = grid(self)
        for second in ("n", "(n)"):
            with self.subTest(second=second):
                dc(c, "twice.goethe", "decision Twice(n: Small) : Small",
                   [f"| # | n | {second} | result |", "| 1 | less than 5 | any | 0 |",
                    "| 2 | at least 5 | less than 7 | 1 |", "| 3 | at least 5 | at least 7 | 2 |"])
                res = check(c, "twice.goethe")
                self.assertEqual(codes(res), ["decision-choice"])
                self.assertIn("n 하나", errors(res)[0]["message"])

    def test_named_arguments_in_another_order_are_one_expression(self):
        """인자의 차례만 다른 부름은 같은 식이다(독립 검토의 재확인 SEM-5. 인자를 매개변수 차례로 놓는 일은 선택 규칙보다
        뒤에 돌아, 예전에는 두 식으로 셌다)."""
        c = grid(self, "fee.goethe")
        for second in ("Fee(n: n, l: l)", "Fee(l: l, n: n)"):
            with self.subTest(second=second):
                dc(c, "twice.goethe", "decision Twice(n: Small, l: Level) : Small",
                   [f"| # | Fee(n: n, l: l) | {second} | result |", "| 1 | less than 5 | any | 0 |",
                    "| 2 | at least 5 | less than 7 | 1 |", "| 3 | at least 5 | at least 7 | 2 |"])
                res = check(c, "twice.goethe")
                self.assertEqual(codes(res), ["decision-choice"])
                self.assertIn("Fee(n: n, l: l) 하나", errors(res)[0]["message"])


class RowsTest(unittest.TestCase):
    """[1/3] 행: 열거한 입력마다 맞는 행이 정확히 하나다(7절, 결정 107). 공허한 행은 오류다(발견 19)."""

    def test_fee_passes_over_declared_levels(self):
        res = check(grid(self, "fee.goethe"), "fee.goethe")
        self.assertEqual(res["rows"]["inputs"], 18)     # Small 의 values 6개 × Level 의 선언된 전체 3개
        self.assertEqual([d["input"] for d in res["rows"]["declared"]], ["l"])

    def test_overlap_gap_vacuous(self):
        for name, code, row in (("fee_overlap.goethe", "decision-overlap", "2"), ("fee_gap.goethe", "decision-gap", None),
                                ("fee_vacuous.goethe", "decision-vacuous", "3")):
            with self.subTest(name=name):
                res = check(grid(self, name), name)
                self.assertEqual((res["exit"], codes(res)), (1, [code]))
                self.assertEqual(errors(res)[0]["location"]["row"], row)

    def test_condition_head_with_yes_no_any(self):
        """머리에 조건을 두고 칸에 yes, no, any 를 적는다(평가 반복 2바퀴의 설계 변경 2-2 의 (가))."""
        res = check(grid(self, "bonus.goethe"), "bonus.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(res["rows"]["inputs"], 12)     # Small 6개 × Flag 의 선언된 전체 2개

    def test_condition_head_takes_only_yes_no_any(self):
        c = grid(self)
        dc(c, "bad.goethe", "decision Bad(n: Small, f: Flag) : Small",
           ["| # | n more than 4 | f | result |", "| 1 | at least 1 | yes | 2 |", "| 2 | no | any | 0 |",
            "| 3 | yes | no | 1 |"])
        res = check(c, "bad.goethe")
        self.assertEqual(codes(res), ["decision-form"])
        self.assertIn("yes, no, any", errors(res)[0]["message"])

    def test_always_is_checked_on_enumerated_inputs(self):
        c = grid(self, "fee.goethe").edit("fee.goethe", "result at most n", "result at most 1")
        res = check(c, "fee.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-always"]))

    def test_value_cells_and_is_one_of(self):
        c = grid(self)
        dc(c, "kinds.goethe", FEE_HEAD,
           ["| # | l | n | result |", "| 1 | is one of Low, Mid | any | 0 |", "| 2 | High | equals 0 | 0 |",
            "| 3 | High | is not 0 | n - 1 since guard |"])
        res = check(c, "kinds.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))


class BetweenTest(unittest.TestCase):
    """결정표의 칸에 한해 between A and B inclusive 를 받는다(3-2 의 (가)). 표의 when 칸, 함수의 when 갈래, define 에서는 지금처럼
    오류다(결정 120, 137). C-59(결정 300)부터 2단계 꼴의 표의 when 칸과 함수의 when 갈래도 받아, 오류로 남는 것은 define 과
    결정표의 머리 행이다(test_other_places_still_refuse_between 은 옛 이름을 그대로 둔다)."""

    def test_decision_cell_takes_between(self):
        res = check(grid(self, "tiers.goethe"), "tiers.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_head_condition_does_not_take_between(self):
        c = grid(self)
        dc(c, "head.goethe", "decision Head(n: Small, f: Flag) : Small",
           ["| # | n between 1 and 4 inclusive | f | result |", "| 1 | yes | any | 1 |", "| 2 | no | yes | 0 |",
            "| 3 | no | no | 0 |"])
        res = check(c, "head.goethe")
        self.assertEqual(codes(res), ["construct-place"])
        # 머리의 식을 두고 between 을 그 열의 칸으로 옮기라고 알린다(독립 검토 semantics-3)
        self.assertEqual(errors(res)[0]["params"].get("form"), "decision-head")
        self.assertIn("그 열의 칸에 적습니다", errors(res)[0]["message"])

    def test_result_cell_does_not_take_propositions(self):
        """결과가 예·아니오인 결정표의 result 칸은 조건으로 읽지만 명제의 구문(whenever, exactly when, between … inclusive)은
        받지 않는다(결정 120. 독립 검토 semantics-2)."""
        c = grid(self)
        for value in ("n between 1 and 3 inclusive", "whenever n at least 2: n at least 1",
                      "n at least 1 exactly when n at least 2"):
            with self.subTest(value=value):
                dc(c, "low.goethe", "decision Small2(n: Small, l: Level) : yes or no",
                   ["| # | n | l | result |", f"| 1 | less than 5 | any | {value} |", "| 2 | at least 5 | Low | yes |",
                    "| 3 | at least 5 | Mid | no |", "| 4 | at least 5 | High | no |"])
                res = check(c, "low.goethe")
                self.assertEqual(codes(res), ["construct-place"])
                self.assertIn("결정표 Small2 의 행 1 의 result 칸", errors(res)[0]["message"])

    def test_other_places_still_refuse_between(self):
        """C-59(15-1 의 답 (가), 결정 300)부터 기능 표의 when 칸과 함수의 when 갈래는 between 을 받는다. 어휘의 정의는
        지금처럼 construct-place 다(예전에는 셋 다 construct-place 였다)."""
        c = grid(self, "show_fee.goethe")
        c.edit("show_fee.goethe", "| 1 | Set | any |", "| 1 | Set | n between 1 and 4 inclusive |")
        self.assertNotIn("construct-place", codes(check(c, "show_fee.goethe")))
        c = grid(self)
        c.write("when.goethe", """function When(n: Small) : Small     uses Grid  grammar: 2
unapproved

requires
  none
gives
  when n between 0 and 4 inclusive: 0
  when n at least 5: 1
always
  none
""")
        self.assertEqual((check(c, "when.goethe")["exit"], codes(check(c, "when.goethe"))), (0, []))
        c = grid(self, "show_fee.goethe").append("grid.goethe", "\ndefine low(gauge: Gauge) : yes or no\n"
                                                                "  is gauge.level between 0 and 4 inclusive\n")
        self.assertIn("construct-place", codes(check(c, "show_fee.goethe")))


class FormTest(unittest.TestCase):
    """읽기의 오류(decision-form)."""

    def bad(self, text, piece_words):
        c = grid(self).write("bad.goethe", text)
        res = check(c, "bad.goethe")
        self.assertEqual((res["exit"], codes(res)[:1]), (2, ["decision-form"]), errors(res))
        self.assertIn(piece_words, errors(res)[0]["message"])

    def test_header(self):
        # C-59(PR #205 의 남은 질문 3, 결정 304): 결정표도 머리줄에 refuses <사유> 를 적는다. 사유가 없거나 둘이면 머리줄의 꼴이 틀렸다
        for tail in (", refuses ", ", refuses Empty, refuses Other "):
            self.bad("decision Fee(n: Small) : Small" + tail + "    uses Grid  grammar: 2\nunapproved\n\ntable\n"
                     "  | # | n | result |\n  | 1 | any | 0 |\nalways\n  none\n", "[, refuses <사유>]")
        self.bad("decision Fee(n: Small) : Small     uses Grid\nunapproved\n\ntable\n  | # | n | result |\n"
                 "  | 1 | any | 0 |\nalways\n  none\n", "grammar: 2")
        self.bad("decision Fee(n) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n  | # | n | result |\n"
                 "  | 1 | any | 0 |\nalways\n  none\n", "타입이 없습니다")

    def test_sections(self):
        head = "decision Fee(n: Small) : Small     uses Grid  grammar: 2\nunapproved\n\n"
        rows = "table\n" + "".join(f"  | {i} | {i} | 0 |\n" for i in range(1, 7)).replace("| 1 | 1 |", "| 1 | 0 |")
        self.bad(head + "requires\n  none\n" + rows + "always\n  none\n", "결정표의 절은 table, always")
        self.bad(head + rows, "절 always 이(가) 없습니다")
        self.bad(head + "always\n  none\n" + rows, "차례")
        # 2단계의 마(C-54 마)부터 examples 는 적지 않아도 되는 마지막 절이다. 예전에는 "아직 받지 않습니다"였다
        self.bad(head + "examples\n  none\n" + rows + "always\n  none\n", "차례")

    def test_table_lines(self):
        def table(*lines):
            return ("decision Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                    + "".join("  " + x + "\n" for x in lines) + "always\n  none\n")
        self.bad(table("| n | l | result |", "| 1 | any | any | 0 |"), "머리 행")
        self.bad(table("| # | n | l | result |", "| 1 | any | 0 |"), "칸이 3개")
        self.bad(table("| # | n | l | result |", "| 1 | any | any | 0 |", "| 1 | any | any | 0 |"), "두 번")
        self.bad(table("| # | n | l | result |", "| a | any | any | 0 |"), "정수가 아닙니다")
        self.bad(table("| # | n | l | result |", "| 1 |  | any | 0 |"), "비었습니다")
        self.bad(table("| # | n | l | result |", "| 1 | any | Low | 0 |", "n at least 0"), "'|' 로 시작")
        self.bad(table("| # | n | l | result |"), "행이 없습니다")
        self.bad(table("| # | n | l | result |", "| 1 | m | any | 0 |"), "값만 쓴 칸")
        # C-59(결정 304): 결과 칸의 거절은 'refused <사유>' 이다. 사유가 없으면 꼴이 틀렸다(예전에는 결정표는 거절하지 못한다고 알렸다)
        self.bad(table("| # | n | l | result |", "| 1 | any | any | refused |"), "거절은 'refused <사유>' 로 적고")

    def test_since(self):
        def rows(r1, r2="0"):
            return ("decision Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                    "  | # | n | l | result |\n"
                    f"  | 1 | less than 5 | any | {r1} |\n  | 2 | at least 5 | is one of Low, Mid, High | {r2} |\n"
                    "always\n  none\n")
        self.bad(rows("n - 1 since I1"), "guard 와, 그 값이 부르는")
        self.bad(rows("(n since guard) - 1"), "맨 끝에 하나만")
        c = grid(self)
        dc(c, "any.goethe", FEE_HEAD, ["| # | l | n | result |", "| 1 | any | any | n - 0 since guard |",
                                       "| 2 | Low | at least 1 | 0 |"])
        self.assertIn("decision-form", codes(check(c, "any.goethe")))

    def test_cells_are_reported_as_written(self):
        """해석하지 못한 칸은 칸에 적은 글로 알리고, 칸의 since 는 머리의 since 와 같은 글이다(독립 검토 RD-4. 예전에는
        머리를 괄호로 두른 글과 '괄호가 필요함'을 적었다)."""
        def row(cell):
            return ("decision Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                    "  | # | n | l | result |\n"
                    f"  | 1 | {cell} | any | 0 |\n  | 2 | at least 5 | any | 1 |\nalways\n  none\n")
        self.bad(row("less than 5 since guard"), "since 는 result 칸에만 적습니다(칸)")
        self.bad(row("at least 0 and n at most 4"), "행 1 의 칸 'at least 0 and n at most 4': 칸은")
        for cell in ("at least 0 and at most 4", "less than 2 or at least 7", "between 1 and 3 inclusive and n at most 4"):
            with self.subTest(cell=cell):   # 이은 칸에는 '괄호가 필요함' 을 싣지 않는다(재확인의 재확인 N1)
                self.bad(row(cell), f"행 1 의 칸 {cell!r}: 칸은")

    def test_cells_keep_the_parser_reason(self):
        """해석하지 못한 칸은 칸에 적은 글과 함께 해석기가 댄 까닭을 싣는다. 머리 행과 result 칸이 그 까닭을 싣는 것과
        같다(독립 검토의 재확인 SEM-1. RD-4 를 고친 뒤 칸에서만 까닭이 빠졌다)."""
        def row(cell):
            return ("decision Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                    "  | # | n | l | result |\n"
                    f"  | 1 | {cell} | any | 0 |\n  | 2 | at least 5 | any | 1 |\nalways\n  none\n")
        for cell, why in (("less than 1.5", "정수가 아닌 수 1.5"), ("less than n divided by 2", "'rounded' 가 필요함"),
                          ("is one of Low, 1", "is one of 의 값은 모두 이름이거나"),
                          ("less than 5-1", "양쪽을 띄운 뺄셈"), ("less than >= 5", "기호 '>='"),
                          ("less than 5)", "해석되지 않은 부분이 남음")):
            with self.subTest(cell=cell):
                self.bad(row(cell), f"행 1 의 칸 {cell!r} 을(를) 해석하지 못했습니다(")
                self.bad(row(cell), why)

    def test_yes_no_under_a_call_head(self):
        """부름을 머리에 둔 열은 값의 열이라 칸의 yes, no 는 equals yes, equals no 다. C-59(PR #205 의 남은 질문 1 의 답 (A),
        결정 302)부터 그 칸에 yes, no 를 적는 꼴도 받는다. 예전에는 decision-form(조각 call-cell, 종료 코드 2)이었다(C-54 나의
        남은 질문, 199-5)."""
        c = grid(self).write("big.goethe", "function Big(n: Small) : yes or no     uses Grid  grammar: 2\nunapproved\n\n"
                                           "requires\n  none\ngives\n  n at least 5\nalways\n  none\n")
        dc(c, "callhead.goethe", "decision CallHead(n: Small, l: Level) : Small",
           ["| # | Big(n: n) | l | result |", "| 1 | yes | Low | 1 |", "| 2 | no | Low | 0 |", "| 3 | any | Mid | 2 |",
            "| 4 | any | High | 3 |"])
        res = check(c, "callhead.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), errors(res))
        # 같은 부름을 두 열의 머리에 적어도 받는다
        dc(c, "dup.goethe", "decision Dup(n: Small, l: Level) : Small",
           ["| # | Big(n: n) | Big(n: n) | l | result |", "| 1 | yes | yes | Low | 1 |", "| 2 | no | no | Low | 0 |",
            "| 3 | any | any | Mid | 2 |", "| 4 | any | any | High | 3 |"])
        self.assertEqual(check(c, "dup.goethe")["exit"], 0)

    def test_yes_no_under_a_call_head_keeps_the_call_errors(self):
        """부름인 머리 아래의 yes, no 는 부름을 풀고 머리를 확인한 뒤에 본다. 알 수 없는 이름, 어휘의 정의의 부름,
        예·아니오를 내지 않는 부름은 equals yes 로 적었을 때와 같은 진단이다(독립 검토의 재확인 SEM-2. RD-2 를 고친 뒤
        머리가 부름의 꼴이기만 하면 그 글을 내어 진짜 탓을 가렸다)."""
        c = grid(self).write("tier.goethe", "function Tier(n: Small) : Small     uses Grid  grammar: 2\nunapproved\n\n"
                                            "requires\n  none\ngives\n  n\nalways\n  none\n")
        c.append("grid.goethe", "\ndefine high : yes or no\n  is 1 at least 0\n")
        for head in ("Nope(n: n)", "Tier(n: n)", "high"):
            got = []
            for cells in (("yes", "no"), ("equals yes", "equals no")):
                dc(c, "callhead.goethe", "decision CallHead(n: Small, l: Level) : Small",
                   [f"| # | {head} | l | result |", f"| 1 | {cells[0]} | Low | 1 |", f"| 2 | {cells[1]} | Low | 0 |",
                    "| 3 | any | Mid | 2 |", "| 4 | any | High | 3 |"])
                res = check(c, "callhead.goethe")
                got.append((res["exit"], codes(res)[:1]))
            with self.subTest(head=head):
                self.assertEqual(got[0], got[1])
                self.assertNotEqual(got[0][1], ["decision-form"])

    def test_head_row_errors_name_the_head_row(self):
        """머리 행의 오류는 머리 행의 줄을 가리킨다(독립 검토 RD-1. 예전에는 table 의 줄이었다)."""
        c = grid(self).write("x.goethe", """decision HeadState(n: Small, l: Level) : Small     uses Grid  grammar: 2
unapproved

-- note
table

  | # | l    | g1.level    | result |
  | 1 | Low  | any         | 0      |
  | 2 | Mid  | less than 5 | 0      |
  | 3 | Mid  | at least 5  | 2      |
  | 4 | High | any         | n      |
always
  none
""")
        res = check(c, "x.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-reads"]))
        self.assertEqual(errors(res)[0]["location"]["line"], 7)

    def test_monitor_refuses_decision_files(self):
        """2단계의 마(C-54 마)부터 questions, audit, test 는 결정표를 받는다(tests/test_c54_tools.py). monitor 만 받지 않는다."""
        c = grid(self, "fee.goethe")
        res = c.run("monitor", "fee.goethe", c.path("x.log"))
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-form"]))
        self.assertEqual(errors(res)[0]["params"]["form"], "command")


class CallsTest(unittest.TestCase):
    """기능과 함수가 결정표를 부른다(17.3 의 5의 결정 부르기). 결정표는 상태를 읽거나 기능을 부르지 못하고 재귀가 없다."""

    def test_feature_calls_decisions(self):
        c = grid(self, "fee.goethe", "tiers.goethe", "show_fee.goethe")
        res = check(c, "show_fee.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        vocab, feat, world = syntax.load(c.path("show_fee.goethe"), c.path("grid.world"))
        self.assertEqual([os.path.basename(p) for p in ledger.called_files(vocab)], ["fee.goethe", "tiers.goethe"])

    def test_function_calls_a_decision(self):
        res = check(grid(self, "fee.goethe", "use_fee.goethe"), "use_fee.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_decision_calls_a_function_and_a_decision(self):
        c = grid(self, "fee.goethe", "tiers.goethe")
        dc(c, "pair.goethe", "decision Pair(n: Small, l: Level) : Small",
           ["| # | l | n | result |", "| 1 | Low | any | Tier(n: n) |", "| 2 | Mid | any | Fee(n: n, l: High) |",
            "| 3 | High | at least 0 | 0 |"])
        self.assertEqual(check(c, "pair.goethe")["exit"], 0)

    def test_cycle_through_a_decision(self):
        c = grid(self)
        dc(c, "ping.goethe", "decision Ping(n: Small, l: Level) : Small",
           ["| # | l | n | result |", "| 1 | Low | any | Pong(n: n) |", "| 2 | Mid | any | 0 |",
            "| 3 | High | at least 0 | 0 |"])
        c.write("pong.goethe", """function Pong(n: Small) : Small     uses Grid  grammar: 2
unapproved

requires
  none
gives
  Ping(n: n, l: Low)
always
  none
""")
        res = check(c, "ping.goethe")
        self.assertEqual(codes(res), ["decision-form"])
        self.assertIn("Ping → Pong → Ping", errors(res)[0]["message"])

    def test_decision_reads_no_state(self):
        c = grid(self)
        dc(c, "peek.goethe", FEE_HEAD, ["| # | l | n | result |", "| 1 | Low | any | g1.level |",
                                        "| 2 | Mid | any | 0 |", "| 3 | High | at least 0 | 0 |"])
        self.assertEqual(codes(check(c, "peek.goethe")), ["decision-reads"])

    def test_define_cannot_call_a_decision(self):
        c = grid(self, "fee.goethe", "show_fee.goethe").append(
            "grid.goethe", "\ndefine cheap(gauge: Gauge) : yes or no\n  is Fee(n: gauge.level, l: Low) equals 0\n")
        self.assertIn("unknown-define", codes(check(c, "show_fee.goethe")))

    def test_argument_without_basis(self):
        c = grid(self, "fee.goethe", "tiers.goethe", "show_fee.goethe").edit(
            "show_fee.goethe", "Fee(n: n, l: Mid)", "Fee(n: n + 1, l: Mid)")
        res = check(c, "show_fee.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertIn("no-basis", [p["code"] for p in res["closure"]["problems"]])

    def test_requires_function_in_a_result_needs_since_guard(self):
        c = grid(self).write("halve.goethe", """function Halve(n: Small) : Small     uses Grid  grammar: 2
unapproved

requires
  n at least 2
gives
  n - 2
always
  none
""")
        dc(c, "use.goethe", FEE_HEAD, ["| # | l | n | result |", "| 1 | Low | at least 2 | Halve(n: n) |",
                                       "| 2 | Low | less than 2 | 0 |", "| 3 | is one of Mid, High | any | 0 |"])
        res = check(c, "use.goethe")
        self.assertEqual([p["params"].get("form") for p in res["places"]["problems"] if p["code"] == "requires-since"],
                         ["decision-guard"])
        # 이 Halve 는 제 check 의 담는 자리와 근거가 실패하므로(n - 2 가 선언된 전체에서 -2~7) 부르는 결정표도 그것을 알린다
        # (13-3 의 답 (가), 결정 280, C-57). 제 check 가 통과하는 Halve 로 바꾸면 since guard 하나로 통과한다
        self.assertEqual([p["code"] for p in res["places"]["problems"]], ["requires-since", "callee-basis"])
        c.edit("halve.goethe", "gives\n  n - 2\n", "gives\n  when n at least 2: (n - 2) since guard\n")
        c.edit("use.goethe", "Halve(n: n) |", "Halve(n: n) since guard |")
        self.assertEqual(check(c, "use.goethe")["exit"], 0)


class ValuesTest(unittest.TestCase):
    """범위에 values 줄이 없는 예·아니오와 이름 붙은 열거 타입의 입력은 선언된 전체로 연다(196-3 의 답. 결정표와 함수 둘 다).
    수 타입은 그대로 values 줄이 있어야 한다(결정 108)."""

    def branches(self):
        return Copy(self, ("shapes.goethe", "shapes.world", "no_level.world", "pick.goethe", "flip.goethe", "raw.goethe"),
                    os.path.join(C54, "branches"))

    def test_function_inputs_open_to_the_declared_whole(self):
        c = self.branches()
        res = c.check("pick.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"]), (0, 2))
        self.assertEqual(res["branches"]["declared"], [{"input": "flag", "type": "Flag", "values": ["yes", "no"]}])
        res = c.check("flip.goethe", "--world", "no_level.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"]), (0, 2))

    def test_values_line_still_narrows_an_enum(self):
        c = self.branches().write("one.world", "world small\n  values Small: 0, 1, 2, 5, 9\n  values Level: Low\n")
        res = c.check("flip.goethe", "--world", "one.world")
        self.assertEqual(res["branches"]["inputs"], 1)
        self.assertNotIn("declared", res["branches"])      # 연 입력이 없으면 싣지 않는다

    def test_number_inputs_still_need_values(self):
        res = self.branches().check("raw.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-values"]))
        c = grid(self, "fee.goethe").write("bare.world", "world small\n  gauge g1: level 0\n")
        res = check(c, "fee.goethe", "bare.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-values"]))


class WideTest(unittest.TestCase):
    """넓은 타입에서 since guard 가 붙은 값은 조건이 단순한 비교(입력과 정수 리터럴을 at least, at most, more than, less than,
    equals 로 견준 것을 and 로 이은 것)이면 그것으로 입력의 구간을 좁혀 구간으로 확인하고, 아니면 지금처럼 열거한다
    (196-9 의 답. 단순한 비교의 범위는 가장 좁은 꼴)."""

    def problems(self, res):
        return [(p["code"], p["params"].get("form"), p["params"].get("detail", "")) for p in res["places"]["problems"]]

    def test_narrowed_interval_passes(self):
        res = check(wide(self, "down.goethe"), "down.goethe", "wide.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        got = res["places"]["checked"][0]
        self.assertEqual((got["how"], got["ranges"], got["range"]), ("interval", "x 1~10000000000", "0~9999999999"))

    def test_narrowed_interval_failures(self):
        # nest: 바깥의 나누는 수를 셀 수 없는 것은 안의 나누는 수(x - 2)가 0 을 품어서다. too-many 가 아니라 그것을 알린다
        # (독립 검토 F2)
        for name, piece in (("up.goethe", "한계"), ("ratio.goethe", "0 일 수 있습니다"), ("half.goethe", "의 값("),
                            ("nest.goethe", "0 일 수 있습니다(그 수의 범위 -2~2)")):
            with self.subTest(name=name):
                res = check(wide(self, name), name, "wide.world")
                self.assertEqual(res["exit"], 1)
                (code, form, detail), = self.problems(res)
                self.assertEqual((code, form), ("function-negative", "interval"))
                self.assertIn(piece, detail)

    def test_not_simple_falls_back_to_enumeration(self):
        for name, code in (("split.goethe", "function-negative"), ("level.goethe", "decision-negative")):
            with self.subTest(name=name):
                res = check(wide(self, name), name, "wide.world")
                self.assertEqual([(c, f) for c, f, _ in self.problems(res)], [(code, "too-many")])

    def test_decision_rows_narrow_each_input(self):
        res = check(wide(self, "bands.goethe"), "bands.goethe", "wide.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual([c["ranges"] for c in res["places"]["checked"] if c["how"] == "interval"],
                         ["x 5~10000000000, y 0~1", "x 5~10000000000, y 2~10000000000"])

    def test_an_empty_narrowed_input_is_named(self):
        """조건이 성립하는 값이 없는 입력은 거꾸로 된 끝(e 0~-2) 대신 '값 없음'으로 적는다(독립 검토 RD-7)."""
        c = wide(self).write("ev2.goethe", """decision Ev2(x: Huge, e: Even) : Huge     uses Wide  grammar: 2
unapproved

table
  | # | x            | e           | result            |
  | 1 | at most 4    | any         | 0                 |
  | 2 | more than 4  | less than 0 | x - 5 since guard |
  | 3 | more than 4  | at least 0  | 1                 |
always
  none
""")
        res = check(c, "ev2.goethe", "wide.world")
        got = [x for x in res["places"]["checked"] if x["how"] == "interval"]
        self.assertEqual([x["ranges"] for x in got], ["x 5~10000000000, e 값 없음"])

    def test_an_enum_input_narrowed_twice_is_empty(self):
        """열거 입력을 두 값으로 좁히면 남는 값이 없다. 좁히지 못한 것이 아니다(독립 검토의 재확인 SEM-6. 예전에는 '조건이
        단순한 비교가 아님' 이라는 틀린 까닭으로 넘었다)."""
        c = wide(self).write("lve.goethe", """decision Lve(x: Huge, l: Level) : Huge     uses Wide  grammar: 2
unapproved

table
  | # | l    | (l)  | x           | result            |
  | 1 | Low  | any  | any         | 0                 |
  | 2 | High | any  | equals 0    | 0                 |
  | 3 | High | Low  | at least 1  | x - 1 since guard |
  | 4 | High | High | at least 1  | x - 1 since guard |
always
  none
""")
        res = check(c, "lve.goethe", "wide.world")
        got = [x for x in res["places"]["checked"] if x["how"] == "interval"]
        self.assertEqual([x["ranges"] for x in got], ["x 1~10000000000, l 값 없음", "x 1~10000000000, l High"])
        self.assertNotIn("too-many", codes(res))

    def test_small_types_are_still_enumerated(self):
        res = check(meter(self, "use_spread.goethe"), "use_spread.goethe", "meter.world")
        self.assertIn("since", [x["how"] for x in res["places"]["checked"]])


class RefusingTest(unittest.TestCase):
    """거절할 수 있는 함수의 부름은 부르는 쪽이 since 로 거절 갈래에 닿지 않음을 보이면 받는다(196-1 의 답). 함수와 결정표
    안에서는 [2/3] 이 선언된 전체에서, 기능에서는 탐색이 도달한 값에서 본다."""

    def test_function_shows_the_refusal_is_not_reached(self):
        res = check(meter(self, "use_spread.goethe"), "use_spread.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_function_that_reaches_the_refusal(self):
        res = check(meter(self, "use_spread_open.goethe"), "use_spread_open.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
        self.assertIn("거절합니다", errors(res)[0]["message"])

    def test_function_call_without_since(self):
        c = meter(self)

        def use(gives):
            c.write("use.goethe", "function Use(n: Small) : Small     uses Meter  grammar: 2\nunapproved\n\nrequires\n  none\n"
                                  "gives\n" + "".join("  " + g + "\n" for g in gives) + "always\n  none\n")
            res = check(c, "use.goethe", "meter.world")
            return codes(res), [e["params"].get("form") for e in errors(res)]
        self.assertEqual(use(["Spread(n: n)"]), (["function-call"], ["bare"]))
        self.assertEqual(use(["when n is not 0: Spread(n: n)", "when n equals 0: 0"]), (["function-call"], ["guard"]))
        self.assertEqual(use(["when Spread(n: n) equals 0: 0", "when Spread(n: n) is not 0: 1"]),
                         (["function-call", "function-call"], ["nowhere", "nowhere"]))
        self.assertEqual(use(["when n is not 0: Spread(n: n) - 0 since guard", "when n equals 0: 0"]),
                         (["function-call"], ["inner"]))

    def test_decision_result(self):
        c = meter(self)
        c.write("pick.goethe", """decision Pick(n: Small, m: Small) : Small     uses Meter  grammar: 2
unapproved

table
  | # | n           | m   | result                      |
  | 1 | equals 0    | any | 0                           |
  | 2 | more than 0 | any | Spread(n: n) since guard    |
always
  none
""")
        res = check(c, "pick.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-choice"]))     # m 은 살피지 않는다
        c.edit("pick.goethe", "| 1 | equals 0    | any |", "| 1 | equals 0    | at least 0 |")
        res = check(c, "pick.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_feature_shows_the_refusal_is_not_reached(self):
        res = check(meter(self, "spread_since.goethe"), "spread_since.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_feature_that_reaches_the_refusal(self):
        res = check(meter(self, "spread_reached.goethe"), "spread_reached.goethe", "meter.world")
        self.assertEqual(res["exit"], 1)
        self.assertIn("negative-reached", codes(res))

    def test_feature_call_without_since(self):
        res = check(meter(self, "spread_call.goethe"), "spread_call.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-call"]))
        self.assertIn("since", errors(res)[0]["message"])

    def test_feature_call_advice_follows_the_place(self):
        """since guard 를 적지 못하는 자리(always, 조건 없는 행)에서는 since guard 를 적으라고 안내하지 않는다(결정 169.
        독립 검토의 재확인 SEM-3). when 이 있는 행의 does 에서는 since guard 를 적으라고 안내한다."""
        c = meter(self, "spread_since.goethe", "spread_call.goethe")
        res = check(c, "spread_call.goethe", "meter.world")     # 조건 없는 행(any)의 does
        self.assertIn("행을 when 의 조건으로 나누고", errors(res)[0]["message"])
        for name, old, new, want in (
                ("bare.goethe", "Spread(n: n) since guard", "Spread(n: n)", "부름 바로 뒤에 since guard 를 적습니다"),
                ("alw.goethe", "always\n  none", "always\n  I1  Spread(n: g1.level) at most 9\n      requires checked",
                 "이 자리에는 since guard 를")):
            with open(c.path("spread_since.goethe"), encoding="utf-8") as fh:
                text = fh.read()
            assert old in text, old
            c.write(name, text.replace(old, new, 1).replace("SpreadSince", "SpreadPlace"))
            res = check(c, name, "meter.world")
            with self.subTest(name=name):
                self.assertEqual((res["exit"], codes(res)), (2, ["function-call"]), errors(res))
                self.assertIn(want, errors(res)[0]["message"])
                if name == "bare.goethe":   # when 이 있는 행은 조건 없는 행의 글이 아니다(재확인의 재확인 N3)
                    self.assertNotIn("조건 없는 행", errors(res)[0]["message"])
                    self.assertNotIn("form", errors(res)[0]["params"])

    def test_feature_call_under_a_since_list(self):
        """since 의 근거 목록에 guard 가 다른 근거와 함께 있어도 받는다(199-13 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 287.
        C-57 이 바꿈. 예전에는 가장 좁은 꼴로 받지 않고 '근거가 guard 하나인 since 만 받습니다'라고 알렸다. 독립 검토의 재확인
        SEM-4). 거절 갈래에 닿는 값은 since guard 하나일 때처럼 탐색이 알린다(tests/test_c57_review_fixes.py)."""
        c = meter(self, "spread_since.goethe")
        with open(c.path("spread_since.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        c.write("list.goethe", text.replace("Spread(n: n) since guard |", "Spread(n: n) since guard, I1 |").replace(
            "always\n  none", "always\n  I1  g1.level at most 9\n      requires checked"))
        res = check(c, "list.goethe", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), errors(res))

    def test_feature_call_under_since_statement(self):
        """근거는 since guard 만 받는다(196-1 의 답의 가장 좁은 꼴). since <문장> 은 within 의 조건에도 올 수 있고, 탐색은
        그 자리의 값이 정해지지 않는 것을 '아직 성립하지 않음'으로 보아 거절을 알리지 못한다(독립 검토 F1)."""
        c = Copy(self).write("tm.goethe", """vocabulary Tm                              owner: human  grammar: 2
type Small is integer, between 0 and 9 inclusive
type St    is one of Idle, Wait, Done

entity Box
  state : St (changes)
  level : Small (changes)

event Start(box, n: Small)
event Tick(box)
event Began(box)
""").write("spread.goethe", """function Spread(n: Small) : Small, refuses Empty     uses Tm  grammar: 2
unapproved

requires
  none
gives
  when n equals 0: refused Empty
  when n is not 0: 9 divided by n rounded down to 1 since guard
always
  none
""").write("tm.world", "world small\n  values Small: 0, 1\n  box b1: level 1\n").write(
            "wt.goethe", """feature WithinSpread                              uses Tm  grammar: 2
unapproved

assumes
  none

observes
  received : Start, Tick
  emitted  : Began
  state    : Box.state, Box.level
  timer T1 : Tick: only after Began, at most 1 in total; if broken: drop

lifecycle Box.state                     resting: Idle, Done
  | # | in   | on    | when | next | does                | emits   |
  | 1 | Idle | Start | any  | Wait | box.level becomes n | Began() |
  | 2 | Wait | Tick  | any  | Done | box.level becomes 1 | nothing |
  | 3 | Wait | Start | ignored |
  | 4 | Done | Start, Tick | ignored |
  | 5 | Idle | Tick  | impossible since T1 |
  requires checked

always
  I1  b1.level at most 9
      requires checked

within
  L1  within 10 seconds of Began(box): (Spread(n: box.level) since I1) at least 1
      requires checked

delegated
  none

outside
  none

examples
  none
""")
        res = check(c, "wt.goethe", "tm.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-call"]))
        self.assertIn("이 자리에는 since guard 를 적지 못해 아직 부르지 못합니다", errors(res)[0]["message"])


class ReviewTest(unittest.TestCase):
    """독립 검토의 통합 관점이 찾은 것. 함수 파일의 진단은 59fadcb 와 같고, 부른 것이 결정표이면 글이 결정표라고 적는다."""

    def test_function_diagnostics_keep_their_place_order(self):
        """자리마다 리터럴 0 으로 나눔을 먼저 보고 그 자리에 그것이 없을 때만 단위를 본다(INT-2. 59fadcb 의 함수와 같음)."""
        weather = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples", "weather")
        c = Copy(self, ("weather.goethe", "weather.world"), weather)
        head = "function Z(c: Celsius) : Fahrenheit     uses Weather  grammar: 2\nunapproved\n\nrequires\n  c at least 0\n"
        c.write("z.goethe", head + "gives\n  c divided by 0 rounded down to 1\nalways\n  none\n")
        res = check(c, "z.goethe", "weather.world")
        self.assertEqual([(e["code"], e["location"]["line"]) for e in errors(res)], [("zero-divisor", 7)])
        c.write("z.goethe", head + "gives\n  when c less than 1: c\n"
                                   "  when c at least 1: (c divided by 0 rounded down to 1) as decidegF\nalways\n  none\n")
        res = check(c, "z.goethe", "weather.world")
        self.assertEqual([(e["code"], e["location"]["line"]) for e in errors(res)],
                         [("unit-mismatch", 7), ("zero-divisor", 8)])

    def test_other_vocabulary_names_the_decision(self):
        """부른 이름의 파일이 다른 어휘를 쓰는 결정표이면 '결정표 Fee' 라고 적는다(INT-3). 함수이면 예전 글 그대로다."""
        c = grid(self, "fee.goethe", "use_fee.goethe", "show_fee.goethe", "tiers.goethe")
        with open(c.path("grid.goethe"), encoding="utf-8") as fh:
            c.write("grod.goethe", fh.read().replace("vocabulary Grid", "vocabulary Grod"))
        c.edit("fee.goethe", "uses Grid", "uses Grod")
        for name in ("use_fee.goethe", "show_fee.goethe"):
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual(codes(res), ["function-reads"])
                self.assertIn("결정표 Fee 은(는) 어휘 Grod 를 씁니다. 같은 어휘(Grid)를 쓰는 함수와 결정표만 부릅니다",
                              errors(res)[0]["message"])

    def test_function_and_decision_of_one_name_point_at_the_decision(self):
        """같은 이름의 함수와 결정표가 한 폴더에 있으면 결정표의 글로 결정표 파일을 가리킨다(INT-3)."""
        c = grid(self, "fee.goethe", "use_fee.goethe").write(
            "z_fee_fn.goethe", "function Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\n"
                               "requires\n  none\ngives\n  0\nalways\n  none\n")
        res = check(c, "use_fee.goethe")
        self.assertEqual(codes(res), ["decision-form"])
        self.assertTrue(errors(res)[0]["location"]["file"].endswith("fee.goethe"))
        self.assertFalse(errors(res)[0]["location"]["file"].endswith("z_fee_fn.goethe"))

    def test_stale_approval_names_called_decisions(self):
        """기능이 부르는 결정표 파일도 승인의 해시에 들고, 바뀌면 '함수나 결정표' 라고 적는다(INT-3)."""
        c = grid(self, "fee.goethe", "show_fee.goethe", "tiers.goethe")
        os.rename(c.path("grid.world"), c.path("small.world"))
        c.edit("show_fee.goethe", "\nunapproved\n", "\napproved: human, 0 questions\n")
        vocab, feat, world = syntax.load(c.path("show_fee.goethe"))
        self.assertIn(c.path("fee.goethe"), ledger.called_files(vocab))
        bound = ledger.approval_hash(feat, vocab, world.path)
        c.write("show_fee.approval", f"approved by: owner\ndate: 2026-12-20\nquestions: 0\nhash: {bound}\n")
        self.assertEqual(c.run("audit", "show_fee.goethe")["approval_record"]["bound"], True)
        c.edit("fee.goethe", "| 3 | Mid  | at least 5  | 2      |", "| 3 | Mid  | at least 5  | 1      |")
        res = c.run("audit", "show_fee.goethe")
        self.assertIn("approval-stale", codes(res))
        self.assertIn("기능이 부르는 함수나 결정표 가운데 하나가 바뀌었습니다", res["approval_stale"]["message"])


if __name__ == "__main__":
    unittest.main()
