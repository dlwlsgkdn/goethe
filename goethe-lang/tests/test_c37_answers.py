# -*- coding: utf-8 -*-
"""goethe 2 1단계의 라(C-37 라): 소유자가 2026-12-07에 정한 일곱(결정 171~177).

  cd goethe-lang
  python3 -m unittest tests.test_c37_answers

PR #172 의 남은 질문 가운데 문법·의미의 선택 일곱이다. 모두 새 꼴(grammar: 2)에서만 바뀌고, 옛 꼴의 판정과 기존 진술의
질문 수는 그대로다.
  171  questions 가 표의 행(when, does, emits)과 어휘의 효과의 as 도 변이로 만든다
  172  questions 가 does 의 갱신 하나를 지우는 변이와 increases by·decreases by 를 맞바꾸는 변이를 만든다
  173  담는 자리의 값은 그 타입의 값이다(step 의 눈금, one of). 구간 산술이 step 의 배수를 따진다
  174  서로 다른 열거끼리의 equals, is not, is one of 는 expr-kind 오류다(값의 모임이 같으면 같은 열거)
  175  is one of 의 왼쪽이 수이면 정수 리터럴의 목록을 받는다
  176  이름 붙은 열거 타입의 필드도 생애 주기 필드다
  177  does 의 becomes 는 열거 필드와 예·아니오 필드에도 그 타입의 값을 담는다
출력째로 지키는 것은 적합성 사례 c37-questions-as-table, c37-table-questions-does, c37-store-member, c37-world-member,
c37-enum-types, c37-table-one-of-numbers, c37-one-of-errors, c37-table-named-state, c37-table-becomes-* 이다.
"""
import os
import shutil
import sys
import tempfile
import unittest

from tests import conformance
from tests.test_c37_tables import SETS, Files, cli, codes, reason, text

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang.closure import closure  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.evidence import spread  # noqa: E402
from goethe_lang.explore import explore, exploration_problems  # noqa: E402
from goethe_lang.lint import load  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402
from goethe_lang.questions import as_sites, mutants, mutants_with_operator  # noqa: E402

SETS.update({
    "as": ("vending_as.goethe", "vend_table_as.goethe", "vending.world"),
    "grid": ("grid.goethe", "grid_rows.goethe", "grid.world"),
    "word": ("vending_word.goethe", "vend_word.goethe", "vending_word.world"),
    "phase": ("vending_phase.goethe", "vend_table.goethe", "vending.world"),
    "kinds": ("shop.goethe", "shop_kinds.goethe", "shop.world"),
})


def messages(f):
    """닫힘 검사와 탐색의 문제의 (코드, 글)."""
    vocab, feat, world = f.load()
    out = [(p["code"], p["message"]) for p in closure(feat, vocab)]
    m = Model(vocab, feat, world)
    return out + [(p["code"], p["message"]) for p in exploration_problems(m, explore(m))]


def ops(f, op):
    vocab, feat, _ = f.load()
    return [(t, c) for t, c, _, _, o, _ in mutants_with_operator(vocab, feat) if o == op]


def prototype_copy(*names):
    """prototype/ 의 옛 꼴 파일들을 임시 폴더에 복사한다(장부가 저장소에 쓰이지 않게)."""
    d = tempfile.mkdtemp(prefix="goethe-c37-answers-")
    for fn in names:
        shutil.copy(os.path.join(conformance.PROTOTYPE, fn), d)
    return d


def old_form_mutants(feature, *names):
    d = prototype_copy(feature, *names)
    cwd = os.getcwd()
    try:
        os.chdir(d)
        vocab, feat, _, _ = load(feature, None)
        return mutants_with_operator(vocab, feat)
    finally:
        os.chdir(cwd)
        shutil.rmtree(d, True)


class AsMutants(unittest.TestCase):
    """결정 171: 표의 행과 어휘의 효과의 as 도 자리마다 변이를 만든다(결정 170 의 답)."""

    def test_row_as_sites_make_mutants(self):
        f = Files("as")
        vocab, feat, _ = f.load()
        self.assertEqual(sorted(set(t for t, _ in ops(f, "as"))),
                         ["lifecycle #1 의 'as pieces'", "lifecycle #2 의 'as pieces'"])
        for target in ("lifecycle #1 의 'as pieces'", "lifecycle #2 의 'as pieces'"):
            self.assertEqual([c for t, c in ops(f, "as") if t == target], ["100 → 101", "100 → 99"])
        self.assertTrue(all(x["mutated"] for x in as_sites(vocab, feat)))
        # 목록의 자리 이름이 질문의 대상과 같다
        self.assertEqual(sorted(x["target"] for x in as_sites(vocab, feat)),
                         ["lifecycle #1 의 'as pieces'", "lifecycle #2 의 'as pieces'"])

    def test_when_cells_and_ordinals(self):
        """when 칸의 as 도 자리다. 한 행에 as 가 둘이면 자리 이름에 차례(1번째, 2번째)를 붙이고, 차례는 when, does, emits 다."""
        f = Files("as").edit("feature", "| (machine.credit + coin) less than price       |",
                             "| ((machine.credit + coin) divided by 100 rounded down to 1 as pieces) less than 15 |")
        vocab, feat, _ = f.load()
        self.assertEqual(sorted(set(t for t, _ in ops(f, "as"))),
                         ["lifecycle #1 의 'as pieces' 1번째", "lifecycle #1 의 'as pieces' 2번째",
                          "lifecycle #2 의 'as pieces'"])
        first = [m for m in mutants_with_operator(vocab, feat)
                 if m[4] == "as" and m[0] == "lifecycle #1 의 'as pieces' 1번째"][0][3].rows[0]
        self.assertNotEqual(first["guard"], feat.rows[0]["guard"])
        self.assertEqual(first["does"], feat.rows[0]["does"])

    def test_the_mutant_changes_only_its_spot(self):
        """2행의 as 변이는 내보내는 값만 바꾸고 when 과 does 는 그대로다(args 와 values 가 같은 사전)."""
        f = Files("as")
        vocab, feat, _ = f.load()
        row = [m for m in mutants_with_operator(vocab, feat)
               if m[4] == "as" and m[0] == "lifecycle #2 의 'as pieces'"][0][3].rows[1]
        self.assertEqual(row["guard"], feat.rows[1]["guard"])
        self.assertEqual(row["does"], feat.rows[1]["does"])
        vended = row["sends"][0]
        self.assertIs(vended["values"][0], vended["args"][0])
        self.assertNotEqual(vended["args"][0]["expr"], feat.rows[1]["sends"][0]["args"][0]["expr"])

    def test_effect_as_makes_mutants(self):
        """어휘의 효과의 as 도 변이다. till 의 효과는 credit(Won, step 100)에 담으므로 상수를 step 만큼 바꾼다(결정 187).
        1 만큼 바꾸면(501, 499) 결정 173 의 소속 검사가 늘 기각했지만, 이제 두 변이는 examples(E1)가 답한다."""
        f = Files("till").edit("vocab", "effect: machine credit increases by 500",
                               "effect: machine credit increases by 500 as KRW")
        self.assertEqual(ops(f, "as"), [("사건 CreditAdded 의 효과 의 'as KRW'", "500 → 600"),
                                        ("사건 CreditAdded 의 효과 의 'as KRW'", "500 → 400")])
        code, out = cli({"shop.goethe": f.texts["vocab"], "till.goethe": f.texts["feature"],
                         "shop.world": f.texts["world"]}, "questions", "till.goethe", "--world", "shop.world")
        self.assertIn("사건 CreditAdded 의 효과 의 'as KRW': 500 → 600  ⇒  E1", out)
        self.assertIn("사건 CreditAdded 의 효과 의 'as KRW': 500 → 400  ⇒  E1", out)
        self.assertNotIn("변이를 만들지 않음", out)

    def test_the_count_matches_the_heading(self):
        """mutants() 의 수는 questions 첫 줄의 수다(goethe-playground runner.mutant_count 의 약속)."""
        f = Files("as")
        vocab, feat, _ = f.load()
        code, out = cli({"vending.goethe": f.texts["vocab"], "vend_table.goethe": f.texts["feature"],
                         "vending.world": f.texts["world"]}, "questions", "vend_table.goethe", "--world",
                        "vending.world")
        self.assertIn(f"변이 {len(mutants(vocab, feat))}개를 만들었습니다", out)


class DoesMutants(unittest.TestCase):
    """결정 172: does 의 갱신 하나를 지우는 변이와 increases by·decreases by 를 맞바꾸는 변이."""

    def test_delete_every_update_and_swap_the_sign(self):
        f = Files()
        self.assertEqual(ops(f, "update"), [
            ("lifecycle #1 의 does machine.credit", "machine.credit 을(를) 바꾸지 않음"),
            ("lifecycle #2 의 does machine.credit", "machine.credit 을(를) 바꾸지 않음"),
            ("lifecycle #3 의 does machine.credit", "machine.credit 을(를) 바꾸지 않음")])
        # 수 필드의 becomes 는 지우는 변이만 만든다(결정 183 의 value 는 열거·예·아니오 필드만)
        self.assertEqual(ops(f, "sign"), [("lifecycle #1 의 does machine.credit", "increases by → decreases by")])

    def test_decreases_by_swaps_to_increases_by(self):
        f = Files().edit("feature", "machine.credit increases by coin since guard",
                         "machine.credit decreases by coin since guard")
        self.assertEqual(ops(f, "sign"), [("lifecycle #1 의 does machine.credit", "decreases by → increases by")])

    def test_for_every_update_is_one_update(self):
        f = Files("pantry")
        self.assertEqual(ops(f, "update"), [("lifecycle #1 의 does order.picked", "order.picked 을(를) 바꾸지 않음")])
        self.assertEqual(ops(f, "sign"), [("lifecycle #1 의 does order.picked", "increases by → decreases by")])

    def test_the_deleted_field_shows_on_both_sides(self):
        """지운 갱신의 필드는 변이 쪽에도 'total 1 → 1' 처럼 보인다."""
        f = Files("tally")
        code, out = cli({"tally.goethe": f.texts["vocab"], "count.goethe": f.texts["feature"],
                         "tally.world": f.texts["world"]}, "questions", "count.goethe", "--world", "tally.world")
        self.assertIn("대상: reactions #3 의 does tally.total", out)
        block = out[out.index("대상: reactions #3 의 does tally.total"):]
        self.assertIn("total 1 → 0", block.split("변이     :")[0])
        self.assertIn("total 1 → 1", block.split("변이     :")[1].split("\n")[0])

    def test_reactions_and_word_fields_too(self):
        """reactions 표의 갱신과 열거·예·아니오 필드의 becomes(결정 177)도 지우는 변이가 생긴다."""
        self.assertIn(("reactions #1 의 does tally.total", "increases by → decreases by"), ops(Files("tally"), "sign"))
        targets = [t for t, _ in ops(Files("word"), "update")]
        self.assertIn("lifecycle #1 의 does machine.lit", targets)
        self.assertIn("lifecycle #2 의 does machine.lamp", targets)
        self.assertNotIn("machine.lit", " ".join(t for t, _ in ops(Files("word"), "sign")))

    def test_old_form_makes_no_does_mutants(self):
        """옛 꼴에는 does 가 없어 변이 연산자와 수가 그대로다(place_order 35개, 결정 140)."""
        ms = old_form_mutants("place_order.goethe", "commerce.goethe", "small.world")
        self.assertEqual(len(ms), 35)
        self.assertFalse({"update", "sign", "as"} & {m[4] for m in ms})


class DoesMutantSpots(unittest.TestCase):
    """결정 172: 변이는 이름이 가리키는 갱신 하나만 바꾼다(그 갱신이 행의 첫 갱신이 아니어도)."""

    def swapped(self):
        return Files("as").edit("feature", "machine.credit increases by coin since guard; machine.coins becomes "
                                "(machine.credit + coin) divided by 100 rounded down to 1 as pieces since guard",
                                "machine.coins becomes (machine.credit + coin) divided by 100 rounded down to 1 as pieces "
                                "since guard; machine.credit increases by coin since guard")

    def test_sign_changes_the_named_update(self):
        vocab, feat, _ = self.swapped().load()
        got = [m for m in mutants_with_operator(vocab, feat) if m[4] == "sign"]
        self.assertEqual([m[0] for m in got], ["lifecycle #1 의 does machine.credit"])
        self.assertEqual([(u["field"], u["op"]) for u in got[0][3].rows[0]["does"]], [("coins", "="), ("credit", "-")])

    def test_update_drops_the_named_update(self):
        vocab, feat, _ = self.swapped().load()
        got = {m[0]: m[3] for m in mutants_with_operator(vocab, feat) if m[4] == "update"}
        self.assertEqual([u["field"] for u in got["lifecycle #1 의 does machine.credit"].rows[0]["does"]], ["coins"])
        self.assertEqual([u["field"] for u in got["lifecycle #1 의 does machine.coins"].rows[0]["does"]], ["credit"])


class StoreMembers(unittest.TestCase):
    """결정 173: 담는 자리의 값은 그 타입의 값이다. 구간 산술이 눈금을 따지고, 탐색이 한계와 같은 자리에서 소속을 본다."""

    def test_off_grid_stores_have_no_basis(self):
        got = messages(Files("grid"))
        basis = [m for c, m in got if c == "no-basis"]
        self.assertIn("lifecycle #2: does 의 Machine.credit: 새 값이 Won 의 값(0~5000, step 100)이 아닐 수 있는데 since "
                      "근거가 없습니다(새 값의 범위 150~150, 150 의 배수)", basis)
        self.assertIn("lifecycle #3: 내보내는 사건 Returned 의 값 coin: 새 값이 Coin 의 값(one of 100, 500, 1000)이 아닐 수 "
                      "있는데 since 근거가 없습니다(새 값의 범위 200~200, 200 의 배수)", basis)
        self.assertTrue(any(m.startswith("정의 half: 결과가 Won 의 값") for m in basis))
        reached = " ".join(m for c, m in got if c in ("negative-reached", "negative"))
        self.assertIn("Paid 의 amount 의 값 150 이(가) Won 의 값이 아닙니다(0~5000, step 100)", reached)
        self.assertIn("Returned 의 coin 의 값 200 이(가) Coin 의 값이 아닙니다(one of 100, 500, 1000)", reached)
        self.assertIn("정의 half 의 값 150 이(가) Won 의 값이 아닙니다", reached)

    def test_on_grid_stores_are_confirmed_by_type(self):
        """받은 coin(Coin 의 값은 100 의 배수)을 담거나 더하면 눈금 위다. 1행의 since guard 는 위 한계에만 쓰인다."""
        f = (Files("grid").edit("feature", "| machine.credit becomes 150                   | Paid(amount: 150) |",
                                "| machine.credit becomes coin                  | Paid(amount: coin) |")
             .edit("feature", "Returned(coin: 200)", "Returned(coin: 100)")
             .edit("vocab", "  is 150", "  is 1500"))
        self.assertEqual([c for c, _ in messages(f)], [])

    def test_rounding_unit_is_the_grid(self):
        good = Files("grid").edit("feature", "Paid(amount: 150)", "Paid(amount: coin divided by 2 rounded down to 100)")
        bad = Files("grid").edit("feature", "Paid(amount: 150)", "Paid(amount: coin divided by 2 rounded down to 1)")
        good_basis = [m for c, m in messages(good) if c == "no-basis" and "Paid" in m]
        bad_basis = [m for c, m in messages(bad) if c == "no-basis" and "Paid" in m]
        self.assertEqual(good_basis, [])
        self.assertEqual(len(bad_basis), 1)
        self.assertIn("Won 의 값(0~5000, step 100)이 아닐 수 있는데", bad_basis[0])

    def test_one_of_counts_the_value_set(self):
        """one of 타입에 담는 식은 가질 수 있는 값의 모임을 세어 모두 그 타입의 값이면 타입으로 확인된다(결정 178).
        받은 coin 을 그대로 다시 내보내면 근거가 필요 없다. 세면 그 타입의 값이 아닌 값이 있으면 지금처럼 no-basis 다."""
        def returned(expr):
            f = Files("grid").edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                                   f"| machine.credit increases by coin since guard | Returned(coin: {expr}) |")
            return [m for c, m in messages(f) if c == "no-basis" and "Returned" in m and "lifecycle #1" in m]
        for expr in ("coin", "coin as KRW", "smaller of coin and 500", "larger of coin and 500", "(coin + 500) - 500"):
            with self.subTest(expr):
                self.assertEqual(returned(expr), [])
        got = returned("larger of coin and 200")     # 200, 500, 1000 가운데 200 은 Coin 의 값이 아니다
        self.assertEqual(len(got), 1)
        self.assertIn("Coin 의 값(one of 100, 500, 1000)이 아닐 수 있는데", got[0])
        got = returned("coin + 400")     # 1400 은 한계 밖이다
        self.assertEqual(len(got), 1)
        self.assertIn("100~1000", got[0])

    def paid(self, amount):
        f = Files("grid").edit("feature", "Paid(amount: 150)", f"Paid(amount: {amount})")
        return [m for c, m in messages(f) if c == "no-basis" and "Paid" in m]

    def test_grid_rules(self):
        """since 와 as 는 안의 눈금, larger of·smaller of 와 더하기는 최대공약수, times 는 곱이다(결정 173 의 2)."""
        for amount, grid in (("coin since guard", None), ("larger of coin and 150", 50), ("smaller of 150 and coin", 50),
                             ("coin + 150", 50), ("50 times 2", None), ("coin times 3", None), ("150 times 2", None)):
            with self.subTest(amount):
                got = self.paid(amount)
                if grid is None:
                    self.assertEqual(got, [])
                else:
                    self.assertEqual(len(got), 1)
                    self.assertIn(f", {grid} 의 배수)", got[0])

    def test_as_keeps_the_inner_grid(self):
        """as 는 단위만 바꾸고 눈금은 안의 식의 것이다. 받은 coin(눈금 100)을 pts(step 100)로 바꿔 담으면 확인된다."""
        f = (Files("grid").edit("vocab", "type Coin is", "type Pts  is integer pts, between 0 and 5000 inclusive, step 100\ntype Coin is")
             .edit("vocab", "event Bonus(machine)", "event Scored(machine, pts: Pts)\nevent Bonus(machine)")
             .edit("feature", "emitted  : Returned, Paid", "emitted  : Returned, Paid, Scored")
             .edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                   "| machine.credit increases by coin since guard | Scored(pts: coin as pts) |"))
        self.assertEqual([m for c, m in messages(f) if c == "no-basis" and "Scored" in m], [])
        g = f.edit("feature", "Scored(pts: coin as pts)", "Scored(pts: coin divided by 2 rounded down to 1 as pts)")
        self.assertEqual(len([m for c, m in messages(g) if c == "no-basis" and "Scored" in m]), 1)

    def test_one_of_grid_is_the_gcd(self):
        """one of 타입의 눈금은 값들의 최대공약수다(가장 작은 값이 아님). Coin 이 one of 200, 300 이면 눈금 100 이라
        step 200 인 Won 에 담을 근거가 없다."""
        f = (Files("grid").edit("vocab", "step 100", "step 200").edit("vocab", "one of 100, 500, 1000", "one of 200, 300")
             .edit("vocab", "  is 150", "  is 1600").edit("world", "values Coin: 100, 500, 1000", "values Coin: 200, 300")
             .edit("feature", "| machine.credit becomes 150                   | Paid(amount: 150) |",
                   "| machine.credit becomes coin                  | Paid(amount: 200) |")
             .edit("feature", "Returned(coin: 200)", "Returned(coin: 300)"))
        basis = [m for c, m in messages(f) if c == "no-basis"]
        self.assertEqual(len(basis), 1, basis)
        self.assertIn("lifecycle #2: does 의 Machine.credit: 새 값이 Won 의 값(0~5000, step 200)이 아닐 수 있는데", basis[0])
        self.assertIn("100 의 배수", basis[0])

    def test_contiguous_one_of_is_like_a_step(self):
        """one of 가 0 에서 센 눈금의 한 토막(100, 200, 300)이면 step 처럼 보아, 받은 coin 을 그대로 내보내면 확인된다."""
        f = (Files("grid").edit("vocab", "one of 100, 500, 1000", "one of 100, 200, 300")
             .edit("world", "values Coin: 100, 500, 1000", "values Coin: 100, 200, 300")
             .edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                   "| machine.credit increases by coin since guard | Returned(coin: coin) |")
             .edit("feature", "Returned(coin: 200)", "Returned(coin: 100)"))
        self.assertEqual([m for c, m in messages(f) if c == "no-basis" and "Returned" in m], [])

    def test_effect_member_needs_an_always_zero_effect(self):
        """효과는 더하고 빼기만 하므로 조건 없는 행의 효과가 한계 안인 것은 양이 늘 0 일 때뿐이다. 띄엄띄엄한 one of
        필드에 늘 0 인 양을 더하면 값의 모임을 세어 타입으로 확인된다(결정 178). 양의 모임을 세지 못하면(나누기는 세지
        않음) 지금처럼 effect-any-member 다(그 밖은 effect-any 가 먼저 남)."""
        def bonus(amount):
            f = (Files("grid").edit("vocab", "  credit : Won (changes)", "  credit : Won (changes)\n  coins  : Coin (changes)")
                 .edit("vocab", "effect: machine credit increases by 50", f"effect: machine coins increases by {amount}")
                 .edit("world", "machine m1: credit 0", "machine m1: credit 0, coins 100")
                 .edit("feature", "emitted  : Returned, Paid", "emitted  : Returned, Paid, Bonus")
                 .edit("feature", "| machine.credit becomes 0                     | Returned(coin: 200) |",
                       "| machine.credit becomes 0                     | Bonus()             |"))
            return [m for c, m in messages(f) if c == "no-basis" and "Bonus" in m]
        self.assertEqual(bonus("0"), [])
        basis = bonus("0 divided by 100 rounded down to 1")
        self.assertEqual(len(basis), 1, basis)
        self.assertIn("조건 없는 행 #3 이(가) 내보내므로 타입으로 확인되어야 하는데 새 값이 Coin 의 값(one of 100, 500, "
                      "1000)이 아닐 수 있습니다", basis[0])

    def test_effects_are_checked_like_limits(self):
        """효과가 바꾼 필드도 담는 자리다. 조건 있는 행이 내보낸 효과(새 꼴의 행)와 6칸 행의 효과 모두 탐색이 본다."""
        f = (Files("grid").edit("feature", "emitted  : Returned, Paid", "emitted  : Returned, Paid, Bonus")
             .edit("feature", "| machine.credit becomes 150                   | Paid(amount: 150) |",
                   "| nothing                                      | Bonus()           |"))
        reached = [m for c, m in messages(f) if c == "negative-reached"]
        self.assertTrue(any("Machine(m1).credit 의 값" in m and "Won 의 값이 아닙니다" in m for m in reached), reached)
        six = Files("till").edit("vocab", "effect: machine credit increases by 500", "effect: machine credit increases by 50")
        reached = [m for c, m in messages(six) if c == "negative-reached"]
        self.assertTrue(any("Machine(m1).credit 의 값 50 이(가) Won 의 값이 아닙니다" in m for m in reached), reached)

    def test_instance_lines_are_members(self):
        errs = Files("grid", world="grid_off.world").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 credit 의 값 150 이(가) Won 의 값이 아닙니다(0~5000, step 100)", reason(errs))
        # 적지 않은 바뀌는 수 필드의 0 도 그 타입의 값이어야 한다
        f = (Files("grid").edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                                "type Coin is integer KRW, one of 100, 500, 1000\ntype Lvl is integer, one of -100, 100")
             .edit("vocab", "  credit : Won (changes)", "  credit : Won (changes)\n  lvl    : Lvl (changes)")
             .edit("feature", "| machine.credit becomes 0                     |",
                   "| machine.credit becomes 0; machine.lvl becomes 100 |"))
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 lvl 의 값 0 이(가) Lvl 의 값이 아닙니다(one of -100, 100)", reason(errs))

    def test_the_values_line_uses_the_same_words(self):
        """범위의 values 줄의 소속 검사(C-37 다)와 같은 글을 쓴다."""
        errs = Files("grid").edit("world", "values Coin: 100, 500, 1000", "values Coin: 100, 200").errors()
        self.assertEqual(codes(errs), ["world-values"])
        self.assertIn("one of 100, 500, 1000", reason(errs))

    def test_item_values_are_members(self):
        """인스턴스 줄의 항목(A x 3)의 수도 담는 자리다. 새 꼴은 한계와 그 타입의 값을 본다(필드를 그 타입의 눈금 위로 세는
        구간 산술이 그것에 기댄다). 옛 꼴은 항목의 수를 보지 않는다(old_form_items_are_unchecked)."""
        def step():
            return Files("pantry").edit("vocab", "type Qty is integer, between 0 and 9 inclusive",
                                        "type Qty is integer, between 0 and 8 inclusive, step 2")
        errs = step().edit("world", "A x 2, B x 1", "A x 2, B x 3").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 quantity 의 값 3 이(가) Qty 의 값이 아닙니다(0~8, step 2)", reason(errs))
        errs = Files("pantry").edit("world", "A x 2, B x 1", "A x 2, B x 20").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 quantity 의 값 20 이(가) Qty 의 한계 0~9 밖입니다", reason(errs))
        step().edit("world", "A x 2, B x 1", "A x 2, B x 4").load()

    def test_old_form_items_are_unchecked(self):
        d = prototype_copy("place_order.goethe", "commerce.goethe", "small.world")
        cwd = os.getcwd()
        try:
            os.chdir(d)
            with open("small.world", encoding="utf-8") as fh:
                w = fh.read()
            with open("small.world", "w", encoding="utf-8") as fh:
                fh.write(w.replace("order o1: checkout k1, A x 2, B x 1", "order o1: checkout k1, A x 2, B x 99"))
            load("place_order.goethe", None)
        finally:
            os.chdir(cwd)
            shutil.rmtree(d, True)


class EnumTypes(unittest.TestCase):
    """결정 174: 서로 다른 열거끼리의 equals, is not, is one of 는 expr-kind 다. 맨 이름은 다른 쪽 열거의 값이어야 하고,
    타입을 아는 양쪽은 값의 모임이 같아야 한다(차례는 가리지 않음). C-44 의 결정 200 이 견주기를 "겹치지 않는 열거끼리는
    오류"로, 담기를 "값의 모임이 담는 타입에 들면 받음"으로 좁혔다(test_typed_sides_need_a_common_value)."""

    def vend(self):
        return (Files().edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                             "type Coin is integer KRW, one of 100, 500, 1000\ntype Stage is one of Collecting, Idle\n"
                             "type Mood is one of Idle, Busy")
                .add("vocab", "\ndefine stage(machine: Machine) : Stage\n  is machine.state\n"
                              "\ndefine mood(machine: Machine) : Mood\n  is Idle\n"))

    def shaded(self):
        """vend 에 상태와 겹치는 값이 없는 열거 Shade 와 그 값을 돌려주는 정의 shade 를 더한 사본(C-44, 결정 200)."""
        return (self.vend().edit("vocab", "type Mood is one of Idle, Busy", "type Mood is one of Idle, Busy\ntype Shade is one of Dark, Lit")
                .add("vocab", "\ndefine shade(machine: Machine) : Shade\n  is Dark\n"))

    def always(self, f, src):
        return f.edit("feature", "  I2  for every machine in machines: machine.credit less than price",
                      f"  I2  for every machine in machines: {src}")

    def test_bare_names_belong_to_the_other_side(self):
        for src, name in (("machine.state equals Busy", "Busy"), ("machine.state is not Busy", "Busy"),
                          ("machine.state is one of Idle, Busy", "Busy"),
                          ("mood(machine: machine) equals Collecting", "Collecting")):
            with self.subTest(src):
                errs = self.always(self.vend(), src).errors()
                self.assertEqual(codes(errs), ["expr-kind"])
                self.assertIn(f"{name} 은(는)", reason(errs))
                self.assertIn("같은 열거의 값끼리 견줍니다", reason(errs))

    def test_typed_sides_need_a_common_value(self):
        """C-37 라에서는 값의 모임이 다른 Mood(Idle, Busy)와 상태(Idle, Collecting)를 견주면 오류였다. C-44 의 결정 200 부터는
        값이 하나라도 겹치면 받고, 겹치지 않는 열거끼리만 오류다."""
        for src in ("mood(machine: machine) equals machine.state", "machine.state is not mood(machine: machine)"):
            with self.subTest(src):
                self.always(self.vend(), src).load()
        errs = self.always(self.shaded(), "shade(machine: machine) equals machine.state").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        self.assertIn("shade(…)(Dark, Lit) 와(과) machine.state(Idle, Collecting) 은(는) 겹치는 값이 없는 열거",
                      reason(errs))

    def test_same_values_in_another_order_are_the_same_enum(self):
        for src in ("stage(machine: machine) equals machine.state", "machine.state is one of Idle",
                    "not (machine.state equals Collecting)", "mood(machine: machine) is one of Idle, Busy",
                    "Idle equals Idle", "Idle equals Collecting", "Idle is one of Idle, Collecting"):
            with self.subTest(src):
                self.always(self.vend(), src).load()

    def test_received_values_and_rows(self):
        """받는 사건의 값(Shop 의 kind : Kind)과 표의 when 칸도 같은 규칙이다. 같은 열거의 값끼리면 받는다."""
        errs = Files("kinds").errors()
        self.assertEqual(codes(errs), ["expr-kind"] * 4)
        self.assertIn("Idle 은(는) kind 의 값(Cash, Card)이 아닙니다", reason(errs))
        for new in ("| kind equals Card             |", "| kind is one of Cash, Card    |"):
            with self.subTest(new):
                errs = Files("kinds").edit("feature", "| kind equals Idle             |", new).errors()
                self.assertEqual(codes(errs), ["expr-kind"] * 3)
                self.assertNotIn("kind 의 값", reason(errs))
        errs = Files("kinds").edit("feature", "| kind equals Idle             |", "| kind is one of Cash, Idle    |").errors()
        self.assertIn("Idle 은(는) kind 의 값(Cash, Card)이 아닙니다", reason(errs))

    def test_emitted_values_are_of_their_enum(self):
        """내보내는 사건의 열거 값도 그 타입의 값이다(결정 174 의 3): 맨 이름은 그 값 가운데 하나, 경로는 값의 모임이 같다."""
        def paid(value):
            return (Files("kinds").edit("vocab", "event Refund(machine)\n", "event Refund(machine)\nevent Paid(machine, kind: Kind)\n")
                    .edit("feature", "emitted  : nothing", "emitted  : Paid")
                    .edit("feature", "| 3 | Collecting       | Refund | any                          | Idle       | machine.credit becomes 0 | nothing |",
                          f"| 3 | Collecting       | Refund | any                          | Idle       | machine.credit becomes 0 | Paid(kind: {value}) |")
                    .errors())
        for value in ("Idle", "machine.state"):
            with self.subTest(value):
                errs = paid(value)
                self.assertEqual(codes(errs), ["expr-kind"] * 5)
                self.assertIn(f"{value} 은(는) 사건 Paid 의 값 kind(Kind)이 될 수 없습니다", reason(errs))
        self.assertEqual(codes(paid("Card")), ["expr-kind"] * 4)

    def test_old_form_is_unchanged(self):
        """옛 꼴은 다른 엔티티의 열거 값과 견주어도 지금처럼 받는다(결정 140)."""
        d = prototype_copy("place_order.goethe", "commerce.goethe", "small.world")
        try:
            path = os.path.join(d, "place_order.goethe")
            with open(path, encoding="utf-8") as fh:
                t = fh.read()
            assert "always\n" in t
            t = t.replace("always\n", "always\n  I9  for every order in orders: not (order.state equals Refunded)\n"
                                      "      requires checked\n", 1)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(t)
            cwd = os.getcwd()
            os.chdir(d)
            try:
                load("place_order.goethe", None)
            finally:
                os.chdir(cwd)
        finally:
            shutil.rmtree(d, True)


class OneOfNumbers(unittest.TestCase):
    """결정 175: is one of 의 왼쪽이 수이면 정수 리터럴의 목록을 받는다. 리터럴은 왼쪽의 단위를 받는다(결정 131)."""

    def guard(self, src):
        return Files().edit("feature", "| (machine.credit + coin) less than price       |", f"| {src:<45} |")

    def test_the_tree_holds_integers(self):
        vocab, feat, _ = self.guard("coin is one of -100, 500").load()
        self.assertEqual(feat.rows[0]["guard"], ("oneof", ("var", "coin"), [-100, 500]))

    def test_rows_read_the_received_value(self):
        vocab, feat, world = Files("tally").edit("feature", "| (tally.total + amount) at most 3        |",
                                                 "| tally.total is one of 0, 1              |").edit(
            "feature", "| not ((tally.total + amount) at most 3)  |", "| not (tally.total is one of 0, 1)        |").load()
        m = Model(vocab, feat, world)
        self.assertEqual(exploration_problems(m, explore(m)), [])

    def test_errors(self):
        for src, code, why in (("coin is one of 100, Idle", "expr-syntax", "oneof-values"),
                               ("machine.state is one of Idle, 0", "expr-syntax", "oneof-values"),
                               ("coin is one of 1.5", "expr-syntax", "fraction")):
            with self.subTest(src):
                errs = self.guard(src).errors()
                self.assertEqual(codes(errs), [code])
                self.assertEqual(errs[0][1].params.get("why"), why)
        for src, words in (("machine.state is one of 0", "is one of 뒤의 정수 리터럴은 수와 견줍니다"),
                           ("coin is one of Idle", "수와 견줄 때는 정수 리터럴을 씁니다")):
            with self.subTest(src):
                errs = self.guard(src).errors()
                self.assertEqual(codes(errs), ["expr-kind"])
                self.assertIn(words, reason(errs))

    def test_units_follow_the_left_side(self):
        """리터럴에는 단위를 적지 않는다. 왼쪽이 KRW 든 단위 없는 수든 받는다."""
        self.guard("coin is one of 100, 500").load()
        Files("tally").edit("feature", "| (tally.total + amount) at most 3        |",
                            "| amount is one of 1                      |").load()

    def test_old_form_still_needs_names(self):
        """옛 꼴의 is one of 는 지금처럼 이름만 받는다(결정 140)."""
        d = prototype_copy("place_order.goethe", "commerce.goethe", "small.world")
        try:
            path = os.path.join(d, "place_order.goethe")
            with open(path, encoding="utf-8") as fh:
                t = fh.read()
            t = t.replace("always\n", "always\n  I9  for every order in orders: order.state is one of 1, 2\n"
                                      "      requires checked\n", 1)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(t)
            cwd = os.getcwd()
            os.chdir(d)
            try:
                with self.assertRaises(GoetheError) as cm:
                    load("place_order.goethe", None)
            finally:
                os.chdir(cwd)
            self.assertEqual([x.params.get("why") for x in cm.exception.diagnostics], ["need-name"])
        finally:
            shutil.rmtree(d, True)


class NamedLifecycleField(unittest.TestCase):
    """결정 176: 이름 붙은 열거 타입의 필드도 생애 주기 필드다. 상태의 차례는 type 줄의 차례다."""

    def test_a_named_enum_field_is_the_lifecycle_field(self):
        vocab, feat, world = Files("phase").load()
        self.assertEqual((vocab.state_field, vocab.states), ("state", ["Idle", "Collecting"]))
        self.assertEqual(Files("phase").problems(), [])
        m = Model(vocab, feat, world)
        self.assertEqual(m.initial()[0], ("Idle",))

    def test_the_type_may_follow_the_entity(self):
        f = (Files().edit("vocab", "  state  : one of Idle, Collecting", "  state  : Phase")
             .add("vocab", "\ntype Phase is one of Idle, Collecting\n"))
        vocab, _, _ = f.load()
        self.assertEqual(vocab.states, ["Idle", "Collecting"])

    def test_light_with_a_named_color(self):
        inline = Files("light")
        vocab, feat, _ = inline.load()
        field = [nm for nm, sp in vocab.entities["Light"].fields if sp[0] == "enum"][0]
        values = dict(vocab.entities["Light"].fields)[field][1]
        named = (Files("light").edit("vocab", "entity Light", f"type Color is one of {', '.join(values)}\n\nentity Light")
                 .edit("vocab", f"  {field}", f"  {field}"))
        t = named.texts["vocab"]
        line = [ln for ln in t.splitlines() if ln.strip().startswith(f"{field}") and "one of" in ln][0]
        named.texts["vocab"] = t.replace(line, line[:line.index("one of")] + "Color")
        v2, f2, _ = named.load()
        self.assertEqual(v2.states, values)
        self.assertEqual(named.problems(), [])
        self.assertEqual([m[:2] for m in mutants(v2, f2)], [m[:2] for m in mutants(vocab, feat)])

    def test_other_named_types_are_not_lifecycle_fields(self):
        for ty, decl in (("Flag", "type Flag is yes or no"), ("Won", None)):
            with self.subTest(ty):
                f = Files().edit("vocab", "  state  : one of Idle, Collecting", f"  state  : {ty}")
                if decl:
                    f.edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                           f"type Coin is integer KRW, one of 100, 500, 1000\n{decl}")
                self.assertIn("unknown-subject", codes(f.errors()))

    def test_the_world_does_not_write_a_named_state(self):
        errs = Files("phase").edit("world", "machine m1: credit 0", "machine m1: credit 0, state Idle").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("생애 주기의 상태", reason(errs))

    def test_a_headless_lifecycle_still_needs_an_inline_one_of(self):
        """머리줄에 경로가 없는 lifecycle 은 지금처럼 첫 괄호 안의 one of 필드를 고른다(남은 질문)."""
        f = Files("phase").edit("feature", "lifecycle Machine.state                       resting",
                                "lifecycle                                     resting")
        self.assertIn("no-lifecycle-field", codes(f.errors()))

    def test_old_form_keeps_unknown_subject(self):
        """옛 꼴은 type 줄을 버리므로 이름 붙은 열거 필드는 지금처럼 생애 주기의 대상이 아니다(결정 140)."""
        files = {
            "v.goethe": "vocabulary Box\n\ntype Phase is one of Idle, Busy\n\nentity Machine\n  state : Phase\n\n"
                        "event Go(machine)\n",
            "f.goethe": "feature F                                     uses Box\nunapproved\n\nassumes\n  none\n\n"
                        "observes\n  received : Go\n  emitted  : nothing\n  state    : Machine.state\n\n"
                        "lifecycle Machine.state                       resting: Idle, Busy\n"
                        "  | # | in   | on | when   | next | emits   |\n  | 1 | Idle | Go | always | Busy | nothing |\n"
                        "  | 2 | Busy | Go | ignored |\n  requires checked\n\nalways\n  none\n\nwithin\n  none\n\n"
                        "policy\n  none\n\ndelegated\n  none\n\noutside\n  none\n",
            "w.world": "world w\n  machine m1: \n",
        }
        code, out = cli(files, "check", "f.goethe", "--world", "w.world")
        self.assertEqual(code, 2, out)
        self.assertIn("lifecycle 의 대상 Machine.state 이(가) 어휘에 없습니다", out)


class WordBecomes(unittest.TestCase):
    """결정 177: does 의 becomes 는 열거 필드와 예·아니오 필드에도 그 타입의 값을 담는다."""

    def test_becomes_on_yes_no_and_enum_fields(self):
        f = Files("word")
        self.assertEqual(f.problems(), [])
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        st = m.initial()
        tr = [t for t in m.core.transitions if t.id == "1"][0]
        r = safe_step(m, st, "Insert", "m1", args=(("coin", 100),))
        obs = m.observe(r.st)[1]
        self.assertEqual(obs["Machine.lit"], {"m1": "yes"})
        self.assertEqual(obs["Machine.lamp"], {"m1": "Dark"})
        self.assertTrue(tr.updates)

    def test_increases_by_is_only_for_numbers(self):
        for old, new in (("machine.lit becomes yes  ", "machine.lamp increases by 1"),
                         ("machine.lit becomes yes  ", "machine.lit decreases by yes")):
            with self.subTest(new):
                errs = Files("word").edit("feature", old, new).errors()
                self.assertEqual(codes(errs), ["row-update"])
                self.assertIn("becomes 로만 갱신합니다", reason(errs))

    def test_the_new_value_is_of_the_field_type(self):
        for new in ("machine.lit becomes 5", "machine.lit becomes Lit", "machine.lamp becomes yes",
                    "machine.lit becomes coin", "machine.lamp becomes Slow", "machine.lamp becomes Idle",
                    "machine.mode becomes machine.lamp", "machine.lit becomes (machine.credit less than price)"):
            with self.subTest(new):
                errs = Files("word").edit("feature", "machine.lit becomes yes  ", new).errors()
                self.assertEqual(codes(errs), ["expr-kind"])
                self.assertIn("의 새 값이 될 수 없습니다", reason(errs))

    def test_same_enum_sources_are_accepted(self):
        f = Files("word").edit("feature", "machine.lit becomes yes  ", "machine.lit becomes machine.lit")
        f.load()

    def test_since_is_for_numbers(self):
        errs = Files("word").edit("feature", "machine.lit becomes yes  ", "machine.lit becomes yes since guard").errors()
        self.assertEqual(codes(errs), ["row-update"])
        self.assertIn("since 근거를 붙이지 않습니다", reason(errs))

    def test_a_condition_is_refused_while_reading(self):
        """becomes 의 새 값에 조건은 어느 필드에도 담지 않는다(결정 161). 필드를 모르는 읽을 때 막으므로, 수 필드든 예·아니오
        필드든 같은 행 밖의 다른 오류(여기서는 3행의 row-update)와 함께 알린다."""
        for old, new in (("machine.credit becomes 0; machine.lamp", "machine.credit becomes (machine.credit equals 0); machine.lamp"),
                         ("machine.lit becomes yes  ", "machine.lit becomes (machine.credit less than price)")):
            with self.subTest(new):
                f = (Files("word").edit("feature", old, new)
                     .edit("feature", "machine.lit becomes no ", "machine.lit becomes no since guard "))
                errs = f.errors()
                self.assertEqual(codes(errs), ["expr-kind", "row-update"])
                self.assertIn("은(는) 조건이라 becomes 의 새 값이 될 수 없습니다", reason(errs))

    def test_instances_do_not_share_value_names(self):
        """식의 맨 이름은 인스턴스를 먼저 가리키므로(model.ev), 새 꼴의 범위는 열거 값이나 yes, no 와 같은 이름의 인스턴스를
        받지 않는다. 받으면 machine.lamp becomes Lit 이 인스턴스를 담는다. 옛 꼴은 그대로 받는다."""
        for name in ("Lit", "Fast", "Collecting", "yes"):
            with self.subTest(name):
                errs = Files("word").edit("world", "machine m1:", f"machine {name}:").errors()
                self.assertEqual(codes(errs), ["world-field"])
                self.assertIn(f"인스턴스 이름 {name} 이(가) 열거 값이나 예·아니오 값의 이름과 같습니다", reason(errs))
        d = prototype_copy("place_order.goethe", "commerce.goethe", "small.world")
        cwd = os.getcwd()
        try:
            os.chdir(d)
            with open("small.world", encoding="utf-8") as fh:
                w = fh.read()
            with open("small.world", "w", encoding="utf-8") as fh:
                fh.write(w.replace("o1", "Paid"))
            load("place_order.goethe", None)
        finally:
            os.chdir(cwd)
            shutil.rmtree(d, True)

    def test_other_kinds_are_still_refused(self):
        f = (Files("word").edit("vocab", "  mode   : one of Slow, Fast (changes)",
                                "  mode   : one of Slow, Fast (changes)\n  peer   : Machine (changes)")
             .edit("world", "mode Slow", "mode Slow, peer m1")
             .edit("feature", "machine.lit becomes yes  ", "machine.peer becomes machine"))
        errs = f.errors()
        self.assertEqual(codes(errs), ["row-update"])
        self.assertIn("수, 열거, 예·아니오 필드가 아닙니다", reason(errs))

    def test_the_world_writes_changed_named_enums(self):
        errs = Files("word").edit("world", ", lamp Dark", "").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 lamp 의 값이 없습니다", reason(errs))
        errs = Files("word").edit("world", "lamp Dark", "lamp Purple").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 lamp 의 값 Purple 이(가) 어휘에 없습니다", reason(errs))

    def test_audit_lists_word_states(self):
        self.assertEqual(spread(["no", "yes"]), "no, yes")
        self.assertEqual(spread([0, 100, 200]), "0부터 200까지 100 간격 3개")

    def test_reactions_rows_take_becomes_too(self):
        f = (Files("tally").edit("vocab", "  total : Count (changes)", "  total : Count (changes)\n  full  : yes or no (changes)")
             .edit("world", "tally t1: total 0", "tally t1: total 0, full no")
             .edit("feature", "| nothing                                     | Full()", "| tally.full becomes yes                      | Full()"))
        self.assertEqual(f.problems(), [])

    def test_impl_observes_word_fields_by_name(self):
        """test --impl 의 observe() 는 바뀌는 예·아니오 필드를 "yes", "no" 로 돌려준다(docs/guide-ai.md 의 observe 주석)."""
        files = {
            "lamp.goethe": "vocabulary Lamp                               owner: human  grammar: 2\n\n"
                           "entity Lamp\n  state : one of Red, Green\n  lit   : yes or no (changes)\n\n"
                           "event Tick(lamp)\nevent Turned(lamp)\n",
            "cycle.goethe": "feature Cycle                                 uses Lamp  grammar: 2\nunapproved\n\n"
                            "assumes\n  none\n\nobserves\n  received : Tick\n  emitted  : Turned\n"
                            "  state    : Lamp.state, Lamp.lit\n\n"
                            "lifecycle Lamp.state                          resting: Red, Green\n"
                            "  | # | in    | on   | when | next  | does                 | emits    |\n"
                            "  | 1 | Red   | Tick | any  | Green | lamp.lit becomes yes | Turned() |\n"
                            "  | 2 | Green | Tick | any  | Red   | lamp.lit becomes no  | Turned() |\n"
                            "  requires checked\n\nalways\n"
                            "  I1  for every lamp in lamps: whenever lamp.state equals Green: lamp.lit equals yes\n"
                            "      requires checked\n\nwithin\n  none\n\npolicy\n  none\n\ndelegated\n  none\n\n"
                            "outside\n  none\n",
            "w.world": "world lamp\n  lamp l1: lit no\n",
        }
        impl = ("class Service:\n    def __init__(self, world):\n        self.s, self.lit = 'Red', 'no'\n"
                "    def observe(self):\n        return {'Lamp.state': {'l1': self.s}, 'Lamp.lit': {'l1': self.lit}}\n"
                "    def handle(self, event, lid):\n"
                "        self.s, self.lit = ('Green', 'yes') if self.s == 'Red' else ('Red', 'no')\n"
                "        return [('Turned', lid)]\n")
        code, out = cli(dict(files, **{"impl.py": impl}), "test", "cycle.goethe", "--impl", "impl.py", "--world", "w.world")
        self.assertEqual(code, 0, out)
        wrong = impl.replace("('Green', 'yes')", "('Green', 'no')")
        code, out = cli(dict(files, **{"impl.py": wrong}), "test", "cycle.goethe", "--impl", "impl.py", "--world", "w.world")
        self.assertEqual(code, 1, out)
        self.assertIn("lit no → yes", out)


if __name__ == "__main__":
    unittest.main()
