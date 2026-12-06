# -*- coding: utf-8 -*-
"""goethe 2 1단계의 다: 어휘와 범위의 새 꼴(C-37 다).

  cd goethe-lang
  python3 -m unittest tests.test_c37_vocab_world

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 3(사건의 값, (changes), 받는 사건의 effect:), 6(정의가 읽는
것, 결정 103), 8(범위의 values 와 bound, 결정 108, 109, 138, audit 의 전수의 셋, 결정 107, 133)을 본다. 새 꼴은 머리줄에
'grammar: 2' 를 단 어휘를 쓰는 파일에서만 받고, 표지가 없는 파일은 옛 문법 그대로 읽는다(결정 140). 범위 파일에는
표지가 없으므로, 범위의 새 줄(values, bound)은 새 꼴의 어휘를 쓰는 범위에서만 받는다(결정 148의 2).

시험 자료는 tests/fixtures/c37/ 의 어휘 shop.goethe(Shop), 기능 till.goethe(Till), 범위 shop.world 와 shop_bound.world 다.
수 타입의 위 한계, bound 줄, 열거할 값처럼 사람이 정할 새 값은 이 시험 자료에만 두고 기존 파일에는 싣지 않는다.
출력째로 지키는 것은 적합성 사례 c37-* 가운데 다의 것이다(tests/README.md).
"""
import argparse
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.check import print_check, run_check  # noqa: E402
from goethe_lang.closure import closure  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.evidence import print_audit, run_audit  # noqa: E402
from goethe_lang.explore import define_args, explore, exploration_problems  # noqa: E402
from goethe_lang.ledger import NO_LEDGER  # noqa: E402
from goethe_lang.model import Model  # noqa: E402
from goethe_lang.questions import distinguish  # noqa: E402
from goethe_lang.evidence import reliance  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "c37")


def text(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


class Files:
    """시험 자료의 사본을 임시 폴더에 두고 읽는다. 바꿀 글은 어휘 shop.goethe, 기능 till.goethe, 범위 shop.world 의 이름으로 가리킨다."""

    def __init__(self, world="shop.world"):
        self.dir = tempfile.mkdtemp(prefix="goethe-c37-")
        self.texts = {"shop.goethe": text("shop.goethe"), "till.goethe": text("till.goethe"),
                      "shop.world": text(world)}

    def edit(self, name, old, new):
        assert old in self.texts[name], old
        self.texts[name] = self.texts[name].replace(old, new, 1)
        return self

    def add(self, name, extra):
        self.texts[name] += extra
        return self

    def write(self):
        """사본을 쓰고 기능의 경로를 돌려준다. 범위는 명령이 기본으로 찾는 small.world 라는 이름으로 둔다."""
        for name, t in self.texts.items():
            with open(os.path.join(self.dir, "small.world" if name == "shop.world" else name), "w",
                      encoding="utf-8") as fh:
                fh.write(t)
        return os.path.join(self.dir, "till.goethe")

    def load(self):
        try:
            return syntax.load(self.write())
        finally:
            shutil.rmtree(self.dir, True)

    def errors(self):
        """읽을 때의 오류 [(코드, 진단)]. 오류가 없으면 시험이 실패한다."""
        try:
            self.load()
        except GoetheError as e:
            return [(d.code, d) for d in e.diagnostics]
        raise AssertionError("오류가 나지 않았습니다")

    def reasons(self, code):
        """그 코드의 진단마다 이유 조각의 열쇠(params 의 why)나 문안. 열쇠가 없으면 문안이다."""
        return [d.message for c, d in self.errors() if c == code]


def codes(errs):
    return [c for c, _ in errs]


def problems(vocab, feat, world):
    out = [p["code"] for p in closure(feat, vocab)]
    model = Model(vocab, feat, world)
    out += [p["code"] for p in exploration_problems(model, explore(model))]
    return out


def run(fn, printer, **kw):
    """명령 하나를 장부에 쓰지 않고 돌려 (결과, 사람용 출력)을 돌려준다."""
    res = fn(argparse.Namespace(**kw))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        printer(res)
    return res, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        # 시험은 장부를 쓰지 않는다(check 가 통과해도 시험 자료 옆에 장부가 생기지 않게)
        old = os.environ.get(NO_LEDGER)
        os.environ[NO_LEDGER] = "1"
        self.addCleanup(lambda: os.environ.pop(NO_LEDGER) if old is None else os.environ.__setitem__(NO_LEDGER, old))


class Fixture(Base):
    """시험 자료 자체가 새 꼴로 읽히고 check 를 통과한다."""

    def test_the_fixture_loads_and_passes(self):
        vocab, feat, world = Files().load()
        self.assertEqual(vocab.grammar, 2)
        self.assertEqual(problems(vocab, feat, world), [])

    def test_the_bound_fixture_passes_with_a_scope_edge(self):
        vocab, feat, world = Files("shop_bound.world").load()
        self.assertEqual(problems(vocab, feat, world), [])


class Heads(Base):
    """새 꼴의 어휘는 머리를 접두가 아니라 낱말로 가른다(PR #168 이 다로 넘긴 것)."""

    def test_a_word_that_is_not_a_head_is_an_error(self):
        f = Files().add("shop.goethe", "\neventually RefundTimeout(machine)\n")
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_a_head_glued_to_a_word_is_an_error(self):
        f = Files().add("shop.goethe", "\ndefineX gap2(machine: Machine) : Won\n  is machine.credit\n")
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_record_is_not_yet(self):
        f = Files().add("shop.goethe", "\nrecord Line\n  quantity : Won\n")
        errs = f.errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        self.assertIn("record", errs[0][1].message)

    def test_a_bare_event_line_is_an_error_in_the_new_form(self):
        self.assertEqual(codes(Files().add("shop.goethe", "\nevent\n").errors()), ["event-form"])

    def test_an_event_needs_parentheses_in_the_new_form(self):
        self.assertEqual(codes(Files().add("shop.goethe", "\nevent Tick\n").errors()), ["event-form"])

    def test_the_old_form_still_drops_unknown_heads(self):
        """옛 꼴은 지금처럼 접두로 가르고 모르는 머리를 버린다(결정 140). 다만 record 는 C-42 뒤로 옛 꼴에서도
        '아직 받지 않는 꼴'의 오류다(결정 162. 그 줄을 쓰는 기존 파일과 사례가 없어 옛 꼴에도 넣었다)."""
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in ("commerce.goethe", "small.world", "place_order.goethe"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
        with open(os.path.join(work, "commerce.goethe"), "a", encoding="utf-8") as fh:
            fh.write("\ntypo Something\n")
        vocab, _, _ = syntax.load(os.path.join(work, "place_order.goethe"))
        self.assertEqual(vocab.grammar, 1)
        with open(os.path.join(work, "commerce.goethe"), "a", encoding="utf-8") as fh:
            fh.write("\nrecord Line\n  quantity : Count\n")
        with self.assertRaises(GoetheError) as cm:
            syntax.load(os.path.join(work, "place_order.goethe"))
        self.assertEqual(cm.exception.code, "vocab-head")


class EventValues(Base):
    """사건의 이름 붙은 값(5절, 할 일 3). 엔티티 인자는 이름만, 값은 이름과 타입을 적는다."""

    def test_values_are_read_apart_from_the_entities(self):
        vocab, _, _ = Files().load()
        d = vocab.events["Insert"]
        self.assertEqual(d["params"], ["machine"])
        self.assertEqual([(v["name"], v["type"]) for v in d["values"]], [("coin", "Coin"), ("kind", "Kind")])
        self.assertEqual(vocab.events["Refund"]["values"], [])

    def test_an_emitted_event_may_carry_yes_or_no(self):
        f = (Files().add("shop.goethe", "\nevent Lit(machine, on: yes or no)\n")
             .edit("till.goethe", "emitted  : CreditAdded, CreditCleared", "emitted  : CreditAdded, CreditCleared, Lit")
             .edit("till.goethe", "| Collecting | nothing       |", "| Collecting | Lit           |"))
        vocab, _, _ = f.load()
        self.assertEqual([(v["name"], v["type"]) for v in vocab.events["Lit"]["values"]], [("on", "yes or no")])

    def assert_value_error(self, params, reason):
        errs = Files().add("shop.goethe", f"\nevent Odd({params})\n").errors()
        self.assertEqual(codes(errs), ["event-value"])
        self.assertIn(reason, errs[0][1].message)

    def test_unknown_type(self):
        self.assert_value_error("machine, coin: Nope", "Nope 이(가) 어휘에 없습니다")

    def test_unbounded_builtin(self):
        self.assert_value_error("machine, n: Count", "한계가 없어")
        self.assert_value_error("machine, n: integer", "한계가 없어")

    def test_inline_one_of_is_not_read_inside_parentheses(self):
        self.assert_value_error("machine, kind: one of Cash, Card", "이름을 붙여 선언해")

    def test_text_and_lists_are_not_yet(self):
        self.assert_value_error("machine, note: text", "4단계")
        self.assert_value_error("machine, items: list of Machine", "4단계")

    def test_an_entity_is_named_without_a_type(self):
        self.assert_value_error("m: Machine", "이름만 적습니다")

    def test_twice(self):
        self.assert_value_error("machine, coin: Coin, coin: Coin", "두 번")
        self.assert_value_error("machine, machine", "두 번")


class ReceivedEffect(Base):
    """effect: 는 내보내는 사건에만 붙는다(결정 135)."""

    def test_an_effect_on_a_received_event_is_an_error(self):
        f = Files().edit("shop.goethe", "event Refund(machine)\n",
                         "event Refund(machine)\n  effect: machine credit decreases by machine.credit\n")
        errs = f.errors()
        self.assertEqual(codes(errs), ["effect-target"])
        self.assertIn("받는 사건 Refund", errs[0][1].message)


class DefineParams(Base):
    """정의의 매개변수에 엔티티 타입을 적는다(부록의 param, PR #167 의 남은 질문 15)."""

    def test_typed_parameters_name_their_entity(self):
        vocab, feat, world = Files().load()
        self.assertEqual(vocab.defines["gap"]["ptypes"], {"left": "Machine", "right": "Machine"})
        self.assertEqual(vocab.defines["gap"]["basis"], "type")    # 매개변수의 필드 구간을 알아 타입으로 확인
        model = Model(vocab, feat, world)
        self.assertEqual(define_args(model, vocab.defines["gap"]), [(("Machine", "m1"), ("Machine", "m1"))])

    def test_a_typed_define_is_explored(self):
        """매개변수의 타입을 알면 탐색이 그 정의를 범위의 개체마다 평가한다(결과가 한계를 넘으면 오류)."""
        f = (Files("shop_bound.world")
             .add("shop.goethe", "\ndefine over(left: Machine, right: Machine) : Won\n"
                                 "  is (right.credit - left.price) since Till.I1\n"))
        self.assertIn("negative", problems(*f.load()))

    def test_a_value_parameter_is_not_yet(self):
        errs = Files().add("shop.goethe", "\ndefine twice(amount: Won) : Won\n  is amount\n").errors()
        self.assertEqual(codes(errs), ["define-param"])
        self.assertIn("엔티티가 아닙니다", errs[0][1].message)

    def test_unknown_parameter_type(self):
        errs = Files().add("shop.goethe", "\ndefine odd(m: Nope) : Won\n  is 0\n").errors()
        self.assertEqual(codes(errs), ["define-param"])

    def test_twice(self):
        errs = Files().add("shop.goethe", "\ndefine odd(m: Machine, m: Machine) : Won\n  is m.credit\n").errors()
        self.assertEqual(codes(errs), ["define-param"])

    def test_parentheses_may_be_left_out_without_parameters(self):
        vocab, _, _ = Files().add("shop.goethe", "\ndefine nothing_due : Won\n  is 0\n").load()
        self.assertEqual(vocab.defines["nothing_due"]["params"], [])


class DefineReads(Base):
    """어휘의 정의는 인자로 받은 개체의 필드만 읽고 count of 와 now 를 읽지 못한다(결정 103, 할 일 6)."""

    def assert_reads(self, body, reason):
        errs = Files().add("shop.goethe", f"\ndefine odd(machine: Machine) : Won\n  is {body}\n").errors()
        self.assertEqual(codes(errs), ["define-reads"])
        self.assertIn(reason, errs[0][1].message)

    def test_count_of(self):
        self.assert_reads("(count of CreditAdded(machine)) times 100", "count of")

    def test_now(self):
        self.assert_reads("now", "now")

    def test_a_collection_of_every_instance(self):
        self.assert_reads("sum of m.credit for m in machines", "모든 Machine")

    def test_a_name_that_is_not_a_parameter(self):
        self.assert_reads("m1.credit", "m1")

    def test_the_old_form_is_unchanged(self):
        """옛 꼴의 정의는 지금처럼 읽는다(commerce 의 orders_of 는 모든 주문을 돈다)."""
        vocab, _, _ = syntax.load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        self.assertEqual(vocab.grammar, 1)


class Values(Base):
    """범위의 values 와 all(12절, 할 일 8). 값은 그 타입의 값이어야 한다(4절: 범위는 타입이 허락하는 것 가운데 고른다)."""

    def test_values_are_read(self):
        _, _, world = Files().load()
        self.assertEqual(world.values, {"Coin": [100, 500, 1000], "Kind": ["Cash", "Card"]})

    def test_all_opens_every_value(self):
        _, _, world = Files().add("shop.world", "  values Won: all\n").load()
        self.assertEqual(world.values["Won"], list(range(0, 3001, 100)))

    def assert_values(self, line, reason, vocab_extra=""):
        f = Files().add("shop.world", line + "\n")
        if vocab_extra:
            f.edit("shop.goethe", "\nentity Machine", vocab_extra + "\nentity Machine")
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-values"])
        self.assertIn(reason, errs[0][1].message)

    def test_a_value_outside_the_type(self):
        self.assert_values("  values Won: 3100", "Won 의 값이 아닙니다")
        self.assert_values("  values Won: 150", "Won 의 값이 아닙니다")       # step 100 의 눈금 밖
        self.assert_values("  values Size: Small, Huge", "Size 의 값이 아닙니다", "type Size is one of Small, Large\n")

    def test_coin_values_are_members_of_one_of(self):
        f = Files().edit("shop.world", "values Coin: 100, 500, 1000", "values Coin: 200")
        self.assertIn("Coin 의 값이 아닙니다", f.errors()[0][1].message)

    def test_too_many_for_all(self):
        self.assert_values("  values Grams: all", "1000개 이하",
                           "type Grams is integer g, between 0 and 5000 inclusive\n")

    def test_yes_or_no_takes_no_values_line(self):
        """yes or no 는 values 줄 없이 선언된 전체로 열고, values 줄은 지금처럼 받지 않는다(결정 150)."""
        self.assert_values("  values Flag: yes, no", "수 타입도 열거 타입도", "type Flag is yes or no\n")

    def test_unknown_type(self):
        self.assert_values("  values Nope: 1", "어휘에 없는 타입 Nope")

    def test_negative_numbers_are_written_attached(self):
        """숫자에 붙여 쓴 '-' 는 음수다(결정 149). 타입 밖의 음수와 정수가 아닌 음수는 다른 값처럼 오류다."""
        f = Files().add("shop.world", "  values Temp: -5, 0\n").edit(
            "shop.goethe", "\nentity Machine", "type Temp is integer, between -10 and 10 inclusive\n\nentity Machine")
        self.assertEqual(f.load()[2].values["Temp"], [-5, 0])
        self.assert_values("  values Won: -100", "Won 의 값이 아닙니다")
        self.assert_values("  values Temp: -1.5", "정수가 아닙니다", "type Temp is integer, between -10 and 10 inclusive\n")

    def test_fraction(self):
        self.assert_values("  values Won: 2.5", "정수가 아닙니다")

    def test_twice(self):
        self.assert_values("  values Won: 100, 100", "두 번")
        self.assert_values("  values Coin: 100", "values 줄이 둘 이상")

    def test_empty_and_form(self):
        self.assert_values("  values Won:", "값이 없습니다")
        self.assert_values("  values Won 100", "꼴이어야 합니다")

    def test_a_step_grid_that_is_not_anchored_at_zero(self):
        """아래 한계가 step 의 배수가 아닌 타입은 values 가 아니라 타입 선언의 오류다(결정 155). values 줄은 뒤따르는 오류를 내지 않는다."""
        f = Files().add("shop.world", "  values Odd: 15\n").edit(
            "shop.goethe", "\nentity Machine", "type Odd is integer, between 5 and 95 inclusive, step 10\n\nentity Machine")
        errs = f.errors()
        self.assertEqual(codes(errs), ["type-limit"])
        self.assertIn("아래 한계 5 이(가) step 10 의 배수가 아닙니다", errs[0][1].message)

    def test_negative_values_may_be_opened_with_all(self):
        f = Files().add("shop.world", "  values Temp: all\n").edit(
            "shop.goethe", "\nentity Machine", "type Temp is integer, between -2 and 2 inclusive\n\nentity Machine")
        self.assertEqual(f.load()[2].values["Temp"], [-2, -1, 0, 1, 2])

    def test_the_old_form_does_not_read_values(self):
        """표지가 없는 어휘를 쓰는 범위에서는 values 줄이 지금처럼 해석 오류다(결정 140)."""
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in ("commerce.goethe", "small.world", "place_order.goethe"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
        with open(os.path.join(work, "small.world"), "a", encoding="utf-8") as fh:
            fh.write("  values Count: 1\n")
        with self.assertRaises(GoetheError) as cm:
            syntax.load(os.path.join(work, "place_order.goethe"))
        self.assertEqual([d.code for d in cm.exception.diagnostics], ["world-syntax"])


class MissingValues(Base):
    """받는 사건의 값이 쓰는 수 타입에 values 가 없으면 오류다(결정 108). yes or no 와 열거 타입은 values 줄 없이 선언된
    전체로 연다(결정 150)."""

    def test_a_received_number_needs_a_values_line(self):
        errs = Files().edit("shop.world", "  values Coin: 100, 500, 1000\n", "").errors()
        self.assertEqual(codes(errs), ["values-missing"])
        self.assertIn("Coin", errs[0][1].message)

    def test_an_enum_is_opened_as_declared_whole(self):
        _, _, world = Files().edit("shop.world", "  values Kind: all\n", "").load()
        self.assertNotIn("Kind", world.values)

    def test_yes_or_no_is_opened_as_declared_whole(self):
        """이름 붙은 yes or no 타입과 괄호 안에 적은 yes or no 가 모두 그렇다."""
        f = (Files().edit("shop.goethe", "event Refund(machine)", "event Refund(machine, all_of_it: Flag, now: yes or no)")
             .edit("shop.goethe", "\nentity Machine", "type Flag is yes or no\n\nentity Machine"))
        _, _, world = f.load()
        self.assertEqual(world.values, {"Coin": [100, 500, 1000], "Kind": ["Cash", "Card"]})

    def test_an_enum_may_still_be_narrowed_by_a_values_line(self):
        """열거 타입에 values 줄을 적어 좁히는 꼴은 지금 받는 대로 둔다(남은 질문)."""
        _, _, world = Files().edit("shop.world", "  values Kind: all", "  values Kind: Cash").load()
        self.assertEqual(world.values["Kind"], ["Cash"])

    def test_an_emitted_value_needs_no_values_line(self):
        f = Files().edit("shop.goethe", "event CreditAdded(machine)", "event CreditAdded(machine, amount: Won)")
        f.load()


class Bound(Base):
    """범위의 bound 줄(결정 109)과, 그것을 넘는 갱신을 범위의 끝으로 끊는 탐색(결정 138)."""

    def test_bound_is_read(self):
        _, _, world = Files("shop_bound.world").load()
        self.assertEqual(world.bounds, {("Machine", "credit"): 1000})

    def test_the_exploration_is_cut_at_the_scope_edge(self):
        vocab, feat, world = Files("shop_bound.world").load()
        model = Model(vocab, feat, world)
        rep = explore(model)
        self.assertEqual(sorted(rep["scope_edges"]), [("Machine", "credit")])
        count, _, value = rep["scope_edges"][("Machine", "credit")]
        self.assertEqual((count, value), (3, 1500))
        # 끊긴 상태는 탐색하지 않는다: credit 은 bound 1000 을 넘지 않는다
        idx = model.dyn.index(("Machine", "m2", "credit"))
        self.assertEqual(max(st[1][idx] for st in rep["order"]), 1000)

    def test_check_passes_and_warns(self):
        f = Files("shop_bound.world")
        path = f.write()
        self.addCleanup(shutil.rmtree, f.dir, True)
        res, out = run(run_check, print_check, cmd="check", feature=path, world=None, max_states=200000, json=False)
        self.assertEqual(res["exit"], 0)
        self.assertEqual([d["code"] for d in res["diagnostics"]], ["scope-edge"])
        self.assertIn("주의  범위의 끝: Machine.credit 이(가) 범위의 bound 1000 을(를) 넘는 갱신 3곳", out)
        self.assertIn("뺄셈의 근거가 모든 상태에서 성립합니다", out)   # 탐색 줄의 글은 아직 그대로(사에서 정함)

    def test_the_type_limit_is_still_an_error(self):
        """bound 가 타입의 위 한계와 같으면 범위의 끝이 아니라 결정 109의 오류다."""
        f = (Files("shop_bound.world").edit("shop.world", "up to 1000", "up to 3000")
             .edit("till.goethe", "(machine.credit + 500) at most machine.price)", "(machine.credit + 500) at most 3500)")
             .edit("till.goethe", "(machine.credit + 500) at most machine.price ", "(machine.credit + 500) at most 3500 "))
        self.assertIn("negative-reached", problems(*f.load()))

    def assert_bound(self, line, reason):
        errs = Files().add("shop.world", line + "\n").errors()
        self.assertEqual(codes(errs), ["world-bound"])
        self.assertIn(reason, errs[0][1].message)

    def test_only_changing_numeric_fields(self):
        self.assert_bound("  bound Machine.price: up to 1000", "(changes) 필드가 아닙니다")
        self.assert_bound("  bound Machine.state: up to 1", "수 타입의 필드가 아닙니다")
        self.assert_bound("  bound Machine.nope: up to 1", "Machine 에 없는 필드 nope")
        self.assert_bound("  bound Nope.credit: up to 1", "Nope 에 없는 필드 credit")

    def test_inside_the_type(self):
        self.assert_bound("  bound Machine.credit: up to 5000", "Won 의 한계 0~3000 밖입니다")
        self.assert_bound("  bound Machine.credit: up to -1", "Won 의 한계 0~3000 밖입니다")    # 음수도 한계로 본다(결정 149)

    def test_twice_and_form(self):
        f = Files("shop_bound.world").add("shop.world", "  bound Machine.credit: up to 2000\n")
        self.assertIn("둘 이상", f.errors()[0][1].message)
        self.assert_bound("  bound Machine.credit up to 1000", "꼴이어야 합니다")

    def test_the_first_value_is_inside_the_bound(self):
        f = Files("shop_bound.world").edit("shop.world", "machine m2: price 3000", "machine m2: price 3000, credit 1500")
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-bound"])
        self.assertIn("m2 의 처음 값 1500", errs[0][1].message)


class WorldNegatives(Base):
    """범위의 values 와 bound, 인스턴스 줄의 음수(결정 149). 숫자에 붙여 쓴 '-' 만 음수이고, 새 꼴의 어휘를 쓰는 범위에서만
    받는다. 옛 꼴의 범위는 지금처럼 해석 오류다(결정 140)."""

    NEG = ("type Won   is integer KRW, between 0 and 3000 inclusive, step 100",
           "type Won   is integer KRW, between -1000 and 3000 inclusive, step 100")

    def test_bound_and_first_value_below_zero(self):
        f = (Files().edit("shop.goethe", *self.NEG)
             .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, credit -500")
             .add("shop.world", "  bound Machine.credit: up to -100\n"))
        _, _, world = f.load()
        self.assertEqual(world.bounds, {("Machine", "credit"): -100})
        self.assertEqual(world.ents["Machine"]["m1"]["fields"]["credit"], -500)

    def test_a_negative_first_value_is_inside_the_type(self):
        f = Files().edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, credit -500")
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("-500", errs[0][1].message)
        self.assertIn("0~3000", errs[0][1].message)

    def test_the_first_value_is_inside_a_negative_bound(self):
        f = (Files().edit("shop.goethe", *self.NEG)
             .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, credit -100")
             .add("shop.world", "  bound Machine.credit: up to -500\n"))
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-bound"])
        self.assertIn("m1 의 처음 값 -100", errs[0][1].message)

    def test_a_detached_minus_is_not_a_number(self):
        for line in ("machine m1: price 1000, credit - 500", "machine m1: price 1000, credit -5.5"):
            with self.subTest(line=line):
                f = Files().edit("shop.goethe", *self.NEG).edit("shop.world", "machine m1: price 1000", line)
                self.assertEqual(codes(f.errors()), ["world-syntax"])
        f = Files().edit("shop.goethe", *self.NEG).add("shop.world", "  bound Machine.credit: up to - 100\n")
        self.assertIn("꼴이어야 합니다", f.errors()[0][1].message)

    def test_the_old_form_does_not_read_negatives(self):
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in ("commerce.goethe", "small.world", "place_order.goethe"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
        path = os.path.join(work, "small.world")
        with open(path, encoding="utf-8") as fh:
            t = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(t.replace("stock A: on_hand 3,", "stock A: on_hand -3,"))
        with self.assertRaises(GoetheError) as cm:
            syntax.load(os.path.join(work, "place_order.goethe"))
        self.assertEqual([d.code for d in cm.exception.diagnostics], ["world-syntax"])


class LifecycleState(Base):
    """새 꼴의 인스턴스 줄도 생애 주기의 상태를 적지 않는다. 상태 목록의 첫 값이 처음 상태다(결정 151, 설계 변경 2-1).
    지금 판정을 지키는 시험이라 고치기 전에도 통과한다."""

    def test_the_instance_line_does_not_set_the_state(self):
        errs = Files().edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, state Collecting").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("생애 주기의 상태라 범위 파일에 적지 않습니다", errs[0][1].message)


class Audit(Base):
    """audit 가 새 꼴의 단위가 기대는 것(9절의 예)을 적는다: 축소(bound), 범위의 끝, 전수의 셋, 타입 한계, since."""

    def audit(self, world="shop.world", checked=True, files=None):
        f = files or Files(world)
        path = f.write()
        self.addCleanup(shutil.rmtree, f.dir, True)
        os.environ.pop(NO_LEDGER, None)        # 감사는 장부의 checked 를 다시 만들어 본다
        try:
            if checked:
                res = run_check(argparse.Namespace(cmd="check", feature=path, world=None, max_states=200000,
                                                   json=False))
                self.assertEqual(res["exit"], 0)
            return run(run_audit, print_audit, cmd="audit", feature=path, world=None, json=False)
        finally:
            os.environ[NO_LEDGER] = "1"

    def test_the_reliance_block(self):
        res, out = self.audit("shop_bound.world")
        rel = res["reliance"]
        self.assertTrue(rel["explored"])
        self.assertEqual(rel["bounds"], [{"field": "Machine.credit", "n": 1000}])
        self.assertEqual(rel["scope_edges"], [{"field": "Machine.credit", "n": 1000, "count": 3}])
        self.assertEqual(rel["inputs"], [{"event": "Insert", "name": "coin", "type": "Coin", "values": [100, 500, 1000],
                                          "opened": "values"},
                                         {"event": "Insert", "name": "kind", "type": "Kind",
                                          "values": ["Cash", "Card"], "opened": "values"}])
        self.assertEqual(rel["states"], [{"field": "Machine.credit", "values": [0, 500, 1000]}])
        self.assertIn("이 단위가 기대는 것", out)
        self.assertIn("축소      bound Machine.credit: up to 1000", out)
        self.assertIn("범위의 끝  Machine.credit: bound 1000 을(를) 넘는 갱신 3곳에서 탐색을 끊음", out)
        self.assertIn("입력 Insert.coin: 열거한 값 100, 500, 1000", out)
        self.assertIn("상태 Machine.credit: 도달한 값 0부터 1000까지 500 간격 3개", out)
        self.assertIn("정의 change_due, gap: 선언된 전체에서(타입으로 확인)", out)
        self.assertIn("since     정의 change_due, gap: 타입으로 확인", out)


    def test_inputs_opened_as_declared_whole(self):
        """values 줄 없이 연 yes or no 와 열거 타입은 전수의 줄에 '선언된 전체' 로 적는다(결정 150)."""
        f = (Files().edit("shop.world", "  values Kind: all\n", "")
             .edit("shop.goethe", "event Refund(machine)", "event Refund(machine, all_of_it: Flag, now: yes or no)")
             .edit("shop.goethe", "\nentity Machine", "type Flag is yes or no\n\nentity Machine"))
        res, out = self.audit(files=f)
        self.assertEqual(res["reliance"]["inputs"], [
            {"event": "Insert", "name": "coin", "type": "Coin", "values": [100, 500, 1000], "opened": "values"},
            {"event": "Insert", "name": "kind", "type": "Kind", "values": ["Cash", "Card"], "opened": "declared"},
            {"event": "Refund", "name": "all_of_it", "type": "Flag", "values": ["yes", "no"], "opened": "declared"},
            {"event": "Refund", "name": "now", "type": "yes or no", "values": ["yes", "no"], "opened": "declared"}])
        self.assertIn("입력 Insert.coin: 열거한 값 100, 500, 1000 (", out)
        self.assertIn("입력 Insert.kind: 선언된 전체 Cash, Card (values 줄 없이 엶.", out)
        self.assertIn("입력 Refund.all_of_it: 선언된 전체 yes, no (values 줄 없이 엶.", out)
        self.assertIn("입력 Refund.now: 선언된 전체 yes, no (values 줄 없이 엶.", out)
    def test_without_a_checked_run_nothing_is_claimed(self):
        res, out = self.audit(checked=False)
        self.assertFalse(res["reliance"]["explored"])
        self.assertIn("탐색하지 않음", out)

    def test_the_old_form_has_no_block(self):
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in ("commerce.goethe", "small.world", "place_order.goethe"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
        res, out = run(run_audit, print_audit, cmd="audit", feature=os.path.join(work, "place_order.goethe"),
                       world=None, json=False)
        self.assertNotIn("reliance", res)
        self.assertNotIn("이 단위가 기대는 것", out)


class ReviewFixes(Base):
    """독립 검토가 낸 발견(C-37 다의 PR 전). 옛 꼴은 그대로 읽고, 새 꼴의 판정과 문안이 자리와 이유를 바로 말한다."""

    def old_form(self, extra):
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in ("commerce.goethe", "small.world", "place_order.goethe"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, fn), work)
        with open(os.path.join(work, "commerce.goethe"), "a", encoding="utf-8") as fh:
            fh.write(extra)
        return os.path.join(work, "place_order.goethe")

    def test_old_form_names_given_twice_load_as_before(self):
        """옛 꼴은 같은 이름의 인자와 매개변수를 두 번 적어도 예전처럼 읽는다(결정 140)."""
        path = self.old_form("\nevent Dup(order, order)\n\ndefine twice(stock, stock) : Count\n  is stock.on_hand\n")
        vocab, _, _ = syntax.load(path)
        self.assertEqual(vocab.events["Dup"]["params"], ["order", "order"])
        self.assertEqual(vocab.defines["twice"]["params"], ["stock", "stock"])

    def wide(self, world):
        """Won 의 위 한계를 크게 하고 m2 의 값을 그만큼 올린 사본. bound 가 없으면 credit 이 끝없이 늘어난다."""
        return (Files(world).edit("shop.goethe", "between 0 and 3000 inclusive", "between 0 and 300000000 inclusive")
                .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000\n  machine m2: price 300000000"))

    def test_distinguish_stops_at_the_scope_edge(self):
        """diff 와 questions 의 구별도 bound 를 넘는 상태로 나아가지 않는다(결정 138)."""
        bound = self.wide("shop.world").add("shop.world", "  bound Machine.credit: up to 1000\n")
        vocab, feat, world = bound.load()
        self.assertIsNone(distinguish(Model(vocab, feat, world), Model(vocab, feat, world), max_states=2000))
        vocab, feat, world = self.wide("shop.world").load()
        with self.assertRaises(GoetheError) as cm:
            distinguish(Model(vocab, feat, world), Model(vocab, feat, world), max_states=2000)
        self.assertEqual(cm.exception.code, "truncated")

    def test_audit_branches_are_grouped_by_cell(self):
        """겹침·빈틈은 같은 칸(상태, 사건)의 조건 행들이다. 행의 in 이 같은지가 아니다."""
        f = (Files()
             .edit("till.goethe", "| 2 | Idle, Collecting | Insert |", "| 2 | Idle             | Insert |")
             .edit("till.goethe", "  | 3 | Collecting       | Refund |",
                   "  | 5 | Collecting       | Insert | not ((machine.credit + 500) at most machine.price) "
                   "| Collecting | nothing |\n  | 3 | Collecting       | Refund |"))
        vocab, feat, world = f.load()
        self.assertEqual(reliance(vocab, feat, world, None)["branches"], [{"rows": ["1", "2"]}, {"rows": ["1", "5"]}])
        vocab, feat, world = Files().load()
        self.assertEqual(reliance(vocab, feat, world, None)["branches"], [{"rows": ["1", "2"]}])

    def test_an_owner_error_keeps_the_new_form(self):
        """머리줄의 owner 가 틀려도 표지대로 새 꼴로 읽는다. 오류는 owner 하나다."""
        f = Files().edit("shop.goethe", "owner: human  grammar: 2", "owner: robot  grammar: 2")
        self.assertEqual(codes(f.errors()), ["vocabulary-owner"])

    def test_a_first_value_over_the_bound_points_at_the_bound_line(self):
        f = Files("shop_bound.world").edit("shop.world", "machine m2: price 3000", "machine m2: price 3000, credit 1500")
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-bound"])
        d = errs[0][1]
        self.assertEqual(d.at.get("line"), 5)
        self.assertIn(": bound Machine.credit: up to 1000 (", d.message)
        self.assertIn("m2 의 처음 값 1500", d.message)

    def test_a_declared_type_with_more_words_is_inline(self):
        f = Files().add("shop.goethe", "\nevent Pick(machine, n: Coin at most 500)\n")
        errs = f.errors()
        self.assertEqual(codes(errs), ["event-value"])
        self.assertIn("type 으로 이름을 붙여 선언해 씁니다", errs[0][1].message)
        self.assertNotIn("한계가 없어", errs[0][1].message)
        for ty in ("integer between 0 and 5 inclusive", "Won step 200"):
            msg = Files().add("shop.goethe", f"\nevent Pick(machine, n: {ty})\n").errors()[0][1].message
            self.assertIn("type 으로 이름을 붙여 선언해 씁니다", msg, ty)
        msg = Files().add("shop.goethe", "\nevent Pick(machine, n: integer KRW)\n").errors()[0][1].message
        self.assertIn("한계가 없어", msg)

    def test_one_of_off_the_step_is_a_type_error(self):
        """one of 의 값이 step 의 눈금 밖인 타입은 타입 선언의 오류다(결정 157). values 줄은 뒤따르는 오류를 내지 않는다."""
        for line in ("  values C2: 100\n", "  values C2: all\n"):
            f = (Files().add("shop.goethe", "\ntype C2 is integer KRW, one of 100, 250, 300, step 100\n")
                 .add("shop.world", line))
            errs = f.errors()
            self.assertEqual(codes(errs), ["type-limit"], line)
            self.assertIn("one of 의 값 250 이(가) step 100 의 배수가 아닙니다", errs[0][1].message)

    def test_a_world_without_a_name_is_named_by_its_file(self):
        f = (Files().edit("shop.world", "world shop\n", "")
             .edit("shop.world", "  values Coin: 100, 500, 1000\n", ""))
        errs = f.errors()
        self.assertEqual(codes(errs), ["values-missing"])
        self.assertIn("범위 small.world 의 values 줄", errs[0][1].message)
        self.assertNotIn("None", errs[0][1].message)

    def test_a_head_is_its_first_word(self):
        for extra in ("\nentity-x Foo\n  a : Won\n", "\ntype: Foo is integer, between 0 and 1 inclusive\n",
                      "\ntype-x Foo is integer, between 0 and 1 inclusive\n"):
            self.assertEqual(codes(Files().add("shop.goethe", extra).errors()), ["vocab-head"], extra)

    def test_a_type_line_that_is_not_read_is_an_error(self):
        for extra, why in (("\ntype Foo is texty\n", "type <이름> is"), ("\ntype Foo\n", "type <이름> is"),
                           ("\ntype Foo is text\n", "아직 받지 않는 타입"),
                           ("\ntype Foo is list of Machine\n", "아직 받지 않는 타입")):
            errs = Files().add("shop.goethe", extra).errors()
            self.assertEqual(codes(errs), ["vocab-head"], extra)
            self.assertIn(why, errs[0][1].message, extra)

    def test_the_effect_of_a_received_event_is_reported_with_a_world_error(self):
        f = (Files().edit("shop.goethe", "event Refund(machine)\n", "event Refund(machine)\n  effect: machine credit decreases by 0\n")
             .add("shop.world", "  nonsense line\n"))
        self.assertEqual(sorted(codes(f.errors())), ["effect-target", "world-syntax"])

    def test_yes_and_no_are_not_parameter_names(self):
        """yes, no 는 결정 103의 '매개변수가 아닌 이름'으로 막지 않는다. 그 낱말을 어떻게 읽는지는 지금처럼 둔다."""
        f = (Files().edit("shop.goethe", "  price  : Won\n", "  price  : Won\n  paid   : yes or no\n")
             .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, paid no")   # C-42 뒤로 값을 적는다(결정 161)
             .add("shop.goethe", "\ndefine is_paid(machine: Machine) : yes or no\n  is (machine.paid equals yes)\n"))
        vocab, _, _ = f.load()
        self.assertIn("is_paid", vocab.defines)


class MutationFixes(Base):
    """변이 검토가 찾은 것: 새 꼴의 어휘가 부록의 꼴 밖의 줄을 말없이 받거나 버리지 않는다. 옛 꼴은 지금 그대로다."""

    def test_changes_after_an_inline_one_of(self):
        """(changes) 는 타입 뒤의 표지다. one of 의 마지막 값에 붙지 않는다."""
        f = (Files().edit("shop.goethe", "  state  : one of Idle, Collecting\n",
                          "  state  : one of Idle, Collecting\n  mode   : one of Fast, Slow (changes)\n")
             .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, mode Slow"))
        vocab, _, _ = f.load()
        self.assertIn(("Machine", "mode"), vocab.changes)
        self.assertEqual(vocab.entities["Machine"].spec("mode"), ("enum", ["Fast", "Slow"]))

    def test_junk_after_a_field_type(self):
        for line in ("  credit : Won (changes), at most 5", "  credit : Won (changed)", "  credit : Won bogus words",
                     "  credit : (changes) Won"):
            errs = Files().edit("shop.goethe", "  credit : Won (changes)", line).errors()
            self.assertIn("vocab-line", codes(errs), line)
            self.assertIn("필드 줄은", [d for c, d in errs if c == "vocab-line"][0].message, line)

    def test_a_line_that_is_not_a_field(self):
        errs = Files().edit("shop.goethe", "  price  : Won\n", "  price  : Won\n  junk line here\n").errors()
        self.assertEqual(codes(errs), ["vocab-line"])

    def test_unknown_lines_under_an_event(self):
        f = Files().edit("shop.goethe", "  effect: machine credit decreases by machine.credit",
                         "  efect: machine credit decreases by machine.credit")
        errs = f.errors()
        self.assertEqual(codes(errs), ["vocab-line"])
        self.assertIn("effect:", errs[0][1].message)

    def test_lines_under_a_type_or_the_vocabulary(self):
        for old, new in (("type Kind  is one of Cash, Card\n", "type Kind  is one of Cash, Card\n  stray: line\n"),
                         ("owner: human  grammar: 2\n", "owner: human  grammar: 2\n  stray: line\n")):
            self.assertEqual(codes(Files().edit("shop.goethe", old, new).errors()), ["vocab-line"], new)

    def test_lines_before_the_body_of_a_define(self):
        f = Files().edit("shop.goethe", "  is larger of (machine.credit - machine.price) and 0",
                         "  note: x\n  is larger of (machine.credit - machine.price) and 0")
        self.assertEqual(codes(f.errors()), ["vocab-line"])

    def test_a_declaration_given_twice(self):
        for extra in ("\nevent Insert(machine)\n", "\ntype Kind  is one of Cash\n",
                      "\nentity Machine\n  other : Won\n", "\ndefine gap(left: Machine) : Won\n  is left.credit\n",
                      "\ntype Coin  is one of A, B\n"):
            errs = Files().add("shop.goethe", extra).errors()
            self.assertEqual(codes(errs), ["vocab-head"], extra)
            self.assertIn("이미 앞에 선언", errs[0][1].message, extra)

    def test_an_entity_head_with_more_words(self):
        errs = Files().edit("shop.goethe", "entity Machine\n", "entity Machine created by Insert, removed by Refund\n").errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        self.assertIn("4단계", errs[0][1].message)
        errs = Files().edit("shop.goethe", "entity Machine\n", "entity Machine extra\n").errors()
        self.assertEqual(codes(errs), ["vocab-head"])

    def test_a_bare_event_argument_is_an_entity(self):
        for old, new in (("event Refund(machine)", "event Refund(Won)"),
                         ("event Insert(machine, coin: Coin, kind: Kind)", "event Insert(machine, other, coin: Coin, kind: Kind)")):
            errs = Files().edit("shop.goethe", old, new).errors()
            self.assertEqual(codes(errs), ["event-value"], new)
            self.assertIn("엔티티의 이름이 아닙니다", errs[0][1].message, new)

    def test_a_trace_item_that_is_not_read(self):
        """사건의 값을 싣는 trace 의 꼴은 아직 정해지지 않았다(17.2 의 먼저 정할 것). 새 꼴은 버리지 않고 알린다."""
        for trace in ("Insert(m1, coin: 500), Insert(m1, coin: 500)", "Insert(coin: 500)", "Insert(m1) Insert(m1)"):
            errs = Files().edit("till.goethe", "trace: Insert(m1), Insert(m1)", f"trace: {trace}").errors()
            self.assertEqual(codes(errs), ["example-trace"], trace)

    def test_old_form_traces_and_lines_are_as_before(self):
        path = ReviewFixes.old_form(self, "\nevent Odd(order)\n  note: x\n")
        vocab, _, _ = syntax.load(path)
        self.assertIn("Odd", vocab.events)

    def test_follow_on_errors_of_a_broken_type(self):
        """선언이 틀린 타입은 그 선언의 오류만 낸다. 사건의 값과 values 가 '한계가 없다'거나 '수 타입이 아니다'라고 하지 않는다."""
        f = Files().edit("shop.goethe", "type Coin  is integer KRW, one of 100, 500, 1000",
                         "type Coin  is integer KRW, between 0 and 1000 inclusive, step 0")
        self.assertEqual(codes(f.errors()), ["type-limit"])


class SpecFixes(Base):
    """명세 검토가 찾은 것(결정 103, 111의 1, 부록의 call)."""

    def test_an_untyped_parameter_that_is_not_an_entity(self):
        """새 꼴에서 타입을 적지 않은 매개변수는 엔티티의 소문자 이름이어야 한다. 값 매개변수로 몰래 쓰이지 않는다."""
        errs = Files().add("shop.goethe", "\ndefine big(amount) : yes or no\n  is amount at least 1000\n").errors()
        self.assertEqual(codes(errs), ["define-param"])
        self.assertIn("타입도 적지 않았습니다", errs[0][1].message)

    def test_a_define_named_without_parentheses_inside_a_define(self):
        """매개변수 없는 정의는 괄호 없는 이름으로도 부른다(결정 158). 정의 안에서도 결정 103의 판정에 걸리지 않는다."""
        vocab, _, _ = Files().add("shop.goethe", "\ndefine cap : Won\n  is 3000\n\ndefine dearer : Won\n  is cap\n").load()
        self.assertEqual(vocab.defines["dearer"]["expr"], ("call", "cap", [], []))
        Files().add("shop.goethe", "\ndefine cap : Won\n  is 3000\n\ndefine dearer : Won\n  is cap()\n").load()

    def test_follow_on_errors_of_a_type_that_is_not_read_yet(self):
        f = (Files().add("shop.goethe", "\ntype Title is text, length between 1 and 100 inclusive\n")
             .edit("shop.goethe", "event Refund(machine)", "event Refund(machine, note: Title)")
             .add("shop.goethe", "\ndefine titled(machine: Machine, t: Title) : Won\n  is machine.credit\n")
             .add("shop.world", "  values Title: a\n"))
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_effects_without_a_basis_are_listed_in_the_audit(self):
        """결정 111의 1: 근거 대신 탐색으로 확인하면 audit 가 그렇게 적는다. 근거 없는 효과도 숨지 않는다."""
        res, out = Audit.audit(self, "shop_bound.world")
        self.assertIn({"places": ["사건 CreditAdded, CreditCleared 의 효과"], "refs": [], "how": "unbased"},
                      res["reliance"]["since"])
        self.assertIn("사건 CreditAdded, CreditCleared 의 효과: 근거 없이 탐색으로 확인(도달한 값에서)", out)


class AuditFixes(Base):
    """탐색과 audit 를 검토해 찾은 것(결정 111의 1, 138)."""

    LOGIN = 'vocabulary Login                               owner: human  grammar: 2\n\ntype Tries is integer tries, between 0 and 100 inclusive\n\nentity Account\n  failures : Tries (changes)\n  state    : one of Open, Locked\n\nevent GoodPassword(account)\nevent BadPassword(account)\nevent UnlockDue(account)\nevent LoginSucceeded(account)\nevent LoginRejected(account)\nevent AccountLocked(account)\nevent AccountUnlocked(account)\nevent FailureCounted(account)\n  effect: account failures increases by 1\nevent FailuresCleared(account)\n  effect: account failures decreases by account.failures\n'

    LOCK = 'feature LockAccount                             uses Login  grammar: 2\nunapproved\n\nassumes\n  none\n\nobserves\n  received : GoodPassword, BadPassword, UnlockDue\n  emitted  : LoginSucceeded, LoginRejected, AccountLocked, AccountUnlocked, FailureCounted, FailuresCleared\n  state    : Account.state, Account.failures\n  timer T1 : UnlockDue: only after AccountLocked, at most 1 in total; if broken: drop\n\nlifecycle Account.state                         resting: Open\n  | # | in     | on           | when                                 | next   | emits          |\n  | 1 | Open   | GoodPassword | always                               | Open   | LoginSucceeded, FailuresCleared |\n  | 2 | Open   | BadPassword  | account.failures at least 4          | Locked | AccountLocked, FailureCounted  |\n  | 3 | Open   | BadPassword  | not (account.failures at least 4)    | Open   | LoginRejected, FailureCounted  |\n  | 4 | Locked | GoodPassword, BadPassword | always                  | Locked | LoginRejected  |\n  | 5 | Locked | UnlockDue    | always                               | Open   | AccountUnlocked, FailuresCleared |\n  | 6 | Open   | UnlockDue    | impossible since T1 |\n  requires checked\n\nalways\n  I1  for every account in accounts in Locked: account.failures at least 5\n      requires checked\n\nwithin\n  L1  within 15 minutes of AccountLocked(account): account.state is one of Open\n      requires checked\n\npolicy\n  none\n\ndelegated\n  none\n\noutside\n  none\n'

    def test_a_bound_cut_does_not_claim_that_no_scenario_reaches_a_row(self):
        """bound 를 500 으로 줄이면 #2 는 bound 너머에서만 쓰인다. 끊은 탐색은 '도달하는 시나리오가 없다'고 하지 않는다(결정 138)."""
        f = Files("shop_bound.world").edit("shop.world", "up to 1000", "up to 500")
        self.assertEqual(problems(*f.load()), [])
        f = Files("shop_bound.world").edit("shop.world", "up to 1000", "up to 500")
        path = f.write()
        self.addCleanup(shutil.rmtree, f.dir, True)
        res, out = run(run_check, print_check, cmd="check", feature=path, world=None, max_states=200000, json=False)
        self.assertEqual(res["exit"], 0)
        self.assertEqual([d["code"] for d in res["diagnostics"]], ["scope-edge"])
        self.assertIn("그 너머의 상태와 공허함은 확인하지 않았습니다(결정 138)", out)

    def test_a_bound_cut_does_not_claim_that_a_within_never_started(self):
        """12절의 bound Account.failures: up to 4. AccountLocked 는 끊은 갱신에서만 일어난다."""
        work = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, work, True)
        for name, body in (("login.goethe", self.LOGIN), ("lock.goethe", self.LOCK),
                           ("small.world", "world login_small\n  bound Account.failures: up to 4\n  account u1:\n")):
            with open(os.path.join(work, name), "w", encoding="utf-8") as fh:
                fh.write(body)
        vocab, feat, world = syntax.load(os.path.join(work, "lock.goethe"))
        found = problems(vocab, feat, world)
        self.assertNotIn("vacuous", found)
        self.assertNotIn("within-vacuous", found)

    def bonus(self):
        return (Files("shop_bound.world")
                .add("shop.goethe", "\nevent Bonus(machine)\n  effect: machine credit increases by 2900 since Till.I1\n"
                                    "\nevent Gift(machine)\n  effect: machine credit increases by 100\n"))

    def test_effects_of_events_the_exploration_never_raised_are_not_claimed(self):
        """Bonus 와 Gift 는 이 기능이 내보내지 않으므로 탐색이 그 효과를 셈한 적이 없다."""
        res, out = Audit.audit(self, files=self.bonus())
        since = res["reliance"]["since"]
        self.assertIn({"places": ["사건 CreditAdded, CreditCleared 의 효과"], "refs": [], "how": "unbased"}, since)
        self.assertIn({"places": ["사건 Bonus 의 효과"], "refs": ["Till.I1"], "how": "not-occurred"}, since)
        self.assertIn({"places": ["사건 Gift 의 효과"], "refs": [], "how": "not-occurred"}, since)
        self.assertIn("사건 Bonus 의 효과: 근거 Till.I1, 확인하지 않음(탐색에서 일어나지 않은 사건)", out)
        self.assertIn("사건 Gift 의 효과: 근거 없음, 확인하지 않음(탐색에서 일어나지 않은 사건)", out)
        self.assertNotIn("Bonus 의 효과: 근거 Till.I1, 탐색으로 확인", out)


class TypeGrid(Base):
    """소유자가 정한 것: step 의 눈금은 0 에서 센다(결정 155). 타입의 한계는 step 의 배수이고, one of 의 값은 step 의 눈금과
    다른 한계 안에 있어야 한다(결정 157). 어긋나면 values 가 아니라 타입 선언의 오류(type-limit)다."""

    def declare(self, decl):
        return Files().edit("shop.goethe", "\nentity Machine", f"{decl}\n\nentity Machine")

    def assert_limit(self, decl, *pieces):
        errs = self.declare(decl).errors()
        self.assertEqual(codes(errs), ["type-limit"], decl)
        for piece in pieces:
            self.assertIn(piece, errs[0][1].message, decl)

    def test_a_lower_limit_off_the_step(self):
        self.assert_limit("type Odd is integer KRW, between 50 and 950 inclusive, step 100",
                          "타입 Odd", "아래 한계 50 이(가) step 100 의 배수가 아닙니다")
        self.assert_limit("type Odd is integer KRW, at least 50, at most 1000, step 100", "아래 한계 50")

    def test_an_upper_limit_off_the_step(self):
        self.assert_limit("type Up is integer KRW, between 0 and 950 inclusive, step 100",
                          "위 한계 950 이(가) step 100 의 배수가 아닙니다")
        self.assert_limit("type Up is integer KRW, step 100, at least 0, at most 950", "위 한계 950")

    def test_negative_limits_count_from_zero(self):
        self.assert_limit("type T is integer, between -150 and 300 inclusive, step 100", "아래 한계 -150")
        _, _, world = self.declare("type T is integer, between -200 and 300 inclusive, step 100").add(
            "shop.world", "  values T: all\n").load()
        self.assertEqual(world.values["T"], [-200, -100, 0, 100, 200, 300])

    def test_without_a_step_any_limits_are_read(self):
        _, _, world = self.declare("type T is integer, between 5 and 9 inclusive").add(
            "shop.world", "  values T: all\n").load()
        self.assertEqual(world.values["T"], [5, 6, 7, 8, 9])

    def test_one_of_off_the_step(self):
        self.assert_limit("type C2 is integer KRW, one of 100, 250, 300, step 100",
                          "one of 의 값 250 이(가) step 100 의 배수가 아닙니다")

    def test_one_of_outside_another_limit(self):
        """다른 한계를 one of 의 앞에 적든 뒤에 적든 같다."""
        self.assert_limit("type C3 is integer KRW, one of 100, 200, at most 150",
                          "one of 의 값 200 이(가) 위 한계 150 밖입니다")
        self.assert_limit("type C3 is integer KRW, between 0 and 150 inclusive, one of 100, 200",
                          "one of 의 값 200 이(가) 위 한계 150 밖입니다")
        self.assert_limit("type C3 is integer KRW, at least 150, one of 100, 200",
                          "one of 의 값 100 이(가) 아래 한계 150 밖입니다")

    def test_a_limit_after_one_of_gives_the_same_error(self):
        """다른 한계를 one of 뒤에 적어 one of 의 값이 모두 그 밖이어도 순서의 오류가 아니라 one of 의 오류다(결정 157)."""
        for decl, piece in (("one of 100, 300, at least 400", "one of 의 값 100 이(가) 아래 한계 400 밖입니다"),
                            ("at least 400, one of 100, 300", "one of 의 값 100 이(가) 아래 한계 400 밖입니다"),
                            ("one of 100, 300, at most 50", "one of 의 값 100 이(가) 위 한계 50 밖입니다"),
                            ("at most 50, one of 100, 300", "one of 의 값 100 이(가) 위 한계 50 밖입니다")):
            self.assert_limit(f"type X is integer KRW, {decl}", piece)
        self.assert_limit("type X is integer KRW, at least 500, at most 100, one of 300", "아래 한계 500 이(가) 위 한계 100 보다 큽니다")

    def test_the_limits_of_a_type_with_one_of_are_its_values(self):
        """one of 를 적은 타입의 값은 one of 의 값이므로 그 타입의 한계는 one of 의 가장 작은 값과 가장 큰 값이다. 다른 한계를
        앞에 적든 뒤에 적든 같다(결정 160)."""
        for decl in ("type C5 is integer KRW, between 0 and 3000 inclusive, one of 0, 500, 1000, step 100",
                     "type C5 is integer KRW, one of 0, 500, 1000, between 0 and 3000 inclusive, step 100"):
            vocab, _, _ = self.declare(decl).load()
            ty = vocab.types["C5"]
            self.assertEqual((ty.lo, ty.hi), (0, 1000), decl)
            f = (self.declare(decl).edit("shop.goethe", "  credit : Won (changes)", "  credit : C5 (changes)")
                 .add("shop.world", "  bound Machine.credit: up to 2000\n"))
            self.assertEqual(codes(f.errors()), ["world-bound"], decl)

    def test_a_limit_written_twice_is_refused(self):
        """같은 한계(아래 한계, 위 한계, step, one of)를 두 번 적으면 타입 선언의 오류다(결정 160)."""
        for decl, piece in (("at least 50, at least 100, at most 1000, step 100", "아래 한계"),
                            ("at least 150, at least 0, at most 1000, one of 100, 200", "아래 한계"),
                            ("between 0 and 1000 inclusive, at most 900", "위 한계"),
                            ("one of 150, step 100, step 50", "step"),
                            ("one of 100, 200, one of 300", "one of")):
            self.assert_limit(f"type X is integer KRW, {decl}", piece + " 을(를) 두 번 적었습니다")

    def test_one_of_inside_every_limit_is_read(self):
        for decl in ("type C4 is integer KRW, one of 100, 200, between 0 and 300 inclusive, step 100",
                     "type C4 is integer KRW, between 0 and 300 inclusive, one of 100, 200"):
            _, _, world = self.declare(decl).add("shop.world", "  values C4: all\n").load()
            self.assertEqual(world.values["C4"], [100, 200], decl)

    def test_a_value_or_field_of_such_a_type_adds_no_error(self):
        """선언이 틀린 타입은 그 선언의 오류만 낸다(values, 사건의 값, 필드)."""
        f = (self.declare("type Odd is integer KRW, between 50 and 950 inclusive, step 100")
             .add("shop.world", "  values Odd: 150\n")
             .edit("shop.goethe", "event Refund(machine)", "event Refund(machine, back: Odd)")
             .edit("shop.goethe", "  price  : Won\n", "  price  : Won\n  extra  : Odd\n")
             .edit("shop.world", "machine m1: price 1000", "machine m1: price 1000, extra 150"))
        self.assertEqual(codes(f.errors()), ["type-limit"])

    def test_the_old_form_reads_such_a_type_as_before(self):
        """옛 꼴은 수 타입의 한계를 읽지 않는다(결정 140)."""
        path = ReviewFixes.old_form(self, "\ntype Odd is integer KRW, between 50 and 950 inclusive, step 100\n")
        vocab, _, _ = syntax.load(path)
        self.assertEqual(vocab.grammar, 1)


class BareDefineCalls(Base):
    """소유자가 정한 것: 매개변수 없는 정의는 괄호 없는 이름(cap)으로도 부르고 cap() 도 받는다(결정 158). 매개변수와 묶은
    변수가 정의보다 먼저다. 괄호 없는 이름이 다른 뜻과 겹치는 이름은 선언에서 막는다(결정 159)."""

    CAP = "\ndefine cap : Won\n  is 3000\n"
    I4 = ("      requires checked\n\nwithin",
          "      requires checked\n  I4  for every machine in machines: machine.credit at most cap\n"
          "      requires checked\n\nwithin")

    def test_a_feature_calls_it_without_parentheses(self):
        vocab, feat, world = Files().add("shop.goethe", self.CAP).edit("till.goethe", *self.I4).load()
        i4 = [i for i in feat.invariants if i["id"] == "I4"][0]
        self.assertIn(("call", "cap", [], []), list(walk_nodes(i4["expr"])))
        self.assertEqual(problems(vocab, feat, world), [])

    def test_a_bare_name_means_what_the_call_means(self):
        """괄호 없는 이름은 그 정의를 부르는 것이라, 정의의 결과가 틀리면 cap() 처럼 걸린다."""
        f = (Files().add("shop.goethe", self.CAP).edit("till.goethe", *self.I4)
             .edit("shop.goethe", "  is 3000\n", "  is 3000\n\ndefine low : Won\n  is 0\n"))
        f.edit("till.goethe", "at most cap\n", "at most cap\n  I5  for every machine in machines: machine.credit at least low\n"
               "      requires checked\n")
        self.assertEqual(problems(*f.load()), [])
        f = Files().add("shop.goethe", self.CAP + "\ndefine big : yes or no\n  is cap\n")
        self.assertEqual(codes(f.errors()), ["define-result"])
        f = Files().add("shop.goethe", self.CAP + "\ndefine big : yes or no\n  is cap()\n")
        self.assertEqual(codes(f.errors()), ["define-result"])

    def test_a_row_and_an_example_call_it(self):
        f = (Files().add("shop.goethe", self.CAP)
             .edit("till.goethe", "(machine.credit + 500) at most machine.price       |",
                   "(machine.credit + 500) at most cap                 |")
             .edit("till.goethe", "not ((machine.credit + 500) at most machine.price) |",
                   "not ((machine.credit + 500) at most cap)           |")
             .edit("till.goethe", "expect: m1.credit equals 1000", "expect: m1.credit at most cap"))
        vocab, feat, world = f.load()
        self.assertIn(("call", "cap", [], []), list(walk_nodes(feat.rows[0]["guard"])))
        self.assertIn(("call", "cap", [], []), list(walk_nodes(feat.examples[0]["expect"])))

    def test_an_effect_amount_calls_it(self):
        """어휘의 효과의 양에서도 괄호 없는 이름은 그 정의를 부른다."""
        f = (Files().add("shop.goethe", "\ndefine coin_size : Won\n  is 500\n")
             .edit("shop.goethe", "effect: machine credit increases by 500", "effect: machine credit increases by coin_size"))
        vocab, feat, world = f.load()
        self.assertIn(("call", "coin_size", [], []), list(walk_nodes(vocab.events["CreditAdded"]["effect"]["amount"])))
        self.assertEqual(problems(vocab, feat, world), [])

    def test_a_within_variable_comes_first(self):
        """within 문장이 묶은 변수도 정의보다 먼저다(결정 158의 2). 경로의 머리(cap.credit)는 어차피 이름으로 남으므로
        변수를 괄호 없이 쓴 자리(호출의 인자)로 본다."""
        f = (Files().add("shop.goethe", self.CAP).edit("till.goethe", *self.I4)
             .edit("till.goethe", "within\n  none",
                   "within\n  W1  within 1 minutes of Insert(cap): change_due(machine: cap) at most cap.credit\n"
                   "      requires checked"))
        vocab, feat, world = f.load()
        self.assertNotIn(("call", "cap", [], []), list(walk_nodes(feat.within[0]["expr"])))
        self.assertIn(("field", ("var", "cap"), "credit"), list(walk_nodes(feat.within[0]["expr"])))
        self.assertEqual(problems(vocab, feat, world), [])

    def test_a_name_in_a_path_or_a_collection_stays_a_name(self):
        """정의의 결과는 수, 조건, 열거 값이라 경로의 머리, 모음, 조회, 사건의 인자가 되지 못한다. 그 자리의 괄호 없는 이름은
        지금처럼 이름이고(알 수 없는 이름), 검사기가 멈추지 않는다."""
        for stmt in ("for every x in cap: x at most 3000", "for some x in cap: x at most 3000",
                     "(sum of 1 for x in cap) at most 3", "(count of Insert(cap)) at most 3", "cap.credit at most 3000",
                     "(machine of cap) equals (machine of cap)"):
            f = (Files().add("shop.goethe", self.CAP)
                 .edit("till.goethe", "  I1  for every machine in machines: machine.credit at most 3000", f"  I1  {stmt}"))
            try:
                vocab, feat, world = f.load()
                problems(vocab, feat, world)
            except GoetheError as e:
                self.assertEqual([d.code for d in e.diagnostics], ["unknown-name"], stmt)
            else:
                self.fail(f"오류가 나지 않았습니다: {stmt}")

    def test_a_define_that_calls_itself_is_refused(self):
        """정의가 자기 자신을 다시 부르면(괄호를 쓰든 안 쓰든, 다른 정의를 돌든) 값이 정해지지 않으므로 읽을 때 막는다."""
        for body in ("cap", "cap()", "cap + 100"):
            errs = Files().add("shop.goethe", f"\ndefine cap : Won\n  is {body}\n").errors()
            self.assertEqual(codes(errs), ["define-cycle"], body)
            self.assertIn("cap → cap", errs[0][1].message, body)
            self.assertNotIn("결정 103", errs[0][1].message, body)   # 결정 103(정의가 읽는 것)과 상관없는 오류다
        errs = Files().add("shop.goethe", "\ndefine cap : Won\n  is low\n\ndefine low : Won\n  is cap\n").errors()
        self.assertEqual(codes(errs), ["define-cycle", "define-cycle"])
        self.assertIn("cap → low → cap", errs[0][1].message)
        errs = Files().add("shop.goethe", "\ndefine twice(machine: Machine) : Won\n  is twice(machine: machine)\n").errors()
        self.assertEqual(codes(errs), ["define-cycle"])

    def test_a_refused_name_gives_no_made_up_cycle(self):
        """겹쳐서 막은 정의를 지나는 고리는 따로 알리지 않는다(겹침의 오류만 냄). 그 본문이 겹친 이름(열거 값 Cash 따위)을
        쓰면 그 이름은 정의를 부르는 것으로 읽혀 사람이 적지 않은 고리가 생기기 때문이다. 그 정의의 이름을 바꾼 뒤에도
        고리가 있으면 그때 알린다."""
        for extra in ("\ndefine Cash : Kind\n  is Cash\n", "\ndefine machine : yes or no\n  is not machine\n",
                      "\ndefine now : Won\n  is now\n", "\ndefine coin : Won\n  is coin + 0\n"):
            errs = Files().add("shop.goethe", extra).errors()
            self.assertEqual(codes(errs), ["vocab-head"], extra)
        errs = Files().add("shop.goethe", "\ndefine usual : Kind\n  is Card\n\ndefine Card : yes or no\n"
                                          "  is usual equals Card\n").errors()
        self.assertIn("vocab-head", codes(errs))
        self.assertNotIn("define-cycle", codes(errs))
        errs = Files().add("shop.goethe", "\ndefine a : Won\n  is Card()\n\ndefine Card : Won\n  is a\n").errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        errs = Files().add("shop.goethe", "\ndefine a : Won\n  is Card2()\n\ndefine Card2 : Won\n  is a\n").errors()
        self.assertEqual(codes(errs), ["define-cycle", "define-cycle"])     # 이름을 바꾸면 고리를 알린다

    def test_not_and_and_take_a_bare_name(self):
        """괄호 없는 이름은 cap() 과 같은 호출이라, not 과 and 의 짝(부록의 atom)이 된다(결정 158의 1)."""
        strict = "\ndefine strict : yes or no\n  is 1 equals 1\n"
        f = (Files().add("shop.goethe", self.CAP + strict)
             .edit("till.goethe", "  I1  for every machine in machines: machine.credit at most 3000", "  I1  not (not strict)")
             .edit("till.goethe", "(machine.credit + 500) at most machine.price       |",
                   "strict and ((machine.credit + 500) at most cap)    |")
             .edit("till.goethe", "not ((machine.credit + 500) at most machine.price) |",
                   "not (strict and ((machine.credit + 500) at most cap)) |"))
        vocab, feat, world = f.load()
        self.assertEqual(feat.rows[0]["guard"][1], ("call", "strict", [], []))
        self.assertEqual(problems(vocab, feat, world), [])

    def test_parameters_and_bound_variables_come_first(self):
        """정의의 매개변수와 for every, for some, sum of(where 포함)가 묶은 변수가 정의보다 먼저다(결정 158의 2). 경로의
        머리(cap.credit)는 어차피 이름으로 남으므로 변수를 괄호 없이 쓴 자리(호출의 인자)로 본다."""
        stmts = ("for every cap in machines: change_due(machine: cap) at most 3000",
                 "for some cap in machines: change_due(machine: cap) at most 3000",
                 "(sum of change_due(machine: cap) for cap in machines) at most 9000",
                 "(sum of cap.credit for cap in machines where change_due(machine: cap) at least 0) at most 9000")
        add = "".join(f"  I{5 + k}  {st}\n      requires checked\n" for k, st in enumerate(stmts))
        f = (Files().add("shop.goethe", self.CAP + "\ndefine full(cap: Machine) : yes or no\n"
                                                   "  is change_due(machine: cap) at least 0\n")
             .edit("till.goethe", *self.I4)
             .edit("till.goethe", "machine.credit at most cap\n      requires checked\n",
                   "machine.credit at most cap\n      requires checked\n" + add))
        vocab, feat, world = f.load()
        self.assertNotIn(("call", "cap", [], []), list(walk_nodes(vocab.defines["full"]["expr"])))
        for k in range(len(stmts)):
            stmt = [i for i in feat.invariants if i["id"] == f"I{5 + k}"][0]
            self.assertNotIn(("call", "cap", [], []), list(walk_nodes(stmt["expr"])), stmts[k])
        self.assertEqual(problems(vocab, feat, world), [])

    def test_a_bound_variable_is_read_as_a_variable_by_the_parser(self):
        """식을 읽는 단계(Parser2)에서도 정의의 매개변수, within 의 변수, for every·for some 의 몸과 sum of 의 where 에서
        묶은 변수는 같은 이름의 정의의 부름(atom)이 아니라 변수다. 그래서 정의와 같은 이름의 변수는 다른 이름의 변수와
        똑같이 읽힌다(not 의 짝이 되지 않음). sum of 의 더하는 식은 변수를 읽기 전에 읽으므로 그 자리는 뒤의 단계
        (bare_calls)가 변수를 먼저 둔다(뜻은 같고, not 의 짝으로 쓴 오류의 코드만 expr-kind 다)."""
        strict = "\ndefine strict : yes or no\n  is 1 equals 1\n"
        i1 = "  I1  for every machine in machines: machine.credit at most 3000"
        for form in ("for every {v} in machines: not {v}", "(sum of 1 for {v} in machines where not {v}) at most 3"):
            got = {}
            for var in ("strict", "m"):
                f = Files().add("shop.goethe", strict).edit("till.goethe", i1, "  I1  " + form.format(v=var))
                got[var] = codes(f.errors())
            self.assertTrue(got["m"], form)
            self.assertEqual(got["strict"], got["m"], form)
        got = {}
        for var in ("strict", "m"):
            f = Files().add("shop.goethe", strict + f"\ndefine full({var}: Machine) : yes or no\n  is not {var}\n")
            got["define", var] = codes(f.errors())
            f = (Files().add("shop.goethe", strict)
                 .edit("till.goethe", "within\n  none", f"within\n  W1  within 1 minutes of Insert({var}): not {var}\n"
                       "      requires checked"))
            got["within", var] = codes(f.errors())
        for where in ("define", "within"):
            self.assertTrue(got[where, "m"], where)
            self.assertEqual(got[where, "strict"], got[where, "m"], where)

    def test_a_define_with_parameters_is_not_called_without_parentheses(self):
        """매개변수가 있는 정의의 괄호 없는 이름은 지금처럼 이름으로 남는다(정의 안에서는 알 수 없는 이름)."""
        errs = Files().add("shop.goethe", "\ndefine dearer : Won\n  is gap\n").errors()
        self.assertEqual(codes(errs), ["unknown-name"])

    def test_a_name_that_clashes_is_refused(self):
        """괄호 없이 부를 수 있는 정의의 이름은 열거 값, 엔티티의 소문자 이름, now 와 겹치지 않아야 한다(결정 159)."""
        for name, what in (("Card", "열거 값 Card"), ("machine", "엔티티 Machine"), ("now", "now")):
            errs = Files().add("shop.goethe", f"\ndefine {name} : Won\n  is 100\n").errors()
            self.assertEqual(codes(errs), ["vocab-head"], name)
            self.assertIn(what, errs[0][1].message, name)
        Files().add("shop.goethe", "\ndefine machine(m: Machine) : Won\n  is m.credit\n").load()   # 괄호로만 부름

    def test_a_name_like_an_event_value_is_refused(self):
        """사건의 값의 이름(Insert 의 coin, 내보내는 사건의 amount)도 괄호 없는 이름의 다른 뜻이라 겹치면 막는다(결정 159).
        표와 효과가 사건의 값을 읽는 꼴은 라의 몫이고, 겹친 정의가 그 자리를 말없이 차지하면 안 된다."""
        errs = Files().add("shop.goethe", "\ndefine coin : Won\n  is 500\n").errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        self.assertIn("사건 Insert 의 값 coin", errs[0][1].message)
        f = (Files().edit("shop.goethe", "event CreditAdded(machine)", "event CreditAdded(machine, amount: Won)")
             .add("shop.goethe", "\ndefine amount : Won\n  is 500\n"))
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_an_instance_named_like_it_is_refused(self):
        f = Files().add("shop.goethe", self.CAP).edit("shop.world", "machine m1: price 1000",
                                                         "machine m1: price 1000\n  machine cap: price 500")
        errs = f.errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("정의 cap", errs[0][1].message)

    def test_the_old_form_is_unchanged(self):
        """옛 꼴의 이름은 지금처럼 읽는다(결정 140)."""
        p = syntax.Parser("cap at least 1", set())
        self.assertEqual(p.bool(), ("cmp", "at least", ("var", "cap"), ("num", 1)))


def walk_nodes(e):
    from goethe_lang.ir import walk
    return walk(e)


if __name__ == "__main__":
    unittest.main()
