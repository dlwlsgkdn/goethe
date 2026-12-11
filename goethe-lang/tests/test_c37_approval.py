# -*- coding: utf-8 -*-
"""goethe 2 1단계의 사: 승인 기록 명령(결정 127, 141).

  cd goethe-lang
  python3 -m unittest tests.test_c37_approval

tools/write_approval.py 는 소유자만 돌리는 명령이다. 승인한 사람과 답한 판별 질문의 수를 받아 지금 해시로 기능 옆의
<기능>.approval 을 쓴다. 세션은 그 명령을 저장소의 파일에 돌리지 않는다(docs/guide-ai.md §8의 write-approval).
그래서 이 시험은 예시(docs/proposals/goethe-2-examples/counter)를 임시 폴더에 옮긴 사본에서만 돌린다.

- 쓴 기록은 감사가 읽는 꼴이고(ledger.approval_load), 감사가 견주는 해시와 같아 감사에서 묶여 있다.
- 있던 기록(낡은 해시)은 새 기록으로 바뀐다. 진술을 고치면 그 기록은 다시 낡는다.
- 승인 줄은 해시에 들지 않으므로 승인 줄만 고쳐도 기록은 맞는다.
- 승인되지 않은 기능, 오류가 있는 진술, 꼴이 틀린 값에는 쓰지 않고 멈추며(종료 코드 2) 있던 기록을 건드리지 않는다.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.conformance import GOETHE_LANG, PROTOTYPE, copy_prototype, run_goethe

TOOL = os.path.join(GOETHE_LANG, "tools", "write_approval.py")
EXAMPLE = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples", "counter")

sys.path.insert(0, PROTOTYPE)
from goethe_lang import ledger, syntax  # noqa: E402


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def run_tool(*args):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, TOOL] + list(args), env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=120)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


class ApprovalCommandTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-approval-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        copy_prototype(self.dir)
        for fn in ("count_up_down.goethe", "counter.goethe", "counter.world"):
            shutil.copy(os.path.join(EXAMPLE, fn), os.path.join(self.dir, fn))
        shutil.copy(os.path.join(EXAMPLE, "counter.world"), os.path.join(self.dir, "small.world"))
        self.feature = os.path.join(self.dir, "count_up_down.goethe")
        self.record = os.path.join(self.dir, "count_up_down.approval")
        write(self.feature, read(self.feature).replace("\nunapproved\n", "\napproved: owner, 2 questions\n", 1))

    def audit(self):
        code, out, err = run_goethe(self.dir, "audit count_up_down.goethe --json")
        self.assertIn(code, (0, 1), err)
        return json.loads(out)

    def current_hash(self):
        vocab, feat, world = syntax.load(self.feature)
        return ledger.approval_hash(feat, vocab, ledger.approval_world(self.feature, world.path))

    def test_writes_a_record_the_audit_binds(self):
        code, out, err = run_tool(self.feature, "--by", "owner", "--questions", "2", "--date", "2026-12-11")
        self.assertEqual(code, 0, err)
        self.assertIn("승인 기록을 썼습니다", out)
        rec = ledger.approval_load(self.feature)
        self.assertEqual(rec, {"approved by": "owner", "date": "2026-12-11", "questions": "2",
                               "hash": self.current_hash()})
        self.assertEqual(read(self.record).splitlines()[0], "# 사람이 쓰는 승인 기록. 검사기는 이 파일을 쓰지 않는다")
        res = self.audit()
        self.assertTrue(res["approved"])
        self.assertEqual(res["approval_record"]["exists"], True)
        self.assertEqual(res["approval_record"]["bound"], True)
        self.assertIsNone(res["approval_stale"])
        self.assertIsNone(res["unbound"])

    def test_replaces_a_stale_record_and_the_new_one_goes_stale_when_the_spec_changes(self):
        write(self.record, "approved by: owner\ndate: 2026-12-01\nquestions: 1\nhash: 000000000000\n")
        self.assertIsNotNone(self.audit()["approval_stale"])
        code, _, err = run_tool(self.feature, "--by", "owner", "--questions", "2", "--date", "2026-12-11")
        self.assertEqual(code, 0, err)
        self.assertIsNone(self.audit()["approval_stale"])
        write(self.feature, read(self.feature).replace("counter.value at most 5", "counter.value at most 4"))
        self.assertIsNotNone(self.audit()["approval_stale"])

    def test_the_approval_line_is_not_in_the_hash(self):
        code, _, err = run_tool(self.feature, "--by", "owner", "--questions", "2", "--date", "2026-12-11")
        self.assertEqual(code, 0, err)
        write(self.feature, read(self.feature).replace("approved: owner, 2 questions", "approved: owner, 3 questions"))
        self.assertEqual(self.audit()["approval_record"]["bound"], True)

    def test_the_date_defaults_to_today(self):
        code, _, err = run_tool(self.feature, "--by", "owner", "--questions", "0")
        self.assertEqual(code, 0, err)
        self.assertIn(ledger.approval_load(self.feature)["date"],
                      {datetime.date.today().isoformat(),
                       (datetime.date.today() - datetime.timedelta(days=1)).isoformat()})

    def assert_refused(self, args, words, before=None):
        code, out, err = run_tool(self.feature, *args)
        self.assertEqual(code, 2, out + err)
        self.assertEqual(out, "")
        for w in words:
            self.assertIn(w, err)
        self.assertIn("승인 기록을 쓰지 않았습니다", err)
        if before is None:
            self.assertFalse(os.path.exists(self.record))
        else:
            self.assertEqual(read(self.record), before)
        self.assertEqual([f for f in os.listdir(self.dir) if f.endswith(".tmp")], [])

    def test_refuses_an_unapproved_feature(self):
        write(self.feature, read(self.feature).replace("approved: owner, 2 questions", "unapproved"))
        self.assert_refused(["--by", "owner", "--questions", "2"], ["approved 줄이 없습니다"])

    def test_refuses_a_spec_with_errors_and_keeps_the_old_record(self):
        old = "approved by: owner\ndate: 2026-12-01\nquestions: 1\nhash: 000000000000\n"
        write(self.record, old)
        vocab = os.path.join(self.dir, "counter.goethe")
        write(vocab, read(vocab).replace("type Number is integer, between 0 and 5 inclusive",
                                         "type Number is integer"))
        self.assert_refused(["--by", "owner", "--questions", "2"], ["오류: "], before=old)

    def test_refuses_values_the_record_cannot_hold(self):
        for args, word in ((["--by", "owner", "--questions", "two"], "--questions"),
                           (["--by", "owner", "--questions", "-1"], "--questions"),
                           (["--by", "", "--questions", "2"], "--by"),
                           (["--by", " owner", "--questions", "2"], "--by"),
                           (["--by", "own\ner", "--questions", "2"], "--by"),
                           (["--by", "owner", "--questions", "2", "--date", "2026-13-01"], "--date"),
                           (["--by", "owner", "--questions", "2", "--date", "11/12/2026"], "--date")):
            with self.subTest(args=args):
                self.assert_refused(args, [word])

    def test_refuses_without_a_default_world(self):
        os.remove(os.path.join(self.dir, "small.world"))
        self.assert_refused(["--by", "owner", "--questions", "2"], ["small.world"])


if __name__ == "__main__":
    unittest.main()
