# -*- coding: utf-8 -*-
"""within 의 시간 단위(C-31, 결정 88).

  cd goethe-lang
  python3 -m unittest tests.test_c31_within

결정 88의 여섯을 지킨다.
  1. 단위는 seconds, minutes, hours, days, weeks 다섯으로 닫는다.
  2. 표준형은 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴이고, 표준형이 아니면 읽을 때의 오류다.
  3. 단위 낱말은 수가 1이어도 복수다. 단수는 받지 않는다.
  4. diff 가 기한을 초로 견주고, 늘어난 기한을 약화로 본다. 줄어든 기한은 지금처럼 '변경'이다.
  5. monitor 와 check 의 메시지는 기한을 진술에 쓴 단위로 보인다.
  6. diff 는 옛 쪽에 한해 옛 글(표준형이 아닌 초)을 읽고, 초가 같으면 단위만 바뀐 것으로 보아 재승인을 요구하지 않는다.
같은 실험을 적합성 사례 c31-* 가 출력째로 고정한다.
"""
import json
import os
import sys
import unittest

from tests import conformance
from tests.test_c06_domains import Domain

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import syntax  # noqa: E402

L1 = "L1  within 35 seconds of PaymentRequested(order)"


class CanonicalTest(unittest.TestCase):
    """표준형의 셈(결정 88의 1, 2)."""

    def test_the_four_examples_of_decision_88(self):
        for seconds, want in ((1209600, (2, "weeks")), (259200, (3, "days")), (60, (1, "minutes")),
                              (35, (35, "seconds"))):
            self.assertEqual(syntax.canonical_deadline(seconds), want, seconds)

    def test_largest_unit_that_divides_without_remainder(self):
        for seconds, want in ((5400, (90, "minutes")), (3600, (1, "hours")), (90000, (25, "hours")),
                              (86400, (1, "days")), (604800, (1, "weeks")), (1, (1, "seconds"))):
            self.assertEqual(syntax.canonical_deadline(seconds), want, seconds)

    def test_units_are_closed_at_five(self):
        self.assertEqual([u for u, _ in syntax.UNITS], ["weeks", "days", "hours", "minutes", "seconds"])


class Within(Domain):
    """주문 접수(prototype/place_order.goethe)의 L1 의 기한만 바꿔 본다."""

    def feature(self, name, deadline):
        with open(os.path.join(self.dir, "place_order.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(L1, text)
        self.write(name, text.replace(L1, f"L1  within {deadline} of PaymentRequested(order)", 1))
        return name

    def check_json(self, name):
        code, out = self.run_goethe(f"check {name} --json")
        res = json.loads(out)
        self.assertEqual(res["exit"], code)
        return res


class ReadTest(Within):
    """읽기(결정 88의 1~3)와 check 의 메시지(5)."""

    def test_every_unit_reads_in_canonical_form(self):
        for deadline in ("35 seconds", "1 minutes", "90 minutes", "1 hours", "25 hours", "1 days", "13 days",
                         "1 weeks", "2 weeks"):
            name = self.feature("w.goethe", deadline)
            code, out = self.run_goethe(f"check {name}")
            self.assertEqual(code, 0, f"{deadline}\n{out}")

    def test_non_canonical_form_is_an_error_that_shows_the_canonical_form(self):
        for deadline, canonical in (("60 seconds", "1 minutes"), ("172800 seconds", "2 days"),
                                    ("1209600 seconds", "2 weeks"), ("120 minutes", "2 hours"),
                                    ("24 hours", "1 days"), ("14 days", "2 weeks"), ("035 seconds", "35 seconds")):
            res = self.check_json(self.feature("w.goethe", deadline))
            self.assertEqual(res["exit"], 2, deadline)
            [d] = res["diagnostics"]
            self.assertEqual((d["code"], d["severity"], d["kind"]), ("within-unit", "error", "syntax"), deadline)
            self.assertEqual((d["location"]["section"], d["location"]["statement"], d["location"]["line"]),
                             ("within", "L1", 64))   # C-37 사: 목록 필드의 제약을 옮긴 I6~I10 만큼 아래로
            self.assertIn(f"within {deadline}", d["message"])
            self.assertIn(f"within {canonical}", d["message"])
            self.assertEqual(d["params"]["canonical"], f"within {canonical}")

    def test_singular_unit_is_an_error(self):
        for deadline, plural in (("1 minute", "minutes"), ("1 day", "days"), ("2 week", "weeks"),
                                 ("35 second", "seconds"), ("1 hour", "hours")):
            res = self.check_json(self.feature("w.goethe", deadline))
            [d] = res["diagnostics"]
            self.assertEqual((res["exit"], d["code"]), (2, "within-unit"), deadline)
            self.assertIn(plural, d["message"])
            self.assertEqual(d["params"]["unit"], deadline.split()[1])

    def test_a_word_that_is_not_a_unit_stays_a_form_error(self):
        # 다섯 밖의 낱말은 예전처럼 within-form 이고(c03-form-errors 의 'secs' 가 그 사례), C-112 부터 쓸 수 있는 단위를 말한다
        for deadline in ("35 secs", "1 months", "2 fortnights"):
            res = self.check_json(self.feature("w.goethe", deadline))
            [d] = res["diagnostics"]
            self.assertEqual((res["exit"], d["code"], d["message"]), (2, "within-form",
                             f"L1: 기한의 단위 {deadline.split()[1]} 은(는) 쓸 수 없습니다. 기한은 '<수> <단위>' 이고, 단위는 seconds, minutes, hours, "
                             "days, weeks 가운데 하나입니다"), deadline)

    def test_human_output_names_the_line_and_the_canonical_form(self):
        code, out = self.run_goethe(f"check {self.feature('w.goethe', '60 seconds')}")
        self.assertEqual(code, 2, out)
        self.assertIn("w.goethe:64", out)
        self.assertIn("L1: within 60 seconds 은(는) 표준형이 아닙니다. 표준형은 within 1 minutes 입니다", out)

    def test_other_commands_cannot_read_the_old_form_either(self):
        name = self.feature("w.goethe", "60 seconds")
        for cmd in (f"test {name} --impl order_service.py", f"questions {name}", f"monitor {name} log_late.jsonl",
                    f"audit {name}"):
            code, out = self.run_goethe(cmd)
            self.assertEqual(code, 2, f"{cmd}\n{out}")
            self.assertIn("표준형이 아닙니다", out, cmd)

    def test_the_ir_keeps_seconds_and_the_written_unit(self):
        name = self.feature("w.goethe", "2 days")
        _, feat, _ = syntax.load(os.path.join(self.dir, name))
        [w] = feat.within
        self.assertEqual((w["seconds"], w["amount"], w["unit"]), (172800, 2, "days"))


class DiffTest(Within):
    """diff 의 기한 견줌(결정 88의 4, 6)."""

    def diff(self, old, new, json_out=False):
        code, out = self.run_goethe(f"diff {old} {new}" + (" --json" if json_out else ""))
        if json_out:
            res = json.loads(out)
            self.assertEqual(res["exit"], code)
            return res
        verdict = [ln for ln in out.splitlines() if ln.startswith("판정:")]
        return code, out, verdict[0] if verdict else None

    def test_old_seconds_to_the_same_deadline_in_another_unit_is_equivalent(self):
        for old, new in (("60 seconds", "1 minutes"), ("172800 seconds", "2 days"), ("1209600 seconds", "2 weeks")):
            code, out, verdict = self.diff(self.feature("old.goethe", old), self.feature("new.goethe", new))
            self.assertEqual((code, verdict), (0, "판정: 동치"), out)
            self.assertIn("보증의 변화\n  없음", out)

    def test_extended_deadline_is_a_weakening(self):
        res = self.diff(self.feature("old.goethe", "1 minutes"), self.feature("new.goethe", "2 minutes"), True)
        self.assertEqual(res["exit"], 1)
        [d] = res["guarantees"]
        self.assertEqual((d["code"], d["label"], d["location"]["statement"]), ("deadline-extended", "약화", "L1"))
        self.assertEqual((d["params"]["before_seconds"], d["params"]["after_seconds"]), (60, 120))
        self.assertEqual(res["weakened"], ["L1"])
        code, out, verdict = self.diff("old.goethe", "new.goethe")
        self.assertIn("약화  L1: 기한이 늘었습니다: within 1 minutes → within 2 minutes", out)
        self.assertEqual(verdict, "판정: 보증이 약해졌습니다 (L1) (사람의 재승인이 필요합니다)")

    def test_extended_from_old_seconds_is_a_weakening_too(self):
        code, out, verdict = self.diff(self.feature("old.goethe", "120 seconds"), self.feature("new.goethe", "3 minutes"))
        self.assertEqual(code, 1, out)
        self.assertIn("약화  L1: 기한이 늘었습니다: within 120 seconds → within 3 minutes", out)

    def test_shortened_deadline_stays_a_change(self):
        code, out, verdict = self.diff(self.feature("old.goethe", "2 minutes"), self.feature("new.goethe", "1 minutes"))
        self.assertEqual((code, verdict), (0, "판정: 동작 또는 보증이 달라졌습니다 (사람의 재승인이 필요합니다)"), out)
        self.assertIn("변경  L1: 문장이 바뀌었습니다", out)
        self.assertNotIn("약화", out)

    def test_condition_change_is_still_a_change_with_or_without_the_deadline(self):
        old = self.feature("old.goethe", "1 minutes")
        self.edit("old.goethe", "order.state is one of Paid, Cancelled", "order.state is one of Paid, Cancelled, Draft")
        code, out, _ = self.diff(old, self.feature("new.goethe", "1 minutes"))
        self.assertIn("변경  L1: 문장이 바뀌었습니다", out)
        self.assertNotIn("약화", out)
        code, out, _ = self.diff(old, self.feature("new.goethe", "2 minutes"))
        self.assertIn("변경  L1: 문장이 바뀌었습니다", out)
        self.assertIn("약화  L1: 기한이 늘었습니다", out)
        self.assertEqual(code, 1, out)

    def test_old_form_on_the_new_side_is_an_error(self):
        res = self.diff(self.feature("old.goethe", "1 minutes"), self.feature("new.goethe", "60 seconds"), True)
        self.assertEqual(res["exit"], 2)
        found = [d for d in res["diagnostics"] if d["severity"] == "error"]
        self.assertEqual([d["code"] for d in found], ["within-unit"])
        self.assertEqual(found[0]["location"]["file"], "new.goethe")

    def test_old_side_reads_only_the_old_seconds_form(self):
        # 옛 글은 'within <n> seconds' 다. 다른 단위의 표준형이 아닌 꼴과 단수는 옛 쪽에서도 오류다
        for old in ("24 hours", "1 minute"):
            res = self.diff(self.feature("old.goethe", old), self.feature("new.goethe", "1 days"), True)
            self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"]]), (2, ["within-unit"]), old)


class MonitorTest(Within):
    """monitor 의 메시지(결정 88의 5)."""

    def test_deadline_is_shown_in_the_written_unit(self):
        # 기록 형식 2판의 줄(C-37 사). 목록의 항목(줄)은 필드의 사전으로 싣는다
        self.write("late.jsonl", "\n".join([
            '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Submit", "args": {"order": "o1"}}',
            '{"v": 2, "seq": 1, "t": 0, "dir": "out", "event": "StockReserved", '
            '"args": {"order": "o1", "line": {"sku": "A", "quantity": 2}}}',
            '{"v": 2, "seq": 2, "t": 0, "dir": "out", "event": "StockReserved", '
            '"args": {"order": "o1", "line": {"sku": "B", "quantity": 1}}}',
            '{"v": 2, "seq": 3, "t": 0, "dir": "out", "event": "PaymentRequested", "args": {"order": "o1"}}',
            '{"v": 2, "seq": 4, "t": 7300, "dir": "in", "event": "PaymentTimeout", "args": {"order": "o1"}}',
            '{"v": 2, "seq": 5, "t": 7300, "dir": "out", "event": "StockReleased", '
            '"args": {"order": "o1", "line": {"sku": "A", "quantity": 2}}}',
            '{"v": 2, "seq": 6, "t": 7300, "dir": "out", "event": "StockReleased", '
            '"args": {"order": "o1", "line": {"sku": "B", "quantity": 1}}}']) + "\n")
        for deadline, shown in (("2 hours", "2시간"), ("1 minutes", "1분"), ("3 days", None), ("35 seconds", "35초")):
            name = self.feature("w.goethe", deadline)
            code, out = self.run_goethe(f"monitor {name} late.jsonl --json")
            res = json.loads(out)
            missed = [d for d in res["diagnostics"] if d["code"] == "deadline-missed"]
            if shown is None:          # 3일(259200초)은 로그가 끝날 때까지 지나지 않는다
                self.assertEqual(missed, [], deadline)
                continue
            [d] = missed
            self.assertIn(f"에서 {shown} 뒤인 t=", d["message"])
            self.assertEqual(d["params"]["deadline"], shown)

    def test_seconds_message(self):
        code, out = self.run_goethe("monitor place_order.goethe log_late.jsonl")
        self.assertIn("기한 L1 위반: o1 의 PaymentRequested(t=0s)에서 35초 뒤인 t=35s, 곧 기한이 끝나는 때에 조건이 성립하지 "
                      "않습니다 (그때의 상태 AwaitingPayment)", out)

    def test_week_deadline(self):
        self.write("late.jsonl", "\n".join([
            '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Submit", "args": {"order": "o1"}}',
            '{"v": 2, "seq": 1, "t": 0, "dir": "out", "event": "StockReserved", '
            '"args": {"order": "o1", "line": {"sku": "A", "quantity": 2}}}',
            '{"v": 2, "seq": 2, "t": 0, "dir": "out", "event": "StockReserved", '
            '"args": {"order": "o1", "line": {"sku": "B", "quantity": 1}}}',
            '{"v": 2, "seq": 3, "t": 0, "dir": "out", "event": "PaymentRequested", "args": {"order": "o1"}}',
            '{"v": 2, "seq": 4, "t": 1300000, "dir": "in", "event": "PaymentTimeout", "args": {"order": "o1"}}'])
                   + "\n")
        code, out = self.run_goethe(f"monitor {self.feature('w.goethe', '2 weeks')} late.jsonl")
        self.assertIn("에서 2주 뒤인 t=1209600s, 곧 기한이 끝나는 때에 조건이 성립하지 않습니다 (그때의 상태 AwaitingPayment)", out)


if __name__ == "__main__":
    unittest.main()
