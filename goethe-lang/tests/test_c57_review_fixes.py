# -*- coding: utf-8 -*-
"""평가 반복 13바퀴의 반영(C-57): 오류 넷의 고침, 소유자의 답(13-1~3, 197-1, 199-0·1·2·10·11·13), 197-2, 예제 셋.

  cd goethe-lang
  python3 -m unittest tests.test_c57_review_fixes

(가) 오류 1(13-3 의 답 (가), 결정 280): 부르는 쪽(기능, 함수, 결정표)의 check 가 부른 함수와 결정표의 담는 자리와 근거도 본다.
     부른 단위의 그 확인이 실패하면 부르는 쪽의 오류 callee-basis 다. 통과하면 그 값의 자리를 부른 단위의 check 에 기댄다고
     적고, audit 의 "이 단위가 기대는 것"에 부른 단위를 적는다. 부른 단위의 갈래와 명제는 올리지 않는다(가장 좁은 꼴).
     오류 2: 제안 문서의 머리(3, 15, 17줄)와 "이 문서가 기대는 것"이 2단계의 가와 나가 구현된 것을 적는다.
     오류 3: 한 폴더에 같은 이름의 함수나 결정표 파일이 둘이면 그 둘의 check 도 부르는 쪽과 같은 오류를 낸다.
     오류 4: tools/changes.py 의 check_bundle_pr 이 이진 파일에서 멈추지 않는다(tools/test_changes.py 의 BundlePrTest).
(나) 13-1(결정 278): 입력이 없는 함수와 결정표는 읽을 때의 오류. 13-2(결정 279): 결과가 예·아니오인 함수의 값에 yes, no 를
     그대로 적은 오류의 글에 한 문장을 더함. 197-1(결정 281): monitor 도 handled by 걸음의 if broken 경보를 센다.
     199-0(결정 282): 오래 걸리는 검사의 제한을 올림. 199-1(결정 283): 단순한 비교에 결정표 칸의 between 과 열거 입력의 is one of.
     199-2(결정 284): 함수 쪽의 선택 규칙. 199-10(결정 285): 기능에서 requires 가 있는 함수의 부름은 부름을 바로 감싼
     since guard 만. 199-11(결정 286): 결과가 예·아니오인 함수의 gives 값에 whenever, exactly when, between 을 쓰지 못함.
     199-13(결정 287): 거절할 수 있는 함수의 부름은 guard 가 든 근거 목록도 받음.
(다) 197-2: handled-no-target, handled-form, handled-self, handed-off 의 글이 표의 이름을 쓴다.
(라) 결정 291: 예제 셋(학점 등급 65, 주차 요금 15, 수도 요금 66).

출력째로 지키는 것은 적합성 사례 c57-* 이다. 고정 자료는 tests/fixtures/c57/ 에 있다.
"""
import importlib.util
import os
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, codes, read

GOETHE_LANG = conformance.GOETHE_LANG
REPO = os.path.dirname(GOETHE_LANG)
DOCS = os.path.join(GOETHE_LANG, "docs")
LANGUAGE = os.path.join(DOCS, "language")
PROPOSAL = os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C54 = os.path.join(FIXTURES, "c54")
C57 = os.path.join(FIXTURES, "c57")

METER = ("meter.goethe", "meter.world")


def place(c, src, name=None):
    """src(경로)의 파일을 사본 c 에 name 으로 둔다."""
    with open(src, encoding="utf-8") as fh:
        c.write(name or os.path.basename(src), fh.read())
    return c


def calls(test, *names, broken=False, small=False):
    """c57/calls 의 어휘 Meter 와 범위, 부르는 단위 넷과 Bump. broken 이면 제 check 가 실패하는 Bump(gives n + 5)를 두고,
    small 이면 범위의 Small 값을 0, 1, 4 로 줄인다(c57/vacuous/meter.world. 그 값에서는 Bump 의 값이 한계 안이다)."""
    c = Copy(test, METER + ("outer.goethe", "mid.goethe", "pick_bump.goethe", "show_bump.goethe") + names,
             os.path.join(C57, "calls"))
    if small:
        place(c, os.path.join(C57, "vacuous", "meter.world"))
    return place(c, os.path.join(C57, "broken" if broken else "calls", "bump.goethe"))


def meter(test, folder, *names):
    """c57/calls 의 어휘 Meter 와 범위에 c57/<folder> 의 파일들을 더한 사본."""
    c = Copy(test, METER, os.path.join(C57, "calls"))
    for n in names:
        place(c, os.path.join(C57, folder, n))
    return c


def check(c, name, world="meter.world"):
    return c.check(name, "--world", world)


def messages(res):
    return [d["message"] for d in res["diagnostics"]]


def problems(res, section):
    return [p for p in res[section]["problems"]]


def text(c, *argv):
    """사본 c 의 폴더에서 검사기를 돌린 표준 출력(사람이 읽는 글)."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv), cwd=c.dir,
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=conformance.TIMEOUT)
    return p.stdout.decode("utf-8")


# ───────────────────────────── 오류 1: 부른 단위의 담는 자리와 근거 ─────────────────────────────

class CalleeBasisTest(unittest.TestCase):
    """부르는 쪽의 check 가 부른 함수와 결정표의 담는 자리와 근거도 본다(13-3 의 답 (가), 결정 280). 고치기 전에는 제 check 가
    [2/3]에서 실패하는 함수(Bump 의 gives 가 n + 5 라 Small 의 한계를 넘음)를 부른 쪽이, 범위의 값(0, 1, 4)에서 그 값이 한계
    안이면 "타입으로 확인"으로 통과했다(평가의 재현). 값 7 을 더한 범위에서는 예전에도 열거가 값 12 를 잡았다."""

    TAIL = "그 파일의 check 가 통과해야 부를 수 있습니다"

    def test_the_callee_itself_fails(self):
        res = check(calls(self, broken=True), "bump.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([p["code"] for p in problems(res, "places")], ["no-basis"])

    def test_a_function_caller(self):
        res = check(calls(self, broken=True, small=True), "outer.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "places")
        self.assertTrue(p["message"].startswith("함수 Outer 의 gives 의 값: 부른 함수 Bump 의 담는 자리와 근거가 확인되지 "
                                                "않습니다("), p["message"])
        self.assertTrue(p["message"].endswith(self.TAIL), p["message"])
        self.assertIn("결과가 Small 의 한계 0~9 를 넘을 수 있는데 since 근거가 없습니다", p["message"])
        self.assertEqual((p["params"]["noun"], p["params"]["name"]), ("함수", "Bump"))
        self.assertNotIn("form", p["params"])

    def test_a_caller_of_a_caller(self):
        res = check(calls(self, broken=True, small=True), "mid.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "places")
        self.assertIn("부른 함수 Outer 이(가) 부르는 함수 Bump 의 담는 자리와 근거가 확인되지 않습니다", p["message"])
        self.assertEqual((p["params"]["form"], p["params"]["name"], p["params"]["inner"]), ("nested", "Outer", "Bump"))

    def test_a_decision_caller(self):
        """이 범위(값 0, 1, 4, 7)에서 예전에는 열거한 입력 (n 7) 의 값 12 의 decision-negative 였다. 이제는 callee-basis 하나다."""
        res = check(calls(self, broken=True), "pick_bump.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "places")
        self.assertTrue(p["message"].startswith("결정표 PickBump 의 행 1 의 값: 부른 함수 Bump 의"), p["message"])
        self.assertEqual(p["location"]["row"], "1")

    def test_a_feature_caller(self):
        res = check(calls(self, broken=True, small=True), "show_bump.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "closure")
        self.assertTrue(p["message"].startswith("reactions #1: 부른 함수 Bump 의 담는 자리와 근거가"), p["message"])

    def test_a_passing_callee_is_relied_on(self):
        c = calls(self)
        self.assertEqual(check(c, "bump.goethe")["exit"], 0)
        res = check(c, "outer.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual(res["places"]["checked"], [{"branch": "gives", "line": 7, "how": "call", "calls": ["함수 Bump"],
                                                     "range": "0~9", "type": "Small"}])
        for name in ("mid.goethe", "pick_bump.goethe", "show_bump.goethe"):
            with self.subTest(name=name):
                self.assertEqual(check(c, name)["exit"], 0)

    def test_the_text_says_it_relies_on_the_callee(self):
        c = calls(self)
        out = text(c, "check", "outer.goethe", "--world", "meter.world")
        self.assertIn("통과  gives 의 값: 부른 함수 Bump 의 check 에 기댐 (식의 범위 0~9, Small 에 담김)", out)
        self.assertNotIn("타입으로 확인", out)

    def test_audit_lists_the_called_units(self):
        c = calls(self)
        self.assertEqual(check(c, "show_bump.goethe")["exit"], 0)
        res = c.run("audit", "show_bump.goethe", "--world", "meter.world")
        rel = res["reliance"]
        self.assertEqual([(u["name"], u["kind"], os.path.basename(u["file"])) for u in rel["calls"]],
                         [("Bump", "function", "bump.goethe")])
        self.assertIn({"places": ["reactions #1 의 level", "reactions #1 의 Shown.value"], "refs": [], "how": "call",
                       "calls": ["함수 Bump"]}, rel["since"])

    def test_the_callee_branches_are_not_lifted(self):
        """가장 좁은 꼴: 부른 단위의 갈래([1/3])와 명제([3/3])는 부르는 쪽에 올리지 않는다(C-57 의 남은 질문)."""
        c = Copy(self, METER + ("outer.goethe", "bump.goethe"), os.path.join(C57, "calls"))
        place(c, os.path.join(C57, "vacuous", "meter.world"))
        own = check(c, "bump.goethe")
        self.assertEqual(own["exit"], 1)
        self.assertEqual([p["code"] for p in own["branches"]["problems"]], ["function-vacuous"])
        self.assertEqual(check(c, "outer.goethe")["exit"], 0)

    def test_the_callee_propositions_are_not_lifted(self):
        """가장 좁은 꼴의 [3/3] 쪽(독립 검토 T3): 부른 단위의 늘 거짓인 명제도 부르는 쪽에 올리지 않는다."""
        c = calls(self, small=True)
        c.edit("bump.goethe", "always\n  none", "always\n  I1  result equals 0\n      requires checked")
        own = check(c, "bump.goethe")
        self.assertEqual(own["exit"], 1)
        self.assertEqual([p["code"] for p in own["always"]["problems"]], ["function-always"])
        self.assertEqual(problems(own, "places"), [])
        self.assertEqual(check(c, "outer.goethe")["exit"], 0)

    def test_every_value_place_is_told(self):
        """독립 검토 F1: 부른 이름마다 처음 부른 자리 하나에만 알려, 같은 단위를 부른 다른 값의 자리가 "부른 함수 Bump 의 check
        에 기댐"으로 통과했다(같은 출력이 Bump 의 check 가 실패했다고 하면서). 값의 자리는 자리마다 알리고 [2/3] 의 통과에서
        뺀다. 조건과 머리 같은 값이 아닌 자리는 이름마다 처음 부른 자리에 한 번 알린다."""
        c = calls(self, broken=True, small=True)
        c.write("two.goethe", "function Two(n: Small) : Small     uses Meter  grammar: 2\nunapproved\n\nrequires\n  none\n"
                "gives\n  when n at most 3: Bump(n: n)\n  when n more than 3: Bump(n: n)\nalways\n  none\n")
        c.write("pick.goethe", "function Pick(n: Small) : Small     uses Meter  grammar: 2\nunapproved\n\nrequires\n  none\n"
                "gives\n  when Bump(n: n) at most 6: Bump(n: n)\n  when Bump(n: n) more than 6: 0\nalways\n  none\n")
        c.write("pickd.goethe", "decision PickD(n: Small, m: Mode) : Small     uses Meter  grammar: 2\nunapproved\n\n"
                "table\n  | # | m    | Bump(n: n)  | result     |\n  | 1 | Up   | any         | Bump(n: n) |\n"
                "  | 2 | Flat | at most 6   | n          |\n  | 3 | Flat | more than 6 | 0          |\nalways\n  none\n")
        for name, wheres in (("two.goethe", ["함수 Two 의 갈래 1 의 값", "함수 Two 의 갈래 2 의 값"]),
                             ("pick.goethe", ["함수 Pick 의 갈래 1 의 조건", "함수 Pick 의 갈래 1 의 값"]),
                             ("pickd.goethe", ["결정표 PickD 의 머리 Bump(n: n)", "결정표 PickD 의 행 1 의 값"])):
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis", "callee-basis"]))
                self.assertEqual([p["message"].split(": 부른 함수 Bump 의 ")[0] for p in problems(res, "places")],
                                 wheres)
                self.assertEqual([x for x in res["places"]["checked"] if x.get("how") == "call"], [])
                self.assertNotIn("check 에 기댐", text(c, "check", name, "--world", "meter.world"))

    def test_a_decision_callee(self):
        """독립 검토 T2: 부른 단위가 결정표여도 같다(글의 "부른 결정표", 꼴 nested 의 inner_noun)."""
        c = calls(self, small=True)
        c.write("bump_table.goethe", "decision BumpTable(n: Small, m: Mode) : Small     uses Meter  grammar: 2\n"
                "unapproved\n\ntable\n  | # | m    | n           | result |\n  | 1 | Up   | any         | n + 5  |\n"
                "  | 2 | Flat | at most 4   | n      |\n  | 3 | Flat | more than 4 | 0      |\nalways\n  none\n")
        c.write("use_table.goethe", "function UseTable(n: Small, m: Mode) : Small     uses Meter  grammar: 2\nunapproved\n\n"
                "requires\n  none\ngives\n  BumpTable(n: n, m: m)\nalways\n  none\n")
        c.write("mid_table.goethe", "function MidTable(n: Small) : Small     uses Meter  grammar: 2\nunapproved\n\n"
                "requires\n  none\ngives\n  UseTable(n: n, m: Up)\nalways\n  none\n")
        self.assertEqual([p["code"] for p in problems(check(c, "bump_table.goethe"), "places")], ["no-basis"])
        res = check(c, "use_table.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "places")
        self.assertTrue(p["message"].startswith("함수 UseTable 의 gives 의 값: 부른 결정표 BumpTable 의 담는 자리와 근거가 "
                                                "확인되지 않습니다("), p["message"])
        self.assertIn("bump_table.goethe: 결정표 BumpTable 의 행 1 의 값: 결과가 Small 의 한계 0~9 를 넘을 수 있는데",
                      p["message"])
        self.assertEqual((p["params"]["noun"], p["params"]["name"]), ("결정표", "BumpTable"))
        res = check(c, "mid_table.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["callee-basis"]))
        (p,) = problems(res, "places")
        self.assertEqual((p["params"]["form"], p["params"]["noun"], p["params"]["inner"], p["params"]["inner_noun"]),
                         ("nested", "함수", "BumpTable", "결정표"))
        self.assertIn("부른 함수 UseTable 이(가) 부르는 결정표 BumpTable 의 담는 자리와 근거가", p["message"])

    def test_the_example_bill_water(self):
        c = Copy(self, ("waterbill.goethe", "waterbill.world", "tariff.goethe", "bill_water.goethe"),
                 os.path.join(EXAMPLES, "waterbill"))
        self.assertEqual(check(c, "bill_water.goethe", "waterbill.world")["exit"], 0)
        c.edit("tariff.goethe", "(usage times 500) as KRW", "(usage times 5000) as KRW")
        res = check(c, "bill_water.goethe", "waterbill.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(sorted(set(p["code"] for p in problems(res, "closure"))), ["callee-basis"])


# ───────────────────────────── 오류 2: 제안 문서의 머리 ─────────────────────────────

class ProposalTextTest(unittest.TestCase):
    """제안 문서의 머리와 "이 문서가 기대는 것"이 지금의 사실(2단계는 구현, 3·4단계는 구현 전)을 적는다(오류 2).
    뜻은 바꾸지 않았다. 13-2 의 답으로 6절에 한 문장을 더했다(결정 279). C-58 이 다(C-54 다, PR #202)가 병합된 사실에
    맞춰 '다는 구현, 라~바는 구현 전'으로 고쳤다(PR #202 가 넘긴 것). C-54 마가 '라와 마는 구현, 바는 구현 전'으로,
    C-54 바가 '2단계(가~바)는 구현'으로 고쳤다."""

    def setUp(self):
        self.text = read(PROPOSAL)
        self.lines = self.text.split("\n")

    def test_the_status_line(self):
        self.assertIn("1단계(가~사)와 2단계(가~바)는 구현되었고, 3·4단계는 구현 전", self.lines[2])

    def test_the_lines_about_this_document(self):
        self.assertIn("2단계의 단위 가와 나(C-54 가, 나)는 함수 파일(`function`)과 결정표 파일(`decision`)을 들였고",
                      self.lines[2])
        self.assertIn("단위 다(C-54 다)는 생애 주기 표의 한 칸과 `reactions` 표의 한 사건에 구문 짝이 아닌 여러 갈래를 받게 "
                      "했으며(결정 259), 단위 라(C-54 라)는", self.lines[2])
        self.assertIn("단위 바(C-54 바, 전환)는 2단계의 옛 꼴 셋", self.lines[2])
        self.assertIn("1단계가 들인 꼴과 2단계의 가와 나가 들인 함수 파일(`function`)과 결정표 파일(`decision`), 다가 들인 여러 "
                      "갈래, 라가 들인 식과 조건을 읽고, 그 밖의 파일(옛 꼴)과 3·4단계의 구문은 읽지 못합니다", self.lines[14])
        self.assertIn("2단계의 가와 나(`function`, `decision`), 다(여러 갈래), 라(식과 조건), 마(판별 질문과 도구), 바(전환)도 "
                      "구현되었습니다. 3·4단계의 구문", self.lines[16])
        self.assertNotIn("라~바와 3·4단계의 구문은 읽지 못합니다", self.text)
        self.assertIn("272~320", self.lines[2])        # C-59 가 300~310 을, C-54 마가 311 을, 바가 312~317 을, C-61 이 318~320 을 더했다
        self.assertNotIn("다~바와 3·4단계는 구현 전", self.text)

    def test_what_this_document_relies_on(self):
        start = self.text.index("### 이 문서가 기대는 것")
        first = self.text[start:].split("\n- ")[1]
        self.assertTrue(first.startswith("3·4단계의 구문을 쓰는 예제와 그 문법은 검사기로 돌려 보지 "
                                         "않았습니다. 2단계의 가와 나(`function`, `decision`)는 구현되어"), first[:200])
        self.assertIn("다(여러 갈래)도 구현되어 그 예시와 시험 자료로 `check`를 돌려 보았습니다(C-58이 고침)", first)

    def test_section_nine_sentence(self):
        """9절의 audit 예의 겹침·빈틈 줄의 글이 다 뒤의 검사기를 적는다(PR #202 가 넘긴 것, C-58)."""
        self.assertIn("짝이 아닌 여러 갈래는 `#1·#2: 탐색으로(도달한 값에서 정확히 한 갈래가 성립)`로 적습니다(결정 259)", self.text)
        self.assertNotIn("받으므로(8절의 \"판정\") 이 줄에", self.text)

    def test_section_six_sentence(self):
        """C-59(PR #205 의 남은 질문 2 의 답 (가), 결정 303)가 결정 279 를 대체해 이 문장을 바꿨다."""
        self.assertIn("결과가 `yes or no`인 함수의 값에는 `yes`나 `no`를 그대로 적거나 조건(비교, 술어, `and`, `not`)을 "
                      "적습니다(결정 303. 값을 조건으로만 적게 한 결정 279를 대체).", self.text)
        self.assertNotIn("`yes`나 `no`를 그대로 적지 않고 조건(비교, 술어, `and`, `not`)으로 적습니다(결정 279).", self.text)


# ───────────────────────────── 오류 3: 같은 이름의 파일 둘 ─────────────────────────────

class TwiceTest(unittest.TestCase):
    """한 폴더에 같은 이름의 함수나 결정표 파일이 둘이면, 부르는 쪽뿐 아니라 그 둘의 check 도 같은 오류를 낸다(오류 3).
    고치기 전에는 둘 저마다의 check 가 통과하거나 다른 오류를 냈다."""

    USE = ("function UseId(n: Small) : Small     uses Meter  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n"
           "  Id(n: n)\nalways\n  none\n")

    def folder(self, second, name):
        c = meter(self, "twice", "id.goethe")
        place(c, os.path.join(C57, "twice", second), name)
        return c.write("use_id.goethe", self.USE)

    def same(self, c, names, code, text):
        for name in names:
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual((res["exit"], codes(res)), (2, [code]))
                self.assertEqual(messages(res), [text])

    def test_two_functions(self):
        c = self.folder("id.goethe", "id2.goethe")
        self.same(c, ("id.goethe", "id2.goethe", "use_id.goethe"), "function-form",
                  "함수 파일을 해석하지 못했습니다: 함수 Id 이(가) 같은 폴더에 둘 있습니다(id.goethe, id2.goethe)")

    def test_a_function_and_a_decision(self):
        c = self.folder("id_table.goethe", "id_table.goethe")
        self.same(c, ("id.goethe", "id_table.goethe", "use_id.goethe"), "decision-form",
                  "결정표 파일을 해석하지 못했습니다: 함수나 결정표 Id 이(가) 같은 폴더에 둘 있습니다(id.goethe, id_table.goethe)")

    def test_two_decisions(self):
        c = self.folder("id_table.goethe", "id_table.goethe")
        os.remove(c.path("id.goethe"))
        place(c, os.path.join(C57, "twice", "id_table.goethe"), "id_table2.goethe")
        for name in ("id_table.goethe", "id_table2.goethe", "use_id.goethe"):
            with self.subTest(name=name):
                res = check(c, name)
                self.assertEqual(res["exit"], 2)
                self.assertIn("Id 이(가) 같은 폴더에 둘 있습니다(id_table.goethe, id_table2.goethe)", messages(res)[0])


# ───────────────────────────── 13-1, 13-2, 199-11: 함수의 꼴 ─────────────────────────────

class NoInputTest(unittest.TestCase):
    """입력이 없는 함수와 결정표는 읽을 때의 오류다(13-1 의 답 (가), 결정 278). 고치기 전에는 함수가 통과했다."""

    def test_a_function(self):
        res = check(meter(self, "forms", "seven.goethe"), "seven.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-form"]))
        self.assertEqual(messages(res), ["함수 파일을 해석하지 못했습니다: 함수 Seven 에 입력이 없습니다. 함수는 입력을 하나 "
                                         "이상 받습니다(부록의 function). 입력 없는 값은 어휘에 매개변수 없는 define 으로 적습니다"])

    def test_a_decision(self):
        res = check(meter(self, "forms", "seven_table.goethe"), "seven_table.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["decision-form"]))
        self.assertIn("결정표 SevenTable 에 입력이 없습니다. 결정표는 입력을 하나 이상 받습니다(부록의 decision)",
                      messages(res)[0])


class YesNoValueTest(unittest.TestCase):
    """결과가 yes or no 인 함수의 값은 조건으로 적는다(13-2 의 답 (나), 결정 279). 판정은 그대로이고 글에 한 문장을 더했다.
    C-59(PR #205 의 남은 질문 2 의 답 (가), 결정 303)가 결정 279 를 대체해 값의 yes, no 를 받는다(예전에는 expr-kind,
    종료 코드 2)."""

    def test_literals(self):
        res = check(meter(self, "forms", "big.goethe"), "big.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_conditions(self):
        res = check(meter(self, "forms", "big_cond.goethe"), "big_cond.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_literal_with_since_guard(self):
        """독립 검토 F4: when 갈래의 값의 맨 바깥에 since guard 를 붙인 yes 도 맨 yes 와 같다(예전에는 "식 은(는) …").
        C-59(결정 303)부터 둘 다 받는다."""
        c = meter(self, "forms", "big.goethe")
        c.write("big_since.goethe", "function BigSince(n: Small) : yes or no    uses Meter  grammar: 2\nunapproved\n\n"
                "requires\n  none\ngives\n  when n at least 3: yes since guard\n  when n less than 3: n equals 0\n"
                "always\n  none\n")
        res = check(c, "big_since.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))


class GivesPlaceTest(unittest.TestCase):
    """결과가 yes or no 인 함수의 gives 값에는 whenever, exactly when, between 을 쓰지 못한다(199-11 의 답 (가), 결정 286).
    고치기 전에는 받았다."""

    def test_a_branch_value(self):
        res = check(meter(self, "forms", "wide_gives.goethe"), "wide_gives.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["construct-place"]))
        self.assertEqual(res["diagnostics"][0]["params"],
                         {"construct": "between … inclusive", "place": "함수 WideGives 의 갈래 1 의 값"})

    def test_exactly_when_alone(self):
        """독립 검토 T5: 셋 가운데 exactly when 만 둔 값도 막는다."""
        c = meter(self, "forms", "wide_gives.goethe")
        c.edit("wide_gives.goethe", "n between 5 and 9 inclusive", "n at least 6")
        res = check(c, "wide_gives.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["construct-place"]))
        self.assertEqual(res["diagnostics"][0]["params"],
                         {"construct": "exactly when", "place": "함수 WideGives 의 갈래 2 의 값"})

    def test_a_plain_value(self):
        res = check(meter(self, "forms", "whenever_gives.goethe"), "whenever_gives.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["construct-place"]))
        self.assertEqual(res["diagnostics"][0]["params"],
                         {"construct": "whenever", "place": "함수 WheneverGives 의 gives 의 값"})


# ───────────────────────────── 199-2: 함수 쪽의 선택 규칙 ─────────────────────────────

class FunctionChoiceTest(unittest.TestCase):
    """함수의 when 갈래가 살피는 식이 둘 이상이거나 갈래가 다섯을 넘으면 결정표로 쓴다(199-2 의 답 (가), 결정 284, 118, 134).
    고치기 전에는 받았다."""

    def choice(self, name, *more):
        return check(meter(self, "choice", name, *more), name)

    def refused(self, name, exprs, n, rows, *more):
        res = self.choice(name, *more)
        self.assertEqual((res["exit"], codes(res)), (2, ["function-choice"]))
        p = res["diagnostics"][0]["params"]
        self.assertEqual((p["exprs"], p["n"], p["rows"]), (exprs, n, rows))
        self.assertTrue(messages(res)[0].endswith("결정표로 씁니다(결정 118, 134)"), messages(res)[0])

    def test_two_expressions(self):
        self.refused("pair.goethe", "n, m", 2, 3)

    def test_six_branches(self):
        self.refused("six.goethe", "n", 1, 6)

    def test_a_yes_no_input_compared(self):
        self.refused("flag.goethe", "b, n", 2, 3)

    def test_a_yes_no_call_used_as_a_condition(self):
        self.assertEqual(self.choice("by_call.goethe", "is_big.goethe")["exit"], 0)
        # C-58(PR #200 의 남은 질문 4, 결정 299)부터 부름을 인자째로 적는다(예전에는 IsBig(…))
        self.refused("by_call_two.goethe", "IsBig(n: n), n", 2, 3, "is_big.goethe")

    def test_the_same_tree_counts_once(self):
        res = self.choice("same.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_grade_has_five_branches(self):
        c = Copy(self, ("school.goethe", "school.world", "grade.goethe"), os.path.join(EXAMPLES, "school"))
        res = check(c, "grade.goethe", "school.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"]), (0, 10))
        c.edit("grade.goethe", "  when score less than 60:", "  when score less than 30: F\n  when score less than 60:")
        self.assertIn("function-choice", codes(check(c, "grade.goethe", "school.world")))


# ───────────────────────────── 199-1: 단순한 비교 ─────────────────────────────

class NarrowTest(unittest.TestCase):
    """넓은 타입의 since guard 를 좁히는 단순한 비교에 결정표 칸의 between 과 열거 입력의 is one of 를 더했다(199-1 의 답 (가),
    결정 283). is not 과 or 는 더하지 않았다."""

    def narrow(self, name):
        c = Copy(self, ("narrow.goethe", "narrow.world", name), os.path.join(C57, "narrow"))
        return check(c, name, "narrow.world")

    def test_between_and_is_one_of(self):
        res = self.narrow("band.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_the_narrowed_interval_still_finds_the_limit(self):
        """독립 검토 T4: between 으로 좁힌 구간에서도 한계를 넘는 값은 잡는다(아래 끝 0 에서 x - 1 은 -1)."""
        c = Copy(self, ("narrow.goethe", "narrow.world", "band.goethe"), os.path.join(C57, "narrow"))
        c.edit("band.goethe", "  | 2 | is one of Mid, High | equals 0                            | 0                 |\n", "")
        c.edit("band.goethe", "| 3 | is one of Mid, High | between 1 and", "| 2 | is one of Mid, High | between 0 and")
        res = check(c, "band.goethe", "narrow.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-negative"]))
        d = res["diagnostics"][0]
        self.assertEqual(d["params"]["form"], "interval")
        self.assertIn("좁힌 입력의 구간(x 0~10000000000)에서 식의 범위 -1~9999999999 가 Huge 의 한계", d["message"])

    def test_is_not_is_still_enumerated(self):
        res = self.narrow("band_not.goethe")
        self.assertEqual((res["exit"], codes(res)), (1, ["decision-negative"]))
        self.assertEqual(res["diagnostics"][0]["params"]["form"], "too-many")
        # C-59(결정 300, 독립 검토 decision-1): 함수의 when 갈래의 between 도 좁히므로 글이 그 자리를 함께 적는다
        self.assertIn("결정표의 칸과 함수의 when 갈래의 between <정수> and <정수> inclusive, 열거나 예·아니오 입력과 값 하나의 "
                      "equals, 열거 입력의 is one of, 그것들을 and 로 이은 것", messages(res)[0])


# ───────────────────────────── 199-10, 199-13: 기능의 부름의 근거 ─────────────────────────────

def halve(test, name, folder="c57/requires"):
    c = Copy(test, ("meter.goethe", "meter.world", "halve.goethe", "spread.goethe"), os.path.join(C54, "calls"))
    return place(c, os.path.join(FIXTURES, folder, name))


class RequiresGuardTest(unittest.TestCase):
    """기능에서 requires 가 있는 함수의 부름은 부름을 바로 감싼 since guard 만 근거로 받는다(199-10 의 답 (가), 결정 285).
    고치기 전에는 since <문장> 과 since guard, I1 아래의 부름이 통과했다. C-58(결정 294)부터 since guard, I1 은 다시 받는다."""

    def forms(self, res):
        return [(p["code"], p["params"].get("form")) for p in problems(res, "closure") if p["code"] == "requires-since"]

    def test_since_a_statement(self):
        res = check(halve(self, "halve_statement.goethe"), "halve_statement.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(self.forms(res), [("requires-since", None)])
        self.assertTrue(messages(res)[0].endswith("부름 바로 뒤에 since guard 를 적습니다"), messages(res)[0])

    def test_since_a_list(self):
        """C-57 은 가장 좁은 꼴로 guard 가 다른 근거와 함께 든 목록을 받지 않았다(꼴 guard-list). C-58 이 PR #200 의 남은
        질문 2 의 답(결정 294)대로 받게 해 뒤집었다."""
        res = check(halve(self, "halve_list.goethe"), "halve_list.goethe")
        self.assertEqual(res["exit"], 0)
        self.assertEqual(self.forms(res), [])

    def test_a_row_without_a_condition(self):
        res = check(halve(self, "halve_no_since.goethe", "c54/calls"), "halve_no_since.goethe")
        self.assertEqual(self.forms(res), [("requires-since", "feature-any")])

    def test_a_place_without_since_guard(self):
        """독립 검토 T1: since guard 를 적지 못하는 자리(always 의 불변식)의 부름은 꼴 feature-nowhere."""
        c = halve(self, "halve_since.goethe", "c54/calls")
        c.edit("halve_since.goethe", "always\n  none", "always\n  I1  (Halve(n: g1.level)) at most 9\n      requires checked")
        res = check(c, "halve_since.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(self.forms(res), [("requires-since", "feature-nowhere")])

    def test_since_guard(self):
        res = check(halve(self, "halve_since.goethe", "c54/calls"), "halve_since.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))


class RefusesListTest(unittest.TestCase):
    """거절할 수 있는 함수의 부름은 guard 가 든 근거 목록도 받는다(199-13 의 답 (가), 결정 287). 고치기 전에는 function-call 의
    읽을 때의 오류였다. 거절 갈래에 닿는지는 since guard 하나일 때처럼 본다."""

    def test_accepted(self):
        res = check(halve(self, "spread_list.goethe"), "spread_list.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_reached_refusal_is_still_found(self):
        c = halve(self, "spread_list.goethe")
        c.edit("spread_list.goethe", "| 1 | Set | n is not 0      |", "| 1 | Set | n at most 9     |")
        c.edit("spread_list.goethe", "| 2 | Set | not (n is not 0) |", "| 2 | Set | not (n at most 9) |")
        res = check(c, "spread_list.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertTrue(any("함수 Spread 이(가) 입력 (n 0) 을(를) 거절합니다" in m for m in messages(res)), messages(res))


# ───────────────────────────── 197-2: handled by 의 글 ─────────────────────────────

class HandledTableTest(unittest.TestCase):
    """handled-no-target, handled-form, handled-self, handed-off 의 글이 표의 이름을 쓴다(197-2, C-56 의 남은 질문 2).
    고치기 전에는 reactions 표의 행에도 "lifecycle #3" 이라고 했다. 판정은 그대로다."""

    CASES = (
        ("self_doorbell.goethe", "handled-self", "reactions #3: handled by 가 이 기능 MuteDoorbell 자신을 가리킵니다"),
        ("none_doorbell.goethe", "handled-no-target", "reactions #3: handled by 뒤에 넘겨받을 기능의 이름이 없습니다"),
        ("form_doorbell.goethe", "handled-form", "reactions #3: handled by 뒤에는 기능 이름 하나를 적어야 합니다"),
        ("handed_doorbell.goethe", "handed-off", "reactions #3 은 Other 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다"),
    )

    def test_the_table_name(self):
        for name, code, text in self.CASES:
            with self.subTest(name=name):
                c = Copy(self, ("bell.goethe", "bell.world"), os.path.join(EXAMPLES, "bell"))
                place(c, os.path.join(C57, "bell", name))
                res = check(c, name, "bell.world")
                (d,) = [d for d in res["diagnostics"] if d["code"] == code]
                self.assertTrue(d["message"].startswith(text), d["message"])
                self.assertNotIn("lifecycle", d["message"])
                self.assertEqual(d["params"]["table"], "reactions")


# ───────────────────────────── 197-1: monitor 의 셈 ─────────────────────────────

class MonitorAlertTest(unittest.TestCase):
    """monitor 도 handled by 걸음의 if broken 경보를 count of 와 only after 의 판정에 넣는다(197-1 의 답 (가), 결정 281).
    고치기 전에는 넣지 않아 같은 사건열에서 예시와 판정이 갈렸다. 표의 상태는 그대로다(결정 188의 3)."""

    def run_monitor(self, feature, log):
        c = Copy(self, ("notify.goethe", "notify.world", feature, log), os.path.join(C57, "count"))
        res = c.run("monitor", feature, c.path(log), "--world", "notify.world")
        return res, " ".join(messages(res))

    def test_the_alert_is_counted(self):
        res, text = self.run_monitor("notice_seen.goethe", "seen.jsonl")
        self.assertNotIn("진술에 없는 출력", text)
        self.assertNotIn("진술이 요구한 출력이 없습니다", text)
        self.assertIn("가정 A1 이(가) 깨진 것이 관측되었습니다", text)

    def test_the_wrong_output_is_found(self):
        _, text = self.run_monitor("notice_seen.goethe", "unseen.jsonl")
        self.assertIn("진술에 없는 출력 Unseen(p1)", text)
        self.assertIn("진술이 요구한 출력이 없습니다: Seen(p1)", text)

    def test_only_after_the_alert(self):
        _, text = self.run_monitor("notice_after.goethe", "paid.jsonl")
        self.assertIn("가정 A1 이(가) 깨진 것이 관측되었습니다", text)
        self.assertNotIn("가정 A2", text)
        self.assertNotIn("진술에 없는 출력", text)


# ───────────────────────────── 199-0: 검사 시간 ─────────────────────────────

class CheckTimeTest(unittest.TestCase):
    """--full 이 기본 설정으로 통과하도록 오래 걸리는 검사의 제한을 올렸다(199-0 의 답 (가), 결정 282). O09 의 범위는 줄이지
    않았다(약화 없음)."""

    def test_the_limits(self):
        """scripts/test_check.py 의 test_long_checks_wait_longer 와 같은 값을 여기서도 본다. pg-site 는 C-62 가 60분으로
        늘렸다(결정 324)."""
        scripts = os.path.join(REPO, "scripts")
        sys.path.insert(0, scripts)
        self.addCleanup(sys.path.remove, scripts)
        spec = importlib.util.spec_from_file_location("c57_repo_check", os.path.join(scripts, "check.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        class Args(object):
            timeout = 20
        by = {c.cid: c.timeout(Args) for c in mod.checks()}
        self.assertEqual((by["lang-unit"], by["pg-site"], by["pg-press"]), (40, 60, 90))

    def test_the_bad_inputs_wait_longer(self):
        from tests import test_c21_contract
        self.assertEqual(test_c21_contract.BAD_INPUT_TIMEOUT, 1200)
        self.assertGreater(test_c21_contract.BAD_INPUT_TIMEOUT, conformance.TIMEOUT)


# ───────────────────────────── 결정 291: 예제 셋 ─────────────────────────────

class ExamplesTest(unittest.TestCase):
    """예제 65, 15, 66 은 원고 그대로 지시가 적은 수로 통과한다(결정 291)."""

    def example(self, folder, names):
        return Copy(self, names, os.path.join(EXAMPLES, folder))

    def test_grade(self):
        c = self.example("school", ("school.goethe", "school.world", "grade.goethe"))
        res = check(c, "grade.goethe", "school.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"], codes(res)), (0, 10, []))

    def test_parking_fee(self):
        c = self.example("carpark", ("carpark.goethe", "carpark.world", "parking_fee.goethe"))
        res = check(c, "parking_fee.goethe", "carpark.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"], codes(res)), (0, 10, []))
        self.assertIn("vocabulary Carpark ", read(c.path("carpark.goethe")))

    def test_tariff_and_bill_water(self):
        c = self.example("waterbill", ("waterbill.goethe", "waterbill.world", "tariff.goethe", "bill_water.goethe"))
        res = check(c, "tariff.goethe", "waterbill.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"], codes(res)), (0, 6, []))
        res = check(c, "bill_water.goethe", "waterbill.world")
        self.assertEqual(res["exit"], 0)
        self.assertEqual((res["exploration"]["states"], res["exploration"]["edges"]), (70, 420))


# ───────────────────────────── 문서 ─────────────────────────────

class DocsTest(unittest.TestCase):
    """결정 기록, 예제의 README, 평가 기록, 안내서의 글."""

    def test_the_decisions(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in range(278, 292):
            with self.subTest(n=n):
                self.assertIn('<a id="d%d"></a>\n#### %d. ' % (n, n), text)
                self.assertIn("| [%d](#d%d) | " % (n, n), text)
        # C-58 이 292~299 를, C-59 가 300~310 을, C-54 마가 311 을, 바가 312~317 을, C-61 이 318~320 을 더해 272~320 이다
        self.assertIn("272~320", text.split("\n")[17])
        self.assertIn("그 선택은 [결정 290](#d290)이 적었다(C-57).", text)
        self.assertIn("| [120](#d120) | `whenever`, `exactly when`, `between`의 자리 제한을 goethe 2에서도 잇는다 | "
                      "채택(일부 대체됨) |", text)
        section = text[text.index('<a id="d278"></a>'):text.index('<a id="d292"></a>')]   # C-58 이 뒤에 292~299 를 더함
        self.assertEqual(section.count("누가: 사용자가 직접 정했다"), 14)

    def test_the_examples_readme(self):
        text = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("## 평가 반복 13바퀴의 함수와 기능(C-57)", text)
        for case in ("c57-example-grade", "c57-example-parking-fee", "c57-example-tariff", "c57-example-bill-water"):
            self.assertIn(case, text)
            self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, case)), case)
        self.assertIn("기능 서른일곱", text)

    def test_the_review_record(self):
        text = read(os.path.join(DOCS, "reviews", "2026-12-20-review-loop-13.md"))
        self.assertIn("`59fadcb`", text)
        for finding in ("| 1 |", "| 2 |", "| 3 |", "| 4 |", "| 13-1 |", "| 13-2 |", "| 13-3 |", "| #197-1 |", "| #197-2 |",
                        "| #199-0 |", "| #199-1 |", "| #199-2 |", "| #199-10 |", "| #199-11 |", "| #199-13 |"):
            self.assertIn(finding, text)

    def test_the_guide_for_called_units(self):
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("`callee-basis`", ai)
        self.assertIn("`function-choice`", ai)
        self.assertIn("부른 함수나 결정표의 근거가 확인되지 않으면 부르는 쪽이 아니라 그 파일을 고쳐 그 파일의 check 가 "
                      "통과하게 한다.", ai)


if __name__ == "__main__":
    unittest.main()
