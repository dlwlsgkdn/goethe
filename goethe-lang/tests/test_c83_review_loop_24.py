# -*- coding: utf-8 -*-
"""C-83 의 시험. 평가 반복 24바퀴의 오류 열과 PR #246 의 남은 질문 셋이다(결정 444~447).

  cd goethe-lang
  python3 -m unittest tests.test_c83_review_loop_24

되돌림 둘(정의의 이름과 같은 열거 값, 기본 수 타입의 이름으로 선언한 타입)은 종료 코드가 2 에서 0 으로 바뀐다. 나머지는 글과 증거의 자리다.
출력째로 지키는 것은 적합성 사례 c83-* 이고, 언어 안내서의 상자는 tests/language_guide.py 가 본다.
"""
import os
import re
import shutil
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c63_review_fixes import FIX, ROOT, shell
from tests.test_c77_owner_rules import said
from tests.test_c78_review_loop_21 import Sample
from tests.test_c81_review_loop_23 import NamesToAvoidTest as Loop23Names

from goethe_lang.registry import part       # noqa: E402  (tests 가 prototype 을 경로에 넣는다)

HOMES = [os.path.join(FIX, x) for x in ("c81", "c82", "c83")]
LANGUAGE = os.path.join(ROOT, "docs", "language")


class Case(Sample):
    """C-81, C-82, C-83 의 시험 자료 가운데 이름이 같은 폴더를 겹친 사본. 뒤의 것이 앞의 것을 덮는다."""

    WORLD = "small.world"

    def setUp(self):
        homes = [os.path.join(h, self.FOLDER) for h in HOMES if os.path.isdir(os.path.join(h, self.FOLDER))]
        self.found = {n: os.path.join(h, n) for h in homes for n in os.listdir(h) if os.path.isfile(os.path.join(h, n))}
        self.HOME = os.path.dirname(homes[-1])
        super().setUp()
        for n, path in self.found.items():
            shutil.copy(path, self.c.path(n))

    def source(self, fn):
        return self.found[fn]


class EnumNamedDefineTest(Case):
    """오류 1: 인자가 있는 정의의 이름이 열거 값과 같아도, 정의의 본문에서 그 열거 값을 읽는다(결정 159의 3)."""

    FOLDER = "lamps"
    BODY = "  is lamp.state equals Bright\n"

    def body(self, *bodies, more=""):
        """house.goethe 의 정의 Bright 의 본문을 bodies[0] 으로 바꾸고, 정의 more 를 더해 돌린다."""
        return self.run_on("press.goethe", files=[("house.goethe", self.BODY, bodies[0] + more)])

    def test_the_forms(self):
        for body in ("  is lamp.state equals Bright\n", "  is Bright equals lamp.state\n", "  is lamp.state is not Dark\n",
                     "  is lamp.state is one of Bright\n", "  is not (lamp.state is not Bright)\n"):
            with self.subTest(body=body):
                self.assertEqual(said(self.body(body)), (0, []))

    def test_read_as_in_a_feature(self):
        """is not Bright 는 읽히고, 2행에 닿지 못한다고 답한다. 기능의 when 칸에 바로 적은 것과 같다."""
        there = said(self.body("  is lamp.state is not Bright\n"))
        here = said(self.run_on("press.goethe", ("Bright(lamp: lamp) equals yes", "lamp.state is not Bright"), files=[("house.goethe", self.BODY, self.BODY)]))
        self.assertEqual(there, here)
        self.assertEqual(there[0], 1)

    def test_another_define(self):
        for more in ("\ndefine same(lamp) : yes or no\n  is lamp.state equals Bright\n",
                     "\ndefine tone(lamp) : one of Bright, Low\n  is Bright\n"):
            with self.subTest(more=more):
                self.assertEqual(said(self.body(self.BODY, more=more)), (0, []))

    def test_a_define_that_is_no_value(self):
        """열거 값이 아닌 정의의 이름은 괄호 없이 쓰지 못한다(결정 158의 4)."""
        self.assertEqual(said(self.body("  is glows equals yes\n", more="\ndefine glows(lamp) : yes or no\n" + self.BODY)), (2, ["unknown-name"]))

    def test_a_value_is_not_a_call(self):
        """본문의 Bright 는 열거 값이라 조건이 되지 않는다."""
        self.assertEqual(said(self.body("  is Bright\n")), (2, ["define-result"]))


class NamedCountTest(Case):
    """오류 2: 기본 수 타입의 이름으로 선언한 열거·예·아니오 타입은 그 선언대로 읽는다(결정 438의 6 의 이웃)."""

    FOLDER = "shelves"
    TYPE = "type Count is one of Few, Many\n"
    BUILTIN = "선언하지 않은 기본 타입 Count"

    def named(self, name, base):
        """Count 를 name 으로, 바탕을 base 로 바꿔 돌린다."""
        self.found = dict(self.found)
        texts = {n: read(self.source(n)) for n in ("store.goethe", "lift.goethe", "small.world")}
        for n, text in texts.items():
            text = re.sub(r"\bCount\b", name, text)
            if base == "yes or no":
                text = text.replace("is one of Few, Many", "is yes or no")
                text = re.sub(r"\bFew\b", "yes", re.sub(r"\bMany\b", "no", text))
                text = text.replace("  is shelf.size\n", "  is shelf.size equals yes\n")
            self.c.write(n, text)
        return self.c.run("check", "lift.goethe", "--world", self.WORLD)

    def test_the_three_names(self):
        for base in ("one of", "yes or no"):
            plain = said(self.named("Load", base))
            self.assertEqual(plain, (0, []))
            for name in ("Count", "integer", "decimal"):
                with self.subTest(name=name, base=base):
                    self.assertEqual(said(self.named(name, base)), plain)

    def test_undeclared(self):
        """선언하지 않은 이름은 전처럼 막는다."""
        res = self.run_on("lift.goethe", files=[("store.goethe", self.TYPE, "")])
        self.assertEqual(sum(self.BUILTIN in d["message"] for d in res["errors"]), 2)
        self.assertEqual(res["exit"], 2)

    def test_a_declared_number(self):
        """수로 선언한 Count 는 전처럼 수다."""
        res = self.run_on("lift.goethe", files=[("store.goethe", self.TYPE, "type Count is integer, between 0 and 9 inclusive\n")])
        self.assertFalse([d for d in res["errors"] if self.BUILTIN in d["message"]])
        self.assertEqual(res["exit"], 2)                # Few 와 Many 를 담지 못한다


class OutsideVariantTest(Case):
    """오류 3: 변이가 받지 않는 입력을 묻는 질문에도 받지 않는다는 답은 예시로 남길 수 없다고 적는다."""

    FOLDER, WORLD = "sides", "hall.world"

    def test_both_sides(self):
        res = self.c.run("questions", "side.goethe", "--world", self.WORLD)
        here, there = res["open"]
        self.assertEqual((here["mutant"], here["note"]), ("받지 않음  (requires)", part("open-question", "outside-variant")))
        self.assertNotIn("recordable", here)            # 지금 진술의 답은 남길 수 있으므로 값의 뜻은 그대로다
        self.assertEqual((there["current"], there["note"], there["recordable"]),
                         ("받지 않음  (requires)", part("open-question", "outside"), False))

    def test_doing_what_it_says(self):
        """지금 진술의 결과는 예시로 남길 수 있고, 남기면 그 질문이 사라진다."""
        text = read(self.source("side.goethe")) + "\nexamples\n  E1  call: Side(wide: 1, tall: 4)\n      expect: result equals 1\n"
        self.c.write("side.goethe", text)
        res = self.c.run("questions", "side.goethe", "--world", self.WORLD)
        self.assertEqual([q["current"] for q in res["open"]], ["받지 않음  (requires)"])

    def test_the_other_questions(self):
        """두 쪽이 모두 받는 입력을 묻는 질문에는 줄이 붙지 않는다."""
        self.c.write("side.goethe", read(self.source("side.goethe")).replace("  wide\n", "  smaller of wide and tall\n"))
        res = self.c.run("questions", "side.goethe", "--world", self.WORLD)
        for q in res["open"]:
            self.assertEqual("note" in q, "받지 않음  (requires)" in (q["current"], q["mutant"]), q)


class NamesTest(Case):
    """오류 4: 부록 나 6절에 더한 이름들. 어휘의 이름은 막히지 않고 쓸 때 걸린다."""

    FOLDER = "tills"
    LOOK = ("Count", "Sum", "Remainder", "Larger", "Smaller")
    NEVER = ("Not", "Whenever")

    def entity(self, name, body):
        """엔티티 name 과, 그것을 읽는 정의 하나를 어휘에 더한다. 기능은 그대로다."""
        low = name.lower()
        more = f"\nentity {name}\n  n : Won\n\ndefine probe(till) : Won\n  is {body.format(low=low)}\n"
        return self.run_on("open_shop.goethe", files=[("tills.goethe", "event Lock(shop)\n", "event Lock(shop)\n" + more)])

    def test_declared_and_not_used(self):
        for name in self.LOOK + self.NEVER + ("Lion",):
            with self.subTest(name=name):
                self.assertEqual(said(self.entity(name, "till.cash"))[0], 0)

    def test_the_words_in_the_appendix(self):
        text = read(os.path.join(LANGUAGE, "appendix-b-words.md")).split("## 6. ")[1]
        for name in self.LOOK + self.NEVER:
            self.assertIn(f"`{name}`", text)

    def test_a_call_named_twice(self):
        """이름이 같은 함수와 결정표를 한 폴더에 두면 읽지 못한다."""
        one = "function Twice(n: Won) : Won      uses Tills  grammar: 2\nunapproved\n\nrequires\n  none\n\ngives\n  n\n\nalways\n  none\n"
        self.c.write("won.world", "world won\n  values Won: 0, 1\n")
        self.c.write("twice.goethe", one)
        self.assertEqual(self.c.run("check", "twice.goethe", "--world", "won.world")["exit"], 0)
        self.c.write("again.goethe", one)
        self.assertEqual(self.c.run("check", "twice.goethe", "--world", "won.world")["exit"], 2)


class ReceivedNoneTest(Case):
    """오류 5: received 에 적은 none 과 nothing 은 사건 이름이 아니다."""

    FOLDER = "jars"
    LINE = "  received : none\n"

    def test_the_words(self):
        for word in ("none", "nothing"):
            with self.subTest(word=word):
                res = self.run_on("received_none.goethe", (self.LINE, f"  received : {word}\n"))
                text = self.one(res, 2, "받는 사건이 없으면 received 줄을 뺍니다")
                self.assertNotIn("event ", text)

    def test_doing_what_it_says(self):
        self.assertEqual(said(self.run_on("received_none.goethe", (self.LINE, "")))[0], 0)

    def test_an_event_of_that_name(self):
        """어휘에 none 이라는 사건이 실제로 있으면 전처럼 그 사건이다."""
        res = self.run_on("received_none.goethe", files=[("jars.goethe", "event Drop(visitor)\n", "event Drop(visitor)\nevent none(visitor)\n")])
        self.assertEqual((res["exit"], "received-undeclared" in said(res)[1]), (1, False))

    def test_another_event(self):
        res = self.run_on("received_none.goethe", (self.LINE, "  received : Shake\n"))
        self.one(res, 2, "'event Shake(<대상>)' 처럼 선언합니다")


class CallTextTest(Case):
    """오류 6, 7: 함수의 부름의 글은 결정표도 말하고, 예·아니오를 내는 부름의 글은 부름끼리의 견주기도 말한다."""

    FOLDER, WORLD = "sides", "hall.world"

    def test_an_unknown_call(self):
        self.one(self.run_on("side_unknown.goethe"), 2, "알 수 없는 함수나 결정표 Wider")

    def test_a_define(self):
        res = self.run_on("side_unknown.goethe", files=[("hall.goethe", "type Area", "entity Wall\n  n : Metre\n\ndefine Wider(wall) : Metre\n  is wall.n\n\ntype Area")])
        self.one(res, 2, "함수는 함수와 결정표만 부릅니다")

    def test_every_text_says_both(self):
        """함수의 글 셋이 결정표의 짝처럼 둘을 함께 말한다."""
        for key in ("define", "unknown", "vocabulary"):
            with self.subTest(key=key):
                self.assertRegex(part("function-reads", key, text="T", uses="A", vocab="B"), "함수[와나] 결정표")


class YesNoCallTest(Case):
    FOLDER = "lamps"
    CALL = "Bright(lamp: lamp) equals yes"
    DARK = "\ndefine dim(lamp) : yes or no\n  is lamp.state equals Bright\n"

    def compared(self, text):
        return self.run_on("press.goethe", (self.CALL, text), files=[("house.goethe", "\nevent Press(lamp)\n", self.DARK + "\nevent Press(lamp)\n")])

    def test_what_the_text_says(self):
        """글이 받는다는 것은 받고, 받지 않는다는 것은 막는다."""
        for good in ("Bright(lamp: lamp) equals dim(lamp: lamp)", "Bright(lamp: lamp) equals yes"):
            self.assertEqual(said(self.compared(good)), (0, []), good)
        self.assertEqual(said(self.compared("Bright(lamp: lamp) is not dim(lamp: lamp)"))[0], 1)     # 읽히고, 닿지 못하는 행이다
        for bad in ("yes equals Bright(lamp: lamp)", "Bright(lamp: lamp) is not no"):
            self.one(self.compared(bad), 2, "부름끼리는 equals 와 is not 으로 견줍니다")


class NothingToSendTest(Case):
    """남은 질문 1(결정 444): 받는 사건이 없는 기능의 test 는 시험할 것이 없다고 알리고 증거를 남기지 않는다."""

    FOLDER = "jars"

    def tried(self, *more):
        return shell(self.c, "test", "quiet.goethe", "--impl", "service.py", "--world", self.WORLD, *more)

    def test_the_answer(self):
        code, out, err = self.tried()
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("받는 사건이 없어 구현에 보낼 사건이 없습니다", out)
        self.assertNotIn("통과", out)

    def test_no_evidence(self):
        self.tried()
        self.assertEqual([n for n in os.listdir(self.c.dir) if "ledger" in n or n.endswith(".json")], [])
        res = self.c.run("test", "quiet.goethe", "--impl", self.c.path("service.py"), "--world", self.WORLD)
        self.assertEqual((res["exit"], res["evidence"], res["mismatch"], res["no_evidence"]["code"]), (0, None, None, "test-no-evidence"))

    def test_the_implementation_is_still_loaded(self):
        """구현을 불러오지 못하면 전처럼 2 다."""
        self.c.write("service.py", "raise RuntimeError('x')\n")
        self.assertEqual(self.tried()[0], 2)


class OtherInstanceTest(Case):
    """남은 질문 2(결정 445): 이 걸음이 한 인스턴스의 필드를 바꾸고 다른 인스턴스의 값이 틀리면 있어야 할 값을 적는다."""

    FOLDER, WORLD = "tills", "two.world"
    STILL = "이 걸음이 바꾸지 않는 필드는 걸음 앞의 값 그대로여야 합니다: "

    def tried(self, body):
        self.c.write("made.py", "import service\n\n\nclass Service(service.Service):\n    def handle(self, event, shop):\n"
                                "        shut = self.seen['Shop.state'][shop] == 'Open' and event == 'Lock'\n"
                                "        out = super().handle(event, shop)\n        signs = self.seen['Shop.signs']\n"
                                f"        if shut:\n            {body}\n        return out\n")
        code, out, err = shell(self.c, "test", "open_shop.goethe", "--impl", "made.py", "--world", self.WORLD, "--walks", "10")
        self.assertEqual(code, 1, out + err)
        return out

    def test_the_other_one(self):
        self.assertIn(self.STILL + "s2.signs 0\n", self.tried("signs['s2'] = 7"))

    def test_both_wrong(self):
        """바꾸는 쪽의 값은 진술이 요구하는 것의 줄에 있으므로, 그대로여야 하는 쪽만 적는다."""
        out = self.tried("signs['s1'], signs['s2'] = 5, 6")
        self.assertIn("signs 0 → 1", out)
        self.assertIn(self.STILL + "s2.signs 0\n", out)

    def test_only_the_changed_one(self):
        self.assertNotIn(self.STILL, self.tried("signs['s1'] = 5"))

    def test_not_returned(self):
        """돌려주지 않은 인스턴스와 사전이 아닌 값도 그대로여야 할 값을 적는다."""
        for body in ("del signs['s2']", "self.seen['Shop.signs'] = 3"):
            with self.subTest(body=body):
                self.assertIn("s2.signs 0", self.tried(body).split(self.STILL)[1])

    def test_the_state(self):
        self.assertIn(self.STILL + "s2.state Shut\n", self.tried("self.seen['Shop.state']['s2'] = 'Open'"))


class TimerInMonitorTest(Case):
    """남은 질문 3(결정 446): 위반이 없는 monitor 는 타이머가 시험되었는지도 알린다. 증거로 세지는 않는다."""

    FOLDER, WORLD = "lend", "lend.world"

    def seen(self, name, log):
        code, out, err = shell(self.c, "monitor", name, log, "--world", self.WORLD)
        self.assertEqual((code, err), (0, ""), out)
        return out, self.c.run("monitor", name, self.c.path(log), "--world", self.WORLD)

    def test_only_a_timer(self):
        out, res = self.seen("timer_alarm.goethe", "ok.jsonl")
        self.assertIn("타이머 T1 은(는) 지켜졌습니다", out)
        self.assertNotIn("하나도 없습니다", out)
        self.assertEqual((res["timers"], res["exercised"], res["evidence"]), ({"exercised": ["T1"], "unexercised": []}, [], None))

    def test_not_exercised(self):
        out, res = self.seen("timer_alarm.goethe", "start.jsonl")
        self.assertIn("시험하는 사건이 하나도 없습니다", out)
        self.assertIn("타이머 T1: 이 로그에는 이 타이머를 시험하는 사건이 없습니다", out)
        self.assertEqual(res["timers"], {"exercised": [], "unexercised": ["T1"]})

    def test_with_an_assumption(self):
        """가정의 증거는 전과 같고, 타이머는 증거의 문장에 들지 않는다."""
        out, res = self.seen("both_alarm.goethe", "ok.jsonl")
        self.assertIn("타이머 T1: 이 로그가 시험했고 지켜졌습니다", out)
        self.assertEqual((res["evidence"]["statements"], res["timers"]["exercised"]), (["A1"], ["T1"]))

    def test_a_broken_timer(self):
        """깨진 때의 답은 전과 같다."""
        code, out, err = shell(self.c, "monitor", "timer_alarm.goethe", "expire.jsonl", "--world", self.WORLD)
        self.assertEqual(code, 1, err)
        self.assertNotIn("지켜졌", out)

    def test_a_feature_without_timers(self):
        self.run_on("timer_alarm.goethe", ("  timer T1 : Expire: only after Started, at most 2 in total; if broken: emit Alarm\n", ""),
                    ("  | 4 | Idle | Expire | impossible since T1 |\n", "  | 4 | Idle | Expire | ignored |\n"), ("Freed, Alarm", "Freed"))
        self.assertNotIn("timers", self.c.run("monitor", "timer_alarm.goethe", self.c.path("ok.jsonl"), "--world", self.WORLD))


class TextTest(unittest.TestCase):
    """오류 7~10: 고친 안내서의 문장."""

    def test_the_guides(self):
        docs = os.path.join(ROOT, "docs")
        sheet = read(os.path.join(docs, "cheatsheet.md"))
        self.assertIn("부름끼리는 `equals`와 `is not`으로 견줍니다", sheet)
        self.assertIn("(갈래의 값과 `result` 칸)의 맨 끝에만 적고", sheet)
        self.assertNotIn("예시가 앞 절로 들어가 사라집니다", read(os.path.join(docs, "guide-human.md")))
        old = read(os.path.join(docs, "proposals", "goethe-2-core-grammar.md"))
        for gone in ("지금 검사기는 구문 짝이 아닌 갈래를", "결정표 쪽만 강제합니다", "`since guard` 하나만 받습니다", "열거 타입도 오류입니다(발견 22)"):
            self.assertNotIn(gone, old)


class IndentedHeadTest(unittest.TestCase):
    """오류 9: 절의 머리를 들여써 앞 절로 들어가면 check 가 막는다. 주문 예제의 절마다 본다."""

    def test_place_order(self):
        from tests.test_c42_review_fixes import Copy
        c = Copy(self, ("commerce.goethe", "small.world", "place_order.goethe"))
        text = read(os.path.join(ROOT, "prototype", "place_order.goethe")).split("\n")
        heads = [i for i, ln in enumerate(text) if re.match(r"(assumes|observes|lifecycle|always|within|delegated|outside|examples)\b", ln)]
        self.assertEqual(len(heads), 8)
        for i in heads:
            with self.subTest(head=text[i].split()[0]):
                c.write("place_order.goethe", "\n".join(text[:i] + ["  " + text[i]] + text[i + 1:]))
                self.assertIn(c.run("check", "place_order.goethe")["exit"], (1, 2))


class StillAvoidedTest(Loop23Names):
    """23바퀴의 오류 8 의 시험을 그대로 다시 돌린다(표의 앞의 줄은 바뀌지 않았다)."""


del Loop23Names


if __name__ == "__main__":
    unittest.main()
