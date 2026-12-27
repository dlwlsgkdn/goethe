# -*- coding: utf-8 -*-
"""C-06: 주문 접수가 아닌 도메인의 시험 자료로 검사기의 다섯 명령을 돌린다.

  cd goethe-lang
  python3 -m unittest tests.test_c06_domains

자료는 fixtures/ 의 세 폴더다. 원형은 goethe-playground/research/generalized-examples/ 에 있다.
  approval  문서 승인 (entity Document)
  booking   회의실 예약 (entity Room, entity Reservation, 정적 필드와 엔티티를 가리키는 필드)
  ticket    엔티티 이름을 바꾼 주문 접수 (entity Ticket). 출력이 prototype 의 주문 접수와 같아야 한다

사례마다 prototype/ 을 적합성 묶음과 같은 방식으로 임시 폴더에 복사하고, 그 위에 자료 폴더의 파일을 덮어 놓는다.
"""
import os
import shutil
import tempfile
import unittest

from tests.conformance import copy_prototype, read_expected, run_goethe

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")
CONFORMANCE = os.path.join(HERE, "conformance")


class Domain(unittest.TestCase):
    domain = None

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c06-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        copy_prototype(self.dir)
        if self.domain:
            src = os.path.join(FIXTURES, self.domain)
            for fn in sorted(os.listdir(src)):
                shutil.copy(os.path.join(src, fn), self.dir)

    def run_goethe(self, line):
        code, out, err = run_goethe(self.dir, line)
        self.assertNotIn("Traceback", err, err)
        return code, out

    def write(self, name, text):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def edit(self, name, old, new):
        with open(os.path.join(self.dir, name), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        self.write(name, text.replace(old, new, 1))


class ApprovalTest(Domain):
    domain = "approval"

    def test_check_passes(self):
        code, out = self.run_goethe("check approve_doc.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 64개", out)
        self.assertIn("결과: 통과. 'checked up to docs'", out)

    def test_implementation_matches(self):
        code, out = self.run_goethe("test approve_doc.goethe --impl document_service.py")
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 통과.", out)

    def test_buggy_implementation_is_caught(self):
        code, out = self.run_goethe("test approve_doc.goethe --impl document_service_buggy.py")
        self.assertEqual(code, 1, out)
        self.assertIn("불일치 발견", out)
        self.assertIn("ReviewTimeout(d1)", out)

    def test_questions_run(self):
        code, out = self.run_goethe("questions approve_doc.goethe")
        self.assertEqual(code, 0, out)
        # C-20 비교(발견 6): 변이 연산자를 넓혀 변이 3개에서 16개, 질문 0개에서 1개가 되었다
        self.assertIn("변이 16개", out)
        self.assertIn("사람이 답해야 하는 질문 1개", out)

    def test_monitor_records_evidence(self):
        code, out = self.run_goethe("monitor approve_doc.goethe approval_ok.jsonl")
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 통과. 'monitored' 증거를 장부에 기록했습니다.", out)

    def test_monitor_finds_late_review(self):
        code, out = self.run_goethe("monitor approve_doc.goethe approval_late.jsonl")
        self.assertEqual(code, 1, out)
        self.assertIn("기한 L1 위반: d1", out)

    def test_audit_after_all_evidence(self):
        for line in ("check approve_doc.goethe", "test approve_doc.goethe --impl document_service.py",
                     "monitor approve_doc.goethe approval_ok.jsonl"):
            self.assertEqual(self.run_goethe(line)[0], 0, line)
        code, out = self.run_goethe("audit approve_doc.goethe")
        self.assertNotIn("미달  [", out)
        # 승인되지 않은 진술이라 감사는 실패로 끝난다. 요구 증거는 모두 갖췄다.
        # 결과 줄은 실패의 이유를 적는다(C-20 증거. 예전에는 "요구 증거 미달 0건.").
        self.assertIn("주의  승인되지 않은 진술입니다.", out)
        self.assertIn("결과: 실패. 승인되지 않은 진술입니다.", out)
        self.assertEqual(code, 1, out)


class BookingTest(Domain):
    domain = "booking"

    def test_check_passes(self):
        code, out = self.run_goethe("check reserve_room.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 4352개", out)

    def test_missing_row_is_reported(self):
        code, out = self.run_goethe("check rr_missing.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("빈칸: 상태 Held 에서 사건 Confirm 에 대한 행이 없습니다", out)

    def test_questions_leave_three(self):
        # questions 의 출력은 적합성 사례 c06-booking-questions 가 고정한다. 시험을 가볍게 하려고 그 기대 출력을 읽는다
        # (C-20 비교에서 변이가 37개로 늘어 이 기능의 questions 가 몇 초 걸린다)
        out, code = read_expected(os.path.join(CONFORMANCE, "c06-booking-questions"))
        self.assertEqual(code, 0, out)
        self.assertIn("사람이 답해야 하는 질문 10개", out)   # C-20 비교(발견 6): 연산자를 넓히기 전에는 3개
        self.assertIn("[r1: room R1, slot 9, party 3]", out)

    def test_diff_finds_behaviour_change(self):
        code, out = self.run_goethe("diff reserve_room.goethe reserve_room_v2.goethe")
        self.assertIn("r1: Held → Cancelled, emits HoldReleased(r1)  (lifecycle #7)", out)
        self.assertIn("판정: 동작 또는 보증이 달라졌습니다", out)

    def test_implementation_matches(self):
        code, out = self.run_goethe("test reserve_room.goethe --impl reservation_service.py")
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 통과.", out)

    def test_monitor_records_evidence(self):
        code, out = self.run_goethe("monitor reserve_room.goethe booking_ok.jsonl")
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 통과. 'monitored' 증거를 장부에 기록했습니다.", out)

    def test_audit_runs(self):
        for line in ("check reserve_room.goethe", "test reserve_room.goethe --impl reservation_service.py",
                     "monitor reserve_room.goethe booking_ok.jsonl"):
            self.assertEqual(self.run_goethe(line)[0], 0, line)
        code, out = self.run_goethe("audit reserve_room.goethe")
        self.assertIn("결과: 실패. 승인되지 않은 진술입니다.", out)   # C-20 증거: 실패의 이유를 적는다

    def test_capacity_is_read_from_the_world(self):
        # 방 R2 의 정원을 넉넉히 하면 r3 도 잡히므로, 정원에 막히는 경우를 가리키는 행 #2 가 r3 에서는 쓰이지 않는다.
        # 같은 방 같은 시간의 r2 가 여전히 #2 를 쓰므로 check 는 통과하고, 도달하는 상태가 달라진다.
        # 1단계의 사: 새 꼴의 Count 는 0~10 이라(소유자가 2026-12-12에 확정한 값, 결정 216) 정원을 12 가 아니라 10 으로 넉넉히 한다
        self.edit("small.world", "room R2: capacity 8", "room R2: capacity 10")
        code, out = self.run_goethe("check reserve_room.goethe")
        self.assertEqual(code, 0, out)
        self.assertNotIn("도달 가능한 상태 4352개", out)


class TicketTest(Domain):
    """엔티티 이름만 바꾼 주문 접수. 검사기의 출력이 prototype 의 주문 접수와 글자까지 같아야 한다.

    이 도메인의 어휘는 내보내는 사건 다섯을 선언하지 않으므로, 어휘에 없는 emitted 사건을 대는 주의 한 줄(결정 361, C-66)이
    맨 앞에 더 있다(prototype 의 어휘는 C-67 이 모두 선언했다, 결정 380). 그 줄은 test_undeclared_events 가 보고, 나머지 줄을
    글자까지 견준다. 쓰지 않는 어휘의 선언을 알리는 참고(결정 367)는 두 어휘의 줄이 달라서 뺀다."""
    domain = "ticket"
    UNDECLARED = "주의: place_order.goethe:14: observes 의 emitted 에 적은 "

    def rest(self, out):
        """어휘에 없는 emitted 사건의 주의 한 줄을 뺀 출력. 그 줄은 늘 맨 앞이고 빈 줄이 따른다."""
        first, rest = out.split("\n\n", 1)
        self.assertTrue(first.startswith(self.UNDECLARED), out)
        self.assertNotIn(self.UNDECLARED, rest)
        return self.without_unused(rest)

    def without_unused(self, out):
        return "\n".join(ln for ln in out.split("\n") if not ln.startswith("  참고  어휘 Commerce 에서 "))

    def test_undeclared_events(self):
        names = "PaymentRequested, OrderRejected, OrderConfirmed, RefundRequested, AssumptionAlert 은(는) 어휘 Commerce 에"
        self.assertIn(names, self.run_goethe("check place_order.goethe")[1])
        self.assertNotIn("선언되어 있지 않습니다", self.reference("check place_order.goethe")[1])

    def reference(self, line):
        work = tempfile.mkdtemp(prefix="goethe-c06-ref-")
        self.addCleanup(shutil.rmtree, work, True)
        copy_prototype(work)
        code, out, _ = run_goethe(work, line)
        return code, out

    def assert_same_as_reference(self, line):
        code, out = self.run_goethe(line)
        want_code, want = self.reference(line)
        self.assertEqual((code, self.rest(out)), (want_code, self.without_unused(want)))
        return code, out

    def test_check_same_as_place_order(self):
        code, out = self.assert_same_as_reference("check place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)

    def test_implementation_same_as_place_order(self):
        # prototype 의 order_service.py 를 그대로 쓴다. 예전 꼴의 접점(world["orders"], order_state, reserved)도 받는다.
        code, out = self.assert_same_as_reference("test place_order.goethe --impl order_service.py")
        self.assertEqual(code, 0, out)

    def test_questions_same_as_place_order(self):
        # 기준(prototype 의 place_order)의 questions 출력은 적합성 사례 c01-demo-5-questions 가 고정한다. questions 를
        # 두 번 돌리지 않으려고 그 기대 출력과 견준다(C-20 비교에서 변이가 34개로 늘어 시험이 느려졌다)
        code, out = self.run_goethe("questions place_order.goethe")
        want, want_code = read_expected(os.path.join(CONFORMANCE, "c01-demo-5-questions"))
        self.assertEqual((code, self.rest(out)), (want_code, self.without_unused(want)))

    def test_monitor_same_as_place_order(self):
        # 기록 형식 2판(C-37 사)의 args 는 사건의 매개변수 이름을 열쇠로 쓴다. 이 기능의 사건은 매개변수가 ticket 이므로
        # prototype 의 로그에서 열쇠 "order" 를 "ticket" 으로 바꾼 같은 로그를 읽는다(예전 1판은 "order" 열쇠를 대상의
        # 인스턴스로 읽었다).
        with open(os.path.join(self.dir, "log_late.jsonl"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('"order": ', text)
        self.write("log_late.jsonl", text.replace('"order": ', '"ticket": '))
        self.assert_same_as_reference("monitor place_order.goethe log_late.jsonl")


class EntityTest(Domain):
    """엔티티를 어휘에서 읽으면서 달라지는 오류. 모두 Traceback 이 아니라 '오류:' 한 줄과 종료 코드 2다."""

    def test_lifecycle_subject_must_be_in_vocabulary(self):
        self.edit("place_order.goethe", "lifecycle Order.state", "lifecycle Ticket.state")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: place_order.goethe:18: lifecycle 의 대상 Ticket.state 이(가) 어휘에 없습니다", out)

    def test_world_field_must_be_in_vocabulary(self):
        self.edit("small.world", "stock A: on_hand 3", "stock A: onhand 3")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("onhand", out)

    def test_world_kind_must_be_in_vocabulary(self):
        self.edit("small.world", "  order o3: checkout k3, A x 2\n", "  order o3: checkout k3, A x 2\n  customer c1: vip\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: small.world:13: 세계 파일을 해석하지 못했습니다: customer c1: vip", out)

    def test_world_quantity_must_be_a_number(self):
        self.edit("small.world", "order o2: checkout k2, A x 1", "order o2: checkout k2, A x one")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)

    def test_static_field_of_the_subject(self):
        # 생애 주기 대상의 정적 필드(금액)를 조건에 쓴다. 범위 파일에 줄 항목과 필드를 함께 적는다.
        # C-37 사: 새 꼴의 Count 는 0~9 라 금액은 Money 로 적고, I6~I10 이 있어 문장 번호는 I11 이다.
        self.edit("commerce.goethe", "  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n",
                  "  total    : Money\n  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n")
        self.edit("place_order.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I11 for every order in orders in Paid: order.total at least 5000\n"
                  "      requires checked\n\nwithin")
        self.write("small.world", "world small\n  stock A: on_hand 3, max_per_line 2\n  stock B: on_hand 1, max_per_line 1\n"
                   "  cart c1: state Frozen, A x 2, B x 1\n  cart c2: state Frozen, A x 2\n"
                   "  checkout k1: state Open, cart c1, A x 2, B x 1\n  checkout k2: state Open, cart c1, A x 1\n"
                   "  checkout k3: state Open, cart c2, A x 2\n"
                   "  order o1: checkout k1, A x 2, B x 1, total 30000\n  order o2: checkout k2, A x 1, total 5000\n"
                   "  order o3: checkout k3, A x 2, total 20000\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)
        self.edit("small.world", "total 5000", "total 4000")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[I11] 불변식이 깨집니다", out)

    def test_effect_on_a_declared_field(self):
        # 사건의 효과가 Stock.reserved 가 아닌, 어휘에 선언한 다른 숫자 필드를 바꾼다.
        # C-37 사: 새 꼴에서 효과가 바꾸는 필드에는 (changes) 를 적고, I6~I10 이 있어 문장 번호는 I11 이다.
        self.edit("commerce.goethe", "  reserved     : Count (changes)\n",
                  "  reserved     : Count (changes)\n  held         : Count (changes)\n")
        self.edit("commerce.goethe", "event PaymentRequested(order)\n",
                  "event PaymentRequested(order)\n  effect: stock of A held increases by 1\n")
        self.edit("place_order.goethe", "\n  state    : ", "\n  state    : Stock.held, ")
        self.edit("place_order.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I11 for every stock in stocks: stock.held at most 3\n"
                  "      requires checked\n\nwithin")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        # 주문 셋이 모두 결제를 요청하면 A 의 held 는 3 이 된다. 1 을 넘으면 깨진다고 쓰면 그 시나리오가 나온다.
        self.edit("place_order.goethe", "stock.held at most 3", "stock.held at most 1")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[I11] 불변식이 깨집니다", out)
        self.assertIn("시나리오: Submit(o1) → Submit(o2)", out)


class EntityEdgeTest(Domain):
    """독립 검토(PR #17)가 작은 변형으로 찾은 구멍. 고친 뒤에 남기는 회귀 시험이다."""

    def check_like_reference(self):
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)

    def test_type_with_constraint_is_numeric(self):
        # C-37 사: 새 꼴의 필드 줄은 '<이름> : <타입>' 이고 제약은 타입 선언에 적는다. 예전의 'Count, at least 0' 은
        # 이제 어휘의 줄 오류이므로, 제약을 단 다른 이름의 수 타입을 선언해 그 필드도 수로 읽는지 본다.
        self.edit("commerce.goethe", "type Count is integer, between 0 and 9 inclusive\n",
                  "type Count is integer, between 0 and 9 inclusive\ntype Shelf is integer, between 0 and 5 inclusive\n")
        self.edit("commerce.goethe", "  on_hand      : Count\n", "  on_hand      : Shelf\n")
        self.check_like_reference()

    def test_list_field_named_like_a_plural(self):
        # 줄 엔티티의 이름이 Line 이면 복수형 lines 가 목록 필드 lines 와 겹친다. 'lines of' 는 목록이다.
        # 예전에는 OrderLine 을 Line 으로 바꿔 보았다. P-06 뒤로 예시 어휘의 줄 엔티티가 Line 이어서 그대로 본다.
        with open(os.path.join(self.dir, "commerce.goethe"), encoding="utf-8") as fh:
            self.assertIn("entity Line\n", fh.read())
        self.check_like_reference()

    def test_item_fields_are_read_by_kind(self):
        self.edit("commerce.goethe", "  sku      : Sku\n  quantity : Count\n", "  quantity : Count\n  sku      : Sku\n")
        self.check_like_reference()

    def test_list_on_another_entity(self):
        self.edit("commerce.goethe", "-- 재고. SKU마다 하나.\nentity Stock\n",
                  "entity Cell\n  label : Sku\n  size  : Count\n\nentity Shelf\n  slots : list of Cell\n\n"
                  "-- 재고. SKU마다 하나.\nentity Stock\n")
        self.edit("small.world", "  stock B: on_hand 1, max_per_line 1\n",
                  "  stock B: on_hand 1, max_per_line 1\n  shelf s1: c x 2, d x 1\n")
        self.edit("place_order.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I11 for every x in slots of shelfs: x.size at least 1\n"
                  "      requires checked\n\nwithin")
        self.check_like_reference()

    def test_no_fallback_stock(self):
        # 예전에는 어휘가 선언하지 않은 Stock, OrderLine 과 lines 를 검사기가 두어(ir.PRELUDE) 이 어휘가 통과했다.
        # 2026-11-24의 소유자 결정으로 없앴다. 선언하지 않은 것을 쓰면 오류다(tests/test_fix_vocab.py).
        with open(os.path.join(self.dir, "commerce.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        # P-06 뒤로 Line 을 쓰는 Cart, Checkout 과 Order.checkout 도 함께 뺀다. 남는 것은 lines 가 없는 Order 와 정의다
        order = "-- 주문\nentity Order\n  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n\n"
        text = text[:text.index("-- 재고.")] + order + text[text.index("define available"):text.index("-- 사건이")]
        self.write("commerce.goethe", text)
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        # C-37 사: 새 꼴은 정의의 매개변수를 엔티티 이름으로 읽으므로 선언하지 않은 stock 이 먼저 걸리고,
        # 선언하지 않은 lines 를 도는 정의는 예전처럼 식의 해석 오류다
        self.assertIn("오류: commerce.goethe:10: 정의 available 의 매개변수 stock: stock 은(는) 엔티티의 이름이 아니고", out)
        self.assertIn("오류: commerce.goethe:19: 식을 해석하지 못했습니다", out)


class BookingEffectTest(Domain):
    domain = "booking"

    def setUp(self):
        super().setUp()
        # 방을 가리키는 필드를 거쳐 방의 수 필드를 바꾸는 효과. 1단계의 사: 새 꼴은 효과가 바꾸는 필드에 (changes)를 적고
        # (결정 135), 효과 대상은 <엔티티> of 로 찾는다
        self.edit("booking.goethe", "entity Room\n  capacity : Count\n",
                  "entity Room\n  capacity : Count\n  held     : Count (changes)\n")
        self.write("booking.goethe", open(os.path.join(self.dir, "booking.goethe"), encoding="utf-8").read()
                   + "\nevent HoldPlaced(reservation)\n  effect: room of reservation.room held increases by 1\n")
        self.edit("reserve_room.goethe", "\n  state    : ", "\n  state    : Room.held, ")
        self.edit("reserve_room.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I5  for every room in rooms: room.held at most 2\n"
                  "      requires checked\n\nwithin")

    def test_effect_through_a_reference(self):
        code, out = self.run_goethe("check reserve_room.goethe")
        self.assertEqual(code, 0, out)

    def test_legacy_observe_must_report_other_fields(self):
        # 예전 꼴(order_state, reserved)로 답하는 구현도 Room.held 를 견준다. 빼먹으면 통과가 아니다.
        self.write("legacy_service.py",
                   "from reservation_service import Service as _S\n\n\n"
                   "class Service(_S):\n"
                   "    def observe(self):\n"
                   "        return {'order_state': super().observe()['Reservation.state'], 'reserved': {}}\n")
        code, out = self.run_goethe("test reserve_room.goethe --impl legacy_service.py")
        self.assertEqual(code, 1, out)
        self.assertIn("Room.held None", out)


if __name__ == "__main__":
    unittest.main()
