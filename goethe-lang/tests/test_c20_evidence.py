# -*- coding: utf-8 -*-
"""C-20 증거 단위: 평가 보고서 v0.1.0 의 발견 4 가운데 감사가 거짓 통과를 내던 자리.

  cd goethe-lang
  python3 -m unittest tests.test_c20_evidence

- 요구하는 증거(requires)가 없는 문장은 감사에서 충족이 아니라 미달이다.
- assumed 는 증거가 아니므로 감사 표에 충족이 아니라 신뢰(증거 없음)로 나온다.
- assumed 는 opaque 가정에만 요구할 수 있다(guide-ai.md 4절). 다른 문장에서는 미달이다.

발견 2 와 발견 4 의 나머지(소유자가 PR #20 에서 정함):
- 승인 기록은 기능 옆의 사람 소유 파일 <기능>.approval 이다. 해시가 지금과 다르면 감사는 실패한다.
  기록이 없는 승인은 P-10 까지 주의만 찍는다(ApprovalTest).
- 감사는 장부의 기계 증거를 믿지 않고 장부에 적힌 실행으로 다시 만들어 본다. 다시 만들지 못한 증거는
  무효다. 감사는 장부를 쓰지 않는다(LedgerTest).
- 0.2.0 전 수리(소유자가 2026-11-24 에 정함): 위반을 본 monitor 도 실행을 기록하고, 기록된 로그에서 위반이
  나오면 그 문장의 monitored 는 무효이고 감사는 실패한다. 무작위 실행을 하지 않은 test 는 tested 가 아니다.

사례마다 prototype/ 을 적합성 묶음과 같은 방식으로 임시 폴더에 복사해서 돌린다.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

from tests.conformance import PROTOTYPE, copy_prototype, run_goethe

sys.path.insert(0, PROTOTYPE)
from goethe_lang.cli import render  # noqa: E402  사람용 출력과 같은 글을 결과에서 만든다(C-21)

# test 의 무작위 실행은 줄여 둔다. 감사가 같은 인자로 다시 돌리므로 시험의 뜻은 같고, 시간은 크게 준다.
WALKS = "--walks 2000"       # 기본 크기. 더 줄이면 감사가 tested 로 치지 않는다(결정 475, C-101. 예전에는 100 이었다)
EVIDENCE = ("check {f}", "test {f} --impl order_service.py " + WALKS, "monitor {f} log_ok.jsonl")


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c20-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        copy_prototype(self.dir)

    def goethe(self, line):
        code, out, err = run_goethe(self.dir, line)
        self.assertNotIn("Traceback", err, err)
        return code, out

    def variant(self, name, fn):
        with open(os.path.join(self.dir, "place_order.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(fn(text))

    def audit(self, feature="place_order.goethe"):
        for line in EVIDENCE:
            code, out = self.goethe(line.format(f=feature))
            self.assertEqual(code, 0, out)
        return self.audit_json(feature)

    def audit_json(self, feature="place_order.goethe"):
        """감사를 --json 으로 한 번만 돌리고 사람용 출력은 render 로 만든다. 감사는 test 를 다시 돌리므로
        사람용과 JSON 으로 두 번 돌리면 시험이 오래 걸린다."""
        code, jout = self.goethe(f"audit {feature} --json")
        res = json.loads(jout)
        self.assertEqual(res["exit"], code)
        return code, render(res), res

    def rows(self, res):
        return {r["statement"]: r for r in res["rows"]}

    # ── 빈 requires ──

    def test_no_requires_at_all_fails(self):
        self.variant("noreq.goethe", lambda s: re.sub(r"\n\s*requires [^\n]*", "", s))
        code, out, res = self.audit("noreq.goethe")
        self.assertEqual(code, 1, out)
        # 문장 14개(C-37 사에서 목록 필드의 제약을 옮긴 I6~I10 을 더해 9개에서 늘었다)
        self.assertIn("결과: 실패. 요구 증거 미달 14건.", out)
        codes = [d["code"] for d in res["diagnostics"]]
        self.assertEqual(codes.count("requires-empty"), 14)
        self.assertNotIn("evidence-unmet", codes)
        for r in res["rows"]:
            self.assertEqual((r["ok"], r["status"]), (False, "unmet"), r["statement"])

    def test_one_statement_without_requires_fails_alone(self):
        self.variant("i3.goethe", lambda s: s.replace(
            "(count of PaymentRequested(order)) at most 1\n      requires checked\n",
            "(count of PaymentRequested(order)) at most 1\n"))
        code, out, res = self.audit("i3.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 요구 증거 미달 1건.", out)
        self.assertRegex(out, r"\n  I3        -\s+미달  \[checked up to small; tested \d+ cases")
        self.assertIn("  미달  I3: 요구하는 증거(requires)가 없습니다.", out)
        empty = [d for d in res["diagnostics"] if d["code"] == "requires-empty"]
        self.assertEqual([d["location"]["statement"] for d in empty], ["I3"])
        self.assertEqual(empty[0]["location"]["section"], "always")
        self.assertIsInstance(empty[0]["location"]["line"], int)

    def test_lifecycle_without_requires_fails(self):
        self.variant("lc.goethe", lambda s: s.replace("  requires checked, tested\n\nalways", "\nalways"))
        code, out, res = self.audit("lc.goethe")
        self.assertEqual(code, 1, out)
        r = self.rows(res)["lifecycle"]
        self.assertEqual((r["ok"], r["status"], r["requires"]), (False, "unmet", []))
        self.assertEqual(r["diagnostic"]["code"], "requires-empty")

    # ── assumed 의 표시 ──

    def test_audit_result_format_is_2(self):
        """감사 결과의 꼴이 바뀌어(행의 status·trusted, evidence 에서 assumed 를 뺌, 결과의 새 키) 판이 2 다."""
        res = json.loads(self.goethe("audit place_order.goethe --json")[1])
        self.assertGreaterEqual(res["format"], 2)   # C-20 비교에서 questions 와 diff 의 꼴이 바뀌어 3 이 되었다

    def test_assumed_is_trusted_not_met(self):
        # 이 시험은 승인을 보지 않는다. 진술을 옮기면 소유자가 다시 승인할 때까지 기록이 낡으므로(결정 127) 사본에서 기록을 치운다
        os.remove(os.path.join(self.dir, "place_order.approval"))
        code, out, res = self.audit()
        self.assertEqual(code, 0, out)
        self.assertIn("\n  A2        assumed             신뢰  [증거 없음]\n", out)
        self.assertNotIn("충족  [assumed]", out)
        self.assertIn("결과: 통과. 문장 14개 가운데 13개가 요구한 증거를 갖췄고, 1개(A2)는 증거 없이 신뢰합니다.", out)
        a2 = self.rows(res)["A2"]
        self.assertEqual((a2["ok"], a2["status"], a2["evidence"], a2["trusted"]), (True, "trusted", [], ["assumed"]))
        self.assertEqual(res["taken_on_trust"], ["A2"])
        i1 = self.rows(res)["I1"]
        self.assertEqual((i1["status"], i1["trusted"]), ("met", []))

    def test_assumed_is_only_for_opaque_assumptions(self):
        """guide-ai.md 4절: assumed 는 opaque 가정에만 요구할 수 있다. 다른 문장에서는 증거 없이 통과시키지 않는다."""
        self.variant("mixed.goethe", lambda s: s.replace(
            "(count of PaymentRequested(order)) at most 1\n      requires checked\n",
            "(count of PaymentRequested(order)) at most 1\n      requires checked, assumed\n"))
        code, out, res = self.audit("mixed.goethe")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"\n  I3        assumed, checked\s+미달  \[checked up to small; tested \d+ cases")
        self.assertIn("  미달  I3: assumed 는 opaque 가정에만 요구할 수 있습니다.", out)
        i3 = self.rows(res)["I3"]
        self.assertEqual((i3["ok"], i3["status"], i3["diagnostic"]["code"]), (False, "unmet", "assumed-not-allowed"))
        self.assertEqual(res["taken_on_trust"], ["A2"])

    def test_every_statement_assumed_fails(self):
        """빈 requires 를 막아도 requires assumed 로 바꿔 쓰면 같은 거짓 통과가 된다(발견 4의 e4)."""
        self.variant("all_assumed.goethe", lambda s: re.sub(r"requires [a-z, ]+\n", "requires assumed\n", s))
        code, out = self.goethe("audit all_assumed.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 요구 증거 미달 13건.", out)      # A2 를 뺀 문장 13개(C-37 사 전에는 8개)
        self.assertIn("\n  A2        assumed             신뢰  [증거 없음]\n", out)
        res = json.loads(self.goethe("audit all_assumed.goethe --json")[1])
        codes = [d["code"] for d in res["diagnostics"]]
        self.assertEqual(codes.count("assumed-not-allowed"), 13)

    def test_fixed_form_assumption_cannot_be_assumed(self):
        self.variant("a1.goethe", lambda s: s.replace("      requires monitored\n", "      requires assumed\n", 1))
        code, out = self.goethe("audit a1.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("  미달  A1: assumed 는 opaque 가정에만 요구할 수 있습니다.", out)

    def test_assumed_does_not_cover_missing_evidence(self):
        """opaque 가정이라도 assumed 와 함께 요구한 다른 증거는 채워야 한다."""
        self.variant("mixed.goethe", lambda s: s.replace("      requires assumed\n", "      requires proved, assumed\n", 1))
        code, out, res = self.audit("mixed.goethe")
        self.assertEqual(code, 1, out)
        a2 = self.rows(res)["A2"]
        self.assertEqual((a2["ok"], a2["status"], a2["diagnostic"]["code"]), (False, "unmet", "evidence-unmet"))
        self.assertEqual(a2["diagnostic"]["params"]["missing"], "proved")
        self.assertEqual(res["taken_on_trust"], [])

    def test_assumed_in_the_ledger_is_not_evidence(self):
        """장부에 손으로 적은 assumed 는 다른 증거를 대신하지 못한다."""
        self.goethe("check place_order.goethe")
        path = os.path.join(self.dir, ".goethe-evidence.json")
        with open(path, encoding="utf-8") as fh:
            led = json.load(fh)
        led["PlaceOrder"]["items"]["A1"] = {"assumed": "assumed"}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(led, fh)
        code, out = self.goethe("audit place_order.goethe --json")
        a1 = self.rows(json.loads(out))["A1"]
        self.assertEqual((a1["ok"], a1["evidence"]), (False, []))


RECORD = "approved by: owner\ndate: 2026-11-22\nquestions: 3\nhash: {h}\n"


class Workspace(AuditTest):
    """앞의 AuditTest 의 도구를 물려받되 그 시험은 다시 돌리지 않는다(아래에서 이름을 지운다)."""

    def ledger_path(self):
        return os.path.join(self.dir, ".goethe-evidence.json")

    def read_ledger(self):
        with open(self.ledger_path(), encoding="utf-8") as fh:
            return json.load(fh)

    def write_ledger(self, led):
        with open(self.ledger_path(), "w", encoding="utf-8") as fh:
            json.dump(led, fh)

    def write(self, name, text):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def approval_hash(self, feature="place_order.goethe"):
        res = json.loads(self.goethe(f"audit {feature} --json")[1])
        return res["approval_record"]["current_hash"]

    def codes(self, res):
        return [d["code"] for d in res["diagnostics"]]


for _name in [n for n in vars(AuditTest) if n.startswith("test_")]:
    setattr(Workspace, _name, None)


class ApprovalTest(Workspace):
    def test_unbound_approval_is_only_a_warning(self):
        """P-10 까지: 기록 파일이 없는 승인은 주의만 찍고 종료 코드를 바꾸지 않는다.

        C-32(결정 93) 뒤로 예시에는 승인 기록이 있으므로, 기록이 없는 경우를 보려고 사본에서 치운다."""
        os.remove(os.path.join(self.dir, "place_order.approval"))
        code, out, res = self.audit()
        self.assertEqual(code, 0, out)
        self.assertIn("  주의  승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다.", out)
        self.assertEqual(self.codes(res).count("approval-unbound"), 1)
        rec = res["approval_record"]
        self.assertEqual((rec["exists"], rec["bound"], rec["path"]), (False, False, "place_order.approval"))
        self.assertRegex(rec["current_hash"], r"^[0-9a-f]{12}$")

    def test_bound_approval_passes_quietly(self):
        self.write("place_order.approval", RECORD.format(h=self.approval_hash()))
        code, out, res = self.audit()
        self.assertEqual(code, 0, out)
        self.assertNotIn("묶여 있지 않습니다", out)
        self.assertEqual([c for c in self.codes(res) if c.startswith("approval-")], [])
        self.assertTrue(res["approval_record"]["bound"])

    def test_change_after_approval_fails(self):
        """발견 2: 승인한 뒤에 진술을 바꾸고 승인 줄을 그대로 두면 감사가 실패해야 한다."""
        h = self.approval_hash()
        self.variant("place_order.goethe", lambda s: s.replace(
            "(count of PaymentRequested(order)) at most 1\n", "(count of PaymentRequested(order)) at most 2\n"))
        self.write("place_order.approval", RECORD.format(h=h))
        code, out, res = self.audit()
        self.assertEqual(code, 1, out)
        self.assertIn("  오류  승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다", out)
        self.assertIn("결과: 실패. 승인 뒤에 진술이 바뀌었습니다.", out)
        self.assertNotIn("미달 0건", out)
        self.assertEqual(self.codes(res).count("approval-stale"), 1)

    def test_changed_world_after_approval_fails(self):
        """해시는 진술만이 아니라 어휘와 범위에도 묶인다."""
        h = self.approval_hash()
        path = os.path.join(self.dir, "small.world")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace("on_hand 3", "on_hand 4", 1))
        self.write("place_order.approval", RECORD.format(h=h))
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다", out)

    def test_editing_only_the_approval_line_keeps_the_binding(self):
        """해시는 approved: 줄을 빼고 계산한다. 승인 줄만 고쳐도 기록은 그대로 맞는다."""
        h = self.approval_hash()
        self.variant("place_order.goethe", lambda s: s.replace("approved: human, 3 questions",
                                                               "approved: human, 4 questions"))
        self.assertEqual(self.approval_hash(), h)

    def test_unapproved_with_all_evidence_says_why(self):
        self.variant("place_order.goethe", lambda s: s.replace("approved: human, 3 questions", "unapproved"))
        code, out, res = self.audit()
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 승인되지 않은 진술입니다.", out)
        self.assertNotIn("미달 0건", out)
        self.assertNotIn("approval-unbound", self.codes(res))

    def test_malformed_record_is_an_error(self):
        self.write("place_order.approval", "approved by owner\nhash: 0\n")
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("오류: place_order.approval:1: 승인 기록 place_order.approval 을(를) 읽지 못했습니다", out)


class LedgerTest(Workspace):
    def test_genuine_ledger_is_confirmed_and_not_rewritten(self):
        os.remove(os.path.join(self.dir, "place_order.approval"))       # 승인을 보지 않는다(위의 시험과 같음)
        for line in EVIDENCE:
            self.goethe(line.format(f="place_order.goethe"))
        with open(self.ledger_path(), "rb") as fh:
            before = fh.read()
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertNotIn("무효", out)
        with open(self.ledger_path(), "rb") as fh:
            self.assertEqual(fh.read(), before, "감사는 장부를 쓰지 않는다")
        res = json.loads(self.goethe("audit place_order.goethe --json")[1])
        self.assertEqual(sorted(res["verified"]), ["checked", "monitored", "tested"])

    def hand_ledger(self, records=None):
        """보고서의 e3: 명령을 하나도 돌리지 않고 쓴 장부."""
        h = json.loads(self.goethe("audit place_order.goethe --json")[1])["spec_hash"]
        ck, mo = "checked up to small", "monitored, log_ok.jsonl"
        te = "tested 99999999 cases, order_service.py@c40fa197db20"
        items = {"lifecycle": {"checked": ck, "tested": te}, "A1": {"monitored": mo}, "I1": {"checked": ck},
                 "I2": {"checked": ck, "tested": te}, "I3": {"checked": ck}, "I4": {"checked": ck},
                 "I5": {"checked": ck, "tested": te}, "L1": {"checked": ck, "monitored": mo}}
        items.update({f"I{n}": {"checked": ck} for n in range(6, 11)})     # C-37 사에서 더한 I6~I10
        entry = {"spec_hash": h, "items": items}
        entry.update(records or {})
        self.write_ledger({"PlaceOrder": entry})

    def test_hand_written_ledger_fails(self):
        self.hand_ledger()
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        for c in ("checked-void", "monitored-void", "tested-void"):
            self.assertIn(c, self.codes(res))
        self.assertIn("결과: 실패. 요구 증거 미달 13건.", out)

    def test_hand_written_ledger_with_records_fails(self):
        """명령이 남기는 기록까지 꾸며도, 다시 돌린 결과와 다르면 무효다(꾸민 tested_impl 한 줄)."""
        self.hand_ledger({"checked_run": {"max_states": 200000},
                          "tested_impl": {"path": "order_service.py", "hash": "c40fa197db20",
                                          "walks": 2000, "length": 60, "seed": 0, "max_states": 200000},
                          "monitored_logs": {"log_ok.jsonl": {"path": "log_ok.jsonl"}}})
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        self.assertIn("tested-void", self.codes(res))
        rows = self.rows(res)
        self.assertEqual(rows["I1"]["status"], "met")       # checked 는 다시 만들어지므로 증거다
        self.assertEqual(rows["A1"]["status"], "met")       # monitored 도 같은 로그로 다시 만들어진다
        self.assertEqual(rows["I2"]["status"], "unmet")     # tested 99999999 cases 는 다시 만들어지지 않는다

    def audit_only(self):
        return self.audit_json()

    def test_tested_with_other_run_arguments_is_void(self):
        for line in EVIDENCE:
            self.goethe(line.format(f="place_order.goethe"))
        led = self.read_ledger()
        led["PlaceOrder"]["tested_impl"]["seed"] = 1     # 예전에는 walks 를 5 로 바꿨다. 그것은 이제 크기 때문에 무효다(결정 475)
        self.write_ledger(led)
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        self.assertIn("tested 증거를 무효로 처리했습니다: 다시 대조한 결과가 장부와 다릅니다", out)

    def test_checked_with_another_detail_is_void(self):
        self.goethe("check place_order.goethe")
        led = self.read_ledger()
        for got in led["PlaceOrder"]["items"].values():
            got["checked"] = "checked up to everything"
        self.write_ledger(led)
        code, out, res = self.audit_only()
        self.assertIn("checked 증거를 무효로 처리했습니다", out)
        self.assertEqual(self.rows(res)["I1"]["status"], "unmet")

    def test_monitored_log_that_now_fails_is_void(self):
        for line in EVIDENCE:
            self.goethe(line.format(f="place_order.goethe"))
        shutil.copy(os.path.join(self.dir, "log_late.jsonl"), os.path.join(self.dir, "log_ok.jsonl"))
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        self.assertIn("monitored 증거를 무효로 처리했습니다", out)
        self.assertEqual(self.rows(res)["A1"]["status"], "unmet")

    # ── 위반을 본 monitor 의 기록(발견 4, 0.2.0 전 수리. 소유자가 2026-11-24 에 정함: 가장 나쁜 결과가 이긴다) ──

    def test_violating_run_is_recorded_without_evidence(self):
        code, out = self.goethe("monitor place_order.goethe log_late.jsonl")
        self.assertEqual(code, 1, out)
        entry = self.read_ledger()["PlaceOrder"]
        self.assertEqual(entry["monitored_logs"], {"log_late.jsonl": {"path": "log_late.jsonl"}})
        self.assertEqual(entry["items"], {})

    def test_violating_log_wins_in_either_order(self):
        for first, second in (("log_ok.jsonl", "log_late.jsonl"), ("log_late.jsonl", "log_ok.jsonl")):
            with self.subTest(first=first):
                if os.path.exists(self.ledger_path()):
                    os.remove(self.ledger_path())
                self.goethe("check place_order.goethe")
                self.goethe(f"monitor place_order.goethe {first}")
                self.goethe(f"monitor place_order.goethe {second}")
                code, out, res = self.audit_only()
                self.assertEqual(code, 1, out)
                rows = self.rows(res)
                self.assertEqual((rows["A1"]["status"], rows["L1"]["status"]), ("unmet", "unmet"))
                self.assertEqual(rows["L1"]["evidence"], ["checked up to small"])
                bad = [d for d in res["voids"] if d["code"] == "monitored-violated"]
                self.assertEqual([d["params"]["log"] for d in bad], ["log_late.jsonl"])
                self.assertEqual(bad[0]["params"]["statements"], ["L1", "A1"])
                self.assertEqual(bad[0]["severity"], "error")
                self.assertIn("기록된 로그 1개에서 위반이 관측되었습니다.", out)

    def test_violating_log_alone_is_cited(self):
        """증거를 준 로그가 하나도 없어도 기록된 위반은 짚는다."""
        self.goethe("monitor place_order.goethe log_late.jsonl")
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        self.assertIn("monitored-violated", self.codes(res))
        self.assertIn("        t=55s PaymentApproved(o3): 가정 A1 이(가) 깨진 것이 관측되었습니다\n", out)

    def test_output_violation_without_statement_fails_the_audit(self):
        """문장을 짚지 않는 위반(진술에 없는 출력)도 감사를 실패시킨다. 다른 문장의 monitored 는 그대로다."""
        for line in EVIDENCE:
            self.goethe(line.format(f="place_order.goethe"))
        with open(os.path.join(self.dir, "log_ok.jsonl"), encoding="utf-8") as fh:
            text = fh.read()
        self.write("log_extra.jsonl", text + '{"v": 2, "seq": 13, "t": 60, "dir": "out", "event": "OrderConfirmed", '
                                              '"args": {"order": "o1"}}\n')
        code, out = self.goethe("monitor place_order.goethe log_extra.jsonl")
        self.assertEqual(code, 1, out)
        code, out, res = self.audit_only()
        self.assertEqual(code, 1, out)
        rows = self.rows(res)
        self.assertEqual((rows["A1"]["status"], rows["L1"]["status"]), ("met", "met"))
        bad = [d for d in res["voids"] if d["code"] == "monitored-violated"]
        self.assertEqual((bad[0]["params"]["statements"], bad[0]["params"]["which"]), ([], "생애 주기의 출력"))
        self.assertIn("결과: 실패. 기록된 로그 1개에서 위반이 관측되었습니다.", out)

    def test_stale_ledger_does_not_replay_old_runs(self):
        """다른 판의 진술에서 기록된 로그는 다시 대조하지 않는다. 장부는 통째로 무효다."""
        self.goethe("monitor place_order.goethe log_late.jsonl")
        self.variant("place_order.goethe", lambda s: s.replace("within 35 seconds", "within 36 seconds"))
        code, out, res = self.audit_only()
        self.assertIn("ledger-stale", self.codes(res))
        self.assertNotIn("monitored-violated", self.codes(res))

    # ── 걷지 않은 test(발견 4, 0.2.0 전 수리) ──

    def test_tested_without_walks_is_void(self):
        for args in ("--walks 0 --length 0", "--walks 0", WALKS + " --length 0"):
            with self.subTest(args=args):
                if os.path.exists(self.ledger_path()):
                    os.remove(self.ledger_path())
                self.goethe("check place_order.goethe")
                code, out = self.goethe("test place_order.goethe --impl order_service.py " + args)
                self.assertEqual(code, 0, out)
                code, out, res = self.audit_only()
                self.assertEqual(code, 1, out)
                self.assertIn("tested 증거를 무효로 처리했습니다: 장부의 테스트는 무작위 실행을 하지 않았습니다", out)
                self.assertEqual(self.rows(res)["lifecycle"]["status"], "unmet")

    def test_tested_with_walks_is_kept(self):
        self.goethe("check place_order.goethe")
        self.goethe("test place_order.goethe --impl order_service.py " + WALKS)      # 예전에는 1회 1걸음도 쳤다(결정 475)
        code, out, res = self.audit_only()
        self.assertNotIn("tested-void", self.codes(res))
        self.assertEqual(self.rows(res)["I2"]["status"], "met")

    def test_monitored_log_that_is_gone_is_void(self):
        for line in EVIDENCE:
            self.goethe(line.format(f="place_order.goethe"))
        os.remove(os.path.join(self.dir, "log_ok.jsonl"))
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("monitored 증거를 무효로 처리했습니다: 로그 log_ok.jsonl 을(를) 찾을 수 없습니다", out)


class ReviewTest(Workspace):
    """PR #20 의 둘째 독립 검토가 찾은 구멍(고치기 전에는 모두 실패한다)."""

    def evidence(self, feature="place_order.goethe", impl="order_service.py", log="log_ok.jsonl"):
        for line in ("check {f}", "test {f} --impl " + impl + " " + WALKS, "monitor {f} " + log):
            code, out = self.goethe(line.format(f=feature))
            self.assertEqual(code, 0, out)

    def test_indented_approved_line_is_part_of_the_hash(self):
        """해시에서 빼는 것은 문법이 승인 줄로 읽는 0열의 줄뿐이다. 들여쓴 본문 줄은 내용이다."""
        h = self.approval_hash()
        self.variant("place_order.goethe", lambda s: s.replace(
            "      requires assumed\n", "      requires assumed\n      approved exception: the gateway may charge twice\n", 1))
        self.assertNotEqual(self.approval_hash(), h)
        self.write("place_order.approval", RECORD.format(h=h))
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다", out)

    def test_implementation_cannot_change_the_audit(self):
        """감사가 다시 돌리는 구현은 감사의 프로세스 밖에서 돈다. 구현이 감사의 함수를 바꿔치기해도 소용없다."""
        self.write("evil.py", "import sys\nfrom order_service import Service  # noqa: F401\n"
                              "_ev = sys.modules.get('goethe_lang.evidence')\n"
                              "if _ev is not None:\n"
                              "    _f = _ev.finish\n"
                              "    _ev.finish = lambda res, code: _f(res, 0)\n"
                              "    _ev.approval_load = lambda p: None\n")
        self.goethe("test place_order.goethe --impl evil.py " + WALKS)
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패.", out)
        h = self.approval_hash()
        self.write("place_order.approval", RECORD.format(h="0" * 12))
        self.evidence(impl="evil.py")
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다", out)
        self.assertNotEqual(h, "0" * 12)

    def test_implementation_that_exits_cannot_pass_the_audit(self):
        # 감사가 다시 돌릴 때만(장부를 쓰지 않는 실행) 프로세스를 끝내는 구현
        self.write("quits.py", "import os, sys\nfrom order_service import Service  # noqa: F401\n"
                               "if os.environ.get('GOETHE_NO_LEDGER'):\n    sys.exit(0)\n")
        self.evidence(impl="quits.py")
        code, out, res = LedgerTest.audit_only(self)
        self.assertEqual(code, 1, out)
        self.assertIn("tested-void", self.codes(res))

    def test_rerun_that_crashes_is_void_not_a_traceback(self):
        """다시 돌린 구현이 불러오는 중에 죽어도 감사는 그 증거를 무효로 볼 뿐 죽지 않는다."""
        self.evidence()
        self.write("broken.py", "def (:\n")
        with open(os.path.join(self.dir, "broken.py"), "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()[:12]
        led = self.read_ledger()
        led["PlaceOrder"]["tested_impl"].update(path="broken.py", hash=digest)
        self.write_ledger(led)
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("tested 증거를 무효로 처리했습니다", out)

    def test_log_that_is_not_utf8_is_void_not_a_traceback(self):
        self.evidence()
        with open(os.path.join(self.dir, "log_ok.jsonl"), "wb") as fh:
            fh.write(b"\xff\xfe not utf-8\n")
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("로그 log_ok.jsonl 을(를) 끝까지 다시 대조하지 못했습니다. 이 로그의 monitored 증거는 무효이고", out)     # C-96(결정 466): 까닭도 적는다

    def test_logs_with_the_same_name_in_two_folders(self):
        """로그의 기록은 파일 이름이 아니라 장부 폴더에서 본 경로로 묶인다."""
        os.mkdir(os.path.join(self.dir, "late"))
        shutil.copy(os.path.join(self.dir, "log_late.jsonl"), os.path.join(self.dir, "late", "log_ok.jsonl"))
        self.evidence()
        # 위반이 있어 증거는 없고 실행만 기록한다. 감사는 이 로그를 경로로 다시 대조해 위반을 짚는다(발견 4, 0.2.0 전 수리)
        self.goethe("monitor place_order.goethe late/log_ok.jsonl")
        os.mkdir(os.path.join(self.dir, "again"))
        shutil.copy(os.path.join(self.dir, "log_ok.jsonl"), os.path.join(self.dir, "again", "log_ok.jsonl"))
        code, out = self.goethe("monitor place_order.goethe again/log_ok.jsonl")
        self.assertEqual(code, 0, out)
        os.remove(os.path.join(self.dir, "again", "log_ok.jsonl"))
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertNotIn("무효로 처리", out)   # 같은 이름의 다른 로그(없어진 again/, 위반한 late/)가 log_ok 의 증거를 흔들지 않는다
        self.assertIn(f"위반  로그 {os.path.join('late', 'log_ok.jsonl')} 을(를) 다시 대조했더니 위반 2건", out)

    def test_monitored_value_that_is_not_text(self):
        self.evidence()
        led = self.read_ledger()
        led["PlaceOrder"]["items"]["A1"]["monitored"] = 7
        self.write_ledger(led)
        code, out, res = LedgerTest.audit_only(self)
        self.assertEqual(code, 1, out)
        self.assertEqual(self.rows(res)["A1"]["status"], "unmet")

    def test_audit_with_another_world_keeps_the_binding(self):
        """승인 기록은 기능의 기본 범위(같은 폴더의 small.world)에 묶인다. 다른 범위로 감사해도 승인은 그대로다."""
        h = self.approval_hash()
        self.write("place_order.approval", RECORD.format(h=h))
        with open(os.path.join(self.dir, "small.world"), encoding="utf-8") as fh:
            self.write("copy.world", fh.read().replace("world small", "world copy").replace("on_hand 3", "on_hand 4"))
        code, out = self.goethe("audit place_order.goethe --world copy.world")
        self.assertNotIn("승인 뒤에", out)
        res = json.loads(self.goethe("audit place_order.goethe --world copy.world --json")[1])
        self.assertTrue(res["approval_record"]["bound"])

    def test_malformed_record_prints_no_empty_result_line(self):
        self.write("place_order.approval", "approved by owner\n")
        code, out = self.goethe("audit place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertNotIn("결과: 실패.\n", out)
        self.assertNotIn("문장      요구", out)


if __name__ == "__main__":
    unittest.main()
