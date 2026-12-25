# -*- coding: utf-8 -*-
"""C-62 의 시험. 검사 도구의 수리다: 탐색이 같은 식을 상태마다 다시 셈하지 않는 것, 최상위 README.md 의 주문 접수 표.

  cd goethe-lang
  python3 -m unittest tests.test_c62_check_tools

빨라진 것은 시간이 아니라 셈의 횟수로 본다(기계의 빠르기에 기대지 않게). 판정과 출력이 그대로인 것은 적합성 묶음 전체가
함께 지킨다. site/ 일치 검사의 시간 제한(결정 324)은 tests/test_c57_review_fixes.py 의 CheckTimeTest 와
scripts/test_check.py 가, 묶음 PR 검사의 모드는 tools/test_changes.py 의 BundlePrTest 가 본다.
"""
import copy
import os
import re
import unittest
from collections import Counter, deque
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import Copy, read

from goethe_lang import explore as explore_mod  # noqa: E402
from goethe_lang import model as model_mod  # noqa: E402
from goethe_lang import questions as questions_mod  # noqa: E402
from goethe_lang.errors import WDViolation  # noqa: E402
from goethe_lang.model import Model, View, ev, safe_step, state_reads  # noqa: E402
from goethe_lang.syntax import load  # noqa: E402

ROOT = conformance.GOETHE_LANG
REPO = os.path.dirname(ROOT)
PROTO = conformance.PROTOTYPE
FIX = os.path.join(ROOT, "tests", "fixtures")
EXAMPLES = os.path.join(ROOT, "docs", "proposals", "goethe-2-examples")
# 상태, 바뀌는 필드, 횟수를 읽는 식이 섞인 기능들(기능, 범위). 마지막은 상태 없는 기능(reactions)이다
STATEMENTS = [(os.path.join(PROTO, "place_order.goethe"), None),
              (os.path.join(PROTO, "lend_book.goethe"), os.path.join(PROTO, "library.world")),
              (os.path.join(EXAMPLES, "power", "charge.goethe"), os.path.join(EXAMPLES, "power", "power.world")),
              (os.path.join(EXAMPLES, "umbrella", "borrow_umbrella.goethe"),
               os.path.join(EXAMPLES, "umbrella", "umbrella.world")),
              (os.path.join(EXAMPLES, "bottle", "take_back.goethe"), os.path.join(EXAMPLES, "bottle", "bottle.world"))]


def parts(path, world=None):
    """기능 파일의 (어휘, 기능, 범위). Model 에 그대로 넘긴다."""
    vocab, feat, scope = load(path, world)
    return vocab, feat, scope


def walk_all(model, limit=400):
    """model 의 탐색이 닿는 상태들. 앞에서부터 limit 개."""
    return explore_mod.explore(model, 5000)["order"][:limit]


def outcome(f):
    try:
        return "value", f()
    except WDViolation as w:
        return "wd", str(w)


class SharedTruthTest(unittest.TestCase):
    """탐색이 모은 참거짓은 그 상태에서 바로 셈한 것과 같다."""

    def test_same_as_evaluating_every_time(self):
        for path, world in STATEMENTS:
            with self.subTest(path=os.path.basename(path)):
                vocab, feat, scope = parts(path, world)
                model = Model(vocab, feat, scope)
                states = walk_all(model)
                self.assertGreater(len(states), 1)
                self.assertTrue(model.own_memo)
                exprs = [(i["expr"], None) for i in feat.invariants] + [(w["expr"], w["var"]) for w in feat.within]
                exprs += [(r["guard"], model.subj_var) for r in feat.rows if r["guard"] is not None
                          and not model.reads]      # 받은 값을 읽는 조건은 인자가 있어야 셈한다
                self.assertTrue(exprs)
                seen = Counter()
                for st in states:
                    for expr, var in exprs:
                        for o in model.order_ids if var else [None]:
                            env = {var: model.ref(o)} if var else {}
                            want = outcome(lambda: bool(ev(expr, env, View(model, st))))
                            self.assertEqual(outcome(lambda: model.truth(expr, var, o, st)), want)
                            seen[want] += 1
                self.assertIn(("value", True), seen)

    def test_an_expression_reads_only_what_it_names(self):
        vocab, feat, scope = parts(*STATEMENTS[0])
        model = Model(vocab, feat, scope)
        by = {i["id"]: i["expr"] for i in feat.invariants}

        def reads(iid):
            return state_reads(by[iid], vocab, model.state_field)
        self.assertEqual(reads("I1"), (False, {"reserved", "on_hand"}, set()))
        self.assertTrue(reads("I2")[0])                                          # orders in AwaitingPayment, Paid
        self.assertEqual(reads("I3"), (False, set(), {"PaymentRequested"}))
        self.assertEqual(reads("I4"), (True, set(), {"PaymentRequested"}))       # orders in Draft
        # 어휘의 정의를 부르면 그 본문이 읽는 것도 든다. 6행의 조건은 재고의 reserved 를 본다
        six = [r["guard"] for r in feat.rows if r["id"] == "6"][0]
        self.assertIn("reserved", state_reads(six, vocab, model.state_field)[1])
        self.assertIn("reserved", {f for _, _, f in model.dyn})
        # 읽는 부분이 달라야 열쇠가 다르다
        a = model.initial()
        b = safe_step(model, a, "Submit", "o1").st
        c = safe_step(model, a, "Cancel", "o1").st
        self.assertEqual(model.reader(by["I1"])(a), model.reader(by["I1"])(c))   # 취소는 재고를 바꾸지 않는다
        self.assertNotEqual(model.reader(by["I1"])(a), model.reader(by["I1"])(b))
        self.assertNotEqual(model.reader(by["I2"])(a), model.reader(by["I2"])(c))
        self.assertNotEqual(model.reader(by["I3"])(a), model.reader(by["I3"])(b))
        self.assertIsNone(model.reader(by["I6"])(b))                             # 목록의 길이는 범위의 것이다

    def test_an_unknown_node_reads_the_whole_state(self):
        """줄 모르는 노드가 든 식은 상태 전체를 열쇠로 쓴다. 노드를 더하고 STATE_NODES 에 넣기를 잊어도 판정이 틀리지 않는다."""
        vocab, feat, scope = parts(*STATEMENTS[0])
        model = Model(vocab, feat, scope)
        expr = ("not", ("a-new-node", ("num", 1)))
        self.assertIsNone(state_reads(expr, vocab, model.state_field))
        st = model.initial()
        self.assertIs(model.reader(expr)(st), st)

    def test_a_value_that_is_not_defined_is_raised_every_time(self):
        """값이 정해지지 않는 식은 모은 뒤에도 부를 때마다 같은 글의 오류를 낸다."""
        vocab, feat, scope = parts(*STATEMENTS[0])
        for memo in (None, {}):
            model = Model(vocab, feat, scope, memo=memo)
            expr = ("cmp", "at least", ("rem", ("num", 1), ("num", 0)), ("num", 0))
            got = [outcome(lambda: model.truth(expr, None, None, model.initial())) for _ in range(3)]
            self.assertEqual(got[0][0], "wd")
            self.assertEqual(got, [got[0]] * 3)

    def test_copies_that_must_not_share(self):
        """횟수를 상한 없이 세는 사본과, 식이 읽은 횟수를 적는 사본은 참거짓을 모으지 않는다."""
        vocab, feat, scope = parts(*STATEMENTS[0])
        model = Model(vocab, feat, scope)
        self.assertIsNone(model.uncapped().own_memo)
        rec = explore_mod.recording(model)
        self.assertIsNone(rec.own_memo)
        three = [i["expr"] for i in feat.invariants if i["id"] == "I3"][0]
        for _ in range(2):          # 두 번째에도 읽은 횟수가 적힌다
            rec.seen = []
            rec.truth(three, None, None, model.initial())
            self.assertEqual([e for e, _ in rec.seen], ["PaymentRequested"] * len(model.order_ids))
        self.assertEqual(model.own_memo, {})


class ExploreCostTest(unittest.TestCase):
    """탐색이 되풀이하던 셈이 없다. PR #213 의 넘길 것 8: 주문 6개 범위의 check 가 브라우저에서 30초에 걸렸다."""

    def explored(self):
        vocab, feat, scope = parts(*STATEMENTS[0])
        model = Model(vocab, feat, scope)
        tops, paths = Counter(), []
        names = {id(i["expr"]): i["id"] for i in feat.invariants}
        real_ev, real_rel = model_mod.ev, model_mod.rel

        def counted(e, env, v):
            if id(e) in names:
                tops[names[id(e)]] += 1
            return real_ev(e, env, v)

        def rel(path):
            paths.append(path)
            return real_rel(path)
        with mock.patch.object(model_mod, "ev", counted), mock.patch.object(model_mod, "rel", rel):
            rep = explore_mod.explore(model, 5000)
        return rep, tops, paths

    def test_statements_that_do_not_read_the_state_are_evaluated_once(self):
        rep, tops, paths = self.explored()
        self.assertEqual(rep["states"], 1232)
        for iid in ("I6", "I7", "I8", "I9", "I10"):     # 어휘의 'at least 1 item, unique by sku' 를 옮긴 불변식(C-37 사)
            self.assertEqual(tops[iid], 1, iid)
        for iid in ("I1", "I2", "I3", "I4", "I5"):      # 읽는 부분이 같은 상태끼리 나눠 쓴다
            self.assertLess(tops[iid], rep["states"], iid)
        self.assertEqual(paths, [])     # 오류의 자리(파일의 경로)는 오류일 때만 짓는다


def distinguish_plainly(m1, m2, max_states=5000):
    """두 진술의 구별(questions.distinguish)을 줄이지 않고 적은 것. 걸음마다 값의 조합을 다시 짓고 관찰의 사전을 견준다."""
    start = (m1.initial(), m2.initial())
    seen, q, found = {start}, deque([start]), {}
    while q:
        a, b = q.popleft()
        for o in m1.order_ids:
            for e in m1.f.received:
                for args in questions_mod.both_inputs(m1, m2, e):
                    r1, r2 = safe_step(m1, a, e, o, m1.own(e, args)), safe_step(m2, b, e, o, m2.own(e, args))
                    if r1.kind == "handled" and r2.kind == "handled":
                        continue
                    if not (r1.kind == r2.kind and Counter(r1.em) == Counter(r2.em)
                            and m1.observe(r1.st) == m2.observe(r2.st)):
                        which = tuple(r.info if r.kind == "broken" else None for r in (r1, r2))
                        found.setdefault((r1.row, r2.row, r1.kind, r2.kind, which), (a, b, r1, r2, o))
                        continue
                    nxt = (r1.st, r2.st)
                    if m1.beyond(r1.st) or m2.beyond(r2.st) or nxt in seen:
                        continue
                    seen.add(nxt)
                    q.append(nxt)
    return list(found.values())


class DistinguishTest(unittest.TestCase):
    """두 진술의 구별도 결과가 그대로다. 관찰하는 자리가 같은 짝과 다른 짝을 다 본다."""

    def compare(self, m1, m2):
        want = distinguish_plainly(m1, m2)
        got = questions_mod.distinguish(m1, m2, collect_all=True, max_states=5000)
        self.assertEqual([h[1:] for h in got], want)
        first = questions_mod.distinguish(m1, m2, max_states=5000)
        self.assertEqual(first and first[1:], want[0] if want else None)
        return want

    def test_same_places(self):
        vocab, feat, scope = parts(*STATEMENTS[0])
        _, v2, _ = parts(os.path.join(PROTO, "place_order_v2.goethe"))
        base = Model(vocab, feat, scope)
        self.assertTrue(self.compare(base, Model(vocab, v2, scope, extra_tracked=base.tracked)))
        self.assertEqual(self.compare(base, Model(vocab, feat, scope)), [])

    def test_different_places(self):
        """바뀌는 필드의 자리가 다르면 한쪽에 없는 필드를 처음 값으로 채워 견준다(C-63, 평가 반복 17바퀴의 오류 2). C-62 에서는
        예전처럼 관찰의 열쇠가 다르다는 것만으로 모든 걸음을 차이로 보았다."""
        vocab, feat, scope = parts(*STATEMENTS[0])
        wide = copy.copy(vocab)
        wide.dynamic = [("Stock", "on_hand")] + vocab.dynamic      # 아무도 바꾸지 않는 필드를 한쪽에만 둔다
        m1, m2 = Model(vocab, feat, scope), Model(wide, feat, scope)
        self.assertNotEqual(m1.dyn, m2.dyn)
        self.assertEqual(questions_mod.distinguish(m1, m2, collect_all=True, max_states=5000), [])
        self.assertEqual(questions_mod.distinguish(m2, m1, collect_all=True, max_states=5000), [])

    def test_inputs_are_listed_once_per_event(self):
        vocab, feat, scope = parts(*STATEMENTS[0])
        with mock.patch.object(questions_mod, "both_inputs", side_effect=questions_mod.both_inputs) as listed:
            self.assertIsNone(questions_mod.distinguish(Model(vocab, feat, scope), Model(vocab, feat, scope)))
        self.assertEqual(listed.call_count, len(feat.received))


class RootReadmeTest(unittest.TestCase):
    """최상위 README.md 가 보이는 주문 접수의 표는 지금 검사기가 읽는 꼴이다(PR #210, #211 의 넘길 것)."""

    @staticmethod
    def rows(text):
        found = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in text.splitlines()
                 if re.match(r"  \| (#|\d+) ", ln)]
        return {r[0]: r for r in found}

    def test_the_rows_are_the_ones_in_the_prototype(self):
        shown = self.rows(read(os.path.join(REPO, "README.md")))
        real = self.rows(read(os.path.join(PROTO, "place_order.goethe")))
        self.assertEqual(sorted(shown), ["#", "1", "10", "11", "2", "6"])
        for rid, row in shown.items():
            self.assertEqual(row, real[rid], rid)

    def test_the_columns_line_up(self):
        text = read(os.path.join(REPO, "README.md"))
        wide = [ln for ln in text.splitlines() if re.match(r"  \| (#|1|2|6|11) ", ln)]
        self.assertEqual(len(wide), 5)
        self.assertEqual(len({tuple(i for i, ch in enumerate(ln) if ch == "|") for ln in wide}), 1)

    def test_the_checker_reads_them(self):
        """README 의 행으로 갈아 끼운 진술의 출력이 원래 진술의 출력과 같다. 맨 부름으로 되돌리면 읽지 못한다."""
        shown = {re.match(r"  \| (\d+) ", ln).group(1): ln for ln in read(os.path.join(REPO, "README.md")).splitlines()
                 if re.match(r"  \| \d+ ", ln)}
        c = Copy(self, ["place_order.goethe", "commerce.goethe", "small.world"], PROTO)
        path = os.path.join(c.dir, "place_order.goethe")
        before = c.run("check", "place_order.goethe")
        lines = read(path).split("\n")
        for i, ln in enumerate(lines):
            m = re.match(r"  \| (\d+) ", ln)
            if m and m.group(1) in shown:
                lines[i] = shown[m.group(1)]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        after = c.run("check", "place_order.goethe")
        self.assertEqual((before["exit"], after["exit"]), (0, 0))
        self.assertEqual(after["diagnostics"], before["diagnostics"])
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines).replace("all_lines_reserved(order: order) equals yes", "all_lines_reserved(order: order)"))
        self.assertEqual(c.run("check", "place_order.goethe")["exit"], 2)


if __name__ == "__main__":
    unittest.main()
