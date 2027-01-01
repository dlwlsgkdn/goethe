# -*- coding: utf-8 -*-
"""C-104 의 시험: 평가 반복 42, 43바퀴의 발견.

43-1(결정 480): 내보낸 사건에서 시작하는 기한은 그 출력의 줄에 적힌 시각부터 잰다. 예전에는 그 출력을 내게 한 받은 사건의 시각부터 재어,
출력이 늦게 나간 로그에서 지킨 것을 어겼다고 하고 어긴 것을 지켰다고 했다.
고정 자료는 fixtures/c104/petition 이다. 청원 하나를 내면(Lodge) 접수증(Receipt)이 나가고, 답한(Settle) 청원에 이의를 내면(Appeal) 알림
(Notice)이 나간다. 접수증과 알림에서 저마다 10초 안에 답해야 한다(L1, L2). 이의는 접수증 뒤에 많아야 한 번이고, 깨지면 알림이 하나 더 나간다.
43-2, 42-1: 안내서의 글이 도구가 내는 것과 같다.

  cd goethe-lang
  python3 -m unittest tests.test_c104_review_loops_42_43
"""
import json
import os
import re
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c94_review_loop_32 import folder

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FEATURE, WORLD = "answer_petition.goethe", "small.world"
L1, L2, GONE, EXTRA, BROKEN = "L1", "L2", "missing-output", "unexpected-output", "assumption-broken"
# 15초의 이의는 다시 연 청원에 또 낸 것이라 행은 아무것도 하지 않고 가정 A1 만 깨진다. 그 경보가 19초에 나간다. 23초의 이의는 행과 경보가 저마다 알림을 낸다
ALARMED = ("0 in Lodge, 0 out Receipt, 1 in Settle, 12 in Appeal, 12 out Notice, 15 in Appeal, 19 out Notice, 21 in Settle, "
           "23 in Appeal, 23 out Notice, 24 out Notice, ")

# (경우, 로그, 고치기 전의 종료 코드, 종료 코드, 발견(기한이면 번호와 시작하고 끝나는 시각), 판정하지 못한 기한의 수).
# 고치기 전의 것은 aaccaa00 의 검사기로 본 것이고, 시험은 뒤의 셋을 본다
CASES = (
    ("지킴", "0 in Lodge, 2 out Receipt, 11 in Settle, 30 in Settle", 1, 0, [], 0),
    ("어김", "0 in Lodge, 2 out Receipt, 9 in Settle, 11 in Appeal, 11 out Notice, 20 in Settle, 30 in Settle", 0, 1, [(L1, 2, 12)], 0),
    ("같은 시각, 지킴", "0 in Lodge, 0 out Receipt, 10 in Settle, 30 in Settle", 0, 0, [], 0),
    ("같은 시각, 어김", "0 in Lodge, 0 out Receipt, 11 in Settle, 30 in Settle", 1, 1, [(L1, 0, 10)], 0),
    ("출력이 기한보다 늦게 나오고 지킴", "0 in Lodge, 15 out Receipt, 20 in Settle, 30 in Settle", 1, 0, [], 0),
    ("출력이 기한보다 늦게 나오고 어김", "0 in Lodge, 15 out Receipt, 26 in Settle", 1, 1, [(L1, 15, 25)], 0),
    ("기한이 끝나기 전에 로그가 끝남", "0 in Lodge, 2 out Receipt, 9 in Settle, 11 in Settle", 0, 0, [], 1),
    ("로그의 끝이 기한의 끝", "0 in Lodge, 2 out Receipt, 12 in Settle", 1, 0, [], 0),
    ("출력이 빠짐", "0 in Lodge, 11 in Settle, 30 in Settle", 1, 1, [GONE], 0),
    ("빠졌다고 알린 출력이 뒤늦게 나옴", "0 in Lodge, 3 in Lodge, 5 out Receipt, 30 in Settle", 1, 1, [GONE, EXTRA], 0),
    ("진술에 없는 출력", "0 in Settle, 1 out Receipt, 2 in Settle, 30 in Settle", 1, 1, [EXTRA], 0),
    ("같은 사건 둘을 내보냄(행과 깨진 가정의 경보), 둘 다 지킴",
     "0 in Lodge, 0 out Receipt, 1 in Settle, 2 in Appeal, 2 out Notice, 3 in Settle, 20 in Appeal, 23 out Notice, 26 out Notice, 33 in Settle, 40 in Settle",
     1, 1, [BROKEN], 0),
    ("같은 사건 둘을 내보냄, 앞의 것만 어김",
     "0 in Lodge, 0 out Receipt, 1 in Settle, 2 in Appeal, 2 out Notice, 3 in Settle, 20 in Appeal, 23 out Notice, 26 out Notice, 35 in Settle, 40 in Settle",
     1, 1, [BROKEN, (L2, 23, 33)], 0),
    ("깨진 가정의 경보(19초)에서 시작하고 지킴", ALARMED + "29 in Settle, 50 in Settle", 1, 1, [BROKEN, BROKEN], 0),
    ("깨진 가정의 경보(19초)에서 시작하고 어김", ALARMED + "30 in Settle, 50 in Settle", 1, 1, [BROKEN, BROKEN, (L2, 19, 29)], 0),
)


def log(text):
    """'<초> in|out <사건>, …' 을 청원 p 의 2판의 로그로 쓴다."""
    rows = [item.split() for item in text.split(", ")]
    return "".join(json.dumps({"v": 2, "seq": i, "t": int(t), "dir": way, "event": event, "args": {"petition": "p"}}) + "\n"
                   for i, (t, way, event) in enumerate(rows))


def told(res):
    """발견의 코드들. 기한의 위반은 (번호, 시작, 끝)이다."""
    out = [(d["params"]["id"], d["params"]["start"], d["params"]["due"]) if d["code"] == "deadline-missed" else d["code"]
           for d in res["diagnostics"] if d["code"] in (GONE, EXTRA, BROKEN, "deadline-missed")]
    return sorted(out, key=str)


class OutputTimeTest(unittest.TestCase):
    def run_log(self, text, *fixes):
        c = folder(self, "petition", "c104").write("x.jsonl", log(text))
        for old, new in fixes:
            was = read(c.path(FEATURE))
            self.assertEqual(was.count(old), 1)
            c.write(FEATURE, was.replace(old, new))
        return c, c.run("monitor", FEATURE, c.path("x.jsonl"), "--world", WORLD)

    def test_a_deadline_starts_at_the_time_of_the_output(self):
        for name, text, _, code, found, undecided in CASES:
            with self.subTest(name):
                res = self.run_log(text)[1]
                n = sum(d["params"]["n"] for d in res["diagnostics"] if d["code"] == "deadline-undecided")
                self.assertEqual((res["exit"], told(res), n), (code, sorted(found, key=str), undecided))

    def test_a_received_event_starts_it_at_its_own_time(self):
        """받은 사건에서 시작하는 기한은 그대로다. 출력이 언제 나왔든 받은 줄의 시각부터 잰다."""
        ask = ("of Receipt(petition)", "of Lodge(petition)")
        for text, code, found in ((CASES[0][1], 1, [(L1, 0, 10)]), (CASES[1][1], 0, [])):
            res = self.run_log(text, ask)[1]
            self.assertEqual((res["exit"], told(res)), (code, found))

    def test_a_handed_step_starts_it_by_its_alarm_only(self):
        """넘긴 칸에서 깬 가정의 경보는 기대에 든 것이라 그 줄에서 시작한다. 그 뒤의 견주지 않은 출력은 시작하지 않는다(결정 461, 463)."""
        hand = ("| 9  | Open, Again       | Appeal                    | ignored |", "| 9  | Open, Again       | Appeal                    | handled by Court |")
        text = "0 in Lodge, 0 out Receipt, 1 in Settle, 12 in Appeal, 12 out Notice, 15 in Appeal, 19 out Notice, 21 out Notice, {} in Settle, 60 in Settle"
        for when, found in ((22, [BROKEN]), (40, [(L2, 12, 22), (L2, 19, 29), BROKEN])):
            self.assertEqual(told(self.run_log(text.format(when), hand)[1]), sorted(found, key=str))

    def test_the_words_give_the_time_of_the_output(self):
        res = self.run_log(CASES[1][1])[1]
        said = [d["message"] for d in res["diagnostics"] if d["code"] == "deadline-missed"]
        self.assertEqual(said, ["기한 L1 위반: p 의 Receipt(t=2s)에서 10초 뒤인 t=12s, 곧 기한이 끝나는 때에 조건이 성립하지 않습니다 (그때의 상태 Again)"])

    def test_the_audit_follows(self):
        """지킨 로그는 L1 의 증거가 되고, 어긴 로그는 어느 문장의 증거도 되지 못한다."""
        for text, code, held in ((CASES[0][1], 0, [L1]), (CASES[1][1], 1, [])):
            c, res = self.run_log(text)
            self.assertEqual(c.run("check", FEATURE, "--world", WORLD)["exit"], 0)
            audit = c.run("audit", FEATURE, "--world", WORLD)
            self.assertEqual(res["exit"], code)
            got = sorted(r["statement"] for r in audit["rows"] if "monitored" in json.dumps(r["evidence"]))
            self.assertEqual((audit["exit"], got), (1, held))       # A1 과 L2 를 시험한 로그가 없어 감사는 어느 쪽이든 미달이다


class GuideTest(unittest.TestCase):
    def test_half_up_goes_away_from_zero(self):
        from goethe_lang.numeric import ROUND
        from fractions import Fraction
        self.assertEqual([ROUND[w](Fraction(-5, 2)) for w in ("half up", "half even", "down")], [-3, -2, -3])
        self.assertEqual(ROUND["down"](Fraction(-7, 2)), -4)
        for name, words in (("guide-ai.md", "`half up`은 반이면 0에서 먼 쪽이다(-5를 2로 나누면 -3)"),
                            ("language/06-conditions.md", "`half up`은 반이면 0에서 먼 쪽입니다(-5를 2로 나누면 -3)"),
                            ("language/appendix-b-words.md", "`half up`(반이면 0에서 먼 쪽)"), ("cheatsheet.md", "`half up`(반이면 0에서 먼 쪽)")):
            self.assertIn(words, read(os.path.join(DOCS, name)), name)

    def test_the_answer_7_1_names_every_unreached_row(self):
        """부록 마의 답이 말하는 오류가 그 고침에서 나는 오류의 전부다."""
        c = folder(self, "ch07", "../../docs/language/examples")
        was, held = read(c.path("share_basket.goethe")), "for every line in basket.lines: ItemHeld(line: line), PickupNotice()"
        self.assertEqual(was.count(held), 1)
        c.write("share_basket.goethe", was.replace(held, "PickupNotice()"))
        res = c.run("check", "share_basket.goethe", "--world", "small.world")
        self.assertEqual(res["exit"], 1)
        errors = [d for d in res["diagnostics"] if d["severity"] == "error"]
        void = [d["location"]["row"] for d in errors if d["code"] == "vacuous"]
        self.assertEqual(sorted({d["code"] for d in errors}), ["guard", "invariant-broken", "unused-emitted", "vacuous"])
        answer = read(os.path.join(DOCS, "language", "appendix-e-answers.md")).split("## 7. 해 볼 것 7-1\n")[1].split("\n## ")[0]
        rows = re.search(r"쓰이지 않게 된 행\(([\d, ]+)\)도 \"공허함\"으로", answer)[1]
        self.assertEqual(rows.split(", "), [str(r) for r in void])


if __name__ == "__main__":
    unittest.main()
