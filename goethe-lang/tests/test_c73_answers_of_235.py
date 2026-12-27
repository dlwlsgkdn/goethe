# -*- coding: utf-8 -*-
"""C-73 의 시험. PR #235 의 남은 질문 넷에 소유자가 정한 답을 넣은 것이다(결정 400~404).

  cd goethe-lang
  python3 -m unittest tests.test_c73_answers_of_235

출력째로 지키는 것은 적합성 사례 c73-* 이다.
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import found

DEPOT = os.path.join(FIX, "c73", "depot")
STATE = "  state    : Box.state, Box.best, Box.full, Shelf.used\n"
INV = "box.n at most 4"
WHEN, NOT = "| box.n at least 1       |", "| not (box.n at least 1) |"
ROW1, ROW2 = WHEN + " Shut | nothing | Told(n: 0)   |", NOT + " Shut | nothing | Stored(n: 0) |"
READ_ERRORS = ("unknown-name", "unknown-field", "unknown-define")


class Depot(unittest.TestCase):
    """상자와 선반과 방의 작은 예(fixtures/c73/depot)의 사본. use.goethe 의 몇 곳을 바꿔 돌린다."""

    def setUp(self):
        self.c = Copy(self, ("depot.goethe", "depot.world", "half.goethe", "has_some.goethe", "use.goethe"), DEPOT)

    def use(self, *edits, vocab=(), argv=("check",)):
        """use.goethe 와 어휘의 몇 곳을 바꾸고 명령을 돌린 결과."""
        for name, changes in (("use.goethe", edits), ("depot.goethe", vocab)):
            text = read(os.path.join(DEPOT, name))
            for old, new in changes:
                self.assertEqual(text.count(old), 1, old)
                text = text.replace(old, new)
            self.c.write(name, text)
        return self.c.run(argv[0], "use.goethe", *argv[1:], "--world", "depot.world")

    def said(self, res):
        return res["exit"], [x for x, _ in found(res)]

    def unit(self, name, text):
        self.c.write(name + ".goethe", text)

    def function(self, name, head, gives, requires="none", always="none"):
        self.unit(name.lower(), f"function {name}{head}  uses Depot  grammar: 2\nunapproved\n\nrequires\n  {requires}\n"
                                f"gives\n{gives}\nalways\n  {always}\n")


class StateLineTest(Depot):
    """결정 400: observes 에 state 줄이 아예 없으면 읽을 때의 오류이고, 글은 적을 줄을 그대로 보인다."""

    def line(self, *edits, **kw):
        """state 줄을 뺀 글의 오류가 보이는 줄. 그 줄을 넣으면 state 줄의 오류가 없어지는지도 본다."""
        res = self.use((STATE, ""), *edits, **kw)
        self.assertEqual(found(res), [("state-missing", "line")], messages(res))
        self.assertEqual(res["exit"], 2)
        line = re.search(r"'(state : [^']+)'", messages(res)[0]).group(1)
        again = self.use((STATE, "  " + line + "\n"), *edits, **kw)
        self.assertNotIn("state-missing", self.said(again)[1])
        self.assertNotEqual(again["exit"], 2, messages(again))
        return line

    def test_the_line_it_shows(self):
        still = ((ROW1, WHEN + " Open | nothing | Told(n: 0)   |"), (ROW2, NOT + " Open | nothing | nothing      |"), ("Told, Stored", "Told"))
        for what, edits, want in (
                ("next 와 효과", (), "state : Box.state, Shelf.used"),
                ("does", ((ROW1, WHEN + " Shut | box.best becomes 1 | Told(n: 0) |"),), "state : Box.state, Box.best, Shelf.used"),
                ("바꾸는 것이 없음", still, "state : none")):
            with self.subTest(what):
                self.assertEqual(self.line(*edits), want)
        # 머리만 둔 observes 도 같다
        self.assertEqual(found(self.use((STATE, ""), ("  received : Go\n  emitted  : Told, Stored\n", ""))), [("state-missing", "line")])

    def test_every_command(self):
        for name in ("check", "questions", "expand", "fmt", "audit"):
            with self.subTest(command=name):
                self.assertEqual(self.said(self.use((STATE, ""), argv=(name,))), (2, ["state-missing"]))

    def test_where_it_points(self):
        res = self.use((STATE, ""))
        at = res["diagnostics"][0]["location"]
        self.assertEqual((at["section"], at["line"]), ("observes", read(self.c.path("use.goethe")).split("\n").index("observes") + 1))

    def test_the_neighbours_stay(self):
        """빈 state 줄은 observes-empty 하나이고, observes 절이 통째로 없으면 전처럼 닫힘 검사의 실패다(PR 의 남은 질문)."""
        self.assertEqual(self.said(self.use((STATE, "  state    :\n"))), (2, ["observes-empty"]))
        # 읽지 못한 줄이 있으면(state 의 오타일 수 있음) 그것만 알린다
        for line in ("  states   : Box.state\n", "  state Box.state\n", "  none\n"):
            with self.subTest(line=line):
                self.assertEqual(self.said(self.use((STATE, line))), (2, ["observes-line"]))
        self.assertEqual(self.said(self.use((STATE, ""), ("observes\n", "observes state : Box.state\n"))), (2, ["section-text"]))
        code, codes = self.said(self.use(("observes\n  received : Go\n  emitted  : Told, Stored\n" + STATE + "\n", "")))
        self.assertEqual((code, codes[0]), (1, "missing-section"))
        self.assertNotIn("state-missing", codes)

    def test_units_have_no_state_line(self):
        self.assertEqual(self.said(self.c.check("half.goethe", "--world", "depot.world")), (0, []))


class YesNoCallTest(Depot):
    """결정 401: 거절할 수 있거나 requires 가 있는 단위를 바로 불러 예·아니오 필드를 바꾸면 부름 바로 뒤의 since 를 받는다."""

    HOLDS = (INV, "(box.full equals yes) exactly when ((box.state equals Shut) and (box.n at least 1))")

    def full(self, value, *more, row=ROW1, vocab=()):
        when, _, rest = row.partition("| Shut | nothing |")
        return self.use((row, f"{when}| Shut | box.full becomes {value} |{rest}"), *more, vocab=vocab)

    def test_the_field_gets_the_answer(self):
        """부름은 참과 거짓을 내지만 필드에는 yes 나 no 가 담긴다. 불변식과 견주어 본다."""
        self.assertEqual(self.said(self.full("HasSome(n: box.n) since guard", self.HOLDS)), (0, []))
        res = self.full("HasSome(n: box.n) since guard", (INV, "box.full equals no"))
        self.assertEqual(self.said(res), (1, ["invariant-broken"]))
        self.function("Never", "(n: Small) : yes or no, refuses Empty", "  when n at least 1: no\n  when n less than 1: refused Empty")
        res = self.full("Never(n: box.n) since guard", (INV, "box.full equals no"))
        self.assertEqual(self.said(res), (0, []), messages(res))

    def test_requires_and_a_table_and_a_named_type(self):
        self.function("Need", "(n: Small) : yes or no", "  yes", "n at least 1")
        self.assertEqual(self.said(self.full("Need(n: box.n) since guard", self.HOLDS)), (0, []))
        self.unit("grid", "decision Grid(n: Small, best: Small) : Flag, refuses Empty  uses Depot  grammar: 2\nunapproved\n\ntable\n"
                          "  | # | n           | best        | result        |\n  | 1 | at least 1  | at most 4   | yes           |\n"
                          "  | 2 | at least 1  | more than 4 | refused Empty |\n  | 3 | less than 1 | any         | refused Empty |\n"
                          "always\n  none\n")
        res = self.full("Grid(n: box.n, best: box.best) since guard", self.HOLDS,
                        vocab=(("entity Room\n", "type Flag is yes or no\n\nentity Room\n"),))
        self.assertEqual(self.said(res), (0, []), messages(res))

    def test_the_refusing_branch_still_fails(self):
        res = self.full("HasSome(n: box.n) since guard", row=ROW2)
        self.assertEqual(self.said(res), (1, ["negative-reached", "vacuous"]), messages(res))

    def test_the_other_commands_read_it(self):
        self.full("HasSome(n: box.n) since guard", self.HOLDS)
        for name in ("questions", "expand", "fmt"):
            with self.subTest(command=name):
                res = self.c.run(name, "use.goethe", "--world", "depot.world")
                self.assertEqual((res["exit"], found(res)), (0, []), messages(res))

    def test_what_stays_an_error(self):
        """거절도 requires 도 없는 부름은 전처럼 두 행으로 나누고, 사건의 값은 필드가 아니다(둘 다 PR 의 남은 질문)."""
        self.function("Plain", "(n: Small) : yes or no", "  when n at least 1: yes\n  when n less than 1: no")
        ROOM = "roomy(room: room of box.shelf.room)"
        for value, code in (("HasSome(n: box.n)", "function-call"), ("yes since guard", "row-update"), ("Plain(n: box.n)", "expr-kind"),
                            ("Plain(n: box.n) since guard", "row-update"), (ROOM, "expr-kind"), (ROOM + " since guard", "row-update"),
                            ("HasSome(n: box.n since guard)", "function-call")):
            with self.subTest(value=value):
                self.assertEqual(self.said(self.full(value)), (2, [code]))
        res = self.use((ROW1, WHEN + " Shut | nothing | Said(ok: HasSome(n: box.n) since guard) |"), ("Told, Stored", "Said, Stored"),
                       vocab=(("event Told", "event Said(box, ok: yes or no)\nevent Told"),))
        self.assertEqual(self.said(res), (2, ["expr-kind"]), messages(res))


class CitedElsewhereTest(Depot):
    """결정 402: 행의 does 와 emits 밖에서도 다른 단위에 없는 명제를 인용하면 실패다."""

    CALL, DIVIDE = "Half(n: box.n)", "(4 divided by (box.n + 1) rounded down to 1)"

    def places(self, e):
        """식 e 를 행의 when, 불변식, 기한, 예시, 정의의 본문에 둔 글들."""
        yield "when", ((WHEN, f"| ({e}) at least 0 |"), (NOT, f"| not (({e}) at least 0) |")), ()
        yield "불변식", ((INV, f"({e}) at most 4"),), ()
        yield "기한", (("within\n  none", f"within\n  L1  within 0 seconds of Told(box): ({e}) at most 4\n      requires checked"),), ()
        yield "예시", (("outside\n  none\n", f"outside\n  none\n\nexamples\n  E1  trace: Go(b1)\n      expect: ({e.replace('box.n', 'b1.n')}) at most 4\n"),), ()
        if self.CALL not in e:      # 정의는 함수를 부르지 못한다
            yield "정의", ((INV, "part(box: box) at most 4"),), (("define roomy", f"define part(box) : Small\n  is {e}\n\ndefine roomy"),)

    def test_a_missing_proposition(self):
        for e in (self.CALL, self.DIVIDE):
            for what, edits, vocab in self.places(e + " since Half.I9"):
                with self.subTest(what, e=e):
                    res = self.use(*edits, vocab=vocab)
                    lost = [d for d in res["diagnostics"] if d["code"] == "since-unknown"]
                    self.assertEqual((res["exit"], {d["params"]["form"] for d in lost}), (1, {"unit-statement"}), messages(res))
                    self.assertIn("함수 Half 에 명제 I9 이(가) 없습니다(Half 의 명제: I1)", lost[0]["message"])

    def test_what_is_still_taken(self):
        """있는 명제와, 폴더의 단위가 아닌 이름은 전처럼 받는다(뒤의 것은 PR 의 남은 질문)."""
        for ref in ("Half.I1", "Ghost.I1"):
            for what, edits, vocab in self.places(self.DIVIDE + f" since {ref}"):
                with self.subTest(what, ref=ref):
                    self.assertNotIn("since-unknown", self.said(self.use(*edits, vocab=vocab))[1])

    def test_which_file_is_read(self):
        """부르지 않은 단위는 그 파일의 명제를 본다. 읽지 못하는 파일은 넘기고, 같은 이름의 기능이 있으면 그 기능의 문장일 수 있어 넘긴다."""
        cite = (INV, f"({self.DIVIDE} since Grid.I9) at most 4")
        table = ("decision Grid(n: Small, m: Small) : Small  uses Depot  grammar: 2\nunapproved\n\ntable\n  | # | n           | m           | result |\n"
                 "  | 1 | at least 1  | at least 1  | 1      |\n  | 2 | at least 1  | less than 1 | 0      |\n"
                 "  | 3 | less than 1 | any         | 0      |\nalways\n  I1  result at most 1\n      requires checked\n")
        for what, text, want in (("결정표", table, (1, ["since-unknown"])), ("읽지 못하는 파일", table.replace("| any  ", "| anny "), (0, [])),
                                 ("같은 이름의 기능", None, (0, []))):
            with self.subTest(what):
                self.unit("grid", table if text is None else text)
                if text is None:
                    self.unit("grid_feature", read(os.path.join(DEPOT, "use.goethe")).replace("feature Use", "feature Grid"))
                res = self.use(cite)
                self.assertEqual(self.said(res), want, messages(res))
                if text == table:
                    self.assertIn("결정표 Grid 에 명제 I9", messages(res)[0])


class NeverComputedTest(Depot):
    """결정 403: 탐색이 계산하지 않는 식의 모르는 맨 이름과, 정의에 넘겨야만 읽는 다른 인스턴스의 필드도 읽을 때의 오류다."""

    def twice(self, body):
        """식 body 를 탐색이 계산하는 불변식과 계산하지 않는 불변식에 둔 두 결과의 오류."""
        out = []
        for guard in ("box.n at most 4", "box.n more than 4"):
            res = self.use((INV, f"whenever {guard}: {body}"))
            out.append((res["exit"], [(d["code"], d["message"]) for d in res["diagnostics"] if d["severity"] == "error"]))
        return out

    def test_the_answer_does_not_depend_on_the_world(self):
        for body, code, says in (
                ("box.state equals Opne", "unknown-name", "알 수 없는 이름: Opne"),
                ("foo at most 3", "unknown-name", "알 수 없는 이름: foo"),
                ("(count of Told(boxx)) at most 3", "unknown-name", "알 수 없는 이름: boxx"),
                ("roomy(room: room of rooom) equals yes", "unknown-name", "알 수 없는 이름: rooom"),
                ("for every x in boxess: x.n at most 4", "unknown-name", "알 수 없는 이름: boxess. 모음은"),
                ("(sum of x.used for x in shelfz) at most 9", "unknown-name", "알 수 없는 이름: shelfz. 모음은"),
                ("box.shelf.room.open equals yes", "unknown-field", "알 수 없는 필드: open. box.shelf.room 의 값은 Room 의"),
                ("s1.used at most 4", "unknown-field", "s1.used 을(를) 읽지 못했습니다. s1 은(는) 표의 대상 Box 의"),
                ("Open.used at most 4", "unknown-field", "알 수 없는 필드: used"),
                ("box.shelf.room.cap.n at most 4", "unknown-field", "알 수 없는 필드: cap. box.shelf.room 의 값은 Room 의")):
            with self.subTest(body=body):
                computed, never = self.twice(body)
                self.assertEqual(computed, never)
                self.assertEqual((never[0], [c for c, _ in never[1]]), (2, [code]))
                self.assertTrue(never[1][0][1].startswith(says), never[1])

    def test_rows_and_effects_and_definitions(self):
        far = "box.shelf.room.cap"
        never = ((WHEN, "| box.n more than 4 |"), (NOT, "| not (box.n more than 4) |"))
        half = WHEN + " Shut | nothing | Told(n: 0)   |"
        idle = ((ROW2, NOT + " Shut | nothing | nothing |"),)
        define = "define roomy(room)"
        for what, edits, vocab, line in (
                ("when", ((WHEN, f"| (box.n more than 4) and ({far} at least 1) |"), (NOT, f"| not ((box.n more than 4) and ({far} at least 1)) |")), (), "lifecycle"),
                ("does", ((half, never[0][1] + f" Shut | box.best becomes {far} | Told(n: 0) |"), never[1]), (), "lifecycle"),
                ("emits", ((half, never[0][1] + f" Shut | nothing | Told(n: {far}) |"), never[1]), (), "lifecycle"),
                ("내보내지 않는 사건의 효과의 양", idle, (("increases by n", f"increases by {far}"),), "vocabulary"),
                ("내보내지 않는 사건의 효과의 대상", idle, (("shelf of box.shelf used", "shelf of foo used"),), "vocabulary"),
                ("쓰이지 않는 정의", (), ((define, "define odd(box) : yes or no\n  is box.shelf.used at most 4\n\n" + define),), "vocabulary"),
                ("계산하지 않는 정의", ((INV, "whenever box.n more than 4: odd(box: box) equals yes"),),
                 ((define, "define odd(box) : yes or no\n  is box.shelf.used at most 4\n\n" + define),), "vocabulary")):
            with self.subTest(what):
                res = self.use(*edits, vocab=vocab)
                got = [d for d in res["diagnostics"] if d["severity"] == "error"]
                self.assertEqual(res["exit"], 2, messages(res))
                self.assertLessEqual({d["code"] for d in got}, set(READ_ERRORS))
                self.assertIn(line, (got[0]["location"].get("section"), got[0]["location"]["role"]))

    def test_one_mistake_is_told_once(self):
        """안쪽을 읽지 못하면 바깥은 알리지 않고, 가리키는 엔티티에도 없는 필드면 넘겨 읽으라고 하지 않는다(결정 392 의 글)."""
        for body, says in (("s1.room.cap at most 4", ["s1.room 을(를)"]), ("box.shelf.room.zzz at most 4", ["알 수 없는 필드: zzz"]),
                           ("s1.zzz at most 4", ["알 수 없는 필드: zzz"]), ("(foo + foo) at most 4", ["알 수 없는 이름: foo"]),
                           ("(s1.used + foo) at most 4", ["s1.used 을(를)", "알 수 없는 이름: foo"])):
            with self.subTest(body=body):
                _, got = self.twice(body)[1]
                self.assertEqual(len(got), len(says), got)
                for (_, text), want in zip(got, says):
                    self.assertTrue(text.startswith(want), text)
        self.assertEqual(self.twice("s1.zzz at most 4")[1][1][0][1], "알 수 없는 필드: zzz")

    def test_what_is_read(self):
        """한 겹의 경로, 정의에 넘긴 두 겹의 경로, 범위의 인스턴스와 이름이 같은 묶은 변수, 견주는 인스턴스의 이름은 읽는다."""
        for body in ("box.shelf.used at most 4", "roomy(room: box.shelf.room) equals roomy(room: room of box.shelf.room)", "b1.n at most 4",
                     "for every s1 in boxs: s1.n at most 4", "for every x in shelfs: x.room.cap at most 4", "(box.shelf equals s1) exactly when (box.id equals box)"):
            with self.subTest(body=body):
                computed, never = self.twice(body)
                self.assertFalse([c for c, _ in computed[1] + never[1] if c in READ_ERRORS], (computed, never))

    def test_what_only_computing_finds(self):
        """이름을 엔티티의 인자로 그대로 넘긴 것과 이미 개체인 것을 다시 찾는 조회는 정한 말에 들지 않아 그대로다(PR 의 남은 질문)."""
        for body, code in (("roomy(room: r1) equals yes", "unknown-field"), ("(count of Told(box of box)) at most 3", "unknown-instance")):
            with self.subTest(body=body):
                computed, never = self.twice(body)
                self.assertEqual((computed[0], [c for c, _ in computed[1]], never), (2, [code], (0, [])))


if __name__ == "__main__":
    unittest.main()
