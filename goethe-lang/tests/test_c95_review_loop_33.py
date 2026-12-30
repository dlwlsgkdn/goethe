# -*- coding: utf-8 -*-
"""C-95 의 시험: 평가 반복 33바퀴의 오류 하나와 PR #259 의 남은 질문 둘의 답.

1. 넘긴 칸 뒤의 출력을 가정과 타이머의 only after 의 판정에 세는 것(결정 463). at most, count of, 기한의 기점에는 세지 않는다.
2. check 가 값을 낸 입력이 없는 갈래를 '탐색으로 확인'이라고 적지 않는 것(결정 464).
3. monitor 가 넘긴 칸 뒤의 출력의 효과를 수에 반영하는 것(결정 465).

  cd goethe-lang
  python3 -m unittest tests.test_c95_review_loop_33
"""
import json
import os
import shutil
import unittest

from tests.test_c42_review_fixes import Copy, codes
from tests.test_c94_review_loop_32 import FIXTURES, GO, folder
from tests.test_c94_review_loop_32 import log as plain_log
from goethe_lang import cli

UNEXPECTED, MISSING, BROKEN, LATE, STOP = "unexpected-output", "missing-output", "assumption-broken", "deadline-missed", "log-syntax"
WRONG = [UNEXPECTED, MISSING]


def log(items, key="order"):
    """["in:사건@인스턴스", "+20 out:사건@인스턴스 이름=값", …] 를 2판의 로그로 쓴다. 간격은 +초(없으면 1)이고, 값은 JSON 이거나 글이다."""
    lines, t = [], 0
    for i, item in enumerate(items):
        words = item.split()
        t += int(words.pop(0)[1:]) if words[0].startswith("+") else 1
        way, _, name = words[0].partition(":")
        event, _, one = name.partition("@")
        args = {key: one}
        for w in words[1:]:
            k, _, v = w.partition("=")
            args[k] = json.loads(v) if v[0] in "{0123456789" else v
        lines.append(json.dumps({"v": 2, "seq": i, "t": t, "dir": way, "event": event, "args": args}))
    return "\n".join(lines) + "\n"


# o1 이 빈자리를 하나 잡고, 그 취소가 넘긴 칸(5행)에 닿는다. 선반 s 의 빈자리는 이제 0 이다(one.world)
CUT = ["in:Buy@o1", "out:Held@o1 shelf=s", "in:Cancel@o1"]
FREED, HELD = "out:Freed@o1 shelf=s", "out:Held@o1 shelf=s"
GETS, SOLD = ["in:Buy@o2", "out:Held@o2 shelf=s"], ["in:Buy@o2", "out:SoldOut@o2"]


def topped(n):
    return f"out:Topped@o1 shelf=s more={n}"


def returned(shelf, count):
    return 'out:Returned@o1 line={"shelf":"%s","count":%s}' % (shelf, count)


class OnlyAfterTest(unittest.TestCase):
    """질문 1 의 답(결정 463). after_over 의 A1 은 'Cooled: only after SwitchOver, at most 1 in total' 이다."""

    def told(self, text, feature="after_over.goethe"):
        c = folder(self, "outage").write("x.jsonl", plain_log(text))
        return codes(c.run("monitor", feature, c.path("x.jsonl")))

    def test_an_output_after_a_handed_step_satisfies_only_after(self):
        for text, found in (("out:SwitchOver in:Cooled out:StopEngine", []), ("in:Cooled out:StopEngine", [BROKEN, UNEXPECTED]),
                            ("out:SwitchOver@o2 in:Cooled out:StopEngine", [BROKEN, UNEXPECTED]),              # 다른 인스턴스의 것
                            ("out:StopEngine in:Cooled out:StopEngine", [BROKEN, UNEXPECTED])):                  # 다른 사건
            with self.subTest(text=text):
                self.assertEqual(self.told(GO + "in:MainsLost " + text), found)

    def test_at_most_counts_received_events_only(self):
        go = GO + "in:MainsLost out:SwitchOver "
        self.assertEqual(self.told(go + "out:Cooled out:Cooled in:Cooled out:StopEngine"), [])
        self.assertEqual(self.told(go + "in:Cooled out:StopEngine in:Cooled"), [BROKEN])

    def test_count_of_is_as_before(self):
        go = GO + "in:MainsLost out:SwitchOver in:Cooled"
        self.assertEqual(self.told(go + " out:StopEngine", "count_over.goethe"), [])
        self.assertEqual(self.told(go, "count_over.goethe"), [MISSING])

    def test_a_timer_is_the_same(self):
        """place_order 의 T1 은 'PaymentTimeout: only after PaymentRequested' 다. 넘긴 칸 뒤에 o2 의 PaymentRequested 가 나온 지어낸 로그."""
        for more, found in ((["out:PaymentRequested@o2"], []), ([], [BROKEN, MISSING])):
            with self.subTest(more=more):
                c = Copy(self, ("commerce.goethe", "place_order.goethe", "small.world"))
                go = ["in:Submit@o1", 'out:StockReserved@o1 line={"sku":"A","quantity":2}', 'out:StockReserved@o1 line={"sku":"B","quantity":1}',
                      "out:PaymentRequested@o1", "in:PaymentApproved@o1", "out:OrderConfirmed@o1", "in:Cancel@o1"]
                res = c.write("x.jsonl", log(go + more + ["in:PaymentTimeout@o2"])).run("monitor", "place_order.goethe", c.path("x.jsonl"))
                self.assertEqual([x for x in codes(res) if x in (BROKEN, MISSING, UNEXPECTED)], found)


class UnmetTest(unittest.TestCase):
    """질문 2 의 답(결정 464)."""

    def shown(self, name, world, *extra):
        c = folder(self, "unit")
        for src in ("c54/tools/pool.goethe", "c54/tools/cut.goethe") + extra:
            shutil.copy(os.path.join(FIXTURES, src), c.dir)
        res = c.check(name, "--world", world)
        return res, {x["branch"]: x["how"] for x in res["places"]["checked"]}, cli.render(res)

    def test_a_branch_no_input_meets(self):
        for name, src, where in (("keep_low.goethe", "c60/keep_low.goethe", "갈래 2"), ("pick_low.goethe", "c95/unit/pick_low.goethe", "행 2")):
            for world, exit, how in (("low.world", 1, "not-computed"), ("wide.world", 0, "explored")):
                with self.subTest(name=name, world=world):
                    res, hows, shown = self.shown(name, world, src)
                    self.assertEqual((res["exit"], hows[where]), (exit, how))
                    self.assertEqual(f"  확인하지 않음  {where} 의 값: 근거 " in shown, how == "not-computed")
                    self.assertEqual(f"  통과  {where} 의 값: 근거 " in shown, how == "explored")
                    self.assertNotIn("입력 0가지", shown)

    def test_a_branch_whose_inputs_all_meet_another_too(self):
        """맞는 입력이 있어도 갈래가 겹쳐 값을 내지 않았으면 본 것이 아니다."""
        c = folder(self, "unit")
        for src in ("c54/tools/pool.goethe", "c54/tools/cut.goethe"):
            shutil.copy(os.path.join(FIXTURES, src), c.dir)
        with open(os.path.join(FIXTURES, "c60", "keep_low.goethe"), encoding="utf-8") as f:
            text = f.read()
        line = next(x for x in text.splitlines() if x.startswith("  when total at least 10"))
        c.write("lap.goethe", text.replace("KeepLow", "Lap").replace(line, line + "\n  when total at least 5: 1"))
        res = c.check("lap.goethe", "--world", "wide.world")
        self.assertEqual((res["exit"], [x["how"] for x in res["places"]["checked"]]), (1, ["type", "not-computed", "type"]))


class HandedEffectTest(unittest.TestCase):
    """33바퀴의 오류 1(결정 465)."""

    def run_log(self, items, feature="buy_yard.goethe", world="one.world", where="yard"):
        c = folder(self, where, "c95").write("x.jsonl", log(items))
        return c.run("monitor", feature, c.path("x.jsonl"), "--world", world)

    def told(self, items, *args, **kw):
        res = self.run_log(items, *args, **kw)
        return res["exit"], [x for x in codes(res) if x in (UNEXPECTED, MISSING, BROKEN, LATE, STOP)]

    def same(self, cases, *args, **kw):
        for title, items, want in cases:
            with self.subTest(title):
                self.assertEqual(self.told(items, *args, **kw), want)

    def stopped(self, items, line, *said, why="unemitted", **kw):
        """멈추는 줄과 까닭. 까닭은 마지막으로 바꾼 출력의 것이고, emitted 에 없는 것은 C-99 부터 unemitted 다(결정 473. 예전에는 모두 handed)."""
        res = self.run_log(items, **kw)
        self.assertEqual((res["exit"], codes(res)[-1], len(res["errors"])), (2, STOP, 1))     # 앞에는 멈추기 전까지 본 위반이 있을 수 있다(C-96, 결정 466)
        d = res["errors"][0]
        self.assertEqual((d["location"]["line"], d["params"]["why"]), (line, why))
        for s in said + ("넘겨받은 기능이나 범위의 일일 수 있습니다" if why == "handed" else "다른 기능이나 범위의 일일 수 있습니다",):
            self.assertIn(s, d["message"])

    def test_the_two_logs_of_the_review(self):
        buy = {"feature": "buy.goethe", "where": "shelf"}
        self.assertEqual(self.told(CUT + [FREED] + GETS, world="free1.world", **buy), (0, []))
        self.assertEqual(self.told(CUT + [HELD] + GETS, world="free2.world", **buy), (1, WRONG))
        self.assertEqual(self.told(CUT + [HELD] + SOLD, world="free2.world", **buy), (0, []))
        self.assertEqual(self.told(CUT + [FREED] + SOLD, world="free1.world", **buy), (1, WRONG))

    def test_every_form_of_an_effect(self):
        self.same((("값", CUT + [topped(2)] + GETS, (0, [])), ("값 0", CUT + [topped(0)] + GETS, (1, WRONG)),
                   ("목록의 항목", CUT + [returned("s", 1)] + GETS, (0, [])),
                   ("범위의 그 주문에 없는 항목", CUT + [returned("w", 2), "in:Buy@o3", "out:Held@o3 shelf=w"], (0, [])),
                   ("emitted 에 없는 사건과 대상을 거친 엔티티", CUT + ["out:Marked@o1"] + GETS, (0, [])),
                   ("다른 주문의 출력", CUT + ["out:Marked@o3", "in:Buy@o3", "out:Held@o3 shelf=w"], (0, [])),
                   ("효과가 읽지 않는 인자는 범위에 없어도 됨", CUT + ["out:Freed@o9 shelf=s"] + GETS, (0, []))))

    def test_the_outputs_of_one_step_are_summed(self):
        """중간값에는 한계가 없고, 양은 그 걸음 앞의 상태에서 읽는다(결정 109, 110)."""
        self.same((("-1 을 거쳐 1", CUT + [HELD, FREED, FREED] + GETS, (0, [])),
                   ("4 를 거쳐 2", CUT + [topped(3), FREED, HELD, HELD] + GETS, (0, [])),
                   ("짝수만 담는 필드에 1 을 두 번", CUT + ["out:Paired@o1 rack=r more=1"] * 2 + [FREED] + GETS, (0, [])),
                   ("1 을 더한 뒤의 두 배도 앞의 0 을 두 배", CUT + [FREED, "out:Doubled@o1 shelf=s"] + GETS + ["in:Buy@o3", "out:SoldOut@o3"], (0, [])),
                   ("넘긴 걸음 둘", CUT + [FREED] + GETS + ["in:Cancel@o2", "out:Freed@o2 shelf=s", "in:Cancel@o1", FREED], (0, []))))

    def test_it_stops_when_the_number_leaves_its_type(self):
        self.stopped(CUT + [HELD] + GETS, 4, "Held 의 효과(shelf.free decreases by 1)", "Shelf(s).free 의 값 -1 이(가) Room 의 한계 0~3 밖입니다", why="handed")
        self.stopped(CUT + [topped(3), FREED, "out:Refunded@o1"] + GETS, 5, "Freed", "값 4 이(가)")     # 그 수를 마지막으로 바꾼 줄
        self.stopped(CUT + [HELD], 4, "값 -1", why="handed")                                                           # 읽는 줄이 뒤에 없어도
        self.stopped(CUT + ["out:Paired@o1 rack=r more=1"] + GETS, 4, "Rack(r).pairs 의 값 1", "step 2")

    def test_it_stops_when_the_effect_cannot_be_computed(self):
        self.stopped(CUT + ["out:Freed@o1 shelf=z"], 4, "내보낸 사건 Freed 의 shelf z 은(는) 범위의 Shelf 인스턴스가 아닙니다")
        self.stopped(CUT + ["out:Marked@o9"], 4, "order o9 은(는) 범위의 Order 인스턴스가 아닙니다")
        self.stopped(CUT + [returned("z", 1)], 4, "범위에 없는 Shelf: z")
        self.stopped(CUT + [returned("s", 9)], 4, "line.count 값 9 은(는) 타입 Room 의 값(0~3)이 아닙니다")
        self.stopped(CUT + [topped(7)], 4, "more 값 7 은(는) 타입 Room 의 값(0~3)이 아닙니다")

    def test_a_deadline_reads_it(self):
        """L1 은 'within 5 seconds of SoldOut(order): order.shelf.free equals 0' 이다."""
        go = CUT[:2] + SOLD + ["in:Cancel@o1"]
        self.same((("기한 앞에 풀림", go + [FREED, "+20 in:Buy@o3", "out:SoldOut@o3"], (1, [LATE])),
                   ("기한 뒤에 풀림", go + ["+20 " + FREED, "in:Buy@o3", "out:SoldOut@o3"], (0, [])),
                   ("기한 앞의 합이 0", go + [FREED, HELD, "+20 in:Buy@o3", "out:SoldOut@o3"], (0, []))))
        self.stopped(go + [HELD, "+20 " + FREED], 6, "값 -1", why="handed")       # 기한이 되었을 때의 수가 한계 밖이면 그것으로 판정하지 않는다

    def test_a_late_output_of_an_earlier_step_is_counted_once(self):
        """Held 는 그 걸음에서 빠진 출력으로 알렸고 그 효과는 이미 셈했다. 두 번 셈하면 -1 이 되어 멈춘다."""
        late = ["in:Buy@o1", "in:Cancel@o1", HELD]
        self.same((("늦은 출력", late + SOLD, (1, [MISSING])), ("늦은 출력과 풀림", late + [FREED] + GETS, (1, [MISSING]))))
        self.stopped(late + [HELD], 4, "값 -1", why="handed")

    def test_the_numbers_of_the_subject_itself_are_changed_too(self):
        """L2 는 'within 9 seconds of Held(order): order.noted equals 0' 이다. C-98 부터 대상 자신의 수도 바뀐다(결정 472. 예전에는 (0, []))."""
        self.assertEqual(self.told(CUT + ["out:Noted@o1", "+20 in:Buy@o3", "out:SoldOut@o3"]), (1, [LATE]))

    def test_logs_without_such_an_output_are_judged_as_before(self):
        self.same((("효과가 없는 사건", CUT + ["out:Refunded@o1"] + SOLD, (0, [])), ("어휘에 없는 사건", CUT + ["out:Other@o1"] + SOLD, (0, [])),
                   ("출력이 없음", CUT + SOLD, (0, [])), ("넘긴 칸이 없음", CUT[:2] + SOLD, (0, [])),
                   ("넘기지 않은 칸 뒤의 제 출력은 위반일 뿐", CUT[:2] + [HELD] + SOLD, (1, [UNEXPECTED])),
                   # emitted 에 없는 Freed 는 넘기지 않은 칸 뒤에서도 효과까지 읽는다(C-99, 결정 473. 예전에는 앞의 것이 (1, [UNEXPECTED]) 였다)
                   ("넘기지 않은 칸 뒤의 효과, 옛 수", CUT[:2] + [FREED] + SOLD, (1, WRONG)), ("넘기지 않은 칸 뒤의 효과", CUT[:2] + [FREED] + GETS, (0, []))))

    def test_the_reactions_table(self):
        self.same((("풀린 뒤 Held", CUT + [FREED] + GETS, (0, [])), ("풀린 뒤 SoldOut", CUT + [FREED] + SOLD, (1, WRONG)),
                   ("효과 없음", CUT + ["out:Refunded@o1"] + SOLD, (0, []))), "react_yard.goethe", "react.world")

    def test_the_steps_beyond_the_bound(self):
        """bound Shelf.free: up to 1. 넘긴 걸음은 그 뒤의 출력까지 모은 수로 본다."""
        for title, items, n in (("안", CUT + [FREED], 0), ("너머", CUT + [topped(2)], 1), ("걸음 가운데만", CUT + [topped(2), HELD], 0),
                                ("너머에서 다음 걸음은 안", CUT + [topped(2)] + GETS, 1), ("너머에 머묾", CUT + [topped(3)] + GETS, 2)):
            with self.subTest(title):
                res = self.run_log(items, world="bound.world")
                self.assertEqual((res["exit"], res["beyond_bound"]), (0, n))

    def test_the_count_of_uncompared_outputs_is_as_before(self):
        res = self.run_log(CUT + [FREED, "out:Refunded@o1"] + GETS)
        self.assertEqual(res["skipped"], [{"kind": "handled", "steps": 1, "outputs": 0}, {"kind": "unemitted", "outputs": 2}])     # C-99 부터 따로(결정 473)
        self.assertEqual(self.run_log(CUT + [FREED, HELD] + SOLD)["skipped"], [{"kind": "handled", "steps": 1, "outputs": 1}, {"kind": "unemitted", "outputs": 1}])

    def test_the_audit_judges_the_log_again(self):
        for name, world, exit, found in (("held.jsonl", "free2.world", 1, True), ("freed.jsonl", "free1.world", 0, False)):
            with self.subTest(name):
                c = folder(self, "shelf", "c95")
                self.assertEqual(c.check("buy.goethe", "--world", world)["exit"], 0)
                self.assertEqual(c.run("monitor", "buy.goethe", c.path(name), "--world", world)["exit"], exit)
                self.assertEqual("위반 2건이 관측됩니다" in cli.render(c.run("audit", "buy.goethe", "--world", world)), found)


if __name__ == "__main__":
    unittest.main()
