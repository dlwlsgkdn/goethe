# -*- coding: utf-8 -*-
"""C-76 의 시험. 평가 반복 20바퀴의 오류 1, 2, 4, 5, 8, 9, 10 과, PR #238 의 남은 질문에 소유자가 정한 .id 의 규칙이다(결정 416~418).

  cd goethe-lang
  python3 -m unittest tests.test_c76_review_loop_20

출력째로 지키는 것은 적합성 사례 c76-* 이다.
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c74_answers_of_236 import EXAMPLES, WITHIN, errors, fill
from tests.test_c75_answers_of_237 import EFFECT, HEAD, INV, NOT, ROW1, WHEN, Depot

C76 = os.path.join(FIX, "c76")
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
SERVICE = '''class Service:
    def __init__(self, world):
        self.state = {"b1": "Draft"}

    def handle(self, event, basket_id):
        self.state[basket_id] = "Sent"
        return []

    def observe(self):
        return {"Basket.state": self.state, "Shelf.set_aside": {}}
'''


def folder(test, name):
    src = os.path.join(C76, name)
    return Copy(test, sorted(os.listdir(src)), src)


def codes(res):
    return [d["code"] for d in errors(res)]


class UnusedDeclarationTest(unittest.TestCase):
    """오류 1(결정 416): 쓰지 않는 선언의 답은 범위의 값에 달리지 않는다. 쓰는 조회는 고칠 곳인 범위의 줄을 가리킨다."""

    LIGHT = "define light(shelf) : yes or no"
    # 이 기능이 부르지 않는 정의들. 앞의 것은 어느 기능의 범위에서는 읽는 식이고, 뒤의 것은 어느 범위에서도 읽지 못하는 식이다
    FINE = ("light(shelf: shelf of basket.item) equals yes", "for every line in basket.lines: light(shelf: shelf of line.item) equals yes",
            "fits(basket: basket) equals yes", "(shelf of basket.item) equals (shelf of basket.item)", "light(shelf: shelf of shelf) equals yes")
    WRONG = (("shelf.nope at most 8", "shelf"), ("light(shelf: shelf) equals yes", "basket"),
             ("light(shelf: shelf of basket.state) equals yes", "basket"), ("light(shelf: shelf of basket.lines) equals yes", "basket"),
             ("light(shelf: basket) equals yes", "basket"), ("nope(basket: basket) equals yes", "basket"))
    WORLDS = ("basket b1: item Rice, Oil x 1", "basket b1: item Rice", "shelf Rice: set_aside 8\n  basket b1: item Rice, Rice x 1",
              "shelf Rice: set_aside 8\n  basket b1: item Oil, Rice x 1\n  basket b2: item Rice, Oil x 2", "shelf b1: item Rice, set_aside 0\n  basket b1: item Oil")

    def setUp(self):
        self.c = folder(self, "shelf")

    def in_worlds(self, body, param="basket"):
        """쓰지 않는 정의 probe 를 더한 어휘를 범위마다 check 한 (종료 코드, 오류의 글) 들의 모음."""
        self.c.write("shelf.goethe", read(os.path.join(C76, "shelf", "shelf.goethe")).replace(
            self.LIGHT, f"define probe({param}) : yes or no\n  is {body}\n\n{self.LIGHT}"))
        out = set()
        for lines in self.WORLDS:
            self.c.write("basket.world", f"world basket\n  {lines}\n")
            res = self.c.run("check", "send_basket.goethe", "--world", "basket.world")
            out.add((res["exit"], tuple((d["code"], d["message"]) for d in errors(res))))
        return out

    def test_the_answer_does_not_depend_on_the_world(self):
        for body in self.FINE:
            with self.subTest(body=body):
                self.assertEqual(self.in_worlds(body, "shelf" if "of shelf)" in body else "basket"), {(0, ())})
        for body, param in self.WRONG:
            with self.subTest(body=body):
                got = self.in_worlds(body, param)
                self.assertEqual((len(got), {code for code, _ in got}), (1, {2}), got)

    def test_every_command_reads_it(self):
        self.c.write("service.py", SERVICE).write("log.jsonl", '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Submit", "args": {"basket": "b1"}}\n')
        for argv, want in ((("check",), 0), (("expand",), 0), (("fmt",), 0), (("questions",), 0), (("audit",), 1), (("test", "--impl", "service.py"), 0),
                           (("monitor", self.c.path("log.jsonl")), 0), (("diff", self.c.path("send_basket.goethe")), 0)):
            with self.subTest(command=argv[0]):
                res = self.c.run(argv[0], "send_basket.goethe", *argv[1:], "--world", "basket.world")
                self.assertEqual((res["exit"], [c for c in codes(res) if c.startswith("unknown")]), (want, []), messages(res))

    def test_a_used_lookup_points_at_the_world(self):
        """기능이 부르는 정의와 내보내는 사건의 효과가 함께 찾아도 범위의 한 줄은 한 번이다."""
        for command in ("check", "expand", "fmt", "questions", "audit"):
            with self.subTest(command=command):
                res = self.c.run(command, "hold_basket.goethe", "--world", "basket.world")
                self.assertEqual([(d["code"], os.path.basename(d["location"]["file"]), d["location"]["line"], d["message"]) for d in errors(res)],
                                 [("unknown-stock", "basket.world", 2, "범위 basket 의 Basket b1 이(가) 범위에 없는 Shelf Rice 을(를) 가리킵니다. "
                                                                       "shelf of basket.item(shelf.goethe:25) 이(가) 그 이름으로 찾습니다")])
                self.assertEqual(res["exit"], 2)
        self.assertEqual(self.c.run("check", "hold_basket.goethe", "--world", "shelf.world")["exit"], 0)

    def test_a_partly_missing_name_points_at_the_world(self):
        """이름 가운데 일부만 없으면 탐색이 그 값을 계산할 때 알리고, 그때도 범위의 줄을 가리킨다."""
        self.c.append("shelf.world", "  basket b3: item Oil\n")
        res = self.c.run("check", "hold_basket.goethe", "--world", "shelf.world")
        self.assertEqual((res["exit"], [(d["code"], d["location"]["line"], d["params"]["order"], d["params"]["sku"]) for d in errors(res)]),
                         (2, [("unknown-stock", 5, "b3", "Oil")]))


class UndefinedDeadlineTest(unittest.TestCase):
    """오류 2: monitor 는 기한의 조건의 값이 정해지지 않으면 check 처럼 성립하지 않은 것으로 보고 까닭을 적는다. 예전에는 멈췄다."""

    L1 = "(4 divided by box.n rounded down to 1 since I1) at least 1"
    HALF = "function Part(n: N) : N   uses Hold  grammar: 2\nunapproved\n\nrequires\n  none\ngives\n  when n at least 1: n\nalways\n  none\n"
    LESS = "define less(box) : N\n  is box.n - 1 since KeepBox.I1\n\nevent Set"

    def monitored(self, body, *more):
        c = folder(self, "hold")
        c.edit("keep_box.goethe", self.L1, body)
        for name, old, new in more:
            c.edit(name, old, new) if old else c.write(name, new)
        return c.run("monitor", "keep_box.goethe", c.path("zero.jsonl"), "--world", "hold.world")

    def test_the_reason_is_told(self):
        for body, why, more in (
                (self.L1, "4 을(를) 0 으로 나눕니다", ()),
                ("less(box: box) at least 0", "less", (("hold.goethe", "event Set", self.LESS),)),
                ("(Part(n: box.n) since I1) at least 0", "Part", (("part.goethe", None, self.HALF),)),
                ("(Part(n: box.n - 1) since I1) at least 0", "Part", (("part.goethe", None, self.HALF.replace("when n at least 1: n", "n")),))):
            with self.subTest(body=body):
                res = self.monitored(body, *more)
                late = [d for d in res["diagnostics"] if d["code"] == "deadline-missed"]
                self.assertEqual((res["exit"], [d["params"]["form"] for d in late]), (1, ["undefined"]), messages(res))
                self.assertIn("조건의 값이 정해지지 않습니다: ", late[0]["message"])
                self.assertIn(why, late[0]["params"]["detail"])

    def test_a_defined_condition_is_told_as_before(self):
        res = self.monitored("box.n at least 1")
        late = [d for d in res["diagnostics"] if d["code"] == "deadline-missed"]
        self.assertEqual((res["exit"], [d["params"].get("form") for d in late]), (1, [None]))
        self.assertNotIn("정해지지", late[0]["message"])


class UndefinedReasonTest(unittest.TestCase):
    """오류 4: 불변식, 기한, 예시의 조건의 값이 정해지지 않아 깨질 때 까닭을 적는다. 판정과 종료 코드는 그대로다."""

    WHY = "1 을(를) 0 으로 나눕니다"

    def test_three_places(self):
        c = folder(self, "lane")
        res = c.run("check", "close_lane.goethe", "--world", "lane.world")
        got = {d["code"]: d for d in errors(res)}
        self.assertEqual((res["exit"], sorted(got)), (1, ["example-conflict", "invariant-broken", "within"]))
        for code, d in got.items():
            with self.subTest(code=code):
                self.assertEqual((d["params"]["form"], d["params"]["detail"]), ("undefined", self.WHY))
                self.assertIn(f"값이 정해지지 않습니다: {self.WHY}", d["message"])
                self.assertTrue(any("값이 정해지지 않습니다" in x and "나눗셈" in x for x in d["repairs"]["allowed"]), d["repairs"])

    def test_questions_and_diff_tell_it_too(self):
        c = folder(self, "lane")
        for argv in (("questions", "close_lane.goethe"), ("diff", "close_lane.goethe", c.path("close_lane.goethe"))):
            with self.subTest(command=argv[0]):
                res = c.run(*argv, "--world", "lane.world")
                self.assertTrue([m for m in messages(res) if self.WHY in m], messages(res))

    def test_after_a_timer(self):
        """타이머가 걸려 있는데 그 뒤의 상태에서 값이 정해지지 않으면 어느 타이머 뒤인지도 적는다."""
        res = folder(self, "timer").run("check", "shut_lane.goethe", "--world", "gate.world")
        late = [d["params"]["detail"] for d in errors(res) if d["code"] == "within"]
        self.assertEqual((res["exit"], late), (1, ["타이머 Late 뒤에 9 을(를) 0 으로 나눕니다"]), messages(res))

    def test_a_false_condition_is_told_as_before(self):
        c = folder(self, "lane")
        c.edit("lane.world", "cars 0", "cars 1")
        c.write("close_lane.goethe", read(c.path("close_lane.goethe")).replace("since I2) at most 9", "since I2) at most 0"))
        res = c.run("check", "close_lane.goethe", "--world", "lane.world")
        self.assertEqual({d["params"].get("form") for d in errors(res)}, {None})
        self.assertFalse([m for m in messages(res) if "정해지지" in m])


class SinceTextTest(Depot):
    """오류 5: since 를 읽는 다섯 자리를 안내서와 책과 치트북이 같은 차례로 적고, 오류의 글이 통과하는 꼴을 틀렸다고 하지 않는다."""

    LEVEL = (("event Go(box)", "type Level is one of Low, High\n\nevent Go(box)\nevent Rated(box, level: Level)"),)
    MARK = ("Mark", "(ok: yes or no) : Level", "  when ok equals yes: High\n  when ok equals no: Low", "none", "I1  result is one of Low, High\n      requires checked")
    GRADE = ("Grade", "(n: Small) : Level", "  when n at least 1: High\n  when n less than 1: Low")

    def test_the_fifth_place(self):
        self.function(*self.MARK)
        body = "(Mark(ok: box.full) since {}) is one of Low, High"
        self.assertEqual(self.use((INV, body.format("Mark.I1")), vocab=self.LEVEL)["exit"], 0)
        for ref in ("I1", "Half.I1"):       # 부르지 않는 단위의 명제도 이 자리에서는 읽지 못한다
            with self.subTest(ref=ref):
                res = self.use((INV, body.format(ref)), vocab=self.LEVEL)
                self.assertEqual((res["exit"], codes(res)), (2, ["since-unread"]))
                self.assertIn("그 단위의 명제(Pick.I1 처럼)를 근거로 들 때만 붙입니다", messages(res)[0])

    def test_words_take_the_second_third_and_fifth(self):
        self.function(*self.MARK)
        self.function(*self.GRADE)
        for value, want in (("Mark(ok: box.full) since Mark.I1", 0), ("Grade(n: box.n) since guard", 0), ("Mark(ok: box.full) since guard", 2)):
            with self.subTest(value=value):
                res = self.use((ROW1, WHEN + f" Shut | nothing | Rated(level: {value}) |"), ("emitted  : Told", "emitted  : Rated"), vocab=self.LEVEL)
                self.assertEqual(res["exit"], want, messages(res))

    def test_the_documents_keep_one_order(self):
        """다섯 자리의 원본은 guide-ai.md 5절이다. 자리마다의 열쇠 낱말로 차례를 견준다."""
        words = ("식 전체의 끝", "부름 바로 뒤", "부름을 감싼 자리", "나눗셈과 나머지를 감싼 자리", "명제")
        guide = re.search(r"읽는 자리는 \(1\).*?\(5\)[^.]*", read(os.path.join(DOCS, "guide-ai.md"))).group()
        places = {"guide-ai.md": re.split(r"\(\d\) ", guide)[1:]}
        for name in (os.path.join("language", "07-invariants.md"), "cheatsheet.md"):
            after = read(os.path.join(DOCS, name)).split("읽는 자리는 다섯입니다.\n\n")[1]
            places[name] = re.findall(r"^(?:\d\. |\| \d \| )(.*)", after.split("\n\n")[0], re.M)
        for name, got in places.items():
            with self.subTest(name=name):
                self.assertEqual([w in x for w, x in zip(words, got)], [True] * 5, got)
                self.assertEqual([i for i, x in enumerate(got, 1) if "조건과 불변식에서도" in x], [3, 4, 5], got)     # 3 은 C-78 부터


class VocabularyCallTest(Depot):
    """오류 8: 어휘의 정의와 효과가 같은 폴더의 함수나 결정표를 부르면 그렇게 말하고, 그 인자의 since 보다 먼저 본다."""

    def test_a_definition(self):
        for body, name in (("Half(n: box.n) at least 1", "Half"), ("Half(n: (box.n - 1) since guard) at least 1", "Half"), ("HasSome(n: box.n) equals yes", "HasSome")):
            for used in (False, True):
                with self.subTest(body=body, used=used):
                    edits = [(INV, "probe(box: box) equals yes")] if used else []
                    res = self.use(*edits, vocab=((HEAD, f"define probe(box) : yes or no\n  is {body}\n\n{HEAD}"),))
                    self.assertEqual((res["exit"], codes(res)[:1], messages(res)[0]),
                                     (2, ["unknown-define"], f"어휘의 정의에서는 함수와 결정표를 부르지 못합니다: {name}. 셈을 거기에 바로 적거나, 기능의 식에서 부릅니다"))

    def test_an_effect(self):
        res = self.use(vocab=((EFFECT, "room.cap decreases by Half(n: by)"),))
        self.assertEqual((res["exit"], codes(res)[:1]), (2, ["unknown-define"]))
        self.assertIn("사건의 효과에서는 함수와 결정표를 부르지 못합니다: Half", messages(res)[0])

    def test_an_unknown_name_is_told_as_before(self):
        """폴더에 없는 이름은 없는 정의다. 그 인자의 since 를 두고 한계가 없다고 하지 않는다."""
        for body in ("Nope(n: box.n) at least 1", "Nope(n: (box.n - 1) since guard) at least 1"):
            with self.subTest(body=body):
                res = self.use(vocab=((HEAD, f"define probe(box) : yes or no\n  is {body}\n\n{HEAD}"),))
                self.assertEqual((res["exit"], codes(res)), (2, ["unused-define"]), messages(res))


class SpelledTest(unittest.TestCase):
    """오류 9: count of, sum of, <엔티티> of 를 오류의 글이 "식"이라고 하지 않고 적은 대로 적는다."""

    BODY = "(lane.people divided by lane.cars rounded down to 1 since I2) at most 9"

    def said(self, body):
        c = folder(self, "lane")
        text = read(c.path("close_lane.goethe"))
        c.write("close_lane.goethe", text.replace("for every lane in lanes: " + self.BODY, "for every lane in lanes: " + body, 1))
        return messages(c.run("check", "close_lane.goethe", "--world", "lane.world"))

    def test_the_text_is_written(self):
        for text in ("count of Closed(lane)", "sum of x.cars for x in lanes", "sum of x.cars for x in lanes where x.cars at least 1"):
            for body, want in ((f"(4 divided by ({text}) rounded down to 1) at most 9", f"나누는 수 {text} 이(가) 0 일 수 있는데"),
                               (f"(({text}) since I2) at most 9", f"{text} 에 붙인 since I2"), (f"({text}) equals Open", f"{text} 와(과) Open 은(는)")):
                with self.subTest(body=body):
                    got = self.said(body)
                    self.assertTrue([m for m in got if want in m], got)
                    self.assertFalse([m for m in got if re.search(r"(^|[ :])식 (이\(가\)|에 붙인|와\(과\)|은\(는\))", m)], got)
        self.assertTrue([m for m in self.said("(lane of lane.id) at most 9") if "lane of lane.id 은(는) 수가 아닙니다" in m])


class StateLineTest(unittest.TestCase):
    """작은 것: state 줄의 오류 셋이 모두 그대로 붙이면 되는 줄을 보인다."""

    LINE = "  state    : Basket.state, Shelf.set_aside\n"

    def test_the_line_can_be_pasted(self):
        for old in ("", "  state    :\n", "  state    : none\n", "  state    : Basket.state\n", "  state    : Shelf.item, Basket.state\n"):
            with self.subTest(old=old.strip()):
                c = folder(self, "shelf")
                c.edit("hold_basket.goethe", self.LINE, old)
                res = c.run("check", "hold_basket.goethe", "--world", "shelf.world")
                self.assertEqual((res["exit"], codes(res)), (2, ["observes-empty" if old.endswith(":\n") else "state-missing"]), messages(res))
                line = re.search(r"'(state : [^']*)' 이라고 적습니다", messages(res)[0]).group(1)
                for x in ("Basket.state", "Shelf.set_aside", *(["Shelf.item"] if "item" in old else [])):
                    self.assertIn(x, line)
                if old:
                    c.edit("hold_basket.goethe", old, f"  {line}\n")
                else:
                    c.edit("hold_basket.goethe", "  emitted  : ItemHeld\n", f"  emitted  : ItemHeld\n  {line}\n")
                self.assertEqual(c.run("check", "hold_basket.goethe", "--world", "shelf.world")["exit"], 0)


class IdTest(Depot):
    """결정 417: .id 는 이름을 담는 필드처럼 조건도 모음도 아니고 크기도 없다. 같은 글을 같은 코드와 글로 막는다."""

    SHAPES = ("{p}", "({p}) and (box.n at most 4)", "either ({p}) or (box.n at most 4)", "whenever {p}: box.n at most 4", "({p}) exactly when (box.n at most 4)",
              "(sum of 1 for y in box.lines where {p}) at most 3", "for every y in {p}: y equals y", "(sum of 1 for y in {p}) at most 3", "{p} at most {p}",
              "{p} less than {p}", "{p} between {p} and {p} inclusive", "{p} at most 4")

    def test_as_a_name_field(self):
        for shape in self.SHAPES:
            for path in ("box.id", "box.shelf.id"):
                with self.subTest(shape=shape, path=path):
                    got, want = (self.use((INV, shape.format(p=p))) for p in (path, "box.shelf.sku"))
                    self.assertEqual((want["exit"], codes(want)), (2, ["expr-kind"]))
                    self.assertEqual((got["exit"], [m.replace(path, "box.shelf.sku") for m in messages(got)]), (2, messages(want)))

    def test_every_place(self):
        for shape in ("{p}", "{p} at most {p}", "for every y in {p}: y equals y"):
            box, b1 = shape.format(p="box.id"), shape.format(p="b1.id")
            for place, edits in (("when", ((WHEN, f"| {box} |"), (NOT, f"| not ({box}) |"))), ("within", (fill(WITHIN, box),)),
                                 ("expect", (fill(EXAMPLES, trace="Go(b1)", expect=b1),))):
                with self.subTest(shape=shape, place=place):
                    res = self.use(*edits)
                    self.assertEqual((res["exit"], set(codes(res))), (2, {"expr-kind"}), messages(res))
            with self.subTest(shape=shape, place="define"):
                res = self.use(vocab=((HEAD, f"define probe(box) : yes or no\n  is {box}\n\n{HEAD}"),))
                self.assertEqual((res["exit"], codes(res)), (2, ["define-result" if shape == "{p}" else "expr-kind"]), messages(res))

    def test_a_name_is_still_compared(self):
        for body in ("box.id equals box.id", "box.id is not s1", "(box of box.id) equals box"):
            with self.subTest(body=body):
                self.assertEqual(self.use((INV, body))["exit"], 0)

    def test_an_item_has_no_id(self):
        """목록의 항목에는 이름이 없다(결정 238). 그 .id 는 전처럼 없는 필드다."""
        for body in ("for every ln in box.lines: ln.id", "for every ln in box.lines: ln.id at most ln.id"):
            with self.subTest(body=body):
                res = self.use((INV, body))
                self.assertEqual((res["exit"], codes(res)), (2, ["unknown-field"]), messages(res))


if __name__ == "__main__":
    unittest.main()
