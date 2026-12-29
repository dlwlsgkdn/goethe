# -*- coding: utf-8 -*-
"""C-84 의 시험. 견준 것이 0건인 test 는 증거를 남기지 않는다(결정 448, 449. PR #248 의 남은 질문 1 에 소유자가 준 답).

  cd goethe-lang
  python3 -m unittest tests.test_c84_zero_cases

출력째로 지키는 것은 적합성 사례 c84-* 이고, 여기서는 장부와 감사, 다른 자리(어댑터, 함수, 결정표), 1건이라도 견준 기능을 본다.
"""
import json
import os
import unittest

from tests.test_c63_review_fixes import FIX, shell
from tests.test_c78_review_loop_21 import Sample

from goethe_lang.registry import ENTRIES      # noqa: E402  (tests 가 prototype 을 경로에 넣는다)

LEDGER = ".goethe-evidence.json"


class Cards(Sample):
    """tests/fixtures/c84/cards 의 사본. handed 와 handed_life 는 행이 모두 handled by 이고, half 는 하나만 그렇다."""

    HOME, FOLDER, WORLD = os.path.join(FIX, "c84"), "cards", "small.world"

    def said(self, command, feature, *more, world=None):
        """(종료 코드, 표준 출력). 표준 오류에는 아무것도 없어야 한다."""
        code, out, err = shell(self.c, command, feature + ".goethe", *more, "--world", world or self.WORLD)
        self.assertEqual(err, "")
        return code, out

    def tried(self, feature, impl="service.py", *more, world=None):
        return self.said("test", feature, "--impl", impl, *more, world=world)

    def data(self, feature, impl="service.py", *more, world=None):
        return json.loads(self.tried(feature, impl, "--json", *more, world=world)[1])

    def ledger(self, feature_name):
        """장부에서 그 기능의 문장마다의 증거의 종류."""
        if not os.path.exists(self.c.path(LEDGER)):
            return {}
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            return {sid: sorted(got) for sid, got in json.load(fh).get(feature_name, {}).get("items", {}).items()}


class NothingComparedTest(Cards):
    """결정 448: 걸음이 모두 넘긴 칸에 닿으면 견준 것이 없다고 알리고 장부에 적지 않는다."""

    ALL = (("handed", "TapElsewhere", None), ("handed_life", "KeepElsewhere", "slips.world"))

    def test_no_evidence_in_either_table(self):
        for feature, name, world in self.ALL:
            with self.subTest(feature=feature):
                self.assertEqual(self.said("check", feature, world=world)[0], 0)
                before = self.ledger(name)
                code, out = self.tried(feature, world=world)
                self.assertEqual(code, 0, out)
                self.assertIn(f"기능 {name} 의 걸음은 이 범위에서 모두 handled by 칸에 닿아 구현과 견준 것이 없습니다", out)
                self.assertIn("장부에 기록하지 않았습니다", out)
                for claim in ("결과: 통과", "tested 0 cases", "사건의 차례"):
                    self.assertNotIn(claim, out)
                self.assertEqual(self.ledger(name), before)
                self.assertFalse(any("tested" in got for got in before.values()))

    def test_the_audit_is_unmet(self):
        self.said("check", "handed")
        self.tried("handed")
        code, out = self.said("audit", "handed")
        self.assertEqual(code, 1)
        self.assertIn("요구 증거 미달 2건", out)      # 표와 불변식 I1

    def test_in_json(self):
        """있던 칸은 그대로 있고, 증거만 없다."""
        res = self.data("handed")
        self.assertEqual((res["format"], res["exit"], res["evidence"], res["mismatch"], res["cases"], res["exhaustive"], res["random"]),
                         (4, 0, None, None, 0, 0, 0))
        self.assertEqual([x["kind"] for x in res["skipped"]], ["handled"])
        self.assertEqual((res["no_evidence"]["code"], res["no_evidence"]["params"]["form"]), ("test-no-evidence", "handed"))
        self.assertEqual(res["diagnostics"], [res["no_evidence"]])

    def test_what_the_implementation_does_there_does_not_matter(self):
        """넘긴 칸에서 다른 사건을 내거나 멈추거나, 만들어지다 멈춰도 견준 것이 없다. 전에는 마지막 것에 IndexError 로 멈췄다."""
        made = "class Service:\n    def __init__(self, world):\n        {}\n\n    def handle(self, event, card):\n        {}\n\n    def observe(self):\n        return {{}}\n"
        for init, body in (("pass", "return [('Warned', card)]"), ("pass", "raise ValueError('x')"), ("raise KeyError('x')", "return []")):
            with self.subTest(init=init, body=body):
                self.c.write("made.py", made.format(init, body))
                code, out = self.tried("handed", "made.py")
                self.assertEqual(code, 0, out)
                self.assertIn("장부에 기록하지 않았습니다", out)

    def test_without_walks(self):
        """걷지 않아도 같다. 감사가 치지 않는 기록도 남기지 않는다."""
        code, out = self.tried("handed", "service.py", "--walks", "0")
        self.assertEqual((code, "기록했지만" in out, self.ledger("TapElsewhere")), (0, False, {}))

    def test_the_implementation_is_still_loaded(self):
        self.c.write("made.py", "raise RuntimeError('x')\n")
        self.assertEqual(shell(self.c, "test", "handed.goethe", "--impl", "made.py", "--world", self.WORLD)[0], 2)

    def test_an_adapter(self):
        res = self.data("handed", "quiet_adapter")
        self.assertEqual((res["exit"], res["evidence"], res["cases"], res["no_evidence"]["params"]["form"]), (0, None, 0, "handed"))


class SomethingComparedTest(Cards):
    """1건이라도 견주면 전과 같다."""

    def test_one_row_of_its_own(self):
        res = self.data("half")
        self.assertGreater(res["cases"], 0)
        self.assertEqual((res["exit"], res["evidence"]["kind"], "no_evidence" in res), (0, "tested", False))

    def test_one_case(self):
        """걷지 않고 한 상태에서 한 사건만 견줘도 0건이 아니다."""
        self.c.write("one.world", "world one\n  card c1: marks 0\n")
        res = self.data("half", "service.py", "--walks", "0", world="one.world")
        self.assertEqual((res["cases"], res["evidence"]["detail"].split(",")[0]), (1, "tested 1 cases"))

    def test_a_dropped_event(self):
        """행이 모두 handled by 여도 drop 이 있는 가정이 버리는 사건은 넘긴 칸에 닿지 않으므로 견준다."""
        fn = "handed_alert.goethe"
        with open(self.c.path(fn), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("if broken: emit Warned", text)
        self.c.write(fn, text.replace("if broken: emit Warned", "if broken: drop, emit Warned"))
        res = self.data("handed_alert", "warns.py")
        self.assertGreater(res["cases"], 0)
        self.assertEqual((res["exit"], res["evidence"]["kind"], "no_evidence" in res), (0, "tested", False))

    def test_a_wrong_one_still_fails(self):
        self.c.write("made.py", "class Service:\n    def __init__(self, world):\n        pass\n\n    def handle(self, event, card):\n"
                                "        return [('Warned', card)]\n\n    def observe(self):\n        return {}\n")
        self.assertEqual(self.tried("half", "made.py")[0], 1)


class OnlyTheAlertTest(Cards):
    """결정 449의 1: 넘긴 칸의 if broken 의 경보는 견주지만 건수로 세지 않는다(결정 338의 3)."""

    def test_the_right_one(self):
        self.said("check", "handed_alert")
        code, out = self.tried("handed_alert", "warns.py")
        self.assertEqual(code, 0, out)
        res = self.data("handed_alert", "warns.py")
        n = res["skipped"][0]["alerts_compared"]
        self.assertGreater(n, 0)
        self.assertEqual((res["cases"], res["evidence"], res["no_evidence"]["params"]["form"], res["no_evidence"]["params"]["count"]),
                         (0, None, "handed-alerts", n))
        self.assertIn(f"따로 견준 if broken 의 경보 {n}건 말고는", out)
        self.assertEqual(self.ledger("TapWarned"), {"reactions": ["checked"]})

    def test_the_silent_one_fails(self):
        for body in ("return []", "raise ValueError('x')"):
            with self.subTest(body=body):
                self.c.write("made.py", "class Service:\n    def __init__(self, world):\n        pass\n\n    def handle(self, event, card):\n"
                                        f"        {body}\n\n    def observe(self):\n        return {{}}\n")
                self.assertEqual(self.tried("handed_alert", "made.py")[0], 1)

    def test_one_that_cannot_be_made(self):
        """경보를 내야 하는 첫 걸음에서 멈춘 것이다. 전에는 IndexError 로 멈췄다."""
        self.c.write("made.py", "class Service:\n    def __init__(self, world):\n        raise KeyError('x')\n")
        code, out = self.tried("handed_alert", "made.py")
        self.assertEqual(code, 1)
        self.assertIn("KeyError", out)


class NoInstanceTest(Cards):
    """결정 449의 2: 대상의 인스턴스가 없는 범위. 전에는 IndexError 로 멈추고, --walks 0 이면 0건을 통과로 적었다. 넘기지 않은 행이
    있으면 check 가 그 행에 닿지 못한다고 막으므로, 이 자리에 오는 것도 행이 모두 handled by 인 기능뿐이다."""

    def test_the_answer(self):
        for walks in ((), ("--walks", "0")):
            with self.subTest(walks=walks):
                code, out = self.tried("handed", "service.py", *walks, world="empty.world")
                self.assertEqual(code, 0, out)
                self.assertIn("범위 empty 에 Card 인스턴스가 없어", out)
                self.assertFalse(os.path.exists(self.c.path(LEDGER)))

    def test_a_row_of_its_own_is_refused(self):
        code, out = self.tried("half", world="empty.world")
        self.assertEqual(code, 1)
        self.assertIn("진술 자체가 check 를 통과하지 못합니다", out)


class OldLedgerTest(Cards):
    """결정 449의 3: 옛 검사기가 장부에 적은 tested 0 cases 를 감사가 무효로 치고 그 까닭을 적는다."""

    def old(self, feature, name, impl):
        """half 로 적은 장부의 꼴을 빌려, 0건을 적던 옛 장부를 만든다."""
        self.said("check", feature)
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            led = json.load(fh)
        self.tried("half", impl)
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            run = json.load(fh)["TapHalf"]["tested_impl"]
        for got in led[name]["items"].values():
            got["tested"] = f"tested 0 cases, {impl}@{run['hash']}"
        led[name]["tested_impl"] = run
        self.c.write(LEDGER, json.dumps(led))

    def test_it_is_void(self):
        self.old("handed", "TapElsewhere", "service.py")
        code, out = self.said("audit", "handed")
        self.assertEqual(code, 1)
        self.assertIn("다시 대조했더니 견준 것이 0건입니다. 0건은 tested 로 치지 않습니다", out)
        self.assertNotIn("tested 0 cases", out)
        self.assertIn("요구 증거 미달 2건", out)

    def test_a_failing_one_says_so(self):
        """어긋나는 구현이면 전처럼 통과하지 않는다고 한다."""
        self.old("half", "TapHalf", "service.py")
        self.c.write("service.py", "class Service:\n    def __init__(self, world):\n        pass\n\n    def handle(self, event, card):\n"
                                   "        return [('Warned', card)]\n\n    def observe(self):\n        return {}\n")
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            led = json.load(fh)
        from goethe_lang.ledger import impl_hash
        led["TapHalf"]["tested_impl"]["hash"] = impl_hash(self.c.path("service.py"))
        self.c.write(LEDGER, json.dumps(led))
        self.assertIn("다시 대조했더니 통과하지 않습니다", self.said("audit", "half")[1])


class UnitTest(Cards):
    """함수와 결정표의 test 에는 0건이 없다. 받는 입력이 하나도 없으면 check 가 막고, 범위의 values 줄에는 값이 하나는 있어야 한다."""

    def setUp(self):
        super().setUp()
        self.c.write("next_mark.goethe", "function NextMark(n: Marks) : Marks     uses Cards  grammar: 2\nunapproved\n\nrequires\n  n at least 8\n\n"
                                         "gives\n  n\n\nalways\n  I1  result at least 8\n      requires checked\n")
        self.c.write("next_mark.py", "def NextMark(n):\n    return n\n")

    def judged(self, values):
        self.c.write("marks.world", f"world marks\n  values Marks: {values}\n")
        code, out, err = shell(self.c, "test", "next_mark.goethe", "--impl", "next_mark.py", "--world", "marks.world")
        return code, out + err

    def test_an_input_is_needed(self):
        self.assertIn("tested 1 cases", self.judged("7, 8")[1])
        code, out = self.judged("0, 7")
        self.assertEqual(code, 1)
        self.assertIn("진술 자체가 check 를 통과하지 못합니다", out)
        self.assertEqual(self.judged("")[0], 2)


class TextTest(unittest.TestCase):
    def test_every_form_carries_the_phrase_of_the_guide(self):
        """guide-ai.md 8절의 행은 '시험할 것이 없습니다'로 찾는다."""
        e = ENTRIES["test-no-evidence"]
        self.assertEqual(sorted(e.forms), ["handed", "handed-alerts", "no-instance"])
        for text in (e.text, *e.forms.values()):
            self.assertIn("시험할 것이 없습니다", text)


if __name__ == "__main__":
    unittest.main()
