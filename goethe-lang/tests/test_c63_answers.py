# -*- coding: utf-8 -*-
"""C-63 의 시험. 소유자가 2026-12-25 에 답한 설계 변경 17-1 과 17-2(결정 333, 334), 새 예제 넷(결정 335)이다.

  cd goethe-lang
  python3 -m unittest tests.test_c63_answers

오류의 반영은 test_c63_review_fixes.py 에 있다. 출력째로 지키는 것은 적합성 사례 c63-* 이다.
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import errors, read
from tests.test_c61_review_fixes import DOCS, EXAMPLES, copy, messages
from tests.test_c63_review_fixes import C63
from goethe_lang import lint, syntax
from goethe_lang.model import Model, raised_caps


def ring(test):
    return copy(test, os.path.join(C63, "ring"), *(n for n in os.listdir(os.path.join(C63, "ring")) if n != "__pycache__"))


def lend(test, most=4):
    c = copy(test, os.path.join(C63, "lend"), "lend.goethe", "lend.world", "use_unit.goethe")
    return c.edit("use_unit.goethe", "at most 4 in total", f"at most {most} in total")


def ride(test, most=4, event="Ride"):
    c = copy(test, os.path.join(C63, "ride"), "ride.goethe", "ride.world", "ride_four.goethe")
    return c.edit("ride_four.goethe", "Ride: only after Bought, at most 4 in total",
                  f"{event}: only after Bought, at most {most} in total")


def check(c, name, world):
    return c.run("check", name, "--world", world)


def wrong(res):
    return [d["code"] for d in errors(res)]


def codes(res):
    return [d["code"] for d in res["diagnostics"]]


def size(res):
    return res["exploration"]["states"], res["exploration"]["edges"]


def model(c, name, world):
    return Model(*syntax.load(c.path(name), c.path(world)))


class AlertIsCountedAfterTheRowTest(unittest.TestCase):
    """17-1 의 답 (가): drop 없는 가정을 깬 걸음에서도 행의 식은 사건이 오기 전의 횟수를 읽는다. 경보는 그 뒤에 센다."""

    def ends(self, c, trace, expect):
        """예시 E1 을 바꿔 돌린 check 의 결과."""
        c.edit("ring_once.goethe", "trace: Ping(u1)\n      expect: u1.a equals 1", f"trace: {trace}\n      expect: {expect}")
        return check(c, "ring_once.goethe", "bell.world")

    def test_the_when_cell(self):
        res = check(ring(self), "ring_once.goethe", "bell.world")
        self.assertEqual((res["exit"], size(res)), (0, (58, 149)))

    def test_the_alert_counts_from_the_next_step(self):
        for trace, expect in (("Ping(u1)", "(count of Alarm(u1)) equals 1"),
                              ("Ping(u1), Ping(u1)", "(u1.a equals 2) and ((count of Alarm(u1)) equals 2)"),
                              ("Smoke(u1), Ping(u1)", "(u1.a equals 2) and ((count of Alarm(u1)) equals 2)"),
                              ("Open(u1), Ping(u1), Ping(u1), Ping(u1)", "(u1.a equals 1) and ((count of Alarm(u1)) equals 1)"),
                              ("Open(u1), Ping(u1), Ping(u1), Ping(u1), Ping(u1)", "u1.a equals 2")):
            with self.subTest(trace=trace):
                self.assertEqual(self.ends(ring(self), trace, expect)["exit"], 0)

    def test_the_does_and_emits_cells(self):
        """갱신과 내보내는 값이 읽는 횟수도 같다."""
        c = ring(self).edit("bell.goethe", "event First(unit)", "event First(unit, n: N)")
        c.edit("ring_once.goethe", "unit.a becomes 1 | First()",
               "unit.a becomes ((count of Alarm(unit)) as times) since guard | First(n: ((count of Alarm(unit)) as times) since guard)")
        self.assertEqual(self.ends(c, "Ping(u1)", "u1.a equals 0")["exit"], 0)
        c.write("log.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": 0, "dir": way, "event": event, "args": args}) + "\n"
                                     for i, (way, event, args) in enumerate((("in", "Ping", {"unit": "u1"}),
                                                                             ("out", "Alarm", {"unit": "u1"}),
                                                                             ("out", "First", {"unit": "u1", "n": 0})))))
        res = c.run("monitor", "ring_once.goethe", c.path("log.jsonl"), "--world", "bell.world")
        self.assertEqual(wrong(res), ["assumption-broken"])

    def test_a_row_that_emits_the_alert_too(self):
        """행이 같은 사건을 내보내면 둘 다 센다."""
        c = ring(self).edit("ring_once.goethe", "unit.a becomes 1 | First()", "unit.a becomes 1 | First(), Alarm()")
        self.assertEqual(self.ends(c, "Ping(u1)", "(u1.a equals 1) and ((count of Alarm(u1)) equals 2)")["exit"], 0)

    def test_a_dropped_event(self):
        """drop 이 있으면 표를 걷지 않고 경보만 센다. 예전과 같다."""
        c = ring(self).edit("ring_once.goethe", "if broken: emit Alarm", "if broken: drop, emit Alarm")
        self.assertEqual(self.ends(c, "Ping(u1)", "(u1.a equals 0) and ((count of Alarm(u1)) equals 1)")["exit"], 0)

    def test_an_impossible_row(self):
        """impossible 행에 닿으면 상태는 그대로이고 경보만 센다. 예전과 같다."""
        c = ring(self)
        text = read(c.path("ring_once.goethe"))
        rows = [ln for ln in text.split("\n") if ln.startswith(("  | 1 ", "  | 2 "))]
        c.edit("ring_once.goethe", "\n".join(rows), "  | 1 | Ping  | impossible since A1 |")
        c.edit("ring_once.goethe", "  emitted  : Alarm, First, Again", "  emitted  : Alarm")
        res = self.ends(c, "Ping(u1), Ping(u1)", "(u1.a equals 0) and ((count of Alarm(u1)) equals 2)")
        self.assertTrue(res["examples"][0]["ok"], messages(res))

    def test_the_other_commands_say_the_same(self):
        c = ring(self)
        self.assertEqual(check(c, "ring_once.goethe", "bell.world")["exit"], 0)
        argv = ("ring_once.goethe", "--world", "bell.world", "--walks", "50", "--impl")
        self.assertEqual(c.run("test", *argv, "ring_right.py")["exit"], 0)
        bad = c.run("test", *argv, "ring_wrong.py")
        self.assertEqual((bad["exit"], wrong(bad)), (1, ["test-mismatch"]))
        self.assertEqual([x[0] for x in bad["mismatch"]["trace"]], ["Ping"])
        res = c.run("monitor", "ring_once.goethe", c.path("ring.jsonl"), "--world", "bell.world")
        self.assertEqual(wrong(res), ["assumption-broken"])


class CountedToTheWrittenNumberTest(unittest.TestCase):
    """17-2 의 답 (가): 가정이나 타이머가 제약하는 사건은 적힌 수까지 센다. 그 밖의 횟수는 3 에서 멈춘다."""

    def test_a_timer_used_up(self):
        """다섯째 Start 는 갇힌다. at most 3 일 때와 같은 실패다."""
        for most, states in ((3, (13, 20)), (4, (18, 30)), (9, (43, 80))):
            with self.subTest(most=most):
                res = check(lend(self, most), "use_unit.goethe", "lend.world")
                self.assertEqual((res["exit"], size(res)), (1, states))
                self.assertEqual(wrong(res), ["timer-exit", "within"])
                trace = [d["trace"] for d in res["diagnostics"] if d["code"] == "within"][0]
                self.assertEqual([x[0] for x in trace], ["Start"] + ["Expire"] * most + ["Start"])

    def test_an_assumption_that_holds_the_row_back(self):
        res = check(ride(self), "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], size(res)), (0, (16, 28)))

    def test_one_more_reaches_the_row(self):
        res = check(ride(self, 5), "ride_four.goethe", "ride.world")
        self.assertEqual(wrong(res), ["impossible-reached"])

    def test_a_name_written_twice(self):
        """겹쳐 적은 이름은 한 번에 둘을 센다(결정 276). 합이 적힌 수에 닿을 만큼 센다."""
        for most, found in ((7, []), (8, []), (9, ["impossible-reached"])):
            with self.subTest(most=most):
                self.assertEqual(wrong(check(ride(self, most, "Ride, Ride"), "ride_four.goethe", "ride.world")), found)

    def test_which_events(self):
        """max(3, n)이고, only after 뒤의 사건과 그 밖의 사건은 3 이다. 한 사건에 여럿이 걸리면 가장 큰 수다."""
        c = ride(self).edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: (count of Rode(pass)) at most 9\n"
                                                                 "      requires checked")
        m = model(c, "ride_four.goethe", "ride.world")
        self.assertEqual({e: m.cap_of(e) for e in ("Ride", "Bought", "Rode")}, {"Ride": 4, "Bought": 3, "Rode": 3})
        self.assertEqual(set(m.uncapped().caps), {float("inf")})
        self.assertEqual(raised_caps([{"events": ["A", "B"], "max": 4}, {"events": ["B", "C"], "max": 6},
                                      {"events": ["C"], "max": 5}, {"events": ["D"], "max": 3}]), {"A": 4, "B": 6, "C": 6})

    def test_the_other_counts_still_stop_at_three(self):
        c = ride(self).edit("ride_four.goethe", "always\n  none",
                            "always\n  I1  for every pass in passs: (count of Bought(pass)) at most 5\n      requires checked")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual(res["exit"], 0)
        self.assertEqual(sorted(codes(res)), ["count-over-cap", "saturated"])
        self.assertTrue(all("Bought" in m or "'at most 5'" in m for m in messages(res)))

    def test_no_warning_for_a_count_that_does_not_stop(self):
        """탐색이 끝까지 세는 횟수의 비교에는 읽을 때의 주의도 포화의 주의도 없고, 판정은 실제 횟수의 것이다."""
        for most, limit, code in ((4, 4, 0), (4, 3, 1), (3, 3, 0), (2, 5, 0)):
            with self.subTest(most=most, limit=limit):
                c = ride(self, most).edit("ride_four.goethe", "always\n  none", f"""always
  I1  for every pass in passs: (count of Ride(pass)) at most {limit}
      requires checked
  I2  for every pass in passs: (count of Ride(pass)) equals pass.used
      requires checked""")
                res = check(c, "ride_four.goethe", "ride.world")
                self.assertEqual((res["exit"], [d["statement"] for d in (x["location"] for x in res["diagnostics"]
                                                                         if x["severity"] == "error")]),
                                 (code, ["I1"] if code else []))
                self.assertNotIn("count-over-cap", codes(res))
                self.assertFalse([m for m in messages(res) if "사건 Ride 의 횟수가" in m])

    def test_the_warning_names_the_cap_of_the_event(self):
        """표가 내보내기도 하는 사건은 가정이 묶지 못하므로 적힌 수에서 멈춘다. 주의의 수도 그 수다."""
        c = ride(self).edit("ride_four.goethe", "Bought, Rode, Alarm", "Bought, Rode, Alarm, Ride")
        c.edit("ride_four.goethe", "always\n  none",
               "always\n  I1  for every pass in passs: (count of Ride(pass)) at most 4\n      requires checked")
        vocab, feat, world = syntax.load(c.path("ride_four.goethe"), c.path("ride.world"))
        self.assertEqual((lint.event_caps(feat), lint.bounded_events(feat)), ({"Ride": 4}, {}))
        self.assertEqual([d["params"]["cap"] for d in lint.warnings(vocab, feat, world) if d["code"] == "count-over-cap"], [4])

    def test_diff_sees_the_number_change(self):
        """예전에는 4 와 5 를 같은 동작이라고 적었다."""
        c, new = ride(self), ride(self, 5)
        os.mkdir(c.path("new"))
        for n in ("ride.goethe", "ride.world"):
            c.write(os.path.join("new", n), read(c.path(n)))
        c.write(os.path.join("new", "ride_four.goethe"), read(new.path("ride_four.goethe")))
        res = c.run("diff", c.path("ride_four.goethe"), c.path(os.path.join("new", "ride_four.goethe")), "--world",
                    c.path("ride.world"))
        self.assertEqual(res["exit"], 1, messages(res))     # 5 는 impossible 행에 닿아 새 진술의 자체 검사가 실패한다
        self.assertEqual([[x[0] for x in d["trace"]] for d in res["behaviour"]], [["Buy"] + ["Ride"] * 5])

    def test_the_most_it_counts(self):
        """탐색이 셀 수 있는 수를 넘으면 닫힘 검사의 오류다. 꼭 그 수는 받는다."""
        self.assertEqual(wrong(check(lend(self, Model.MOST), "use_unit.goethe", "lend.world")), ["timer-exit", "within"])
        res = check(lend(self, Model.MOST + 1), "use_unit.goethe", "lend.world")
        self.assertEqual((res["exit"], wrong(res)[0]), (1, "assumption-over-cap"))
        self.assertIn(f"타이머 T1 의 at most {Model.MOST + 1} in total", messages(res)[0])
        self.assertEqual(res["diagnostics"][0]["location"]["section"], "observes")
        res = check(ride(self, 500), "ride_four.goethe", "ride.world")
        d = [x for x in res["diagnostics"] if x["code"] == "assumption-over-cap"][0]
        self.assertEqual((d["location"]["section"], d["location"]["statement"], d["location"]["line"]), ("assumes", "A1", 5))
        self.assertIn("가정 A1 ", d["message"])

    def test_the_commands_that_need_a_checked_statement(self):
        c = ride(self, 500)
        for argv in (("questions", "ride_four.goethe"), ("test", "ride_four.goethe", "--impl", "none.py")):
            with self.subTest(command=argv[0]):
                self.assertEqual(c.run(*argv, "--world", "ride.world")["exit"], 1)

    def test_monitor_counts_them_all(self):
        """monitor 는 처음부터 실제 횟수로 세므로 상한과 상관없이 판정한다."""
        def log(c, n):
            rows = [("in", "Buy"), ("out", "Bought")] + [x for _ in range(n) for x in (("in", "Ride"), ("out", "Rode"))]
            c.write("log.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event,
                                                     "args": {"pass": "p1"}}) + "\n" for i, (way, event) in enumerate(rows)))
            return wrong(c.run("monitor", "ride_four.goethe", c.path("log.jsonl"), "--world", "ride.world"))
        for n, found in ((120, []), (121, ["assumption-broken", "unexpected-output", "missing-output"])):
            with self.subTest(n=n):
                c = ride(self, 120).edit("ride_four.goethe", "pass.used less than 4 | pass.used increases by 1 since guard",
                                         "any                   | nothing                             ")
                c.edit("ride_four.goethe", "  | 3 | Ride | impossible since A1 |\n", "")
                self.assertEqual(log(c, n), found)


class NewExamplesTest(unittest.TestCase):
    """예제 96, 97, 99, 100. 소유자가 값을 확정한 원고의 수 그대로 통과한다."""

    def test_the_sizes(self):
        for d, f, want in (("outlet", "share_strip", (12, 48)), ("auction", "sell_lot", (41, 307)), ("dose", "take_pill", (8, 20))):
            with self.subTest(example=f):
                c = copy(self, os.path.join(EXAMPLES, d), d + ".goethe", d + ".world", f + ".goethe")
                res = check(c, f + ".goethe", d + ".world")
                self.assertEqual((res["exit"], size(res)), (0, want))
        for f in ("face_of", "half_of", "hour_of"):
            with self.subTest(example=f):
                c = copy(self, os.path.join(EXAMPLES, "clock"), *os.listdir(os.path.join(EXAMPLES, "clock")))
                res = check(c, f + ".goethe", "clock.world")
                self.assertEqual((res["exit"], res["world"]["inputs"]), (0, 24))

    def test_the_readme_lists_them(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        for d, f in (("outlet", "share_strip"), ("auction", "sell_lot"), ("dose", "take_pill"), ("clock", "hour_of")):
            base = f"docs/proposals/goethe-2-examples/{d}/"
            self.assertIn(f"check {base}{f}.goethe --world {base}{d}.world", readme)


class DocsTest(unittest.TestCase):
    def test_the_answers_are_recorded(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in (333, 334, 335):
            with self.subTest(decision=n):
                self.assertEqual(text.count(f'<a id="d{n}"></a>'), 1)
                entry = text.split(f'<a id="d{n}"></a>')[1].split("\n<a id=")[0]
                self.assertRegex(entry, r"누가: (1은 )?사용자가 직접 정했다")

    def test_the_language_guide_says_how_far_it_counts(self):
        for name in ("08-deadlines.md", "09-assumptions.md"):
            with self.subTest(chapter=name):
                text = read(os.path.join(DOCS, "language", name))
                self.assertIn(f"{Model.MOST}까지", text)
        self.assertNotIn("행이 시작될 때의 값", read(os.path.join(DOCS, "guide-ai.md")))


if __name__ == "__main__":
    unittest.main()
