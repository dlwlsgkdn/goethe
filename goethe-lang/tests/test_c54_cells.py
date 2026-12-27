# -*- coding: utf-8 -*-
"""2단계의 다. 생애 주기 한 칸과 reactions 표의 여러 갈래(C-54 다, 제안 문서 17.3 의 다).

  cd goethe-lang
  python3 -m unittest tests.test_c54_cells

- 결정 259: 한 칸(lifecycle 표의 상태와 사건의 짝, reactions 표의 사건)의 조건 행을 구문의 짝으로 맞추라는 정적 규칙
  (guard-pair, "조건 확인 필요")을 없앤다. 정확히 하나가 성립하는지는 탐색이 도달한 값에서 본다(탐색의 guard). 범위가 작으면
  겹침이나 빈틈을 놓칠 수 있다(알려진 한계).
- 결정 263: 조건 행들과 근거가 있는 'impossible since <근거>' 행 하나를 한 칸에 둘 수 있다. 가장 좁은 꼴로 읽는다. impossible
  행은 "조건 행이 하나도 성립하지 않음"을 덮고, 그 값에 사건이 오면 impossible-reached 다. impossible 행이 조건 없는
  행(any)과 함께 있거나 조건 행이 ignored, handled by, 둘째 impossible 행과 섞인 칸은 지금처럼 겹침(overlap)이다.
- audit 의 겹침·빈틈: G 와 not G, 결정 199의 두 짝은 그대로 '구문으로(…)'이고, 그 밖의 여러 갈래는 '탐색으로(도달한 값에서
  정확히 한 갈래가 성립)'이다. --json 의 branches 에는 by: explored 를 더한다(판은 올리지 않는다).
- construct-place 의 공통 글은 쓸 수 있는 자리를 모두 적는다(PR #199 의 남은 질문 6, 결정 288).

출력째로 지키는 것은 적합성 사례 c54-cell-*, c54-event-*, c54-example-vend, c43-example-dispenser 이다. 고정 자료는
tests/fixtures/c54/cells/ 에, 예시는 docs/proposals/goethe-2-examples/vend/ 와 dispenser/ 에 있다.
"""
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes

from goethe_lang import core, registry  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
EXAMPLES = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples")
CELLS = os.path.join(conformance.HERE, os.pardir, "fixtures", "c54", "cells")
BOX = os.path.join(conformance.HERE, os.pardir, "fixtures", "c50", "box")


def kiosk(test, name):
    """lifecycle 표의 고정 자료 하나와 어휘 Kiosk, 범위 kiosk 의 사본."""
    return Copy(test, ("kiosk.goethe", "kiosk.world", name), CELLS)


def stand(test, name):
    """reactions 표의 고정 자료 하나와 어휘 Stand, 범위 stand 의 사본."""
    return Copy(test, ("stand.goethe", "stand.world", name), CELLS)


def run(test, name):
    c = kiosk(test, name) if name.startswith("life_") else stand(test, name)
    world = "kiosk.world" if name.startswith("life_") else "stand.world"
    return c, c.check(name, "--world", world)


def passes(test, res):
    test.assertEqual(codes(res), [], res["diagnostics"])
    test.assertEqual(res["exit"], 0)


class ManyBranchesTest(unittest.TestCase):
    """결정 259: 구문의 짝이 아닌 여러 갈래도 도달한 값에서 정확히 하나가 성립하면 통과한다."""

    def test_many_branches_pass(self):
        for name in ("life_less_equals", "life_three", "life_swapped", "life_enum",
                     "react_less_equals", "react_three", "react_swapped", "react_enum"):
            with self.subTest(name=name):
                passes(self, run(self, name + ".goethe")[1])

    def test_guard_pair_is_gone(self):
        self.assertNotIn("guard-pair", registry.ENTRIES)
        for name in ("life_overlap", "life_gap", "react_overlap", "react_gap"):
            with self.subTest(name=name):
                self.assertNotIn("guard-pair", codes(run(self, name + ".goethe")[1]))

    def test_overlap_and_gap_are_found_by_exploring(self):
        for name, n in (("life_overlap", 2), ("life_gap", 0), ("react_overlap", 2), ("react_gap", 0)):
            with self.subTest(name=name):
                res = run(self, name + ".goethe")[1]
                guard = [d for d in res["diagnostics"] if d["code"] == "guard"]
                self.assertEqual(len(guard), 1, res["diagnostics"])
                self.assertIn(f"{n}개가 성립합니다", guard[0]["message"])
                self.assertEqual(res["exit"], 1)

    def test_the_proposal_examples_pass(self):
        """8절의 자판기 전문과 번호표의 2행 equals 3(결정 259). 번호표는 C-54 다가 제안 문서대로 되돌렸다."""
        vend = Copy(self, ("vend.goethe", "sell.goethe", "vend.world"), os.path.join(EXAMPLES, "vend"))
        passes(self, vend.check("sell.goethe", "--world", "vend.world"))
        disp = Copy(self, ("dispenser.goethe", "issue_ticket.goethe", "dispenser.world"),
                    os.path.join(EXAMPLES, "dispenser"))
        with open(disp.path("issue_ticket.goethe"), encoding="utf-8") as fh:
            self.assertIn("dispenser.upcoming equals 3", fh.read())
        passes(self, disp.check("issue_ticket.goethe", "--world", "dispenser.world"))

    def test_the_known_limit_is_the_scope(self):
        """범위가 작으면 빈틈을 놓친다(결정 259 의 알려진 한계). Large 의 갈래를 지우면 Large 가 빈다. 범위가 받은 값 Size 를
        Small, Medium 으로 좁히면 탐색이 Large 에 닿지 않아 통과하고, 좁히지 않으면 탐색의 guard 로 드러난다."""
        c = kiosk(self, "life_enum.goethe").edit(
            "life_enum.goethe", "  | 4 | Running | Pick  | size equals Large  | Closed  | nothing | Served(size: size) |\n", "")
        res = c.check("life_enum.goethe", "--world", "kiosk.world")
        self.assertIn("guard", codes(res), res["diagnostics"])
        c.append("kiosk.world", "  values Size: Small, Medium\n")
        passes(self, c.check("life_enum.goethe", "--world", "kiosk.world"))


class ImpossibleRowTest(unittest.TestCase):
    """결정 263: 조건 행과 impossible since <근거> 행 하나."""

    def test_condition_rows_with_an_impossible_row_pass(self):
        for name in ("life_impossible", "react_impossible"):
            with self.subTest(name=name):
                passes(self, run(self, name + ".goethe")[1])

    def test_reaching_the_impossible_row_fails(self):
        for name, row in (("life_impossible_reached", "3"), ("react_impossible_reached", "2")):
            with self.subTest(name=name):
                res = run(self, name + ".goethe")[1]
                self.assertEqual(codes(res), ["impossible-reached"], res["diagnostics"])
                hit = [d for d in res["diagnostics"] if d["code"] == "impossible-reached"][0]
                self.assertEqual(hit["location"]["row"], row)

    def test_other_ends_stay_overlap(self):
        """가장 좁은 꼴: 조건 없는 행(any)과 impossible, 조건 행과 ignored 는 짝이 아니다. 고치기 전과 같다."""
        for name in ("life_impossible_any", "life_ignored_mixed"):
            with self.subTest(name=name):
                self.assertIn("overlap", codes(run(self, name + ".goethe")[1]))

    def test_two_impossible_rows_stay_overlap(self):
        c = kiosk(self, "life_impossible.goethe").edit(
            "life_impossible.goethe", "  | 4 | Running | Start | ignored |\n",
            "  | 4 | Running | Start | ignored |\n  | 6 | Running | Take | impossible since A1 |\n")
        self.assertIn("overlap", codes(c.check("life_impossible.goethe", "--world", "kiosk.world")))

    def test_handled_row_stays_overlap(self):
        c = kiosk(self, "life_impossible.goethe").edit(
            "life_impossible.goethe", "| 3 | Running | Take | impossible since A1 |", "| 3 | Running | Take | handled by Other |")
        self.assertIn("overlap", codes(c.check("life_impossible.goethe", "--world", "kiosk.world")))

    def test_the_pair_in_the_core(self):
        """core.impossible_pair 는 조건 행(하나 이상)과 impossible 행 하나일 때만 그 impossible 행을 돌려준다."""
        g = core.Cond(("Running",), ("Take",), ("cmp",), "kiosk.upcoming less than 3")
        any_ = core.Cond(("Running",), ("Take",), None, None)
        t = core.Transition("2", "transition", g, (), (), "Running", 1)
        free = core.Transition("2", "transition", any_, (), (), "Running", 1)
        imp = core.End("3", "impossible", any_, "A1", None, 1)
        imp2 = core.End("6", "impossible", any_, "A1", None, 1)
        ign = core.Transition("3", "ignored", any_, (), (), None, 1)
        self.assertIs(core.impossible_pair([t, imp]), imp)
        self.assertIs(core.impossible_pair([imp, t, t]), imp)
        self.assertIsNone(core.impossible_pair([free, imp]))
        self.assertIsNone(core.impossible_pair([t, imp, imp2]))
        self.assertIsNone(core.impossible_pair([t, ign]))
        self.assertIsNone(core.impossible_pair([imp]))
        self.assertIsNone(core.impossible_pair([t]))


class PairedCellTest(unittest.TestCase):
    """결정 263 의 짝인 칸에서 조건이 둘 이상 성립하는 값, 값이 정해지지 않는 걸음의 자리, 포화의 알림(C-54 다의 독립 검토가
    시험이 없다고 찾은 것)."""

    ROW2 = ("  | 2 | Running | Take  | kiosk.upcoming less than 3 | Running | kiosk.upcoming increases by 1 since guard "
            "| Issued(number: kiosk.upcoming) |\n")
    PUSH = ("feature PushBox                               uses Box  grammar: 2\nunapproved\n\nassumes\n"
            "  A1  opaque: the box never miscounts\n      requires monitored\n\nobserves\n  received : Push\n"
            "  emitted  : Pushed\n  state    : none\n\nreactions Box\n"
            "  | # | on   | when                               | does    | emits              |\n"
            "  | 1 | Push | (count of Pushed(box)) equals 3    | nothing | Pushed(), Pushed() |\n"
            "  | 2 | Push | (count of Pushed(box)) less than 4 | nothing | Pushed(), Pushed() |\n"
            "  | 3 | Push | impossible since A1 |\n  requires checked\n\n"
            "always\n  none\n\nwithin\n  none\n\ndelegated\n  none\n\noutside\n  none\n")

    def test_two_conditions_holding_is_guard(self):
        """짝인 칸에서도 조건이 둘 성립하면 탐색의 guard 이고, 겹침이나 impossible 행에 닿음이 아니다."""
        c = kiosk(self, "life_impossible.goethe").edit(
            "life_impossible.goethe", self.ROW2,
            self.ROW2 + "  | 6 | Running | Take  | kiosk.upcoming at least 2  | Running | kiosk.upcoming becomes 1 "
                        "| Issued(number: kiosk.upcoming) |\n")
        res = c.check("life_impossible.goethe", "--world", "kiosk.world")
        self.assertNotIn("overlap", codes(res))
        self.assertNotIn("impossible-reached", codes(res))
        self.assertEqual([d["params"]["n"] for d in res["diagnostics"] if d["code"] == "guard"], [2])

    def test_an_undefined_value_names_the_condition_row(self):
        """짝인 칸의 조건 행에서 값이 한계를 벗어나면 그 오류가 조건 행을 가리킨다(impossible 행에는 조건이 없다)."""
        c = kiosk(self, "life_impossible.goethe").edit(
            "life_impossible.goethe", "kiosk.upcoming increases by 1 since guard", "kiosk.upcoming decreases by 1")
        res = c.check("life_impossible.goethe", "--world", "kiosk.world")
        self.assertEqual([d["location"]["row"] for d in res["diagnostics"] if d["code"] == "negative-reached"], ["2"])

    def test_no_saturation_note_when_the_real_step_reaches_the_impossible_row(self):
        """포화된 횟수로는 조건이 둘 성립하고 실제 횟수로는 하나도 성립하지 않아 impossible 행에 닿으면, 그 걸음은 실제로도
        오류이므로 guard 에 포화의 알림을 붙이지 않는다."""
        c = Copy(self, ("box.goethe", "box.world"), BOX).write("push_pair.goethe", self.PUSH)
        res = c.check("push_pair.goethe", "--world", "box.world")
        guard = [d for d in res["diagnostics"] if d["code"] == "guard"]
        self.assertEqual([d["params"]["n"] for d in guard], [2])
        self.assertNotIn("포화된 횟수", guard[0]["message"])


class AuditTest(unittest.TestCase):
    """audit 의 겹침·빈틈과 --json 의 branches."""

    def audit(self, name, *more):
        c, res = run(self, name)
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        return c.run("audit", name, "--world", "kiosk.world", *more)

    def test_many_branches_are_by_exploring(self):
        res = self.audit("life_three.goethe")
        # whole(선언된 전체에서도 겹침과 빈틈이 없음)은 2단계의 바가 더했다(결정 317)
        self.assertEqual(res["reliance"]["branches"], [{"rows": ["2", "3", "4"], "by": "explored",
                                                        "whole": {"gap": None, "overlap": None}}])

    def test_impossible_row_is_not_a_branch(self):
        res = self.audit("life_impossible.goethe")
        self.assertEqual(res["reliance"]["branches"], [{"rows": ["2"]}])

    def test_the_syntactic_pairs_keep_their_words(self):
        """G 와 not G, 결정 199의 두 짝은 그대로 '구문으로(…)'이고 by 가 없다(c44-audit-pairs 와 c37-audit-reliance)."""
        c = Copy(self, ("wallet.goethe", "vend.goethe", "small.world"),
                 os.path.join(conformance.HERE, os.pardir, "fixtures", "c44", "pairs"))
        res = c.run("audit", "vend.goethe")
        self.assertEqual([b.get("pair") for b in res["reliance"]["branches"]],
                         [None, "yes-no", "equals-is-not"])
        self.assertFalse(any("by" in b for b in res["reliance"]["branches"]))


class GuideTextTest(unittest.TestCase):
    """진단 안내(registry)의 글."""

    def test_guard_guide_says_reached_values(self):
        self.assertIn("탐색이 도달한 값", registry.lookup("guard").guide.meaning)

    def test_construct_place_lists_every_place(self):
        """PR #199 의 남은 질문 6(결정 288): 공통 글이 쓸 수 있는 자리를 모두 적는다. 결정표의 칸은 between 만 받는다.
        C-59(결정 300): 새 꼴의 표의 when 칸과 함수의 when 갈래도 between 만 받는다."""
        text = registry.lookup("construct-place").text
        for place in ("always 문장", "within 문장의 조건", "examples 의 expect", "함수의 requires",
                      "결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 between A and B inclusive 만"):
            with self.subTest(place=place):
                self.assertIn(place, text)


if __name__ == "__main__":
    unittest.main()
