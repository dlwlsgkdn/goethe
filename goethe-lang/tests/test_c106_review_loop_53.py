# -*- coding: utf-8 -*-
"""C-106 의 시험: 평가 반복 53바퀴의 되돌림 둘. 뿌리가 같다. 검사기가 수 타입의 필드만 타입에 대고, 열거와 예·아니오 필드는 타입이 없는 것처럼 지나갔다(결정 494).

1. if broken 의 경보, 받지 않는 수신 사건, 견주지 않은 출력의 효과가 싣는 목록의 항목(53-1). 예전에는 틀린 구현에 tested 를 남기고 틀린 로그를 읽었다.
2. 범위 파일의 '<이름> x <수>' 에 적은 이름(53-2). 예전에는 낱말을 잘못 적어도 읽어, 그 항목을 보는 불변식을 시험하지 않고 checked 를 남겼다.

자료는 fixtures/c106/closed 다. 타입이 값을 정하지 않는 이름(Name, 다른 엔티티)은 전처럼 보지 않는다(결정 327 의 5).

  cd goethe-lang
  python3 -m unittest tests.test_c106_review_loop_53
"""
import json
import os
import sys
import unittest

from tests.test_c106_review_loop_51 import Shop
from tests.test_c42_review_fixes import read


class Closed(Shop):
    NAME, WORLD = "closed", "one.world"
    LINE, MARK, TAG = {"size": "Small", "need": 1}, {"fresh": "yes", "need": 1}, {"hue": "Red", "loose": "no"}
    #        바꾸는 것, 맞는가, 타입 밖일 때 monitor 의 글
    CASES = ((("LINE", "size", "Large"), True, ""), (("MARK", "fresh", "no"), True, ""), (("TAG", "hue", "Blue"), True, ""), (("TAG", "loose", "yes"), True, ""),
             (("LINE", "size", "Huge"), False, "line.size 값 Huge 은(는) 타입 Size 의 값(Small, Large)이 아닙니다"),
             (("LINE", "size", "yes"), False, "line.size 값 yes 은(는) 타입 Size 의 값(Small, Large)이 아닙니다"),
             (("LINE", "need", 99), False, "line.need 값 99 은(는) 타입 Num 의 값(0~9)이 아닙니다"),
             (("MARK", "fresh", "maybe"), False, "mark.fresh 값 maybe 은(는) 타입 Flag 의 값(yes, no)이 아닙니다"),
             (("TAG", "hue", "Green"), False, "tag.hue 값 Green 은(는) 타입 one of Red, Blue 의 값(Red, Blue)이 아닙니다"),
             (("TAG", "loose", "maybe"), False, "tag.loose 값 maybe 은(는) 타입 yes or no 의 값(yes, no)이 아닙니다"))

    def items(self, change):
        """세 항목 가운데 하나의 필드 하나를 바꾼 것."""
        which, field, value = change
        out = {"LINE": dict(self.LINE), "MARK": dict(self.MARK), "TAG": dict(self.TAG)}
        out[which][field] = value
        return out


class AlarmTest(Closed):
    def test_a_class(self):
        text = read(self.c.path("service.py"))
        for change, ok, _ in self.CASES:
            with self.subTest(change):
                line, mark, tag = (tuple(x.values()) for x in self.items(change).values())
                self.c.write("service.py", text.replace('LINE, MARK, TAG = ("Small", 1), ("yes", 1), ("Red", "no")', f"LINE, MARK, TAG = {line!r}, {mark!r}, {tag!r}"))
                res = self.on("test", "order.goethe", "--impl", "service.py", *self.SMALL)
                self.assertEqual((res["exit"], res["errors"]), (0 if ok else 1, []))
                self.assertEqual(res["mismatch"] is None, ok)

    def test_an_adapter(self):
        text = read(self.c.path("adapter.txt"))
        for change, ok, _ in self.CASES:
            with self.subTest(change):
                body = text
                for name, item in self.items(change).items():
                    body = body.replace(f"={name}", f"={item!r}")
                self.c.write("adapter", f"#!{sys.executable}\n" + body)
                os.chmod(self.c.path("adapter"), 0o755)
                res = self.on("test", "order.goethe", "--impl", self.c.path("adapter"), *self.SMALL)
                self.assertEqual((res["exit"], res["errors"]), (0 if ok else 1, []))

    def test_a_log(self):
        """기능이 견주는 경보 셋. 타입 밖의 값을 실은 줄에서 멈춘다."""
        for change, ok, said in self.CASES:
            line, mark, tag = (json.dumps(x, separators=(",", ":")) for x in self.items(change).values())
            log = ["in Pack cart=c1", "out Uh cart=c1 mark==" + mark + " ok=yes", "out Eh cart=c1 tag==" + tag, "in Fix cart=c1", "out Oh cart=c1 line==" + line + " top=Small"]
            with self.subTest(change):
                res = self.monitor("order.goethe", log)
                if ok:
                    self.assertEqual((res["exit"], [x["code"] for x in res["findings"]]), (1, ["assumption-broken"] * 2))
                else:
                    self.assertEqual((res["exit"], res["errors"][0]["params"]["why"], res["errors"][0]["location"]["line"]),
                                     (2, "value-sent", {"LINE": 5, "MARK": 2, "TAG": 3}[change[0]]))
                    self.assertIn(said, res["errors"][0]["message"])


class OtherLinesTest(Closed):
    def test_an_event_this_feature_does_not_receive(self):
        """결정 468 의 2: 받지 않는 수신 사건도 값의 꼴과 타입은 본다."""
        for change, ok, said in self.CASES:
            if change[0] == "TAG":
                continue
            item = json.dumps(self.items(change)[change[0]], separators=(",", ":"))
            with self.subTest(change):
                res = self.monitor("order.goethe", ["in Other line==" + item if change[0] == "LINE" else "in Mine tray=t mark==" + item + " size=Small"])
                self.assertEqual(res["exit"], 0 if ok else 2)
                if not ok:
                    self.assertIn(said, res["errors"][0]["message"])

    def test_an_effect_of_an_output_that_is_not_compared(self):
        """결정 465 의 3: 효과가 읽는 항목이 타입 밖이면 그 효과를 셈할 수 없다."""
        for change, ok, said in self.CASES:
            if change[0] != "LINE":
                continue
            item = json.dumps(self.items(change)["LINE"], separators=(",", ":"))
            with self.subTest(change):
                res = self.monitor("order.goethe", ["out Used shelf=s line==" + item, "in Go cart=c1", "out Did cart=c1 k==2"])
                self.assertEqual(res["exit"], 0 if ok else 2)
                if not ok:
                    self.assertIn(said, res["errors"][0]["message"])

    def test_an_output_that_is_not_compared_is_only_read(self):
        """결정 468 의 3: 견주지 않은 출력은 꼴만 본다. 효과가 읽지 않는 항목은 수든 낱말이든 타입에 대지 않는다."""
        for item in ('{"fresh":"maybe","need":1}', '{"fresh":"yes","need":99}'):
            with self.subTest(item):
                self.assertEqual(self.monitor("order.goethe", ["out Mine tray=t mark==" + item + " size=Huge"])["exit"], 0)


class WorldTest(Closed):
    def world(self, cart="top Small, at s, Small x 1", tray="yes x 2"):
        self.c.write("one.world", f"world one\n  shelf s: used 1\n  cart c1: {cart}\n  tray t: {tray}\n")
        return self.on("check", "order.goethe")

    def broken(self, res):
        return [(x["code"], x["who"]) for x in res["exploration"]["problems"]]

    def test_the_name_of_an_item(self):
        self.assertEqual(self.world()["exit"], 0)
        res = self.world("top Small, at s, Small x 1, Large x 2")       # 바르게 적은 것은 그대로 읽는다
        self.assertEqual((res["exit"], self.broken(res)), (1, [("invariant-broken", "I1")]))
        res = self.world(tray="yes x 2, no x 1")
        self.assertEqual((res["exit"], self.broken(res)), (1, [("invariant-broken", "I2")]))
        for cart, tray, line, said in (("top Small, at s, Lrage x 2", "yes x 2", 3, "필드 size 의 값 Lrage 이(가) 어휘에 없습니다"),
                                       ("top Small, at s, Small x 1, yes x 2", "yes x 2", 3, "필드 size 의 값 yes 이(가) 어휘에 없습니다"),
                                       ("top Lrage, at s, Small x 1", "yes x 2", 3, "필드 top 의 값 Lrage 이(가) 어휘에 없습니다"),
                                       ("top Small, at s, Small x 1", "maybe x 2", 4, "필드 fresh 은(는) 예·아니오 값이라 yes 나 no 를 적습니다. maybe 은(는) 받지 않습니다"),
                                       ("top Small, at s, Small x 1", "yes x 2, Small x 1", 4, "필드 fresh 은(는) 예·아니오 값이라 yes 나 no 를 적습니다")):
            with self.subTest((cart, tray)):
                res = self.world(cart, tray)
                self.assertEqual((res["exit"], [e["location"]["line"] for e in res["errors"]]), (2, [line]))
                self.assertIn(said, res["errors"][0]["message"])

    def test_a_function_reads_the_same_world(self):
        self.c.write("same.goethe", "function Same(n: Num) : Num                  uses Shop  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n  n\n"
                                     "always\n  I1  result equals n\n      requires checked\n")
        for name, want in (("Small", 0), ("Lrage", 2)):
            with self.subTest(name):
                self.c.write("one.world", f"world one\n  cart c1: top Small, at s, {name} x 1\n  shelf s: used 1\n  values Num: 0, 1, 4\n")
                self.assertEqual(self.on("check", "same.goethe")["exit"], want)

    def test_a_plain_name_is_still_free(self):
        self.c.edit("shop.goethe", "  size : Size\n", "  size : Name\n")
        self.c.edit("order.goethe", "for every x in cart.lines: not (x.size equals Large)", "for every x in cart.lines: x.need at most 9")
        self.assertEqual(self.world("top Small, at s, anything x 2")["exit"], 0)
        res = self.monitor("order.goethe", ['in Other line=={"size":"anything","need":1}'])
        self.assertEqual(res["exit"], 0)


if __name__ == "__main__":
    unittest.main()
