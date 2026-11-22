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

from tests.conformance import copy_prototype, run_goethe

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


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
        self.assertIn("변이 3개", out)
        self.assertIn("사람이 답해야 하는 질문 0개", out)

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
        self.assertNotIn("미달", out)
        # 승인되지 않은 진술이라 감사는 실패로 끝난다. 요구 증거는 모두 갖췄다.
        self.assertIn("주의  승인되지 않은 진술입니다.", out)
        self.assertIn("결과: 실패. 요구 증거 미달 0건.", out)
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
        code, out = self.run_goethe("questions reserve_room.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("사람이 답해야 하는 질문 3개", out)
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
        self.assertIn("결과: 실패. 요구 증거 미달 0건.", out)

    def test_capacity_is_read_from_the_world(self):
        # 방 R2 의 정원을 넉넉히 하면 r3 도 잡히므로, 정원에 막히는 경우를 가리키는 행 #2 가 r3 에서는 쓰이지 않는다.
        # 같은 방 같은 시간의 r2 가 여전히 #2 를 쓰므로 check 는 통과하고, 도달하는 상태가 달라진다.
        self.edit("small.world", "room R2: capacity 8", "room R2: capacity 12")
        code, out = self.run_goethe("check reserve_room.goethe")
        self.assertEqual(code, 0, out)
        self.assertNotIn("도달 가능한 상태 4352개", out)


class TicketTest(Domain):
    """엔티티 이름만 바꾼 주문 접수. 검사기의 출력이 prototype 의 주문 접수와 글자까지 같아야 한다."""
    domain = "ticket"

    def reference(self, line):
        work = tempfile.mkdtemp(prefix="goethe-c06-ref-")
        self.addCleanup(shutil.rmtree, work, True)
        copy_prototype(work)
        code, out, _ = run_goethe(work, line)
        return code, out

    def assert_same_as_reference(self, line):
        code, out = self.run_goethe(line)
        self.assertEqual((code, out), self.reference(line))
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
        self.assert_same_as_reference("questions place_order.goethe")

    def test_monitor_same_as_place_order(self):
        # 로그의 "order" 열쇠를 생애 주기 대상(ticket)의 인스턴스로 읽는다.
        self.assert_same_as_reference("monitor place_order.goethe log_late.jsonl")


class EntityTest(Domain):
    """엔티티를 어휘에서 읽으면서 달라지는 오류. 모두 Traceback 이 아니라 '오류:' 한 줄과 종료 코드 2다."""

    def test_lifecycle_subject_must_be_in_vocabulary(self):
        self.edit("place_order.goethe", "lifecycle Order.state", "lifecycle Ticket.state")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: lifecycle 의 대상 Ticket.state 이(가) 어휘에 없습니다", out)

    def test_world_field_must_be_in_vocabulary(self):
        self.edit("small.world", "stock A: on_hand 3", "stock A: onhand 3")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("onhand", out)

    def test_world_kind_must_be_in_vocabulary(self):
        self.edit("small.world", "  order o3: A x 2\n", "  order o3: A x 2\n  customer c1: vip\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: 세계 파일을 해석하지 못했습니다: customer c1: vip", out)

    def test_world_quantity_must_be_a_number(self):
        self.edit("small.world", "order o2: A x 1", "order o2: A x one")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 2, out)

    def test_static_field_of_the_subject(self):
        # 생애 주기 대상의 정적 필드(금액)를 조건에 쓴다. 범위 파일에 줄 항목과 필드를 함께 적는다.
        self.edit("commerce.goethe", "  state : one of Draft, AwaitingPayment, Paid, Cancelled\n",
                  "  total : Count\n  state : one of Draft, AwaitingPayment, Paid, Cancelled\n")
        self.edit("place_order.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I6  for every order in orders in Paid: order.total at least 5000\n"
                  "      requires checked\n\nwithin")
        self.write("small.world", "world small\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
                   "  order o1: A x 2, B x 1, total 30000\n  order o2: A x 1, total 5000\n"
                   "  order o3: A x 2, total 20000\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)
        self.edit("small.world", "total 5000", "total 4000")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[I6] 불변식이 깨집니다", out)

    def test_effect_on_a_declared_field(self):
        # 사건의 효과가 Stock.reserved 가 아닌, 어휘에 선언한 다른 숫자 필드를 바꾼다.
        self.edit("commerce.goethe", "  reserved : Count\n", "  reserved : Count\n  held     : Count\n")
        self.edit("commerce.goethe", "  effect: stock of line.sku reserved increases by line.quantity",
                  "  effect: stock of line.sku reserved increases by line.quantity\n\n"
                  "event PaymentRequested(order)\n"
                  "  effect: stock of A held increases by 1")
        self.edit("place_order.goethe", "      requires checked\n\nwithin",
                  "      requires checked\n  I6  for every stock in stocks: stock.held at most 3\n"
                  "      requires checked\n\nwithin")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        # 주문 셋이 모두 결제를 요청하면 A 의 held 는 3 이 된다. 1 을 넘으면 깨진다고 쓰면 그 시나리오가 나온다.
        self.edit("place_order.goethe", "stock.held at most 3", "stock.held at most 1")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[I6] 불변식이 깨집니다", out)
        self.assertIn("시나리오: Submit(o1) → Submit(o2)", out)


if __name__ == "__main__":
    unittest.main()
