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
import shutil
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c54_function import EXAMPLES, fixture

from goethe_lang import boundary, whole  # noqa: E402
from goethe_lang.function import declared, load  # noqa: E402
from goethe_lang.lint import count_mixed, load as load_feature, polarity  # noqa: E402
from goethe_lang.syntax import parse_expr  # noqa: E402

POOL = ("pool.goethe", "pool.world")
VOCAB = """vocabulary Line                               owner: human  grammar: 2
type Small is integer unit, between 0 and 12 inclusive
type Tens  is integer unit, between 0 and 60 inclusive, step 10
type Kind  is one of A, B, C

entity Box
  n : Small (changes)
"""
HEAD = "function {name}({params}) : {result}     uses {vocab}  grammar: 2\nunapproved\n\nrequires\n  {requires}\ngives\n"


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
    c.write("line.world", "world line\nvalues Small: 0, 4, 5, 12\nvalues Tens: 0, 60\nbox b1: n 0\n")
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
        for value, shown in (("True", "true"), ("'0'", '"0"'), ("None", "null"), ("0.0", "0.0"), ("[0]", "[0]")):
            with self.subTest(value=value):
                res = self.run_impl("cut.goethe", f"def Cut(total, grade):\n    return {value}\n")
                self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]))
                self.assertIn(shown, str(res["mismatch"]))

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

    def test_table_of_two_branches_keeps_its_mutants(self):
        """구문으로 짝인 두 갈래의 표에는 경계의 변이를 더하지 않는다(기존 사례의 기대 출력이 그대로다). 갈래를 적은 글이
        짝이 아니면 더한다."""
        res = pool(tools(self, "fmt_feature.goethe"), "questions", "fmt_feature.goethe")
        self.assertNotIn("이웃한 갈래", str(res["open"]) + str(res["excluded"]) + str(res["indistinguishable"]))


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
        명제를 함께 적어야 하는데 아직 받지 않는다(PR 의 남은 질문)."""
        c = tools(self, "cut.goethe")
        value = "  when total less than 20: 0\n  when total at least 20: total - Cut(total: total, grade: grade) since "
        self.assertEqual(self.unit(c, value + "Cut.I2\n")["exit"], 0)
        got = pool(c, "audit", "use.goethe")["reliance"]["since"]
        self.assertEqual([(x["branch"], x["how"]) for x in got], [("갈래 1", "type"), ("갈래 2", "explored")])
        self.assertEqual((codes(self.unit(c, value + "guard, Cut.I2\n"))), ["function-form"])

    def test_claims_must_hold_where_used(self):
        """명제는 부른 단위의 check 가 연 입력에서만 확인된다. 넘긴 인자에서 거짓이면 오류다(발견 18)."""
        c = tools(self, "late.goethe", "even.goethe", "sparse.world")
        res = c.run("check", "late.goethe", "--world", c.path("sparse.world"))
        self.assertEqual((res["exit"], codes(res)), (1, ["cited-false"]))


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
        c = tools(self, "bill.goethe", "cut.goethe", "room.goethe")
        c.write("impl.py", ImplTest.GOOD.format(more="pass"))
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


def name_of(emit):
    """펼친 꼴의 내보냄 한 줄에서 사건의 이름('for every line in order.lines: StockReserved(…)' 도)."""
    head = emit.split("(")[0]
    return head.rpartition(": ")[2]


class MixedCountTest(unittest.TestCase):
    """횟수(3 에서 멈춤)와 필드를 한쪽에 섞은 비교의 주의(PR #205 의 넘길 것 6). 멈춘 횟수로 참이고 실제 횟수로 거짓일 수 있는
    비교에만 낸다. 실제 횟수 0~12 와 필드의 값을 모두 넣어 본 답과 견준다."""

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
                    ways = {}
                    polarity(e, 1, {"desk": "Desk"}, vocab, ways)
                    got = bool(count_mixed(e, ways[id(e)], vocab))
                    want = any(value(left, min(n, 3), paid, op, right) and not value(left, n, paid, op, right)
                               for n in range(0, 80) for paid in range(0, 61))
                    if want:        # 놓치지 않는다
                        self.assertTrue(got, text)
                    if not want and op in ("at most", "less than", "at least", "more than"):
                        self.assertFalse(got, text)     # 크기 비교에서는 헛주의도 없다
                    noted += got
        self.assertGreater(noted, 20)


def value(left, n, paid, op, right):
    a = {"{c} + desk.paid": n + paid, "{c} - desk.paid": n - paid, "desk.paid - {c}": paid - n,
         "({c} times 2) - desk.paid": n * 2 - paid, "larger of {c} and desk.paid": max(n, paid)}[left]
    return {"at most": a <= right, "less than": a < right, "at least": a >= right, "more than": a > right,
            "equals": a == right, "is not": a != right}[op]


if __name__ == "__main__":
    unittest.main()
