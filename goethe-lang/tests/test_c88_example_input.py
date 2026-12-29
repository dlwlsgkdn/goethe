# -*- coding: utf-8 -*-
"""C-88 의 시험. 함수와 결정표의 check 가, 범위가 열지 않은 예시의 입력에서 성립하지 않는 명제를 알리는 것(결정 455).

  cd goethe-lang
  python3 -m unittest tests.test_c88_example_input

출력째로 지키는 것은 적합성 사례 c88-* 이고, 여기서는 이웃한 꼴들과, 판정과 장부와 다른 명령이 그대로인 것을 본다.
"""
import os
import unittest

from tests.test_c42_review_fixes import read        # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c63_review_fixes import FIX
from tests.test_c85_review_loop_25 import LEDGER
from tests.test_c86_uncompared_rest import CODE, Rest

NEW = "statement-unheld-example"
HELD = "{}: 열거한 입력에서는 성립하지만, 범위가 열지 않은 예시 {} 의 입력에서는 성립하지 않습니다"


class Example(Rest):
    HOME, FOLDER = os.path.join(FIX, "c87"), "units"

    def notes(self, res):
        """알린 명제마다 (꼴, 예시들)이나, 견주지 않았다고만 알린 것이면 그 꼴. 명제마다 한 줄이다."""
        got = [(d["location"]["statement"], (d["params"].get("form"), d["params"]["examples"]) if d["code"] == NEW else d["params"].get("form"))
               for d in res["diagnostics"] if d["code"] in (CODE, NEW)]
        self.assertEqual(len(got), len(dict(got)), got)
        return dict(got)

    def half(self, *subs, command="check", files=()):
        return self.run_on("half.goethe", *subs, argv=(command,), files=files)

    def first(self, text, *more):
        """I1 의 자리에 명제 text 를 적은 함수의 check 가 I1 을 두고 알린 것."""
        res = self.half(("result at least 4\n", text + "\n"), *more)
        self.assertEqual(res["exit"], 0, res["errors"])
        return self.notes(res).get("I1")


class NoteTest(Example):
    """무엇을 알리고 무엇을 알리지 않는가."""

    def test_the_function(self):
        res = self.go("check", "half.goethe")
        self.assertEqual(self.notes(res), {"I1": (None, "E1, E2"), "I2": ("input-only", "E1, E2"), "I3": "input-only", "I4": None})
        said = {d["location"]["statement"]: d["message"] for d in res["diagnostics"] if d["code"] in (CODE, NEW)}
        self.assertEqual(said["I1"], HELD.format("I1", "E1, E2"))
        self.assertNotIn("증거", said["I1"])
        self.assertIn("열거한 입력에서 한 번도 견주지 않아 checked 증거를 기록하지 않습니다", said["I2"])
        self.assertTrue(said["I2"].endswith("범위가 열지 않은 예시 E1, E2 의 입력에서는 성립하지 않습니다"))
        self.assertTrue(said["I3"].startswith("I3: 열거한 입력에서 한 번도"))        # 예시의 입력에서는 견주어 성립했다
        self.assertTrue(said["I4"].startswith("I4: 한 번도 견주지 않아"))

    def test_the_decision(self):
        """거절하는 예시(E2)의 입력에서는 견주지 않는다."""
        self.assertEqual(self.notes(self.go("check", "pick.goethe")), {"I1": (None, "E1")})

    def test_which_example(self):
        """성립하지 않는 예시만 적는다. 같은 입력을 두 번 적은 예시는 둘 다 적는다."""
        again = ("  E2  call: Half(n: 2)", "  E3  call: Half(n: 3)\n      expect: result at least 1\n  E2  call: Half(n: 2)")
        for text, want in (("result at least 3", (None, "E2")), ("result at least 2", None), ("result is not 3", (None, "E1")),
                           ("whenever n at least 3: result at least 4", (None, "E1"))):
            with self.subTest(text):
                self.assertEqual(self.first(text), want)
        self.assertEqual(self.first("result is not 3", again), (None, "E1, E3"))

    def test_no_value(self):
        """값이 정해지지 않는 명제는 성립하지 않은 것이다(test 와 같음). E1 의 입력에서만 0 으로 나눈다. 그런 명제는 전부터 근거의 오류이기도 하다."""
        share = "(8 divided by (n - 3) rounded down to 1) at most 8"
        for text, want in ((share, (None, "E1")), ("whenever n at least 4: " + share, None)):
            with self.subTest(text):
                res = self.half(("result at least 4\n", text + "\n"))
                self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]), (1, ["no-basis"]))
                self.assertEqual(self.notes(res).get("I1"), want)

    def test_an_example_the_scope_has(self):
        """범위가 연 입력의 예시는 열거한 입력으로 이미 견주었다. 거기서 깨지는 것은 전처럼 오류이고 주의를 덧붙이지 않는다."""
        res = self.half(files=[("small.world", "values N: 4, 5", "values N: 2, 4, 5")])
        self.assertEqual((res["exit"], [d["location"]["statement"] for d in res["diagnostics"] if d["severity"] == "error"]), (1, ["I1", "I2"]))
        self.assertEqual(self.notes(res), {"I4": None})
        res = self.half(("result at least 4", "result at least 0"), ("n at most 3: result equals 0", "n at most 3: result at least 0"),
                        files=[("small.world", "values N: 4, 5", "values N: 2, 3, 4, 5")])
        self.assertEqual((res["exit"], self.notes(res)), (0, {"I4": None}))

    def test_nothing_enumerated(self):
        """열거한 입력이 모두 거절되면 까닭이 그것이다."""
        res = self.half(files=[("small.world", "values N: 4, 5", "values N: 5, 6")])
        self.assertEqual(self.notes(res)["I1"], ("input-only", "E1, E2"))
        self.assertIn("값을 내는 열거한 입력이 없습니다. 범위가", next(d["message"] for d in res["diagnostics"] if d["code"] == NEW))

    def test_an_answer_that_differs(self):
        """예시의 결과는 진술이 내는 값으로 본다. 예시의 expect 와 어긋나는 것은 전처럼 따로 막는다."""
        res = self.half(("expect: result equals 3", "expect: result equals 4"))
        self.assertEqual((res["exit"], self.notes(res)["I1"]), (1, (None, "E1, E2")))
        self.assertIn("example-conflict", [d["code"] for d in res["diagnostics"]])

    def test_no_examples(self):
        text = read(self.source("half.goethe"))
        self.c.write("half.goethe", text[:text.index("\nexamples")] + "\n")
        self.assertEqual(self.notes(self.go("check", "half.goethe")), {"I2": None, "I3": None, "I4": None})


class AsBeforeTest(Example):
    """종료 코드, checked, 감사의 충족은 그대로이고 다른 명령은 이 알림을 싣지 않는다."""

    def test_the_ledger(self):
        res = self.go("check", "half.goethe")
        self.assertEqual((res["exit"], res["evidence"]["statements"], sorted(self.items("Half"))), (0, ["I1", "I5"], ["I1", "I5"]))
        self.assertEqual((res["always"]["statements"], res["always"]["problems"]), (5, []))

    def test_the_audit(self):
        self.go("check", "half.goethe")
        code, rows, voids = self.audit("half.goethe")
        self.assertEqual((code, voids, {s: st for s, (st, _) in rows.items()}),
                         (1, [], {"I1": "met", "I2": "unmet", "I3": "unmet", "I4": "unmet", "I5": "met"}))
        for sid, words in (("I2", "check 가 열거한 입력에서 이 문장을"), ("I3", "check 가 열거한 입력에서 이 문장을"), ("I4", "check 가 이 문장을")):
            self.assertIn(words + " 한 번도 견주지 않습니다", rows[sid][1])

    def test_an_old_ledger(self):
        """옛 검사기가 견주지 않은 명제에 적은 checked 는 전처럼 그 까닭으로 무효다."""
        self.go("check", "half.goethe")
        path = self.c.path(LEDGER)
        self.c.write(LEDGER, read(path).replace('"I5": {', '"I2": {"checked": "checked up to small"}, "I5": {', 1))
        self.assertEqual(self.audit("half.goethe")[2], ["다시 돌렸더니 한 번도 견주지 않는 문장입니다 (I2)"])

    def test_the_other_commands(self):
        for command, more in (("audit", ()), ("questions", ()), ("test", ("--impl", "units.py"))):
            for name in ("half.goethe", "pick.goethe"):
                with self.subTest(command=command, name=name):
                    self.assertNotIn(NEW, [d["code"] for d in self.go(command, name, *more)["diagnostics"]])

    def test_the_same_statements_as_test(self):
        """check 와 test 가 예시를 들어 알리는 명제와 예시가 같다."""
        for name in ("half.goethe", "pick.goethe"):
            told = [{d["location"]["statement"]: d["params"]["examples"] for d in self.go(*argv)["diagnostics"] if "examples" in d["params"]}
                    for argv in (("check", name), ("test", name, "--impl", "units.py"))]
            self.assertTrue(told[0])
            self.assertEqual(*told)


if __name__ == "__main__":
    unittest.main()
