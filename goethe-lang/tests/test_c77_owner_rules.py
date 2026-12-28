# -*- coding: utf-8 -*-
"""C-77 의 시험. 평가 반복 20바퀴의 오류 3, 6, 7 과 PR #240 의 남은 질문 둘에 소유자가 정한 규칙 다섯이다(결정 419~423).

  cd goethe-lang
  python3 -m unittest tests.test_c77_owner_rules

출력째로 지키는 것은 적합성 사례 c77-* 이다.
"""
import itertools
import os
import unittest

from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c74_answers_of_236 import errors

C77 = os.path.join(FIX, "c77")
IMPL = '''class Service:
    def __init__(self, world):
        self.boxes = {k: dict(v) for k, v in world["entities"]["Box"].items()}
        self.state = dict.fromkeys(self.boxes, "Open")
        self.caps = {k: v["cap"] for k, v in world["entities"]["Room"].items()}

    def handle(self, event, box):
        if self.state[box] == "Shut":
            return []
        self.state[box] = "Shut"
        some = self.boxes[box]["n"] >= 1
        self.boxes[box]["full"] = "yes" if some else "no"
        if some:
            return [("Told", box, {"n": 3}), ("Said", box, {"ok": "yes"})]
        self.boxes[box]["level"] = "Low"
        return [("Said", box, {"ok": "no"})]

    def observe(self):
        return {"Box.state": self.state, **{"Box." + f: {k: v[f] for k, v in self.boxes.items()} for f in ("full", "level")},
                "Room.cap": self.caps}
'''


def folder(test, name):
    src = os.path.join(C77, name)
    return Copy(test, sorted(n for n in os.listdir(src) if not n.startswith(".")), src)


def said(res):
    return res["exit"], [d["code"] for d in errors(res)]


def told(res):
    return res["exit"], [(d["code"], d["message"]) for d in errors(res)]


class EveryElementTest(unittest.TestCase):
    """결정 419: for some 과 for every 는 원소를 모두 계산하고, 값이 정해지지 않는 원소가 하나라도 있으면 실패다."""

    LANES = ("lane a: cars 2, people 4", "lane b: cars 0, people 0", "lane c: cars 1, people 1")
    RATE = "((lane.people divided by lane.cars rounded down to 1) since I2)"
    SOME, EVERY = f"for some lane in lanes: {RATE} at least 2", f"for every lane in lanes: {RATE} at least 2"
    FINE = "(sum of lane.cars for lane in lanes) at least 0"
    WHY = "0 을(를) 0 으로 나눕니다"

    def setUp(self):
        self.c = folder(self, "lane")
        self.turn, self.vocab = (read(self.c.path(n)) for n in ("turn.goethe", "lane.goethe"))

    def orders(self, *edits, vocab=(), more="", argv=("check",)):
        """범위의 차로 줄의 모든 차례에서 낸 결과들. 답(종료 코드, 오류의 코드와 글)이 하나인지도 본다."""
        for name, text, changes in (("turn.goethe", self.turn, edits), ("lane.goethe", self.vocab, vocab)):
            for old, new in changes:
                self.assertEqual(text.count(old), 1, old)
                text = text.replace(old, new)
            self.c.write(name, text + (more if name == "turn.goethe" else ""))
        out = []
        for lanes in itertools.permutations(self.LANES):
            self.c.write("small.world", "world small\n  " + "\n  ".join(lanes) + "\n  light t1: -\n")
            out.append(self.c.run(argv[0], "turn.goethe", *argv[1:], "--world", "small.world"))
        self.assertEqual(len({(r["exit"], *sorted(told(r)[1])) for r in out}), 1, [told(r) for r in out])
        return out

    def fails(self, *edits, code="invariant-broken", **kw):
        for res in self.orders(*edits, **kw):
            self.assertEqual(res["exit"], 1, messages(res))
            self.assertIn(code, said(res)[1])
            self.assertTrue([m for m in messages(res) if self.WHY in m], messages(res))

    def test_invariants(self):
        for text in (self.SOME, self.EVERY, f"for some x in lanes: for some lane in lanes: ((x.cars at least 1) and ({self.RATE} at least 2))",
                     f"(sum of lane.cars for lane in lanes where {self.RATE} at least 2) at least 0", f"(sum of {self.RATE} for lane in lanes) at least 0"):
            with self.subTest(text=text):
                self.fails((self.SOME, text))

    def test_the_other_places(self):
        plain = (self.SOME, self.FINE)
        when = ("| 1 | Red   | Tick | any  | Green | nothing | Turned() |",
                f"| 1 | Red | Tick | {self.SOME} | Green | nothing | Turned() |\n  | 3 | Red | Tick | not ({self.SOME}) | Red | nothing | nothing |")
        within = ("within\n  none", f"within\n  L1  within 1 minutes of Turned(light): {self.SOME}\n      requires checked")
        for what, code, edits, kw in (
                ("when", "negative-reached", (plain, when), {}), ("within", "within", (plain, within), {}),
                ("examples", "example-conflict", (plain,), {"more": f"\nexamples\n  E1  trace: Tick(t1)\n      expect: {self.SOME}\n"})):
            with self.subTest(what):
                self.fails(*edits, code=code, **kw)

    def test_a_list_in_a_define(self):
        """정의는 넘겨받은 개체의 목록을 돈다. 목록의 항목을 적은 차례도 답을 가르지 않는다."""
        self.c.write("lane.goethe", self.vocab.replace("entity Light\n", "entity Car\n  lane  : Lane\n  seats : Count\n\nentity Light\n  cars  : list of Car\n")
                     .replace("event Tick(light)", "define busy(light) : yes or no\n  is for some car in light.cars: "
                              "((4 divided by car.seats rounded down to 1) since Turn.I2) at least 2\n\nevent Tick(light)"))
        self.c.write("turn.goethe", self.turn.replace(self.SOME, "for every light in lights: busy(light: light) equals yes"))
        found = set()
        for cars in itertools.permutations(("a x 2", "a x 0", "a x 4")):
            self.c.write("small.world", f"world small\n  {self.LANES[0]}\n  light t1: {', '.join(cars)}\n")
            found.add((lambda got: (got[0], *got[1]))(told(self.c.run("check", "turn.goethe", "--world", "small.world"))))
        self.assertEqual(len(found), 1, found)
        [(code, (first, text), *_)] = found
        self.assertEqual((code, first), (1, "invariant-broken"))
        self.assertIn("4 을(를) 0 으로 나눕니다", text)

    def test_one_sentence_still_reads_from_the_left(self):
        """원소 하나 안의 and, either, whenever 는 왼쪽부터 보고 답이 정해지면 뒤를 보지 않는다."""
        rate = f"({self.RATE} at least 2)"
        for text in (f"for some lane in lanes: ((lane.cars at least 1) and {rate})", f"for every lane in lanes: whenever lane.cars at least 2: {rate}",
                     f"for every lane in lanes: either (lane.cars at most 1) or {rate}",
                     f"either ((sum of lane.cars for lane in lanes) at least 1) or ({self.SOME})"):
            with self.subTest(text=text):
                self.assertEqual({said(r)[0] for r in self.orders((self.SOME, text))}, {0})

    def test_the_answer_without_the_failing_lane(self):
        """값이 모두 정해지면 답은 전과 같다."""
        self.LANES = ("lane a: cars 2, people 4", "lane c: cars 1, people 1")
        self.assertEqual({said(r)[0] for r in self.orders()}, {0})
        self.assertEqual({(r["exit"], *said(r)[1]) for r in self.orders((self.SOME, self.EVERY))}, {(1, "invariant-broken")})


class Depot(unittest.TestCase):
    """상자와 선반과 방의 작은 예(fixtures/c77/depot)의 사본. use.goethe 의 몇 곳을 바꿔 돌린다."""

    INV, WHEN = "box.n at most 4", "box.n at least 1"
    VALUES = {"best": "1", "full": "yes", "level": "High", "Told": "0", "Said": "yes", "Graded": "Low"}

    ROWS = ("  | # | n           | best        | result |\n  | 1 | at least 1  | at least 1  | {0}   |\n  | 2 | at least 1  | less than 1 | {0}   |\n"
            "  | 3 | less than 1 | any         | {1}   |\n")

    def setUp(self):
        self.c = folder(self, "depot")
        self.text, self.vocab = (read(self.c.path(n)) for n in ("use.goethe", "depot.goethe"))

    def use(self, *edits, vocab=(), world=None, argv=("check",), **values):
        """첫 행의 새 값(best, full, level)과 사건의 값(Told, Said, Graded)을 values 로 바꾸고 명령을 돌린 결과."""
        now = [(f"box.{k} becomes {v}" if k[0].islower() else f"{k}({ {'Told': 'n', 'Said': 'ok', 'Graded': 'level'}[k] }: {v})", k) for k, v in self.VALUES.items()]
        swaps = [(old, old[:len(old) - len(self.VALUES[k]) - (not k[0].islower())] + values[k] + ("" if k[0].islower() else ")")) for old, k in now if k in values]
        for name, text, changes in (("use.goethe", self.text, swaps + list(edits)), ("depot.goethe", self.vocab, vocab)):
            for old, new in changes:
                self.assertGreaterEqual(text.count(old), 1, old)
                text = text.replace(old, new, 1)
            self.c.write(name, text)
        if world is not None:
            self.c.write("depot.world", world)
        return self.c.run(argv[0], "use.goethe", *argv[1:], "--world", "depot.world")

    def holds(self, body, **values):
        """첫 행을 지난 상자 b1 에서 body 가 성립하는가. 성립하지 않는 말도 함께 넣어, 담긴 값을 실제로 견주는지 본다."""
        text = "whenever ((box.state equals Shut) and (box.n at least 1)): "
        self.assertEqual(said(self.use((self.INV, text + body), **values)), (0, []))
        self.assertEqual(said(self.use((self.INV, f"{text}not ({body})"), **values)), (1, ["invariant-broken"]))

    def function(self, name, head, gives, requires="none", always="none"):
        self.c.write(name.lower() + ".goethe", f"function {name}{head}  uses Depot  grammar: 2\nunapproved\n\nrequires\n  {requires}\n\ngives\n{gives}\n\nalways\n  {always}\n")

    def table(self, name, head, rows):
        self.c.write(name.lower() + ".goethe", f"decision {name}{head}  uses Depot  grammar: 2\nunapproved\n\ntable\n{rows}\nalways\n  none\n")


class WordSinceTest(Depot):
    """결정 420: 열거 필드의 새 값이 부름이면 그 뒤의 since 는 emits 에서와 같은 뜻이다."""

    CALLS = ("Grade(n: box.n - 1) since guard", "Grade(n: box.n) since Grade.I1", "Grade(n: (box.n - 1) since guard)", "Grade(n: box.n - 1) since I1",
             "Grade(n: box.n - 1)", "Grade(n: box.n - 1) since Grade.I1", "Grade(n: box.n) since guard", "Grade(n: box.n) since Grade.I9",
             "Grade(n: box.n + 3) since guard", "Mark(ok: box.full) since guard", "Mark(ok: box.full) since Mark.I1", "grade(box: box) since guard", "Grade(n: box.n)")

    def test_as_in_emits(self):
        """같은 부름을 does 와 emits 에 두면 종료 코드와 진단의 코드가 같다."""
        seen = set()
        for call in self.CALLS:
            with self.subTest(call=call):
                field, event = self.use(level=call), self.use(Graded=call)
                self.assertEqual(said(field), said(event), (messages(field), messages(event)))
                seen.add(field["exit"])
        self.assertEqual(seen, {0, 1, 2})

    def test_the_two_forms(self):
        for call in ("Grade(n: box.n - 1) since guard", "Grade(n: box.n) since Grade.I1"):
            with self.subTest(call=call):
                self.holds("box.level equals High", level=call)

    def test_a_table(self):
        self.table("Rank", "(n: Small, best: Small) : Level", self.ROWS.format("High", "Low "))
        self.holds("box.level equals High", level="Rank(n: box.n - 1, best: box.best) since guard")

    def test_the_claims_are_checked(self):
        """근거로 든 명제가 그 값에서 거짓이면 실패이고, 거절에 닿아도 실패다."""
        self.function("Odd", "(n: Small) : Level", "  High", always="I1  n at most 1\n      requires checked")
        self.assertEqual(said(self.use(level="Odd(n: box.n) since Odd.I1")), (1, ["cited-false"]))
        self.function("Need", "(n: Small) : Level", "  High", requires="n at least 3")
        self.assertEqual(said(self.use(level="Need(n: box.n) since guard"))[0], 1)

    def test_what_is_not_a_call(self):
        for value in ("Low since guard", "box.level since guard"):
            with self.subTest(value=value):
                res = self.use(level=value)
                self.assertEqual(said(res), (2, ["row-update"]))
                self.assertIn("담는 새 값이 수도 부름도 아니라서 since 근거를 붙이지 않습니다", messages(res)[0])
        self.assertEqual(said(self.use(full="yes since guard")), (2, ["row-update"]))

    def test_the_text_says_where(self):
        """근거가 없는 인자의 오류는 적을 두 자리를 말하고, 그 두 자리에 적으면 통과한다."""
        for value in ({"level": "Grade(n: box.n - 1)"}, {"Graded": "Grade(n: box.n - 1)"}):
            res = self.use(**value)
            self.assertEqual(said(res), (1, ["no-basis"]))
            self.assertIn("근거는 부름 바로 뒤나 인자의 식에 적습니다: Grade(n: …) since <근거>, Grade(n: (…) since <근거>)", messages(res)[0])
            for fixed in ("Grade(n: box.n - 1) since guard", "Grade(n: (box.n - 1) since guard)"):
                self.assertEqual(said(self.use(**dict.fromkeys(value, fixed))), (0, []))


class YesNoAnswerTest(Depot):
    """결정 421: 늘 답하는 함수와 결정표의 예·아니오 답을 예·아니오를 담는 모든 자리에서 받는다."""

    ASK = "Gentle(n: box.n)"

    def test_every_place(self):
        self.holds("box.full equals yes", full=self.ASK)
        self.holds("box.best equals 3", best=f"Pick(ok: {self.ASK})")
        self.holds("box.level equals High", level=f"Mark(ok: {self.ASK})")
        res = self.use(Said=self.ASK, Told=f"Pick(ok: {self.ASK})")
        self.assertEqual(said(res), (0, []))
        self.assertIn("Said(b1, ok: yes), Told(b1, n: 3)", res["rows"][0]["outcome"]["text"])

    def test_the_answer_no(self):
        self.function("Never", "(n: Small) : yes or no", "  no")
        self.holds("box.full equals no", full="Never(n: box.n)")
        self.holds("box.best equals 1", best="Pick(ok: Never(n: box.n))")
        self.assertIn("Said(b1, ok: no)", self.use(Said="Never(n: box.n)")["rows"][0]["outcome"]["text"])

    def test_tables_and_named_types(self):
        flag = (("entity Room\n", "type Flag is yes or no\n\nentity Room\n"),)
        self.table("Rich", "(n: Small, best: Small) : Flag", self.ROWS.format("yes ", "no  "))
        self.table("Grid", "(ok: Flag, n: Small) : Small", "  | # | ok  | n           | result |\n  | 1 | yes | at least 1  | 2      |\n"
                   "  | 2 | yes | less than 1 | 1      |\n  | 3 | no  | any         | 0      |\n")
        rich = "Rich(n: box.n, best: box.best)"
        for values in ({"full": rich}, {"Said": rich}, {"best": f"Grid(ok: {rich}, n: box.n)"}):
            with self.subTest(values=values):
                self.assertEqual(said(self.use(vocab=flag, **values)), (0, []))

    def test_statements_and_functions(self):
        """불변식과 함수의 본문에서도 답을 다른 단위의 입력에 준다."""
        self.assertEqual(said(self.use((self.INV, f"Pick(ok: {self.ASK}) at most 3"))), (0, []))
        self.assertEqual(said(self.use((self.INV, f"Pick(ok: {self.ASK}) at most 2"))), (1, ["invariant-broken"]))
        self.function("Outer", "(n: Small) : Small", "  Pick(ok: Gentle(n: n))", always="I1  whenever n at least 1: result equals 3\n      requires checked")
        self.use()
        self.assertEqual(said(self.c.run("check", "outer.goethe", "--world", "depot.world")), (0, []))

    def test_the_since_of_the_call(self):
        """부름을 감싼 since 는 결정 420 과 같게 본다. 볼 수 근거가 없으면 since-unread 다."""
        for call, want in ((self.ASK + " since guard", (0, [])), ("Gentle(n: box.n - 1) since guard", (0, [])), (self.ASK + " since Gentle.I1", (0, [])),
                           ("Gentle(n: box.n - 1)", (1, ["no-basis"])), ("Gentle(n: box.n) since Gentle.I9", (1, ["since-unknown"]))):
            for values in ({"full": call}, {"Said": call}, {"best": f"Pick(ok: {call})"}):
                with self.subTest(values=values):
                    self.assertEqual(said(self.use(**values)), want)

    def test_what_is_not_stored(self):
        """비교와 술어는 담지 않고, 거절할 수 있는 부름에는 근거가 든다. 어휘의 정의의 답은 결정 425부터 담는다(test_c78_review_loop_21)."""
        for value in ("(box.n at least 1)", "not (box.n at least 1)", f"(({self.ASK} equals yes) and (box.n at least 1))", f"({self.ASK} equals yes)"):
            for place, text in (("full", value), ("Said", value), ("best", f"Pick(ok: {value})")):
                with self.subTest(place=place, value=value):
                    res = self.use(**{place: text})
                    self.assertEqual((res["exit"], set(said(res)[1])), (2, {"expr-kind"}), messages(res))
        self.assertIn("정의와 함수와 결정표를 부른 예·아니오 답은 그대로 담습니다", messages(self.use(Said="(box.n at least 1)"))[0])
        self.assertEqual(said(self.use(full="HasSome(n: box.n)")), (2, ["function-call"]))
        self.assertEqual(said(self.use(full="HasSome(n: box.n) since guard")), (0, []))

    def test_conditions_are_written_as_before(self):
        """조건의 자리에 맨 부름을 적으면 그대로 오류이고 equals yes 를 적으라고 한다(결정 260)."""
        self.assertEqual(said(self.use((self.INV, self.ASK)))[0], 2)
        self.assertEqual(said(self.use((self.INV, f"either ({self.ASK} equals yes) or (box.n equals 0)"))), (0, []))

    def test_the_implementation_is_compared(self):
        """test --impl 은 담긴 답을 값의 이름으로 견준다."""
        for impl, want in ((IMPL, 0), (IMPL.replace('"yes" if some', '"no" if some'), 1), (IMPL.replace('{"ok": "no"}', '{"ok": "yes"}'), 1)):
            self.c.write("impl.py", impl)
            res = self.c.run("test", "yesno_always.goethe", "--impl", "impl.py", "--world", "depot.world")
            self.assertEqual(res["exit"], want, messages(res))


class IdleDeclarationTest(Depot):
    """결정 422: 쓰지 않는 정의와 내보내지 않는 사건의 답은 범위에 어떤 이름이 있는지에 달리지 않는다."""

    HEAD, MOVED = "define roomy(room) : yes or no", "room of room cap decreases by 0"
    BASE = ("room r1: cap 2, open yes", "shelf s1: used 0, room r1, sku k1", "box b1: tag b1, n 2, best 0, full no, level Low, shelf s1",
            "box b2: tag b2, n 0, best 0, full no, level Low, shelf s1")
    WORLDS = ((), ("room s1: cap 1, open yes", "shelf b1: used 0, room r1, sku k2", "room b1: cap 1, open no"),
              ("room k1: cap 1, open yes", "shelf r1: used 0, room r1, sku s1", "room r9: cap 1, open yes", "box b9: tag b9, n 0, best 0, full no, level Low, shelf s1"))
    LOOKUPS = ("room of box.shelf", "room of box.id", "room of box")
    WRONG = ("room of box.level", "room of Low", "room of box.nope")

    def answers(self, args=(), **kw):
        """범위마다 낸 답의 모음."""
        out = set()
        for more in self.WORLDS:
            code, found = told(self.use(*args, world="world depot\n  values Small: all\n  " + "\n  ".join(self.BASE + more) + "\n", **kw))
            out.add((code, *found))
        return out

    def one(self, exit_, **kw):
        got = self.answers(**kw)
        self.assertEqual((len(got), {a[0] for a in got}), (1, {exit_}), got)

    # 결과가 수인 정의는 부르는 곳이 없어도 탐색이 상태마다 계산해 결과 타입의 한계를 본다
    CAP = "define cap_of(room) : Small\n  is room.cap\n\n"

    def test_defines(self):
        for want, paths in ((0, self.LOOKUPS), (2, self.WRONG)):
            for path in paths:
                for result, body in (("yes or no", "roomy(room: {}) equals yes"), ("Small", "cap_of(room: {})"), ("Small", "larger of cap_of(room: {}) and 1")):
                    with self.subTest(path=path, body=body):
                        self.one(want, vocab=((self.HEAD, f"{self.CAP}define probe(box) : {result}\n  is {body.format(path)}\n\n{self.HEAD}"),))

    def test_a_number_from_a_name(self):
        """이름을 받아 room of room 으로 찾는 정의는, 결과가 수여도 쓰든 쓰지 않든 맞는 글이다. 한계는 그대로 본다."""
        define = "define held(room) : Small\n  is {}cap_of(room: room of room)\n\n"
        for used in (False, True):
            edits = ((self.INV, "held(room: r1) at most 4"),) if used else ()
            with self.subTest(used=used):
                self.one(0, args=edits, vocab=((self.HEAD, self.CAP + define.format("") + self.HEAD),))
        res = self.use((self.INV, "held(room: r1) at most 4"), vocab=((self.HEAD, self.CAP + define.format("3 + ") + self.HEAD),))
        self.assertEqual(res["exit"], 1, messages(res))

    def test_a_field_of_the_world(self):
        """결정 416 의 답도 결과가 수인 정의에서 같다."""
        for result, body in (("yes or no", "roomy(room: room of shelf.sku) equals yes"), ("Small", "cap_of(room: room of shelf.sku)")):
            with self.subTest(result=result):
                self.one(0, vocab=((self.HEAD, f"{self.CAP}define probe(shelf) : {result}\n  is {body}\n\n{self.HEAD}"),))

    def test_events(self):
        """효과의 대상과 양. 어휘가 모르는 이름은 인스턴스의 이름일 수 있어 조회와 개체의 자리에서는 막지 않는다."""
        for want, effects in (
                (0, [f"{p} cap decreases by 1" for p in self.LOOKUPS + ("room of r9", "room of s1", "room of room")]
                 + [f"room of room cap decreases by {a}" for a in ("heavy(box: box of b9)", "heavy(box: b9)", "b9.n", "(sum of 1 for x in boxs where x equals b9)")]),
                (2, [f"{p} cap decreases by 1" for p in self.WRONG]
                 + [f"room of room cap decreases by {a}" for a in ("b9", "b9 + 1", "b9.nope", "box.level", "heavy(box: Low)", "(sum of 1 for x in boxs where b9)", "(sum of 1 for x in b9)")])):
            for effect in effects:
                with self.subTest(effect=effect):
                    self.one(want, vocab=((self.MOVED, effect),))

    def test_a_name_no_world_can_make_right(self):
        """어휘가 모르는 이름을 수나 조건이나 모음의 자리에 적었거나, 대상에 없는 필드를 읽었으면 모르는 이름이라고 알린다. 정의에 넘긴 이름은 찾아 넘기라고 한다."""
        for amount, code in (("b9", "unknown-name"), ("b9 + 1", "unknown-name"), ("b9.nope", "unknown-name"), ("(sum of 1 for x in boxs where b9)", "unknown-name"),
                             ("(sum of 1 for x in b9)", "unknown-name"), ("(sum of 1 for x in b9.lines)", "unknown-name"), ("cap_of(room: r9)", "unknown-field")):
            with self.subTest(amount=amount):
                got = self.answers(vocab=((self.MOVED, f"room of room cap decreases by {amount}"), (self.HEAD, self.CAP + self.HEAD)))
                self.assertEqual([[c for c, _ in a[1:]] for a in got], [[code]], got)

    def test_only_what_is_wrong_is_told(self):
        """이름을 넘기면 읽는 조회(room of room)를, 다른 잘못 때문에 함께 알리지 않는다."""
        self.assertEqual({len(a) - 1 for a in self.answers(vocab=((self.MOVED, "room of room cap decreases by box.nope"),))}, {1})

    def test_the_same_lookups_when_used(self):
        """쓰는 식에서는 전처럼 오류이거나, 범위가 그 이름을 두었으면 읽는다."""
        for path in self.LOOKUPS:
            with self.subTest(path=path):
                probe = (self.HEAD, f"define probe(box) : yes or no\n  is roomy(room: {path}) equals yes\n\n{self.HEAD}")
                res = self.use((self.INV, "probe(box: box) equals yes"), vocab=(probe,))
                self.assertEqual((res["exit"], said(res)[1]), (2, ["unknown-instance"]), messages(res))
                sent = self.use(("Told(n: 0), Said", "Told(n: 0), Moved(room: box.shelf.room), Said"), ("Said, Graded\n", "Said, Graded, Moved\n"),
                                ("Box.level\n", "Box.level, Room.cap\n"), vocab=((self.MOVED, f"{path} cap decreases by 1"),))
                self.assertEqual((sent["exit"], said(sent)[1]), (2, ["unknown-instance"]), messages(sent))


class IdAsNameTest(Depot):
    """결정 423: 개체의 .id 는 모든 자리에서 이름을 담는 필드와 똑같이 본다. 같은 식을 box.id 와 box.tag 로 적어 코드와 글을 견준다."""

    SENTENCES = ("{p}", "{p} equals Open", "{p} is not Low", "{p} equals 3", "{p} equals yes", "{p} equals box.n", "{p} equals box.level", "{p} equals box.full",
                 "{p} is one of Open, Shut", "{p} is one of 1, 2", "({p} + {p}) equals {p}", "({p} + 1) at least 1", "(box.n - {p}) at least 0", "({p} times 2) at least 0",
                 "({p} divided by 2 rounded down to 1) at least 0", "(remainder of {p} divided by 2) at least 0", "(larger of {p} and 1) at least 0",
                 "(smaller of {p} and {p}) equals {p}", "{p} at least 1", "{p} at most {p}", "box.n is between {p} and {p} inclusive", "({p} as Small) at least 0",
                 "({p}) and (box.n at least 0)", "either ({p}) or (box.n at least 0)", "whenever {p}: box.n at least 0", "for some y in {p}: box.n at least 0",
                 "(sum of {p} for x in boxs) at least 0", "(sum of x.n for x in boxs where {p}) at least 0", "Grade(n: {p}) equals High", "Mark(ok: {p}) equals High",
                 "{p} equals Grade(n: box.n)", "{p} equals grade(box: box)", "roomy(room: {p}) equals yes", "heavy(box: {p}) at most 4", "({p} equals b1) is not (box.n at least 1)")
    PASS = ("{p} equals {p}", "{p} equals b1", "{p} is not b2", "{p} equals box.shelf", "{p} equals s1", "heavy(box: box of {p}) at most 4")
    RESULTS = ("yes or no", "Small", "Level", "Box", "Room", "one of A, B")

    def pair(self, make):
        """같은 글을 두 꼴로 적은 (종료 코드, 코드와 글). 글에서는 두 꼴의 이름을 지운다."""
        out = []
        for path in ("box.id", "box.tag"):
            code, found = told(make(path))
            out.append((code, [(c, m.replace(path, "<p>")) for c, m in found]))
        self.assertEqual(out[0], out[1])
        return out[0]

    def test_sentences(self):
        for shapes, want in ((self.SENTENCES, 2), (self.PASS, None)):
            for shape in shapes:
                with self.subTest(shape=shape):
                    code, _ = self.pair(lambda p, shape=shape: self.use((self.INV, shape.replace("{p}", p))))
                    self.assertEqual(code == 2, want == 2)

    def test_other_places(self):
        """행의 when, does, emits, 기한, 예시."""
        for shape in ("{p} equals Open", "{p} equals 3", "({p} + 1) at least 1", "{p} is one of Low, High"):
            for place, edits in (("when", lambda t: ((f"| {self.WHEN} ", f"| {t} "), (f"| not ({self.WHEN}) ", f"| not ({t}) "))),
                                 ("within", lambda t: (("within\n  none", f"within\n  L1  within 1 minutes of Told(box): {t}\n      requires checked"),))):
                with self.subTest(shape=shape, place=place):
                    self.assertEqual(self.pair(lambda p, shape=shape, edits=edits: self.use(*edits(shape.replace("{p}", p))))[0], 2)
        for place, value in itertools.product(self.VALUES, ("{p}", "{p} since guard")):
            with self.subTest(place=place, value=value):
                self.assertEqual(self.pair(lambda p, place=place, value=value: self.use(**{place: value.replace("{p}", p)}))[0], 2)

    def test_definitions(self):
        for result, body in itertools.product(self.RESULTS, ("{p}", "{p} since I1", "{p} equals {p}", "{p} equals Open", "{p} + {p}")):
            with self.subTest(result=result, body=body):
                self.pair(lambda p, result=result, body=body: self.use(vocab=(("define roomy", f"define probe(box) : {result}\n  is {body.replace('{p}', p)}\n\ndefine roomy"),)))

    def test_a_field_named_id(self):
        """엔티티에 id 라는 필드를 선언했으면 그 필드다."""
        res = self.use((self.INV, "box.id at most 4"), vocab=(("  tag   : Tag\n", "  tag   : Tag\n  id    : Small\n"),),
                       world="world depot\n  values Small: all\n  room r1: cap 2, open yes\n  shelf s1: used 0, room r1, sku k1\n"
                             "  box b1: tag b1, id 3, n 2, best 0, full no, level Low, shelf s1\n")
        self.assertNotIn("expr-kind", said(res)[1], messages(res))


if __name__ == "__main__":
    unittest.main()
