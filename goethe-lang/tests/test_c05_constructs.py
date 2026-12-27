# -*- coding: utf-8 -*-
"""C-05: design.md §6 의 규칙 2·3 의 세 구문과 그 변이 연산자.

  cd goethe-lang
  python3 -m unittest tests.test_c05_constructs

세 구문의 뜻, 평가 시점, 쓸 수 있는 자리는 design.md §6 과 decisions.md 의 결정 62 에 있다.
  whenever A: B               한 방향 함의 ("A이면 B")
  A exactly when B            양방향 함의
  x between A and B inclusive 양 끝을 포함하는 구간
쓸 수 있는 자리는 always 문장, within 문장의 조건, examples 의 expect 이고, 그 밖(lifecycle 의 when 칸, 어휘의 정의와
사건의 효과)에서는 construct-place 오류다. 2단계에서 함수의 requires 가 더해졌고, 결정표의 칸은 between 만 받는다(결정 120,
3-2 의 (가)). C-54 다가 construct-place 의 글에 그 둘을 적었다. questions 의 변이 연산자는 셋(converse, iff, endpoint)을 더했다.

고정 자료는 fixtures/c05/constructs.goethe(place_order 에 세 구문의 문장을 더한 것)이고, 같은 자료를 적합성 사례
c05-* 가 출력째로 고정한다. 부정 사례는 임시 폴더의 사본을 고쳐 만든다. prototype/ 의 파일은 고치지 않는다.
C-37 사(1단계의 전환)부터 고정 자료와 prototype 은 새 꼴(grammar: 2)이다. 사본을 고치는 글도 새 꼴로 적는다
(횟수는 괄호로 묶고, 정의는 이름 붙은 인자로 부르고, 구간의 끝에 쓴 산술은 괄호로 묶는다).
"""
import json
import os
import shutil
import sys
import unittest

from tests import conformance
from tests.test_c06_domains import FIXTURES, Domain

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.expr import Parser  # noqa: E402
from goethe_lang.model import ev  # noqa: E402

FIX = os.path.join(FIXTURES, "c05")
ENUMS = {"Draft", "Paid"}


def parse(text):
    p = Parser(text, ENUMS)
    e = p.bool()
    p.done()
    return e


def truth(text):
    """수와 비교만 든 식의 참거짓. 이름을 가리키지 않으므로 모델 없이 평가된다."""
    return ev(parse(text), {}, None)


class ParseTest(unittest.TestCase):
    def test_whenever(self):
        self.assertEqual(parse("whenever 1 equals 1: 2 at least 1"),
                         ("implies", ("cmp", "equals", ("num", 1), ("num", 1)),
                          ("cmp", "at least", ("num", 2), ("num", 1))))

    def test_whenever_condition_takes_and_and_the_rest_runs_to_the_end(self):
        e = parse("whenever 1 equals 1 and 2 equals 2: 3 equals 3 and 4 equals 4")
        self.assertEqual(e[0], "implies")
        self.assertEqual(e[1][0], "and")
        self.assertEqual(e[2][0], "and")

    def test_whenever_inside_a_quantifier(self):
        e = parse("for every order in orders: whenever order.state is one of Paid: order.total at least 1")
        self.assertEqual(e[0], "forall")
        self.assertEqual(e[3][0], "implies")

    def test_exactly_when(self):
        e = parse("1 equals 1 and 2 equals 2 exactly when 3 equals 3")
        self.assertEqual(e[0], "iff")
        self.assertEqual(e[1][0], "and")      # and 가 exactly when 보다 단단히 묶인다
        self.assertEqual(e[2][0], "cmp")

    def test_exactly_when_inside_parentheses(self):
        e = parse("1 equals 1 and (2 equals 2 exactly when 3 equals 3)")
        self.assertEqual(e[0], "and")
        self.assertEqual(e[2][0], "iff")

    def test_between(self):
        self.assertEqual(parse("2 between 1 and 3 inclusive"),
                         ("between", ("num", 2), ("num", 1), ("num", 3), True, True))

    def test_between_ends_are_expressions(self):
        e = parse("stock.reserved between 0 and stock.on_hand - 1 inclusive and 1 equals 1")
        self.assertEqual(e[0], "and")
        self.assertEqual(e[1][0], "between")
        self.assertEqual(e[1][3][0], "bin")

    def assert_syntax(self, text, reason):
        with self.assertRaises(GoetheError) as cm:
            parse(text)
        d = cm.exception.diagnostics[0]
        self.assertEqual(d.code, "expr-syntax")
        self.assertEqual(d.params["why"], reason)
        return d

    def test_between_needs_inclusive(self):
        d = self.assert_syntax("2 between 1 and 3", "need-word")
        self.assertIn("'inclusive' 가 필요함", d.message)

    def test_between_needs_and(self):
        d = self.assert_syntax("2 between 1 or 3 inclusive", "need-word")
        self.assertIn("'and' 가 필요함", d.message)

    def test_whenever_needs_a_colon(self):
        d = self.assert_syntax("whenever 1 equals 1 2 equals 2", "need-symbol")
        self.assertIn("':' 가 필요함", d.message)

    def test_exactly_when_does_not_chain(self):
        self.assert_syntax("1 equals 1 exactly when 2 equals 2 exactly when 3 equals 3", "trailing")

    def test_exactly_alone_is_not_a_keyword(self):
        self.assert_syntax("1 equals 1 exactly 2 equals 2", "trailing")


class TruthTest(unittest.TestCase):
    T, F = "1 equals 1", "1 equals 2"

    def test_whenever_is_one_way(self):
        T, F = self.T, self.F
        self.assertEqual([truth(f"whenever {a}: {b}") for a, b in ((T, T), (T, F), (F, T), (F, F))],
                         [True, False, True, True])

    def test_exactly_when_is_both_ways(self):
        T, F = self.T, self.F
        self.assertEqual([truth(f"{a} exactly when {b}") for a, b in ((T, T), (T, F), (F, T), (F, F))],
                         [True, False, False, True])

    def test_between_includes_both_ends(self):
        self.assertEqual([truth(f"{x} between 1 and 3 inclusive") for x in range(5)],
                         [False, True, True, True, False])

    def test_whenever_does_not_evaluate_the_rest_when_the_condition_is_false(self):
        # 뺄셈이 음수가 되는 쪽(1 - 2)을 평가하면 WDViolation 이다. 조건이 거짓이면 평가하지 않는다
        self.assertTrue(truth("whenever 1 equals 2: 1 - 2 equals 0"))


class Fixture(Domain):
    def setUp(self):
        super().setUp()
        for fn in sorted(os.listdir(FIX)):
            shutil.copy(os.path.join(FIX, fn), self.dir)

    def check(self, feature="constructs.goethe"):
        return self.run_goethe(f"check {feature}")

    def check_json(self, feature="constructs.goethe"):
        code, out = self.run_goethe(f"check {feature} --json")
        res = json.loads(out)
        self.assertEqual(res["exit"], code)
        return res


class CheckTest(Fixture):
    def test_fixture_passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("통과  불변식 8개, 기한 2개의 조건", out)
        self.assertIn("통과  E3  Submit(o1) → PaymentApproved(o1)  ⇒  "
                      "(count of OrderConfirmed(o1)) between 1 and 1 inclusive", out)

    def broken(self, old, new, who):
        self.edit("constructs.goethe", old, new)
        res = self.check_json()
        self.assertEqual(res["exit"], 1, res)
        codes = [(d["code"], d["who"]) for d in res["diagnostics"] if d["severity"] == "error"]
        return codes

    def test_whenever_broken(self):
        codes = self.broken("whenever order.state is one of Paid:", "whenever order.state is one of Cancelled:", "I6")
        self.assertIn(("invariant-broken", "I6"), codes)

    def test_whenever_is_not_read_both_ways(self):
        # Paid 이면 승인 1번이 참이므로, 그 반대 방향(승인 1번이면 Paid)이 거짓이어도 I6 은 통과한다(check 가 통과)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        codes = self.broken("whenever order.state is one of Paid:\n      (count of PaymentApproved(order)) equals 1",
                            "whenever (count of PaymentApproved(order)) equals 1:\n      order.state is one of Paid",
                            "I6")
        self.assertIn(("invariant-broken", "I6"), codes)

    def test_exactly_when_broken_in_one_direction(self):
        # 오른쪽에서 Cancelled 를 빼면, RefundRequested 가 없는 Paid(승인 1번)에서 오른쪽만 참이다
        codes = self.broken("((order.state is one of Cancelled) and ((count of PaymentApproved(order)) at least 1))",
                            "((count of PaymentApproved(order)) at least 1)", "I7")
        self.assertIn(("invariant-broken", "I7"), codes)

    def test_exactly_when_broken_in_the_other_direction(self):
        # 오른쪽을 Paid 로 바꾸면, 환불한 Cancelled 에서 왼쪽만 참이다
        codes = self.broken("((order.state is one of Cancelled) and ((count of PaymentApproved(order)) at least 1))",
                            "((order.state is one of Paid) and ((count of PaymentApproved(order)) at least 1))", "I7")
        self.assertIn(("invariant-broken", "I7"), codes)

    def test_between_lower_end_broken(self):
        codes = self.broken("stock.reserved between 0 and", "stock.reserved between 1 and", "I8")
        self.assertIn(("invariant-broken", "I8"), codes)

    def test_between_upper_end_broken(self):
        codes = self.broken("and stock.on_hand inclusive", "and (stock.on_hand - stock.on_hand) inclusive", "I8")
        self.assertIn(("invariant-broken", "I8"), codes)

    def test_exactly_when_in_within_broken(self):
        codes = self.broken("exactly when order.state is one of Paid)", "exactly when order.state is one of Cancelled)",
                            "L2")
        self.assertIn(("within", "L2"), codes)

    def test_between_in_expect_conflicts(self):
        self.edit("constructs.goethe", "between 1 and 1 inclusive", "between 2 and 3 inclusive")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("충돌  E3", out)

    def with_i9(self, text):
        """I8 뒤에 불변식 I9 를 더한다."""
        i8 = "stock.reserved between 0 and stock.on_hand inclusive\n      requires checked\n"
        self.edit("constructs.goethe", i8, i8 + f"  I9  for every order in orders: {text}\n      requires checked\n")

    def over_cap(self, res):
        return [(d["message"].split(":")[0], d["params"]["op"], d["params"]["n"])
                for d in res["diagnostics"] if d["code"] == "count-over-cap"]

    def test_count_over_cap_when_an_end_is_the_count(self):
        # 예시의 expect 는 상한 없이 센 횟수로 평가하므로 포화의 주의가 없다(결정 247, C-49). 불변식에는 그대로 붙는다
        self.edit("constructs.goethe", "(count of OrderConfirmed(o1)) between 1 and 1 inclusive",
                  "5 between (count of OrderConfirmed(o1)) and 9 inclusive")
        self.assertEqual(self.over_cap(self.check_json()), [])
        self.with_i9("5 between (count of OrderConfirmed(order)) and 9 inclusive")
        self.assertEqual(self.over_cap(self.check_json()), [("I9", "between", 5)])

    def test_sum_where_as_lower_end_needs_parentheses(self):
        # where 의 조건이 between 의 and 까지 가져간다(sum … where 는 원래 그렇다). 괄호로 묶으면 읽힌다
        text = "stock.reserved between {} and stock.on_hand inclusive"
        s = "sum of line.quantity for line in lines of orders where line.sku equals stock.sku"
        with self.assertRaises(GoetheError):
            parse("for every stock in stocks: " + text.format(s))
        self.assertEqual(parse("for every stock in stocks: " + text.format(f"({s})"))[3][0], "between")

    def test_count_over_cap_in_between(self):
        # 예시의 expect 에는 포화의 주의가 없고(결정 247, C-49), 불변식에는 그대로 붙는다
        self.edit("constructs.goethe", "between 1 and 1 inclusive", "between 1 and 3 inclusive")
        self.assertEqual(self.over_cap(self.check_json()), [])
        self.with_i9("(count of OrderConfirmed(order)) between 0 and 3 inclusive")
        self.assertEqual(self.over_cap(self.check_json()), [("I9", "between … and", 3)])


class PlaceTest(Fixture):
    """정해진 자리 밖에서 쓰면 전용 진단 construct-place 를 낸다(결정 62)."""

    def place_error(self, res):
        self.assertEqual(res["exit"], 2, res)
        self.assertEqual([d["code"] for d in res["errors"]], ["construct-place"])
        return res["errors"][0]

    def test_when_cell(self):
        # C-59(15-1 의 답 (가), 결정 300): 새 꼴의 표의 when 칸은 between … inclusive 를 받으므로 여기서 뺐다(BetweenWhenTest)
        for construct, guard in (("whenever", "whenever all_lines_fit(order: order) equals yes: all_lines_fit(order: order) equals yes"),
                                 ("exactly when",
                                  "(all_lines_fit(order: order) equals yes) exactly when (all_lines_fit(order: order) equals yes)")):
            with self.subTest(construct=construct):
                self.setUp()
                self.edit("constructs.goethe", "| all_lines_fit(order: order) equals yes      |", f"| {guard} |")
                d = self.place_error(self.check_json())
                self.assertEqual(d["params"]["construct"], construct)
                self.assertEqual((d["location"]["section"], d["location"]["row"]), ("lifecycle", "1"))
                self.assertIn("lifecycle #1 의 when 칸 에 쓸 수 없습니다", d["message"])
                self.assertEqual(d["ask_human"], "conditional")

    def test_when_cell_inside_parentheses(self):
        self.edit("constructs.goethe", "| all_lines_fit(order: order) equals no       |",
                  "| not ((all_lines_fit(order: order) equals yes) exactly when (all_lines_fit(order: order) equals yes)) |")
        d = self.place_error(self.check_json())
        self.assertEqual(d["location"]["row"], "2")

    def test_define(self):
        self.edit("commerce.goethe", "is available(stock: stock) at least line.quantity",
                  "is available(stock: stock) between line.quantity and stock.on_hand inclusive")
        d = self.place_error(self.check_json())
        self.assertEqual(d["location"]["role"], "vocabulary")
        self.assertIn("어휘의 정의 line_fits 에 쓸 수 없습니다", d["message"])

    def test_effect(self):
        # C-37 사: 효과의 양 자리에 예/아니오를 곧바로 쓰면 식의 종류(expr-kind)가 먼저 잡는다. 수인 합의 where 에 쓴다
        self.edit("commerce.goethe", "reserved increases by line.quantity",
                  "reserved increases by (sum of other.quantity for other in order.lines"
                  " where other.quantity between 0 and 1 inclusive)")
        d = self.place_error(self.check_json())
        self.assertEqual(d["location"]["role"], "vocabulary")
        self.assertIn("어휘의 사건 StockReserved 의 효과", d["message"])

    def test_allowed_places_pass(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)


class QuestionsTest(Fixture):
    """변이 연산자 셋: converse(한 방향 함의의 방향), iff(양방향과 한 방향의 교체), endpoint(구간 끝의 포함)."""

    @classmethod
    def setUpClass(cls):
        fx = Fixture("run")   # 임시 폴더만 빌려 쓴다. 질문은 한 번만 돌린다(5초 안팎)
        fx.setUp()
        try:
            code, out = fx.run_goethe("questions constructs.goethe --json")
        finally:
            fx.doCleanups()
        cls.code, cls.res = code, json.loads(out)

    def mine(self, op):
        out = []
        for kind in ("excluded", "indistinguishable", "answered"):
            out += [(kind, x["target"], x["change"]) for x in self.res[kind] if x["operator"] == op]
        out += [("open", q["target"], q["change"]) for q in self.res["open"] if q["operator"] == op]
        return sorted(out)

    def test_counts(self):
        self.assertEqual(self.code, 0)
        # place_order 의 41 에 I6 2, I7 2, I8 2, L2 2, E3 2 (C-37 사 전에는 place_order 가 35 라 45)
        self.assertEqual(self.res["mutants"], 51)

    def test_converse(self):
        self.assertEqual(self.mine("converse"),
                         [("excluded", "always I6 의 'whenever'", "whenever A: B → whenever B: A")])

    def test_iff(self):
        self.assertEqual(self.mine("iff"), sorted([
            ("excluded", "always I6 의 'whenever'", "whenever → exactly when"),
            ("indistinguishable", "always I7 의 'exactly when'", "exactly when → whenever A: B"),
            ("indistinguishable", "always I7 의 'exactly when'", "exactly when → whenever B: A"),
            ("indistinguishable", "within L2 의 'exactly when'", "exactly when → whenever A: B"),
            ("indistinguishable", "within L2 의 'exactly when'", "exactly when → whenever B: A")]))

    def test_endpoint(self):
        self.assertEqual(self.mine("endpoint"), sorted([
            ("excluded", "always I8 의 'between'", "inclusive → 아래 끝을 뺌"),
            ("excluded", "always I8 의 'between'", "inclusive → 위 끝을 뺌"),
            ("answered", "examples E3 의 'between'", "inclusive → 아래 끝을 뺌"),
            ("answered", "examples E3 의 'between'", "inclusive → 위 끝을 뺌")]))

    def test_mutated_expect_is_answered_by_its_own_example(self):
        answered = [x for x in self.res["answered"] if x["operator"] == "endpoint"]
        self.assertEqual({tuple(x["examples"]) for x in answered}, {("E3",)})

    def test_rejecting_its_own_mutants_does_not_make_a_statement_active(self):
        # C-37 사: 효과의 양을 바꾸는 변이(StockReserved 의 양 + 1)를 I1 과 I8 이 기각해 고정 자료에는 비활성 문장이 없다
        self.assertEqual(self.res["inactive"], [])
        plus = [x for x in self.res["excluded"] if x["operator"] == "amount" and x["target"] == "사건 StockReserved 의 효과"
                and x["change"] == "양 → 양 + 1"]
        self.assertEqual(len(plus), 1)
        self.assertTrue({"I1", "I8"} <= set(plus[0]["by"]))
        # 자기 변이 둘만 기각하는 문장은 비활성으로 남는다. I8 을 바뀌지 않는 필드의 구간으로 바꾼 사본에서 본다
        fx = Fixture("run")
        fx.setUp()
        try:
            fx.edit("constructs.goethe", "stock.reserved between 0 and stock.on_hand inclusive",
                    "stock.max_per_line between 1 and 2 inclusive")
            code, out = fx.run_goethe("questions constructs.goethe --json")
        finally:
            fx.doCleanups()
        self.assertEqual(code, 0, out)
        res = json.loads(out)
        own = [x["by"] for x in res["excluded"] if x["operator"] == "endpoint" and x["target"] == "always I8 의 'between'"]
        self.assertEqual(own, [["I8"], ["I8"]])
        self.assertEqual(sorted(d["who"] for d in res["inactive"]), ["I8"])
        # 그 문장을 바꾼 변이는 수에서도 뺀다. I8 은 자기 변이 둘을 빼고 49개다
        # 탐색을 일찍 멈춘 변이 하나도 뺀다(C-66). 예전에는 49개였다
        self.assertEqual(sum(bool(x.get("partial")) for x in res["excluded"]), 1)
        self.assertIn("변이 48개 가운데 어느 것도", res["inactive"][0]["message"])
        # I6 은 다른 변이(다음 상태를 Paid 로)를 기각했으므로 활성이다
        by_i6 = [x for x in self.res["excluded"] if "I6" in x["by"] and x["operator"] != "converse"
                 and x["operator"] != "iff"]
        self.assertTrue(by_i6)


class MutantsTest(unittest.TestCase):
    def test_replace_nth_only_touches_the_chosen_node(self):
        from goethe_lang.questions import CONSTRUCT_MUTATIONS, replace_nth
        e = parse("1 between 0 and 2 inclusive and 5 between 4 and 6 inclusive")
        lower = CONSTRUCT_MUTATIONS["between"][0][2]
        got = replace_nth(e, "between", 1, lower)
        self.assertEqual(got[1], e[1])
        self.assertEqual(got[2][4:], (False, True))
        self.assertFalse(ev(replace_nth(parse("4 between 4 and 6 inclusive"), "between", 0, lower), {}, None))


if __name__ == "__main__":
    unittest.main()
