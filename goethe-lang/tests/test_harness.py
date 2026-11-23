#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""적합성 묶음의 실행기와 문서 출력 검사 자체의 테스트.

  cd goethe-lang && python3 -m unittest discover -s tests -t .

실행기가 차이를 놓치지 않는지, --bless 가 기대 출력을 실제 출력으로 바꾸는지,
문서 출력 검사가 규칙(순서 유지, 사이 줄 생략, 줄 끝 공백 무시)대로 판정하는지 본다.
"""
import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests import conformance, doc_outputs


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class RunnerTest(unittest.TestCase):
    """임시 사례 폴더 하나를 만들어 실행기를 돌린다. 저장소의 사례는 건드리지 않는다."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="goethe-conf-")
        self.addCleanup(shutil.rmtree, self.root, True)
        # 출력이 짧고 빠른 명령: 식을 해석하지 못하는 진술을 check 한다.
        write(os.path.join(self.root, "fx", "bad.goethe"),
              read(os.path.join(conformance.PROTOTYPE, "place_order.goethe"))
              .replace("at most 1\n", "at most\n", 1))
        self.case = os.path.join(self.root, "c01-sample")
        write(os.path.join(self.case, "cmd"), "check bad.goethe\n")
        write(os.path.join(self.case, "inputs"), "fx/bad.goethe\n")
        write(os.path.join(self.case, "expected_stdout"), "")
        write(os.path.join(self.case, "expected_code"), "0\n")

    def run_suite(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = conformance.main(["--cases", self.root, "--base", self.root, *argv])
        return code, out.getvalue()

    def test_mismatch_fails_with_unified_diff(self):
        code, out = self.run_suite()
        self.assertEqual(code, 1, out)
        self.assertIn("실패  c01-sample", out)
        self.assertIn("+++ 실제 표준 출력", out)
        self.assertIn("+오류: bad.goethe:42: 식을 해석하지 못했습니다", out)
        self.assertIn("종료 코드: 기대 0, 실제 2", out)

    def test_bless_rewrites_expectation_then_passes(self):
        code, out = self.run_suite("--bless")
        self.assertEqual(code, 0, out)
        self.assertIn("갱신  c01-sample", out)
        self.assertTrue(read(os.path.join(self.case, "expected_stdout"))
                        .startswith("오류: bad.goethe:42: 식을 해석하지 못했습니다"))
        self.assertEqual(read(os.path.join(self.case, "expected_code")), "2\n")
        code, out = self.run_suite()
        self.assertEqual(code, 0, out)
        self.assertIn("통과  c01-sample", out)

    def test_cases_do_not_share_the_ledger(self):
        # setup 의 check 가 쌓은 증거는 그 사례 안에서만 보인다.
        audit = os.path.join(self.root, "c01-audit")
        write(os.path.join(audit, "setup"), "check place_order.goethe\n")
        write(os.path.join(audit, "cmd"), "audit place_order.goethe\n")
        write(os.path.join(audit, "expected_stdout"), "")
        write(os.path.join(audit, "expected_code"), "0\n")
        shutil.rmtree(self.case)
        self.run_suite("--bless")
        self.assertIn("checked up to small", read(os.path.join(audit, "expected_stdout")))
        self.assertFalse(os.path.exists(os.path.join(conformance.PROTOTYPE, "fx")))

    def test_filter_by_name_and_unknown_name(self):
        code, out = self.run_suite("--bless", "c01-sample")
        self.assertEqual(code, 0, out)
        code, out = self.run_suite("no-such-case")
        self.assertEqual(code, 2, out)
        self.assertIn("no-such-case", out)

    def test_missing_input_is_reported(self):
        write(os.path.join(self.case, "inputs"), "fx/absent.goethe\n")
        code, out = self.run_suite()
        self.assertEqual(code, 1, out)
        self.assertIn("fx/absent.goethe", out)


class CopyPrototypeTest(unittest.TestCase):
    """사례 폴더에는 prototype/ 의 파일과 검사기 패키지 goethe_lang/ 이 들어간다. 장부, 바이트코드, 다른 폴더는 빠진다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-copy-")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_real_package_is_copied(self):
        conformance.copy_prototype(self.dir)
        src = os.path.join(conformance.PROTOTYPE, conformance.PACKAGE)
        want = sorted(f for f in os.listdir(src) if f.endswith(".py"))
        self.assertIn("cli.py", want)
        self.assertEqual(sorted(os.listdir(os.path.join(self.dir, conformance.PACKAGE))), want)
        self.assertTrue(os.path.isfile(os.path.join(self.dir, "goethe.py")))

    def test_ledger_bytecode_and_other_folders_stay_behind(self):
        fake = os.path.join(self.dir, "prototype")
        for rel in ["goethe.py", "a.goethe", conformance.LEDGER, "goethe_lang/__init__.py", "goethe_lang/x.py",
                    "goethe_lang/__pycache__/x.cpython-313.pyc", "other/y.py"]:
            write(os.path.join(fake, rel), "#\n")
        dest = os.path.join(self.dir, "case")
        os.makedirs(dest)
        with mock.patch.object(conformance, "PROTOTYPE", fake):
            conformance.copy_prototype(dest)
        got = sorted(os.path.relpath(os.path.join(d, f), dest)
                     for d, _, fs in os.walk(dest) for f in fs)
        self.assertEqual(got, ["a.goethe", "goethe.py", os.path.join("goethe_lang", "__init__.py"),
                               os.path.join("goethe_lang", "x.py")])


class MatchRuleTest(unittest.TestCase):
    def test_lines_in_order_with_gaps(self):
        self.assertIsNone(doc_outputs.first_unmatched(["a", "c"], ["a", "b", "c"]))

    def test_order_matters(self):
        self.assertEqual(doc_outputs.first_unmatched(["c", "a"], ["a", "b", "c"]), 1)

    def test_trailing_spaces_ignored_but_leading_spaces_kept(self):
        self.assertIsNone(doc_outputs.first_unmatched(["  a   "], ["  a"]))
        self.assertEqual(doc_outputs.first_unmatched(["a"], ["  a"]), 0)

    def test_partial_line_does_not_match(self):
        self.assertEqual(doc_outputs.first_unmatched(["  a"], ["  a b"]), 0)

    def test_each_output_line_used_once(self):
        self.assertEqual(doc_outputs.first_unmatched(["a", "a"], ["a"]), 1)


class DocBlockTest(unittest.TestCase):
    DOC = (
        "글\n\n"
        "<!-- goethe-output -->\n"
        "```\n"
        "$ python3 goethe.py check place_order_missing_row.goethe\n"
        "  오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다\n"
        "결과: 실패. 위 오류를 해결해야 합니다.\n"
        "```\n\n"
        "```\n"
        "$ python3 goethe.py audit place_order.goethe\n"
        "표지가 없으므로 보지 않습니다\n"
        "```\n"
    )

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-doc-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.path = os.path.join(self.dir, "doc.md")

    def check(self, text):
        write(self.path, text)
        out = io.StringIO()
        with redirect_stdout(out):
            code = doc_outputs.main([self.path])
        return code, out.getvalue()

    def test_blocks_are_found_with_marker_only(self):
        blocks = doc_outputs.blocks(self.DOC.splitlines())
        self.assertEqual([b.marked for b in blocks], [True, False])
        self.assertEqual(blocks[0].start, 5)

    def test_matching_block_passes(self):
        code, out = self.check(self.DOC)
        self.assertEqual(code, 0, out)
        self.assertIn("통과", out)
        self.assertIn("표지 없음", out)

    def test_changed_line_fails_with_location(self):
        code, out = self.check(self.DOC.replace("Cancelled 에서", "Paid 에서"))
        self.assertEqual(code, 1, out)
        self.assertIn(":6:", out)
        self.assertIn("Paid 에서", out)

    def test_output_line_before_any_command_fails(self):
        code, out = self.check("<!-- goethe-output -->\n```\n출력만 있음\n```\n")
        self.assertEqual(code, 1, out)
        self.assertIn("명령", out)

    def test_marker_must_precede_a_code_block(self):
        code, out = self.check("<!-- goethe-output -->\n\n문단\n")
        self.assertEqual(code, 1, out)


if __name__ == "__main__":
    unittest.main()
