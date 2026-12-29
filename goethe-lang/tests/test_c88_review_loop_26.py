# -*- coding: utf-8 -*-
"""C-88 의 시험 가운데 평가 반복 26바퀴의 오류 다섯(결정 456). monitored 를 지우는 자리와, 미달과 test 가 적는 까닭이 사실과 맞는 것.

  cd goethe-lang
  python3 -m unittest tests.test_c88_review_loop_26

출력째로 지키는 것은 적합성 사례 c88-audit-* 와 c88-test-*, c88-requires-* 이고, 여기서는 이웃한 꼴들과 장부를 본다.
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import read        # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c63_review_fixes import FIX
from tests.test_c85_review_loop_25 import LEDGER
from tests.test_c86_uncompared_rest import CODE, UNHELD, Rest

WHENEVER, EVERY = "이 범위에서는 whenever 의 조건이 참인 때가 없었습니다", "이 범위에는 for every 로 볼 것이 없었습니다"
SAW = "test 의 무작위 실행은 이 문장이 성립하지 않는 상태에 닿습니다"


class Logs(Rest):
    """세 기능의 기한 W1, W2 와 로그들. mon 의 로그는 W1 을 견주고 tue 의 로그는 견주지 않는다(run, one). a 는 W1 의 위반이고 b 는 견주지 않는다(late)."""

    HOME, FOLDER = os.path.join(FIX, "c88"), "logs"
    SEEN, IDLE = os.path.join("mon", "log.jsonl"), os.path.join("tue", "log.jsonl")

    def put(self, name, source):
        """로그 source 의 글을 name 에 둔다."""
        os.makedirs(os.path.dirname(self.c.path(name)), exist_ok=True)
        self.c.write(name, read(self.source(source)))
        return name

    def monitor(self, feature, name, source):
        res = self.go("monitor", feature, self.put(name, source))
        return res["exit"], (res["evidence"] or {"statements": []})["statements"]

    def ledger(self):
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            return json.load(fh)["JobRun"]

    def kept(self):
        """장부에 monitored 가 남은 문장들."""
        return sorted(sid for sid, got in self.ledger()["items"].items() if "monitored" in got)

    def w1(self, feature):
        """감사가 W1 을 두고 하는 말 (상태, 미달의 글)."""
        row = next(r for r in self.go("audit", feature)["rows"] if r["statement"] == "W1")
        return row["status"], (row["diagnostic"] or {"message": ""})["message"]


class SameNameTest(Logs):
    """오류 1: monitored 는 같은 로그가 남긴 것만 지운다. 로그는 경로로 가른다."""

    def test_another_folder(self):
        self.go("check", "run.goethe")
        self.assertEqual(self.monitor("run.goethe", "mon/log.jsonl", self.SEEN), (0, ["W1", "W2"]))
        self.assertEqual(self.w1("run.goethe")[0], "met")
        self.assertEqual(self.monitor("run.goethe", "tue/log.jsonl", self.IDLE), (0, ["W2"]))
        self.assertEqual((self.kept(), self.w1("run.goethe")[0]), (["W1", "W2"], "met"))

    def test_as_other_names(self):
        """이름이 다르면 전과 같다."""
        self.monitor("run.goethe", "a.jsonl", self.SEEN)
        self.monitor("run.goethe", "b.jsonl", self.IDLE)
        self.assertEqual((self.kept(), self.w1("run.goethe")[0]), (["W1", "W2"], "met"))

    def test_the_same_path(self):
        """같은 경로의 로그가 바뀌었으면 지운다."""
        self.monitor("run.goethe", "log.jsonl", self.SEEN)
        self.monitor("run.goethe", "log.jsonl", self.IDLE)
        self.assertEqual((self.kept(), self.w1("run.goethe")[0]), (["W2"], "unmet"))

    def test_the_audit_decides(self):
        """이름이 같은 로그가 둘이라 지우지 않은 증거도, 어느 로그도 견주지 않으면 충족이 되지 않는다."""
        self.monitor("run.goethe", "mon/log.jsonl", self.SEEN)
        self.monitor("run.goethe", "tue/log.jsonl", self.IDLE)
        self.monitor("run.goethe", "mon/log.jsonl", self.IDLE)
        self.assertEqual(self.kept(), ["W1", "W2"])
        code, rows, voids = self.audit("run.goethe")
        self.assertEqual((code, rows["W1"][0], voids), (1, "unmet", ["다시 대조했더니 한 번도 견주지 않는 문장입니다 (W1)"]))


class NothingLeftTest(Logs):
    """오류 2: 로그가 시험한 문장이 하나도 없어도, 기한이 되었지만 견주지 않은 기한에 그 로그가 예전에 남긴 monitored 는 지운다(결정 452의 7).
    남는 경우는 test_c89_review_loop_27 이 본다."""

    def test_the_old_evidence(self):
        self.go("check", "one.goethe")
        self.monitor("one.goethe", "log.jsonl", self.SEEN)
        self.assertEqual(self.kept(), ["W1"])
        self.assertEqual(self.monitor("one.goethe", "log.jsonl", self.IDLE), (0, []))
        self.assertEqual(self.ledger()["items"], {"lifecycle": {"checked": "checked up to small"}, "W1": {"checked": "checked up to small"}})
        self.assertEqual(self.w1("one.goethe")[0], "unmet")

    def test_another_log(self):
        """다른 로그가 남긴 것은 이름이 같아도 달라도 그대로다."""
        for name in ("tue/log.jsonl", "other.jsonl"):
            with self.subTest(name=name):
                self.monitor("one.goethe", "log.jsonl", self.SEEN)
                before = self.ledger()
                self.monitor("one.goethe", name, self.IDLE)
                self.assertEqual((self.ledger(), self.w1("one.goethe")[0]), (before, "met"))

    def test_the_ledger_is_left_alone(self):
        """지울 것이 없으면 장부를 만들지도 고치지도 않는다. 다른 판의 진술에 대한 장부도 그대로 둔다."""
        self.monitor("one.goethe", "log.jsonl", self.IDLE)
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))
        self.monitor("one.goethe", "log.jsonl", self.SEEN)
        self.c.edit("one.goethe", "at least 1: job.state equals Done", "at least 1: job.state is one of Done")
        before = self.ledger()
        self.assertEqual(self.monitor("one.goethe", "log.jsonl", self.IDLE), (0, []))
        self.assertEqual(self.ledger(), before)

    def test_a_broken_ledger(self):
        """장부를 읽지 못하면 증거를 적는 실행과 답이 같다."""
        self.c.write(LEDGER, "{")
        self.assertEqual([self.monitor("one.goethe", "log.jsonl", x)[0] for x in (self.SEEN, self.IDLE)], [2, 2])


class ViolatedLogTest(Logs):
    """오류 3: 어느 로그에서든 견준 문장에는 견주지 않는다고 하지 않는다. 위반을 본 것도 견준 것이다."""

    def test_the_violated(self):
        self.go("check", "late.goethe")
        self.assertEqual(self.monitor("late.goethe", "a.jsonl", "a.jsonl"), (1, []))
        self.assertEqual(self.monitor("late.goethe", "b.jsonl", "b.jsonl"), (0, ["W2"]))
        self.assertEqual(self.w1("late.goethe"), ("unmet", "W1: 요구한 증거 monitored 이(가) 없습니다"))

    def test_never(self):
        """어느 로그도 견주지 않았으면 전처럼 그 까닭을 적는다."""
        self.monitor("late.goethe", "b.jsonl", "b.jsonl")
        self.assertIn("monitor 가 이 문장을 한 번도 견주지 않습니다", self.w1("late.goethe")[1])

    def test_held_in_a_violated_log(self):
        """위반이 난 로그가 견주어 성립한 다른 문장도 그렇다. 그 로그의 증거가 없는 것은 전과 같다."""
        self.put("a.jsonl", self.SEEN)
        self.c.append("a.jsonl", '{"v": 2, "seq": 4, "t": 9, "dir": "out", "event": "Sent", "args": {"job": "j1"}}\n')
        self.assertEqual(self.go("monitor", "run.goethe", "a.jsonl")["exit"], 1)
        self.monitor("run.goethe", "b.jsonl", self.IDLE)
        self.assertEqual(self.w1("run.goethe"), ("unmet", "W1: 요구한 증거 monitored 이(가) 없습니다"))

    def test_a_broken_log(self):
        """견준 뒤에 읽지 못하게 된 로그도 견준 것이다."""
        self.monitor("run.goethe", "a.jsonl", self.SEEN)
        self.c.append("a.jsonl", "{\n")
        self.monitor("run.goethe", "b.jsonl", self.IDLE)
        self.assertEqual(self.w1("run.goethe"), ("unmet", "W1: 요구한 증거 monitored 이(가) 없습니다"))

    def test_replaced(self):
        """장부에는 마지막 로그의 증거만 있다. 그 로그가 바뀌어도 다른 로그가 견주는 문장이면 견주지 않는다고 하지 않는다."""
        self.monitor("run.goethe", "a.jsonl", self.SEEN)
        self.monitor("run.goethe", "b.jsonl", self.SEEN)
        self.put("b.jsonl", self.IDLE)
        _, rows, voids = self.audit("run.goethe")
        self.assertEqual((rows["W1"], voids), (("unmet", "W1: 요구한 증거 monitored 이(가) 없습니다"), ["다시 대조한 결과가 장부와 다릅니다 (W1)"]))


    def test_the_gates_of_check_and_monitor(self):
        """check 와 monitor 가 막힌 곳이 다르면 까닭을 따로 적는다(오류 4의 형제). 탐색은 횟수를 3 에서 멈춰 세고 로그는 끝까지 센다."""
        self.run_on("run.goethe", ("(count of Ended(job)) at least 1: job.state equals Done\n      requires monitored",
                                   "(count of Begin(job)) at least 4: for every other in jobs in Waiting: other.state equals Waiting\n"
                                   "      requires checked, monitored"))
        line = '{{"v": 2, "seq": {}, "t": {}, "dir": "{}", "event": "{}", "args": {{"job": "j1"}}}}\n'
        steps = [(0, "in", "Begin"), (0, "out", "Sent"), (1, "in", "Begin"), (1, "in", "Begin"), (1, "in", "Begin"), (9, "in", "Begin")]
        self.c.write("log.jsonl", "".join(line.format(n, *step) for n, step in enumerate(steps)))
        self.assertEqual(self.go("monitor", "run.goethe", "log.jsonl")["exit"], 0)
        self.assertTrue(self.w1("run.goethe")[1].endswith(
            "check 가 이 문장을 한 번도 견주지 않습니다. 이 범위에서는 기점 사건 Sent 뒤에 whenever 의 조건이 참인 때가 없었습니다. "
            "monitor 도 견주지 않습니다. 이 로그에서는 그때 for every 로 볼 것이 없었습니다"), self.w1("run.goethe"))


class TwoReasonsTest(Rest):
    """오류 4: 요구한 증거마다 까닭이 다르면 둘 다 적는다."""

    HOME, FOLDER = os.path.join(FIX, "c88"), "boxes"

    def unmet(self, feature, sid):
        return self.audit(feature)[1][sid]

    def test_never_and_unheld(self):
        self.go("check", "fill.goethe")
        self.go("test", "fill.goethe", "--impl", "service.py")
        self.assertEqual(self.unmet("fill.goethe", "I1"), (
            "unmet", f"I1: 요구한 증거 checked, tested 이(가) 없습니다. check 가 이 문장을 한 번도 견주지 않습니다. {WHENEVER}. {SAW}"))

    def test_only_what_is_missing(self):
        """요구하지 않은 증거의 까닭은 적지 않는다."""
        for only, word, other in (("checked", "한 번도 견주지 않습니다", SAW), ("tested", "성립하지 않는 상태에 닿습니다", "견주지")):
            with self.subTest(only=only):
                self.run_on("fill.goethe", ("at least 5: box.n equals 0\n      requires checked, tested",
                                            f"at least 5: box.n equals 0\n      requires {only}"))
                self.go("test", "fill.goethe", "--impl", "service.py")
                said = self.unmet("fill.goethe", "I1")[1]
                self.assertIn(word, said)
                self.assertNotIn(other, said)


class TwoGatesTest(Rest):
    """오류 4의 형제: 두 명령이 모두 견주지 않았어도 막힌 곳이 다르면, 앞의 까닭은 뒤의 명령에 맞지 않는다."""

    HOME, FOLDER = os.path.join(FIX, "c88"), "lamps"
    CALM = (("Press | any  | Lit  |", "Press | (count of Tick(lamp)) at most 0 | Lit |"),
            ("  | 2 | Lit       | Press | any  | Dark | nothing | nothing |\n  | 3 | Dark, Lit | Tick  | ignored |\n",
             "  | 2 | Lit       | Press, Tick | any  | Dark | nothing | nothing |\n  | 3 | Dark | Tick  | ignored |\n"
             "  | 4 | Dark | Press | (count of Tick(lamp)) at least 1 | Dark | nothing | nothing |\n"),
            ("      requires tested\n", "      requires checked, tested\n"))
    SAME = ('        if event == "Press":\n            self.state[lamp] = "Lit" if self.state[lamp] == "Dark" else "Dark"\n',
            '        self.ticks = getattr(self, "ticks", 0) + (event == "Tick")\n'
            '        self.state[lamp] = "Lit" if (event, self.state[lamp], self.ticks) == ("Press", "Dark", 0) else "Dark"\n')

    def test_check_and_test(self):
        """네 번 세고 나면 켜진 등이 없다. 탐색은 whenever 에서, 무작위 실행은 그 안의 for every 에서 막힌다."""
        got = dict(self.warned(self.run_on("lamp.goethe", *self.CALM), CODE))
        self.assertEqual(got, {"I1": WHENEVER})
        res = self.run_on("lamp.goethe", *self.CALM, argv=("test", "--impl", "service.py"), files=[("service.py", *self.SAME)])
        self.assertEqual((res["exit"], dict(self.warned(res, CODE))), (0, {"I1": EVERY}))
        self.assertEqual(self.audit("lamp.goethe")[1]["I1"][1],
                         f"I1: 요구한 증거 checked, tested 이(가) 없습니다. check 가 이 문장을 한 번도 견주지 않습니다. {WHENEVER}. test 도 견주지 않습니다. {EVERY}")


class WalkReasonTest(Rest):
    """오류 5: test 가 탐색에서 견주지 않은 까닭이라고 적는 것은 탐색의 것이고 check 의 글과 같다."""

    HOME, FOLDER = os.path.join(FIX, "c88"), "lamps"

    def test_the_same_reason(self):
        self.assertEqual(self.warned(self.go("check", "lamp.goethe"), CODE), [("I1", WHENEVER)])
        self.assertEqual(self.warned(self.go("test", "lamp.goethe", "--impl", "service.py"), UNHELD), [("I1", WHENEVER)])


if __name__ == "__main__":
    unittest.main()
