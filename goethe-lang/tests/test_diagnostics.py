#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""진단 레지스트리와 --json 의 테스트(작업 문서 C-03 의 완료 조건).

  cd goethe-lang && python3 -m unittest tests.test_diagnostics

- 레지스트리의 코드마다 JSON 적합성 사례(c03-json-*)가 있다.
- JSON 사례의 기대 출력이 다시 읽히고, 결과와 진단이 정해진 꼴을 갖는다.
- 레지스트리를 거치지 않고 메시지를 내는 길이 없다:
  정적으로는 진단을 만드는 호출이 모두 등록된 코드를 쓰고 print 는 찍는 함수(print_X)에만 있으며,
  실행으로는 모든 적합성 사례를 사람용 출력과 --json 으로 함께 돌려, 라벨이 붙은 줄마다
  그 줄을 만든 진단이 JSON 에 있고, 진단마다 그 문안이 사람용 출력에 있는지 본다.
- docs/guide-ai.md §8 의 생성 구간이 레지스트리와 같다.
"""
import ast
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

from tests import conformance

PACKAGE_DIR = os.path.join(conformance.PROTOTYPE, conformance.PACKAGE)
sys.path.insert(0, conformance.PROTOTYPE)
sys.path.insert(0, os.path.join(conformance.GOETHE_LANG, "tools"))

from goethe_lang import registry, result  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402

import diagnostics_table  # noqa: E402

# 입력으로는 닿지 않는 코드. 식 트리는 파서만 만들므로 평가기가 모르는 꼴은 생기지 않는다.
# impl-process 는 별도 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)에서, impl-timeout 은 시간 제한(600초)에서만
# 나온다(C-20 비교). 시간 제한은 tests/test_c20_compare.py 가 제한을 줄여 확인한다.
# untracked-count 는 C-49(평가 반복 8바퀴의 오류 1)부터 닿지 않는다. 모형은 검사기가 평가하는 식(문장, 기한, 예시, 표의 칸)이
# 읽는 사건을 모두 세고, 정의는 count of 를 읽지 못한다(결정 103). 모형의 지킴으로 두고 tests/test_c49_review_fixes.py 가 본다
UNREACHABLE = {"bad-node", "impl-process", "impl-timeout", "untracked-count"}
# JSON 적합성 사례로 두지 못하는 코드: internal-error 의 본보기(승인 기록이 폴더일 때 audit 의 IsADirectoryError)는 글에 임시
# 폴더의 절대 경로가 들어간다. 그 JSON 의 꼴은 test_c21_contract.RunTest.test_internal_error_is_wrapped 가 본다(C-37 사)
# 권한으로만 닿는 코드(C-48, 평가 반복 7바퀴의 오류 4): 쓸 수 없는 증거 장부(ledger-write). 적합성 사례는 파일의 권한을
# 정하지 못하고 root 는 권한을 넘어 읽고 쓰므로, 여는 자리를 꾸미거나 권한을 내려놓고 tests/test_c48_review_fixes.py 가 본다.
# 읽을 수 없는 파일(file-unreadable)은 권한 말고도 audit 이 승인이 묶이는 small.world 자리가 폴더일 때 닿아 사례
# c48-json-approval-world-folder 가 있다(C-48 의 독립 검토. 명령에 준 파일이 폴더이면 file-not-found 이고, 글은 C-98(결정 471)부터 폴더라고 말한다)
NO_JSON_CASE = {"internal-error", "ledger-write"}
# 옛 꼴에서만 나던 코드(C-37 사). 사부터 옛 꼴은 파일째로 오류라 입력으로는 닿지 않는다. sub-no-since 는 옛 꼴의 뺄셈
# 검사(새 꼴은 근거 없는 값을 no-basis 로 봄), per-line-list 는 옛 꼴의 per line 이고, within-unknown-state, value-kind,
# not-collection 은 새 꼴에서 읽을 때의 expr-kind 가 먼저 막는다. 레지스트리에서 거둘지는 PR 의 남은 질문이다
OLD_FORM_ONLY = {"sub-no-since", "per-line-list", "within-unknown-state", "value-kind", "not-collection"}
# 문안이 한 줄로 찍히지 않고 표나 묶음으로 찍히는 코드: 감사 표의 '미달' 칸, 질문의 묶음, diff 의 시나리오 묶음.
SHOWN_AS_BLOCK = {"evidence-unmet", "open-question", "behaviour-changed"}
# 사람용 출력에 나오지 않는 코드(C-21): 인자 오류는 argparse 의 usage 가 표준 오류로, 검사기 안의 예외는 Traceback 으로 간다.
# internal-error 의 종료 코드는 --json 에서 3이고 사람용 출력에서는 Traceback 의 1이다.
NOT_SHOWN = {"bad-arguments", "internal-error"}
LOCATION = set(registry.LOCATION_KEYS)
# 라벨 뒤에는 자리(<파일>:<줄>: 또는 <파일>: )가 올 수 있다(발견 13). 자리 꼴로 시작하는 문안(I3: …)도 있어서,
# 시험은 자리를 뗀 문안과 떼지 않은 문안을 둘 다 본다(test_every_labelled_line_comes_from_a_diagnostic).
PLACE = r"([^\s:\[]+:(?:\d+:)? )?"
TOP = r"^(오류|주의): " + PLACE + r"(.*)$"
LABELLED = (r"^  (오류|충돌|발견|주의|참고|약화|강화|추가|변경)  " + PLACE
            + r"(?:\[[^\]]*\] )?(.*?)(?:   시나리오: .*)?$")


def cases():
    return conformance.find_cases(conformance.HERE)


def is_json(case_dir):
    cmd = conformance.command_lines(os.path.join(case_dir, "cmd"))
    return bool(cmd) and "--json" in shlex.split(cmd[0])


def expected_json(case_dir):
    out, code = conformance.read_expected(case_dir)
    return json.loads(out), code


class JsonCasesTest(unittest.TestCase):
    def test_every_code_has_a_json_case(self):
        seen = set()
        for c in cases():
            if is_json(c):
                res, _ = expected_json(c)
                seen |= {d["code"] for d in res["diagnostics"]}
        missing = sorted(set(registry.ENTRIES) - seen - UNREACHABLE - NO_JSON_CASE - OLD_FORM_ONLY)
        self.assertEqual(missing, [], "JSON 적합성 사례가 없는 진단 코드")
        self.assertEqual(sorted(seen - set(registry.ENTRIES)), [], "등록되지 않은 코드가 출력에 있다")

    def test_json_cases_have_the_result_shape(self):
        for c in cases():
            if not is_json(c):
                continue
            with self.subTest(case=os.path.basename(c)):
                res, code = expected_json(c)
                for key in ("format", "command", "exit", "summary", "diagnostics", "errors", "warnings"):
                    self.assertIn(key, res)
                # 결과 꼴의 판: 기대 출력은 지금의 판으로 찍혀 있어야 한다(꼴을 바꾸면 판을 올리고 다시 찍는다)
                self.assertEqual(res["format"], result.FORMAT)
                self.assertEqual(res["exit"], code)
                self.assertEqual(res["summary"]["result"], {0: "pass", 1: "fail"}.get(code, "error"))
                self.assertEqual(res["summary"]["errors"],
                                 sum(d["severity"] == "error" for d in res["diagnostics"]))
                self.assertEqual(bool(res["errors"]), code in (2, 3))   # 3: internal-error(C-21)
                for d in res["diagnostics"]:
                    self.assertEqual(set(d["location"]), LOCATION)
                    e = registry.lookup(d["code"])
                    g = e.guide_at(d["location"]["role"])     # 자리가 어휘나 범위이면 할 일이 다르다(C-66)
                    self.assertEqual((d["severity"], d["label"], d["kind"]), (e.severity, e.label, e.kind))
                    self.assertEqual(d["ask_human"], g.ask)
                    self.assertEqual(d["repairs"]["allowed"], [registry.with_guide(x) for x in g.allowed])    # 절 번호에 문서 이름(C-72)
                    self.assertEqual([f["id"] for f in d["repairs"]["forbidden"]], g.forbidden)
                    if d["trace"] is not None:   # [사건, 인스턴스], 받은 사건의 값이 있으면 셋째에 {이름: 값}(C-37 라, 마)
                        self.assertTrue(all(len(step) == 2 or (len(step) == 3 and isinstance(step[2], dict))
                                            for step in d["trace"]))

    def test_demo_commands_have_json_twins(self):
        """데모 아홉 명령의 --json 이 다시 읽힌다(goethe-playground 설계 10절 2단계의 조건 2)."""
        twins = [c for c in cases() if os.path.basename(c).startswith("c03-json-demo-")]
        self.assertEqual(len(twins), 9)
        for c in twins:
            human = os.path.join(conformance.HERE, os.path.basename(c).replace("c03-json-", "c01-"))
            _, code = expected_json(c)
            self.assertEqual(code, conformance.read_expected(human)[1])


class RegistryTest(unittest.TestCase):
    def test_unregistered_code_is_rejected(self):
        with self.assertRaises(KeyError):
            GoetheError("no-such-code")
        with self.assertRaises(KeyError):
            registry.diag("no-such-code")

    def test_template_needs_its_values(self):
        with self.assertRaises(KeyError):
            registry.diag("empty-cell", state="Draft")   # event 가 빠졌다

    def test_codes_are_kebab_case_and_guides_are_used(self):
        for code in registry.ENTRIES:
            self.assertRegex(code, r"^[a-z]+(-[a-z0-9]+)*$")
        self.assertEqual([g.id for g in registry.GUIDE.values() if not g.codes], [])
        used = {f for g in registry.GUIDE.values() for f in g.forbidden}
        self.assertEqual(sorted(set(registry.FORBIDDEN) - used), [])

    def test_guide_table_is_generated_from_the_registry(self):
        with open(diagnostics_table.GUIDE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(diagnostics_table.generate(text), text,
                         "python3 tools/diagnostics_table.py 로 §8 을 다시 생성해야 합니다")


def calls(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            yield name, node


class NoBypassStaticTest(unittest.TestCase):
    """검사기 패키지의 소스를 읽어 본다."""

    def modules(self):
        for fn in sorted(os.listdir(PACKAGE_DIR)):
            if fn.endswith(".py") and fn != "registry.py":
                with open(os.path.join(PACKAGE_DIR, fn), encoding="utf-8") as fh:
                    yield fn, ast.parse(fh.read())

    def test_diagnostics_are_made_from_registered_literal_codes(self):
        makers = {"GoetheError", "diag", "Diagnostic"}
        for fn, tree in self.modules():
            for name, node in calls(tree):
                if name in makers and fn != "errors.py":      # errors.py 는 GoetheError 자신이다
                    with self.subTest(module=fn, line=node.lineno):
                        arg = node.args[0] if node.args else None
                        if (fn == "explore.py" and isinstance(arg, ast.Subscript)
                                and isinstance(arg.value, ast.Name) and arg.value.id == "CODES"):
                            continue                          # 아래에서 explore.CODES 의 값을 본다
                        self.assertIsInstance(arg, ast.Constant, "코드는 글자 그대로 써야 합니다")
                        self.assertIn(arg.value, registry.ENTRIES)
                elif name == "part":
                    with self.subTest(module=fn, line=node.lineno):
                        code, piece = node.args[0], node.args[1]
                        self.assertIsInstance(code, ast.Constant)
                        if isinstance(piece, ast.Constant):
                            self.assertIn(piece.value, registry.lookup(code.value).parts)
                elif name == "WDViolation":
                    with self.subTest(module=fn, line=node.lineno):
                        self.assertIn(node.args[0].value, registry.lookup("negative").parts)
        from goethe_lang import explore
        self.assertEqual(sorted(set(explore.CODES.values()) - set(registry.ENTRIES)), [])

    def test_print_is_only_in_printers(self):
        """결과를 만드는 함수는 찍지 않는다. 찍는 것은 print_X 와 cli 의 찍기 함수뿐이다."""
        allowed = {"show", "run", "print_errors", "print_warnings"}
        for fn, tree in self.modules():
            for func in ast.walk(tree):
                if not isinstance(func, ast.FunctionDef):
                    continue
                for name, node in calls(func):
                    if name == "print":
                        with self.subTest(module=fn, function=func.name):
                            self.assertTrue(func.name.startswith("print_") or func.name in allowed,
                                            f"{fn}:{node.lineno} 의 {func.name} 이(가) 찍습니다")


def run_both(case_dir):
    """사례 하나를 사람용 출력과 --json 으로 함께 돌린다. (사람용 출력, 결과) 를 돌려준다."""
    cmd = conformance.command_lines(os.path.join(case_dir, "cmd"))[0]
    args = [a for a in shlex.split(cmd) if a != "--json"]
    line = " ".join(shlex.quote(a) for a in args)
    work = tempfile.mkdtemp(prefix="goethe-diag-")
    try:
        conformance.copy_prototype(work)
        conformance.place_inputs(case_dir, conformance.GOETHE_LANG, work)
        for s in conformance.command_lines(os.path.join(case_dir, "setup")):
            conformance.run_goethe(work, s)
        # 장부를 쓰는 명령이 있으므로 두 번째 실행도 같은 장부를 보게 사본에서 돌린다.
        twin = work + "-json"
        shutil.copytree(work, twin)
        code_h, human, _ = conformance.run_goethe(work, line)
        code_j, out, err = conformance.run_goethe(twin, line + " --json")
        shutil.rmtree(twin, True)
    finally:
        shutil.rmtree(work, True)
    return code_h, human, code_j, out, err


class NoBypassRunTest(unittest.TestCase):
    """모든 적합성 사례를 두 꼴로 돌려, 사람용 출력의 진단 줄과 JSON 의 진단이 짝을 이루는지 본다."""

    @classmethod
    def setUpClass(cls):
        with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
            cls.runs = dict(zip(cases(), pool.map(run_both, cases())))

    def test_same_exit_code(self):
        for c, (code_h, _, code_j, out, err) in self.runs.items():
            with self.subTest(case=os.path.basename(c)):
                res = json.loads(out)
                if any(d["code"] == "internal-error" for d in res["errors"]):
                    self.assertEqual((code_h, code_j), (1, 3), err)
                else:
                    self.assertEqual(code_h, code_j, err)
                self.assertEqual(res["exit"], code_j)

    def test_every_labelled_line_comes_from_a_diagnostic(self):
        for c, (_, human, _, out, _) in self.runs.items():
            res = json.loads(out)
            by_message = {}
            for d in res["diagnostics"]:
                by_message.setdefault(d["message"], []).append(d)
            with self.subTest(case=os.path.basename(c)):
                for ln in human.splitlines():
                    m = re.match(TOP, ln) or re.match(LABELLED, ln)
                    if not m:
                        continue
                    label, place, msg = m.group(1), m.group(2) or "", m.group(3)
                    if place + msg in by_message and not any(result.place(d) == place
                                                              for d in by_message.get(msg, [])):
                        msg, place = place + msg, ""      # 자리처럼 보인 것이 문안의 앞부분이었다
                    self.assertTrue(msg in by_message, f"레지스트리를 거치지 않은 줄: {ln!r}")
                    # 결과 줄(check 의 '  오류  [I2] …' 따위)은 자리를 찍지 않아도 된다. 찍었으면 location 과 같아야 한다
                    ds = [d for d in by_message[msg] if place in ("", result.place(d))]
                    self.assertTrue(ds, f"줄의 자리 {place!r} 가 진단의 location 과 다릅니다: {ln!r}")
                    self.assertIn(label, {d["label"] for d in ds}, ln)

    def test_every_diagnostic_is_shown(self):
        for c, (_, human, _, out, _) in self.runs.items():
            res = json.loads(out)
            with self.subTest(case=os.path.basename(c)):
                for d in res["diagnostics"]:
                    if d["code"] in SHOWN_AS_BLOCK or d["code"] in NOT_SHOWN:
                        continue
                    self.assertIn(d["message"], human, d["code"])
                # '오류: …', '주의: …' 줄은 --json 의 location 과 같은 자리(파일:줄)를 라벨 뒤에 붙인다(발견 13)
                for d in res["errors"]:
                    if d["code"] not in NOT_SHOWN:
                        self.assertIn(f"오류: {result.place(d)}{d['message']}", human.splitlines())
                for d in res["warnings"]:
                    self.assertIn(f"주의: {result.place(d)}{d['message']}", human.splitlines())


if __name__ == "__main__":
    unittest.main()
