# -*- coding: utf-8 -*-
"""goethe 2 1단계의 라: 표의 새 꼴(C-37 라).

  cd goethe-lang
  python3 -m unittest tests.test_c37_tables

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 4와 5를 본다. 생애 주기 표의 does 칸(7칸), 갱신 세 낱말,
한 행의 식은 모두 이전 값을 읽는다는 규칙, 같은 필드를 한 행에서 두 번 갱신하면 오류, for every 안의 합산(결정 114),
내보냄의 값과 for every, 이름의 묶음(결정 113), 상태 없는 feature 의 reactions 표(결정 102). 그리고 소유자가
2026-12-06에 정한 when 칸의 any(결정 168)와 효과의 근거(결정 169).
새 꼴은 머리줄에 'grammar: 2' 를 단 파일에서만 받고, 6칸 행과 표지가 없는 파일은 지금 그대로 읽는다(결정 140).
시험 자료는 tests/fixtures/c37/ 의 vending.goethe·vend_table.goethe(8절의 자판기), counter.goethe·count_table.goethe
(13절의 카운터), light.goethe·cycle_table.goethe(13절의 신호등), tally.goethe·tally_table.goethe(reactions 표),
pantry.goethe·pick_table.goethe(for every)다. 출력째로 지키는 것은 적합성 사례 c37-table-* 이다.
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
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.explore import explore, exploration_problems, run_example  # noqa: E402
from goethe_lang.fmt import describe, fmt_trace  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "c37")

SETS = {
    "vend": ("vending.goethe", "vend_table.goethe", "vending.world"),
    "counter": ("counter.goethe", "count_table.goethe", "counter.world"),
    "light": ("light.goethe", "cycle_table.goethe", "light.world"),
    "tally": ("tally.goethe", "tally_table.goethe", "tally.world"),
    "pantry": ("pantry.goethe", "pick_table.goethe", "pantry.world"),
    "basis": ("vending.goethe", "basis_rows.goethe", "vending.world"),
    "till": ("shop.goethe", "till.goethe", "shop.world"),       # 다의 6칸 행(옛 꼴의 판정을 지킴)
}


def text(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


class Files:
    """시험 자료 한 벌(어휘, 기능, 범위)의 사본을 임시 폴더에 두고 읽는다. 고칠 파일은 'vocab', 'feature', 'world' 다."""

    def __init__(self, which="vend", world=None):
        vocab, feature, w = SETS[which]
        self.names = {"vocab": vocab, "feature": feature, "world": "small.world"}
        self.texts = {"vocab": text(vocab), "feature": text(feature), "world": text(world or w)}

    def edit(self, part, old, new):
        assert old in self.texts[part], old
        self.texts[part] = self.texts[part].replace(old, new, 1)
        return self

    def add(self, part, extra):
        self.texts[part] += extra
        return self

    def load(self):
        d = tempfile.mkdtemp(prefix="goethe-c37-tables-")
        try:
            for part, t in self.texts.items():
                with open(os.path.join(d, self.names[part]), "w", encoding="utf-8") as fh:
                    fh.write(t)
            return syntax.load(os.path.join(d, self.names["feature"]))
        finally:
            shutil.rmtree(d, True)

    def errors(self):
        try:
            self.load()
        except GoetheError as e:
            return [(d.code, d) for d in e.diagnostics]
        raise AssertionError("오류가 나지 않았습니다")

    def problems(self):
        """닫힘 검사와 탐색의 문제(코드의 목록)."""
        vocab, feat, world = self.load()
        out = [p["code"] for p in closure(feat, vocab)]
        m = Model(vocab, feat, world)
        return out + [p["code"] for p in exploration_problems(m, explore(m))]


def codes(errs):
    return [c for c, _ in errs]


def reason(errs):
    return " ".join(str(d.params.get("reason", "")) for _, d in errs)


class NewRowsAreRead(unittest.TestCase):
    """7칸 행은 grammar: 2 에서만 새 꼴이다. 6칸 행과 옛 꼴의 7칸 행은 지금 그대로다."""

    def test_seven_cells_expand_to_updates_and_named_values(self):
        vocab, feat, world = Files().load()
        m = Model(vocab, feat, world)
        one, two, three = m.core.transitions[:3]
        self.assertEqual([(u.field, u.op) for u in one.updates], [("credit", "+")])
        self.assertEqual([(u.field, u.op) for u in two.updates], [("credit", "=")])
        self.assertEqual([e.event for e in two.emits], ["Vended", "ChangeGiven"])
        self.assertEqual([n for n, _ in two.emits[1].values], ["amount"])
        self.assertIsNone(three.cond.guard)      # any 는 조건이 없는 행이다

    def test_the_new_examples_pass_check(self):
        for which in ("vend", "counter", "light", "tally", "pantry"):     # basis 는 일부러 근거가 없는 행을 둔다
            with self.subTest(which):
                self.assertEqual(Files(which).problems(), [])

    def test_old_form_keeps_rejecting_seven_cells(self):
        """표지가 없는 파일의 7칸 행은 지금처럼 칸 수의 오류다(결정 140)."""
        f = Files().edit("vocab", "owner: human  grammar: 2", "owner: human")
        f.edit("feature", "uses Vending  grammar: 2", "uses Vending")
        self.assertIn("cell-count", codes(f.errors()))

    def test_always_is_not_the_unconditional_word_of_new_rows(self):
        """새 꼴의 행에서 조건이 없으면 any 다(결정 168). always 는 문장의 낱말이다."""
        errs = Files().edit("feature", "| Collecting       | Refund | any    ", "| Collecting       | Refund | always ").errors()
        self.assertEqual(codes(errs), ["row-form"])
        self.assertIn("any", reason(errs))

    def test_per_line_is_gone_from_new_rows(self):
        errs = Files("pantry").edit("feature", "for every line in order.lines: Reserved(line: line),",
                                    "Reserved per line,").errors()
        self.assertEqual(codes(errs), ["row-form"])
        self.assertIn("for every", reason(errs))

    def test_for_every_goes_over_a_collection(self):
        """for every 의 in 뒤가 모음이 아니면 읽을 때 row-form 이다(독립 검토 4. 예전에는 탐색이 TypeError 로 멈췄다)."""
        for old, new in (("ChangeGiven(amount: machine.credit)    ", "for every x in machine.credit: Vended()"),
                         ("| machine.credit becomes 0                     | ChangeGiven(amount: machine.credit)",
                          "| for every x in machine.credit: machine.credit increases by 1 | ChangeGiven(amount: machine.credit)")):
            errs = Files().edit("feature", old, new).errors()
            self.assertEqual(codes(errs), ["row-form"], new)
            self.assertIn("모음", reason(errs))

    def test_emitted_events_carry_parentheses(self):
        errs = Files().edit("feature", "| Vended(), ChangeGiven", "| Vended, ChangeGiven").errors()
        self.assertEqual(codes(errs), ["row-form"])

    def test_does_needs_an_update_word(self):
        errs = Files().edit("feature", "machine.credit increases by coin since guard",
                            "machine.credit grows by coin since guard    ").errors()
        self.assertEqual(codes(errs), ["row-form"])


class Updates(unittest.TestCase):
    """does 칸: 대상의 (changes) 필드만, 같은 필드는 한 번, does 와 효과가 같은 필드를 함께 바꾸지 않음(결정 114, 135)."""

    def test_only_changes_fields_of_the_target(self):
        f = Files().edit("vocab", "credit : Won (changes)", "credit : Won")
        self.assertEqual(codes(f.errors()), ["row-update", "row-update", "row-update"])

    def test_the_state_field_is_changed_by_next(self):
        errs = Files().edit("feature", "machine.credit becomes 0                     | ChangeGiven(amount: machine",
                            "machine.state becomes Idle                   | ChangeGiven(amount: machine").errors()
        self.assertEqual(codes(errs), ["row-update"])

    def test_a_field_is_updated_once_per_row(self):
        errs = Files().edit("feature", "machine.credit becomes 0                     | ChangeGiven(amount: machine",
                            "machine.credit becomes 0; machine.credit becomes 0 | ChangeGiven(amount: machine").errors()
        self.assertEqual(codes(errs), ["row-update"])
        self.assertIn("두 번", reason(errs))

    def test_becomes_does_not_go_inside_for_every(self):
        errs = Files("pantry").edit("feature", "order.picked increases by line.quantity since guard",
                                    "order.picked becomes line.quantity                 ").errors()
        self.assertEqual(codes(errs), ["row-form"])

    def test_does_and_an_effect_do_not_share_a_field(self):
        """한 전이에서 같은 필드를 does 와 내보낸 사건의 효과가 함께 바꾸면 오류다(결정 135의 3)."""
        f = Files().edit("vocab", "event Vended(machine)", "event Vended(machine)\n  effect: machine credit decreases by 0")
        errs = f.errors()
        self.assertEqual(codes(errs), ["row-update"])
        self.assertIn("Vended", reason(errs))

    def test_for_every_sums_the_updates(self):
        vocab, feat, world = Files("pantry").load()
        m = Model(vocab, feat, world)
        r = safe_step(m, m.initial(), "Place", "o1")
        self.assertEqual(r.kind, "transition")
        obs = m.observe(r.st)[1]
        self.assertEqual(obs["Order.picked"], {"o1": 3})
        self.assertEqual(obs["Stock.reserved"], {"A": 2, "B": 1})
        self.assertEqual(sorted(str(x) for x in r.em),
                         sorted(["('Placed', 'o1', count: 3)", "('Reserved', 'o1', 'A', 2)",
                                 "('Reserved', 'o1', 'B', 1)"]))

    def test_an_effect_sees_the_values_of_its_own_event(self):
        """어휘의 효과는 그 사건의 인자와 이름 붙은 값을 본다(독립 검토 1). 예전에는 값이 묶이지 않아 탐색이 '알 수 없는
        이름'으로 멈췄다."""
        f = Files("pantry").edit("vocab", "event Reserved(order, line)\n  effect: stock of line.sku reserved increases by "
                                 "line.quantity", "event Reserved(order, line, n: Qty)\n  effect: stock of line.sku "
                                 "reserved increases by n")
        f.edit("feature", "Reserved(line: line)", "Reserved(line: line, n: 1)")
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        r = safe_step(m, m.initial(), "Place", "o1")
        self.assertEqual(m.observe(r.st)[1]["Stock.reserved"], {"A": 1, "B": 1})

    def test_an_effect_does_not_see_the_names_of_the_row(self):
        """행의 이름(for every 의 변수 따위)은 효과에 새지 않는다(독립 검토 1). 효과는 사건의 인자 line 을 써야 한다."""
        f = Files("pantry").edit("vocab", "reserved increases by line.quantity", "reserved increases by x.quantity")
        f.edit("feature", "for every line in order.lines: Reserved(line: line)", "for every x in order.lines: Reserved(line: x)")
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        with self.assertRaises(GoetheError) as cm:
            safe_step(m, m.initial(), "Place", "o1")
        self.assertIn("x", str(cm.exception))

    def test_an_emitted_event_belongs_to_its_target_instance(self):
        """내보낸 사건의 첫 엔티티 인자가 대상 엔티티의 다른 인스턴스이면 사건의 인스턴스 자리와 셈이 그 인스턴스의
        것이다(독립 검토 2)."""
        f = Files()
        f.edit("world", "machine m1: credit 0", "machine m1: credit 0\n  machine m2: credit 0")
        f.edit("feature", "ChangeGiven(amount: machine.credit)    ", "for every x in machines: Vended(machine: x)")
        f.edit("feature", "  I2  for every machine in machines: machine.credit less than price",
               "  I2  for every machine in machines: machine.credit less than price\n      requires checked\n"
               "  I3  for every machine in machines: (count of Vended(machine)) at most 9")
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        st = safe_step(m, m.initial(), "Insert", "m1", (("coin", 100),)).st
        r = safe_step(m, st, "Refund", "m1")
        self.assertEqual(r.row, "3")
        self.assertEqual(sorted(r.em), [("Vended", "m1"), ("Vended", "m2")])
        self.assertEqual((m.count(r.st, "Vended", "m1"), m.count(r.st, "Vended", "m2")), (1, 1))


class PriorValues(unittest.TestCase):
    """한 행의 when, does, emits 는 모두 사건이 오기 전의 값을 읽는다(8절)."""

    def setUp(self):
        self.vocab, self.feat, self.world = Files(world="vending_1000.world").load()
        self.m = Model(self.vocab, self.feat, self.world)

    def test_change_reads_the_credit_before_it_becomes_zero(self):
        m = self.m
        st = safe_step(m, m.initial(), "Insert", "m1", (("coin", 1000),)).st
        r = safe_step(m, st, "Insert", "m1", (("coin", 1000),))
        self.assertEqual(r.row, "2")
        self.assertEqual(m.observe(r.st)[1]["Machine.credit"], {"m1": 0})
        self.assertIn("ChangeGiven(m1, amount: 500)", describe(m, st, r, "m1"))
        self.assertIn("credit 1000 → 0", describe(m, st, r, "m1"))

    def test_the_row_scenario_shows_the_values_of_received_events(self):
        rep = explore(self.m)
        tr, pre, r, o = rep["reached"]["2"]
        self.assertEqual(fmt_trace(tr), "Insert(m1, coin: 1000) → Insert(m1, coin: 1000)")
        self.assertEqual(describe(self.m, pre, r, o),
                         "m1: Collecting → Idle, credit 1000 → 0, emits ChangeGiven(m1, amount: 500), Vended(m1)"
                         "  (lifecycle #2)")


class ReceivedValues(unittest.TestCase):
    """받는 사건의 값을 읽는 행이 있으면 탐색이 열거한 값마다 가른다(다의 남은 질문)."""

    def test_exploration_splits_by_the_enumerated_coins(self):
        vocab, feat, world = Files().load()
        m = Model(vocab, feat, world)
        rep = explore(m)
        credits = sorted({m.observe(st)[1]["Machine.credit"]["m1"] for st in rep["order"]})
        self.assertEqual(credits, list(range(0, 1500, 100)))

    def test_events_whose_values_are_not_read_are_not_split(self):
        vocab, feat, world = Files("tally").load()
        m = Model(vocab, feat, world)
        self.assertEqual(m.inputs("Clear"), [()])
        self.assertEqual(m.inputs("Add"), [(("amount", 1),), (("amount", 2),)])

    def test_diff_gives_the_new_version_its_new_values(self):
        """새 판에서만 선언하고 읽는 받은 사건의 값도 diff 의 비교가 새 판에 넘긴다(독립 검토 5. 예전에는 옛 판의 선언으로만
        조합을 만들어 새 판이 '알 수 없는 이름'으로 멈췄다)."""
        from goethe_lang.questions import distinguish
        old = Files("tally").load()
        f = Files("tally").edit("vocab", "event Peek(tally)", "event Peek(tally, amount: Step)")
        f.edit("feature", "  | 4 | Peek  | ignored |\n",
               "  | 4 | Peek  | amount equals 2       | nothing | Full()  |\n"
               "  | 5 | Peek  | not (amount equals 2) | nothing | nothing |\n")
        new = f.load()
        hit = distinguish(Model(*old), Model(*new))
        self.assertIsNotNone(hit)
        self.assertRegex(fmt_trace(hit[0]), r"^Peek\(t1, amount: [12]\)$")

    def test_an_emitted_value_is_kept_within_its_type(self):
        """내보낸 사건의 값은 담는 자리다(8절의 판정). 넘으면 탐색이 잘 정의되지 않음으로 보고한다."""
        f = Files().edit("vocab", "event ChangeGiven(machine, amount: Won)", "event ChangeGiven(machine, amount: Small)")
        f.edit("vocab", "type Coin", "type Small is integer KRW, between 0 and 400 inclusive\ntype Coin")
        f.edit("feature", "ChangeGiven(amount: machine.credit)    ", "ChangeGiven(amount: 0)                 ")
        self.assertIn("negative-reached", f.problems())

    def test_yes_or_no_values_of_events_follow_decisions_161_and_164(self):
        """사건의 예·아니오 값도 'equals yes', 'equals no' 로만 조건이 된다(결정 161, 164. PR #171 이 넘긴 것)."""
        f = Files().edit("vocab", "event Insert(machine, coin: Coin)", "event Insert(machine, coin: Coin, fake: yes or no)")
        for x in ("1000", "500"):     # 표가 읽는 값은 예시의 trace 에도 적는다
            f.edit("feature", f"Insert(m1, coin: {x}), Insert(m1, coin: {x})",
                   f"Insert(m1, coin: {x}, fake: no), Insert(m1, coin: {x}, fake: no)")
        guarded = f.edit("feature", "| (machine.credit + coin) less than price       |",
                         "| fake                                          |")
        self.assertEqual(codes(guarded.errors()), ["expr-kind"])
        self.assertIn("equals yes", reason(guarded.errors()))


class NameBinding(unittest.TestCase):
    """행에서 쓰는 이름은 정해진 규칙으로만 묶인다(결정 113). 그 밖의 묶음은 오류다."""

    def test_values_of_other_events_are_not_bound(self):
        errs = Files().edit("feature", "ChangeGiven(amount: machine.credit)", "ChangeGiven(amount: coin)          ").errors()
        self.assertEqual(codes(errs), ["row-name"])
        self.assertIn("coin", reason(errs))

    def test_several_events_share_only_common_values(self):
        """on 칸에 사건이 여럿이면 모든 사건이 같은 이름과 같은 타입으로 싣는 값만 쓴다. 한 행의 한 이름은 한 번 알린다."""
        errs = Files().edit("feature", "| 1 | Idle, Collecting | Insert |", "| 1 | Idle, Collecting | Insert, Refund |").errors()
        self.assertEqual(codes(errs), ["row-name"])
        self.assertIn("Refund", reason(errs))

    def test_instance_names_are_not_bound_in_new_rows(self):
        errs = Files().edit("feature", "ChangeGiven(amount: machine.credit)", "ChangeGiven(amount: m1.credit)     ").errors()
        self.assertEqual(codes(errs), ["row-name"])

    def test_the_loop_variable_lives_in_its_item_only(self):
        errs = Files("pantry").edit("feature", "Placed(count: (sum of line.quantity for line in order.lines) since guard)",
                                    "Placed(count: line.quantity)").errors()
        self.assertEqual(codes(errs), ["row-name"])

    def test_emitted_values_are_named_and_complete(self):
        for old, new, why in (("ChangeGiven(amount: machine.credit)", "ChangeGiven()", "missing"),
                              ("ChangeGiven(amount: machine.credit)", "ChangeGiven(amount: 0, change: 0)", "unknown"),
                              ("ChangeGiven(amount: machine.credit)", "ChangeGiven(amount: 0, amount: 0)", "twice")):
            with self.subTest(why):
                errs = Files().edit("feature", old, new).errors()
                self.assertEqual(codes(errs), ["row-emit"])

    def test_other_entities_are_named(self):
        """내보내는 사건의 엔티티 인자를 빼면 행의 대상이다. 대상과 다른 엔티티는 이름으로 적어야 한다(결정 113)."""
        errs = Files("pantry").edit("feature", "for every line in order.lines: Reserved(line: line),", "Reserved(),").errors()
        self.assertEqual(codes(errs), ["row-emit"])


class Basis(unittest.TestCase):
    """담는 자리의 근거(결정 109, 111, 133)와 소유자가 2026-12-06에 정한 효과의 근거(결정 169)."""

    def test_since_guard_needs_a_when(self):
        errs = Files().edit("feature", "ChangeGiven(amount: machine.credit)", "ChangeGiven(amount: machine.credit since guard)")
        vocab, feat, _ = errs.load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], ["since-guard"])

    def test_an_update_without_since_is_confirmed_by_type_or_has_no_basis(self):
        vocab, feat, _ = Files("counter").edit("feature", "counter.value increases by 1 since guard",
                                               "counter.value increases by 1            ").load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], ["no-basis"])
        vocab, feat, _ = Files("counter").edit("feature", "counter.value decreases by 1 since guard",
                                               "counter.value becomes 0                 ").load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], [])

    def test_effects_carry_no_since(self):
        """효과의 근거는 어휘에 적지 않는다. 내보내는 행의 when 이 근거다(결정 169)."""
        errs = Files("pantry").edit("vocab", "increases by line.quantity", "increases by line.quantity since guard").errors()
        self.assertEqual(codes(errs), ["effect-target"])
        self.assertIn("when", reason(errs))

    def test_an_unconditional_row_needs_a_typed_effect(self):
        """조건 없는 행(any)이 효과가 있는 사건을 내보내면 그 효과는 타입으로 확인되어야 한다(결정 169)."""
        f = Files("pantry").edit("feature", "| (order.picked + (sum of line.quantity for line in order.lines)) at most 9       |",
                                 "| any                                                                             |")
        f.edit("feature", "| 2 | Draft  | Place | not ((order.picked + (sum of line.quantity for line in order.lines)) at most 9) | Draft  | nothing                                                                            | nothing                                                                                                |\n", "")
        f.edit("feature", "order.picked increases by line.quantity since guard", "order.picked becomes 0                             ")
        f.edit("feature", "for every line in order.lines: order.picked", "order.picked")
        f.edit("feature", "Placed(count: (sum of line.quantity for line in order.lines) since guard)", "Placed(count: 0)")
        vocab, feat, _ = f.load()
        got = closure(feat, vocab)
        self.assertEqual([p["code"] for p in got], ["no-basis"])
        self.assertIn("Reserved", got[0]["params"]["reason"])


class Examples(unittest.TestCase):
    """예시의 trace 는 받는 사건의 값을 이름으로 싣는다: Insert(m1, coin: 1000)(이 단위가 정한 꼴)."""

    def test_values_in_the_trace(self):
        vocab, feat, world = Files().load()
        m = Model(vocab, feat, world)
        self.assertEqual([run_example(m, ex) for ex in feat.examples], [True, True])

    def test_a_read_value_must_be_given(self):
        errs = Files().edit("feature", "trace: Insert(m1, coin: 500), Insert(m1, coin: 500)",
                            "trace: Insert(m1), Insert(m1)").errors()
        self.assertEqual(codes(errs), ["example-trace"])

    def test_the_value_must_belong_to_its_type(self):
        errs = Files().edit("feature", "trace: Insert(m1, coin: 500), Insert(m1, coin: 500)",
                            "trace: Insert(m1, coin: 50), Insert(m1, coin: 500)").errors()
        self.assertEqual(codes(errs), ["example-trace"])


class Reactions(unittest.TestCase):
    """상태 없는 feature 의 reactions 표(결정 102, 8절)."""

    def test_rows_without_states(self):
        vocab, feat, world = Files("tally").load()
        m = Model(vocab, feat, world)
        rep = explore(m)
        tr, pre, r, o = rep["reached"]["1"]
        self.assertEqual(describe(m, pre, r, o), "t1: total 0 → 1, emits Added(t1, total: 1)  (reactions #1)")

    def test_exactly_one_table(self):
        f = Files("tally").edit("feature", "reactions Tally", "lifecycle Tally.state  resting: Idle\n  requires checked\nreactions Tally")
        self.assertIn("row-form", codes(f.errors()))

    def test_every_received_event_has_a_row(self):
        f = Files("tally").edit("feature", "  | 4 | Peek  | ignored |\n", "")
        vocab, feat, _ = f.load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], ["reactions-missing"])

    def test_branches_are_g_and_not_g(self):
        f = Files("tally").edit("feature", "not ((tally.total + amount) at most 3) ", "(tally.total + amount) more than 2    ")
        vocab, feat, _ = f.load()
        self.assertEqual([p["code"] for p in closure(feat, vocab)], ["guard-pair"])

    def test_old_form_has_no_reactions(self):
        f = Files("tally").edit("vocab", "owner: human  grammar: 2", "owner: human")
        f.edit("feature", "uses Tally  grammar: 2", "uses Tally")
        self.assertIn("unknown-section", codes(f.errors()))


class NotYetCompared(unittest.TestCase):
    """사건의 값을 싣는 구현 접점과 로그는 1단계의 마가 들인다. 그 전에는 test --impl 과 monitor 가 받는 값을 읽는 기능도,
    내보내는 사건에 값을 싣는 기능도 받지 않는다(독립 검토 3. 예전에는 내보내는 값만 있는 기능을 받아 대조가 늘 어긋났다)."""

    def refusal(self, which):
        from goethe_lang.table import refuse_values
        vocab, feat, world = Files(which).load()
        return refuse_values(feat, "monitor")

    def test_received_and_emitted_values_are_both_named(self):
        err = self.refusal("vend")
        self.assertEqual(err.diagnostics[0].code, "values-not-yet")
        self.assertIn("Insert(coin)", str(err))
        self.assertIn("ChangeGiven(amount)", str(err))

    def test_emitted_values_alone_are_refused(self):
        err = self.refusal("pantry")
        self.assertIsNotNone(err)
        self.assertIn("Placed(count)", str(err))

    def test_features_without_values_are_compared(self):
        self.assertIsNone(self.refusal("light"))


class SecondReview(unittest.TestCase):
    """PR을 올리기 전의 둘째 독립 검토(여러 검토자)가 찾은 것."""

    def test_effect_arguments_are_bound_by_name(self):
        """새 꼴의 표에서 효과의 인자는 이름이 가리키는 엔티티다. 예전에는 차례로 묶어 'Noted(stock)' 의 stock 이
        대상(Order)이 되어 탐색이 KeyError 로 멈추거나 effect-target 오류가 났다."""
        f = Files("pantry").edit("vocab", "event Placed(order, count: Qty)",
                                 "event Placed(order, count: Qty)\nevent Noted(stock)\n  effect: stock reserved increases by 1")
        f.edit("feature", "for every line in order.lines: Reserved(line: line)",
               "for every line in order.lines: Noted(stock: stock of line.sku)")
        f.edit("feature", "emitted  : Reserved, Placed", "emitted  : Noted, Placed")
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        r = safe_step(m, m.initial(), "Place", "o1")
        self.assertEqual(m.observe(r.st)[1]["Stock.reserved"], {"A": 1, "B": 1})

    def test_a_loop_variable_does_not_shadow_the_subject(self):
        """for every 의 변수가 대상의 이름을 가리면 갱신의 대상은 대상, 양은 원소로 갈렸다. 이제 row-name 의 shadow 다."""
        errs = Files().edit("feature", "| machine.credit increases by coin since guard |",
                            "| for every machine in machines: machine.credit increases by 1 since guard |").errors()
        self.assertEqual(codes(errs), ["row-name"])
        self.assertIn("이미 묶인", reason(errs))

    def test_a_trace_value_is_written_once(self):
        """trace 의 한 걸음에 같은 값을 두 번 적으면 앞의 값을 말없이 버리지 않고 example-trace 의 twice 다."""
        errs = Files().edit("feature", "E1  trace: Insert(m1, coin: 1000),", "E1  trace: Insert(m1, coin: 1000, coin: 100),").errors()
        self.assertEqual(codes(errs), ["example-trace"])
        self.assertIn("두 번", reason(errs))

    def test_rows_with_the_same_number_are_each_given_a_basis(self):
        """번호가 같은 새 꼴의 행이 여럿이어도 행마다 근거를 본다. 예전에는 마지막 행만 보아 앞의 행의 no-basis 가 빠졌다."""
        f = Files().edit("feature", "ChangeGiven(amount: machine.credit)    ", "ChangeGiven(amount: machine.credit times 3)")
        f.edit("feature", "  | 4 | Idle             | Refund | ignored |",
               "  | 3 | Idle             | Refund | any    | Idle | machine.credit becomes 0 | nothing |")
        vocab, feat, _ = f.load()
        self.assertIn("no-basis", [p["code"] for p in closure(feat, vocab)])

    def test_audit_claims_type_only_for_confirmed_stores(self):
        """audit 의 since 줄은 구간 산술이 확인한 담는 자리만 '타입으로 확인'이라 한다. 예전에는 since 가 없으면 모두였다."""
        from goethe_lang.evidence import row_since
        vocab, feat, _ = Files("basis").load()
        got = {p: x["how"] for x in row_since(vocab, feat) for p in x["places"]}
        self.assertEqual(got["lifecycle #1 의 credit"], "unbased")
        self.assertEqual(got["lifecycle #2 의 credit"], "type")

    def test_an_empty_value_piece_is_not_read_in_old_rows(self):
        """6칸 행의 기능에서 'Insert(m1, )' 는 a4d00f9 처럼 읽지 못한 항목이다(예전에는 Insert(m1) 로 읽어 통과했다)."""
        errs = Files("till").edit("feature", "E1  trace: Insert(m1), Insert(m1)", "E1  trace: Insert(m1, ), Insert(m1)").errors()
        self.assertEqual(codes(errs), ["example-trace"])

    def test_old_rows_are_told_the_form_they_accept(self):
        """6칸 행의 기능에서 읽지 못한 항목은 그 기능이 받는 꼴(값이 없는 꼴)을 알린다. 값을 싣는 꼴을 권하지 않는다."""
        errs = Files("till").edit("feature", "E1  trace: Insert(m1), Insert(m1)", "E1  trace: Insert m1, Insert(m1)").errors()
        self.assertEqual(codes(errs), ["example-trace"])
        self.assertIn("7칸 행의 표와 reactions 표에서만", reason(errs))

    def test_the_scenario_shows_fields_changed_by_an_effect(self):
        """행별 시나리오는 내보낸 사건의 어휘 효과가 바꾼 대상 자신의 필드도 적는다(8절의 "바뀐 필드마다").
        예전에는 does 가 바꾼 필드만 적어 credit 이 0 → 500 으로 바뀌어도 보이지 않았다."""
        f = Files("till").edit("feature", "| when                                            | next       | emits         |",
                               "| when                                            | next       | does    | emits           |")
        f.edit("feature", "| Collecting | CreditAdded   |", "| Collecting | nothing | CreditAdded()   |")
        f.edit("feature", "| Collecting | nothing       |", "| Collecting | nothing | nothing         |")
        f.edit("feature", "| always                                          | Idle       | CreditCleared |",
               "| any                                             | Idle       | nothing | CreditCleared() |")
        vocab, feat, world = f.load()
        m = Model(vocab, feat, world)
        tr, pre, r, o = explore(m)["reached"]["1"]
        self.assertEqual(describe(m, pre, r, o), "m1: Idle → Collecting, credit 0 → 500, emits CreditAdded(m1)  (lifecycle #1)")

    def test_diff_reports_an_old_example_without_a_value_the_new_table_reads(self):
        """이전 예시가 새 표가 읽는 받은 사건의 값을 싣지 않으면 diff 는 그 예시의 충돌로 알린다. 예전에는 새 표의 '알 수 없는
        이름' 으로 멈추고 판정 줄에서 KeyError(Traceback)가 났다."""
        new = Files().texts
        head, rest = new["feature"].split("always\n", 1)
        old = head.replace("coin", "500") + "always\n" + rest[:rest.index("examples\n")]
        old += "examples\n  E1  trace: Insert(m1)\n      expect: m1.credit equals 500\n"
        files = {"vending.goethe": new["vocab"], "old.goethe": old, "new.goethe": new["feature"], "w.world": new["world"]}
        code, out = cli(files, "diff", "old.goethe", "new.goethe", "--world", "w.world")
        self.assertNotIn("Traceback", out)
        self.assertIn("충돌  E1  Insert(m1)", out)
        self.assertIn("판정: 동작 또는 보증이 달라졌습니다", out)
        self.assertEqual(code, 1)

    def test_impl_of_a_reactions_feature_has_no_state_field(self):
        """reactions 표(상태 없는 feature)의 test --impl 은 상태 필드를 요구하지 않는다. 예전에는 'Bell.None' 이라는 없는
        필드를 요구해 맞는 구현도 늘 실패했다."""
        files = {
            "bell.goethe": "vocabulary Bell                               owner: human  grammar: 2\n\n"
                           "entity Bell\n  name : Text\n\nevent Ring(bell)\nevent Rang(bell)\n",
            "ringer.goethe": "feature Ringer                                uses Bell  grammar: 2\nunapproved\n\n"
                             "assumes\n  none\n\nobserves\n  received : Ring\n  emitted  : Rang\n  state    : none\n\n"
                             "reactions Bell\n  | # | on   | when | does    | emits  |\n  | 1 | Ring | any  | nothing | Rang() |\n"
                             "  requires checked\n\nalways\n"
                             "  I1  for every bell in bells: (count of Rang(bell)) at most (count of Ring(bell))\n"
                             "      requires checked\n\nwithin\n  none\n\npolicy\n  none\n\ndelegated\n  none\n\n"
                             "outside\n  none\n",
            "w.world": "world bell\n  bell b1: name x\n",
            "impl.py": "class Service:\n    def __init__(self, world):\n        pass\n"
                       "    def observe(self):\n        return {}\n"
                       "    def handle(self, event, bid):\n        return [('Rang', bid)] if event == 'Ring' else []\n",
        }
        code, out = cli(files, "test", "ringer.goethe", "--impl", "impl.py", "--world", "w.world")
        self.assertNotIn("None", out)
        self.assertEqual(code, 0, out)


def cli(files, *argv):
    """파일을 임시 폴더에 두고 검사기의 명령 하나를 돌린다(종료 코드, 표준 출력과 표준 오류)."""
    import subprocess
    d = tempfile.mkdtemp(prefix="goethe-c37-tables-cli-")
    try:
        for name, t in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(t)
        p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv),
                           cwd=d, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, True)


if __name__ == "__main__":
    unittest.main()
