# -*- coding: utf-8 -*-
"""C-108 의 시험: 평가 반복 55바퀴의 발견 셋과 그 이웃 하나.

1. Python 클래스의 구현이 목록의 항목의 수를 True 나 2.0 으로 돌려주어도 맞음이던 것(55-1, 결정 498).
2. 어휘나 범위가 함께 바뀌면 diff 가 같은 예시의 충돌을 자체 검사와 충돌에 두 번 적던 것(55-2, 결정 484의 4).
3. 이름의 자리에 온 True, False, None 이 그 이름의 글과 같아, test 가 어긋났다는 두 줄이 같은 글이던 것(55-3). 자리와 값의 꼴을 모두 짝지어 본다.
4. 이웃: 수나 글이 아닌 객체의 __repr__ 이 이름과 같은 글이면 맞음이던 것(결정 499).
자료는 fixtures/c108 의 items, told, named 다.

  cd goethe-lang
  python3 -m unittest tests.test_c108_review_loop_55
"""
import io
import json
import os
import unittest

from tests.test_c106_review_loop_51 import Shop
from tests.test_c42_review_fixes import read
from tests.test_c94_review_loop_32 import folder
from goethe_lang.fmt import describe
from goethe_lang.fn_examples import answer_text
from goethe_lang.fn_impl import said
from goethe_lang.function import load as load_unit
from goethe_lang.impl import compare, shown, told, typed
from goethe_lang.implhost import _call
from goethe_lang.ir import NV


class Case(Shop):
    def setUp(self):
        self.c = folder(self, self.NAME, "c108")

    def tried(self, feature, impl="service.py"):
        """(종료 코드, 구현이 한 것의 글, 장부에 tested 가 남았는가)."""
        res = self.on("test", feature, "--impl", self.c.path(impl), *self.SMALL)
        ledger = self.c.path(".goethe-evidence.json")
        left = os.path.exists(ledger) and '"tested"' in read(ledger)
        return res["exit"], res["mismatch"] and res["mismatch"]["params"]["actual"], left


class ItemNumberTest(Case):
    """55-1. 행은 카트의 항목 a x 1, b x 2 마다 Put 을, 그리고 Say(k: 1) 을 낸다."""
    NAME, WORLD = "items", "two.world"
    SAID = "c1: Open → Shut, emits Put(c1, a, {}), Put(c1, b, {}), Say(c1, k: {})"

    def put(self, a, b, k="1"):
        self.setUp()
        self.c.edit("service.py", '{"a": 1, "b": 2}, 1', f'{{"a": {a}, "b": {b}}}, {k}')
        return self.tried("pack.goethe")

    def test_only_an_integer_is_the_number(self):
        self.assertEqual(self.put("1", "2"), (0, None, True))
        for a, b, want in (("True", "2", ("true", "2")), ("1", "2.0", ("1", "2.0")), ("1.0", "2", ("1.0", "2")), ("True", "2.0", ("true", "2.0")), ('"1"', "2", ('"1"', "2"))):
            with self.subTest(a=a, b=b):
                self.assertEqual(self.put(a, b), (1, self.SAID.format(*want, 1), False))

    def test_the_value_of_an_event(self):
        """사건의 값은 전에도 그랬다."""
        for k in ("True", "1.0"):
            with self.subTest(k):
                self.assertEqual(self.put("1", "2", k), (1, self.SAID.format(1, 2, json.dumps(eval(k))), False))

    def test_a_feature_that_sends_no_values(self):
        """값을 싣는 사건이 없는 기능은 구현의 출력을 다른 길로 견준다."""
        for a, b, code in (("1", "2", 0), ("True", "2", 1), ("1", "2.0", 1)):
            with self.subTest(a=a, b=b):
                self.setUp()
                self.c.edit("shop.goethe", "event Say(cart, k: Num)\n", "")
                self.c.edit("pack.goethe", ", Say(k: 1)", "")
                self.c.edit("pack.goethe", "Put, Say", "Put")
                self.c.edit("service.py", ' + [("Say", cart, {"k": K})]', "")
                self.c.edit("service.py", '{"a": 1, "b": 2}', f'{{"a": {a}, "b": {b}}}')
                self.assertEqual(self.tried("pack.goethe")[0], code)

    def test_the_item_of_an_alert(self):
        """if broken 의 경보에 실은 항목은 전에도 그랬다(결정 491)."""
        self.WORLD = "one.world"
        for need, code in (("1", 0), ("True", 1), ("1.0", 1)):
            with self.subTest(need):
                self.c = folder(self, "alarm", "c106")
                self.c.edit("service.py", 'ITEM, K = ("a", 1), 1', f'ITEM, K = ("a", {need}), 1')
                self.assertEqual(self.tried("alarm.goethe")[0], code)

    def test_what_observe_returns_is_compared_by_value(self):
        """observe() 가 돌려준 1.0 과 True 는 전처럼 1 이다(결정 248의 6)."""
        self.NAME, self.WORLD = "named", "one.world"
        for n in ("1", "1.0", "True"):
            with self.subTest(n):
                self.setUp()
                self.c.edit("service.py", '["tag"], 1\n', f'["tag"], {n}\n')
                self.assertEqual(self.tried("order.goethe")[0], 0)


class TwiceTest(Case):
    """55-2. 예시 E1 은 Go 뒤의 상태를, E2 는 Add 뒤의 수를 답했다. 범위는 폴더마다의 small.world 다."""
    NAME = "told"
    SPARE = {"shop.goethe": [("event Go(cart)", "event Go(cart)\nevent Spare(cart)")]}
    MORE = {"small.world": [("need 2", "need 2\n  cart c2: need 1")]}
    FIELD = {"shop.goethe": [("need  : Num", "need  : Num\n  more  : Num")], "small.world": [("need 2", "need 2, more 1")]}
    MOST = {"most.goethe": [(": 3", ": 3\n  when n more than 9: 2")]}
    FALSE = ("any                            | Shut", "any                            | Open")
    NO_ROW = ("k at most Most(n: cart.need)", "k at most 2")
    TWO = ("k more than Most(n: cart.need)", "k at least 3")
    OUT = ("cart.sum becomes k", "cart.sum becomes k times 9 since guard")

    def diff(self, changed, *rows):
        """({자체 검사에 적은 예시: 까닭}, {충돌로 적은 예시: 까닭}, 종료 코드, 예시 밖의 자체 검사)."""
        self.setUp()
        os.mkdir(self.c.path("new"))
        for name in os.listdir(self.c.dir):
            if name.endswith((".goethe", ".world")):
                text = read(self.c.path(name))
                for old, new in [*changed.get(name, ()), *(rows if name == "cart.goethe" else ())]:
                    self.assertEqual(text.count(old), 1, old)
                    text = text.replace(old, new)
                self.c.write("new/" + name, text)
        res = self.c.run("diff", "cart.goethe", self.c.path("new/cart.goethe"))
        own = [d for d in res["self_check"] if d["code"] == "example-conflict"]
        both = [{d["params"]["id"]: d["params"].get("detail") for d in ds} for ds in (own, res["conflicts"])]
        self.assertEqual(sum(d["code"] == "example-conflict" for d in res["diagnostics"]), len(own) + len(res["conflicts"]))
        return (*both, res["exit"], [d["code"] for d in res["self_check"] if d["code"] != "example-conflict"])

    def test_a_conflict_is_told_once(self):
        """무엇이 함께 바뀌든 진술만 바꾼 때와 같다."""
        for row, sid in ((self.FALSE, "E1"), (self.NO_ROW, "E2"), (self.TWO, "E2"), (self.OUT, "E2")):
            alone = self.diff({}, row)
            self.assertEqual((alone[0], list(alone[1]), alone[2]), ({}, [sid], 1))
            for changed in (self.SPARE, self.MORE, self.FIELD, self.MOST, {**self.SPARE, **self.MORE}):
                with self.subTest(row[1], changed=list(changed)):
                    self.assertEqual(self.diff(changed, row)[:3], alone[:3])

    def test_no_conflict(self):
        for changed in ({}, self.SPARE, self.MORE, self.MOST):
            self.assertEqual(self.diff(changed), ({}, {}, 0, []))

    def test_the_conflict_alone_still_fails(self):
        """자체 검사에 남는 것이 없어도 종료 코드는 1 이다."""
        for changed in (self.SPARE, self.MORE):
            self.assertEqual(self.diff(changed, ("cart.sum becomes k", "cart.sum becomes 1")), ({}, {"E2": None}, 1, []))

    def test_another_reason_is_still_told(self):
        """이전 범위에서는 맞는 행이 없고 새 범위에서는 expect 가 거짓이다. 둘은 다른 말이라 둘 다 적는다."""
        need = {"small.world": [("need 2", "need 3")]}
        row = (("k at most Most(n: cart.need)", "k at most cart.need"), ("cart.sum becomes k", "cart.sum becomes 1"))
        own, told_, code, _ = self.diff(need, *row)
        self.assertEqual((own, list(told_), code), ({"E2": None}, ["E2"], 1))
        self.assertIn("맞는 행이 없습니다", told_["E2"])

    def test_a_step_that_neither_side_answers(self):
        """이전 진술도 답하지 않던 걸음은 충돌의 까닭으로 적지 않고 자체 검사가 두 진술에서 저마다 말한다(결정 486). 새 진술의 것은 충돌로 이미 적었다."""
        def told_(changed):
            self.setUp()
            self.c.edit("cart.goethe", *self.NO_ROW)
            os.mkdir(self.c.path("new"))
            for name in ("shop.goethe", "cart.goethe", "most.goethe", "small.world"):
                text = read(self.c.path(name))
                for old, new in changed.get(name, ()):
                    text = text.replace(old, new)
                self.c.write("new/" + name, text)
            res = self.c.run("diff", "cart.goethe", self.c.path("new/cart.goethe"))
            own = [os.path.dirname(d["location"]["file"])[-3:] == "new" for d in res["self_check"] if d["code"] == "example-conflict"]
            return own, [(d["params"]["id"], d["params"].get("detail")) for d in res["conflicts"]], res["exit"]
        for changed in ({}, self.SPARE, self.MORE, self.FIELD):
            with self.subTest(changed=list(changed)):
                self.assertEqual(told_(changed), ([False], [("E2", None)], 1))

    def test_an_example_of_the_new_side_only(self):
        """새 진술에만 있거나 expect 를 바꾼 예시의 어긋남은 자체 검사에 적는다."""
        for changed in ({}, self.SPARE, self.MORE):
            self.assertEqual(self.diff(changed, ("c1.sum equals 3", "c1.sum equals 4"))[:3], ({"E2": None}, {}, 1))
            self.assertEqual(self.diff(changed, ("  E1  trace: Go(c1)\n      expect: c1.state equals Shut\n",
                                                 "  E1  trace: Go(c1)\n      expect: c1.state equals Shut\n  E9  trace: Go(c1)\n      expect: c1.state equals Open\n"))[:3], ({"E9": None}, {}, 1))


VALUES = ("1", 1, 2, 1.0, 2.5, True, False, None, float("nan"), float("inf"), 7, 8, "7", "8", "true", "false", "null", "None", "True", "NaN", "Infinity", "Off", "", "a b", "true, 1", "k: 1",
          [], ["true"], [1], {}, {"true": 1}, "refused Bad")


class SameLineTest(Case):
    """55-3. 어긋났으면 진술이 요구하는 것과 구현이 한 것이 다른 글이다. 카트마다 태그와 선반의 이름이 수나 JSON 의 낱말과 같은 글이다.
    행은 카트의 항목 하나에 Did(<태그>, 1, <선반>, k: 1, lv: <태그>) 를 내고 seen 을 그 태그로, n 을 1 로 바꾼다."""
    NAME, WORLD = "named", "one.world"
    PLACES = ("instance", "tag", "need", "shelf", "k", "lv")

    def setUp(self):
        super().setUp()
        self.m = self.model("order.goethe")

    def steps(self):
        st = self.m.initial()
        for cart in self.m.order_ids:
            r = self.m.step(st, "Go", cart)
            (name, *at, k, lv), = r.em
            states, dyn = self.m.observe(r.st)
            yield cart, st, r, dict(zip(self.PLACES, (*at, k.value, lv.value))), {k: dict(v) for k, v in dyn.items()}

    def sent(self, x):
        return [["Did", x["instance"], x["tag"], x["need"], x["shelf"], {"k": x["k"], "lv": x["lv"]}]]

    def both(self, cart, st, r, got, obs):
        """(진술이 요구하는 것, 구현이 한 것). 구현의 답은 JSON 을 거친다."""
        got, obs = json.loads(json.dumps([got, obs]))
        return describe(self.m, st, r, cart).split("  (")[0], compare(self.m, r, got, obs, pre=(st, cart))

    def test_each_place_of_an_event(self):
        for cart, st, r, right, obs in self.steps():
            self.assertIsNone(self.both(cart, st, r, self.sent(right), obs)[1])
            for place in self.PLACES:
                for v in VALUES:
                    with self.subTest(cart=cart, place=place, v=v):
                        want, have = self.both(cart, st, r, self.sent(dict(right, **{place: v})), obs)
                        if typed(v) == typed(right[place]):
                            self.assertIsNone(have)
                        else:
                            self.assertIsNotNone(have)
                            self.assertNotEqual(have, want)

    def test_each_place_of_the_state(self):
        """상태만 다르면 글이 다르다고 말한다. 내보낸 사건도 다르면 바뀐 상태를 함께 적는데, 그 글도 갈린다."""
        for cart, st, r, right, obs in self.steps():
            for field, was in (("seen", "Off"), ("n", 0)):
                for v in VALUES:
                    state = json.loads(json.dumps(obs))
                    want = state["Cart." + field][cart]
                    state["Cart." + field][cart] = v
                    with self.subTest(cart=cart, field=field, v=v):
                        need, have = self.both(cart, st, r, self.sent(right), state)
                        self.assertEqual(have is None, v == want)
                        self.assertNotEqual(have, need)
                        need, have = self.both(cart, st, r, self.sent(dict(right, k=2)), state)
                        said_ = f"{field} {was} → {want}, "
                        self.assertIn(said_, need)
                        if typed(v) == typed(want):
                            self.assertIn(said_, have)
                        else:
                            self.assertNotIn(said_, have)

    def test_the_result_of_a_function(self):
        for name, wants in (("echo.goethe", ("Off", "true", "null", "None", "NaN", "7")), ("pass.goethe", (0, 1, 2, 7))):
            f, _ = load_unit(self.c.path(name), self.c.path(self.WORLD))
            for given in wants:
                want = f.answer((given,))
                self.assertEqual(want, ("value", given))
                for v in VALUES:
                    with self.subTest(name, given=given, v=v):
                        have, text = said(f, _call(lambda x: x, {"x": v}, io.StringIO()))
                        self.assertEqual(have == want, typed(v) == typed(given))
                        self.assertEqual(text == answer_text(want), have == want)

    def test_the_rule(self):
        object_ = "{} (수나 글이 아닌 객체)"
        for v, kind, want in ((True, "word", object_.format(True)), (False, "word", object_.format(False)), (None, "word", object_.format(None)), (7, "word", "수 7"), (2.0, "word", "수 2.0"),
                              (float("nan"), "word", "수 NaN"), ([], "word", "[]"), ({"a": 1}, "word", '{"a": 1}'), ("true", "word", "true"), (True, "number", "true"), (2.0, "number", "2.0"),
                              (None, "number", "null"), (2, "number", "2")):
            with self.subTest(v=v, kind=kind):
                self.assertEqual(told(v, kind), want)

    def test_a_place_without_a_type(self):
        """목록의 항목이면서 이름 있는 인스턴스도 있는 엔티티는 필드가 수 하나면 그 자리가 이름인지 수인지 선언으로 모른다(결정 488). 사건의 이름이나 사전의
        열쇠에 쉼표를 넣은 것도 있다. 두 글이 같으면 돌려준 것을 JSON 으로 적는다."""
        self.c.edit("shop.goethe", "entity Shelf\n", "entity Lone\n  n : Num\n\nentity Box\n  lones : list of Lone\n\nentity Shelf\n")
        self.c.write("shop.goethe", read(self.c.path("shop.goethe")) + "\nevent Put(cart, lone)\n")
        m = self.model("order.goethe")
        self.assertEqual(shown([("Put", "c1", 3)], m, {}, [("Put", "c1", "3")]), '["Put", "c1", 3]')
        self.assertEqual(shown([("Put", "c1", 3)], m, {}, [("Put", "c1", "4")]), "Put(c1, 3)")
        self.assertEqual(shown([("A(c1), B", "c1")], m, {}, [("A", "c1"), ("B", "c1")]), '["A(c1), B", "c1"]')
        self.assertEqual(shown([("Did", "c1", {"k: 1, lv": "Off"})], m, {"Did": [("k", "number"), ("lv", "word")]}, [("Did", "c1", NV("k", 1), NV("lv", '"Off"'))]),
                         '["Did", "c1", {"k: 1, lv": "Off"}]')


class SameLineCommandTest(Case):
    """55-3 을 명령으로."""
    NAME, WORLD = "named", "one.world"

    def test_the_command(self):
        for old, new, actual in (("return self.carts[cart][\"tag\"]", 'return {"true": True, "null": None}.get(self.carts[cart]["tag"], self.carts[cart]["tag"])',
                                  "c1: seen Off → true, n 0 → 1, emits Did(c1, true, 1, false, k: 1, lv: True (수나 글이 아닌 객체))"),
                                 ('self.carts[cart]["at"],', 'self.carts[cart]["at"] != "false" and self.carts[cart]["at"],',
                                  "c1: seen Off → true, n 0 → 1, emits Did(c1, true, 1, False (수나 글이 아닌 객체), k: 1, lv: true)")):
            with self.subTest(new):
                self.setUp()
                self.c.edit("service.py", old, new)
                self.assertEqual(self.tried("order.goethe"), (1, actual, False))

    def test_a_right_one(self):
        self.assertEqual(self.tried("order.goethe")[0], 0)


PROTOTYPE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prototype")
LIKE = '''

import enum


class Word:
    """글이 아닌 객체. 찍으면 text 다."""
    def __init__(self, text):
        self.text = text

    def __repr__(self):
        return self.text


class Plain(enum.Enum):
    def __repr__(self):
        return self.value


class Text(str, enum.Enum):
    def __repr__(self):
        return "다른 글"


class Sub(str):
    def __repr__(self):
        return "다른 글"
    __str__ = __repr__


def plain(text):
    return Plain("P", {"A": text}).A


def text(text):
    return Text("T", {"A": text}).A


def number(n):
    return enum.IntEnum("N", {"A": n}).A
'''


class ObjectTest(Case):
    """결정 499. 수나 글이 아닌 객체는 그 글이 이름과 같아도 이름이 아니다. 글이나 정수를 물려받은 객체는 그 글이고 수다. 구현은 다른 프로세스에서 돈다."""
    NAME = "named"
    OBJECTS, TEXTS = ("Word", "plain"), ("text", "Sub")
    SAYS = " (수나 글이 아닌 객체)"

    def put(self, name, world, feature, *edits, owner="c108"):
        self.NAME, self.WORLD = name, world
        self.c = folder(self, name, owner)
        for old, new in edits:
            self.c.edit("service.py", old, new)
        self.c.write("service.py", LIKE + read(self.c.path("service.py")))
        return self.tried(feature)

    def each(self, place, want, *where):
        """place 는 (옛 글, {} 에 만드는 함수를 넣을 새 글). want 는 객체일 때의 글이다."""
        old, new = place
        for make in self.OBJECTS:
            with self.subTest(new, make=make):
                self.assertEqual(self.put(*where[:3], (old, new.format(make)), **dict(where[3:])), (1, want, False))
        for make in self.TEXTS:
            with self.subTest(new, make=make):
                self.assertEqual(self.put(*where[:3], (old, new.format(make)), **dict(where[3:])), (0, None, True))

    def test_each_place_of_an_event(self):
        where = "named", "one.world", "order.goethe"
        line = "c1: seen Off → true, n 0 → 1, emits Did(c1{}, true{}, 1, false{}, k: 1, lv: true{})"
        for k, place in enumerate((('("Did", cart, tag', '("Did", {}(cart), tag'), ("cart, tag, need", "cart, {}(tag), need"), ('self.carts[cart]["at"], {', '{}(self.carts[cart]["at"]), {{'),
                                   ('"lv": self.tag(cart)', '"lv": {}(self.tag(cart))'))):
            self.each(place, line.format(*(self.SAYS if i == k else "" for i in range(4))), *where)
        self.each(('("Did", cart', '({}("Did"), cart'), "c1: seen Off → true, n 0 → 1, emits Did" + self.SAYS + "(c1, true, 1, false, {'k': 1, 'lv': 'true'})", *where)

    def test_a_feature_that_sends_no_values(self):
        """예전 꼴의 접점(order_state, reserved)이고 사건에 값이 없다."""
        self.WORLD = "small.world"
        for make, code in (("Word", 1), ("plain", 1), ("text", 0), ("Sub", 0)):
            for old, new in (('("OrderConfirmed", oid)', '({}("OrderConfirmed"), oid)'), ('("StockReserved", oid, sku', '("StockReserved", oid, {}(sku)'), ('oid: o["state"] for', 'oid: {}(o["state"]) for')):
                with self.subTest(new, make=make):
                    self.c = folder(self, "named", "c108")
                    for name in ("commerce.goethe", "place_order.goethe", "small.world"):
                        self.c.write(name, read(os.path.join(PROTOTYPE, name)))
                    source = read(os.path.join(PROTOTYPE, "order_service.py"))
                    self.assertEqual(source.count(old), 1, old)
                    self.c.write("service.py", LIKE + source.replace(old, new.format(make)))
                    got = self.tried("place_order.goethe")
                    self.assertEqual((got[0], self.SAYS in str(got[1]), got[2]), (code, code == 1, code == 0))

    def test_an_alert(self):
        """if broken 의 경보는 대상만 견주어도 되지만(결정 491) 실은 것은 그 타입의 값이어야 한다."""
        where = "alarm", "one.world", "alarm.goethe", ("owner", "c106")
        for place, want in ((('ITEM, K = ("a", 1)', 'ITEM, K = ({}("a"), 1)'), "c1: emits Oh(c1, a" + self.SAYS + ", 1, k: 1)"), (('("Oh", cart', '("Oh", {}(cart)'), "c1: emits Oh(c1" + self.SAYS + ", a, 1, k: 1)"),
                            (('("Oh", cart', '({}("Oh"), cart'), "c1: emits Oh" + self.SAYS + "(c1, a, 1, {'k': 1})")):
            self.each(place, want, *where)

    def test_the_state(self):
        self.each(("dict(self.state)", "{{k: {}(v) for k, v in self.state.items()}}"), "사건은 같지만 상태가 다릅니다: Cart.state {'c1': Shut" + self.SAYS + "}", "items", "two.world", "pack.goethe")

    def test_the_keys_of_the_state(self):
        """열쇠는 전에도 그랬다. 글이 아닌 열쇠는 타입의 이름을 붙여 적는다."""
        for make, code in (("Word", 1), ("plain", 1), ("text", 0)):
            for old, new in (("dict(self.state)", f"{{{make}(k): v for k, v in self.state.items()}}"), ('{"Cart.state": dict', f'{{{make}("Cart.state"): dict')):
                with self.subTest(new):
                    self.assertEqual(self.put("items", "two.world", "pack.goethe", (old, new))[0], code)

    def test_a_number(self):
        """정수를 물려받은 값은 수다. 수와 같은 글로 찍히는 객체는 전에도 수가 아니었고, 글로 적던 것을 객체라고 적는다."""
        line = "c1: Open → Shut, emits Put(c1, a, {}), Put(c1, b, 2), Say(c1, k: {})"
        for a, k, want in (("number(1)", "number(1)", None), ('Word("1")', "1", line.format("1" + self.SAYS, 1)), ("1", 'Word("1")', line.format(1, "1" + self.SAYS))):
            with self.subTest(a=a, k=k):
                got = self.put("items", "two.world", "pack.goethe", ('NEED, K = {"a": 1, "b": 2}, 1', "NEED, K = {}, 1"), ("        self.state = {", f'        NEED.update(a={a}, b=2)\n        global K\n        K = {k}\n        self.state = {{'))
                self.assertEqual(got, (0, None, True) if want is None else (1, want, False))


if __name__ == "__main__":
    unittest.main()
