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
from tests.test_c42_review_fixes import Copy, cli, codes, errors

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
        return cli.run(["check", os.path.join(SHOP, name), "--world", os.path.join(SHOP, "shop.world")])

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
        self.assertIsNone(res["evidence"])      # 결정표의 증거는 아직 장부에 적지 않는다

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
    오류다(결정 120, 137)."""

    def test_decision_cell_takes_between(self):
        res = check(grid(self, "tiers.goethe"), "tiers.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_head_condition_does_not_take_between(self):
        c = grid(self)
        dc(c, "head.goethe", "decision Head(n: Small, f: Flag) : Small",
           ["| # | n between 1 and 4 inclusive | f | result |", "| 1 | yes | any | 1 |", "| 2 | no | yes | 0 |",
            "| 3 | no | no | 0 |"])
        self.assertEqual(codes(check(c, "head.goethe")), ["construct-place"])

    def test_other_places_still_refuse_between(self):
        c = grid(self, "show_fee.goethe")
        c.edit("show_fee.goethe", "| 1 | Set | any |", "| 1 | Set | n between 1 and 4 inclusive |")
        self.assertIn("construct-place", codes(check(c, "show_fee.goethe")))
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
        self.assertEqual(codes(check(c, "when.goethe")), ["construct-place"])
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
        self.bad("decision Fee(n: Small) : Small, refuses Empty     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                 "  | # | n | result |\n  | 1 | any | 0 |\nalways\n  none\n", "refuses")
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
        self.bad(head + rows + "always\n  none\nexamples\n  none\n", "아직 받지 않습니다")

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
        self.bad(table("| # | n | l | result |", "| 1 | any | any | refused Empty |"), "거절하지 못합니다")

    def test_since(self):
        def rows(r1, r2="0"):
            return ("decision Fee(n: Small, l: Level) : Small     uses Grid  grammar: 2\nunapproved\n\ntable\n"
                    "  | # | n | l | result |\n"
                    f"  | 1 | less than 5 | any | {r1} |\n  | 2 | at least 5 | is one of Low, Mid, High | {r2} |\n"
                    "always\n  none\n")
        self.bad(rows("n - 1 since I1"), "guard 만")
        self.bad(rows("(n since guard) - 1"), "맨 끝에 하나만")
        c = grid(self)
        dc(c, "any.goethe", FEE_HEAD, ["| # | l | n | result |", "| 1 | any | any | n - 0 since guard |",
                                       "| 2 | Low | at least 1 | 0 |"])
        self.assertIn("decision-form", codes(check(c, "any.goethe")))

    def test_other_commands_refuse_decision_files(self):
        c = grid(self, "fee.goethe")
        for argv in (["questions", "fee.goethe"], ["audit", "fee.goethe"],
                     ["test", "fee.goethe", "--impl", "x.py"], ["monitor", "fee.goethe", c.path("x.log")]):
            with self.subTest(cmd=argv[0]):
                res = c.run(*argv)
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
        self.assertEqual([p["params"].get("form") for p in res["places"]["problems"]], ["decision-guard"])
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
        for name, piece in (("up.goethe", "한계"), ("ratio.goethe", "0 일 수 있습니다"), ("half.goethe", "의 값(")):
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


if __name__ == "__main__":
    unittest.main()
