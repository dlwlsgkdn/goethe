# -*- coding: utf-8 -*-
"""goethe 2의 2단계의 바(C-54, 전환)의 시험. 제안 문서 docs/proposals/goethe-2-core-grammar.md 17.3 의 할 일 10 과 11, 그리고
앞 PR 이 바로 미룬 것(PR #205 의 남은 질문 10, PR #208 의 남은 질문 1, 2, 19).

  cd goethe-lang
  python3 -m unittest tests.test_c54_switch

옛 꼴 셋(예·아니오를 내는 맨 부름, 문법의 낱말과 같은 받는 값의 이름, policy 절)이 자리마다 오류인지, 저장소의 새 꼴 진술에 그 셋이
남지 않았는지, 기능의 audit 과 diff 의 새 줄과 구문 짝의 경계 변이와 포화의 주의가 뜻한 자리에만 나오는지를 본다. 출력째로 지키는
것은 적합성 사례 c54-switch-* 이다.
"""
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, errors, read

from goethe_lang import syntax  # noqa: E402

REPO = os.path.join(conformance.GOETHE_LANG, os.pardir)
SWITCH = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c54", "switch")
BASE = ("till.goethe", "till.world", "sparse.world", "big.goethe")

# 옛 꼴을 일부러 적은 시험 자료. 새 꼴의 진술에 남은 옛 꼴을 찾을 때 뺀다
KEPT = {"goethe-lang/tests/fixtures/c03_form_errors.goethe",
        "goethe-lang/tests/fixtures/c54/switch/policy_none.goethe"}
BARE = {f"goethe-lang/tests/fixtures/c54/switch/{n}.goethe" for n in (
    "bare_cells", "bare_feature", "bare_values", "bare_define/till")}
# 예·아니오 필드에 담는 부름은 견주지 않는다(부름 뒤의 since. 결정 401, C-73)
BARE |= {f"goethe-lang/tests/fixtures/c73/depot/{n}.goethe" for n in ("yesno_call", "yesno_call_refused")}
# 사건의 예·아니오 값에 싣는 부름도 같다(결정 406, C-74)
BARE |= {f"goethe-lang/tests/fixtures/c74/depot/{n}.goethe" for n in ("said_call", "said_call_refused")}
# 함수의 예·아니오 입력에 주는 부름도 같다(결정 414, C-75)
BARE |= {f"goethe-lang/tests/fixtures/c75/depot/{n}.goethe" for n in ("pick_call", "pick_call_refused")}
# 늘 답하는 함수의 답을 담는 부름은 since 없이 적는다(결정 421, C-77). yesno_condition 은 조건을 값으로 담아 오류인 자료다
BARE |= {f"goethe-lang/tests/fixtures/c77/depot/{n}.goethe" for n in ("yesno_always", "yesno_condition")}
# 정의의 답을 담는 부름도 같다(결정 425, C-78)
BARE.add("goethe-lang/tests/fixtures/c78/keep/stored.goethe")

# 결과 타입이 yes or no(그 이름을 붙인 고정 자료의 타입 Flag 포함)인 정의, 함수, 결정표의 이름과, 부름의 앞뒤에서 견주거나 셈하는 낱말
YESNO = re.compile(r"(?m)^(?:define|function|decision)\s+(\w+)\s*\([^\n]*\)\s*:\s*(?:yes or no|Flag)\b")
OPERATOR = r"(?:equals|is not|is one of|at least|at most|more than|less than|between|plus|minus|times|[-+])"


def bare_calls(text, names):
    """진술의 글에서 이름이 names 에 드는 부름 가운데 앞뒤에 견주거나 셈하는 낱말이 없는 것들. 머리줄과 결정표의 머리 행은 뺀다.
    부름과 낱말 사이의 since 는 건너뛴다((Big(n: x) since I1) equals yes 도 견준 것이다. C-78)."""
    out = []
    for line in re.sub(r"\s*--.*", "", text).split("\n"):
        if re.match(r"(?:define|function|decision)\b|\s*\|\s*#", line):
            continue
        for m in re.finditer(r"\b(\w+)\(", line):
            end, depth = m.end(), 1
            while end < len(line) and depth:
                depth += {"(": 1, ")": -1}.get(line[end], 0)
                end += 1
            if m.group(1) in names and not re.match(
                    rf"(?: since [\w.]+(?:, [\w.]+)*)?\s*\)*\s*{OPERATOR}(?!\w)", line[end:]) and not re.search(
                    rf"(?<!\w){OPERATOR}\s*\(*$", line[:m.start()]):
                out.append(line[m.start():end])
    return out


LIFE = """feature Life                                  uses Till  grammar: 2
unapproved

assumes
  none

observes
  received : Put
  state    : Desk.state

lifecycle Desk.state     resting: Idle, Open, Shut
  | # | in         | on  | when                                             | next | does    | emits   |
  | 1 | Idle, Open | Put | (desk.state equals Idle) and (coin at least 30)  | Open | nothing | nothing |
  | 2 | Idle, Open | Put | (desk.state equals Idle) and (coin less than 30) | Idle | nothing | nothing |
  | 3 | Idle, Open | Put | desk.state equals Open                           | Shut | nothing | nothing |
  | 4 | Shut       | Put | ignored |

always
  none

within
  none

delegated
  none

outside
  none
"""


def till(test, *names):
    return Copy(test, BASE + names, SWITCH)


def life(test, *rows):
    """LIFE 의 표의 행만 rows 로 바꾼 기능 life.goethe 의 사본. check 를 통과하는 것을 본다."""
    c = till(test)
    c.edit("till.goethe", "  mood : Mood\n", "  mood : Mood\n  state : one of Idle, Open, Shut\n")
    head, rest = LIFE.split("  | 1 |", 1)
    c.write("life.goethe", head.replace("assumes\n  none", "assumes\n  A1  opaque: a desk\n      requires assumed") + "".join(f"  | {r} |\n" for r in rows)
            + "\nalways" + rest.split("\nalways", 1)[1])
    test.assertEqual(errors(c.check("life.goethe", "--world", "sparse.world")), [])
    return c


def said(res):
    return [(d["code"], d["location"]["line"], d["message"]) for d in errors(res)]


class BareCallTest(unittest.TestCase):
    """결정 260 의 2: 결과 타입이 yes or no 인 부름은 equals yes, equals no 로 견준 것만 조건이다."""

    def test_every_place_of_a_feature(self):
        res = till(self, "bare_feature.goethe").check("bare_feature.goethe", "--world", "till.world")
        self.assertEqual(res["exit"], 2)
        self.assertEqual({c for c, _, _ in said(res)}, {"expr-kind"})
        self.assertEqual([n for _, n, _ in said(res)], [15, 16, 21, 23, 25, 27, 29, 45])
        for _, _, msg in said(res):
            self.assertIn("equals yes' 나 '", msg)
            self.assertIn("(결정 260)", msg)

    def test_the_compared_form_passes(self):
        """같은 글에 equals yes 와 equals no 를 붙이면 통과한다. 부름끼리의 견주기와 결정표 머리의 부름 열도 그대로다."""
        c = till(self, "bare_feature.goethe")
        t = read(c.path("bare_feature.goethe"))
        for old, new in (("not Big(coin: coin)", "Big(coin: coin) equals no"),
                         ("| Big(coin: coin) ", "| Big(coin: coin) equals yes "),
                         ("not rich(desk: desk)", "desk.paid at most 50"),
                         ("I1  for every desk in desks: rich(desk: desk)",
                          "I1  for every desk in desks: rich(desk: desk) equals rich(desk: desk)")):
            self.assertEqual(t.count(old), 1, old)
            t = t.replace(old, new)
        t = re.sub(r"(rich\(desk: \w+\))(?! equals)(?=\n|:|\))", r"\1 equals yes", t).replace(
            "equals rich(desk: desk) equals yes", "equals rich(desk: desk)")
        res = c.write("bare_feature.goethe", t).check("bare_feature.goethe", "--world", "till.world")
        self.assertEqual(codes(res), [], res["diagnostics"])

    def test_function_and_decision(self):
        res = till(self, "bare_values.goethe").check("bare_values.goethe", "--world", "till.world")
        self.assertEqual([(c, n) for c, n, _ in said(res)], [("expr-kind", 8), ("expr-kind", 9)])
        c = till(self, "bare_cells.goethe")
        res = c.check("bare_cells.goethe", "--world", "till.world")
        self.assertEqual([(c, n) for c, n, _ in said(res)], [("expr-kind", 8)])
        c.edit("bare_cells.goethe", "| Big(coin: coin) |\n", "| no              |\n")
        self.assertEqual(c.check("bare_cells.goethe", "--world", "till.world")["exit"], 0)

    def test_a_named_yes_or_no_type(self):
        """이름 붙인 예·아니오 타입(type Flag is yes or no)을 내는 함수의 부름도 같다."""
        c = till(self, "pay.goethe")
        c.edit("till.goethe", "type Mood is one of Calm, Rush\n", "type Mood is one of Calm, Rush\ntype Flag is yes or no\n")
        c.edit("big.goethe", ": yes or no ", ": Flag ")
        self.assertEqual(c.check("pay.goethe", "--world", "till.world")["exit"], 0)
        c.edit("pay.goethe", "Big(coin: coin) equals yes", "Big(coin: coin)")
        self.assertEqual([x[:2] for x in said(c.check("pay.goethe", "--world", "till.world"))], [("expr-kind", 15)])

    def test_since_does_not_hide_it(self):
        """맨 바깥의 since 를 지나도 맨 부름이고, 글에는 since 를 빼고 적는다."""
        c = till(self, "pay.goethe")
        c.edit("pay.goethe", "Big(coin: coin) equals yes |", "Big(coin: coin) since guard |")
        res = c.check("pay.goethe", "--world", "till.world")
        self.assertEqual(res["exit"], 2)
        self.assertNotIn("Traceback", str(res))

    def test_condition_text_names_either(self):
        """조건이 아닌 식의 글이 either 도 적는다(PR #205 의 남은 질문 10)."""
        c = till(self, "pay.goethe")
        c.edit("pay.goethe", "Big(coin: coin) equals yes |", "coin + 1 |")
        msg = said(c.check("pay.goethe", "--world", "till.world"))[0][2]
        self.assertIn("and·either·not·whenever 의 항", msg)
        self.assertIn("비교, 술어, and, either, not", msg)


class PolicyTest(unittest.TestCase):
    """결정 273 의 3: 새 꼴의 policy 절은 none 만 적었어도 오류다."""

    def test_policy(self):
        c = till(self, "policy_none.goethe")
        res = c.check("policy_none.goethe", "--world", "till.world")
        self.assertEqual([x[:2] for x in said(res)], [("policy-unsupported", 24)])
        c.edit("policy_none.goethe", "policy\n  none\n\n", "")
        self.assertEqual(c.check("policy_none.goethe", "--world", "till.world")["exit"], 0)

    def test_each_head(self):
        """두 번 적었으면 머리마다 알린다."""
        c = till(self, "policy_none.goethe")
        c.edit("policy_none.goethe", "policy\n  none\n\n", "policy\n  none\n\npolicy\n  none\n\n")
        self.assertEqual([x[:2] for x in said(c.check("policy_none.goethe", "--world", "till.world"))],
                         [("policy-unsupported", 24), ("policy-unsupported", 27)])

    def test_it_is_not_a_required_section(self):
        """policy 절이 없는 것은 빠진 절이 아니다."""
        res = till(self, "pay.goethe").check("pay.goethe", "--world", "till.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])


class EventWordTest(unittest.TestCase):
    """결정 261: 받는 사건의 값의 이름은 문법의 낱말과 같을 수 없다."""

    def words(self, name):
        c = Copy(self, ("till.goethe", "till.world", "shift.goethe"), os.path.join(SWITCH, "words"))
        c.edit("till.goethe", "coin: Coin, by: Clerk, count: Coin)", f"coin: Coin, {name}: Clerk)")
        return c.check("shift.goethe", "--world", "till.world")

    def test_the_received_event(self):
        res = Copy(self, ("till.goethe", "till.world", "shift.goethe"), os.path.join(SWITCH, "words")).check(
            "shift.goethe", "--world", "till.world")
        self.assertEqual([x[:2] for x in said(res)], [("event-value", 9), ("event-value", 9)])
        self.assertIn("문법의 낱말 by", said(res)[0][2])
        self.assertIn("문법의 낱말 count", said(res)[1][2])

    def test_each_word(self):
        """막는 낱말마다 오류이고, 행의 칸에서 낱말로 읽지 않는 이름은 받는다."""
        for name in sorted(syntax.ROW_WORDS):
            with self.subTest(name):
                self.assertEqual([x[:2] for x in said(self.words(name))], [("event-value", 9)])
        for name in ("customer", "clerk", "resting", "received", "drop", "now", "first"):
            with self.subTest(name):
                self.assertEqual(codes(self.words(name)), [])

    def test_the_words_are_lowercase_names(self):
        self.assertTrue(all(re.fullmatch(r"[a-z]+", w) for w in syntax.ROW_WORDS))
        for w in ("by", "of", "is", "one", "as", "since", "guard"):
            self.assertIn(w, syntax.ROW_WORDS)


class RepositoryTest(unittest.TestCase):
    """할 일 11: 저장소의 새 꼴(grammar: 2) 진술에 옛 꼴 셋이 남지 않았다."""

    def units(self):
        for top in ("goethe-lang", "goethe-playground"):
            for root, dirs, names in os.walk(os.path.join(REPO, top)):
                dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "build", "dist", "node_modules")]
                for n in sorted(names):
                    if n.endswith(".goethe"):
                        p = os.path.join(root, n)
                        text = read(p)
                        if "grammar: 2" in text.split("\n", 1)[0]:
                            yield os.path.relpath(p, REPO).replace(os.sep, "/"), text

    def test_no_policy_section(self):
        left = [p for p, t in self.units() if re.search(r"(?m)^policy\b", t) and p not in KEPT]
        self.assertEqual(left, [])

    def test_no_word_as_a_received_value(self):
        """기능이 받는 사건의 값의 이름에 문법의 낱말이 없다."""
        left = []
        for p, t in self.units():
            m = re.search(r"(?m)^  received\s*:\s*(.+)$", t)
            u = re.match(r"feature \S+\s+uses (\S+)", t)
            if not m or not u or "/c54/switch/words/" in p:
                continue
            here = os.path.dirname(os.path.join(REPO, p))
            for v in (read(os.path.join(here, n)) for n in os.listdir(here) if n.endswith(".goethe")):
                if not re.match(rf"vocabulary {u.group(1)}\b", v):
                    continue
                for ev in re.split(r",\s*", m.group(1).split("--")[0].strip()):
                    d = re.search(rf"(?m)^event {re.escape(ev)}\((.*)\)", v)
                    names = re.findall(r"(\w+)\s*:", d.group(1)) if d else []
                    left += [(p, ev, n) for n in names if n in syntax.ROW_WORDS]
        self.assertEqual(left, [])

    def test_no_bare_call(self):
        """예·아니오를 내는 정의, 함수, 결정표의 부름을 견주지 않고 적은 줄(결정 260)이 일부러 둔 자료에만 있다. 고정 자료의 폴더에는
        어휘나 범위가 없는 것이 많아 검사기로 읽지 않고 글로 찾는다."""
        texts = dict(self.units())
        names = {n for t in texts.values() for n in YESNO.findall(t)}
        self.assertLessEqual({"all_lines_fit", "has_room", "IsBig"}, names)
        self.assertEqual({p for p, t in texts.items() if bare_calls(t, names)}, BARE)
        # 찾는 글 자체: 옮긴 줄에서 equals 를 빼면 걸리고, 머리줄과 결정표의 부름 열과 견준 부름은 걸리지 않는다
        lend = texts["goethe-lang/prototype/lend_book.goethe"]
        self.assertTrue(bare_calls(lend.replace(" equals yes", "", 1), names))
        self.assertEqual(bare_calls("define rich(desk) : yes or no\n  | # | IsBig(n: n) | result |\n"
                                    "  when IsBig(n: n) equals IsBig(n: m): 0\n  when (IsBig(n: n) equals no): 1\n", names), [])
        self.assertEqual(bare_calls("  when (not IsBig(n: n)) and (n at least 1): 1\n  is rich(desk: d)\n",
                                    names | {"rich"}), ["IsBig(n: n)", "rich(desk: d)"])


class AuditTest(unittest.TestCase):
    """PR #208 의 남은 질문 2: 기능의 audit 의 새 줄."""

    def audit(self, c, name, world="till.world"):
        c.check(name, "--world", world)
        res = c.run("audit", name, "--world", world)
        return res["reliance"]

    def test_the_new_keys(self):
        r = self.audit(till(self, "take.goethe"), "take.goethe")
        self.assertEqual(r["impossible"], [{"row": "5", "since": [
            {"id": "A1", "text": "opaque: a terminal never sends a part from 10 to 29"}]}])
        got = [(e["row"], e["cond"], e["values"], e["missing"]) for e in r["edges"]]
        self.assertEqual(got, [("1", "coin at least 30", [29, 30], []), ("3", "part less than 10", [9], [10]),
                               ("4", "part at least 30", [30], [29])])
        whole = [(b["rows"], b.get("whole")) for b in r["branches"]]
        self.assertIsNone(whole[0][1])                       # 구문 짝은 구문이 정한다
        self.assertEqual(whole[1][1], {"gap": None, "overlap": None, "ending": True})

    def test_nothing_to_say(self):
        """impossible 행도 표에 바로 적은 경계도 없으면 그 키가 없다."""
        r = self.audit(till(self, "pay.goethe"), "pay.goethe")
        self.assertNotIn("impossible", r)
        self.assertNotIn("edges", r)

    def test_without_a_ledger(self):
        """탐색의 증거가 없으면 경계는 닿았는지를 말하지 않는다."""
        c = till(self, "take.goethe")
        r = c.run("audit", "take.goethe", "--world", "till.world")["reliance"]
        self.assertIsNone(r["edges"])
        self.assertEqual([x["row"] for x in r["impossible"]], ["5"])

    def whole(self, *rows):
        res = life(self, *rows).run("audit", "life.goethe", "--world", "sparse.world")
        return [("".join(b["rows"]), b.get("whole")) for b in res["reliance"]["branches"]]

    def test_only_the_states_of_the_cells(self):
        """조건이 생애 주기의 상태를 읽어도 그 행들이 선 칸의 상태만 본다. 다른 칸의 상태(Shut)를 빈틈의 예로 들지 않는다."""
        c = till(self)
        c.edit("till.goethe", "  mood : Mood\n", "  mood : Mood\n  state : one of Idle, Open, Shut\n")
        c.write("life.goethe", LIFE)
        whole = [b.get("whole") for b in self.audit(c, "life.goethe")["branches"]]
        self.assertEqual(whole, [{"gap": None, "overlap": None}])
        c.edit("life.goethe", "coin less than 30", "coin less than 29")
        whole = [b.get("whole") for b in self.audit(c, "life.goethe", "sparse.world")["branches"]]
        self.assertEqual(whole, [{"gap": "desk.state Idle, coin 29", "overlap": None}])

    def test_a_state_of_another_cell_in_the_condition(self):
        """조건이 그 칸들 밖의 상태(Shut)를 적어도 보고가 사라지지 않는다. 빈틈 coin 29 는 칸의 상태에서 찾는다."""
        whole = self.whole("1 | Idle, Open | Put | (desk.state is not Shut) and (coin at least 30) | Open | nothing | nothing",
                          "2 | Idle, Open | Put | (desk.state is not Shut) and (coin less than 29) | Shut | nothing | nothing",
                          "3 | Shut | Put | any | Idle | nothing | nothing")
        self.assertEqual(whole, [("12", {"gap": "desk.state Idle, coin 29", "overlap": None})])

    def test_impossible_in_some_of_the_cells(self):
        """묶음이 선 칸 가운데 일부에만 짝인 impossible 행이 있으면, 그 칸의 상태에서만 맞는 행이 없는 값은 그 행이 맡은 것이다."""
        rows = ("1 | Idle, Open | Put | not ((desk.state equals Idle) and (coin less than 30)) | Open | nothing | nothing",
                "2 | Idle, Open | Put | (desk.state equals Idle) and (coin less than 29) | Shut | nothing | nothing",
                "3 | Shut | Put | any | Idle | nothing | nothing")
        self.assertEqual(self.whole(*rows, "4 | Idle | Put | impossible since A1")[0],
                         ("12", {"gap": None, "overlap": None, "ending": True}))


class DiffTest(unittest.TestCase):
    """PR #208 의 남은 질문 2: 기능의 diff 가 부른 함수나 결정표의 파일이 바뀐 것을 적는다."""

    def diff(self, change=None):
        c = till(self, "pay.goethe")
        for n in BASE + ("pay.goethe",):
            os.makedirs(c.path("n"), exist_ok=True)
            c.write(os.path.join("n", n), read(c.path(n)))
        if change:
            c.edit(os.path.join("n", "big.goethe"), *change)
        return c.run("diff", "pay.goethe", c.path(os.path.join("n", "pay.goethe")), "--world", "sparse.world")

    def test_same(self):
        res = self.diff()
        self.assertEqual((res["behaviour"], res["guarantees"]), ([], []))

    def test_changed(self):
        res = self.diff(("at least 30", "at least 29"))
        self.assertEqual(res["exit"], 0)
        self.assertEqual(res["behaviour"], [])
        self.assertEqual([(g["code"], g["label"]) for g in res["guarantees"]], [("called-changed", "변경")])
        self.assertTrue(res["changed"])

    def test_the_approval_line_of_the_function(self):
        """부른 함수의 승인 줄은 그 함수의 승인이라 기능의 승인 해시에 들지 않고(ledger.approval_hash), diff 도 적지 않는다."""
        res = self.diff(("unapproved", "approved: desk, 2026-12-23"))
        self.assertEqual((res["behaviour"], res["guarantees"], res["changed"]), ([], [], False))


class QuestionTest(unittest.TestCase):
    """PR #208 의 남은 질문 1 의 (가): 구문 짝 두 갈래에도 경계를 옮긴 변이를 만든다."""

    def test_the_pair(self):
        res = till(self, "take.goethe").run("questions", "take.goethe", "--world", "till.world")
        got = [(q["target"], q["trace"]) for q in res["open"] if q["operator"] == "boundary"]
        self.assertEqual(got, [("reactions #1 의 조건 'coin at least 30', reactions #2 의 조건 'coin at least 30'",
                                [["Put", "d1", {"coin": 30}]])])
        # 짝의 조건을 통째로 뒤집은 변이도 예전처럼 있다
        self.assertTrue(any("조건을 뒤집음" in str(r) for r in res["excluded"]))

    def test_the_states_of_the_cells(self):
        """옮긴 조건이 그 칸에 올 수 없는 상태(Shut)에서만 참이면 늘 공허한 행이라 기각한다. 질문은 상태를 적지 않은 조건과 같다."""
        def asked(low, high):
            c = life(self, f"1 | Idle | Put | {low} | Open | nothing | nothing", f"2 | Idle | Put | {high} | Shut | nothing | nothing",
                     "3 | Open, Shut | Put | ignored")
            return [q["trace"] for q in c.run("questions", "life.goethe", "--world", "sparse.world")["open"]]
        plain = asked("coin at most 0", "coin more than 0")
        high = "(coin more than 0) and (desk.state is one of Idle, Open)"
        self.assertEqual(asked(f"not ({high})", high), plain)


class CapTest(unittest.TestCase):
    """PR #208 의 남은 질문 19 의 뒤쪽: 손으로 쓴 '횟수 is one of 수들'의 포화의 주의. 거짓 통과가 가능한 쪽만 낸다."""

    def warned(self, statement):
        c = till(self, "take.goethe")
        c.edit("take.goethe", "(count of Waved(desk)) is one of 0, 1, 2, 3", statement)
        res = c.check("take.goethe", "--world", "till.world")
        return [d for d in res["diagnostics"] if d["code"] == "count-over-cap"]

    def test_which_side(self):
        n = "(count of Waved(desk))"
        for statement, want in ((f"{n} is one of 0, 1, 3", True), (f"{n} is one of 0, 1, 5", False),
                                (f"{n} is one of 0, 1, 2", False), (f"not ({n} is one of 4, 5)", True),
                                (f"not ({n} is one of 3, 5)", False), (f"not ({n} is one of 1, 2)", False)):
            with self.subTest(statement):
                self.assertEqual(bool(self.warned(statement)), want)


if __name__ == "__main__":
    unittest.main()
