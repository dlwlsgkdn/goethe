# -*- coding: utf-8 -*-
"""goethe 2 1단계의 나: 식, 단위, 한계(C-37 나).

  cd goethe-lang
  python3 -m unittest tests.test_c37_expr

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 3의 타입 한계와 할 일 7을 본다.
새 식은 머리줄에 'grammar: 2' 를 단 새 꼴의 파일에서만 받고, 표지가 없는 파일은 옛 문법 그대로 읽는다(결정 140).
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
    """새 꼴의 표지(남은 질문: 표지의 꼴은 제안 문서와 결정이 정하지 않았다)."""

    def test_marked_files_are_the_new_form(self):
        vocab, feat, _ = Files().load()
        self.assertEqual((vocab.grammar, feat.grammar), (2, 2))

    def test_unmarked_files_are_the_old_form(self):
        vocab, feat, _ = syntax.load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        self.assertEqual((vocab.grammar, feat.grammar), (1, 1))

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
        """표지가 없는 파일의 식은 옛 파서가 읽으므로 times 따위는 지금처럼 해석 오류다."""
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        try:
            for fn in ("commerce.goethe", "small.world"):
                shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
            shutil.copy(os.path.join(FIX, "old_times.goethe"), os.path.join(work, "place_order.goethe"))
            with self.assertRaises(GoetheError) as cm:
                syntax.load(os.path.join(work, "place_order.goethe"))
        finally:
            shutil.rmtree(work, True)
        self.assertEqual([d.code for d in cm.exception.diagnostics], ["expr-syntax"])

    def test_old_form_decimal_is_read_as_before(self):
        """옛 꼴의 decimal 은 지금처럼 수 타입으로만 읽고 한계를 보지 않는다(오류로 올리는 것은 사, 결정 146)."""
        vocab, _, _ = syntax.load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        self.assertIn("Money", vocab.numeric)
        self.assertEqual(vocab.types, {})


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

    def test_decimal_reads_like_integer(self):
        """새 꼴의 decimal 은 지금처럼 수 타입으로 읽고 integer 와 같게 본다(오류로 올리는 것은 사, 결정 146)."""
        f = Files().edit("wallet.goethe", "type Won    is integer KRW,", "type Won    is decimal KRW,")
        vocab, _, _ = f.load()
        self.assertEqual((vocab.types["Won"].unit, vocab.types["Won"].hi), ("KRW", 3000))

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
        f = Files().add("wallet.goethe", "\ndefine gap(left, right) : Won\n  is larger of (left.credit - right.price) and 0\n")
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
        """whenever, exactly when, between 의 자리 제한은 새 꼴에서도 잇는다(결정 120). where 도 조건의 자리다."""
        errs = Files().edit("vend.goethe", "| (machine.credit + 500) at most 3000       |",
                            "| machine.credit between 0 and 2500 inclusive |").edit(
            "vend.goethe", "| not ((machine.credit + 500) at most 3000) |",
            "| not (machine.credit between 0 and 2500 inclusive) |").errors()
        self.assertEqual(codes(errs), ["construct-place", "construct-place"])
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
        """down 은 바닥, up 은 천장, toward zero 는 0 쪽, half up 은 반이면 위로, half even 은 반이면 짝수로
        (남은 질문: 반올림 방향의 뜻은 제안 문서가 낱말만 정했다)."""
        cases = [("down", 0, -4, 3), ("up", 0, -3, 4), ("toward zero", 0, -3, 3),
                 ("half up", 0, -3, 4), ("half even", 0, -4, 4)]
        for d, _, neg, pos in cases:
            with self.subTest(direction=d):
                self.assertEqual(value(f"(machine.credit - 700) divided by 200 rounded {d} to 1", credit=0), neg)
                self.assertEqual(value(f"(machine.credit + 700) divided by 200 rounded {d} to 1", credit=0), pos)
        self.assertEqual(value("5 divided by 2 rounded half even to 1"), 2)
        self.assertEqual(value("machine.credit divided by 3 rounded half up to 100", credit=1000), 300)
        self.assertEqual(value("machine.credit divided by 3 rounded down to 100", credit=1000), 300)
        self.assertEqual(value("machine.credit divided by 3 rounded up to 100", credit=1000), 400)

    def test_remainder_is_euclidean(self):
        """나머지는 나누는 수의 부호와 상관없이 0 이상이다(남은 질문: Lean 의 Int 나머지와 같다)."""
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
        errs = Files().edit("wallet.goethe", "effect: machine credit increases by 500",
                            "effect: machine credit increases by machine.weight").errors()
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

    def test_old_form_has_no_as_mutants(self):
        vocab, feat, _ = syntax.load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        self.assertEqual([m for m in mutants_with_operator(vocab, feat) if m[4] == "as"], [])


if __name__ == "__main__":
    unittest.main()
