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
from tests.test_c63_review_fixes import C63, shell
from goethe_lang import syntax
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


def pairs(test, most, row="", buy="any"):
    """Ride 마다 Rode 를 하나 내보내는 진술. 두 횟수는 늘 같다. row 는 Buy 의 둘째 행이다."""
    c = ride(test, most).edit("ride_four.goethe", "  state    : Pass.used", "  state    : none")
    lines = [ln for ln in read(c.path("ride_four.goethe")).split("\n") if ln.startswith(("  | 1 ", "  | 2 ", "  | 3 "))]
    new = [f"  | 1 | Buy  | {buy} | nothing | Bought() |", "  | 2 | Ride | any | nothing | Rode() |"]
    if row:
        new.append(f"  | 3 | Buy  | {row}" + ("" if row.endswith("|") else " |"))
    c.edit("ride_four.goethe", "\n".join(lines), "\n".join(new))
    return c.edit("ride_four.goethe", "p1.used equals 1", "(count of Rode(p1)) equals 1")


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
    """17-2 의 답 (가): 가정과 타이머는 적힌 수까지 세어 판정한다. 식이 읽는 횟수는 예전대로 3 에서 멈춘다."""

    def test_a_timer_used_up(self):
        """타이머를 다 쓴 뒤의 Start 는 갇힌다. at most 3 일 때와 같은 실패다."""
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
        """max(3, n)이고, only after 뒤의 사건과 그 밖의 사건은 3 이다. 한 사건에 여럿이 걸리면 가장 큰 수다. 식이 읽는 값은 모두
        3 에서 멈춘다."""
        c = ride(self).edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: (count of Rode(pass)) at most 9\n"
                                                                 "      requires checked")
        m = model(c, "ride_four.goethe", "ride.world")
        self.assertEqual({e: m.caps[m.count_index(e, "p1")] for e in ("Ride", "Bought", "Rode")},
                         {"Ride": 4, "Bought": 3, "Rode": 3})
        st = m.initial()
        for ev in ("Buy", "Ride", "Ride", "Ride", "Ride"):
            st = m.step(st, ev, "p1").st
        self.assertEqual((st[2][m.count_index("Ride", "p1")], m.count(st, "Ride", "p1")), (4, 3))
        self.assertEqual(m.uncapped().count(st, "Ride", "p1"), 4)
        self.assertEqual(set(m.uncapped().caps), {float("inf")})
        self.assertEqual(raised_caps([{"events": ["A", "B"], "max": 4}, {"events": ["B", "C"], "max": 6},
                                      {"events": ["C"], "max": 5}, {"events": ["D"], "max": 3}]), {"A": 4, "B": 6, "C": 6})
        self.assertEqual(raised_caps([{"events": ["A"], "max": Model.MOST + 400}]), {"A": Model.MOST})

    def test_the_other_counts_still_stop_at_three(self):
        c = ride(self).edit("ride_four.goethe", "always\n  none",
                            "always\n  I1  for every pass in passs: (count of Bought(pass)) at most 5\n      requires checked")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual(res["exit"], 0)
        # 둘째 saturated 는 실제 횟수로 여섯째 Buy 에서 깨진다는 I1 의 주의다(결정 334의 4, C-64)
        self.assertEqual(sorted(codes(res)), ["count-over-cap", "saturated", "saturated"])
        self.assertTrue(all("Bought" in m or "'at most 5'" in m for m in messages(res)))
        self.assertEqual([(d["params"]["id"], [x[0] for x in d["trace"]]) for d in res["diagnostics"]
                          if d["params"].get("form") == "invariant"], [("I1", ["Buy"] * 6)])

    def test_what_an_expression_reads_is_as_before(self):
        """제약하는 사건도 식의 count of 로는 3 에서 멈춰 읽는다. 그래서 늘 같은 두 횟수를 견준 참인 불변식은 n 이 커져도 통과하고,
        3 을 넘는 비교의 주의와 포화의 주의는 예전처럼 나온다(C-63 의 독립 검토. 한쪽만 n 까지 읽으면 여기서 깨졌다)."""
        for most in (3, 4, 9):
            with self.subTest(most=most):
                c = pairs(self, most, "")
                c.edit("ride_four.goethe", "always\n  none", """always
  I1  for every pass in passs: (count of Ride(pass)) equals (count of Rode(pass))
      requires checked""")
                res = check(c, "ride_four.goethe", "ride.world")
                self.assertEqual((res["exit"], wrong(res)), (0, []), messages(res))
                self.assertEqual(c.run("questions", "ride_four.goethe", "--world", "ride.world")["exit"], 0)
        c = ride(self).edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: "
                            "(count of Ride(pass)) at most 4\n      requires checked")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], sorted(codes(res))), (0, ["count-over-cap", "saturated", "saturated"]))
        # 더 세는 사건의 포화의 글은 더 세지 않았다고 적지 않는다
        notes = {d["message"].split()[1]: d["message"] for d in res["diagnostics"] if d["code"] == "saturated"}
        self.assertIn("더 세지 않았습니다", notes["Bought"])
        self.assertNotIn("더 세지 않았습니다", notes["Ride"])
        self.assertIn("4 까지 세어 판정하지만, 식이 읽는 횟수는 3 에서 멈추므로", notes["Ride"])

    def test_a_row_that_cannot_be_reached(self):
        """두 횟수가 늘 같으면 '같지 않음' 행은 닿을 수 없다. 공허함도 impossible 도 n 이 작을 때와 같게 판정한다."""
        same = "(count of Ride(pass)) equals (count of Rode(pass))"
        for most in (3, 9):
            for row, found in ((f"not ({same}) | nothing | Bought(), Alarm()", ["vacuous"]),
                               ("impossible since A1 |", [])):
                with self.subTest(most=most, row=row):
                    c = pairs(self, most, row, same)
                    self.assertEqual(wrong(check(c, "ride_four.goethe", "ride.world")), found)

    def test_a_count_added_up(self):
        """표가 횟수를 값으로 읽어 필드에 쌓으면 멈춘 수(0+1+2+3+3)를 더한다. 실제 합 10 은 I1 을 깨지만 check 는 주의만 달고
        통과한다(결정 334 의 이유가 적은 대가). 예시의 걸음은 실제 횟수로 센다."""
        c = pairs(self, 5).edit("ride_four.goethe", "  state    : none", "  state    : Pass.used")
        c.edit("ride_four.goethe", "| Ride | any | nothing |",
               "| Ride | any | pass.used increases by ((count of Ride(pass)) as times) since A1 |")
        c.edit("ride.goethe", "between 0 and 9 inclusive", "between 0 and 40 inclusive")
        c.edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: pass.used at most 9\n      requires checked")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], wrong(res)), (0, []), messages(res))
        self.assertIn("count-over-cap", codes(res))
        text = read(c.path("ride_four.goethe"))
        c.write("ride_four.goethe", text[:text.index("examples")] + "examples\n  E1  trace: Buy(p1), Ride(p1), Ride(p1), Ride(p1), "
                "Ride(p1), Ride(p1)\n      expect: p1.used equals 10\n")
        self.assertEqual(check(c, "ride_four.goethe", "ride.world")["exit"], 0)

    def test_a_count_compared_and_added_up(self):
        """횟수를 when 칸의 비교로만 읽어도, 고른 행이 필드에 쌓으면 같다(결정 334 의 대가). 실제로는 3+1+1+1+3+3=12 라 I1 이 깨진다."""
        c = pairs(self, 6).edit("ride_four.goethe", "  state    : none", "  state    : Pass.used")
        few = "((count of Ride(pass)) less than 4) and (pass.used is not 0)"
        row = "  | 2 | Ride | any | nothing | Rode() |\n"
        c.edit("ride_four.goethe", row, f"  | 2 | Ride | not ({few}) | pass.used increases by 3 since I1 | Rode() |\n"
               f"  | 3 | Ride | {few} | pass.used increases by 1 since I1 | Rode() |\n")
        c.edit("ride.goethe", "between 0 and 9 inclusive", "between 0 and 40 inclusive")
        c.edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: pass.used at most 9\n      requires checked")
        text = read(c.path("ride_four.goethe"))
        c.write("ride_four.goethe", text[:text.index("examples")] + "examples\n  E1  trace: Buy(p1), Ride(p1), Ride(p1), Ride(p1), "
                "Ride(p1), Ride(p1), Ride(p1)\n      expect: p1.used equals 12\n")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], wrong(res)), (0, []), messages(res))
        self.assertIn("count-over-cap", codes(res))

    def test_a_count_only_an_invariant_reads(self):
        """표가 횟수를 읽지 않아도 같다. 네 번째 Ride 부터 I1 이 깨지지만 멈춘 수 3 으로는 성립한다. 예전에는 n 번을 넘어 온 사건이
        used 를 9 위로 올려 위반을 알렸다."""
        c = pairs(self, 6).edit("ride_four.goethe", "  state    : none", "  state    : Pass.used")
        c.edit("ride_four.goethe", "| Ride | any | nothing |", "| Ride | any | pass.used increases by 1 since A1 |")
        c.edit("ride_four.goethe", "always\n  none", "always\n  I1  for every pass in passs: ((count of Ride(pass)) less than 4) and "
               "(pass.used at most 9)\n      requires checked")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], wrong(res)), (0, []), messages(res))
        self.assertIn("count-over-cap", codes(res))

    def test_a_count_added_up_over_the_bound(self):
        """필드의 한계도 같다. 멈춘 수의 합 9 는 한계 0~9 안이고 실제 합 10 은 밖이다. 실제 횟수로 다시 걸은 주의가 그 값을 알린다."""
        c = pairs(self, 5).edit("ride_four.goethe", "  state    : none", "  state    : Pass.used")
        c.edit("ride_four.goethe", "| Ride | any | nothing |",
               "| Ride | any | pass.used increases by ((count of Ride(pass)) as times) since A1 |")
        res = check(c, "ride_four.goethe", "ride.world")
        self.assertEqual((res["exit"], wrong(res)), (0, []), messages(res))
        self.assertIn("used 의 값 10 이(가) Uses 의 한계 0~9 밖입니다", "\n".join(messages(res)))

    def test_a_statement_without_drop(self):
        """diff 는 가정을 깨는 사건도 넣는다. drop 이 없으면 그 사건도 세므로 실제 횟수는 n 을 넘는다. 넘은 뒤에만 갈리는 두 조건을
        견주면 예전처럼 주의가 나온다."""
        c = ring(self)
        os.mkdir(c.path("new"))
        for n in ("bell.goethe", "bell.world"):
            c.write(os.path.join("new", n), read(c.path(n)))
        text = read(c.path("ring_once.goethe"))
        for name, most in (("ring_once.goethe", 4), (os.path.join("new", "ring_once.goethe"), 5)):
            c.write(name, text.replace("(count of Alarm(unit)) equals 0", f"(count of Ping(unit)) less than {most}")
                    .replace("(count of Alarm(unit)) is not 0", f"(count of Ping(unit)) at least {most}")
                    .replace("at most 2 in total", "at most 4 in total"))
        res = c.run("diff", c.path("ring_once.goethe"), c.path(os.path.join("new", "ring_once.goethe")), "--world",
                    c.path("bell.world"))
        self.assertIn("count-over-cap", codes(res))

    def test_a_removed_statement_is_no_change_of_values(self):
        """두 진술의 가정의 수가 달라도 같은 횟수를 같은 값으로 읽는다. 없는 차이를 적지 않는다."""
        c = ring(self).edit("bell.goethe", "event First(unit)", "event First(unit, n: N)")
        text = read(c.path("ring_once.goethe"))
        rows = [ln for ln in text.split("\n") if ln.startswith(("  | 1 ", "  | 2 "))]
        text = text.replace("\n".join(rows), "  | 1 | Ping  | any | nothing | First(n: 0) |")
        text = text.replace("First, Again", "First").replace("u1.a equals 1", "(count of First(u1)) equals 1")
        a1 = "  A1  Ping: only after Open, at most 2 in total\n      if broken: emit Alarm\n      requires monitored"
        self.assertEqual(text.count(a1), 1)
        a2 = a1.replace("A1", "A2").replace("at most 2", "at most 9")
        os.mkdir(c.path("new"))
        for n in ("bell.goethe", "bell.world"):
            c.write(os.path.join("new", n), read(c.path(n)))
        new = os.path.join("new", "ring_once.goethe")
        c.write("ring_once.goethe", text.replace(a1, a1.replace("at most 2", "at most 20") + "\n" + a2))
        c.write(new, text.replace(a1, a2))
        res = c.run("diff", c.path("ring_once.goethe"), c.path(new), "--world", c.path("bell.world"))
        self.assertEqual(res["behaviour"], [], messages(res))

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
        # 끝까지 지키지 못한 문장이 있으니 모든 상태에서 성립한다고 적지 않는다(적합성 c63-check-assumption-over-cap)
        shown = {n: shell(lend(self, n), "check", "use_unit.goethe", "--world", "lend.world")[1] for n in (3, Model.MOST + 1)}
        self.assertIn("모두 확인했습니다", shown[3])
        self.assertIn("까지만 확인했습니다", shown[Model.MOST + 1])
        self.assertNotIn("모든 상태에서 성립합니다", shown[Model.MOST + 1])
        res = check(ride(self, 500), "ride_four.goethe", "ride.world")
        d = [x for x in res["diagnostics"] if x["code"] == "assumption-over-cap"][0]
        self.assertEqual((d["location"]["section"], d["location"]["statement"], d["location"]["line"]), ("assumes", "A1", 5))
        self.assertIn("가정 A1 ", d["message"])

    def test_the_commands_that_need_a_checked_statement(self):
        """상한을 넘는 것 말고는 틀린 데가 없는 진술. 예전에는 questions 가 0 이었다."""
        c = pairs(self, Model.MOST + 1)
        self.assertEqual(wrong(check(c, "ride_four.goethe", "ride.world")), ["assumption-over-cap"])
        for argv in (("questions", "ride_four.goethe"), ("test", "ride_four.goethe", "--impl", "none.py")):
            with self.subTest(command=argv[0]):
                res = c.run(*argv, "--world", "ride.world")
                self.assertEqual(res["exit"], 1)
                self.assertEqual(wrong(res)[0], "spec-not-checked")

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
        for name in ("guide-ai.md", "guide-human.md", "cheatsheet.md"):
            with self.subTest(doc=name):
                self.assertNotIn("행이 시작될 때의 값", read(os.path.join(DOCS, name)))


if __name__ == "__main__":
    unittest.main()
