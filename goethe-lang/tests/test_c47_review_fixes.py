# -*- coding: utf-8 -*-
"""평가 반복 6바퀴의 반영(C-47). 프로젝트 세션이 main 4519dd2 에서 한 평가의 오류 1~7.

  cd goethe-lang
  python3 -m unittest tests.test_c47_review_fixes

오류 1~4는 증거 장부다. 고치기 전에는 아주 깊이 겹친 JSON 장부(오류 1)와 폴더인 장부(오류 2)를 check, test --impl,
monitor, audit 가 Traceback 으로 멈췄다. 처리하지 않는 기능의 항목에 깊이 겹친 값이 든 장부를 다시 쓰다가 멈추면 장부가
잘린 채 남아 이미 쌓인 증거를 잃었다(오류 3). tested_impl 의 실행 인자가 정수가 아니면 감사가 그 값을 test 에 넘겨 다시
돌리지 못했다(오류 4의 꼴이 틀린 값). 장부를 읽는 한곳(ledger.ledger_load)과 쓰는 한곳(ledger.ledger_write)이 이제
ledger-syntax 한 줄로 끝내고, 쓰기는 새 파일에 쓴 뒤 os.replace 로 바꿔 끼워 원래 장부를 남긴다. 파이프 같은 보통 파일이
아닌 장부도 열지 않고 ledger-syntax 다(독립 검토).
실행 인자의 크기와 부호는 보지 않는다(test 가 받는 값이라 한계를 새로 골라야 하므로 고치지 않음. PR의 남은 질문).
walks 와 length 의 위 한계는 평가 반복 7바퀴의 W-1(결정 245)로 정해져 C-48 이 넣었다(tests/test_c48_review_fixes.py).
오류 5~7은 문서다(README.md, 제안 문서 17.2, guide-ai.md). 문서 시험은 고친 글과 그 글이 적은 지금 동작을 함께 박는다.
문법과 의미는 다르게 정하지 않았다. 출력째로 지키는 것은 적합성 사례 c47-* 이다.
발견의 목록과 처리는 docs/reviews/2026-12-11-review-loop-6.md 에 있다.
"""
import errno
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import ORDER, Copy, cli, codes, old_form
from tests.test_c46_review_fixes import COMMANDS, FORMS, Folder, ledger_of
from tests.test_c37_migrate import access_acl

from goethe_lang import ledger  # noqa: E402  (tests.test_c42_review_fixes 가 prototype/ 을 경로에 넣었다)
from goethe_lang.errors import GoetheError  # noqa: E402

LEDGER = conformance.LEDGER
GOETHE_LANG = conformance.GOETHE_LANG
ROOT = os.path.dirname(GOETHE_LANG)
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")

DEEP = "값이 너무 깊이 겹쳐 있어 다룰 수 없습니다. 장부는 고치지 않았습니다"
FOLDER = "파일이 아니라 폴더입니다"
UNREADABLE = "파일을 열어 읽을 수 없습니다"
SPECIAL = "보통 파일이 아닙니다(파이프나 장치 따위)"
TOP = "맨 위는 기능의 이름을 열쇠로 하는 사전이어야 합니다"
# 이 시험이 쓰는 가장 깊은 장부. 3.9 는 약 1000겹, 3.13 은 약 10000겹에서 읽기를 멈추고, 3.14 는 스택의 크기에 따라
# 8MB 에서 약 40000겹, 24MB 가 넘으면 이것도 읽어 낸다(그때는 맨 위가 사전이 아니라고 적는다. 독립 검토)
VERY_DEEP = 100000


def readable(depth):
    """이 인터프리터와 스택에서 depth 겹을 읽어 내는가(json 의 읽기 한계는 판과 스택에 달렸다)."""
    try:
        json.loads(nested(depth))
    except RecursionError:
        return False
    return True


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def raw(path):
    with open(path, "rb") as fh:
        return fh.read()


def nested(n):
    """n 겹으로 겹친 빈 목록의 JSON 글."""
    return "[" * n + "]" * n


def reason(test, res, what):
    """오류가 ledger-syntax 하나뿐이고 종료 코드 2 다. 그 사정(params.reason)을 돌려준다."""
    test.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]), (what, res["diagnostics"]))
    d = [x for x in res["diagnostics"] if x["code"] == "ledger-syntax"][0]
    test.assertEqual(d["location"]["role"], "ledger", what)
    test.assertNotIn("\n", d["message"], what)
    return d["params"]["reason"]


def leftovers(folder):
    """장부 옆에 남은 임시 파일."""
    return [n for n in os.listdir(folder) if n.startswith(LEDGER + ".") and n.endswith(".tmp")]


def human(cwd, *argv, timeout=600):
    """사람용 CLI(goethe.py)를 별도 프로세스로 돌린다. 지시의 재현과 같다."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv), cwd=cwd,
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


def last_error(test, out, command):
    """사람용 출력의 오류 줄. 오류는 한 줄이고 마지막 줄이다. 감사는 장부를 먼저 읽어 그 한 줄만 찍고, check 는
    검사의 보고를 찍은 뒤 증거를 적으려고 장부를 읽다가 멈춘다(C-46 의 꼴이 어긋난 장부와 같다). 어휘에 없는 emitted
    사건의 주의(결정 361, C-66)는 진술을 읽을 때 나온 것이라 빼고 센다."""
    lines = [ln for ln in out.rstrip("\n").splitlines() if ln and "선언되어 있지 않습니다. 견줄 선언이" not in ln]
    test.assertEqual([ln for ln in lines if ln.startswith("오류:")], lines[-1:], out)
    if command == "audit":
        test.assertEqual(len(lines), 1, out)
    return lines[-1]


class DeepLedgerTest(unittest.TestCase):
    """오류 1: 아주 깊이 겹친 JSON 장부. 고치기 전에는 json.load 의 RecursionError(ValueError 가 아님)로 네 명령이
    Traceback 이었다. 읽어 낼 수 있는 깊이는 파이썬의 판과 스택에 따라 다르다. 3.14 는 지시의 20000겹을 읽어 내고
    맨 위가 사전이 아니라고 적는다."""

    def test_all_commands_both_forms(self):
        want = TOP if readable(VERY_DEEP) else DEEP   # 3.14 에 큰 스택을 주면 읽어 낸다
        for form in FORMS:
            for c in COMMANDS:
                with self.subTest(form=form, command=c):
                    w = Folder(form)
                    self.addCleanup(w.remove)
                    with open(w.path(LEDGER), "w", encoding="utf-8") as fh:
                        fh.write(nested(VERY_DEEP))
                    before = raw(w.path(LEDGER))
                    self.assertEqual(reason(self, w.run(c), (form, c)), want)
                    self.assertEqual(raw(w.path(LEDGER)), before)

    def test_deep_inside_the_handled_feature(self):
        """처리하는 기능의 items 안에 든 깊은 값. 읽지 못하면 deep, 읽어 내는 판이면 그 증거의 꼴이 어긋난 것이다."""
        w = Folder("old")
        self.addCleanup(w.remove)
        led = ledger_of("old")
        text = json.dumps(led, indent=2).replace('"I1": {', '"I1": ' + nested(VERY_DEEP) + ', "I1x": {', 1)
        with open(w.path(LEDGER), "w", encoding="utf-8") as fh:
            fh.write(text)
        why = reason(self, w.run("audit"), "audit")
        self.assertTrue(why == DEEP or why.endswith("의 증거는 증거의 종류를 열쇠로 하는 사전이어야 합니다"), why)
        self.assertEqual(read(w.path(LEDGER)), text)

    def test_the_message_when_json_gives_up(self):
        """json 이 RecursionError 를 내면 판에 상관없이 같은 글이다."""
        w = Folder("old")
        self.addCleanup(w.remove)
        w.put(ledger_of("old"))
        with mock.patch.object(ledger.json, "load", side_effect=RecursionError("maximum recursion depth exceeded")):
            res = w.run("check")
        self.assertEqual(reason(self, res, "check"), DEEP)

    def test_the_evaluation_repro(self):
        """지시의 재현: 빈 폴더에 세 파일과 20000겹의 장부, audit 와 check. Traceback 이 아니라 한 줄 오류, 종료 코드 2."""
        d = tempfile.mkdtemp(prefix="goethe-c47-")
        self.addCleanup(shutil.rmtree, d, True)
        for n in ("commerce.goethe", "place_order.goethe", "small.world"):
            shutil.copy(os.path.join(conformance.PROTOTYPE, n), d)
        with open(os.path.join(d, LEDGER), "w") as fh:
            fh.write(nested(20000))
        for c in ("audit", "check"):
            with self.subTest(command=c):
                code, out, err = human(d, c, "place_order.goethe")
                self.assertEqual(code, 2, (out, err))
                self.assertNotIn("Traceback", out + err)
                self.assertEqual(err, "")
                last = last_error(self, out, c)
                self.assertTrue(last.startswith("오류: .goethe-evidence.json: 증거 장부 .goethe-evidence.json "
                                                "을(를) 읽지 못했습니다: "), last)
                self.assertIn(last.split(": ")[-1], (DEEP, TOP))


class FolderLedgerTest(unittest.TestCase):
    """오류 2: 장부 자리가 폴더이거나 읽을 수 없는 파일. 고치기 전에는 IsADirectoryError(권한이 없으면 PermissionError)의
    Traceback 이었다."""

    def test_a_folder(self):
        for form in FORMS:
            for c in COMMANDS:
                with self.subTest(form=form, command=c):
                    w = Folder(form)
                    self.addCleanup(w.remove)
                    os.mkdir(w.path(LEDGER))
                    self.assertEqual(reason(self, w.run(c), (form, c)), FOLDER)
                    self.assertTrue(os.path.isdir(w.path(LEDGER)))
                    self.assertEqual(os.listdir(w.path(LEDGER)), [])

    def test_an_unreadable_file(self):
        """권한이 없는 파일. root 는 권한을 넘어 읽으므로 여는 자리에서 PermissionError 를 낸다."""
        real = open

        def refuse(path, *a, **k):
            if os.path.basename(str(path)) == LEDGER:
                raise PermissionError(errno.EACCES, "Permission denied", path)
            return real(path, *a, **k)

        for c in COMMANDS:
            with self.subTest(command=c):
                w = Folder("old")
                self.addCleanup(w.remove)
                w.put(ledger_of("old"))
                before = raw(w.path(LEDGER))
                with mock.patch.object(ledger, "open", refuse, create=True):
                    res = w.run(c)
                self.assertEqual(reason(self, res, c), UNREADABLE)
                self.assertEqual(raw(w.path(LEDGER)), before)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "이름 있는 파이프는 POSIX 에만 있다")
    def test_a_pipe(self):
        """보통 파일이 아닌 장부(이름 있는 파이프). 고치기 전에는 여는 자리에서 쓰는 쪽을 끝없이 기다렸다(독립 검토).
        이제 열지 않는다. 고친 것이 풀려도 시험이 멈추지 않게 별도 프로세스로 시간을 두고 돌린다."""
        for c in COMMANDS:
            with self.subTest(command=c):
                w = Folder("old")
                self.addCleanup(w.remove)
                os.mkfifo(w.path(LEDGER))
                code, out, err = human(w.dir, *w.argv(c), timeout=120)
                self.assertEqual((code, err), (2, ""), out)
                self.assertEqual(last_error(self, out, c).split(": ")[-1], SPECIAL)
                self.assertTrue(stat.S_ISFIFO(os.stat(w.path(LEDGER)).st_mode))

    def test_the_evaluation_repro(self):
        """지시의 재현: mkdir .goethe-evidence.json 뒤에 check."""
        w = Folder("old")
        self.addCleanup(w.remove)
        os.mkdir(w.path(LEDGER))
        code, out, err = human(w.dir, "check", "place_order.goethe")
        self.assertEqual((code, err), (2, ""), out)
        self.assertEqual(last_error(self, out, "check"), "오류: .goethe-evidence.json: 증거 장부 .goethe-evidence.json "
                                                         "을(를) 읽지 못했습니다: 파일이 아니라 폴더입니다")


def with_other(led, depth):
    """다른 기능의 항목 Other 에 depth 겹으로 겹친 목록을 더한 장부의 글(지시의 재현과 같은 꼴)."""
    text = json.dumps(led, ensure_ascii=False, indent=2)
    return text[:-2] + ',\n  "Other": {"spec_hash": "x", "items": {"I1": ' + nested(depth) + '}}\n}'


class WriteKeepsLedgerTest(unittest.TestCase):
    """오류 3: 장부를 다시 쓰다가 멈춰도 원래 장부가 남는다. 고치기 전에는 장부를 비운 뒤 json.dump 가 RecursionError 로
    멈춰 깨진 JSON 이 남았다(3.13, 3.14). 이제 글을 먼저 다 지은 뒤 새 파일에 쓰고 os.replace 로 바꿔 끼운다.

    글은 예전의 json.dump 와 같은 파이썬 인코더로 지으므로 약 1000겹이 넘는 값은 어느 판에서도 짓다가 멈춘다. 지시의
    재현(다른 기능의 항목에 1100겹)은 3.9 에서는 읽을 때, 3.13 과 3.14 에서는 글을 지을 때 멈추고, 어느 판이든 같은
    ledger-syntax 한 줄이며 장부는 바이트까지 그대로다. 3.13 과 3.14 가 읽어 내는 더 깊은 값(6000겹)도 같다.
    (독립 검토가 찾음: 3.13 부터 C 로 짓는 json.dumps 를 쓰면 멈추지 않고 쓰지만, 들여쓰기가 깊이의 제곱으로 늘어
    12KB 의 장부가 72MB 가 되었다.) 쓰다가 멈추는 경우는 그 자리를 바꿔 끼워 본다."""

    def test_the_evaluation_repro(self):
        for depth in (1100, 6000):
            for form in FORMS:
                for c in ("check", "test", "monitor"):
                    with self.subTest(depth=depth, form=form, command=c):
                        w = Folder(form)
                        self.addCleanup(w.remove)
                        text = with_other(ledger_of(form), depth)
                        with open(w.path(LEDGER), "w", encoding="utf-8") as fh:
                            fh.write(text)
                        self.assertEqual(reason(self, w.run(c), (depth, form, c)), DEEP)
                        self.assertEqual(read(w.path(LEDGER)), text)
                        self.assertEqual(leftovers(w.dir), [])

    def test_the_human_cli(self):
        """사람용 CLI 로 지시의 재현. check 의 보고 뒤에 한 줄 오류, 종료 코드 2, 장부는 그대로다."""
        w = Folder("old")
        self.addCleanup(w.remove)
        human(w.dir, "check", "place_order.goethe")
        text = with_other(w.ledger(), 1100)
        with open(w.path(LEDGER), "w", encoding="utf-8") as fh:
            fh.write(text)
        code, out, err = human(w.dir, "check", "place_order.goethe")
        self.assertEqual((code, err), (2, ""), out)
        self.assertEqual(last_error(self, out, "check"), "오류: .goethe-evidence.json: 증거 장부 "
                                                         ".goethe-evidence.json 을(를) 읽지 못했습니다: " + DEEP)
        self.assertEqual(read(w.path(LEDGER)), text)
        self.assertEqual(leftovers(w.dir), [])

    def test_when_the_text_cannot_be_made(self):
        """글을 짓다가 RecursionError 가 나면 장부를 건드리지 않고 ledger-syntax 한 줄로 끝낸다. 장부를 쓰는 세 명령, 두 꼴.
        읽기의 한계는 판마다 다르므로, 읽히는 얕은 값을 두고 짓는 자리를 바꿔 끼워 어느 판에서나 이 길을 지난다."""
        real = json.JSONEncoder.iterencode

        def give_up(self, o, *a, **k):
            if isinstance(o, dict) and "Other" in o:
                raise RecursionError("maximum recursion depth exceeded while encoding a JSON object")
            return real(self, o, *a, **k)

        for form in FORMS:
            for c in ("check", "test", "monitor"):
                with self.subTest(form=form, command=c):
                    w = Folder(form)
                    self.addCleanup(w.remove)
                    led = ledger_of(form)
                    led["Other"] = {"spec_hash": "x", "items": {"I1": [[[]]]}}
                    w.put(led)
                    before = raw(w.path(LEDGER))
                    with mock.patch.object(json.JSONEncoder, "iterencode", give_up):
                        res = w.run(c)
                    self.assertEqual(reason(self, res, (form, c)), DEEP)
                    self.assertEqual(raw(w.path(LEDGER)), before)
                    self.assertEqual(leftovers(w.dir), [])

    def folder_with_ledger(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        w.put(ledger_of("old"))
        return w, raw(w.path(LEDGER)), {"PlaceOrder": {"spec_hash": "y", "items": {}}}

    def test_when_writing_stops(self):
        """새 파일에 쓰다가(디스크가 차서) 멈추면 원래 장부가 그대로이고 새 파일은 지운다. 쓰지 못한 것은 감추지 않는다.
        예전에는 그 OSError 가 밖으로 나갔고(Traceback), 평가 반복 7바퀴의 오류 4(C-48)부터는 ledger-write 오류 한 줄이다."""
        w, before, led = self.folder_with_ledger()
        real = os.fdopen

        class Full:
            def __init__(self, fh):
                self.fh = fh

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                self.fh.close()

            def write(self, text):
                self.fh.write(text[: len(text) // 2])
                self.fh.flush()
                raise OSError(errno.ENOSPC, "No space left on device")

        with mock.patch.object(ledger.os, "fdopen", lambda fd, *a, **k: Full(real(fd, *a, **k))):
            with self.assertRaises(GoetheError) as cm:
                ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(cm.exception.code, "ledger-write")
        self.assertEqual(raw(w.path(LEDGER)), before)
        self.assertEqual(leftovers(w.dir), [])

    def test_when_replacing_stops(self):
        w, before, led = self.folder_with_ledger()
        with mock.patch.object(ledger.os, "replace", side_effect=OSError(errno.EIO, "I/O error")):
            with self.assertRaises(GoetheError) as cm:
                ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(cm.exception.code, "ledger-write")      # C-48(평가 반복 7바퀴의 오류 4)
        self.assertEqual(raw(w.path(LEDGER)), before)
        self.assertEqual(leftovers(w.dir), [])

    def test_a_plain_write(self):
        """바르게 쓰면 글은 예전(json.dump 에 같은 인자)과 바이트까지 같고, 임시 파일이 남지 않는다."""
        w, _, led = self.folder_with_ledger()
        led["PlaceOrder"]["items"] = {"I1": {"checked": "checked up to small · 한글"}}
        ledger.ledger_write(w.path("place_order.goethe"), led)
        want = tempfile.TemporaryFile("w+", encoding="utf-8")
        self.addCleanup(want.close)
        json.dump(led, want, ensure_ascii=False, indent=2)
        want.seek(0)
        self.assertEqual(read(w.path(LEDGER)), want.read())
        self.assertEqual(leftovers(w.dir), [])

    def test_a_new_ledger(self):
        """장부가 없던 폴더에 처음 쓴다."""
        w = Folder("old")
        self.addCleanup(w.remove)
        self.assertEqual(w.run("check")["exit"], 0)
        self.assertIn("PlaceOrder", w.ledger())
        self.assertEqual(leftovers(w.dir), [])

    @unittest.skipIf(os.name == "nt", "파일의 권한 비트는 POSIX 에서만 본다")
    def test_the_mode_stays(self):
        """있던 장부의 권한은 예전(그 자리에 다시 씀)처럼 그대로다."""
        w, _, led = self.folder_with_ledger()
        os.chmod(w.path(LEDGER), 0o640)
        ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(stat.S_IMODE(os.stat(w.path(LEDGER)).st_mode), 0o640)

    @unittest.skipIf(os.name == "nt", "소유자와 ACL 은 POSIX 에서만 본다")
    def test_the_owner_and_access_acl_stay(self):
        """있던 장부의 소유자와 그룹(root 일 때), 접근 ACL(파일 체계가 받으면)도 예전처럼 그대로다. 바꿔 끼우는 새 파일은
        쓰는 사람의 것으로 생기므로 옮겨 준다(독립 검토. tools/migrate_stage1.py 의 write_new 와 같다)."""
        w, _, led = self.folder_with_ledger()
        acl = access_acl(w.path(LEDGER), 1001)
        try:
            os.chown(w.path(LEDGER), 65534, 65534)
            owned = True
        except OSError:
            owned = False
        if acl is None and not owned:
            self.skipTest("이 파일 체계와 사용자로는 소유자도 ACL 도 바꿀 수 없습니다")
        ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(json.loads(read(w.path(LEDGER))), led)
        if owned:
            after = os.stat(w.path(LEDGER))
            self.assertEqual((after.st_uid, after.st_gid), (65534, 65534))
        if acl is not None:
            self.assertEqual(os.getxattr(w.path(LEDGER), "system.posix_acl_access"), acl)
        self.assertEqual(leftovers(w.dir), [])

    @unittest.skipUnless(hasattr(os, "link"), "하드 링크를 만들 수 없다")
    def test_a_hard_linked_ledger(self):
        """다른 이름과 하드 링크로 이어진 장부는 예전처럼 그 자리에 써서, 그 이름도 새 글을 본다(독립 검토)."""
        w, _, led = self.folder_with_ledger()
        try:
            os.link(w.path(LEDGER), w.path("twin.json"))
        except OSError as e:
            self.skipTest(f"하드 링크를 만들 수 없습니다: {e}")
        ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(json.loads(read(w.path("twin.json"))), led)
        self.assertEqual(os.stat(w.path(LEDGER)).st_nlink, 2)
        self.assertEqual(leftovers(w.dir), [])

    def test_a_linked_ledger(self):
        """장부가 다른 파일을 가리키는 링크이면 예전처럼 링크는 두고 가리키는 파일을 바꾼다."""
        w, before, led = self.folder_with_ledger()
        os.rename(w.path(LEDGER), w.path("kept.json"))
        try:
            os.symlink("kept.json", w.path(LEDGER))
        except (OSError, NotImplementedError) as e:
            self.skipTest(f"링크를 만들 수 없습니다: {e}")
        ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertTrue(os.path.islink(w.path(LEDGER)))
        self.assertEqual(json.loads(read(w.path("kept.json"))), led)
        self.assertEqual([n for n in os.listdir(w.dir) if n.endswith(".tmp")], [])   # 새 파일은 가리키는 파일 옆에 생긴다

    def test_when_no_new_file_can_be_made(self):
        """폴더에 새 파일을 만들 수 없으면 예전처럼 그 자리에 쓴다(쓰기가 되던 곳에서 실패하지 않게)."""
        w, _, led = self.folder_with_ledger()
        with mock.patch.object(ledger.os, "open", side_effect=PermissionError(errno.EACCES, "Permission denied")):
            ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(json.loads(read(w.path(LEDGER))), led)
        self.assertEqual(leftovers(w.dir), [])

    def test_a_read_only_ledger_is_not_replaced(self):
        """쓸 수 없는(읽기 전용) 장부는 바꿔 끼우지 않고 예전처럼 그 자리에 쓰려다 멈춘다. 바꿔 끼우기는 폴더의 권한만
        보므로, 그러지 않으면 보호한 장부가 바뀐다(독립 검토). root 는 권한을 넘어 쓰므로 쓸 수 없는 것으로 꾸민다.
        멈춤은 예전에는 PermissionError(Traceback)였고, 평가 반복 7바퀴의 오류 4(C-48)부터는 ledger-write 오류 한 줄이다."""
        w, before, led = self.folder_with_ledger()
        real = open

        def refuse(path, mode="r", *a, **k):
            if os.path.basename(str(path)) == LEDGER and "w" in mode:
                raise PermissionError(errno.EACCES, "Permission denied", path)
            return real(path, mode, *a, **k)

        with mock.patch.object(ledger.os, "access", return_value=False), \
                mock.patch.object(ledger, "open", refuse, create=True):
            with self.assertRaises(GoetheError) as cm:
                ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(cm.exception.code, "ledger-write")
        self.assertEqual(raw(w.path(LEDGER)), before)
        self.assertEqual(leftovers(w.dir), [])

    @unittest.skipIf(os.name == "nt" or not hasattr(os, "geteuid") or os.geteuid() == 0,
                     "root 가 아닌 POSIX 사용자만 읽기 전용 파일에 쓰지 못한다")
    def test_a_read_only_ledger_for_real(self):
        """같은 것을 실제 권한으로(GitHub Actions 처럼 root 가 아닐 때)."""
        w, before, led = self.folder_with_ledger()
        os.chmod(w.path(LEDGER), 0o444)
        self.addCleanup(os.chmod, w.path(LEDGER), 0o644)
        with self.assertRaises(GoetheError) as cm:
            ledger.ledger_write(w.path("place_order.goethe"), led)
        self.assertEqual(cm.exception.code, "ledger-write")
        self.assertEqual(raw(w.path(LEDGER)), before)
        self.assertEqual(leftovers(w.dir), [])


RUN_KEYS = ("walks", "length", "seed", "max_states")
NOT_INTEGERS = ["many", 2.5, True, None, [20], {"n": 20}]


class TestedRunTest(unittest.TestCase):
    """오류 4 가운데 꼴이 틀린 값: tested_impl 의 실행 인자(walks, length, seed, max_states)가 정수가 아니면 ledger-syntax.
    감사가 그 값을 test 의 같은 이름의 인자로 다시 넘기는데 test 는 정수만 받는다(argparse type=int). 고치기 전에는 감사가
    tested 를 무효로 판정했고(종료 코드 1), 장부를 쓰는 세 명령은 통과했다(test --impl 은 그 기록을 덮어씀).
    크기와 부호는 보지 않는다. test 가 받는 값이라 감사도 지금처럼 다룬다(1 보다 작은 walks 와 length 는 무효)."""

    def put(self, form, key, value):
        w = Folder(form)
        self.addCleanup(w.remove)
        led = ledger_of(form)
        led[FORMS[form]["name"]]["tested_impl"][key] = value
        w.put(led)
        return w, led

    def test_not_integers(self):
        for form in FORMS:
            for key in RUN_KEYS:
                for value in NOT_INTEGERS:
                    commands = COMMANDS if value == "many" else ("audit",)
                    for c in commands:
                        with self.subTest(form=form, key=key, value=value, command=c):
                            w, led = self.put(form, key, value)
                            why = reason(self, w.run(c), (form, key, value, c))
                            flag = key.replace("_", "-")
                            self.assertEqual(why, f"기능 {FORMS[form]['name']} 의 tested_impl 의 {key} 는 정수여야 "
                                                  f"합니다(test 의 --{flag} 에 다시 넘기는 값)")
                            self.assertEqual(w.ledger(), led)

    def test_what_test_takes_is_judged_as_before(self):
        """0 은 test 가 받는 값이다. 감사는 지금처럼 tested 를 무효(걸음 없음)로 판정한다. 음수는 C-49 의 결정 249 부터 test 의
        인자 오류이고, 장부에 적힌 음수는 C-51 의 결정 252 부터 ledger-syntax 다(tests.test_c51_review_answers)."""
        for key in ("walks", "length"):
            for value in (0,):
                with self.subTest(key=key, value=value):
                    w, _ = self.put("old", key, value)
                    res = w.run("audit")
                    self.assertEqual(res["exit"], 1)
                    self.assertNotIn("ledger-syntax", codes(res))
                    self.assertIn("tested-void", [d["code"] for d in res["diagnostics"]])

    def test_a_missing_argument_is_judged_as_before(self):
        for key in RUN_KEYS:
            with self.subTest(key=key):
                w = Folder("old")
                self.addCleanup(w.remove)
                led = ledger_of("old")
                del led["PlaceOrder"]["tested_impl"][key]
                w.put(led)
                res = w.run("audit")
                self.assertEqual(res["exit"], 1)
                self.assertNotIn("ledger-syntax", codes(res))
                self.assertIn("tested-void", [d["code"] for d in res["diagnostics"]])

    def test_large_values_are_read(self):
        """아주 큰 값(평가의 walks 3000000)도 정수이므로 읽는다. 감사를 돌리지는 않는다(끝나지 않음. 남은 질문).
        walks 와 length 는 평가 반복 7바퀴의 W-1(결정 245, C-48)부터 test 의 위 한계를 넘으면 ledger-syntax 라
        seed 와 max_states 만 본다(tests/test_c48_review_fixes.py 의 RunLimitTest 가 walks 와 length 를 본다)."""
        for key in ("seed", "max_states"):
            with self.subTest(key=key):
                w, led = self.put("old", key, 3000000)
                self.assertEqual(ledger.ledger_load(w.path("place_order.goethe"), "PlaceOrder"), led)

    def test_the_test_command_takes_integers_only(self):
        """test 의 네 인자는 정수만 받는다(꼴이 틀린 값을 장부의 꼴이 어긋난 것으로 보는 근거)."""
        w = Folder("old")
        self.addCleanup(w.remove)
        for flag in ("--walks", "--length", "--seed", "--max-states"):
            for value in ("many", "2.5", "true"):
                with self.subTest(flag=flag, value=value):
                    res = cli.run(["test", w.path("place_order.goethe"), "--impl", w.path("order_service.py"),
                                   flag, value])
                    self.assertEqual((res["exit"], codes(res)), (2, ["bad-arguments"]))


class ReadmeTest(unittest.TestCase):
    """오류 5: 최상위 README.md 의 낡은 글. 예시가 하나라고 적던 세 곳, 승인 절차가 없다던 곳, playground 의 상태 칸."""

    def setUp(self):
        self.text = read(os.path.join(ROOT, "README.md"))

    def test_the_old_sentences_are_gone(self):
        for old in ("예시 기능 하나입니다", "주문 접수 예시 하나를", "예시가 하나뿐입니다", "`policy` 결정표",
                    "가장 얇은 작업실까지 구현"):
            self.assertNotIn(old, self.text)

    def test_what_it_says_now_is_there(self):
        """README 가 가리키는 예시와 승인 기록이 저장소에 있다. 예시의 수는 적지 않는다(낡지 않게)."""
        self.assertIn("**기능 사이의 합성이 없습니다.**", self.text)
        for target in ("goethe-lang/prototype/place_order.approval", "goethe-lang/docs/proposals/goethe-2-examples/",
                       "goethe-lang/docs/proposals/goethe-2-core-grammar.md"):
            self.assertIn(f"]({target})", self.text)
            self.assertTrue(os.path.exists(os.path.join(ROOT, target)), target)
        features = [n for n in os.listdir(conformance.PROTOTYPE) if n.endswith(".goethe")
                    and read(os.path.join(conformance.PROTOTYPE, n)).startswith("feature ")]
        self.assertGreater(len(features), 1, features)
        self.assertGreater(len([d for d in os.listdir(EXAMPLES) if os.path.isdir(os.path.join(EXAMPLES, d))]), 1)
        status = [ln for ln in self.text.splitlines() if ln.startswith("| [`goethe-playground/`]")][0]
        self.assertIn("책 《Goethe 읽는 법》", status)
        self.assertIn("작업실은 본판 전", status)


class DefineCycleDocTest(unittest.TestCase):
    """오류 6: 제안 문서 17.2 할 일 6. RecursionError 로 멈춘다던 글을 지금 동작으로 고쳤다. 그 동작도 함께 본다."""

    def test_the_text(self):
        proposal = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))
        six = [ln for ln in proposal.split("### 17.2", 1)[1].split("### 17.3", 1)[0].splitlines()
               if ln.startswith("  6. ")][0]
        self.assertNotIn("RecursionError로 멈추고", six)
        self.assertIn("RecursionError로 멈췄습니다", six)                 # 2바퀴 때의 일로만 남는다
        self.assertIn("새 꼴은 어휘를 읽을 때 고리를 `define-cycle` 오류로 막습니다", six)
        self.assertIn("탐색이 평가하지 않는 옛 꼴의 고리는", six)
        self.assertNotIn("다가 병합된 뒤 검사기 쪽 반영으로 따로 합니다", six)

    def test_what_it_says(self):
        """새 꼴은 쓰이지 않는 고리도 읽을 때 막고, 옛 꼴은 쓰이는 고리만 탐색에서 define-cycle 이고 쓰이지 않는 고리는
        지나갔다. 1단계의 사부터 옛 꼴은 grammar-form 이고 예시(prototype)가 새 꼴이라, 주문 접수에서도 쓰이는 고리와
        쓰이지 않는 고리가 모두 읽을 때의 define-cycle 이다. 옛 꼴은 어휘까지 읽지 않는다."""
        new = Copy(self, ("gate.goethe", "gate.world", "pass_turnstile.goethe"), os.path.join(EXAMPLES, "gate"))
        new.append("gate.goethe", "\ndefine selfy(turnstile) : Coins\n  is selfy(turnstile: turnstile)\n")
        res = new.check("pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["define-cycle"]))
        sub = "  is (stock.on_hand - stock.reserved) since PlaceOrder.I1"
        used = Copy(self, ORDER).edit("commerce.goethe", sub, "  is available(stock: stock)")
        res = used.check("place_order.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["define-cycle"]))
        unused = Copy(self, ORDER).append("commerce.goethe", "\ndefine selfy(stock) : Count\n  is selfy(stock: stock)\n")
        res = unused.check("place_order.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["define-cycle"]))
        old = old_form(Copy(self, ORDER)).append("commerce.goethe", "\ndefine selfy(stock) : Count\n  is selfy(stock)\n")
        res = old.check("place_order.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["grammar-form"]))


def conflicts(res):
    return [d["params"]["id"] for d in res["diagnostics"] if d["code"] == "example-conflict"]


class ExpectNamesTest(unittest.TestCase):
    """오류 7(문서 쪽만): guide-ai.md 213행(C-58 이 4절에 36줄을 더하기 전에는 177행)의 expect 의 이름. C-47 은 단서를 더하고 검사기의 판정은 바꾸지 않았다.
    소유자가 설계 변경 6-1 에 (가)로 답해(결정 213) 1단계의 사부터 새 꼴에서 expect 가 읽지 못하는 이름(범위에 없는
    이름, 표의 대상이 아닌 인스턴스에 바로 붙인 .필드)은 읽을 때의 오류 example-expect(종료 코드 2)다. 아래는 그 판정과
    guide-ai.md 213행의 글이다(자세한 시험은 test_c37_switch.ExpectNames)."""

    def test_the_text(self):
        lines = read(os.path.join(DOCS, "guide-ai.md")).splitlines()
        line = lines[209]                       # 2단계의 바가 §3 의 본보기에서 policy 절 세 줄을 지웠다
        self.assertTrue(line.startswith("- `examples`의 `trace`와 `expect`에서는 범위 파일의 인스턴스 이름"), line)
        # 1단계의 사부터 옛 꼴의 예(available(stock of A))를 빼고 결정 213(example-expect)의 글로 고쳤다(주 세션)
        for piece in ("표(`lifecycle`이나 `reactions`)의 대상 엔티티의 인스턴스(`o1.state`)뿐이다",
                      "`<엔티티> of <이름>`으로 찾아", "`change(till: till of t1)`",
                      "`for some`으로 고른다", "(`example-expect`, 종료 코드 2)",
                      "`till of t1.paid`도 안쪽의 `t1.paid`를 먼저 읽어 같은 오류다",
                      "대상의 인스턴스에 없는 필드(`o1.zzz`)와 열거 값에 붙인 `.필드`(`Active.value`)도 자리와 상관없이 같은 오류다"):
            self.assertIn(piece, line)
        self.assertNotIn("`available(stock of A)`", line)
        # 소유자의 답(PR #180 의 남은 질문 29, 결정 223)으로 없는 필드도 읽을 때의 오류가 되어 옛 단서(example-conflict)를 거뒀다
        self.assertNotIn("`example-conflict`", line)

    def old_form(self, expects):
        c = old_form(Copy(self, ORDER))
        c.append("place_order.goethe", "".join(f"  E{8 + i}  trace: Submit(o1)\n      expect: {e}\n"
                                                for i, e in enumerate(expects)))
        return c.check("place_order.goethe")

    def test_old_form(self):
        """옛 꼴은 지시의 재현 E8(A.on_hand equals 3) 따위를 충돌로 보았다(small.world 에서 A 의 on_hand 는 3). 1단계의
        사부터 옛 꼴은 grammar-form 이라 예시까지 읽지 않는다(새 꼴의 판정은 아래 test_new_form*)."""
        res = self.old_form(["A.on_hand equals 3", "stock of A.on_hand equals 3", "zzz.on_hand equals 3",
                             "o9.state equals Draft", "available(stock of A) equals 1",
                             "for some stock in stocks: stock.on_hand equals 3", "o1.state equals AwaitingPayment"])
        self.assertEqual((res["exit"], codes(res)), (2, ["grammar-form"]), res["diagnostics"])

    def test_new_form(self):
        c = Copy(self, ("gate.goethe", "gate.world", "pass_turnstile.goethe"), os.path.join(EXAMPLES, "gate"))
        c.append("gate.goethe", "\nentity Till\n  paid : Coins\n\ndefine change(till) : Coins\n  is till.paid\n")
        c.append("gate.world", "  till k1: paid 2\n")
        c.append("pass_turnstile.goethe", "".join(
            f"  E{2 + i}  trace: Coin(t1)\n      expect: {e}\n" for i, e in enumerate(
                ["k1.paid equals 2", "zz.paid equals 2", "change(till: till of k1) equals 2",
                 "for some till in tills: till.paid equals 2", "t1.held equals 1"])))
        res = c.check("pass_turnstile.goethe", "--world", "gate.world")
        # 결정 213: 대상이 아닌 인스턴스의 .필드(k1.paid)와 범위에 없는 이름(zz)은 충돌이 아니라 읽을 때의 오류다
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertEqual([(d["code"], d["location"]["statement"]) for d in res["diagnostics"]],
                         [("example-expect", "E2"), ("example-expect", "E3")])
        self.assertIn("till of k1 로 찾아", res["diagnostics"][0]["message"])
        # 그 둘을 빼면 나머지(<엔티티> of <이름>을 정의의 인자로, for some, 대상의 인스턴스의 .필드)는 읽고 통과한다
        c.edit("pass_turnstile.goethe", "  E2  trace: Coin(t1)\n      expect: k1.paid equals 2\n", "")
        c.edit("pass_turnstile.goethe", "  E3  trace: Coin(t1)\n      expect: zz.paid equals 2\n", "")
        res = c.check("pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_new_form_lookup_with_a_field(self):
        """새 꼴에서 <엔티티> of <이름>.<필드> 는 충돌이 아니라 읽을 때의 오류다(옛 꼴은 충돌. 독립 검토). C-47 에서는 식의
        종류 오류(expr-kind)였다. 1단계의 사부터는 대상이 아닌 인스턴스의 .필드(k1.paid)를 먼저 읽어 example-expect 이고
        (결정 213), 대상의 인스턴스의 필드(t1.held)를 찾으면 그대로 expr-kind 다."""
        c = Copy(self, ("gate.goethe", "gate.world", "pass_turnstile.goethe"), os.path.join(EXAMPLES, "gate"))
        c.append("gate.goethe", "\nentity Till\n  paid : Coins\n")
        c.append("gate.world", "  till k1: paid 2\n")
        c.append("pass_turnstile.goethe", "  E2  trace: Coin(t1)\n      expect: till of k1.paid equals 2\n")
        res = c.check("pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["example-expect"]), res["diagnostics"])
        c.edit("pass_turnstile.goethe", "till of k1.paid", "till of t1.held")
        res = c.check("pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]), res["diagnostics"])

    def test_the_target_of_a_reactions_table(self):
        """상태 없는 기능의 reactions 표의 대상 엔티티의 인스턴스에도 .필드를 바로 붙인다(dispenser/)."""
        d = os.path.join(EXAMPLES, "dispenser")
        names = [n for n in os.listdir(d) if n.endswith((".goethe", ".world"))]
        c = Copy(self, names, d)
        feature = [n for n in names if n.endswith(".goethe") and read(c.path(n)).startswith("feature ")][0]
        world = [n for n in names if n.endswith(".world")][0]
        c.append(feature, "\nexamples\n  E1  trace: Take(d1)\n      expect: d1.upcoming equals 2\n"
                          "  E2  trace: Take(d1)\n      expect: d1.upcoming equals 3\n")
        res = c.check(feature, "--world", world)
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertEqual(conflicts(res), ["E2"])                    # 읽고 값을 견준다(E1 은 통과)
        self.assertEqual(codes(res), ["example-conflict"])


if __name__ == "__main__":
    unittest.main()
