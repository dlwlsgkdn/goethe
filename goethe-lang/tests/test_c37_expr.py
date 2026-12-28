# -*- coding: utf-8 -*-
"""goethe 2 1단계의 나: 식, 단위, 한계(C-37 나).

  cd goethe-lang
  python3 -m unittest tests.test_c37_expr

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 3의 타입 한계와 할 일 7을 본다.
새 식은 머리줄에 'grammar: 2' 를 단 새 꼴의 파일에서만 받는다. 표지가 없는 옛 꼴은 1단계의 사부터 오류다(결정 140).
시험 자료는 tests/fixtures/c37/ 이다. 기본은 어휘 wallet.goethe(Wallet), 기능 vend.goethe(Vend), 범위 small.world 이고,
시험마다 그 글을 조금 바꾼 사본을 임시 폴더에 두고 읽는다. 출력째로 지키는 것은 적합성 사례 c37-* 이다.
"""
import os
import shutil
import sys
import tempfile
import unittest

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import syntax  # noqa: E402
from goethe_lang.closure import closure  # noqa: E402
from goethe_lang.errors import GoetheError, WDViolation  # noqa: E402
from goethe_lang.explore import explore, exploration_problems  # noqa: E402
from goethe_lang.model import Model, View, ev  # noqa: E402
from goethe_lang.questions import mutants_with_operator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "c37")


def text(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


class Files:
    """시험 자료의 사본을 임시 폴더에 두고 읽는다. 바꿀 글은 (옛 글, 새 글)의 짝으로 준다."""

    def __init__(self, vocab="wallet.goethe", feature="vend.goethe", world="small.world"):
        self.dir = tempfile.mkdtemp(prefix="goethe-c37-")
        self.texts = {"wallet.goethe": text(vocab), "vend.goethe": text(feature), "small.world": text(world)}

    def edit(self, name, old, new):
        assert old in self.texts[name], old
        self.texts[name] = self.texts[name].replace(old, new, 1)
        return self

    def add(self, name, extra):
        self.texts[name] += extra
        return self

    def always(self, *stmts):
        """기능의 always 절 끝에 문장을 더한다."""
        return self.edit("vend.goethe", "      requires checked\n\nwithin",
                         "      requires checked\n" + "".join(s + "\n" for s in stmts) + "\nwithin")

    def load(self, keep=False):
        """keep 이면 임시 폴더를 지우지 않는다(파일을 다시 읽는 lint 따위). 지우는 것은 부른 쪽이 한다."""
        for name, t in self.texts.items():
            with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
                fh.write(t)
        try:
            return syntax.load(os.path.join(self.dir, "vend.goethe"))
        finally:
            if not keep:
                shutil.rmtree(self.dir, True)

    def errors(self):
        """읽을 때의 오류 [(코드, 진단)]. 오류가 없으면 시험이 실패한다."""
        try:
            self.load()
        except GoetheError as e:
            return [(d.code, d) for d in e.diagnostics]
        raise AssertionError("오류가 나지 않았습니다")


def codes(errs):
    return [c for c, _ in errs]


def bonus(effect, files=None):
    """어휘에 받지도 내보내지도 않는 사건 Bonus 와 그 효과를 더한다. 1단계의 사부터 기능이 내보내는 사건이 대상 자신의
    필드에 주는 효과는 오류이고(effect-target own) 그 갱신은 행의 does 가 하므로, 효과의 식을 보는 시험은 이 사건에 둔다."""
    return (files or Files()).add("wallet.goethe", f"\nevent Bonus(machine)\n  effect: {effect}\n")


def problems(vocab, feat, world):
    """닫힘 검사와 탐색의 문제의 코드들(check 의 [1/4]과 [2/4])."""
    out = [p["code"] for p in closure(feat, vocab)]
    model = Model(vocab, feat, world)
    out += [p["code"] for p in exploration_problems(model, explore(model))]
    return out


def expr(src, files=None):
    """기능의 always 에 적은 식 하나를 읽은 트리. 양화의 몸통을 돌려준다."""
    files = files or Files()
    _, feat, _ = files.always(f"  I9  for every machine in machines: {src}").load()
    e = feat.invariants[-1]["expr"]
    assert e[0] == "forall"
    return e[3]


class Marker(unittest.TestCase):
    """새 꼴의 표지(결정 148의 2: 어휘와 기능의 머리 줄 끝의 grammar: 2)."""

    def test_marked_files_are_the_new_form(self):
        vocab, feat, _ = Files().load()
        self.assertEqual((vocab.grammar, feat.grammar), (2, 2))

    def test_unmarked_files_are_an_error(self):
        """표지가 없는 옛 꼴은 1단계의 사부터 받지 않는다(결정 140). 예전에는 옛 문법으로 읽었다."""
        errs = Files(feature="vend_nomark.goethe").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("기능 Vend 의 머리줄에 꼴의 표지 grammar: 2 가 없습니다", errs[0][1].message)
        self.assertIn("옛 꼴은 더는 받지 않습니다", errs[0][1].message)
        errs = Files().edit("wallet.goethe", "owner: human  grammar: 2", "owner: human").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("어휘 Wallet 의 머리줄", errs[0][1].message)

    def test_feature_and_vocabulary_must_agree(self):
        errs = Files().edit("vend.goethe", "uses Wallet  grammar: 2", "uses Wallet").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        errs = Files().edit("wallet.goethe", "owner: human  grammar: 2", "owner: human").errors()
        self.assertEqual(codes(errs), ["grammar-form"])

    def test_only_grammar_2(self):
        errs = Files().edit("vend.goethe", "grammar: 2", "grammar: 3").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("grammar: 3", errs[0][1].message)

    def test_old_form_rejects_new_words(self):
        """표지가 없는 파일은 식을 읽기 전에 머리줄에서 멈춘다(1단계의 사). 예전에는 옛 파서가 times 따위를 해석 오류로 냈다."""
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        try:
            shutil.copy(os.path.join(FIX, "old_times.goethe"), os.path.join(work, "place_order.goethe"))
            with open(os.path.join(work, "commerce.goethe"), "w", encoding="utf-8") as f:
                f.write("vocabulary Commerce owner: human  grammar: 2\n")
            with self.assertRaises(GoetheError) as cm:
                syntax.load(os.path.join(work, "place_order.goethe"))
        finally:
            shutil.rmtree(work, True)
        self.assertEqual([d.code for d in cm.exception.diagnostics], ["grammar-form"])


class TypeLimits(unittest.TestCase):
    """수 타입의 한계, step, 단위(할 일 3, 결정 109, 143, 145, 146)."""

    def test_limits_are_read(self):
        vocab, _, _ = Files().load()
        won = vocab.types["Won"]
        self.assertEqual((won.unit, won.lo, won.hi, won.step), ("KRW", 0, 3000, 100))
        self.assertEqual((vocab.types["Pieces"].unit, vocab.types["Pieces"].hi), ("pieces", 6))
        self.assertEqual(vocab.field_types[("Machine", "credit")], "Won")
        self.assertEqual(vocab.entities["Machine"].spec("credit"), ("num",))

    def test_one_of_limit(self):
        f = Files().edit("wallet.goethe", "type Pieces is integer pieces, between 0 and 6 inclusive",
                         "type Pieces is integer pieces, one of 0, 2, 6")
        vocab, _, _ = f.load()
        p = vocab.types["Pieces"]
        self.assertEqual((p.lo, p.hi, p.values), (0, 6, (0, 2, 6)))

    def test_unitless_integer(self):
        f = Files().edit("wallet.goethe", "type Pieces is integer pieces,", "type Pieces is integer,")
        # 같은 단위끼리 나누면 단위 없는 수다(결정 110). 단위 없는 타입에 담는다
        f.edit("wallet.goethe", "is (machine.credit divided by 500 rounded down to 1) as pieces",
               "is machine.credit divided by machine.price rounded down to 1 since Vend.I1")
        vocab, _, _ = f.load()
        self.assertIsNone(vocab.types["Pieces"].unit)

    def test_decimal_is_an_error(self):
        """decimal 은 없앴다. 새 꼴에서 decimal 로 적은 수 타입은 오류다(결정 146, 1단계의 사)."""
        f = Files().edit("wallet.goethe", "type Won    is integer KRW,", "type Won    is decimal KRW,")
        errs = f.errors()
        self.assertEqual(codes(errs)[:1], ["type-limit"])
        self.assertIn("decimal 은 없앴습니다", errs[0][1].message)

    def test_errors_are_collected(self):
        errs = Files(vocab="bad_types.goethe").errors()
        self.assertEqual(codes(errs), ["type-limit"] * 6)
        why = [d.params["reason"] for _, d in errs]
        self.assertIn("step", why[0])
        self.assertIn("0.5", why[1])
        self.assertIn("2.5", why[2])
        self.assertIn("위 한계", why[3])
        self.assertIn("10", why[4])
        self.assertIn("around", why[5])

    def test_define_needs_a_result_type(self):
        errs = Files().edit("wallet.goethe", "define half_credit(machine) : Won", "define half_credit(machine)").errors()
        self.assertEqual(codes(errs), ["define-form"])


class Grammar(unittest.TestCase):
    """새 꼴의 식(할 일 7): 낱말 산술, 괄호 규칙, 술어, 호출 인자의 이름."""

    def test_word_arithmetic(self):
        self.assertEqual(expr("(machine.credit times 2) equals 2000"),
                         ("cmp", "equals", ("times", ("field", ("var", "machine"), "credit"), ("num", 2)), ("num", 2000)))
        e = expr("(machine.credit divided by 3 rounded half even to 100) at most 1000")
        self.assertEqual(e[2], ("div", ("field", ("var", "machine"), "credit"), ("num", 3), "half even", 100))
        self.assertEqual(expr("(remainder of machine.credit by 500) equals 0")[2][0], "rem")
        self.assertEqual(expr("(larger of machine.credit and 5) at least 5")[2][0], "larger")
        self.assertEqual(expr("(smaller of machine.credit and 5) at most 5")[2][0], "smaller")
        self.assertEqual(expr("machine.credit is not 0"), ("cmp", "is not", ("field", ("var", "machine"), "credit"),
                                                           ("num", 0)))

    def test_plus_and_minus_chain_without_parens(self):
        e = expr("(machine.credit + 500 - 100) at most 3400")
        self.assertEqual(e[2][0], "bin")

    def test_as_and_since_suffixes(self):
        vocab, _, _ = Files().load()
        e = vocab.defines["coins"]["expr"]
        self.assertEqual((e[0], e[2]), ("as", "pieces"))
        vocab, _, _ = Files(vocab="wallet_cited.goethe").load()
        e = vocab.defines["total"]["expr"]
        self.assertEqual((e[0], e[2]), ("since", ["Vend.I7"]))

    def paren_error(self, src):
        errs = Files().always(f"  I9  for every machine in machines: {src}").errors()
        self.assertEqual(codes(errs), ["expr-syntax"])
        return errs[0][1].params["why"]

    def test_parens_are_required(self):
        """다른 연산을 섞거나 비교를 산술·and 와 섞으면 괄호가 필수다(결정 117, 137)."""
        for src in ["machine.credit + 500 at most 3500",
                    "machine.credit at most 3000 and machine.price at least 0",
                    "(machine.credit + machine.price times 2) at most 9000",
                    "(machine.credit times 2 + 1) at most 9000",
                    "not machine.credit at most 3000",
                    "machine.credit at most machine.price + 1",
                    "machine.state is one of Idle and machine.credit equals 0"]:
            with self.subTest(src=src):
                self.assertEqual(self.paren_error(src), "need-paren")

    def test_one_comparison_needs_no_parens(self):
        self.assertEqual(expr("machine.credit less than 3001")[0], "cmp")
        self.assertEqual(expr("(machine.credit at most 3000) and (machine.price at least 0)")[0], "and")
        self.assertEqual(expr("not (machine.credit more than 3000)")[0], "not")

    def test_fractions_are_errors(self):
        """식 안의 정수가 아닌 리터럴과 반올림 단위는 오류다(결정 145)."""
        self.assertEqual(self.paren_error("(machine.credit times 1.5) at most 4500"), "fraction")
        self.assertEqual(self.paren_error("(machine.credit divided by 3 rounded half up to 0.1) at most 1000"),
                         "fraction")

    def test_rounding_needs_direction_and_unit(self):
        """나눗셈의 반올림은 생략할 수 없다(10절)."""
        for src in ["(machine.credit divided by 3) at most 1000",
                    "(machine.credit divided by 3 rounded to 1) at most 1000",
                    "(machine.credit divided by 3 rounded sideways to 1) at most 1000"]:
            with self.subTest(src=src):
                self.assertEqual(codes(Files().always(f"  I9  for every machine in machines: {src}").errors()),
                                 ["expr-syntax"])

    def test_call_arguments_are_named(self):
        """호출의 인자에는 늘 이름을 붙이고, 이름은 정의의 매개변수다(결정 116)."""
        self.assertEqual(self.paren_error("change_due(machine) at most 3000"), "positional")
        errs = Files(feature="vend_calls.goethe").errors()
        self.assertEqual(codes(errs), ["call-args"] * 3)
        msgs = [d.message for _, d in errs]
        self.assertIn("holder", msgs[0])
        self.assertIn("machine", msgs[1])
        self.assertIn("machine", msgs[2])

    def test_named_arguments_follow_the_parameters(self):
        f = Files().add("wallet.goethe", "\ndefine gap(left: Machine, right: Machine) : Won\n  is larger of (left.credit - right.price) and 0\n")
        _, feat, _ = f.always("  I9  for every machine in machines: gap(right: machine, left: machine) at most 3000").load()
        call = feat.invariants[-1]["expr"][3][2]
        self.assertEqual(call[0], "call")
        self.assertEqual(call[3], ["left", "right"])

    def test_is_not_with_a_count(self):
        """count of 와 is not 의 비교도 포화의 주의(count-over-cap)를 받는다(lint)."""
        from goethe_lang.lint import warnings
        f = Files().always("  I9  for every machine in machines: (count of Insert(machine)) is not 5")
        self.addCleanup(shutil.rmtree, f.dir, True)
        vocab, feat, world = f.load(keep=True)
        self.assertEqual([w["code"] for w in warnings(vocab, feat, world)], ["count-over-cap"])

    def test_construct_places(self):
        """whenever, exactly when 의 자리 제한은 새 꼴에서도 잇는다(결정 120). where 도 조건의 자리다. C-59(15-1 의 답 (가),
        결정 300)부터 표의 when 칸은 between … inclusive 를 받는다(G 와 not (G) 의 짝도). 예전에는 construct-place 둘이었다."""
        Files().edit("vend.goethe", "| (machine.credit + 500) at most 3000       |",
                     "| machine.credit between 0 and 2500 inclusive |").edit(
            "vend.goethe", "| not ((machine.credit + 500) at most 3000) |",
            "| not (machine.credit between 0 and 2500 inclusive) |").load()      # 읽을 때의 오류가 없다
        errs = Files().edit("vend.goethe", "| (machine.credit + 500) at most 3000       |",
                            "| whenever machine.credit equals 0: machine.credit at most 2500 |").errors()
        self.assertEqual(codes(errs), ["construct-place"])
        errs = Files().always("  I9  for every machine in machines: (sum of m.credit for m in machines where "
                              "whenever m.credit equals 0: m.price equals 0) at most 3000").errors()
        self.assertEqual(codes(errs), ["construct-place"])


def value(src, **fields):
    """새 꼴의 식 src 를 credit 과 price 를 준 자판기 m1 의 상태에서 평가한다."""
    f = Files().edit("small.world", "price 1500", f"price {fields.get('price', 1500)}")
    vocab, feat, world = f.always(f"  I9  for every machine in machines: ({src}) equals 0").load()
    e = feat.invariants[-1]["expr"][3][2]
    model = Model(vocab, feat, world)
    st = model.initial()
    st = (st[0], tuple(fields.get("credit", 0) for _ in st[1]), st[2])
    return ev(e, {"machine": ("Machine", "m1")}, View(model, st))


class Evaluation(unittest.TestCase):
    """새 꼴의 식의 값(결정 110, 111)."""

    def test_rounding_directions(self):
        """down 은 바닥, up 은 천장, toward zero 는 0 쪽, half up 은 반이면 0에서 먼 쪽으로, half even 은 반이면
        짝수로(결정 148의 1)."""
        cases = [("down", 0, -4, 3), ("up", 0, -3, 4), ("toward zero", 0, -3, 3),
                 ("half up", 0, -4, 4), ("half even", 0, -4, 4)]
        for d, _, neg, pos in cases:
            with self.subTest(direction=d):
                self.assertEqual(value(f"(machine.credit - 700) divided by 200 rounded {d} to 1", credit=0), neg)
                self.assertEqual(value(f"(machine.credit + 700) divided by 200 rounded {d} to 1", credit=0), pos)
        self.assertEqual(value("5 divided by 2 rounded half even to 1"), 2)
        self.assertEqual(value("machine.credit divided by 3 rounded half up to 100", credit=1000), 300)
        self.assertEqual(value("machine.credit divided by 3 rounded down to 100", credit=1000), 300)
        self.assertEqual(value("machine.credit divided by 3 rounded up to 100", credit=1000), 400)

    def test_half_up_is_away_from_zero(self):
        """half up 은 가운데 값을 0에서 먼 쪽으로 올린다(−2.5 → −3, 2.5 → 3. Java BigDecimal 과 Python decimal 의
        HALF_UP 과 같은 뜻). half even 은 짝수 쪽, toward zero 는 0 쪽 그대로다(결정 148의 1)."""
        cases = [(-25, "half up", -3), (25, "half up", 3), (-15, "half up", -2), (15, "half up", 2),
                 (-5, "half up", -1), (5, "half up", 1), (-24, "half up", -2), (-26, "half up", -3),
                 (24, "half up", 2), (26, "half up", 3),
                 (-25, "half even", -2), (25, "half even", 2), (-15, "half even", -2), (15, "half even", 2),
                 (-5, "half even", 0), (5, "half even", 0),
                 (-25, "toward zero", -2), (25, "toward zero", 2), (-26, "toward zero", -2)]
        for tenths, d, want in cases:
            with self.subTest(value=tenths / 10, direction=d):
                expr = f"(machine.credit {'-' if tenths < 0 else '+'} {abs(tenths)}) divided by 10 rounded {d} to 1"
                self.assertEqual(value(expr, credit=0), want)
        # 단위가 1이 아닐 때도 가운데 값은 0에서 먼 쪽이다: −250 / 100 단위 → −300, 250 → 300
        self.assertEqual(value("(machine.credit - 2500) divided by 10 rounded half up to 100", credit=0), -300)
        self.assertEqual(value("(machine.credit + 2500) divided by 10 rounded half up to 100", credit=0), 300)
        self.assertEqual(value("(machine.credit - 2500) divided by 10 rounded half even to 100", credit=0), -200)

    def test_remainder_is_euclidean(self):
        """나머지는 나누는 수의 부호와 상관없이 0 이상이다(결정 148의 2: Lean 의 Int 나머지 Int.emod 와 같다)."""
        self.assertEqual(value("remainder of machine.credit by 300", credit=1000), 100)
        self.assertEqual(value("remainder of (machine.credit - 1000) by 300", credit=0), 200)

    def test_larger_and_smaller(self):
        self.assertEqual(value("larger of (machine.credit - machine.price) and 0", credit=500), 0)
        self.assertEqual(value("smaller of machine.credit and machine.price", credit=500), 500)

    def test_intermediate_values_are_unbounded(self):
        """중간값에는 한계가 없다. 새 꼴의 뺄셈은 음수가 되어도 그대로다(결정 110)."""
        self.assertEqual(value("machine.credit - machine.price", credit=500), -1000)

    def test_division_by_zero_at_run_time(self):
        with self.assertRaises(WDViolation):
            value("machine.credit divided by machine.price rounded down to 1 since I1", price=0)

    def test_as_and_since_are_transparent(self):
        self.assertEqual(value("(machine.credit divided by 500 rounded down to 1) as pieces", credit=1500), 3)


class Units(unittest.TestCase):
    """단위의 규칙(결정 110, 131, 132, 146)."""

    def test_mismatches(self):
        errs = Files(vocab="wallet_units.goethe", feature="vend_units.goethe").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"] * 4)
        msgs = " ".join(d.message for _, d in errs)
        for unit in ("KRW", "g"):
            self.assertIn(unit, msgs)

    def test_literals_take_the_other_side(self):
        Files().always("  I9  for every machine in machines: (machine.credit + 500) at most 3500").load()

    def test_as_names_the_result_of_other_combinations(self):
        Files().always("  I9  for every machine in machines: "
                       "((machine.credit times machine.weight) as KRW) at least 0").load()

    def test_same_unit_division_is_unitless(self):
        Files().always("  I9  for every machine in machines: "
                       "(machine.credit divided by 500 rounded down to 1) at most 6").load()
        errs = Files().add("wallet.goethe", "\ndefine ratio(machine) : Won\n"
                           "  is machine.credit divided by machine.credit rounded down to 1 since Vend.I1\n").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"])

    def test_effect_amount_takes_the_field_unit(self):
        errs = bonus("machine.credit increases by machine.weight").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"])

    def test_zero_literal_divisor(self):
        """리터럴 0 으로 나누면 오류다(결정 111)."""
        errs = Files(vocab="wallet_zero.goethe").errors()
        self.assertEqual(codes(errs), ["zero-divisor"])


class Basis(unittest.TestCase):
    """담는 자리의 근거(결정 109, 111, 133, 135)."""

    def test_type_confirmed_needs_no_since(self):
        vocab, feat, world = Files().load()
        self.assertEqual(problems(vocab, feat, world), [])
        self.assertEqual({nm: d["basis"] for nm, d in vocab.defines.items()},
                         {"change_due": "type", "half_credit": "type", "coins": "type"})

    def test_missing_basis(self):
        vocab, feat, world = Files(vocab="wallet_basis.goethe", feature="vend_basis.goethe").load()
        got = [(p["code"], p["params"].get("name") or p["params"].get("where"))
               for p in closure(feat, vocab)]
        self.assertEqual(sorted(c for c, _ in got),
                         ["no-basis", "no-basis", "since-guard", "since-unknown", "sub-unknown-basis"])
        self.assertEqual(vocab.defines["cited"]["basis"], "since")

    def test_cited_basis_is_checked_by_exploration(self):
        vocab, feat, world = Files(vocab="wallet_cited.goethe", feature="vend_cited.goethe",
                                   world="free.world").load()
        self.assertEqual(problems(vocab, feat, world), [])
        vocab, feat, world = Files(vocab="wallet_cited.goethe", feature="vend_cited.goethe").load()
        got = problems(vocab, feat, world)
        self.assertIn("negative", got)
        self.assertIn("invariant-broken", got)

    def test_effect_over_the_field_limit(self):
        vocab, feat, world = Files(feature="vend_over.goethe").load()
        self.assertIn("negative-reached", problems(vocab, feat, world))

    def test_world_values_are_in_the_field_limits(self):
        errs = Files(world="over.world").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("3000", errs[0][1].message)


class Questions(unittest.TestCase):
    """as 가 붙은 식은 판별 질문의 대상이다(결정 132)."""

    def test_as_mutants(self):
        vocab, feat, _ = Files().load()
        ops = [m for m in mutants_with_operator(vocab, feat) if m[4] == "as"]
        self.assertEqual(len(ops), 2)       # coins 의 리터럴 500 을 하나 올리고 하나 내린다
        self.assertEqual({m[0] for m in ops}, {"정의 coins 의 'as pieces'"})


class Review(unittest.TestCase):
    """독립 검토(PR 전)가 찾은 것. 고치기 전의 검사기에서는 모두 실패했다."""

    def test_marker_in_a_comment_is_not_a_marker(self):
        """머리줄의 주석(-- 뒤)은 read_lines 처럼 표지로 보지 않는다. 표지가 없는 꼴은 1단계의 사부터 오류다(결정 140)."""
        errs = Files().edit("vend.goethe", "uses Wallet  grammar: 2", "uses Wallet  -- grammar: 2").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("옛 꼴", errs[0][1].message)
        errs = Files().edit("wallet.goethe", "owner: human  grammar: 2", "owner: human  -- grammar: 2").errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("어휘 Wallet 의 머리줄", errs[0][1].message)

    def statement_error(self, src):
        errs = Files().always(f"  I9  for every machine in machines: {src}").errors()
        self.assertEqual(codes(errs), ["expr-syntax"])
        return errs[0][1].params["why"]

    def test_rounding_unit_must_be_positive(self):
        self.assertEqual(self.statement_error("(machine.credit divided by 3 rounded down to 0) at most 1000"),
                         "round-unit")
        errs = Files().edit("wallet.goethe", "rounded down to 100", "rounded down to 0").errors()
        self.assertEqual(codes(errs), ["expr-syntax"])

    def test_since_inside_call_arguments(self):
        """호출의 인자에도 since 가 붙는다(부록의 call 과 expr). ', <이름>:' 은 다음 인자다. 엔티티에 붙인 근거는 읽는 것이
        없어 C-72 부터 오류이고(결정 397), 그 글이 인자 하나만 짚는다."""
        f = Files().add("wallet.goethe", "\ndefine gap(left: Machine, right: Machine) : Won\n  is larger of (left.credit - right.price) and 0\n")
        errs = f.always("  I9  for every machine in machines: "
                        "gap(left: machine since I1, right: machine) at most 3000").errors()
        self.assertEqual(codes(errs), ["since-unread"])
        self.assertEqual((errs[0][1].params["text"], errs[0][1].params["refs"]), ("machine", "I1"))

    def kind_error(self, src):
        errs = Files().always(f"  I9  for every machine in machines: {src}").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        return errs[0][1]

    def test_conditions_and_numbers_are_kept_apart(self):
        """조건 자리에 수를, 수 자리에 조건을 쓰면 오류다(부록의 cond 와 expr). 꼴로 가를 수 있는 것은 파서가,
        경로와 정의의 호출은 단위의 검사가 같은 코드(expr-kind)로 본다."""
        for src, want in [("machine.credit + 500", "condition"),
                          ("(machine.credit - 2500)", "condition"),
                          ("((machine.credit at most 1) times 2) equals 2", "number"),
                          ("(larger of (machine.credit at most 1) and 0) equals 0", "number"),
                          ("(machine.credit at most 1) and (machine.price)", "condition"),
                          ("not (machine.credit)", "condition"),
                          ("half_credit(machine: machine)", "condition"),
                          ("machine.state", "condition"),
                          ("(sum of m.credit for m in machines where m.price) at most 9000", "condition"),
                          ("(machine.state divided by 2 rounded down to 1) equals 0", "number"),
                          ("(larger of machine.state and 3) equals 0", "number"),
                          ("machine.state at most 3", "number")]:
            with self.subTest(src=src):
                d = self.kind_error(src)
                self.assertIn("조건이 아닙니다" if want == "condition" else "수가 아닙니다", d.message)
        self.assertIn("half_credit(…)", self.kind_error("half_credit(machine: machine)").message)
        errs = bonus("machine.credit increases by (machine.credit at most 2500)").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        errs = Files().edit("vend.goethe", "| (machine.credit + 500) at most 3000       |",
                            "| machine.credit |").edit("vend.goethe", "| not ((machine.credit + 500) at most 3000) |",
                                                       "| not (machine.credit) |").errors()
        self.assertEqual(codes(errs), ["expr-kind", "expr-kind"])
        # 예시의 expect 의 오류는 expect 줄을 가리킨다
        errs = Files().edit("vend.goethe", "expect: (m1.credit times 2) equals 2000", "expect: m1.credit").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        self.assertEqual(errs[0][1].at["line"], 45)

    def test_yes_or_no_define_is_a_condition(self):
        """결과가 yes or no 인 정의의 부름은 equals yes, equals no 로 조건이 되고(결정 260), 산술의 항이나 담는 자리에는 쓰지 못한다."""
        rich = "\ndefine is_rich(machine) : yes or no\n  is machine.credit at least 1000\n"
        Files().add("wallet.goethe", rich).always("  I9  for every machine in machines: "
                                                  "whenever is_rich(machine: machine) equals yes: machine.credit at least 1000").load()
        for src in ["(is_rich(machine: machine) + 1) at most 3", "is_rich(machine: machine) at most 1",
                    "(is_rich(machine: machine) times 5) at most 5"]:
            with self.subTest(src=src):
                errs = Files().add("wallet.goethe", rich).always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
        errs = bonus("machine.credit increases by (is_rich(machine: machine) times 500)",
                     Files().add("wallet.goethe", rich)).errors()
        self.assertEqual(codes(errs), ["expr-kind"])

    def test_enum_fields_compare_by_name(self):
        Files().always("  I9  for every machine in machines: machine.state is not Idle",
                       "  I10 for every machine in machines: (machine.state is one of Idle) and (machine.credit equals 0)").load()

    def test_kinds_of_values(self):
        """이름 필드, 열거·참조 결과의 정의, 경로 모음의 변수도 종류를 가른다. 같은 종류끼리는 equals 로 견준다(4절)."""
        extra = ("\ntype Phase is one of Idle, Collecting\n"
                 "\nentity Item\n  sku : Sku\n  quantity : Pieces\n"
                 "\ndefine phase(machine) : Phase\n  is machine.state\n"
                 "\ndefine rich(machine) : yes or no\n  is machine.credit at least 1000\n"
                 "\ndefine poor(machine) : yes or no\n  is machine.credit at most 999\n")
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams",
                                                                 "  weight : Grams\n  items  : list of Item\n  label  : Sku\n  open   : yes or no")
                        .edit("small.world", "weight 200", "weight 200, open yes"))
        # 예·아니오 필드는 equals yes, equals no 로 조건이 된다. 맨 경로는 C-42 뒤로 오류다(결정 161)
        ok = ["rich(machine: machine) equals poor(machine: machine)",
              "rich(machine: machine) is not rich(machine: machine)",
              "machine.open equals yes",
              "whenever machine.open equals no: machine.credit at least 0",
              "machine.state is one of Idle",
              "phase(machine: machine) is one of Idle, Collecting",
              "for every i in machine.items: i.quantity at most 6"]
        for src in ok:
            with self.subTest(src=src):
                base().always(f"  I9  for every machine in machines: {src}").load()
        bad = ["machine.label", "(machine.label + 1) at most 3", "phase(machine: machine)",
               "(phase(machine: machine) + 1) at most 3", "for every i in machine.items: i.quantity",
               "(sum of i.sku for i in machine.items) at most 3", "machine.state equals 3",
               "machine.state equals rich(machine: machine)", "machine.credit is one of Idle",
               "rich(machine: machine) is one of Idle", "machine.open", "whenever machine.open: machine.credit at least 0"]
        for src in bad:
            with self.subTest(src=src):
                errs = base().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
        errs = base().always("  I9  for every machine in machines: "
                             "(sum of i.quantity for i in machine.items) at most machine.credit").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"])

    def test_kinds_after_third_review(self):
        """셋째 검토: (changes)와 이름 붙은 타입의 yes or no, 정의의 결과, 개체 변수, 열거 값의 이름, is one of 의 왼쪽,
        엔티티 매개변수의 인자, equals 의 항."""
        extra = ("\ntype Flag is yes or no\ntype Phase is one of Idle, Collecting\n"
                 "\nentity Item\n  sku : Sku\n"
                 "\ndefine rich(machine) : yes or no\n  is machine.credit at least 1000\n"
                 "\ndefine phase(machine) : Phase\n  is machine.state\n")
        fields = ("  weight : Grams\n  items  : list of Item\n  best   : Item\n  label  : Sku\n"
                  "  open   : yes or no (changes)\n  shut   : Flag\n  mode   : Phase")
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams", fields)
                        .edit("small.world", "weight 200", "weight 200, best i1, label s1, mode Idle, open yes, shut no")
                        .add("small.world", "  item i1: sku s1\n"))
        # 맨 경로와 예·아니오 값끼리의 견주기는 C-42 뒤로 오류다(결정 161. 예·아니오 값끼리는 남은 질문이라 가장 좁게 둔다)
        ok = ["machine.open equals yes", "machine.shut equals no", "whenever machine.open equals yes: machine.credit at least 0",
              "machine.mode is one of Idle", "phase(machine: machine) equals machine.state",
              "machine.state equals Idle", "machine.mode is not Collecting", "rich(machine: machine) equals yes"]
        for src in ok:
            with self.subTest(src=src):
                base().always(f"  I9  for every machine in machines: {src}").load()
        bad = ["machine equals 3", "(machine + 1) at most 3", "machine", "machine.credit equals Idle",
               "machine.open equals Idle", "machine.label equals Idle", "machine.best is one of Idle",
               "machine.items is one of Idle", "machine.label is one of Idle",
               "rich(machine: 5) equals yes", "rich(machine: machine.open) equals yes", "rich(machine: machine.label) equals yes",
               "rich(machine: machine.best) equals yes", "machine.open equals (machine.credit at most 5)",
               "(machine.credit at most 5) is not machine.open",
               "machine.open", "machine.shut", "whenever machine.open: machine.credit at least 0",
               "machine.open equals machine.shut", "machine.open equals rich(machine: machine)"]
        for src in bad:
            with self.subTest(src=src):
                errs = base().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
        self.assertIn("exactly when", base().always("  I9  for every machine in machines: "
                                                     "machine.open equals (machine.credit at most 5)").errors()[0][1].message)
        self.assertIn("Machine 개체", base().always("  I9  for every machine in machines: "
                                                  "rich(machine: machine.best) equals yes").errors()[0][1].message)
        base().add("wallet.goethe", "\ndefine isopen(machine) : yes or no\n  is machine.open equals yes\n").load()
        errs = base().add("wallet.goethe", "\ndefine isopen(machine) : yes or no\n  is machine.open\n").errors()
        self.assertEqual(codes(errs), ["expr-kind"])   # 결정 161
        errs = base().add("wallet.goethe", "\ndefine badkind(machine) : Sku\n  is machine.open\n").errors()
        self.assertEqual(codes(errs), ["define-result"])

    def test_kinds_after_fourth_review(self):
        """넷째 검토: 개체를 내는 호출을 인자로 줌, 열거·개체 결과의 정의의 본문, one of 의 빈칸."""
        extra = ("\ntype Phase is  one  of Idle, Collecting\n"
                 "\nentity Item\n  sku : Sku\n"
                 "\ndefine rich(machine) : yes or no\n  is machine.credit at least 1000\n"
                 "\ndefine b(machine) : Item\n  is machine.best\n"
                 "\ndefine p2(machine) : one  of Idle, Collecting\n  is machine.state\n")
        fields = "  weight : Grams\n  best   : Item\n  label  : Sku\n  mode   : Phase"
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams", fields)
                        .edit("small.world", "weight 200", "weight 200, best i1, label s1, mode Idle")
                        .add("small.world", "  item i1: sku s1\n"))
        for src in ["machine.mode is one of Idle", "machine.mode equals Idle", "p2(machine: machine) is one of Idle",
                    "b(machine: machine) equals machine.best"]:
            with self.subTest(src=src):
                base().always(f"  I9  for every machine in machines: {src}").load()
        errs = base().always("  I9  for every machine in machines: rich(machine: b(machine: machine)) equals yes").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        for body in ["define st(machine) : Phase\n  is machine.best\n", "define it(machine) : Item\n  is machine.state\n",
                     "define m2(machine) : Item\n  is machine\n"]:
            with self.subTest(body=body):
                errs = base().add("wallet.goethe", "\n" + body).errors()
                self.assertEqual(codes(errs), ["define-result"])
        self.assertIn("Item 개체", base().add("wallet.goethe", "\ndefine it(machine) : Item\n  is machine.state\n")
                      .errors()[0][1].message)

    def test_kinds_after_fifth_review(self):
        """다섯째 검토: 결과의 one  of, 근거를 붙인 인자, 조회(<엔티티> of <경로>), 필드의 one  of. 다섯째 검토가 함께 보던
        결과의 꼬리(': Item, at least 1')는 1단계의 사부터 define-form 이라(PR #180 남은 질문 4, 결정 221) 정의 b 의 결과
        타입에서 뗐다. 그 오류는 test_c37_answers3.ResultTypeComma 가 본다. 정의 b 는 개체를 낸다. 참조 필드를 그대로 내면 그 값은
        이름이라 itemok 이 읽지 못한다(결정 412, C-75)."""
        extra = ("\nentity Item\n  sku : Sku\n  maker : one  of Acme, Bolt\n"
                 "\ndefine rich(machine) : yes or no\n  is machine.credit at least 1000\n"
                 "\ndefine itemok(item) : yes or no\n  is item.maker equals Acme\n"
                 "\ndefine b(machine) : Item\n  is item of machine.best\n")
        fields = "  weight : Grams\n  best   : Item\n  label  : Sku"
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams", fields)
                        .edit("small.world", "weight 200", "weight 200, best i1, label s1")
                        .add("small.world", "  item i1: sku s1, maker Acme\n"))
        for src in ["itemok(item: b(machine: machine)) equals yes", "machine.best.maker is one of Acme",
                    "machine.best.maker equals Bolt"]:
            with self.subTest(src=src):
                base().always(f"  I9  for every machine in machines: {src}").load()
        for src in ["rich(machine: b(machine: machine) since Vend.I1) equals yes", "rich(machine: machine.best since Vend.I1) equals yes",
                    "itemok(item: machine since Vend.I1) equals yes", "itemok(item: machine of machine.label) equals yes",
                    "(machine of machine.label) equals Acme", "machine.best.maker equals 3"]:
            with self.subTest(src=src):
                errs = base().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
        for body in ["define p3(machine) : one  of Idle, Collecting\n  is machine.best\n",
                     "define own3(item) : Item\n  is machine of item.sku\n"]:
            with self.subTest(body=body):
                self.assertEqual(codes(base().add("wallet.goethe", "\n" + body).errors()), ["define-result"])

    def test_kinds_after_sixth_review(self):
        """여섯째 검토: 조건식을 인자와 is one of 의 왼쪽에 씀, 이름·목록 본문과 결과, 조회의 열쇠와 count of 의 인자."""
        extra = ("\ntype Phase is one of Idle, Collecting\n"
                 "\nentity Item\n  sku : Sku\n"
                 "\ndefine rich(machine) : yes or no\n  is machine.credit at least 1000\n")
        fields = "  weight : Grams\n  items  : list of Item\n  best   : Item\n  label  : Sku\n  open   : yes or no\n  mode   : Phase"
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams", fields)
                        .edit("small.world", "weight 200", "weight 200, best i1, label s1, mode Idle, open yes")
                        .add("small.world", "  item i1: sku s1\n"))
        for src in ["rich(machine: machine.credit at least 5) equals yes", "rich(machine: not (rich(machine: machine) equals yes)) equals yes",
                    "rich(machine: machine.mode is one of Idle) equals yes",
                    "rich(machine: for every i in machine.items: i.sku equals machine.label) equals yes",
                    "(machine.credit at most 5) is one of Idle", "(not (rich(machine: machine) equals yes)) is one of Idle",
                    "(machine of machine.open) equals machine"]:
            with self.subTest(src=src):
                errs = base().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
                self.assertNotIn("그대로 조건이 되지 않습니다", errs[0][1].message)     # 맨 부름(결정 260)이 먼저 걸리면 볼 것을 못 본다
        self.assertIn("조건식", base().always("  I9  for every machine in machines: "
                                           "rich(machine: machine.credit at least 5) equals yes").errors()[0][1].message)
        for body in ["define b1(machine) : Item\n  is machine.label\n", "define b2(machine) : Item\n  is machine.items\n",
                     "define b3(machine) : Phase\n  is machine.label\n", "define b5(machine) : Sku\n  is machine.mode\n",
                     "define b6(machine) : Sku\n  is machine\n"]:
            with self.subTest(body=body):
                self.assertEqual(codes(base().add("wallet.goethe", "\n" + body).errors()), ["define-result"])
        base().add("wallet.goethe", "\ndefine b7(machine) : Sku\n  is machine.label\n").load()
        base().add("wallet.goethe", "\ndefine b8(machine) : list of Item\n  is machine.items\n").load()

    def test_count_argument_kind(self):
        """count of 의 인자는 사건이 가리키는 개체다(여섯째 검토)."""
        base = lambda: (Files().edit("wallet.goethe", "  weight : Grams", "  weight : Grams\n  open   : yes or no")
                        .edit("small.world", "weight 200", "weight 200, open yes"))
        base().always("  I9  for every machine in machines: (count of CreditAdded(machine)) at least 0").load()
        for arg in ["machine.open", "machine.state", "5"]:
            with self.subTest(arg=arg):
                errs = base().always(f"  I9  for every machine in machines: (count of CreditAdded({arg})) at least 0").errors()
                self.assertEqual(codes(errs), ["expr-kind"])

    def test_kinds_after_seventh_review(self):
        """일곱째 검토: 예시 밖의 인스턴스 이름, count of 의 인자와 사건의 엔티티, 수인 조회의 열쇠."""
        extra = ("\ntype Phase is one of Idle, Collecting\n\nentity Item\n  sku : Sku\n"
                 "\ndefine itemok(item) : yes or no\n  is item.sku equals item.sku\n")
        fields = "  weight : Grams\n  items  : list of Item\n  best   : Item\n  label  : Sku\n  mode   : Phase"
        base = lambda: (Files().add("wallet.goethe", extra).edit("wallet.goethe", "  weight : Grams", fields)
                        .edit("small.world", "weight 200", "weight 200, best i1, label i1, mode Idle")
                        .add("small.world", "  item i1: sku s1\n"))
        for src in ["m1.credit at least 0", "m1.mode is one of Idle", "itemok(item: item of i1) equals yes",
                    "(count of CreditAdded(m1)) at least 0", "machine.best equals item of machine.label"]:
            with self.subTest(src=src):
                base().always(f"  I9  for every machine in machines: {src}").load()
        # 개체 대신 넘긴 이름은 종류는 맞지만 계산할 때 필드를 읽지 못하던 것이라 읽을 때의 오류가 되었다(결정 409, C-74)
        errs = base().always("  I9  for every machine in machines: itemok(item: i1) equals yes").errors()
        self.assertEqual(codes(errs), ["unknown-field"])
        # 이름 타입의 필드로 찾는 조회는 범위가 적은 값이 모두 그 엔티티의 이름이 아니면 읽을 때의 오류다(결정 412, C-75). 범위의 줄을
        # 가리킨다(결정 416, C-76)
        errs = base().edit("small.world", "label i1", "label s1").always("  I9  for every machine in machines: machine.best equals item of machine.label").errors()
        self.assertEqual(codes(errs), ["unknown-stock"])
        for src in ["(m1.state + 1) at least 0", "itemok(item: m1) equals yes", "(count of CreditAdded(machine.best)) at least 0",
                    "(count of CreditAdded(machine.items)) at least 0", "(count of CreditAdded(machine.label)) at least 0",
                    "(count of CreditAdded(i1)) at least 0", "machine.best equals item of machine.credit"]:
            with self.subTest(src=src):
                errs = base().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["expr-kind"])
        # 행의 인스턴스 이름은 1단계의 사부터 행에서 묶이지 않은 이름(row-name, 결정 113)이 먼저 막는다. 예전에는 expr-kind 였다
        errs = base().edit("vend.goethe", "(machine.credit + 500) at most 3000", "(m1.mode + 500) at most 3000").errors()
        self.assertEqual(codes(errs), ["row-name"])
        self.assertIn("m1", errs[0][1].message)
        errs = base().edit("vend.goethe", "(machine.credit + 500) at most 3000", "(machine.mode + 500) at most 3000").errors()
        self.assertEqual(codes(errs), ["expr-kind"])
        # 정의 안의 인스턴스 이름은 C-37 다부터 결정 103(인자로 받은 개체의 필드만 읽음)의 오류가 먼저 막는다
        errs = base().add("wallet.goethe", "\ndefine bad(machine) : Won\n  is m1.mode\n").errors()
        self.assertEqual(codes(errs), ["define-reads"])

    def test_instances_and_counts_follow_the_model(self):
        """여덟째 검토(일곱째 고침의 회귀): count of 는 대상의 인스턴스로 세고, 이름이 겹치면 대상의 인스턴스가 먼저이며,
        효과의 둘째 인자(per line 의 줄)는 같은 이름의 인스턴스가 아니다(model.ev, core.expand_emit).
        1단계의 사부터 행은 일곱 칸이고 내보냄은 인자를 이름으로 적는다(결정 113). 내보내는 사건의 효과는 대상 자신의
        필드에 닿지 못하므로 줄의 무게는 다른 개체(호퍼)의 (changes) 필드에 준다."""
        row2 = "| nothing                                     | nothing         |"
        tray = (Files().edit("wallet.goethe", "\nentity Machine", "\nentity Tray\n  load : Won\n\nentity Machine")
                .edit("wallet.goethe", "  weight : Grams\n  state", "  weight : Grams\n  tray   : Tray\n  state")
                .add("wallet.goethe", "\nevent TrayFilled(tray)\n")
                .edit("small.world", "machine m1: price 1500, weight 200",
                      "tray t1: load 2500\n  machine m1: price 1500, weight 200, tray t1")
                .edit("vend.goethe", "emitted  : CreditAdded, CreditCleared", "emitted  : CreditAdded, CreditCleared, TrayFilled")
                .edit("vend.goethe", row2, "| nothing | TrayFilled(tray: machine.tray) |"))
        tray.always("  I9  for every machine in machines: (count of TrayFilled(machine)) at most 3").load()
        twin = (Files().edit("wallet.goethe", "\ndefine change_due", "\nentity Item\n  credit : Won\n\ndefine change_due")
                .add("small.world", "  item m1: credit 100\n"))
        twin.always("  I9  change_due(machine: m1) at least 0", "  I10 (count of CreditAdded(m1)) at least 0").load()
        (Files().edit("wallet.goethe", "\ndefine change_due", "\nentity Item\n  credit : Won\n\ndefine change_due")
         .add("small.world", "  item m1: credit 100\n")
         .edit("vend.goethe", "expect: (m1.credit times 2) equals 2000", "expect: (count of CreditAdded(m1)) equals 2")).load()

        def line(effect):
            return (Files().edit("wallet.goethe", "\nentity Machine",
                                 "\nentity Line\n  quantity : Grams\n\nentity Box\n  quantity : Won\n\n"
                                 "entity Hopper\n  load : Grams (changes)\n\nentity Machine")
                    .edit("wallet.goethe", "  weight : Grams\n  state",
                          "  weight : Grams\n  lines  : list of Line\n  hopper : Hopper\n  state")
                    .add("wallet.goethe", f"\nevent Loaded(machine, line)\n  effect: {effect}\n")
                    .edit("small.world", "machine m1: price 1500, weight 200",
                          "hopper h1: load 0\n  machine m1: price 1500, weight 200, hopper h1")
                    .add("small.world", "  box line: quantity 100\n")
                    .edit("vend.goethe", "emitted  : CreditAdded, CreditCleared", "emitted  : CreditAdded, CreditCleared, Loaded")
                    .edit("vend.goethe", "\n  state    : ", "\n  state    : Hopper.load, ")
                    .edit("vend.goethe", row2, "| nothing | for every line in machine.lines: Loaded(line: line) |"))
        # 효과의 line 은 사건의 인자(Line, g)다. 범위의 인스턴스 line(Box, KRW)으로 읽었다면 단위가 맞지 않는다
        line("hopper of machine.hopper load increases by line.quantity").load()
        errs = line("hopper of machine.hopper load increases by line.quantity as KRW").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"])

    def test_define_with_two_parameters_is_explored(self):
        """매개변수가 둘인 정의도 탐색이 범위의 개체를 짝지어 결과 타입의 한계를 본다."""
        tray = "\nentity Tray\n  load : Won\n"
        f = Files().edit("wallet.goethe", "\ndefine change_due", tray + "\ndefine change_due")
        f.add("wallet.goethe", "\ndefine fill(machine, tray) : Won\n  is smaller of machine.credit and tray.load\n")
        f.add("small.world", "  tray t1: load 2500\n")
        vocab, feat, world = f.load()
        self.assertEqual(vocab.defines["fill"]["basis"], "type")
        self.assertEqual(problems(vocab, feat, world), [])
        f = Files().edit("wallet.goethe", "\ndefine change_due", tray + "\ndefine change_due")
        f.add("wallet.goethe", "\ndefine both(machine, tray) : Won\n  is machine.credit + tray.load since Vend.I1\n")
        f.add("small.world", "  tray t1: load 2500\n")
        vocab, feat, world = f.load()
        self.assertIn("negative", problems(vocab, feat, world))

    def test_example_divisor_uses_the_world_names(self):
        """examples 의 expect 는 범위의 인스턴스 이름을 쓴다. 0 을 포함하지 않는 타입의 필드로 나누면 근거가 필요 없다."""
        f = Files().edit("wallet.goethe", "type Grams  is integer g, between 0 and 1000 inclusive",
                         "type Grams  is integer g, between 1 and 1000 inclusive")
        f.edit("vend.goethe", "expect: (m1.credit times 2) equals 2000",
               "expect: (m1.weight divided by m1.weight rounded down to 1) equals 1")
        vocab, feat, world = f.load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], [])

    def test_builtin_count_is_not_a_new_form_type(self):
        """새 꼴에서 선언 없이 쓴 Count 는 한계가 없으므로 오류다(결정 109, 146)."""
        errs = Files().edit("wallet.goethe", "  weight : Grams", "  weight : Count").errors()
        self.assertEqual(codes(errs), ["type-limit"])
        self.assertIn("Count", errs[0][1].message)
        errs = Files().add("wallet.goethe", "\ndefine n(machine) : Count\n  is machine.credit - machine.price\n").errors()
        self.assertEqual(codes(errs), ["type-limit"])
        errs = Files().edit("wallet.goethe", "  weight : Grams", "  weight : integer").errors()
        self.assertEqual(codes(errs), ["type-limit"])

    def test_since_guard_needs_a_when(self):
        """효과에는 근거(since)를 적지 않는다. 효과의 근거는 그 사건을 내보내는 행의 when 이다(결정 169, C-37 라).
        예전(C-37 나)에는 효과의 since guard 를 받고 always 행이 내보내면 since-guard 였다.
        1단계의 사부터 Vend 의 사건은 효과가 없으므로 내보내지 않는 사건 Bonus 의 효과로 본다."""
        for eff in ("machine.credit decreases by machine.credit", "machine.credit increases by 500"):
            with self.subTest(eff):
                errs = bonus(eff + " since guard").errors()
                self.assertEqual(codes(errs), ["effect-target"])
                self.assertIn("결정 169", errs[0][1].message)

    def test_unit_mismatch_is_reported_once(self):
        errs = Files().edit("wallet.goethe", "is larger of (machine.credit - machine.price) and 0",
                            "is larger of (machine.credit - machine.weight) and 0").errors()
        self.assertEqual(codes(errs), ["unit-mismatch"])

    def test_effects_are_limited_on_the_bundle(self):
        """한 필드에 닿는 효과는 더한 새 값 하나로 한계를 본다. 더하는 중간값에는 한계가 없다(결정 110, 135).
        1단계의 사부터 내보내는 사건의 효과는 대상 자신의 필드에 닿지 못하므로 다른 개체(쟁반)의 필드에 준다."""
        f = Files().edit("wallet.goethe", "\nentity Machine", "\nentity Tray\n  load : Won (changes)\n\nentity Machine")
        f.edit("wallet.goethe", "  weight : Grams", "  weight : Grams\n  tray   : Tray")
        f.add("wallet.goethe", "\nevent Big(machine)\n  effect: tray of machine.tray load increases by 3000\n"
              "\nevent Back(machine)\n  effect: tray of machine.tray load decreases by 3000\n")
        f.edit("small.world", "machine m1: price 1500, weight 200", "tray t1: load 0\n  machine m1: price 1500, weight 200, tray t1")
        f.edit("vend.goethe", "emitted  : CreditAdded, CreditCleared", "emitted  : CreditAdded, CreditCleared, Big, Back")
        f.edit("vend.goethe", "\n  state    : ", "\n  state    : Tray.load, ")
        for emits in ("CreditAdded(), Big(), Back()", "Back(), CreditAdded(), Big()"):
            g = Files()
            g.texts = dict(f.texts)
            g.edit("vend.goethe", "| CreditAdded()   |", f"| {emits} |")
            vocab, feat, world = g.load()
            with self.subTest(emits=emits):
                self.assertEqual(problems(vocab, feat, world), [])

    def test_as_without_a_literal_is_a_question(self):
        """리터럴이 없는 as(단위만 바꿔 붙임)도 판별 질문의 대상이다(결정 132). 값 전체에 1 을 더하고 뺀다."""
        f = Files().edit("wallet.goethe", "is (machine.credit divided by 500 rounded down to 1) as pieces",
                         "is (machine.credit divided by machine.price rounded down to 1 since Vend.I1) as pieces")
        vocab, feat, _ = f.load()
        ops = [m for m in mutants_with_operator(vocab, feat) if m[4] == "as"]
        self.assertEqual([m[1] for m in ops], ["값 → 값 + 1", "값 → 값 - 1"])

    def test_one_of_member_is_named(self):
        errs = Files().edit("wallet.goethe", "type Pieces is integer pieces, between 0 and 6 inclusive",
                            "type Pieces is integer pieces, one of 0, 2.5, 6").errors()
        self.assertEqual(codes(errs), ["type-limit"])
        self.assertIn("one of 의 값", errs[0][1].message)


class Coverage(unittest.TestCase):
    """독립 검토가 시험이 지키지 않는다고 짚은 곳(구간의 셈, 단위의 규칙, 자리 제한, 문장의 as 변이, 진단의 글)."""

    def test_intervals(self):
        """선언된 전체에서 한계 안이면 "type", 넘을 수 있으면 근거가 없다(결정 133)."""
        cases = [("machine.credit divided by 7 rounded up to 100", "type"),       # 0~500
                 ("machine.credit divided by 1 rounded up to 7", None),           # 3003 까지
                 ("(machine.credit - 1500) times 2", None),                       # -3000~3000
                 ("(machine.credit - 1500) times 1", None),                       # 아래로 넘음
                 ("(1500 - machine.credit) times (0 - 1)", None),                 # -1500~1500: 음수끼리의 곱
                 ("((3000 - machine.credit) times (0 - 1)) + 3000", "type"),      # 0~3000
                 ("smaller of machine.credit and machine.price", "type"),
                 ("smaller of (machine.credit - 1) and 5", None),                 # -1 까지
                 ("remainder of machine.credit by 3001", "type"),                 # 0~3000
                 ("remainder of machine.credit by 3002", None),                   # 0~3001
                 ("remainder of machine.credit by (machine.price + 2)", None),    # 나누는 수 2~3002 → 0~3001
                 # 1~3001 → 0~3000 이지만 Won 의 step 100 의 눈금 밖일 수 있다(credit 200, price 100 이면 99. 결정 173)
                 ("remainder of machine.credit by (machine.price + 1)", None),
                 ("larger of (machine.credit + 1) and 0", None),                  # 3001 까지
                 ("smaller of half_credit(machine: machine) and 3000", "type"),   # 정의의 결과는 그 타입 안
                 ("half_credit(machine: machine) + 1", None),                     # Won 의 위 3000 + 1
                 ]
        for body, want in cases:
            with self.subTest(body=body):
                vocab, feat, _ = Files().add("wallet.goethe", f"\ndefine probe(machine) : Won\n  is {body}\n").load()
                self.assertEqual(vocab.defines["probe"]["basis"], want)
                if want is None:
                    self.assertIn("no-basis", [p["code"] for p in closure(feat, vocab)])

    def test_unit_rules_beyond_add_and_times(self):
        for src in ["(remainder of machine.credit by machine.weight) equals 0",
                    "machine.credit between 0 and machine.weight inclusive",
                    "machine.credit between machine.weight and 3000 inclusive",
                    "(sum of m.credit for m in machines where (m.weight at most m.price)) at most 9000",
                    # count of 는 더하고 빼고 견줄 때 상대의 단위를 받는다(2단계의 라, 5-3 의 (가)). 담는 자리는 지금처럼이다
                    "machine.credit at most ((count of Insert(machine)) times 1)"]:
            with self.subTest(src=src):
                errs = Files().always(f"  I9  for every machine in machines: {src}").errors()
                self.assertEqual(codes(errs), ["unit-mismatch"])
        errs = Files().edit("wallet.goethe", "type Grams  is integer g,", "type Grams  is integer 1abc,").errors()
        self.assertEqual(codes(errs), ["type-limit"])

    def test_since_inside_as_is_a_basis(self):
        vocab, _, _ = Files().edit("wallet.goethe", "is (machine.credit divided by 500 rounded down to 1) as pieces",
                                   "is ((machine.credit divided by 499 rounded down to 1) since Vend.I1) as pieces").load()
        self.assertEqual(vocab.defines["coins"]["basis"], "since")

    def test_one_of_in_any_order(self):
        vocab, _, _ = Files().edit("wallet.goethe", "type Pieces is integer pieces, between 0 and 6 inclusive",
                                   "type Pieces is integer pieces, one of 6, 0, 2").load()
        self.assertEqual((vocab.types["Pieces"].lo, vocab.types["Pieces"].hi), (0, 6))

    def test_where_is_checked_in_within(self):
        f = Files().edit("vend.goethe", "within\n  none",
                         "within\n  W1  within 1 minutes of Insert(machine): "
                         "(sum of m.credit for m in machines where whenever m.credit equals 0: m.price equals 0) "
                         "at least 0\n      requires checked")
        self.assertEqual(codes(f.errors()), ["construct-place"])

    def test_where_is_checked_in_within_and_examples(self):
        f = Files().edit("vend.goethe", "expect: (m1.credit times 2) equals 2000",
                         "expect: (sum of m.credit for m in machines where whenever m.credit equals 0: "
                         "m.price equals 0) equals 1000")
        self.assertEqual(codes(f.errors()), ["construct-place"])

    def test_statement_as_mutants(self):
        vocab, feat, _ = Files().always("  I9  for every machine in machines: "
                                        "((machine.credit divided by 500 rounded down to 1) as pieces) at most 6").load()
        ops = [m for m in mutants_with_operator(vocab, feat) if m[4] == "as" and m[5] == "I9"]
        self.assertEqual(len(ops), 2)

    def test_omitted_dynamic_field_starts_at_zero(self):
        """범위에 적지 않은 동적 필드는 0 으로 시작하고, 그 0 도 필드 타입의 한계 안이어야 한다."""
        errs = Files().edit("wallet.goethe", "between 0 and 3000 inclusive, step 100",
                            "between 100 and 3000 inclusive, step 100").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("credit", errs[0][1].message)

    def test_messages_of_new_parts(self):
        with self.assertRaises(WDViolation) as cm:
            value("machine.credit divided by machine.price rounded down to 1 since I1", price=0)
        self.assertIn("0 으로 나눕니다", str(cm.exception))
        # 모든 개체를 도는 sum of 는 C-37 다부터 결정 103의 오류라, 인자의 목록을 도는 sum of 로 본다
        vocab, feat, _ = (Files().edit("wallet.goethe", "  weight : Grams", "  weight : Grams\n  boxes  : list of Box")
                          .add("wallet.goethe", "\nentity Box\n  value : Won\n\ndefine total(machine) : Won\n"
                                                "  is sum of b.value for b in machine.boxes\n").load())
        msgs = [p["message"] for p in closure(feat, vocab) if p["code"] == "no-basis"]
        self.assertTrue(any("타입으로 정할 수 없음" in m for m in msgs), msgs)


class NegativeLiterals(unittest.TestCase):
    """숫자에 붙여 쓴 '-' 는 음수 리터럴이고, 뺄셈은 양쪽을 띄운 '-' 만이다. 한쪽만 붙인 '-' 는 오류다(결정 149, C-37 다).
    새 꼴에서만 그렇게 읽고 옛 꼴의 판정은 그대로다(결정 140)."""

    def why(self, src):
        errs = Files().always(f"  I9  for every machine in machines: {src}").errors()
        self.assertEqual(codes(errs), ["expr-syntax"])
        return errs[0][1].params["why"], errs[0][1].message

    def test_an_attached_minus_is_a_negative_literal(self):
        self.assertEqual(expr("machine.credit at least -100"),
                         ("cmp", "at least", ("field", ("var", "machine"), "credit"), ("num", -100)))
        self.assertEqual(expr("machine.credit between -100 and 3000 inclusive")[2:4], (("num", -100), ("num", 3000)))
        self.assertEqual(value("machine.credit + -500", credit=1000), 500)
        self.assertEqual(value("machine.credit - -500", credit=1000), 1500)
        self.assertEqual(value("-5 times 3"), -15)
        self.assertEqual(value("larger of -300 and (machine.credit - 500)", credit=0), -300)
        self.assertEqual(value("(-7) divided by 2 rounded half up to 1"), -4)

    def test_a_negative_literal_replaces_zero_minus(self):
        """'0 - 1' 로 적던 음수를 '-1' 로 적는다. 구간의 셈도 같다(결정 133)."""
        for body in ["(1500 - machine.credit) times -1", "(1500 - machine.credit) times (0 - 1)"]:
            with self.subTest(body=body):
                vocab, _, _ = Files().add("wallet.goethe", f"\ndefine probe(machine) : Won\n  is {body}\n").load()
                self.assertIsNone(vocab.defines["probe"]["basis"])
        vocab, _, _ = Files().add("wallet.goethe", "\ndefine probe(machine) : Won\n"
                                                   "  is ((3000 - machine.credit) times -1) + 3000\n").load()
        self.assertEqual(vocab.defines["probe"]["basis"], "type")

    def test_subtraction_needs_spaces_on_both_sides(self):
        for src in ["(machine.credit -100) at most 3000",
                    "(machine.credit- 100) at most 3000",
                    "(machine.credit-100) at most 3000",
                    "(5 -1) at most 3000",
                    "(machine.credit - machine.price -1) at most 3000",
                    "-machine.credit at most 0",
                    "machine.credit at least - 100"]:
            with self.subTest(src=src):
                why, msg = self.why(src)
                self.assertEqual(why, "minus")
                self.assertIn("양쪽을 띄운", msg)

    def test_fractions_and_rounding_units_stay_errors(self):
        self.assertEqual(self.why("(machine.credit - -1.5) at most 3000")[0], "fraction")
        self.assertEqual(self.why("(machine.credit divided by 3 rounded down to -100) at most 1000")[0], "round-unit")

    def test_an_effect_amount_may_be_negative(self):
        vocab, _, _ = bonus("machine.credit increases by -500").load()
        self.assertEqual(vocab.events["Bonus"]["effect"]["amount"], ("num", -500))

    def test_the_old_form_reads_minus_as_before(self):
        """표지가 없는 파일의 식은 지금처럼 읽는다: 'a -1' 과 'a-1' 은 뺄셈이고 '-1' 은 항이 아니다(결정 140)."""
        sub = ("bin", "-", ("field", ("var", "stock"), "on_hand"), ("num", 1))
        for src in ["stock.on_hand -1 at least 0", "stock.on_hand-1 at least 0", "stock.on_hand - 1 at least 0"]:
            with self.subTest(src=src):
                self.assertEqual(syntax.parse_expr(src, {}, line=1), ("cmp", "at least", sub, ("num", 0)))
        with self.assertRaises(GoetheError) as cm:
            syntax.parse_expr("stock.on_hand at least -1", {}, line=1)
        self.assertEqual(cm.exception.diagnostics[0].params["why"], "need-term")


if __name__ == "__main__":
    unittest.main()
