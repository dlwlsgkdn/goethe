# -*- coding: utf-8 -*-
"""어휘의 숨은 기본값과 읽히지 않던 글의 수리(평가 보고서 2026-11-24-proposal-vocabulary-grammar 의 발견 2, 3, 12).

  cd goethe-lang
  python3 -m unittest tests.test_fix_vocab

소유자 결정(2026-11-24)으로 P-06 전에, 문법 동결 안의 버그 수정으로 고친 넷을 지킨다.
  (가) 정의의 결과 타입을 읽어 본문의 종류와 맞는지 본다(보고서의 M4, 실험 e5).
  (나) 어휘 머리의 owner 를 읽어 human 이 아니면 오류다(M2, 실험 e6).
  (다) 어휘가 선언하지 않은 Stock, OrderLine 과 대상 엔티티의 lines 를 검사기가 두지 않는다(발견 2, 실험 x2).
  (라) 사건의 둘째 effect: 줄은 오류다(발견 12, 실험 x1).
고정 자료는 fixtures/fix_vocab/ 에 있고, 같은 실험을 적합성 사례 fix-vocab-* 가 출력째로 고정한다.
"""
import json
import os
import shutil
import subprocess
import sys
import unittest

from tests.test_c06_domains import FIXTURES, Domain

FIX = os.path.join(FIXTURES, "fix_vocab")


class FixVocab(Domain):
    def use(self, name, dest="commerce.goethe"):
        shutil.copy(os.path.join(FIX, name), os.path.join(self.dir, dest))

    def use_dir(self, name):
        src = os.path.join(FIX, name)
        for fn in sorted(os.listdir(src)):
            shutil.copy(os.path.join(src, fn), self.dir)

    def check(self, feature="place_order.goethe"):
        return self.run_goethe(f"check {feature}")

    def check_json(self, feature="place_order.goethe"):
        code, out = self.run_goethe(f"check {feature} --json")
        return code, json.loads(out)

    def assert_reference(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)

    def assert_error(self, out, code, text):
        self.assertEqual(code, 2, out)
        self.assertIn(text, out)


class ReferenceTest(FixVocab):
    def test_reference_vocabulary_still_passes(self):
        # 예시 어휘는 한 글자도 바꾸지 않고 그대로 통과한다(C-06의 조건)
        self.assert_reference()


class ResultTypeTest(FixVocab):
    """(가) 정의의 결과 타입. 예전에는 ': Count' 를 ': yes or no' 대신 적어도 아무 말 없이 통과했다(e5)."""

    def test_e5_condition_body_with_number_result(self):
        self.use("commerce_result_count.goethe")
        code, out = self.check()
        self.assert_error(out, code, "오류: commerce.goethe:44: 정의 all_lines_fit: 결과 타입 Count 은(는) 수인데 "
                                     "본문은 조건(yes or no)입니다")
        self.assertNotIn("[1/4]", out)

    def test_e5_json(self):
        self.use("commerce_result_count.goethe")
        code, doc = self.check_json()
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual(d["code"], "define-result")
        self.assertEqual(d["location"]["file"], "commerce.goethe")
        self.assertEqual(d["location"]["line"], 44)
        self.assertEqual(d["location"]["role"], "vocabulary")
        self.assertEqual(d["ask_human"], "always")

    def test_number_body_with_condition_result(self):
        self.edit("commerce.goethe", "define available(stock) : Count", "define available(stock) : yes or no")
        code, out = self.check()
        self.assert_error(out, code, "정의 available: 결과 타입 yes or no 은(는) 조건(yes or no)인데 본문은 수입니다")

    def test_number_body_with_name_result(self):
        self.edit("commerce.goethe", "define available(stock) : Count", "define available(stock) : Sku")
        code, out = self.check()
        self.assert_error(out, code, "정의 available: 결과 타입 Sku 은(는) 수도 조건도 아닌 값인데 본문은 수입니다")

    def test_enum_result_is_a_value(self):
        # 결과 타입의 'one of' 는 값이다. 그 낱말을 어휘의 열거값으로 거두지 않는다
        self.edit("commerce.goethe", "define all_lines_fit(order) : yes or no",
                  "define all_lines_fit(order) : one of Fits, Short")
        code, out = self.check()
        self.assert_error(out, code, "정의 all_lines_fit: 결과 타입 one of Fits, Short 은(는) 수도 조건도 아닌 값인데 "
                                     "본문은 조건(yes or no)입니다")

    def test_yes_or_no_spacing_is_not_significant(self):
        self.edit("commerce.goethe", "define all_lines_fit(order) : yes or no", "define all_lines_fit(order) : yes  or   no")
        self.assert_reference()

    def test_declared_numeric_type_is_a_number(self):
        # 새 꼴의 Money 는 단위 KRW 가 있어 단위가 맞지 않는다는 오류가 먼저 난다. 단위 없는 수 타입 Units 를 선언해 쓴다
        self.edit("commerce.goethe", "type Count is integer, between 0 and 9 inclusive\n",
                  "type Count is integer, between 0 and 9 inclusive\ntype Units is integer, between 0 and 9 inclusive\n")
        self.edit("commerce.goethe", "define available(stock) : Count", "define available(stock) : Units")
        self.assert_reference()

    def test_field_path_is_typed_through_the_parameter(self):
        text = "\ndefine on_hand_of(stock) : {}\n  is stock.on_hand\n"
        self.write("commerce.goethe", self.read("commerce.goethe") + text.format("Count"))
        self.assert_reference()
        self.write("commerce.goethe", self.read("commerce.goethe").replace(text.format("Count"), text.format("yes or no")))
        code, out = self.check()
        self.assert_error(out, code, "정의 on_hand_of: 결과 타입 yes or no 은(는) 조건(yes or no)인데 본문은 수입니다")

    def test_call_body_takes_the_kind_of_the_called_define(self):
        self.write("commerce.goethe", self.read("commerce.goethe")
                   + "\ndefine fits(order) : Count\n  is all_lines_fit(order: order)\n")
        code, out = self.check()
        self.assert_error(out, code, "정의 fits: 결과 타입 Count 은(는) 수인데 본문은 조건(yes or no)입니다")

    def test_unknown_body_kind_is_not_judged(self):
        # 옛 꼴은 본문의 종류를 알 수 없으면(타입을 정하지 않은 변수) 판정하지 않고 통과했다. 새 꼴에서는 엔티티가 아닌
        # 매개변수가 그 자체로 오류(define-param, 결정 103)라 그런 본문을 적을 수 없다. 결과 타입의 오류로 읽지 않는다
        self.write("commerce.goethe", self.read("commerce.goethe") + "\ndefine same(x) : Count\n  is x\n")
        code, out = self.check()
        self.assert_error(out, code, "정의 same 의 매개변수 x: x 은(는) 엔티티의 이름이 아니고 타입도 적지 않았습니다")
        self.assertNotIn("결과 타입", out)

    def test_define_without_result_type_is_read_as_before(self):
        # 옛 꼴은 결과 타입을 적지 않은 정의를 예전처럼 읽었다. 새 꼴의 define 줄은 결과 타입을 적어야 한다(define-form)
        self.edit("commerce.goethe", "define available(stock) : Count", "define available(stock)")
        code, doc = self.check_json()
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual((d["code"], d["params"]["text"]), ("define-form", "define available(stock)"))

    def read(self, name):
        with open(os.path.join(self.dir, name), encoding="utf-8") as fh:
            return fh.read()


class OwnerTest(FixVocab):
    """(나) 어휘 머리의 owner. 예전에는 owner: robot 도 아무 말 없이 통과했다(e6)."""

    def test_e6_owner_robot(self):
        self.use("commerce_owner_robot.goethe")
        code, out = self.check()
        self.assert_error(out, code, "오류: commerce.goethe:1: 어휘 Commerce 의 owner 가 robot 입니다. "
                                     "어휘는 사람이 문장마다 확정하므로 owner: human 이어야 합니다")

    def test_e6_json(self):
        self.use("commerce_owner_robot.goethe")
        code, doc = self.check_json()
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual(d["code"], "vocabulary-owner")
        self.assertEqual(d["location"]["line"], 1)

    def test_owner_ai(self):
        self.edit("commerce.goethe", "owner: human", "owner: ai")
        code, out = self.check()
        self.assert_error(out, code, "어휘 Commerce 의 owner 가 ai 입니다")

    def test_empty_owner(self):
        # 새 꼴의 머리줄은 owner: 뒤에 grammar: 2 가 있다. 빈 owner: 를 그 앞에 두면 검사기가 grammar: 를 owner 의 값으로
        # 읽으므로(C-37 사의 이전에서 넘긴 것), 빈 owner: 를 줄의 끝에 둔다
        self.edit("commerce.goethe", "owner: human  grammar: 2", "grammar: 2  owner:")
        code, out = self.check()
        self.assert_error(out, code, "어휘 Commerce 의 owner 가 (빈칸) 입니다")

    def test_every_owner_on_the_header_is_read(self):
        self.edit("commerce.goethe", "owner: human", "owner: human owner: robot")
        code, out = self.check()
        self.assert_error(out, code, "어휘 Commerce 의 owner 가 robot 입니다")

    def test_vocabulary_without_owner_is_read_as_before(self):
        # owner 를 적지 않은 어휘(시험 자료의 몇 어휘)는 예전처럼 읽는다. 적은 owner 만 본다
        self.edit("commerce.goethe", "vocabulary Commerce                          owner: human",
                  "vocabulary Commerce")
        self.assert_reference()


class HiddenDefaultsTest(FixVocab):
    """(다) 어휘가 선언하지 않은 것을 검사기가 두지 않는다. 예전에는 PRELUDE 의 Stock, OrderLine 과
    대상 엔티티의 'lines : list of OrderLine' 이 어떤 어휘에나 끼어들었다(x2)."""

    def test_x2_undeclared_stock_is_an_unknown_name(self):
        self.use_dir("library")
        code, out = self.check("lend.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("알 수 없는 이름: stocks", out)
        self.assertNotIn("결과: 통과", out)

    def test_x2_undeclared_lines_take_no_items(self):
        # 예전에는 'lines' 가 끼어들어 이 줄을 주문 줄로 읽고 "범위에 없는 재고 A" 라고 했다
        self.use_dir("library_items")
        code, out = self.check("lend.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: small.world:2: 세계 파일을 해석하지 못했습니다: loan l1: A x 1 "
                      "(Loan 에 '<이름> x <수>' 항목을 받을 목록 필드가 하나 있어야 합니다)", out)
        self.assertNotIn("재고", out.split("\n", 1)[1])

    def test_library_without_stock_passes(self):
        self.use_dir("library_items")
        self.write("small.world", "world small\n  loan l1: -\n  loan l2: -\n")
        code, out = self.check("lend.goethe")
        self.assertEqual(code, 0, out)

    def test_undeclared_stock_entity_is_not_supplied(self):
        # Commerce 에서 entity Stock 을 지우면 검사기가 대신 두지 않는다. 범위의 stock 줄부터 읽히지 않는다
        self.edit("commerce.goethe", "-- 재고. SKU마다 하나.\nentity Stock\n  sku          : Sku\n  on_hand      : Count\n"
                  "  reserved     : Count (changes)\n  max_per_line : Count\n\n", "")
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("세계 파일을 해석하지 못했습니다: stock A: on_hand 3", out)

    def test_undeclared_order_line_is_not_supplied(self):
        # P-06 뒤로 줄 엔티티의 이름이 OrderLine 에서 Line 으로 바뀌었다
        self.edit("commerce.goethe", "-- 장바구니, 주문서, 주문이 함께 쓰는 줄.\nentity Line\n  sku      : Sku\n  quantity : Count\n\n", "")
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("어휘의 필드 lines 이(가) 가리키는 엔티티 Line 이(가) 어휘에 없습니다", out)

    def test_undeclared_lines_field_is_not_supplied(self):
        self.edit("commerce.goethe", "  lines    : list of Line\n", "")
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("Order 에 '<이름> x <수>' 항목을 받을 목록 필드가 하나 있어야 합니다", out)

    def test_implementation_sees_no_hidden_list(self):
        # 구현에 넘기는 범위(world["entities"])에도 끼어든 목록 필드가 없다. 예전에는 숨겨서 넘겼다
        self.use_dir("library")
        with open(os.path.join(self.dir, "lend.goethe"), encoding="utf-8") as fh:      # 없는 모음 stocks 는 읽을 때의 오류다(결정 403)
            text = fh.read()
        self.assertEqual(text.count("  I1  for every stock in stocks: stock.reserved at most stock.on_hand\n"), 1)
        self.write("lend.goethe", text.replace("for every stock in stocks: stock.reserved at most stock.on_hand",
                                               "for every loan in loans: loan.state is one of Free, Active, Returned"))
        probe = ("import json\nfrom goethe_lang import syntax\nfrom goethe_lang.impl import world_dict\n"
                 "v, f, w = syntax.load('lend.goethe')\n"
                 "print(json.dumps([sorted(v.entities), [n for n, _ in v.entities['Loan'].fields],"
                 " world_dict(v, w)['entities']]))\n")
        self.write("probe.py", probe)
        p = subprocess.run([sys.executable, "probe.py"], cwd=self.dir, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8"))
        self.assertEqual(json.loads(p.stdout.decode("utf-8")),
                         [["Loan"], ["state"], {"Loan": {"l1": {}, "l2": {}}}])


class SecondEffectTest(FixVocab):
    """(라) 사건의 둘째 effect: 줄. 예전에는 첫째를 말없이 덮고 기능의 위반으로 실패했다(x1)."""

    def test_x1_second_effect_line(self):
        self.use("commerce_two_effects.goethe")
        code, out = self.check()
        self.assert_error(out, code, "오류: commerce.goethe:63: 사건 StockReserved 에 effect: 줄이 둘 이상 있습니다. "
                                     "사건 하나에는 효과를 하나만 적을 수 있습니다: "
                                     "stock of line.sku reserved increases by 0")
        for word in ("[L1]", "[I2]", "공허함", "충돌"):
            self.assertNotIn(word, out)

    def test_x1_json(self):
        self.use("commerce_two_effects.goethe")
        code, doc = self.check_json()
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual(d["code"], "effect-twice")
        self.assertEqual(d["location"]["line"], 63)

    def test_x1_other_vocabulary_errors_are_reported_together(self):
        # 둘째 effect 줄은 그 사건을 버리지 않으므로, 다른 오류와 함께 모두 보인다
        self.use("commerce_two_effects.goethe")
        self.edit("commerce.goethe", "owner: human", "owner: robot")
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("owner 가 robot", out)
        self.assertIn("effect: 줄이 둘 이상", out)
        self.assertNotIn("StockReserved 이(가)", out)


if __name__ == "__main__":
    unittest.main()
