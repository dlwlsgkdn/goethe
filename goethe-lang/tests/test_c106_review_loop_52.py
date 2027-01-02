# -*- coding: utf-8 -*-
"""C-106 의 시험: 평가 반복 52바퀴의 되돌림 둘.

1. 표의 대상이 목록의 항목이기도 한 기능이 다른 기능과 로그를 함께 쓴다(52-1, 결정 490). 이 기능이 견주지 않는 줄에서는 대상인 인자도 사전이면 목록의 항목이다.
   예전에는 다른 기능이 그 항목을 내보낸 줄에서 멈추었다. 자료는 fixtures/c106/share 다.
2. if broken 의 경보가 실은 항목의 필드도 그 타입의 값이어야 한다(52-2, 결정 491). 예전에는 글인지 정수인지만 보아, 틀린 구현에 tested 를 남겼다.
   자료는 fixtures/c106/alarm 이다.

  cd goethe-lang
  python3 -m unittest tests.test_c106_review_loop_52
"""
import os
import sys
import unittest

from tests.test_c106_review_loop_51 import BROKEN, MISSING, P, UNEXPECTED, Shop
from tests.test_c42_review_fixes import codes, read
from tests.test_c97_review_loop_35 import log

EACH = "out Each cart=c1 line==" + P
SAID, LOOKED = ["in Say line=p0", "out Told line=p0"], ["in Look line=p0", "out Seen line=p0 need==1"]
ASK = ["in Ask line=p0"]


class SharedTest(Shop):
    NAME, WORLD = "share", "one.world"

    def view(self, items, want):
        with self.subTest(items):
            self.assertEqual(self.told("view.goethe", items), want)

    def test_both_features_read_the_log(self):
        """Split 은 항목을 사전으로 내보내고 View 의 대상은 그 엔티티다. 예전에는 View 가 2 였고, 이름으로 적으면 Split 이 1 이었다."""
        for feature in ("split.goethe", "view.goethe"):
            with self.subTest(feature):
                self.assertEqual(self.on("check", feature)["exit"], 0)
                res = self.on("monitor", feature, self.c.path("both.jsonl"))
                self.assertEqual((res["exit"], res["errors"], res["findings"]), (0, [], []))
                self.assertEqual([(x["kind"], x["outputs"]) for x in res["skipped"]], [("unemitted", 2 if feature == "split.goethe" else 1)])
                audit = self.on("audit", feature)
                self.assertEqual(audit["voids"], [])
                self.assertNotIn("monitored-stopped", codes(audit))
        self.assertEqual(self.on("monitor", "split.goethe", self.c.path("named.jsonl"))["exit"], 1)
        self.assertEqual(self.on("monitor", "view.goethe", self.c.path("named.jsonl"))["exit"], 0)

    def test_every_line_that_is_not_compared(self):
        """emitted 에 없는 출력은 어디서든, 제 사건은 받지 않는 사건이나 넘긴 칸 뒤에서, 그리고 받지 않는 사건의 줄."""
        for items in ([EACH] + SAID + LOOKED, SAID + [EACH] + LOOKED, SAID + LOOKED + [EACH],
                      ["in Each cart=c1 line==" + P] + SAID + LOOKED,
                      SAID + ["in Go cart=c1", "out Told line==" + P] + LOOKED,
                      SAID + ASK + ["out Told line==" + P] + LOOKED):
            self.view(items, (0, []))
        for line in ('{"sku":"a"}', '{"sku":"a","need":"1"}', "3"):        # 어휘의 선언에 맞는 꼴이 아니다
            with self.subTest(line):
                self.assertEqual(self.told("view.goethe", ["out Each cart=c1 line==" + line])[:2], (2, 1))

    def test_a_compared_line_still_needs_the_name(self):
        """결정 488 의 1 은 견주는 줄에서 그대로다. 그 걸음이 요구한 경보는 넘긴 칸 뒤에서도 견준다(결정 476)."""
        self.view(SAID[:1] + ["out Told line==" + P], (2, 2, "entity"))
        self.view(["out Told line==" + P], (2, 1, "entity"))
        self.view(["in Look line==" + P], (2, 1, "entity"))
        self.c.edit("view.goethe", "Look: only after", "Look, Ask: only after")
        self.view(ASK + ["out Left line=p0 n==1"], (1, [BROKEN]))
        self.assertEqual(self.monitor("view.goethe", ASK + ["out Left line==" + P + " n==1"])["errors"][0]["params"]["why"], "entity")

    def test_an_item_is_no_instance_for_only_after(self):
        """항목은 어느 인스턴스도 가리키지 않으므로 only after 의 셈에 들지 않는다. 이름이면 든다."""
        for before in (["in Go cart=c1"], ASK):
            self.view(before + ["out Told line=p0"] + LOOKED, (0, []))
            self.view(before + ["out Told line==" + P] + LOOKED, (1, [BROKEN, MISSING]))

    def test_an_effect_reads_the_item(self):
        """선반 s 에는 1 이 있고 한계는 9 다. 효과는 항목에 적힌 need 를 읽고, 그 값은 타입의 값이어야 한다(결정 465, 468)."""
        for need, want in ((8, (0, [])), (9, (2, 1, "unemitted")), (10, (2, 1, "unemitted"))):
            self.view(['out Used shelf=s line=={"sku":"a","need":%d}' % need] + SAID + LOOKED, want)
        self.view(["out Used shelf=s line=p0"] + SAID + LOOKED, (0, []))

    def test_an_effect_cannot_change_an_item(self):
        """효과의 대상이 그 인자이면 이름은 그 인스턴스의 수를 바꾸고, 항목이면 바꿀 것이 없어 그 줄에서 멈춘다."""
        self.c.edit("shop.goethe", "need : Num\n", "need : Num (changes)\n")
        self.c.write("shop.goethe", read(self.c.path("shop.goethe")) + "event Grow(line)\n  effect: line.need increases by 1\n")
        self.view(["out Grow line=p0"] + SAID + ["in Look line=p0", "out Seen line=p0 need==2"], (0, []))
        res = self.monitor("view.goethe", ["out Grow line==" + P] + SAID + LOOKED)
        self.assertEqual(res["exit"], 2)
        self.assertIn("효과(line.need increases by 1)를 수에 반영하지 못합니다: 효과로 목록의 항목을 바꿀 수는 없습니다. 이 진술이", res["errors"][0]["message"])


class AlarmTest(Shop):
    NAME, WORLD = "alarm", "one.world"
    #        항목의 sku, need, 값 k, 맞는가. 범위의 목록에 있는 항목(a, 1)이어야 하지는 않는다
    CASES = (("a", 1, 1, True), ("z", 9, 9, True), ("a", 0, 0, True), ("a", 10, 1, False), ("a", 99, 1, False), ("a", -1, 1, False), ("a", 1, 99, False))

    def test_a_class(self):
        text = read(self.c.path("service.py"))
        for sku, need, k, ok in self.CASES:
            with self.subTest((sku, need, k)):
                self.c.write("service.py", text.replace('ITEM, K = ("a", 1), 1', f"ITEM, K = {(sku, need)!r}, {k}"))
                res = self.on("test", "alarm.goethe", "--impl", "service.py", *self.SMALL)
                self.assertEqual((res["exit"], res["errors"]), (0 if ok else 1, []))
                self.assertEqual(res["mismatch"] is None, ok)

    def test_a_log(self):
        for sku, need, k, ok in self.CASES:
            line = ["in Fix cart=c1", 'out Oh cart=c1 line=={"sku":"%s","need":%d} k==%d' % (sku, need, k)]
            with self.subTest(line):
                self.assertEqual(self.told("alarm.goethe", line), (1, [BROKEN]) if ok else (2, 2, "value-sent"))
        res = self.monitor("alarm.goethe", ["in Fix cart=c1", 'out Oh cart=c1 line=={"sku":"a","need":99} k==1'])
        self.assertIn("내보낸 사건 Oh 의 line.need 값 99 은(는) 타입 Num 의 값(0~9)이 아닙니다", res["errors"][0]["message"])

    def test_an_adapter(self):
        text = read(self.c.path("adapter.txt"))
        for sku, need, k, ok in self.CASES:
            with self.subTest((sku, need, k)):
                self.c.write("adapter", f"#!{sys.executable}\n" + text.replace("ITEM", repr({"sku": sku, "need": need})).replace("VALUE", str(k)))
                os.chmod(self.c.path("adapter"), 0o755)
                res = self.on("test", "alarm.goethe", "--impl", self.c.path("adapter"), *self.SMALL)
                self.assertEqual((res["exit"], res["errors"]), (0 if ok else 1, []))

    def test_a_row_still_says_the_item(self):
        """행이 내보낸 항목은 전처럼 그 항목이어야 한다. 타입의 값이라는 것으로 넉넉해지지 않는다."""
        self.c.edit("alarm.goethe", "| Did(k: 1) |", "| for every x in cart.lines: Oh(line: x, k: 1) |")
        self.c.edit("alarm.goethe", "emitted  : Oh, Did", "emitted  : Oh")
        for need, want in ((1, (0, [])), (2, (1, [UNEXPECTED, MISSING]))):
            with self.subTest(need):
                self.assertEqual(self.told("alarm.goethe", ["in Go cart=c1", 'out Oh cart=c1 line=={"sku":"a","need":%d} k==1' % need]), want)


if __name__ == "__main__":
    unittest.main()
