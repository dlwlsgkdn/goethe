# -*- coding: utf-8 -*-
"""C-106 의 시험: 평가 반복 51바퀴의 되돌림 둘.

1. 목록의 항목이면서 범위에 이름 있는 인스턴스로도 있는 엔티티(51-1, 결정 488). 로그와 어댑터의 답에서 표의 대상인 인자는 늘 이름이고, 나머지는 글이면
   인스턴스의 이름, 사전이면 목록의 항목이다. 예전에는 늘 항목으로 읽어 맞는 로그에서 멈추거나 Traceback 으로 죽었다. 자료는 fixtures/c106/roles 다.
2. 한 기능이 받기도 내보내기도 하는 사건의 at most <n> in total(51-2, 결정 463 의 2, 489). 받은 것만 센다. 예전에는 기능 자신이 내보낸 것까지 세었다.
   자료는 fixtures/c106/counted 다.
3. 가정의 if broken 을 같은 줄에 적은 때의 글.

  cd goethe-lang
  python3 -m unittest tests.test_c106_review_loop_51
"""
import os
import sys
import unittest

from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder
from tests.test_c97_review_loop_35 import log
from goethe_lang.impl import short
from goethe_lang.model import Model
from goethe_lang.syntax import load

UNEXPECTED, MISSING, BROKEN = "unexpected-output", "missing-output", "assumption-broken"
TOLD = (UNEXPECTED, MISSING, BROKEN)
P, Q, NOT_MINE = '{"sku":"a","need":1}', '{"sku":"b","need":2}', "log-unknown-event"


class Shop(unittest.TestCase):
    WORLDS = {"tally.goethe": "tally.world"}
    SMALL = ("--walks", "40", "--length", "12")

    def setUp(self):
        self.c = folder(self, self.NAME, "c106")

    def on(self, command, feature, *more):
        return self.c.run(command, feature, *more, "--world", self.WORLDS.get(feature, self.WORLD))

    def model(self, feature):
        vocab, feat, world = load(self.c.path(feature), self.c.path(self.WORLDS.get(feature, self.WORLD)))[:3]
        return Model(vocab, feat, world)

    def monitor(self, feature, items):
        return self.on("monitor", feature, self.c.write("x.jsonl", log(items)).path("x.jsonl"))

    def told(self, feature, items):
        """(종료 코드, 본 위반들). 로그를 읽지 못하면 (2, 그 줄, 까닭)."""
        res = self.monitor(feature, items)
        if res["exit"] == 2:
            d = res["errors"][0]
            return 2, d["location"]["line"], d["params"]["why"]
        return res["exit"], [x for x in codes(res) if x in TOLD]


class RolesTest(Shop):
    NAME, WORLD = "roles", "carts.world"

    def same(self, feature, *cases):
        for items, want in cases:
            with self.subTest(items[-1]):
                self.assertEqual(self.told(feature, items), want)

    def test_the_subject_is_always_a_name(self):
        """대상은 이름이다. 사전이면 받은 줄이든 내보낸 줄이든 꼴이 틀린 것이다. 예전에는 이름이 2, 사전이 Traceback 이었다."""
        self.assertEqual(self.on("check", "tally.goethe")["exit"], 0)
        self.same("tally.goethe",
                  (["in Go line=p", "out Done line=p"], (0, [])),
                  (["in Go line=p", "out Done line=q"], (1, [UNEXPECTED, MISSING])),
                  (["in Go line=p", "out Done line==" + P], (2, 2, "entity")),
                  (["in Go line==" + P], (2, 1, "entity")))

    def test_another_argument_is_a_name_or_an_item(self):
        """진술이 인스턴스를 내보내면 이름이 맞고, 목록의 항목을 내보내면 사전이 맞다."""
        self.same("pick.goethe",
                  (["in Check cart=c", "out Picked cart=c line=p"], (0, [])),
                  (["in Check cart=c", "out Picked cart=c line=q"], (1, [UNEXPECTED, MISSING])),
                  (["in Check cart=c", "out Picked cart=c line==" + P], (1, [UNEXPECTED, MISSING])),
                  (["in Check cart=c", "out Picked cart=c line==3"], (2, 2, "item-or-name")),
                  (["in Check cart=c", 'out Picked cart=c line=={"sku":"a"}'], (2, 2, "item-or-name")))
        self.same("listing.goethe",
                  (["in Check cart=c", "+0 out Listed cart=c line==" + P, "+0 out Listed cart=c line==" + Q], (0, [])),
                  (["in Check cart=c", "+0 out Listed cart=c line==" + P, "+0 out Listed cart=c line=p"], (1, [UNEXPECTED, MISSING])))

    def test_the_words(self):
        res = self.monitor("pick.goethe", ["in Check cart=c", "out Picked cart=c line==3"])
        self.assertIn("사건 Picked 의 line 은(는) 인스턴스의 이름(글)이나 항목의 필드 sku, need 을(를) 열쇠로 가진 사전이어야 합니다(받은 값: 3)", res["errors"][0]["message"])

    def test_an_alarm_carries_either(self):
        """if broken 의 경보는 대상만 정하므로 다른 인자는 어느 꼴이든 맞고, 이름이면 범위에 있어야 한다."""
        for line, want in (("line=p", (0, [BROKEN])), ("line==" + P, (0, [BROKEN])), ("line=z", (2, 2, "instance"))):
            with self.subTest(line):
                got = self.told("pick.goethe", ["in Again cart=c", "out Listed cart=c " + line])
                self.assertEqual(got if got[0] == 2 else (0, got[1]), want)

    def test_events_of_other_features(self):
        """이 기능이 받지 않는 사건과 emitted 에 없는 출력. 예전에는 그 한 줄 때문에 로그 전체가 2 였다."""
        ok = ["in Check cart=c", "out Picked cart=c line=p"]
        for more in (["in Go line=p"], ["in Go line=z"], ["out Done line=p"], ["out Taken shelf=t line=q"]):
            with self.subTest(more):
                self.assertEqual(self.told("pick.goethe", ok + more), (0, []))
                self.assertEqual(self.told("pick.goethe", more + ok), (0, []))

    def test_their_effects_read_the_instance_or_the_item(self):
        """d 의 선반 t 는 비어 있어 Check 에 아무것도 내보내지 않는다. 다른 기능이 need 만큼 채우면 내보낸다."""
        check, sent = ["in Check cart=d"], ["out Picked cart=d line=q"]
        for line, want in (("line=p", True), ("line=q", False), ("line==" + P, True), ("line==" + Q, True)):
            with self.subTest(line):
                took = check + ["out Taken shelf=t " + line] + check
                self.assertEqual(self.told("pick.goethe", took + (sent if want else [])), (0, []))
                self.assertEqual(self.told("pick.goethe", took + ([] if want else sent)), (1, [MISSING if want else UNEXPECTED]))
        self.assertEqual(self.told("pick.goethe", check + ["out Taken shelf=t line=z"])[0], 2)

    def test_audit_reads_the_log_again(self):
        ok = ["in Again cart=c", "out Listed cart=c line=p"]
        self.assertEqual(self.on("check", "pick.goethe")["exit"], 0)
        self.assertEqual(self.told("pick.goethe", ["in Check cart=c", "out Picked cart=c line=p", "in Again cart=c"]), (0, []))
        res = self.on("audit", "pick.goethe")
        self.assertEqual(res["voids"], [])
        self.assertNotIn("monitored-stopped", codes(res))
        self.c.write("x.jsonl", log(ok))
        self.assertNotIn("monitored-stopped", codes(self.on("audit", "pick.goethe")))

    def test_an_adapter_answers_with_a_name(self):
        """이름으로 답하면 맞고, 사전으로 답하면 대상이면 프로토콜의 잘못, 아니면 진술과 다른 동작이다. 예전에는 이름이 프로토콜의 잘못이었다."""
        text = read(self.c.path("adapter.txt"))
        for kind in ("name", "dict"):
            self.c.write(kind, f"#!{sys.executable}\n" + text.replace("KIND", repr(kind)))
            os.chmod(self.c.path(kind), 0o755)
        for feature in ("tally.goethe", "pick.goethe"):
            with self.subTest(feature):
                res = self.on("test", feature, "--impl", self.c.path("name"), *self.SMALL)
                self.assertEqual((res["exit"], res["errors"], res["mismatch"]), (0, [], None))
                res = self.on("test", feature, "--impl", self.c.path("dict"), *self.SMALL)
                self.assertEqual((res["exit"], res["errors"]), (1, []))
                self.assertEqual("프로토콜" in res["mismatch"]["params"]["actual"], feature == "tally.goethe")

    def test_a_class_answers_with_the_name(self):
        res = self.on("test", "pick.goethe", "--impl", "service.py", *self.SMALL)
        self.assertEqual((res["exit"], res["errors"]), (0, []))

    def test_the_form_of_an_alarm_with_more(self):
        """경보에 다른 인자까지 실은 꼴(impl.short). 이름 하나이거나 항목의 필드들이다. 예전에는 이름을 실은 것이 꼴에 맞지 않았다."""
        model = self.model("pick.goethe")
        for more, want in ((("q",), True), (("a", 1), True), (("z",), False), ((1, "a"), False), (("q", "a", 1), False), ((True,), False)):
            with self.subTest(more):
                self.assertEqual(short(model, ("Listed", "c") + more), ("Listed", "c") if want else None)

    def test_the_same_behavior_after_the_order_changes(self):
        """diff 는 내보낸 사건의 인자를 이름으로 견준다(결정 483). 두 구실을 하는 엔티티의 인스턴스는 한 자리이고, 항목은 필드마다 한 자리다."""
        for feature, sent, old, new in (("pick.goethe", "Picked", "Picked(line: cart.fav)", "Picked(line: cart.fav, shelf: cart.shelf)"),
                                        ("listing.goethe", "Listed", "Listed(line: x)", "Listed(line: x, shelf: cart.shelf)")):
            with self.subTest(feature):
                both = [folder(self, self.NAME, "c106").edit(feature, old, new) for _ in range(2)]
                for c, params in zip(both, ("cart, line, shelf", "cart, shelf, line")):
                    c.edit("shop.goethe", f"event {sent}(cart, line)", f"event {sent}({params})")
                res = both[0].run("diff", feature, both[1].path(feature), "--world", self.WORLD)
                self.assertEqual((res["errors"], res["behaviour"]), ([], []))
                self.assertIn("sent-order-changed", [d["code"] for d in res["diagnostics"]])


class CountedTest(Shop):
    NAME, WORLD = "counted", "one.world"
    DAY = ["in Pay order=o1", "in Decline order=o1", "out Cancel order=o1", "in Cancel order=o1"]

    def test_the_first_received_one_reaches_the_row(self):
        """impossible 이라고 한 칸에 손님의 첫 Cancel 이 닿는다. 예전에는 기능이 내보낸 것을 세어 통과했다."""
        res = self.on("check", "void.goethe")
        self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]), (1, ["impossible-reached"]))
        self.assertIsNone(res["evidence"])
        for name in ("loose.goethe", "tick.goethe", "many.goethe"):
            with self.subTest(name):
                self.assertEqual(self.on("check", name)["exit"], 0)

    def test_the_log_with_one_received(self):
        self.assertEqual(self.told("void.goethe", self.DAY), (0, []))
        for name in ("loose.goethe", "tick.goethe"):
            with self.subTest(name):
                self.assertEqual(self.told(name, self.DAY), (0, []))
                self.assertEqual(self.told(name, self.DAY + ["in Cancel order=o1", "out Odd order=o1"]), (1, [BROKEN]))
                self.assertEqual(self.told(name, self.DAY + ["in Cancel order=o1"]), (1, [BROKEN, MISSING]))

    def test_an_implementation_that_counts_the_received(self):
        text = read(self.c.path("service.py"))
        for name in ("loose.goethe", "tick.goethe"):
            with self.subTest(name):
                self.c.write("service.py", text)
                self.assertEqual(self.on("test", name, "--impl", "service.py", *self.SMALL)["exit"], 0)
                self.c.write("service.py", text.replace('        self.state[order] = "Void"\n        return', '        self.state[order] = "Void"\n        self.cancels[order] += 1\n        return'))
                self.assertEqual(self.on("test", name, "--impl", "service.py", *self.SMALL)["exit"], 1)

    def test_only_after_still_reads_both(self):
        """only after 의 사건은 이 기능이 내보낸 것이어도 있은 것이다. 스스로 낸 Cancel 뒤에만 Cancel 을 받는다고 믿는다."""
        self.c.edit("loose.goethe", "A1  Cancel: only after Pay, at most 1 in total", "A1  Cancel: only after Cancel, at most 1 in total")
        self.c.edit("loose.goethe", "| 3 | Paid       | Cancel  | any                 | Void | nothing | nothing  |", "| 3 | Paid       | Cancel  | impossible since A1 |")
        self.assertEqual(self.on("check", "loose.goethe")["exit"], 0)
        self.assertEqual(self.told("loose.goethe", self.DAY), (0, []))

    def test_count_of_still_reads_both(self):
        self.c.edit("loose.goethe", "always\n  none", "always\n  I1  for every order in orders: (count of Cancel(order)) at most 1\n      requires checked")
        res = self.on("check", "loose.goethe")
        self.assertEqual([d["code"] for d in res["diagnostics"] if d["severity"] == "error"], ["invariant-broken"])
        self.c.edit("loose.goethe", "(count of Cancel(order)) at most 1", "(count of Cancel(order)) at most 2")
        self.assertEqual(self.on("check", "loose.goethe")["exit"], 0)

    def test_a_limit_above_the_cap(self):
        """받은 것은 적힌 수까지 세고, 내보낸 것이 상한을 넘어도 그 셈은 흐려지지 않는다."""
        for n in (1, 3, 5):
            with self.subTest(n):
                self.setUp()
                self.c.edit("many.goethe", "at most 1 in total", f"at most {n} in total")
                res = self.on("check", "many.goethe")
                self.assertEqual((res["exit"], {d["params"]["event"] for d in res["diagnostics"] if d["code"] == "saturated"}), (0, {"Pay"}))
                day = ["in Pay order=o1"] + ["in Decline order=o1", "out Cancel order=o1"] * 6 + ["in Cancel order=o1"] * n
                self.assertEqual(self.told("many.goethe", day), (0, []))
                self.assertEqual(self.told("many.goethe", day + ["in Cancel order=o1", "out Odd order=o1"]), (1, [BROKEN]))

    def test_the_other_statements_keep_their_states(self):
        """내보내는 이름이 다르면 칸이 늘지 않는다."""
        for sent, want in (("Cancel", 1), ("Refund", 0)):
            self.setUp()
            self.c.write("loose.goethe", read(self.c.path("loose.goethe")).replace("emitted  : Cancel", "emitted  : " + sent).replace("| Cancel() |", f"| {sent}() |"))
            model = self.model("loose.goethe")
            self.assertEqual((len(model.ridx), len(model.initial()[2]) - len(model.cidx)), (want, want))

    def test_questions_and_diff(self):
        self.assertEqual(self.on("questions", "loose.goethe")["exit"], 0)
        self.assertEqual(self.on("questions", "void.goethe")["exit"], 1)
        new = folder(self, self.NAME, "c106").edit("loose.goethe", "at most 1 in total", "at most 2 in total")
        res = self.on("diff", "loose.goethe", new.path("loose.goethe"))
        self.assertEqual(res["errors"], [])


class SameLineTest(Shop):
    NAME, WORLD = "counted", "one.world"

    def test_if_broken_on_the_line_of_the_assumption(self):
        text = read(self.c.path("loose.goethe"))
        old = "at most 1 in total\n      if broken: drop, emit Odd\n"
        for join, form in (("; ", "same-line"), (", ", "same-line"), (" ", "same-line"), ("; and ", None)):
            with self.subTest(join):
                self.c.write("loose.goethe", text.replace(old, f"at most 1 in total{join}if broken: drop, emit Odd\n"))
                res = self.on("check", "loose.goethe")
                d = res["errors"][0]
                self.assertEqual((res["exit"], d["code"], d["params"].get("form"), d["location"]["line"]), (2, "assumption-form", form, 5))
                if form:
                    self.assertIn("다음 줄에 'if broken: drop, emit Odd' 을(를) 따로 적습니다", d["message"])


if __name__ == "__main__":
    unittest.main()
