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


# half_set.goethe 가 부르는 함수. 준 값을 그대로 낸다
SAME = """function Same(n: Small) : Small               uses Dial  grammar: 2
unapproved

requires
  none
gives
  n
always
  I1  result equals n
      requires checked
"""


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
        code, js, err = shell(c, *argv, "--json")
        self.assertEqual((code, err, codes(json.loads(js))), (2, "", ["log-syntax"]))
        self.assertIn(json.loads(js)["errors"][0]["message"], out)      # 두 꼴의 글이 같다(이스케이프까지)

    def test_a_lone_surrogate(self):
        self.stopped(line("\ud800", seq=2), "\\ud800")

    def test_deep_nesting(self):
        self.stopped("[" * 100000 + "\n", "너무 깊이 겹친 JSON 입니다")

    def test_too_many_digits(self):
        self.stopped(line(seq=2).replace('"t": 0', '"t": ' + HUGE), "4300자리")

    def test_the_audit_of_such_a_log(self):
        """인스턴스의 이름이 대리 문자인 출력은 진술에 없는 출력(위반)이다. monitor 가 그 로그를 장부에 적고, 다시 대조하는 audit 도 멈추지 않는다.
        그 출력은 넘기지 않은 칸(Finish) 뒤에 둔다. 넘긴 칸(Pickup) 뒤의 출력은 견주지 않는다(결정 461, C-94). 사건의 이름이 대리 문자인 출력은
        C-99 부터 위반이 아니라 주의다(emitted 에 없음, 결정 473. 예전에는 이 시험이 그것으로 보았다)."""
        steps = [("in", "Accept", "o1"), ("out", "Accepted", "o1"), ("in", "Finish", "o1"), ("out", "FoodReady", "o1"), ("out", "FoodReady", "\ud800"),
                 ("out", "\ud800", "o1"), ("in", "Pickup", "o1")]
        c = kitchen(self).write("log.jsonl", "".join(line(event, way, seq, order=o) for seq, (way, event, o) in enumerate(steps)))
        at = ("--world", "delivery.world")
        for command, want in ((("monitor", "kitchen_alert.goethe", "log.jsonl"), "unexpected-output"),
                              (("audit", "kitchen_alert.goethe"), "monitored-violated")):
            with self.subTest(command[0]):
                code, out, err = shell(c, *command, *at)
                self.assertEqual((code, err), (1, ""))
                self.assertIn("FoodReady(\\ud800)", out)
                self.assertEqual("의 출력 \\ud800 은(는) 이 기능의 emitted 에도 어휘에도 없어" in out, command[0] == "monitor")
                code, out, err = shell(c, *command, *at, "--json")
                self.assertEqual((code, err), (1, ""))
                self.assertIn(want, codes(json.loads(out)))


class DigitsTest(unittest.TestCase):
    """오류 1: 파일의 정수는 읽을 때 자릿수의 상한을 본다. 상한까지는 받는다."""

    # 폴더, 파일, 바꿀 글(@ 가 큰 수), 명령
    PLACES = [("counter", "counter.goethe", "between 0 and 5 inclusive", "between 0 and @ inclusive", "count_up_down.goethe"),
              ("counter", "counter.goethe", "between 0 and 5 inclusive", "between 0 and 5 inclusive, step @", "count_up_down.goethe"),
              ("power", "power.world", "level 80", "level @", "charge.goethe"),
              ("power", "power.world", "level 80", "level -@", "charge.goethe"),
              ("power", "charge.goethe", "battery.level more than 10 ", "battery.level more than @ ", "charge.goethe"),
              ("power", "charge.goethe", "decreases by 10 since", "decreases by @ since", "charge.goethe"),
              ("power", "charge.goethe", "I1  for every battery in batterys in Charging: battery.level less than 100",
               "I1  for every battery in batterys in Charging: battery.level less than @", "charge.goethe"),
              ("climate", "climate.world", "values Temp: ", "values Temp: @, ", "hold_temperature.goethe"),
              ("basics", "divide.goethe", "b is not 0", "b is not @", "divide.goethe"),
              ("market", "discount.goethe", " 5000 ", " @ ", "discount.goethe"),
              ("parking", "count_spaces.goethe", "E1  trace: ", "E1  trace: Enter(p1, plate: @), ", "count_spaces.goethe"),
              ("market", "discount.goethe", "| 3 | Flat ", "| @ | Flat ", "discount.goethe"),
              ("market", "discount.goethe", "rounded down to 100", "rounded down to @", "discount.goethe"),
              ("climate", "climate.world", "values Temp: ", "values Temp: -@, ", "hold_temperature.goethe"),
              ("c63/stove", "stove.world", "egg x 2", "egg x @", "cook.goethe"),
              ("c63/stove", "stove.world", "world stove_two\n", "world stove_two\n  bound Dish.time: up to @\n", "cook.goethe"),
              ("c63/timer", "take_dose.goethe", "at most 1 in total", "at most @ in total", "take_dose.goethe"),
              ("c63/timer", "take_dose.goethe", "within 1 hours", "within @ hours", "take_dose.goethe")]

    def test_every_place(self):
        for folder, name, old, new, unit in self.PLACES:
            with self.subTest(place=new):
                src = os.path.join(FIX if folder.startswith("c63/") else EXAMPLES, folder)
                c = copy(self, src, *os.listdir(src))
                text = read(c.path(name))
                self.assertIn(old, text)
                c.write(name, text.replace(old, new.replace("@", HUGE), 1))
                world = "doses.world" if folder == "c63/timer" else os.path.basename(folder) + ".world"
                code, out, err = shell(c, "check", unit, "--world", world)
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

    def test_the_numbers_of_the_command_line(self):
        """인자의 정수도 4300자리까지다. 받으면 장부에 적어 다음 명령이 장부를 읽지 못한다(독립 검토). Python 의 상한을 꺼도 같다."""
        c = example(self, "counter").write("impl.py", SERVICE % RIGHT)
        at = ("count_up_down.goethe", "--world", "counter.world")
        for argv in (("check", *at, "--max-states", HUGE), ("test", *at, "--impl", "impl.py", "--walks", "5", "--seed", HUGE)):
            for more in ((), ("--json",)):
                for env in ({}, {"PYTHONINTMAXSTRDIGITS": "0"}):
                    code, _, err = shell(c, *argv, *more, env=env)
                    self.assertEqual(code, 2)
                    self.assertIn("invalid int value", err)
                    self.assertFalse(os.path.exists(c.path(".goethe-evidence.json")))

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


# Charging 에서 받은 Tick 에 값 %s 를 실은 Charged 를 돌려주는 구현. 나머지는 그 걸음까지 바르다
BATTERY = '''def deep(n):
    x = 1
    for _ in range(n):
        x = [x]
    return x


class Service:
    def __init__(self, world):
        self.level = {k: r["level"] for k, r in world["entities"]["Battery"].items()}
        self.state = dict.fromkeys(self.level, "Idle")

    def handle(self, event, b):
        if event == "Plug" and self.state[b] == "Idle" and self.level[b] < 100:
            self.state[b] = "Charging"
        elif event == "Unplug" and self.state[b] == "Charging":
            self.state[b] = "Idle"
        elif event == "Drain" and self.state[b] == "Idle":
            self.level[b] = max(0, self.level[b] - 10)
            return [("Flat", b)] if self.level[b] == 0 else []
        elif event == "Tick" and self.state[b] == "Charging" and self.level[b] < 90:
            self.level[b] += 10
            return [("Charged", b, %s)]
        return []

    def observe(self):
        return {"Battery.state": dict(self.state), "Battery.level": dict(self.level)}
'''


class OddImplementationTest(unittest.TestCase):
    """오류 1: 구현이 찍거나 던지거나 돌려준 것이 무엇이든 test 는 멈추지 않고 판정을 낸다."""

    ODD = {"찍은 글": ({"first": r'print("a\ud800")'}, 0),
           "예외의 글": ({"first": r'raise ValueError("x\ud800")'}, 1),
           "읽을 때의 sys.exit": ({"top": r'sys.exit("bye\ud800")'}, 2),
           "사건 이름": ({"out": r'[("Inc\ud800", c)]'}, 1),
           "인스턴스": ({"out": r'[("Incremented", "\ud800")]'}, 1),
           "observe 가 돌려준 글": ({"seen": r'"\ud800"'}, 1),
           "observe 가 돌려준 목록": ({"seen": r'["\ud800"]'}, 1),
           "관찰한 값": ({"seen": r'{"Counter.state": {k: "\ud800" for k in self.v}, "Counter.value": dict(self.v)}'}, 1),
           "900겹의 값": ({"out": '[("Incremented", c, deep(900))]'}, 1),
           "900겹의 사건 목록": ({"out": "deep(900)"}, 1),
           "900겹의 관찰": ({"seen": '{"Counter.state": {k: deep(900) for k in self.v}, "Counter.value": dict(self.v)}'}, 1),
           "갈래가 둘인 순환": ({"top": "a = {}\nb = {'prev': a, 'self': None}\na.update(next=b, self=a)\nb['self'] = b",
                              "seen": '{"Counter.state": a}'}, 1),
           # 한 값을 두 자리에 담은 것은 순환이 아니다. 관찰의 남는 열쇠라 바른 구현은 그대로 통과한다
           "두 자리에 담은 한 값": ({"seen": '{"Counter.state": {k: "Active" for k in self.v}, "Counter.value": dict(self.v), '
                                         '"extra": [self.v, self.v]}'}, 0),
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

    def test_the_values_of_an_event(self):
        """값을 싣는다고 선언한 사건의 값의 열쇠와 값."""
        for name, value in (("열쇠", r'{"\ud800": 1}'), ("900겹의 값", '{"level": deep(900)}'), ("글", r'{"level": "\ud800"}')):
            with self.subTest(name):
                c = power(self).write("impl.py", BATTERY % value)
                argv = ("test", "charge.goethe", "--world", "power.world", "--impl", "impl.py", "--walks", "5")
                code, out, err = shell(c, *argv)
                self.assertEqual((code, err), (1, ""), out[-400:])
                self.assertIn("Tick(", out)
                code, out, err = shell(c, *argv, "--json")
                self.assertEqual((code, err, codes(json.loads(out))), (1, "", ["test-mismatch"]))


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

    def test_an_implementation_whose_name_is_not_utf8(self):
        """장부는 UTF-8 로 적으므로 그런 이름의 증거를 적지 못한다고 알린다."""
        if sys.platform == "darwin" or os.name == "nt":
            self.skipTest("이 파일 시스템은 UTF-8 이 아닌 이름을 받지 않는다")
        c = kitchen(self)
        odd = os.fsdecode(b"k\xff.py")
        shutil.copy(c.path("kitchen_right.py"), os.path.join(c.dir, odd))
        argv = ("test", "kitchen_alert.goethe", "--world", "delivery.world", "--impl", odd, "--walks", "20")
        code, out, err = shell(c, *argv)
        self.assertEqual((code, err), (2, ""))
        self.assertIn("파일 이름이 UTF-8 이 아니어서", out)
        code, out, err = shell(c, *argv, "--json")
        self.assertEqual((code, err, codes(json.loads(out))), (2, "", ["ledger-write"]))

    def test_render_can_be_encoded(self):
        """run() 과 render() 를 쓰는 쪽도 CLI 와 같은 글을 받는다. 앞의 것은 진단의 글, 뒤의 것은 구현이 찍은 글이다."""
        at = ("count_up_down.goethe", "--world", "counter.world")
        c = example(self, "counter").write("log.jsonl", line("\ud800"))
        c.write("impl.py", SERVICE % dict(RIGHT, first=r'print("a\ud800")'))
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import goethe; "
                "sys.stdout.buffer.write(goethe.render(goethe.run(sys.argv[2:])).encode('utf-8'))")
        for argv in (("monitor", *at, "log.jsonl"), ("test", *at, "--impl", "impl.py", "--walks", "5")):
            with self.subTest(argv[0]):
                out = shell(c, *argv)[1]
                self.assertIn("\\ud800", out)
                p = subprocess.run([sys.executable, "-B", "-c", code, conformance.PROTOTYPE, *argv], cwd=c.dir,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual((p.stdout.decode("utf-8"), p.stderr), (out, b""))

    def test_an_ascii_terminal(self):
        c = power(self)
        env = {"PYTHONIOENCODING": "ascii", "PYTHONUTF8": "0"}
        code, out, err = shell(c, "check", "charge.goethe", "--world", "power.world", env=env)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("\\u", out)
        # × (U+00D7)는 backslashreplace 가 JSON 이 아닌 \\xd7 로 적는 글자다. 그 글자가 나오는 결과도 JSON 으로 읽힌다
        c = copy(self, os.path.join(FIX, "c54", "cells"), "kiosk.goethe", "kiosk.world", "life_impossible_any.goethe")
        argv = ("check", "life_impossible_any.goethe", "--world", "kiosk.world", "--json")
        code, out, err = shell(c, *argv, env=env)
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(json.loads(out), json.loads(shell(c, *argv)[1]))
        self.assertRegex(out, r"\\u00[89a-f]")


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

    def test_a_field_the_old_world_leaves_out(self):
        """이전 진술만 바꾸는 필드는 이전 범위에 적지 않아도 된다(0). 함수를 부르거나 어휘가 달라도 새 진술이 그 값을 읽는다(독립 검토)."""
        for called, event in ((False, ""), (True, ""), (False, "event Idle(gauge)\n")):
            new, old = self.pair()      # 여기서는 새 진술이 아무 필드도 바꾸지 않고, 1행이 level(늘 0)을 읽는다
            old.edit("small.world", "gauge g1: level 0", "gauge g1:")
            new.append("dial.goethe", event)
            for c, value in ((old, "0"), (new, "gauge.level")):
                c.edit("half_set.goethe", "Shown(value: 1)", f"Shown(value: Same(n: {value}))" if called else f"Shown(value: {value})")
                if called:
                    c.write("same.goethe", SAME)
            code, out, err = shell(old, "diff", "half_set.goethe", new.path("half_set.goethe"))
            self.assertEqual((code, err), (0, ""), out)
            self.assertEqual(re.findall(r"Set\(g1, n: \d+\)", out), ["Set(g1, n: 9)"])
            self.assertIn("level 0 → 4", out)

    def another_subject(self, new, does="nothing", told="box.gauge.level", state="none"):
        """새 진술의 표를 다른 대상(Box)의 것으로 바꾼다. 어휘의 Box 와 두 사건은 부르는 쪽이 더한다."""
        text = read(new.path("half_set.goethe"))
        table = text[text.index("reactions Gauge"):text.index("always\n")]
        for a, b in ((table, "reactions Box\n  | # | on   | when | does | emits |\n"
                      f"  | 1 | Open | any  | {does} | Told(value: {told}) |\n  requires checked\n\n"),
                     ("received : Set", "received : Open"), ("emitted  : Shown", "emitted  : Told"),
                     ("state    : Gauge.level", f"state    : {state}")):
            self.assertIn(a, text)
            text = text.replace(a, b)
        new.write("half_set.goethe", text)

    BOX = "\nentity Box\n  gauge : Gauge\n  uses  : Small (changes)\n\nevent Open(box)\nevent Told(box, value: Small)\n"

    def test_another_subject_with_a_function(self):
        """함수를 부르는 두 진술은 어휘의 글이 같아도 이전 범위를 새 쪽의 어휘로 읽는다. 대상이 다르면 어휘가 바뀐 짝처럼 동작을 견주지
        못한다고 알린다. 적지 않은 필드를 0 으로 읽게 된 뒤로 KeyError 로 멈추던 것이다(PR 본문의 검토)."""
        for level in ("", " level 0"):
            for does, state in (("nothing", "none"), ("box.uses becomes 1", "Box.uses")):
                new, old = self.pair()
                for c, text in ((old, level), (new, " level 1")):
                    c.edit("small.world", "gauge g1: level 0", f"gauge g1:{text}\n  box b1: gauge g1, uses 0")
                    c.append("dial.goethe", self.BOX)
                    c.write("same.goethe", SAME)
                old.edit("half_set.goethe", "Shown(value: 1)", "Shown(value: Same(n: 1))")
                self.another_subject(new, does, "Same(n: box.gauge.level)", state)
                for c in (old, new):
                    self.assertEqual(c.check("half_set.goethe")["exit"], 0)
                res = old.run("diff", "half_set.goethe", new.path("half_set.goethe"))
                self.assertEqual((res["exit"], res["behaviour"], res["self_check"]), (0, None, []))
                self.assertIn("behaviour-uncompared", [d["code"] for d in res["diagnostics"]])

    def test_the_old_world_when_the_subject_changes(self):
        """대상이 달라 동작을 견주지 못해도 새 진술은 이전 범위에서 탐색한다. 이전 범위에 적지 않은 필드(0)는 거기서도 읽는다(둘째 독립
        검토. 범위를 읽고도 읽지 못했다고 했다). 탐색에서 난 진짜 실패는 그대로 알린다."""
        for kept, want in (("none", (0, [])), ("I1  for every gauge in gauges: gauge.level at least 1\n      requires checked",
                                               (1, ["invariant-broken"]))):
            new, old = self.pair()
            old.edit("small.world", "gauge g1: level 0", "gauge g1:\n  box b1: gauge g1")
            new.edit("small.world", "gauge g1: level 0", "gauge g1: level 1\n  box b1: gauge g1")
            for c in (old, new):
                c.append("dial.goethe", "\nentity Box\n  gauge : Gauge\n\nevent Open(box)\nevent Told(box, value: Small)\n")
            new.edit("dial.goethe", "level : Small (changes)", "level : Small")
            text = read(new.path("half_set.goethe"))
            table = text[text.index("reactions Gauge"):text.index("always\n")]
            for a, b in ((table, "reactions Box\n  | # | on   | when | does    | emits                        |\n"
                          "  | 1 | Open | any  | nothing | Told(value: box.gauge.level) |\n  requires checked\n\n"),
                         ("received : Set", "received : Open"), ("emitted  : Shown", "emitted  : Told"),
                         ("state    : Gauge.level", "state    : none"), ("always\n  none", "always\n  " + kept)):
                self.assertIn(a, text)
                text = text.replace(a, b)
            new.write("half_set.goethe", text)
            for c in (old, new):
                self.assertEqual(c.check("half_set.goethe")["exit"], 0)
            res = old.run("diff", "half_set.goethe", new.path("half_set.goethe"))
            self.assertIsNone(res["behaviour"])
            self.assertEqual((res["exit"], [d["code"] for d in res["self_check"]]), want)

    def test_a_field_only_the_new_vocabulary_has(self):
        """새 어휘가 더한 필드 ups 를 3행이 바꾼다. 관찰하는 자리가 달라 지름길을 쓰지 않는 길이다. 갈리는 시나리오는 정말 다른 걸음
        하나뿐이고 두 방향이 같다. 앞의 것은 ups 만, 뒤의 것은 함께 있는 필드 value 만 다르다."""
        kept = "counter.value decreases by 1 since guard"
        for does, trace, step in ((kept + "; counter.ups becomes 1", "Increment(c1) → Decrement(c1)", "ups 0 → 1"),
                                  ("counter.value becomes 0; counter.ups becomes 0",
                                   "Increment(c1) → Increment(c1) → Decrement(c1)", "value 2 → 0")):
            old, new = example(self, "counter"), example(self, "counter")
            new.edit("counter.goethe", "  value : Number (changes)\n", "  value : Number (changes)\n  ups : Number (changes)\n")
            new.edit("count_up_down.goethe", kept, does)
            new.edit("count_up_down.goethe", "Counter.state, Counter.value", "Counter.state, Counter.value, Counter.ups")
            for a, b in ((old, new), (new, old)):
                code, out, err = shell(a, "diff", "count_up_down.goethe", b.path("count_up_down.goethe"), "--world", "counter.world")
                self.assertEqual(err, "", out)
                self.assertEqual(re.findall(r"시나리오: (.*)", out), [trace], out)
                self.assertIn(step, out)

    def test_only_the_next_state_differs(self):
        """관찰하는 자리가 다른 두 진술도 다음 상태를 견준다. 차이는 그 걸음에서 끝나는 시나리오 하나다."""
        old, new = power(self), power(self)
        new.edit("power.goethe", "  level : Percent (changes)\n", "  level : Percent (changes)\n  ups : Percent (changes)\n")
        new.edit("charge.goethe", "Battery.state, Battery.level", "Battery.state, Battery.level, Battery.ups")
        text = read(new.path("charge.goethe"))
        row = re.search(r"  \| 6  \| Charging, Full \| Unplug .*\n", text).group()
        new.write("charge.goethe", text.replace(row, row.replace("Charging, Full", "Charging      ")
                                                + "  | 13 | Full | Unplug | any | Full | battery.ups becomes 0 | nothing |\n"))
        code, out, err = shell(old, "diff", "charge.goethe", new.path("charge.goethe"), "--world", "power.world")
        self.assertEqual(err, "", out)
        self.assertEqual(re.findall(r"시나리오: (.*)", out), ["Plug(b1) → Tick(b1) → Tick(b1) → Unplug(b1)"], out)
        self.assertRegex(out, r"이전: b1: Full → Idle.*\n\s*이후: b1: Full → Full")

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

    def test_a_subject_without_a_state(self):
        """reactions 표의 대상에는 상태가 없다. 예전에는 늘 빈 모음이라 거짓인 불변식이 통과했다."""
        c = example(self, "cafe")
        text = read(c.path("serve.goethe"))
        old = re.search(r"for every till in tills: .*", text).group()
        c.write("serve.goethe", text.replace(old, "for every till in tills in Small: till.free equals 7"))
        res = c.check("serve.goethe", "--world", "cafe.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state"]))
        self.assertIn("Till 에는 상태가 없습니다", messages(res)[0])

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
        """ignored 행을 any | nothing | nothing 으로 바꾼 것은 동작의 차이가 아니다. 행의 끝이 바뀐 것도 적지 않고 동치다."""
        c = power(self)
        text = read(c.path("charge.goethe"))
        row = "  | 12 | Full           | Tick         | ignored |\n"
        self.assertIn(row, text)
        c.write("new.goethe", text.replace(row, "  | 12 | Full | Tick | any | Full | nothing | nothing |\n"))
        for a, b in (("charge.goethe", "new.goethe"), ("new.goethe", "charge.goethe")):
            code, out, err = shell(c, "diff", a, b, "--world", "power.world")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("이 범위에서 두 진술은 같은 동작을 허용합니다", out)
            self.assertIn("동치", out.strip().split("\n")[-1])


    def test_an_impossible_row_is_not_the_same(self):
        """같은 동작으로 보는 것은 아무 일도 하지 않는 전이와 ignored 뿐이다. impossible 행에 닿은 걸음은 여전히 차이다."""
        c = power(self)
        c.write("new.goethe", read(c.path("charge.goethe")).replace("| 12 | Full           | Tick         | ignored |",
                                                                    "| 12 | Full           | Tick         | impossible since I1 |"))
        code, out, err = shell(c, "diff", "charge.goethe", "new.goethe", "--world", "power.world")
        self.assertEqual((code, err), (1, ""))
        self.assertRegex(out, r"시나리오: .*Tick\(b1\)\n\s*이전: 무시.*\n\s*이후: 일어날 수 없다고 진술한 칸")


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

    def test_the_alert_of_a_handed_cell(self):
        """넘긴 칸에 닿은 Pickup 이 가정을 깨면 경보는 내야 한다(독립 검토). test 가 그 걸음이 가정을 깬 것인지 아는 꼴(6행을
        넘긴 것)과 모르는 꼴(4행의 두 번째 Pickup) 모두에서 그렇게 적는다. C-64 부터 그 경보를 test 가
        견준다(결정 338. 시험은 test_c64_silent_lines.HandedAlertTest)."""
        wide = kitchen(self).edit("kitchen_alert.goethe", "| 6  | Placed, Cooking                                | Pickup | impossible since A1 |",
                                  "| 6  | Placed, Cooking                                | Pickup | handled by RiderFlow |")
        for c, count in ((kitchen(self), 1), (wide, 3)):
            res = self.judge(c, "kitchen_right.py")
            self.assertEqual((res["exit"], [(s["kind"], s["exhaustive"], s["alerts"]) for s in res["skipped"]]),
                             (0, [("handled", count, ["Pickup"])]))
        # 가정의 경보가 걸리지 않은 사건만 닿으면 그 줄을 적지 않는다
        c = kitchen(self).edit("kitchen_alert.goethe", "| 4  | Ready                                          | Pickup | handled by RiderFlow |",
                               "| 4  | Ready                                          | Pickup | ignored |")
        c.edit("kitchen_alert.goethe", "| 9  | Placed, Ready, OnTheWay, Delivered, Cancelled  | Finish | ignored |",
               "| 9  | Placed, Ready, OnTheWay, Delivered, Cancelled  | Finish | handled by RiderFlow |")
        res = self.judge(c, "kitchen_right.py")
        self.assertEqual([(s["kind"], "alerts" in s) for s in res["skipped"]], [("handled", False)], messages(res))

    def test_the_right_one_is_right_in_the_handed_cell(self):
        """바른 구현이 낸 그대로의 로그에서 monitor 는 가정이 깨졌다고만 하고, 빠지거나 남는 출력은 없다."""
        c = kitchen(self)
        code = ("import json; from kitchen_right import Service; s = Service({'entities': {'Order': ['o1']}}); n = 0\n"
                "for e in ('Pickup', 'Accept', 'Finish', 'Pickup', 'Pickup', 'Pickup'):\n"
                "    for way, x in [('in', e)] + [('out', y) for y, _ in s.handle(e, 'o1')]:\n"
                "        print(json.dumps({'v': 2, 'seq': n, 't': 0, 'dir': way, 'event': x, 'args': {'order': 'o1'}})); n += 1")
        log = subprocess.run([sys.executable, "-B", "-c", code], cwd=c.dir, stdout=subprocess.PIPE, check=True).stdout.decode()
        res = c.write("log.jsonl", log).run("monitor", "kitchen_alert.goethe", c.path("log.jsonl"), "--world", "delivery.world")
        self.assertEqual((res["exit"], log.count("AssumptionAlert")), (1, 3))
        self.assertFalse([m for m in messages(res) if "출력" in m])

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

    def test_a_list_that_does_not_take_that_form(self):
        """항목이 이름 하나와 수 하나가 아닌 목록에는 받지 않는 꼴을 알리지 않는다(독립 검토)."""
        for items, code, word in (("mood Calm, time 2, egg 2 3", "world-syntax", None),
                                  ("mood Calm, time 2, parts egg", "world-field", "Part 은(는) 그렇지 않습니다")):
            with self.subTest(items):
                c = copy(self, os.path.join(C63, "stove"), "stove.goethe", "stove.world", "cook.goethe")
                c.edit("stove.goethe", "  quantity : Count\n", "  quantity : Count\n  spare    : Count\n")
                res = c.edit("stove.world", "mood Calm, time 2, egg x 2, rice x 1", items).check("cook.goethe", "--world", "stove.world")
                self.assertEqual((res["exit"], codes(res)[0]), (2, code))
                self.assertNotIn("목록 parts 의", messages(res)[0])
                self.assertIn(word or "세계 파일을 해석하지 못했습니다", messages(res)[0])

    def test_an_entity_without_a_list(self):
        c = power(self).edit("power.world", "level 80", "level x 80 y")
        res = c.check("charge.goethe", "--world", "power.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["world-syntax"]))
        self.assertNotIn("목록", messages(res)[0])


class WhenSinceTest(unittest.TestCase):
    """214-4(결정 332): 표의 when 칸의 since 가 바뀐 것도 diff 가 변경으로 적는다. 종료 코드는 그대로다."""
    CELL = "battery.level more than 10 "
    # when 에서 since 를 읽는 자리는 0 일 수 있는 수로 나누는 나눗셈과 부름뿐이다(결정 397, C-72). 예전에는 뺄셈에 붙인 것으로 보았다
    TENS = "((battery.level divided by (larger of 10 and 1) rounded down to 1) since {})"
    more, eight = (TENS + " more than 1").format, (TENS + " equals 1").format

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
        for old, new, want in ((self.more("I1"), self.more("I2"), ("I1", "I2")), (self.more("I1"), self.more("I1, I2"), ("I1", "I1, I2")),
                               ("battery.level more than 10", self.more("I1"), ("(없음)", "I1"))):
            with self.subTest(old=old, new=new):
                res = self.diff(old, new)
                self.assertEqual(self.changes(res), [("lifecycle #7", "when 의 since", *want)])
                self.assertTrue(res["changed"])

    def test_not_changed(self):
        for old, new in ((self.more("I1, I2"), self.more("I2, I1")), (self.more("I1"), self.more("I1")), ("battery.level more than 10", "battery.level at least 20")):
            with self.subTest(old=old, new=new):
                res = self.diff(old, new)
                self.assertEqual((self.changes(res), res["changed"]), ([], False))

    def test_two_rows_of_a_cell_swap_their_bases(self):
        """한 칸의 두 행이 근거를 맞바꾼 것. 조건을 근거 없이 견주어 짝을 지어야 보인다."""
        c = power(self)
        text = read(c.path("charge.goethe"))
        self.assertIn("battery.level equals 10 ", text)
        for name, a, b in (("old.goethe", "I1", "I2"), ("new.goethe", "I2", "I1")):
            c.write(name, text.replace(self.CELL, self.more(a) + " ").replace("battery.level equals 10 ", self.eight(b) + " "))
        res = c.run("diff", "old.goethe", c.path("new.goethe"), "--world", "power.world")
        self.assertEqual(self.changes(res), [("lifecycle #7", "when 의 since", "I1", "I2"), ("lifecycle #8", "when 의 since", "I2", "I1")])

    def test_the_basis_of_does_changes_too(self):
        """when 의 근거와 does 의 근거가 함께 바뀌면 둘 다 그 행의 변경으로 나온다."""
        res = self.diff(self.more("I1"), self.more("I2"), ("decreases by 10 since guard", "decreases by 10 since guard, I1"))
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
        self.assertIn("다음처럼 어겨도 검사기가 알리지 않는 것이 있으므로", text)
        c = power(self)
        body = read(c.path("charge.goethe"))
        # 읽지 않는 부속 절, opaque 의 drop, 문장과 함께 적은 none 은 이제 오류다(결정 336, 361, 363, 371).
        # 다시 적은 행의 대상은 C-72(결정 396), 통째로 뺀 state 줄은 C-73(결정 400)부터 오류다
        given = re.sub(r"(?m)^(  I1  .*\n)", r"\1      given Ghost.I1\n", body)
        for new in (body.replace("  I1  ", "  Z1  ").replace("since I1", "since Z1"),
                    body.replace("Charging: battery.level less than 100", "Charging: battery.level less than 100 -- 글"),
                    given):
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
            state = r"채택\(일부 대체됨\)" if n == 327 else "채택"
            self.assertRegex(text, rf"(?m)^\| \[{n}\]\(#d{n}\) \| .+ \| {state} \| 2026-12-\d\d \|$")

    def test_pay(self):
        """결정 331의 3: Pay 는 배송비의 두 명제를 모두 든다. 수는 그대로다."""
        c = example(self, "market")
        self.assertIn("since Net.I1, Delivery.I1, Delivery.I2\n", read(c.path("pay.goethe")))
        res = c.check("pay.goethe", "--world", "market.world")
        self.assertEqual((res["exit"], errors(res)), (0, []))


if __name__ == "__main__":
    unittest.main()
