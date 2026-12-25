# -*- coding: utf-8 -*-
"""C-63 의 시험. 평가 반복 17바퀴의 반영이다(docs/reviews/2026-12-25-review-loop-17.md).

  cd goethe-lang
  python3 -m unittest tests.test_c63_review_fixes

출력째로 지키는 것은 적합성 사례 c63-* 이다. 여기서는 판정과 결과의 값, 그리고 자료의 작은 변형을 본다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes, errors, read
from tests.test_c61_review_fixes import EXAMPLES, FIX, copy, dial, messages, power

ROOT = conformance.GOETHE_LANG
DOCS = os.path.join(ROOT, "docs")
C63 = os.path.join(FIX, "c63")
GOETHE = os.path.join(conformance.PROTOTYPE, "goethe.py")
HUGE = "9" * 4301       # 정수의 자릿수의 상한(4300)을 하나 넘는다


def example(test, folder):
    src = os.path.join(EXAMPLES, folder)
    return copy(test, src, *os.listdir(src))


def kitchen(test):
    """drop 없는 가정 A1 과 그 가정을 근거로 든 impossible 행이 있는 기능, 바른 구현과 틀린 구현."""
    c = copy(test, os.path.join(C63, "kitchen"), "kitchen_alert.goethe", "kitchen_right.py", "kitchen_wrong.py")
    for n in ("delivery.goethe", "delivery.world"):
        shutil.copy(os.path.join(FIX, "c52", "delivery", n), c.dir)
    return c


def shell(c, *argv, env=None):
    """명령을 따로 띄워 (종료 코드, 표준 출력, 표준 오류의 글). 멈춤(Traceback)은 이 길에서만 그대로 보인다."""
    p = subprocess.run([sys.executable, GOETHE, *argv], cwd=c.dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=dict(os.environ, **(env or {})))
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def line(event="Increment", way="in", seq=0, **args):
    return json.dumps({"v": 2, "seq": seq, "t": 0, "dir": way, "event": event, "args": args or {"counter": "c1"}}) + "\n"


class StoppedLogTest(unittest.TestCase):
    """오류 1: 짝 없는 대리 문자, 깊은 겹침, 4300자리를 넘는 정수가 든 로그는 log-syntax(종료 코드 2)다."""

    def stopped(self, text, said):
        c = example(self, "counter").write("log.jsonl", line() + line("Incremented", "out", 1) + text)
        argv = ("monitor", "count_up_down.goethe", "log.jsonl", "--world", "counter.world")
        code, out, err = shell(c, *argv)
        self.assertEqual((code, err), (2, ""))
        self.assertIn("log.jsonl:3: ", out)
        self.assertIn(said, out)
        code, out, err = shell(c, *argv, "--json")
        self.assertEqual((code, err, codes(json.loads(out))), (2, "", ["log-syntax"]))

    def test_a_lone_surrogate(self):
        self.stopped(line("\ud800", seq=2), "\\ud800")

    def test_deep_nesting(self):
        self.stopped("[" * 100000 + "\n", "너무 깊이 겹친 JSON 입니다")

    def test_too_many_digits(self):
        self.stopped(line(seq=2).replace('"t": 0', '"t": ' + HUGE), "4300자리")

    def test_the_audit_of_such_a_log(self):
        """이름이 대리 문자인 출력은 진술에 없는 출력(위반)이다. monitor 가 그 로그를 장부에 적고, 다시 대조하는 audit 도 멈추지 않는다."""
        steps = [("in", "Accept"), ("out", "Accepted"), ("in", "Finish"), ("out", "FoodReady"), ("in", "Pickup"), ("out", "\ud800")]
        c = kitchen(self).write("log.jsonl", "".join(line(event, way, seq, order="o1") for seq, (way, event) in enumerate(steps)))
        at = ("--world", "delivery.world")
        for command, want in ((("monitor", "kitchen_alert.goethe", "log.jsonl"), "unexpected-output"),
                              (("audit", "kitchen_alert.goethe"), "monitored-violated")):
            with self.subTest(command[0]):
                code, out, err = shell(c, *command, *at)
                self.assertEqual((code, err), (1, ""))
                self.assertIn("\\ud800(o1)", out)
                code, out, err = shell(c, *command, *at, "--json")
                self.assertEqual((code, err), (1, ""))
                self.assertIn(want, codes(json.loads(out)))


class DigitsTest(unittest.TestCase):
    """오류 1: 파일의 정수는 읽을 때 자릿수의 상한을 본다. 상한까지는 받는다."""

    # 폴더, 파일, 바꿀 글(@ 가 큰 수), 명령
    PLACES = [("counter", "counter.goethe", "between 0 and 5 inclusive", "between 0 and @ inclusive", "count_up_down.goethe"),
              ("counter", "counter.goethe", "between 0 and 5 inclusive", "between 0 and 5 inclusive, step @", "count_up_down.goethe"),
              ("power", "power.world", "level 80", "level @", "charge.goethe"),
              ("power", "charge.goethe", "battery.level more than 10 ", "battery.level more than @ ", "charge.goethe"),
              ("power", "charge.goethe", "decreases by 10 since", "decreases by @ since", "charge.goethe"),
              ("power", "charge.goethe", "I1  for every battery in batterys in Charging: battery.level less than 100",
               "I1  for every battery in batterys in Charging: battery.level less than @", "charge.goethe"),
              ("climate", "climate.world", "values Temp: ", "values Temp: @, ", "hold_temperature.goethe"),
              ("basics", "divide.goethe", "b is not 0", "b is not @", "divide.goethe"),
              ("market", "discount.goethe", " 5000 ", " @ ", "discount.goethe"),
              ("parking", "count_spaces.goethe", "E1  trace: ", "E1  trace: Enter(p1, plate: @), ", "count_spaces.goethe")]

    def test_every_place(self):
        for folder, name, old, new, unit in self.PLACES:
            with self.subTest(place=new):
                c = example(self, folder)
                text = read(c.path(name))
                self.assertIn(old, text)
                c.write(name, text.replace(old, new.replace("@", HUGE), 1))
                code, out, err = shell(c, "check", unit, "--world", folder + ".world")
                self.assertEqual((code, err), (2, ""))
                self.assertIn("정수는 4300자리까지 적습니다(받은 수는 4301자리)", out)
                self.assertRegex(out, rf"오류: {re.escape(name)}:\d+: ")

    def test_up_to_the_limit(self):
        """상한만큼 긴 수는 받는다. 그 수로 셈한 값이 상한을 넘어도 글로 옮긴다."""
        big = "9" * 4300
        c = example(self, "counter")
        c.edit("counter.goethe", "between 0 and 5 inclusive", f"between 0 and {big} inclusive")
        for argv in (("check", "count_up_down.goethe"), ("questions", "count_up_down.goethe")):
            code, _, err = shell(c, *argv, "--world", "counter.world")
            self.assertIn(code, (0, 1), argv)
            self.assertEqual(err, "")
        c = example(self, "basics")
        c.edit("add.goethe", "a + b", f"(a times {big}) + (b times {big})")
        code, out, err = shell(c, "check", "add.goethe", "--world", "basics.world")
        self.assertEqual((code, err), (1, ""))

    def test_the_limit_of_python_is_put_back(self):
        if not hasattr(sys, "get_int_max_str_digits"):
            self.skipTest("이 Python 에는 정수를 글로 옮기는 자릿수의 한계가 없다")
        before = sys.get_int_max_str_digits()
        power(self).check("charge.goethe", "--world", "power.world")
        self.assertEqual(sys.get_int_max_str_digits(), before)


SERVICE = '''import sys


def deep(n):
    x = 1
    for _ in range(n):
        x = [x]
    return x


%(top)s


class Service:
    def __init__(self, world):
        self.v = {k: r["value"] for k, r in world["entities"]["Counter"].items()}

    def handle(self, event, c):
        %(first)s
        if event == "Increment":
            if self.v[c] < 5:
                self.v[c] += 1
                return %(out)s
            return [("IncrementRefused", c)]
        if self.v[c] >= 1:
            self.v[c] -= 1
            return [("Decremented", c)]
        return [("DecrementRefused", c)]

    def observe(self):
        return %(seen)s
'''
RIGHT = {"top": "", "first": "pass", "out": '[("Incremented", c)]',
         "seen": '{"Counter.state": {k: "Active" for k in self.v}, "Counter.value": dict(self.v)}'}


class OddImplementationTest(unittest.TestCase):
    """오류 1: 구현이 찍거나 던지거나 돌려준 것이 무엇이든 test 는 멈추지 않고 판정을 낸다."""

    ODD = {"찍은 글": ({"first": r'print("a\ud800")'}, 0),
           "예외의 글": ({"first": r'raise ValueError("x\ud800")'}, 1),
           "읽을 때의 sys.exit": ({"top": r'sys.exit("bye\ud800")'}, 2),
           "사건 이름": ({"out": r'[("Inc\ud800", c)]'}, 1),
           "인스턴스": ({"out": r'[("Incremented", "\ud800")]'}, 1),
           "값의 열쇠": ({"out": r'[("Incremented", c, {"\ud800": 1})]'}, 1),
           "observe 의 글": ({"seen": r'{"Counter.state": {k: "\ud800" for k in self.v}, "Counter.value": dict(self.v)}'}, 1),
           "900겹의 값": ({"out": '[("Incremented", c, deep(900))]'}, 1),
           "900겹의 사건 목록": ({"out": "deep(900)"}, 1),
           "900겹의 관찰": ({"seen": '{"Counter.state": {k: deep(900) for k in self.v}, "Counter.value": dict(self.v)}'}, 1),
           "큰 정수": ({"out": '[("Incremented", c, 10 ** 5000)]'}, 1)}

    def test_each(self):
        for name, (change, want) in self.ODD.items():
            with self.subTest(name):
                c = example(self, "counter").write("impl.py", SERVICE % dict(RIGHT, **change))
                argv = ("test", "count_up_down.goethe", "--world", "counter.world", "--impl", "impl.py", "--walks", "5")
                code, out, err = shell(c, *argv)
                self.assertEqual((code, err), (want, ""), out[-400:])
                code, out, err = shell(c, *argv, "--json")
                self.assertEqual((code, err, json.loads(out)["exit"]), (want, "", want))


class OutputTest(unittest.TestCase):
    """오류 1: 표준 출력이 옮기지 못하는 글자는 \\u 의 꼴로 적는다."""

    def test_a_name_that_is_not_utf8(self):
        if sys.platform == "darwin" or os.name == "nt":
            self.skipTest("이 파일 시스템은 UTF-8 이 아닌 이름을 받지 않는다")
        c = example(self, "counter")
        odd = os.fsdecode(b"f\xff.goethe")
        shutil.copy(c.path("count_up_down.goethe"), os.path.join(c.dir, odd))
        code, out, err = shell(c, "check", odd, "--world", os.fsdecode(b"no\xff.world"))
        self.assertEqual((code, err), (2, ""))
        self.assertIn("no\\udcff.world", out)
        code, _, err = shell(c, "check", odd, "--world", "counter.world")
        self.assertEqual((code, err), (0, ""))

    def test_an_ascii_terminal(self):
        c = power(self)
        env = {"PYTHONIOENCODING": "ascii", "PYTHONUTF8": "0"}
        code, out, err = shell(c, "check", "charge.goethe", "--world", "power.world", env=env)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("\\u", out)
        code, out, err = shell(c, "check", "charge.goethe", "--world", "power.world", "--json", env=env)
        self.assertEqual((code, err, json.loads(out)["exit"]), (0, "", 0))


class OneSidedFieldTest(unittest.TestCase):
    """오류 2: 한쪽 진술만 바꾸는 (changes) 필드는 다른 쪽에서 범위에 적힌 값으로 본다."""
    HALF = "gauge.level becomes n - 5 since guard"

    def pair(self):
        """이전 폴더와 새 폴더. 이전 진술의 1행은 아무 필드도 바꾸지 않는다."""
        old, new = dial(self, "half_set.goethe"), dial(self, "half_set.goethe")
        for c in (old, new):
            shutil.copy(c.path("dial.world"), c.path("small.world"))
        old.edit("half_set.goethe", self.HALF, "nothing")
        return old, new

    def test_only_the_step_that_differs(self):
        old, new = self.pair()
        for a, b in ((old, new), (new, old)):
            code, out, err = shell(a, "diff", "half_set.goethe", b.path("half_set.goethe"))
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(re.findall(r"Set\(g1, n: \d+\)", out), ["Set(g1, n: 9)"])
            self.assertIn("level 0 → 4", out)

    def test_an_event_more_in_the_vocabulary(self):
        """예전에는 어휘에 사건 하나를 더하면 멈추지 않는 대신, 동작이 같은 n: 0 과 n: 5 를 차이로 적고 n: 9 를 빠뜨렸다."""
        old, new = self.pair()
        new.append("dial.goethe", "event Idle(gauge)\n")
        code, out, err = shell(old, "diff", "half_set.goethe", new.path("half_set.goethe"))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(re.findall(r"Set\(g1, n: \d+\)", out), ["Set(g1, n: 9)"])

    def test_the_same_value_is_the_same(self):
        """새 진술이 필드를 처음 값 그대로 두면 동작은 같다."""
        old, new = self.pair()
        new.edit("half_set.goethe", self.HALF, "gauge.level becomes 0")
        code, out, _ = shell(old, "diff", "half_set.goethe", new.path("half_set.goethe"))
        self.assertEqual(code, 0)
        self.assertNotIn("Set(g1", out)
        self.assertIn("같은 동작을 허용합니다", out)

    def test_the_cells_of_the_two_life_statements(self):
        names = ["kiosk.goethe", "kiosk.world", "life_impossible.goethe", "life_impossible_any.goethe"]
        c = copy(self, os.path.join(FIX, "c54", "cells"), *names)
        for a, b in (names[2:], names[:1:-1]):
            code, _, err = shell(c, "diff", a, b, "--world", "kiosk.world")
            self.assertEqual((code, err), (1, ""))


class StateFilterTest(unittest.TestCase):
    """오류 3: 상태로 고른 모음의 in 뒤에는 그 대상의 상태만 적는다. 다른 열거의 값은 unknown-state(종료 코드 2)다."""

    PLACES = {"when": ("dishs in Raw) at least 4", "dishs in Calm) at least 4", "lifecycle #1"),
              "does": ("becomes (sum of part.quantity for part in parts of dishs in Raw)",
                       "becomes (sum of part.quantity for part in parts of dishs in Calm)", "lifecycle #1"),
              "emits 의 for every": ("parts of dishs in Raw: Served", "parts of dishs in Calm: Served", "lifecycle #1"),
              "emits 의 값": ("total: (sum of part.quantity for part in parts of dishs in Raw)",
                            "total: (sum of part.quantity for part in parts of dishs in Rush)", "lifecycle #1"),
              "for every": ("I1  for every dish in dishs in Done", "I1  for every dish in dishs in Calm", "I1"),
              "for some": ("(for some dish in dishs in Raw: ", "(for some dish in dishs in Calm: ", "I2"),
              "lines of 의 둘째 상태": ("parts of dishs in Raw) at most 3", "parts of dishs in Raw, Rush) at most 3", "I3"),
              "within": ("Ringed(dish): for every dish in dishs in Done", "Ringed(dish): for every dish in dishs in Rush", "L1"),
              "expect": ("expect: (for some dish in dishs in Done", "expect: (for some dish in dishs in Calm", "E1")}

    def stove(self):
        return copy(self, os.path.join(C63, "stove"), "stove.goethe", "stove.world", "cook.goethe")

    def test_every_place(self):
        self.assertEqual(self.stove().check("cook.goethe", "--world", "stove.world")["exit"], 0)
        for name, (old, new, where) in self.PLACES.items():
            with self.subTest(name):
                res = self.stove().edit("cook.goethe", old, new).check("cook.goethe", "--world", "stove.world")
                self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"]))
                word = "Rush" if "Rush" in new else "Calm"
                self.assertIn(f"{where}: 모음의 in 뒤에 적은 {word} 은(는) 상태가 아닙니다", messages(res)[0])
                self.assertIn("Dish.state 의 상태(Raw, Done)", messages(res)[0])

    def test_the_statement_that_kept_nothing(self):
        """평가의 재현. 예전에는 늘 빈 모음이라 거짓인 불변식이 통과했다."""
        c = example(self, "billing").edit("manage_plan.goethe", "accounts in Cancelled: account.auto_renew equals no",
                                          "accounts in Yearly: account.auto_renew equals yes")
        res = c.check("manage_plan.goethe", "--world", "billing.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"]))

    def test_the_other_commands(self):
        for command in ("questions", "audit", "expand"):
            c = self.stove().edit("cook.goethe", *self.PLACES["for every"][:2])
            more = () if command == "expand" else ("--world", "stove.world")
            res = c.run(command, "cook.goethe", *more)
            self.assertEqual((command, res["exit"], codes(res)[-1]), (command, 2, "unknown-state"))


class NothingAndIgnoredTest(unittest.TestCase):
    """오류 4: 아무 일도 하지 않는 전이와 ignored 는 같은 동작이다(제안 문서의 ignored 의 뜻)."""

    def test_the_questions_tell_the_two_apart(self):
        """질문의 시나리오의 끝에서 두 선택지가 적은 동작이 다르다. 하나가 '무시'면 다른 하나는 무언가를 한다."""
        for folder, name in (("parking", "count_spaces.goethe"), ("climate", "hold_temperature.goethe"),
                             ("power", "charge.goethe"), ("billing", "manage_plan.goethe")):
            code, out, err = shell(example(self, folder), "questions", name, "--world", folder + ".world")
            self.assertEqual((code, err), (0, ""))
            pairs = re.findall(r"현재 진술: (.*?)  \(lifecycle.*?\n\s*변이     : (.*?)  \(lifecycle", out)
            self.assertTrue(pairs)
            for now, other in pairs:
                with self.subTest(folder=folder, now=now, other=other):
                    self.assertNotEqual(now, other)
                    if "무시" in (now, other):
                        done = other if now == "무시" else now
                        m = re.fullmatch(r"\w+: (\w+) → (\w+), emits nothing", done)
                        self.assertFalse(m and m.group(1) == m.group(2), done)

    def test_the_two_of_the_review(self):
        out = shell(example(self, "parking"), "questions", "count_spaces.goethe", "--world", "parking.world")[1]
        self.assertRegex(out, r"시나리오 : Enter\(p1\) → Leave\(p1\).*\n.*emits Freed.*\n\s*변이     : 무시")
        out = shell(example(self, "climate"), "questions", "hold_temperature.goethe", "--world", "climate.world")[1]
        self.assertRegex(out, r"시나리오 : Reading\(h1, temp: -100\) → Reading\(h1, temp: 200\).*\n.*emits HeaterOff.*\n\s*변이     : 무시")

    def test_diff(self):
        """ignored 행을 any | nothing | nothing 으로 바꾼 것은 동작의 차이가 아니다. 행의 끝이 바뀐 것은 글의 변경으로 나온다."""
        c = power(self)
        text = read(c.path("charge.goethe"))
        row = "  | 12 | Full           | Tick         | ignored |\n"
        self.assertIn(row, text)
        c.write("new.goethe", text.replace(row, "  | 12 | Full | Tick | any | Full | nothing | nothing |\n"))
        for a, b in (("charge.goethe", "new.goethe"), ("new.goethe", "charge.goethe")):
            code, out, err = shell(c, "diff", a, b, "--world", "power.world")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("이 범위에서 두 진술은 같은 동작을 허용합니다", out)


class BrokenOnImpossibleTest(unittest.TestCase):
    """오류 5: drop 없는 가정을 깬 사건이 impossible 행에 닿은 걸음도 견준다."""

    def judge(self, c, impl):
        return c.run("test", "kitchen_alert.goethe", "--world", "delivery.world", "--impl", impl, "--walks", "200")

    def test_the_wrong_one_is_caught(self):
        res = self.judge(kitchen(self), "kitchen_wrong.py")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([list(x) for x in res["mismatch"]["trace"]], [["Pickup", "o1"]])

    def test_the_right_one_passes_and_the_rest_is_counted(self):
        res = self.judge(kitchen(self), "kitchen_right.py")
        self.assertEqual(res["exit"], 0)
        self.assertEqual([(s["kind"], s["exhaustive"]) for s in res["skipped"]], [("handled", 1)])
        self.assertGreater(res["skipped"][0]["random"], 0)

    def test_monitor_says_the_same(self):
        c = kitchen(self)
        sent = [("in", "Pickup"), ("out", "AssumptionAlert")]
        for n in (1, 2):        # 경보가 없으면 빠진 출력과 가정의 위반, 있으면 가정의 위반만. 둘 다 종료 코드 1
            c.write("log.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": 0, "dir": way, "event": e, "args": {"order": "o1"}})
                                         + "\n" for i, (way, e) in enumerate(sent[:n])))
            res = c.run("monitor", "kitchen_alert.goethe", c.path("log.jsonl"), "--world", "delivery.world")
            self.assertEqual(res["exit"], 1)
            self.assertEqual(any("출력이 없습니다: AssumptionAlert(o1)" in m for m in messages(res)), n == 1)

    def test_nothing_is_said_when_nothing_is_skipped(self):
        c = example(self, "counter").write("impl.py", SERVICE % RIGHT)
        res = c.run("test", "count_up_down.goethe", "--world", "counter.world", "--impl", "impl.py", "--walks", "20")
        self.assertEqual(res["exit"], 0)
        self.assertNotIn("skipped", res)


class TimerTextTest(unittest.TestCase):
    """오류 8: 타이머가 걸려 있으면 그 타이머가 보내는 상태가 머무는 상태가 아니라고 적는다. 판정은 그대로다."""

    def doses(self):
        return copy(self, os.path.join(C63, "timer"), "doses.goethe", "doses.world", "take_dose.goethe")

    def exits(self, c):
        res = c.check("take_dose.goethe", "--world", "doses.world")
        self.assertEqual(res["exit"], 1)
        return {d["params"].get("state"): (d["params"].get("form"), d["message"]) for d in res["diagnostics"]
                if d["code"] == "timer-exit"}

    def test_a_timer_that_leads_to_a_state_that_does_not_rest(self):
        got = self.exits(self.doses())
        self.assertEqual({s: f for s, (f, _) in got.items()}, {"Due": "not-resting", "Late": None})
        self.assertIn("상태 Due 에 타이머가 걸려 있지만, T1 이(가) 보내는 Late 은(는) 머무는 상태(resting)가 아닙니다", got["Due"][1])
        self.assertIn("타이머가 걸려 있지 않습니다", got["Late"][1])

    def test_a_timer_that_leads_to_a_resting_state(self):
        c = self.doses().edit("take_dose.goethe", "| HourPassed | any  | Late ", "| HourPassed | any  | Missed ")
        res = c.check("take_dose.goethe", "--world", "doses.world")
        self.assertNotIn("not-resting", [d["params"].get("form") for d in res["diagnostics"]])

    def test_no_timer(self):
        c = self.doses()
        text = read(c.path("take_dose.goethe"))
        c.write("take_dose.goethe", re.sub(r"(?m)^  timer T1.*\n", "", text))
        self.assertEqual({f for f, _ in self.exits(c).values()}, {None})


class WorldItemTest(unittest.TestCase):
    """오류 9: 목록 필드가 있는 인스턴스 줄을 잘못 적으면 받는 꼴을 붙인다."""

    def said(self, items):
        c = copy(self, os.path.join(C63, "stove"), "stove.goethe", "stove.world", "cook.goethe")
        c.edit("stove.world", "mood Calm, time 2, egg x 2, rice x 1", items)
        res = c.check("cook.goethe", "--world", "stove.world")
        self.assertEqual(res["exit"], 2)
        return codes(res)[0], messages(res)[0]

    def test_the_form_of_an_item(self):
        for items in ("parts egg x 2, rice x 1", "mood Calm, time 2, egg x two", "mood Calm, time 2, egg x 2 rice x 1"):
            with self.subTest(items):
                code, text = self.said(items)
                self.assertEqual(code, "world-syntax")
                self.assertIn("목록 parts 의 '<이름> x <수>'", text)
        code, text = self.said("mood Calm, time 2, parts egg, rice x 1")
        self.assertEqual(code, "world-field")
        self.assertIn("목록 parts 의 이름은 적지 않고 항목마다 '<이름> x <수>' 로 적습니다", text)

    def test_an_entity_without_a_list(self):
        c = power(self).edit("power.world", "level 80", "level x 80 y")
        res = c.check("charge.goethe", "--world", "power.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["world-syntax"]))
        self.assertNotIn("목록", messages(res)[0])


class WhenSinceTest(unittest.TestCase):
    """214-4(결정 332): 표의 when 칸의 since 가 바뀐 것도 diff 가 변경으로 적는다. 종료 코드는 그대로다."""
    CELL = "battery.level more than 10 "

    def diff(self, old, new, *more):
        c = power(self)
        text = read(c.path("charge.goethe"))
        self.assertIn(self.CELL, text)
        c.write("old.goethe", text.replace(self.CELL, old + " "))
        c.write("new.goethe", text.replace(self.CELL, new + " "))
        for a, b in more:
            c.edit("new.goethe", a, b)
        return c.run("diff", "old.goethe", c.path("new.goethe"), "--world", "power.world")

    def changes(self, res):
        self.assertEqual((res["exit"], [d for d in errors(res)]), (0, []))
        return [(d["params"]["id"], d["params"]["clause"], d["params"]["before"], d["params"]["after"])
                for d in res["diagnostics"] if d["code"] == "clause-changed"]

    def test_changed(self):
        more = "((battery.level - 10) since {}) more than 0".format
        for old, new, want in ((more("I1"), more("I2"), ("I1", "I2")), (more("I1"), more("I1, I2"), ("I1", "I1, I2")),
                               ("battery.level more than 10", more("I1"), ("(없음)", "I1"))):
            with self.subTest(old=old, new=new):
                res = self.diff(old, new)
                self.assertEqual(self.changes(res), [("lifecycle #7", "when 의 since", *want)])
                self.assertTrue(res["changed"])

    def test_not_changed(self):
        more = "((battery.level - 10) since {}) more than 0".format
        for old, new in ((more("I1, I2"), more("I2, I1")), (more("I1"), more("I1")), ("battery.level more than 10", "battery.level at least 20")):
            with self.subTest(old=old, new=new):
                res = self.diff(old, new)
                self.assertEqual((self.changes(res), res["changed"]), ([], False))

    def test_a_basis_of_the_next_cell_still_pairs(self):
        """when 의 근거만 다른 두 행은 짝이 되어, 그 행의 does 의 근거의 변경도 그 자리로 나온다."""
        more = "((battery.level - 10) since {}) more than 0".format
        res = self.diff(more("I1"), more("I2"), ("decreases by 10 since guard", "decreases by 10 since guard, I1"))
        self.assertEqual([c[1] for c in self.changes(res)], ["battery.level 의 since", "when 의 since"])


class DocsTest(unittest.TestCase):
    def test_the_guide_points_at_the_two_files(self):
        """오류 9: 지침이 어휘와 범위의 초안을 쓰라면서 두 파일의 꼴을 가리킨다. 본보기로 든 줄은 검사기가 받는다."""
        text = read(os.path.join(DOCS, "guide-ai.md"))
        draft, first = (next(s for s in text.split("\n") if s.startswith(head))
                        for head in ("| 어휘 파일, 범위 파일 |", "1. 사람의 요청과 어휘 파일"))
        for s in (draft, first):
            self.assertIn("5절", s)
            self.assertIn("언어 안내서 2장", s)
        for n in ("02-vocabulary.md", "03-world.md"):
            self.assertIn(f"`language/{n}`", draft)
            self.assertTrue(os.path.isfile(os.path.join(DOCS, "language", n)))
        self.assertIn("`dish d1: hot yes, egg x 2, rice x 1`", text)
        c = copy(self, os.path.join(C63, "stove"), "stove.goethe", "stove.world", "cook.goethe")
        c.edit("stove.goethe", "  mood  : Mood\n", "  mood  : Mood\n  hot   : yes or no\n")
        c.edit("stove.world", "mood Calm, time 2, egg x 2, rice x 1", "hot yes, egg x 2, rice x 1, mood Calm, time 2")
        c.edit("stove.world", "mood Rush, time 3", "mood Rush, time 3, hot no")
        self.assertEqual(c.check("cook.goethe", "--world", "stove.world")["exit"], 0)

    def test_the_rules_nobody_reports(self):
        """지침이 어겨도 알리지 않는다고 적은 셋이 정말 그런지 본다."""
        text = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("셋은 어겨도 검사기가 알리지 않으므로", text)
        c = power(self)
        body = read(c.path("charge.goethe"))
        assumed = "  A1  opaque: the plug is fine\n      if broken: panic now\n      requires assumed"
        for new in (body.replace("  I1  ", "  Z1  ").replace("since I1", "since Z1"),
                    body.replace("Charging: battery.level less than 100", "Charging: battery.level less than 100 -- 글"),
                    body.replace("assumes\n  none", "assumes\n" + assumed)):
            self.assertNotEqual(new, body)
            res = c.write("charge.goethe", new).check("charge.goethe", "--world", "power.world")
            self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["code"] != "saturated"]), (0, []))

    def test_the_readme_lists_every_command(self):
        text = read(os.path.join(os.path.dirname(ROOT), "README.md"))
        table = text.split("검사기의 명령은 여덟 개입니다.", 1)[1].split("\n\n")[1]
        names = re.findall(r"(?m)^\| `(\w+)` \|", table)
        self.assertEqual(names, ["check", "test", "questions", "diff", "monitor", "audit", "expand", "fmt"])

    def test_the_answers_are_recorded(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in range(325, 333):
            part = text.split(f'<a id="d{n}"></a>\n', 1)[1].split('<a id="', 1)[0]
            who = "프로젝트 세션이" if n == 332 else "사용자가 직접 정했다"
            self.assertIn(f"누가: {who}", part)
            self.assertRegex(text, rf"(?m)^\| \[{n}\]\(#d{n}\) \| .+ \| 채택 \| 2026-12-\d\d \|$")

    def test_pay(self):
        """결정 331의 3: Pay 는 배송비의 두 명제를 모두 든다. 수는 그대로다."""
        c = example(self, "market")
        self.assertIn("since Net.I1, Delivery.I1, Delivery.I2\n", read(c.path("pay.goethe")))
        res = c.check("pay.goethe", "--world", "market.world")
        self.assertEqual((res["exit"], errors(res)), (0, []))


if __name__ == "__main__":
    unittest.main()
