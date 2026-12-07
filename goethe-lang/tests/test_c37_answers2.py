# -*- coding: utf-8 -*-
"""goethe 2 1단계의 라(C-37 라): 소유자가 2026-12-07 오후에 정한 열(결정 178~187) 가운데 판정이나 출력을 바꾸는 다섯.

  cd goethe-lang
  python3 -m unittest tests.test_c37_answers2

PR #172 의 남은 질문 (1)의 1, 6, 8, 9, 13 이다. 모두 새 꼴(grammar: 2)에서만 바뀌고, 옛 꼴의 판정과 기존 진술의
질문 수는 그대로다. 나머지 다섯(179, 180, 182, 185, 186)은 지금의 꼴을 확인한 것이라 그것을 지키는 시험은
test_c37_answers.py 에 있다. 다만 186 의 3(독립 검토가 찾아 더한 것)은 판정을 바꾸고 아래 YesNoDefineNames 가 본다.
  178  one of 타입에 담는 식은 가질 수 있는 값의 모임을 세어 모두 그 타입의 값이면 타입으로 확인한다
  181  새 꼴의 범위는 이름 붙은 열거 필드를 바뀌든 아니든 적는다
  183  questions 가 열거·예·아니오 필드의 becomes 를 그 타입의 다른 값으로 바꾼 변이를 만든다
  184  효과의 as 는 그 기능이 내보내는 사건의 효과만 목록에 올리고 변이를 만든다
  187  step 이 1 보다 큰 타입에 담는 as 변이는 상수를 그 step 만큼 바꾼다
출력째로 지키는 것은 적합성 사례 c37-value-set, c37-world-named-enum, c37-table-questions-word, c37-questions-as-step 이다.
그 뒤의 독립 검토가 찾은 것은 MultiEventRows(on 칸에 사건이 여럿인 행의 묶음, 결정 113)와 YesNoDefineNames 가 본다.
"""
import sys
import unittest

from tests import conformance
from tests.test_c37_answers import messages, old_form_mutants, ops
from tests.test_c37_tables import Files, cli, codes, reason

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import numeric  # noqa: E402
from goethe_lang.questions import as_sites, mutants  # noqa: E402


def returned(expr):
    """grid 의 1행이 받은 coin 으로 만든 값을 Returned(coin: …)로 내보낼 때 그 값의 no-basis 글."""
    f = Files("grid").edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                           f"| machine.credit increases by coin since guard | Returned(coin: {expr}) |")
    return [m for c, m in messages(f) if c == "no-basis" and "Returned" in m and "lifecycle #1" in m]


def with_coins(f):
    """grid 의 Machine 에 one of 타입(Coin)의 바뀌는 필드 coins 를 더한다."""
    return (f.edit("vocab", "  credit : Won (changes)", "  credit : Won (changes)\n  coins  : Coin (changes)")
            .edit("world", "machine m1: credit 0", "machine m1: credit 0, coins 100"))


class ValueSets(unittest.TestCase):
    """결정 178: one of 타입에 담는 식의 값의 모임을 센다."""

    def test_received_coin_is_re_emitted_without_since(self):
        self.assertEqual(returned("coin"), [])

    def test_counted_operations(self):
        """리터럴, one of 타입의 이름, as, since, 더하기·빼기, times, larger of, smaller of 를 센다. 맨 since 는 근거가 있어
        세지 않으므로 식 안의 since 를 본다. smaller of coin and 2000 과 larger of coin and 0 은 larger 와 smaller 를
        바꿔 세면 그 타입의 값이 아니게 된다."""
        for expr in ("coin as KRW", "(coin since guard) + 0", "(coin + 500) - 500", "(coin times 1) + 0",
                     "smaller of coin and 1000", "larger of 100 and coin", "smaller of coin and 2000",
                     "larger of coin and 0"):
            with self.subTest(expr):
                self.assertEqual(returned(expr), [])

    def test_a_non_member_in_the_set_needs_a_basis(self):
        got = returned("smaller of coin and 200")      # 100, 200 가운데 200 은 Coin 의 값이 아니다
        self.assertEqual(len(got), 1)
        self.assertIn("Coin 의 값(one of 100, 500, 1000)이 아닐 수 있는데", got[0])

    def test_uncounted_operations_stay_narrow(self):
        """나누기와 나머지는 세지 않는다(가장 좁은 꼴). 그 값이 띄엄띄엄한 one of 에 들어도 지금처럼 근거가 필요하다."""
        got = returned("coin divided by 1 rounded down to 1")
        self.assertEqual(len(got), 1)
        self.assertIn("Coin 의 값(one of 100, 500, 1000)이 아닐 수 있는데", got[0])

    def test_the_cap(self):
        """값이 VALUE_SET_MAX 개를 넘으면 모른다고 본다. 셈한 모임도, one of 타입의 값의 모임 자신도 그렇다(같은 모임을
        세는 식은 같은 판정)."""
        f = (Files("grid").edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                                "type Coin is integer KRW, one of 100, 500, 1000\ntype Duo  is integer KRW, one of 100, 500\n"
                                "type Duo2 is integer KRW, one of 100, 1000")
             .add("vocab", "\ndefine low : Duo\n  is 100\n\ndefine high : Duo2\n  is 1000\n")
             .edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                   "| machine.credit increases by coin since guard | Returned(coin: larger of low and high) |"))
        keep = numeric.VALUE_SET_MAX
        numeric.VALUE_SET_MAX = 2
        try:
            computed = [m for c, m in messages(f) if c == "no-basis" and "Returned" in m and "lifecycle #1" in m]
            leaf = returned("coin")      # Coin 의 값 셋이 넘는다
        finally:
            numeric.VALUE_SET_MAX = keep
        self.assertEqual(len(computed), 1)      # 둘씩인 모임에서 셈한 100, 500, 1000 이 넘는다
        self.assertEqual(len(leaf), 1)
        self.assertEqual([m for c, m in messages(f) if c == "no-basis" and "Returned" in m and "lifecycle #1" in m], [])

    def test_does_and_increases_on_a_one_of_field(self):
        """does 의 becomes 는 양의 모임, 더하고 빼는 갱신은 이전 값(그 타입의 값)과 함께 센다."""
        def row1(update):
            f = with_coins(Files("grid")).edit("feature", "state    : Machine.state, Machine.credit",
                                               "state    : Machine.state, Machine.credit, Machine.coins")
            f.edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                          f"| machine.credit increases by coin since guard; {update} | nothing |")
            return [m for c, m in messages(f) if c == "no-basis" and "coins" in m]
        self.assertEqual(row1("machine.coins becomes coin"), [])
        self.assertEqual(row1("machine.coins increases by 0"), [])
        got = row1("machine.coins becomes coin + 100")      # 200, 600, 1100: 1100 이 한계를 넘는다
        self.assertEqual(len(got), 1)
        self.assertIn("한계 100~1000", got[0])
        got = row1("machine.coins becomes larger of coin and 200")      # 200, 500, 1000: 한계 안이나 200 은 값이 아니다
        self.assertEqual(len(got), 1)
        self.assertIn("Coin 의 값(one of 100, 500, 1000)이 아닐 수 있는데", got[0])

    def test_define_results_are_counted(self):
        f = with_coins(Files("grid")).edit("vocab", "define half : Won\n  is 150",
                                           "define half : Won\n  is 150\n\ndefine again(machine) : Coin\n"
                                           "  is smaller of machine.coins and 1000")
        vocab, _, _ = f.load()
        self.assertEqual(vocab.defines["again"]["basis"], "type")
        f = with_coins(Files("grid")).edit("vocab", "define half : Won\n  is 150",
                                           "define half : Won\n  is 150\n\ndefine again(machine) : Coin\n"
                                           "  is smaller of machine.coins and 200")
        vocab, _, _ = f.load()
        self.assertIsNone(vocab.defines["again"]["basis"])

    def test_define_calls_are_counted(self):
        """one of 타입의 정의의 결과는 그 타입의 값 모두로 센다(결정 178의 2)."""
        f = (with_coins(Files("grid")).edit("vocab", "define half : Won\n  is 150",
                                            "define half : Won\n  is 150\n\ndefine pick(machine) : Coin\n"
                                            "  is smaller of machine.coins and 1000")
             .edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                   "| machine.credit increases by coin since guard | Returned(coin: pick(machine: machine)) |"))
        self.assertEqual([m for c, m in messages(f) if c == "no-basis" and "lifecycle #1" in m], [])

    def test_audit_says_confirmed_by_type(self):
        f = Files("grid").edit("feature", "| machine.credit increases by coin since guard | nothing           |",
                               "| machine.credit increases by coin since guard | Returned(coin: coin) |")
        code, out = cli({"grid.goethe": f.texts["vocab"], "grid_rows.goethe": f.texts["feature"],
                         "grid.world": f.texts["world"]}, "audit", "grid_rows.goethe", "--world", "grid.world")
        line = [x for x in out.splitlines() if "lifecycle #1 의 Returned.coin" in x]
        self.assertTrue(line and "타입으로 확인" in line[0], out)


class WorldNamedEnums(unittest.TestCase):
    """결정 181: 새 꼴의 범위는 이름 붙은 열거 필드를 바뀌든 아니든 적는다(결정 165 와 같은 방침)."""

    def glow(self, world_line):
        return (Files("word").edit("vocab", "  lamp   : Lamp (changes)", "  lamp   : Lamp (changes)\n  glow   : Lamp")
                .edit("world", "machine m1: credit 0, lit no, lamp Dark, mode Slow", world_line))

    def test_an_unchanged_named_enum_field_is_written(self):
        errs = self.glow("machine m1: credit 0, lit no, lamp Dark, mode Slow").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("필드 glow 의 값이 없습니다", reason(errs))
        self.glow("machine m1: credit 0, lit no, lamp Dark, mode Slow, glow Lit").load()

    def test_the_lifecycle_field_is_still_not_written(self):
        """생애 주기의 상태 필드(결정 176의 이름 붙은 열거)는 지금처럼 적지 않는다."""
        Files("phase").load()

    def test_other_entities_too(self):
        f = (Files("word").edit("vocab", "event Insert(machine, coin: Coin)",
                                "entity Shelf\n  tone : Lamp\n\nevent Insert(machine, coin: Coin)")
             .edit("world", "  machine m1:", "  shelf s1: tone Dark\n  machine m1:"))
        f.load()
        f = f.edit("world", "  shelf s1: tone Dark\n", "  shelf s1:\n")
        self.assertIn("필드 tone 의 값이 없습니다", reason(f.errors()))


class WordValueMutants(unittest.TestCase):
    """결정 183: becomes 가 열거·예·아니오 필드에 값의 이름을 담으면 그 타입의 다른 값으로 바꾼 변이를 만든다."""

    def test_each_other_value(self):
        self.assertEqual(ops(Files("word"), "value"), [
            ("lifecycle #1 의 does machine.lit", "yes → no"),
            ("lifecycle #2 의 does machine.lamp", "Lit → Dark"),
            ("lifecycle #2 의 does machine.mode", "Fast → Slow"),
            ("lifecycle #3 의 does machine.lit", "no → yes"),
        ])

    def test_enums_with_more_values(self):
        f = (Files("word").edit("vocab", "mode   : one of Slow, Fast (changes)", "mode   : one of Slow, Fast, Eco (changes)"))
        self.assertEqual([c for t, c in ops(f, "value") if "mode" in t], ["Fast → Slow", "Fast → Eco"])

    def test_paths_and_numbers_make_none(self):
        """새 값이 값의 이름이 아니면(경로, 정의, 받은 값) 만들지 않는다(가장 좁은 꼴). 수 필드의 becomes 도 그대로다."""
        f = Files("word").edit("feature", "machine.lamp becomes Lit", "machine.lamp becomes machine.lamp")
        self.assertEqual([t for t, _ in ops(f, "value") if "lamp" in t], [])
        f = (Files("word").edit("vocab", "event Insert(machine, coin: Coin)",
                                "define favourite : Lamp\n  is Lit\n\nevent Insert(machine, coin: Coin)")
             .edit("feature", "machine.lamp becomes Lit", "machine.lamp becomes favourite"))
        self.assertEqual([t for t, _ in ops(f, "value") if "lamp" in t], [])
        f = (Files("word").edit("vocab", "event Insert(machine, coin: Coin)", "event Insert(machine, coin: Coin, tone: Lamp)")
             .edit("feature", "machine.lamp becomes Lit", "machine.lamp becomes tone")
             .edit("feature", "trace: Insert(m1, coin: 1000), Insert(m1, coin: 1000)\n      expect: m1.credit equals 0",
                   "trace: Insert(m1, coin: 1000, tone: Lit), Insert(m1, coin: 1000, tone: Lit)\n"
                   "      expect: m1.credit equals 0")
             .edit("feature", "trace: Insert(m1, coin: 500), Insert(m1, coin: 500)",
                   "trace: Insert(m1, coin: 500, tone: Lit), Insert(m1, coin: 500, tone: Lit)")
             .edit("feature", "trace: Insert(m1, coin: 1000), Insert(m1, coin: 1000)\n      expect: m1.lamp equals Lit",
                   "trace: Insert(m1, coin: 1000, tone: Lit), Insert(m1, coin: 1000, tone: Lit)\n"
                   "      expect: m1.lamp equals Lit")
             .edit("world", "  values Coin: 100, 500, 1000", "  values Coin: 100, 500, 1000\n  values Lamp: all"))
        f.load()
        self.assertEqual([t for t, _ in ops(f, "value") if "lamp" in t], [])
        self.assertNotIn("credit", " ".join(t for t, _ in ops(Files("word"), "value")))

    def test_a_received_value_named_like_a_value(self):
        """받은 값은 값의 이름과 같은 이름이어도 받은 값이라 만들지 않는다(행에서 묶인 이름이 먼저. 결정 183의 3)."""
        f = (Files("word").edit("vocab", "event Refund(machine)", "event Refund(machine, Dark: Lamp)")
             .edit("feature", "machine.credit becomes 0; machine.lit becomes no                        |",
                   "machine.credit becomes 0; machine.lit becomes no; machine.lamp becomes Dark |"))
        vocab, feat, _ = f.load()
        self.assertEqual(feat.reads.get("Refund"), ["Dark"])
        self.assertEqual([c for t, c in ops(f, "value") if "#3" in t], ["no → yes"])

    def test_a_replacement_named_like_a_received_value(self):
        """바꿔 넣을 값이 행에서 묶인 이름(on 칸의 사건이 싣는 값. 결정 113)과 같으면 그 변이는 만들지 않는다. 그 행에서
        맨 이름은 받은 값을 가리키므로 becomes Dark 는 열거 값 Dark 를 담는 변이가 되지 못한다."""
        f = (Files("word").edit("vocab", "event Insert(machine, coin: Coin)", "event Insert(machine, coin: Coin, Dark: Lamp)")
             .edit("feature", "Insert(m1, coin: 1000), Insert(m1, coin: 1000)\n      expect: m1.credit equals 0",
                   "Insert(m1, coin: 1000, Dark: Lit), Insert(m1, coin: 1000, Dark: Lit)\n      expect: m1.credit equals 0")
             .edit("feature", "Insert(m1, coin: 500), Insert(m1, coin: 500)",
                   "Insert(m1, coin: 500, Dark: Lit), Insert(m1, coin: 500, Dark: Lit)")
             .edit("feature", "Insert(m1, coin: 1000), Insert(m1, coin: 1000)\n      expect: m1.lamp equals Lit",
                   "Insert(m1, coin: 1000, Dark: Lit), Insert(m1, coin: 1000, Dark: Lit)\n      expect: m1.lamp equals Lit"))
        f.load()
        self.assertEqual([c for t, c in ops(f, "value") if "lamp" in t], [])      # Lit → Dark 는 받은 값을 담는다
        self.assertEqual([c for t, c in ops(f, "value") if "#3" in t], ["no → yes"])

    def test_the_mutant_changes_the_stored_value(self):
        vocab, feat, _ = Files("word").load()
        from goethe_lang.questions import mutants_with_operator
        got = [m for m in mutants_with_operator(vocab, feat) if m[4] == "value" and m[1] == "Lit → Dark"]
        self.assertEqual(len(got), 1)
        row = got[0][3].rows[1]
        self.assertEqual([u["amount"] for u in row["does"] if u["field"] == "lamp"], [("var", "Dark")])
        self.assertEqual([u["amount"] for u in feat.rows[1]["does"] if u["field"] == "lamp"], [("var", "Lit")])

    def test_questions_show_them(self):
        f = Files("word")
        code, out = cli({"vending_word.goethe": f.texts["vocab"], "vend_word.goethe": f.texts["feature"],
                         "vending_word.world": f.texts["world"]}, "questions", "vend_word.goethe",
                        "--world", "vending_word.world")
        self.assertIn("lifecycle #2 의 does machine.lamp", out)
        self.assertIn("Lit → Dark", out)
        vocab, feat, _ = f.load()
        self.assertIn(f"변이 {len(mutants(vocab, feat))}개를 만들었습니다", out)

    def test_old_form_is_unchanged(self):
        """옛 꼴에는 does 가 없어 변이가 그대로다(place_order 35개)."""
        ms = old_form_mutants("place_order.goethe", "commerce.goethe", "small.world")
        self.assertEqual(len(ms), 35)
        self.assertNotIn("value", {m[4] for m in ms})


class EmittedEffectAs(unittest.TestCase):
    """결정 184: 효과의 as 는 그 기능이 내보내는 사건의 효과만 목록에 올리고 변이를 만든다."""

    def bonus(self, emitted):
        f = (Files("grid").edit("vocab", "  credit : Won (changes)", "  credit : Won (changes)\n  bonus  : Won (changes)")
             .edit("vocab", "effect: machine credit increases by 50", "effect: machine bonus increases by 100 as KRW")
             .edit("world", "machine m1: credit 0", "machine m1: credit 0, bonus 0"))
        if emitted:
            f = (f.edit("feature", "emitted  : Returned, Paid", "emitted  : Returned, Paid, Bonus")
                 .edit("feature", "| machine.credit becomes 0                     | Returned(coin: 200) |",
                       "| machine.credit becomes 0                     | Bonus()             |"))
        return f

    def test_an_event_the_feature_does_not_emit(self):
        f = self.bonus(False)
        vocab, feat, _ = f.load()
        self.assertEqual([x["target"] for x in as_sites(vocab, feat) if "Bonus" in x["target"]], [])
        self.assertEqual([t for t, _ in ops(f, "as") if "Bonus" in t], [])

    def test_an_event_the_feature_emits(self):
        f = self.bonus(True)
        vocab, feat, _ = f.load()
        self.assertEqual([x["target"] for x in as_sites(vocab, feat) if "Bonus" in x["target"]],
                         ["사건 Bonus 의 효과 의 'as KRW'"])
        self.assertEqual([c for t, c in ops(f, "as") if "Bonus" in t], ["100 → 200", "100 → 0"])

    def test_six_column_rows_count_too(self):
        """6칸 행의 emits 도 내보내는 사건이다(till 의 CreditAdded)."""
        f = Files("till").edit("vocab", "effect: machine credit increases by 500", "effect: machine credit increases by 500 as KRW")
        vocab, feat, _ = f.load()
        self.assertEqual([x["target"] for x in as_sites(vocab, feat)], ["사건 CreditAdded 의 효과 의 'as KRW'"])


class StepAsMutants(unittest.TestCase):
    """결정 187: as 의 값을 step 이 1 보다 큰 타입에 담으면 상수를 그 step 만큼 바꾼다."""

    def row_ops(self, old, new):
        return [(t, c) for t, c in ops(Files("grid").edit("feature", old, new), "as")]

    def test_does_and_emitted_values(self):
        got = self.row_ops("| machine.credit becomes 150                   | Paid(amount: 150) |",
                           "| machine.credit becomes 200 as KRW            | Paid(amount: 300 as KRW) |")
        self.assertEqual(got, [("lifecycle #2 의 'as KRW' 1번째", "200 → 300"), ("lifecycle #2 의 'as KRW' 1번째", "200 → 100"),
                               ("lifecycle #2 의 'as KRW' 2번째", "300 → 400"), ("lifecycle #2 의 'as KRW' 2번째", "300 → 200")])

    def test_only_added_literals_take_the_step(self):
        """as 안에서 더하고 빼기만 하는 리터럴은 step, 곱하거나 나누는 리터럴은 1 이다(값이 그만큼 바뀐다는 보장이 없음.
        결정 187 의 3)."""
        got = self.row_ops("| machine.credit becomes 150                   | Paid(amount: 150) |",
                           "| machine.credit becomes 0                     | Paid(amount: ((2 times 100) + 100) as KRW) |")
        self.assertEqual([c for _, c in got], ["2 → 3", "2 → 1", "100 → 101", "100 → 99", "100 → 200", "100 → 0"])

    def test_a_whole_value_shifts_by_the_step(self):
        got = self.row_ops("| machine.credit becomes 150                   | Paid(amount: 150) |",
                           "| machine.credit becomes 0                     | Paid(amount: machine.credit as KRW) |")
        self.assertEqual([c for _, c in got], ["값 → 값 + 100", "값 → 값 - 100"])

    def test_since_is_looked_through_and_nesting_is_not(self):
        got = self.row_ops("| machine.credit becomes 150                   | Paid(amount: 150) |",
                           "| machine.credit becomes 0                     | Paid(amount: 200 as KRW since guard) |")
        self.assertEqual([c for _, c in got], ["200 → 300", "200 → 100"])
        got = self.row_ops("| machine.credit becomes 150                   | Paid(amount: 150) |",
                           "| machine.credit becomes 0                     | Paid(amount: (200 as KRW) + 100) |")
        self.assertEqual([c for _, c in got], ["200 → 201", "200 → 199"])

    def test_conditions_one_of_and_plain_types_keep_one(self):
        """조건(when)과 문장은 담지 않고, one of 타입과 step 이 없는 타입은 1 이다(가장 좁은 꼴)."""
        got = self.row_ops("| Idle, Collecting | Insert | (machine.credit + coin) at most 3000       |",
                           "| Idle, Collecting | Insert | (machine.credit + coin) at most (3000 as KRW) |")
        self.assertEqual([c for _, c in got if "#1" in _], ["3000 → 3001", "3000 → 2999"])
        f = (Files("grid").edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                                "type Coin is integer KRW, one of 100, 500, 1000, step 100")
             .edit("feature", "| machine.credit becomes 0                     | Returned(coin: 200) |",
                   "| machine.credit becomes 0                     | Returned(coin: 500 as KRW) |"))
        self.assertEqual([c for _, c in ops(f, "as")], ["500 → 501", "500 → 499"])      # one of 는 step 이 있어도 1
        got = [c for t, c in ops(Files("as"), "as") if "#1" in t]
        self.assertEqual(got, ["100 → 101", "100 → 99"])      # Pieces 는 step 이 없다
        f = Files("grid").edit("feature", "always\n  none\n", "always\n  I1  for every machine in machines: "
                               "machine.credit at most (3000 as KRW)\n      requires checked\n")
        self.assertEqual([c for _, c in ops(f, "as")], ["3000 → 3001", "3000 → 2999"])      # 문장

    def test_effects_on_one_of_and_plain_types_keep_one(self):
        """효과의 as 도 그 효과가 바꾸는 필드의 타입을 본다. one of 타입과 step 이 없는 타입은 1 이다."""
        for ty, line, start in (("Pts", "type Pts  is integer KRW, between 0 and 5000 inclusive", "0"),
                                ("Coin", "type Coin is integer KRW, one of 100, 500, 1000, step 100", "100")):
            with self.subTest(ty):
                f = (Files("grid").edit("vocab", "type Coin is integer KRW, one of 100, 500, 1000",
                                        "type Coin is integer KRW, one of 100, 500, 1000\n" + line
                                        if ty == "Pts" else line)
                     .edit("vocab", "  credit : Won (changes)", f"  credit : Won (changes)\n  bonus  : {ty} (changes)")
                     .edit("vocab", "effect: machine credit increases by 50", "effect: machine bonus increases by 0 as KRW")
                     .edit("world", "machine m1: credit 0", f"machine m1: credit 0, bonus {start}")
                     .edit("feature", "emitted  : Returned, Paid", "emitted  : Returned, Paid, Bonus")
                     .edit("feature", "| machine.credit becomes 0                     | Returned(coin: 200) |",
                           "| machine.credit becomes 0                     | Bonus()             |"))
                f.load()
                self.assertEqual([c for t, c in ops(f, "as") if "Bonus" in t], ["0 → 1", "0 → -1"])

    def test_define_results(self):
        f = Files("grid").edit("vocab", "define half : Won\n  is 150", "define half : Won\n  is 200 as KRW")
        self.assertEqual([c for t, c in ops(f, "as") if "half" in t], ["200 → 300", "200 → 100"])


def run(f, *argv):
    """Files 한 벌로 검사기의 명령 하나를 돌린다(종료 코드, 출력)."""
    return cli({f.names["vocab"]: f.texts["vocab"], f.names["feature"]: f.texts["feature"], "w.world": f.texts["world"]},
               *argv, f.names["feature"], "--world", "w.world")


class MultiEventRows(unittest.TestCase):
    """on 칸에 사건이 여럿인 새 꼴의 행은 모든 사건이 같은 이름과 같은 타입으로 싣는 값만 묶는다(결정 113). 일부 사건만
    싣는 이름은 그 행에서 맨 이름(여기서는 열거 값 Dark)이고, 행을 실행할 때도 그렇다. 예전에는 검사와 값 변이(결정
    183)는 열거 값으로 읽고 실행은 받은 값을 묶어, 예시가 행이 담는다고 적힌 값과 다른 값을 보았다. 넷째 검토의 셋째
    판이 찾았다. 생애 주기 표와 reactions 표가 같은 걸음을 지나므로 둘 다 본다. 그 수정이 묶음을 걸음마다 on 칸에서
    세어 questions 의 변이에서 남은 칸의 묶음이 바뀐 것은 넷째 판이 찾았다(test_carved_row_keeps_its_binding)."""

    def lifecycle(self, row4, row6=None):
        f = (Files("word").edit("vocab", "event Refund(machine)", "event Refund(machine, Dark: Lamp)\nevent Kick(machine)")
             .edit("feature", "received : Insert, Refund", "received : Insert, Refund, Kick")
             .edit("feature", "machine.credit becomes 0; machine.lit becomes no                        |",
                   "machine.credit becomes 0; machine.lit becomes no; machine.lamp becomes Dark |")
             .edit("feature", "  | 4 | Idle             | Refund | ignored |",
                   f"  | 4 | Idle             | Refund, Kick | {row4} |\n"
                   + (f"  | 6 | Idle             | Refund, Kick | {row6} |\n" if row6 else "")
                   + "  | 5 | Collecting       | Kick   | ignored |"))
        return f

    def test_lifecycle_does(self):
        """3행(Refund만)은 받은 Dark 를 담고, 4행(Refund, Kick)의 Dark 는 열거 값이다."""
        f = self.lifecycle("any | Idle | machine.lamp becomes Dark | nothing")
        f.add("feature", "  E4  trace: Insert(m1, coin: 1000), Insert(m1, coin: 1000), Refund(m1, Dark: Lit)\n"
                         "      expect: m1.lamp equals Dark\n"
                         "  E5  trace: Insert(m1, coin: 100), Refund(m1, Dark: Lit)\n"
                         "      expect: m1.lamp equals Lit\n")
        code, out = run(f, "check")
        self.assertEqual(code, 0, out)
        self.assertIn(("lifecycle #4 의 does machine.lamp", "Dark → Lit"), ops(f, "value"))
        self.assertNotIn("#3 의 does machine.lamp", " ".join(t for t, _ in ops(f, "value")))

    def test_lifecycle_when(self):
        """when 칸도 같은 값으로 셈한다. 4행과 6행이 Dark 를 열거 값으로 견주면 lamp 가 Lit 일 때 6행이 맞는다."""
        f = self.lifecycle("machine.lamp equals Dark       | Idle | machine.lit becomes yes | nothing",
                           "not (machine.lamp equals Dark) | Idle | machine.lit becomes no  | nothing")
        f.add("feature", "  E4  trace: Insert(m1, coin: 1000), Insert(m1, coin: 1000), Refund(m1, Dark: Lit)\n"
                         "      expect: m1.lit equals no\n")
        code, out = run(f, "check")
        self.assertEqual(code, 0, out)

    def test_carved_row_keeps_its_binding(self):
        """questions 가 4행의 칸 (Idle, Kick)만 떼어 낸 변이에서도 남은 (Idle, Refund)의 Dark 는 열거 값이다. 그 변이는
        Kick 이 없는 E4 로 답해지지 않고, 변이들이 나눠 쓰는 걸음(Model.step 의 memo)이 원본에 다른 값을 건네지 않는다."""
        import copy
        from goethe_lang.model import Model
        from goethe_lang.questions import carve
        f = self.lifecycle("any | Idle | machine.lamp becomes Dark | nothing")
        f.add("feature", "  E4  trace: Insert(m1, coin: 1000), Insert(m1, coin: 1000), Refund(m1, Dark: Lit)\n"
                         "      expect: m1.lamp equals Dark\n")
        code, out = run(f, "questions")
        self.assertEqual(code, 0, out)
        self.assertNotIn("칸 Idle, Kick: 무시(ignored)로 바꿈  ⇒  E4", out)
        self.assertIn("대상: lifecycle #4 의 칸 Idle, Kick", out)
        vocab, feat, world = f.load()
        f2 = copy.deepcopy(feat)
        f2.rows, _ = carve(f2.rows, ("Idle", "Kick"))
        args = (("Dark", "Lit"),)
        for memo in (None, {}):
            m = Model(vocab, f2, world, memo=memo)
            b = Model(vocab, feat, world, extra_tracked=m.tracked, memo=memo)
            for x in (m, b):        # 변이를 먼저 걷는다
                st = x.step(x.initial(), "Refund", "m1", args=args).st
                self.assertEqual([v for (k, i, fld), v in zip(x.dyn, st[1]) if fld == "lamp"], ["Dark"])

    def test_reactions(self):
        f = (Files("tally").edit("vocab", "type Step  is integer, one of 1, 2",
                                 "type Step  is integer, one of 1, 2\ntype Lamp  is one of Dark, Lit")
             .edit("vocab", "  total : Count (changes)", "  total : Count (changes)\n  lamp  : Lamp (changes)\n"
                                                         "  glow  : Lamp (changes)")
             .edit("vocab", "event Clear(tally)", "event Clear(tally, Dark: Lamp)")
             .edit("world", "tally t1: total 0", "tally t1: total 0, lamp Dark, glow Dark")
             .edit("feature", "state    : Tally.total", "state    : Tally.total, Tally.lamp, Tally.glow")
             .edit("feature", "  | 3 | Clear | any                                     | tally.total becomes 0                       |"
                              " Cleared()                                       |\n  | 4 | Peek  | ignored |",
                   "  | 3 | Clear | tally.total equals 0 | tally.glow becomes Dark | Cleared() |\n"
                   "  | 4 | Clear, Peek | not (tally.total equals 0) | tally.lamp becomes Dark | nothing |\n"
                   "  | 5 | Peek  | tally.total equals 0 | nothing | nothing |")
             .add("feature", "\nexamples\n"
                             "  E1  trace: Clear(t1, Dark: Lit)\n"
                             "      expect: t1.glow equals Lit\n"
                             "  E2  trace: Add(t1, amount: 1), Clear(t1, Dark: Lit)\n"
                             "      expect: t1.lamp equals Dark\n"))
        code, out = run(f, "check")
        self.assertEqual(code, 0, out)
        self.assertIn(("reactions #4 의 does tally.lamp", "Dark → Lit"), ops(f, "value"))


class YesNoDefineNames(unittest.TestCase):
    """새 꼴의 식은 yes 와 no 를 예·아니오의 값으로 읽으므로(결정 161) 매개변수 없는 정의의 이름이 yes, no 이면 어휘의
    선언에서 막는다(결정 159 의 목록에 더함. 결정 186 의 3). 예전에는 받아서, becomes yes 가 그 정의를 부르고 값
    변이 no → yes 의 글이 그 정의를 가리켰다. 넷째 검토의 셋째 판이 찾았다."""

    def test_refused(self):
        for name in ("yes", "no"):
            with self.subTest(name):
                errs = Files("word").edit("vocab", "define price : Won\n  is 1500",
                                          f"define price : Won\n  is 1500\n\ndefine {name} : Won\n  is 100").errors()
                self.assertEqual(codes(errs), ["vocab-head"])
                self.assertIn(f"예·아니오 값 {name}", errs[0][1].message)

    def test_with_parameters(self):
        """매개변수가 있는 정의는 괄호로만 부르므로 막지 않는다(결정 159 의 3). 옛 꼴은 매개변수가 없는 정의도 괄호로만
        부르므로(define spare()) 그대로다(결정 140)."""
        Files("word").edit("vocab", "define price : Won\n  is 1500",
                           "define price : Won\n  is 1500\n\ndefine yes(machine: Machine) : Won\n  is 100").load()


if __name__ == "__main__":
    unittest.main()
