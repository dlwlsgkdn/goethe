# -*- coding: utf-8 -*-
"""C-92 의 시험: 평가 반복 30바퀴의 오류 둘. 숫자뿐인 값은 수 타입의 자리에서만 수로 읽는 것(결정 458)과, 함수와 결정표의 examples 와 기능의
표의 머리 행에 대한 글이 검사기와 같은 것.

  cd goethe-lang
  python3 -m unittest tests.test_c92_review_loop_30
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, errors, read      # 이 줄이 prototype/ 을 찾는 길에 넣는다
from goethe_lang import adapter, impl, lint

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "c92")
LANGUAGE = os.path.join(HERE, "..", "docs", "language")
PICK = ("pick.goethe", "same.goethe", "same.world")
SEND = ("box.goethe", "send.goethe", "two.world", "log.jsonl", "service.py")


class Sample(unittest.TestCase):
    def pick(self, *edits, feature=()):
        """고정 자료의 범위(와 기능)를 고친 사본."""
        c = Copy(self, PICK, FIXTURE)
        for name, pairs in (("same.world", edits), ("same.goethe", feature)):
            for old, new in pairs:
                c.edit(name, old, new)
        return c

    def told(self, c, feature="same.goethe", world="same.world"):
        res = c.run("check", feature, "--world", c.path(world))
        return res["exit"], [d["code"] for d in errors(res)], " ".join(d["message"] for d in errors(res))


class WorldFieldTest(Sample):
    """범위 파일의 필드의 값. 수 필드가 아니면 적은 글 그대로다."""

    def test_a_name_and_an_item_are_the_same_text(self):
        for name, item in (("07", "07"), ("7", "7"), ("007", "007"), ("a7", "a7"), ("0", "0"), ("00", "00")):
            with self.subTest(name=name, item=item):
                self.assertEqual(self.told(self.pick(("sku 07", f"sku {name}"), (" 07 x 2", f" {item} x 2")))[:2], (0, []))

    def test_different_texts_are_different_names(self):
        for name, item in (("07", "7"), ("7", "07"), ("007", "07"), ("0", "00"), ("-07", "07")):
            with self.subTest(name=name, item=item):
                self.assertEqual(self.told(self.pick(("sku 07", f"sku {name}"), (" 07 x 2", f" {item} x 2")))[0], 1)

    def test_a_reference_names_the_instance_as_written(self):
        world = "world W\nshelf 07: sku 07, zone z, side s, held 5\nshelf 7: sku 07, zone z, side s, held 0\norder o1: shelf %s, 07 x 2\n"
        for ref, held in (("07", 5), ("7", 0)):
            with self.subTest(ref=ref):
                c = self.pick(feature=(("o.shelf.sku equals l.sku", f"o.shelf.held equals {held}"),)).write("same.world", world % ref)
                self.assertEqual(self.told(c)[:2], (0, []))
        code, got, text = self.told(self.pick().write("same.world", world % "007"))
        self.assertEqual((code, got), (2, ["world-field"]))
        self.assertIn("Shelf 007", text)

    def test_an_enum_value_is_the_text(self):
        for field, old, good, bad in (("zone", "zone 01", ("01", "1", "z"), ("001", "-01", "2")), ("side", "side 02", ("02", "2", "s"), ("002", "-2", "1"))):
            for value in good:
                with self.subTest(field=field, value=value):
                    self.assertEqual(self.told(self.pick((old, f"{field} {value}")))[:2], (0, []))
            for value in bad:
                with self.subTest(field=field, value=value):
                    code, got, text = self.told(self.pick((old, f"{field} {value}")))
                    self.assertEqual((code, got), (2, ["world-field"]))
                    self.assertIn(f"필드 {field} 의 값 {value} 이(가) 어휘에 없습니다", text)

    def test_two_enum_values_are_two(self):
        world = "world W\nshelf a: sku 07, zone 01, side s, held 0\nshelf b: sku 07, zone 1, side s, held 0\norder o1: shelf a, 07 x 2\n"
        rule = "for every s in shelfs : either (s equals o.shelf) or (s.zone is not o.shelf.zone)"
        c = self.pick(feature=(("for every l in o.lines : o.shelf.sku equals l.sku", rule),)).write("same.world", world)
        self.assertEqual(self.told(c)[:2], (0, []))

    def test_a_number_field_is_a_number(self):
        c = self.pick(feature=(("o.shelf.sku equals l.sku", "o.shelf.held equals 7"),))
        self.assertEqual(self.told(c)[:2], (0, []))
        code, got, text = self.told(self.pick(("held 07", "held -01")))
        self.assertEqual((code, got), (2, ["world-field"]))
        self.assertIn("held 의 값 -1", text)
        self.assertEqual(self.told(self.pick(("held 07", "held " + "1" * 4301)))[:2], (2, ["number-digits"]))

    def test_an_unknown_field_stays_the_same_error(self):
        for value in ("07", "-07", "a7"):
            with self.subTest(value=value):
                code, got, text = self.told(self.pick(("sku 07", f"skew {value}, sku 07")))
                self.assertEqual((code, got), (2, ["world-field"]))
                self.assertIn("Shelf 에 없는 필드 skew", text)


class PassedOnTest(Sample):
    """구현과 어댑터에 넘기는 범위, 로그의 대조."""

    def test_the_implementation_gets_the_text(self):
        c = self.pick().write("same.world", "world W\nshelf 07: sku 07, zone 01, side 02, held 07\nshelf 7: sku 7, zone 1, side 2, held 7\n"
                              "order o1: shelf 07, 07 x 2\norder o2: shelf 7, 7 x 2\n")
        vocab, _, world, _ = lint.load(c.path("same.goethe"), c.path("same.world"))
        given = impl.world_dict(vocab, world)
        self.assertEqual(given["entities"]["Shelf"], {"07": {"sku": "07", "zone": "01", "side": "02", "held": 7},
                                                      "7": {"sku": "7", "zone": "1", "side": "2", "held": 7}})
        self.assertEqual(given["entities"]["Order"], {"o1": {"shelf": "07", "lines": [("07", 2)]}, "o2": {"shelf": "7", "lines": [("7", 2)]}})
        self.assertEqual(adapter.world_of(vocab, given)["Order"]["o1"], {"shelf": "07", "lines": [{"sku": "07", "count": 2}]})

    def test_a_right_log_and_a_right_service_pass(self):
        c = Copy(self, SEND, FIXTURE)
        for argv in (("check", "send.goethe"), ("monitor", "send.goethe", c.path("log.jsonl")), ("test", "send.goethe", "--impl", "service.py")):
            with self.subTest(command=argv[0]):
                res = c.run(*argv, "--world", "two.world")
                self.assertEqual((res["exit"], [d["code"] for d in errors(res)]), (0, []))


class TraceValueTest(Sample):
    """예시의 trace 의 값. 수 타입의 값만 수로 바꾼다."""

    def test_an_enum_value(self):
        for value, code in (("01", 0), ("1", 0), ("z", 0), ("001", 2), ("2", 2), ("-1", 2)):
            with self.subTest(value=value):
                got = self.told(self.pick(feature=(("zone: z)", f"zone: {value})"),)))
                self.assertEqual(got[:2], (code, ["example-trace"] if code else []))

    def test_a_number_value_is_a_number(self):
        def number(value):
            c = self.pick(feature=(("zone: z)", f"n: {value})"), ("when | next | does    | emits            ", "when | next | does    | emits    "),
                                   ("| any  | Shut | nothing | Told(zone: zone) |", "| n at least 7 | Shut | nothing | Told(n: n) |\n"
                                    "  | 3 | Open | Move | n less than 7 | Shut | nothing | Told(n: n) |")))
            c.edit("pick.goethe", "event Move(order, zone: Zone)\nevent Told(order, zone: Zone)", "event Move(order, n: Count)\nevent Told(order, n: Count)")
            return self.told(c.append("same.world", "values Count: 6, 7\n"))[:2]
        self.assertEqual(number("07"), (0, []))
        self.assertEqual(number("7"), (0, []))
        self.assertEqual(number("-07"), (2, ["example-trace"]))
        self.assertEqual(number("z"), (2, ["example-trace"]))
        self.assertEqual(number("1" * 4301), (2, ["number-digits"]))


class WrittenGrammarTest(Sample):
    """오류 2: 부록 가와 15장의 글이 검사기와 같다. 구현은 바꾸지 않았다."""

    CH15 = os.path.join(LANGUAGE, "examples", "ch15")

    def unit(self, name, *edits, more=""):
        c = Copy(self, ("pantry.goethe", "small.world", "allowance.goethe", "place.goethe"), self.CH15)
        for old, new in edits:
            c.edit(name, old, new)
        return self.told(c.append(name, more), name, "small.world")[:2]

    def test_examples_take_none_and_gives_and_table_do_not(self):
        for name in ("allowance.goethe", "place.goethe"):
            with self.subTest(name=name):
                self.assertEqual(self.unit(name), (0, []))
                self.assertEqual(self.unit(name, more="\nexamples\n  none\n"), (0, []))
                self.assertEqual(self.unit(name, more="\nexamples\n")[0], 2)
        for name, head in (("allowance.goethe", "gives"), ("place.goethe", "table")):
            body = re.search(rf"\n{head}\n((?:  .*\n)+)", read(os.path.join(self.CH15, name))).group(1)
            with self.subTest(name=name, head=head):
                self.assertEqual(self.unit(name, (body, "  none\n"))[0], 2)

    def test_the_head_row_may_be_repeated_above_the_first_row(self):
        head = "  | # | in   | on   | when | next | does    | emits            |\n"
        self.assertEqual(self.told(self.pick(feature=((head, head * 2),)))[:2], (0, []))
        self.assertEqual(self.told(self.pick(feature=((head, ""),)))[:2], (2, ["row-form"]))
        self.assertEqual(self.told(self.pick(feature=(("  | 2 | Shut", head + "  | 2 | Shut"),)))[:2], (2, ["row-form"]))

    def test_the_guides_say_so(self):
        grammar = read(os.path.join(LANGUAGE, "appendix-a-grammar.md"))
        self.assertIn('부름 예시 절 = "examples" ⏎ ( 없음 | 부름 예시 { 부름 예시 } ) ;', grammar)
        self.assertEqual(grammar.count("(첫 행 위에 꼭 적음. 거듭 적어도 받음)"), 2)
        self.assertNotIn("한 번)\n", grammar.split("행 번호     =")[0].split("행          =")[1])
        self.assertIn("없으면 절째 빼거나 `none`만 적습니다", read(os.path.join(LANGUAGE, "15-functions.md")))


if __name__ == "__main__":
    unittest.main()
