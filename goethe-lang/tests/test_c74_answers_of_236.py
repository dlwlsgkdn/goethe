# -*- coding: utf-8 -*-
"""C-74 의 시험. PR #236 의 남은 질문 다섯에 소유자가 정한 답을 넣은 것이다(결정 405~410).

  cd goethe-lang
  python3 -m unittest tests.test_c74_answers_of_236

출력째로 지키는 것은 적합성 사례 c74-* 이다.
"""
import os
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import found
from tests.test_c73_answers_of_235 import INV, NOT, ROW1, ROW2, WHEN, Depot

DEPOT = os.path.join(FIX, "c74", "depot")
SAID = (("event Told", "event Said(box, ok: yes or no)\nevent Told"),)
EXAMPLES = ("outside\n  none\n", "outside\n  none\n\nexamples\n  E1  trace: {trace}\n      expect: {expect}\n")
WITHIN = ("within\n  none", "within\n  L1  within 0 seconds of Told(box): {}\n      requires checked")


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def fill(edit, *args, **kw):
    return edit[0], edit[1].format(*args, **kw)


class YesNoEventTest(Depot):
    """결정 406: 거절할 수 있거나 requires 가 있는 단위를 바로 불러 사건의 예·아니오 값에 실으면 부름 바로 뒤의 since 를 받는다."""

    def event(self, value, *more, row=ROW1, vocab=SAID, argv=("check",)):
        when, _, _ = row.partition("| Shut | nothing |")
        other = "Stored" if row == ROW1 else "Told"
        return self.use((row, f"{when}| Shut | nothing | Said(ok: {value}) |"), ("Told, Stored", f"Said, {other}"), *more, vocab=vocab,
                        argv=argv)

    def test_the_event_carries_the_answer(self):
        """부름은 참과 거짓을 내지만 사건에는 yes 나 no 가 실린다."""
        self.function("Never", "(n: Small) : yes or no, refuses Empty", "  when n at least 1: no\n  when n less than 1: refused Empty")
        for value, want in (("HasSome(n: box.n) since guard", "yes"), ("Never(n: box.n) since guard", "no")):
            with self.subTest(value=value):
                res = self.event(value)
                self.assertEqual(self.said(res), (0, []), messages(res))
                self.assertIn(f"Said(b1, ok: {want})", res["rows"][0]["outcome"]["text"])

    def test_requires_and_a_table_and_a_named_type(self):
        self.function("Need", "(n: Small) : yes or no", "  yes", "n at least 1")
        self.assertEqual(self.said(self.event("Need(n: box.n) since guard")), (0, []))
        self.unit("grid", "decision Grid(n: Small, best: Small) : Flag, refuses Empty  uses Depot  grammar: 2\nunapproved\n\ntable\n"
                          "  | # | n           | best        | result        |\n  | 1 | at least 1  | at most 4   | yes           |\n"
                          "  | 2 | at least 1  | more than 4 | refused Empty |\n  | 3 | less than 1 | any         | refused Empty |\n"
                          "always\n  none\n")
        res = self.event("Grid(n: box.n, best: box.best) since guard",
                         vocab=(("entity Room\n", "type Flag is yes or no\n\nentity Room\n"), (SAID[0][0], SAID[0][1].replace("yes or no", "Flag"))))
        self.assertEqual(self.said(res), (0, []), messages(res))

    def test_the_refusing_branch_still_fails(self):
        res = self.event("HasSome(n: box.n) since guard", row=ROW2)
        self.assertEqual(self.said(res), (1, ["negative-reached", "vacuous"]), messages(res))

    def test_the_other_commands_read_it(self):
        for name in ("questions", "expand", "fmt"):
            with self.subTest(command=name):
                res = self.event("HasSome(n: box.n) since guard", argv=(name,))
                self.assertEqual((res["exit"], found(res)), (0, []), messages(res))

    def test_what_stays_an_error(self):
        """그 밖의 예·아니오 값의 since 는 그대로 오류다. 거절도 requires 도 없는 단위의 부름은 이제 받는다(결정 421. test_c77_owner_rules)."""
        for value, code in (("HasSome(n: box.n)", "function-call"), ("yes since guard", "since-unread"), ("box.full since guard", "since-unread")):
            with self.subTest(value=value):
                res = self.event(value)
                self.assertEqual((res["exit"], self.said(res)[1][-1]), (2, code), messages(res))


class FalseCitationTest(Depot):
    """결정 407: 행의 does 와 emits 밖에서 인용한 명제도 그 값에서 거짓이면 cited-false 다. 탐색이 닿은 값에서만 본다."""

    CALL = "Low(n: box.n) since Low.I1"

    def low(self, claim="result at most 0"):
        self.function("Low", "(n: Small) : Small", "  n divided by 2 rounded down to 1", always=f"I1  {claim}\n      requires checked")

    def places(self, call=CALL):
        """부름 call 을 행의 when, 불변식, 기한, 예시에 둔 (이름, 글, 자리, 진단의 꼴)."""
        yield "when", ((WHEN, f"| ({call}) at least 1 |"), (NOT, f"| not (({call}) at least 1) |")), ("lifecycle", "1", None), "row"
        yield "불변식", ((INV, f"({call}) at most 4"),), ("always", None, "I1"), "statement"
        yield "기한", (fill(WITHIN, f"({call}) at most 4"),), ("within", None, "L1"), "statement"
        yield "예시", (fill(EXAMPLES, trace="Go(b1)", expect=f"({call.replace('box.n', 'b1.n')}) at most 4"),), ("examples", None, "E1"), "example"

    def test_a_true_one_passes(self):
        self.low("result at most 2")
        for what, edits, _, _ in self.places():
            with self.subTest(what):
                self.assertEqual(self.said(self.use(*edits)), (0, []))

    def test_a_false_one_fails(self):
        """b1 의 n 2 에서 Low 는 1 을 낸다. 코드와 앞의 글은 does 와 emits 의 것과 같고, 그 인자를 넘긴 것의 이름만 다르다."""
        self.low()
        res = self.use((ROW1, ROW1.replace("n: 0", f"n: {self.CALL}")))
        [row] = errors(res)
        same = row["message"].partition(" 이 행이")[0]
        for what, edits, (section, rid, sid), form in self.places():
            with self.subTest(what):
                res = self.use(*edits)
                got = errors(res)
                self.assertEqual((res["exit"], {d["code"] for d in got}), (1, {"cited-false"}), messages(res))
                at = got[0]["location"]
                self.assertEqual((at["section"], at["row"], at["statement"], got[0]["params"]["form"]), (section, rid, sid, form))
                self.assertIn(same, got[0]["message"])
                self.assertIsNotNone(at["line"])
                self.assertIsNotNone(got[0]["trace"])

    def test_the_unit_passes_its_own_check(self):
        """그 단위의 check 는 자기 범위가 연 입력에서만 명제를 본다. 부르는 쪽이 넘긴 값에서 거짓인 것은 부르는 쪽만 안다."""
        self.low()
        self.c.write("small.world", read(os.path.join(DEPOT, "small.world")))
        self.assertEqual(self.said(self.c.check("low.goethe", "--world", "small.world")), (0, []))
        for what, edits, _, _ in self.places():
            with self.subTest(what):
                self.use(*edits)
                self.assertNotIn("cited-false", self.said(self.c.check("use.goethe", "--world", "small.world"))[1])

    def test_only_what_the_exploration_computes(self):
        """앞의 조건이 거짓이라 계산하지 않은 부름과, 기점 사건이 없는 인스턴스의 기한은 보지 않는다."""
        self.low()
        for edits in (((INV, f"whenever box.n at most 1: ({self.CALL}) at most 4"),),
                      (fill(EXAMPLES, trace="Go(b1)", expect=f"whenever b1.n at most 1: ({self.CALL.replace('box.n', 'b1.n')}) at most 4"),)):
            with self.subTest(edits=edits):
                self.assertEqual(self.said(self.use(*edits)), (0, []))
        late = (fill(WITHIN, f"({self.CALL}) at most 4")[0], fill(WITHIN, f"({self.CALL}) at most 4")[1].replace("of Told(", "of Stored("))
        self.assertEqual(self.said(self.use(late)), (0, []))      # Stored 는 n 이 0 인 b2 에서만 일어난다

    def test_a_table_and_several_citations(self):
        """결정표의 명제도 같다. 한 문장의 거짓인 근거는 근거마다 한 번 알린다."""
        self.low()
        self.unit("flat", "decision Flat(n: Small, best: Small) : Small  uses Depot  grammar: 2\nunapproved\n\ntable\n"
                          "  | # | n           | best        | result |\n  | 1 | at least 1  | at most 1   | 1      |\n"
                          "  | 2 | at least 1  | more than 1 | 0      |\n  | 3 | less than 1 | any         | 0      |\nalways\n"
                          "  I1  result at most 1\n      requires checked\n  I2  result at most 0\n      requires checked\n")
        res = self.use((INV, "((Low(n: box.n) + Flat(n: box.n, best: box.best)) since Low.I1, Flat.I1, Flat.I2) at most 4"))
        self.assertEqual([d["params"]["ref"] for d in errors(res)], ["Low.I1", "Flat.I2"], messages(res))
        self.assertIn("결정표 Flat", errors(res)[1]["message"])

    def test_an_example_that_is_also_wrong(self):
        """expect 가 거짓이고 근거도 거짓이면 둘 다 알린다. 근거만 거짓이어도 그 예시는 통과가 아니다."""
        self.low()
        for bound, codes in ((4, ["cited-false"]), (0, ["example-conflict", "cited-false"])):
            with self.subTest(bound=bound):
                res = self.use(fill(EXAMPLES, trace="Go(b1)", expect=f"(Low(n: b1.n) since Low.I1) at most {bound}"))
                self.assertEqual(self.said(res), (1, codes))
                self.assertEqual((res["examples"][0]["ok"], res["examples"][0]["diagnostic"]["code"]), (False, codes[0]))

    def test_questions_and_diff(self):
        """questions 는 원본이 통과하지 못하므로 묻지 않고, diff 의 자체 검사도 같은 실패를 낸다."""
        self.low()
        for what, edits, _, _ in self.places():
            with self.subTest(what):
                res = self.use(*edits, argv=("questions",))
                self.assertEqual((res["exit"], set(self.said(res)[1])), (1, {"spec-not-checked", "cited-false"}))
                self.c.write("old.goethe", read(self.c.path("use.goethe")))
                res = self.c.run("diff", "old.goethe", self.c.path("use.goethe"), "--world", "depot.world")
                self.assertEqual((res["exit"], set(self.said(res)[1])), (1, {"cited-false"}), messages(res))

    def test_a_mutation_is_not_dismissed_by_the_citation(self):
        """I2 의 인용은 best 가 0 일 때만 참이다. best 를 바꾸는 변이에서 거짓이 되어도 그 변이를 묻는 것은 인용이 없을 때와 같다."""
        self.low("n at most 0")
        got = []
        for since in (" since Low.I1", ""):
            res = self.use((ROW1, WHEN + " Shut | box.best becomes 0 | Told(n: 0) |"), (INV, f"(Low(n: box.best){since}) at most 4"),
                           argv=("questions",))
            self.assertEqual(res["exit"], 0, messages(res))
            got.append([(q["target"], q["change"]) for q in res["open"]])
        self.assertTrue(got[0])
        self.assertEqual(got[0], got[1])

    def test_false_because_of_a_saturated_count(self):
        """넘긴 인자가 포화된 횟수(상한 3)를 읽어 난 것이면 행의 것처럼 그 말을 덧붙인다. 실제 횟수로도 나는 쪽은 덧붙이지 않는다. 판정은
        같다."""
        self.function("Pos", "(n: Small) : Small", "  n", always="I1  result at least 1\n      requires checked")
        told, stored = "(count of Told(box))", "(count of Stored(box))"
        turn = (("  | 2 | Open | Go | not (box.n at least 1) | Shut | nothing | Stored(n: 0) |\n  | 3 | Shut | Go | ignored |",
                 "  | 3 | Shut | Go | any | Open | nothing | Stored(n: 0) |"), (WHEN, "| any |"))
        #  Shut 에서 Told 는 Stored 보다 늘 하나 많다. 포화되면 둘이 같아져 0 을 넘긴다
        for arg, noted in ((f"{told} - {stored}", True), (f"larger of 0 and (2 - {told})", False)):
            cite = f"(Pos(n: {arg}) since Pos.I1) at most 4"
            for what, edit in (("불변식", (INV, f"whenever box.state equals Shut: {cite}")),
                               ("기한", fill(WITHIN, f"whenever box.state equals Shut: {cite}"))):
                with self.subTest(what, arg=arg):
                    res = self.use(*turn, edit)
                    [d] = [d for d in errors(res) if d["code"] == "cited-false"]
                    self.assertEqual((d["params"]["form"], "포화된 횟수" in d["message"]), ("statement-saturated" if noted else "statement", noted))
                    if noted:
                        self.assertEqual(d["params"]["counts"], "Told(b1)")     # 실제로는 4 다. Stored 는 3 이라 넘지 않았다

    def test_what_is_not_looked_at(self):
        """폴더에 없는 이름은 그대로 받는다(결정 408). 그 식이 부르지 않는 단위의 명제는 견줄 값이 없어 닫힘 검사가 막는다(결정 413)."""
        self.low()
        for ref, want in (("Low.I1", (1, ["since-unknown"])), ("Ghost.I1", (0, []))):
            with self.subTest(ref=ref):
                res = self.use((INV, f"((4 divided by (box.n + 1) rounded down to 1) since {ref}) at most 4"))
                self.assertEqual(self.said(res), want)


class SilentEntityTest(Depot):
    """결정 409: 탐색이 계산하지 않는 식에서도 개체와 그 이름을 바꿔 쓴 것은 계산할 때와 같은 코드와 글의 읽을 때의 오류다."""

    NAMED, AGAIN = "roomy(room: r1) equals yes", "(count of Told(box of box)) at most 3"
    CAP = "알 수 없는 필드: cap. r1 은(는) Room 의 개체가 아니라 그 이름이라 정의 {} 이(가) .cap 을(를) 읽지 못합니다. r1 대신 room of r1 이라고 적습니다"
    AGAIN_SAYS = "{0} of {1}: {1} 은(는) 이름이 아니라 이미 {2} 의 개체입니다. {0} of 없이 {1} 이라고만 적습니다"     # 글은 결정 411 의 것이다

    def both(self, body, vocab=()):
        """식 body 를 탐색이 계산할 불변식과 계산하지 않을 불변식에 둔 결과. 둘이 같은지도 본다."""
        out = []
        for guard in ("box.n at most 4", "box.n more than 4"):
            res = self.use((INV, f"whenever {guard}: {body}"), vocab=vocab)
            out.append((res["exit"], [(d["code"], d["message"], d["location"]["file"], d["location"]["line"]) for d in errors(res)]))
        self.assertEqual(out[0], out[1])
        return out[0]

    def test_the_two_shapes(self):
        line = read(os.path.join(DEPOT, "..", "..", "c73", "depot", "use.goethe")).split("\n").index("  I1  for every box in boxs: " + INV) + 1
        for body, code, says in ((self.NAMED, "unknown-field", self.CAP.format("roomy")),
                                 (self.AGAIN, "unknown-instance", self.AGAIN_SAYS.format("box", "box", "Box")),
                                 ("roomy(room: room of box) equals yes", "unknown-instance", "room of box: box 은(는) Room 이(가) 아니라 Box 을(를) 가리킵니다. "
                                  "room of 뒤에는 Room 의 인스턴스의 이름이나 Room 을(를) 가리키는 필드를 적습니다"),
                                 ("for every x in rooms: roomy(room: room of x) equals yes", "unknown-instance", self.AGAIN_SAYS.format("room", "x", "Room"))):
            with self.subTest(body=body):
                exit_, [(got, text, file, at)] = self.both(body)
                self.assertEqual((exit_, got, text, os.path.basename(file), at), (2, code, says, "use.goethe", line))

    def test_rows_and_deadlines_and_examples(self):
        never = ((WHEN, "| box.n more than 4 |"), (NOT, "| not (box.n more than 4) |"))
        self.assertEqual(found(self.use((WHEN, f"| (box.n more than 4) and ({self.AGAIN}) |"), (NOT, f"| not ((box.n more than 4) and ({self.AGAIN})) |"))),
                         [("unknown-instance", "entity")] * 2)
        self.assertEqual(found(self.use((ROW1, never[0][1] + " Shut | nothing | Told(n: count of Told(box of box)) |"), never[1])), [("unknown-instance", "entity")])
        for body, want in ((self.NAMED, ("unknown-field", "argument")), (self.AGAIN, ("unknown-instance", "entity"))):
            with self.subTest(body=body):
                self.assertEqual(found(self.use(fill(WITHIN, "whenever box.n more than 4: " + body))), [want])
        self.assertEqual(found(self.use(fill(EXAMPLES, trace="Go(b1)", expect="whenever b1.n more than 4: " + self.NAMED))), [("unknown-field", "argument")])

    def test_vocabulary(self):
        """정의의 본문과 효과의 대상에서 이미 개체인 매개변수를 다시 찾는 것. 부르는 정의와 내보내는 사건에서는 오류다. 쓰지 않는 선언에서는 매개변수가
        이름일 수도 있고 그 이름이 있는지는 범위가 가르므로 막지 않는다(결정 422, C-77. 전에는 오류였다)."""
        odd = ("define roomy", "define odd(box) : yes or no\n  is roomy(room: room of box) equals yes\n\ndefine roomy")
        again = ("shelf of box.shelf used", "shelf of box used")
        for edits, vocab in ((((INV, "odd(box: box) equals yes"),), odd), ((), again)):
            with self.subTest(vocab=vocab):
                res = self.use(*edits, vocab=(vocab,))
                [d] = errors(res)
                self.assertEqual((res["exit"], d["code"], d["location"]["role"]), (2, "unknown-instance", "vocabulary"))
        for edits, vocab in (((), odd), (((ROW2, NOT + " Shut | nothing | nothing |"),), again)):
            with self.subTest(vocab=vocab, used=False):
                self.assertEqual([d["code"] for d in errors(self.use(*edits, vocab=(vocab,))) if d["code"].startswith("unknown")], [])

    def test_what_the_definition_reads(self):
        """이름을 넘기면 정의가 다시 넘긴 정의까지 보고 처음 읽는 필드 하나를 알린다. 필드를 읽지 않는 정의는 이름도 받는다."""
        head = "define roomy(room)"
        for text, want in (("define via(room) : yes or no\n  is roomy(room: room) equals yes", [self.CAP.format("via")]),
                           ("define two(room) : yes or no\n  is (room.open equals yes) and (room.cap at least 1)", [self.CAP.format("two").replace("cap", "open")]),
                           ("define same(room) : yes or no\n  is room equals room", [])):
            name = text.split("(")[0].split()[1]
            with self.subTest(name):
                exit_, got = self.both(f"{name}(room: r1) equals yes", vocab=((head, text + "\n\n" + head),))
                self.assertEqual((exit_, [x[1] for x in got]), (2 if want else 0, want))

    def test_what_is_read(self):
        """개체를 넘긴 것, 이름으로 찾은 것, 대상의 인스턴스, 인스턴스와 이름이 같은 묶은 변수는 읽는다."""
        for body in ("roomy(room: room of r1) equals yes", "roomy(room: box.shelf.room) equals yes", "(count of Told(b1)) at most 3",
                     "for every r1 in rooms: roomy(room: r1) equals roomy(room: r1)", "(count of Told(box)) at most 3"):
            with self.subTest(body=body):
                for guard in ("box.n at most 4", "box.n more than 4"):
                    self.assertEqual(self.said(self.use((INV, f"whenever {guard}: {body}"))), (0, []))


if __name__ == "__main__":
    unittest.main()
