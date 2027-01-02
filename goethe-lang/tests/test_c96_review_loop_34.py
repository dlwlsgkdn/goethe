# -*- coding: utf-8 -*-
"""C-96 의 시험: 평가 반복 34바퀴의 오류 넷과 설계 변경 34-1 의 답.

1. 끝까지 대조하지 못하고 멈춘 로그: monitor 는 멈추기 전까지 본 위반을 까닭과 함께 내고, audit 은 그 로그를 까닭과 함께 적고 실패하는 것(결정 466).
2. 상태와 횟수를 바꾸지 않은 받은 사건의 주의가 '아무 일도 일으키지 않았습니다'라고 하지 않는 것(오류 3).
3. count of 의 인자가 부록 가에 적은 대로 그 사건이 가리키는 개체인 항인 것(오류 4).
4. 이 기능이 받지 않는 사건 뒤의 출력을 견주지 않고 수에만 반영하는 것(34-1 의 답, 결정 467).

  cd goethe-lang
  python3 -m unittest tests.test_c96_review_loop_34
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, read
from tests.test_c94_review_loop_32 import GO, folder
from tests.test_c94_review_loop_32 import log as plain_log
from tests.test_c95_review_loop_33 import CUT as TAKEN
from tests.test_c95_review_loop_33 import FREED, GETS, HELD, SOLD, WRONG, topped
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
        """까닭이 무엇이든 같다. 종료 코드는 2 그대로이고 증거를 남기지 않는다. 위반을 보았을 때만 실행의 기록을 남긴다(결정 469)."""
        for title, text, found in (("한계 밖의 수", boxed(BAD + [OVER]), [MISSING]), ("쓰다 만 줄", boxed(BAD, CUT), [MISSING]),
                                   ("모르는 사건", boxed(BAD + ["in:Nope@b1"]), [MISSING]), ("범위에 없는 인스턴스", boxed(SHUT + ["in:Unlock@b9"]), [MISSING]),
                                   ("옛 꼴의 줄", boxed(BAD, '{"v": 1, "seq": 5}\n'), [MISSING]), ("위반이 멈춤 뒤에만", boxed(OPEN, CUT + boxed(BAD)), []),
                                   ("뒤의 줄에 출력이 있을 수 있음", boxed(SHUT, CUT), []), ("앞의 진술에 없는 출력", boxed(OPEN + ["out:Opened@b1"], CUT), [UNEXPECTED])):
            with self.subTest(title):
                self.setUp()
                before = json.loads(read(self.c.path(".goethe-evidence.json")))
                res = self.monitor("x.jsonl", text, 2)
                self.assertEqual([d["code"] for d in res.get("findings", [])], found)
                self.assertEqual(codes(res), found + [res["errors"][0]["code"]])
                self.assertEqual(f"멈추기 전까지 본 위반 {len(found)}건:" in cli.render(res), bool(found))
                if found:
                    before["OpenBox"]["monitored_logs"] = {"x.jsonl": {"path": "x.jsonl"}}
                self.assertEqual(json.loads(read(self.c.path(".goethe-evidence.json"))), before)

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
        self.assertIn("observes 에 없어서 상태와 횟수를 바꾸지 않습니다. 시각은 지난 것으로 보고, 다음 수신 사건 앞까지 나온 출력 가운데 진술이 요구한 적 없는 것은 견주지 않습니다", said)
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
        # 뒤의 문장은 결정 495(C-106)가 더했다. 항목에는 이름이 없어 누구의 사건을 셀지 정해지지 않는다
        self.assertRegex(text, r'\| "count of" 이름 "\(" 항 "\)" +\(항은 그 사건이 가리키는 개체\. 목록의 항목은 아님\)')


AWAY = "in:Refunded@o1"         # 마당(c95/yard)의 기능이 받지 않는 사건. 효과가 없다
TOLD = (UNEXPECTED, MISSING, BROKEN, LATE, STOP)


class UnreceivedTest(unittest.TestCase):
    """34-1 의 답(결정 467). 넘긴 칸 뒤의 출력(결정 461, 463, 465)과 같은 규칙이다."""

    def run_log(self, items, feature="buy_yard.goethe", world="one.world"):
        c = folder(self, "yard", "c95").write("x.jsonl", timed_log(items))
        return c.run("monitor", feature, c.path("x.jsonl"), "--world", world)

    def same(self, cases, *args):
        for title, items, want in cases:
            with self.subTest(title):
                res = self.run_log(items, *args)
                self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD]), want)

    def test_the_three_logs_of_the_instruction(self):
        for name, exit, found, others in (("lent.jsonl", 0, [], 2), ("none.jsonl", 1, WRONG, 2), ("noshelf.jsonl", 1, WRONG, 1)):
            with self.subTest(name):
                c = folder(self, "rack", "c96")
                res = c.run("monitor", "lend_tool.goethe", c.path(name), "--world", "one.world")
                self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD]), (exit, found))
                # 그 출력들은 emitted 에 없어 C-99 부터 한 줄로 센다(결정 473. 예전에는 넘긴 칸의 것과 받지 않는 사건의 것이 따로였다)
                self.assertEqual(res["skipped"], [{"kind": "handled", "steps": 1, "outputs": 0}, {"kind": "unemitted", "outputs": others}])

    def test_which_outputs_are_not_compared(self):
        self.same((("받지 않는 사건 뒤", [AWAY, "out:Freed@o1 shelf=w"], (0, [])), ("잇달아 온 것 뒤", [AWAY, "in:Marked@o1", "out:Freed@o1 shelf=w", AWAY, "out:Other@o1"], (0, [])),
                   ("이 기능이 내보내는 사건도", [AWAY, "out:SoldOut@o1"], (0, [])), ("넘긴 걸음 다음의 받지 않는 사건 뒤", TAKEN + [AWAY, FREED] + GETS, (0, [])),
                   ("받지 않는 사건 다음의 넘긴 걸음 뒤", TAKEN[:2] + [AWAY] + TAKEN[2:] + [FREED] + GETS, (0, [])),
                   ("첫 받은 사건 앞의 제 출력", ["out:SoldOut@o1", AWAY], (1, [UNEXPECTED])), ("다음 받은 사건 뒤의 제 출력", [AWAY, "in:Cancel@o1", "out:SoldOut@o1"], (1, [UNEXPECTED])),
                   # emitted 에 없는 것은 어디서든 다른 기능의 것이다(C-99, 결정 473. 예전에는 둘 다 (1, [UNEXPECTED]) 였다)
                   ("첫 받은 사건 앞", ["out:Freed@o1 shelf=w", AWAY], (0, [])), ("다음 받은 사건 뒤", [AWAY, "in:Cancel@o1", "out:Refunded@o1"], (0, []))))

    def test_the_reactions_table(self):
        self.same((("풀린 뒤 Held", TAKEN[:2] + [AWAY, FREED] + GETS, (0, [])), ("풀린 뒤 SoldOut", TAKEN[:2] + [AWAY, FREED] + SOLD, (1, WRONG)),
                   ("효과 없음", TAKEN[:2] + [AWAY, "out:Refunded@o1"] + SOLD, (0, []))), "react_yard.goethe", "react.world")

    def test_a_step_dropped_by_a_broken_assumption_is_compared(self):
        c = folder(self, "outage")
        res = c.write("x.jsonl", plain_log("in:StopEngine in:Cooled out:StopEngine")).run("monitor", "after_over.goethe", c.path("x.jsonl"))
        self.assertEqual((res["exit"], codes(res)), (1, [BROKEN, UNEXPECTED]))

    def test_the_effects_change_the_numbers(self):
        go = TAKEN[:2] + [AWAY]             # s 의 빈자리는 0 이다
        self.same((("1", go + [FREED] + GETS, (0, [])), ("효과가 없는 사건", go + ["out:Refunded@o1"] + SOLD, (0, [])), ("출력이 없음", go + SOLD, (0, [])),
                   ("-1 을 거쳐 1", go + [HELD, FREED, FREED] + GETS, (0, [])),
                   ("두 배도 그 사건 앞의 0 을", go + [FREED, "out:Doubled@o1 shelf=s"] + GETS + ["in:Buy@o3", "out:SoldOut@o3"], (0, [])),
                   ("사건이 다르면 앞의 것까지 센 수에서", go + [FREED, AWAY, "out:Doubled@o1 shelf=s"] + GETS + ["in:Buy@o3", "out:SoldOut@o3"], (0, [])),
                   ("대상 자신의 수도(결정 472. C-98 전에는 0)", go + ["out:Noted@o1", "+20 in:Buy@o3", "out:SoldOut@o3"], (1, [LATE]))))

    def test_it_stops_where_the_number_is_lost(self):
        go = TAKEN[:2] + [AWAY]
        for items, line, said, why in ((go + [HELD] + GETS, 4, "Shelf(s).free 의 값 -1 이(가) Room 의 한계 0~3 밖입니다", "unreceived"),
                                       (go + ["out:Held@o1 shelf=z"], 4, "내보낸 사건 Held 의 shelf z 은(는) 범위의 Shelf 인스턴스가 아닙니다", "unreceived"),
                                       # emitted 에 없는 출력은 C-99 부터 까닭이 다르다(결정 473. 예전에는 둘 다 unreceived)
                                       (go + [topped(3), FREED], 5, "값 4 이(가)", "unemitted"),
                                       (go + ["out:Freed@o1 shelf=z"], 4, "내보낸 사건 Freed 의 shelf z 은(는) 범위의 Shelf 인스턴스가 아닙니다", "unemitted")):
            with self.subTest(said):
                res = self.run_log(items)
                d = res["errors"][0]
                self.assertEqual((res["exit"], d["code"], d["location"]["line"], d["params"]["why"]), (2, STOP, line, why))
                self.assertIn("이 기능이 받지 않는 사건 뒤의 출력 " if why == "unreceived" else "이 기능의 emitted 에 없는 출력 ", d["message"])
                self.assertIn(said, d["message"])
                for word in ("handled by", "넘긴", "넘겨받은"):
                    self.assertNotIn(word, d["message"])

    def test_a_deadline_reads_the_number_but_does_not_start(self):
        """L1 은 'within 5 seconds of SoldOut(order): order.shelf.free equals 0' 이다."""
        go = TAKEN[:2] + SOLD + [AWAY]
        self.same((("기한 앞에 풀림", go + [FREED, "+20 in:Buy@o3", "out:SoldOut@o3"], (1, [LATE])), ("기한 뒤에 풀림", go + ["+20 " + FREED, "in:Buy@o3", "out:SoldOut@o3"], (0, [])),
                   ("그 구간의 SoldOut 은 기점이 아님", [AWAY, "out:SoldOut@o1", "+20 in:Buy@o3", "out:SoldOut@o3"], (0, []))))

    def test_only_after_counts_it_and_count_of_does_not(self):
        """after_over 의 A1 은 'Cooled: only after SwitchOver'이고, count_over 의 표는 count of SwitchOver 를 읽는다. 넘긴 걸음은 없다."""
        for feature, text, found in (("after_over.goethe", "in:StopEngine out:SwitchOver in:Cooled out:StopEngine", []),
                                     ("after_over.goethe", "in:StopEngine out:SwitchOver@o2 in:Cooled out:StopEngine", [BROKEN, UNEXPECTED]),
                                     ("count_over.goethe", "in:StopEngine out:SwitchOver in:Cooled out:StopEngine", []),
                                     ("count_over.goethe", "in:StopEngine out:SwitchOver in:Cooled", [MISSING])):
            with self.subTest(feature=feature, text=text):
                c = folder(self, "outage").write("x.jsonl", plain_log(GO + text))
                self.assertEqual([x for x in codes(c.run("monitor", feature, c.path("x.jsonl"))) if x in TOLD], found)

    def test_an_output_owed_by_an_earlier_step_is_told_as_before(self):
        """앞의 걸음에서 빠졌다고 알린 Held 가 이 구간에 나오면 전처럼 알리고, 효과는 두 번 셈하지 않는다(그러면 -1 이 되어 멈춘다)."""
        late = ["in:Buy@o1", AWAY, HELD]
        self.same((("늦은 출력", late + SOLD, (1, WRONG[::-1])), ("늦은 출력과 풀림", late + [FREED] + GETS, (1, WRONG[::-1]))))
        self.assertEqual(self.run_log(late + [FREED])["skipped"], [{"kind": "unemitted", "outputs": 1}])        # Freed 는 emitted 에 없다(C-99, 결정 473. 예전에는 unreceived)

    def test_the_steps_beyond_the_bound(self):
        for title, items, n in (("안", TAKEN[:2] + [AWAY, FREED], 0), ("너머", TAKEN[:2] + [AWAY, topped(2)], 1), ("사이에만", TAKEN[:2] + [AWAY, topped(2), HELD], 0)):
            with self.subTest(title):
                self.assertEqual(self.run_log(items, "buy_yard.goethe", "bound.world")["beyond_bound"], n)

    def test_the_words(self):
        """견주지 않은 출력이 없으면 줄도 키도 없다. 두 까닭은 줄이 다르다."""
        handed = "견주지 않음: handled by 칸에 닿은 걸음은 이 진술이 구현의 동작을 정하지 않습니다(걸음 1개, 견주지 않은 출력 1개)"
        away = "견주지 않음: 이 기능이 받지 않는 사건 뒤의 출력은 이 진술이 정하지 않습니다(사건 1개, 견주지 않은 출력 2개)"
        both = [HELD, FREED, HELD, FREED]       # Held 는 emitted 에 있고 Freed 는 없다. 없는 것은 C-99 부터 셋째 줄이 센다(결정 473)
        others = "견주지 않음: 이 기능의 emitted 에 없는 사건은 다른 기능의 출력으로 봅니다(견주지 않은 출력 {}개)"
        wait = ["+9 in:Cancel@o3"]           # L2 가 판정되는 때
        for items, said, unsaid in ((TAKEN[:2] + [AWAY] + wait, ["위반 없음. 동작이 진술과 일치하고"], ["견주지 않음"]),
                                    (TAKEN[:2] + [AWAY] + both + wait, [away, others.format(2), "위반 없음. 견준 걸음의 동작이 진술과 일치하고"], [handed]),
                                    (TAKEN[:2] + [AWAY, FREED, "out:Other@o1"] + wait, [others.format(2), "위반 없음. 견준 걸음의 동작이 진술과 일치하고"], [handed, away]),
                                    (TAKEN + both[:2] + [AWAY] + both + wait, [handed, away, others.format(3)], [])):
            with self.subTest(said):
                res = self.run_log(items)
                shown = cli.render(res)
                self.assertEqual((res["exit"], "skipped" in res), (0, "견주지 않음" in shown))
                self.assertTrue(all(s in shown for s in said) and not any(s in shown for s in unsaid), shown)

    def test_the_audit_judges_the_log_again(self):
        for more, exit in ((GETS, 0), (SOLD, 1)):
            with self.subTest(exit):
                c = folder(self, "yard", "c95").write("x.jsonl", timed_log(TAKEN[:2] + [AWAY, FREED] + more + ["+9 in:Cancel@o3"]))
                self.assertEqual(c.check("buy_yard.goethe", "--world", "one.world")["exit"], 0)
                self.assertEqual(c.run("monitor", "buy_yard.goethe", c.path("x.jsonl"), "--world", "one.world")["exit"], exit)
                self.assertEqual(VIOLATED in codes(c.run("audit", "buy_yard.goethe", "--world", "one.world")), bool(exit))


if __name__ == "__main__":
    unittest.main()
