# -*- coding: utf-8 -*-
"""평가 반복 15바퀴의 반영(C-59): 오류 둘의 글, 소유자의 답(15-1, 203-1, PR #205 의 남은 질문, 5-3), 앞 PR 이 넘긴 글과
도구, 예제 넷.

  cd goethe-lang
  python3 -m unittest tests.test_c59_review_fixes

(가) 오류 1: audit 가 받은 값을 읽는 갈래의 겹침·빈틈의 근거를 "도달한 값과 <사건>.<값> 의 열거한 값(선언된 전체)에서"로
     적는다. 오류 2: 갈래의 오류(guard)의 글이 칸(상태 × 사건, reactions 표는 표의 이름 × 사건)과 겹친 행을 적는다.
     판정, 종료 코드, --json 의 키는 그대로다.
(나) 15-1(결정 300): 기능 표의 when 칸과 함수의 when 갈래가 between 을 받는다. 203-1(결정 301): 머리 행이 없거나 행 뒤에
     있으면 row-form 이다. PR #205 의 남은 질문 1(결정 302), 2(결정 303), 3(결정 304), 5(결정 305), 6(결정 306).
     5-3(결정 308)은 결정 기록만 적었다.
(다) PR #205 의 남은 질문 12 와 넘길 것 1(결정 310), PR #203 이 넘긴 audit 의 since 줄(부름이 든 열거 자리).
(라) 결정 309: 예제 넷(배터리 충전 78, 카페 79, 놀이공원 80, 가위바위보 3판 2선승 81).

출력째로 지키는 것은 적합성 사례 c59-* 이다. 고정 자료는 tests/fixtures/c59/ 에 있다.
"""
import json
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, read
from tests.test_c57_review_fixes import messages, place, text

GOETHE_LANG = conformance.GOETHE_LANG
REPO = os.path.dirname(GOETHE_LANG)
DOCS = os.path.join(GOETHE_LANG, "docs")
LANGUAGE = os.path.join(DOCS, "language")
PROPOSAL = os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C54 = os.path.join(FIXTURES, "c54")
C59 = os.path.join(FIXTURES, "c59")
LODGE = os.path.join(C54, "expr")


def dial(test, *names):
    """c59 의 어휘 Dial 과 범위 dial.world 에 c59 의 파일들을 더한 사본."""
    c = Copy(test, ("dial.goethe", "dial.world"), C59)
    for n in names:
        place(c, os.path.join(C59, n))
    return c


def lodge(test, *names):
    """c54/expr 의 어휘 Lodge 와 범위 lodge.world 에 c59 의 파일들을 더한 사본."""
    c = Copy(test, ("lodge.goethe", "lodge.world"), LODGE)
    for n in names:
        place(c, os.path.join(C59, n))
    return c


def example(test, folder, *names):
    c = Copy(test)
    for n in names:
        place(c, os.path.join(EXAMPLES, folder, n))
    return c


def check(c, name, world="dial.world"):
    return c.check(name, "--world", world)


def found(res, code):
    return [d for d in res["diagnostics"] if d["code"] == code]


# ───────────────────────────── 오류 1: 받은 값을 읽는 갈래의 근거 ─────────────────────────────

class AuditReceivedTest(unittest.TestCase):
    """받은 값을 읽는 갈래는 범위가 연 값에서만 본다. audit 는 그 갈래의 근거에 받은 값의 전수(열거한 값, values 줄이
    없으면 선언된 전체)를 함께 적는다(평가 반복 15바퀴의 오류 1). 고치기 전에는 "도달한 값에서"만 적었다."""

    def audit(self, c, feature, world):
        text(c, "check", feature, "--world", world)
        return text(c, "audit", feature, "--world", world)

    def test_enumerated_values(self):
        out = self.audit(dial(self, "split_set.goethe"), "split_set.goethe", "dial.world")
        self.assertIn("겹침·빈틈  #1·#2: 탐색으로(도달한 값과 Set.n 의 열거한 값에서 정확히 한 갈래가 성립)", out)

    def test_declared_values(self):
        """values 줄이 없는 열거 타입의 받은 값(Enter.day)은 선언된 전체다(예제 80)."""
        c = example(self, "park", "park.goethe", "band_of.goethe", "half.goethe", "fare.goethe", "price.goethe",
                    "sell.goethe", "park.world")
        out = self.audit(c, "sell.goethe", "park.world")
        self.assertIn("탐색으로(도달한 값과 Enter.age 의 열거한 값, Enter.day 의 선언된 전체에서 정확히 한 갈래가 성립)", out)

    def test_state_only_branches_keep_the_old_text(self):
        """받은 값을 읽지 않는 갈래는 지금처럼 "도달한 값에서"다. 받는 사건 Set 이 값 n 을 실어도 갈래가 상태만 읽으면 n 을
        적지 않는다(C-59 의 독립 검토 tests-1. 예제 78 은 받는 사건에 값이 없어 그것만으로는 늘 통과했다)."""
        c = dial(self, "split_set.goethe")
        c.edit("split_set.goethe", "| n at most 4                         |", "| gauge.level at most 4               |")
        c.edit("split_set.goethe", "| n at least 5                        |", "| gauge.level at least 5              |")
        out = self.audit(c, "split_set.goethe", "dial.world")
        line = next(l for l in out.splitlines() if "겹침·빈틈" in l)
        self.assertEqual(line.split("겹침·빈틈")[1].strip(), "#1·#2: 탐색으로(도달한 값에서 정확히 한 갈래가 성립)")
        out = self.audit(example(self, "power", "power.goethe", "charge.goethe", "power.world"), "charge.goethe",
                         "power.world")
        self.assertIn("탐색으로(도달한 값에서 정확히 한 갈래가 성립)", out)
        self.assertNotIn("의 열거한 값에서", out)

    def test_a_row_with_two_events(self):
        """on 칸에 사건 둘을 적은 행이 두 칸의 묶음에 들면, 묶음마다 그 칸의 사건의 값만 적는다(C-59 의 독립 검토
        evidence-1. 고치기 전에는 두 묶음이 모두 Set.n 과 Reset.n 을 적었다)."""
        c = dial(self, "split_set.goethe")
        c.append("dial.goethe", "event Reset(gauge, n: Small)\n")
        c.edit("split_set.goethe", "  received : Set\n", "  received : Set, Reset\n")
        c.edit("split_set.goethe", "| 1 | Set | n at most 4  ", "| 1 | Set, Reset | n at most 4  ")
        c.edit("split_set.goethe", "  requires checked",
               "  | 3 | Reset | n at least 5                        | nothing               | Shown(value: 1)"
               "                  |\n  requires checked")
        out = self.audit(c, "split_set.goethe", "dial.world")
        self.assertIn("#1·#2: 탐색으로(도달한 값과 Set.n 의 열거한 값에서 정확히 한 갈래가 성립)", out)
        self.assertIn("#1·#3: 탐색으로(도달한 값과 Reset.n 의 열거한 값에서 정확히 한 갈래가 성립)", out)

    def test_the_json_keeps_its_keys(self):
        """--json 의 reliance 와 그 branches 는 키를 바꾸지 않는다(글만 고침). 조건에 적은 경계가 있으면 붙는 edges 와,
        선언된 전체에서도 겹침과 빈틈이 없을 때 묶음에 붙는 whole 은 2단계의 바가 더했다(결정 317)."""
        c = dial(self, "split_set.goethe")
        text(c, "check", "split_set.goethe", "--world", "dial.world")
        res = json.loads(text(c, "audit", "split_set.goethe", "--world", "dial.world", "--json"))
        old = json.loads(read(os.path.join(conformance.HERE, "c03-json-audit-unmet", "expected_stdout")))
        self.assertEqual(sorted(res["reliance"]), sorted({"edges", *old["reliance"]} - {"impossible"}))
        self.assertEqual(res["reliance"]["branches"], [{"rows": ["1", "2"], "by": "explored", "whole": {"gap": None, "overlap": None}}])


# ───────────────────────────── 오류 2: 갈래의 오류가 칸을 적음 ─────────────────────────────

class GuardCellTest(unittest.TestCase):
    """"조건이 정확히 하나만 성립해야 하는데 n개가 성립합니다" 의 글이 칸(상태 × 사건. reactions 표는 표의 이름 reactions
    × 사건)을 적고, 둘 이상 성립하면 겹친 행을 (#1, #2) 로 적는다(평가 반복 15바퀴의 오류 2). 판정과 --json 의 params 는
    그대로다."""

    def run_rows(self, r1, r2):
        c = dial(self, "split_set.goethe")
        c.edit("split_set.goethe", "| n at most 4                         |", f"| {r1} |")
        c.edit("split_set.goethe", "| n at least 5                        |", f"| {r2} |")
        res = check(c, "split_set.goethe")
        self.assertEqual(res["exit"], 1)
        (d,) = found(res, "guard")
        return d

    def test_a_gap(self):
        d = self.run_rows("n at most 3", "n at least 5")
        self.assertEqual(d["message"], "reactions × Set: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다")
        self.assertEqual(sorted(d["params"]), ["event", "n", "rids", "state"])

    def test_an_overlap_names_the_rows(self):
        d = self.run_rows("n at most 4", "n at least 4")
        self.assertEqual(d["message"], "reactions × Set: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)")
        self.assertEqual(d["params"]["rids"], ["1", "2"])

    def test_a_lifecycle_cell(self):
        out = read(os.path.join(conformance.HERE, "c01-guard-gap", "expected_stdout"))
        self.assertIn("Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다", out)
        res = json.loads(read(os.path.join(conformance.HERE, "c03-json-guard-gap", "expected_stdout")))
        (d,) = [d for d in res["diagnostics"] if d["code"] == "guard"]
        self.assertEqual(d["params"], {"n": 0, "state": "Draft", "event": "Submit", "rids": []})


# ───────────────────────────── 15-1: when 칸과 when 갈래의 between ─────────────────────────────

class BetweenWhenTest(unittest.TestCase):
    """기능 표(lifecycle, reactions)의 when 칸과 함수의 when 갈래는 between A and B inclusive 를 받는다(15-1 의 답 (가),
    결정 300). whenever, exactly when 은 그 자리에서 지금처럼 construct-place 다. 고치기 전에는 between 도 construct-place
    (종료 코드 2)였다."""

    def test_the_fixtures_pass(self):
        c = dial(self, "band.goethe", "show_band.goethe")
        for name in ("band.goethe", "show_band.goethe"):
            with self.subTest(name=name):
                self.assertEqual((check(c, name)["exit"], codes(check(c, name))), (0, []))

    def test_a_lifecycle_cell(self):
        c = example(self, "power", "power.goethe", "charge.goethe", "power.world")
        c.edit("charge.goethe", "| battery.level more than 10  |", "| battery.level between 20 and 100 inclusive |")
        self.assertEqual(check(c, "charge.goethe", "power.world")["exit"], 0)

    def test_a_gap_is_still_found(self):
        """between 으로 적은 갈래도 겹침과 빈틈을 지금처럼 본다."""
        c = dial(self, "band.goethe")
        c.edit("band.goethe", "when n between 0 and 4 inclusive: 0", "when n between 1 and 4 inclusive: 0")
        res = check(c, "band.goethe")
        self.assertEqual(res["exit"], 1)
        c = dial(self, "band.goethe", "show_band.goethe")
        c.edit("show_band.goethe", "| not (n between 0 and 4 inclusive)   |", "| n between 4 and 9 inclusive         |")
        (d,) = found(check(c, "show_band.goethe"), "guard")
        self.assertIn("2개가 성립합니다 (#1, #2)", d["message"])

    def test_a_wide_branch_narrows(self):
        """넓은 타입의 입력도 when 갈래의 between 이 since guard 의 구간을 좁힌다. 두 비교의 and 와 같다(결정 300,
        C-59 의 독립 검토 decision-1. 고치기 전에는 결정표의 칸만 좁혀, between 으로 적은 갈래는 function-negative 의
        too-many 로 1 이었다)."""
        wide = ("vocabulary Wide                               owner: human  grammar: 2\n"
                "type Big is integer, between 0 and 1000000 inclusive\n"
                "type Small is integer, between 0 and 9 inclusive\n\n"
                "entity Gauge\n  level : Small (changes)\n\nevent Set(gauge, n: Small)\n")
        for first in ("n between 1 and 5 inclusive", "(n at least 1) and (n at most 5)"):
            with self.subTest(first=first):
                c = Copy(self)
                c.write("wide.goethe", wide)
                c.write("small.world", "world small\n  values Big: 0, 1, 5, 100\n  gauge g1: level 0\n")
                c.write("btw.goethe", "function Btw(n: Big) : Small     uses Wide  grammar: 2\nunapproved\n\n"
                        "requires\n  none\ngives\n"
                        f"  when {first}: 9 divided by n rounded down to 1 since guard\n"
                        "  when n less than 1: 0\n  when n more than 5: 1\nalways\n  none\n")
                res = check(c, "btw.goethe", "small.world")
                self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_where_inside_the_cell_stays_an_error(self):
        """when 칸 안의 sum of … where 의 조건은 따로 조건의 자리라 between 을 지금처럼 받지 않는다. 결정 300 은 칸의 조건만
        열었다(C-59 의 독립 검토 parse-2. 고치기 전의 C-59 는 그 자리의 between 도 받았다)."""
        c = dial(self, "split_set.goethe")
        c.edit("split_set.goethe", "| n at most 4                         |",
               "| (sum of g.level for g in gauges where g.level between 1 and 3 inclusive) at most 4 |")
        res = check(c, "split_set.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["construct-place"]))
        self.assertIn("reactions #1 의 sum of … where 조건 에 쓸 수 없습니다", messages(res)[0])

    def test_whenever_and_exactly_when_stay_errors(self):
        for construct, cond in (("whenever", "whenever n at most 4: n at most 9"),
                                ("exactly when", "(n at most 4) exactly when (n at most 4)")):
            with self.subTest(construct=construct):
                c = dial(self, "band.goethe", "show_band.goethe")
                c.edit("show_band.goethe", "| n between 0 and 4 inclusive         |", f"| {cond} |")
                res = check(c, "show_band.goethe")
                self.assertEqual((res["exit"], codes(res)), (2, ["construct-place"]))
                self.assertEqual(res["diagnostics"][0]["params"]["construct"], construct)
                self.assertIn("reactions #1 의 when 칸", res["diagnostics"][0]["message"])
                c = dial(self, "band.goethe")
                c.edit("band.goethe", "when n between 0 and 4 inclusive: 0", f"when {cond}: 0")
                self.assertEqual(codes(check(c, "band.goethe")), ["construct-place"])

    def test_a_define_stays_an_error(self):
        c = dial(self, "show_band.goethe", "band.goethe")
        c.append("dial.goethe", "\ndefine low(gauge) : yes or no\n  is gauge.level between 0 and 4 inclusive\n")
        self.assertIn("construct-place", codes(check(c, "show_band.goethe")))

    def test_the_text_lists_the_places(self):
        from goethe_lang import registry
        self.assertIn("결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 between A and B inclusive 만 받습니다",
                      registry.lookup("construct-place").text)


# ───────────────────────────── 203-1: 머리 행의 자리 ─────────────────────────────

class HeadRowPlaceTest(unittest.TestCase):
    """새 꼴의 기능 표는 머리 행을 첫 행 위에 적는다. 없거나 행 뒤에 있으면 읽을 때의 오류 row-form(조각 head-missing,
    head-after, 종료 코드 2)이다(203-1 의 답 (가), 결정 301). 고치기 전에는 둘 다 통과했다."""

    def test_the_fixtures(self):
        for name, piece in (("head_missing.goethe", "표에 머리 행이 없습니다. 행 1 보다 먼저 머리 행 "
                                                    "'| # | on | when | does | emits |' 을(를) 적습니다"),
                            ("head_after.goethe", "머리 행 '| # | on | when | does | emits |' 이(가) 행 1 뒤에 있습니다")):
            with self.subTest(name=name):
                res = check(dial(self, name), name)
                self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]))
                self.assertIn(piece, messages(res)[0])

    def test_a_lifecycle_table(self):
        head = ("  | #  | in             | on           | when                        | next     | does"
                "                                      | emits                                            |\n")
        c = example(self, "power", "power.goethe", "charge.goethe", "power.world")
        c.edit("charge.goethe", head, "")
        res = check(c, "charge.goethe", "power.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["row-form"]))
        self.assertIn("'| # | in | on | when | next | does | emits |'", messages(res)[0])
        c = example(self, "power", "power.goethe", "charge.goethe", "power.world")
        c.edit("charge.goethe", head, "")
        c.edit("charge.goethe", "  requires checked\n\nalways", head + "  requires checked\n\nalways")
        res = check(c, "charge.goethe", "power.world")
        self.assertEqual(codes(res), ["row-form"])
        self.assertIn("행 1 뒤에 있습니다", messages(res)[0])

    def test_no_repository_file_changes(self):
        """저장소의 새 꼴의 기능 표는 모두 머리 행을 첫 행 위에 적는다(판정이 바뀌는 파일이 없음)."""
        from goethe_lang import function
        for root, _, files in os.walk(GOETHE_LANG):
            if os.sep + "c59" in root or "conformance" in root:
                continue
            for f in files:
                if not f.endswith(".goethe"):
                    continue
                path = os.path.join(root, f)
                if function.first_word(path) != "feature":
                    continue
                body = read(path)
                if "grammar: 2" not in body.split("\n")[0]:
                    continue
                for table in ("\nlifecycle ", "\nreactions "):
                    if table not in body:
                        continue
                    rows = [l.strip() for l in body.split(table, 1)[1].split("\n")[1:]]
                    rows = rows[:next((i for i, l in enumerate(rows) if not l.startswith("|")), len(rows))]
                    with self.subTest(path=os.path.relpath(path, GOETHE_LANG)):
                        if rows:
                            self.assertTrue(rows[0].replace(" ", "").startswith("|#|"), rows[0])


# ───────────────────────────── PR #205 의 남은 질문 ─────────────────────────────

class CallCellTest(unittest.TestCase):
    """예·아니오를 내는 부름을 머리에 둔 열의 칸 yes, no 를 그 부름의 equals yes, equals no 로 읽는다(PR #205 의 남은 질문
    1 의 답 (A), 결정 302). 고치기 전에는 decision-form 의 조각 call-cell(종료 코드 2)이었다."""

    def test_the_fixture(self):
        res = check(dial(self, "big.goethe", "call_cell.goethe"), "call_cell.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_meaning_is_equals(self):
        """칸의 yes 와 equals yes 는 같은 결정표다. 행 1 의 값을 바꾸면 명제가 같은 입력에서 깨진다."""
        got = []
        for cells in (("yes", "no"), ("equals yes", "equals no")):
            c = dial(self, "big.goethe", "call_cell.goethe")
            c.edit("call_cell.goethe", "| 1 | yes       | Low  | 1      |", f"| 1 | {cells[0]} | Low | 9 |")
            c.edit("call_cell.goethe", "| 2 | no        | Low  | 0      |", f"| 2 | {cells[1]} | Low | 0 |")
            res = check(c, "call_cell.goethe")
            got.append((res["exit"], codes(res)))
        self.assertEqual(got[0], got[1])
        self.assertEqual(got[0][0], 1)

    def test_the_old_part_is_gone(self):
        from goethe_lang import registry
        self.assertNotIn("call-cell", registry.lookup("decision-form").parts)


class YesNoValueTest(unittest.TestCase):
    """결과가 yes or no 인 함수의 값과 결정표의 result 칸에 yes, no 를 그대로 적는다(PR #205 의 남은 질문 2 의 답 (가),
    결정 303. 결정 279 를 대체). 부르는 쪽에서 그 부름은 조건과 같다. 고치기 전에는 expr-kind(종료 코드 2)였다."""

    def test_the_fixtures(self):
        c = dial(self, "big.goethe", "pick.goethe")
        for name in ("big.goethe", "pick.goethe"):
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_caller_reads_the_value_as_a_condition(self):
        """equals yes 와 equals no 의 짝, not 과의 짝이 같은 갈래를 고른다(부름의 값을 예·아니오로 맞춤)."""
        branches = "  when Big(n: n) equals yes: 1\n  when Big(n: n) equals no: 0\n"
        c = dial(self, "big.goethe", "pick.goethe")
        c.edit("pick.goethe", branches, "  when Big(n: n) equals yes: 1\n  when not (Big(n: n) equals yes): 0\n")
        self.assertEqual(check(c, "pick.goethe")["exit"], 0)
        c = dial(self, "big.goethe", "pick.goethe")
        c.edit("pick.goethe", branches, "  when Big(n: n) equals yes: 0\n  when Big(n: n) equals no: 1\n")
        self.assertEqual(check(c, "pick.goethe")["exit"], 1)       # 명제 I1 이 깨진다

    def test_a_decision_result(self):
        c = dial(self, "split.goethe")
        c.write("yes_cell.goethe", "decision YesCell(n: Small, l: Level) : yes or no     uses Dial  grammar: 2\n"
                "unapproved\n\ntable\n  | # | n | l | result |\n  | 1 | at most 4 | any | no |\n"
                "  | 2 | more than 4 | Low | yes |\n  | 3 | more than 4 | Mid | n at least 9 |\n"
                "  | 4 | more than 4 | High | yes |\nalways\n  none\n")
        self.assertEqual((check(c, "yes_cell.goethe")["exit"], codes(check(c, "yes_cell.goethe"))), (0, []))

    def test_the_old_parts_are_gone(self):
        from goethe_lang import registry
        parts = registry.lookup("expr-kind").parts
        self.assertNotIn("fn-yesno", parts)
        self.assertNotIn("dc-yesno", parts)


class RefusedCellTest(unittest.TestCase):
    """결정표도 머리줄에 refuses <사유> 를 적고 result 칸에 refused <사유> 를 적어 거절한다(PR #205 의 남은 질문 3 의 답
    (가), 결정 304. 결정 292 의 1 을 대체). 고치기 전에는 decision-form(종료 코드 2)이었다."""

    def test_the_fixtures(self):
        c = dial(self, "split.goethe", "use_split.goethe")
        for name in ("split.goethe", "use_split.goethe"):
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_reasons_must_match(self):
        res = check(dial(self, "split_unused.goethe"), "split_unused.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-refuses"]))
        self.assertIn("머리줄이 refuses Empty 을(를) 적었는데 그 사유로 거절하는 행이 없습니다", messages(res)[0])
        c = dial(self, "split.goethe")
        c.edit("split.goethe", ": Small, refuses Empty ", ": Small ")
        res = check(c, "split.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-refuses"]))
        self.assertIn("행 1 이(가) refused Empty 을(를) 내는데 머리줄의 refuses 에 그 사유가 없습니다", messages(res)[0])

    def test_propositions_skip_refused_inputs(self):
        """거절한 결정표의 명제는 함수처럼 값을 내는 열거한 입력에서 보고, [3/3] 의 머리와 decision-always 의 글이 그렇게
        적는다(C-59 의 독립 검토 decision-2. 고치기 전에는 "열거한 입력"이라 적었다)."""
        c = dial(self, "split.goethe")
        c.append("split.goethe", "  I2  n at least 5\n      requires checked\n")
        out = text(c, "check", "split.goethe", "--world", "dial.world")
        self.assertIn("[3/3] 명제 (값을 내는 열거한 입력)", out)
        self.assertIn("결정표 Split 의 명제 I2 이(가) 입력 (n 1, l Low) 에서 거짓입니다(결과 1). 확인한 것은 값을 내는 열거한 "
                      "입력입니다", out)
        res = check(c, "split.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-always"]))

    def test_a_caller_needs_since_guard(self):
        c = dial(self, "split.goethe", "use_split.goethe")
        c.edit("use_split.goethe", "Split(n: n, l: l) since guard", "Split(n: n, l: l)")
        res = check(c, "use_split.goethe")
        self.assertEqual(codes(res), ["function-call"])
        self.assertIn("거절할 수 있는 결정표 Split 을(를) 부릅니다", messages(res)[0])
        # 결정표의 거절은 칸이다(결정 304, C-59 의 독립 검토 docs-6. 고치기 전의 C-59 는 "거절 갈래"라 적었다)
        self.assertIn("부르는 쪽은 since 로 거절 칸에 닿지 않음을 보여야 합니다", messages(res)[0])

    def test_a_refused_cell_needs_a_reason(self):
        c = dial(self, "split.goethe")
        c.edit("split.goethe", "| refused Empty |", "| refused       |")
        res = check(c, "split.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-form"]))
        self.assertIn("거절은 'refused <사유>' 로 적고, 그 사유를 머리줄의 refuses 에 적습니다", messages(res)[0])

    def test_the_choice_text_points_to_the_decision(self):
        from goethe_lang import registry
        self.assertIn("거절은 결정표의 result 칸에 'refused <사유>' 로 적고 결정표의 머리줄에 refuses <사유> 를 적습니다",
                      registry.lookup("function-choice").forms["refuses"])


class ExpectPathTest(unittest.TestCase):
    """examples 의 expect 도 참조 필드를 한 겹 거치는 경로를 읽는다(PR #205 의 남은 질문 5, 결정 305). 가리키는 엔티티에
    없는 필드는 example-expect(조각 ref-field)이고, 두 겹은 지금처럼 오류다. 고치기 전에는 한 겹도 example-expect 였다."""

    def run_expect(self, expect):
        c = lodge(self, "expect_ref_field.goethe")
        c.edit("expect_ref_field.goethe", "expect: b1.room.zzz equals no", "expect: " + expect)
        return check(c, "expect_ref_field.goethe", "lodge.world")

    def test_one_hop(self):
        self.assertEqual(self.run_expect("b1.room.taken equals no")["exit"], 0)
        self.assertEqual(codes(self.run_expect("b1.room.taken equals yes")), ["example-conflict"])

    def test_a_missing_field(self):
        res = check(lodge(self, "expect_ref_field.goethe"), "expect_ref_field.goethe", "lodge.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["example-expect"]))
        self.assertIn("Room 에는 필드 zzz 이(가) 없습니다. Room 의 필드(taken, rate, wing)를 붙입니다", messages(res)[0])

    def test_two_hops_stay_errors(self):
        res = self.run_expect("b1.room.wing.open equals yes")
        self.assertEqual((res["exit"], codes(res)), (2, ["example-expect"]))


class RefArgumentTest(unittest.TestCase):
    """정의의 엔티티 매개변수에 참조 필드를 그대로 넘기면(free(room: booking.room)) 그 필드가 가리키는 인스턴스를 넘긴다
    (PR #205 의 남은 질문 6, 결정 306. room of booking.room 과 같은 뜻). 고치기 전에는 탐색에서 정의의 본문이 "알 수 없는
    필드" 로 멈췄다(종료 코드 2)."""

    def test_the_fixture(self):
        res = check(lodge(self, "ref_argument.goethe"), "ref_argument.goethe", "lodge.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_same_as_room_of(self):
        """두 꼴이 같은 시나리오를 낸다(행 1 은 빈 방 r1 의 b1, 행 2 는 찬 방 r2 의 b2)."""
        outs = []
        for arg in ("booking.room", "room of booking.room"):
            c = lodge(self, "ref_argument.goethe")
            c.edit("ref_argument.goethe", "free(room: booking.room) equals yes   ", f"free(room: {arg}) equals yes")
            c.edit("ref_argument.goethe", "free(room: booking.room) equals no    ", f"free(room: {arg}) equals no")
            out = text(c, "check", "ref_argument.goethe", "--world", "lodge.world")
            outs.append(out[out.index("[3/4]"):out.index("[4/4]")])
        self.assertEqual(outs[0], outs[1])


class EitherFormTest(unittest.TestCase):
    """뒤에 or 가 없는 either 의 위치 인자는 either-form 의 글이다(PR #205 의 남은 질문 12, 결정 310). 판정은 그대로
    expr-syntax 다. SPELLED 의 or 는 either {a} or {b} 로 적는다(넘길 것 1)."""

    def test_the_fixture(self):
        res = check(dial(self, "either_form.goethe"), "either_form.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["expr-syntax"]))
        self.assertIn("either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀", messages(res)[0])
        self.assertNotIn("인자에 이름이 필요함", messages(res)[0])

    def test_spelled(self):
        from goethe_lang import function
        self.assertEqual(function.SPELLED["or"], "either {a} or {b}")


# ───────────────────────────── PR #203 이 넘긴 것: audit 의 since 줄 ─────────────────────────────

class RowSinceCallTest(unittest.TestCase):
    """audit 의 since 줄이 수가 아닌 자리(열거 필드의 새 값, 사건의 열거 값)에 든 부름도 부른 단위의 check 에 기댄다고
    적는다(PR #203 이 넘긴 것). 고치기 전에는 그 자리를 적지 않았다."""

    def test_the_park(self):
        c = example(self, "park", "park.goethe", "band_of.goethe", "half.goethe", "fare.goethe", "price.goethe",
                    "sell.goethe", "park.world")
        text(c, "check", "sell.goethe", "--world", "park.world")
        out = text(c, "audit", "sell.goethe", "--world", "park.world")
        self.assertIn("since     reactions #1 의 FreePass.band, reactions #2 의 Ticketed.band: 부른 함수 BandOf 의 check 에 "
                      "기댐", out)
        self.assertIn("reactions #2 의 Ticketed.price: 부른 함수 Price 의 check 에 기댐", out)

    def park(self):
        return example(self, "park", "park.goethe", "band_of.goethe", "half.goethe", "fare.goethe", "price.goethe",
                       "sell.goethe", "park.world")

    def since(self, c):
        text(c, "check", "sell.goethe", "--world", "park.world")
        out = text(c, "audit", "sell.goethe", "--world", "park.world")
        return out[out.index("  since "):].split("\n  부른 단위")[0]

    def test_a_place_without_a_call_is_not_added(self):
        """부름이 없는 수가 아닌 자리(열거 값 Infant)는 지금처럼 적지 않는다(C-59 의 독립 검토 tests-2. 앞의 시험은 그런
        자리가 없는 예제 81 을 봐 늘 통과했다)."""
        c = self.park()
        c.edit("sell.goethe", "| FreePass(band: BandOf(age: age))                                   |",
               "| FreePass(band: Infant)                                             |")
        since = self.since(c)
        self.assertNotIn("FreePass.band", since)
        self.assertIn("reactions #2 의 Ticketed.band: 부른 함수 BandOf 의 check 에 기댐", since)

    def test_an_enum_field_update(self):
        """열거 필드의 새 값에 든 부름도 적는다(C-59 의 독립 검토 tests-3)."""
        c = self.park()
        c.edit("park.goethe", "  takings : Won (changes)\n", "  takings : Won (changes)\n  last    : Band (changes)\n")
        c.edit("park.world", "gate g1: takings 0", "gate g1: takings 0, last Infant")
        c.edit("sell.goethe", "  state    : Gate.takings\n", "  state    : Gate.takings, Gate.last\n")
        c.edit("sell.goethe", "nothing                                                         | FreePass(band: BandOf(",
               "gate.last becomes BandOf(age: age)                              | FreePass(band: BandOf(")
        self.assertIn("reactions #1 의 last, reactions #1 의 FreePass.band, reactions #2 의 Ticketed.band: 부른 함수 "
                      "BandOf 의 check 에 기댐", self.since(c))


class MigrateHeadRowTest(unittest.TestCase):
    """옛 꼴은 머리 행이 없거나 행 뒤에 있어도 받으므로, 1단계로 옮기는 도구(tools/migrate_stage1.py)가 새 꼴의 머리 행을
    더하거나 첫 행 앞으로 옮긴다(결정 301, C-59 의 독립 검토 parse-1. 고치기 전의 C-59 에서는 옮긴 파일이 row-form 으로
    읽히지 않았다)."""

    COUNTER = os.path.join(GOETHE_LANG, "research", "2026-12-04-simple-features", "06-counter", "a-natural")
    HEAD = "| # | in     | on        | when                         | next   | emits            |"

    def migrate(self, change):
        import shutil
        import subprocess
        import sys
        import tempfile
        tmp = tempfile.mkdtemp(prefix="goethe-c59-migrate-")
        self.addCleanup(shutil.rmtree, tmp, True)
        src, out = os.path.join(tmp, "src"), os.path.join(tmp, "out")
        shutil.copytree(self.COUNTER, src)
        path = os.path.join(src, "count.goethe")
        with open(path, encoding="utf-8") as fh:
            body = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(change(body))
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, os.path.join(GOETHE_LANG, "tools", "migrate_stage1.py"), src, "--out", out],
                           capture_output=True, text=True, encoding="utf-8", env=env)
        with open(os.path.join(out, "count.goethe"), encoding="utf-8") as fh:
            rows = [l.strip() for l in fh if l.strip().startswith("|")]
        return p.stdout, rows

    def test_a_missing_head_row_is_added(self):
        report, rows = self.migrate(lambda s: s.replace("  " + self.HEAD + "\n", ""))
        self.assertIn("읽힘  count.goethe", report)
        self.assertIn("표에 머리 행이 없어 새 꼴의 머리 행을 더함(결정 301)", report)
        self.assertEqual(rows[0].replace(" ", ""), "|#|in|on|when|next|does|emits|")
        self.assertEqual(sum(r.startswith("| #") for r in rows), 1)

    def test_a_late_head_row_is_moved(self):
        def late(s):
            lines = s.split("\n")
            i = next(k for k, l in enumerate(lines) if l.strip() == self.HEAD)
            head = lines.pop(i)
            lines.insert(i + 3, head)
            return "\n".join(lines)
        report, rows = self.migrate(late)
        self.assertIn("읽힘  count.goethe", report)
        self.assertIn("머리 행이 행 뒤에 있어 첫 행 앞으로 옮김(결정 301)", report)
        self.assertEqual(rows[0].replace(" ", ""), "|#|in|on|when|next|does|emits|")
        self.assertEqual(sum(r.startswith("| #") for r in rows), 1)


# ───────────────────────────── 결정 309: 예제 넷 ─────────────────────────────

class ExamplesTest(unittest.TestCase):
    """예제 78~81 이 원고의 수로 통과한다(결정 309). 출력째로는 적합성 사례 c59-example-* 가 지킨다."""

    NUMBERS = {
        "c59-example-charge-battery": "도달 가능한 상태 86개, 전이 344개",
        "c59-example-price-of": "열거한 입력 3가지가 저마다 갈래 하나에 맞습니다 (갈래 3개)",
        "c59-example-serve-coffee": "도달 가능한 상태 120개, 전이 480개",
        "c59-example-band-of": "열거한 입력 8가지가 저마다 갈래 하나에 맞습니다 (갈래 4개)",
        "c59-example-half": "열거한 입력 2가지가 저마다 갈래 하나에 맞습니다",
        "c59-example-fare": "열거한 입력 8가지가 저마다 행 하나에 맞습니다 (행 6개)",
        "c59-example-price": "열거한 입력 16가지가 저마다 갈래 하나에 맞습니다",
        "c59-example-sell-ticket": "도달 가능한 상태 64개, 전이 1024개",
        "c59-example-judge": "열거한 입력 9가지가 저마다 행 하나에 맞습니다 (행 7개)",
        "c59-example-best-of-three": "도달 가능한 상태 32개, 전이 288개",
    }

    def test_the_cases(self):
        for name, piece in self.NUMBERS.items():
            with self.subTest(name=name):
                here = os.path.join(conformance.HERE, name)
                self.assertEqual(read(os.path.join(here, "expected_code")).strip(), "0")
                self.assertIn(piece, read(os.path.join(here, "expected_stdout")))

    def test_the_readme(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("## 평가 반복 15바퀴의 함수, 결정표와 기능(C-59)", readme)
        self.assertIn("놀이공원의 범위의 `values Won: 0, 20000` 줄은 함수 `Half`의 `check`만 쓴다", readme)
        self.assertIn("소유자가 2026-12-22에 확인했다([결정 309](../../decisions.md#d309))", readme)

    def test_the_head_comments(self):
        for folder, number in (("power", "78"), ("cafe", "79"), ("park", "80"), ("match", "81")):
            with self.subTest(folder=folder):
                head = read(os.path.join(EXAMPLES, folder, folder + ".goethe")).split("\n")[2:4]
                self.assertIn("(평가 반복 15바퀴의 반영 C-59, 예제", head[0])
                self.assertIn(number, " ".join(head))


# ───────────────────────────── 문서 ─────────────────────────────

class DocsTest(unittest.TestCase):
    """결정 300~310, 결정 259 의 덧붙임, 안내서와 제안 문서의 글, 평가 기록."""

    def test_the_decisions(self):
        text_ = read(os.path.join(DOCS, "decisions.md"))
        for n in range(300, 311):
            with self.subTest(n=n):
                self.assertIn('<a id="d%d"></a>\n#### %d. ' % (n, n), text_)
                self.assertIn("| [%d](#d%d) | " % (n, n), text_)
        self.assertIn("272~320", text_.split("\n")[17])
        section = text_[text_.index('<a id="d300"></a>'):text_.index("### 2026-12-22에 C-54 마에 앞서")]
        self.assertEqual(section.count("누가: 사용자가 직접 정했다"), 10)
        self.assertEqual(section.count("누가: C-59의 지시(프로젝트 세션)"), 1)
        self.assertIn("- 덧붙임(2026-12-22, C-59. 평가 반복 15바퀴의 오류 1): ", text_)
        self.assertIn("| [279](#d279) | ", text_)

    def test_the_received_sentence(self):
        """오류 1: 받은 값을 읽는 갈래는 범위가 연 값에서만 본다는 문장을 세 곳에 더했다."""
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("받은 값을 읽는 갈래는 범위가 연 값에서만 본다", ai)
        self.assertIn("받은 값을 읽는 갈래는 범위가 연 값에서만 봅니다", read(os.path.join(LANGUAGE, "05-lifecycle.md")))
        proposal = read(PROPOSAL)
        twelve = proposal[proposal.index("| 이름 | 무엇 위의 전부입니까 | 쓰는 곳 |"):]
        self.assertIn("받은 값을 읽는 갈래는 범위가 연 값", twelve.split("\n\n")[0])

    def test_the_between_places(self):
        for path, piece in ((os.path.join(LANGUAGE, "05-lifecycle.md"), "`between … inclusive`는 그 칸에도 씁니다(결정 300)"),
                            (os.path.join(LANGUAGE, "06-conditions.md"), "| `when` 칸 | 이 장의 모든 것. 다만 `whenever`, "
                                                                         "`exactly when`은 뺍니다 |"),
                            (os.path.join(DOCS, "cheatsheet.md"), "`between`은 `when` 칸과 함수의 `when` 갈래, 결정표의 칸에도 "
                                                                  "씁니다"),
                            (os.path.join(DOCS, "guide-human.md"), "표의 `when` 칸과 함수의 `when` 갈래에도 씁니다(결정 300)"),
                            (PROPOSAL, "기능 표의 `when` 칸과 함수의 `when` 갈래도 15-1의 (가)로 받음(결정 300)")):
            with self.subTest(path=os.path.basename(path)):
                self.assertIn(piece, read(path))

    def test_the_handed_over_texts(self):
        """PR #203 이 넘긴 글: 치트시트의 맨 or 의 줄과 언어 안내서 6장의 뺄셈의 줄."""
        self.assertIn("맨 `or`와 소수는 없습니다. 둘 가운데 적어도 하나(둘 다여도 참)는 `either (<조건>) or (<조건>)`로",
                      read(os.path.join(DOCS, "cheatsheet.md")))
        six = read(os.path.join(LANGUAGE, "06-conditions.md"))
        self.assertIn("조건 안의 뺄셈은 음수가 되어도 됩니다", six)
        self.assertNotIn("뺄셈의 결과가 음수가 되면 검사가 실패합니다.", six)

    def test_the_review_record(self):
        record = read(os.path.join(DOCS, "reviews", "2026-12-22-review-loop-15.md"))
        for piece in ("오류 1", "오류 2", "15-1", "203-1", "5-3"):
            with self.subTest(piece=piece):
                self.assertIn(piece, record)


if __name__ == "__main__":
    unittest.main()
