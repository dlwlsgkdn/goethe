# -*- coding: utf-8 -*-
"""C-113 의 시험: 평가 반복 60바퀴의 60-2 와 작은 것 넷. 모두 오류의 글이고 판정과 종료 코드는 전과 같다.

1. 괄호 없이 다른 조건 안에 든 whenever 와 for every 는 안쪽을 괄호로 묶으라고 한다. 예전에는 whenever 를 부름으로 읽어 "whenever 의 인자에 이름이
   필요함"(그런 꼴은 없다)이거나 "해석되지 않은 부분이 남음"이었다.
2. 뒤에 여는 괄호가 와 부르는 이름으로 읽힌 문법의 낱말(sum (…), count (…), if (…) 따위)에는 그 낱말의 꼴을 보인다. 낱말은 식과 표의 칸이 읽는 것
   전부이고, 그 이름의 정의나 함수가 있으면 예전처럼 부름으로 본다.
3. 작은 것: either 없는 or 에 either 를, 함수의 입력에 바로 적은 one of 에 적은 값을 모두, gives 의 none 에 값을 적으라는 글을, 합의 where 뒤에
   괄호 없이 붙인 since 에 합을 묶으라는 글을 보인다.

글이 시키는 대로 고친 글이 통과하는지를 낱말마다 본다. 안내서의 진단 코드(60-1)는 test_c113_guide_codes.py 에 있다.

  cd goethe-lang
  python3 -m unittest tests.test_c113_review_loop_60
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import codes, errors, read       # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c94_review_loop_32 import folder
from goethe_lang import expr, syntax

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F, W = "fill_tank.goethe", "tanks.goethe"
RULE = "for every tank in tanks in Wait: tank.n at least 1"
DOES = "tank.n increases by 1 since guard   "
EMPTY = "| tank.n equals 9    | Wait | nothing                           "
OLD = ("인자에 이름이 필요함", "해석되지 않은 부분이 남음")
A, B = "(tank.n at least 0)", "(tank.n at most 9)"


def declare(text):
    """어휘에 text 를 더하는 고침."""
    return W, "event Pour(tank)", text + "\n\nevent Pour(tank)"


def unit(name, gives="n", head="n: Count", result="Count"):
    return f"function {name}({head}) : {result}     uses Tanks  grammar: 2\nunapproved\n\nrequires\n  none\n\ngives\n  {gives}\n\nalways\n  none\n"


class Case(unittest.TestCase):
    def go(self, *edits, target=F, **units):
        c = folder(self, "tank", "c112")
        for name, old, new in edits:
            c.edit(name, old, new)
        for name, text in units.items():
            c.write(name + ".goethe", text)
        return c.check(target)

    def rule(self, text, *edits, **units):
        return self.go((F, RULE, "for every tank in tanks: " + text), *edits, **units)

    def one(self, res, code="expr-syntax", text=None):
        """읽을 때의 오류 하나의 글."""
        self.assertEqual((res["exit"], codes(res)), (2, [code]), text)
        return errors(res)[0]["message"]

    def told(self, text, *edits, **units):
        return self.one(self.rule(text, *edits, **units), text=text)

    def good(self, res, text=None):
        self.assertEqual((res["exit"], [e["message"] for e in errors(res)]), (0, []), text)

    def passes(self, text, *edits, **units):
        self.good(self.rule(text, *edits, **units), text)


class NestedTest(Case):
    """60-2: 괄호 없이 겹친 규칙."""

    def test_an_inner_whenever_needs_parentheses(self):
        want = "(괄호가 필요함. whenever 을(를) 다른 조건 안에 쓸 때는 'whenever A: (whenever B: C)' 처럼 괄호로 묶음)"
        for outer in (f"whenever {A}: {{}}", f"{A} and {{}}", f"{A} exactly when {{}}", "not {}", f"whenever {A}: not {{}}"):
            for inner in ("whenever (tank.n at least 0): tank.n at most 9", "whenever tank.n at least 0: tank.n at most 9", f"whenever {A}: {B}"):
                with self.subTest(outer=outer, inner=inner):
                    self.assertIn(want, self.told(outer.format(inner)))
            if "not" not in outer:          # 시키는 대로 묶으면 통과한다(not 의 것은 거짓인 명제라 아래에서 본다)
                self.passes(outer.format("(whenever tank.n at least 0: tank.n at most 9)"))
        self.passes("not (whenever tank.n at least 0: tank.n more than 9)")

    def test_an_inner_quantifier_needs_parentheses(self):
        for word in ("for every", "for some"):
            with self.subTest(word):
                self.assertIn(f"(괄호가 필요함. {word} 을(를) 다른 조건 안에 쓸 때는 '(A) and ({word} x in xs: B)' 처럼 괄호로 묶음)",
                              self.told(f"{A} and {word} t in tanks: t.n at least 0"))
                self.passes(f"{A} and ({word} t in tanks: t.n at least 0)")

    def test_a_whenever_after_a_condition(self):
        self.assertIn("(whenever 은(는) 'whenever <조건>: <결과>' 꼴로 씀)", self.told(f"{A} whenever {B}"))


# 낱말마다 오류가 보인 꼴대로 적은 글. 글 하나면 불변식의 조건이고, 둘이면 (표의 글, 바꿀 글)이다
FIXED = {word: text for words, text in (
    ("whenever if implies", "whenever tank.n equals 1: tank.n at least 1"),
    ("for every in", "for every t in tanks: t.n at least 0"),
    ("some", "for some t in tanks: t.n at least 0"),
    ("exactly when", f"{A} exactly when {B}"),
    ("either or", f"either {A} or {B}"),
    ("and", f"{A} and {B}"),
    ("not", "not (tank.n more than 9)"),
    ("equals", "tank.n equals tank.n"),
    ("is one", "tank.state is one of Open, Wait, Done"),
    ("at least", "tank.n at least 0"),
    ("most", "tank.n at most 9"),
    ("more less than", "either (tank.n more than 0) or (tank.n less than 1)"),
    ("between inclusive", "tank.n between 0 and 9 inclusive"),
    ("count of", "(count of Poured(tank)) at least 0"),
    ("sum", "(sum of t.n for t in tanks) at least 0"),
    ("where", "(sum of t.n for t in tanks where t.n at least 1) at least 0"),
    ("remainder by", "(remainder of tank.n by 2) at most 1"),
    ("larger", "(larger of tank.n and 1) at least 1"),
    ("smaller", "(smaller of tank.n and 1) at most 1"),
    ("times", "(tank.n times 2) at least 0"),
    ("divided rounded to down up half even toward zero", "(tank.n divided by 2 rounded down to 1) at least 0"),
    ("as", "((tank.n) as KRW) at least fee(tank: tank)"),
    ("since guard", (DOES, "tank.n becomes (tank.n + 1) since guard")),
    ("any", ("any   ", "any   ")),
    ("nothing", (EMPTY, EMPTY)),
    ("becomes", (DOES, "tank.n becomes 1 ")),
    ("increases", (DOES, "tank.n increases by 1 since guard ")),
    ("decreases", (EMPTY, "| tank.n equals 9    | Wait | tank.n decreases by 1 since guard "))) for word in words.split()}


def shapes(form):
    """오류가 작은따옴표에 적은 꼴들의 정규식. <…> 와 한 글자의 A, B, C, X, Y 는 아무 글이다."""
    for quoted in re.findall(r"'([^']*)'", form):
        yield ".+".join(re.escape(x) for x in re.split(r"<[^>]*>|\b[ABCXY]\b", quoted))


class WordTest(Case):
    """60-2: 이름으로 읽힌 문법의 낱말."""

    def form(self, word):
        """낱말 word 의 오류가 보일 글."""
        if word in ("either", "or"):
            return "either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀"
        if word in expr.NO_WORD:
            return f"{word} 은(는) 없는 낱말임. 'whenever <조건>: <결과>' 꼴로 씀"
        return f"{word} 은(는) {expr.WORD_USES[word]} 꼴로 씀"

    def test_every_word_shows_its_form(self):
        """조건의 처음에서 늘 문법의 낱말인 것(whenever, not, either)은 그 자리에서 이름으로 읽히지 않으므로 견주는 자리(tank.n equals …)에서 본다."""
        for word in [*expr.WORD_USES, *expr.NO_WORD]:
            for text in (f"tank.n equals {word} (tank.n)", f"{word} (tank.n) equals 1", f"{word} (tank.n at least 0): (tank.n at most 9)", f"(tank.n at least 0) and {word} (tank.n at least 0)"):
                if "equals" not in text[:16] and word in ("whenever", "not", "either"):
                    continue
                with self.subTest(text):
                    told = self.told(text)
                    for old in OLD:
                        self.assertNotIn(old, told)
                    self.assertIn("whenever 을(를) 다른 조건 안에 쓸 때는" if word == "whenever" else self.form(word), told)

    def test_the_shown_form_is_the_form_that_passes(self):
        self.assertEqual(set(FIXED), set(expr.WORD_USES) | set(expr.NO_WORD))
        for word, text in FIXED.items():
            with self.subTest(word):
                new = text if isinstance(text, str) else text[1]
                self.assertTrue(any(re.search(s, new) for s in shapes(self.form(word))), (self.form(word), new))
                if word not in expr.NO_WORD:
                    self.assertRegex(new, rf"\b({word}|rounded down)\b" if word in ("up", "half", "even", "toward", "zero") else rf"\b{word}\b")
                if isinstance(text, str):
                    self.passes(text, *([declare("type Won is integer KRW, between 0 and 9 inclusive\n\ndefine fee(tank) : Won\n  is 0")] if word == "as" else []))
                else:
                    self.good(self.go((F, *text)) if text[0] != text[1] else self.go(), text)

    def test_no_word_is_missing(self):
        """식과 표의 칸이 읽는 낱말과 부록 나의 1~4절의 낱말이 모두 어느 표에 있다. 문법에 낱말을 더하면 여기서 떨어진다."""
        source = read(os.path.join(ROOT, "prototype", "goethe_lang", "expr.py"))
        source = source[source.index("class Parser2("):]
        words = {w for call in re.findall(r"\b(?:take|need|word|here|expect)\(((?:\"[a-z]+\"(?:, )?)+)\)", source) for w in re.findall("[a-z]+", call)}
        words |= set(re.findall(r'\("word", "([a-z]+)"\)', source)) - {"num"} | set(syntax.ROW_WORDS)       # num 은 토큰의 갈래다
        self.assertGreater(len(words), 30)
        self.assertEqual(sorted(words - set(expr.WORD_USES) - set(expr.NO_WORD)), [])
        page = read(os.path.join(ROOT, "docs", "language", "appendix-b-words.md")).split("\n## 5. ")[0]
        listed = {w for line in page.splitlines() if line.startswith("|") for cell in re.findall("`([^`]*)`", line.split("|")[1]) for w in re.findall(r"(?<![\w.<])[a-z]+(?![\w.>])", cell)}
        self.assertGreater(len(listed), 60)
        self.assertEqual(sorted(listed - set(expr.WORD_USES) - set(expr.NO_WORD) - expr.OTHER_WORDS), [])
        self.assertEqual(sorted(expr.OTHER_WORDS & (set(expr.WORD_USES) | set(expr.NO_WORD))), [])

    def test_the_other_words_of_the_grammar(self):
        """식에 쓰지 않는 문법의 낱말을 부름처럼 적으면 그 이름이 없다고 한다. 부름의 꼴을 권하지 않는다."""
        for word in sorted(expr.OTHER_WORDS - {"yes", "no"}):
            with self.subTest(word):
                told = self.told(f"{word} (tank.n) equals 1")
                self.assertIn(f"{word} 은(는) 식에 쓰는 낱말이 아니고, 그 이름의 정의나 함수도 없음", told)

    def test_a_declared_name_is_still_a_call(self):
        """정의나 함수의 이름이면 부름이 통과하고, 이름 없이 준 인자는 예전의 글이다."""
        for word in ("sum", "count", "larger", "some", "if", "implies", "remainder", "total", "state", "between", "nothing"):
            for how, edits, units in (("define", [declare(f"define {word}(tank) : Count\n  is tank.n")], {}), ("function", [], {word: unit(word)})):
                arg = "tank: tank" if how == "define" else "n: tank.n"
                with self.subTest(word=word, how=how):
                    if how == "define":
                        self.passes(f"{word}({arg}) at least 0", *edits)
                    else:
                        res = self.rule(f"{word}({arg}) at least 0", *edits, **units)
                        self.assertNotIn("expr-syntax", codes(res))
                    self.assertIn(f"{word} 의 인자에 이름이 필요함. '{word}(<매개변수>: <식>)' 꼴로 씀",
                                  self.told(f"{word}({arg.split(': ')[1]}) at least 0", *edits, **units))

    def test_not_and_whenever_do_not_start_a_call(self):
        """이 둘은 조건의 첫머리에서 늘 문법의 낱말이다. 그 이름의 정의는 선언하고 견주는 오른쪽에서 부를 수 있지만 첫머리에서는 부르지 못한다
        (전부터 그렇다. 부록 나 6절)."""
        for word in ("not", "whenever"):
            edit = declare(f"define {word}(tank) : Count\n  is tank.n")
            self.good(self.go(edit), word)
            self.told(f"{word}(tank: tank) at least 0", edit)
            self.passes(f"tank.n equals {word}(tank: tank)", edit)

    def test_a_bound_name_is_a_name(self):
        """문법의 낱말을 변수로 쓴 글은 전처럼 읽는다."""
        for word in ("sum", "count", "larger"):
            self.passes(f"for every {word} in tanks: {word}.n at least 0")

    def test_a_word_used_as_a_value_is_not_blamed(self):
        """문법의 낱말과 이름이 같은 열거의 값과 함수의 입력은 이름이다. 그 뒤가 어긋나면 어긋난 곳을 말한다."""
        sizes = (W, "  size  : one of Small, Large\n  lit", "  size  : one of Small, Large, larger, some\n  lit")
        for word in ("larger", "some"):
            for text, want in ((f"tank.size equals {word} and {A}", "괄호가 필요함"), (f"whenever tank.size equals {word} tank.n at least 0", "':' 가 필요함")):
                with self.subTest(text):
                    told = self.told(text, sizes)
                    self.assertIn(want, told)
                    self.assertNotIn("꼴로 씀", told)
            self.passes(f"(tank.size equals {word}) exactly when (tank.size equals {word})", sizes)
        pick = unit("Pick", "when n equals larger n equals 0: 1\n  when not (n equals larger): 2", "n: Count, larger: Count")
        self.assertIn("':' 가 필요함", self.one(self.go(target="pick.goethe", pick=pick)))

    def test_an_unknown_name_is_as_before(self):
        self.assertIn("ghost 의 인자에 이름이 필요함. 'ghost(<매개변수>: <식>)' 꼴로 씀", self.told("ghost(tank.n) at least 0"))


class SmallTest(Case):
    """작은 것 넷."""

    def test_or_without_either(self):
        for text in ("{} or {}", "{} or {} or (tank.n equals 1)", "whenever (tank.n at least 0): {} or {}", "tank.n at least 0 or tank.n at most 9"):
            with self.subTest(text):
                self.assertIn("either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀", self.told(text.format(A, B)))
        self.passes(f"either {A} or {B}")

    def test_the_whole_one_of_of_an_input(self):
        for head, shown in (("k: one of X, Y", "one of X, Y"), ("k: one of X, Y, Z, n: Count", "one of X, Y, Z"), ("n: Count, k: one of X, Y", "one of X, Y")):
            with self.subTest(head):
                told = self.one(self.go(target="pick.goethe", pick=unit("Pick", "1", head)), "function-form")
                self.assertRegex(told, rf"{shown}(?!,? ?[A-Z])")
        told = self.one(self.go(target="pick.goethe", pick=unit("Pick", "X", result="one of X, Y, Z")), "function-form")
        self.assertIn("one of X, Y, Z", told)

    def test_none_is_not_a_value(self):
        for gives in ("none", "when n equals 0: none\n  when not (n equals 0): n"):
            with self.subTest(gives):
                told = self.one(self.go(target="pick.goethe", pick=unit("Pick", gives)), "function-reads")
                self.assertIn("none 은 값이 아닙니다. gives 에는 값을 정하는 식 하나나 'when <조건>: <값>' 갈래를 적고", told)
        refused = unit("Pick", "when n equals 0: refused Empty\n  when not (n equals 0): n").replace(": Count     uses", ": Count, refuses Empty     uses")
        self.good(self.go(target="pick.goethe", pick=refused))        # 글이 시키는 대로 적은 것

    def test_a_since_after_the_where_of_a_sum(self):
        total = "sum of t.n for t in tanks where t.n at most 0"
        told = self.one(self.go((F, DOES, f"tank.n becomes {total} since guard")))
        self.assertIn("since 가 where 의 조건에 붙어 읽힘. 합의 근거이면 '(sum of <식> for <변수> in <모음> where <조건>) since <근거>'", told)
        self.assertNotIn("expr-syntax", codes(self.go((F, DOES, f"tank.n becomes ({total}) since guard"))))


if __name__ == "__main__":
    unittest.main()
