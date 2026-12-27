# -*- coding: utf-8 -*-
"""C-67 의 시험. 이미 정한 것(결정 367, 371)의 반영과, diff 가 넘긴 칸의 경보를 견주는 고침이다.

  cd goethe-lang
  python3 -m unittest tests.test_c67_decided_lines

출력째로 지키는 것은 적합성 사례 c67-* 이다. 갈래를 통째로 훑는 시험 둘은 tests/test_c67_sweeps.py 에 있다.
"""
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import DOCS, EXAMPLES, copy, messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import ORDER, found

C67 = os.path.join(FIX, "c67")
PLACE, VOCAB, WORLD = ORDER
NOTES = ("vocabulary-unused", "unused-define")


def notes(res):
    return [d for d in res["diagnostics"] if d["code"] in NOTES]


class DecidedLineTest(unittest.TestCase):
    """결정 371의 일곱: 말없이 넘기던 꼴은 읽을 때의 오류(종료 코드 2)다. 주문 접수 예제에 하나씩 넣어 본다."""

    HEAD = "feature PlaceOrder"
    A2 = "  A2  opaque: PaymentGateway charges at most once per idempotency key\n"
    BROKEN = "      if broken: emit AssumptionAlert\n"

    def setUp(self):
        self.text = read(os.path.join(conformance.PROTOTYPE, PLACE))
        self.approval = self.text.split("\n")[1] + "\n"
        self.assertRegex(self.approval, r"^approved: ")

    def put(self, old, new, name=PLACE):
        c = Copy(self, ORDER)
        text = read(c.path(name))
        self.assertIn(old, text)
        res = c.write(name, text.replace(old, new, 1)).check(PLACE, "--world", WORLD)
        return res["exit"], found(res)

    def body(self, section):
        return re.search(rf"\n{section}\n((?:(?:  .*)?\n)+?)(?=\S|\Z)", self.text).group(1)

    def test_none_beside_statements(self):
        for name in ("assumes", "always", "within", "delegated", "outside", "examples"):
            body = self.body(name)
            with self.subTest(section=name):
                self.assertEqual(self.put(body, "  none\n" + body), (2, [("section-none", None)]))
                self.assertEqual(self.put(body, body.rstrip("\n") + "\n  none\n\n"), (2, [("section-none", None)]))

    def test_the_head_of_a_file_twice(self):
        head = self.text.split("\n")[0] + "\n"
        for more in (head, head.replace("PlaceOrder", "Other"), head.replace("Commerce", "Nowhere")):
            with self.subTest(more=more):
                self.assertEqual(self.put(self.approval, self.approval + more), (2, [("feature-header", "twice")]))
        head = read(os.path.join(conformance.PROTOTYPE, VOCAB)).split("\n")[0] + "\n"
        for more in (head, head.replace("Commerce", "Other"), "vocabulary Other\n"):
            with self.subTest(more=more):
                self.assertEqual(self.put(head, head + more, VOCAB), (2, [("vocabulary-form", "twice")]))

    def test_one_line_of_approval(self):
        for lines, want in (("approved: a, b\nunapproved\n", "twice"), ("unapproved\napproved: a, b\n", "twice"), ("unapproved\nunapproved\n", "twice"),
                            ("approved human, 3 questions\n", None), ("approved\n", None)):
            with self.subTest(lines=lines):
                self.assertEqual(self.put(self.approval, lines), (2, [("approval-line", want)]))
        for lines in ("unapproved\n", "approved: a, b\n", "approved : a, b\n"):
            with self.subTest(lines=lines):
                self.assertEqual(self.put(self.approval, lines), (0, []))

    def test_the_values_of_a_type(self):
        """필드의 one of 와 같은 규칙이다. 값은 한 낱말이고 쉼표로 가른다."""
        money = "type Money "
        for values in ("Red Blue", "Red Blue, Green", "Red, Blue Green", "Red;Blue", "Red|Blue"):
            with self.subTest(values=values):
                self.assertEqual(self.put(money, f"type Colour is one of {values}\n{money}", VOCAB), (2, [("vocab-head", None)]))
        for values in ("Red", "Red, Blue", "Red-Blue, v1.2"):
            with self.subTest(values=values):
                self.assertEqual(self.put(money, f"type Colour is one of {values}\n{money}", VOCAB), (0, []))

    def test_a_section_with_only_its_head(self):
        for name in ("assumes", "always", "within", "examples"):
            with self.subTest(section=name):
                code, got = self.put(self.body(name), "\n")
                self.assertEqual((code, got[0]), (2, ("section-empty", None)))

    def test_one_error_for_a_line_that_is_not_indented(self):
        """내용을 들여 쓰지 않았거나 머리 줄에 적은 절은 그 줄만 알린다. 내용이 없다고 덧붙이지 않는다."""
        for name in ("assumes", "always", "within"):
            head, body = f"\n{name}\n", self.body(name)
            with self.subTest(section=name):
                self.assertEqual(self.put(head + body, f"{head}none\n\n"), (2, [("unknown-section", None)]))
                self.assertEqual(self.put(head + body, f"\n{name} none\n\n"), (2, [("section-text", None)]))

    def test_blank_items_of_requires(self):
        for line in ("      requires assumed\n", "  requires checked, tested\n"):
            space, kinds = re.match(r"(\s+requires )(.*)\n", line).groups()
            for new in (kinds + ",,", kinds + ",", ", " + kinds):
                with self.subTest(new=space + new):
                    self.assertEqual(self.put(line, space + new + "\n"), (2, [("requires-blank", None)]))

    def test_drop_on_the_next_line(self):
        opaque = self.text[self.text.index(self.A2):].split(self.BROKEN)[0]
        for more, want in ((self.BROKEN + "      drop\n", 2), (self.BROKEN.replace("Alert\n", "Alert,\n") + "      drop\n", 2),
                           (self.BROKEN + "      drop, emit AssumptionAlert\n", 2), (self.BROKEN + "      then we drop the plan\n", 0)):
            with self.subTest(more=more):
                code, got = self.put(opaque + self.BROKEN, opaque + more)
                self.assertEqual((code, got), (want, [("broken-action", "opaque-drop")] if want else []))

    def test_a_function_and_a_table(self):
        """함수와 결정표도 같은 꼴을 읽지 않는다. 오류는 파일과 줄을 가리킨다."""
        names = ("parcel_fee.goethe", "parcel.goethe", "parcel.world")
        for old, new, want in (("unapproved\n", "approved human, 1 question\n", ("decision-form", None)),
                               ("always\n", "always\n  none\n", ("section-none", None)),
                               ("      requires checked\n", "      requires checked,,\n", ("requires-blank", None)),
                               ("always\n", "\nexamples\n  none\n  E1  call: ParcelFee(weight: 1, zone: Local)\n      expect: result equals 3000\n",
                                None)):
            with self.subTest(new=new):
                c = copy(self, os.path.join(EXAMPLES, "parcel"), *names)
                text = read(c.path(names[0]))
                if want is None:        # 예시는 끝에 둔다
                    text, want = text + new, ("section-none", None)
                else:
                    text = text.replace(old, new, 1)
                res = c.write(names[0], text).check(names[0], "--world", names[2])
                self.assertEqual((res["exit"], [d["code"] for d in res["errors"]]), (2, [want[0]]), messages(res))
                self.assertNotIn("tested", res["errors"][0]["message"])      # 함수와 결정표가 받지 않는 증거를 권하지 않는다
                at = res["errors"][0]["location"]
                self.assertTrue(at["file"].endswith(names[0]) and at["line"], at)

    def test_what_stays_as_it_was(self):
        """이번에 고르지 않은 꼴이다(PR 의 남은 질문). 치트북 12절이 말없이 넘긴다고 적는다."""
        for old, new in ((self.approval, "approved:\n"), (self.approval, "unapproved until Friday\n"),
                         (self.BROKEN, self.BROKEN.replace("Alert\n", "Alert,,\n"))):
            with self.subTest(new=new):
                self.assertEqual(self.put(old, new)[0], 0)


class UnusedTest(unittest.TestCase):
    """결정 367: 기능과 범위가 쓰지 않는 어휘의 선언은 check 의 참고다. 판정과 종료 코드는 그대로다."""

    def test_the_order_and_the_refund(self):
        c = Copy(self, ORDER + ("refund_order.goethe", "refund.world"))
        for name, world, some in ((PLACE, WORLD, ("type Money", "entity Refund", "event Alert")),
                                  ("refund_order.goethe", "refund.world", ("type Money", "Stock.sku", "define available", "event Submit"))):
            with self.subTest(name):
                res = c.check(name, "--world", world)
                self.assertEqual((res["exit"], [d["severity"] for d in notes(res)]), (0, ["note"]))
                names = notes(res)[0]["params"]["names"].split(", ")
                self.assertLessEqual(set(some), set(names))
                self.assertEqual(len(names), notes(res)[0]["params"]["n"])
                self.assertFalse([n for n in names if n.startswith("Refund.")])      # 쓰지 않는 엔티티의 필드는 따로 적지 않는다

    def test_all_of_them_can_go(self):
        """알린 선언을 모두 지워도 check 의 답이 같다(원칙 1). 알림이 있는 예제와 픽스처의 기능마다 본다."""
        places = [conformance.PROTOTYPE] + [d for top in (EXAMPLES, FIX) for d, _, _ in sorted(os.walk(top))]
        seen = 0
        for src in places:
            names = [n for n in sorted(os.listdir(src)) if n.endswith((".goethe", ".world"))]
            worlds = ["small.world"] if src == conformance.PROTOTYPE else [n for n in names if n.endswith(".world")]
            for name in names if worlds else ():
                with open(os.path.join(src, name), "rb") as f:
                    if f.read(8) != b"feature ":
                        continue
                c = Copy(self, names) if src == conformance.PROTOTYPE else copy(self, src, *names)
                argv = (name, "--world", worlds[0], "--max-states", "500")
                before = c.check(*argv)
                told = [d for d in notes(before) if d["code"] == "vocabulary-unused"]
                if told:
                    self.drop(c, told[0])
                    with self.subTest(folder=os.path.basename(src), name=name):
                        self.same(before, c.check(*argv))
                    seen += 1
        self.assertGreater(seen, 25)

    def drop(self, c, told):
        """알림이 가리키는 선언의 줄을 빈 줄로 바꾼다(줄 번호를 지킨다). 머리는 그 아래의 들여쓴 줄까지다."""
        path = c.path(os.path.basename(told["location"]["file"]))
        lines = read(path).split("\n")
        for no in told["params"]["lines"]:
            head = not lines[no - 1][:1].isspace()
            lines[no - 1] = ""
            while head and no < len(lines) and (not lines[no].strip() or lines[no][0].isspace()):
                lines[no], no = "", no + 1
        c.write(os.path.basename(path), "\n".join(lines))

    def same(self, before, after):
        self.assertEqual(notes(after), [])
        self.assertEqual(messages(after), [m for d, m in zip(before["diagnostics"], messages(before)) if d["code"] not in NOTES])
        rest = ("diagnostics", "summary")
        self.assertEqual({k: after[k] for k in after if k not in rest}, {k: before[k] for k in before if k not in rest})

    def test_what_counts_as_used(self):
        """기능의 글에 이름이 없어도 쓰는 것: 식이 읽는 필드의 타입, 범위의 values 와 bound, 부르는 정의가 부르는 것."""
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        told = lambda: notes(c.check("knock.goethe", "--world", "door.world"))[0]["params"]["names"].split(", ")  # noqa: E731
        self.assertEqual(told(), ["type Colour", "Door.serial", "entity Bell", "define loud", "define tidy", "event Rang"])
        c.write("door.world", read(c.path("door.world")).replace("world small\n", "world small\n  values Colour: all\n"))
        self.assertNotIn("type Colour", told())
        c.write("knock.goethe", read(c.path("knock.goethe")).replace("always\n", "always\n  I2  for every bell in bells: loud(bell: bell) equals no\n"
                                                                                 "      requires checked\n"))
        c.write("door.world", read(c.path("door.world")) + "  bell b1: rings 0\n")
        self.assertEqual(told(), ["Door.serial", "define tidy", "event Rang"])

    def test_an_unused_define_that_reads_what_is_not_there(self):
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertEqual(res["exit"], 0)
        self.assertEqual([(d["params"]["name"], d["params"]["what"]) for d in notes(res)[1:]], [("tidy", "엔티티 Door 의 필드 handle, 정의 quiet")])
        # 그 정의를 부르면 참고가 말한 대로 오류다
        c.write("knock.goethe", read(c.path("knock.goethe")).replace("always\n", "always\n  I2  for every door in doors: tidy(door: door) equals no\n"
                                                                                 "      requires checked\n"))
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"]]), (2, ["unknown-field"]))

    def test_a_define_the_exploration_reads(self):
        """탐색은 결과에 한계가 있는 정의를 부르지 않아도 계산한다. 거기서 틀린 정의는 답을 바꾸므로 쓰지 않는 것이 아니다."""
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        text = read(c.path("door.goethe"))
        for body, want in (("door.knocks", (0, True)), ("door.knocks - 1", (1, False)), ("door.handle", (2, None))):
            with self.subTest(body=body):
                c.write("door.goethe", text + f"\ndefine before(door) : Count\n  is {body}\n")
                res = c.check("knock.goethe", "--world", "door.world")
                told = [d["params"]["names"].split(", ") for d in notes(res) if d["code"] == "vocabulary-unused"]
                self.assertEqual((res["exit"], "define before" in told[0] if told else None), want, messages(res))

    def test_an_event_missing_from_received(self):
        """행이 받는 사건은 received 에 빠뜨렸어도 쓰는 것이다. 빠뜨린 것은 닫힘 검사가 오류로 알린다."""
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        c.write("knock.goethe", read(c.path("knock.goethe")).replace("  received : Knock\n", "  received : Rang\n"))
        c.write("door.goethe", read(c.path("door.goethe")).replace("event Rang(bell)", "event Rang(door)"))
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertIn("unknown-received", [d["code"] for d in res["diagnostics"]])
        self.assertNotIn("event Knock", notes(res)[0]["params"]["names"].split(", "))

    def test_only_check_says_it(self):
        c = Copy(self, ORDER)
        for argv in (("expand", PLACE), ("audit", PLACE), ("diff", PLACE, c.path(PLACE))):
            with self.subTest(argv[0]):
                self.assertEqual(notes(c.run(*argv, "--world", WORLD)), [])


class HandedAlertTest(unittest.TestCase):
    """넘긴 칸(handled by)의 걸음이 내는 if broken 의 경보도 견준다. 예전에는 경보만 다른 두 진술을 '동작의 차이: 없음'이라 했다."""

    def diff(self, new):
        c = copy(self, os.path.join(C67, "handled"), "job.goethe", "job.world", "run.goethe", "siren.goethe", "twice.goethe")
        return c.run("diff", "run.goethe", c.path(new), "--world", "job.world")

    def test_the_alert_is_compared(self):
        for new, after in (("siren.goethe", "Siren(a)"), ("twice.goethe", "Alarm(a), Alarm(a)")):
            with self.subTest(new=new):
                res = self.diff(new)
                self.assertEqual(res["exit"], 0)
                self.assertEqual([len(x["trace"]) for x in res["behaviour"]], [1])
                self.assertIn("emits Alarm(a)", res["behaviour"][0]["before"])
                self.assertIn(f"emits {after}", res["behaviour"][0]["after"])

    def test_the_same_statement_is_the_same(self):
        res = self.diff("run.goethe")
        self.assertEqual((res["exit"], res["behaviour"], res["changed"]), (0, [], False))


class DocsTest(unittest.TestCase):
    def test_the_cheatsheet_no_longer_calls_them_silent(self):
        text = read(os.path.join(DOCS, "cheatsheet.md")).split("## 12. ", 1)[1]
        for gone in ("함께 적은 `none`", "머리만 둔", "두 번 적은 `feature`", "requires monitored,,"):
            self.assertNotIn(gone, text)


if __name__ == "__main__":
    unittest.main()
