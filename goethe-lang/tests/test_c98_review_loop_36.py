# -*- coding: utf-8 -*-
"""C-98 의 시험: 평가 반복 36바퀴의 오류 하나와 작은 글.

1. 명령에 준 파일이 있지만 보통 파일이 아니면(폴더, 파이프, 장치) 받지 않고 그 까닭과 할 일을 말하는 것(결정 471).
2. /dev/stdin 에 파일을 돌려 넣은 로그는 읽고, 파이프로 준 로그는 읽지 않는다는 안내서와 결정 470 의 글(오류 1).
3. count of 의 괄호 안이 항이라는 6장의 표와 치트북의 글.

  cd goethe-lang
  python3 -m unittest tests.test_c98_review_loop_36
"""
import json
import os
import re
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import codes, read
from tests.test_c54_tools import tools
from tests.test_c94_review_loop_32 import folder
from goethe_lang import cli, registry

DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
FOLDER = "파일이 아니라 폴더입니다. 파일의 경로를 줍니다"
SPECIAL = "보통 파일이 아닙니다(파이프나 장치 따위). 파일로 저장해 그 경로를 줍니다"
LEDGER = ".goethe-evidence.json"


@unittest.skipUnless(hasattr(os, "mkfifo"), "이름 있는 파이프는 POSIX 에만 있다")
class NotAFileTest(unittest.TestCase):
    """파이프는 열면 쓰는 쪽을 끝없이 기다리므로, 여는 자리가 있으면 이 시험은 끝나지 않는다."""

    def spots(self, c):
        os.mkdir(c.path("dir"))
        os.mkfifo(c.path("pipe"))
        os.symlink("pipe", c.path("to_pipe"))
        return ((c.path("dir"), FOLDER), (c.path("pipe"), SPECIAL), (c.path("to_pipe"), SPECIAL), (os.devnull, SPECIAL))

    def refused(self, res, role, what, reason):
        self.assertEqual((res["exit"], codes(res)), (2, ["file-not-found"]))
        d = res["errors"][0]
        self.assertEqual((d["location"]["role"], d["params"]["form"], d["params"]["reason"]), (role, "not-file", reason))
        self.assertEqual(d["message"], f"{what} 파일 {d['params']['path']} 을(를) 읽지 못했습니다: {reason}")
        self.assertIn(d["message"], cli.render(res))
        self.assertIn("파이프나 장치로 준 것이면 파일로 저장해 그 경로로 다시 실행한다.", d["repairs"]["allowed"])

    def test_every_file_of_a_feature(self):
        c = folder(self, "cafe", "c97")
        for spot, reason in self.spots(c):
            for role, what, argv in (("log", "로그", ("monitor", "pour.goethe", spot, "--world", "one.world")),
                                     ("feature", "기능", ("check", spot, "--world", "one.world")),
                                     ("feature", "기능", ("monitor", spot, "good.jsonl", "--world", "one.world")),
                                     ("feature", "기능", ("audit", spot, "--world", "one.world")),
                                     ("feature", "기능", ("diff", spot, c.path("pour.goethe"), "--world", "one.world")),
                                     ("feature", "기능", ("diff", "pour.goethe", spot, "--world", "one.world")),
                                     ("world", "범위", ("check", "pour.goethe", "--world", spot)),
                                     ("impl", "구현", ("test", "pour.goethe", "--impl", spot, "--world", "one.world"))):
                with self.subTest(spot=spot, argv=argv[:2]):
                    self.refused(c.run(*argv), role, what, reason)
        self.assertFalse(os.path.exists(c.path(LEDGER)))

    def test_the_files_of_a_function(self):
        c = tools(self, "cut.goethe")
        for spot, reason in self.spots(c):
            for role, what, argv in (("world", "범위", ("check", "cut.goethe", "--world", spot)),
                                     ("impl", "구현", ("test", "cut.goethe", "--impl", spot, "--world", c.path("pool.world")))):
                with self.subTest(spot=spot, role=role):
                    self.refused(c.run(*argv), role, what, reason)

    def test_the_default_world(self):
        c = folder(self, "cafe", "c97")
        os.mkfifo(c.path("small.world"))
        self.refused(c.run("check", "pour.goethe"), "world", "범위", SPECIAL)

    def test_a_missing_file_is_still_not_found(self):
        c = folder(self, "cafe", "c97")
        os.symlink("gone.jsonl", c.path("link.jsonl"))
        for name in ("none.jsonl", "link.jsonl", "none/none.jsonl"):
            with self.subTest(name):
                res = c.run("monitor", "pour.goethe", c.path(name), "--world", "one.world")
                d = res["errors"][0]
                self.assertEqual((res["exit"], codes(res), d["params"]), (2, ["file-not-found"], {"what": "로그", "path": d["params"]["path"]}))
                self.assertEqual(d["message"], f"로그 파일 {d['params']['path']} 을(를) 찾지 못했습니다")


@unittest.skipUnless(os.path.exists("/dev/stdin"), "/dev/stdin 이 있는 곳에서만")
class StandardInputTest(unittest.TestCase):
    """오류 1. 안내서와 결정 470 이 말하는 로그: 돌려 넣은 파일은 읽고 장부에 남고, 파이프는 읽지 않고 남지 않는다."""

    def setUp(self):
        self.c = folder(self, "cafe", "c97")

    def monitor(self, path, **more):
        return subprocess.run([sys.executable, "-W", "ignore", os.path.join(conformance.PROTOTYPE, "goethe.py"), "monitor", "pour.goethe", path,
                               "--world", "one.world"], cwd=self.c.dir, capture_output=True, **more)

    def test_a_redirected_file_is_read(self):
        for name, exit in (("good.jsonl", 0), ("bad.jsonl", 1)):
            with self.subTest(name), open(self.c.path(name), "rb") as fh:
                self.assertEqual(self.monitor("/dev/stdin", stdin=fh).returncode, exit)
        logs = json.loads(read(self.c.path(LEDGER)))["Pour"]["monitored_logs"]
        self.assertEqual({os.path.basename(r["path"]) for r in logs.values()}, {"stdin"})

    def test_a_pipe_is_not(self):
        with open(self.c.path("good.jsonl"), "rb") as fh:
            data = fh.read()
        got = [self.monitor("/dev/stdin", input=data)]
        r, w = os.pipe()        # 셸의 <(…) 가 주는 경로
        try:
            os.write(w, data)
            os.close(w)
            if os.path.exists(f"/dev/fd/{r}"):
                got.append(self.monitor(f"/dev/fd/{r}", pass_fds=(r,)))
        finally:
            os.close(r)
        for one in got:
            out = one.stdout.decode("utf-8") + one.stderr.decode("utf-8")
            self.assertEqual((one.returncode, SPECIAL in out, "찾지 못했습니다" in out), (2, True, False), out)
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))


class DocsTest(unittest.TestCase):
    def text(self, *path):
        return read(os.path.join(DOCS, *path))

    def test_no_document_says_that_a_pipe_is_read(self):
        self.assertIn("파이프는 받지 않고(결정 471), `/dev/stdin < 파일`로 돌려 넣은 로그는 감사가 다시 읽지 못해 그 증거가 무효다(결정 470)", self.text("guide-ai.md"))
        self.assertIn("파이프로 준 로그는 `monitor`가 받지 않습니다", self.text("guide-human.md"))
        self.assertIn("파이프로 준 기록은 `monitor`가 처음부터 받지 않습니다(종료 코드 2)", self.text("language", "12-evidence.md"))
        for path in (("guide-ai.md",), ("guide-human.md",), ("language", "12-evidence.md")):
            self.assertNotRegex(self.text(*path), r"파이프로 넣|파이프나 `/dev/stdin`")

    def test_what_to_do_is_told(self):
        guide = registry.lookup("file-not-found").guide
        self.assertIs(guide, registry.lookup("file-unreadable").guide)
        self.assertIn("보통 파일이 아니거나(폴더, 파이프, 장치)", self.text("guide-ai.md"))

    def test_the_argument_of_count_of(self):
        """부록 가의 문법과 같은 말이다. 셈을 괄호 없이 적으면 읽지 못한다."""
        self.assertRegex(self.text("language", "appendix-a-grammar.md"), r'"count of" 이름 "\(" 항 "\)"')
        for path in (("language", "06-conditions.md"), ("cheatsheet.md",)):
            self.assertEqual(re.findall(r"`count of <사건>\((<[^>]+>)\)`, |\| 항 \| `count of <사건>\((<[^>]+>)\)`", self.text(*path)),
                             [("<항>", "") if path[0] == "language" else ("", "<항>")])
        for arg, exit in (("guest", 0), ("(guest)", 0), ("guest + 1", 2)):
            with self.subTest(arg):
                c = folder(self, "cafe", "c97")
                c.edit("pour.goethe", "always\n  none", f"always\n  I1  for every guest in guests: (count of Leave({arg})) at most 1\n      requires checked")
                res = c.run("check", "pour.goethe", "--world", "one.world")
                self.assertEqual(res["exit"], exit, res["errors"])


if __name__ == "__main__":
    unittest.main()
