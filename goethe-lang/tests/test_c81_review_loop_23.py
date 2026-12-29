# -*- coding: utf-8 -*-
"""C-81 의 시험. 평가 반복 23바퀴의 오류 아홉과, 소유자가 정한 것 하나다(결정 436, 437).

  cd goethe-lang
  python3 -m unittest tests.test_c81_review_loop_23

깨진 것이 타이머이면 걸음의 글도 타이머라고 한다(436). questions 는 함수와 결정표의 as 도 모두 보이고 자리마다 변이를 만든다(437).
출력째로 지키는 것은 적합성 사례 c81-* 이고, 언어 안내서의 상자는 tests/language_guide.py 가 본다.
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c63_review_fixes import FIX, ROOT, shell
from tests.test_c77_owner_rules import said
from tests.test_c78_review_loop_21 import Sample

from goethe_lang import fmt                                             # noqa: E402  (tests 가 prototype 을 경로에 넣는다)
from goethe_lang.fn_questions import as_places, as_sites, mutants       # noqa: E402
from goethe_lang.function import load                                   # noqa: E402
from goethe_lang.ir import walk                                         # noqa: E402

C81 = os.path.join(FIX, "c81")
LANGUAGE = os.path.join(ROOT, "docs", "language")
UNITS = ("room_size.goethe", "floor.goethe", "room_kind.goethe")


class Case(Sample):
    HOME = C81
    WORLD = "small.world"


class BlankEffectTest(Case):
    """오류 1: effect: 뒤가 비면 효과를 읽지 못한 오류(effect-syntax)다."""

    FOLDER = "jars"
    LINE = "    effect: jar of visitor.jar coins increases by 1\n"

    def effect(self, line):
        return self.run_on("drop.goethe", files=[("jars.goethe", self.LINE, line)])

    def test_blank(self):
        for line in ("    effect:\n", "    effect:   \n", "    effect:   -- 나중에\n", "    effect :\n"):
            with self.subTest(line=line):
                self.one(self.effect(line), 2, "해석하지 못했습니다")
        self.one(self.effect("    effect:\n"), 2, "effect: 뒤가 비었습니다")

    def test_the_other_lines(self):
        self.assertEqual(said(self.effect(""))[0], 0)                       # 효과가 없는 사건은 줄이 없다
        self.assertEqual(said(self.effect("    effect: none\n")), (2, ["effect-syntax"]))
        self.assertEqual(said(self.effect("    effect: jar of visitor.jar coins increases by\n")), (2, ["effect-syntax"]))
        self.assertEqual(said(self.effect(self.LINE))[0], 1)                # 병이 한계를 넘는 진짜 잘못

    def test_two_lines(self):
        self.assertIn("effect-syntax", said(self.effect("    effect:\n" + self.LINE))[1])

    def test_a_blank_effect_of_an_event_this_feature_does_not_emit(self):
        res = self.run_on("drop.goethe", files=[("jars.goethe", "event Drop(visitor)\n", "event Drop(visitor)\nevent Spilt(visitor)\n  effect:\n")])
        self.assertIn("effect-syntax", said(res)[1])


class UnitAsSitesTest(Case):
    """오류 2(결정 437): 함수와 결정표의 as 의 목록과 변이."""

    FOLDER, WORLD = "rooms", "rooms.world"

    def asked(self, name, *edits):
        res = self.run_on(name, *edits, argv=("questions",))
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        return res

    def targets(self, res):
        out = []
        for key in ("excluded", "indistinguishable", "answered", "open"):
            for m in res[key]:
                out += m["target"] if isinstance(m["target"], list) else [m["target"]]
        return out

    def test_every_site_is_listed_and_mutated(self):
        """목록의 자리마다 변이가 있고, 단위의 식에 있는 as 가 하나도 빠지지 않는다(머리줄의 "자리마다 변이를 만듭니다")."""
        for name in UNITS:
            with self.subTest(name=name):
                res = self.asked(name)
                text = " ".join(self.targets(res))
                for x in res["as_sites"]:
                    self.assertIn(x["target"], text)
                    self.assertEqual((x["unit"], x["mutated"]), ("m2", True))
                written = len(re.findall(r"\bas m2\b", read(self.c.path(name))))
                self.assertEqual(len(res["as_sites"]), written)

    def test_the_brief(self):
        res = self.asked("room_size.goethe")
        self.assertEqual([x["target"] for x in res["as_sites"]],
                         ["requires 의 'as m2'", "갈래 1 의 조건 의 'as m2'", "갈래 2 의 조건 의 'as m2'"])
        self.assertEqual(res["mutants"], 7)

    def test_a_unit_without_as_has_no_list(self):
        self.assertNotIn("as_sites", self.asked("room_size.goethe", ("((wide times deep) as m2)", "wide"), ("at most 6", "at most 2"),
                                                 ("more than 6", "more than 2")))

    def test_the_mutants_leave_the_statement_alone(self):
        """변이는 원본을 고치지 않는다. 변이마다 한 자리만 다르다."""
        for name in UNITS:
            with self.subTest(name=name):
                f, _ = load(self.c.path(name), self.c.path(self.WORLD))
                before = [e for _, e, _ in as_places(f)]
                found = [m for m in mutants(f, []) if m["op"] == "as"]
                self.assertEqual([e for _, e, _ in as_places(f)], before)
                self.assertGreaterEqual(len(found), 2 * len(as_sites(f)))
                for m in found:
                    after = {n: e for n, e, _ in as_places(m["unit"])}      # 머리의 식은 heads 와 행의 조건에 함께 있다
                    changed = [n for n, e, _ in as_places(f) if after[n] != e]
                    self.assertEqual(len(changed), 1, m["target"])
                    self.assertTrue(m["target"].startswith(changed[0]), m["target"])

    def test_the_head_moves_every_row(self):
        """결정표의 머리의 식은 한 번 적으므로 자리 하나이고, 바꾸면 그 열의 칸이 모두 따른다."""
        f, _ = load(self.c.path("room_kind.goethe"), self.c.path(self.WORLD))
        (_, head, make), = [p for p in as_places(f) if p[0].startswith("머리 '(wide")]
        g = make(("num", 5))
        self.assertTrue(all(head in walk(b["cond"]) for b in f.branches))
        self.assertFalse(any(head in walk(b["cond"]) for b in g.branches))
        self.assertTrue(all(("num", 5) in walk(b["cond"]) for b in g.branches))

    def test_the_same_statement_back(self):
        """같은 식을 도로 넣으면 조건이 원본과 글자까지 같다(칸을 나누고 다시 잇는 길)."""
        for name in UNITS:
            f, _ = load(self.c.path(name), self.c.path(self.WORLD))
            for place, e, make in as_places(f):
                with self.subTest(name=name, place=place):
                    g = make(e)
                    self.assertEqual([b["cond"] for b in g.branches], [b["cond"] for b in f.branches])
                    self.assertEqual([b["value"] for b in g.branches], [b["value"] for b in f.branches])

    def test_the_requires(self):
        """requires 를 바꾼 변이는 받는 입력이 달라지는 자리를 묻는다. 받지 않는다는 답은 예시로 남길 수 없다."""
        res = self.asked("room_size.goethe")
        got = {q["change"]: q for q in res["open"] if "requires" in str(q["target"])}
        wider, tighter = got["값 → 값 + 1"], got["값 → 값 - 1"]
        self.assertEqual((wider["current"], wider["recordable"]), ("받지 않음  (requires)", False))
        self.assertIn("예시로 남길 수 없습니다", wider["note"])
        self.assertEqual(tighter["mutant"], "받지 않음  (requires)")
        self.assertNotIn("recordable", tighter)

    def test_an_answered_requires(self):
        """좁아지는 쪽의 답(이 입력을 받는다)은 예시로 남길 수 있고, 남기면 다시 묻지 않는다."""
        text = read(self.c.path("room_size.goethe")) + "\nexamples\n  E1  call: RoomSize(wide: 1, deep: 2)\n      expect: result equals Small\n"
        self.c.write("room_size.goethe", text)
        res = self.c.run("questions", "room_size.goethe", "--world", self.WORLD)
        self.assertEqual([q["change"] for q in res["open"] if "requires" in str(q["target"])], ["값 → 값 + 1"])
        self.assertTrue([m for m in res["answered"] if "requires" in str(m["target"])])

    def test_the_answered_example(self):
        res = self.asked("floor.goethe")
        self.assertEqual(len([m for m in res["answered"] if m["target"].startswith("examples E1")]), 2)
        self.assertEqual(res["open"], [])

    def test_no_approval_or_ledger(self):
        """questions 는 장부와 승인 기록을 적지 않는다. 승인의 해시는 진술의 글에서만 나온다."""
        self.asked("room_size.goethe")
        self.assertEqual([n for n in os.listdir(self.c.dir) if n.endswith(".approval") or n.startswith(".goethe")], [])


class StillValueTest(Case):
    """오류 3: 이 기능이 바꾸지 않는 필드가 다르면, 어휘에 (changes) 가 있어도 있어야 할 값을 적는다."""

    FOLDER = "tills"
    MADE = "import service\n\n\nclass Service(service.Service):\n    FAULT = {!r}\n"
    STILL = "이 걸음이 바꾸지 않는 필드는 걸음 앞의 값 그대로여야 합니다: "

    def tried(self, fault):
        self.c.write("made.py", self.MADE.format(fault))
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "made.py", "--world", self.WORLD, "--walks", "10")
        return code, out + err

    def test_the_values(self):
        cash, cap = "Till.cash {'a': 3}", "Till.cap {'a': 9}"
        for fault, want in (({"Till.cash": 7}, cash), ({"Till.cap": 5}, cap), ({"Till.cash": 7, "Till.cap": 5}, cap + ", " + cash)):
            with self.subTest(fault=fault):
                code, out = self.tried({"Unlock": fault})
                self.assertEqual(code, 1, out)
                self.assertIn(self.STILL + want + "\n", out)

    def test_a_field_this_feature_changes(self):
        """이 기능이 다른 걸음에서만 바꾸는 필드도 이 걸음에서는 그대로여야 한다(결정 440. 예전에는 적지 않았다)."""
        code, out = self.tried({"Unlock": {"Shop.signs": 4}})
        self.assertEqual(code, 1, out)
        self.assertIn(self.STILL + "Shop.signs {'s1': 0}\n", out)

    def test_right(self):
        self.assertEqual(self.tried({})[0], 0)


class MissingTableTest(Case):
    """오류 4: 표가 없거나 머리가 틀리면 그 머리를 말한다. 종료 코드는 2 그대로다."""

    FOLDER = "boxes"
    HEAD = "reactions Box\n"

    def test_no_table(self):
        self.assertIn("'reactions <엔티티>'", self.one(self.c.run("check", "no_table.goethe", "--world", self.WORLD), 2, "절 'lifecycle' 이(가) 없습니다"))

    def test_misnamed_heads(self):
        for head in ("reaction Box\n", "Reactions Box\n", "lifecycles Box.lit  resting: yes\n"):
            with self.subTest(head=head):
                self.one(self.run_on("press.goethe", (self.HEAD, head)), 2, "알 수 없는 절")

    def test_an_unread_head(self):
        for head in ("reactions\n", "reactions Box.lit\n"):
            with self.subTest(head=head):
                self.assertNotIn("missing-section", said(self.run_on("press.goethe", (self.HEAD, head)))[1])
                self.assertNotIn("one of", self.one(self.run_on("press.goethe", (self.HEAD, head)), 2, ""))

    def test_the_written_table(self):
        self.one(self.run_on("press.goethe", (self.HEAD, "reactions box\n")), 2, "reactions 의 대상 box 이(가) 어휘에 없습니다")

    def test_a_field_that_is_not_one_of(self):
        toggle = lambda path: self.c.run("check", self.write(path), "--world", "lamps.world")
        for path, word in (("Lamp.n", "어휘에 있지만 one of 필드가 아닙니다"), ("Lamp.m", "어휘에 없습니다"), ("Lomp.state", "어휘에 없습니다")):
            with self.subTest(path=path):
                self.assertTrue(any(word in m for m in [d["message"] for d in toggle(path)["diagnostics"] if d["code"] == "unknown-subject"]))

    def write(self, path):
        self.c.write("made.goethe", read(os.path.join(C81, "boxes", "toggle.goethe")).replace("lifecycle Lamp.state ", f"lifecycle {path} "))
        return "made.goethe"


class EntityCountTest(Case):
    """오류 7: 선언한 엔티티 Count 를 기본 타입의 이름보다 먼저 본다."""

    FOLDER = "votes"

    def test_an_entity_named_count(self):
        self.assertEqual(said(self.run_on("call_desk.goethe")), (0, []))

    def test_the_same_as_another_name(self):
        """이름을 Ballot 으로 바꾼 것과 탐색한 상태와 전이의 수가 같다."""
        first = self.run_on("call_desk.goethe")
        for fn, old, new in (("votes.goethe", "Count", "Ballot"), ("small.world", "  count ", "  ballot ")):
            self.c.write(fn, read(self.c.path(fn)).replace(old, new))
        second = self.c.run("check", "call_desk.goethe", "--world", self.WORLD)
        self.assertEqual([(r["exit"], r["exploration"]["states"], r["exploration"]["edges"]) for r in (first, second)][0],
                         (second["exit"], second["exploration"]["states"], second["exploration"]["edges"]))

    def test_an_undeclared_count(self):
        res = self.run_on("call_desk.goethe", files=[("votes.goethe", "entity Count\n  state : one of Open, Closed\n\n", "")])
        self.assertEqual(res["exit"], 2)
        self.assertTrue([d for d in res["diagnostics"] if "선언하지 않은 기본 타입 Count" in d["message"]])

    def test_the_declaration_may_come_later(self):
        entity = "entity Count\n  state : one of Open, Closed\n\n"
        res = self.run_on("call_desk.goethe", files=[("votes.goethe", entity, "")])
        self.assertEqual(res["exit"], 2)
        self.c.write("votes.goethe", read(self.c.path("votes.goethe")).replace("event Call(desk)", entity + "event Call(desk)"))
        self.assertEqual(self.c.run("check", "call_desk.goethe", "--world", self.WORLD)["exit"], 0)


class LooseFormTest(Case):
    """오류 9: 부록 가에 적은 세 꼴을 받는다."""

    FOLDER = "tills"
    LINES = ("world small", "till a: cash 3, cap 9", "shop s1: till a")

    def test_the_world_line_and_the_indent(self):
        for order in ((0, 1, 2), (1, 0, 2), (1, 2, 0)):
            for indent in ("", "  "):
                with self.subTest(order=order, indent=indent):
                    self.c.write("small.world", "".join(indent + self.LINES[i] + "\n" for i in order))
                    self.assertEqual(self.c.run("check", "open_shop.goethe", "--world", self.WORLD)["exit"], 0)

    def test_the_world_line_is_written_once(self):
        for lines in (self.LINES[1:], self.LINES + ("world big",)):
            self.c.write("small.world", "\n".join(lines) + "\n")
            self.assertEqual(self.c.run("check", "open_shop.goethe", "--world", self.WORLD)["exit"], 2)

    def test_a_blank_trace(self):
        self.assertEqual(self.c.run("check", "start.goethe", "--world", self.WORLD)["exit"], 0)
        res = self.run_on("start.goethe", ("s1.state is one of Shut", "s1.state is one of Open"))
        self.assertEqual(said(res), (1, ["example-conflict"]))


class TimerStepTest(Case):
    """소유자의 답(결정 436): 걸음이 깬 것이 타이머이면 타이머라고 적는다. 가정의 글은 그대로다."""

    FOLDER, WORLD = "lend", "lend.world"
    TIMER = "timer T1 : Expire: only after Started, at most 1 in total; if broken: drop, emit Alarm"
    NONE = "assumes\n  none\n"
    A1 = "assumes\n  A1  Expire: only after Started, at most 1 in total\n      if broken: drop, emit Alarm\n"

    def tried(self, *edits):
        self.run_on("use_unit.goethe", *edits)
        code, out, err = shell(self.c, "test", "use_unit.goethe", "--impl", "silent.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 1, out + err)
        return out

    def test_a_timer(self):
        self.assertIn("타이머 T1 위반으로 처리: 사건을 버리고", self.tried())

    def test_an_assumption(self):
        out = self.tried((self.NONE, self.A1), ("  " + self.TIMER + "\n", ""), ("impossible since T1", "impossible since A1"))
        self.assertIn("가정 A1 위반으로 처리: 사건을 버리고", out)

    def test_both(self):
        self.assertIn("가정 A1, 타이머 T1 위반으로 처리: 사건을 버리고", self.tried((self.NONE, self.A1)))

    def test_questions_and_diff(self):
        res = self.c.run("questions", "use_unit_kept.goethe", "--world", self.WORLD)
        self.assertTrue([q for q in res["open"] if "타이머 T1 위반이지만 사건을 버리지 않음" in str(q)])
        self.assertNotIn("가정 T1", str(res))
        os.mkdir(self.c.path("old"))
        for n in ("lend.goethe", "lend.world"):
            self.c.write("old/" + n, read(self.c.path(n)))
        self.c.write("old/use_unit.goethe", read(self.c.path("use_unit.goethe")).replace("drop, emit Alarm", "drop"))
        code, out, err = shell(self.c, "diff", "old/use_unit.goethe", "use_unit.goethe", "--world", self.WORLD)
        self.assertIn("타이머 T1 위반으로 처리", out + err)
        self.assertNotIn("가정 T1", out)

    def test_one_place_writes_the_words(self):
        """diff, test, questions 와 check(expand 가 읽음)의 걸음의 글은 모두 fmt.describe 한 곳에서 나온다."""
        home = os.path.dirname(fmt.__file__)
        having = [n for n in sorted(os.listdir(home)) if n.endswith(".py") and "위반으로 처리:" in read(os.path.join(home, n))]
        self.assertEqual(having, ["fmt.py"])


class GuideTextTest(unittest.TestCase):
    """오류 5~9: 안내서의 글."""

    def test_every_word_of_the_grammar_is_in_the_word_list(self):
        """부록 가의 규칙에 따옴표로 적은 낱말은 모두 부록 나 1~4절의 표의 첫 칸이나 자리 칸에 있다."""
        grammar = "\n".join(re.findall(r"```\n(.*?)```", read(os.path.join(LANGUAGE, "appendix-a-grammar.md")), re.S))
        tables = read(os.path.join(LANGUAGE, "appendix-b-words.md")).split("\n## 5.")[0].split("\n## 1.")[1]
        listed = " ".join(re.findall(r"`([^`]+)`", tables))
        words = {w.strip("; :") for w in re.findall(r'"([^"]+)"', grammar) if re.search(r"[A-Za-z]", w)} - {"s"}     # 모음의 어미
        self.assertGreater(len(words), 100)
        self.assertEqual([w for w in sorted(words) if not re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", listed)], [])

    def test_weakening_list(self):
        self.assertIn("`observes`의 `state` 줄에서 필드를 뺀 것(결정 433)", read(os.path.join(LANGUAGE, "13-changes.md")))

    def test_the_trust_list_sentence(self):
        text = read(os.path.join(ROOT, "docs", "guide-human.md"))
        self.assertIn("신뢰 목록은 반드시 읽습니다. 보고에서는 \"이 단위가 기대는 것\"이라는 제목 아래에 있습니다.", text)


class NamesToAvoidTest(Case):
    """오류 8: 부록 나 6절의 표가 막는다고 한 이름은 막히고, 막지 않는다고 한 것은 막히지 않는다."""

    FOLDER = "tills"
    HEAD = "type Won is integer KRW, between 0 and 9 inclusive\n"

    def code(self, *files):
        return self.run_on("open_shop.goethe", files=files)["exit"]

    def test_a_define_without_parentheses(self):
        for name in ("Shut", "shop", "till", "size", "now", "yes", "no", "s1", "a"):
            with self.subTest(name=name):
                self.setUp()
                self.assertEqual(self.code(("tills.goethe", "event Lock(shop)\n", f"event Lock(shop)\nevent Sold(shop, size: Won)\n\ndefine {name} : Won\n  is 5\n")), 2)
        self.setUp()
        self.assertEqual(self.code(("tills.goethe", "event Lock(shop)\n", "event Lock(shop)\n\ndefine most : Won\n  is 5\n")), 0)

    def test_entities_values_events_and_instances(self):
        for word in ("World", "Values", "Bound", "Texts", "Records", "Lists", "Slots", "Time", "Scale"):
            with self.subTest(entity=word):
                self.setUp()
                self.assertEqual(self.code(("tills.goethe", self.HEAD, self.HEAD + f"\nentity {word}\n  n : Won\n")), 2)
        for old, new in (("one of Shut, Open", "one of Shut, Open, yes"), ("event Banked(shop)", "event Shut(shop)"),
                         ("event Banked(shop)", "event Banked(shop, Shut: Won)"), ("event Banked(shop)", "event Banked(shop, no: Won)"),
                         ("type Won", "type Shop is one of A, B\ntype Won")):
            with self.subTest(new=new):
                self.setUp()
                self.assertEqual(self.code(("tills.goethe", old, new)), 2)
        for name in ("Shut", "yes"):
            with self.subTest(instance=name):
                self.setUp()
                self.assertEqual(self.code(("small.world", "shop s1", f"shop {name}")), 2)


if __name__ == "__main__":
    unittest.main()
