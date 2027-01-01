# -*- coding: utf-8 -*-
"""C-105 의 시험: 평가 반복 44바퀴의 발견.

44-1(결정 481): monitor 가 기한의 조건을 볼 때, 내보낸 사건의 count of 는 그 기한이 끝나는 시각까지 로그에 정말 나온 것만 센다. 예전에는 받은 사건의
줄에서 그 걸음의 출력을 모두 세어, 응답을 기다리는 기한이 아무리 늦은 응답에도 지켜졌다.
고정 자료는 fixtures/c105/lamp 이다. 등을 켜면(Go) 켜졌다고 내보내고(Out), 켠 뒤 5초 안에 그것이 나가야 한다(L1). 부름(Call)은 켠 뒤에 많아야
한 번이고, 깨지면 경보(Siren)가 나간다.

  cd goethe-lang
  python3 -m unittest tests.test_c105_review_loop_44
"""
import os
import json
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c94_review_loop_32 import folder

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FEATURE, WORLD = "light_lamp.goethe", "small.world"
GONE, EXTRA, BROKEN, LATE = "missing-output", "unexpected-output", "assumption-broken", "deadline-missed"
L1 = "Go(lamp): (count of Out(lamp)) at least 1"
ONE, NONE, TWO = (L1, L1), (L1, "Go(lamp): (count of Out(lamp)) equals 0"), (L1, "Go(lamp): (count of Out(lamp)) at least 2")
EVERY = (L1, "Go(lamp): for every other in lamps: (count of Out(other)) at least 1")
ALERT, ANCHOR = (L1, "Call(lamp): (count of Siren(lamp)) at least 1"), (L1, "Out(lamp): (count of Out(lamp)) at least 2")
STATE, GOT = (L1, "Go(lamp): lamp.state equals Bright"), (L1, "Go(lamp): (count of Hush(lamp)) at least 1")
HAND = ("| 2 | Bright      | Hush | any  | Dim    | nothing | nothing |", "| 2 | Bright      | Hush | handled by Night |")

# (경우, L1 의 기점과 조건(과 표의 고침), 로그, 고치기 전의 종료 코드, 종료 코드, 발견. 기한은 (등, 시작, 끝, 그때까지 나오지 않은 출력)).
# 고치기 전의 것은 d6bd05ef 의 검사기로 본 것이고, 시험은 뒤의 둘을 본다
CASES = (
    ("제때 나온 응답", [ONE], "0 in Go, 3 out Out, 20 in Hush", 0, 0, []),
    ("기한과 같은 시각의 응답", [ONE], "0 in Go, 5 out Out, 20 in Hush", 0, 0, []),
    ("늦은 응답", [ONE], "0 in Go, 6 out Out, 20 in Hush", 0, 1, [("a", 0, 5, "Out(a)")]),
    ("빠진 응답", [ONE], "0 in Go, 20 in Hush", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("빠졌다고 알린 뒤 기한 안에 나옴", [ONE], "0 in Go, 2 in Call, 4 out Out, 20 in Hush", 1, 1, [GONE, EXTRA]),
    ("빠졌다고 알린 뒤 기한 뒤에 나옴", [ONE], "0 in Go, 2 in Call, 6 out Out, 20 in Hush", 1, 1, [GONE, EXTRA, ("a", 0, 5, "Out(a)")]),
    ("로그가 기한 뒤에 끝나고 응답이 안 나옴", [ONE], "0 in Go a, 9 in Go b, 9 out Out b", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("로그의 마지막 줄이 기한과 같고 응답이 안 나옴", [ONE], "0 in Go, 5 in Call", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("로그가 기한 앞에 끝나고 응답이 안 나옴", [ONE], "0 in Go, 4 in Call", 1, 1, [GONE]),
    ("equals 0, 제때", [NONE], "0 in Go, 3 out Out, 20 in Hush", 1, 1, [("a", 0, 5, None)]),
    ("equals 0, 늦음", [NONE], "0 in Go, 6 out Out, 20 in Hush", 1, 0, []),
    ("두 번, 제때", [TWO], "0 in Go, 0 out Out, 1 in Go, 5 out Out, 20 in Hush", 0, 0, []),
    ("두 번, 둘째가 늦음", [TWO], "0 in Go, 0 out Out, 1 in Go, 7 out Out, 20 in Hush", 0, 1, [("a", 0, 5, "Out(a)"), ("a", 1, 6, "Out(a)")]),
    ("두 등을 모두 봄, 제때", [EVERY], "0 in Go b, 1 out Out b, 2 in Go a, 2 out Out a, 20 in Hush", 0, 0, []),
    ("두 등을 모두 봄, 다른 등이 늦음", [EVERY], "0 in Go a, 0 out Out a, 4 in Go b, 6 out Out b, 20 in Hush", 0, 1, [("a", 0, 5, "Out(b)")]),
    ("기다리는 것은 다른 등의 것", [NONE], "0 in Go a, 0 out Out a, 4 in Go b, 6 out Out b, 20 in Hush", 1, 1, [("a", 0, 5, None), ("b", 4, 9, None)]),
    ("깨진 가정의 경보, 제때", [ALERT], "0 in Call, 3 out Siren, 20 in Hush", 1, 1, [BROKEN]),
    ("깨진 가정의 경보, 늦음", [ALERT], "0 in Call, 8 out Siren, 20 in Hush", 1, 1, [BROKEN, ("a", 0, 5, "Siren(a)")]),
    ("넘긴 칸 뒤의 견주지 않은 출력", [TWO, HAND], "0 in Go, 0 out Out, 1 in Hush, 2 out Out, 20 in Hush", 1, 1, [("a", 0, 5, None)]),
    ("넘긴 칸 뒤에 나온 빠졌던 응답, 기한 안", [ONE, HAND], "0 in Go, 1 in Hush, 2 out Out, 20 in Hush", 1, 1, [GONE]),
    ("넘긴 칸 뒤에 나온 빠졌던 응답, 기한 뒤", [ONE, HAND], "0 in Go, 1 in Hush, 8 out Out, 20 in Hush", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("출력에서 시작하는 기한, 둘째가 늦음", [ANCHOR], "0 in Go, 2 out Out, 3 in Go, 8 out Out, 20 in Hush", 0, 1, [("a", 2, 7, "Out(a)")]),
    ("상태로 적은 조건은 늦은 출력을 보지 못함", [STATE], "0 in Go, 9 out Out, 20 in Hush", 0, 0, []),
    ("받은 사건의 횟수", [GOT], "0 in Go, 0 out Out, 5 in Hush, 20 in Hush", 0, 0, []),
)


def log(text):
    """'<초> in|out <사건> [등], …' 을 2판의 로그로 쓴다. 등을 적지 않으면 a 다."""
    rows = [(item + " a").split()[:4] for item in text.split(", ")]
    return "".join(json.dumps({"v": 2, "seq": i, "t": int(t), "dir": way, "event": event, "args": {"lamp": lamp}}) + "\n"
                   for i, (t, way, event, lamp) in enumerate(rows))


def told(res):
    return sorted(((d["params"]["order"], d["params"]["start"], d["params"]["due"], d["params"].get("unsent")) if d["code"] == LATE else d["code"]
                   for d in res["diagnostics"] if d["code"] in (GONE, EXTRA, BROKEN, LATE)), key=str)


class SentTest(unittest.TestCase):
    def run_log(self, text, *fixes):
        c = folder(self, "lamp", "c105").write("x.jsonl", log(text))
        for old, new in fixes:
            was = read(c.path(FEATURE))
            self.assertEqual(was.count(old), 1)
            c.write(FEATURE, was.replace(old, new))
        return c, c.run("monitor", FEATURE, c.path("x.jsonl"), "--world", WORLD)

    def test_a_deadline_counts_only_what_was_sent_by_then(self):
        for name, fixes, text, _, code, found in CASES:
            with self.subTest(name):
                res = self.run_log(text, *fixes)[1]
                self.assertEqual((res["exit"], told(res)), (code, sorted(found, key=str)))

    def test_the_table_and_the_assumptions_count_as_before(self):
        """when 칸과 가정이 읽는 횟수는 받은 사건의 줄에서 센 그대로다. 나오지 않은 출력도 든다."""
        row = (HAND[0], "| 2 | Bright      | Hush | (count of Out(lamp)) at least 1 | Dim    | nothing | nothing |\n"
                        "  | 5 | Bright      | Hush | (count of Out(lamp)) at most 0  | Bright | nothing | nothing |")
        res = self.run_log("0 in Go, 2 in Hush, 20 in Hush", (L1, "Go(lamp): lamp.state equals Dim"), row)[1]
        self.assertEqual(told(res), [GONE])
        res = self.run_log("0 in Go, 2 in Call, 4 in Hush", ("only after Go", "only after Out"))[1]
        self.assertEqual(told(res), [GONE])

    def test_the_words_name_what_had_not_come(self):
        said = [d["message"] for d in self.run_log(CASES[2][2])[1]["diagnostics"] if d["code"] == LATE]
        self.assertEqual(said, ["기한 L1 위반: a 의 Go(t=0s)에서 5초 뒤인 t=5s, 곧 기한이 끝나는 때에 조건이 성립하지 않습니다 (그때의 상태 Bright). "
                                "그때까지 나오지 않아 횟수에 넣지 않은 출력: Out(a)"])

    def test_a_value_that_the_late_output_leaves_undefined(self):
        """조건의 값이 정해지지 않은 까닭과 나오지 않은 출력을 함께 말한다."""
        why = ("always\n  none", "always\n  I1  for every lamp in lamps: (count of Out(lamp)) at least 0\n      requires checked")
        part = (L1, "Go(lamp): (6 divided by (count of Out(lamp)) rounded down to 1 since I1) at least 1")
        self.assertEqual(self.run_log(CASES[0][2], part, why)[1]["exit"], 0)
        res = self.run_log(CASES[2][2], part, why)[1]
        self.assertEqual((res["exit"], told(res)), (1, [("a", 0, 5, "Out(a)")]))
        said = next(d["message"] for d in res["diagnostics"] if d["code"] == LATE)
        self.assertIn("조건의 값이 정해지지 않습니다: 6 을(를) 0 으로 나눕니다", said)
        self.assertTrue(said.endswith(". 그때까지 나오지 않아 횟수에 넣지 않은 출력: Out(a)"), said)

    def test_the_audit_follows(self):
        """늦은 응답의 로그는 L1 의 증거가 되지 못한다. 예전의 monitor 가 그 로그로 남긴 증거도 감사가 다시 대조해 무효로 한다."""
        for text, code in (("0 in Go, 5 out Out, 6 in Call, 9 in Hush", 0), ("0 in Go, 3600 out Out, 3650 in Call, 3700 in Hush", 1)):
            c, res = self.run_log(text)
            self.assertEqual(c.run("check", FEATURE, "--world", WORLD)["exit"], 0)
            self.assertEqual((res["exit"], c.run("audit", FEATURE, "--world", WORLD)["exit"]), (code, code))


class GuideTest(unittest.TestCase):
    def test_the_guides_say_it(self):
        for name, words in (("guide-ai.md", "그 기한이 끝나는 시각까지 로그에 정말 나온 출력만 센다(결정 481)"),
                            ("language/06-conditions.md", "그 기한이 끝나는 시각까지 기록에 정말 나온 출력만 셉니다(결정 481, 8장 4절)"),
                            ("language/08-deadlines.md", "조건을 상태로만 적으면 늦은 출력은 보지 못합니다")):
            self.assertIn(words, read(os.path.join(DOCS, name)), name)


if __name__ == "__main__":
    unittest.main()
