# -*- coding: utf-8 -*-
"""2단계의 가. 함수(C-54 가, 제안 문서 6절과 17.3).

  cd goethe-lang
  python3 -m unittest tests.test_c54_function

- 함수 파일(머리줄 'function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2')을
  check 가 읽는다. 갈래 없는 gives 는 조건이 늘 참인 갈래 하나로 펼친다(8절).
- [1/3] 갈래: 범위가 연 값(열거한 값) 가운데 requires 가 성립하는 입력마다 맞는 갈래가 정확히 하나다. 겹침, 빈틈, 공허한
  갈래(발견 19), refuses 와 refused 의 어긋남이 오류다.
- [2/3] 담는 자리와 근거: since 가 없는 값과 함수에 준 인자는 입력의 선언된 전체에서 결과 타입과 입력 타입에 담긴다(결정 133).
  since guard 의 값은 선언된 전체에서 그 갈래의 조건이 성립하는 입력마다 정해진다(결정 111). requires 가 있는 함수는 부르는
  쪽이 since 로 근거를 보인다(함수 안에서는 when 갈래의 값 끝의 since guard 만).
- [3/3] 명제: 거절할 수 있는 함수의 always 는 값을 내는 입력에서만 본다(6절).
- 기능은 같은 폴더에서 같은 어휘를 쓰는 함수를 부른다. 함수는 기능을 부르거나 상태를 읽지 못하고 재귀가 없다. 거절할 수
  있는 함수를 부르는 것은 오류다(발견 20 의 가장 좁은 꼴).

출력째로 지키는 것은 적합성 사례 c54-* 이다. 고정 자료는 tests/fixtures/c54/ 에, 예시는
docs/proposals/goethe-2-examples/basics/ 와 weather/ 에 있다.
"""
import hashlib
import os
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import Copy, codes

from goethe_lang import function  # noqa: E402
from goethe_lang.errors import GoetheError, WDViolation  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
EXAMPLES = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples")
C54 = os.path.join(conformance.HERE, os.pardir, "fixtures", "c54")
BASICS = ("basics.goethe", "basics.world", "add.goethe", "divide.goethe")


def basics(test):
    return Copy(test, BASICS, os.path.join(EXAMPLES, "basics"))


def fixture(test, folder, names):
    return Copy(test, names, os.path.join(C54, folder))


def shapes(test, *names):
    return fixture(test, "branches", ("shapes.goethe", "shapes.world") + names)


def meter(test, *names):
    return fixture(test, "calls", ("meter.goethe", "meter.world") + names)


FN = """{head}     uses Basics  grammar: 2
unapproved

requires
  {requires}
gives
{gives}
always
  {always}
"""


def fn(c, name, head, gives, requires="none", always="none"):
    """사본 c 에 어휘 Basics 를 쓰는 함수 파일 name 을 둔다. gives 는 줄의 목록이다."""
    return c.write(name, FN.format(head=head, requires=requires, always=always,
                                   gives="\n".join("  " + g for g in gives)))


class ExamplesTest(unittest.TestCase):
    """새 예시(덧셈, 나눗셈, 온도 변환)가 check 를 통과한다(17.3 의 가의 완료 조건)."""

    def test_add_divide_fahrenheit_pass(self):
        for folder, f, w in (("basics", "add.goethe", "basics.world"), ("basics", "divide.goethe", "basics.world"),
                             ("weather", "to_fahrenheit.goethe", "weather.world")):
            with self.subTest(f=f):
                here = os.path.join(EXAMPLES, folder)       # 예시 폴더에 장부를 남기지 않게 사본에서 돌린다(C-60)
                c = Copy(self, [n for n in os.listdir(here) if os.path.isfile(os.path.join(here, n))], here)
                res = c.check(f, "--world", w)
                self.assertEqual((res["exit"], codes(res)), (0, []))
                self.assertEqual(res["evidence"]["kind"], "checked")    # 결정 316(C-60). 예전에는 None 이었다

    def test_divide_refuses_and_guards(self):
        res = basics(self).check("divide.goethe", "--world", "basics.world")
        self.assertEqual(res["function"], "Divide")
        b = res["branches"]
        self.assertEqual((b["inputs"], b["required"], b["branches"], b["refused"]), (64, 64, 2, 8))
        since = [c for c in res["places"]["checked"] if c["how"] == "since"]
        self.assertEqual(len(since), 1)
        # 선언된 전체: a 는 201 가지, b 는 0 이 아닌 200 가지
        self.assertEqual(since[0]["inputs"], 201 * 200)

    def test_bare_gives_is_one_branch(self):
        c = basics(self)
        f = function.read(c.path("add.goethe"))
        self.assertEqual(len(f.branches), 1)
        self.assertIsNone(f.branches[0]["cond"])
        self.assertEqual(f.branch_name(f.branches[0]), "gives")


class CallTest(unittest.TestCase):
    """기능이나 다른 함수가 부르는 값(Function.call)."""

    def setUp(self):
        c = basics(self)
        self.divide, _ = function.load(c.path("divide.goethe"), c.path("basics.world"))

    def test_value_and_rounding(self):
        self.assertEqual(self.divide.call([7, 2]), 3)
        self.assertEqual(self.divide.call([-7, 2]), -3)     # rounded toward zero

    def test_refused_is_not_a_value(self):
        with self.assertRaises(WDViolation) as e:
            self.divide.call([7, 0])
        self.assertIn("refused DivisionByZero", str(e.exception))

    def test_argument_outside_the_input_type(self):
        with self.assertRaises(WDViolation) as e:
            self.divide.call([101, 1])
        self.assertIn("입력 a", str(e.exception))

    def test_requires_false(self):
        c = shapes(self, "halve_req.goethe")
        f, _ = function.load(c.path("halve_req.goethe"), c.path("shapes.world"))
        self.assertEqual(f.call([4]), 2)
        with self.assertRaises(WDViolation) as e:
            f.call([3])
        self.assertIn("requires", str(e.exception))


class BranchesTest(unittest.TestCase):
    def test_codes(self):
        for name, want in (("overlap.goethe", ["function-overlap"]), ("gap.goethe", ["function-gap"]),
                           ("vacuous.goethe", ["function-vacuous"]),
                           ("refused_undeclared.goethe", ["function-refuses"]),
                           ("refuses_unused.goethe", ["function-refuses"]),
                           ("mixed.goethe", ["function-refuses", "function-overlap", "function-gap",
                                             "function-vacuous"])):
            with self.subTest(name=name):
                res = shapes(self, name).check(name, "--world", "shapes.world")
                self.assertEqual((res["exit"], codes(res)), (1, want))

    def test_requires_narrows_the_inputs(self):
        res = shapes(self, "halve_req.goethe").check("halve_req.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], res["branches"]["inputs"], res["branches"]["required"]), (0, 5, 2))

    def test_too_many_inputs(self):
        with mock.patch.object(function, "ENUMERATED_MAX", 10):
            res = basics(self).check("add.goethe", "--world", "basics.world")
        self.assertEqual(codes(res), ["function-values"])
        self.assertEqual(res["exit"], 2)


class PlacesTest(unittest.TestCase):
    def test_no_basis_without_since(self):
        res = shapes(self, "twice.goethe").check("twice.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["no-basis"]))

    def test_since_guard_over_the_declared_whole(self):
        for name in ("dec.goethe", "inv.goethe"):
            with self.subTest(name=name):
                res = shapes(self, name).check(name, "--world", "shapes.world")
                self.assertIn("function-negative", codes(res))

    def test_requires_needs_since_in_a_function(self):
        c = meter(self, "halve.goethe").write("use.goethe", """function Use(n: Small) : Small     uses Meter  grammar: 2
unapproved

requires
  none
gives
  when (remainder of n by 2) equals 0: Halve(n: n)
  when (remainder of n by 2) is not 0: 0
always
  none
""")
        res = c.check("use.goethe", "--world", "meter.world")
        self.assertEqual(codes(res), ["requires-since"])
        c.edit("use.goethe", "Halve(n: n)", "Halve(n: n) since guard")
        self.assertEqual(c.check("use.goethe", "--world", "meter.world")["exit"], 0)

    def test_nested_argument_outside_the_input_type(self):
        """함수에 준 인자도 담는 자리다(결정 133, 8절의 판정). since 가 없으면 입력의 선언된 전체에서 입력 타입에 담겨야
        하고, 그렇지 않은 갈래의 값은 통과로 적지 않는다(독립 검토)."""
        c = meter(self, "scale.goethe").write("over.goethe", """function Over(n: Small) : Tens     uses Meter  grammar: 2
unapproved

requires
  none
gives
  Scale(n: 9 - n)
always
  none
""")
        res = c.check("over.goethe", "--world", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        c.edit("over.goethe", "9 - n", "n + 1")
        res = c.check("over.goethe", "--world", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["no-basis"]))
        self.assertIn("함수 Scale 의 입력 n 에 준 값이 Small 의 한계 0~9 를 넘을 수 있는데 since 근거가 없습니다(식의 범위 "
                      "1~10)", res["places"]["problems"][0]["message"])
        self.assertEqual(res["places"]["checked"], [])


class AlwaysTest(unittest.TestCase):
    def test_refusing_function_checks_value_inputs_only(self):
        """Half 의 I1 '(remainder of n by 2) equals 0' 은 거절하는 입력(홀수)에서는 거짓이다. 값을 내는 입력에서만 본다."""
        res = shapes(self, "half.goethe").check("half.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))
        self.assertEqual((res["branches"]["refused"], res["always"]["inputs"]), (3, 2))

    def test_false_statement(self):
        res = shapes(self, "half_broken.goethe").check("half_broken.goethe", "--world", "shapes.world")
        self.assertEqual(codes(res), ["function-always"])
        self.assertEqual(res["always"]["problems"][0]["who"], "I1")

    def test_yes_or_no_result(self):
        res = shapes(self, "is_big.goethe").check("is_big.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], res["always"]["inputs"]), (0, 5))


class FormTest(unittest.TestCase):
    def test_reading_errors(self):
        for name, said in (("bad_header.goethe", "머리줄은"), ("untyped.goethe", "타입이 없습니다"),
                           ("no_mark.goethe", "grammar: 2 가 없습니다"), ("mixed_gives.goethe", "섞어 적었습니다"),
                           ("missing_always.goethe", "절 always"), ("ensures.goethe", "ensures 절")):
            with self.subTest(name=name):
                c = basics(self)        # 고정 자료 form/ 은 예시 폴더의 어휘 Basics 를 쓴다
                with open(os.path.join(C54, "form", name), encoding="utf-8") as fh:
                    c.write(name, fh.read())
                res = c.check(name, "--world", "basics.world")
                self.assertEqual((res["exit"], codes(res)[0]), (2, "function-form"))
                self.assertIn(said, res["errors"][0]["message"])

    def test_names_and_places(self):
        c = basics(self)
        fn(c, "now.goethe", "function N(a: Int) : Int", ["now"])
        fn(c, "res.goethe", "function R(a: Int) : Int", ["result"])
        fn(c, "unk.goethe", "function U(a: Int) : Int", ["b"])
        fn(c, "clash.goethe", "function C(yes: Int) : Int", ["yes"])
        fn(c, "where.goethe", "function W(a: Int) : Int", ["(a since guard)"])
        fn(c, "req.goethe", "function Q(a: Int) : Int", ["a"], requires="(a at least 0) since guard")
        for name, code in (("now.goethe", "function-reads"), ("res.goethe", "function-reads"),
                           ("unk.goethe", "function-reads"), ("clash.goethe", "function-form"),
                           ("where.goethe", "function-form"), ("req.goethe", "function-form")):
            with self.subTest(name=name):
                res = c.check(name, "--world", "basics.world")
                self.assertEqual((res["exit"], codes(res)), (2, [code]))

    def test_enum_result_needs_an_enum_value(self):
        c = shapes(self).write("lv.goethe", """function Lv(n: Small) : Level     uses Shapes  grammar: 2
unapproved

requires
  none
gives
  n
always
  none
""")
        res = c.check("lv.goethe", "--world", "shapes.world")
        self.assertEqual(codes(res), ["expr-kind"])
        self.assertIn("결과(Level)", res["errors"][0]["message"])

    def test_cycle_is_reported_once(self):
        res = shapes(self, "ping.goethe", "pong.goethe").check("ping.goethe", "--world", "shapes.world")
        self.assertEqual(codes(res), ["function-form"])
        self.assertIn("Ping → Pong → Ping", res["errors"][0]["message"])

    def test_function_cannot_call_a_refusing_function(self):
        c = meter(self, "spread.goethe").write("use.goethe", """function Use(n: Small) : Small     uses Meter  grammar: 2
unapproved

requires
  none
gives
  Spread(n: n)
always
  none
""")
        self.assertEqual(codes(c.check("use.goethe", "--world", "meter.world")), ["function-call"])

    def test_monitor_refuses_function_files(self):
        """2단계의 마(C-54 마)부터 questions, audit, test 는 함수를 받는다(tests/test_c54_tools.py). 사건 로그와 견줄 것이 없는
        monitor 만 지금처럼 받지 않는다."""
        c = basics(self)
        res = c.run("monitor", "divide.goethe", c.path("x.log"))
        self.assertEqual((res["exit"], codes(res)), (2, ["function-form"]))
        self.assertEqual(res["errors"][0]["params"]["form"], "command")


class FeatureCallsTest(unittest.TestCase):
    def test_feature_calls_a_function(self):
        res = meter(self, "scale.goethe", "show_scaled.goethe").check("show_scaled.goethe", "--world", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_without_the_function_file_nothing_changes(self):
        """같은 폴더에 함수 파일이 없으면 unknown-define 이다. 함수의 코드는 나오지 않는다. 읽을 때의 오류라 그 식의 근거(no-basis)는
        아직 보지 않는다(결정 392, C-72. 예전에는 평가할 때의 오류라 no-basis 도 함께 났다)."""
        res = meter(self, "show_scaled.goethe").check("show_scaled.goethe", "--world", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-define"]))

    def test_folder_without_functions_attaches_nothing(self):
        from goethe_lang import syntax
        vocab, feat, world = syntax.load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
        self.assertEqual(vocab.functions, {})

    def test_requires_and_since(self):
        c = meter(self, "halve.goethe", "halve_no_since.goethe", "halve_since.goethe")
        res = c.check("halve_no_since.goethe", "--world", "meter.world")
        self.assertEqual(res["exit"], 1)
        self.assertIn("requires-since", [p["code"] for p in res["closure"]["problems"]])
        self.assertEqual(c.check("halve_since.goethe", "--world", "meter.world")["exit"], 0)

    def test_refusing_function_from_a_feature(self):
        res = meter(self, "spread.goethe", "spread_call.goethe").check("spread_call.goethe", "--world", "meter.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-call"]))

    def test_function_reads_no_state_and_calls_no_feature(self):
        res = meter(self, "peek.goethe").check("peek.goethe", "--world", "meter.world")
        self.assertEqual(codes(res), ["function-reads"])
        res = meter(self, "relay.goethe", "show_scaled.goethe", "scale.goethe").check("relay.goethe", "--world",
                                                                                     "meter.world")
        self.assertEqual(codes(res), ["function-reads"])

    def test_two_files_of_the_same_function(self):
        c = meter(self, "scale.goethe", "show_scaled.goethe")
        with open(c.path("scale.goethe"), encoding="utf-8") as fh:
            c.write("scale_copy.goethe", fh.read())
        res = c.check("show_scaled.goethe", "--world", "meter.world")
        self.assertEqual(codes(res), ["function-form"])
        self.assertIn("scale.goethe, scale_copy.goethe", res["errors"][0]["message"])



def review(test, *names):
    return fixture(test, "review", ("review.goethe", "review.world") + names)


class ReviewFixesTest(unittest.TestCase):
    """독립 검토(PR 본문의 "독립 검토")가 찾은 것. 출력째로 지키는 것은 적합성 사례 c54-* 이다."""

    @unittest.skipUnless(hasattr(os, "mkfifo"), "mkfifo 가 없는 체제")
    def test_check_does_not_open_a_pipe(self):
        """check 가 함수 파일인지 보려고 첫 줄을 읽기 전에 보통 파일인지 본다(C-48 처럼 파이프는 열지 않는다)."""
        c = review(self)
        os.mkfifo(c.path("pipe.goethe"))
        self.assertIsNone(function.first_word(c.path("pipe.goethe")))
        res = c.check("pipe.goethe", "--world", "review.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["file-not-found"]))

    def test_wide_type_is_counted_before_it_is_listed(self):
        """since guard 를 볼 선언된 전체는 펼치기 전에 센다(넓은 타입에서 메모리를 쓰지 않음)."""
        c = review(self, "dec_huge.goethe")
        f, _ = function.load(c.path("dec_huge.goethe"), c.path("review.world"))
        self.assertEqual(function.declared_size("Huge", f.vocab), 10000000001)
        self.assertIsInstance(function.declared("Huge", f.vocab), range)
        res = c.check("dec_huge.goethe", "--world", "review.world")
        # 조건이 단순한 비교라 좁힌 구간으로 확인한다(196-9 의 답, C-54 나). 단순하지 않으면 예전처럼 상한을 알린다
        self.assertEqual([x["how"] for x in res["places"]["checked"]], ["interval", "type"])
        c.edit("dec_huge.goethe", "more than 0", "is not 0")
        res = c.check("dec_huge.goethe", "--world", "review.world")
        self.assertEqual([p["params"].get("form") for p in res["places"]["problems"]], ["too-many"])

    def test_enumerated_failure_is_not_also_passed(self):
        """[2/3] 이 타입으로 확인한 값이 열거한 입력에서 정해지지 않으면(부른 함수의 빈틈) 열거한 입력에서 찾았다고 적고,
        그 갈래를 통과로 적지 않는다."""
        c = shapes(self, "gap.goethe").write("use_grade.goethe", """function UseGrade(n: Small) : Level     uses Shapes  grammar: 2
unapproved

requires
  none
gives
  Grade(n: n)
always
  none
""")
        res = c.check("use_grade.goethe", "--world", "shapes.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["function-negative"]))
        self.assertIn("열거한 입력 (n 5) 에서 함수 Grade 의 입력 (n 5) 에 맞는 갈래가 0개입니다",
                      res["places"]["problems"][0]["message"])
        self.assertEqual([x["how"] for x in res["places"]["checked"]], ["failed"])

    def test_requires_failure_is_not_blamed_on_the_value(self):
        """since guard 의 값을 볼 때 requires 나 조건의 값이 정해지지 않는 입력은 건너뛴다. 그 근거 문제는 no-basis 가
        requires 의 자리에 알린다(예전에는 갈래의 값의 탓으로 적었다)."""
        c = shapes(self).write("odd.world", "world small\n  values Small: 1, 2, 5, 9\n").write(
            "r1.goethe", """function R1(n: Small) : Small     uses Shapes  grammar: 2
unapproved

requires
  (9 divided by n rounded down to 1) at least 1
gives
  when n at least 5: n - 5 since guard
  when n less than 5: n
always
  none
""")
        res = c.check("r1.goethe", "--world", "odd.world")
        self.assertEqual(codes(res), ["no-basis"])
        self.assertEqual(res["places"]["problems"][0]["location"]["section"], "requires")

    def test_called_function_is_in_the_approval_hash(self):
        """기능이 부르는 함수 파일도 승인의 해시에 든다. 함수를 고치면 승인이 낡았다고 알린다(함수의 승인 줄만 고친 것은
        그대로 맞음)."""
        from goethe_lang import ledger, syntax
        c = meter(self, "scale.goethe", "show_scaled.goethe")
        os.rename(c.path("meter.world"), c.path("small.world"))
        c.edit("show_scaled.goethe", "\nunapproved\n", "\napproved: human, 0 questions\n")
        vocab, feat, world = syntax.load(c.path("show_scaled.goethe"))
        self.assertEqual(ledger.called_files(vocab), [c.path("scale.goethe")])
        bound = ledger.approval_hash(feat, vocab, world.path)
        c.write("show_scaled.approval", f"approved by: owner\ndate: 2026-12-19\nquestions: 0\nhash: {bound}\n")
        self.assertEqual(c.run("audit", "show_scaled.goethe")["approval_record"]["bound"], True)
        c.edit("scale.goethe", "\nunapproved\n", "\napproved: human, 0 questions\n")
        self.assertEqual(c.run("audit", "show_scaled.goethe")["approval_record"]["bound"], True)
        c.edit("scale.goethe", "n times 10", "n times 9")
        res = c.run("audit", "show_scaled.goethe")
        self.assertIn("approval-stale", codes(res))
        self.assertIn("기능이 부르는 함수", res["approval_stale"]["message"])

    def test_callee_without_uses_reports_its_header(self):
        """부른 함수의 머리줄에 uses 가 없으면 그 파일의 머리줄 오류를 낸다(예전에는 "어휘 None 를 씁니다")."""
        c = review(self).write("bare.goethe", "function Bare(n: Small) : Small\nunapproved\n\nrequires\n  none\n"
                                              "gives\n  n\nalways\n  none\n").write(
            "use_bare_header.goethe", "function UseBareHeader(n: Small) : Small     uses Review  grammar: 2\n"
                                      "unapproved\n\nrequires\n  none\ngives\n  Bare(n: n)\nalways\n  none\n")
        res = c.check("use_bare_header.goethe", "--world", "review.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["function-form"]))
        self.assertEqual(res["errors"][0]["location"]["file"].rsplit("/", 1)[-1], "bare.goethe")
        self.assertNotIn("None", res["errors"][0]["message"])

    def test_function_and_feature_hashes_without_functions_are_unchanged(self):
        """함수를 부르지 않는 기능의 진술 해시와 승인 해시는 예전과 같다(진술, 어휘, 범위의 줄만 든다). 바(진술을 옮긴 PR)부터는
        승인 기록과 견주지 않고 예전 셈과 견준다. 진술을 옮기면 소유자가 다시 승인할 때까지 기록이 낡기 때문이다(결정 127)."""
        from goethe_lang import ledger, syntax
        path = os.path.join(conformance.PROTOTYPE, "place_order.goethe")
        vocab, feat, world = syntax.load(path)
        self.assertEqual(ledger.called_files(vocab), [])
        h = hashlib.sha256()
        ledger._hash_lines(h, path, skip_approval=True)
        ledger._hash_lines(h, vocab.path)
        ledger._hash_lines(h, world.path)
        self.assertEqual(ledger.approval_hash(feat, vocab, ledger.approval_world(path, world.path)), h.hexdigest()[:12])


if __name__ == "__main__":
    unittest.main()
