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

from goethe_lang import impl  # noqa: E402
from goethe_lang.syntax import rel  # noqa: E402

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
        ("  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order\n",
         "+      requires tested\n", "clause-unread", "delegated-requires"),
        ("  O1  latency, throughput, cost, availability: SLO catalog and load tests\n", "+      requires tested\n",
         "clause-unread", "outside-requires"),
        ("      expect: o1.state equals AwaitingPayment\n", "+      requires checked\n", "clause-unread", "examples-requires"),
        ("      requires checked, monitored\n", "+      given Inventory.I2\n", "clause-unread", "within-given"),
        ("      requires assumed\n", "+      given Inventory.I2\n", "clause-unread", "assumes-given"),
        ("      given Inventory.I2\n", "+      since A1\n", "clause-unread", "always-since"),
        ("  state    : Order.state, Stock.reserved\n", "+  sent : Thanks\n", "observes-line", None),
        ("within\n", "within the hour\n", "section-text", None),
        ("      given Inventory.I2\n", "+      given Inventory.I3\n", "given-twice", None),
        ("      if broken: emit AssumptionAlert\n", "      if broken: shout loudly\n", "broken-action", "opaque"),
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
        # drop 은 C-64 에서는 받았고 C-66 이 오류로 올렸다(결정 363)
        for action, code in (("emit AssumptionAlert", 0), ("drop", 2), ("drop, emit AssumptionAlert", 2), ("emitter Foo", 2),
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

    def test_a_missing_observes_offers_what_is_read(self):
        """observes 절이 없다는 오류가 맨 none 을 권하면, 따른 사람이 observes-line 을 만난다(C-64 의 독립 검토)."""
        c = Copy(self, ("ride.goethe", "ride.world"), os.path.join(C63, "ride"))
        c.write("empty.goethe", "feature Empty uses Ticket grammar: 2\nunapproved\n\nreactions Pass\n")
        res = c.run("check", "empty.goethe", "--world", "ride.world")
        said = {d["location"]["section"]: d["message"] for d in errors(res) if d["code"] == "missing-section"}
        self.assertEqual(sorted(said), ["always", "assumes", "delegated", "observes", "outside", "within"], messages(res))
        for name, text in said.items():
            self.assertIn("'state : none' 이라고" if name == "observes" else "내용이 없으면 none 이라고", text)

    def test_lines_that_a_later_one_covers(self):
        """같은 if broken 이나 같은 절의 머리 줄을 두 번 적으면 앞의 것이 버려진다. 읽지 못할 글이면 버리기 전에 알린다(독립 검토).
        두 번 적은 것 자체도 C-66 부터 오류다(결정 361의 3)."""
        broken, life = "      if broken: emit AssumptionAlert\n", "\nlifecycle Order.state "
        TWICE, AGAIN = ("clause-twice", "if-broken"), ("section-twice", None)
        for old, new, want in (
                (broken, "      if broken: shout loudly\n" + broken, [TWICE, ("broken-action", "opaque")]),
                (broken, broken + "      if broken: shout loudly\n", [TWICE, ("broken-action", "opaque")]),
                (broken, broken + broken, [TWICE]),
                (life, "\nlifecycle whatever I like\n" + life, [AGAIN, ("section-text", "covered")]),
                (life, "\nlifecycle Order.state of the shop\n" + life, [AGAIN, ("section-text", "covered")]),
                (life, "\nlifecycle Order.state resting: Draft\n" + life, [AGAIN]),
                (life, "\nlifecycle\n" + life, [AGAIN])):
            with self.subTest(new=new):
                c = order(self)
                c.write("place_order.goethe", read(c.path("place_order.goethe")).replace(old, new, 1))
                self.assertEqual([(d["code"], d["params"].get("form")) for d in errors(check(c))], want)

    def test_a_given_that_names_no_feature_is_still_read(self):
        """열째 꼴(없는 기능을 가리키는 given)은 올리지 않았다. 다른 기능의 파일이 있는지는 보지 않는다."""
        c = order(self).edit("place_order.goethe", "given Inventory.I2", "given Nowhere.I9")
        self.assertEqual(check(c)["exit"], 0)


class EraseTest(unittest.TestCase):
    """'지워 보기': 주문 접수의 기능, 어휘, 범위에서 어느 한 줄을 지워도 어느 명령의 출력이 달라진다.

    해시는 어느 줄을 지워도 바뀌고 사본의 폴더는 사본마다 다르므로 가린다. 승인 기록은 두지 않는다. diff 는 어휘와 범위를 글로 견주어
    어느 줄이든 알리므로, 그 두 파일의 줄은 diff 를 빼고 본다. 어휘는 환불(refund_order.goethe)도 함께 쓴다."""

    # 어느 명령의 출력도 바꾸지 않는 줄. C-67 부터 하나도 없다. 어느 필드도 쓰지 않는 타입 하나(type Money)가 diff 의 글 견줌으로만
    # 드러났으나, 이제 check 가 쓰이지 않는 어휘의 선언을 참고로 알린다(결정 367). 새로 생기면 이 시험이 알린다. 내보내기만 하고
    # 효과도 값도 없는 사건의 선언 다섯은 C-66 부터 어휘에 없는 emitted 사건을 주의로 알려 드러난다(결정 361의 10)
    UNUSED = set()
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
            out = json.dumps(c.run(*argv), ensure_ascii=False, sort_keys=True)
            for folder in (rel(c.dir), c.dir):      # 검사기는 진단의 파일을 지금 폴더에서 본 상대 경로로 적는다(syntax.rel)
                out = out.replace(folder, "")
            yield HASH.sub("", out)

    def same(self, commands):
        """아무것도 바꾸지 않은 사본의 출력. 사본 둘의 출력이 같은지를 먼저 본다. 다르면 사본마다 달라지는 값을 가리지 못한 것이고,
        그러면 줄을 지운 사본의 출력도 늘 달라 보여 이 시험들이 아무것도 보지 못한다."""
        one, two = list(self.said(None, None, commands)), list(self.said(None, None, commands))
        for argv, a, b in zip(commands, one, two):
            at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            self.assertTrue(a == b, f"사본마다 달라지는 값을 가리지 못했습니다({argv[0]}): {a[max(at - 80, 0):at + 40]!r}")
        return one

    def test_no_line_can_go_unnoticed(self):
        silent, seen = [], 0
        for name in ORDER:
            commands = self.PLACE + (self.DIFF if name == "place_order.goethe" else
                                     self.REFUND if name == "commerce.goethe" else [])
            before = self.same(commands)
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

    def test_a_line_of_the_vocabulary_shows_in_diff(self):
        """diff 는 쓰이지 않는 선언도 글로 견주어 알린다. 위의 시험은 어휘의 줄에서 diff 를 빼고 본다."""
        text = read(os.path.join(conformance.PROTOTYPE, "commerce.goethe"))
        ln = "type Money is integer KRW, between 0 and 1000000 inclusive, step 1\n"
        self.assertIn(ln, text)
        self.assertNotEqual(list(self.said("commerce.goethe", text.replace(ln, ""), self.DIFF)), self.same(self.DIFF))

    def test_the_old_shapes_would_be_noticed(self):
        """이 시험이 (가)의 꼴을 정말 잡는지 본다. 더한 줄이 있는 글과 없는 글의 check 출력이 다르다."""
        text = read(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        more = text.replace("  state    : Order.state, Stock.reserved\n", "  state    : Order.state, Stock.reserved\n  sent : Thanks\n")
        self.assertNotEqual(list(self.said("place_order.goethe", more, self.PLACE)), self.same(self.PLACE))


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


    def test_the_state_field_is_not_said_to_stay(self):
        """생애 주기의 상태 필드는 (changes) 라고 적었어도 next 칸이 바꾼다(C-64 의 독립 검토)."""
        c = order(self)
        text = read(c.path("commerce.goethe"))
        head, body = text.split("\nentity Order\n", 1)
        new = head + "\nentity Order\n" + re.sub(r"(?m)^(  state +: one of [^\n]*?)( *--.*)?$", r"\1 (changes)\2", body, count=1)
        self.assertEqual(new.count("(changes)"), text.count("(changes)") + 1)
        c.write("commerce.goethe", new)
        res = c.run("expand", "place_order.goethe", "--world", "small.world")
        self.assertEqual((res["exit"], res["unwritten"]["changes"]), (0, ["Stock.reserved"]), messages(res))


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
        self.assertEqual((res["exit"], self.handled(res)), (0, {"alerts": ["Pickup"], "alerts_compared": 1, "alerts_blocked": 0,
                                                          "alerts_dropped": []}))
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

    def test_an_implementation_whose_process_ends_in_the_handed_cell(self):
        """프로세스가 끝나도 경보가 걸리기 전이면 판정하지 않고, 경보를 내야 하는 걸음이면 불일치다. 끝난 걸음은 한 번 넣은 그 자리에서
        안다. 앞부분을 다시 넣어 찾으면 시나리오 너머로 남는 상태(전역 변수, 파일)가 움직여 다른 자리를 짚거나 끝남을 놓친다(C-64 의 네 번째
        독립 검토)."""
        ends = "                import os\n                os._exit(3)\n"
        always = "            if self.picked[order] == 1:\n" + ends
        # 그 프로세스의 둘째 Pickup 이고 이 주문의 둘째일 때만 끝난다. 앞부분만 거듭 넣어 보면 끝나지 않는다
        shared = "            global SEEN\n            SEEN += 1\n            if SEEN == 2 and self.picked[order] == 2:\n" + ends
        once = "            if not __import__('os').path.exists(GONE):\n                open(GONE, 'w').close()\n" + ends
        # 배달원이 하나뿐이라 두 번째 주문의 첫 Pickup 에서 끝난다. 경보는 늘 낸다. 끝나는 대신 예외를 내도 판정이 같다
        rider = "            global SEEN\n            SEEN += self.picked[order] == 1\n            if SEEN == 2 and self.picked[order] == 1:\n"
        raises = "                raise RuntimeError('no rider')\n"
        for name, body, want in (("always", always, (0, 1)), ("shared", shared, None), ("once", once, (0, 1)),
                                 ("rider", rider + ends, (1, 1)), ("rider raises", rider + raises, (1, 1))):
            with self.subTest(name=name):
                c = self.kitchen().edit("kitchen_right.py", self.LATER, self.LATER + body)
                c.write("kitchen_right.py", read(c.path("kitchen_right.py")) + f"\n\nSEEN, GONE = 0, {c.path('gone')!r}\n")
                if name.startswith("rider"):
                    c.write("delivery.world", "world w\norder o1:\norder o2:\n")
                res = self.judge(c, walks="0")
                if want is None:
                    self.assertEqual(res["exit"], 1, messages(res))
                    self.assertEqual([x[0] for x in res["mismatch"]["trace"]], ["Accept", "Finish", "Pickup", "Pickup"])
                    continue
                self.assertEqual(res["exit"], 0, messages(res))
                self.assertEqual((self.handled(res)["alerts_compared"], self.handled(res)["alerts_blocked"]), want)
        c = self.kitchen().edit("kitchen_right.py", self.LATER, self.LATER + always)
        c.write("delivery.world", "world w\n" + "".join(f"order o{n}:\n" for n in range(1, 4)))
        runs, starts = [], []
        real, start = impl.Runner.alone, impl.start_impl
        self.addCleanup(setattr, impl.Runner, "alone", real)
        self.addCleanup(setattr, impl, "start_impl", start)
        impl.Runner.alone = lambda run, steps: runs.append(steps) or real(run, steps)
        impl.start_impl = lambda *a, **k: starts.append(a) or start(*a, **k)
        res = self.judge(c, walks="0")
        # 다른 주문만 다른 상태에서는 다시 넣지 않는다. 앞 시나리오에서 끝났을 때만 새로 띄운다(처음 한 번을 더해 셋)
        self.assertEqual((res["exit"], len(runs), len(starts)), (0, 3, 3), messages(res))
        self.assertEqual(self.handled(res)["alerts_blocked"], 3)

    def two(self, received):
        """Pickup 은 한 번까지, Pickup 과 Arrive 는 합쳐 세 번까지다. 둘 다 Ready 에서 넘긴다."""
        c = self.kitchen()
        c.edit("kitchen_alert.goethe", "      requires monitored\n", "      requires monitored\n"
               "  A2  Pickup, Arrive: only after FoodReady, at most 3 in total\n      if broken: emit AssumptionAlert\n"
               "      requires monitored\n")
        c.edit("kitchen_alert.goethe", "Pickup, Arrive\n  emitted", received + "\n  emitted")
        c.edit("kitchen_alert.goethe", self.ROW4, self.ROW4.replace("| Pickup |", "| Pickup, Arrive |"))
        return c.edit("kitchen_alert.goethe", "| 11 | Placed, Cooking, Ready, Delivered, Cancelled   | Arrive | ignored |",
                      "| 11 | Placed, Cooking, Delivered, Cancelled          | Arrive | impossible since A2 |")

    def test_a_stop_where_the_alert_is_due_is_never_hidden(self):
        """경보가 걸린 걸음에서 프로세스가 끝나면 received 의 차례와 무관하게 불일치다. 다른 시나리오에서 같은 자리에 끝난 것을 보았다고
        건너뛰지 않는다(C-64 의 두 번째 독립 검토)."""
        for received in ("Pickup, Arrive", "Arrive, Pickup"):
            with self.subTest(received=received):
                c = self.two(received)
                c.edit("kitchen_right.py", 'if event == "Pickup" and s != "Ready"', 'if event in ("Pickup", "Arrive") and s != "Ready"')
                c.edit("kitchen_right.py", 'if event == "Pickup":', 'if event in ("Pickup", "Arrive"):')
                c.edit("kitchen_right.py", self.LATER, "            self.both[order] += 1\n"
                       "            self.picked[order] += event == \"Pickup\"\n            if self.picked[order] == 2:\n"
                       "                import os\n                os._exit(3)\n"
                       "            if self.both[order] > 3:\n                return self.early(order)\n")
                c.edit("kitchen_right.py", "        self.picked = {o: 0 for o in self.state}\n",
                       "        self.picked = {o: 0 for o in self.state}\n        self.both = dict(self.picked)\n")
                res = self.judge(c, walks="0")
                self.assertEqual(res["exit"], 1, messages(res))
                self.assertEqual([x[0] for x in res["mismatch"]["trace"]], ["Accept", "Finish", "Pickup", "Pickup"])

    def test_an_adapter_that_stops_in_the_handed_cell(self):
        """프로토콜을 어긴 어댑터의 프로세스에는 더 보내지 않고 새로 띄운다. 예전에는 시간 제한까지 기다렸다(C-64 의 두 번째 독립 검토)."""
        c = self.kitchen()
        c.write("kitchen_adapter", read(os.path.join(C64, "kitchen", "kitchen_adapter")))
        os.chmod(c.path("kitchen_adapter"), 0o755)
        limit = impl.IMPL_TIMEOUT
        self.addCleanup(setattr, impl, "IMPL_TIMEOUT", limit)
        self.addCleanup(os.environ.pop, "C64_BUG", None)
        impl.IMPL_TIMEOUT = 30
        c.write("delivery.world", "world w\norder o1:\norder o2:\norder o3:\n")
        for bug, want in (("", (3, 0)), ("exit", (0, 3)), ("error", (0, 3)), ("mixed", (0, 3))):
            with self.subTest(bug=bug):
                os.environ["C64_BUG"] = bug
                res = self.judge(c, c.path("kitchen_adapter"), walks="0")
                self.assertEqual(res["exit"], 0, messages(res))
                self.assertEqual((self.handled(res)["alerts_compared"], self.handled(res)["alerts_blocked"]), want)
        # 마지막 답을 마친 뒤 끝나는 어댑터는 새로 띄워 다음 시나리오를 넣는다. 그 끝남은 어느 시나리오의 것도 아니다
        os.environ["C64_BUG"] = "after"
        res = self.judge(c, c.path("kitchen_adapter"), walks="0")
        self.assertEqual((res["exit"], self.handled(res)["alerts_compared"], self.handled(res)["alerts_blocked"]), (0, 3, 0),
                         messages(res))
        # 경보를 내야 하는 걸음에서 멈추면, 다시 넣을 때마다 다르게 멈춰도 불일치다(C-64 의 세 번째 독립 검토)
        c.write("delivery.world", "world w\norder o1:\n")
        os.environ["C64_BUG"] = "late"
        res = self.judge(c, c.path("kitchen_adapter"), walks="0")
        self.assertEqual(res["exit"], 1, messages(res))
        self.assertEqual([x[0] for x in res["mismatch"]["trace"]], ["Accept", "Finish", "Pickup", "Pickup"])
        # 앞의 넘긴 걸음에 답한 뒤 끝나면 답이 없는 것은 경보를 내야 하는 걸음이다. reset 에서 끝났다고 적지 않는다
        os.environ["C64_BUG"] = "leave"
        res = self.judge(c, c.path("kitchen_adapter"), walks="0")
        self.assertEqual((res["exit"], len(res["mismatch"]["trace"])), (1, 4), messages(res))
        self.assertNotIn("reset", res["mismatch"]["params"]["actual"])

    def test_every_value_and_every_field_of_the_subject(self):
        """값이나 대상 자신의 필드에 따라서만 경보를 빠뜨리거나 멈추는 구현도 잡는다(C-64 의 두 번째 독립 검토). reactions 표의 행은 그
        표의 이름으로 적는다."""
        c = Copy(self, ("ride.goethe", "ride.world"), os.path.join(C63, "ride"))
        c.write("till.goethe", "vocabulary Till  owner: human  grammar: 2\n\ntype Few is integer, between 0 and 3 inclusive\n\n"
                "entity Cart\n  held : Few (changes)\n\nevent Add(cart)\nevent Pay(cart)\nevent Added(cart)\nevent Alert(cart)\n")
        c.write("till.world", "world w\ncart c1:\ncart c2:\n")
        c.write("cart.goethe", """feature CartTill  uses Till  grammar: 2
unapproved

assumes
  A1  Pay: only after Added, at most 1 in total
      if broken: emit Alert
      requires monitored

observes
  received : Add, Pay
  emitted  : Added, Alert
  state    : Cart.held

reactions Cart
  | # | on  | when                      | does                                  | emits   |
  | 1 | Add | cart.held less than 3     | cart.held increases by 1 since guard  | Added() |
  | 2 | Add | not (cart.held less than 3) | nothing                             | nothing |
  | 3 | Pay | handled by Cashier |
  requires checked

always
  none

within
  none

delegated
  none

outside
  none
""")
        body = """import os


class Service:
    def __init__(self, world):
        self.held = {c: 0 for c in world["entities"]["Cart"]}
        self.paid = {c: 0 for c in self.held}

    def handle(self, event, cart):
        if event == "Add":
            if self.held[cart] == 3:
                return []
            self.held[cart] += 1
            return [("Added", cart)]
        self.paid[cart] += 1
        late = not self.held[cart] or self.paid[cart] > 1
        WRONG
        return [("Alert", cart)] if late else []

    def observe(self):
        return {"Cart.held": dict(self.held)}
"""
        args = ("test", "cart.goethe", "--world", "till.world", "--impl", "cart.py", "--walks", "0")
        for wrong, code in (("pass", 0), ("late = late and self.held[cart] != 2", 1),
                            ("if self.held[cart] == 1:\n            os._exit(3)\n        late = not self.held[cart]", 1)):
            with self.subTest(wrong=wrong):
                c.write("cart.py", body.replace("WRONG", wrong))
                res = c.run(*args)
                self.assertEqual(res["exit"], code, messages(res))
                if code:
                    self.assertIn("Cashier 기능이 처리  (reactions #3)", res["mismatch"]["params"]["expected"])

    def test_an_alert_broken_by_two_handed_events(self):
        """한 문장이 함께 세는 두 사건이 모두 넘긴 칸에 닿으면, 다른 사건 뒤의 경보도 견준다(C-64 의 독립 검토)."""
        c = self.kitchen()
        c.edit("kitchen_alert.goethe", "A1  Pickup: only after", "A1  Pickup, Arrive: only after")
        c.edit("kitchen_alert.goethe", self.ROW4, self.ROW4.replace("| Pickup |", "| Pickup, Arrive |"))
        c.edit("kitchen_alert.goethe", "| 11 | Placed, Cooking, Ready, Delivered, Cancelled   | Arrive | ignored |",
               "| 11 | Placed, Cooking, Delivered, Cancelled          | Arrive | impossible since A1 |")
        text = read(c.path("kitchen_right.py")).replace('if event == "Pickup"', 'if event in ("Pickup", "Arrive")')
        c.write("kitchen_right.py", text)
        c.write("kitchen_apart.py", text.replace("self.picked[order]", "self.picked[order, event]").replace(
            "{o: 0 for o in self.state}", '{(o, e): 0 for o in self.state for e in ("Pickup", "Arrive")}'))
        res = self.judge(c)
        self.assertEqual((res["exit"], self.handled(res)["alerts_compared"]), (0, 4), messages(res))
        res = self.judge(c, "kitchen_apart.py")
        self.assertEqual(res["exit"], 1, messages(res))
        self.assertEqual([x[0] for x in res["mismatch"]["trace"]], ["Accept", "Finish", "Arrive", "Pickup"])

    def test_a_dropped_event_is_left_to_monitor(self):
        """drop 이 있는 가정의 경보는 견주지 않고, 예전처럼 monitor 가 본다고 적는다."""
        c = self.kitchen().edit("kitchen_alert.goethe", "if broken: emit AssumptionAlert", "if broken: drop, emit AssumptionAlert")
        res = self.judge(c)
        self.assertEqual((res["exit"], self.handled(res)), (0, {"alerts": ["Pickup"], "alerts_compared": 0, "alerts_blocked": 0,
                                                                "alerts_dropped": ["Pickup"]}), messages(res))
        out = shell(c, "test", "kitchen_alert.goethe", "--world", "delivery.world", "--impl", "kitchen_quiet.py", "--walks", "20")[1]
        self.assertIn("그 경보는 test 가 아니라 monitor 가 봅니다", out)
        self.assertNotIn("따로 견주었습니다", out)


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

    def test_a_break_past_the_bound_is_not_named(self):
        """범위의 끝을 넘은 상태에서만 깨지는 것은 포화 때문이 아니다(C-64 의 독립 검토)."""
        c = self.ride("((count of Ride(pass)) at most 90) and (pass.used at most 4)")
        c.edit("ride_inv.goethe", "at most 4 in total", "at most 9 in total")
        c.write("ride.world", "world small\nbound Pass.used: up to 4\npass p1: used 0\n")
        self.assertEqual(self.notes(c), [])

    def test_a_scenario_the_assumptions_rule_out_is_not_named(self):
        """탐색의 멈춘 횟수로만 갈 수 있는 시나리오(실제로는 A1 이 막는 Enter)에서 깨진 것은 알리지 않는다(C-64 의 두 번째 독립 검토)."""
        c = Copy(self, ("gate.goethe", "gate.world", "gate_card.goethe"), os.path.join(C64, "gate"))
        res = c.run("check", "gate_card.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], [d["params"]["id"] for d in res["diagnostics"] if d["params"].get("form") == "invariant"]),
                         (0, []), messages(res))

    def test_a_true_invariant_does_not_hide_it(self):
        """얕은 상태에서 상한에 이르는 다른 사건(Look)이 다시 걸을 자리를 다 차지하지 않는다(C-64 의 독립 검토)."""
        c = Copy(self, ("stamp.goethe", "stamp.world", "stamp_card.goethe"), os.path.join(C64, "stamp"))
        for extra in ("", "  I2  for every pass in passs: (count of Look(pass)) at least 0\n      requires checked\n"):
            with self.subTest(extra=extra):
                c.write("two.goethe", read(c.path("stamp_card.goethe")).replace("\nwithin\n", extra + "\nwithin\n", 1))
                res = c.run("check", "two.goethe", "--world", "stamp.world")
                self.assertEqual((res["exit"], [d["params"]["id"] for d in res["diagnostics"] if d["params"].get("form") == "invariant"]),
                                 (0, ["I1"]), messages(res))

    def test_two_invariants_that_break_together(self):
        c = self.ride()
        c.edit("ride_inv.goethe", "      requires checked\n\nwithin", "      requires checked\n  I2  for every pass in passs: "
               "(count of Rode(pass)) less than 4\n      requires checked\n\nwithin")
        self.assertEqual(self.notes(c), [("I1", 5), ("I2", 5)])


if __name__ == "__main__":
    unittest.main()
