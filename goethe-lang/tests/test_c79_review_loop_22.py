# -*- coding: utf-8 -*-
"""C-79 의 시험. 평가 반복 22바퀴의 오류 일곱과, 소유자가 정한 것 하나다(결정 429, 430).

  cd goethe-lang
  python3 -m unittest tests.test_c79_review_loop_22

test 는 state 줄의 필드를 모두 견준다(429). test 가 견주지 않은 필드를 장부와 audit 에도 적는다(430). 출력째로 지키는 것은 적합성 사례
c79-* 이고, 언어 안내서의 상자는 tests/language_guide.py 가 본다.
"""
import json
import os
import subprocess
import sys
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX, shell
from tests.test_c77_owner_rules import told
from tests.test_c78_review_loop_21 import C78, KIT, Sample

C79 = os.path.join(FIX, "c79")
STILL = "이 기능이 바꾸지 않는 필드는 범위의 값 그대로여야 합니다: "


class Case(Sample):
    HOME = C79
    WORLD = "small.world"

    def tried(self, name, impl, *edits, **env):
        """name 을 edits 대로 고치고 구현 impl 과 견준 (종료 코드, 출력)."""
        self.run_on(name, *edits)
        code, out, err = shell(self.c, "test", name, "--impl", impl, "--world", self.WORLD, "--walks", "10", env=env)
        return code, out + err


class StateLineTest(Case):
    """오류 1(결정 429): state 줄에 적은 필드는 어휘에 (changes) 가 없어도 범위의 값 그대로인지 견준다."""

    FOLDER = "refunds"

    def test_another_state_field(self):
        self.assertEqual(self.tried("send_refund.goethe", "service.py")[0], 0)
        code, out = self.tried("send_refund.goethe", "cancels.py")
        self.assertEqual(code, 1, out)
        self.assertIn(STILL + "Order.state {'o1': 'Paid'}", out)

    def test_a_field_not_returned(self):
        self.c.write("made.py", "import service\n\n\nclass Service(service.Service):\n    def observe(self):\n"
                                "        return {'Refund.state': self.refunds}\n")
        code, out = self.tried("send_refund.goethe", "made.py")
        self.assertEqual(code, 1, out)
        self.assertIn("Order.state None", out)

    def test_a_field_off_the_line(self):
        """줄에 적지 않은 필드는 예전처럼 보지 않는다. (changes) 가 없고 어떤 사건도 바꾸지 않으므로 견주지 않았다는 줄도 없다."""
        code, out = self.tried("send_refund.goethe", "cancels.py", ("Refund.state, Order.state", "Refund.state"))
        self.assertEqual(code, 0, out)
        self.assertNotIn("견주지 않음", out)

    def test_none_is_not_a_field(self):
        """state : none 의 none 을 필드로 읽지 않는다."""
        code, out = self.tried("send_refund.goethe", "service.py", ("Refund.state, Order.state", "none"),
                               ("| 1 | New  | Ask | any  | Done |", "| 1 | New  | Ask | any  | New  |"),
                               ("| 2 | Done | Ask | ignored |", "| 2 | Done | Ask | impossible since I1 |"),
                               ("always\n  none", "always\n  I1  for every refund in refunds: refund.state equals New\n      requires checked"))
        self.assertEqual(code, 1, out)
        self.assertNotIn("none", out)


class EveryKindTest(Case):
    """오류 1(결정 429): 목록, 다른 엔티티, 수, 예·아니오, 이름의 필드도 바르게 견준다. 바른 값은 통과하고 하나라도 다르면 불일치다."""

    FOLDER = "packs"
    IMPL = '''import service


class Service(service.Service):
    def observe(self):
        return {{**super().observe(), "{0}": {1!r}}}
'''
    WRONG = (("Pack.lines", {"p1": [["rice", 2], ["egg", 2]]}), ("Pack.lines", {"p1": [["egg", 1], ["rice", 2]]}), ("Pack.lines", {"p1": []}),
             ("Pack.shelf", {"p1": "s2"}), ("Shelf.cap", {"s1": 4}), ("Shelf.free", {"s1": "no"}), ("Good.sku", {"rice": "egg", "egg": "egg"}),
             ("Shelf.cap", {}))

    def test_a_class(self):
        self.assertEqual(self.tried("send_pack.goethe", "service.py")[0], 0)
        for key, value in self.WRONG:
            with self.subTest(key=key, value=value):
                self.c.write("made.py", self.IMPL.format(key, value))
                code, out = self.tried("send_pack.goethe", "made.py")
                self.assertEqual(code, 1, out)
                self.assertIn(STILL + key, out)

    def test_an_adapter(self):
        """어댑터의 목록은 reset 에서 받은 꼴 그대로다. 적합성 키트도 그 꼴을 본다(값은 보지 않는다)."""
        for kind, code, form in (("", 0, "통과"), ("short", 1, "통과"), ("pairs", 1, "실패"), ("text", 1, "실패"), ("gone", 1, "실패")):
            with self.subTest(kind=kind):
                got, out = self.tried("send_pack.goethe", "pack_adapter", C79_KIND=kind)
                self.assertEqual(got, code, out)
                kit = subprocess.run([sys.executable, KIT, "send_pack.goethe", "pack_adapter", "--world", self.WORLD], cwd=self.c.dir,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, C79_KIND=kind)).stdout.decode()
                self.assertIn(f"[2/6] {form}", kit)


class BlankRowTest(Case):
    """오류 2: 번호 칸이 빈 행은 읽을 때의 오류다."""

    FOLDER = "lamps"
    ROW = "|   | Press | lamp.lit equals yes | lamp.lit becomes no  | nothing |"

    def test_reactions(self):
        for row in (self.ROW, "|   | Press | ignored |", "|   | Press | handled by Other |"):
            with self.subTest(row=row):
                self.one(self.run_on("toggle.goethe", (self.ROW, row)), 2, "의 번호가 비었습니다")
        self.assertEqual(self.run_on("toggle.goethe", (self.ROW, self.ROW.replace("|   |", "| 2 |")))["exit"], 0)

    def test_lifecycle(self):
        text = read(os.path.join(C79, "ticks", "auto.goethe"))
        for n in "1234":
            with self.subTest(row=n):
                self.c.write("ticks.goethe", read(os.path.join(C79, "ticks", "ticks.goethe")))
                self.c.write("ticks.world", "world small\n  lamp l1: -\n")
                self.c.write("auto.goethe", text.replace(f"| {n} |", "|   |"))
                res = self.c.run("check", "auto.goethe", "--world", "ticks.world")
                code, got = told(res)
                self.assertEqual((code, [c for c, _ in got]), (2, ["row-form"]), got)
                self.assertEqual(res["diagnostics"][0]["location"]["section"], "lifecycle")

    def test_a_number_need_not_be_an_integer(self):
        """번호를 정수로 좁히지 않는다(소유자에게 여쭙는 것과 따로다)."""
        self.assertEqual(self.run_on("toggle.goethe", (self.ROW, self.ROW.replace("|   |", "| 1b |")))["exit"], 0)


class TimerTest(Case):
    """오류 3과 7: 타이머도 환경에 거는 약속이다. audit 이 기대는 것에 적고, monitor 는 그 절을 observes 라고 적는다."""

    FOLDER = "ticks"

    def test_audit(self):
        self.assertEqual(self.run_on("auto.goethe", argv=("audit",))["trust"]["assumptions"], ["T1"])
        both = ("assumes\n  none", "assumes\n  A1  Press: only after Tick, at most 9 in total\n      if broken: drop\n      requires monitored")
        trust = self.run_on("auto.goethe", both, argv=("audit",))["trust"]
        self.assertEqual((trust["assumptions"], trust["opaque"]), (["A1", "T1"], []))

    def test_monitor(self):
        both = ("assumes\n  none", "assumes\n  A1  Press: only after Tick, at most 9 in total\n      if broken: drop\n      requires monitored")
        press = json.dumps({"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Press", "args": {"lamp": "l1"}}) + "\n"
        self.c.write("press.jsonl", press)
        for log, want in (("early.jsonl", ("T1", "observes")), ("press.jsonl", ("A1", "assumes"))):
            with self.subTest(log=log):
                self.run_on("auto.goethe", both)
                found = self.c.run("monitor", "auto.goethe", self.c.path(log), "--world", self.WORLD)["findings"]
                at = [d["location"] for d in found if d["code"] == "assumption-broken"]
                self.assertEqual([(p["statement"], p["section"]) for p in at], [want])


class NoTableTest(Case):
    """오류 5: 표가 없는 기능의 글이 시키는 대로 적으면 읽힌다."""

    FOLDER = "ticks"

    def test_the_text(self):
        res = self.run_on("lonely.goethe")
        text = [d["message"] for d in res["diagnostics"] if d["code"] == "missing-section"]
        self.assertEqual((res["exit"], len(text)), (1, 1))
        for word in ("none 을 적지 못합니다", "'lifecycle <엔티티>.<필드>  resting: <상태>, …'", "'reactions <엔티티>'"):
            self.assertIn(word, text[0])
        self.assertNotIn("none 이라고 적어야", text[0])

    def test_what_it_asks_for(self):
        """none 은 읽지 못하고, 글이 보인 두 머리줄의 표는 절이 없다는 오류를 없앤다."""
        self.assertEqual(self.run_on("lonely.goethe", ("always\n", "lifecycle\n  none\n\nalways\n"))["exit"], 2)
        rows = "  | # | in | on | when | next | does | emits |\n  | 1 | Off, On | Press, Tick | ignored |\n"
        for table, lamp in (("lifecycle Lamp.state  resting: Off, On\n" + rows, "-"),
                            ("reactions Lamp\n  | # | on | when | does | emits |\n  | 1 | Press, Tick | ignored |\n", "state Off")):
            with self.subTest(table=table):
                res = self.run_on("lonely.goethe", ("always\n", table + "\nalways\n"), files=[("small.world", "l1: -", "l1: " + lamp)])
                self.assertNotEqual(res["exit"], 2, messages(res))
                self.assertNotIn("missing-section", [d["code"] for d in res["diagnostics"]])


class AuditUnseenTest(Case):
    """결정 430: test 가 견주지 않은 필드를 장부에 적고, audit 의 시험 증거 곁에 보인다. 판정은 바꾸지 않는다."""

    HOME, FOLDER = C78, "locker"
    LEDGER = ".goethe-evidence.json"

    def ledger(self):
        return json.loads(read(self.c.path(self.LEDGER)))

    def tested(self, *edits, impl="service.py"):
        self.assertEqual(self.run_on("watch.goethe", *edits)["exit"], 0)
        return self.c.run("test", "watch.goethe", "--impl", impl, "--walks", "5", "--world", self.WORLD)

    def audit(self):
        res = self.c.run("audit", "watch.goethe", "--world", self.WORLD)
        return res.get("unseen"), res["exit"], [(r["statement"], r["status"]) for r in res["rows"]]

    def test_the_names(self):
        self.assertEqual(self.tested()["exit"], 0)
        self.assertEqual(self.ledger()["Watch"]["tested_impl"]["unseen"], ["Desk.alarms"])
        self.assertEqual(self.audit(), (["Desk.alarms"], 1, [("lifecycle", "met")]))
        out = shell(self.c, "audit", "watch.goethe", "--world", self.WORLD)[1]
        self.assertIn("  견주지 않음: Desk.alarms 은(는) state 줄에 없고", out)

    def test_nothing_to_say(self):
        """모두 견주었거나 시험 증거가 없으면 줄도 열쇠도 없다."""
        self.assertEqual(self.audit(), (None, 1, [("lifecycle", "unmet")]))
        self.run_on("watch.goethe")
        self.assertEqual(self.audit(), (None, 1, [("lifecycle", "met")]))
        self.c.write("made.py", "import service\n\n\nclass Service(service.Service):\n    def observe(self):\n"
                                "        return {**super().observe(), 'Desk.alarms': self.alarms}\n")
        self.assertEqual(self.tested(impl="made.py")["exit"], 0)
        self.assertNotIn("unseen", self.ledger()["Watch"]["tested_impl"])
        self.assertEqual(self.audit(), (None, 1, [("lifecycle", "met")]))
        self.assertNotIn("견주지 않음", shell(self.c, "audit", "watch.goethe", "--world", self.WORLD)[1])

    def test_an_older_ledger(self):
        """그 항목이 없는 옛 장부도 읽는다. 감사는 test 를 다시 돌려 보므로 이름은 그대로 나온다."""
        self.tested()
        old = self.ledger()
        del old["Watch"]["tested_impl"]["unseen"]
        self.c.write(self.LEDGER, json.dumps(old, ensure_ascii=False))
        self.assertEqual(self.audit(), (["Desk.alarms"], 1, [("lifecycle", "met")]))

    def test_a_void_run(self):
        """구현이 바뀌어 시험 증거가 무효이면 견주지 않은 필드도 적지 않는다."""
        self.tested()
        self.c.write("service.py", read(os.path.join(C78, "locker", "service.py")) + "\n")
        self.assertEqual(self.audit()[0], None)


class GrammarTest(Case):
    """오류 4: 부록 가에 더한 두 꼴(식 뒤의 as, 괄호 없는 정의)은 검사기가 받는 그대로다."""

    FOLDER = "lamps"
    MORE = "type Won is integer KRW, between 0 and 9000 inclusive\n\ndefine price : Won\n  is {0}\n\ndefine twice{1} : yes or no\n  is {2} at most 9000\n\nevent Press(lamp)"

    def test_the_forms(self):
        for body, args, use, code in (("(3 times 100) as KRW", "", "price", 0), ("3 times 100 as KRW", "()", "price()", 0),
                                      ("300", "", "((price times 2) as pieces)", 0), ("300", "", "((price as pieces) times 2)", 0),
                                      ("300 as pieces", "", "price", 2), ("300", "", "(price as KRW as KRW)", 2), ("300", "", "(yes as KRW)", 2)):
            with self.subTest(body=body, use=use):
                res = self.run_on("toggle.goethe", ("|   |", "| 2 |"), files=[("lamps.goethe", "event Press(lamp)", self.MORE.format(body, args, use))])
                self.assertEqual(res["exit"], code, messages(res))


if __name__ == "__main__":
    unittest.main()
