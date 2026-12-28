# -*- coding: utf-8 -*-
"""2단계의 마의 포매터(명령 fmt, goethe_lang/formatter.py. C-54 마, 제안 문서 10절과 발견 23의 나머지).

  cd goethe-lang
  python3 -m unittest tests.test_c54_format

표준형으로 바꿔 쓴 앞뒤의 뜻이 같음을 보인다(PR #205 의 남은 질문 8 의 (라). 소유자가 2026-12-22 에 정함).
- 뜻: 식의 모양을 모두 만들어(깊이 2 는 전수, 그보다 깊은 것은 씨앗을 고정한 무작위) 입력마다 견준다. 값이 정해지지 않는
  항(0 으로 나눔)을 섞으므로, 어느 항을 평가하는지와 그 차례가 달라져도 드러난다.
- 멱등: 표준형의 표준형은 그대로다. 왕복: 쓴 글을 다시 읽으면 같은 식이다.
- 구문 짝(G 와 not (G))은 바꾼 뒤에도 짝이다.
- 저장소의 예시와 고정 자료를 통째로 바꿔 쓰고, 바꿔 쓴 파일의 check 가 원본과 글자까지 같다.
"""
import itertools
import json
import os
import random
import shutil
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c54_function import EXAMPLES, fixture

from goethe_lang import formatter  # noqa: E402
from goethe_lang.errors import WDViolation  # noqa: E402
from goethe_lang.formatter import WRITE, canon, pair  # noqa: E402
from goethe_lang.function import load  # noqa: E402
from goethe_lang.model import ev  # noqa: E402
from goethe_lang.numeric import resolve_calls  # noqa: E402
from goethe_lang.syntax import parse_expr  # noqa: E402

POOL = ("pool.goethe", "pool.world")
NAMES = ("total", "grade")
# 참, 거짓, 값이 정해지지 않음이 입력마다 갈리는 항들. 앞의 넷은 같은 식을 값과 견주어 규칙 5 를 타고, 마지막은 total 이 0 이면
# 0 으로 나누어 값이 정해지지 않는다
ATOMS = ("total equals 0", "total is one of 1, 2", "grade equals Basic", "grade is one of Basic, Gold", "total at least 2",
         "(remainder of 4 by total) equals 0")
# check 의 결과에서 식의 글과 줄 번호가 드는 키. 표준형으로 바꾸면 글이 바뀌고, 두 줄에 적힌 문장이 한 줄이 된다
SAID = ("spec_hash", "message", "text", "expr", "params", "range", "line")
INPUTS = [{"total": t, "grade": g} for t in range(4) for g in ("Basic", "Gold")]


def join(op, a, b):
    return {"and": ("and", a, b), "or": ("or", a, b), "implies": ("implies", a, b), "iff": ("iff", a, b),
            "not": ("not", a)}[op]


GYM = """vocabulary Gym                                owner: human  grammar: 2
type Won   is integer KRW, between 0 and 60 inclusive
type Grade is one of Basic, Gold

entity Locker
  state : one of Free, Taken, Broken (changes)

entity Visit
  state  : one of Waiting, Inside, Gone
  locker : Locker
  paid   : Won (changes)

event Enter(visit, total: Won, grade: Grade)
event Opened(visit)
event Closed(visit)
"""
GYM_WORLD = "world gym\nvalues Won: 0, 9, 10, 60\nlocker k1: state Free\nvisit v1: locker k1, paid 0\n"
VISIT = """feature GymVisit                              uses Gym  grammar: 2
unapproved

assumes
  none

observes
  received : Enter
  emitted  : Opened, Closed
  state    : Visit.state, Visit.paid, Locker.state

lifecycle Visit.state                         resting: Waiting, Inside, Gone
  | # | in              | on    | when | next   | does                     | emits    |
  | 1 | Waiting, Inside | Enter | {g}  | Inside | nothing                  | Opened() |
  | 2 | Waiting         | Enter | {n}  | Inside | visit.paid becomes total | Closed() |
  | 3 | Inside          | Enter | {n}  | Gone   | visit.paid becomes total | Closed() |
  | 4 | Gone            | Enter | ignored |
  requires checked

always
  I1  {always}
      requires checked

within
  I2  within 1 days of Opened(visit): {within}
      requires checked

delegated
  none

outside
  none
"""


class CanonTest(unittest.TestCase):
    """식 하나의 표준형."""

    def setUp(self):
        c = fixture(self, "tools", POOL + ("cut.goethe",))
        self.f, _ = load(c.path("cut.goethe"), c.path("pool.world"))
        self.v = self.f.vocab

    def parse(self, text):
        return parse_expr(text, self.v.enums, names=self.v.names, grammar=2, cond=True, bound=NAMES)

    def value(self, e, env):
        try:
            return bool(ev(resolve_calls(e, self.v, {}), env, self.f.view()))
        except WDViolation:
            return "정해지지 않음"

    def same(self, e, times=INPUTS):
        c = canon(e, self.v)
        for env in times:
            self.assertEqual(self.value(e, env), self.value(c, env), (WRITE(e), WRITE(c), env))
        return c

    def test_rules(self):
        """머리말의 규칙 여섯. 적힌 글 → 표준형의 글."""
        for text, want in (
                ("not (not (total at least 2))", "total at least 2"),
                ("not (not (not (total at least 2)))", "not (total at least 2)"),
                ("not ((not (total at least 2)) and (not (grade equals Gold)))",
                 "either (total at least 2) or (grade equals Gold)"),
                ("not ((not (total at least 2)) and (not (grade equals Gold)) and (not (total equals 1)))",
                 "either (total at least 2) or (either (grade equals Gold) or (total equals 1))"),
                ("either (either (total at least 2) or (grade equals Gold)) or (total equals 1)",
                 "either (total at least 2) or (either (grade equals Gold) or (total equals 1))"),
                ("(total at least 1) and ((total at most 9) and (grade equals Gold))",
                 "(total at least 1) and (total at most 9) and (grade equals Gold)"),
                ("either (total equals 1) or (total equals 2)", "total is one of 1, 2"),
                ("either (total is one of 1, 2) or (either (total equals 2) or (total equals 5))", "total is one of 1, 2, 5"),
                ("either (total equals 1) or (either (grade equals Gold) or (total equals 2))",
                 "either (total equals 1) or (either (grade equals Gold) or (total equals 2))"),
                ("Cut(grade: grade, total: total) at least 1", "Cut(total: total, grade: grade) at least 1"),
                ("(((total))) at least ((1))", "total at least 1"),
                ("(not (total at least 1)) and (((grade equals Gold)))", "not (total at least 1) and (grade equals Gold)")):
            with self.subTest(text=text):
                e = self.parse(text)
                self.assertEqual(WRITE(self.same(e)), want)

    def test_not_rewritten(self):
        """뜻이 같더라도 규칙에 없는 것은 그대로 둔다. 부정은 비교 안으로 들어가지 않고, 항의 차례는 바뀌지 않는다."""
        for text in ("not (total at least 2)", "not ((total at least 2) and (grade equals Gold))",
                     "not (not (total at least 2) and (grade equals Gold))",
                     "either (grade equals Gold) or (total at least 2)", "either (total equals 1) or (total at least 2)",
                     "whenever total equals 0: grade equals Gold", "total equals 0 exactly when grade equals Gold",
                     "either (total equals 1) or (1 equals total)"):
            with self.subTest(text=text):
                e = self.parse(text)
                self.assertEqual(canon(e, self.v), e)
                self.assertEqual(WRITE(e), text)

    def shapes(self, atoms, depth):
        if depth == 0:
            return list(atoms)
        inner = self.shapes(atoms, depth - 1)
        out = [("not", a) for a in inner]
        out += [join(op, a, b) for op in ("and", "or", "implies", "iff") for a, b in itertools.product(inner, repeat=2)]
        return list(atoms) + out

    def checked(self, e):
        """뜻이 같고, 멱등이고, 원본과 표준형 모두 쓴 글을 다시 읽으면 같은 식이다."""
        c = self.same(e)
        self.assertEqual(canon(c, self.v), c, WRITE(e))
        for x in (e, c):
            self.assertEqual(self.parse(WRITE(x)), x, WRITE(x))
        return c != e

    def test_every_shape_of_depth_two(self):
        """항 셋(참거짓이 갈리는 것 둘, 정해지지 않는 것 하나)으로 만든 깊이 2 까지의 식 모두."""
        shapes = self.shapes([self.parse(ATOMS[i]) for i in (0, 1, 5)], 2)
        changed = sum(self.checked(e) for e in shapes)
        self.assertGreater(len(shapes), 6000)
        self.assertGreater(changed, 500)

    def test_deeper_shapes(self):
        atoms, r = [self.parse(a) for a in ATOMS], random.Random(20261223)

        def make(n):
            if n <= 1:
                return r.choice(atoms)
            op = r.choice(("not", "not", "and", "and", "or", "or", "implies", "iff"))
            if op == "not":
                return ("not", make(n - 1))
            k = r.randint(1, n - 1)
            return join(op, make(k), make(n - k))
        changed = sum(self.checked(make(r.randint(3, 14))) for _ in range(4000))
        self.assertGreater(changed, 1500)

    def test_pairs_stay_pairs(self):
        """G 와 not (G) 는 표준형에서도 한쪽이 다른 쪽의 not 이다. audit 은 짝을 구문으로 안다."""
        shapes = self.shapes([self.parse(ATOMS[i]) for i in (0, 5)], 2)
        for g in shapes:
            for a, b in ((g, ("not", g)), (("not", g), g)):
                x, y = pair(a, b, self.v)
                self.assertTrue(x == ("not", y) or y == ("not", x), (WRITE(a), WRITE(b)))
                for env in INPUTS:
                    self.assertEqual((self.value(a, env), self.value(b, env)), (self.value(x, env), self.value(y, env)))
                self.assertEqual(pair(x, y, self.v), (x, y))

    def test_terms(self):
        """항의 글: 겹친 연산, 단위, 나눗셈, 부름의 인자. 읽은 식을 쓰고 다시 읽으면 같다."""
        for text in ("(total - 1 - 2) at least 0", "(total - (1 - 2)) at least 0", "((total + 1) times 2) at least 0",
                     "(total + (total times 2)) at least 0", "(total divided by 3 rounded down to 1) at least 1",
                     "((total + 1) divided by (2 + 1) rounded half up to 10) at least 1",
                     "(smaller of (larger of total and 1) and 9) at least 1", "(remainder of total by 3) equals 0",
                     "Cut(total: total + 1, grade: grade) at least 1", "total between 1 and (2 + 3) inclusive",
                     "for every desk in desks: desk.paid at most 60", "(sum of d.paid for d in desks) at most 60",
                     "(sum of d.paid for d in desks where d.paid at least 1) at most 60",
                     "for some desk in desks: either (desk.paid equals 0) or not (desk.paid equals total)",
                     "for every desk in desks: whenever desk.paid equals 0: total equals 0"):
            with self.subTest(text=text):
                e = self.parse(text)
                self.assertEqual(self.parse(WRITE(e)), e)
                self.assertEqual(WRITE(e), text)


class YesNoTest(unittest.TestCase):
    """결과가 yes or no 인 부름을 equals yes, equals no 와 견준 것(결정 260 의 1)은 is one of 로 잇지 않는다. 부름의 값은
    참거짓이라 is one of 가 그것을 yes, no 와 견주지 않기 때문이다."""

    def test_yes_no_calls_stay(self):
        c = fixture(self, "expr", ("lodge.goethe", "lodge.world", "either_ok.goethe"))
        from goethe_lang.lint import load as load_feature
        vocab, _, _, _ = load_feature(c.path("either_ok.goethe"), c.path("lodge.world"))
        text = "either (held(booking: booking) equals yes) or (held(booking: booking) equals no)"
        e = parse_expr(text, vocab.enums, names=vocab.names, grammar=2, cond=True, bound=("booking",))
        self.assertEqual(canon(e, vocab), e)


class FilesTest(unittest.TestCase):
    """파일을 통째로 바꿔 쓴다. 바꿔 쓴 파일은 원본과 같은 판정을 받고, 다시 바꿔 쓰면 그대로다."""

    def fmt(self, c, name, world):
        res = c.run("fmt", name, "--world", c.path(world))
        self.assertEqual(res["exit"], 0, (name, res["errors"]))
        return res

    def round(self, c, name, world):
        """파일 하나. 원본의 check, 바꿔 쓴 파일의 check 와 두 번째 fmt 를 견준다. 바꾼 것이 있었는지를 돌려준다."""
        before = c.run("check", name, "--world", c.path(world))
        got = self.fmt(c, name, world)
        old = read(c.path(name))
        self.assertEqual(got["text"] == old, not got["changes"], name)
        if got["text"] == old:
            return False
        c.write(name, got["text"])
        after = c.run("check", name, "--world", c.path(world))
        for r in (before, after):
            r.pop("hash", None)
        self.assertEqual((after["exit"], strip(after)), (before["exit"], strip(before)), name)
        self.assertEqual(self.fmt(c, name, world)["changes"], [], name)
        return True

    def test_every_example_keeps_its_verdict(self):
        """제안 문서의 예시 모두(폴더마다 어휘와 범위 하나). 사람이 쓴 어휘·범위 파일은 보기만 한다."""
        changed, seen = [], 0
        for folder in sorted(os.listdir(EXAMPLES)):
            src = os.path.join(EXAMPLES, folder)
            if not os.path.isdir(src):
                continue
            names = sorted(os.listdir(src))
            c = Copy(self, [n for n in names if os.path.isfile(os.path.join(src, n))], src)
            world = next(n for n in names if n.endswith(".world"))
            for n in names:
                if n.endswith(".goethe") and not read(c.path(n)).startswith("vocabulary"):
                    seen += 1
                    if self.round(c, n, world):
                        changed.append(f"{folder}/{n}")
        self.assertGreater(seen, 60)
        self.assertGreater(len(changed), 5)

    def test_fixtures(self):
        c = fixture(self, "tools", POOL + ("cut.goethe", "fmt_function.goethe", "fmt_decision.goethe", "fmt_feature.goethe"))
        for n in ("fmt_function.goethe", "fmt_decision.goethe", "fmt_feature.goethe"):
            with self.subTest(file=n):
                self.assertTrue(self.round(c, n, "pool.world"))

    def gym(self, **parts):
        c = Copy(self)
        c.write("gym.goethe", GYM)
        c.write("gym.world", GYM_WORLD)
        parts = dict({"g": "total less than 10", "n": "not (total less than 10)", "always": "for every visit in visits: visit.paid at least 0",
                      "within": "visit.paid at least 0"}, **parts)
        c.write("visit.goethe", VISIT.format(**parts))
        self.assertEqual(c.run("check", "visit.goethe", "--world", c.path("gym.world"))["exit"], 0)
        return c

    def test_a_row_with_two_mates_stays_a_pair(self):
        """상태 둘을 덮는 행의 짝은 둘이다. 셋을 모두 짝으로 쓴다(독립 검토). audit 의 근거가 탐색으로 약해지지 않는다."""
        g = "(not (total less than 10)) and (not (grade equals Gold))"
        c = self.gym(g=g, n=f"not ({g})")

        def pairs():
            res = c.run("audit", "visit.goethe", "--world", c.path("gym.world"))
            return [(b["rows"], b.get("by")) for b in res["reliance"]["branches"]]
        before = pairs()
        self.assertEqual(before, [(["1", "2"], None), (["1", "3"], None)])      # by 가 없으면 구문으로 확인한 짝이다
        self.assertTrue(self.round(c, "visit.goethe", "gym.world"))
        self.assertEqual(pairs(), before)
        self.assertEqual(read(c.path("visit.goethe")).count("| either (total less than 10) or (grade equals Gold)"), 2)

    def test_rows_with_two_bars(self):
        """줄머리에 | 를 둘 적은 행은 읽을 때의 오류라 바꾸지 않는다(C-80, 결정 432). 전에는 읽혀서 when 칸만 바꿨다."""
        c = self.gym(g="not (not (total less than 10))")
        text = read(c.path("visit.goethe"))
        c.write("visit.goethe", text.replace("  | 1 |", "  || 1 |"))
        res = c.run("fmt", "visit.goethe", "--world", c.path("gym.world"))
        self.assertEqual((res["exit"], [e["code"] for e in res["errors"]]), (2, ["row-form"]))
        c.write("visit.goethe", text)
        self.assertTrue(self.round(c, "visit.goethe", "gym.world"))
        self.assertIn("  | 1 | Waiting, Inside | Enter | total less than 10", read(c.path("visit.goethe")))

    def test_the_order_of_arguments(self):
        """인자의 차례만 다른 두 조건도 짝이고(audit 은 선언한 차례로 견준다), 결정표의 칸의 부름도 선언한 차례로 적는다. 쉼표가 있는
        인자는 괄호로 묶어야 다시 읽힌다(두 번째 독립 검토)."""
        c = fixture(self, "tools", POOL + ("cut.goethe",))
        a, b = "Cut(total: total, grade: grade)", "Cut(grade: grade, total: total)"
        head = "{} F(total: Won, grade: Grade) : Won     uses Pool  grammar: 2\nunapproved\n\n"
        c.write("d.goethe", head.format("decision") + f"table\n  | # | total | grade | result |\n  | 1 | at least {b} | Gold | {b} |\n"
                f"  | 2 | at least {b} | Basic | 0 |\n  | 3 | less than {b} | any | 0 |\nalways\n  none\n")
        f, _ = load(c.path("d.goethe"), c.path("pool.world"))
        conds = pair(*[parse_expr(t, f.vocab.enums, names=f.vocab.names, grammar=2, cond=True, bound=tuple(f.params)) for t in (
            f"(not ({a} equals 0)) and (not (total equals 0))", f"not ((not ({b} equals 0)) and (not (total equals 0)))")], f.vocab)
        self.assertEqual(conds[0], ("not", conds[1]))
        self.assertTrue(self.round(c, "d.goethe", "pool.world"))
        self.assertEqual((read(c.path("d.goethe")).count(a), read(c.path("d.goethe")).count(b)), (4, 0))
        for text in ("Cut(total: (sum of d.paid for d in desks where d.paid is one of 1, 2), grade: Gold) at most 3",
                     "Cut(total: sum of d.paid for d in desks where d.paid at least 1, grade: Gold) at most 3"):
            e = parse_expr(text, f.vocab.enums, names=f.vocab.names, grammar=2, cond=True, bound=())
            self.assertEqual(WRITE(e), text)

    def test_within_joins_the_state_of_another_entity(self):
        """within 의 '<…>.state is one of …' 도 다른 개체의 상태를 받으므로(평가 반복 16바퀴의 오류 2, C-61) always 처럼 그 꼴로
        바꾼다. 예전에는 표의 상태만 받아(closure) 다른 개체의 상태는 바꾸지 않았다(독립 검토)."""
        c = self.gym(within="either (visit.locker.state equals Free) or (visit.locker.state equals Broken)")
        self.assertTrue(self.round(c, "visit.goethe", "gym.world"))
        self.assertIn("Opened(visit): visit.locker.state is one of Free, Broken\n", read(c.path("visit.goethe")))
        c = self.gym(within="either (visit.state equals Inside) or (visit.state equals Gone)")
        self.assertTrue(self.round(c, "visit.goethe", "gym.world"))
        self.assertIn("Opened(visit): visit.state is one of Inside, Gone\n", read(c.path("visit.goethe")))

    def test_counts_are_not_joined(self):
        """횟수의 비교를 is one of 로 이으면 lint 의 포화 주의가 사라지므로 잇지 않는다(독립 검토)."""
        n = "((count of Opened(visit)) + visit.paid)"
        c = self.gym(always=f"for every visit in visits: either ({n} at most 2) or (either ({n} equals 3) or ({n} between 4 and 70 inclusive))")
        warned = c.run("check", "visit.goethe", "--world", c.path("gym.world"))["warnings"]
        self.assertTrue(warned)
        self.assertFalse(self.round(c, "visit.goethe", "gym.world"))

    def test_odd_layouts(self):
        """check 가 읽는 드문 배치도 바꿔 쓴 뒤 그대로 읽힌다(독립 검토): 비교 전체에 붙은 since, when 뒤의 탭, 표준형이 같아지는 두
        머리, 부속 절 뒤에서 이어지는 문장."""
        head = "{} F(total: Won, grade: Grade) : {}     uses Pool  grammar: 2\nunapproved\n\n"
        fn, end = "requires\n  none\ngives\n", "always\n  none\n"
        for name, text, kept in (
                ("since", head.format("decision", "yes or no") + "table\n  | # | total | grade | result |\n"
                 "  | 1 | less than 10 | any | yes |\n"
                 "  | 2 | at least 10 | Gold | (Cut(total: total, grade: grade) at most 3) since Cut.I1 |\n"
                 "  | 3 | at least 10 | Basic | (not (total at most 3)) since guard |\n" + end,
                 ("(Cut(total: total, grade: grade) at most 3) since Cut.I1", "(not (total at most 3)) since guard")),
                ("tab", head.format("function", "Won") + fn + "  when\ttotal less than 10: 0\n  when\tnot (total less than 10): total\n" + end,
                 ("  when total less than 10: 0\n",)),
                ("heads", head.format("decision", "yes or no") + "table\n  | # | not (not (total less than 10)) | total less than 10 | result |\n"
                 "  | 1 | yes | yes | yes |\n  | 2 | no | no | no |\n" + end, ("| not not (total less than 10) | total less than 10 |",)),
                ("late", head.format("function", "Won") + fn + "  total\nalways\n  I1  (result at most total)\n      requires checked\n"
                 "      and (result at least 0)\n", ("  I1  (result at most total)\n",))):
            with self.subTest(name=name):
                c = fixture(self, "tools", POOL + ("cut.goethe",))
                c.write("f.goethe", text)
                self.assertEqual(c.run("check", "f.goethe", "--world", c.path("pool.world"))["exit"], 0)
                self.assertEqual(self.round(c, "f.goethe", "pool.world"), name != "late")
                for x in kept:
                    self.assertIn(x, read(c.path("f.goethe")))

    def test_changes_nothing_but_expressions(self):
        """주석, 빈 줄, 머리줄, 승인 줄, examples 는 한 글자도 바뀌지 않는다."""
        c = fixture(self, "tools", POOL + ("cut.goethe", "fmt_function.goethe"))
        old = read(c.path("fmt_function.goethe"))
        new = self.fmt(c, "fmt_function.goethe", "pool.world")["text"]
        self.assertEqual(old[:old.index("requires\n")], new[:new.index("requires\n")])
        self.assertEqual(old[old.index("examples\n"):], new[new.index("examples\n"):])
        for text in (old, new):
            self.assertEqual([ln[ln.index("--"):] for ln in text.split("\n") if "--" in ln],
                             ["-- 식을 여러 꼴로 적은 함수. 머리의 주석은 그대로 둔다", "-- 이중 부정", "-- 줄 끝의 주석",
                              "-- 두 줄에 걸친 문장 안의 주석"])

    def test_does_not_write_the_file(self):
        c = fixture(self, "tools", POOL + ("cut.goethe", "fmt_function.goethe"))
        before = {n: read(c.path(n)) for n in os.listdir(c.dir)}
        self.fmt(c, "fmt_function.goethe", "pool.world")
        self.assertEqual({n: read(c.path(n)) for n in os.listdir(c.dir)}, before)

    def test_diff_sees_no_change(self):
        """바꿔 쓴 새 진술과 원본의 diff 는 결과의 차이도 약화도 없다. 문장의 글이 바뀐 것만 '변경' 으로 적힌다."""
        c = fixture(self, "tools", POOL + ("cut.goethe", "fmt_function.goethe"))
        new = os.path.join(c.dir, "new")
        os.mkdir(new)
        for n in POOL + ("cut.goethe",):
            shutil.copy(c.path(n), new)
        c.write(os.path.join("new", "fmt_function.goethe"), self.fmt(c, "fmt_function.goethe", "pool.world")["text"])
        res = c.run("diff", "fmt_function.goethe", c.path("new/fmt_function.goethe"), "--world", c.path("pool.world"))
        self.assertEqual(res["exit"], 0, json.dumps(res, ensure_ascii=False)[:600])
        self.assertEqual((res["weakened"], res["behaviour"]), ([], []))


def strip(res):
    """check 의 결과에서 판정만: 진단의 코드, 갈래와 명제마다의 판정, 상태와 전이의 수. 식의 글과 진술의 해시는 뺀다."""
    def bare(x):
        if isinstance(x, dict):
            return {k: bare(v) for k, v in x.items() if k not in SAID}
        return [bare(v) for v in x] if isinstance(x, list) else x
    return bare(res)


if __name__ == "__main__":
    unittest.main()
