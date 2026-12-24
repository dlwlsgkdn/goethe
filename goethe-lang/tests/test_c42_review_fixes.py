# -*- coding: utf-8 -*-
"""평가 반복 2바퀴의 검사기 쪽 반영(C-42). 프로젝트 세션이 main b53e8cd(goethe-lang 0.2.31)에서 한 평가의 발견과
소유자가 2026-12-06에 정한 설계 변경 셋(결정 161~163)과 2026-12-07에 그 PR의 남은 질문 넷을 정한 것(결정 164~167).

  cd goethe-lang
  python3 -m unittest tests.test_c42_review_fixes

고칠 오류(가)는 그 입력이 Traceback 이나 틀린 안내가 아니라 오류 한 줄이 되는지 본다. 설계 변경(나)은 새 꼴의
예·아니오 값(결정 161, 164, 165), 겹친 선언과 아직 받지 않는 선언(결정 162, 166), 한 one of 안의 겹친 값(결정 167), test 의
무작위 실행과 범위의 끝(결정 163)을 본다.
옛 꼴의 기존 판정을 바꾸지 않는 것(결정 140)도 함께 보았다. 1단계의 사부터 옛 꼴은 grammar-form 이고 예시(prototype)가
새 꼴이라, 옛 꼴에서 보던 자리는 새 꼴의 판정으로 보거나 옛 꼴이 grammar-form 인 것을 본다. 문서 시험(다)은 제안 문서 17.2와 17.3의 자판기 문장을 박는다.
출력째로 지키는 것은 적합성 사례 c42-* 이다. 발견의 글은 docs/reviews/2026-12-06-review-loop-2.md 에 있다.
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import cli  # noqa: E402

DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
FIX37 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c37")
ORDER = ("place_order.goethe", "commerce.goethe", "small.world")
VEND = ("vend.goethe", "wallet.goethe", "small.world")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Copy:
    """예시 파일의 사본을 임시 폴더에 두고 한 군데를 바꿔 명령을 돌린다. 원본은 건드리지 않는다."""

    def __init__(self, test, names=(), src=conformance.PROTOTYPE):
        self.dir = tempfile.mkdtemp(prefix="goethe-c42-")
        test.addCleanup(shutil.rmtree, self.dir, True)
        for fn in names:
            shutil.copy(os.path.join(src, fn), self.dir)

    def path(self, name):
        return os.path.join(self.dir, name)

    def edit(self, name, old, new):
        text = read(self.path(name))
        assert text.count(old) == 1, (name, old)
        return self.write(name, text.replace(old, new))

    def append(self, name, more):
        return self.write(name, read(self.path(name)) + more)

    def write(self, name, text):
        with open(self.path(name), "w", encoding="utf-8") as fh:
            fh.write(text)
        return self

    def write_bytes(self, name, data):
        with open(self.path(name), "wb") as fh:
            fh.write(data)
        return self

    def run(self, *argv):
        """명령의 결과(result 의 꼴). 검사기가 메시지를 달지 못한 예외는 internal-error 로 들어온다."""
        args = list(argv)
        args[1] = self.path(args[1])
        for i, a in enumerate(args):
            if i > 1 and isinstance(a, str) and (a.endswith((".world", ".py"))):
                args[i] = self.path(a)
        return cli.run(args)

    def check(self, feature, *more):
        return self.run("check", feature, *more)


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def codes(res):
    return [d["code"] for d in errors(res)]


def old_form(c):
    """사본의 예시(새 꼴)에서 머리줄의 grammar: 2 를 지워 옛 꼴로 만든다. 1단계의 사부터 옛 꼴은 grammar-form 이다."""
    c.edit("commerce.goethe", "owner: human  grammar: 2", "owner: human")
    return c.edit("place_order.goethe", "uses Commerce  grammar: 2", "uses Commerce")


def one(test, res, code):
    """오류가 code 하나뿐이고 종료 코드 2(입력을 해석하거나 평가하지 못함)다. 그 진단을 돌려준다."""
    test.assertEqual(codes(res), [code], res["diagnostics"])
    test.assertEqual(res["exit"], 2)
    return errors(res)[0]


class EventHeadTest(unittest.TestCase):
    """오류 1: 머리만 있는 event 줄. 고치기 전에는 옛 꼴이 AttributeError(--json 은 internal-error)였다."""

    def test_order_vocabulary(self):
        """처음에는 옛 꼴의 어휘(prototype/commerce.goethe)에서 보던 것. 1단계의 사부터 그 어휘가 새 꼴이라 새 꼴에서 본다."""
        c = Copy(self, ORDER).edit("commerce.goethe", "event RefundTimeout(refund)", "event")
        d = one(self, c.check("place_order.goethe"), "event-form")
        self.assertEqual((d["location"]["file"].endswith("commerce.goethe"), d["location"]["line"]), (True, 78))

    def test_new_form(self):
        c = Copy(self, VEND, FIX37).append("wallet.goethe", "event\n")
        one(self, c.check("vend.goethe"), "event-form")


class OldFormTypeTest(unittest.TestCase):
    """오류 2: 옛 꼴의 타입이 빈 필드와 종류가 맞지 않는 비교. 고치기 전에는 탐색 중에 TypeError 였다.
    1단계의 사부터 옛 꼴은 grammar-form 이고 예시(prototype)가 새 꼴이라, 같은 자리를 새 꼴에서 본다. 새 꼴은 필드 줄의
    꼴(vocab-line)과 식의 종류(expr-kind)를 읽을 때 보므로 탐색까지 가지 않는다. 옛 꼴의 entity-form(field)과 탐색 중의
    value-kind 는 옛 꼴에서만 났다."""

    def test_empty_field_type_is_a_line_error_when_read(self):
        for line in ("  on_hand", "  on_hand :", "  on_hand:"):
            with self.subTest(line=line):
                c = Copy(self, ORDER).edit("commerce.goethe", "  on_hand      : Count", line)
                res = c.check("place_order.goethe")
                self.assertEqual(res["exit"], 2)
                if ":" in line:
                    d = one(self, res, "vocab-line")
                else:       # 쌍점이 없으면 필드를 등록하지 않아, 범위가 적은 on_hand 의 값도 오류다
                    d = errors(res)[0]
                    self.assertEqual(codes(res), ["vocab-line", "world-field", "world-field"], res["diagnostics"])
                self.assertEqual((d["code"], d["location"]["line"]), ("vocab-line", 9))
                self.assertIn("필드 줄은 '<이름> : <타입>'", d["params"]["reason"])

    def test_entity_head_without_a_name_keeps_its_text(self):
        """entity-form 의 까닭을 parts 로 가른 뒤에도 이름 없는 entity 줄의 글은 예전 그대로다."""
        c = Copy(self, ORDER).edit("commerce.goethe", "entity Stock\n", "entity\n")
        d = errors(c.check("place_order.goethe"))[0]
        self.assertEqual(d["message"], "entity 줄에 이름이 없습니다: entity")

    def test_mismatched_comparison_is_one_line(self):
        c = Copy(self, ORDER).edit("commerce.goethe", "  is available(stock: stock) at least line.quantity",
                                   "  is available(stock: stock) at least line")
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertEqual(d["location"]["line"], 38)     # 그 정의의 자리
        self.assertIn("line 은(는) 수가 아닙니다", d["message"])

    def test_number_against_a_name(self):
        """goethe-playground 의 selftest.js 사례 1이 쓰던 꼴: 불변식이 이름 필드를 수와 견준다."""
        c = Copy(self, ORDER).edit("place_order.goethe", "stock.reserved at most stock.on_hand",
                                   "stock.sku at least 1")
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertEqual(d["location"]["statement"], "I1")
        self.assertIn("stock.sku 은(는) 수가 아닙니다", d["message"])


class EncodingTest(unittest.TestCase):
    """오류 4: UTF-8 이 아닌 파일은 어느 자리든 file-encoding 한 줄이다. 고치기 전에는 어휘가 '찾지 못했습니다'였고,
    앞 8192바이트 뒤의 바이트와 범위 파일은 UnicodeDecodeError 였다."""

    def check_encoding(self, c, role, name, line):
        d = one(self, c.check("place_order.goethe"), "file-encoding")
        self.assertEqual((d["location"]["role"], os.path.basename(d["location"]["file"]), d["location"]["line"]),
                         (role, name, line))
        self.assertTrue(d["message"].startswith("UTF-8이 아닌 파일입니다"), d["message"])
        return d

    def test_euc_kr_vocabulary(self):
        c = Copy(self, ORDER)
        c.write_bytes("commerce.goethe", read(c.path("commerce.goethe")).encode("euc-kr"))
        first = next(no for no, ln in enumerate(read(c.path("place_order.goethe")).split("\n"), 1) if ln)
        self.assertEqual(first, 1)
        text = read(os.path.join(conformance.PROTOTYPE, "commerce.goethe")).split("\n")
        line = next(no for no, ln in enumerate(text, 1) if any(ord(ch) > 127 for ch in ln))
        self.check_encoding(c, "vocabulary", "commerce.goethe", line)

    def test_bad_bytes_after_a_long_vocabulary(self):
        c = Copy(self, ORDER)
        data = read(c.path("commerce.goethe")).encode("utf-8")
        c.write_bytes("commerce.goethe", data + b"-- " + b"a" * 9000 + b"\n-- \xb0\xa1\n")
        self.check_encoding(c, "vocabulary", "commerce.goethe", data.count(b"\n") + 2)

    def test_world(self):
        c = Copy(self, ORDER)
        lines = read(c.path("small.world")).encode("utf-8").split(b"\n")
        lines.insert(1, b"-- \xb0\xa1")
        c.write_bytes("small.world", b"\n".join(lines))
        d = self.check_encoding(c, "world", "small.world", 2)
        self.assertEqual(d["params"]["bytes"], "b0")

    def test_feature(self):
        c = Copy(self, ORDER)
        c.write_bytes("place_order.goethe", read(c.path("place_order.goethe")).encode("utf-8") + b"-- \xb0\xa1\n")
        d = one(self, c.check("place_order.goethe"), "file-encoding")
        self.assertEqual(d["location"]["role"], "feature")

    def test_other_files_that_are_not_utf8_do_not_hide_the_vocabulary(self):
        """어휘가 아닌 다른 .goethe 파일이 UTF-8 이 아니어도 어휘는 지금처럼 찾는다."""
        c = Copy(self, ORDER).write_bytes("aaa_junk.goethe", b"\xff\xfe\x00junk\n")
        self.assertEqual(c.check("place_order.goethe")["exit"], 0)


class OldFormCycleTest(unittest.TestCase):
    """오류 5: 옛 꼴의 자기를 부르는 정의. 고치기 전에는 RecursionError 였다. 옛 꼴은 읽을 때가 아니라 부를 때 알렸다.
    1단계의 사부터 옛 꼴은 grammar-form 이고 예시(prototype)가 새 꼴이라 새 꼴에서 본다. 새 꼴은 고리를 읽을 때
    막는다(C-37 다). 그래서 쓰이지 않는 고리도 오류다."""

    SUB = "  is (stock.on_hand - stock.reserved) since PlaceOrder.I1"

    def test_self_call(self):
        c = Copy(self, ORDER).edit("commerce.goethe", self.SUB, "  is available(stock: stock)")
        d = one(self, c.check("place_order.goethe"), "define-cycle")
        self.assertEqual(d["params"], {"name": "available", "path": "available → available"})
        self.assertEqual(d["location"]["line"], 35)

    def test_two_defines_calling_each_other(self):
        """읽을 때 막으므로 고리의 정의마다 한 줄이다(옛 꼴은 처음 부른 곳의 한 줄)."""
        c = Copy(self, ORDER).edit("commerce.goethe", self.SUB, "  is pong(stock: stock)")
        c.append("commerce.goethe", "\ndefine pong(stock) : Count\n  is available(stock: stock)\n")
        res = c.check("place_order.goethe")
        self.assertEqual(codes(res), ["define-cycle", "define-cycle"], res["diagnostics"])
        self.assertEqual([d["params"]["path"] for d in errors(res)],
                         ["available → pong → available", "pong → available → pong"])

    def test_an_unused_cycle_is_an_error_in_the_new_form(self):
        """옛 꼴은 쓰이지 않는 고리를 지나갔다(결정 140). 그 판정은 옛 꼴과 함께 없어졌고, 새 꼴은 읽을 때 막는다."""
        c = Copy(self, ORDER).append("commerce.goethe", "\ndefine selfy(stock) : Count\n  is selfy(stock: stock)\n")
        d = one(self, c.check("place_order.goethe"), "define-cycle")
        self.assertEqual(d["params"], {"name": "selfy", "path": "selfy → selfy"})


class SuperscriptTest(unittest.TestCase):
    """다의 PR이 넘긴 멈춤: 범위의 인스턴스 줄의 위 첨자 숫자. 고치기 전에는 int('²') 의 ValueError 였다."""

    def test_both_forms(self):
        for names, src, feature, old, new in ((ORDER, conformance.PROTOTYPE, "place_order.goethe",
                                               "on_hand 3", "on_hand ²"),
                                              (VEND, FIX37, "vend.goethe", "price 1500", "price ²")):
            with self.subTest(feature=feature):
                c = Copy(self, names, src)
                text = read(c.path("small.world"))
                c.write("small.world", text.replace(old, new, 1))
                d = one(self, c.check(feature), "world-field")
                self.assertIn("수를 적어야 합니다", d["message"])


class YesNoTest(unittest.TestCase):
    """오류 6과 결정 161: 새 꼴의 예·아니오 값. 고치기 전에는 equals yes 가 '알 수 없는 이름: yes'였고, 맨 경로는
    예·아니오 값이 늘 참인 글(yes, no)이라 말없이 참이었다."""

    def vend(self, statement, world="lit yes"):
        c = Copy(self, VEND, FIX37)
        c.edit("wallet.goethe", "  state  : one of Idle, Collecting\n",
               "  state  : one of Idle, Collecting\n  lit    : yes or no\n")
        c.edit("small.world", "price 1500, weight 200", "price 1500, weight 200" + (", " + world if world else ""))
        c.edit("vend.goethe", "for every machine in machines: machine.credit at most 3000",
               "for every machine in machines: " + statement)
        return c

    def test_equals_yes_and_no_are_values(self):
        for statement, world, code in (("machine.lit equals yes", "lit yes", 0), ("machine.lit equals no", "lit no", 0),
                                       ("machine.lit equals yes", "lit no", 1), ("machine.lit equals no", "lit yes", 1)):
            with self.subTest(statement=statement, world=world):
                res = self.vend(statement, world).check("vend.goethe")
                self.assertEqual(res["exit"], code, res["diagnostics"])
                self.assertNotIn("unknown-name", codes(res))

    def test_inside_a_define(self):
        c = self.vend("lit_on(machine: machine) equals yes")
        c.append("wallet.goethe", "\ndefine lit_on(machine) : yes or no\n  is machine.lit equals yes\n")
        res = c.check("vend.goethe")
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_bare_path_is_an_error(self):
        for statement in ("machine.lit", "not (machine.lit)", "whenever machine.lit: machine.credit at most 3000"):
            with self.subTest(statement=statement):
                d = one(self, self.vend(statement).check("vend.goethe"), "expr-kind")
                self.assertIn("예·아니오 값이라 그대로 조건이 되지 않습니다", d["message"])
                self.assertEqual(d["location"]["statement"], "I1")

    def test_bare_path_in_a_define_with_a_yes_or_no_result(self):
        c = self.vend("lit_on(machine: machine) equals yes")
        c.append("wallet.goethe", "\ndefine lit_on(machine) : yes or no\n  is machine.lit\n")
        d = errors(c.check("vend.goethe"))[0]
        self.assertEqual(d["code"], "expr-kind")
        self.assertIn("machine.lit 은(는) 예·아니오 값이라", d["message"])

    def test_bare_path_in_a_guard(self):
        c = self.vend("machine.lit equals yes")
        c.edit("vend.goethe", "| (machine.credit + 500) at most 3000       |", "| machine.lit                               |")
        d = errors(c.check("vend.goethe"))[0]
        self.assertEqual((d["code"], d["location"]["row"]), ("expr-kind", "1"))

    def test_other_comparisons_are_errors_for_now(self):
        """is not yes, is not no 는 받지 않는다(결정 164). 그 밖의 견주기는 소유자가 정하지 않아 가장 좁게 오류로 둔다
        (PR #171 의 남은 질문 2)."""
        for statement in ("machine.lit is not no", "machine.lit is not yes", "yes equals machine.lit",
                          "machine.lit equals machine.lit", "machine.credit equals yes", "machine.state equals no"):
            with self.subTest(statement=statement):
                d = one(self, self.vend(statement).check("vend.goethe"), "expr-kind")
                self.assertIn("'<경로> equals yes' 나 '<경로> equals no' 로만 견줍니다", d["message"])

    def test_world_values(self):
        """새 꼴의 yes or no 필드에는 범위가 yes 나 no 를 꼭 적는다(결정 165). 고치기 전의 범위는 아무 이름이나 받고, 적지
        않으면 인스턴스의 이름이 값이었다(그때의 식은 yes 를 "알 수 없는 이름"으로 막았다)."""
        for world, why in (("lit maybe", "yes 나 no 를 적습니다"), (None, "값이 없습니다")):
            with self.subTest(world=world):
                d = one(self, self.vend("machine.lit equals yes", world).check("vend.goethe"), "world-field")
                self.assertIn(why, d["message"])

    def test_old_form_is_not_read(self):
        """옛 꼴은 yes, no 를 모르는 이름으로 읽었다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라 식까지 읽지 않는다."""
        c = old_form(Copy(self, ORDER)).edit("place_order.goethe", "stock.reserved at most stock.on_hand",
                                             "stock.sku equals yes")
        one(self, c.check("place_order.goethe"), "grammar-form")


class DuplicateTest(unittest.TestCase):
    """결정 162: 겹친 선언과 같은 이름의 어휘 파일은 말없이 고르지 않는다. 옛 꼴에서 기존 판정이 바뀌는 곳은 새 꼴에만 둔다."""

    def test_two_vocabulary_files_with_the_same_name_in_the_new_form(self):
        c = Copy(self, VEND, FIX37)
        shutil.copy(c.path("wallet.goethe"), c.path("wallet_copy.goethe"))
        d = one(self, c.check("vend.goethe"), "vocabulary-twice")
        self.assertEqual(d["params"]["files"], "wallet.goethe, wallet_copy.goethe")
        self.assertEqual((d["location"]["role"], d["location"]["line"]), ("feature", 1))

    def test_the_c37_fixture_folder_in_place(self):
        """tests/fixtures/c37 에서 vend.goethe 를 바로 돌리면 bad_types.goethe 를 말없이 어휘로 고르던 것."""
        work = tempfile.mkdtemp(prefix="goethe-c42-")
        self.addCleanup(shutil.rmtree, work, True)
        for fn in os.listdir(FIX37):
            shutil.copy(os.path.join(FIX37, fn), work)
        res = cli.run(["check", os.path.join(work, "vend.goethe")])
        d = one(self, res, "vocabulary-twice")
        self.assertIn("bad_types.goethe", d["params"]["files"])

    def test_a_file_without_the_mark_is_not_picked_silently(self):
        """옛 꼴은 이름 차례로 첫 파일을 골랐다(결정 140). 1단계의 사부터 예시가 새 꼴이라, 표지가 없는 같은 이름의 어휘가
        뒤에 있어도 새 꼴의 기능은 vocabulary-twice 다."""
        c = Copy(self, ORDER).write("zzz_commerce.goethe", "vocabulary Commerce\n\nnot a vocabulary\n")
        d = one(self, c.check("place_order.goethe"), "vocabulary-twice")
        self.assertEqual(d["params"]["files"], "commerce.goethe, zzz_commerce.goethe")

    def test_not_yet_declarations_in_the_order_vocabulary(self):    # 처음에는 옛 꼴의 어휘, 1단계의 사부터 새 꼴
        for extra, why in (("record Line\n  sku : Sku\n", "record 는 아직 받지 않는 꼴"),
                           ("type Title is text\n", "text 은(는) 아직 받지 않는 타입"),
                           ("type Lines is list of OrderLine\n", "list of 은(는) 아직 받지 않는 타입"),
                           ("type Tags is set of Sku\n", "set of 은(는) 아직 받지 않는 타입"),
                           ("entity Box created by PlaceOrder\n  size : Count\n", "created by 와 removed by"),
                           ("entity Box removed by Cancel\n  size : Count\n", "created by 와 removed by")):
            with self.subTest(extra=extra):
                c = Copy(self, ORDER).append("commerce.goethe", "\n" + extra)
                d = one(self, c.check("place_order.goethe"), "vocab-head")
                self.assertIn(why, d["message"])

    def test_what_the_old_form_dropped_is_an_error(self):
        """옛 꼴은 type 줄(글도 모음도 아닌 바탕)과 겹친 선언을 말없이 버렸다(결정 140). 1단계의 사부터 예시가 새 꼴이고,
        새 꼴은 둘 다 vocab-head 다(결정 166)."""
        for extra, why in (("type Title is name\n", "지금 받는 바탕은 integer, yes or no, one of"),
                           ("define available(stock) : Count\n  is (stock.on_hand - stock.reserved) since PlaceOrder.I1\n",
                            "define available 은(는) 이미 앞에 선언되었습니다")):
            with self.subTest(extra=extra):
                c = Copy(self, ORDER).append("commerce.goethe", "\n" + extra)
                d = one(self, c.check("place_order.goethe"), "vocab-head")
                self.assertIn(why, d["message"])

    def test_a_field_declared_twice_in_the_new_form(self):    # 결정 166
        c = Copy(self, VEND, FIX37).edit("wallet.goethe", "  price  : Won\n", "  price  : Won\n  price  : Grams\n")
        d = one(self, c.check("vend.goethe"), "vocab-line")
        self.assertIn("필드 price 은(는) 이미 앞에 선언되었습니다", d["message"])

    def test_the_same_name_in_two_kinds_in_the_new_form(self):    # 결정 166
        for extra, other in (("type Machine is integer, between 0 and 5 inclusive\n", "entity"),
                             ("define CreditAdded(machine) : Won\n  is machine.credit\n", "event")):
            with self.subTest(extra=extra):
                c = Copy(self, VEND, FIX37).append("wallet.goethe", "\n" + extra)
                d = one(self, c.check("vend.goethe"), "vocab-head")
                self.assertIn(f"이미 앞에 {other} 로 선언되었습니다", d["message"])


class OneOfTwiceTest(unittest.TestCase):
    """결정 167: 새 꼴에서 한 one of 안의 겹친 값은 선언의 오류다. 고치기 전에는 말없이 받아, 생애 주기의 대상
    필드(state : one of Idle, Collecting, Idle)는 닫힘 검사가 상태를 셋으로 세었다(상태 3 × 수신 사건 2 = 6칸).
    서로 다른 열거 타입이 같은 값을 쓰는 것과 옛 꼴은 그대로다."""

    WHY = "한 one of 안의 값은 한 번씩 적습니다(결정 167)"

    def test_each_place_of_one_of(self):
        for old, new, code, value in (
                ("  state  : one of Idle, Collecting\n", "  state  : one of Idle, Collecting, Idle\n", "vocab-line", "Idle"),
                ("  weight : Grams\n", "  weight : Grams\n  mode   : Phase\n", "vocab-head", "On"),
                ("type Pieces is integer pieces, between 0 and 6 inclusive",
                 "type Pieces is integer pieces, between 0 and 6 inclusive, one of 0, 3, 3, 6", "type-limit", "3"),
                ("define change_due(machine) : Won",
                 "define phase_of(machine) : one of Idle, Collecting, Collecting\n  is machine.state\n\n"
                 "define change_due(machine) : Won", "vocab-head", "Collecting")):
            with self.subTest(new=new):
                c = Copy(self, VEND, FIX37).edit("wallet.goethe", old, new)
                if code == "vocab-head" and "Phase" in new:
                    c.append("wallet.goethe", "\ntype Phase is one of On, Off, On\n")
                    c.edit("small.world", "price 1500, weight 200", "price 1500, weight 200, mode On")
                d = one(self, c.check("vend.goethe"), code)
                self.assertIn(f"one of 의 값 {value} 을(를) 두 번 적었습니다", d["message"])
                self.assertIn(self.WHY, d["message"])

    def test_a_lifecycle_state_written_twice(self):
        """생애 주기의 대상 필드에 겹친 상태는 그 줄의 오류 하나이고 뒤따르는 오류가 없다. 어휘의 오류라 닫힘 검사까지
        가지 않는다(고치기 전에는 말없이 받아 닫힘 검사가 겹친 상태를 따로 세었다)."""
        c = Copy(self, VEND, FIX37).edit("wallet.goethe", "  state  : one of Idle, Collecting\n",
                                         "  state  : one of Idle, Collecting, Idle, Collecting\n")
        d = one(self, c.check("vend.goethe"), "vocab-line")
        self.assertEqual(d["params"]["text"], "state  : one of Idle, Collecting, Idle, Collecting")

    def test_an_enum_type_keeps_each_value_once(self):
        """겹친 값을 적은 열거 타입은 그 값을 한 번씩 등록한다. 범위의 values 오류가 받는 값을 한 번씩 적는다."""
        c = Copy(self, VEND, FIX37).append("wallet.goethe", "\ntype Phase is one of On, Off, On\n")
        c.append("small.world", "  values Phase: Dim\n")
        res = c.check("vend.goethe")
        self.assertEqual(codes(res), ["vocab-head", "world-values"], res["diagnostics"])
        self.assertIn("타입 Phase 의 값이 아닙니다(On, Off)", errors(res)[1]["message"])

    def test_empty_slots_are_not_a_value_written_twice(self):
        """정의의 결과 타입도 값을 열거 타입의 줄처럼 가른다. 빈 칸은 값이 아니므로 두 번 적은 값이 아니다
        (빈 칸을 받는지는 이 결정 밖이라 여기서 보지 않는다)."""
        c = Copy(self, VEND, FIX37).edit("wallet.goethe", "define change_due(machine) : Won",
                                         "define phase_of(machine) : one of Idle,, Collecting,\n  is machine.state\n\n"
                                         "define change_due(machine) : Won")
        res = c.check("vend.goethe")
        self.assertFalse([d for d in res["diagnostics"] if "두 번 적었습니다" in d["message"]], res["diagnostics"])

    def test_a_result_read_as_one_of_is_checked(self):
        """정의의 결과 타입은 검사기가 one of 로 읽는 꼴(result_kind, value_sort)이면 겹친 값을 본다. one of 뒤의 빈칸이
        없는 꼴(one ofIdle, Idle)도 겹친 값을 말없이 받지 않는다(그 꼴을 받는지는 이 결정 밖이라 어느 오류인지는 보지 않는다)."""
        c = Copy(self, VEND, FIX37).edit("wallet.goethe", "define change_due(machine) : Won",
                                         "define phase_of(machine) : one ofIdle, Idle\n  is machine.state\n\n"
                                         "define change_due(machine) : Won")
        res = c.check("vend.goethe")
        self.assertEqual(res["exit"], 2, res["diagnostics"])

    def test_two_enum_types_may_share_a_value(self):
        c = Copy(self, VEND, FIX37).edit("wallet.goethe", "  state  : one of Idle, Collecting\n",
                                         "  state  : one of Idle, Collecting\n  mode   : Phase\n  lamp   : one of On, Dim\n")
        c.append("wallet.goethe", "\ntype Phase is one of On, Off\n")
        c.edit("small.world", "price 1500, weight 200", "price 1500, weight 200, mode On, lamp On")
        res = c.check("vend.goethe")
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_old_form_is_not_read(self):
        """옛 꼴은 겹친 값을 받았다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라 어휘의 줄까지 읽지 않는다."""
        c = old_form(Copy(self, ORDER)).edit("commerce.goethe",
                                             "  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n",
                                             "  state    : one of Draft, AwaitingPayment, Paid, Cancelled, Paid\n")
        one(self, c.check("place_order.goethe"), "grammar-form")


BOUND_VOCAB = """vocabulary Wallet                             owner: human  grammar: 2

type Won    is integer KRW, between 0 and 3000 inclusive, step 100

entity Machine
  credit : Won (changes)
  price  : Won
  state  : one of Idle, Collecting

event Insert(machine)

event CreditAdded(machine)
"""
BOUND_WORLD = """world bound
  bound Machine.credit: up to 1000
  machine m1: price 1000
"""
BOUND_FEATURE = """feature Vend                                  uses Wallet  grammar: 2
unapproved

assumes
  none

observes
  received : Insert
  emitted  : CreditAdded
  state    : Machine.state, Machine.credit

lifecycle Machine.state                       resting: Idle, Collecting
  | # | in               | on     | when                                      | next       | does                                        | emits         |
  | 1 | Idle, Collecting | Insert | (machine.credit + 500) at most 3000       | Collecting | machine.credit increases by 500 since guard | CreditAdded() |
  | 2 | Idle, Collecting | Insert | not ((machine.credit + 500) at most 3000) | Collecting | nothing                                     | nothing       |
  requires checked, tested

always
  I1  for every machine in machines: machine.credit at most 1000
      requires checked, tested

within
  none

delegated
  none

outside
  none
"""
BOUND_IMPL = '''class Service:
    """늘 500을 더하는 구현. bound 1000 을 넘는 걸음은 진술이 볼 수 없는 곳이다."""

    def __init__(self, world):
        ms = world["entities"]["Machine"]
        self.credit = {m: 0 for m in ms}
        self.state = {m: "Idle" for m in ms}

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}

    def handle(self, event, mid):
        self.credit[mid] += 500
        self.state[mid] = "Collecting"
        return [("CreditAdded", mid)]
'''


class WalkEdgeTest(unittest.TestCase):
    """결정 163: test --impl 의 무작위 실행도 범위의 bound 에서 그 걸음을 끊고, 끊은 수를 test 의 출력과 audit 에 적는다.
    고치기 전에는 bound 를 넘은 뒤에도 걸어 'tested 12003 cases' 로 통과하고 끊은 말이 없었다."""

    def bound(self):
        c = Copy(self).write("wallet.goethe", BOUND_VOCAB).write("bound.world", BOUND_WORLD)
        return c.write("vend.goethe", BOUND_FEATURE).write("svc.py", BOUND_IMPL)

    def test_walks_stop_at_the_edge(self):
        c = self.bound()
        res = c.run("test", "vend.goethe", "--world", "bound.world", "--impl", "svc.py")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        # 걸음마다 0 → 500 → 1000 → 1500 에서 끊는다. 2000회 × 3걸음
        self.assertEqual((res["random"], res["cases"]), (6000, 6003))
        self.assertEqual(res["scope_edges"], [{"field": "Machine.credit", "n": 1000, "count": 2000}])
        self.assertIn("  범위의 끝  : Machine.credit 이(가) bound 1000 을(를) 넘은 걸음에서 무작위 실행 2000회를 끊었습니다\n",
                      cli.render(res))

    def test_audit_reports_the_cut_walks(self):
        c = self.bound()
        self.assertEqual(c.run("check", "vend.goethe", "--world", "bound.world")["exit"], 0)
        self.assertEqual(c.run("test", "vend.goethe", "--world", "bound.world", "--impl", "svc.py")["exit"], 0)
        res = c.run("audit", "vend.goethe", "--world", "bound.world")
        self.assertEqual(res["reliance"]["walk_edges"], [{"field": "Machine.credit", "n": 1000, "count": 2000}])
        self.assertIn("            Machine.credit: bound 1000 을(를) 넘은 걸음에서 test 의 무작위 실행 2000회를 끊음\n",
                      cli.render(res))

    def test_a_world_without_bound_has_an_empty_key(self):
        """bound 가 없는 범위는 끊은 걸음이 없다. 옛 꼴은 test 의 결과에 새 키를 두지 않았지만(결정 140), 1단계의 사부터
        --json 의 format 4 는 scope_edges 를 늘 둔다."""
        c = Copy(self, ORDER + ("order_service.py",))
        res = c.run("test", "place_order.goethe", "--impl", "order_service.py", "--walks", "20")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(res["scope_edges"], [])


def section(text, start, end):
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[i:j]


class ProposalVendingTest(unittest.TestCase):
    """C-41(PR #170)이 넘긴 것: 제안 문서 17.2와 17.3의 자판기 문장. 8절의 1행과 2행의 조건이 G 와 not G 의 짝이
    아니므로, 1단계(17.2)의 완료 조건은 2행을 1행의 부정으로 쓴 판이고 8절의 전문 그대로는 2단계(17.3)의 완료 조건이다."""

    @classmethod
    def setUpClass(cls):
        cls.text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))

    def vend_rows(self):
        part = section(self.text, "## 8. feature", "## 9.")
        block = next(b for b in re.findall(r"^```\n(.*?)^```", part, re.S | re.M) if b.startswith("feature Vend "))
        return {m.group(1): m.group(2).strip() for m in re.finditer(r"^  \| (\d) \| [^|]+\| [^|]+\| ([^|]+)\|", block, re.M)}

    def test_section_8_rows_are_not_a_negation_pair(self):
        rows = self.vend_rows()
        self.assertEqual(rows["1"], "(machine.credit + coin) less than price")
        self.assertEqual(rows["2"], "(machine.credit + coin) at least price")
        self.assertNotEqual(rows["2"], f"not ({rows['1']})")

    def test_stage_one_asks_for_the_negated_version(self):
        done = section(self.text, "### 17.2 ", "### 17.3 ").split("- **완료 조건.**", 1)[1]
        rows = self.vend_rows()
        self.assertIn(f"2행의 `when`을 1행의 부정(`not ({rows['1']})`)으로 바꾼 판을 1단계 꼴로 쓴 진술이 `check`를 "
                      "통과하고", done)
        self.assertIn("8절의 전문 그대로는 1행과 2행의 조건(`less than price`와 `at least price`)이 `G`와 `not G`의 "
                      "짝이 아니어서, 여러 갈래 조건의 확인이 들어오는 2단계의 완료 조건(17.3)으로 옮겼습니다", done)
        self.assertNotIn("8절의 자판기 전문 그대로", done)

    def test_stage_two_asks_for_the_full_text(self):
        done = section(self.text, "### 17.3 ", "### 17.4 ").split("- **완료 조건.**", 1)[1]
        self.assertIn("8절의 자판기 전문 그대로(1행과 2행의 조건이 `less than price`와 `at least price`)가 `check`를 "
                      "통과합니다", done)

    def test_stage_table_agrees(self):
        rows = {r[0]: r[1] for r in re.findall(r"^\| ([1-4]) \| .+? \| (.+?) \| .+ \|$",
                                               section(self.text, "### 옮기는 차례", "## 16."), re.M)}
        self.assertIn("자판기(2행을 1행의 부정으로 쓴 판)", rows["1"])
        self.assertNotIn("자판기(8절", rows["1"])
        self.assertIn("자판기(8절의 전문)", rows["2"])


if __name__ == "__main__":
    unittest.main()
