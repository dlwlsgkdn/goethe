# -*- coding: utf-8 -*-
"""tools/changes.py 의 시험. 저장소 최상위에서 python3 -m unittest discover -s tools -t . 로 돈다.

작은 가짜 저장소(모듈 둘, 작업 문서 하나)를 임시 폴더에 만들어 조각의 해석, 묶음, PR 검사를 본다.
PR 검사의 시험은 git 저장소를 만들어 병합 커밋까지 쌓는다.
"""
import contextlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest

from tools import changes as C

CHANGELOG_A = """# 변경 기록: mod-a

머리말입니다.

## 0.2.0 (준비 중)

선별 표입니다.

| # | 발견 | 0.1.1에서의 상태 | 결정 |
| --- | --- | --- | --- |
| 1 | 하나 | 열림 | 수용 |
| 2 | 둘 | 열림. 다시 돌리지 않음. | 수용 |

선별 표 뒤의 글입니다.

## 0.1.3 (2026-11-20)

예전 항목입니다.
"""

CHANGELOG_B = """# 변경 기록: mod-b

## 0.3.9 (2026-11-20)

예전 항목입니다.
"""

DOC = """# 작업 문서

문서 버전 4 (2026-11-20). 짝 문서는 없다.

## 3. 상태 표

| ID | 작업 | 선행 | 상태 |
| --- | --- | --- | --- |
| C-01 | 하나 | 없음 | 대기 |
| C-02 | 둘 | C-01 | 대기 |

## 4. 맡는 파일

| 작업 | 맡는 파일 |
| --- | --- |
| C-01 | 어딘가 |

## 6. 변경 기록

- 버전 4 (2026-11-20): 예전 기록이다.
"""

FRAG_1 = """작업: C-01
제목: 첫째 작업
약화: 없음
상태: C-01 완료

## 모듈: mod-a (끝자리)

첫째 작업의 변경입니다.

- 목록 하나.

## 선별 표: mod-a 1

일부 닫힘.

## 문서: mod-a/docs/work.md

첫째 작업을 적었다.
- 아래 목록.
"""

FRAG_2 = """작업: C-02
제목: 둘째 작업
약화: 묶음 사이의 VERSION 이 내용을 다 말하지 않는다
상태: C-02 완료

## 모듈: mod-a (가운데)

둘째 작업의 변경입니다.

## 모듈: mod-b (끝자리)

mod-b 쪽 변경입니다.

## 선별 표: mod-a 2

닫힘.
"""


def make_repo(root):
    for mod, ver, log in (("mod-a", "0.1.3", CHANGELOG_A), ("mod-b", "0.3.9", CHANGELOG_B)):
        os.makedirs(os.path.join(root, mod))
        C.write(os.path.join(root, mod, "VERSION"), ver + "\n")
        C.write(os.path.join(root, mod, "CHANGELOG.md"), log)
    os.makedirs(os.path.join(root, "mod-a", "docs"))
    C.write(os.path.join(root, "mod-a", "docs", "work.md"), DOC)
    C.write(os.path.join(root, "mod-a", "code.py"), "x = 1\n")
    os.makedirs(os.path.join(root, C.FRAG_DIR))
    C.write(os.path.join(root, C.FRAG_DIR, "README.md"), "# 변경 조각\n")


def put(root, name, text):
    C.write(os.path.join(root, C.FRAG_DIR, name), text)


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        make_repo(self.root)

    def tearDown(self):
        shutil.rmtree(self.root)

    def text(self, *parts):
        return C.read(os.path.join(self.root, *parts))


class ParseTest(unittest.TestCase):
    def test_full_fragment(self):
        f = C.parse_fragment("c01-first.md", FRAG_1)
        self.assertEqual(f.task, "C-01")
        self.assertEqual(f.states, [("C-01", "완료")])
        self.assertEqual(f.modules["mod-a"][0], "끝자리")
        self.assertIn("- 목록 하나.", f.modules["mod-a"][1])
        self.assertEqual(f.rows, [("mod-a", 1, "일부 닫힘.")])
        self.assertTrue(f.docs["mod-a/docs/work.md"].startswith("첫째 작업을 적었다."))

    def bad(self, text, name="x.md", needle=None):
        with self.assertRaises(C.Problem) as cm:
            C.parse_fragment(name, text)
        if needle:
            self.assertIn(needle, str(cm.exception))

    def test_required_keys(self):
        self.bad(FRAG_1.replace("약화: 없음\n", ""), needle="약화")
        self.bad(FRAG_1.replace("제목: 첫째 작업\n", ""), needle="제목")

    def test_unknown_key_and_bad_task(self):
        self.bad("버전: 0.1.4\n" + FRAG_1, needle="모르는 키")
        self.bad(FRAG_1.replace("작업: C-01", "작업: 아무거나"), needle="작업")

    def test_kind(self):
        self.bad(FRAG_1.replace("(끝자리)", "(patch)"), needle="올림")

    def test_needs_module_section(self):
        self.bad("작업: C-01\n제목: t\n약화: 없음\n", needle="모듈")

    def test_row_and_doc_need_their_module(self):
        text = FRAG_1.replace("## 선별 표: mod-a 1", "## 선별 표: mod-b 1")
        self.bad(text, needle="mod-b")

    def test_headings_inside_bodies(self):
        self.bad(FRAG_1.replace("- 목록 하나.", "### 작은 제목"), needle="####")
        f = C.parse_fragment("x.md", FRAG_1.replace("- 목록 하나.", "#### 작은 제목"))
        self.assertIn("#### 작은 제목", f.modules["mod-a"][1])

    def test_code_fence_hides_hashes(self):
        f = C.parse_fragment("x.md", FRAG_1.replace("- 목록 하나.", "```\n# 주석\n## 아님\n```"))
        self.assertIn("## 아님", f.modules["mod-a"][1])

    def test_row_is_one_line_without_pipe(self):
        self.bad(FRAG_1.replace("일부 닫힘.", "a | b"), needle="한 줄")
        self.bad(FRAG_1.replace("일부 닫힘.", "a\nb"), needle="한 줄")

    def test_doc_body_starts_with_a_sentence(self):
        self.bad(FRAG_1.replace("첫째 작업을 적었다.\n", ""), needle="문장")

    def test_name(self):
        self.bad(FRAG_1, name="C01 첫째.md", needle="이름")

    def test_text_before_sections(self):
        self.bad(FRAG_1.replace("\n## 모듈:", "\n떠도는 글\n\n## 모듈:", 1), needle="절만")

    def test_empty_section(self):
        self.bad(FRAG_1.replace("일부 닫힘.\n", ""), needle="비었습니다")


class BumpTest(unittest.TestCase):
    def test_patch_and_minor(self):
        self.assertEqual(C.bump("0.1.13", "끝자리"), "0.1.14")
        self.assertEqual(C.bump("0.1.13", "가운데"), "0.2.0")

    def test_major_is_refused(self):
        with self.assertRaises(C.Problem):
            C.bump("0.1.13", "앞자리")


class ValidateTest(TempRepo):
    def test_valid(self):
        put(self.root, "c01-first.md", FRAG_1)
        put(self.root, "c02-second.md", FRAG_2)
        C.validate(self.root, C.load_fragments(self.root))

    def check_bad(self, text, needle):
        put(self.root, "x.md", text)
        with self.assertRaises(C.Problem) as cm:
            C.validate(self.root, C.load_fragments(self.root))
        self.assertIn(needle, str(cm.exception))

    def test_unknown_module(self):
        self.check_bad(FRAG_1.replace("mod-a (끝자리)", "mod-z (끝자리)").replace(
            "선별 표: mod-a", "선별 표: mod-z").replace("## 문서: mod-a/docs/work.md\n\n첫째 작업을 적었다.\n- 아래 목록.\n", ""),
            "mod-z")

    def test_major(self):
        self.check_bad(FRAG_1.replace("(끝자리)", "(앞자리)"), "1.0.0")

    def test_missing_row(self):
        self.check_bad(FRAG_1.replace("## 선별 표: mod-a 1", "## 선별 표: mod-a 9"), "발견 9")

    def test_doc_without_version_line(self):
        self.check_bad(FRAG_1.replace("## 문서: mod-a/docs/work.md", "## 문서: mod-a/CHANGELOG.md"),
                       "문서 버전")

    def test_unknown_state(self):
        self.check_bad(FRAG_1.replace("상태: C-01 완료", "상태: C-09 완료"), "C-09")

    def test_state_changed_twice(self):
        put(self.root, "a.md", FRAG_1)
        self.check_bad(FRAG_2.replace("상태: C-02 완료", "상태: C-01 보류"), "하나만")

    def test_status_table_is_found_only_in_tables_with_a_state_column(self):
        found = C.state_targets(self.root, ["mod-a/docs/work.md"])
        self.assertEqual(len(found["C-01"]), 1)


class BundleTest(TempRepo):
    def bundle(self, **kw):
        return C.bundle(self.root, date="2026-11-23", **kw)

    def test_patch_bundle(self):
        put(self.root, "c01-first.md", FRAG_1)
        s = self.bundle()
        self.assertEqual(self.text("mod-a", "VERSION"), "0.1.4\n")
        self.assertEqual(self.text("mod-b", "VERSION"), "0.3.9\n")
        log = self.text("mod-a", "CHANGELOG.md")
        # 준비 중 절 다음, 예전 항목 앞에 들어간다.
        self.assertLess(log.index("## 0.2.0 (준비 중)"), log.index("## 0.1.4 (2026-11-23)"))
        self.assertLess(log.index("## 0.1.4 (2026-11-23)"), log.index("## 0.1.3 (2026-11-20)"))
        self.assertIn("### C-01: 첫째 작업\n\n첫째 작업의 변경입니다.", log)
        self.assertIn("작업 문서의 상태 표: C-01 `완료`.", log)
        self.assertIn("보증의 약화는 없습니다.", log)
        self.assertIn("| 1 | 하나 | 열림. 0.1.4(C-01): 일부 닫힘. | 수용 |", log)
        # CI 의 'VERSION과 CHANGELOG의 일치' 와 같은 검사
        self.assertRegex(log, r"(?m)^## 0\.1\.4 ")
        self.assertEqual(s["modules"]["mod-a"][:3], ("0.1.3", "끝자리", "0.1.4"))
        self.assertFalse(os.path.exists(os.path.join(self.root, C.FRAG_DIR, "c01-first.md")))
        self.assertTrue(os.path.exists(os.path.join(self.root, C.FRAG_DIR, "README.md")))

    def test_trailer_has_its_own_heading(self):
        # 상태 표의 변경과 약화는 마지막 조각의 작은 제목 아래가 아니라 따로 된 작은 제목 아래에 모인다.
        # 약화와 상태가 있는 조각(C-02)이 앞에, 없는 조각(C-01)이 뒤에 오게 이름을 붙였다.
        put(self.root, "a-second.md", FRAG_2)
        put(self.root, "b-first.md", FRAG_1)
        self.bundle()
        log = self.text("mod-a", "CHANGELOG.md")
        last = log.index("### C-01: 첫째 작업")
        self.assertLess(log.index("### C-02: 둘째 작업"), last)
        self.assertIn("### 묶음 전체", log)
        trailer = log.index("### 묶음 전체")
        self.assertLess(last, trailer)
        self.assertLess(trailer, log.index("작업 문서의 상태 표: C-02 `완료`, C-01 `완료`."))
        self.assertLess(trailer, log.index("**약화.**"))
        self.assertLess(trailer, log.index("- C-02: 묶음 사이의 VERSION 이 내용을 다 말하지 않는다"))
        self.assertEqual(log.count("### 묶음 전체"), 1)
        # mod-b 에는 C-02 만 묶이고, 상태 표의 줄은 그 문서가 있는 모듈(mod-a)에만 적힌다
        logb = self.text("mod-b", "CHANGELOG.md")
        self.assertIn("### 묶음 전체", logb)
        self.assertNotIn("작업 문서의 상태 표", logb)
        self.assertLess(logb.index("### C-02: 둘째 작업"), logb.index("### 묶음 전체"))

    def test_trailer_without_weakening(self):
        put(self.root, "c01-first.md", FRAG_1)
        self.bundle()
        log = self.text("mod-a", "CHANGELOG.md")
        self.assertIn("### 묶음 전체\n\n작업 문서의 상태 표: C-01 `완료`.\n\n보증의 약화는 없습니다.\n", log)

    def test_doc_version_and_log(self):
        put(self.root, "c01-first.md", FRAG_1)
        self.bundle()
        doc = self.text("mod-a", "docs", "work.md")
        self.assertIn("문서 버전 5 (2026-11-23). 짝 문서는 없다.", doc)
        self.assertTrue(doc.endswith(
            "- 버전 4 (2026-11-20): 예전 기록이다.\n"
            "- 버전 5 (2026-11-23): mod-a 0.1.4에 묶은 변경이다.\n"
            "  - C-01: 첫째 작업을 적었다.\n"
            "    - 아래 목록.\n"))
        self.assertIn("| C-01 | 하나 | 없음 | 완료 |", doc)
        self.assertIn("| C-01 | 어딘가 |", doc)  # 상태 열이 없는 표는 건드리지 않는다

    def test_largest_kind_wins_and_modules_are_separate(self):
        put(self.root, "c01-first.md", FRAG_1)
        put(self.root, "c02-second.md", FRAG_2)
        self.bundle()
        self.assertEqual(self.text("mod-a", "VERSION"), "0.2.0\n")
        self.assertEqual(self.text("mod-b", "VERSION"), "0.3.10\n")
        log = self.text("mod-a", "CHANGELOG.md")
        # 가운데 자리로 0.2.0 이 되면 준비 중 절이 그 버전의 항목이 된다.
        self.assertNotIn("(준비 중)", log)
        self.assertEqual(log.count("## 0.2.0 "), 1)
        self.assertIn("## 0.2.0 (2026-11-23)", log)
        self.assertLess(log.index("선별 표 뒤의 글입니다."), log.index("변경 조각 2개를 묶은"))
        self.assertIn("가운데 자리입니다", log)
        self.assertIn("**약화.**", log)
        self.assertIn("- C-02: 묶음 사이의 VERSION 이 내용을 다 말하지 않는다", log)
        self.assertIn("| 2 | 둘 | 열림. 다시 돌리지 않음. 0.2.0(C-02): 닫힘. | 수용 |", log)
        logb = self.text("mod-b", "CHANGELOG.md")
        self.assertIn("## 0.3.10 (2026-11-23)", logb)
        self.assertIn("mod-b 쪽 변경입니다.", logb)
        self.assertNotIn("첫째 작업", logb)
        doc = self.text("mod-a", "docs", "work.md")
        self.assertIn("mod-a 0.2.0에 묶은 변경이다.", doc)
        self.assertEqual(doc.count("문서 버전 5"), 1)  # 묶음 하나에 문서 버전은 하나만 오른다

    def test_only(self):
        put(self.root, "c01-first.md", FRAG_1)
        put(self.root, "c02-second.md", FRAG_2)
        self.bundle(only=["c02-second.md"])
        self.assertEqual(self.text("mod-a", "VERSION"), "0.2.0\n")
        self.assertTrue(os.path.exists(os.path.join(self.root, C.FRAG_DIR, "c01-first.md")))

    def test_nothing_to_bundle(self):
        with self.assertRaises(C.Problem):
            self.bundle()

    def test_existing_version_is_refused(self):
        C.write(os.path.join(self.root, "mod-b", "VERSION"), "0.3.8\n")
        put(self.root, "c02-second.md", FRAG_2.replace("## 선별 표: mod-a 2\n\n닫힘.\n", ""))
        with self.assertRaises(C.Problem):
            self.bundle()

    def test_no_released_entry_yet(self):
        C.write(os.path.join(self.root, "mod-b", "CHANGELOG.md"), "# 변경 기록: mod-b\n\n머리말.\n")
        put(self.root, "c02-second.md", FRAG_2)
        self.bundle()
        self.assertTrue(self.text("mod-b", "CHANGELOG.md").startswith(
            "# 변경 기록: mod-b\n\n머리말.\n\n## 0.3.10 (2026-11-23)\n"))


def prefixed_fragment(task, title, weak, doc):
    """작업 ID 접두를 시험하는 조각. 상태 줄과 선별 표 절은 없다."""
    return ("작업: %s\n제목: %s\n약화: %s\n\n"
            "## 모듈: mod-a (끝자리)\n\n변경입니다.\n\n"
            "## 문서: mod-a/docs/work.md\n\n%s\n- 아래 목록.\n" % (task, title, weak, doc))


class TaskPrefixTest(TempRepo):
    """묶음이 '<작업>: '을 앞에 붙이는 줄. 글이 이미 같은 '<작업>:'으로 시작하면 다시 붙이지 않는다.

    겹친 예: PR #62와 #66이 project-session.md 의 변경 기록에 'P-06: P-06: ...'을 찍었다.
    """

    def bundle_one(self, task, title, weak, doc):
        put(self.root, "x.md", prefixed_fragment(task, title, weak, doc))
        C.bundle(self.root, date="2026-11-23")
        return self.text("mod-a", "CHANGELOG.md"), self.text("mod-a", "docs", "work.md")

    def doc_tail(self, first):
        return ("- 버전 5 (2026-11-23): mod-a 0.1.4에 묶은 변경이다.\n"
                "  - %s\n"
                "    - 아래 목록.\n" % first)

    def test_same_task_prefix_is_not_doubled(self):
        log, doc = self.bundle_one("P-06", "P-06: 나머지", "P-06: 보증이 준다",
                                   "P-06: 나머지를 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("P-06: 나머지를 적었다.")))
        self.assertNotIn("P-06: P-06:", doc)
        self.assertIn("\n### P-06: 나머지\n", log)
        self.assertIn("\n- P-06: 보증이 준다\n", log)
        self.assertNotIn("P-06: P-06:", log)

    def test_other_task_prefix_is_kept(self):
        log, doc = self.bundle_one("P-06", "C-07: 남의 이름", "C-07: 보증이 준다",
                                   "C-07: 남의 글을 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("P-06: C-07: 남의 글을 적었다.")))
        self.assertIn("\n### P-06: C-07: 남의 이름\n", log)
        self.assertIn("\n- P-06: C-07: 보증이 준다\n", log)

    def test_longer_id_with_same_start_is_kept(self):
        # 'P-060:'은 'P-06:'으로 시작하지 않는다. 'P-06의'처럼 쌍점이 없는 글도 그대로 접두를 받는다.
        log, doc = self.bundle_one("P-06", "P-06의 나머지", "없음", "P-060: 다른 작업을 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("P-06: P-060: 다른 작업을 적었다.")))
        self.assertIn("\n### P-06: P-06의 나머지\n", log)

    def test_no_prefix_is_unchanged(self):
        log, doc = self.bundle_one("P-06", "나머지", "보증이 준다", "나머지를 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("P-06: 나머지를 적었다.")))
        self.assertIn("\n### P-06: 나머지\n", log)
        self.assertIn("\n- P-06: 보증이 준다\n", log)

    def test_task_with_unit_name(self):
        # 접두는 작업 칸 전체다. 'C-20 모델'의 글이 'C-20 모델:'로 시작하면 겹치지 않고,
        # 'C-20:'으로 시작하면 다른 접두로 보고 그대로 붙인다.
        _, doc = self.bundle_one("C-20 모델", "모델", "없음", "C-20 모델: 모델을 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("C-20 모델: 모델을 적었다.")))
        shutil.rmtree(self.root)
        self.root = tempfile.mkdtemp()
        make_repo(self.root)
        _, doc = self.bundle_one("C-20 모델", "모델", "없음", "C-20: 모델을 적었다.")
        self.assertTrue(doc.endswith(self.doc_tail("C-20 모델: C-20: 모델을 적었다.")))


def run(repo, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    p = subprocess.run(["git", "-C", repo, "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false",
                        "-c", "init.defaultBranch=main", "-c", "core.hooksPath=/dev/null"] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if p.returncode != 0:
        raise AssertionError(p.stderr.decode())
    return p.stdout.decode()


class GitRepo(TempRepo):
    """main 위에 PR 브랜치를 만들고 병합 커밋으로 들인다."""

    def setUp(self):
        super().setUp()
        self.prepare()
        run(self.root, "init", "-q")
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "처음")
        self.pr = 0

    def prepare(self):
        """git 저장소를 만들기 전에 가짜 저장소를 고칠 자리."""

    def branch(self, name, edit):
        run(self.root, "checkout", "-q", "-b", name, "main")
        edit()
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "작업 " + name)

    def merge(self, name):
        self.pr += 1
        run(self.root, "checkout", "-q", "main")
        run(self.root, "merge", "-q", "--no-ff", name, "-m",
            "Merge pull request #%d from owner/%s" % (self.pr, name))

    def check(self, branch, body=""):
        return C.pr_check(self.root, "main", branch, branch=branch, body=body)


class HistoryTest(GitRepo):
    def test_merge_order_and_pr_numbers(self):
        # 이름 순서와 병합 순서를 일부러 다르게 둔다.
        self.branch("w2", lambda: put(self.root, "c02-second.md", FRAG_2))
        self.merge("w2")
        self.branch("w1", lambda: put(self.root, "c01-first.md", FRAG_1))
        self.merge("w1")
        C.bundle(self.root, date="2026-11-23", repo=self.root, rev="HEAD")
        log = self.text("mod-a", "CHANGELOG.md")
        self.assertIn("### C-02: 둘째 작업 (PR #1)", log)
        self.assertIn("### C-01: 첫째 작업 (PR #2)", log)
        self.assertLess(log.index("### C-02"), log.index("### C-01"))


class WorkPrTest(GitRepo):
    def code_change(self):
        C.write(os.path.join(self.root, "mod-a", "code.py"), "x = 2\n")

    def test_valid_work_pr(self):
        self.branch("w", lambda: (self.code_change(), put(self.root, "c01-first.md", FRAG_1)))
        r = self.check("w")
        self.assertEqual(r["errors"], [])

    def test_version_bump_fails(self):
        def edit():
            self.code_change()
            put(self.root, "c01-first.md", FRAG_1)
            C.write(os.path.join(self.root, "mod-a", "VERSION"), "0.1.4\n")
            C.write(os.path.join(self.root, "mod-a", "CHANGELOG.md"),
                    CHANGELOG_A.replace("## 0.1.3", "## 0.1.4 (2026-11-23)\n\n새 항목.\n\n## 0.1.3"))
        self.branch("w", edit)
        errs = "\n".join(self.check("w")["errors"])
        self.assertIn("mod-a/VERSION", errs)
        self.assertIn("mod-a/CHANGELOG.md", errs)

    def test_missing_fragment_fails(self):
        self.branch("w", self.code_change)
        self.assertIn("변경 조각이 없습니다", "\n".join(self.check("w")["errors"]))

    def test_exemption_line(self):
        self.branch("w", self.code_change)
        r = self.check("w", body="요약\n\n조각 없음: CI의 일시적인 수리\n")
        self.assertEqual(r["errors"], [])
        self.assertIn("조각 없음: CI의 일시적인 수리", r["notes"])

    def test_exemption_needs_a_reason(self):
        self.branch("w", self.code_change)
        self.assertTrue(self.check("w", body="조각 없음:\n")["errors"])
        self.assertTrue(self.check("w", body="조각 없음: <이유>\n")["errors"])
        self.assertTrue(self.check("w", body="본문에 `조각 없음: 이유`라고 썼을 뿐\n")["errors"])

    def test_two_fragments_fail(self):
        self.branch("w", lambda: (put(self.root, "a.md", FRAG_1), put(self.root, "b.md", FRAG_2)))
        self.assertIn("PR마다 하나", "\n".join(self.check("w")["errors"]))

    def test_invalid_fragment_fails(self):
        self.branch("w", lambda: put(self.root, "a.md", FRAG_1.replace("(끝자리)", "(앞자리)")))
        self.assertIn("1.0.0", "\n".join(self.check("w")["errors"]))

    def test_work_pr_may_not_delete_fragments(self):
        self.branch("w1", lambda: put(self.root, "c01-first.md", FRAG_1))
        self.merge("w1")
        self.branch("w2", lambda: (os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-first.md")),
                                   put(self.root, "c02-second.md", FRAG_2)))
        self.assertIn("묶음 PR만", "\n".join(self.check("w2")["errors"]))

    def edit_doc(self, old, new):
        path = os.path.join(self.root, "mod-a", "docs", "work.md")
        C.write(path, C.read(path).replace(old, new))

    def test_doc_version_line_and_log_are_off_limits(self):
        def edit():
            put(self.root, "c01-first.md", FRAG_1)
            self.edit_doc("문서 버전 4 (2026-11-20)", "문서 버전 5 (2026-11-23)")
            self.edit_doc("- 버전 4 (2026-11-20): 예전 기록이다.\n",
                          "- 버전 4 (2026-11-20): 예전 기록이다.\n- 버전 5 (2026-11-23): 새 기록.\n")
        self.branch("w", edit)
        errs = "\n".join(self.check("w")["errors"])
        self.assertIn("'문서 버전' 줄", errs)
        self.assertIn("변경 기록 절", errs)

    def test_status_cell_is_off_limits(self):
        def edit():
            put(self.root, "c01-first.md", FRAG_1)
            self.edit_doc("| C-01 | 하나 | 없음 | 대기 |", "| C-01 | 하나 | 없음 | 완료 |")
        self.branch("w", edit)
        self.assertIn("상태 칸", "\n".join(self.check("w")["errors"]))

    def test_doc_body_change_needs_a_doc_section(self):
        def edit():
            self.edit_doc("## 4. 맡는 파일", "## 4. 맡는 파일\n\n새 문단.")
            put(self.root, "c02-second.md", FRAG_2)
        self.branch("w", edit)
        self.assertIn("'## 문서: mod-a/docs/work.md' 절이 없습니다", "\n".join(self.check("w")["errors"]))

    def test_doc_body_change_with_doc_section_passes(self):
        def edit():
            self.edit_doc("## 4. 맡는 파일", "## 4. 맡는 파일\n\n새 문단.")
            put(self.root, "c01-first.md", FRAG_1)
        self.branch("w", edit)
        self.assertEqual(self.check("w")["errors"], [])

    def test_doc_body_change_cannot_be_exempted(self):
        self.branch("w", lambda: self.edit_doc("## 4. 맡는 파일", "## 4. 맡는 파일\n\n새 문단."))
        self.assertTrue(self.check("w", body="조각 없음: 오타\n")["errors"])

    def test_module_without_section_warns(self):
        def edit():
            C.write(os.path.join(self.root, "mod-b", "new.py"), "y = 1\n")
            put(self.root, "c01-first.md", FRAG_1)
        self.branch("w", edit)
        r = self.check("w")
        self.assertEqual(r["errors"], [])
        self.assertTrue(any("mod-b" in w for w in r["warnings"]))


class BundlePrTest(GitRepo):
    def setUp(self):
        super().setUp()
        self.branch("w1", lambda: put(self.root, "c01-first.md", FRAG_1))
        self.merge("w1")
        self.branch("w2", lambda: put(self.root, "c02-second.md", FRAG_2))
        self.merge("w2")

    def make_bundle(self, name="bundle/2026-11-23", tamper=None, **kw):
        def edit():
            C.bundle(self.root, date="2026-11-23", repo=self.root, rev="HEAD", **kw)
            if tamper:
                tamper()
        self.branch(name, edit)
        return name

    def test_script_output_passes(self):
        b = self.make_bundle()
        r = self.check(b)
        self.assertEqual(r["errors"], [])
        self.assertTrue(any("mod-a 0.1.3 → 0.2.0" in n for n in r["notes"]))

    def test_partial_bundle_passes(self):
        b = self.make_bundle(only=["c01-first.md"])
        self.assertEqual(self.check(b)["errors"], [])

    def test_hand_edit_fails(self):
        def tamper():
            p = os.path.join(self.root, "mod-a", "CHANGELOG.md")
            C.write(p, C.read(p).replace("첫째 작업의 변경입니다.", "손으로 고친 글입니다."))
        b = self.make_bundle(tamper=tamper)
        errs = "\n".join(self.check(b)["errors"])
        self.assertIn("mod-a/CHANGELOG.md: 스크립트의 결과와 다릅니다", errs)
        self.assertIn("손으로 고친 글입니다.", errs)

    def test_extra_file_fails(self):
        b = self.make_bundle(tamper=lambda: self_code(self.root))
        self.assertIn("mod-a/code.py", "\n".join(self.check(b)["errors"]))

    def test_binary_file_is_reported(self):
        """글이 아닌 파일(글꼴 따위)이 스크립트의 결과와 다르면 Traceback 없이 오류로 알린다(평가 반복 13바퀴의 오류 4,
        C-57. 예전에는 UTF-8 로 읽다가 UnicodeDecodeError 로 멈췄다)."""
        def tamper():
            with open(os.path.join(self.root, "mod-a", "font.woff2"), "wb") as fh:
                fh.write(b"wOF2\x00\x01\xff\xfe\x80")
        b = self.make_bundle(tamper=tamper)
        errs = "\n".join(self.check(b)["errors"])
        self.assertIn("mod-a/font.woff2: 스크립트의 결과에서는 없음, 이 PR에서는 있음", errs)

    def test_changed_binary_file_is_reported(self):
        with open(os.path.join(self.root, "mod-a", "font.woff2"), "wb") as fh:
            fh.write(b"wOF2\x00\x01\xff")
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "font")

        def tamper():
            with open(os.path.join(self.root, "mod-a", "font.woff2"), "wb") as fh:
                fh.write(b"wOF2\x00\x02\xfe\x80")
        b = self.make_bundle(tamper=tamper)
        errs = "\n".join(self.check(b)["errors"])
        self.assertIn("mod-a/font.woff2: 글이 아닌 파일이 스크립트의 결과와 다릅니다", errs)

    def test_mode_only_change_fails(self):
        """실행 권한만 바뀐 묶음을 받지 않는다(PR #213 의 넘길 것 6, C-62. 예전에는 파일의 내용만 견주어 지나갔다)."""
        code = os.path.join(self.root, "mod-a", "code.py")
        b = self.make_bundle(tamper=lambda: os.chmod(code, 0o755))
        self.assertEqual(self.check(b)["errors"], [
            "mod-a/code.py: 파일의 모드가 스크립트의 결과와 다릅니다(스크립트 100644, 이 PR 100755). "
            "묶음 PR은 실행 권한도 바꾸지 않습니다"])

    def test_mode_change_of_a_bundled_file_fails(self):
        """스크립트가 고친 파일도 모드를 본다. 내용이 스크립트의 결과와 같아도, 달라도 모드의 오류가 난다."""
        version = os.path.join(self.root, "mod-a", "VERSION")
        b = self.make_bundle(tamper=lambda: os.chmod(version, 0o755))
        errs = self.check(b)["errors"]
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("mod-a/VERSION: 파일의 모드가", errs[0])

        def tamper():
            self_code(self.root)
            os.chmod(os.path.join(self.root, "mod-a", "code.py"), 0o755)
        b = self.make_bundle(name="bundle/2026-11-24", tamper=tamper)
        errs = "\n".join(self.check(b)["errors"])
        self.assertIn("mod-a/code.py: 파일의 모드가", errs)
        self.assertIn("mod-a/code.py: 스크립트의 결과와 다릅니다", errs)

    def test_removed_execute_bit_fails(self):
        run(self.root, "update-index", "--chmod=+x", "mod-a/code.py")
        run(self.root, "commit", "-q", "-m", "execute bit")
        run(self.root, "checkout", "-q", "--", ".")
        code = os.path.join(self.root, "mod-a", "code.py")
        self.assertEqual(self.check(self.make_bundle())["errors"], [])      # 있던 실행 권한은 그대로면 된다
        b = self.make_bundle(name="bundle/2026-11-24", tamper=lambda: os.chmod(code, 0o644))
        self.assertIn("(스크립트 100755, 이 PR 100644)", "\n".join(self.check(b)["errors"]))

    def test_file_turned_into_a_link_fails(self):
        """같은 내용의 파일을 가리키는 심볼릭 링크로 바꾸어도 받지 않는다."""
        code = os.path.join(self.root, "mod-a", "code.py")

        def tamper():
            os.rename(code, os.path.join(self.root, "mod-a", "real.py"))
            os.symlink("real.py", code)
        errs = "\n".join(self.check(self.make_bundle(tamper=tamper))["errors"])
        self.assertIn("mod-a/code.py: 파일의 모드가 스크립트의 결과와 다릅니다(스크립트 100644, 이 PR 120000)", errs)
        self.assertIn("mod-a/real.py: 스크립트의 결과에서는 없음, 이 PR에서는 있음", errs)

    def test_link_target_and_folder_turned_into_a_link_fail(self):
        """링크는 git 에 적힌 이름 그대로 견준다(푼 트리에서는 sub/../code.py 가 code.py 로 바뀐다). 폴더나 파일이 다른 것이 되어도
        멈추지 않고 오류로 알린다."""
        link, folder = os.path.join(self.root, "mod-a", "link"), os.path.join(self.root, "mod-a", "dir")
        os.symlink("code.py", link)
        os.mkdir(folder)
        C.write(os.path.join(folder, "one.md"), "글\n")
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "link")

        def tamper():
            os.remove(link)
            os.symlink("sub/../code.py", link)
            shutil.rmtree(folder)
            os.symlink("..", folder)
        errs = self.check(self.make_bundle(tamper=tamper))["errors"]
        self.assertEqual([e.split("\n")[0] for e in errs], [
            "mod-a/dir: 스크립트의 결과에서는 없음, 이 PR에서는 있음",
            "mod-a/dir/one.md: 스크립트의 결과에서는 있음, 이 PR에서는 없음",
            "mod-a/link: 스크립트의 결과와 다릅니다"])

    def test_attributes_do_not_hide_a_file(self):
        """git archive 가 빼는 파일(export-ignore)을 지우거나 고친 것도 본다."""
        C.write(os.path.join(self.root, ".gitattributes"), "code.py export-ignore\n")
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "attributes")
        b = self.make_bundle(tamper=lambda: os.remove(os.path.join(self.root, "mod-a", "code.py")))
        self.assertEqual(self.check(b)["errors"], ["mod-a/code.py: 스크립트의 결과에서는 있음, 이 PR에서는 없음"])
        b = self.make_bundle(name="bundle/2026-11-24", tamper=lambda: self_code(self.root))
        self.assertIn("mod-a/code.py: 스크립트의 결과와 다릅니다", "\n".join(self.check(b)["errors"]))

    def test_submodule_fails(self):
        """파일을 서브모듈로 바꾼 묶음도 멈추지 않고 오류로 알린다."""
        def tamper():
            os.remove(os.path.join(self.root, "mod-a", "code.py"))
            os.mkdir(os.path.join(self.root, "mod-a", "code.py"))
            run(self.root, "update-index", "--cacheinfo", "160000,%s,mod-a/code.py" % ("1" * 40))
        self.assertIn("mod-a/code.py: 파일의 모드가 스크립트의 결과와 다릅니다(스크립트 100644, 이 PR 160000)",
                      "\n".join(self.check(self.make_bundle(tamper=tamper))["errors"]))

    def test_submodule_change_hidden_from_git_diff_fails(self):
        """ignore = all 인 서브모듈의 변경은 git diff 가 보이지 않는다. 두 트리를 바로 견주어 찾는다."""
        def point(sha):
            os.makedirs(os.path.join(self.root, "sub"), exist_ok=True)
            run(self.root, "update-index", "--add", "--cacheinfo", "160000,%s,sub" % (sha * 40))
        C.write(os.path.join(self.root, ".gitmodules"),
                '[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n\tignore = all\n')
        run(self.root, "add", "-A")
        point("1")
        run(self.root, "commit", "-q", "-m", "submodule")
        b = self.make_bundle(tamper=lambda: point("2"))
        self.assertNotIn("sub", [p for _, p in C.changed(self.root, "main", b)])
        self.assertIn("sub: 스크립트의 결과와 다릅니다", "\n".join(self.check(b)["errors"]))

    def test_bundled_file_behind_a_link_fails(self):
        """스크립트가 고치는 파일이 심볼릭 링크를 거치면 git 에 적힌 이름으로 견줄 수 없으므로 받지 않는다."""
        os.rename(os.path.join(self.root, "mod-b"), os.path.join(self.root, "real"))
        os.symlink("real", os.path.join(self.root, "mod-b"))
        run(self.root, "add", "-A")
        run(self.root, "commit", "-q", "-m", "link")
        b = self.make_bundle(tamper=lambda: run(self.root, "checkout", "-q", "HEAD", "--", "real"))
        errs = "\n".join(self.check(b)["errors"])
        self.assertIn("mod-b/VERSION: 스크립트가 고치는 파일이 심볼릭 링크이거나 링크를 거칩니다", errs)

    def test_names_that_are_not_utf8(self):
        """이름이 UTF-8 이 아닌 파일이 있어도 이름을 읽고 찍는 데서 멈추지 않는다. 파일 체계가 그런 이름을 받지 않을 수 있어
        색인에만 넣는다."""
        name = b"mod-a/\xb0\xa1"
        sha = C.git(self.root, "rev-parse", "HEAD:mod-a/code.py").strip()
        subprocess.run(["git", "-C", self.root, "update-index", "-z", "--index-info"], check=True,
                       input=b"100644 " + sha.encode() + b"\t" + name + b"\0")
        made = C.git(self.root, "write-tree").strip()
        path = name.decode("utf-8", "surrogateescape")
        self.assertEqual(C.changed(self.root, "HEAD", made), [("A", path)])
        self.assertEqual(C.tree(self.root, made)[path], ("100644", sha))
        self.assertEqual(C.shown(path), "mod-a/\\udcb0\\udca1")

    def test_dangling_link_and_other_names_fail(self):
        """가리키는 파일이 없는 링크와 이름에 한글이 든 파일을 더한 묶음도 받지 않는다. 예전에는 두 이름을 찾지 못해
        지나갔다."""
        b = self.make_bundle(tamper=lambda: os.symlink("nowhere", os.path.join(self.root, "mod-a", "link")))
        self.assertEqual(self.check(b)["errors"], ["mod-a/link: 스크립트의 결과에서는 없음, 이 PR에서는 있음"])
        b = self.make_bundle(name="bundle/2026-11-24",
                             tamper=lambda: C.write(os.path.join(self.root, "mod-a", "새 파일.md"), "글\n"))
        self.assertEqual(self.check(b)["errors"], ["mod-a/새 파일.md: 스크립트의 결과에서는 없음, 이 PR에서는 있음"])

    def test_added_fragment_fails(self):
        b = self.make_bundle(tamper=lambda: put(self.root, "zz.md", FRAG_1))
        self.assertIn("더하지 않습니다", "\n".join(self.check(b)["errors"]))

    def test_work_merged_after_the_bundle_branch_stays_pending(self):
        b = self.make_bundle()
        self.branch("w3", lambda: put(self.root, "c03-third.md", FRAG_1.replace("C-01", "C-02")
                                      .replace("## 선별 표: mod-a 1\n\n일부 닫힘.\n\n", "")))
        self.merge("w3")
        self.assertEqual(self.check(b)["errors"], [])
        run(self.root, "merge", "-q", "--no-ff", b, "-m", "Merge pull request #9 from owner/" + b)
        self.assertEqual(C.fragment_names(self.root), ["c03-third.md"])

    def test_bundle_of_prefixed_fragment_passes(self):
        # 다시 돌려 견주는 pr-check 도 같은 함수를 부르므로, 겹침을 거른 묶음이 그대로 통과한다.
        self.branch("w3", lambda: put(self.root, "p06-rest.md", prefixed_fragment(
            "C-02", "C-02: 셋째", "없음", "C-02: 셋째를 적었다.")))
        self.merge("w3")
        b = self.make_bundle(only=["p06-rest.md"])
        doc = self.text("mod-a", "docs", "work.md")
        self.assertIn("\n  - C-02: 셋째를 적었다.\n", doc)
        self.assertEqual(self.check(b)["errors"], [])

    def test_branch_name_decides_the_kind_of_check(self):
        b = self.make_bundle(name="not-a-bundle")
        self.assertTrue(self.check(b)["errors"])


def self_code(root):
    C.write(os.path.join(root, "mod-a", "code.py"), "x = 3\n")


# '(준비 중)' 절이 없고, 선별 표(머리에 '결정' 열과 이름에 '상태'가 든 열)가 이미 나온 항목에만 있는 변경 기록(C-29).
# 발견 1 의 행은 0.1.2 와 0.1.1 에 다 있고, 3 은 0.1.2 에만, 4 는 0.1.1 에만 있다.
CHANGELOG_RELEASED = """# 변경 기록: mod-a

머리말입니다. 최신 버전이 위에 옵니다.

## 0.1.3 (2026-11-20)

예전 항목입니다.

## 0.1.2 (2026-11-19)

선별 표입니다.

| # | 발견 | 0.1.1에서의 상태 | 결정 |
| --- | --- | --- | --- |
| 1 | 하나 | 열림 | 보류 |
| 3 | 셋 | 열림. 다시 돌리지 않음. | 수용 |

선별 표 뒤의 글입니다.

## 0.1.1 (2026-11-18)

| # | 발견 | 상태 | 결정 |
| --- | --- | --- | --- |
| 1 | 옛 하나 | 열림 | 수용 |
| 4 | 넷 | 열림 | 수용 |
"""

# 행만 고쳐 쓰는 조각. 상태 줄과 문서 절은 없다.
FRAG_ROW = """작업: C-01
제목: 나온 표의 행
약화: 없음

## 모듈: mod-a (끝자리)

나온 표의 행을 고칩니다.

## 선별 표: mod-a %d

결정 76으로 결정 9를 부분 번복함(C-28)
"""

PENDING_WITHOUT_TABLE = "## 0.2.0 (준비 중)\n\n아직 선별 표가 없습니다.\n\n"
PENDING_WITH_TABLE = ("## 0.2.0 (준비 중)\n\n"
                      "| # | 발견 | 상태 | 결정 |\n| --- | --- | --- | --- |\n| 1 | 새 하나 | 열림 | 수용 |\n\n")
# 선별 표가 아닌 표만 있는 '(준비 중)' 절. 결과 표('상태'는 있고 '결정'은 없음. 발견 5의 행),
# '상태'가 없는 표와 '결정'과 '상태'가 머리가 아닌 행에만 있는 표(둘 다 발견 3의 행).
PENDING_OTHER_TABLES = ("## 0.2.0 (준비 중)\n\n"
                        "| 발견 | 실험 | 상태 |\n| --- | --- | --- |\n| 5 | 재실험 | 닫힘 |\n\n"
                        "| 항목 | 설명 |\n| --- | --- |\n| 3 | 다른 표 |\n\n"
                        "| 항목 | 설명 |\n| --- | --- |\n| 결정 | 0.1.1에서의 상태 |\n| 3 | 셋 |\n\n")
# 더 새 항목의 본문에 든 결과 표. 발견 1의 행이 둘이고, 발견 3의 행은 칸 안의 '|' 때문에 칸 수가 어긋난다.
RESULTS_IN_NEWER = ("| 발견 | 실험 | 이 변경 전 | 이 변경 | 상태 |\n| --- | --- | --- | --- | --- |\n"
                    "| 1 | 재실험 | 통과 | 실패 | 닫힘 |\n| 1 | 또 재실험 | 통과 | 실패 | 열림 |\n"
                    "| 3 | `a | b` | 통과 | 실패 | 닫힘 |\n\n")


def with_pending(log, section):
    """변경 기록의 첫 나온 항목 앞에 '(준비 중)' 절을 넣는다."""
    at = log.index("## 0.1.3 ")
    return log[:at] + section + log[at:]


class ReleasedTableTest(TempRepo):
    """'(준비 중)' 절에 선별 표가 없으면, 그 발견의 행이 있는 가장 최근 항목의 표를 가리킨다(C-29)."""

    def setUp(self):
        super().setUp()
        self.log(CHANGELOG_RELEASED)

    def log(self, text):
        C.write(os.path.join(self.root, "mod-a", "CHANGELOG.md"), text)

    def validate(self, num):
        put(self.root, "c01-row.md", FRAG_ROW % num)
        frags = C.load_fragments(self.root)
        C.validate(self.root, frags)
        C.plan(self.root, frags)

    def bundle(self, num):
        put(self.root, "c01-row.md", FRAG_ROW % num)
        before = self.text("mod-a", "CHANGELOG.md")
        C.bundle(self.root, date="2026-11-23")
        return before, self.text("mod-a", "CHANGELOG.md")

    def assert_only_row_changed(self, before, after, old_row, new_row):
        """새 항목과 그 행 말고는 바이트까지 그대로다."""
        s, e = after.index("## 0.1.4 (2026-11-23)\n"), after.index("## 0.1.3 (2026-11-20)\n")
        self.assertEqual(after[:s] + after[e:], before.replace(old_row, new_row))
        self.assertEqual(before.count(old_row), 1)

    def test_check_finds_a_row_in_a_released_entry(self):
        self.validate(3)
        self.validate(4)

    def test_bundle_appends_to_the_most_recent_entry_with_the_row(self):
        before, after = self.bundle(1)
        self.assert_only_row_changed(
            before, after, "| 1 | 하나 | 열림 | 보류 |",
            "| 1 | 하나 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 보류 |")
        self.assertIn("| 1 | 옛 하나 | 열림 | 수용 |", after)

    def test_bundle_reaches_an_older_entry_when_newer_ones_lack_the_row(self):
        before, after = self.bundle(4)
        self.assert_only_row_changed(
            before, after, "| 4 | 넷 | 열림 | 수용 |",
            "| 4 | 넷 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 수용 |")

    def test_new_entry_goes_above_the_released_ones(self):
        _, after = self.bundle(3)
        self.assertTrue(after.startswith(
            "# 변경 기록: mod-a\n\n머리말입니다. 최신 버전이 위에 옵니다.\n\n## 0.1.4 (2026-11-23)\n"))
        self.assertIn("| 3 | 셋 | 열림. 다시 돌리지 않음. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 수용 |",
                      after)

    def test_row_in_no_entry_still_stops(self):
        with self.assertRaises(C.Problem) as cm:
            self.validate(9)
        self.assertIn("발견 9", str(cm.exception))
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        with self.assertRaises(C.Problem) as cm:
            self.bundle(9)
        self.assertIn("발견 9", str(cm.exception))

    def test_row_twice_in_one_entry_stops(self):
        self.log(CHANGELOG_RELEASED.replace("| 3 | 셋 |", "| 1 | 또 하나 | 열림 | 보류 |\n| 3 | 셋 |"))
        with self.assertRaises(C.Problem) as cm:
            self.validate(1)
        self.assertIn("발견 1", str(cm.exception))

    def test_pending_section_without_a_table_falls_back(self):
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_WITHOUT_TABLE))
        self.validate(3)
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        _, after = self.bundle(3)
        self.assertIn("0.1.4(C-01): 결정 76으로", after)
        self.assertIn("아직 선별 표가 없습니다.", after)

    def test_pending_table_keeps_the_old_rule(self):
        # 준비 중 절에 선별 표가 있으면 그 절에서만 찾는다. 나온 항목에 행이 있어도 멈춘다.
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_WITH_TABLE))
        with self.assertRaises(C.Problem) as cm:
            self.validate(3)
        self.assertIn("(준비 중)", str(cm.exception))
        self.assertIn("발견 3", str(cm.exception))
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        before, after = self.bundle(1)
        self.assertIn("| 1 | 새 하나 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) |", after)
        self.assertIn("| 1 | 하나 | 열림 | 보류 |", after)
        self.assertIn("| 1 | 옛 하나 | 열림 | 수용 |", after)

    def test_pending_section_with_only_other_tables_falls_back(self):
        # '결정' 열이 없는 결과 표, '상태' 열이 없는 표, 머리가 아닌 행에만 '결정'과 '상태'가 든 표는 선별 표가 아니다.
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_OTHER_TABLES))
        self.validate(3)
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        before, after = self.bundle(3)
        self.assert_only_row_changed(
            before, after, "| 3 | 셋 | 열림. 다시 돌리지 않음. | 수용 |",
            "| 3 | 셋 | 열림. 다시 돌리지 않음. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 수용 |")

    def test_pending_row_in_any_status_table_keeps_the_old_rule(self):
        # 옛 규칙이 '(준비 중)' 절에서 찾던 행(이름에 '상태'가 든 열이 있는 표의 행)은 '결정' 열이 없는 표에 있어도
        # 그대로 그 행을 고친다. 나온 항목에 같은 번호의 행이 있을 때는 다음 시험이 본다.
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_OTHER_TABLES))
        before, after = self.bundle(5)
        self.assertIn("| 5 | 재실험 | 닫힘. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) |", after)

    def test_pending_row_wins_over_a_released_row_with_the_same_number(self):
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_OTHER_TABLES.replace("| 5 | 재실험 |", "| 1 | 재실험 |")))
        before, after = self.bundle(1)
        self.assertIn("| 1 | 재실험 | 닫힘. 0.1.4(C-01): 결정 76으로", after)
        self.assertIn("| 1 | 하나 | 열림 | 보류 |", after)

    def test_pending_rows_twice_still_stop(self):
        # 옛 규칙대로 '(준비 중)' 절에 그 행이 여럿이면 멈추고, 나온 항목으로 가지 않는다.
        self.log(with_pending(CHANGELOG_RELEASED, PENDING_WITH_TABLE.replace(
            "| 1 | 새 하나 | 열림 | 수용 |", "| 1 | 새 하나 | 열림 | 수용 |\n| 1 | 또 새 하나 | 열림 | 수용 |")))
        with self.assertRaises(C.Problem) as cm:
            self.validate(1)
        self.assertIn("여럿", str(cm.exception))
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        with self.assertRaises(C.Problem):
            self.bundle(1)

    def test_table_in_a_code_fence_of_a_newer_entry_is_skipped(self):
        # 본문의 코드 블록에 든 선별 표 꼴의 예시는 선별 표가 아니다.
        fence = "```\n| # | 발견 | 상태 | 결정 |\n| --- | --- | --- | --- |\n| 1 | 예 | 예시 | 예 |\n```\n"
        for f in (fence, fence.replace("```", "~~~")):
            self.log(CHANGELOG_RELEASED.replace("예전 항목입니다.\n", "예전 항목입니다.\n\n" + f, 1))
            self.validate(1)
            os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
            before, after = self.bundle(1)
            self.assert_only_row_changed(
                before, after, "| 1 | 하나 | 열림 | 보류 |",
                "| 1 | 하나 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 보류 |")
            C.write(os.path.join(self.root, "mod-a", "VERSION"), "0.1.3\n")

    def test_results_table_in_a_newer_entry_is_skipped(self):
        # 묶음이 옮겨 실은 본문의 결과 표는 선별 표가 아니므로, 행이 여럿이거나 칸 수가 어긋나도 건너뛴다.
        log = CHANGELOG_RELEASED.replace("예전 항목입니다.\n", "예전 항목입니다.\n\n" + RESULTS_IN_NEWER, 1)
        self.log(log)
        self.validate(3)
        os.remove(os.path.join(self.root, C.FRAG_DIR, "c01-row.md"))
        before, after = self.bundle(1)
        self.assert_only_row_changed(
            before, after, "| 1 | 하나 | 열림 | 보류 |",
            "| 1 | 하나 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 보류 |")
        self.assertIn(RESULTS_IN_NEWER, after)


class ReleasedTablePrTest(GitRepo):
    """pending, pr-check(작업 PR과 묶음 PR)도 같은 길로 나온 항목의 행을 찾는다(C-29)."""

    def prepare(self):
        C.write(os.path.join(self.root, "mod-a", "CHANGELOG.md"), CHANGELOG_RELEASED)

    def test_work_pr_pending_and_bundle_pr(self):
        self.branch("w1", lambda: put(self.root, "c01-row.md", FRAG_ROW % 1))
        r = self.check("w1")
        self.assertEqual(r["errors"], [])
        self.merge("w1")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(C.main(["--root", self.root, "check"]), 0)
            self.assertEqual(C.main(["--root", self.root, "pending"]), 0)
        self.assertIn("mod-a 0.1.3 → 0.1.4 (끝자리)", out.getvalue())
        self.assertIn("c01-row.md  C-01: 나온 표의 행 (PR #1)", out.getvalue())
        self.branch("bundle/2026-11-23",
                    lambda: C.bundle(self.root, date="2026-11-23", repo=self.root, rev="HEAD"))
        self.assertIn("| 1 | 하나 | 열림. 0.1.4(C-01): 결정 76으로 결정 9를 부분 번복함(C-28) | 보류 |",
                      self.text("mod-a", "CHANGELOG.md"))
        r = self.check("bundle/2026-11-23")
        self.assertEqual(r["errors"], [])

    def test_bundle_pr_with_a_hand_edited_row_fails(self):
        self.branch("w1", lambda: put(self.root, "c01-row.md", FRAG_ROW % 1))
        self.merge("w1")

        def edit():
            C.bundle(self.root, date="2026-11-23", repo=self.root, rev="HEAD")
            p = os.path.join(self.root, "mod-a", "CHANGELOG.md")
            C.write(p, C.read(p).replace("| 4 | 넷 | 열림 |", "| 4 | 넷 | 닫힘 |"))
        self.branch("bundle/2026-11-23", edit)
        self.assertIn("mod-a/CHANGELOG.md: 스크립트의 결과와 다릅니다",
                      "\n".join(self.check("bundle/2026-11-23")["errors"]))


WORK = """# 작업 문서

문서 버전 4 (2026-11-20). 끝난 작업의 기록은 work-done.md에 있다.

## 3. 상태 표

| ID | 작업 | 선행 | 상태 |
| --- | --- | --- | --- |
| C-01 | 하나 | 없음 | 대기 |
| C-02 | 둘 | C-01 | 대기 |
| C-03 | 셋 | 없음 | 완료 |
| PG-01 | 넷 | 없음 | 완료 |
| PG-02 | 다섯 | 없음 | 대기 |

## 4. 작업

머리말이다.

### C-01 하나

- 첫째 기록.

```
### C-02 울타리 안의 글
## 5. 울타리 안의 글
```

### C-02 둘

- 둘째 기록.

### PG 작업의 읽는 법

남는 글이다.

### PG-01~PG-02 넷과 다섯

- 묶은 기록.

## 5. 동시에

### 5.1 맡는 파일

| 작업 | 맡는 파일 |
| --- | --- |
| C-01 | `a.py`, `b\\|c` |
| C-01의 단위 | `d.py` |
| C-02 | `e.py` |
| 없음(CI 축소) | `f.yml` |
| PG-01a | `g.py` |
| 모든 작업 PR | `changes/` |

규칙의 글이다.

## 6. 변경 기록

- 버전 4 (2026-11-20): 예전 기록이다.
"""

WORK_DONE = """# 끝난 작업의 기록

머리말이다.

## 작업

### C-00 영

- 옛 기록.

## 맡는 파일

| 작업 | 맡는 파일 |
| --- | --- |
| C-00 | `z.py` |
"""


def put_work(root):
    C.write(os.path.join(root, "mod-a", "docs", "work.md"), WORK)
    C.write(os.path.join(root, "mod-a", "docs", "work-done.md"), WORK_DONE)


class MoveTest(TempRepo):
    """끝난 작업의 절과 맡는 파일의 행을 묶을 때 X.md 에서 X-done.md 로 옮긴다."""

    PATHS = ("mod-a/docs/work.md", "mod-a/docs/work-done.md")

    def setUp(self):
        super().setUp()
        put_work(self.root)

    def docs(self):
        return [self.text(*p.split("/")) for p in self.PATHS]

    def lines(self):
        return sorted(line for text in self.docs() for line in text.split("\n"))

    def finish(self, *keys):
        text = self.text(*self.PATHS[0].split("/"))
        for key in keys:
            row = next(line for line in text.split("\n") if line.startswith("| %s |" % key))
            text = text.replace(row, row.replace("| 대기 |", "| 완료 |"))
        C.write(os.path.join(self.root, self.PATHS[0]), text)

    def test_section_and_rows_go_to_the_record(self):
        self.finish("C-01")
        before, (work, done) = self.lines(), self.docs()
        moved = C.move_finished(self.root, ["C-01"])
        self.assertEqual(moved, [self.PATHS + (["C-01"], ["C-01", "C-01의 단위"])])
        section = work[work.index("### C-01"):work.index("### C-02 둘")]
        rows = "| C-01 | `a.py`, `b\\|c` |\n| C-01의 단위 | `d.py` |\n"
        self.assertIn("## 5. 울타리 안의 글", section)
        self.assertEqual(self.docs(), [work.replace(section, "").replace(rows, ""),
                                       done.replace("## 맡는 파일\n", section + "## 맡는 파일\n") + rows])
        self.assertEqual(self.lines(), before)

    def test_again_changes_nothing(self):
        self.finish("C-01")
        self.assertTrue(C.move_finished(self.root, ["C-01"]))
        once = self.docs()
        self.assertEqual(C.move_finished(self.root, ["C-01"]), [])
        self.assertEqual(self.docs(), once)

    def test_nothing_to_move_writes_nothing(self):
        before = self.docs()
        for tasks in ([], ["C-01"], ["C-03"], ["C-99"]):           # 없음, 대기, 기록이 없는 완료, 표에 없는 작업
            with self.subTest(tasks=tasks):
                self.assertEqual(C.move_finished(self.root, tasks), [])
                self.assertEqual(self.docs(), before)

    def test_task_with_a_waiting_fragment_stays(self):
        self.finish("C-01", "C-02")
        before = self.docs()
        for name, text in (("c01-more.md", FRAG_1.replace("상태: C-01 완료\n", "").replace("작업: C-01", "작업: C-01 단위")),
                           ("other.md", FRAG_1.replace("작업: C-01", "작업: C-03"))):
            with self.subTest(fragment=name):
                put(self.root, name, text)
                self.assertEqual(C.move_finished(self.root, ["C-01"]), [])
                self.assertEqual(self.docs(), before)
                os.remove(os.path.join(self.root, C.FRAG_DIR, name))
        self.assertTrue(C.move_finished(self.root, ["C-01"]))

    def test_section_of_several_tasks_waits_for_all(self):
        self.assertEqual(C.move_finished(self.root, ["PG-01"]), [self.PATHS + ([], ["PG-01a"])])
        self.assertIn("### PG-01~PG-02", self.docs()[0])
        self.finish("PG-02")
        before = self.lines()
        self.assertEqual(C.move_finished(self.root, ["PG-02"]), [self.PATHS + (["PG-01~PG-02"], [])])
        self.assertEqual(self.lines(), before)

    def test_named_tasks(self):
        for text, want in (("C-64 뜻, C-65의 답", ["C-64"]), ("PG-00, PG-01 (완료)", ["PG-00", "PG-01"]),
                           ("PG-08~PG-10 셋", ["PG-08", "PG-09", "PG-10"]), ("PG-08a~e", ["PG-08"]),
                           ("PG-06a", ["PG-06"]), ("C-20의 단위", ["C-20"]), ("C-107 글", ["C-107"]),
                           ("PG 작업 모두", []), ("없음(CI 축소)", []), ("묶음 PR(§5.6)", [])):
            with self.subTest(text=text):
                self.assertEqual(C.named_tasks(text), want)

    def test_document_without_the_two_places_stops(self):
        self.finish("C-01")
        path = os.path.join(self.root, self.PATHS[1])
        for text in (WORK_DONE.replace("## 작업", "## 일"), WORK_DONE.replace("| 작업 | 맡는 파일 |", "| 작업 | 파일 |"),
                     WORK_DONE + "\n" + WORK_DONE[WORK_DONE.index("| 작업"):]):
            C.write(path, text)
            before = self.docs()
            with self.subTest(text=text[:60]), self.assertRaisesRegex(C.Problem, "work-done.md"):
                C.move_finished(self.root, ["C-01"])
            self.assertEqual(self.docs(), before)

    def test_bundle_moves_what_it_finishes(self):
        put(self.root, "c01-first.md", FRAG_1)
        put(self.root, "c02-second.md", FRAG_2.replace("상태: C-02 완료\n", ""))
        s = C.bundle(self.root, date="2026-11-23")
        self.assertEqual(s["moved"], [self.PATHS + (["C-01"], ["C-01", "C-01의 단위"])])
        self.assertLessEqual(set(self.PATHS), set(s["touched"]))
        work, done = self.docs()
        self.assertNotIn("### C-01", work)
        self.assertIn("### C-02 둘", work)
        self.assertIn("- 첫째 기록.", done)
        self.assertIn("| C-01 | 하나 | 없음 | 완료 |", work)
        self.assertIn("- `mod-a/docs/work.md` → `mod-a/docs/work-done.md`: 절 C-01 / 행 C-01, C-01의 단위",
                      C.summary_markdown(s))

    def test_partial_bundle_leaves_the_task_with_another_fragment(self):
        put(self.root, "c01-first.md", FRAG_1)
        put(self.root, "c01-second.md", FRAG_1.replace("상태: C-01 완료\n", ""))
        before = self.docs()[1]
        self.assertEqual(C.bundle(self.root, only=["c01-first.md"], date="2026-11-23")["moved"], [])
        self.assertEqual(self.docs()[1], before)
        self.assertEqual(C.bundle(self.root, date="2026-11-24")["moved"][0][2], ["C-01"])

    def test_bundle_without_a_finished_task(self):
        put(self.root, "c02-second.md", FRAG_2.replace("상태: C-02 완료\n", ""))
        before = self.docs()
        s = C.bundle(self.root, date="2026-11-23")
        self.assertEqual((s["moved"], self.docs()), ([], before))
        self.assertNotIn("옮긴 기록", C.summary_markdown(s))


class MovePrTest(GitRepo):
    """PR 규칙 검사는 묶음이 옮긴 두 문서를 받고, 손으로 고친 옮김은 받지 않는다."""

    def prepare(self):
        put_work(self.root)
        put(self.root, "c01-first.md", FRAG_1)

    def test_moved_record_in_a_bundle_pr(self):
        def edit(tamper=False):
            C.bundle(self.root, date="2026-11-23", repo=self.root, rev="HEAD")
            if tamper:
                p = os.path.join(self.root, "mod-a", "docs", "work-done.md")
                C.write(p, C.read(p).replace("- 첫째 기록.", "- 첫째 기록을 줄임."))
        self.branch("bundle/2026-11-23", edit)
        self.assertEqual(self.check("bundle/2026-11-23")["errors"], [])
        self.branch("bundle/2026-11-24", lambda: edit(tamper=True))
        self.assertIn("mod-a/docs/work-done.md: 스크립트의 결과와 다릅니다",
                      "\n".join(self.check("bundle/2026-11-24")["errors"]))


class RealRepoTest(unittest.TestCase):
    """이 저장소의 조각이 맞고, 작업 문서의 상태 표가 스크립트에 읽힌다."""

    def test_fragments_in_this_repo(self):
        frags = C.load_fragments(C.ROOT)
        C.validate(C.ROOT, frags)
        C.plan(C.ROOT, frags)

    def test_work_documents(self):
        docs = C.versioned_docs(C.ROOT)
        self.assertIn("goethe-lang/docs/work/claude-code.md", docs)
        self.assertIn("goethe-lang/docs/work/project-session.md", docs)
        targets = C.state_targets(C.ROOT, docs)
        for key in ("C-01", "C-20", "PG-03", "P-05", "P-21"):
            self.assertEqual(len(targets.get(key, [])), 1, key)
        self.assertEqual(C.modules(C.ROOT), ["goethe-lang", "goethe-playground"])

    def test_finished_work_can_be_moved(self):
        """작업 문서와 짝인 기록에 옮길 두 자리가 있다. 묶이지 않은 조각이 없는 `완료` 작업의 기록은 남아 있지 않다."""
        doc = "goethe-lang/docs/work/claude-code.md"
        for path in (doc, doc[:-len(".md")] + "-done.md"):
            C._record_places(C.read(os.path.join(C.ROOT, path)).split("\n"), path)
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(os.path.join(C.ROOT, C.FRAG_DIR), os.path.join(root, C.FRAG_DIR))
            shutil.copytree(os.path.join(C.ROOT, os.path.dirname(doc)), os.path.join(root, os.path.dirname(doc)))
            tasks = list(C.state_targets(root, [doc]))
            self.assertIn("C-64", tasks)
            self.assertEqual(C.move_finished(root, tasks), [])


if __name__ == "__main__":
    unittest.main()
