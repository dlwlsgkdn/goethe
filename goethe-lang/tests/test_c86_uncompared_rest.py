# -*- coding: utf-8 -*-
"""C-86 의 시험. 견주지 않은 문장에 증거를 주지 않는 것을 기한과 test, monitor 에도 대는 것(결정 452)과, 정의가 결과 타입 밖의 열거 값을 내지 않는 것(결정 453).

  cd goethe-lang
  python3 -m unittest tests.test_c86_uncompared_rest

출력째로 지키는 것은 적합성 사례 c86-* 이고, 여기서는 이웃한 꼴들과 장부, 감사를 본다.
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c63_review_fixes import FIX
from tests.test_c85_review_loop_25 import LEDGER, Here

CODE, UNHELD = "statement-uncompared", "statement-unheld"     # 견주었지만 성립하지 않은 것은 C-87 부터 뒤엣것이다(결정 454)


class Rest(Here):
    HOME = os.path.join(FIX, "c86")

    def go(self, command, feature, *more):
        return self.c.run(command, feature, *(self.c.path(x) if x.endswith(".jsonl") else x for x in more), "--world", self.WORLD)

    def left(self, res):
        """(종료 코드, 증거를 얻은 문장들, 견주지 않았다고 알린 문장들)."""
        self.assertEqual(res["format"], 4)
        return res["exit"], (res["evidence"] or {"statements": None})["statements"], [d["location"]["statement"] for d in res["diagnostics"]
                                                                                      if d["code"] in (CODE, UNHELD)]

    def items(self, name):
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            return {sid: sorted(got) for sid, got in json.load(fh)[name]["items"].items()}

    def audit(self, feature):
        res = self.go("audit", feature)
        rows = {r["statement"]: (r["status"], (r["diagnostic"] or {"message": ""})["message"]) for r in res["rows"]}
        return res["exit"], rows, [d["params"]["reason"] for d in res["voids"]]


class DeadlineTest(Rest):
    """결정 452: 뒤의 조건을 한 번도 견주지 않은 기한에는 checked 를 남기지 않고, 그 까닭을 적는다."""

    FOLDER = "jobs"
    FIRST = "within 5 seconds of Sent(job): whenever job.hue equals Blue: job.state equals Done"

    def deadline(self, text):
        res = self.run_on("run.goethe", (self.FIRST, text))
        got = dict(self.warned(res, CODE))
        self.assertEqual("W1" in got, "W1" not in res["evidence"]["statements"])
        return res["exit"], got.get("W1")

    def test_the_gates(self):
        head = "within 5 seconds of Sent(job): "
        whenever, every = "이 범위에서는 기점 사건 Sent 뒤에 whenever 의 조건이 참인 때가 없었습니다", "이 범위에는 for every 로 볼 것이 없었습니다"
        for text, why in (
                ("whenever job.hue equals Blue: job.state equals Done", whenever),
                ("whenever job.state equals Waiting: job.hue equals Blue", whenever),       # 기점 앞의 상태에서만 참인 조건
                ("whenever job.hue equals Red: job.state is not Waiting", None),
                ("for every crate in crates: crate.held at most 1", every),
                ("whenever job.hue equals Red: for every crate in crates: crate.held at most 1", every),
                ("either (job.hue equals Blue) or (job.state is not Waiting)", None),
                ("job.state is not Waiting", None)):
            with self.subTest(text=text):
                self.assertEqual(self.deadline(head + text), (0, why))

    def test_the_shape(self):
        res = self.run_on("run.goethe")
        self.assertEqual(self.left(res), (0, ["lifecycle", "I2", "W2"], ["I1", "W1", "W3"]))
        self.assertEqual((res["exploration"]["invariants"], res["exploration"]["within"]), (2, 3))
        self.assertEqual({d["location"]["section"] for d in res["diagnostics"] if d["code"] == CODE}, {"always", "within"})

    def test_a_wider_world(self):
        """범위가 그 경우를 담으면 전과 같다. 볼 때마다 조건이 거짓이면 견주지 않은 것이고, 한 번이라도 계산하면 견준 것이다."""
        res = self.run_on("run.goethe", files=[("small.world", "  job j1: hue Red\n", "  job j1: hue Red\n  job j2: hue Blue\n  crate c1: held 1\n")])
        self.assertEqual(self.left(res), (0, ["lifecycle", "I2", "W1", "W2", "W3"], []) if res["exit"] == 0 else (1, None, []))

    def test_the_audit(self):
        self.go("check", "run.goethe")
        self.assertEqual(self.items("JobRun"), {"lifecycle": ["checked"], "I2": ["checked"], "W2": ["checked"]})
        code, rows, voids = self.audit("run.goethe")
        self.assertEqual((code, voids), (1, []))
        for sid in ("W1", "W3"):
            self.assertIn("check 가 이 문장을 한 번도 견주지 않습니다", rows[sid][1])
        self.assertNotIn("견주지", rows["W2"][1])      # 견주었고 monitor 를 돌리지 않았을 뿐이다


class AnchorTest(Rest):
    """결정 452: 기점 사건이 일어나지 않은 기한. 끊지 않은 탐색에서는 전처럼 공허함의 오류다."""

    FOLDER = "steps"

    def test_cut_by_the_bound(self):
        res = self.run_on("step.goethe")
        self.assertEqual(self.left(res), (0, ["reactions", "I1"], ["W1"]))
        self.assertEqual(self.warned(res, CODE), [("W1", "이 범위에서는 기점 사건 Far 이(가) 일어나지 않았습니다")])

    def test_reached(self):
        res = self.run_on("step.goethe", files=[("small.world", "  bound Job.n: up to 2\n", "")])
        self.assertEqual(self.left(res), (0, ["reactions", "I1", "W1"], []))

    def test_vacuous_as_before(self):
        """기점 사건이 결코 일어나지 않는 기한은 오류(1)이고, 견주지 않았다는 주의를 겹쳐 내지 않는다."""
        res = self.run_on("step.goethe", ("job.n at least 5 | nothing                            | Far()   |", "job.n at least 5 | nothing                            | nothing |"),
                          ("  emitted  : Far\n", "  emitted  : Far\n"), files=[("small.world", "  bound Job.n: up to 2\n", "")])
        self.assertNotEqual(res["exit"], 0)
        self.assertEqual(self.warned(res, CODE), [])


class FeatureTestTest(Rest):
    """결정 452: 탐색에서도 무작위 실행에서도 견주지 않은 불변식에는 test 가 tested 를 남기지 않는다."""

    FOLDER = "boxes"
    IMPL = ("--impl", "service.py")

    def test_never(self):
        self.go("check", "fill.goethe")
        self.assertEqual(self.left(self.go("test", "fill.goethe", *self.IMPL)), (0, ["reactions", "I3", "I4"], ["I1", "I2"]))
        _, rows, voids = self.audit("fill.goethe")
        self.assertEqual(voids, [])
        self.assertEqual({s: st for s, (st, _) in rows.items()}, {"reactions": "met", "I1": "unmet", "I2": "unmet", "I3": "unmet", "I4": "met"})
        self.assertIn("test 가 이 문장을 한 번도 견주지 않습니다", rows["I1"][1])

    def test_walks_reach_further(self):
        """무작위 실행에서만 견준 불변식은 성립할 때만 증거를 얻는다. 걷지 않으면 견주지 않은 것이다."""
        forms = {d["location"]["statement"]: d["params"].get("form") for d in self.go("test", "fill.goethe", *self.IMPL)["diagnostics"] if d["code"] in (CODE, UNHELD)}
        self.assertEqual(forms, {"I1": None, "I2": "walks-only"})
        self.assertEqual(self.left(self.go("test", "fill.goethe", *self.IMPL, "--walks", "0")), (0, ["reactions", "I4"], ["I1", "I2", "I3"]))

    def test_compared_as_before(self):
        res = self.run_on("fill.goethe", ("box.n equals 3: box.n equals 1", "box.n equals 1: box.n equals 1"), argv=("test", *self.IMPL))
        self.assertEqual(self.left(res), (0, ["reactions", "I1", "I3", "I4"], ["I2"]))

    def test_a_deadline_is_not_tested(self):
        """test 는 기한을 견주지 않으므로 전처럼 tested 를 남기지도, 알리지도 않는다."""
        for fn in ("jobs.goethe", "run.goethe", "service.py", "small.world"):
            self.c.write(fn, read(os.path.join(self.HOME, "jobs", fn)))
        self.assertEqual(self.left(self.go("test", "run.goethe", *self.IMPL)), (0, ["lifecycle", "I2"], ["I1"]))


class UnitTestTest(Rest):
    """결정 452: 함수와 결정표의 test."""

    FOLDER = "units"
    IMPL = ("--impl", "units.py")

    def test_units(self):
        res = self.go("test", "half.goethe", *self.IMPL)
        self.assertEqual(self.left(res), (0, ["I2", "I4"], ["I1", "I3"]))
        self.assertEqual([d["params"].get("form") for d in res["diagnostics"] if d["code"] in (CODE, UNHELD)], [None, "input-only"])
        self.assertEqual(self.left(self.go("test", "never.goethe", *self.IMPL)), (0, [], ["I1"]))

    def test_no_ledger_for_nothing(self):
        self.go("test", "never.goethe", *self.IMPL)
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))

    def test_without_the_example(self):
        text = read(self.source("half.goethe"))
        self.c.write("half.goethe", text[:text.index("\nexamples")])
        res = self.go("test", "half.goethe", *self.IMPL)
        self.assertEqual(self.left(res), (0, ["I2"], ["I1", "I3", "I4"]))
        self.assertEqual({d["params"].get("form") for d in res["diagnostics"] if d["code"] == CODE}, {None})


class MonitorTest(Rest):
    """결정 452: 기한이 되었지만 뒤의 조건을 견주지 않은 로그는 그 기한을 시험한 것이 아니다."""

    FOLDER = "jobs"

    def said(self, res):
        return {d["location"]["statement"]: d["params"].get("form") for d in res["unexercised"]}

    def test_the_log(self):
        res = self.go("monitor", "run.goethe", "late.jsonl")
        self.assertEqual((res["exit"], res["evidence"]["statements"], self.said(res)), (0, ["W2"], {"W1": "uncompared", "W3": "uncompared"}))

    def test_another_instance(self):
        """견준 인스턴스가 하나라도 있으면 시험한 것이다."""
        self.c.write("small.world", read(self.source("small.world")) + "  job j2: hue Blue\n")
        log = read(self.source("late.jsonl")).splitlines()
        more = [json.dumps(dict(json.loads(x), seq=i, args={"job": j})) for i, (x, j) in
                enumerate([(log[0], "j1"), (log[1], "j1"), (log[0], "j2"), (log[1], "j2"), (log[2], "j1"), (log[2], "j2"), (log[3], "j1")])]
        self.c.write("late.jsonl", "\n".join(more) + "\n")
        res = self.go("monitor", "run.goethe", "late.jsonl")
        self.assertEqual((res["exit"], res["evidence"]["statements"], self.said(res)), (0, ["W1", "W2"], {"W3": "uncompared"}))

    def test_a_violation_as_before(self):
        """조건이 거짓이어도 다른 기한의 위반은 그대로다."""
        log = read(self.source("late.jsonl")).splitlines()
        self.c.write("late.jsonl", "\n".join([log[0], log[1], log[3].replace('"seq": 3', '"seq": 2')]) + "\n")
        res = self.go("monitor", "run.goethe", "late.jsonl")
        self.assertEqual((res["exit"], [d["params"]["id"] for d in res["findings"]]), (1, ["W2"]))

    def only(self, sid):
        """기한이 sid 하나인 진술. W1 은 Running 에서 견주지 않으므로 그 하나로는 Running 이 막힌다(결정 477). 그래서 머물러도 되는 상태로 둔다."""
        text = read(self.source("run.goethe")).replace("resting: Waiting, Done", "resting: Waiting, Running, Done")
        a, b = text.index("  W1 "), text.index("\ndelegated")
        parts = {x[2:4]: x for x in ("  W" + p for p in text[a:b].split("  W")[1:])}
        self.c.write("run.goethe", text[:a] + parts[sid] + text[b:])

    def test_nothing_compared(self):
        self.only("W1")
        res = self.go("monitor", "run.goethe", "late.jsonl")
        self.assertEqual((res["exit"], res["evidence"], res["no_evidence"]["params"]["form"], self.said(res)), (0, None, "uncompared", {"W1": "uncompared"}))
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))
        self.c.write("late.jsonl", read(self.source("late.jsonl")).replace('"Ended"', '"TimedOut"'))
        res = self.go("monitor", "run.goethe", "late.jsonl")
        self.assertEqual((res["exit"], res["no_evidence"]["params"]["form"], res["timers"]["exercised"]), (0, "timers-uncompared", ["T1"]))


class OldLedgerTest(Rest):
    """결정 452: 옛 검사기가 견주지 않은 문장에 적은 증거는 그 까닭으로 무효이고, 명령을 다시 돌리면 지워진다(결정 451의 7과 같은 꼴)."""

    FOLDER = "jobs"

    def setUp(self):
        super().setUp()
        self.c.write(LEDGER, read(os.path.join(self.HOME, "old_ledger", LEDGER)))

    def test_the_audit(self):
        code, rows, voids = self.audit("run.goethe")
        self.assertEqual(code, 1)
        self.assertEqual(voids, ["다시 돌렸더니 한 번도 견주지 않는 문장입니다 (W1, W3)", "다시 대조했더니 한 번도 견주지 않는 문장입니다 (W1, W3)",
                                 "다시 대조했더니 한 번도 견주지 않는 문장입니다 (I1)"])
        self.assertEqual([s for s, (st, _) in rows.items() if st == "met"], ["lifecycle", "I2", "W2"])
        self.assertIn("check 와 monitor 가 이 문장을", rows["W1"][1])

    def test_each_command_clears_its_own(self):
        before = self.items("JobRun")
        self.assertEqual((before["I1"], before["W1"]), (["checked", "tested"] if "checked" in before["I1"] else ["tested"], ["checked", "monitored"]))
        self.go("check", "run.goethe")
        self.assertEqual(self.items("JobRun").get("W1"), ["monitored"])
        self.go("monitor", "run.goethe", "late.jsonl")
        self.go("test", "run.goethe", "--impl", "service.py")
        self.assertEqual(self.items("JobRun"), {"lifecycle": ["checked", "tested"], "I2": ["checked", "tested"], "W2": ["checked", "monitored"]})
        self.assertEqual(self.audit("run.goethe")[2], [])

    def test_another_log_keeps_its_evidence(self):
        """monitored 는 로그마다의 증거라, 다른 로그가 남긴 것은 지우지 않는다."""
        self.c.write("other.jsonl", read(self.source("late.jsonl")))
        self.go("monitor", "run.goethe", "other.jsonl")
        self.assertEqual(self.items("JobRun")["W1"], ["checked", "monitored"])

    def test_nothing_left_in_the_log(self):
        """그 로그가 남긴 증거가 견주지 않은 문장뿐이면, 통과하지 않는다고 하지 않고 그 까닭을 적는다."""
        led = json.loads(read(os.path.join(self.HOME, "old_ledger", LEDGER)))
        MonitorTest.only(self, "W1")
        self.go("check", "run.goethe")
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            now = json.load(fh)
        now["JobRun"]["items"]["W1"] = {"monitored": "monitored, late.jsonl"}
        now["JobRun"]["monitored_logs"] = led["JobRun"]["monitored_logs"]
        self.c.write(LEDGER, json.dumps(now, ensure_ascii=False))
        self.assertEqual(self.audit("run.goethe")[2], ["다시 대조했더니 한 번도 견주지 않는 문장입니다 (W1)"])


class DefinitionValueTest(Rest):
    """결정 453: 정의의 본문이 내는 값은 모두 결과 타입의 값이다. 틀리면 읽을 때의 오류(2)다."""

    FOLDER = "sizes"

    def said(self, result, body, more=""):
        """SizeOf 의 결과 타입과 본문을 바꾼 check 의 답."""
        return self.told(self.run_on("fill.goethe", files=[("sizes.goethe", "define SizeOf(box) : Size\n  is box.size\n",
                                                            f"define Extra(box) : {result}\n  is {body}\n{more}define SizeOf(box) : Size\n  is box.size\n")]))

    def test_the_values(self):
        for result, body, fine in (
                ("Size", "Few", True), ("Size", "Big", False), ("Size", "Red", False), ("Size", "box.size", True), ("Size", "box.some", False),
                ("Size", "box.hue", False), ("Size", "SomeOf(box: box)", False), ("Size", "SizeOf(box: box)", True),
                ("Some", "Few", True), ("Some", "box.size", True), ("Some", "SizeOf(box: box)", True),      # 값이 모두 그 안에 있으면 다른 타입이어도 된다
                ("one of Few, Many", "box.size", True), ("one of Few, Many", "box.some", False), ("one of Few, Big", "Many", False)):
            with self.subTest(result=result, body=body):
                code, got = self.said(result, body)
                self.assertEqual((code, len(got)), (0, 0) if fine else (2, 1), got)
                if not fine:
                    self.assertIn("sizes.goethe:20: 정의 Extra: 본문의 ", got[0])

    def test_other_kinds(self):
        """결과가 열거, 개체, 목록인데 본문의 갈래가 다른 것. yes, no 와 목록은 예전에는 모른다고 보아 받았다."""
        for result, body, fine in (
                ("Size", "yes", False), ("Tag", "no", False), ("list of Tag", "yes", False), ("list of Tag", "box.id", False), ("Tag", "box.tags", False),
                ("Size", "box.tags", False), ("Tag", "box.size", False), ("Size", "box.held", False), ("Size", "box.lit", False),
                ("Tag", "box.tag", True), ("list of Tag", "box.tags", True), ("yes or no", "box.lit equals yes", True)):
            with self.subTest(result=result, body=body):
                code, got = self.said(result, body)
                self.assertEqual((code, len(got)), (0, 0) if fine else (2, 1), got)

    def test_the_type_line_speaks_first(self):
        """결과 타입의 줄이 틀렸으면 그 오류만 낸다."""
        for result in ("one of Few Many", "one of Few, Few", "one of Few,, Many"):
            with self.subTest(result=result):
                code, got = self.said(result, "Red")
                self.assertEqual((code, len(got)), (2, 1), got)
                self.assertIn("one of 의", got[0])


if __name__ == "__main__":
    unittest.main()
