# -*- coding: utf-8 -*-
"""C-75 의 시험. PR #237 의 남은 질문 넷에 소유자가 정한 답을 넣은 것이다(결정 411~415).

  cd goethe-lang
  python3 -m unittest tests.test_c75_answers_of_237

출력째로 지키는 것은 적합성 사례 c75-* 이다.
"""
import os
import re
import unittest
from unittest import mock

from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import found
from tests.test_c74_answers_of_236 import EXAMPLES, WITHIN, errors, fill

DEPOT = os.path.join(FIX, "c75", "depot")
INV = "box.n at most 4"
WHEN, NOT = "| box.n at least 1       |", "| not (box.n at least 1) |"
ROW1, ROW2 = WHEN + " Shut | nothing | Told(n: 0) |", NOT + " Shut | nothing | nothing    |"
NEVER = ("| box.n more than 4 |", "| not (box.n more than 4) |")
HEAD = "define roomy(room)"
EFFECT = "room.cap decreases by by"

# 두 자리에 두고 견줄 식(EveryPlaceTest): 개체와 이름과 값, 그것으로 찾은 것, 정의가 낸 것을 읽는 모든 꼴
PATHS = ("box", "b1", "s1", "r1", "box.n", "box.id", "box.shelf", "box.shelf.room", "box.shelf.sku", "box.shelf.id", "box.state", "box.full",
         "box.lines", "Open", "yes", "3", "zz", "s1.room", "box.n.foo", "box.lines.foo", "box.id.cap", "box.foo", "ln", "ln.room", "ln.id", "ln.q")
LOOKUPS = tuple(f"{k} of {p}" for k in ("room", "shelf", "box") for p in PATHS if p != "3")
DEFINED = tuple(f"{d}(box: {p})" for d in ("home", "found", "heavy") for p in ("box", "b1", "s1", "box.id", "box of box"))
SHAPES = ("({p}) equals ({p})", "({p}) equals r1", "({p}) at most 4", "(({p}) + 1) at most 9", "({p}) is one of Open, Shut",
          "roomy(room: {p}) equals yes", "same(room: {p}) equals yes", "light(shelf: {p}) equals yes", "heavy(box: {p}) at most 4",
          "(count of Told({p})) at most 3", "for every y in {p}: y.q at most 4", "(larger of ({p}) and 1) at most 9", "Half(n: {p}) at most 9")


class Depot(unittest.TestCase):
    """상자와 선반과 방의 작은 예(fixtures/c75/depot)의 사본. use.goethe 의 몇 곳을 바꿔 돌린다."""

    def setUp(self):
        self.c = Copy(self, ("depot.goethe", "depot.world", "half.goethe", "has_some.goethe", "pick.goethe", "use.goethe"), DEPOT)

    def use(self, *edits, vocab=(), world=(), argv=("check",)):
        for name, changes in (("use.goethe", edits), ("depot.goethe", vocab), ("depot.world", world)):
            text = read(os.path.join(DEPOT, name))
            for old, new in changes:
                self.assertEqual(text.count(old), 1, old)
                text = text.replace(old, new)
            self.c.write(name, text)
        return self.c.run(argv[0], "use.goethe", *argv[1:], "--world", "depot.world")

    def said(self, res):
        return res["exit"], [x for x, _ in found(res)]

    def function(self, name, head, gives, requires="none", always="none"):
        self.c.write(name.lower() + ".goethe", f"function {name}{head}  uses Depot  grammar: 2\nunapproved\n\nrequires\n  {requires}\n"
                                               f"gives\n{gives}\nalways\n  {always}\n")

    def told(self, res):
        return res["exit"], [(d["code"], d["message"]) for d in errors(res)]

    def both(self, body, **kw):
        """식 body 를 탐색이 계산하는 불변식과 계산하지 않는 불변식에 둔 두 결과."""
        return [self.told(self.use((INV, f"whenever {guard}: {body}"), **kw)) for guard in ("box.n at most 4", "box.n more than 4")]


class SwappedNameTest(Depot):
    """결정 411: 개체와 그 이름을 바꿔 쓴 오류는 무엇이 무엇이고 어떻게 적는지를 말한다. 코드와 종료 코드는 그대로다."""

    ROOM = "알 수 없는 필드: cap. {0} 은(는) Room 의 개체가 아니라 그 이름이라 정의 roomy 이(가) .cap 을(를) 읽지 못합니다. {0} 대신 room of {0} 이라고 적습니다"
    ITSELF = "{0} of {1}: {1} 은(는) 이름이 아니라 이미 {2} 의 개체입니다. {0} of 없이 {1} 이라고만 적습니다"

    def test_the_texts(self):
        for body, code, says in (
                ("roomy(room: r1) equals yes", "unknown-field", self.ROOM.format("r1")),
                ("(count of Told(box of box)) at most 3", "unknown-instance", self.ITSELF.format("box", "box", "Box")),
                ("(count of Told(box of b1)) at most 3", "unknown-instance", self.ITSELF.format("box", "b1", "Box")),
                ("for every x in rooms: roomy(room: room of x) equals yes", "unknown-instance", self.ITSELF.format("room", "x", "Room")),
                ("roomy(room: room of box) equals yes", "unknown-instance", "room of box: box 은(는) Room 이(가) 아니라 Box 을(를) 가리킵니다. room of 뒤에는 "
                 "Room 의 인스턴스의 이름이나 Room 을(를) 가리키는 필드를 적습니다"),
                ("light(shelf: home(box: box)) equals yes", "unknown-field", "알 수 없는 필드: used. home(box: box) 이(가) 낸 값은 Shelf 의 개체가 아니라 그 이름이라 정의 "
                 "light 이(가) .used 을(를) 읽지 못합니다. home(box: box) 의 정의가 shelf of <경로> 로 찾은 개체를 내게 합니다")):
            with self.subTest(body=body):
                computed, never = self.both(body)
                self.assertEqual(computed, never)
                self.assertEqual(never, (2, [(code, says)]))

    def test_what_it_says_to_write_works(self):
        """글이 적으라는 대로 고치면 읽힌다."""
        for body in ("roomy(room: r1) equals roomy(room: r1)", "(count of Told(box of box)) at most 3", "(count of Told(box of b1)) at most 3"):
            with self.subTest(body=body):
                _, [(_, text)] = self.both(body)[1]
                for old, new in re.findall(r"(\S+) 대신 (.+?) 이라고", text) + re.findall(r"^(.+?): .* of 없이 (\S+) 이라고만", text):
                    body = body.replace(old if " of " in old else f": {old})", new if " of " in old else f": {new})")
                self.assertEqual([self.said(self.use((INV, body)))], [(0, [])], body)

    def test_where_the_name_was_passed(self):
        """이름을 넘겨받은 정의가 다시 넘겨도 고칠 곳은 처음 넘긴 곳이다. 정의의 본문에서 넘긴 것은 그 정의의 줄이다."""
        via = "define via(room) : yes or no\n  is roomy(room: room) equals yes\n\n"
        for guard in ("box.n at most 4", "box.n more than 4"):
            res = self.use((INV, f"whenever {guard}: via(room: r1) equals yes"), vocab=((HEAD, via + HEAD),))
            [d] = errors(res)
            self.assertEqual((d["location"]["role"], d["message"]), ("feature", self.ROOM.format("r1").replace("roomy", "via")))
            inner = "define far(shelf) : yes or no\n  is via(room: shelf.room) equals yes\n\n"
            res = self.use((INV, f"whenever {guard}: far(shelf: shelf of s1) equals yes"), vocab=((HEAD, inner + via + HEAD),))
            [d] = errors(res)
            self.assertEqual((d["location"]["role"], d["message"]), ("vocabulary", self.ROOM.format("shelf.room").replace("roomy", "via")))

    def test_an_event_that_got_a_name(self):
        """사건에 이름을 넘기면 효과의 양이 필드를 읽지 못한다. 효과가 아니라 내보낸 행의 잘못이다. 효과의 대상(room.cap)은 이름도 받는다."""
        moved, told = "Moved(room: box.shelf.room, by: 0)", ("emitted  : Told", "emitted  : Moved")
        self.assertEqual(self.said(self.use((ROW1, f"{WHEN} Shut | nothing | {moved} |"), told)), (0, []))
        for row, other in (WHEN, NOT), NEVER:
            res = self.use((ROW1, f"{row} Shut | nothing | {moved} |"), (NOT, other), told, vocab=((EFFECT, "room.cap decreases by room.cap"),))
            [d] = errors(res)
            self.assertEqual((res["exit"], d["code"], d["location"]["row"]), (2, "unknown-field", "1"))
            self.assertIn("box.shelf.room 은(는) Room 의 개체가 아니라 그 이름이라 사건 Moved 이(가) .cap 을(를) 읽지 못합니다", d["message"])


class EveryPlaceTest(Depot):
    """결정 412: 계산하면 읽지 못해 오류(2)인 식은 탐색이 계산하지 않는 자리에서도 같은 코드와 글의 읽을 때의 오류(2)다.

    꼴을 하나씩 적지 않고, 같은 식을 두 자리에 두고 견준다."""

    def forms(self):
        for p in PATHS + LOOKUPS + DEFINED:
            for shape in SHAPES:
                text = shape.replace("({p})", "({p})" if " of " in p else "{p}").replace("{p}", p)
                yield f"for every ln in box.lines: {text}" if re.search(r"\bln\b", text) else text

    def test_the_same_expression_in_two_places(self):
        """계산해서 오류(2)인 식은 계산하지 않아도 같은 오류다. 그리고 읽을 때의 검사를 끄고 계산하면 멈추는 식과 그 검사가 막는 식이 같다. 읽을 수 있는
        식을 막지도, 읽지 못할 식을 놓치지도 않는다."""
        seen, reads = {}, {"unknown-field", "unknown-instance", "unknown-name"}
        for body in dict.fromkeys(self.forms()):
            computed, never = self.both(body)
            if computed[1] and computed[1][0][0] == "expr-syntax":      # 글에 식 전체가 실려 두 자리의 글이 다르다
                continue
            with mock.patch("goethe_lang.unused.broken_reads", lambda *a: []):
                raw = self.told(self.use((INV, f"whenever {INV}: {body}")))
            with self.subTest(body=body):
                self.assertNotIn(3, (computed[0], never[0]))
                self.assertEqual(raw[0] in (2, 3), never[0] == 2, (raw, never))
                if never[0] == 2:
                    self.assertEqual(computed, never)
                    if {c for c, _ in raw[1]} <= reads:     # 읽지 못한 글은 두 때가 같은 곳에서 짓는다(결정 411)
                        self.assertEqual(raw, never)
            seen[never[0]] = seen.get(never[0], 0) + 1
        self.assertGreater(min(seen[0], seen[2]), 50, seen)

    def test_every_other_place(self):
        """행의 when, does, emits, 기한, 예시, 효과의 대상과 양, 정의의 본문."""
        told, moved = ("emitted  : Told", "emitted  : {}"), "Moved(room: room of box.shelf.room, by: 0)"
        for p, code in (("room of box.shelf", "unknown-instance"), ("box of box", "unknown-instance"), ("room of box.id", "unknown-instance")):
            cond = f"roomy(room: {p}) equals yes" if p.startswith("room") else f"heavy(box: {p}) at most 4"
            num = f"sum of 1 for x in box.lines where {cond}"
            probe = ((HEAD, f"define probe(box) : yes or no\n  is {cond}\n\n{HEAD}"),)
            for what, computed, never, vocab in (
                    ("when", ((WHEN, f"| {cond} |"), (NOT, f"| not ({cond}) |")),
                     ((WHEN, f"| (box.n more than 4) and ({cond}) |"), (NOT, f"| not ((box.n more than 4) and ({cond})) |")), ()),
                    ("does", ((ROW1, f"{WHEN} Shut | box.best becomes {num} | Told(n: 0) |"),),
                     ((ROW1, f"{NEVER[0]} Shut | box.best becomes {num} | Told(n: 0) |"), (NOT, NEVER[1])), ()),
                    ("emits", ((ROW1, f"{WHEN} Shut | nothing | Told(n: {num}) |"),),
                     ((ROW1, f"{NEVER[0]} Shut | nothing | Told(n: {num}) |"), (NOT, NEVER[1])), ()),
                    ("기한", (fill(WITHIN, cond),), (fill(WITHIN, "whenever box.n more than 4: " + cond),), ()),
                    ("예시", (fill(EXAMPLES, trace="Go(b1)", expect=cond.replace("box.", "b1.").replace("of box", "of b1")),),
                     (fill(EXAMPLES, trace="Go(b1)", expect="whenever b1.n more than 4: " + cond.replace("box.", "b1.").replace("of box", "of b1")),), ()),
                    ("효과의 양", ((ROW1, f"{WHEN} Shut | nothing | {moved} |"), fill(told, "Moved")), (), ((EFFECT, f"room.cap decreases by {num}"),)),
                    ("정의", ((INV, "probe(box: box) equals yes"),), ((INV, "whenever box.n more than 4: probe(box: box) equals yes"),), probe)):
                with self.subTest(what, p=p):
                    got = [self.use(*edits, vocab=vocab) for edits in (computed, never)]
                    if what == "효과의 양" and p.startswith("room"):    # 내보내지 않는 사건의 조회는 막지 않는다(결정 422, C-77. 전에는 오류였다)
                        self.assertEqual([(r["exit"], {d["code"] for d in errors(r)}) for r in got], [(2, {code}), (0, set())], [messages(r) for r in got])
                        continue
                    self.assertEqual([(r["exit"], {d["code"] for d in errors(r)}) for r in got], [(2, {code})] * 2, [messages(r) for r in got])
                    self.assertEqual({d["message"] for d in errors(got[0])}, {d["message"] for d in errors(got[1])})

    def test_a_definition_that_passes_a_field_on(self):
        """정의의 본문은 넘겨받은 개체의 필드만 읽는다. 참조 필드를 그대로 넘기면 이름이다."""
        far = ((HEAD, f"define far(shelf) : yes or no\n  is roomy(room: shelf.room) equals yes\n\n{HEAD}"),)
        says = SwappedNameTest.ROOM.format("shelf.room")
        for body in ("far(shelf: shelf of s1) equals yes", INV):
            for guard in ("box.n at most 4", "box.n more than 4"):
                res = self.use((INV, f"whenever {guard}: {body}"), vocab=far)
                [d] = errors(res)
                self.assertEqual((res["exit"], d["message"], d["location"]["role"]), (2, says, "vocabulary"))

    def test_a_definition_is_read_with_what_it_gets(self):
        """같은 정의도 넘긴 것에 따라 읽거나 읽지 못한다. 이름만 넘기는 정의는 이름으로 찾는다(C-74 는 매개변수를 늘 개체로 보아 이것을 막았다)."""
        by_name = ((HEAD, f"define named(room) : yes or no\n  is roomy(room: room of room) equals yes\n\n{HEAD}"),)
        self.assertEqual(self.both("named(room: r1) equals yes", vocab=by_name), [(0, []), (0, [])])
        computed, never = self.both("named(room: room of r1) equals yes", vocab=by_name)
        self.assertEqual(computed, never)
        self.assertEqual((never[0], never[1][0][0]), (2, "unknown-instance"))

    def test_an_effect_is_read_with_what_the_row_sends(self):
        """행이 이름을 실으면 효과는 이름으로 찾는다. #237 이 매개변수를 늘 개체로 보아 막던 바른 글이다."""
        by_name = ((EFFECT, "room of room cap decreases by by"),)
        for arg, want in (("box.shelf.room", (0, [])), ("room of box.shelf.room", (2, ["unknown-instance"]))):
            for row, other in (WHEN, NOT), NEVER:
                with self.subTest(arg=arg, row=row):
                    res = self.use((ROW1, f"{row} Shut | nothing | Moved(room: {arg}, by: 1) |"), (NOT, other), ("emitted  : Told", "emitted  : Moved"),
                                   vocab=by_name)
                    exit_, codes = self.said(res)
                    self.assertEqual((exit_ if want[0] else 0, [c for c in codes if c != "vacuous"]), want, messages(res))

    def test_what_this_feature_does_not_use(self):
        """이 기능이 부르지 않는 정의와 내보내지 않는 사건에 무엇을 넘길지는 다른 기능이 정한다. 개체를 넘겨도 이름을 넘겨도 읽지 못할 때만 막는다."""
        for old, new, want in (
                (HEAD, "define named(room) : yes or no\n  is roomy(room: room of room) equals yes\n\n" + HEAD, (0, [])),
                (HEAD, "define pair(room, shelf) : yes or no\n  is (roomy(room: room of room) equals yes) and (roomy(room: room of shelf.room) equals yes)\n\n" + HEAD, (0, [])),
                (HEAD, "define both(room) : yes or no\n  is (room.open equals yes) and (roomy(room: room of room) equals yes)\n\n" + HEAD, (2, ["unknown-instance"])),
                (HEAD, "define far(shelf) : yes or no\n  is roomy(room: room of shelf) equals yes\n\n" + HEAD, (0, [])),      # 결정 422(C-77). 전에는 오류였다
                (EFFECT, "room of room cap decreases by by", (0, [])),
                (EFFECT, "room of room cap decreases by room.cap", (2, ["unknown-instance"]))):
            with self.subTest(new=new):
                res = self.use(vocab=((old, new),))
                self.assertEqual(self.said(res), want, messages(res))

    def test_what_depends_on_the_value(self):
        """범위의 어떤 값에서는 읽는 조회는 계산할 때 그 값에서만 오류다. 어느 값에서도 못 찾으면 읽을 때의 오류다."""
        body = "(count of Told(box of box.shelf.sku)) at most 3"
        for sku, more, want in (("k1", "", (2, 2)), ("b1", "", (0, 0)), ("b1", "  shelf s2: used 0, room r1, sku k2\n  box b3: n 1, best 0, full no, shelf s2\n", (2, 0))):
            with self.subTest(sku=sku, more=bool(more)):
                computed, never = self.both(body, world=(("sku k1\n", f"sku {sku}\n{more}"),))
                self.assertEqual((computed[0], never[0]), want, (computed, never))
        self.assertEqual(computed[1], [("unknown-stock", "범위 depot 의 Shelf s2 이(가) 범위에 없는 Box k2 을(를) 가리킵니다. box of box.shelf.sku 이(가) 그 "
                                                         "이름으로 찾습니다")])        # 고칠 곳은 범위의 줄이다(결정 416. 예전에는 unknown-instance)

    def test_an_item_that_points_nowhere(self):
        """목록의 항목이 범위에 없는 방을 적으면(범위를 읽을 때 보지 않음) 그 방을 찾는 식은 어디서나 읽지 못한다."""
        for body, said in (("for every ln in box.lines: roomy(room: room of ln.room) equals yes", "room of ln.room"),
                           ("for every ln in box.lines: roomy(room: ln.room) equals yes", "ln.room"), ("for every ln in box.lines: ln.room.cap at most 4", "ln.room")):
            with self.subTest(body=body):
                computed, never = self.both(body, world=(("r1 x 1", "r9 x 1"),))
                self.assertEqual([computed, never], [(2, [("unknown-stock", "범위 depot 의 Box b1 이(가) 범위에 없는 Room r9 을(를) 가리킵니다. "
                                                           f"{said}(use.goethe:20) 이(가) 그 이름으로 찾습니다")])] * 2)

    def test_an_id_is_not_a_number(self):
        """이름을 셈하거나 크기를 견주는 식. 예전에는 계산할 때 value-kind 나 종료 코드 3 이었다."""
        for body in ("box.id at most 4", "(box.id + 1) at most 9", "(box.id divided by 2 rounded down to 1) at most 9", "Half(n: box.id) at most 4"):
            with self.subTest(body=body):
                computed, never = self.both(body)
                self.assertEqual(computed, never)
                self.assertEqual((never[0], [c for c, _ in never[1]]), (2, ["expr-kind"]))
                self.assertIn("box.id 은(는) 수가 아닙니다", never[1][0][1])


class CitedAnywhereTest(Depot):
    """결정 413: does 와 emits 밖의 근거도 두 칸에서와 똑같이 본다."""

    DIVIDE = "(4 divided by (box.n + 1) rounded down to 1)"

    def places(self, e):
        yield "does", ((ROW1, f"{WHEN} Shut | box.best becomes {e} | Told(n: 0) |"),), ()
        yield "emits", ((ROW1, f"{WHEN} Shut | nothing | Told(n: {e}) |"),), ()
        yield "when", ((WHEN, f"| ({e}) at least 0 |"), (NOT, f"| not (({e}) at least 0) |")), ()
        yield "불변식", ((INV, f"({e}) at most 4"),), ()
        yield "기한", (fill(WITHIN, f"({e}) at most 4"),), ()
        yield "예시", (fill(EXAMPLES, trace="Go(b1)", expect=f"({e.replace('box.n', 'b1.n')}) at most 4"),), ()
        yield "정의", ((INV, "part(box: box) at most 4"),), ((HEAD, f"define part(box) : Small\n  is {e}\n\n{HEAD}"),)

    def test_a_unit_it_does_not_call(self):
        """있는 명제든 없는 명제든 같은 코드와 글의 실패(1)다."""
        says = "의 Half 을(를) 그 since 가 감싼 식이 부르지 않습니다. 근거로 인용하는 명제는 그 식이 바로 부르는 함수나 결정표의 것입니다"
        for ref in ("Half.I1", "Half.I9"):
            for what, edits, vocab in self.places(f"{self.DIVIDE} since {ref}"):
                with self.subTest(what, ref=ref):
                    res = self.use(*edits, vocab=vocab)
                    got = {(d["code"], d["params"]["form"], d["message"].partition(": ")[2]) for d in errors(res) if d["code"] != "vacuous"}
                    self.assertEqual((res["exit"], got), (1, {("since-unknown", "unit-uncalled", f"근거 {ref} {says}")}), messages(res))

    def test_what_is_taken(self):
        """부르는 단위의 있는 명제, 폴더에 없는 이름(결정 408), 같은 이름의 기능이 있는 단위."""
        for ref in ("Ghost.I1", "Grid.I1"):
            self.function("Grid", "(n: Small) : Small", "  n")
            self.c.write("grid_feature.goethe", read(os.path.join(DEPOT, "use.goethe")).replace("feature Use", "feature Grid"))
            for what, edits, vocab in self.places(f"{self.DIVIDE} since {ref}"):
                with self.subTest(what, ref=ref):
                    self.assertNotIn("since-unknown", self.said(self.use(*edits, vocab=vocab))[1])
        for what, edits, vocab in self.places("Half(n: box.n) since Half.I1"):
            if what != "정의":        # 정의는 함수를 부르지 못한다
                with self.subTest(what):
                    self.assertNotIn("since-unknown", self.said(self.use(*edits, vocab=vocab))[1])

    def test_a_call_without_numbers(self):
        """수 입력이 없는 단위의 부름에 붙인 인용도 두 칸 밖에서 읽는다. 명제가 거짓인 값이면 어디서나 같은 실패다(결정 407). 예전에는 두 칸 밖에서
        since-unread(2)였다."""
        for claim, want in (("result at most 3", set()), ("result at least 3", {"cited-false"})):
            self.c.write("pick.goethe", read(os.path.join(DEPOT, "pick.goethe")).replace("always\n  none", f"always\n  I1  {claim}\n      requires checked"))
            for what, edits, vocab in self.places("Pick(ok: box.full) since Pick.I1"):
                if what != "정의":
                    with self.subTest(what, claim=claim):
                        res = self.use(*[(a, b.replace("box.full", "b1.full") if what == "예시" else b) for a, b in edits], vocab=vocab)
                        got = {d["code"] for d in errors(res)} - {"vacuous", "invariant-broken"}
                        self.assertEqual(got, want, messages(res))
                        self.assertLess(res["exit"], 2)

    def test_a_unit_that_cannot_be_read(self):
        """부르지 않는 단위의 파일은 열어 보지 않는다. 읽지 못하는 파일의 이름을 들어도 같은 실패다."""
        self.c.write("grid.goethe", "function Grid(n: Small) : Small  uses Depot  grammar: 2\n망가진 글\n")
        for what, edits, vocab in self.places(f"{self.DIVIDE} since Grid.I1"):
            with self.subTest(what):
                self.assertIn("since-unknown", self.said(self.use(*edits, vocab=vocab))[1])


class YesNoInputTest(Depot):
    """결정 414: 거절할 수 있거나 requires 가 있는 단위의 예·아니오 답은 부름 뒤에 since 를 적으면 함수와 결정표의 예·아니오 입력에도 준다."""

    def row(self, value, row=ROW1, **kw):
        when, _, rest = row.partition("| Shut | nothing |")
        return self.use((row, f"{when}| Shut | box.best becomes {value} |{rest}"), **kw)

    def test_the_input_gets_the_answer(self):
        """부름은 참과 거짓을 내지만 입력에는 yes 나 no 가 간다. Pick 은 yes 에 3, no 에 1 을 낸다."""
        self.function("Never", "(n: Small) : yes or no, refuses Empty", "  when n at least 1: no\n  when n less than 1: refused Empty")
        self.function("Need", "(n: Small) : yes or no", "  yes", "n at least 1")
        for value, want in (("HasSome(n: box.n) since guard", 3), ("Never(n: box.n) since guard", 1), ("Need(n: box.n) since guard", 3)):
            for best, ok in ((want, True), (4 - want, False)):
                with self.subTest(value=value, best=best):
                    text = f"whenever ((box.state equals Shut) and (box.n at least 1)): box.best equals {best}"
                    res = self.use((ROW1, f"{WHEN} Shut | box.best becomes Pick(ok: {value}) | Told(n: Pick(ok: {value})) |"), (INV, text))
                    self.assertEqual(self.said(res), (0, []) if ok else (1, ["invariant-broken"]), messages(res))

    def test_a_table_and_a_named_type(self):
        flag = (("entity Room\n", "type Flag is yes or no\n\nentity Room\n"),)
        self.c.write("grid.goethe", "decision Grid(ok: Flag, n: Small) : Small  uses Depot  grammar: 2\nunapproved\n\ntable\n"
                                    "  | # | ok  | n           | result |\n  | 1 | yes | at least 1  | 2      |\n  | 2 | yes | less than 1 | 2      |\n"
                                    "  | 3 | no  | any         | 0      |\n"
                                    "always\n  none\n")
        text = "whenever ((box.state equals Shut) and (box.n at least 1)): box.best equals 2"
        res = self.use((ROW1, f"{WHEN} Shut | box.best becomes Grid(ok: HasSome(n: box.n) since guard, n: 0) | Told(n: 0) |"), (INV, text), vocab=flag)
        self.assertEqual(self.said(res), (0, []), messages(res))

    def test_nested(self):
        """안팎의 단위가 모두 거절할 수 있으면 부름마다 근거를 적는다."""
        self.function("Tell", "(ok: yes or no) : yes or no, refuses Bad", "  when ok equals yes: yes\n  when ok equals no: refused Bad")
        inner = "HasSome(n: box.n) since guard"
        self.assertEqual(self.said(self.row(f"Pick(ok: Tell(ok: {inner}) since guard)")), (0, []))
        self.assertEqual(self.said(self.row(f"Pick(ok: Tell(ok: {inner}))")), (2, ["function-call"]))
        self.assertEqual(self.said(self.row("Pick(ok: Tell(ok: HasSome(n: box.n)) since guard)")), (2, ["function-call"]))

    def test_the_refusing_branch_still_fails(self):
        res = self.row("Pick(ok: HasSome(n: box.n) since guard)", row=ROW2)
        self.assertEqual(self.said(res), (1, ["negative-reached", "vacuous"]), messages(res))

    def test_the_other_commands_read_it(self):
        for name in ("questions", "expand", "fmt"):
            with self.subTest(command=name):
                res = self.row("Pick(ok: HasSome(n: box.n) since guard)", argv=(name,))
                self.assertEqual((res["exit"], found(res)), (0, []), messages(res))

    def test_what_stays_an_error(self):
        """근거가 없는 부름, 부름이 아닌 값의 since, when 이 없는 자리, 함수의 본문(결정 397). 거절도 requires 도 없는 단위의 부름은 이제 받는다(결정 421.
        test_c77_owner_rules)."""
        for value, code in (("HasSome(n: box.n)", "function-call"), ("yes since guard", "since-unread"), ("box.full since guard", "since-unread")):
            with self.subTest(value=value):
                self.assertEqual(self.said(self.row(f"Pick(ok: {value})")), (2, [code]))
        self.assertEqual(self.said(self.use((INV, "Pick(ok: HasSome(n: box.n) since guard) at most 4"))), (1, ["since-guard", "invariant-broken"]))
        for file, body in (("outer", "  when n at least 1: Pick(ok: HasSome(n: n) since guard)\n  when n less than 1: 0"),
                           ("outer", "  when n at least 1: Pick(ok: HasSome(n: n) since guard) since guard\n  when n less than 1: 0")):
            self.function("Outer", "(n: Small) : Small", body)
            self.use()
            self.assertEqual(self.said(self.c.check(file + ".goethe", "--world", "depot.world")), (2, ["function-form"]))


if __name__ == "__main__":
    unittest.main()
