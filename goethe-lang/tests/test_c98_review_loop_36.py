# -*- coding: utf-8 -*-
"""C-98 의 시험: 평가 반복 36바퀴의 오류 하나와 작은 글, 다시 여쭌 결정 하나.

1. 명령에 준 파일이 있지만 보통 파일이 아니면(폴더, 파이프, 장치) 받지 않고 그 까닭과 할 일을 말하는 것(결정 471).
2. /dev/stdin 에 파일을 돌려 넣은 로그는 읽고, 파이프로 준 로그는 읽지 않는다는 안내서와 결정 470 의 글(오류 1).
3. count of 의 괄호 안이 항이라는 6장의 표와 치트북의 글.
4. 견주지 않은 출력의 효과가 바꾼 표의 대상 자신의 수도 monitor 와 audit 이 반영하는 것(결정 472).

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
from tests.test_c97_review_loop_35 import BROKEN, LATE, MISSING, WRONG, Cafe, log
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


FARE = ["in Arrive ride=r fare==2", "out Charged ride=r fare==2"]         # 이 기능들이 받지 않는 사건과 그 뒤의 출력. c 의 till 을 2 늘린다
SWAP = ["in Sell cab=c price==2", "in Swap cab=c"]                        # till 이 5 에서 7 이 되고 넘긴 칸에 닿는다


def spent(n, cab="c"):
    return f"out Spent cab={cab} money=={n}"


def close(n, cab="c"):
    return [f"in ClockOut cab={cab}", f"out Settled cab={cab} money=={n}"]


class OwnNumberTest(Cafe):
    """택시의 기능 둘. WorkShift 는 till 을 읽기만 하고, DayShift 는 제 행의 does 로도 바꾼다. till 은 c 가 5, d 가 1 에서 시작한다."""
    WORLDS = {"work_shift.goethe": "work.world", "day_shift.goethe": "day.world"}
    DAY = "day_shift.goethe"

    def setUp(self):
        self.c = folder(self, "cab", "c98")

    def test_the_number_that_others_changed_is_read(self):
        self.same((("실제 수", FARE + close(7), (0, [])), ("옛 수", FARE + close(5), (1, WRONG)), ("바뀌지 않음", close(5), (0, []))), "work_shift.goethe")
        self.same((("넘긴 칸 뒤 그 인스턴스", SWAP + [spent(3)] + close(4), (0, [])), ("옛 수", SWAP + [spent(3)] + close(7), (1, WRONG)),
                   ("넘긴 칸 뒤 다른 인스턴스", SWAP + ["out Charged ride=q fare==2"] + close(3, "d"), (0, [])), ("다른 인스턴스의 옛 수", SWAP + ["out Charged ride=q fare==2"] + close(1, "d"), (1, WRONG)),
                   ("한 걸음의 출력은 모은 뒤에 본다", SWAP + ["out Charged ride=r fare==3", spent(4)] + close(6), (0, [])),
                   ("양은 그 걸음 앞의 수", ["in Arrive ride=q fare==1", "out Charged ride=q fare==1", "out Doubled cab=d"] + close(3, "d"), (0, []))), self.DAY)

    def test_a_row_of_its_own_changes_the_same_number(self):
        """does 와 남의 효과가 저마다 한 번만 더해진다: 5 + 2 + 2, 그리고 0 으로 둔 뒤에는 0 + 2."""
        self.same((("행, 효과", SWAP[:1] + FARE + close(9), (0, [])), ("효과, 행", FARE + SWAP[:1] + close(9), (0, [])),
                   ("조건이 읽음: 9 에 2 를 더 받지 않는다", SWAP[:1] + FARE + SWAP[:1] + close(9), (0, [])),
                   # emitted 에 없는 출력은 넘기지 않은 칸 뒤에서도 더한다(C-99, 결정 473. 예전에는 close(7) 이 (1, [UNEXPECTED]) 였다)
                   ("넘기지 않은 칸 뒤, 옛 수", SWAP[:1] + [spent(1)] + close(7), (1, WRONG)), ("넘기지 않은 칸 뒤", SWAP[:1] + [spent(1)] + close(6), (0, []))), self.DAY)
        self.c.edit("day_shift.goethe", "emitted  : Settled, Alarm", "emitted  : Settled, Alarm, Spent")      # 제 출력은 그런 효과를 가질 수 없어 두 번 셈할 것이 없다
        self.assertEqual(codes(self.monitor(close(5), self.DAY)), ["effect-target"])

    def test_a_deadline_reads_it(self):
        """L1 은 'within 9 seconds of Settled(cab): cab.till equals 0' 이다."""
        end = "+20 in Arrive ride=r fare==0"
        self.same((("정산 뒤에 채움", close(5) + FARE + [end], (1, [LATE])), ("기한 뒤에 채움", close(5) + ["+20 " + FARE[0], FARE[1]], (0, [])),
                   ("채웠다가 비움", close(5) + FARE + ["in Arrive ride=r fare==0", spent(2), end], (0, []))), self.DAY)

    def test_the_state_and_the_counts_are_left(self):
        """효과 뒤에도 On 이라 정산하고, A1(Swap: only after Sell)은 견주지 않은 출력이 있어도 Sell 을 기다린다."""
        self.same((("상태", FARE + close(7) + close(0)[:1], (0, [])), ("가정", FARE + ["in Swap cab=c", "out Alarm cab=c", spent(1)] + close(6), (1, [BROKEN])),
                   ("효과가 없는 출력", ["in Arrive ride=r fare==0", "out Waved cab=c"] + close(5), (0, []))), self.DAY)

    def test_it_stops_where_the_number_is_lost(self):
        """그 출력들은 emitted 에 없어 까닭이 C-99 부터 unemitted 다(결정 473. 예전에는 자리에 따라 handed 와 unreceived)."""
        self.stops(((SWAP + ["out Charged ride=r fare==3"] + close(7), 3, "unemitted"), (["in Arrive ride=q fare==0", spent(2, "d")] + close(1, "d"), 2, "unemitted"),
                    (["in Arrive ride=r fare==0", spent(1, "zz")], 2, "unemitted"), (["in Arrive ride=r fare==0", spent(10)], 2, "unemitted"),
                    (close(5) + FARE[:1] + [spent(1), "+20 " + FARE[1]], 4, "unemitted")), self.DAY)      # 기한이 되었을 때 -1 이다
        res = self.monitor(SWAP + ["out Charged ride=r fare==3"], self.DAY)
        self.assertIn("Cab(c).till 의 값 10 이(가) Won 의 한계 0~9 밖입니다", res["errors"][0]["message"])

    def test_the_bound_counts_it(self):
        self.c.edit("day.world", "  cab c: till 5\n", "  bound Cab.till: up to 7\n  cab c: till 5\n")
        for items, n in ((FARE + close(7), 0), (SWAP + [FARE[1]] + close(9), 1), (SWAP + ["out Charged ride=r fare==2", spent(2)] + close(7), 0)):
            with self.subTest(items[-1]):
                res = self.monitor(items, self.DAY)
                self.assertEqual((res["exit"], res["beyond_bound"]), (0, n), res["errors"])

    def test_the_audit_judges_the_log_again(self):
        self.on("check", self.DAY)
        good = SWAP + [FARE[1]] + close(9) + ["+20 in Arrive ride=r fare==0"]
        self.assertEqual(self.monitor(good, self.DAY)["evidence"]["statements"], ["A1", "L1"])
        self.assertEqual(self.on("audit", self.DAY)["exit"], 0)
        self.c.write("x.jsonl", log(SWAP + [FARE[1]] + close(7)))
        self.assertIn("monitored-violated", codes(self.on("audit", self.DAY)))


class DocsTest(unittest.TestCase):
    def test_no_document_leaves_the_numbers_of_the_subject(self):
        for path, said in ((("guide-ai.md",), "다른 기능이 효과 없이 바꾼 필드는 로그에 없어 모른다"),
                           (("language", "12-evidence.md"), "다른 기능이 효과 없이 바꾼 필드는 기록에 없어 반영하지 못합니다")):
            self.assertEqual(self.text(*path).count(said), 1)
            self.assertNotIn("대상 자신의 필드는 그대로", self.text(*path))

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
