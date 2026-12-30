# -*- coding: utf-8 -*-
"""C-99 의 시험: 평가 반복 37바퀴의 오류 둘과 C-98 에서 미룬 둘.

1. 부르는 함수와 결정표의 승인 줄만 고치면 부르는 쪽의 증거가 그대로인 것(결정 329 의 2, 오류 1).
2. test 에 쓴 구현의 자리가 폴더나 파이프가 되면 audit 이 그 까닭을 말하는 것(오류 2).
3. 이름으로 찾아 여는 자리에 파이프가 있어도 명령이 끝나는 것.
4. diff 가 기한을 견주는 것과 효과의 대상에 대한 안내서의 글.

  cd goethe-lang
  python3 -m unittest tests.test_c99_review_loop_37
"""
import json
import os
import shutil
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder

DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
LEDGER = ".goethe-evidence.json"
HUMAN = "approved: human, 0 questions"
LATER = "approved: kim, 0 questions"
SPECIAL = "보통 파일이 아닙니다(파이프나 장치 따위)"
CALLED = {"keep": ("half", "step", "low"), "half": ("step", "low"), "step": ("low",)}     # 부르는 쪽 → 거쳐서 부르는 것까지


def warned(res, code):
    return [d for d in res["diagnostics"] if d["code"] == code]


LIMIT = 1 << 30     # 자식 프로세스의 메모리 한도


def limited(argv):
    """메모리 한도를 건 명령과 subprocess 의 인자. macOS 는 setrlimit 의 한도를 지키지 않아 taskpolicy 로 건다."""
    if sys.platform == "darwin" and shutil.which("taskpolicy"):
        return ["taskpolicy", "-m", str(LIMIT >> 20)] + argv, {}
    try:
        import resource
    except ImportError:
        return argv, {}
    return argv, {"preexec_fn": lambda: resource.setrlimit(resource.RLIMIT_AS, (LIMIT, resource.getrlimit(resource.RLIMIT_AS)[1]))}


def apart(c, *argv):
    """별도 프로세스로 시간과 메모리를 정해 돌린 결과. 파이프를 열면 쓰는 쪽을 끝없이 기다리므로, 멈추면 이 시험이 실패한다."""
    argv, more = limited([sys.executable, "-W", "ignore", os.path.join(conformance.PROTOTYPE, "goethe.py"), *argv, "--json"])
    p = subprocess.run(argv, cwd=c.dir, capture_output=True, stdin=subprocess.DEVNULL, timeout=60, **more)
    return json.loads(p.stdout.decode("utf-8"))


class CalledApprovalTest(unittest.TestCase):
    """기능 Keep 이 함수 Half 를, Half 가 결정표 Step 을, Step 이 함수 Low 를 부른다."""

    def setUp(self):
        self.c = folder(self, "tub", "c99")
        for name in CALLED:
            self.assertEqual(self.c.run("check", f"{name}.goethe")["exit"], 0)
        self.assertEqual(self.c.run("test", "keep.goethe", "--impl", "keep_impl.py", "--walks", "2", "--length", "3")["exit"], 0)
        self.before = {name: self.audit(name) for name in CALLED}

    def audit(self, name):
        return self.c.run("audit", f"{name}.goethe")

    def test_approving_a_called_unit_keeps_the_evidence(self):
        for one in ("half", "step", "low"):
            self.c.edit(f"{one}.goethe", HUMAN, LATER)
            for name in CALLED:
                with self.subTest(changed=one, audited=name):
                    now, then = self.audit(name), self.before[name]
                    if name != one:        # 제 승인 줄을 고친 것은 아래의 시험이 본다
                        self.assertEqual((now["exit"], now["stale"], warned(now, "ledger-stale")), (0, None, []))
                        self.assertEqual((now["spec_hash"], now["verified"], now["rows"]), (then["spec_hash"], then["verified"], then["rows"]))
            self.c.edit(f"{one}.goethe", LATER, HUMAN)

    def test_anything_else_in_a_called_unit_makes_it_stale(self):
        for one in ("half", "step", "low"):
            self.c.edit(f"{one}.goethe", "I1  result at most n", "I1  result at most 4")
            for name, called in CALLED.items():
                with self.subTest(changed=one, audited=name):
                    self.assertEqual(len(warned(self.audit(name), "ledger-stale")), int(one == name or one in called))
            self.c.edit(f"{one}.goethe", "I1  result at most 4", "I1  result at most n")

    def test_its_own_approval_line_still_counts(self):
        for name in CALLED:
            self.c.edit(f"{name}.goethe", HUMAN, LATER)
            self.assertEqual(len(warned(self.audit(name), "ledger-stale")), 1, name)
            self.c.edit(f"{name}.goethe", LATER, HUMAN)

    def test_no_verdict_reads_the_approval_of_a_called_unit(self):
        """부른 단위의 승인 줄을 바꿔도 명령마다의 결과가 그 줄의 글 말고는 같다."""
        def results():
            log = '{"v": 2, "seq": 1, "t": 0, "dir": "in", "event": "Take", "args": {"tub": "b1"}}\n'
            self.c.write("x.jsonl", log + log.replace('"in"', '"out"').replace("Take", "Done").replace('"seq": 1', '"seq": 2'))
            runs = [self.c.run("check", "keep.goethe"), self.c.run("questions", "keep.goethe"), self.c.run("monitor", "keep.goethe", self.c.path("x.jsonl")),
                    self.c.run("test", "keep.goethe", "--impl", "keep_impl.py", "--walks", "2", "--length", "3"), self.audit("keep"),
                    self.c.run("check", "half.goethe"), self.audit("half")]
            return [json.dumps(r, ensure_ascii=False, sort_keys=True) for r in runs]
        first = results()
        for one in ("step", "low"):     # half 는 제 명령도 돌리므로 그대로 둔다
            self.c.edit(f"{one}.goethe", HUMAN, "unapproved")
        second = results()
        self.assertIn("unapproved", second[-1])
        self.assertEqual([r.replace(HUMAN, "unapproved") for r in first], [r.replace(HUMAN, "unapproved") for r in second])


class ImplSpotTest(unittest.TestCase):
    """오류 2. 무효로 하는 판정은 그대로이고 글만 없는 파일과 갈린다."""

    def told(self, c, name, impl, change):
        c.run("test", f"{name}.goethe", "--impl", impl, *(("--walks", "2", "--length", "3") if name == "keep" else ()))
        os.rename(c.path(impl), c.path("kept.py"))
        change(c.path(impl))
        res = apart(c, "audit", f"{name}.goethe")
        if os.path.isdir(c.path(impl)):
            os.rmdir(c.path(impl))
        elif os.path.lexists(c.path(impl)):
            os.remove(c.path(impl))
        os.rename(c.path("kept.py"), c.path(impl))
        [d] = warned(res, "tested-void")
        return res["exit"], d["message"]

    def test_a_spot_that_is_no_file(self):
        c = folder(self, "tub", "c99")
        spots = {"폴더": os.mkdir, "없음": lambda p: None}
        if hasattr(os, "mkfifo"):
            spots["파이프"] = os.mkfifo
        for name, impl, exit in (("keep", "keep_impl.py", 1), ("half", "half_impl.py", 0)):      # Keep 의 I1 은 tested 를 요구한다
            for word, change in spots.items():
                with self.subTest(name=name, spot=word):
                    why = "을(를) 찾을 수 없습니다" if word == "없음" else "은(는) 보통 파일이 아니라서(파이프, 장치, 폴더) 다시 대조할 수 없습니다"
                    self.assertEqual(self.told(c, name, impl, change), (exit, f"tested 증거를 무효로 처리했습니다: 구현 {impl} {why}."))


@unittest.skipUnless(hasattr(os, "mkfifo"), "이름 있는 파이프는 POSIX 에만 있다")
class PipeTest(unittest.TestCase):
    def test_the_world_that_the_approval_is_bound_to(self):
        c = folder(self, "tub", "c99")
        os.rename(c.path("small.world"), c.path("other.world"))
        for make, reason in ((os.mkfifo, SPECIAL), (os.mkdir, "파일이 아니라 폴더입니다")):
            make(c.path("small.world"))
            for name in CALLED:
                with self.subTest(name=name, reason=reason):
                    res = apart(c, "audit", f"{name}.goethe", "--world", "other.world")
                    self.assertEqual((res["exit"], codes(res)), (2, ["file-unreadable"]))
                    d = res["errors"][0]
                    self.assertEqual((d["location"]["role"], d["message"]), ("world", f"파일 small.world 을(를) 읽지 못했습니다: {reason}"))
            (os.remove if make is os.mkfifo else os.rmdir)(c.path("small.world"))

    def test_every_file_that_a_command_finds_by_name(self):
        """어휘, 부르는 단위, 범위, 장부, 승인 기록, 구현과 같은 폴더의 상관없는 .goethe 파일."""
        c = folder(self, "tub", "c99")
        c.write("other.world", read(c.path("small.world")))
        self.assertEqual(c.run("test", "keep.goethe", "--impl", "keep_impl.py", "--walks", "2", "--length", "3")["exit"], 0)
        for name, exit in (("tub.goethe", 2), ("half.goethe", 2), ("low.goethe", 2), ("small.world", 2), (LEDGER, 2), ("keep.approval", 2),
                           ("keep_impl.py", 1), ("aaa.goethe", 1)):     # 끝의 둘은 읽지 않고 지나간다. 요구한 checked 가 없어 1 이다
            kept = os.path.exists(c.path(name))
            if kept:
                os.rename(c.path(name), c.path("kept"))
            os.mkfifo(c.path(name))
            with self.subTest(name):
                self.assertEqual(apart(c, "audit", "keep.goethe", "--world", "other.world")["exit"], exit)
            os.remove(c.path(name))
            if kept:
                os.rename(c.path("kept"), c.path(name))


class DocsTest(unittest.TestCase):
    def test_diff_reads_old_seconds_only_on_the_old_side(self):
        """13장: 표준형이 아닌 기한은 이전 진술의 초만 읽는다. 48 hours 는 어느 쪽에서도 읽지 못한다."""
        c = folder(self, "ch13", os.path.join("..", "..", "docs", "language", "examples"))
        for name, deadline in (("seconds.goethe", "172800 seconds"), ("hours.goethe", "48 hours")):
            c.write(name, read(c.path("before.goethe")).replace("within 2 days", f"within {deadline}"))
        for old, new, exit in (("seconds.goethe", "before.goethe", 0), ("before.goethe", "seconds.goethe", 2), ("hours.goethe", "before.goethe", 2)):
            with self.subTest(old=old, new=new):
                res = c.run("diff", old, c.path(new))
                self.assertEqual((res["exit"], codes(res)), (exit, ["within-unit"] if exit else []))
                self.assertEqual(warned(res, "statement-changed") + warned(res, "deadline-extended"), [])
        text = read(os.path.join(DOCS, "language", "13-changes.md"))
        self.assertTrue("같은 기한을 다른 단위로 고쳐 쓴 것은" not in text and "옛 꼴 `within <n> seconds`" in text)

    def test_the_target_of_an_effect(self):
        """대상 자신의 수를 바꾸는 효과는 이 기능이 내보내는 사건에만 적지 못한다(c98 의 택시: Charged 가 till 을 늘린다)."""
        c = folder(self, "cab", "c98")
        self.assertEqual(c.run("check", "work_shift.goethe", "--world", "work.world")["exit"], 0)
        c.edit("work_shift.goethe", "emitted  : Settled", "emitted  : Settled, Charged")
        self.assertIn("effect-target", codes(c.run("check", "work_shift.goethe", "--world", "work.world")))
        self.assertIn("이 기능이 내보내는 사건", next(ln for ln in read(os.path.join(DOCS, "guide-ai.md")).split("\n") if "사건의 효과는 내보내는 사건이" in ln))
        self.assertIn("그 기능이 내보내는 사건", next(ln for ln in read(os.path.join(DOCS, "language", "02-vocabulary.md")).split("\n") if "효과는 사건 하나에 한 줄입니다" in ln))


if __name__ == "__main__":
    unittest.main()
