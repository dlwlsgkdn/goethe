# -*- coding: utf-8 -*-
"""goethe 2 1단계의 가: 핵심 꼴(C-37 가, 결정 115, 결정 140).

  cd goethe-lang
  python3 -m unittest tests.test_c37_core

제안 문서 docs/proposals/goethe-2-core-grammar.md 8절의 "핵심 꼴로 펼치기"대로, 생애 주기 표의 행 하나를
전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태) 하나나 처리하지 않는 끝 하나로 펼친다. 지금 문법의 표와 어휘의
효과(effect:)를 그 꼴로 펼치고, 실행(model)과 닫힘 검사(closure)와 탐색의 빈 행(explore)이 펼친 꼴만 본다.
이 단위는 옛 문법을 그대로 읽으므로 기존 파일의 판정과 적합성 사례의 기대 출력은 하나도 바뀌지 않는다.
그것은 적합성 묶음(python3 -m tests.conformance)이 출력째로 지키고, 여기서는 펼친 꼴 자체와, 판정이 표면의
행이 아니라 펼친 꼴을 읽는다는 것을 본다.
C-37 사(1단계의 전환)부터 prototype 의 파일은 새 꼴(grammar: 2)이다. 아래의 기대 값은 새 꼴을 펼친 것이다.
"""
import copy
import os
import shlex
import shutil
import sys
import tempfile
import unittest

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import core, syntax  # noqa: E402
from goethe_lang.closure import closure  # noqa: E402
from goethe_lang.explore import explore, exploration_problems  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)


def load(name, folder=conformance.PROTOTYPE, world=None):
    return syntax.load(os.path.join(folder, name), os.path.join(folder, world) if world else None)


class PlaceOrderExpansion(unittest.TestCase):
    """주문 접수(prototype/place_order.goethe)의 열두 행을 펼친다."""

    @classmethod
    def setUpClass(cls):
        cls.vocab, cls.feat, cls.world = load("place_order.goethe")
        cls.core = core.expand(cls.feat, cls.vocab)

    def entry(self, rid):
        got = [x for x in self.core.entries if x.id == rid]
        self.assertEqual(len(got), 1, rid)
        return got[0]

    def test_one_entry_per_row_in_table_order(self):
        self.assertEqual([x.id for x in self.core.entries], [r["id"] for r in self.feat.rows])
        self.assertEqual([x.kind for x in self.core.entries],
                         ["transition", "transition", "transition", "impossible", "transition", "transition",
                          "ignored", "handled", "ignored", "impossible", "transition", "ignored"])
        self.assertEqual(self.core.subject, "Order")
        self.assertEqual(self.core.var, "order")
        self.assertEqual(self.core.state_field, "state")

    def test_transitions_are_the_rows_that_process_or_ignore(self):
        self.assertEqual([t.id for t in self.core.transitions], ["1", "2", "3", "5", "6", "7", "9", "11", "12"])
        self.assertEqual([x.id for x in self.core.ends], ["4", "8", "10"])
        for t in self.core.transitions:
            self.assertIsInstance(t, core.Transition)
        for x in self.core.ends:
            self.assertIsInstance(x, core.End)

    def test_condition_is_in_on_and_when(self):
        t = self.entry("1")
        self.assertEqual(t.cond.states, ("Draft",))
        self.assertEqual(t.cond.events, ("Submit",))
        self.assertIs(t.cond.guard, self.feat.rows[0]["guard"])   # 식은 표면의 것을 그대로 가리킨다(자리를 붙이려고)
        self.assertEqual(t.cond.guard_text, "all_lines_fit(order: order) equals yes")
        six = self.entry("6")
        self.assertEqual(six.cond.states, ("AwaitingPayment",))
        self.assertEqual(six.cond.events, ("PaymentDeclined", "PaymentTimeout", "Cancel"))
        # 6행의 when 은 예약을 푸는 근거다(결정 169, C-37 사에서 더함)
        self.assertIs(six.cond.guard, self.feat.rows[5]["guard"])
        self.assertEqual(six.cond.guard_text, "all_lines_reserved(order: order) equals yes")
        five = self.entry("5")     # 조건이 없는 행(when 칸의 any)은 식이 없다
        self.assertEqual((five.cond.states, five.cond.events), (("AwaitingPayment",), ("PaymentApproved",)))
        self.assertIsNone(five.cond.guard)
        self.assertEqual(five.cond.guard_text, "any")

    def test_emits_list_binds_every_name(self):
        # 이름의 묶음(결정 113)이 풀린 채로 들어온다. 내보내는 사건의 엔티티 인자도 채워져 있다
        t = self.entry("1")
        self.assertEqual([e.event for e in t.emits], ["StockReserved", "PaymentRequested"])
        reserved, requested = t.emits
        # 새 꼴의 내보냄 목록은 for every line in order.lines: StockReserved(line: line) 이다. 줄은 값 하나로 실린다
        self.assertEqual(reserved.foreach, ("line", ("pathcoll", ("field", ("var", "order"), "lines"))))
        self.assertEqual(reserved.args, (("order", ("var", "order")), ("line", ("var", "line"))))
        self.assertEqual(reserved.values, ())
        self.assertIsNone(requested.foreach)
        self.assertEqual(requested.args, (("order", ("var", "order")),))     # 어휘가 C-67 부터 이 사건을 선언한다(결정 380)
        self.assertEqual(requested.values, ())

    def test_update_bundle_holds_the_vocabulary_effects(self):
        # 내보낸 사건마다 어휘의 effect: 가 갱신 묶음에 든다(결정 135). via 는 그 사건의 내보냄 목록 자리다
        (u,) = self.entry("1").updates
        self.assertEqual((u.entity, u.field, u.op, u.via), ("Stock", "reserved", "+", 0))
        self.assertEqual(u.target, ("lookup", "Stock", ("field", ("var", "line"), "sku")))
        self.assertEqual(u.amount, ("field", ("var", "line"), "quantity"))
        (d,) = self.entry("6").updates
        self.assertEqual((d.entity, d.field, d.op, d.via), ("Stock", "reserved", "-", 0))
        self.assertEqual(self.entry("2").updates, ())
        self.assertEqual(self.entry("5").updates, ())

    def test_next_state(self):
        self.assertEqual(self.entry("1").next, "AwaitingPayment")
        self.assertEqual(self.entry("2").next, "Draft")
        self.assertEqual(self.entry("11").next, "Cancelled")

    def test_ignored_is_an_empty_transition_that_keeps_the_state(self):
        t = self.entry("7")
        self.assertEqual((t.updates, t.emits, t.next), ((), (), None))
        self.assertEqual((t.cond.states, t.cond.events, t.cond.guard), (("AwaitingPayment",), ("Submit",), None))

    def test_ends_without_transition_are_obligations(self):
        four = self.entry("4")
        self.assertEqual(four.since, ("A1", "T1", "I4"))
        self.assertIsNone(four.handler)
        eight = self.entry("8")
        self.assertEqual(eight.handler, "RefundOrder")
        self.assertEqual(eight.since, ())

    def test_cells_keep_table_order(self):
        cells = self.core.cells
        self.assertEqual([x.id for x in cells[("Draft", "Submit")]], ["1", "2"])
        self.assertEqual([x.id for x in cells[("Paid", "Cancel")]], ["8"])
        self.assertEqual([x.id for x in cells[("Cancelled", "PaymentApproved")]], ["11"])
        self.assertNotIn(("Draft", "RefundSubmitted"), cells)

    def test_entries_compare_by_content(self):
        # 펼친 꼴은 내용으로 견준다. Model 이 변이끼리 걸음을 나눠 쓰는 열쇠가 이것에 기댄다
        again = core.expand(self.feat, self.vocab)
        self.assertEqual(again.entries, self.core.entries)
        self.assertEqual(repr(again.entries), repr(self.core.entries))


class OldGrammarExpansion(unittest.TestCase):
    """옛 문법에서 이어 온 꼴들. C-37 사부터 새 꼴로 적는다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        conformance.copy_prototype(self.dir)

    def edit(self, name, old, new):
        path = os.path.join(self.dir, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new, 1))

    def test_per_line_without_list_field_fails_only_when_the_row_runs(self):
        # 목록 필드가 없는 대상의 줄을 돌면(옛 꼴의 per line, 새 꼴의 for every line in order.lines) 그 행이 실행될 때
        # 오류다(지금과 같다). 펼칠 때는 멈추지 않고, 목록을 읽지 않는 행은 그대로 돈다
        vocab, feat, world = load("place_order.goethe", self.dir)
        lines = vocab.entities["Order"]
        lines.fields = [f for f in lines.fields if f[0] != "lines"]
        c = core.expand(feat, vocab)
        self.assertEqual(c.transitions[0].emits[0].foreach,
                         ("line", ("pathcoll", ("field", ("var", "order"), "lines"))))
        m = Model(vocab, feat, world)
        st = m.initial()
        self.assertEqual(safe_step(m, st, "Cancel", "o1").row, "3")
        with self.assertRaises(syntax.GoetheError):
            safe_step(m, st, "Submit", "o1")

    def test_expansion_does_not_stop_on_names_closure_reports(self):
        # 어휘에 없는 상태나 받지 않는 사건은 닫힘 검사가 보고한다. 펼치는 단계는 그대로 펼친다. 새 꼴의 in 칸의 모르는
        # 상태는 1단계의 사부터 읽을 때의 오류라(PR #180 남은 질문 31, 결정 224) 읽은 뒤의 행을 고쳐 본다
        vocab, feat, world = load("place_order.goethe", self.dir)
        row = next(r for r in feat.rows if r["id"] == "3")
        self.assertEqual(row["in"], ["Draft"])
        row["in"] = ["Drafted"]
        c = core.expand(feat, vocab)
        self.assertIn(("Drafted", "Cancel"), c.cells)
        codes = [p["code"] for p in closure(feat, vocab)]
        self.assertIn("unknown-state", codes)
        self.assertIn("empty-cell", codes)


def case_features(case_dir, work):
    """적합성 사례 하나의 폴더를 실행기처럼 꾸미고, 그 명령이 읽는 기능 파일마다 (기능 경로, 범위 경로 또는 None)."""
    conformance.copy_prototype(work)
    problems = conformance.place_inputs(case_dir, GOETHE_LANG, work)
    if problems:
        raise AssertionError(problems)
    (cmd,) = conformance.command_lines(os.path.join(case_dir, "cmd"))
    words = shlex.split(cmd)
    world = words[words.index("--world") + 1] if "--world" in words else None
    return [(os.path.join(work, w), os.path.join(work, world) if world else None)
            for w in words[1:] if w.endswith(".goethe")]


class EveryConformanceCaseExpands(unittest.TestCase):
    """적합성 사례가 읽는 기능 파일마다 펼친 꼴의 항목과 칸이 표면의 행과 칸과 같다.

    사례의 출력이 같다는 것은 적합성 묶음이 본다. 여기서는 그 출력이 펼친 꼴에서 나왔다는 것의 바탕을 본다."""

    def test_every_feature_the_cases_read(self):
        seen = 0
        for case_dir in conformance.find_cases(os.path.join(HERE, "conformance")):
            work = tempfile.mkdtemp(prefix="goethe-c37-")
            try:
                for path, world in case_features(case_dir, work):
                    try:
                        vocab, feat, _ = syntax.load(path, world)
                    except syntax.GoetheError:   # 읽을 때의 오류를 기대하는 사례
                        continue
                    with self.subTest(case=os.path.basename(case_dir), feature=os.path.basename(path)):
                        self.same_cells(feat, vocab)
                        seen += 1
            finally:
                shutil.rmtree(work, True)
        self.assertGreater(seen, 150)

    def same_cells(self, feat, vocab):
        c = core.expand(feat, vocab)
        bare = copy.deepcopy(feat)      # check_rows 의 binds 가 없는 새 꼴의 행도 같은 묶음으로 펼친다(core.expand_new)
        for r in bare.rows:
            r.pop("binds", None)
        self.assertEqual(core.expand(bare, vocab).entries, c.entries)
        self.assertEqual([x.id for x in c.entries], [r["id"] for r in feat.rows])
        surface = {}
        for r in feat.rows:
            for s in r["in"]:
                for e in r["on"]:
                    surface.setdefault((s, e), []).append(r["id"])
        self.assertEqual({k: [x.id for x in v] for k, v in c.cells.items()}, surface)
        for t in c.transitions:
            row = feat.rows[c.entries.index(t)]
            new = t.form == 2       # 새 꼴의 행(C-37 라): 내보냄은 sends 에 있고, does 칸의 갱신은 via 가 없다
            self.assertEqual(len(t.emits), len(row["sends"] if new else row["emits"]))
            self.assertEqual(len([u for u in t.updates if u.via is None]), len(row["does"]) if new else 0)
            for u in t.updates:
                if u.via is not None:
                    self.assertIs(vocab.events[t.emits[u.via].event]["effect"]["amount"], u.amount)


class JudgedOnTheCoreForm(unittest.TestCase):
    """판정이 표면의 행이 아니라 펼친 꼴을 읽는다."""

    def test_model_runs_on_the_expansion(self):
        vocab, feat, world = load("place_order.goethe")
        before = explore(Model(vocab, feat, world), 20000)
        m = Model(vocab, feat, world)
        self.assertEqual(m.core.entries, core.expand(feat, vocab).entries)
        feat.rows = []     # 모델을 만든 뒤에는 표면의 행을 읽지 않는다
        after = explore(m, 20000)
        self.assertEqual(after["states"], before["states"])
        self.assertEqual(after["edges"], before["edges"])
        self.assertEqual(sorted(after["reached"]), sorted(before["reached"]))
        self.assertEqual(exploration_problems(m, after), [])

    def test_step_follows_the_update_bundle(self):
        vocab, feat, world = load("place_order.goethe")
        m = Model(vocab, feat, world)
        st = m.initial()
        r = safe_step(m, st, "Submit", "o1")
        self.assertEqual((r.kind, r.row), ("transition", "1"))
        self.assertEqual(r.em, [("StockReserved", "o1", "A", 2), ("StockReserved", "o1", "B", 1),
                                ("PaymentRequested", "o1")])
        self.assertEqual(m.observe(r.st)[1]["Stock.reserved"], {"A": 2, "B": 1})
        # 갱신 묶음을 바꾼 펼친 꼴로 모델을 돌리면 걸음이 그것을 따른다
        t = m.core.transitions[0]
        (u,) = t.updates
        m.core.replace(t, t._replace(updates=(u._replace(op="-"),)))
        r2 = safe_step(m, st, "Submit", "o1")
        self.assertEqual(r2.kind, "wd")   # 예약 수가 0 아래로 내려간다

    def test_closure_reads_the_expansion(self):
        vocab, feat, world = load("place_order.goethe")
        self.assertEqual(closure(feat, vocab), [])
        c = core.expand(feat, vocab)
        eleven = [x for x in c.entries if x.id == "11"][0]
        c.replace(eleven, eleven._replace(cond=eleven.cond._replace(states=("Paid",))))
        codes = [p["code"] for p in closure(feat, vocab, c)]
        self.assertIn("empty-cell", codes)    # Cancelled × PaymentApproved 가 비었다
        self.assertIn("overlap", codes)       # Paid × PaymentApproved 에 끝과 전이가 함께 있다

    def test_vacuous_rows_come_from_the_expansion(self):
        vocab, feat, world = load("place_order.goethe")
        m = Model(vocab, feat, world)
        rep = explore(m, 20000)
        rep["reached"].pop("9")
        feat.rows = []     # 표면의 행을 지워도 읽지 않은 행을 펼친 꼴에서 찾는다
        self.assertEqual([(p["code"], p["location"]["row"]) for p in exploration_problems(m, rep)], [("vacuous", "9")])
        # 펼친 꼴에서 9행을 빼면 읽지 않은 행으로 보이지 않는다
        nine = [t for t in m.core.transitions if t.id == "9"][0]
        m.core.entries.remove(nine)
        m.core._index()
        self.assertEqual(exploration_problems(m, rep), [])


class SimultaneousUpdates(unittest.TestCase):
    """갱신 묶음의 새 값은 모두 이전 상태로 셈한다(8절 "한 행의 식은 모두 이전 값을 읽습니다")."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c37-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        conformance.copy_prototype(self.dir)

    def edit(self, name, old, new):
        path = os.path.join(self.dir, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new, 1))

    def test_effect_amount_reads_the_value_before_the_event(self):
        # o1 의 두 줄(A x 2, B x 1)마다의 효과가 재고 A 의 예약 수를 읽는다. 앞 줄의 효과가 A 에 더한 값이 아니라
        # 사건 전의 값(0)을 읽으므로 B 는 1 + 0 이다(차례대로 고친 값을 읽는다면 1 + 2 = 3 이었을 것이다)
        # (C-37 사: 정의는 이름 붙은 인자로 부르고, 지운 orders_of 대신 line_fits 앞에 정의를 넣는다)
        self.edit("commerce.goethe", "effect: stock of line.sku reserved increases by line.quantity",
                  "effect: stock of line.sku reserved increases by line.quantity + reserved_of(stock: stock of A)")
        self.edit("commerce.goethe", "define line_fits(stock, line)",
                  "define reserved_of(stock) : Count\n  is stock.reserved\n\ndefine line_fits(stock, line)")
        vocab, feat, world = load("place_order.goethe", self.dir)
        m = Model(vocab, feat, world)
        r = safe_step(m, m.initial(), "Submit", "o1")
        self.assertEqual(r.kind, "transition", r)
        self.assertEqual(m.observe(r.st)[1]["Stock.reserved"], {"A": 2, "B": 1})

if __name__ == "__main__":
    unittest.main()
