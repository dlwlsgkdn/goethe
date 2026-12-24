# -*- coding: utf-8 -*-
"""C-60 의 시험. 소유자가 2026-12-23 에 PR #208 의 남은 질문 4 와 10 에 답한 것(결정 313 의 2, 결정 316)의 구현이다.

  cd goethe-lang
  python3 -m unittest tests.test_c60_units

1. `since guard, <단위>.<명제>`: 갈래의 조건과 인용한 명제를 한 목록에 함께 든다.
2. 기능 표의 does 와 emits 칸에서도 `since <단위>.<명제>` 를 든다. 거짓인 인용은 cited-false, 보이지 못한 단위의 근거는 callee-basis 다.
3. 함수와 결정표에도 장부와 승인 기록이 있다.

출력째로 지키는 것은 적합성 사례 c60-* 이다. 여기서는 결과의 판정과 장부의 내용, 그리고 자료의 작은 변형을 본다.
"""
import json
import os
import shutil
import unittest

from tests import conformance
from tests.test_c37_approval import run_tool
from tests.test_c42_review_fixes import Copy, codes, errors, read

from goethe_lang.ledger import NO_LEDGER  # noqa: E402

FIX = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures")
C60, C54 = os.path.join(FIX, "c60"), os.path.join(FIX, "c54", "tools")
LEDGER = conformance.LEDGER
WIDER = ("result at most 20", "result at most 30")       # Cut.I2 를 넓힌다. 이 결정표는 그래도 통과한다
CUT = "total - Cut(total: total, grade: grade)"


def bench(test, *names):
    """어휘 Pool 과 범위 둘, 그리고 names 의 사본. c60 에 없는 이름은 c54/tools 의 것이다."""
    c = Copy(test, ("pool.goethe", "pool.world", "sparse.world"), C54)
    for n in names:
        shutil.copy(os.path.join(C60 if os.path.exists(os.path.join(C60, n)) else C54, n), c.dir)
    return c


def pool(c, *argv, world="pool.world"):
    return c.run(*argv, "--world", world)


def hows(res):
    return [x["how"] for x in res["places"]["checked"]]


def fn(name, params, result, gives, always=(), refuses="", requires="none"):
    """어휘 Pool 을 쓰는 함수의 글. always 의 번호는 I1 부터다."""
    lines = [f"function {name}({params}) : {result}{', refuses ' + refuses if refuses else ''}     uses Pool  grammar: 2",
             "unapproved", "", "requires", "  " + requires, "gives"] + ["  " + g for g in gives] + ["always"]
    for i, a in enumerate(always, 1):
        lines += [f"  I{i}  {a}", "      requires checked"]
    return "\n".join(lines + ([] if always else ["  none"])) + "\n"


class MixedBasisTest(unittest.TestCase):
    """1. guard 와 다른 단위의 명제를 한 since 에 적는다."""

    def test_the_condition_and_the_statement_hold_together(self):
        """조건 하나로도, 명제 하나로도 모자라고 둘을 함께 들어야 담긴다."""
        c = bench(self, "keep.goethe", "cut.goethe")
        for basis, how in (("guard, Cut.I2", "cited"), ("Cut.I2, guard", "cited"), ("Cut.I2", "explored"),
                           ("guard, Cut.I1", "cited"), ("Cut.I1, Cut.I2, guard", "cited")):
            with self.subTest(basis=basis):
                shutil.copy(os.path.join(C60, "keep.goethe"), c.dir)
                res = pool(c.edit("keep.goethe", "guard, Cut.I2", basis), "check", "keep.goethe")
                self.assertEqual((res["exit"], hows(res)[-1]), (0, how))

    def test_only_values_where_the_condition_holds(self):
        """조건이 성립하지 않는 입력은 세지 않는다: Won 61 가지 가운데 20 이상인 41 가지와 등급 둘."""
        res = pool(bench(self, "keep.goethe", "cut.goethe"), "check", "keep.goethe")
        self.assertEqual(res["places"]["checked"][-1]["inputs"], 82)

    def test_table_row(self):
        res = pool(bench(self, "keep_table.goethe", "cut.goethe"), "check", "keep_table.goethe")
        self.assertEqual((res["exit"], hows(res)[-1]), (0, "cited"))

    def test_too_weak_falls_back_to_the_opened_inputs(self):
        """함께 들어도 모자라면 인용 하나일 때처럼 탐색으로 확인하고 그렇게 적는다(결정 111)."""
        res = pool(bench(self, "keep_low.goethe", "cut.goethe"), "check", "keep_low.goethe")
        self.assertEqual((res["exit"], hows(res)[-1]), (0, "explored"))

    def test_the_condition_alone_guards_the_call(self):
        """requires 가 있거나 거절하는 단위의 부름은 조건이 보장해야 한다. 명제를 함께 들어도 since guard 하나일 때와 같은 판정이다."""
        for name, callee, text in (("ask_needy", "needy", "requires 가 거짓"), ("ask_picky", "picky", "거절")):
            unit = callee.capitalize()
            for low, exit_ in ((9, 1), (10, 0)):
                for basis in (f"guard, {unit}.I1", "guard"):
                    with self.subTest(name=name, low=low, basis=basis):
                        c = bench(self, name + ".goethe", callee + ".goethe")
                        for a, b in (("less than 9", f"less than {low}"), ("at least 9", f"at least {low}"),
                                     (f"guard, {unit}.I1", basis)):
                            c.edit(name + ".goethe", a, b)
                        res = pool(c, "check", name + ".goethe")
                        self.assertEqual(res["exit"], exit_)
                        if exit_:
                            self.assertTrue(any(text in d["message"] for d in errors(res)))

    # 11 이 빈틈이고 두 범위 모두 11 을 열지 않는다
    HOLE = fn("Hole", "total: Won", "Won", ["when total less than 11: 0", "when total at least 12: 10"])

    def test_an_undefined_condition_is_told_even_when_it_falls_back(self):
        """명제가 모자라 탐색으로 물러나는 갈래에서도, 조건이 정해지지 않는 선언된 입력은 since guard 하나일 때처럼 알린다(독립 검토)."""
        when = ["when Hole(total: total) equals 0: {0}", "when Hole(total: total) equals 10: {0}"]
        low = fn("Low", "total: Won, other: Won", "Won", ["when total less than 30: 0", "when total at least 30: 10"],
                 ["result at most total", "result at most 20"])
        big = fn("Big", "total: Won", "yes or no", ["total at least 30"],
                 ["result equals yes exactly when total at least 30"])
        for why, unit, text, params, result, other, value in (
                ("open", "low", low, "total: Won", "Won", "0", "total - Low(total: total, other: 0) since {}Low.I2"),
                ("too-many", "low", low, "total: Won, other: Won", "Won", "0",
                 "total - Low(total: total, other: other) since {}Low.I1"),
                ("kind", "big", big, "total: Won", "yes or no", "no", "(Big(total: total) equals yes) since {}Big.I1")):
            for guard, exit_ in (("guard, ", 1), ("", 0)):      # 명제만 든 것의 예전 판정은 그대로다
                with self.subTest(why=why, guard=guard):
                    c = bench(self).write("hole.goethe", self.HOLE).write(unit + ".goethe", text)
                    c.write("ask.goethe", fn("Ask", params, result, [when[0].format(value.format(guard)),
                                                                     when[1].format(other)]))
                    res = pool(c, "check", "ask.goethe")
                    self.assertEqual(res["exit"], exit_, res["diagnostics"])
                    if exit_:
                        self.assertIn("(total 11)", errors(res)[0]["message"])

    def test_the_call_is_taken_on_the_whole(self):
        """requires 가 있거나 거절하는 단위의 부름이 그 단위의 빈틈이나 거절 갈래와의 겹침에 닿으면 since guard 하나일 때처럼 오류다
        (독립 검토)."""
        for name, callee, low, text in (
                ("빈틈", fn("Pick", "total: Won", "Won", ["when total less than 11: refused Small", "when total at least 12: 0"],
                          ["result at most total"], "Small"), 11, "0개"),
                ("겹침", fn("Pick", "total: Won", "Won", ["when total less than 13: refused Small", "when total at least 12: 0"],
                          ["result at most total"], "Small"), 12, "2개"),
                ("requires", fn("Pick", "total: Won", "Won", ["when total less than 21: 0", "when total at least 22: 10"],
                                ["result at most total"], requires="total at least 5"), 5, "0개")):
            for basis in ("guard, Pick.I1", "guard"):
                with self.subTest(name=name, basis=basis):
                    c = bench(self).write("pick.goethe", callee)
                    c.write("pool.world", "world pool\n  values Won: 0, 10, 30, 60\n")
                    c.write("ask.goethe", fn("Ask", "total: Won", "Won", [
                        f"when total less than {low}: 0", f"when total at least {low}: Pick(total: total) since {basis}"]))
                    self.assertEqual(pool(c, "check", "pick.goethe")["exit"], 0)
                    res = pool(c, "check", "ask.goethe")
                    self.assertEqual(res["exit"], 1)
                    self.assertIn(f"맞는 갈래가 {text}", errors(res)[0]["message"])

    def test_the_inner_call_is_not_told_to_add_guard(self):
        """같은 단위를 겹쳐 부른 값에서 since guard 를 적으라는 안내는 since 가 바로 감싼 부름에만 낸다(독립 검토)."""
        c = bench(self, "ask_bare.goethe", "needy.goethe")
        c.edit("ask_bare.goethe", "Needy(total: total) since", "Needy(total: Needy(total: total)) since")
        got = [d["message"] for d in errors(pool(c, "check", "ask_bare.goethe")) if d["code"] == "requires-since"]
        self.assertEqual([("since guard 를 적습니다" in m, "안쪽" in m) for m in got], [(True, False), (False, True)])

    def test_a_statement_alone_does_not_guard_the_call(self):
        res = pool(bench(self, "ask_bare.goethe", "needy.goethe"), "check", "ask_bare.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["requires-since"]))
        self.assertIn("since guard 를 적습니다", errors(res)[0]["message"])

    def test_guard_needs_a_condition(self):
        """갈래 없는 gives 에는 목록 안의 guard 도 적지 못한다."""
        c = bench(self, "owed.goethe", "even.goethe").edit("owed.goethe", "since Even.I1", "since guard, Even.I1")
        res = pool(c, "check", "owed.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-form"]))

    def test_a_false_statement_is_still_false(self):
        """조건이 성립하는 열거한 입력에서 명제가 거짓이면 섞은 목록에서도 cited-false 다."""
        c = bench(self, "keep.goethe", "cut.goethe", "even.goethe").edit(
            "keep.goethe", CUT + " since guard, Cut.I2", "total - Even(total: total) since guard, Even.I1")
        self.assertIn("cited-false", codes(pool(c, "check", "keep.goethe")))
        self.assertEqual(codes(pool(c, "check", "keep.goethe", world="sparse.world")), [])


class FeatureRowTest(unittest.TestCase):
    """2. 기능 표의 칸에서 부른 단위의 명제를 든다."""

    def test_passes_in_does_and_emits(self):
        res = pool(bench(self, "till.goethe", "cut.goethe"), "check", "till.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_false_at_a_passed_argument(self):
        """값이 담기더라도 인용한 명제가 그 행이 넘긴 인자에서 거짓이면 오류다. 장면이 함께 나온다. 거짓인 인자를 열지 않는
        범위에서는 통과한다(그 값까지는 보지 않은 것이다)."""
        c = bench(self, "till_false.goethe", "even.goethe")
        res = pool(c, "check", "till_false.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["cited-false"]))
        self.assertEqual(errors(res)[0]["params"]["ref"], "Even.I1")
        self.assertEqual(pool(c, "check", "till_false.goethe", world="sparse.world")["exit"], 0)

    def test_false_in_emits(self):
        c = bench(self, "till_false.goethe", "even.goethe")
        c.write("till_false.goethe", read(c.path("till_false.goethe")).replace("since Even.I1", "").replace(
            "amount: total", "amount: (larger of 0 and (total - Even(total: total))) since guard, Even.I1"))
        self.assertEqual(codes(pool(c, "check", "till_false.goethe")), ["cited-false"])

    def test_unknown_and_uncalled(self):
        for name, words in (("till_uncalled", "그 since 가 감싼 식이 부르지 않습니다"), ("till_unknown", "명제 I9 이(가) 없습니다")):
            with self.subTest(name=name):
                res = pool(bench(self, name + ".goethe", "cut.goethe"), "check", name + ".goethe")
                self.assertEqual((res["exit"], codes(res)), (1, ["since-unknown"]))
                self.assertIn(words, errors(res)[0]["message"])

    def test_the_basis_of_the_called_unit(self):
        """인용한 단위의 근거가 이 범위에서 서지 않으면 callee-basis 다(결정 314)."""
        c = bench(self, "till_owed.goethe", "owed.goethe", "even.goethe")
        self.assertIn("callee-basis", codes(pool(c, "check", "till_owed.goethe")))
        self.assertEqual(pool(c, "check", "till_owed.goethe", world="sparse.world")["exit"], 0)

    def test_the_basis_is_not_a_guard_for_requires(self):
        """requires 가 있는 단위를 부르는 칸은 명제만 들면 예전처럼 오류이고, guard 를 함께 들면 된다."""
        c = bench(self, "till.goethe", "cut.goethe", "needy.goethe")
        text = read(c.path("till.goethe"))
        for basis, exit_ in (("Needy.I1", 1), ("guard, Needy.I1", 0)):
            with self.subTest(basis=basis):
                c.write("till.goethe", text.replace(CUT + " since guard, Cut.I2", "Needy(total: total) since " + basis))
                res = pool(c, "check", "till.goethe")
                self.assertEqual((res["exit"], codes(res)), (exit_, ["requires-since"] * exit_))

    def test_a_feature_of_the_same_name_is_still_a_feature(self):
        """같은 폴더에 그 이름의 기능이 있으면 예전처럼 다른 기능의 문장으로 보고 확인하지 않는다(독립 검토). 그 이름의 단위는 어휘가 달라
        이 기능이 부를 수 없다."""
        c = bench(self, "till.goethe", "cut.goethe")
        text = read(c.path("till.goethe"))
        plain = text.replace(CUT + " since guard, Cut.I2", "{does}").replace(CUT + " since Cut.I1, I1", "total")
        c.write("cut_feature.goethe", plain.replace("feature Till ", "feature Cut ").replace("{does}", "total"))
        c.write("other.goethe", read(c.path("pool.goethe")).replace("vocabulary Pool", "vocabulary Other"))
        c.edit("cut.goethe", "uses Pool", "uses Other")
        c.write("till.goethe", plain.replace("{does}", "total since guard, Cut.I1"))
        res = pool(c, "check", "till.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        os.remove(c.path("cut_feature.goethe"))     # 기능이 없으면 그 이름은 단위의 것이다
        self.assertEqual(codes(pool(c, "check", "till.goethe")), ["since-unknown"])


LIFE = {"box.goethe": """vocabulary Box                                owner: human  grammar: 2
type Small is integer, between 0 and 9 inclusive

entity Shelf
  sku : Sku
entity Line
  sku      : Sku
  quantity : Small
entity Bin
  state : one of Idle, Shut
  held  : Small (changes)
  lines : list of Line

event Put(bin, n: Small)
event Told(bin, line, n: Small)
event Shown(bin)
""", "box.world": "world box\n  values Small: 0, 4, 5, 9\n  shelf A:\n  bin b1: held 0, A x 2\n",
        "down.goethe": """function Down(n: Small) : Small     uses Box  grammar: 2
-- I1 은 5 아래에서만 참이다
unapproved

requires
  none
gives
  when n less than 5: 0
  when n at least 5: 6
always
  I1  whenever n less than 5: result at most n
      requires checked
""", "life.goethe": """feature Life                                  uses Box  grammar: 2
unapproved

assumes
  none

observes
  received : Put
  emitted  : Told
  state    : Bin.state, Bin.held

lifecycle Bin.state     resting: Idle, Shut
  | # | in   | on  | when | next | does                   | emits                                                  |
  | 1 | Idle | Put | any  | Shut | bin.held becomes {does} | for every line in bin.lines: Told(line: line, n: {emits}) |
  | 2 | Shut | Put | ignored |

always
  none

within
  none

delegated
  none

outside
  none
"""}


class LifecycleRowTest(unittest.TestCase):
    """2. 생애 주기 표의 행과 for every 로 내보내는 사건에서도 같다."""

    def life(self, does="n", emits="n"):
        c = Copy(self)
        for name, text in LIFE.items():
            c.write(name, text)
        c.write("life.goethe", LIFE["life.goethe"].format(does=does, emits=emits))
        return c.check("life.goethe", "--world", "box.world")

    def test_rows(self):
        for value, got in (("Down(n: n) since Down.I1", []), ("n since Down.I1", ["since-unknown"]),
                           ("Down(n: n) since Down.I7", ["since-unknown"])):
            for where in ("does", "emits"):
                with self.subTest(value=value, where=where):
                    self.assertEqual(codes(self.life(**{where: value})), got)

    def test_false(self):
        """명제를 거짓으로 만들면(5 를 넘기면 6) 두 자리 모두 그 행의 cited-false 다."""
        old = LIFE["down.goethe"]
        self.addCleanup(LIFE.__setitem__, "down.goethe", old)
        LIFE["down.goethe"] = old.replace("whenever n less than 5: result at most n", "result at most n")
        for where in ("does", "emits"):
            with self.subTest(where=where):
                res = self.life(**{where: "Down(n: n) since Down.I1"})
                [d] = [d for d in errors(res) if d["code"] == "cited-false"]
                self.assertEqual((d["location"]["section"], d["location"]["row"], bool(d["trace"])), ("lifecycle", "1", True))


    POS = """function Pos(n: Small) : Small     uses Box  grammar: 2
-- I1 은 0 에서만 거짓이다
unapproved

requires
  none
gives
  n
always
  I1  result at least 1
      requires checked
"""

    def pos(self, rows, world="4, 5, 9"):
        """생애 주기의 표가 rows 이고 함수 Pos 를 부르는 기능의 사본."""
        c = Copy(self)
        for name in ("box.goethe", "box.world"):
            c.write(name, LIFE[name].replace("0, 4, 5, 9", world))
        head, rest = LIFE["life.goethe"].split("  | 1 |")
        c.write("life.goethe", head + "\n".join(rows) + rest[rest.index("\n\nalways"):]).write("pos.goethe", self.POS)
        return c

    def test_a_mutation_is_not_dismissed_by_the_citation(self):
        """questions 는 인용만 거짓이 된 변이(여기서는 1 행이 held 를 바꾸지 않아 2 행이 0 을 넘김)를 기각하지 않고 사람에게 묻는다.
        함수와 결정표의 questions 와 같다(독립 검토)."""
        got = []
        for since in (" since Pos.I1", ""):
            c = self.pos(["  | 1 | Idle | Put | any | Shut | bin.held becomes n | nothing |",
                          "  | 2 | Shut | Put | any | Idle | bin.held becomes Pos(n: bin.held)" + since + " | nothing |"])
            c.edit("life.goethe", "  emitted  : Told\n", "")
            res = c.check("life.goethe", "--world", "box.world")
            self.assertEqual(res["exit"], 0, res["diagnostics"])
            res = c.run("questions", "life.goethe", "--world", "box.world")
            got.append([(q["target"], q["change"]) for q in res["open"]])
        self.assertTrue([q for q in got[0] if "does bin.held" in q[0]])
        self.assertEqual(got[0], got[1])

    def test_false_because_of_a_saturated_count(self):
        """넘긴 인자가 포화된 횟수(상한 3)를 읽어 난 것이면 값이 정해지지 않는 걸음처럼 그 말을 덧붙인다. 판정은 그대로다(독립 검토)."""
        shown, told = "(count of Shown(bin))", "(count of Told(bin))"
        #  둘째 행에서 Shown 은 Told 보다 늘 하나 많다. 포화되면 둘이 같아져 0 을 넘긴다. 그 0 이 실제 횟수로도 나는 쪽은 덧붙이지 않는다
        for arg, noted in ((f"{shown} - {told}", True), (f"larger of 0 and (2 - {told})", False)):
            with self.subTest(arg=arg):
                c = self.pos(["  | 1 | Idle | Put | any | Shut | nothing | Shown() |",
                              f"  | 2 | Shut | Put | any | Idle | bin.held becomes Pos(n: {arg}) since Pos.I1 "
                              "| for every line in bin.lines: Told(line: line, n: n) |"], "4")
                c.edit("life.goethe", "emitted  : Told", "emitted  : Told, Shown")
                res = c.check("life.goethe", "--world", "box.world")
                [d] = [d for d in errors(res) if d["code"] == "cited-false"]
                self.assertEqual((res["exit"], "포화된 횟수 Shown(b1)" in d["message"]), (1, noted), d["message"])


def ledger(c):
    with open(c.path(LEDGER), encoding="utf-8") as fh:
        return json.load(fh)


class LedgerTest(unittest.TestCase):
    """3. 함수와 결정표의 check 와 test 가 장부에 적고 audit 이 다시 만들어 견준다."""

    def setUp(self):
        old = os.environ.pop(NO_LEDGER, None)
        if old is not None:
            self.addCleanup(os.environ.__setitem__, NO_LEDGER, old)

    def cut(self, *more):
        """check 와 test 를 통과한 결정표 Cut 의 사본."""
        c = bench(self, "cut.goethe", "cut_ok.py", *more)
        self.assertEqual(pool(c, "check", "cut.goethe")["exit"], 0)
        res = pool(c, "test", "cut.goethe", "--impl", "cut_ok.py")
        self.assertEqual((res["exit"], res["evidence"]["kind"]), (0, "tested"))
        return c

    def test_written_entry(self):
        entry = ledger(self.cut())["Cut"]
        self.assertEqual(sorted(entry), ["items", "spec_hash", "tested_impl"])
        self.assertEqual(sorted(entry["items"]), ["I1", "I2"])
        self.assertEqual(entry["items"]["I1"]["checked"], "checked up to pool")
        self.assertEqual(entry["items"]["I1"]["tested"], f"tested 12 cases, cut_ok.py@{entry['tested_impl']['hash']}")
        self.assertEqual(sorted(entry["tested_impl"]), ["hash", "path"])

    def test_failure_writes_nothing(self):
        c = bench(self, "owed.goethe", "even.goethe", "cut.goethe", "cut_edge.py")
        res = pool(c, "check", "owed.goethe")
        self.assertEqual((res["exit"], res["evidence"]), (1, None))
        res = pool(c, "test", "cut.goethe", "--impl", "cut_edge.py")
        self.assertEqual((res["exit"], res["evidence"]), (1, None))
        self.assertFalse(os.path.exists(c.path(LEDGER)))

    def test_shares_the_file_with_features(self):
        """기능과 단위가 한 장부에 저마다의 이름으로 적고 서로의 항목을 지우지 않는다."""
        c = self.cut("till.goethe")
        self.assertEqual(pool(c, "check", "till.goethe")["exit"], 0)
        self.assertEqual(sorted(ledger(c)), ["Cut", "Till"])

    def test_no_ledger(self):
        os.environ[NO_LEDGER] = "1"
        self.addCleanup(os.environ.pop, NO_LEDGER, None)
        c = bench(self, "cut.goethe")
        self.assertEqual(pool(c, "check", "cut.goethe")["exit"], 0)
        self.assertFalse(os.path.exists(c.path(LEDGER)))

    def test_broken_ledger(self):
        c = bench(self, "cut.goethe").write(LEDGER, "{")
        for command in ("check", "audit"):
            with self.subTest(command=command):
                res = pool(c, command, "cut.goethe")
                self.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]))

    def audit(self, c, exit_=0):
        res = pool(c, "audit", "cut.goethe")
        self.assertEqual(res["exit"], exit_, res["diagnostics"])
        return res

    def test_audit_makes_it_again(self):
        res = self.audit(self.cut())
        self.assertEqual((res["verified"], res["stale"], res["void"], res["voids"]), (["checked", "tested"], None, None, []))
        self.assertEqual([len(r["evidence"]) for r in res["rows"]], [2, 2])

    def test_audit_without_a_ledger_still_passes(self):
        """예전에 통과하던 audit 은 장부가 없어도 통과한다. checked 는 그 자리에서 만든다."""
        res = self.audit(bench(self, "cut.goethe"))
        self.assertEqual((res["verified"], [r["evidence"] for r in res["rows"]]), (["checked"], [["checked up to pool"]] * 2))

    def test_changed_statement_makes_it_stale(self):
        """단위의 진술이나 그 단위가 부르는 단위의 진술이 바뀌면 장부의 증거는 다른 판의 것이다."""
        c = self.cut("bill.goethe")
        self.assertEqual(pool(c, "check", "bill.goethe")["exit"], 0)
        c.edit("cut.goethe", *WIDER)
        res = self.audit(c)
        self.assertEqual((res["stale"]["code"], res["verified"]), ("ledger-stale", ["checked"]))
        res = pool(c, "audit", "bill.goethe")
        self.assertEqual((res["exit"], res["stale"]["code"]), (0, "ledger-stale"))

    def test_changed_or_missing_implementation(self):
        for change, reason in ((lambda c: c.append("cut_ok.py", "# 바뀜\n"), "바뀌었습니다"),
                               (lambda c: os.remove(c.path("cut_ok.py")), "cut_ok.py")):
            c = self.cut()
            change(c)
            res = self.audit(c)
            self.assertEqual((res["void"]["code"], res["verified"]), ("tested-void", ["checked"]))
            self.assertIn(reason, res["void"]["message"])

    def test_forged_entries(self):
        """장부를 손으로 고쳐도 보고에는 다시 만든 것만 남는다."""
        for kind, code in (("checked", "checked-void"), ("tested", "tested-void")):
            with self.subTest(kind=kind):
                c = self.cut()
                led = ledger(c)
                led["Cut"]["items"]["I1"][kind] = "checked up to everything"
                res = self.audit(c.write(LEDGER, json.dumps(led)))
                self.assertEqual([d["code"] for d in res["voids"]], [code])
                self.assertNotIn("checked up to everything", str(res["rows"]))

    def test_forged_test_of_a_wrong_implementation(self):
        """틀린 구현의 해시를 적어 넣어도 다시 돌린 test 가 통과하지 못하면 무효다."""
        c = self.cut("cut_edge.py")
        led = ledger(c)
        from goethe_lang.ledger import file_hash
        led["Cut"]["tested_impl"] = {"path": "cut_edge.py", "hash": file_hash(c.path("cut_edge.py"))}
        res = self.audit(c.write(LEDGER, json.dumps(led)))
        self.assertEqual(([d["code"] for d in res["voids"]], res["verified"]), (["tested-void"], ["checked"]))

    def test_the_failure_of_a_called_unit_is_not_forgery(self):
        """부른 단위의 check 가 실패하면 이 단위도 미달이지만, 손대지 않은 장부를 무효라 하지 않는다(독립 검토). 고친 장부는 무효다."""
        c = bench(self, "even.goethe")
        c.write("ask.goethe", fn("Ask", "total: Won", "Won", ["Even(total: total)"], ["result at least 0"]))
        self.assertEqual(pool(c, "check", "ask.goethe")["exit"], 0)
        res = pool(c, "audit", "ask.goethe")
        self.assertEqual((res["exit"], res["voids"], res["verified"], res["rows"][0]["evidence"]), (1, [], [], []))
        led = ledger(c)
        led["Ask"]["items"]["I1"]["checked"] = "checked up to everything"
        res = pool(c.write(LEDGER, json.dumps(led)), "audit", "ask.goethe")
        self.assertEqual([d["code"] for d in res["voids"]], ["checked-void"])

    def test_the_order_of_the_diagnostics(self):
        """--json 의 diagnostics 는 사람용 출력에 나오는 차례대로다. 장부의 주의가 명제의 오류보다 먼저다(독립 검토)."""
        c = self.cut()
        res = pool(c.edit("cut.goethe", WIDER[0], "result at most 5"), "audit", "cut.goethe")
        self.assertEqual([d["code"] for d in res["diagnostics"]][:2], ["ledger-stale", "decision-always"])

    def test_a_broken_entry_names_the_unit(self):
        """꼴이 어긋난 항목의 글은 그것을 함수나 결정표라 부른다(독립 검토). 기능의 글은 그대로다."""
        c = self.cut("till.goethe")
        self.assertEqual(pool(c, "check", "till.goethe")["exit"], 0)
        led = ledger(c)
        for name, entry, words in (("Cut", {}, "결정표 Cut 의 items"), ("Cut", [], "결정표 Cut 의 항목"),
                                   ("Cut", {**led["Cut"], "tested_impl": None}, "결정표 Cut 의 tested_impl"),
                                   ("Till", {}, "기능 Till 의 items")):
            for command in ("check", "audit"):
                with self.subTest(name=name, entry=entry, command=command):
                    c.write(LEDGER, json.dumps({**led, name: entry}))
                    res = pool(c, command, name.lower() + ".goethe")
                    self.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]))
                    self.assertIn(words, errors(res)[0]["message"])

    def test_unit_without_statements(self):
        """명제가 없는 단위는 적을 문장이 없다. 결과의 evidence 는 빈 목록이고 글이 그렇게 말하며, 장부를 만들거나 고치지 않는다."""
        c = bench(self, "keep_low.goethe", "cut.goethe")
        res = pool(c, "check", "keep_low.goethe")
        self.assertEqual((res["exit"], res["evidence"]["statements"]), (0, []))
        self.assertFalse(os.path.exists(c.path(LEDGER)))
        self.assertEqual(pool(c, "check", "cut.goethe")["exit"], 0)
        self.assertEqual(pool(c, "check", "keep_low.goethe")["exit"], 0)
        self.assertEqual(sorted(ledger(c)), ["Cut"])
        self.assertIsNone(pool(c, "audit", "keep_low.goethe", world="sparse.world")["stale"])


class ApprovalTest(unittest.TestCase):
    """3. 단위의 승인 기록. 여기의 기록은 모두 합성한 시험 자료다."""

    def audit(self, record=None, unit="bill"):
        c = bench(self, "bill.goethe", "cut.goethe")
        if record:
            shutil.copy(os.path.join(C60, record + ".approval"), c.path(unit + ".approval"))
        return c, pool(c, "audit", unit + ".goethe")

    def test_missing_record_is_a_note(self):
        _, res = self.audit()
        self.assertEqual((res["exit"], res["unbound"]["code"], res["approval_record"]["exists"]), (0, "approval-unbound", False))

    def test_matching_record(self):
        for unit in ("bill", "cut"):
            with self.subTest(unit=unit):
                _, res = self.audit(unit, unit)
                self.assertEqual((res["exit"], res["unbound"], res["approval_stale"]), (0, None, None))
                self.assertTrue(res["approval_record"]["bound"])

    def test_changed_after_approval(self):
        """단위의 진술, 어휘, 범위, 부르는 단위 가운데 하나가 바뀌면 실패다."""
        for change, old, new in (("bill.goethe", "result at most total", "result at most 60"), ("cut.goethe", *WIDER),
                                 ("pool.goethe", "event Waved(desk)", "event Waved(desk, amount: Won)"),
                                 ("pool.world", "values Won: ", "values Won: 5, ")):
            with self.subTest(change=change):
                c, res = self.audit("bill")
                self.assertEqual(res["exit"], 0)
                res = pool(c.edit(change, old, new), "audit", "bill.goethe")
                self.assertEqual((res["exit"], codes(res)), (1, ["approval-stale"]))
                self.assertIn("이 단위가 부르는 함수나 결정표", errors(res)[0]["message"])

    def test_the_approval_line_is_not_hashed(self):
        """승인 줄을 고치는 것(질문 수를 적는 것)은 승인의 해시를 바꾸지 않는다. 기능의 것과 같다."""
        c, _ = self.audit("bill")
        res = pool(c.edit("bill.goethe", "0 questions", "2 questions"), "audit", "bill.goethe")
        self.assertEqual((res["exit"], res["approval_record"]["bound"]), (0, True))

    def test_unapproved_does_not_read_the_record(self):
        """승인 줄이 없으면 기록을 보지 않는다. 기능의 것과 같다."""
        c, _ = self.audit("bill")
        res = pool(c.edit("bill.goethe", "approved: human, 0 questions", "unapproved"), "audit", "bill.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["unapproved"]))
        self.assertIsNone(res["approval_stale"])

    def test_broken_record(self):
        c, _ = self.audit()
        res = pool(c.write("bill.approval", "zzz\n"), "audit", "bill.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["approval-syntax"]))


class ApprovalCommandTest(unittest.TestCase):
    """소유자가 승인 기록을 쓰는 명령(tools/write_approval.py)이 함수 파일과 결정표 파일도 받는다. 임시 폴더의 사본에서만 돌린다."""

    def write(self, *names, unit="bill.goethe"):
        c = bench(self, *names)
        os.rename(c.path("pool.world"), c.path("small.world"))      # 승인은 같은 폴더의 small.world 에 묶인다
        return c, run_tool(c.path(unit), "--by", "시험", "--questions", "0", "--date", "2026-12-24")

    def test_the_audit_binds_the_record(self):
        for unit in ("bill", "cut"):
            with self.subTest(unit=unit):
                c, (code, out, err) = self.write("bill.goethe", "cut.goethe", unit=unit + ".goethe")
                self.assertEqual((code, err), (0, ""))
                self.assertIn("승인 기록을 썼습니다", out)
                res = c.run("audit", unit + ".goethe")
                self.assertEqual((res["exit"], res["approval_record"]["bound"]), (0, True))
                c.edit("cut.goethe", *WIDER)        # 진술이 바뀌면 그 기록은 낡는다
                self.assertEqual(codes(c.run("audit", unit + ".goethe")), ["approval-stale"])

    def test_refuses_what_a_feature_would_be_refused(self):
        """승인 줄이 없거나 읽을 때 오류가 있으면 쓰지 않는다."""
        for names, unit, words in ((("keep.goethe", "cut.goethe"), "keep.goethe", "approved 줄이 없습니다"),
                                   (("bill.goethe",), "bill.goethe", "Cut")):
            with self.subTest(unit=unit):
                c, (code, out, err) = self.write(*names, unit=unit)
                self.assertEqual((code, out), (2, ""))
                self.assertIn(words, err)
                self.assertEqual([n for n in os.listdir(c.dir) if n.endswith(".approval")], [])


class NoNewRecordsTest(unittest.TestCase):
    """제품과 예시의 함수와 결정표에 새 승인 기록을 두지 않았다(소유자의 지시). 기록은 사람이 쓴다."""

    def test_records_in_the_repository(self):
        repo = os.path.join(conformance.GOETHE_LANG, os.pardir)
        got = set()
        for top in ("goethe-lang/prototype", "goethe-lang/docs", "goethe-playground"):
            self.assertTrue(os.path.isdir(os.path.join(repo, top)))
            for here, _, names in os.walk(os.path.join(repo, top)):
                got |= {os.path.relpath(os.path.join(here, n), repo) for n in names if n.endswith(".approval")}
        self.assertEqual(got, {"goethe-lang/prototype/place_order.approval",
                               "goethe-lang/docs/language/examples/ch13/share_basket.approval"})


if __name__ == "__main__":
    unittest.main()
