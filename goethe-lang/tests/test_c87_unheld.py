# -*- coding: utf-8 -*-
"""C-87 의 시험. test 가 돌린 상태나 입력에서 성립하지 않은 문장에는 tested 를 남기지 않는 것(결정 454).

  cd goethe-lang
  python3 -m unittest tests.test_c87_unheld

출력째로 지키는 것은 적합성 사례 c87-* 이고, 여기서는 이웃한 꼴들과 장부, 감사를 본다.
"""
import os
import unittest

from tests.test_c42_review_fixes import read        # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c63_review_fixes import FIX
from tests.test_c85_review_loop_25 import LEDGER
from tests.test_c86_uncompared_rest import UNHELD, Rest

from goethe_lang import syntax  # noqa: E402
from goethe_lang.explore import explore, untested_notes  # noqa: E402
from goethe_lang.fmt import fmt_trace  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402


class Unheld(Rest):
    HOME = os.path.join(FIX, "c87")
    IMPL = ("--impl", "service.py")

    def told_of(self, res):
        """성립하지 않는다고 알린 문장마다 (꼴, 시나리오의 걸음 수나 예시들)."""
        return {d["location"]["statement"]: (d["params"].get("form"), len(d["trace"]) if d["trace"] else d["params"]["examples"])
                for d in res["diagnostics"] if d["code"] == UNHELD}


class WalkTest(Unheld):
    """무작위 실행이 지난 상태에서 성립하지 않는 불변식."""

    FOLDER = "fills"

    def test_the_example(self):
        """탐색에서는 성립한 I1 은 상한을 넘은 횟수에서 깨진다. 시나리오는 가장 적은 걸음의 것이다."""
        res = self.go("test", "fill.goethe", *self.IMPL)
        self.assertEqual(self.left(res), (0, ["reactions", "I3", "I4"], ["I1", "I2"]))
        self.assertEqual(self.told_of(res), {"I1": (None, 4), "I2": ("walks-only", 5)})
        code, rows, voids = self.audit("fill.goethe")
        self.assertEqual((code, voids), (1, []))
        self.assertIn("요구한 증거 checked, tested 이(가) 없습니다", rows["I2"][1])

    def test_held(self):
        """무작위 실행에서도 모두 성립하면 tested 가 남는다."""
        for most, kept in (("60", True), ("59", False), ("4", False)):
            with self.subTest(most):
                res = self.run_on("fill.goethe", ("at most 3", f"at most {most}"), argv=("test", *self.IMPL))
                self.assertEqual((res["exit"], "I1" in res["evidence"]["statements"], self.told_of(res).get("I1")),
                                 (0, kept, None if kept else (None, int(most) + 1)))

    def test_no_walks(self):
        """걷지 않은 test 는 전수 대조만 하므로 탐색에서 성립한 것이 그대로다. 그 tested 는 감사가 따로 치지 않는다."""
        self.assertEqual(self.left(self.go("test", "fill.goethe", *self.IMPL, "--walks", "0")), (0, ["reactions", "I1", "I4"], ["I2", "I3"]))
        self.assertEqual(self.told_of(self.go("test", "fill.goethe", *self.IMPL, "--length", "3")), {})

    def test_check_is_as_before(self):
        """check 의 판정과 주의는 그대로다(결정 334의 4)."""
        res = self.go("check", "fill.goethe")
        self.assertEqual((res["exit"], res["evidence"]["statements"]), (0, ["reactions", "I1", "I4"]))
        # I2 는 탐색이 견주지 않은 불변식이라 C-100(38-2)부터 꼴이 다르다. 예전에는 둘 다 invariant 였다
        self.assertEqual([(d["params"]["id"], d["params"]["form"]) for d in res["diagnostics"] if d["code"] == "saturated" and "id" in d["params"]],
                         [("I1", "invariant"), ("I2", "invariant-uncompared")])


class AssumptionTest(Unheld):
    """불변식은 가정 아래의 주장이다. 가정을 깬 사건이 있어야만 성립하지 않는 것은 세지 않는다."""

    FOLDER = "parcels"

    def test_only_what_fails_without_the_breaking_events(self):
        res = self.go("test", "hand.goethe", *self.IMPL)
        self.assertEqual(self.left(res), (0, ["reactions", "I1", "I2", "I3"], ["I4"]))

    def test_beyond_the_scope(self):
        """범위의 끝(bound)을 넘은 상태는 탐색처럼 보지 않는다. 끝을 넘지 않고 성립하지 않는 것(I4)은 그래도 알린다."""
        res = self.run_on("hand.goethe", ("(count of Weigh(p1)) at most 2", "for every parcel in parcels: parcel.n equals 0"), argv=("test", *self.IMPL),
                          files=[("small.world", "world small\n", "world small\n  bound Parcel.n: up to 0\n")])
        self.assertEqual(self.left(res), (0, ["reactions", "I1", "I2", "I3"], ["I4"]))

    def notes(self, *walks, i4="(count of Ring(p1)) at most 3"):
        """사건들의 차례 walks 를 하나씩 무작위 실행으로 삼은 답 {문장: 시나리오}. i4 는 I4 의 식이다."""
        for fn in ("parcels.goethe", "small.world"):
            self.c.write(fn, read(self.source(fn)))
        self.c.write("hand.goethe", read(self.source("hand.goethe")).replace("(count of Ring(p1)) at most 3", i4))
        model = Model(*syntax.load(self.c.path("hand.goethe"), self.c.path("small.world")), memo={})
        real, steps = model.uncapped(), []
        real.memo = {}
        for walk in walks:
            st = real.initial()
            steps.append([])
            for evn in walk.split():
                r = safe_step(real, st, evn, "p1", ())
                steps[-1].append((evn, "p1", st, r, ()))
                st = r.st
        return {d["location"]["statement"]: fmt_trace(d["trace"]).replace("(p1)", "") for d in untested_notes(model, explore(model), real, steps)}

    def test_after_a_breaking_event(self):
        """가정을 깬 사건 뒤라도, 그 사건을 빼고도 성립하지 않으면 센다."""
        self.assertEqual(self.notes("Collect Weigh Ring Ring Ring"), {})        # 깨진 Collect 와 Weigh 의 경보가 I3 을 깨지만 가정 탓이다
        self.assertEqual(self.notes("Notify Weigh Weigh Weigh Weigh"), {})
        self.assertEqual(self.notes("Collect Weigh Ring Ring Ring Notify Ring"), {"I4": "Collect → Weigh → Ring → Ring → Ring → Notify → Ring"})

    def test_held_where_it_went(self):
        """깨진 사건을 빼면 성립하지 않아도, 무작위 실행이 지난 그 상태에서 성립하면 성립하지 않은 것이 아니다."""
        i4 = "(count of Ring(p1)) at most ((count of Alarm(p1)) + 3)"
        self.assertEqual(self.notes("Weigh Ring Ring Ring Ring", i4=i4), {})
        self.assertEqual(self.notes("Ring Ring Ring Ring", i4=i4), {"I4": "Ring → Ring → Ring → Ring"})

    def test_the_shortest(self):
        """시나리오는 무작위 실행들 가운데 가장 적은 걸음의 것이다."""
        self.assertEqual(self.notes("Notify Ring Ring Ring Ring", "Ring Ring Ring Ring", "Ring Ring Notify Ring Ring"), {"I4": "Ring → Ring → Ring → Ring"})


class UnitTest(Unheld):
    """함수와 결정표: 예시의 입력에서 성립하지 않는 명제."""

    FOLDER = "units"
    IMPL = ("--impl", "units.py")

    def test_the_function(self):
        res = self.go("test", "half.goethe", *self.IMPL)
        self.assertEqual(self.left(res), (0, ["I3", "I5"], ["I1", "I2", "I4"]))
        self.assertEqual(self.told_of(res), {"I1": ("input", "E1, E2"), "I2": ("input-only", "E1, E2")})

    def test_the_decision(self):
        """거절하는 예시(E2)의 입력에서는 견주지 않는다."""
        res = self.go("test", "pick.goethe", *self.IMPL)
        self.assertEqual((self.left(res), self.told_of(res)), ((0, ["I2"], ["I1"]), {"I1": ("input", "E1")}))

    def test_held(self):
        res = self.run_on("half.goethe", ("result at least 4", "result at least 2"), argv=("test", *self.IMPL))
        self.assertIn("I1", res["evidence"]["statements"])

    def test_an_example_the_scope_has(self):
        """범위가 연 입력의 예시는 열거한 입력으로 이미 견주었다."""
        res = self.run_on("half.goethe", argv=("test", *self.IMPL), files=[("small.world", "values N: 4, 5", "values N: 2, 3, 4, 5")])
        self.assertEqual(res["exit"], 1)        # 열거한 입력에서 깨지는 것은 전처럼 check 의 오류다

    def test_no_ledger_for_nothing(self):
        text = read(self.source("pick.goethe")).replace("  I2  result equals n\n      requires checked\n", "")
        self.c.write("pick.goethe", text)
        self.assertEqual(self.left(self.go("test", "pick.goethe", *self.IMPL)), (0, [], ["I1"]))
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))


class OldLedgerTest(Unheld):
    """결정 452의 7과 같은 꼴: 옛 tested 는 다시 돌려 그 까닭으로 무효이고, test 를 다시 돌리면 지워진다."""

    FOLDER = "fills"

    def old(self, folder, ledger):
        self.FOLDER = folder
        for fn in os.listdir(os.path.join(self.HOME, folder)):
            if os.path.isfile(os.path.join(self.HOME, folder, fn)):
                self.c.write(fn, read(os.path.join(self.HOME, folder, fn)))
        self.c.write(LEDGER, read(os.path.join(self.HOME, ledger, LEDGER)))

    def test_the_feature(self):
        self.old("fills", "old_ledger")
        code, rows, voids = self.audit("fill.goethe")
        self.assertEqual((code, voids), (1, ["다시 대조했더니 무작위 실행이 성립하지 않는 상태에 닿는 문장입니다 (I1)"]))
        self.assertEqual(rows["I1"], ("unmet", "I1: 요구한 증거 tested 이(가) 없습니다. test 의 무작위 실행이 이 문장이 성립하지 않는 상태에 닿습니다"))
        self.assertIn("tested", self.items("BoxFill")["I1"])        # 감사는 장부를 고치지 않는다
        self.go("test", "fill.goethe", *self.IMPL)
        self.assertEqual(self.items("BoxFill")["I1"], ["checked"])
        self.assertEqual(self.audit("fill.goethe")[2], [])

    def test_the_decision(self):
        self.old("units", "old_ledger_units")
        _, rows, voids = self.audit("pick.goethe")
        self.assertEqual(voids, ["다시 대조했더니 예시의 입력에서 성립하지 않는 명제입니다 (I1)"])
        self.assertEqual({s: st for s, (st, _) in rows.items()}, {"I1": "met", "I2": "met"})       # checked 만 요구한다
        self.go("test", "pick.goethe", "--impl", "units.py")
        self.assertEqual(self.items("Pick"), {"I1": ["checked"], "I2": ["checked", "tested"]})


if __name__ == "__main__":
    unittest.main()
