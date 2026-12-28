# -*- coding: utf-8 -*-
"""평가 반복 4바퀴의 반영(C-44). 프로젝트 세션이 main 28b36b7 에서 한 평가의 발견 가운데 지시에 적힌 것과, 소유자가
2026-12-08에 정한 것(결정 196~201)과 PR #173 의 남은 질문 2의 권고(결정 202).

  cd goethe-lang
  python3 -m unittest tests.test_c44_review_fixes

고친 오류(가)는 고치기 전의 틀린 판정이 맞는 판정이 되는지 본다. 문법과 의미는 다르게 정하지 않았다. 오류 1은 다른
조건 자리와 같은 expr-kind, 오류 2는 나누기의 구간을 반올림의 방향대로 세는 것(받던 진술은 그대로 받음), 오류 3은
questions 가 원본에서 어긋나는 예시를 check 의 충돌로 끝내는 것이다. 소유자가 정한 것(나)은 새 꼴에서만 판정을 바꾼다
(결정 196 열거 값의 이름 yes, no, 199 닫힘 검사의 구문 짝, 200 열거의 담기와 견주기, 202 효과의 양의 없는 이름).
옛 꼴의 판정은 그대로였다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라, 옛 꼴에서 보던 자리는 옛 꼴이 grammar-form
인 것을 본다. 문서 시험(가의 오류 4, 6)은 예시의 README, 제안 문서, 치트북에 더한 문장을 박는다.
출력째로 지키는 것은 적합성 사례 c44-* 이다. 발견의 목록은 docs/reviews/2026-12-08-review-loop-4.md 에 있다.
"""
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, DOCS, ORDER, codes, errors, old_form, one, read

FIX42 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c42", "yesno")
FIX44 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c44")
FIX37 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c37")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
VEND = ("vend.goethe", "wallet.goethe", "small.world")
SEAT = ("book_seat.goethe", "seats.goethe", "seats.world")
I8 = "  I8  for every machine in machines: lit_on(machine: machine) equals yes\n"


def vend(test, folder=FIX42):
    return Copy(test, VEND, folder)


def end_line(folder=FIX42):
    """어휘 wallet.goethe 의 줄 수. 시험이 끝에 "\n<머리>" 를 붙이면 그 머리는 이 수 + 2 째 줄이다."""
    return len(read(os.path.join(folder, "wallet.goethe")).splitlines())


def passes(test, res):
    test.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])


class DefineYesTest(unittest.TestCase):
    """오류 1: 결과 타입이 yes or no 인 새 꼴의 정의의 본문에 맨 yes, no 를 쓰면 받아서, 탐색이 no 도 참으로 평가했다
    (그래서 I8 이 통과). 다른 조건 자리처럼 expr-kind 다. 상수 yes, no 를 조건으로 받을지는 정하지 않았다."""

    def copy(self, body):
        return (vend(self).append("wallet.goethe", f"\ndefine on2(machine) : yes or no\n  is {body}\n")
                .edit("vend.goethe", I8, "  I8  for every machine in machines: on2(machine: machine) equals yes\n"))

    def test_bare_no_and_yes(self):
        """근거를 붙인 값(no since I1)도 그 값으로 본다(독립 검토가 찾은 것)."""
        for body, word in (("no", "no"), ("yes", "yes"), ("no since I1", "no")):
            with self.subTest(body=body):
                d = one(self, self.copy(body).check("vend.goethe"), "expr-kind")
                self.assertIn(f"{word} 은(는) 조건이 아닙니다", d["message"])
                self.assertEqual(d["location"]["line"], end_line() + 2)     # 1단계의 사 전에는 38

    def test_compared_yes_or_no_is_still_a_condition(self):
        passes(self, self.copy("machine.lit equals yes").check("vend.goethe"))

    def test_the_c44_fixture(self):
        c = Copy(self, ("vend.goethe", "wallet.goethe"), os.path.join(FIX44, "define_yes"))
        c.write("small.world", read(os.path.join(FIX42, "small.world")))
        self.assertIn("no 은(는) 조건이 아닙니다", one(self, c.check("vend.goethe"), "expr-kind")["message"])


class DivisionIntervalTest(unittest.TestCase):
    """오류 2: 나누기의 구간이 반올림의 방향을 보지 않고 위 끝을 올림해 5400 / 500 rounded down to 1 을 11 까지로 봤다.
    그래서 Pieces(0~10)에 드는 coins 가 근거 없음이었다. 두 끝을 모두 그 방향대로 센다."""

    def copy(self, pieces=10, direction="down"):
        c = (vend(self).edit("wallet.goethe", "between 0 and 3000 inclusive, step 100", "between 0 and 5400 inclusive, step 100")
             .edit("wallet.goethe", "between 0 and 6 inclusive", f"between 0 and {pieces} inclusive"))
        if direction != "down":
            c.edit("wallet.goethe", "divided by 500 rounded down to 1", f"divided by 500 rounded {direction} to 1")
        return c

    def test_rounded_down_fits(self):
        passes(self, self.copy().check("vend.goethe"))

    def test_the_bounds_still_matter(self):
        """좁혀서 틀리게 받지 않는다. 내림한 10 이 들지 않는 9 와, 올림하면 11 이 되는 up 은 그대로 근거 없음이다."""
        for pieces, direction in ((9, "down"), (10, "up")):
            with self.subTest(pieces=pieces, direction=direction):
                res = self.copy(pieces, direction).check("vend.goethe")
                self.assertEqual(res["exit"], 1)
                self.assertIn("no-basis", codes(res), res["diagnostics"])

    def test_the_other_directions(self):
        """10.8 은 toward zero, half up, half even 으로 11, 11, 11 이 아니라 10, 11, 11 이다. 10 까지면 toward zero 만 든다."""
        for direction, ok in (("toward zero", True), ("half up", False), ("half even", False)):
            with self.subTest(direction=direction):
                res = self.copy(10, direction).check("vend.goethe")
                self.assertEqual(res["exit"], 0 if ok else 1, res["diagnostics"])

    def test_the_lower_end(self):
        """아래 끝도 그 방향대로 센다(독립 검토가 찾은 것). (credit + 100) / 500 은 0.2~6.2 라 up 이면 1~7 로 Pieces(1~7)에
        들고, down 이면 0~6 이라 아래 끝 0 이 들지 않는다. 고치기 전에는 아래 끝을 늘 내림해 up 도 0 부터로 봤다."""
        for direction, ok in (("up", True), ("down", False)):
            with self.subTest(direction=direction):
                c = (vend(self).edit("wallet.goethe", "between 0 and 6 inclusive", "between 1 and 7 inclusive")
                     .edit("wallet.goethe", "is (machine.credit divided by 500 rounded down to 1) as pieces",
                           f"is ((machine.credit + 100) divided by 500 rounded {direction} to 1) as pieces")
                     .edit("vend.goethe", "coins(machine: machine) at most 6", "coins(machine: machine) at most 7"))
                res = c.check("vend.goethe")
                if ok:
                    passes(self, res)
                else:
                    self.assertEqual(res["exit"], 1)
                    self.assertIn("no-basis", codes(res), res["diagnostics"])


class QuestionsConflictTest(unittest.TestCase):
    """오류 3: questions 가 원본 모형에서 어긋나는 예시(m1.credit equals 9999)를 보지 않고 변이를 만들어, 그 예시가
    변이마다 거짓이라 "이미 답함"으로 세었다(질문 0개, 종료 코드 0). 이제 원본에서 예시를 먼저 돌리고, 어긋나면 check 의
    충돌 진단(example-conflict)으로 끝난다(종료 코드 1). check 를 통과하는 진술의 questions 는 그대로다. 1단계의 사부터
    expect 가 읽지 못하는 이름은 읽을 때의 오류(example-expect, 결정 213)라 그 전에 끝난다."""

    def conflict(self, res, eid):
        self.assertEqual((res["exit"], codes(res)), (1, ["example-conflict"]), res["diagnostics"])
        self.assertEqual(errors(res)[0]["location"]["statement"], eid)
        self.assertNotIn("mutants", res)

    def test_new_form(self):
        c = vend(self).append("vend.goethe", "  E2  trace: Insert(m1)\n      expect: m1.credit equals 9999\n")
        self.conflict(c.run("questions", "vend.goethe"), "E2")
        self.assertEqual(codes(c.check("vend.goethe")), ["example-conflict"])
        # 1단계의 사(결정 213): 없는 인스턴스(m9)를 읽는 예시는 이제 충돌이 아니라 읽을 때의 오류다. questions 도 check 처럼
        # 변이를 만들기 전에 끝난다
        c = vend(self).append("vend.goethe", "  E2  trace: Insert(m1)\n      expect: coins(machine: m9) equals 0\n")
        for command in ("questions", "check"):
            with self.subTest(command=command):
                res = c.run(command, "vend.goethe")
                self.assertEqual((res["exit"], codes(res)), (2, ["example-expect"]), res["diagnostics"])
                self.assertEqual(errors(res)[0]["location"]["statement"], "E2")
                self.assertNotIn("mutants", res)

    def test_old_form(self):
        c = Copy(self, ORDER).append("place_order.goethe", "  E9  trace: Submit(o1)\n      expect: o1.state equals Paid\n")
        self.conflict(c.run("questions", "place_order.goethe"), "E9")

    def test_passing_statements_are_as_before(self):
        for c, name in ((vend(self), "vend.goethe"), (Copy(self, ORDER), "place_order.goethe")):
            with self.subTest(name=name):
                res = c.run("questions", name)
                self.assertEqual(res["exit"], 0, res["diagnostics"])
                self.assertGreater(res["mutants"], 0)


class EnumYesNoTest(unittest.TestCase):
    """결정 196(D-31): 새 꼴에서 열거 값의 이름 yes, no 는 어휘의 오류다. 이름 붙은 열거 타입과 정의의 결과 타입은
    vocab-head, one of 를 바로 적은 필드는 vocab-line 이다. 옛 꼴은 그대로다."""

    def test_three_places(self):
        c = Copy(self, ("wallet.goethe", "small.world"), os.path.join(FIX44, "enum_yesno"))
        c.write("vend.goethe", read(os.path.join(FIX42, "vend.goethe")))
        res = c.check("vend.goethe")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([(d["code"], d["location"]["line"]) for d in errors(res)],
                         [("vocab-head", 11), ("vocab-line", 19), ("vocab-head", 44)])   # 사 전에는 42
        for d in errors(res):
            self.assertIn("예·아니오 값의 이름이라 다른 이름을 씁니다(결정 196)", d["message"])

    def test_other_names_are_as_before(self):
        """Yes, No 처럼 다른 이름은 받는다."""
        c = vend(self).edit("wallet.goethe", "entity Machine\n", "type Answer is one of Yes, No\n\nentity Machine\n")
        passes(self, c.check("vend.goethe"))

    def test_old_form_is_not_read(self):
        """옛 꼴은 열거 값 yes 를 받았다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라 어휘의 줄까지 읽지 않는다."""
        c = old_form(Copy(self, ORDER)).edit("commerce.goethe", "  state : one of Active, Frozen, Ordered\n",
                                             "  state : one of Active, Frozen, Ordered, yes\n")
        one(self, c.check("place_order.goethe"), "grammar-form")


class GuardPairsTest(unittest.TestCase):
    """결정 199(평가 반복 3바퀴의 설계 변경 3-3): 새 꼴의 닫힘 검사는 'X equals yes' 와 'X equals no', 'A equals V' 와
    'A is not V' 를 짝으로 본다. 짝의 양쪽은 글자 그대로 같은 식이다(가장 좁은 꼴). 옛 꼴은 그대로다.
    C-54 다(결정 259)부터 짝이 아닌 조건도 닫힘 검사가 거절하지 않고(guard-pair 가 없어짐) 탐색이 도달한 값에서 정확히 하나가
    성립하는지 본다. 짝의 뜻은 audit 의 겹침·빈틈 글에 남는다(c44-audit-pairs)."""

    def pairs(self):
        return Copy(self, VEND, os.path.join(FIX44, "pairs"))

    def test_the_two_pairs(self):
        passes(self, self.pairs().check("vend.goethe"))

    def test_other_conditions_are_judged_by_exploring(self):
        """짝이 아닌 조건(고치기 전에는 모두 guard-pair)은 탐색이 판정한다. 같은 조건 둘과 다른 값의 is not 은 도달한 값에서
        겹쳐 탐색의 guard 이고, 쪽을 바꾼 'Cash equals …' 과 'Cash is not …' 은 도달한 값마다 정확히 하나가 성립해 통과한다."""
        for old, new, ok in (("machine.lit equals no ", "machine.lit equals yes", False),
                             ("machine.mode is not Cash", "machine.mode is not Card", False),
                             ("machine.mode is not Cash", "Cash is not machine.mode", True),
                             ("machine.mode equals Cash ", "Cash equals machine.mode", True)):
            with self.subTest(new=new):
                res = self.pairs().edit("vend.goethe", old, new).check("vend.goethe")
                self.assertNotIn("guard-pair", codes(res))
                if ok:
                    passes(self, res)
                else:
                    self.assertIn("guard", codes(res), res["diagnostics"])

    def test_a_row_without_a_condition_is_not_a_pair(self):
        """조건이 없는 행(any)을 조건 행과 한 칸에 두어도 내부 오류 없이 탐색의 guard 다(독립 검토가 찾은 것. C-54 다 전에는
        guard-pair)."""
        row1 = "| (order.picked + (sum of line.quantity for line in order.lines)) at most 9       |"
        row2 = "| not ((order.picked + (sum of line.quantity for line in order.lines)) at most 9) |"
        for rows in ((row2,), (row1, row2)):
            with self.subTest(rows=len(rows)):
                c = Copy(self, ("pick_table.goethe", "pantry.goethe", "pantry.world"), FIX37)
                for row in rows:
                    c.edit("pick_table.goethe", row, "| any |")
                res = c.check("pick_table.goethe", "--world", "pantry.world")
                self.assertIn("guard", codes(res), res["diagnostics"])
                self.assertNotIn("guard-pair", codes(res))
                self.assertNotIn("internal-error", codes(res))

    def test_a_call_on_the_right_is_not_a_pair(self):
        """오른쪽이 정의의 호출인 두 equals 도 내부 오류가 없고, audit 도 죽지 않는다(호출의 노드는 모음에 넣지 못한다. 두 번째
        독립 검토의 고침을 검증하며 찾은 것). C-54 다 전에는 guard-pair 였고, 지금은 탐색이 판정한다(top_credit 은 Idle 에서
        늘 0 인 credit 과 같지 않아 공허함만, half_credit 은 겹쳐 guard)."""
        for right, code in (("top_credit", "vacuous"), ("half_credit(machine: machine)", "guard")):
            with self.subTest(right=right):
                c = (self.pairs().append("wallet.goethe", "\ndefine top_credit : Won\n  is 3000\n")
                     .edit("vend.goethe", "| machine.mode equals Cash                  |", f"| machine.credit equals {right} |")
                     .edit("vend.goethe", "| machine.mode is not Cash                  |", "| machine.credit equals 0 |"))
                res = c.check("vend.goethe")
                self.assertIn(code, codes(res), res["diagnostics"])
                self.assertNotIn("guard-pair", codes(res))
                self.assertNotIn("internal-error", codes(res))
                self.assertNotIn("internal-error", codes(c.run("audit", "vend.goethe")))

    def test_old_form_is_not_read(self):
        """옛 꼴은 그 짝을 guard-pair 로 보았다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라 표까지 읽지 않는다."""
        c = old_form(Copy(self, ORDER)).edit(
            "place_order.goethe",
            "| all_lines_fit(order: order) equals yes      |", "| order.state equals yes                      |").edit(
            "place_order.goethe",
            "| all_lines_fit(order: order) equals no       |", "| order.state equals no                       |")
        one(self, c.check("place_order.goethe"), "grammar-form")


class EnumSubsetTest(unittest.TestCase):
    """결정 200(평가 반복 4바퀴의 설계 변경 4-1): 값의 모임이 다른 쪽에 드는 열거는 담고(becomes, 내보내는 값) 견준다
    (equals, is not). 견주기는 겹치지 않는 열거끼리만 오류다. 좌석 예약의 customer(Customer: Alice, Bob)와 holder(Holder:
    Nobody, Alice, Bob)."""

    def seat(self):
        return Copy(self, SEAT, os.path.join(FIX44, "seat"))

    def check(self, c):
        return c.check("book_seat.goethe", "--world", "seats.world")

    def test_store_and_compare(self):
        passes(self, self.check(self.seat()))

    def test_an_emitted_value_fits(self):
        """내보내는 사건의 값에도 담는다. Customer 타입의 customer 를 Holder 타입의 값 who 에 싣는다."""
        c = (self.seat().edit("seats.goethe", "event Refused(seat, by: Customer)\n",
                              "event Refused(seat, by: Customer)\nevent Noted(seat, who: Holder)\n")
             .edit("book_seat.goethe", "  emitted  : Booked, Freed, Refused\n", "  emitted  : Booked, Freed, Refused, Noted\n")
             .edit("book_seat.goethe", "| Refused(by: customer) |\n  | 3 |", "| Refused(by: customer), Noted(who: customer) |\n  | 3 |"))
        passes(self, self.check(c))

    def test_the_bigger_set_does_not_fit_the_smaller(self):
        """holder 에는 Nobody 가 있어 Customer 타입의 값에 담지 못한다."""
        c = self.seat().edit("book_seat.goethe", "| Refused(by: customer) |\n  | 3 |", "| Refused(by: seat.holder) |\n  | 3 |")
        d = one(self, self.check(c), "expr-kind")
        self.assertIn("seat.holder 은(는) 사건 Refused 의 값 by(Customer)이 될 수 없습니다", d["message"])

    def test_disjoint_enums_are_still_an_error(self):
        c = (self.seat().edit("seats.goethe", "type Holder   is one of Nobody, Alice, Bob\n",
                              "type Holder   is one of Nobody, Alice, Bob\ntype Shade    is one of Dark, Lit\n")
             .edit("seats.goethe", "  holder : Holder (changes)\n", "  holder : Holder (changes)\n  shade  : Shade\n")
             .edit("seats.world", "holder Nobody", "holder Nobody, shade Dark")
             .edit("book_seat.goethe", "  I2  ", "  I3  for every seat in seats: seat.shade is not seat.holder\n"
                                               "      requires checked\n  I2  "))
        d = one(self, self.check(c), "expr-kind")
        self.assertIn("겹치는 값이 없는 열거라 견줄 수 없습니다", d["message"])

    def test_partly_overlapping_enums_compare(self):
        """결정 200의 4: 3의 "겹치지 않는 열거끼리는 오류"를 글 그대로 읽어, 일부만 겹치는 열거도 견준다(1의 "포함되면"으로 읽는
        더 좁은 꼴이 아님). 소유자가 2026-12-09 에 이대로 정했다(결정 204. 그 PR 의 남은 질문 2의 (가))."""
        c = (self.seat().edit("seats.goethe", "type Holder   is one of Nobody, Alice, Bob\n",
                              "type Holder   is one of Nobody, Alice, Bob\ntype Guest    is one of Alice, Carol\n")
             .edit("seats.goethe", "  holder : Holder (changes)\n", "  holder : Holder (changes)\n  guest  : Guest\n")
             .edit("seats.world", "holder Nobody", "holder Nobody, guest Carol")
             .edit("book_seat.goethe", "  I2  ", "  I3  for every seat in seats: whenever seat.state equals Free: "
                                               "seat.guest is not seat.holder\n      requires checked\n  I2  "))
        passes(self, self.check(c))


class EffectNamesTest(unittest.TestCase):
    """결정 202(PR #173 의 남은 질문 2의 권고): 새 꼴의 어휘의 효과의 양에 쓴 없는 이름은 읽을 때 unknown-name 이다.
    예전에는 탐색이 그 효과를 셀 때에야 걸렸고, 기능이 내보내지 않는 사건의 효과는 말없이 지나갔다.
    1단계의 사부터 기능이 내보내는 사건은 그 기능의 대상 자신의 필드에 효과를 주지 못하므로(effect-target own. 그 갱신은
    행의 does), 자판기의 CreditAdded 의 효과에서 보던 것은 다른 엔티티에 주는 효과(pantry 의 Reserved)와 내보내지 않는
    사건(Spare)의 효과에서 본다. 효과의 대상은 새 꼴의 꼴(machine.credit)이다."""

    def spare(self, amount):
        return vend(self).append("wallet.goethe", f"\nevent Spare(machine)\n  effect: machine.credit increases by {amount}\n")

    def test_an_unused_event(self):
        d = one(self, self.spare("bogus").check("vend.goethe"), "unknown-name")
        self.assertEqual((d["location"]["line"], d["params"]["name"]), (end_line() + 3, "bogus"))   # 사 전에는 39

    def test_a_used_event_fails_when_read(self):
        """기능(pick_table)이 내보내는 Reserved 의 효과(다른 엔티티 Stock 에 줌)의 양에 쓴 없는 이름."""
        effect = "  effect: stock of line.sku reserved increases by line.quantity\n"
        c = Copy(self, ("pick_table.goethe", "pantry.goethe", "pantry.world"), FIX37)
        c.edit("pantry.goethe", effect, effect.replace("line.quantity", "bogus"))
        res = c.check("pick_table.goethe", "--world", "pantry.world")
        d = one(self, res, "unknown-name")
        self.assertEqual((d["location"]["line"], d["params"]["name"]),
                         (read(c.path("pantry.goethe")).splitlines().index(effect.replace("line.quantity", "bogus")[:-1]) + 1,
                          "bogus"))
        # 읽을 때 걸려 닫힘 검사에 닿지 않는다(고치기 전에는 닫힘 검사를 지나 탐색이 셀 때 걸렸다)
        self.assertNotIn("closure", res)
        self.assertNotIn("exploration", res)

    def test_names_the_effect_may_use(self):
        """사건의 인자, 범위의 인스턴스, 식 안에서 묶은 변수는 받는다(고치기 전과 같음)."""
        for amount in ("m1.price - m1.price + 500", "machine.price - machine.price + 500",
                       "(sum of 500 for m in machines) - 500 + 500"):
            with self.subTest(amount=amount):
                passes(self, self.spare(amount).check("vend.goethe"))

    def test_old_form_is_not_read(self):
        """옛 꼴은 탐색이 셀 때에야 걸리고 내보내지 않는 사건의 효과는 지나갔다(결정 140). 1단계의 사부터 옛 꼴은
        grammar-form 이라 어휘의 효과까지 읽지 않는다."""
        c = old_form(Copy(self, ORDER)).edit("commerce.goethe", "event Alert(refund)\n",
                                             "event Alert(refund)\nevent Spare(order, line)\n"
                                             "  effect: stock of line.sku reserved increases by bogus\n")
        one(self, c.check("place_order.goethe"), "grammar-form")

    def test_a_six_column_row_is_a_row_error(self):
        """6칸 행이 'X per line' 으로 내보내면 탐색이 목록의 원소를 이름 line 으로 묶어, 그 표의 효과의 양에 쓴 line 을
        받았다. 1단계의 사부터 6칸 행은 row-form(six) 오류라 그 묶음까지 가지 않는다. 고정 자료 per_line/pick6.goethe 는
        일부러 6칸 행으로 둔다. C-58(14-2 의 답, 결정 293)부터 그 표의 옛 머리 행(| # | in | on | when | next | emits |)도
        row-form(head-row)이라 오류가 하나 앞에 더 붙는다."""
        c = Copy(self, ("pantry.goethe", "pantry.world"), FIX37)
        c.write("pick6.goethe", read(os.path.join(FIX44, "per_line", "pick6.goethe")))
        c.append("pantry.goethe", "\nevent Held(order)\n  effect: stock of line.sku reserved increases by line.quantity\n")
        res = c.check("pick6.goethe", "--world", "pantry.world")
        self.assertEqual(codes(res), ["row-form", "row-form", "row-form"], res["diagnostics"])
        head, *rows = errors(res)
        self.assertIn("머리 행 '| # | in | on | when | next | emits |' 이(가) 정해진 머리 행", head["message"])
        self.assertTrue(all("6칸 행은 옛 꼴의 행입니다" in d["message"] for d in rows))
        self.assertNotIn("exploration", res)

    def test_line_only_as_an_argument(self):
        """효과의 양에 쓴 line 은 그 사건의 인자 이름일 때만 받는다(Reserved(order, line)). 인자가 아니면 내보내든
        내보내지 않든 읽을 때 unknown-name 이다(고치기 전에는 per line 없이 내보내면 탐색이 셀 때 걸리고, 내보내지 않으면
        말없이 지나갔다). 내보내지 않는 사건에서 대상의 필드를 읽는 이름(line.price)은 대상의 인스턴스의 이름일 수 있어 받는다(결정 422)."""
        c = Copy(self, ("pick_table.goethe", "pantry.goethe", "pantry.world"), FIX37)
        c.append("pantry.goethe", "\nevent Held(order)\n  effect: stock of line.sku reserved increases by line.quantity\n")
        res = c.check("pick_table.goethe", "--world", "pantry.world")
        self.assertEqual(one(self, res, "unknown-name")["params"]["name"], "line")
        self.assertNotIn("closure", res)
        self.assertEqual(one(self, self.spare("line.quantity").check("vend.goethe"), "unknown-name")["params"]["name"], "line")


class DocsTest(unittest.TestCase):
    """오류 4와 6의 글. 카운터는 lifecycle 표의 시험 자료를 옮긴 것이고 상태 없는 기능의 본보기는 dispenser/ 다(README,
    제안 문서 13절과 17.2). 치트북은 `grammar: 2`를 적는 꼴만 다루고(3행. PG-21 전에는 옛 꼴만 다뤘다), 어휘 문법 제안은 대체되었다(7행)."""

    def test_counter_note(self):
        proposal = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))
        readme = read(os.path.join(EXAMPLES, "README.md"))
        for text in (readme, proposal.split("## 13.", 1)[1].split("## 14.", 1)[0],
                     proposal.split("### 17.2", 1)[1].split("### 17.3", 1)[0]):
            self.assertIn("lifecycle` 표의 시험 자료(`c37-table-counter`)를 옮긴 것", text)
            self.assertIn("상태 없는 기능의 본보기는 `dispenser/`", text)

    def test_cheatsheet_head(self):
        lines = read(os.path.join(DOCS, "cheatsheet.md")).splitlines()
        self.assertIn("첫 줄에 `grammar: 2`를 적는 꼴만 다루고", lines[2])
        self.assertIn("옛 꼴은 검사기가 읽지 못합니다(종료 코드 2)", lines[2])
        self.assertIn("goethe-2-examples/", lines[2])
        self.assertIn("대체되었으므로(결정 129)", lines[6])
        self.assertNotIn("아직 제안 중", lines[6])


if __name__ == "__main__":
    unittest.main()
