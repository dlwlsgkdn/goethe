# -*- coding: utf-8 -*-
"""2단계의 마. 판별 질문과 도구가 함수, 결정표, 갈래가 셋 이상인 표를 다룬다(C-54 마, 제안 문서 17.3).

  cd goethe-lang
  python3 -m unittest tests.test_c54_tools

출력째로 지키는 것은 적합성 사례 c54-* 이고(tests/README.md 의 "2단계의 마"), 여기서는 그 뒤의 셈이 맞는지를 무차별로 본 답과
견준다.
- 경계를 옮긴 변이: 이웃한 갈래를 함께 옮긴 조건들은 다시 정확히 한 갈래씩이고, 갈래가 바뀐 값은 경계의 값 하나뿐이다
- 선언된 전체에서 본 겹침과 빈틈: 타입의 값을 모두 넣어 본 답과 같다
- 구현 대조: 거절, 예·아니오, 다른 타입의 답, 찍은 글, 프로세스의 끝
- 단위의 diff 와 짝인 impossible 의 diff, 단위 사이의 since, 거절 갈래의 입력 수, 펼친 꼴의 차례
- 한쪽에 섞인 횟수와 필드의 주의: 실제 횟수로 거짓일 수 있을 때만 낸다
포매터는 tests/test_c54_format.py 에 있다.
"""
import itertools
import os
import random
import re
import shutil
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c54_function import EXAMPLES, fixture

from goethe_lang import boundary, whole  # noqa: E402
from goethe_lang.errors import WDViolation  # noqa: E402
from goethe_lang.expand import filled  # noqa: E402
from goethe_lang.function import declared, load  # noqa: E402
from goethe_lang.lint import count_mixed, load as load_feature, polarity  # noqa: E402
from goethe_lang.syntax import parse_expr  # noqa: E402

POOL = ("pool.goethe", "pool.world")
VOCAB = """vocabulary Line                               owner: human  grammar: 2
type Small is integer unit, between 0 and 12 inclusive
type Tens  is integer unit, between 0 and 60 inclusive, step 10
type Few   is integer unit, one of 3, 7
type Kind  is one of A, B, C

entity Box
  n : Small (changes)
"""
HEAD = "function {name}({params}) : {result}     uses {vocab}  grammar: 2\nunapproved\n\nrequires\n  {requires}\ngives\n"


SHOP = """feature Shop                                  uses Pool  grammar: 2
unapproved

assumes
  none

observes
  received : Pay
  emitted  : Waved
  state    : Desk.paid

reactions Desk
  | # | on  | when     | does                    | emits   |
  | 1 | Pay | {first}  | nothing                 | Waved() |
  | 2 | Pay | {second} | desk.paid becomes {does} | Waved() |
  requires checked

always
  I1  for every desk in desks: desk.paid at most 60
      requires checked

within
  none

delegated
  none

outside
  none
"""


def codes(res):
    return [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]


def tools(test, *names):
    return fixture(test, "tools", POOL + names)


def pool(c, *argv):
    return c.run(*argv, "--world", c.path("pool.world"))


def line(test):
    """수직선 위의 갈래를 시험하는 작은 어휘."""
    c = Copy(test)
    c.write("line.goethe", VOCAB)
    c.write("line.world", "world line\nvalues Small: 0, 4, 5, 12\nvalues Tens: 0, 60\nvalues Few: 3, 7\nbox b1: n 0\n")
    return c


class Whole:
    """어휘 Line 의 함수 하나를 읽어 두고, 입력의 선언된 전체를 무차별로 도는 도우미."""

    def __init__(self, c, params="n: Small, k: Kind"):
        c.write("probe.goethe", HEAD.format(name="Probe", params=params, result="Small", vocab="Line", requires="none") +
                "  0\nalways\n  none\n")
        self.f, _ = load(c.path("probe.goethe"), c.path("line.world"))
        self.v = self.f.vocab
        self.inputs = [dict(zip(self.f.params, x)) for x in
                       itertools.product(*(declared(self.f.ptypes[p], self.v) for p in self.f.params))]

    def cond(self, text):
        return parse_expr(text, self.v.enums, names=self.v.names, grammar=2, cond=True, bound=tuple(self.f.params))

    def matched(self, conds, env):
        return [i for i, e in enumerate(conds) if self.f.ev(e, env)]


class BoundaryTest(unittest.TestCase):
    """boundary.moved. 비교 하나만 바꾼 갈래는 늘 빈틈이나 겹침이라 이웃한 갈래를 함께 옮긴다."""

    def check(self, w, conds, at_most):
        """조건들 conds 는 정확히 한 갈래씩이다. 경계마다 옮긴 조건들도 그렇고, 갈래가 바뀐 n 의 값은 at_most 개뿐이다."""
        conds, env = [w.cond(t) for t in conds], w.f.env()
        before = [w.matched(conds, x) for x in w.inputs]
        self.assertTrue(all(len(m) == 1 for m in before))
        seen = 0
        for i, c in enumerate(conds):
            for s in boundary.spots(c):
                new = boundary.moved(conds, i, s, env, w.v)
                after = [w.matched(new, x) for x in w.inputs]
                self.assertTrue(all(len(m) == 1 for m in after), (i, boundary.said(s)))
                moved = {x["n"] for x, a, b in zip(w.inputs, before, after) if a != b}
                self.assertEqual(len(moved), at_most, (i, boundary.said(s), moved))
                # 바뀐 값은 경계의 바로 옆이다
                low, high = boundary.sides(s, env, w.v)
                self.assertLessEqual(moved, {low, high})
                seen += 1
        return seen

    def test_two_three_four_branches(self):
        w = Whole(line(self))
        self.assertEqual(self.check(w, ("n less than 5", "n at least 5"), 1), 2)
        self.assertEqual(self.check(w, ("n at most 4", "n between 5 and 8 inclusive", "n more than 8"), 1), 4)
        self.assertEqual(self.check(w, ("n less than 3", "(n at least 3) and (n less than 6)", "n between 6 and 9 inclusive",
                                        "n at least 10"), 1), 6)
        self.assertEqual(self.check(w, ("5 more than n", "5 at most n"), 1), 2)

    def test_two_inputs(self):
        """다른 입력도 보는 갈래. 경계는 그 갈래가 맞던 곳에서만 옮겨진다."""
        w = Whole(line(self))
        self.assertEqual(self.check(w, ("(k equals A) and (n less than 5)", "(k equals A) and (n at least 5)",
                                        "k is one of B, C"), 1), 2)
        self.assertEqual(self.check(w, ("(k equals A) and (n less than 5)", "(k equals A) and (n at least 5)",
                                        "(k is one of B, C) and (n at most 7)", "(k is one of B, C) and (n more than 7)"), 1), 4)
        # 이웃이 not 으로 적혀도 옮겨진다
        self.assertEqual(self.check(w, ("n less than 5", "not (n less than 5)"), 1), 2)

    def test_steps(self):
        """눈금이 10 인 타입의 경계는 눈금 하나만큼 옮겨진다."""
        w = Whole(line(self), "n: Tens")
        self.assertEqual(self.check(w, ("n less than 30", "n at least 30"), 1), 2)
        env, spot = w.f.env(), boundary.spots(w.cond("n less than 30"))[0]
        self.assertEqual(boundary.sides(spot, env, w.v), (20, 30))
        self.assertEqual(boundary.sides(boundary.spots(w.cond("n at most 30"))[0], env, w.v), (30, 40))
        self.assertEqual(boundary.sides(boundary.spots(w.cond("n at most 35"))[0], env, w.v), (30, 40))
        self.assertEqual(boundary.sides(boundary.spots(w.cond("n at least 0"))[0], env, w.v), (None, 0))
        self.assertEqual(boundary.sides(boundary.spots(w.cond("n at most 60"))[0], env, w.v), (60, None))

    def test_no_edge_in_equality(self):
        w = Whole(line(self))
        for text in ("n equals 3", "n is one of 1, 2", "k equals A", "n is not 3"):
            self.assertEqual(boundary.spots(w.cond(text)), [])


    def test_the_neighbour_writes_the_same_boundary_otherwise(self):
        """이웃이 같은 경계를 다른 식으로 적어도(m 과 m + 1, a + b 와 b + a, 옮긴 항) 함께 옮겨진다(두 번째 독립 검토)."""
        w = Whole(line(self), "n: Small, m: Small, k: Kind")
        env = w.f.env()
        for a, b, one in (("n at most m", "n at least (m + 1)", False), ("(n + m) less than 9", "(m + n) at least 9", True),
                          ("n less than (m + 2)", "(n - m) at least 2", True), ("(n + 2) less than 7", "n at least 5", True),
                          ("(n times 2) at most 9", "n more than 4", False), ("(n times m) less than 9", "9 at most (m times n)", True)):
            with self.subTest(a=a, b=b):
                conds = [w.cond(a), w.cond(b)]
                before = [w.matched(conds, x) for x in w.inputs]
                self.assertTrue(all(len(m) == 1 for m in before))
                got = boundary.groups(conds, [env] * 2, w.v)
                self.assertEqual(len(got), 1 if one else 2)
                for i, s, _ in got:
                    after = [w.matched(boundary.moved(conds, i, s, env, w.v), x) for x in w.inputs]
                    self.assertTrue(all(len(m) == 1 for m in after))
                    here = [x for x in w.inputs if w.f.ev(s.x, x) == w.f.ev(s.bound, x)]
                    self.assertEqual([x for x, p, q in zip(w.inputs, before, after) if p != q], here)

    def test_values_the_expression_can_have(self):
        """경계 건너편은 견주는 식이 실제로 가질 수 있는 값이다(두 번째 독립 검토): 눈금에 더한 수, 한 칸 건너의 차."""
        w = Whole(line(self), "n: Tens, m: Tens, s: Small")
        for text, want in (("(n + 5) at most 25", (25, 35)), ("(n + 5) less than 30", (25, 35)), ("n less than m", (-10, 0)),
                           ("(n - 5) at least (m + 5)", (-10, 0)), ("(n times 3) at most 100", (90, 120)), ("(60 - n) at least 60", (50, 60)),
                           ("(n + s) at least 13", (12, 13)), ("(n + s) more than 72", (72, None)), ("(n times s) less than 1", (0, 10))):
            with self.subTest(text=text):
                spot = boundary.spots(w.cond(text))[0]
                self.assertEqual(boundary.sides(spot, w.f.env(), w.v), want)

    def test_values_of_products(self):
        """곱, 나눗셈, 나머지, larger of 의 값도 눈금이 아니라 실제로 나오는 값이다(세 번째 독립 검토). 입력마다 그 식을 셈한 답과
        견준다."""
        w = Whole(line(self), "n: Small, m: Small, f: Few")
        env = w.f.env()
        for x in ("n times f", "n times n", "(n times f) - n", "n - (f times m)", "(m divided by f rounded down to 1) times 5",
                  "remainder of n by f", "remainder of n by m", "(larger of n and f) times 2", "(smaller of n and 5) + f",
                  "n - m", "(n - m) times f", "((n times f) + (n times m)) times 2"):
            for bound in (0, 5, 9, 14, 40, 61):
                for op in ("at least", "at most", "less than", "more than"):
                    e = w.cond(f"({x}) {op} {bound}")
                    spot = boundary.spots(e)[0]
                    seen = set()
                    for y in w.inputs:
                        try:
                            seen.add(w.f.ev(spot.x, y))
                        except WDViolation:
                            pass
                    low = op in ("at least", "less than")
                    want = (max((v for v in seen if v < bound or not low and v == bound), default=None),
                            min((v for v in seen if v > bound or low and v == bound), default=None))
                    self.assertEqual(boundary.sides(spot, env, w.v), want, (x, op, bound))

    def test_empty(self):
        """boundary.empty. 선언된 전체를 모두 넣어 본 답과 견준다. 있다고 할 수 있는 조건을 없다고 하지 않고, 두 입력을 견준 세
        갈래의 가운데가 빈 것은 안다(두 번째 독립 검토)."""
        w, r = Whole(line(self), "n: Small, m: Small, k: Kind"), random.Random(541)
        atoms = ("n less than m", "n equals m", "m more than n", "n at most 4", "n is one of 2, 3", "m between 3 and 8 inclusive",
                 "(n + 2) at least 7", "(n + m) more than 20", "k equals A", "k is not A", "k is one of B, C")

        def cond(n):
            if n == 1:
                return w.cond(r.choice(atoms))
            op = r.choice(("and", "and", "or", "not"))
            return ("not", cond(n - 1)) if op == "not" else (op, cond(1), cond(n - 1))
        types, found = (lambda x: w.f.ptypes.get(x[1])), {True: 0, False: 0}
        for _ in range(300):
            e = cond(r.randint(2, 5))
            got = boundary.empty(e, w.f.env(), w.v, types)
            if got:
                self.assertFalse(any(w.f.ev(e, x) for x in w.inputs), e)
            found[got] += 1
        self.assertGreater(min(found.values()), 25)
        for text, want in (("(n equals m) and (not (n at most m))", True), ("(n equals m) and (n at least m)", False),
                           ("(k equals A) and (k is one of B, C)", True), ("(n at least 5) and (n at most 4)", True),
                           ("(n at least 5) and (n at most 5)", False), ("(big(n: n)) and (big(n: n) equals yes)", False),
                           ("(big(n: n)) and (big(n: n) equals no)", True), ("(not big(n: n)) and (big(n: n) is not no)", True),
                           ("not (either (k equals A) or (k is one of B, C))", True)):
            self.assertEqual(boundary.empty(w.cond(text), w.f.env(), w.v, types), want, text)
        self.assertTrue(boundary.empty(w.cond("n equals m"), w.f.env(), w.v, types, w.cond("n less than m")))

    def test_random_trees(self):
        """두 갈래로 거듭 가른 조건들(결정표처럼 정확히 한 갈래)에서 어느 경계를 옮겨도 다시 정확히 한 갈래이고, 바뀐 입력은 모두
        견주는 식이 경계의 값인 것이다(독립 검토). 같은 변이로 묶은 것들(groups)은 입력마다 답이 같다."""
        w, r = Whole(line(self), "n: Small, m: Small, k: Kind"), random.Random(54)
        splits = [(f"n less than {a}", f"n at least {a}") for a in (3, 5, 9)] + [("n at most 4", "n more than 4")]
        splits += [("n less than m", "n at least m"), ("m more than n", "m at most n"), ("k equals A", "k is not A"),
                   ("n at most m", "n at least (m + 1)"), ("(n + 2) less than 7", "n at least 5"), ("n equals 6", "n is not 6"), ("n is one of 2, 3", "not (n is one of 2, 3)"), ("not (m at least 7)", "m at least 7"),
                   ("n between 3 and 8 inclusive", "not (n between 3 and 8 inclusive)")]

        def tree(depth):
            if not depth or r.random() < .2:
                return [()]
            a, b = r.choice(splits)
            return [(a,) + x for x in tree(depth - 1)] + [(b,) + x for x in tree(depth - 1)]
        moves = several = 0
        for _ in range(20):
            conds = [w.cond(" and ".join(f"({a})" for a in x)) for x in tree(3) if x]
            before = [w.matched(conds, x) for x in w.inputs]
            if len(conds) < 2:
                continue
            self.assertTrue(all(len(m) == 1 for m in before))
            for i, spot, same in boundary.groups(conds, [w.f.env()] * len(conds), w.v):
                tables = []
                for j, s in same:
                    new = boundary.moved(conds, j, s, w.f.env(), w.v)
                    tables.append([w.matched(new, x) for x in w.inputs])
                self.assertTrue(all(t == tables[0] for t in tables), (i, boundary.said(spot), conds))
                self.assertTrue(all(len(m) == 1 for m in tables[0]), (i, boundary.said(spot), conds))
                for x, a, b in zip(w.inputs, before, tables[0]):
                    if a != b:
                        self.assertEqual(w.f.ev(spot.x, x), w.f.ev(spot.bound, x))
                        moves += 1
                several += len(same) > 1
        self.assertGreater(moves, 500)
        self.assertGreater(several, 20)


class DeclaredWholeTest(unittest.TestCase):
    """whole.look. 리터럴의 양옆과 타입의 양 끝만 넣어 본 답이 선언된 전체를 모두 넣어 본 답과 같다."""

    ATOMS = ("n less than {a}", "n at least {a}", "n at most {a}", "n more than {a}", "n equals {a}", "n is not {a}",
             "n between {a} and {b} inclusive", "n is one of {a}, {b}", "k equals A", "k is one of A, B", "k is not C")

    def test_same_as_every_value(self):
        for params in ("n: Small, k: Kind", "n: Tens, k: Kind"):
            w, r = Whole(line(self), params), random.Random(7)
            top = 12 if "Small" in params else 60

            def atom():
                a, b = sorted(r.sample(range(0, top + 1), 2))
                return w.cond(r.choice(self.ATOMS).format(a=a, b=b))

            def cond(n):
                if n == 1:
                    return atom()
                op = r.choice(("and", "or", "not"))
                return ("not", cond(n - 1)) if op == "not" else (op, cond(1), cond(n - 1))
            found = {"gap": 0, "overlap": 0, "clean": 0}
            for _ in range(400):
                conds = [cond(r.randint(1, 3)) for _ in range(r.randint(1, 3))]
                if r.random() < .4:     # 남은 곳을 모두 맡는 갈래. 빈틈이 없는 쪽도 나오게 한다
                    rest = conds[0]
                    for c in conds[1:]:
                        rest = ("or", rest, c)
                    conds.append(("not", rest))
                given = cond(1) if r.random() < .3 else None
                got = whole.look(conds, lambda x: w.f.ptypes.get(x[1]), w.v, given)
                inputs = [x for x in w.inputs if given is None or w.f.ev(given, x)]
                hits = [len(w.matched(conds, x)) for x in inputs]
                self.assertEqual((got["gap"] is not None, got["overlap"] is not None), (0 in hits, any(h > 1 for h in hits)),
                                 (conds, given))
                for key, at in (("gap", got["gap"]), ("overlap", got["overlap"] and got["overlap"][0])):
                    if at:      # 보인 예가 참말이다
                        env = {"n": 0, "k": "A", **{x[1]: v for x, v in at}}
                        n = len(w.matched(conds, env))
                        self.assertTrue(n == 0 if key == "gap" else n > 1)
                        found[key] += 1
                found["clean"] += not got["gap"] and not got["overlap"]
            self.assertTrue(all(found.values()), found)

    def test_only_plain_comparisons(self):
        """리터럴이 아닌 것과 견주거나 셈이 있으면 보지 않는다(모른다고 할 뿐 맞다고 하지 않는다)."""
        w = Whole(line(self), "n: Small, m: Small")
        for text in ("n at least m", "(n + 1) at least 3", "either (n at least 3) or (n less than m)"):
            self.assertIsNone(whole.look([w.cond(text)], lambda x: w.f.ptypes.get(x[1]), w.v))
        # 열거인 두 입력을 견준 것도 이름과의 비교가 아니다(독립 검토)
        w = Whole(line(self), "k: Kind, j: Kind")
        conds = [w.cond("k equals j"), w.cond("(k is not j) and (k is one of A, B)")]
        self.assertIsNone(whole.look(conds, lambda x: w.f.ptypes.get(x[1]), w.v))

    def test_a_very_wide_type(self):
        """값의 수가 2의 63제곱을 넘는 타입에서도 멈추지 않는다(독립 검토)."""
        c = tools(self, "charge.goethe", "cut.goethe", "bill.goethe", "loose_bill.goethe")
        c.write("wide.goethe", "vocabulary Wide  owner: human  grammar: 2\n"
                "type Huge is integer unit, between 0 and 100000000000000000000 inclusive\ntype Bit is integer unit, between 0 and 1 "
                "inclusive\n")
        c.write("w.world", "world w\nvalues Huge: 0, 5\n")
        for gives in ("  when n less than 5: 0\n  when n at least 5: 1\n",
                      "  when n less than 5: 0\n  when n between 5 and 9 inclusive: 1\n"):
            c.write("f.goethe", HEAD.format(name="F", params="n: Huge", result="Bit", vocab="Wide", requires="none") + gives +
                    "always\n  none\n")
            res = c.run("audit", "f.goethe", "--world", c.path("w.world"))
            self.assertEqual(res["problems"], [])
            self.assertEqual(res["reliance"]["whole"]["gap"], "n 10" if "between" in gives else None)

    def test_fields_of_every_kind(self):
        """기능의 표에서 예·아니오와 열거 필드의 비교도 본다(독립 검토). 받은 값끼리 견준 것은 보지 않는다."""
        c = tools(self)
        c.write("pool.goethe", read(c.path("pool.goethe")).replace(
            "  paid : Won (changes)\n", "  paid : Won (changes)\n  vip : yes or no\n  level : Grade\n"))
        c.write("pool.world", "world few\nvalues Won: 0, 10\ndesk d1: paid 0, vip no, level Gold\n")
        for first, second, gap in (
                ("desk.vip equals yes", "(desk.vip equals no) and (total less than 20)", "desk.vip no, total 20"),
                ("desk.level equals Basic", "(desk.level equals Gold) and (total less than 20)", "desk.level Gold, total 20"),
                ("total equals desk.paid", "total is not desk.paid", None)):
            with self.subTest(first=first):
                c.write("shop.goethe", SHOP.format(first=first, second=second, does="0"))
                res = pool(c, "audit", "shop.goethe")
                got = [b["whole"]["gap"] for b in res["reliance"]["branches"] if b.get("whole")]
                self.assertEqual(got, [gap] if gap else [], res["errors"])


class ImplTest(unittest.TestCase):
    """test --impl. 접점은 진술과 같은 이름의 함수이고 거절은 사유와 같은 이름의 예외다."""

    def run_impl(self, unit, body, world="pool.world"):
        c = tools(self, "cut.goethe", "room.goethe")
        c.write("impl.py", body)
        return pool(c, "test", unit, "--impl", c.path("impl.py"))

    GOOD = "def Cut(total, grade):\n    {more}\n    return 10 if grade == 'Gold' and total >= 30 else 0\n"

    def test_pass_and_output(self):
        res = self.run_impl("cut.goethe", "print('올림')\n" + self.GOOD.format(more="print('넣음', total)"))
        self.assertEqual((res["exit"], res["mismatch"]), (0, None))
        self.assertEqual(res["impl_output"]["load"], "올림\n")
        self.assertEqual(res["impl_output"]["run"].count("넣음"), 12)

    def test_only_required_inputs(self):
        """requires 가 거짓인 입력은 넣지 않는다. Room 은 0 을 받지 않는다."""
        res = self.run_impl("room.goethe", "class Full(Exception):\n    pass\ndef Room(total):\n    assert total >= 9\n"
                            "    if total >= 30:\n        raise Full\n    return 0 if total < 10 else 60 - total\n")
        self.assertEqual(res["exit"], 0)

    def test_answers_of_another_kind(self):
        for value, shown in (("True", "True (수나 글이 아닌 객체)"), ("10 ** 5000", "아주 큰 정수(16610비트)"), ("'0'", '"0"'), ("None", "None (수나 글이 아닌 객체)"), ("0.0", "0.0"), ("[0]", "[0]")):
            with self.subTest(value=value):
                res = self.run_impl("cut.goethe", f"def Cut(total, grade):\n    return {value}\n")
                self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
                self.assertIn(shown, str(res["mismatch"]))

    def test_text_that_is_not_utf8(self):
        """짝 없는 대리 문자를 돌려주거나 찍거나 예외에 실은 구현도 어긋남으로 보고한다(두 번째 독립 검토)."""
        for body, exit_, shown in (("return '\\ud800'", 1, "\\ud800"), ("raise ValueError('\\ud800')", 1, "ValueError: \\ud800"),
                                   ("print('\\ud800'); return 10 if grade == 'Gold' and total >= 30 else 0", 0, "\\ud800")):
            with self.subTest(body=body):
                res = self.run_impl("cut.goethe", f"def Cut(total, grade):\n    {body}\n")
                self.assertEqual(res["exit"], exit_)
                self.assertIn(shown, res["mismatch"]["params"]["actual"] if exit_ else res["impl_output"]["run"])

    def test_closing_the_output(self):
        """구현이 sys.stdout 을 닫아도 답은 견준다. 프로세스가 끝난 것이 아니다(두 번째 독립 검토)."""
        res = self.run_impl("cut.goethe", "import sys\n" + self.GOOD.format(more="sys.stdout.close()"))
        self.assertEqual((res["exit"], res["mismatch"]), (0, None))

    def test_refusal_where_a_value_is_due(self):
        res = self.run_impl("room.goethe", "class Full(Exception):\n    pass\ndef Room(total):\n    raise Full\n")
        self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
        self.assertIn("refused Full", str(res["mismatch"]))

    def test_process_ends(self):
        """대조 중에 프로세스를 끝내는 구현. 어느 입력에서 끝났는지 하나씩 다시 넣어 찾는다."""
        res = self.run_impl("cut.goethe", "import os\n" + self.GOOD.format(more="if total == 29: os._exit(3)"))
        self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
        self.assertIn("29", str(res["mismatch"]))

    def test_refused_paths(self):
        c = tools(self, "cut.goethe", "late.goethe", "even.goethe", "sparse.world")
        c.write("impl.py", self.GOOD.format(more="pass"))
        c.write("impl.sh", "#!/bin/sh\n")
        for argv, want in (((("cut.goethe", "none.py"), "pool.world"), (2, ["file-not-found"])),
                           ((("cut.goethe", "impl.sh"), "pool.world"), (2, ["impl-load"])),
                           ((("late.goethe", "impl.py"), "sparse.world"), (1, ["spec-not-checked"]))):
            (unit, impl), world = argv
            with self.subTest(impl=impl, unit=unit):
                res = c.run("test", unit, "--impl", c.path(impl), "--world", c.path(world))
                self.assertEqual((res["exit"], codes(res)), want)

    def test_objects_that_look_like_the_name(self):
        """repr 가 열거 값의 이름과 같은 객체는 이름이 아니다(독립 검토). 이름인 글을 물려받은 객체는 이름이다."""
        c = line(self)
        c.write("pick.goethe", HEAD.format(name="Pick", params="n: Small", result="Kind", vocab="Line", requires="none") +
                "  A\nalways\n  none\n")
        body = "from enum import Enum\nclass K({base}):\n    A = 'A'\n    def __repr__(self): return self.name\n" \
               "def Pick(n):\n    return K.A\n"
        for base, want in (("Enum", 1), ("str, Enum", 0)):
            with self.subTest(base=base):
                c.write("impl.py", body.format(base=base))
                res = c.run("test", "pick.goethe", "--impl", c.path("impl.py"), "--world", c.path("line.world"))
                self.assertEqual(res["exit"], want, res["errors"])

    def test_every_refusal_is_told_by_its_name(self):
        """거절은 예외의 이름으로만 본다. 글을 내지 못하는 예외와 BaseException 을 물려받은 예외도 거절이다(독립 검토)."""
        room = "def Room(total):\n    if total >= 30: raise Full(total)\n    return 0 if total < 10 else 60 - total\n"
        for full in ("class Full(Exception):\n    def __str__(self): return self.args[0]\n", "class Full(BaseException): pass\n"):
            with self.subTest(full=full):
                self.assertEqual(self.run_impl("room.goethe", full + room)["exit"], 0)
        res = self.run_impl("room.goethe", "import sys\ndef Room(total):\n    sys.exit('Full')\n")
        self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
        self.assertIn("SystemExit", str(res["mismatch"]))

    def test_the_same_input_gives_the_same_answer(self):
        """함수는 상태가 없다(6절). 같은 프로세스에서 거꾸로 한 번 더 불러, 부른 차례에 따라 답이 달라지면 불일치다. 두 번째에 찍은
        글은 싣지 않는다."""
        res = self.run_impl("cut.goethe", "seen = set()\n" + self.GOOD.format(
            more="again = (total, grade) in seen; seen.add((total, grade)); print('hi')\n    if again: return 60"))
        self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
        self.assertIn("두 번째", str(res["mismatch"]))
        self.assertEqual(res["impl_output"]["run"].count("hi"), 12)

    def test_answered_inputs_are_compared(self):
        """범위가 열지 않은 예시의 입력도 견준다. 사람이 답한 것이기 때문이다."""
        c = tools(self, "room.goethe")
        c.write("room.goethe", read(c.path("room.goethe")) + "  E3  call: Room(total: 15)\n      expect: result equals 45\n")
        room = "class Full(Exception): pass\ndef Room(total):\n    if total == 15: return {odd}\n" \
               "    if total >= 30: raise Full()\n    return 0 if total < 10 else 60 - total\n"
        for odd, want in ((45, 0), (0, 1)):
            with self.subTest(odd=odd):
                c.write("impl.py", room.format(odd=odd))
                res = pool(c, "test", "room.goethe", "--impl", c.path("impl.py"))
                self.assertEqual(res["exit"], want, res["errors"])
                self.assertEqual(res.get("example_inputs"), 1 if want == 0 else None)

    def test_yes_no_results(self):
        """예·아니오는 그 이름으로 주고받는다(결정 193, 194). 참거짓을 돌려주면 다른 것이다."""
        c = line(self)
        c.write("big.goethe", HEAD.format(name="Big", params="n: Small", result="yes or no", vocab="Line", requires="none") +
                "  when n less than 5: no\n  when n at least 5: yes\nalways\n  none\n")
        c.write("names.py", "def Big(n):\n    return 'yes' if n >= 5 else 'no'\n")
        c.write("bools.py", "def Big(n):\n    return n >= 5\n")
        for impl, want in (("names.py", 0), ("bools.py", 1)):
            with self.subTest(impl=impl):
                res = c.run("test", "big.goethe", "--impl", c.path(impl), "--world", c.path("line.world"))
                self.assertEqual(res["exit"], want, res["errors"])


class QuestionsTest(unittest.TestCase):
    """questions 가 단위의 명제로 기각하는 변이와, 이음(either)의 변이."""

    def write(self, c, gives, always):
        c.write("f.goethe", HEAD.format(name="F", params="n: Small", result="Small", vocab="Line", requires="none") +
                gives + "always\n" + always)
        return c.run("questions", "f.goethe", "--world", c.path("line.world"))

    def test_claims_kill(self):
        """명제가 답한 경계는 묻지 않는다. 같은 진술에서 명제를 빼면 묻는다."""
        gives = "  when n less than 5: 0\n  when n at least 5: n\n"
        res = self.write(line(self), gives, "  I1  whenever n at least 5: result equals n\n      requires checked\n")
        self.assertEqual((res["exit"], [q["target"] for q in res["open"]]), (0, []))
        self.assertIn("I1", str(res["excluded"]))
        res = self.write(line(self), gives, "  none\n")
        self.assertEqual(len(res["open"]), 1)
        self.assertIn("갈래 1 의 조건 'n less than 5'", res["open"][0]["target"])
        self.assertIn("갈래 2 의 조건 'n at least 5'", res["open"][0]["target"])

    def test_either_in_claims(self):
        """명제의 either 를 둘 다로 바꾼 변이는 거짓이면 그 명제 스스로 기각한다."""
        res = self.write(line(self), "  when n less than 5: 0\n  when n at least 5: n\n",
                         "  I1  either (result equals 0) or (result at least 5)\n      requires checked\n")
        self.assertIn("either A or B → A and B", str(res["excluded"]))

    TILL = """vocabulary Till                               owner: human  grammar: 2
type Won  is integer KRW, between 0 and 100 inclusive
type Coin is integer KRW, one of 1, 5, 10, 50
type Qty  is integer, between 1 and 3 inclusive
type Kind is one of Basic, Gold

entity Desk
  size : Coin (changes)
  paid : Won (changes)

event Put(desk, coin: Coin)
event Pay(desk, total: Won)
event Waved(desk)
"""

    def ask(self, unit, values, rows=None):
        """함수(결정표)의 글 unit 의 questions. rows 를 주면 그것이 기능 Shop 의 표다. 결과와 [(대상, 입력이나 시나리오, 지금, 변이)]."""
        c = line(self)
        c.write("till.goethe", self.TILL)
        c.write("till.world", f"world till\n{values}\ndesk d1: size 1, paid 0\n")
        if rows is not None:
            on, more = rows[0].split()[3], ", Desk.size" if any("size becomes" in x for x in rows) else ""
            text = SHOP.replace("uses Pool", "uses Till").replace("received : Pay", f"received : {on}")
            table = text[text.index("  | 1 |"):text.index("  requires checked")]
            unit = text.replace(table, "".join(f"  {x}\n" for x in rows)).replace(
                "Desk.paid\n", f"Desk.paid{more}\n" if any("paid becomes" in x for x in rows) else "Desk.size\n")
        c.write("f.goethe", unit)
        res = c.run("questions", "f.goethe", "--world", c.path("till.world"))
        self.assertEqual(res["exit"], 0, res["errors"] or res["diagnostics"])
        self.assertEqual(c.run("check", "f.goethe", "--world", c.path("till.world"))["exit"], 0)
        asked = [(q["target"], q.get("input") or [x[2] for x in q["trace"]], q["current"], q["mutant"]) for q in res["open"]
                 if q["operator"] == "boundary"]
        self.assertEqual(len({x[1:3] + x[3:] if isinstance(x[1], str) else (str(x[1]),) + x[2:] for x in asked}), len(asked))
        return res, asked

    def decision(self, params, result, rows, more="examples\n  none\n"):
        head = f"decision F({params}) : {result}     uses Till  grammar: 2\nunapproved\n\ntable\n"
        return head + "".join(f"  {x}\n" for x in rows) + "always\n  none\n" + ("" if "none" in more else more)

    def test_only_the_same_boundary_is_one_question(self):
        """범위의 입력에서 우연히 같이 움직인 다른 경계는 다른 변이다. 한쪽에만 답한 예시가 다른 쪽을 답한 것으로 만들지 않는다
        (독립 검토)."""
        table = self.decision("total: Won, paid: Won, kind: Kind", "Won", (
            "| # | either ((total at least 50) and (paid at least 3)) or (kind equals Gold) | total | result |",
            "| 1 | yes | any | 0 |", "| 2 | no | equals 0 | 0 |", "| 3 | no | more than 0 | 30 |"),
            "examples\n  E1  call: F(total: 50, paid: 5, kind: Basic)\n      expect: result equals 0\n")
        res, asked = self.ask(table, "values Won: 0, 2, 3, 49, 50")
        self.assertIn("total at least 50", str(res["answered"]))
        self.assertEqual([x[1] for x in asked if "paid at least 3" in x[0]], [{"total": 50, "paid": 3, "kind": "Basic"}])

    def test_the_other_side_is_a_value_of_the_type(self):
        """one of 타입인 필드와 부름의 결과에서도 경계 건너편은 그 타입의 값이다(독립 검토)."""
        res, asked = self.ask(None, "values Coin: 1, 5, 10, 50", rows=(
            "| 1 | Put | desk.size at most 1 | desk.size becomes coin | Waved() |",
            "| 2 | Put | desk.size between 5 and 10 inclusive | desk.size becomes coin | nothing |",
            "| 3 | Put | desk.size at least 50 | nothing | nothing |"))
        self.assertEqual([x[0] for x in asked], ["reactions #2 의 조건 'desk.size between 5 and 10 inclusive'"] * 2)
        self.assertIn({"target": "reactions #3 의 조건 'desk.size at least 50'", "operator": "boundary", "by": ["reactions #3"],
                       "change": "at least → more than (이웃한 갈래도 함께 옮김)"}, res["excluded"])     # 50 이 끝이다

    def test_boundary_in_a_yes_no_value(self):
        """예·아니오인 값에 적은 비교의 경계도 묻는다(독립 검토)."""
        head = "function F(total: Won) : yes or no     uses Till  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n"
        res, asked = self.ask(head + "  total at least 50\nalways\n  none\n", "values Won: 0, 49, 50")
        self.assertEqual(asked, [("gives 의 값 'total at least 50'", {"total": 50}, "yes  (gives)", "no  (gives)")])
        self.assertEqual([(e["values"], e["asked"]) for e in res["edges"]], [([49, 50], True)])
        res, asked = self.ask(self.decision("total: Won, kind: Kind", "yes or no", (
            "| # | total | kind | result |", "| 1 | less than 20 | any | no |", "| 2 | at least 20 | Gold | yes |",
            "| 3 | at least 20 | Basic | (total at least 50) and (total is not 77) |")), "values Won: 0, 20, 50, 77")
        self.assertIn(("행 3 의 값 'total at least 50'", {"total": 50, "kind": "Basic"}, "yes  (행 3)", "no  (행 3)"), asked)

    def test_a_branch_the_world_empties(self):
        """경계를 옮긴 갈래에 맞는 입력이 범위에만 없으면 진술이 기각한 것이 아니다(독립 검토). 선언된 전체에도 없으면 기각이다."""
        gives = "gives\n  when total less than 50: 0\n  when total {}: 1\n{}always\n  none\n"
        head = "function F(total: Won) : Won     uses Till  grammar: 2\nunapproved\n\nrequires\n  none\n"
        res, asked = self.ask(head + gives.format("at least 50", ""), "values Won: 0, 50")
        self.assertEqual([x[1] for x in asked], [{"total": 50}])
        res, asked = self.ask(head + gives.format("equals 50", "  when total more than 50: 2\n"), "values Won: 0, 50, 51")
        self.assertEqual(asked, [])
        self.assertEqual([x["by"] for x in res["excluded"]], [["갈래 2"], ["갈래 2"]])

    def test_other_comparisons_keep_their_value(self):
        """같은 입력을 읽는 다른 비교는 제 값으로 본다. 변이의 답은 표의 한 군데를 고쳐 나올 수 있는 것이다(독립 검토)."""
        res, asked = self.ask(self.decision("paid: Won, total: Won", "Won", (
            "| # | paid at least total | paid | result |", "| 1 | yes | any | 0 |", "| 2 | no | less than 30 | 1 |",
            "| 3 | no | at least 30 | 2 |")), "values Won: 0, 29, 30, 60")
        self.assertIn(({"paid": 30, "total": 30}, "0  (행 1)", "2  (행 3)"), [x[1:] for x in asked])
        self.assertNotIn(({"paid": 30, "total": 30}, "0  (행 1)", "1  (행 2)"), [x[1:] for x in asked])
        self.assertEqual(res["excluded"], [])

    def test_one_question_for_one_boundary(self):
        """이웃한 갈래가 같은 경계를 다른 꼴로 적어도 한 번만 묻는다(독립 검토). 곁의 조건이 달라 다른 변이이면 그 입력과 두 답이
        같을 때만 묶는다."""
        res, asked = self.ask(None, "values Won: 0, 9, 10, 29, 30", rows=(
            "| 1 | Pay | total less than 10 | desk.paid becomes total | Waved() |",
            "| 2 | Pay | (total at least 10) and (total less than 30) | desk.paid becomes total | nothing |",
            "| 3 | Pay | total at least 30 | nothing | nothing |"))
        self.assertEqual([x[0] for x in asked], [
            "reactions #1 의 조건 'total less than 10', reactions #2 의 조건 'total at least 10'",
            "reactions #2 의 조건 'total less than 30', reactions #3 의 조건 'total at least 30'"])
        res, asked = self.ask(self.decision("total: Won, kind: Kind", "Won", (
            "| # | total | kind | result |", "| 1 | less than 10 | any | 0 |", "| 2 | at least 10 | Basic | 1 |",
            "| 3 | at least 10 | Gold | 2 |")), "values Won: 0, 9, 10")
        self.assertEqual([(x[0], x[1]["kind"]) for x in asked], [
            ("행 1 의 칸 'total less than 10', 행 2 의 칸 'total at least 10'", "Basic"), ("행 3 의 칸 'total at least 10'", "Gold")])

    def test_sides_the_world_lacks(self):
        """경계의 보고는 있을 수 있는 값만 적고, 질문을 만들지 못하는 것은 경계의 값에 닿는 입력이 없을 때만이다(독립 검토)."""
        head = "function F({}) : Won     uses Till  grammar: 2\nunapproved\n\nrequires\n  {}\ngives\n"
        body = "  when {0} less than {1}: 0\n  when {0} at least {1}: 1\nalways\n  none\n"

        def edges(params, requires, x, k, values):
            res, asked = self.ask(head.format(params, requires) + body.format(x, k), values)
            return [(e["values"], e["missing"], e["asked"]) for e in res["edges"]], len(asked)
        self.assertEqual(edges("total: Won", "none", "total", 10, "values Won: 0, 10, 20"), ([([10], [9], True)], 1))
        self.assertEqual(edges("total: Won", "none", "total", 10, "values Won: 0, 9, 20"), ([([9], [10], False)], 0))
        self.assertEqual(edges("coin: Coin", "none", "coin", 10, "values Coin: 1, 10"), ([([10], [5], True)], 1))
        self.assertEqual(edges("total: Won", "total is not 9", "total", 10, "values Won: 0, 9, 10, 20"), ([([10], [], True)], 1))

    def test_rows_reached_only_through_a_moved_row(self):
        """옮긴 행에 맞는 값이 범위에만 없으면 그 행을 거쳐야 닿는 다른 칸의 행이 공허해진 것도 기각이 아니다(두 번째 독립 검토).
        범위의 값을 하나 더 열었을 때와 같은 것을 묻는다."""
        c = line(self)
        c.write("till.goethe", self.TILL.replace("  size : Coin (changes)\n", "  state : one of Open, Shut\n"))
        table = """lifecycle Desk.state                          resting: Open, Shut
  | # | in   | on  | when                             | next | does                    | emits   |
  | 1 | Open | Pay | total less than 1                | Open | nothing                 | nothing |
  | 2 | Open | Pay | total between 1 and 10 inclusive | Shut | desk.paid becomes total | Waved() |
  | 3 | Open | Pay | total more than 10               | Open | desk.paid becomes total | nothing |
  | 4 | Shut | Pay | any                              | Open | nothing                 | nothing |
"""
        text = SHOP.replace("uses Pool", "uses Till").replace("Desk.paid\n", "Desk.state, Desk.paid\n", 1)
        c.write("f.goethe", text.replace(text[text.index("reactions Desk"):text.index("  requires checked")], table))
        got = []
        for values in ("0, 10, 11", "0, 9, 10, 11"):
            c.write("till.world", f"world till\nvalues Won: {values}\ndesk d1: paid 0\n")
            res = c.run("questions", "f.goethe", "--world", c.path("till.world"))
            self.assertEqual(res["exit"], 0, res["errors"] or res["diagnostics"])
            got.append([(q["target"], q["trace"]) for q in res["open"] if q["operator"] == "boundary"])
        self.assertEqual([x[0] for x in got[0]], ["lifecycle #2 의 조건 'total between 1 and 10 inclusive', "
                                                  "lifecycle #3 의 조건 'total more than 10'"])
        self.assertEqual(got[0], got[1])

    def tray(self, *rows, vocab=TILL, put="Put"):
        """사건 여럿을 덮는 행이 있는 표의 questions. 표 위의 글은 SHOP 이다."""
        c = line(self)
        c.write("till.goethe", vocab + "event Drop(desk)\nevent Rang(desk)\n")
        c.write("till.world", "world till\nvalues Coin: 1, 5, 10\ndesk d1: size 1, paid 0\ndesk d2: size 5, paid 0\n")
        text = SHOP.replace("uses Pool", "uses Till").replace("received : Pay", f"received : {put}, Drop").replace(
            "emitted  : Waved", "emitted  : Waved, Rang")
        c.write("f.goethe", text.replace(text[text.index("  | 1 |"):text.index("  requires checked")], "\n".join(rows) + "\n"))
        res = c.run("questions", "f.goethe", "--world", c.path("till.world"))
        self.assertEqual(res["exit"], 0, res["errors"] or res["diagnostics"])
        return res

    def test_a_row_of_two_events(self):
        """한 행이 사건 여럿을 덮고 이웃이 그 가운데 한 사건만 싣는 값을 읽어도 멈추지 않고, 행을 적은 차례가 답을 바꾸지 않는다(세 번째
        독립 검토). main 에서는 멈추지 않던 진술이다."""
        wide, less, more, drop = (
            "| Put, Drop | desk.size equals 5 | desk.paid becomes 0 | Waved() |",
            "| Put | (not (desk.size equals 5)) and (coin less than 10) | desk.paid becomes coin | Rang() |",
            "| Put | (not (desk.size equals 5)) and (coin at least 10) | desk.paid becomes coin | Waved() |",
            "| Drop | not (desk.size equals 5) | nothing | Rang() |")
        got = []
        for order in ((wide, less, more, drop), (less, more, drop, wide)):
            res = self.tray(*(f"  | {i} {r}" for i, r in enumerate(order, 1)))
            got.append(sorted((q["change"], q["trace"]) for q in res["open"] if q["operator"] == "boundary"))
        self.assertEqual(len(got[0]), 1)
        self.assertEqual(got[0], got[1])
        res = self.tray("  | 1 | Put, Drop | desk.paid at least 4 | desk.paid becomes 0 | Waved() |",
                        "  | 2 | Put | (desk.paid less than 4) and (coin less than 10) | desk.paid becomes coin | Rang() |",
                        "  | 3 | Put | (desk.paid less than 4) and (coin at least 10) | nothing | Waved() |",
                        "  | 4 | Drop | desk.paid less than 4 | nothing | Rang() |")
        self.assertIn("lifecycle #2 의 조건 'coin less than 10', lifecycle #3 의 조건 'coin at least 10'".replace("lifecycle", "reactions"),
                      [q["target"] for q in res["open"]])

    def test_a_call_compared_in_two_ways(self):
        """같은 예·아니오 부름을 not (… equals yes) 와 equals yes 로 섞어 적은 행도 비지 않았음을 안다(세 번째 독립 검토. 그때는 맨
        부름과 섞은 것이었고, 맨 부름은 바부터 오류다)."""
        res = self.tray("  | 1 | Put | not (rich(desk: desk) equals yes) | nothing | Waved() |",
                        "  | 2 | Put | (rich(desk: desk) equals yes) and (coin less than 10) | nothing | Rang() |",
                        "  | 3 | Put | (rich(desk: desk) equals yes) and (coin is one of 10, 50) | desk.paid becomes coin | Waved() |",
                        "  | 4 | Drop | any | nothing | Rang() |",
                        vocab=self.TILL + "define rich(desk) : yes or no\n  is desk.size at least 5\n")
        self.assertIn("reactions #2 의 조건 'coin less than 10'", [q["target"] for q in res["open"]])

    def test_a_product_of_inputs(self):
        """곱의 바로 아래 값은 눈금(7500)이 아니라 실제로 나오는 값(6000)이다(세 번째 독립 검토). 닿을 수 없는 값을 범위에 없다고 적지
        않는다."""
        res, asked = self.ask("function F(coin: Coin, n: Qty) : Won     uses Till  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n"
                              "  when (coin times n) less than 25: 0\n  when (coin times n) between 25 and 60 inclusive: 1\n"
                              "  when (coin times n) at least 100: 2\nalways\n  none\n", "values Coin: 1, 5, 10, 50\nvalues Qty: 1, 2, 3")
        self.assertEqual([(e["values"], e["missing"]) for e in res["edges"]], [([20, 30], []), ([50, 100], [])])
        self.assertIn(("갈래 3 의 조건 '(coin times n) at least 100'", {"coin": 50, "n": 2}), [(x[0], x[1]) for x in asked])

    def test_a_comparison_of_two_inputs(self):
        """두 입력을 견준 세 갈래의 가운데가 선언된 전체에서도 비면 묻지 않는다. 같은 경계의 보고는 양변을 바꿔 적어도 하나다(두 번째
        독립 검토)."""
        head = "function F(total: Won, paid: Won) : Won     uses Till  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n"
        res, asked = self.ask(head + "  when total less than paid: 0\n  when total equals paid: 1\n  when total more than paid: 2\n"
                              "always\n  none\n", "values Won: 0, 1, 2")
        self.assertEqual((asked, [x["by"] for x in res["excluded"]]), ([], [["갈래 2"], ["갈래 2"]]))
        res, asked = self.ask(self.decision("total: Won, paid: Won", "Won", (
            "| # | total | paid | result |", "| 1 | less than paid | any | 0 |", "| 2 | any | at most total | 1 |")),
            "values Won: 0, 2, 4")
        self.assertEqual([x[0] for x in asked], ["행 1 의 칸 'total less than paid', 행 2 의 칸 'paid at most total'"])
        self.assertEqual([(e["expr"], e["values"], e["missing"], e["asked"]) for e in res["edges"]], [("total - paid", [0], [-1], True)])

    def test_the_merged_mutants_are_counted(self):
        """변이의 수는 네 목록의 수와 맞는다. 한 질문에 묶은 변이의 수를 적는다(두 번째 독립 검토)."""
        res, asked = self.ask(self.decision("total: Won, paid: Won, kind: Kind", "Won", (
            "| # | total | kind | result |", "| 1 | at most paid | any | 4 |", "| 2 | more than paid | Gold | 6 |",
            "| 3 | more than paid | Basic | 2 |")), "values Won: 0, 1, 2")
        counted = sum(len(res[k]) for k in ("excluded", "indistinguishable", "answered")) + sum(q.get("merged", 1) for q in res["open"])
        self.assertEqual((res["mutants"], counted), (3, 3))
        self.assertEqual([q.get("merged") for q in res["open"]], [2, None])

    def test_table_of_two_branches_has_its_mutants(self):
        """구문으로 짝인 두 갈래의 표에도 경계의 변이를 더한다. 이 단위는 기존 사례의 기대 출력을 그대로 두려고 더하지 않았고,
        2단계의 바가 넣었다(PR #208 의 남은 질문 1 의 (가), 결정 317)."""
        res = pool(tools(self, "fmt_feature.goethe"), "questions", "fmt_feature.goethe")
        self.assertIn("이웃한 갈래", str(res["open"]) + str(res["excluded"]) + str(res["indistinguishable"]))


class DiffTest(unittest.TestCase):
    def pair(self, c, name, new):
        os.makedirs(c.path("new"), exist_ok=True)
        for n in os.listdir(c.dir):
            if os.path.isfile(c.path(n)):
                shutil.copy(c.path(n), c.path("new"))
        c.write(os.path.join("new", name), new)
        return pool(c, "diff", name, c.path("new/" + name))

    def guarantee(self, res):
        return sorted((d["label"], d["params"].get("id")) for d in res["guarantees"])

    def test_requires(self):
        c = tools(self, "room.goethe")
        old = read(c.path("room.goethe"))
        res = self.pair(c, "room.goethe", old)
        self.assertEqual((res["exit"], res["changed"], self.guarantee(res)), (0, False, []))
        res = self.pair(c, "room.goethe", old.replace("  total at least 9\n", "  none\n"))
        self.assertEqual((res["exit"], [x[0] for x in self.guarantee(res)]), (0, ["강화"]))

    def test_claims(self):
        c = tools(self, "cut.goethe")
        old = read(c.path("cut.goethe"))
        res = self.pair(c, "cut.goethe", old.replace("  I2  result at most 20", "  I2  result at most 60"))
        self.assertIn("I2", str(self.guarantee(res)))
        res = self.pair(c, "cut.goethe", old.replace("examples\n", "  I3  result at most 10\n      requires checked\nexamples\n"))
        self.assertEqual((res["exit"], self.guarantee(res)), (0, [("추가", "I3")]))

    def test_example_conflict(self):
        """이전 진술의 예시(사람의 답)와 어긋나는 새 진술은 1로 끝난다."""
        c = tools(self, "cut.goethe")
        old = read(c.path("cut.goethe"))
        new = old[:old.index("examples\n")].replace("at least 30 ", "more than 30").replace("less than 30", "at most 30  ")
        res = self.pair(c, "cut.goethe", new)
        self.assertEqual(res["exit"], 1)
        self.assertEqual([x["params"]["id"] for x in res["conflicts"]], ["E1"])

    def test_answers_are_guarantees(self):
        """사람이 답한 예시를 지우면 기능에서처럼 약화다(결정 46. 독립 검토). 더하면 추가, 바꾸면 변경이다."""
        c = tools(self, "room.goethe")
        old = read(c.path("room.goethe"))
        cut = old[:old.index("examples\n")]
        res = self.pair(c, "room.goethe", cut)
        self.assertEqual((res["exit"], self.guarantee(res)), (1, [("약화", "E1"), ("약화", "E2")]))
        res = self.pair(c, "room.goethe", old.replace("total: 10)\n      expect: result equals 50",
                                                      "total: 20)\n      expect: result equals 40"))
        self.assertEqual((res["exit"], self.guarantee(res)), (0, [("변경", "E2"), ("변경", "E2")]))
        c.write("room.goethe", cut)
        res = self.pair(c, "room.goethe", old)
        self.assertEqual((res["exit"], self.guarantee(res)), (0, [("추가", "E1"), ("추가", "E2")]))

    def test_called_units(self):
        """부른 단위의 파일이 바뀌면 견준 입력에서 결과가 같아도 적는다(독립 검토)."""
        c = tools(self, "bill.goethe", "cut.goethe")
        old = read(c.path("cut.goethe"))
        self.pair(c, "cut.goethe", old.replace("I2  result at most 20", "I2  result at most 30"))
        res = pool(c, "diff", "bill.goethe", c.path("new/bill.goethe"))
        self.assertEqual((res["exit"], [d["code"] for d in res["guarantees"]]), (0, ["called-changed"]))

    def test_types_and_worlds_that_change(self):
        """입력의 타입의 갈래나 범위의 values 줄이 달라져도 멈추지 않고, 받지 않게 된 입력은 약화다(독립 검토)."""
        c = line(self)
        os.makedirs(c.path("new"))

        def unit(folder, params, gives, result="Small", more=""):
            for n, t in (("line.goethe", VOCAB), ("small.world", "world small\nvalues Small: 0, 4, 5, 12\n" + more + "box b1: n 0\n")):
                c.write(os.path.join(folder, n), t)
            c.write(os.path.join(folder, "f.goethe"),
                    HEAD.format(name="F", params=params, result=result, vocab="Line", requires="none") + gives)

        def run():
            res = c.run("diff", "f.goethe", c.path("new/f.goethe"))
            return res["exit"], [d["code"] for d in res["guarantees"]], codes(res)
        plain = "  when x at least 5: 1\n  when x less than 5: 0\nalways\n  none\n"
        kinds = "  when x equals A: 1\n  when x is not A: 0\nalways\n  none\n"
        for old, new in (((("x: Kind"), kinds), (("x: Small"), plain)), ((("x: Small"), plain), (("x: Kind"), kinds)),
                         ((("x: Kind"), kinds), (("x: yes or no"), "  0\nalways\n  none\n"))):
            with self.subTest(old=old[0], new=new[0]):
                unit("", *old)
                unit("new", *new)
                self.assertEqual(run(), (1, ["signature-changed", "inputs-removed"], []))
        # 이전 범위에 없던 values 줄: 이전 범위로는 선언된 전체를 연다
        unit("", "x: Kind", kinds)
        unit("new", "x: Kind", kinds, more="values Kind: A, B\n")
        self.assertEqual(run(), (0, ["world-changed"], []))
        # 이전 범위가 열지 않는 타입의 입력
        unit("", "x: Small", plain)
        unit("new", "x: Tens", plain, more="values Tens: 0, 60\n")
        self.assertEqual(run(), (1, ["signature-changed", "inputs-removed", "world-changed"], ["old-world-unexplored"]))

    def test_a_statement_that_fails(self):
        """조건의 값이 정해지지 않는 새 진술도 견주고, 자체 검사가 그 까닭을 적는다(독립 검토)."""
        c = line(self)
        os.makedirs(c.path("new"))
        text = HEAD.format(name="F", params="x: Small", result="Small", vocab="Line", requires="none") + \
            "  when {a}: 1\n  when {b}: 0\nalways\n  none\n"
        c.write("f.goethe", text.format(a="x at least 5", b="x less than 5"))
        c.write("new/f.goethe", text.format(a="(remainder of 12 by x) equals 0", b="(remainder of 12 by x) more than 0"))
        shutil.copy(c.path("line.goethe"), c.path("new"))
        res = c.run("diff", "f.goethe", c.path("new/f.goethe"), "--world", c.path("line.world"))
        self.assertEqual(res["exit"], 1)
        self.assertIn("정해지지 않음", str(res["behaviour"]))
        self.assertIn("0 으로 나눕니다", str(res["self_check"]))

    def test_old_answers_on_a_new_kind_of_result(self):
        """이전 예시의 expect 는 그것을 적은 진술의 어휘로 읽는다. 새 결과와 견줄 수 없으면 충돌이다(독립 검토)."""
        c = tools(self, "cut.goethe")
        head = "function F(x: Won) : {result}     uses Pool  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n  {gives}\n" \
               "always\n  none\n"
        c.write("f.goethe", head.format(result="Won", gives="Cut(total: x, grade: Gold)") +
                "examples\n  E1  call: F(x: 30)\n      expect: result equals Cut(total: x, grade: Gold)\n")
        for result, gives, conflicts in (("Won", "10", 0), ("Won", "0", 1), ("Grade", "Gold", 1)):
            with self.subTest(result=result, gives=gives):
                res = self.pair(c, "f.goethe", head.format(result=result, gives=gives))
                self.assertEqual((res["exit"], len(res["conflicts"])), (1, conflicts))

    def test_is_not_on_a_new_kind_of_result(self):
        """'result is not 0' 은 이름과 견주면 늘 참이다. 결과의 타입이 달라졌으면 충돌이다(두 번째 독립 검토)."""
        c = tools(self)
        head = "function F(x: Won) : {}     uses Pool  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n  {}\nalways\n  none\n"
        ask = "examples\n  E1  call: F(x: 30)\n      expect: result is not {}\n"
        for old, new, conflicts in ((("Won", "x", "0"), ("Grade", "Gold"), 1), (("Won", "x", "0"), ("Won", "10"), 0),
                                    (("Grade", "Gold", "Basic"), ("Won", "x"), 1), (("Grade", "Gold", "Basic"), ("yes or no", "yes"), 1)):
            with self.subTest(old=old, new=new):
                c.write("f.goethe", head.format(*old[:2]) + ask.format(old[2]))
                self.assertEqual(len(self.pair(c, "f.goethe", head.format(*new))["conflicts"]), conflicts)

    def test_a_missing_file(self):
        """둘 가운데 한 파일이 없으면 다른 명령과 같은 사용 오류다(두 번째 독립 검토)."""
        c = tools(self, "cut.goethe")
        for a, b in (("cut.goethe", "none.goethe"), ("none.goethe", "cut.goethe")):
            res = c.run("diff", a, c.path(b))
            self.assertEqual((res["exit"], codes(res)), (2, ["file-not-found"]))

    def test_kinds_do_not_mix(self):
        c = tools(self, "cut.goethe", "charge.goethe", "bill.goethe", "loose_bill.goethe")
        res = pool(c, "diff", "cut.goethe", c.path("charge.goethe"))
        self.assertEqual(res["exit"], 2)

    def test_impossible_pairs(self):
        """조건 행과 짝인 impossible(결정 263). 주장이 줄면 약화, 늘면 강화, 짝의 조건이 바뀌면 변경이다."""
        c = Copy(self, ("kiosk.goethe", "kiosk.world"), os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "cells"))
        for n in ("pair_a.goethe", "pair_b.goethe"):
            shutil.copy(os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "tools", n), c.dir)

        def run(a, b):
            res = c.run("diff", a, c.path(b), "--world", c.path("kiosk.world"))
            return res["exit"], [d["code"] for d in res["guarantees"]]
        self.assertEqual(run("pair_a.goethe", "pair_b.goethe"), (1, ["impossible-removed"]))
        self.assertEqual(run("pair_b.goethe", "pair_a.goethe"), (0, ["impossible-added"]))
        self.assertEqual(run("pair_a.goethe", "pair_a.goethe"), (0, []))
        text = read(c.path("pair_a.goethe"))    # 남는 괄호와 이중 부정은 변경이 아니다(두 번째 독립 검토)
        guard = re.search(r"\| Running +\| Take +\| (kiosk[^|]*?) +\|", text).group(1)
        c.write("pair_c.goethe", text.replace(guard, f"not (not ({guard}))"))
        self.assertEqual(run("pair_a.goethe", "pair_c.goethe"), (0, []))


class SinceTest(unittest.TestCase):
    """단위 사이의 since(<단위>.<명제>. #196 의 남은 질문 8)."""

    def unit(self, c, gives, requires="none"):
        c.write("use.goethe", HEAD.format(name="Use", params="total: Won, grade: Grade", result="Won", vocab="Pool",
                                          requires=requires) + gives + "always\n  none\n")
        return pool(c, "check", "use.goethe")

    def basis(self, res):
        return [(b["kind"], b["how"]) for b in res["basis"]] if res.get("basis") else res["errors"]

    def test_needed(self):
        """근거 없이는 담기지 않고, 명제를 들면 담긴다. 명제가 그 값에 쓸모없으면 열거한 입력으로 확인하고 그렇게 적는다."""
        c = tools(self, "cut.goethe")
        value = "  total - Cut(total: total, grade: grade)"
        self.assertEqual(self.unit(c, value + "\n")["exit"], 1)
        self.assertEqual(self.unit(c, value + " since Cut.I1\n")["exit"], 0)
        for refs, how in (("Cut.I1", "cited"), ("Cut.I2", "explored"), ("Cut.I1, Cut.I2", "cited")):
            with self.subTest(refs=refs):
                self.unit(c, f"{value} since {refs}\n")
                self.assertIn(how, str(pool(c, "audit", "use.goethe")["reliance"]["since"]))

    def test_the_branch_condition_is_not_a_basis(self):
        """근거로 든 명제만 본다. 갈래의 조건이 있어야 담기면 탐색으로 확인하고 그렇게 적는다. 조건까지 근거로 들려면 guard 와
        명제를 함께 적는다(결정 313 의 2, C-60. tests/test_c60_units.py)."""
        c = tools(self, "cut.goethe")
        value = "  when total less than 20: 0\n  when total at least 20: total - Cut(total: total, grade: grade) since "
        self.assertEqual(self.unit(c, value + "Cut.I2\n")["exit"], 0)
        got = pool(c, "audit", "use.goethe")["reliance"]["since"]
        self.assertEqual([(x["branch"], x["how"]) for x in got], [("갈래 1", "type"), ("갈래 2", "explored")])
        self.assertEqual(self.unit(c, value + "guard, Cut.I2\n")["places"]["checked"][1]["how"], "cited")

    def test_claims_must_hold_where_used(self):
        """명제는 부른 단위의 check 가 연 입력에서만 확인된다. 넘긴 인자에서 거짓이면 오류다(발견 18)."""
        c = tools(self, "late.goethe", "even.goethe", "sparse.world")
        res = c.run("check", "late.goethe", "--world", c.path("sparse.world"))
        self.assertEqual((res["exit"], codes(res)), (1, ["cited-false"]))


class ReviewSinceTest(unittest.TestCase):
    """독립 검토가 찾은 것: 인용한 since 의 뜻과, 그 근거가 실패한 단위를 부르는 쪽(결정 111, 280)."""

    def units(self, small=False, **files):
        """함수들을 적은 폴더. small 이면 수의 타입이 0~12 인 어휘 Line 이다(부름마다 결과 타입의 값을 모두 넣어 보는 시험)."""
        c = line(self) if small else tools(self)
        c.write("few.world", "world few\nvalues Small: 0, 7\nbox b1: n 0\n" if small else
                "world few\nvalues Won: 0, 10, 60\ndesk d1: paid 0\n")
        ty, vocab = ("Small", "Line") if small else ("Won", "Pool")
        for name, (body, always) in files.items():
            c.write(name.lower() + ".goethe", HEAD.format(name=name, params=f"n: {ty}", result=ty, vocab=vocab, requires="none") +
                    f"  {body}\nalways\n{always}\n")
        return c

    def run_one(self, c, command, name, world="few.world"):
        return c.run(command, name + ".goethe", "--world", c.path(world))

    FEE = ("10", "  I1  result at most 20\n      requires checked")

    def test_callers_fail_with_it(self):
        """부른 단위의 인용한 값이 범위가 연 입력에서 담기지 않거나 인용한 명제가 거짓이면 부르는 쪽도 callee-basis 다."""
        c = self.units(Fee=self.FEE, Net=("n - Fee(n: n) since Fee.I1", "  none"),
                       Twice=("Net(n: larger of n and 10)", "  none"))
        self.assertEqual(self.run_one(c, "check", "net")["exit"], 1)
        res = self.run_one(c, "check", "twice")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        c.write("shop.goethe", SHOP.format(first="total less than 10", second="total at least 10", does="Net(n: total)"))
        res = self.run_one(c, "check", "shop")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        for name in ("late.goethe", "even.goethe", "sparse.world"):
            shutil.copy(os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "tools", name), c.dir)
        c.write("far.goethe", HEAD.format(name="Far", params="total: Won", result="Won", vocab="Pool", requires="none") +
                "  Late(total: total)\nalways\n  none\n")
        res = self.run_one(c, "check", "far", "sparse.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        self.assertIn("Even.I1", str(res["errors"] or res["diagnostics"]))

    def test_inputs_the_unit_leaves_open(self):
        """부른 단위의 갈래가 범위의 어느 값에서 정해지지 않아도 나머지 값에서는 인용한 명제를 본다. 값을 하나 더 열었다고 오류가
        통과가 되지 않는다(두 번째 독립 검토)."""
        c = tools(self, "level.goethe", "even.goethe")
        head = "function {}(total: Won) : Won     uses Pool  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n{}always\n  none\n"
        c.write("half.goethe", head.format("Half", "  when Level(total: total) equals Basic: 60 - Even(total: total) since Even.I1\n"
                                                   "  when Level(total: total) equals Gold: 0\n"))
        c.write("use.goethe", head.format("Use", "  when total less than 10: Half(total: total)\n  when total at least 10: 0\n"))
        for more in ("", "29, "):       # Level 은 29 에서 값을 내지 않고, Even.I1 은 9 에서 거짓이다
            c.write("few.world", f"world few\nvalues Won: 0, 9, 10, {more}30, 60\ndesk d1: paid 0\n")
            res = self.run_one(c, "check", "use")
            self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]), more)

    def test_the_world_must_open_the_unit(self):
        """부르는 쪽의 범위가 부른 단위의 입력을 열지 않으면 인용한 근거를 확인하지 못한 것이다."""
        c = line(self)
        c.write("fee.goethe", HEAD.format(name="Fee", params="t: Tens", result="Tens", vocab="Line", requires="none") +
                "  0\nalways\n  I1  result at most t\n      requires checked\n")
        c.write("net.goethe", HEAD.format(name="Net", params="t: Tens", result="Tens", vocab="Line", requires="none") +
                "  t - Fee(t: t) since Fee.I1\nalways\n  none\n")
        c.write("use.goethe", HEAD.format(name="Use", params="n: Small", result="Tens", vocab="Line", requires="none") +
                "  Net(t: 30)\nalways\n  none\n")
        self.assertEqual(self.run_one(c, "check", "use", "line.world")["exit"], 0)
        c.write("half.world", "world half\nvalues Small: 0, 4\nbox b1: n 0\n")
        res = self.run_one(c, "check", "use", "half.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        self.assertIn("그 입력을 열지 않습니다", str(res["diagnostics"]))

    def how(self, c, name):
        res = self.run_one(c, "check", name)
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        return res["places"]["checked"][0]

    def test_arguments_take_the_claims_too(self):
        """인용한 부름이 다른 인용한 부름의 인자이면 안쪽부터 명제가 말하는 값으로 셈한다."""
        most = "  I1  result at most n\n      requires checked"
        c = self.units(True, Half=("0", most), Same=("n", most), Rest=("remainder of n by 5", most),
                       Nest=("(12 - Half(n: n)) - Half(n: Half(n: n)) since Half.I1", "  none"),
                       Net=("Same(n: n) - Rest(n: Same(n: n)) since Same.I1, Rest.I1", "  none"))
        self.assertEqual(self.how(c, "nest")["how"], "explored")
        self.assertEqual(self.how(c, "net")["how"], "cited")

    def test_other_units_are_seen_by_their_type(self):
        """인용하지 않고 부른 단위의 값은 그 정의가 아니라 결과 타입으로 셈하고, 그 단위에 기댄다고 적는다."""
        zero = "  I1  result equals 0\n      requires checked"
        c = self.units(True, Zero=("0", zero), Half=("0", "  none"),
                       Bad=("(n - Half(n: n)) + Zero(n: 0) since Zero.I1", "  none"),
                       Good=("Half(n: n) + Zero(n: 0) since Zero.I1", "  none"))
        self.assertEqual(self.how(c, "bad")["how"], "explored")
        got = self.how(c, "good")
        self.assertEqual((got["how"], got["calls"]), ("cited", ["함수 Half"]))

    def test_requires_without_a_value(self):
        """requires 의 값이 정해지지 않는 선언된 입력은 since guard 와 같이 한 번 알린다."""
        most = "  I1  result at most n\n      requires checked"
        c = self.units(Half=("0", most))
        c.write("part.goethe", HEAD.format(name="Part", params="n: Won", result="Won", vocab="Pool", requires="none") +
                "  when n less than 10: 0\n  when n equals 10: 1\n  when n equals 60: 1\nalways\n  none\n")
        for since in ("Half.I1", "guard"):
            with self.subTest(since=since):
                c.write("use.goethe", HEAD.format(name="Use", params="n: Won", result="Won", vocab="Pool",
                                                  requires="Part(n: n) at most 1") +
                        f"  when n at least 0: n - Half(n: n) since {since}\nalways\n  none\n")
                res = self.run_one(c, "check", "use")
                self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))


class AuditTest(unittest.TestCase):
    def test_refused_inputs(self):
        """거절 갈래로 가는 입력의 수는 직접 센 것과 같다."""
        c = tools(self, "room.goethe")
        f, world = load(c.path("room.goethe"), c.path("pool.world"))
        want = sum(f.answer([t])[0] == "refused" for t in (9, 10, 29, 30, 60))
        got = pool(c, "audit", "room.goethe")["reliance"]["refusals"]
        self.assertEqual([(x["reason"], x["count"]) for x in got], [("Full", want)])

    def test_exit_codes(self):
        """승인 줄이 있고 check 를 통과하면 0, 하나라도 빠지면 1, 읽지 못하면 2."""
        c = tools(self, "bill.goethe", "cut.goethe", "loose_bill.goethe")
        self.assertEqual(pool(c, "audit", "bill.goethe")["exit"], 0)
        self.assertEqual(pool(c, "audit", "loose_bill.goethe")["exit"], 1)
        # 부른 단위가 check 를 통과하지 못하면 부르는 쪽도 통과하지 못한다
        c.write("cut.goethe", read(c.path("cut.goethe")).replace("I2  result at most 20", "I2  result at most 5"))
        res = pool(c, "audit", "bill.goethe")
        self.assertEqual(res["exit"], 1)
        c.write("bill.goethe", "function Bill\n")
        self.assertEqual(pool(c, "audit", "bill.goethe")["exit"], 2)

    def test_does_not_write_evidence(self):
        """장부에는 check 와 통과한 test 만 적는다(결정 316, C-60). 여기의 test 는 구현이 진술과 달라 증거가 없다."""
        c = tools(self, "bill.goethe", "cut.goethe", "room.goethe")
        c.write("impl.py", "def Cut(total, grade):\n    return 0\n")
        before = sorted(os.listdir(c.dir))
        for argv in (["audit", "bill.goethe"], ["questions", "cut.goethe"], ["expand", "cut.goethe"], ["fmt", "cut.goethe"],
                     ["test", "cut.goethe", "--impl", c.path("impl.py")], ["diff", "cut.goethe", c.path("cut.goethe")]):
            pool(c, *argv)
        self.assertEqual(sorted(x for x in os.listdir(c.dir) if x != "__pycache__"), before)


class ExpandTest(unittest.TestCase):
    """펼친 꼴(결정 106 의 4). 예시마다 행이 빠짐없이 나오고, 내보낸 사건은 행에 적은 차례다."""

    def test_every_example(self):
        rows = units = several = 0
        for folder in sorted(os.listdir(EXAMPLES)):
            src = os.path.join(EXAMPLES, folder)
            if not os.path.isdir(src):
                continue
            names = sorted(n for n in os.listdir(src) if os.path.isfile(os.path.join(src, n)))
            c, world = Copy(self, names, src), next(n for n in names if n.endswith(".world"))
            for n in names:
                head = read(c.path(n)).split(" ", 1)[0] if n.endswith(".goethe") else "vocabulary"
                if head == "vocabulary":
                    continue
                res = c.run("expand", n, "--world", c.path(world))
                self.assertEqual(res["exit"], 0, (folder, n, res["errors"]))
                if head == "feature":
                    _, feat, _, _ = load_feature(c.path(n), c.path(world))
                    self.assertEqual([e["id"] for e in res["entries"]], [r["id"] for r in feat.rows], n)
                    for e, r in zip(res["entries"], feat.rows):
                        sent = [s["event"] for s in r.get("sends", [])]
                        self.assertEqual([name_of(x) for x in e.get("emits", [])], sent, (n, r["id"]))
                        rows, several = rows + 1, several + (len(sent) > 1)
                else:
                    f, _ = load(c.path(n), c.path(world))
                    self.assertEqual(len(res["entries"]), len(f.branches), n)
                    units += 1
        self.assertGreater(rows, 100)
        self.assertGreater(several, 3)
        self.assertGreater(units, 15)


    WALLET = """vocabulary Pool                               owner: human  grammar: 2
type Won is integer KRW, between 0 and 100 inclusive

entity Wallet
  balance : Won (changes)

entity Goods
  item : Item

entity Line
  item  : Item
  price : Won

entity Desk
  paid  : Won (changes)
  payer : Wallet
  payee : Wallet
  lines : list of Line

event Pay(desk, amount: Won)
event Debited(desk, wallet, amount: Won)
  effect: wallet.balance decreases by amount
event Credited(desk, wallet, amount: Won)
  effect: wallet.balance increases by amount
event Billed(desk, line, wallet)
  effect: wallet.balance increases by line.price
event Waved(desk)
"""

    def test_effects_read_what_was_emitted(self):
        """효과의 줄에는 그 내보냄에 적은 인자와 값이 든다. 어휘의 이름이 그대로 남지 않고, 다른 개체의 갱신을 한데 더하지 않는다
        (독립 검토)."""
        c = line(self)
        c.write("pool.goethe", self.WALLET)
        c.write("few.world", "world few\nvalues Won: 0, 10\nwallet w1: balance 50\nwallet w2: balance 0\ngoods A: item A\n"
                "desk d1: paid 0, payer w1, payee w2, A x 5\n")

        def updates(emits, events):
            text = SHOP.format(first="amount less than 5", second="amount at least 5", does="amount").replace(
                "emitted  : Waved", f"emitted  : {events}, Waved").replace("Desk.paid\n", "Desk.paid, Wallet.balance\n")
            c.write("shop.goethe", text.replace("| nothing                 | Waved() |", f"| nothing | {emits} |"))
            res = c.run("expand", "shop.goethe", "--world", c.path("few.world"))
            self.assertEqual(res["exit"], 0, res["errors"])
            return res["entries"][0]["updates"]
        self.assertEqual(updates("Debited(wallet: desk.payer, amount: 20 - amount), Credited(wallet: desk.payee, amount: 10)",
                                 "Debited, Credited"),
                         ["desk.payer.balance := desk.payer.balance - (20 - amount)  (Debited 의 효과)",
                          "desk.payee.balance := desk.payee.balance + 10  (Credited 의 효과)"])
        self.assertEqual(updates("Debited(wallet: desk.payer, amount: 3), Credited(wallet: desk.payer, amount: 1)", "Debited, Credited"),
                         ["desk.payer.balance := desk.payer.balance - 3 + 1  (Debited 의 효과)  (Credited 의 효과)"])
        self.assertEqual(updates("for every item in desk.lines: Billed(line: item, wallet: desk.payee)", "Billed"),
                         ["for every item in desk.lines: desk.payee.balance := desk.payee.balance + item.price  (Billed 의 효과)"])

    def test_a_define_with_the_name_of_a_loop(self):
        """맨 이름으로 읽는 정의와 for every 나 sum of 가 묶는 이름이 같으면 묶는 쪽을 바꾼다(세 번째 독립 검토). check 는 그 이름을
        정의로 읽는다."""
        c = line(self)
        c.write("pool.goethe", self.WALLET + "event Capped(desk, line, wallet)\n  effect: wallet.balance increases by line.price + cap\n"
                "event Summed(desk, wallet, k: Won)\n  effect: wallet.balance increases by (sum of (cap.price + k) for cap in desk.lines)\n"
                "define cap : Won\n  is 2\n")
        c.write("few.world", "world few\nvalues Won: 0, 10\nwallet w1: balance 50\nwallet w2: balance 0\ngoods A: item A\n"
                "desk d1: paid 0, payer w1, payee w2, A x 5\n")
        for emits, events, want in (
                ("for every cap in desk.lines: Capped(line: cap, wallet: desk.payee)", "Capped",
                 "for every cap2 in desk.lines: desk.payee.balance := desk.payee.balance + (cap2.price + cap)  (Capped 의 효과)"),
                ("Summed(wallet: desk.payer, k: cap)", "Summed",
                 "desk.payer.balance := desk.payer.balance + (sum of (cap2.price + cap) for cap2 in desk.lines)  (Summed 의 효과)")):
            with self.subTest(events=events):
                text = SHOP.format(first="amount less than 5", second="amount at least 5", does="amount").replace(
                    "emitted  : Waved", f"emitted  : {events}, Waved").replace("Desk.paid\n", "Desk.paid, Wallet.balance\n")
                c.write("shop.goethe", text.replace("| nothing                 | Waved() |", f"| nothing | {emits} |"))
                res = c.run("expand", "shop.goethe", "--world", c.path("few.world"))
                self.assertEqual(res["exit"], 0, res["errors"])
                self.assertEqual(res["entries"][0]["updates"], [want])

    def test_filled(self):
        """효과 안의 sum of 와 for some 이 묶은 이름은 바꾸지 않고, 넣는 식의 이름과 겹치면 묶는 쪽을 바꾼다. 새 이름은 몸이 이미
        쓰는 이름이 아니다."""
        x, y = ("var", "x"), ("var", "y")
        e = ("sum", ("bin", "+", x, y), "x", ("pathcoll", y), None)
        self.assertEqual(filled(e, {"x": ("num", 1), "y": ("num", 2)}),
                         ("sum", ("bin", "+", x, ("num", 2)), "x", ("pathcoll", ("num", 2)), None))
        self.assertEqual(filled(e, {"y": x}), ("sum", ("bin", "+", ("var", "x2"), x), "x2", ("pathcoll", x), None))
        for q in ("forall", "forsome"):         # 두 번째 독립 검토
            e = (q, "x", ("pathcoll", y), ("cmp", "more than", x, y))
            self.assertEqual(filled(e, {"x": ("num", 1), "y": ("num", 2)}), (q, "x", ("pathcoll", ("num", 2)), ("cmp", "more than", x, ("num", 2))))
            self.assertEqual(filled(e, {"y": x}), (q, "x2", ("pathcoll", x), ("cmp", "more than", ("var", "x2"), x)))
            e = (q, "x", ("pathcoll", y), ("cmp", "more than", ("var", "x2"), y))
            self.assertEqual(filled(e, {"y": x})[1:], ("x22", ("pathcoll", x), ("cmp", "more than", ("var", "x2"), x)))


def name_of(emit):
    """펼친 꼴의 내보냄 한 줄에서 사건의 이름('for every line in order.lines: StockReserved(…)' 도)."""
    head = emit.split("(")[0]
    return head.rpartition(": ")[2]


class SpelledTest(unittest.TestCase):
    def test_numbers_of_is_one_of(self):
        """갈래가 살피는 식의 글에 정수의 is one of 가 들어도 검사기가 멈추지 않는다(세 번째 독립 검토. main 에도 있던 것)."""
        c = tools(self)
        c.write("is.goethe", "function Is(flag: yes or no, total: Won) : yes or no     uses Pool  grammar: 2\nunapproved\n\nrequires\n  none\n"
                             "gives\n  either flag or (total equals 3)\nalways\n  none\n")
        c.write("f.goethe", HEAD.format(name="F", params="total: Won", result="Won", vocab="Pool", requires="none") +
                "  when Is(flag: (total is one of 1, 2), total: total): 0\n  when not Is(flag: (total is one of 1, 3), total: total): 1\n"
                "always\n  none\n")
        res = pool(c, "check", "f.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-choice"]))
        self.assertIn("Is(flag: total is one of 1, 2, total: total)", res["errors"][0]["message"])


class MixedCountTest(unittest.TestCase):
    """횟수(3 에서 멈춤)와 필드를 한쪽에 섞은 비교의 주의(PR #205 의 넘길 것 6). 멈춘 횟수로 참이고 실제 횟수로 거짓일 수 있는
    비교에만 낸다. 부정과 whenever 의 앞에서는 거꾸로다(독립 검토). 실제 횟수와 필드의 값을 모두 넣어 본 답과 견준다."""

    def test_same_as_every_count(self):
        c = tools(self)
        vocab = load(shutil.copy(os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "tools", "even.goethe"), c.dir),
                     c.path("pool.world"))[0].vocab
        noted = 0
        for left in ("{c} + desk.paid", "{c} - desk.paid", "desk.paid - {c}", "({c} times 2) - desk.paid", "larger of {c} and desk.paid"):
            for op in ("at most", "less than", "at least", "more than", "equals", "is not"):
                for right in (0, 2, 3, 4, 40, 61, 70):
                    text = f"({left.format(c='(count of Pay(desk))')}) {op} {right}"
                    e = parse_expr(text, vocab.enums, names=vocab.names, grammar=2, cond=True, bound=("desk",))
                    seen = {(value(left, min(n, 3), paid, op, right), value(left, n, paid, op, right))
                            for n in range(0, 130) for paid in range(0, 61)}
                    for way, wrong in ((1, {(True, False)}), (-1, {(False, True)}), (0, {(True, False), (False, True)})):
                        ways = {}
                        polarity(e, way, {"desk": "Desk"}, vocab, ways)
                        got, want = bool(count_mixed(e, ways[id(e)], vocab)), bool(seen & wrong)
                        if want:        # 놓치지 않는다
                            self.assertTrue(got, (text, way))
                        if not want and op in ("at most", "less than", "at least", "more than"):
                            self.assertFalse(got, (text, way))      # 크기 비교에서는 헛주의도 없다
                        noted += got
        self.assertGreater(noted, 20)

    def test_times_a_field(self):
        """음수가 아닌 필드를 곱한 횟수는 횟수가 늘면 줄지 않는다. 어떤 수와 견주어도 그런 일이 없는 쪽에는 내지 않고, 있으면 낸다
        (두 번째 독립 검토)."""
        c = tools(self)
        vocab = load(shutil.copy(os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "tools", "even.goethe"), c.dir),
                     c.path("pool.world"))[0].vocab
        left = "{c} times desk.paid"
        for op, way, never in (("at least", 1, True), ("more than", 1, True), ("at most", 1, False), ("less than", 1, False),
                               ("at least", -1, False), ("at most", -1, True)):
            for right in (0, 1, 3, 7, 60, 200):
                e = parse_expr(f"({left.format(c='(count of Pay(desk))')}) {op} {right}", vocab.enums, names=vocab.names, grammar=2,
                               cond=True, bound=("desk",))
                want = any(value(left, 3, paid, op, right) == (way > 0) != value(left, n, paid, op, right)
                           for n in range(4, 300) for paid in range(0, 61))
                ways = {}
                polarity(e, way, {"desk": "Desk"}, vocab, ways)
                got = bool(count_mixed(e, ways[id(e)], vocab))
                self.assertFalse(want and (never or not got), (op, way, right))
                self.assertFalse(never and got, (op, way, right))


def value(left, n, paid, op, right):
    a = {"{c} + desk.paid": n + paid, "{c} - desk.paid": n - paid, "desk.paid - {c}": paid - n,
         "({c} times 2) - desk.paid": n * 2 - paid, "larger of {c} and desk.paid": max(n, paid),
         "{c} times desk.paid": n * paid}[left]
    return {"at most": a <= right, "less than": a < right, "at least": a >= right, "more than": a > right,
            "equals": a == right, "is not": a != right}[op]


if __name__ == "__main__":
    unittest.main()
