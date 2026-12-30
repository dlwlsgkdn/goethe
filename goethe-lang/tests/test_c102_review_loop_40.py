# -*- coding: utf-8 -*-
"""C-102 의 시험(평가 반복 40바퀴의 둘).

40-1 의 답(결정 477): check 는 머물 수 없는 상태마다 기다리는 기한(이미 시작되었고 아직 성립하지 않은 within 문장)이 하나는 있는지 본다. 없으면 그 상태의
이름으로 오류(no-deadline)다. 예전에는 기능에 within 문장이 하나라도 있으면 통과했다. 고정 자료는 fixtures/c102 의 kiln(머물 수 없는 상태 둘), chime(다시
들어오는 상태와 횟수를 견주는 기한), parcel(보류 중이면 기한을 묻지 않는 진술)이다.
40-2(결정 478): 가정들이 서로를 막아 한 번도 오지 못한 받는 사건을 check 가 주의로 알린다. 판정은 그대로다. 고정 자료는 fixtures/c102/stove 다.

출력째로 지키는 것은 적합성 사례 c102-* 이다.

  cd goethe-lang
  python3 -m unittest tests.test_c102_review_loop_40
"""
import os
import unittest

from tests.test_c94_review_loop_32 import folder

L1 = "  L1  within 1 hours of Lit(kiln): kiln.state is one of Hot, Cooling, Empty\n      requires checked\n"
L2 = "  L2  within 2 hours of Opened(kiln): kiln.state equals Empty\n      requires checked\n"
T1 = "  timer T1 : Heated: only after Lit, at most 1 in total; if broken: drop\n"
T2 = "  timer T2 : Cooled: only after Opened, at most 1 in total; if broken: drop\n"
ON_RANG = (L1, L1.replace("of Lit(kiln)", "of Rang(kiln)"))
RESTING = "resting: Cold, Hot, Empty"
COOLED = "| 6 | Cooling                    | Cooled | any  | Empty   | nothing | nothing  |"
IGNORED = "| 6 | Cooling                    | Cooled | ignored |"
EQUAL = "either (chime.state equals Off) or ((count of Stopped(chime)) equals (count of Rang(chime)))"
NOT_YET, HELD = "{} 의 기점 사건 {} 이(가) 아직 일어나지 않음", "{} 은(는) 이 상태에서 이미 성립함"


class Case(unittest.TestCase):
    def check(self, name, file, *edits, world="small.world", more=()):
        """고정 자료 name 의 기능을 edits 만큼 고쳐 check 한 결과."""
        self.c = folder(self, name, "c102")
        for old, new in edits:
            self.c.edit(file, old, new)
        return self.c.run("check", file, "--world", world, *more)

    def kiln(self, *edits, **kw):
        return self.check("kiln", "fire_kiln.goethe", *edits, **kw)

    def chime(self, *edits, **kw):
        return self.check("chime", "chimed.goethe", *edits, **kw)


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def missing(res):
    """기다리는 기한이 없다고 한 상태와 그 까닭."""
    return {d["params"]["state"]: d["params"]["why"] for d in errors(res) if d["code"] == "no-deadline"}


class DeadlinePerStateTest(Case):
    """결정 477 의 앞뒤 비교 표. 예전의 검사기는 COVERED 와 BLOCKED 를 모두 통과시켰다."""
    COVERED = (
        ("바르게 적은 것", "kiln", ()),
        ("그 상태가 resting 에 있음", "kiln", ((L2, ""), (RESTING, "resting: Cold, Hot, Cooling, Empty"))),
        ("다시 들어온 상태. 조건이 상태를 말함", "chime", ((EQUAL, "chime.state is one of Quiet, Off"),)),
        ("다시 들어온 상태. 조건이 두 횟수를 견줌", "chime", ()),
    )
    BLOCKED = (
        ("상관없는 기한만 있음", "kiln", (ON_RANG, (L2, "")),
         {"Heating": NOT_YET.format("L1", "Rang"), "Cooling": NOT_YET.format("L1", "Rang")}),
        ("두 상태 가운데 하나만 기한이 있음", "kiln", ((L2, ""),), {"Cooling": HELD.format("L1")}),
        ("기점이 그 상태에 들어간 뒤에야 나옴", "kiln", (ON_RANG,),
         {"Heating": NOT_YET.format("L1", "Rang") + ", " + NOT_YET.format("L2", "Opened")}),
        ("조건이 그 상태에서 이미 참임", "kiln", (("is one of Hot, Cooling", "is one of Heating, Hot, Cooling"),),
         {"Heating": HELD.format("L1") + ", " + NOT_YET.format("L2", "Opened")}),
        ("다시 들어온 상태. 앞의 것이 조건을 채워 둠", "chime",
         ((EQUAL, "either (chime.state equals Off) or ((count of Stopped(chime)) at least 1)"),), {"Ringing": HELD.format("L1")}),
    )

    def test_the_table(self):
        for name, where, edits in self.COVERED:
            with self.subTest(name):
                res = getattr(self, where)(*edits)
                self.assertEqual((res["exit"], errors(res)), (0, []))
        for name, where, edits, states in self.BLOCKED:
            with self.subTest(name):
                res = getattr(self, where)(*edits)
                self.assertEqual((res["exit"], missing(res), len(errors(res))), (1, states, len(states)))

    def test_what_the_error_says(self):
        """상태마다 한 번, 거기 닿는 시나리오와 할 일을 적고, 증거를 남기지 않는다."""
        res = self.kiln((L2, ""))
        [d] = errors(res)
        self.assertEqual(d["trace"], [["Light", "a"], ["Heated", "a"], ["Open", "a"]])
        self.assertEqual((d["location"]["section"], d["who"]), ("lifecycle", "lifecycle"))
        for part in ("상태 Cooling 에서 기다리는 기한이 없습니다", "이 상태에 들어갈 때의 사건에서 시작하고", "resting 에 넣습니다"):
            self.assertIn(part, d["message"])
        self.assertFalse(os.path.exists(os.path.join(self.c.dir, ".goethe-evidence.json")))

    def test_saturated_counts_do_not_block(self):
        """네 번째 Rang 과 세 번째 Stopped 는 멈춘 수로는 3 과 3 이라 이미 성립한 것으로 보인다. 실제 횟수로 다시 걸어 막지 않는다."""
        res = self.chime()
        self.assertEqual(res["exit"], 0)
        self.assertEqual({d["params"]["event"] for d in res["diagnostics"] if d["code"] == "saturated"}, {"Rang", "Stopped"})

    def test_no_exit_is_not_said_twice(self):
        """타이머나 within 문장이 아예 없으면 전처럼 no-exit 만 낸다."""
        res = self.kiln((L1 + L2, "  none\n"))
        self.assertEqual([(d["code"], d["params"]["states"]) for d in errors(res)], [("no-exit", "Heating, Cooling")])
        res = self.kiln((T1, ""), (T2, ""), ("impossible since T1", "ignored"), ("impossible since T2", "ignored"))
        self.assertEqual((missing(res), [d["params"]["states"] for d in errors(res) if d["code"] == "no-exit"]), ({}, ["Heating, Cooling"]))

    def test_a_cut_search_still_reports_what_it_reached(self):
        """상한에서 끊은 탐색도 닿은 상태의 오류는 낸다. 닿지 못한 상태는 말하지 않는다."""
        res = self.kiln((L1 + L2, L2), more=("--max-states", "3"))
        self.assertEqual(list(missing(res)), ["Heating"])

    def test_held_parcel(self):
        """보류 중이면 기한을 묻지 않는 진술은 막힌다. 보류된 소포는 Waiting 에 기한 없이 머물 수 있다(PR 의 남은 질문)."""
        res = self.check("parcel", "send_parcel.goethe")
        self.assertEqual((res["exit"], missing(res)), (1, {"Waiting": HELD.format("L1")}))
        self.assertEqual(errors(res)[0]["trace"], [["Hand", "a"], ["Hold", "a"]])


class TimerExitNameTest(Case):
    """타이머가 빠진 상태의 오류는 그 상태에서 기다리는 기한만 이름으로 적는다. 예전에는 기능의 기한을 모두 적었다."""

    def test_only_the_waiting_one(self):
        res = self.kiln((COOLED, IGNORED))
        self.assertEqual([(d["who"], d["params"]["state"]) for d in errors(res) if d["code"] == "timer-exit"], [("L2", "Cooling")])

    def test_none_waiting(self):
        res = self.kiln((COOLED, IGNORED), ("kiln.state equals Empty", "kiln.state is one of Cooling, Empty"))
        self.assertEqual([(d["code"], d["who"]) for d in errors(res)], [("no-deadline", "lifecycle"), ("timer-exit", "lifecycle")])


class NeverReceivedTest(Case):
    """결정 478."""
    FILE = "heat_pan.goethe"

    def told(self, res):
        return {d["params"]["event"]: d["params"]["by"] for d in res["diagnostics"] if d["code"] == "never-received"}

    def test_assumptions_that_block_each_other(self):
        res = self.check("stove", self.FILE)
        self.assertEqual((res["exit"], self.told(res)), (0, {"Preheat": "A1", "Chill": "A2"}))
        self.assertEqual({d["severity"] for d in res["diagnostics"] if d["code"] == "never-received"}, {"warning"})
        self.assertIn("lifecycle", res["evidence"]["statements"])

    def test_events_that_came_or_were_told(self):
        """사건이 하나라도 오면 말하지 않는다. 공허함이 이미 알린 사건도 다시 말하지 않는다."""
        res = self.check("stove", self.FILE, ("impossible since A1, A2", "ignored"))
        self.assertEqual((res["exit"], self.told(res), [d["code"] for d in errors(res)]), (1, {}, ["vacuous"]))
        for name, file in (("kiln", "fire_kiln.goethe"), ("chime", "chimed.goethe")):
            self.assertEqual(self.told(self.check(name, file)), {})


if __name__ == "__main__":
    unittest.main()
