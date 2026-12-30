# -*- coding: utf-8 -*-
"""C-96 의 시험: 평가 반복 34바퀴의 오류 넷과 설계 변경 34-1 의 답.

1. 끝까지 대조하지 못하고 멈춘 로그: monitor 는 멈추기 전까지 본 위반을 까닭과 함께 내고, audit 은 그 로그를 까닭과 함께 적고 실패하는 것(결정 466).
2. 상태와 횟수를 바꾸지 않은 받은 사건의 주의가 '아무 일도 일으키지 않았습니다'라고 하지 않는 것(오류 3).
3. count of 의 인자가 부록 가에 적은 대로 그 사건이 가리키는 개체인 항인 것(오류 4).

  cd goethe-lang
  python3 -m unittest tests.test_c96_review_loop_34
"""
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, read
from tests.test_c94_review_loop_32 import folder
from tests.test_c95_review_loop_33 import log as timed_log
from goethe_lang import cli

UNEXPECTED, MISSING, BROKEN, LATE, STOP = "unexpected-output", "missing-output", "assumption-broken", "deadline-missed", "log-syntax"
VIOLATED, STOPPED = "monitored-violated", "monitored-stopped"

OPEN, SHUT = ["in:Unlock@b1", "out:Opened@b1"], ["in:Unlock@b1"]      # 지킨 걸음과 출력이 빠진 걸음
LATER = ["+9 in:Unlock@b1"]                                           # L1(5초)이 판정되는 때
GOOD, BAD = OPEN + LATER, SHUT + ["in:Break@b2"]
OVER = "out:Refilled@b2 shelf=s more=9"                               # 넘긴 칸 뒤의 출력. 선반의 수 5 가 14 가 되어 멈춘다
CUT = '{"v": 2, "seq": 90, "t"\n'                                     # 쓰다 만 줄


def boxed(items, more=""):
    return timed_log(items, "box") + more


class StoppedLogTest(unittest.TestCase):
    """오류 1(결정 466). 장부는 온전한 로그로 만들고, 그 뒤에 로그를 멈추는 것으로 바꾼다."""

    def setUp(self):
        self.c = folder(self, "box", "c96")
        self.assertEqual(self.check()["exit"], 0)

    def check(self):
        return self.c.run("check", "open_box.goethe", "--world", "two.world")

    def monitor(self, name, text=None, exit=None):
        if text is not None:
            self.c.write(name, text)
        res = self.c.run("monitor", "open_box.goethe", self.c.path(name), "--world", "two.world")
        if exit is not None:
            self.assertEqual(res["exit"], exit, res["errors"])
        return res

    def audit(self):
        res = self.c.run("audit", "open_box.goethe", "--world", "two.world")
        return res, [(d["code"], d["params"]["log"]) for d in res["voids"]], cli.render(res)

    def test_monitor_tells_what_it_saw_before_it_stopped(self):
        """까닭이 무엇이든 같다. 종료 코드는 2 그대로이고 증거도 실행의 기록도 남기지 않는다."""
        for title, text, found in (("한계 밖의 수", boxed(BAD + [OVER]), [MISSING]), ("쓰다 만 줄", boxed(BAD, CUT), [MISSING]),
                                   ("모르는 사건", boxed(BAD + ["in:Nope@b1"]), [MISSING]), ("범위에 없는 인스턴스", boxed(SHUT + ["in:Unlock@b9"]), [MISSING]),
                                   ("옛 꼴의 줄", boxed(BAD, '{"v": 1, "seq": 5}\n'), [MISSING]), ("위반이 멈춤 뒤에만", boxed(OPEN, CUT + boxed(BAD)), []),
                                   ("뒤의 줄에 출력이 있을 수 있음", boxed(SHUT, CUT), []), ("앞의 진술에 없는 출력", boxed(OPEN + ["out:Opened@b1"], CUT), [UNEXPECTED])):
            with self.subTest(title):
                before = read(self.c.path(".goethe-evidence.json"))
                res = self.monitor("x.jsonl", text, 2)
                self.assertEqual([d["code"] for d in res.get("findings", [])], found)
                self.assertEqual(codes(res), found + [res["errors"][0]["code"]])
                self.assertEqual(f"멈추기 전까지 본 위반 {len(found)}건:" in cli.render(res), bool(found))
                self.assertEqual(read(self.c.path(".goethe-evidence.json")), before)

    def test_a_deadline_missed_before_the_stop_is_told(self):
        c = self.c.edit("open_box.goethe", "box.state is one of Open", "box.state is one of Shut")
        res = c.write("x.jsonl", boxed(GOOD, CUT)).run("monitor", "open_box.goethe", c.path("x.jsonl"), "--world", "two.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["findings"]]), (2, [LATE]))

    def test_the_audit_fails_on_a_log_it_cannot_finish(self):
        for title, text, found in (("위반이 먼저", boxed(BAD, CUT), [VIOLATED, STOPPED]), ("한계 밖의 수", boxed(BAD + [OVER]), [VIOLATED, STOPPED]),
                                   ("위반 없이", boxed(OPEN, CUT), [STOPPED]), ("위반이 멈춤 뒤에만", boxed(OPEN, CUT + boxed(BAD)), [STOPPED])):
            with self.subTest(title):
                self.setUp()
                self.monitor("other.jsonl", boxed(BAD), 1)
                self.monitor("good.jsonl", None, 0)         # 증거는 이 로그가 준다
                self.c.write("other.jsonl", text)
                res, found_, shown = self.audit()
                self.assertEqual((res["exit"], res["unmet"], found_), (1, 0, [(x, "other.jsonl") for x in found]))
                self.assertIn("로그 other.jsonl 을(를) 끝까지 다시 대조하지 못했습니다.", shown)
                self.assertIn("멈춘 까닭: " + self.monitor("other.jsonl")["errors"][0]["message"], shown)
                self.assertIn("기록된 로그 1개를 끝까지 다시 대조하지 못했습니다.", shown.splitlines()[-1])
                self.assertEqual("기록된 로그 1개에서 위반이 관측되었습니다." in shown, VIOLATED in found)

    def test_the_log_that_gave_the_evidence_is_told_once(self):
        """그 로그의 증거는 무효이고(미달), 까닭은 한 줄에만 적는다. 예전에는 '통과하지 않습니다'라고만 했다."""
        self.monitor("good.jsonl", None, 0)
        for text, found in ((boxed(GOOD, CUT), [STOPPED]), (boxed(BAD, CUT), [VIOLATED, STOPPED])):
            self.c.write("good.jsonl", text)
            res, found_, shown = self.audit()
            self.assertEqual((res["exit"], res["unmet"], [x for x, _ in found_]), (1, 1, found))
            self.assertEqual(shown.count("JSON 이 아닙니다"), 1)

    def test_only_the_stopped_one_of_three_is_named(self):
        for name in ("a.jsonl", "b.jsonl"):
            self.monitor(name, boxed(GOOD), 0)
        self.monitor("good.jsonl", None, 0)
        self.c.write("b.jsonl", boxed(OPEN, CUT))
        res, found, _ = self.audit()
        self.assertEqual((res["exit"], res["unmet"], found), (1, 0, [(STOPPED, "b.jsonl")]))

    def test_logs_that_are_read_to_the_end_are_as_before(self):
        self.monitor("bad.jsonl", None, 1)
        self.monitor("good.jsonl", None, 0)
        res, found, shown = self.audit()
        self.assertEqual((res["exit"], found), (1, [(VIOLATED, "bad.jsonl")]))
        self.assertNotIn("끝까지 다시", shown)
        os.remove(self.c.path("bad.jsonl"))         # 없어진 로그는 전처럼 다시 대조하지 못한다고 하지 않는다(안내서가 적은 한계)
        res, found, _ = self.audit()
        self.assertEqual((res["exit"], found), (0, []))

    def test_a_crash_is_a_stop(self):
        self.monitor("good.jsonl", None, 0)
        from goethe_lang import evidence
        real = evidence.run_monitor
        self.addCleanup(setattr, evidence, "run_monitor", real)
        evidence.run_monitor = lambda args: 1 // 0
        res, found, shown = self.audit()
        self.assertEqual((res["exit"], res["unmet"], found), (1, 1, [(STOPPED, "good.jsonl")]))
        self.assertIn("멈춘 까닭: 다시 대조하던 monitor 가 예외로 끝났습니다", shown)


class PassedOverTest(unittest.TestCase):
    """오류 3. observes 에 없는 사건은 상태와 횟수를 바꾸지 않지만 시각은 지난다."""

    def test_the_time_of_an_unreceived_event_decides_a_deadline(self):
        c = folder(self, "box", "c96")
        for items, exercised in ((OPEN, False), (OPEN + ["+9 in:Knock@b1"], True)):
            res = c.write("x.jsonl", boxed(items)).run("monitor", "open_box.goethe", c.path("x.jsonl"), "--world", "two.world")
            self.assertEqual((res["exit"], errors(res), res["no_evidence"] is None), (0, [], exercised))
        said = res["warnings"][0]["message"]
        self.assertIn("observes 에 없어서 상태와 횟수를 바꾸지 않습니다. 시각은 지난 것으로 봅니다", said)
        self.assertNotIn("아무 일도", said)


class CountArgumentTest(unittest.TestCase):
    """오류 4. 부록 가: "count of" 이름 "(" 항 ")" 이고 그 항은 사건이 가리키는 개체다."""

    def told(self, arg):
        c = folder(self, "box", "c96")
        c.edit("boxes.goethe", "  shelf : Shelf\n", "  id : text\n  shelf : Shelf\n  twin : Box\n")
        c.edit("two.world", "box b1: shelf s", "box b1: shelf s, twin b2").edit("two.world", "box b2: shelf s", "box b2: shelf s, twin b1")
        c.edit("open_box.goethe", "always\n  none\n", f"always\n  I1  for every box in boxs: (count of Opened({arg})) at most 1\n      requires checked\n")
        return c.run("check", "open_box.goethe", "--world", "two.world")

    def test_a_term_that_names_the_entity(self):
        for arg in ("box", "(box)", "box.twin", "box of box.twin", "box of box.id"):
            with self.subTest(arg):
                self.assertEqual(self.told(arg)["exit"], 0)

    def test_any_other_term_is_refused(self):
        for arg in ("box.id", "3", "shelf of box.shelf"):
            with self.subTest(arg):
                res = self.told(arg)
                self.assertEqual(res["exit"], 2)
                self.assertIn("count of 의 사건 인자가 될 수 없습니다. 사건이 가리키는 개체를 씁니다", res["errors"][0]["message"])

    def test_the_appendix_says_so(self):
        text = read(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "language", "appendix-a-grammar.md"))
        self.assertRegex(text, r'\| "count of" 이름 "\(" 항 "\)" +\(항은 그 사건이 가리키는 개체\)')


if __name__ == "__main__":
    unittest.main()
