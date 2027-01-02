# -*- coding: utf-8 -*-
"""C-110 의 시험: 평가 반복 56바퀴의 발견 셋.

1. 사람이 지은 이름이 검사기 안의 식의 표지와 같은 낱말이면 멈추던 것(56-1). for every 의 이름이 and, or, oneof, call 이거나 엔티티의 이름이 Oneof 인
   진술이 그랬다. 이름을 짓는 자리와 표지의 낱말(expr.py 에서 모음)을 모두 짝지어, 여느 이름일 때와 같은 답인지 본다. 자료는 fixtures/c110/names 다.
   words 는 이름이 모두 표지와 같은 진술이다.
2. 상태 상한에 걸린 diff 의 종료 코드와 그 글(56-2). 자료는 names 와, 카트를 둘 더한 범위 wide 다.
3. 열거 값의 이름 any(56-3, 결정 500). 자료는 seats(결정표)와 any(names 의 어휘에 any 를 세 자리에 더한 것)다.

  cd goethe-lang
  python3 -m unittest tests.test_c110_review_loop_56
"""
import ast
import os
import re
import shutil
import unittest

from tests.test_c42_review_fixes import codes, errors, read
from tests.test_c94_review_loop_32 import FIXTURES, folder
from goethe_lang import cli, expr

ENTITIES = {"Shelf": ("Shelf", "shelf", "shelfs"), "Line": ("Line", "line"), "Cart": ("Cart", "cart", "carts")}
SLOTS = ("Num Phase early late Shelf held Line Item item need Cart status Open Full Shut phase paid lines room fits whole each_line Go End Took much "
         "Said now_phase Seen Near Pack Fee Base added taken left beside any_shelf any_cart waiting amount way n a b c1").split()
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
VALUES = ("early", "late")      # 결정표의 칸에 적는 열거 값


def tags():
    """식의 표지: expr.py 가 만드는 튜플의 첫 칸에 적힌 글과, 이름을 거쳐 적는 조건의 표지(BOOL_TAGS)."""
    heads = [n.elts[0] for n in ast.walk(ast.parse(read(expr.__file__))) if isinstance(n, ast.Tuple) and isinstance(n.ctx, ast.Load) and n.elts]
    found = {x.value for h in heads if isinstance(h, (ast.Constant, ast.IfExp)) for x in ast.walk(h) if isinstance(x, ast.Constant)} | expr.BOOL_TAGS
    return sorted(w for w in found if isinstance(w, str) and re.fullmatch(r"[a-z]+", w))


def grammar(slot, tag):
    """그 자리에 적으면 이름이 아니라 문법의 낱말로 읽히는 것. 예전이나 지금이나 읽을 때의 오류다(부록 나 6절)."""
    return tag == "not" or slot in ENTITIES and tag in ("count", "sum") or slot in VALUES and tag in ("between", "equals", "since")


class Case(unittest.TestCase):
    NAME = "names"

    def fill(self, names):
        """자료를 베끼고 자리의 이름을 바꾼다. 엔티티는 소문자 이름과 복수형도 바꾼다. new/ 는 행 1 의 글만 같은 뜻으로 바꾼 것이다."""
        words = {}
        for old, new in names.items():
            forms = (new.capitalize(), new, new + "s")
            words.update(zip(ENTITIES[old], forms) if old in ENTITIES else {old: new})
        c = folder(self, self.NAME, "c110")
        for f in sorted(os.listdir(c.dir)):
            c.write(f, re.sub(r"[A-Za-z_]\w*", lambda m: words.get(m.group(), m.group()), read(c.path(f))))
        shutil.copytree(c.dir, c.path("new"))
        text = read(c.path("new/pack.goethe"))
        self.assertEqual(text.count("at most 3"), 1)
        c.write("new/pack.goethe", text.replace("at most 3", "less than 4"))
        return c


class TagTest(Case):
    """56-1. 자리마다 다른 표지를 넣고 한 칸씩 돌린다. 표지의 수만큼 돌면 자리와 표지의 모든 짝을 본다."""
    COMMANDS = [(c, f) for f in ("pack.goethe", "fee.goethe", "base.goethe") for c in ("check", "expand", "fmt")] + \
        [("diff", "fee.goethe", "fee.goethe"), ("diff", "pack.goethe", "new/pack.goethe"), ("monitor", "pack.goethe", "log.jsonl")]
    PLAIN = "0_0"       # 표지에 붙이면 표지가 아닌 이름이 되고, 이름의 차례는 그대로다

    def answers(self, names):
        c, out = self.fill(names), {}
        for command, *files in self.COMMANDS:
            res = cli.run([command, *map(c.path, files)])
            text = (cli.dumps(res) + cli.render(res)).replace(c.dir, "").replace(os.path.basename(c.dir), "")
            text = re.sub(r"\b[0-9a-f]{12,64}\b", "(해시)", text.replace(self.PLAIN, ""))
            out[(command, *files)] = res["exit"], codes(res), re.sub(r" +", " ", re.sub(r"-{2,}|={2,}", "-", text))
        return out

    def test_every_slot_and_every_tag(self):
        words = [w for w in tags() if w != "not"]
        self.assertTrue({"and", "or", "oneof", "call", "count", "listof", "var", "field", "ents", "forall", "since"} <= set(words), words)
        groups = [SLOTS[i:i + len(words)] for i in range(0, len(SLOTS), len(words))]
        for group in groups:
            for k in range(len(words)):
                names = {s: words[(i + k) % len(words)] for i, s in enumerate(group)}
                names = {s: w for s, w in names.items() if not grammar(s, w)}
                # 바꾸지 않은 자리의 이름과 겹치는 것(field 가 아니라 lines, end 처럼 자료에 있는 낱말)은 그 자리를 그대로 둔다
                kept = {f.lower() for s in SLOTS if s not in names for f in ENTITIES.get(s, (s,))}
                names = {s: w for s, w in names.items() if w not in kept}
                want = self.answers({s: w + self.PLAIN for s, w in names.items()})
                for key, got in self.answers(names).items():
                    with self.subTest(command=key, names=names):
                        self.assertEqual(got, want[key])
                        self.assertEqual(got[0], 0)

    def test_the_reported_names(self):
        """평가가 낸 것과 훑기에서 나온 것. 고치기 전에는 모두 internal-error(종료 코드 3)였다."""
        for slot, tag, command in (("taken", "and", "diff"), ("taken", "or", "diff"), ("taken", "oneof", "check"), ("Line", "oneof", "check"),
                                   ("left", "call", "check"), ("left", "count", "check"), ("left", "listof", "check"), ("left", "var", "check"),
                                   ("Go", "oneof", "check")):
            with self.subTest(slot=slot, tag=tag):
                c = self.fill({slot: tag})
                files = [c.path("pack.goethe")] * (2 if command == "diff" else 1)
                res = cli.run([command, *files])
                self.assertEqual((res["exit"], codes(res)), (0, []) if command == "diff" else (0, codes(cli.run(["check", self.fill({}).path("pack.goethe")]))))


class WordsTest(Case):
    """이름이 모두 표지와 같은 진술."""
    NAME = "words"

    def setUp(self):
        self.c = folder(self, self.NAME, "c110")

    def test_every_command(self):
        one = self.c.path("pack.goethe")
        for command in (["check", one], ["expand", one], ["fmt", one], ["questions", one], ["diff", one, one]):
            with self.subTest(command[0]):
                self.assertEqual(cli.run(command)["exit"], 0)

    def unused(self):
        return [d["params"]["names"] for d in self.c.check("pack.goethe")["diagnostics"] if d["code"] == "vocabulary-unused"]

    def test_a_trace_is_not_an_expression(self):
        """예시의 걸음 count(var) 를 식으로 읽어, 쓰지 않는 사건 var 를 쓴다고 보았다. listof(var) 는 필드 Shelf.var 를 그렇게 보았다."""
        for event in ("count", "listof", "Go"):
            with self.subTest(event):
                self.setUp()
                for f in ("shop.goethe", "pack.goethe"):
                    self.c.write(f, re.sub(r"\bcount\b(?! of)", event, read(self.c.path(f))))
                self.assertEqual(self.unused(), ["Shelf.var, event var"])


class LimitTest(Case):
    """56-2. diff 는 두 진술을 견주는 탐색이 걸리면 2, 자체 검사의 탐색만 걸리면 1이다."""

    def setUp(self):
        self.c = self.fill({})
        shutil.copy(os.path.join(FIXTURES, "c110", "wide", "small.world"), self.c.path("new/small.world"))

    def diff(self, limit):
        return cli.run(["diff", self.c.path("pack.goethe"), self.c.path("new/pack.goethe"), "--max-states", str(limit)])

    def test_exit_codes(self):
        res = self.diff(100)
        self.assertEqual((res["exit"], codes(res)), (2, ["truncated"]))
        res = self.diff(600)
        self.assertEqual(res["exit"], 1)
        self.assertEqual([(d["code"], os.path.basename(os.path.dirname(d["location"]["file"]))) for d in res["self_check"] if d["severity"] == "error"],
                         [("truncated", "new")])

    def test_the_guides(self):
        for path in ("cheatsheet.md", "language/appendix-c-commands.md"):
            with self.subTest(path):
                row = [ln for ln in read(os.path.join(DOCS, path)).splitlines() if ln.startswith("| `--max-states")]
                self.assertEqual(len(row), 1)
                self.assertRegex(row[0], "`diff`는 두 진술을 견주는 탐색이 걸리면 (종료 코드 )?2, 자체 검사의 탐색만 걸리면 1")


class AnyTest(Case):
    """56-3, 결정 500. 결정표의 칸에 적은 any 는 그 식을 보지 않는다는 말이라, 값 any 를 적은 행이 말없이 모두 덮었다."""
    NAME = "seats"

    def pick(self, name):
        c = folder(self, "seats", "c110")
        for f in ("house.goethe", "pick.goethe"):
            c.write(f, re.sub(r"\bfree\b", name, read(c.path(f))))
        return c.check("pick.goethe")

    def test_a_gap_is_not_hidden(self):
        """행 3은 값 하나만 덮는다. 빈틈이 있으므로 어느 이름이든 통과하지 않는다."""
        for name, code in (("free", 1), ("Any", 1), ("any", 2), ("yes", 2)):
            with self.subTest(name):
                self.assertEqual(self.pick(name)["exit"], code)
        self.assertEqual(codes(self.pick("free")), codes(self.pick("Any")))
        d, = errors(self.pick("any"))
        self.assertEqual((d["code"], os.path.basename(d["location"]["file"]), d["location"]["line"]), ("vocab-head", "house.goethe", 4))
        self.assertIn("열거 값의 이름으로 any 을(를) 쓸 수 없습니다", d["message"])
        self.assertIn("다른 이름을 씁니다(결정 500)", d["message"])

    def test_three_places(self):
        """이름 붙은 열거 타입, one of 를 바로 적은 필드, 정의의 결과. yes, no 를 막는 세 자리와 같다(결정 196)."""
        for name, decision in (("any", 500), ("yes", 196), ("no", 196)):
            with self.subTest(name):
                c = folder(self, "names", "c110")
                c.write("shop.goethe", re.sub(r"\bany\b(?! 가)", name, read(os.path.join(FIXTURES, "c110", "any", "shop.goethe"))))
                res = c.check("pack.goethe")
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["location"]["line"]) for d in errors(res)], [("vocab-head", 5), ("vocab-line", 15), ("vocab-head", 25)])
                for d in errors(res):
                    self.assertIn(f"(결정 {decision})", d["message"])

    def test_any_in_a_cell_is_as_before(self):
        c = folder(self, "names", "c110")
        self.assertIn("| any   |", read(c.path("fee.goethe")))
        self.assertEqual(c.check("fee.goethe")["exit"], 0)

    def test_the_guides(self):
        for path, want in (("cheatsheet.md", "값의 이름으로 `yes`, `no`, `any`는 쓰지 못합니다"), ("language/02-vocabulary.md", "`yes`, `no`, `any`는 값의 이름으로 쓰지 못합니다"),
                           ("language/appendix-b-words.md", "| 열거 값 | `yes`, `no`, `any`."), ("guide-ai.md", "열거 값의 이름으로 `yes`, `no`처럼 쓰지 못한다")):
            with self.subTest(path):
                self.assertIn(want, read(os.path.join(DOCS, path)))
