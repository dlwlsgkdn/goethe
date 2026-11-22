# -*- coding: utf-8 -*-
"""C-20 증거 단위: 평가 보고서 v0.1.0 의 발견 4 가운데 감사가 거짓 통과를 내던 자리.

  cd goethe-lang
  python3 -m unittest tests.test_c20_evidence

- 요구하는 증거(requires)가 없는 문장은 감사에서 충족이 아니라 미달이다.
- assumed 는 증거가 아니므로 감사 표에 충족이 아니라 신뢰(증거 없음)로 나온다.
- assumed 는 opaque 가정에만 요구할 수 있다(guide-ai.md 4절). 다른 문장에서는 미달이다.

사례마다 prototype/ 을 적합성 묶음과 같은 방식으로 임시 폴더에 복사해서 돌린다.
"""
import json
import os
import re
import shutil
import tempfile
import unittest

from tests.conformance import copy_prototype, run_goethe

EVIDENCE = ("check {f}", "test {f} --impl order_service.py", "monitor {f} log_ok.jsonl")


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
        code, out = self.goethe(f"audit {feature}")
        jcode, jout = self.goethe(f"audit {feature} --json")
        self.assertEqual(code, jcode)
        return code, out, json.loads(jout)

    def rows(self, res):
        return {r["statement"]: r for r in res["rows"]}

    # ── 빈 requires ──

    def test_no_requires_at_all_fails(self):
        self.variant("noreq.goethe", lambda s: re.sub(r"\n\s*requires [^\n]*", "", s))
        code, out, res = self.audit("noreq.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 요구 증거 미달 9건.", out)
        codes = [d["code"] for d in res["diagnostics"]]
        self.assertEqual(codes.count("requires-empty"), 9)
        self.assertNotIn("evidence-unmet", codes)
        for r in res["rows"]:
            self.assertEqual((r["ok"], r["status"]), (False, "unmet"), r["statement"])

    def test_one_statement_without_requires_fails_alone(self):
        self.variant("i3.goethe", lambda s: s.replace(
            "count of PaymentRequested(order) at most 1\n      requires checked\n",
            "count of PaymentRequested(order) at most 1\n"))
        code, out, res = self.audit("i3.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 요구 증거 미달 1건.", out)
        self.assertRegex(out, r"\n  I3        -\s+미달  \[checked up to small; tested 77109 cases")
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

    def test_assumed_is_trusted_not_met(self):
        code, out, res = self.audit()
        self.assertEqual(code, 0, out)
        self.assertIn("\n  A2        assumed             신뢰  [증거 없음]\n", out)
        self.assertNotIn("충족  [assumed]", out)
        self.assertIn("결과: 통과. 문장 9개 가운데 8개가 요구한 증거를 갖췄고, 1개(A2)는 증거 없이 신뢰합니다.", out)
        a2 = self.rows(res)["A2"]
        self.assertEqual((a2["ok"], a2["status"], a2["evidence"], a2["trusted"]), (True, "trusted", [], ["assumed"]))
        self.assertEqual(res["taken_on_trust"], ["A2"])
        i1 = self.rows(res)["I1"]
        self.assertEqual((i1["status"], i1["trusted"]), ("met", []))

    def test_assumed_is_only_for_opaque_assumptions(self):
        """guide-ai.md 4절: assumed 는 opaque 가정에만 요구할 수 있다. 다른 문장에서는 증거 없이 통과시키지 않는다."""
        self.variant("mixed.goethe", lambda s: s.replace(
            "count of PaymentRequested(order) at most 1\n      requires checked\n",
            "count of PaymentRequested(order) at most 1\n      requires checked, assumed\n"))
        code, out, res = self.audit("mixed.goethe")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"\n  I3        assumed, checked\s+미달  \[checked up to small; tested 77109 cases")
        self.assertIn("  미달  I3: assumed 는 opaque 가정에만 요구할 수 있습니다.", out)
        i3 = self.rows(res)["I3"]
        self.assertEqual((i3["ok"], i3["status"], i3["diagnostic"]["code"]), (False, "unmet", "assumed-not-allowed"))
        self.assertEqual(res["taken_on_trust"], ["A2"])

    def test_every_statement_assumed_fails(self):
        """빈 requires 를 막아도 requires assumed 로 바꿔 쓰면 같은 거짓 통과가 된다(발견 4의 e4)."""
        self.variant("all_assumed.goethe", lambda s: re.sub(r"requires [a-z, ]+\n", "requires assumed\n", s))
        code, out = self.goethe("audit all_assumed.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("결과: 실패. 요구 증거 미달 8건.", out)
        self.assertIn("\n  A2        assumed             신뢰  [증거 없음]\n", out)
        res = json.loads(self.goethe("audit all_assumed.goethe --json")[1])
        codes = [d["code"] for d in res["diagnostics"]]
        self.assertEqual(codes.count("assumed-not-allowed"), 8)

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


if __name__ == "__main__":
    unittest.main()
