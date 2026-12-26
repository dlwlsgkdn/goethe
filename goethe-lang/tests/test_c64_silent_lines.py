# -*- coding: utf-8 -*-
"""C-64 의 시험. 소유자가 2026-12-26 에 정한 것 넷이다.

  cd goethe-lang
  python3 -m unittest tests.test_c64_silent_lines

(가) 뜻 없이 통과하던 줄은 읽을 때의 오류다(결정 336)와 '지워 보기'. (나) expand 와 audit 는 적지 않아도 정해지는 것 둘을 한 번 적는다
(결정 337). (다) 넘긴 칸에 닿은 사건이 drop 없는 가정을 깨면 test 가 if broken 의 경보만 견준다(결정 338). (라) 포화된 횟수를 읽은
불변식을 실제 횟수로 다시 걸어 주의로 알린다(결정 334). 출력째로 지키는 것은 적합성 사례 c64-* 이다.
"""
import json
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, errors, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import C63, FIX, shell

C64 = os.path.join(FIX, "c64")
ORDER = ("place_order.goethe", "commerce.goethe", "small.world")
HASH = re.compile(r"\b[0-9a-f]{12}\b")


def order(test):
    return Copy(test, ORDER)


def check(c):
    return c.run("check", "place_order.goethe", "--world", "small.world")


class SilentLineTest(unittest.TestCase):
    """(가) 주문 접수 예제에 한 줄씩 더하거나 바꾼 꼴. 고치기 전에는 모두 종료 코드 0이었다."""

    #   더하거나 바꾸는 자리, 바꾼 글, 코드, form
    SHAPES = [
        ("  D1  order of StockReserved events for the lines of one Submit: any order\n", "+      requires tested\n",
         "clause-unread", "delegated-requires"),
        ("  O1  latency, throughput, cost, availability: SLO catalog and load tests\n", "+      requires tested\n",
         "clause-unread", "outside-requires"),
        ("      expect: o1.state equals AwaitingPayment\n", "+      requires checked\n", "clause-unread", "examples-requires"),
        ("      requires checked, monitored\n", "+      given Inventory.I2\n", "clause-unread", "within-given"),
        ("      requires assumed\n", "+      given Inventory.I2\n", "clause-unread", "assumes-given"),
        ("      given Inventory.I2\n", "+      since A1\n", "clause-unread", "always-since"),
        ("  state    : Order.state, Stock.reserved\n", "+  sent : Thanks\n", "observes-line", None),
        ("within\n", "within the hour\n", "section-text", None),
        ("      given Inventory.I2\n", "+      given Inventory.I3\n", "given-twice", None),
        ("      if broken: emit AssumptionAlert\n", "      if broken: shout loudly\n", "broken-action", None),
    ]

    def test_each_shape_is_an_error(self):
        self.assertEqual(check(order(self))["exit"], 0)
        for old, new, code, form in self.SHAPES:
            with self.subTest(code=code, form=form, new=new):
                c = order(self)
                text = read(c.path("place_order.goethe"))
                at = text.index("\n" + old) + 1
                new = old + new[1:] if new.startswith("+") else new
                c.write("place_order.goethe", text[:at] + new + text[at + len(old):])
                res = check(c)
                self.assertEqual((res["exit"], [(d["code"], d["params"].get("form")) for d in errors(res)]), (2, [(code, form)]))
                line = (text[:at] + new).count("\n") - (code == "broken-action")     # 이 코드는 문장의 첫 줄을 가리킨다
                self.assertEqual(errors(res)[0]["location"]["line"], line)

    def test_every_section_header(self):
        for name in ("assumes", "observes", "always", "within", "delegated", "outside", "examples"):
            with self.subTest(section=name):
                c = order(self)
                c.write("place_order.goethe", read(c.path("place_order.goethe")).replace(f"\n{name}\n", f"\n{name} today\n"))
                self.assertEqual([d["code"] for d in errors(check(c))], ["section-text"])
        c = order(self).edit("place_order.goethe", "lifecycle Order.state  ", "lifecycle Order.state of shop ")
        self.assertEqual([(d["code"], d["params"].get("form")) for d in errors(check(c))], [("section-text", "lifecycle")])

    def test_a_comment_after_the_header_is_not_text(self):
        c = order(self)
        c.write("place_order.goethe", read(c.path("place_order.goethe")).replace("\nwithin\n", "\nwithin   -- the hour\n"))
        self.assertEqual(check(c)["exit"], 0)

    def test_opaque_actions(self):
        for action, code in (("emit AssumptionAlert", 0), ("drop", 0), ("drop, emit AssumptionAlert", 0), ("emitter Foo", 2),
                             ("emit Foo loudly", 2), ("emit AssumptionAlert, shout", 2), ("emit", 2)):
            with self.subTest(action=action):
                c = order(self).edit("place_order.goethe", "      if broken: emit AssumptionAlert\n", f"      if broken: {action}\n")
                self.assertEqual(check(c)["exit"], code)

    def test_what_the_observes_message_offers_is_read(self):
        """맨 none 은 오류이고, 그 글이 권하는 두 꼴(state : none 과 줄을 빼기)은 읽힌다."""
        lines = "  state    : Order.state, Stock.reserved\n"
        for new, code in (("  none\n", "observes-line"), ("  state : none\n", None), ("", None)):
            with self.subTest(new=new):
                c = order(self)
                c.write("place_order.goethe", read(c.path("place_order.goethe")).replace(lines, new))
                self.assertEqual("observes-line" in [d["code"] for d in errors(check(c))], code == "observes-line")

    def test_a_given_that_names_no_feature_is_still_read(self):
        """열째 꼴(없는 기능을 가리키는 given)은 올리지 않았다. 다른 기능의 파일이 있는지는 보지 않는다(결정 319의 2)."""
        c = order(self).edit("place_order.goethe", "given Inventory.I2", "given Nowhere.I9")
        self.assertEqual(check(c)["exit"], 0)


class EraseTest(unittest.TestCase):
    """'지워 보기': 주문 접수의 기능, 어휘, 범위에서 어느 한 줄을 지워도 어느 명령의 출력이 달라진다.

    해시는 어느 줄을 지워도 바뀌므로 가리고, 승인 기록은 두지 않는다. diff 는 어휘와 범위를 글로 견주어 어느 줄이든 알리므로,
    그 두 파일의 줄은 diff 를 빼고 본다. 어휘는 환불(refund_order.goethe)도 함께 쓴다."""

    # diff 의 글 견줌으로만 드러나는 어휘의 줄. 어느 필드도 쓰지 않는 타입 하나와, 내보내기만 하고 효과도 값도 없는 사건의 선언 다섯이다
    # (검사기는 내보내는 사건이 어휘에 있는지 보지 않는다. 치트북 12절). 새로 생기면 이 시험이 알린다
    UNUSED = {"type Money is integer KRW, between 0 and 1000000 inclusive, step 1", "event RefundSubmitted(refund)",
              "event RefundCompleted(refund)", "event Alert(refund)", "event AssumptionAlert(order)", "event RefundAssumptionAlert(refund)"}
    PLACE = [("expand", "place_order.goethe", "--world", "small.world"), ("check", "place_order.goethe", "--world", "small.world"),
             ("audit", "place_order.goethe", "--world", "small.world")]
    DIFF = [("diff", "old/place_order.goethe", "place_order.goethe", "--world", "old/small.world")]
    REFUND = [("expand", "refund_order.goethe", "--world", "refund.world"), ("check", "refund_order.goethe", "--world", "refund.world"),
              ("audit", "refund_order.goethe", "--world", "refund.world")]

    def said(self, name, text, commands):
        """파일 name 을 text 로 바꾼 사본에서 명령마다의 출력을 하나씩 낸다."""
        c = Copy(self, ORDER + ("refund_order.goethe", "refund.world"))
        os.makedirs(c.path("old"))
        for n in ORDER:
            c.write(os.path.join("old", n), read(c.path(n)))
        if name:
            c.write(name, text)
        for argv in commands:
            argv = [c.path(a) if i > 1 and a.endswith(".goethe") else a for i, a in enumerate(argv)]     # diff 의 새 진술
            yield HASH.sub("", json.dumps(c.run(*argv), ensure_ascii=False, sort_keys=True).replace(c.dir, ""))

    def test_no_line_can_go_unnoticed(self):
        silent, seen = [], 0
        for name in ORDER:
            commands = self.PLACE + (self.DIFF if name == "place_order.goethe" else
                                     self.REFUND if name == "commerce.goethe" else [])
            before = list(self.said(None, None, commands))
            lines = read(os.path.join(conformance.PROTOTYPE, name)).split("\n")
            for k, ln in enumerate(lines):
                if not ln.split("--")[0].strip():
                    continue
                seen += 1
                after = self.said(name, "\n".join(lines[:k] + lines[k + 1:]), commands)
                if all(a == b for a, b in zip(after, before)):      # 달라진 명령을 만나면 나머지는 돌리지 않는다
                    silent.append(ln)
        self.assertGreater(seen, 130)
        self.assertEqual(set(silent), self.UNUSED)

    def test_the_unused_lines_show_in_diff(self):
        text = read(os.path.join(conformance.PROTOTYPE, "commerce.goethe"))
        for ln in self.UNUSED:
            self.assertNotEqual(list(self.said("commerce.goethe", text.replace(ln + "\n", ""), self.DIFF)),
                                list(self.said(None, None, self.DIFF)))

    def test_the_old_shapes_would_be_noticed(self):
        """이 시험이 (가)의 꼴을 정말 잡는지 본다. 더한 줄이 있는 글과 없는 글의 check 출력이 다르다."""
        text = read(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        more = text.replace("  state    : Order.state, Stock.reserved\n", "  state    : Order.state, Stock.reserved\n  sent : Thanks\n")
        self.assertNotEqual(list(self.said("place_order.goethe", more, self.PLACE)), list(self.said(None, None, self.PLACE)))


class UnwrittenTest(unittest.TestCase):
    """(나) 적지 않아도 정해지는 것 둘을 한 번만 적는다."""

    def rides(self):
        c = Copy(self, ("ride.goethe", "ride.world"), os.path.join(C63, "ride"))
        for n in ("ride_lines.goethe", "two.world"):
            c.write(n, read(os.path.join(C64, "lines", n)))
        return c

    def test_expand_and_audit_say_it_once(self):
        for argv in (("expand", "place_order.goethe", "--world", "small.world"), ("audit", "place_order.goethe", "--world", "small.world")):
            with self.subTest(command=argv[0]):
                out = shell(order(self), *argv)[1]
                self.assertEqual(out.count("적지 않은 (changes) 필드는 그대로입니다"), 1)
                self.assertEqual(out.count("범위에 적지 않아 0 에서 시작하는 필드: Stock.reserved\n"), 1)

    def test_the_instances_that_are_not_written(self):
        c = self.rides()
        for world, zero in (("two.world", [{"field": "Pass.used", "instances": ["p2"], "every": False}]), ("ride.world", [])):
            with self.subTest(world=world):
                want = {"changes": ["Pass.used"], "zero": zero}
                self.assertEqual(c.run("expand", "ride_lines.goethe", "--world", world)["unwritten"], want)
                self.assertEqual(c.run("audit", "ride_lines.goethe", "--world", world)["reliance"]["unwritten"], want)

    def test_nothing_is_said_without_a_field_that_changes(self):
        c = Copy(self, ("delivery.goethe", "delivery.world"), os.path.join(FIX, "c52", "delivery"))
        c.write("kitchen_alert.goethe", read(os.path.join(C63, "kitchen", "kitchen_alert.goethe")))
        code, out, _ = shell(c, "expand", "kitchen_alert.goethe", "--world", "delivery.world")
        self.assertEqual((code, "적지 않음" in out), (0, False))
        self.assertNotIn("unwritten", c.run("expand", "kitchen_alert.goethe", "--world", "delivery.world"))


class HandedAlertTest(unittest.TestCase):
    """(다) handled by 칸에 닿은 사건이 drop 없는 가정을 깨면 if broken 의 경보만 견준다."""
    ROW4 = "| 4  | Ready                                          | Pickup | handled by RiderFlow |"
    LATER = "            self.picked[order] += 1\n"

    def kitchen(self):
        c = Copy(self, ("delivery.goethe", "delivery.world"), os.path.join(FIX, "c52", "delivery"))
        c.write("kitchen_alert.goethe", read(os.path.join(C63, "kitchen", "kitchen_alert.goethe")))
        c.write("kitchen_right.py", read(os.path.join(C63, "kitchen", "kitchen_right.py")))
        return c.write("kitchen_quiet.py", read(os.path.join(C64, "kitchen", "kitchen_quiet.py")))

    def judge(self, c, impl="kitchen_right.py", walks="20"):
        return c.run("test", "kitchen_alert.goethe", "--world", "delivery.world", "--impl", impl, "--walks", walks)

    def handled(self, res):
        return {k: v for k, v in res["skipped"][0].items() if k.startswith("alerts")}

    def test_the_quiet_one_fails(self):
        for walks in ("20", "0"):       # 무작위 실행에 기대지 않는다
            with self.subTest(walks=walks):
                res = self.judge(self.kitchen(), "kitchen_quiet.py", walks)
                self.assertEqual(res["exit"], 1)
                self.assertEqual([x[0] for x in res["mismatch"]["trace"]], ["Accept", "Finish", "Pickup", "Pickup"])
                self.assertEqual(res["mismatch"]["params"]["form"], "alert")

    def test_the_right_one_passes_and_the_count_stays(self):
        res = self.judge(self.kitchen())
        self.assertEqual((res["exit"], self.handled(res)), (0, {"alerts": ["Pickup"], "alerts_compared": 1, "alerts_blocked": 0}))
        self.assertEqual(res["exhaustive"], 19)

    def test_only_the_alert_is_compared(self):
        """넘긴 칸에서 다른 사건을 더 내거나 상태를 바꿔도 이 진술의 일이 아니다."""
        c = self.kitchen().edit("kitchen_right.py", self.LATER, self.LATER + "            self.state[order] = \"OnTheWay\"\n"
                                "            if self.picked[order] == 1:\n                return [(\"OrderCancelled\", order)]\n")
        c.edit("kitchen_right.py", 'if event == "Pickup" and s != "Ready"', 'if event == "Pickup" and s != "Ready" and not self.picked[order]')
        res = self.judge(c)
        self.assertEqual(res["exit"], 0, messages(res))

    def test_an_implementation_that_stops_in_the_handed_cell(self):
        """경보가 걸리기 전에 멈추면 판정하지 않고 수만 적는다. 경보를 내야 하는 걸음에서 멈추면 불일치다."""
        for when, code in (("1", 0), ("2", 1)):
            with self.subTest(when=when):
                c = self.kitchen().edit("kitchen_right.py", self.LATER, self.LATER + f"            if self.picked[order] == {when}:\n"
                                        "                raise ValueError('not here')\n")
                res = self.judge(c)
                self.assertEqual(res["exit"], code, messages(res))
                if code == 0:
                    self.assertEqual(self.handled(res)["alerts_blocked"], 1)
                else:
                    self.assertIn("ValueError", res["mismatch"]["params"]["actual"])

    def test_a_dropped_event_never_reaches_the_cell(self):
        """drop 이 있으면 깨진 사건은 버려지므로 넘긴 칸의 경보로 견줄 것이 없다."""
        c = self.kitchen().edit("kitchen_alert.goethe", "if broken: emit AssumptionAlert", "if broken: drop, emit AssumptionAlert")
        res = self.judge(c)
        self.assertEqual((res["exit"], self.handled(res).get("alerts_compared")), (0, 0), messages(res))


class SaturatedInvariantTest(unittest.TestCase):
    """(라) 포화된 횟수를 읽은 불변식이 실제 횟수로 깨지면 그 불변식과 시나리오를 짚는 주의를 낸다. 판정은 그대로다."""
    INV = "((count of Ride(pass)) less than 4) and (pass.used at most 9)"

    def ride(self, inv=None):
        c = Copy(self, ("ride.goethe", "ride.world"), os.path.join(C63, "ride"))
        c.write("ride_inv.goethe", read(os.path.join(C64, "ride", "ride_inv.goethe")))
        return c.edit("ride_inv.goethe", self.INV, inv) if inv else c

    def notes(self, c):
        res = c.run("check", "ride_inv.goethe", "--world", "ride.world")
        self.assertEqual(res["exit"], 0, messages(res))
        return [(d["params"]["id"], len(d["trace"])) for d in res["diagnostics"]
                if d["code"] == "saturated" and d["params"].get("form") == "invariant"]

    def test_the_invariant_and_the_scenario(self):
        self.assertEqual(self.notes(self.ride()), [("I1", 5)])

    def test_an_invariant_that_holds_is_not_named(self):
        self.assertEqual(self.notes(self.ride("((count of Ride(pass)) at most 4) and (pass.used at most 9)")), [])
        self.assertEqual(self.notes(self.ride("pass.used at most 4")), [])

    def test_two_invariants_that_break_together(self):
        c = self.ride()
        c.edit("ride_inv.goethe", "      requires checked\n\nwithin", "      requires checked\n  I2  for every pass in passs: "
               "(count of Rode(pass)) less than 4\n      requires checked\n\nwithin")
        self.assertEqual(self.notes(c), [("I1", 5), ("I2", 5)])


if __name__ == "__main__":
    unittest.main()
