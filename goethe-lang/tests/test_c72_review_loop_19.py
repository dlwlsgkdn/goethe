# -*- coding: utf-8 -*-
"""C-72 의 시험. 평가 반복 19바퀴의 오류 2~13 과 소유자가 정한 것을 반영한 것이다(결정 392~395).

  cd goethe-lang
  python3 -m unittest tests.test_c72_review_loop_19

출력째로 지키는 것은 적합성 사례 c72-* 이다. 연습 9 의 힌트(결정 394)는 goethe-playground/press/test_press.py 가 본다.
"""
import json
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import found

from goethe_lang import registry

C72 = os.path.join(FIX, "c72")
DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
CH12 = os.path.join(DOCS, "language", "examples", "ch12")
BOX, WORLD = os.path.join(C72, "box"), "box.world"
SUM = "for every box in boxs: box.n at most 4"      # plain.goethe 의 I1


class Box(unittest.TestCase):
    """상자 하나를 닫는 작은 예(fixtures/c72/box)의 사본."""

    def setUp(self):
        self.c = Copy(self, ("box.goethe", "half.goethe", "plain.goethe", "box.world", "stated.world"), BOX)

    def plain(self, old, new, *argv):
        """plain.goethe 의 한 곳을 바꾸고 명령을 돌린 결과. argv 가 없으면 check 다."""
        self.c.write("plain.goethe", read(os.path.join(BOX, "plain.goethe")).replace(old, new, 1))
        self.assertNotEqual(old, new)
        cmd, *more = argv or ("check",)
        return self.c.run(cmd, "plain.goethe", *more, "--world", WORLD)


class SharedWorldTest(Box):
    """오류 2: 함수와 결정표는 기능과 함께 쓰는 범위를 읽는다. 열거 필드는 적었든 적지 않았든 받는다."""

    def test_every_command_reads_both_worlds(self):
        self.c.write("half_impl.py", "def Half(n):\n    return n // 2\n")
        for world in (WORLD, "stated.world"):
            for argv in (("check",), ("questions",), ("expand",), ("fmt",), ("test", "--impl", "half_impl.py"),
                         ("diff", self.c.path("half.goethe"))):
                with self.subTest(world=world, command=argv[0]):
                    res = self.c.run(argv[0], "half.goethe", *argv[1:], "--world", world)
                    self.assertEqual((res["exit"], found(res)), (0, []), messages(res))
            res = self.c.run("audit", "half.goethe", "--world", world)      # 승인하지 않은 진술이라 1 이다. 2 는 읽지 못한 것이다
            self.assertEqual((world, res["exit"]), (world, 1), messages(res))

    def test_the_first_enum_of_the_vocabulary_is_not_the_state(self):
        """주문 접수의 어휘에서 처음 나오는 열거 필드는 장바구니의 것이다. 예전에는 그것을 상태로 여겼다."""
        c = Copy(self, ("commerce.goethe", "place_order.goethe"))
        for n in ("half_count.goethe", "small.world"):
            c.write(n, read(os.path.join(C72, "shared", n)))
        for n in ("half_count.goethe", "place_order.goethe"):
            res = c.check(n, "--world", "small.world")
            self.assertEqual((n, res["exit"]), (n, 0), messages(res))

    def test_what_is_still_refused(self):
        world = read(os.path.join(BOX, "stated.world"))
        for what, name, text in (("기능은 상태를 적은 범위를 받지 않는다", "plain.goethe", world),
                                 ("적은 값은 그 타입의 값이어야 한다", "half.goethe", world.replace("state Shut", "state Shot", 1)),
                                 ("수 필드는 적어야 한다", "half.goethe", world.replace("n 3, m 0", "n 3", 1))):
            with self.subTest(what=what):
                res = self.c.write(WORLD, text).check(name, "--world", WORLD)
                self.assertEqual((res["exit"], {x for x, _ in found(res)}), (2, {"world-field"}), messages(res))


class ArgumentSinceTest(Box):
    """오류 3: 부르는 인자도 담는 자리라, 그 식에 바로 적은 since 도 근거다. 틀린 근거는 탐색이 잡는다."""

    CALL = "Half(n: box.n - 1) since guard"

    def test_both_places_give_the_same_answer(self):
        for minus, code in ((1, 0), (2, 1)):
            for form in (f"Half(n: box.n - {minus}) since guard", f"Half(n: (box.n - {minus}) since guard)"):
                with self.subTest(form=form):
                    res = self.plain("box.m becomes " + self.CALL, "box.m becomes " + form) if form != self.CALL else \
                        self.c.check("plain.goethe", "--world", WORLD)
                    self.assertEqual(res["exit"], code, messages(res))
        self.assertEqual([x for x, _ in found(self.plain(self.CALL, "Half(n: box.n - 1)"))], ["no-basis"])

    def test_the_divisor_is_written_as_it_is(self):
        """나누는 수에 바로 적은 since 는 근거가 아니다. 글은 나누는 수의 원문과 옮길 자리를 말한다('식' 이라고만 적지 않는다)."""
        for div, words in (("(box.n - 1)", ["box.n - 1"]), ("((box.n - 1) since guard)", ["box.n - 1", "since guard"])):
            with self.subTest(div=div):
                res = self.plain(self.CALL, f"4 divided by {div} rounded down to 1")
                text = [d["message"] for d in res["diagnostics"] if d["code"] == "no-basis"][0]
                self.assertEqual(res["exit"], 1)
                self.assertNotIn("나누는 수 식", text)
                for w in words:
                    self.assertIn(w, text)


class NeverComputedTest(Box):
    """결정 392: 탐색이 한 번도 계산하지 않는 식이 읽는, 어휘에 없는 필드와 정의도 읽을 때의 오류다."""

    def inert(self, body):
        return "for every box in boxs: whenever box.n more than 4: " + body

    def test_a_missing_name_is_an_error(self):
        for what, old, new, want in (
                ("불변식의 필드", SUM, self.inert("box.zzz at most 3"), ["unknown-field"]),
                ("불변식의 정의", SUM, self.inert("rooomy(box: box) equals yes"), ["unknown-define"]),
                ("수에 붙인 필드", SUM, self.inert("box.n.zzz at most 3"), ["unknown-field"]),
                ("모음의 필드", SUM, self.inert("(sum of box.n for line in box.linez) at most 3"), ["unknown-field"]),
                ("행의 when", "| Take | box.n at least 1 |", "| Take | (box.n more than 4) and (box.zzz at least 1) |", ["unknown-field"]),
                ("한 줄의 같은 이름은 한 번", SUM, self.inert("(box.zzz + box.zzz) at most 3"), ["unknown-field"])):
            for argv in (("check",), ("questions",), ("expand",), ("fmt",), ("audit",)):
                with self.subTest(what=what, command=argv[0]):
                    res = self.plain(old, new, *argv)
                    self.assertEqual((res["exit"], [x for x, _ in found(res)]), (2, want), messages(res))
                    self.assertEqual(found(res, "warning"), [])

    def test_a_used_define(self):
        vocab = read(os.path.join(BOX, "box.goethe"))
        for body in ("box.zzz at most 3", "box.n.zzz at most 3"):
            with self.subTest(body=body):
                self.c.write("box.goethe", vocab + f"\ndefine odd(box) : yes or no\n  is {body}\n")
                res = self.plain(SUM, self.inert("odd(box: box) equals yes"))
                at = [(d["code"], d["location"]["role"]) for d in res["diagnostics"] if d["severity"] == "error"]
                self.assertEqual((res["exit"], at), (2, [("unknown-field", "vocabulary")]), messages(res))

    def test_what_is_there_still_passes(self):
        for body in ("box.m at most 3", "Half(n: 2) equals 1", "box.id equals box.id"):
            with self.subTest(body=body):
                res = self.plain(SUM, self.inert(body))
                self.assertNotIn(("unknown-field", None), found(res), messages(res))
                self.assertNotIn(("unknown-define", None), found(res), messages(res))
        self.assertEqual(self.plain(SUM, self.inert("box.m at most 3"))["exit"], 0)


class BlankItemTest(Box):
    """결정 393: 정의의 결과 타입의 one of 의 빈 항목도 type 줄처럼 읽을 때의 오류다."""

    def test_where_the_blank_is(self):
        vocab = read(os.path.join(BOX, "box.goethe"))
        for values, code in (("Open, , Shut", 2), ("Open, Shut,", 2), (", Open, Shut", 2), ("", 2), ("Open, Shut", 0)):
            with self.subTest(values=values):
                self.c.write("box.goethe", vocab + f"\ndefine pick(box) : one of {values}\n  is box.state\n")
                res = self.c.check("plain.goethe", "--world", WORLD)
                self.assertEqual((res["exit"], {x for x, _ in found(res)}), (code, {"vocab-head"} if code else set()), messages(res))


class MonitorTextTest(unittest.TestCase):
    """오류 5: 기한은 끝나는 때의 상태로만 판정한다(결정 62). 판정하지 못한 기한을 시험할 것이 없었던 것처럼 적지 않는다."""

    def run_log(self, name, *lines):
        c = Copy(self, ("pantry.goethe", "small.world", "share_basket.goethe", "log_ok.jsonl", "log_late.jsonl"), CH12)
        for n in ("early.jsonl", "done_early.jsonl"):
            c.write(n, read(os.path.join(C72, "log", n)))
        if lines:
            c.write(name, "".join(json.dumps(x) + "\n" for x in lines))
        return c.run("monitor", "share_basket.goethe", c.path(name), "--world", "small.world")

    def said(self, res):
        return {(d["code"], d["params"].get("form")) for d in res["diagnostics"]}

    def test_the_log_ends_first(self):
        early, done = self.run_log("early.jsonl"), self.run_log("done_early.jsonl")
        self.assertEqual((early["exit"], done["exit"]), (0, 0))
        self.assertEqual(self.said(early), {("deadline-undecided", None), ("log-no-evidence", "undecided")})
        self.assertEqual(self.said(done), {("deadline-undecided", None), ("statement-unexercised", "undecided")})
        self.assertEqual(done["evidence"]["statements"], ["A1"])

    def test_the_moment_it_ends(self):
        """끝나는 바로 그 시각의 사건은 센다. 1초 늦은 것은 세지 않는다. 그 전에 끝난 로그는 판정하지 않는다."""
        def line(seq, t, way, event, **args):
            return {"v": 2, "seq": seq, "t": t, "dir": way, "event": event, "args": {"basket": "b3", **args}}
        beans = {"item": "beans", "quantity": 1}
        start = [line(0, 0, "in", "Submit"), line(1, 0, "out", "ItemHeld", line=beans), line(2, 0, "out", "PickupNotice")]

        def ends(t):
            return [line(3, t, "in", "PickupExpired"), line(4, t, "out", "ItemFreed", line=beans)]
        two_days = 2 * 86400
        for t, code, kinds in ((two_days, 0, set()), (two_days + 1, 1, {"deadline-missed"}), (two_days - 1, 0, {"deadline-undecided"})):
            with self.subTest(t=t):
                res = self.run_log("mine.jsonl", *start, *ends(t))
                self.assertEqual((res["exit"], {x for x, _ in self.said(res)} & {"deadline-missed", "deadline-undecided"}), (code, kinds),
                                 messages(res))


class SectionTextTest(Box):
    """오류 6: 비운 절의 글은 그 절에 적을 수 있는 것을 말한다."""

    def test_following_the_text_works(self):
        half = read(os.path.join(BOX, "half.goethe"))
        gives = "  n divided by 2 rounded down to 1\n"
        for what, text, word in (("gives 머리만", half.replace(gives, ""), "gives 에는 none 을 적지 못합니다"),
                                 ("gives 없음", half.replace("gives\n" + gives, ""), "gives 에는 none 을 적지 못합니다"),
                                 ("examples 머리만", half + "examples\n", "예시가 없으면 절의 머리도 지웁니다"),
                                 ("always 머리만", half.replace("always\n  none\n", "always\n"), "내용이 없으면 none 이라고 적습니다"),
                                 ("requires 없음", half.replace("requires\n  none\n", ""), "내용이 없으면 none 이라고 적습니다")):
            with self.subTest(what=what):
                self.assertNotEqual(text, half)
                res = self.c.write("half.goethe", text).check("half.goethe", "--world", WORLD)
                self.assertEqual((res["exit"], [x for x, _ in found(res)]), (2, ["function-form"]))
                self.assertIn(word, " ".join(messages(res)))


class ReferenceTest(unittest.TestCase):
    """오류 12: 오류의 글은 문서 이름 없이 절 번호만 적지 않는다."""

    NAMED = re.compile(r"(?:\.md`? ?§?|언어 안내서 )\d+(?:\.\d+)?[절장]")

    def bare(self, text):
        return re.findall(r"\d+(?:\.\d+)?절", self.NAMED.sub("", text or ""))

    def test_the_reader_of_references(self):
        for text, want in (("입력만 읽습니다(6절)", ["6절"]), ("(언어 안내서 15장)", []), ("docs/guide-ai.md 2절", []),
                           ("adapter-protocol.md 1절과 3절", ["3절"]), ("goethe-2-core-grammar.md 17.5절", [])):
            self.assertEqual(self.bare(text), want, text)

    def test_messages(self):
        for code, e in registry.ENTRIES.items():
            for text in (e.text, *e.parts.values(), *(e.forms or {}).values()):
                self.assertEqual((code, self.bare(text)), (code, []), text)
                self.assertNotRegex(text or "", r"\(부록의 |[ (]\d+\.\d+\)")

    def test_repairs_in_json_name_the_guide(self):
        res = Copy(self, ("box.goethe", "half.goethe", "silent_define.goethe", "box.world"), BOX).check("silent_define.goethe", "--world", WORLD)
        fix = [d["repairs"] for d in res["diagnostics"] if d["code"] == "unknown-define"][0]
        for text in fix["allowed"] + [x["text"] for x in fix["forbidden"]]:
            self.assertEqual(self.bare(text), [], text)
        self.assertIn("docs/guide-ai.md 2절", " ".join(fix["allowed"]))


class ExpandReadingTest(unittest.TestCase):
    """오류 10: 펼친 꼴을 읽는 법은 걸리는 전이가 있을 때만, 기능의 머리에 한 번 적는다."""

    def test_when_it_is_told(self):
        from goethe_lang.expand import reading
        two = {"updates": ["a", "b"], "emits": ["x"]}
        for entries, adds, order in (([{"updates": ["a"], "emits": ["x"]}], False, False), ([two], True, False),
                                     ([{"updates": ["for every line in b.lines: a"], "emits": []}], True, False),
                                     ([{"updates": [], "emits": ["x", "y"]}, two, two], True, True), ([{}], False, False)):
            with self.subTest(entries=entries):
                got = reading(entries)
                self.assertEqual((sum("모두 더합니다" in x for x in got), sum("차례" in x for x in got)), (int(adds), int(order)))


class GuideRulesTest(unittest.TestCase):
    """한 문서에는 있고 다른 문서에는 없던 규칙들(오류 4, 5, 7, 8, 9, 11, 규칙 2). 규칙마다 문서마다의 글을 짝지어, 한쪽에서
    지워지면 알린다. 새 규칙이 빠진 것은 찾지 못한다."""

    RULES = {
        "다른 엔티티 인자": {"guide-ai.md": '("Withdrawn", "t1", "a")', "language/12-evidence.md": '("Withdrawn", "t1", "a")'},
        "기한의 네 규칙": {"guide-ai.md": ("그 시각에 온 사건까지", "내내 성립할 필요는 없다", "일어날 때마다 기한이 따로", "로그가 그 전에 끝나면"),
                     "language/08-deadlines.md": ("그 시각에 온 사건까지", "내내 성립할 필요는 없습니다", "일어날 때마다 기한이 따로", "기한보다 먼저 끝나면"),
                     "language/12-evidence.md": "기한보다 먼저 끝나면"},
        "either 는 둘 다여도 참": {"guide-ai.md": "둘 다 참이어도 참이다", "language/06-conditions.md": "둘 다 참이어도 참입니다",
                             "cheatsheet.md": "둘 다여도 참입니다", "language/appendix-b-words.md": "둘 다여도 참",
                             "language/appendix-d-limits.md": "둘 다여도 참"},
        "state 줄": {"guide-ai.md": "이 기능이 바꾸는 필드", "language/05-lifecycle.md": "이 기능이 바꾸는 필드",
                    "language/appendix-d-limits.md": "이 기능이 바꾸는 필드", "cheatsheet.md": "이 기능이 바꾸는 필드"},
        "자기 부름": {"guide-ai.md": "자기 자신은 부르지 못한다", "cheatsheet.md": "자기 자신은 부르지 못하고", "language/15-functions.md": "자기 자신은 부르지 못합니다"},
        "음수의 몫과 나머지": {"guide-ai.md": ("-7을 2로 나누면 -4", "나머지는 2"), "cheatsheet.md": ("-7을 2로 나누면 -4", "나머지는 2"),
                       "language/06-conditions.md": ("-7을 2로 나누면 -4", "나머지는 2")},
        "함수의 범위": {"guide-ai.md": "0에서 시작하는 것은 기능을 검사할 때뿐이다", "language/15-functions.md": "기능을 검사할 때뿐입니다"},
    }

    def test_every_document_says_it(self):
        for rule, places in self.RULES.items():
            for name, words in places.items():
                text = read(os.path.join(DOCS, *name.split("/")))
                for w in (words,) if isinstance(words, str) else words:
                    self.assertIn(w, text, (rule, name))

    def test_the_arithmetic_is_true(self):
        c = Copy(self, ("box.goethe", "half.goethe", "plain.goethe", "box.world"), BOX)
        for claim, code in (("(-7 divided by 2 rounded down to 1) equals -4", 0), ("(remainder of -7 by 3) equals 2", 0),
                            ("(-7 divided by 2 rounded down to 1) equals -3", 1), ("either (1 equals 1) or (2 equals 2)", 0)):
            with self.subTest(claim=claim):
                c.write("plain.goethe", read(os.path.join(BOX, "plain.goethe")).replace(SUM, claim))
                res = c.check("plain.goethe", "--world", WORLD)
                self.assertEqual(res["exit"], code, messages(res))


if __name__ == "__main__":
    unittest.main()
