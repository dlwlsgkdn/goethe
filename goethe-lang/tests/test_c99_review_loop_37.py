# -*- coding: utf-8 -*-
"""C-99 의 시험: 평가 반복 37바퀴의 오류 둘과 C-98 에서 미룬 둘.

1. 부르는 함수와 결정표의 승인 줄만 고치면 부르는 쪽의 증거가 그대로인 것(결정 329 의 2, 오류 1).
2. test 에 쓴 구현의 자리가 폴더나 파이프가 되면 audit 이 그 까닭을 말하는 것(오류 2).
3. 이름으로 찾아 여는 자리에 파이프가 있어도 명령이 끝나는 것.
4. diff 가 기한을 견주는 것과 효과의 대상에 대한 안내서의 글.
5. monitor 가 이 기능의 emitted 에 없는 출력을 어디서든 다른 기능의 것으로 보는 것(37-1 의 답, 결정 473).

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
from tests.test_c97_review_loop_35 import BROKEN, LATE, MISSING, STOP, TOLD, UNEXPECTED, WRONG, log
from goethe_lang import cli

DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
LEDGER = ".goethe-evidence.json"
HUMAN = "approved: human, 0 questions"
LATER = "approved: kim, 0 questions"
SPECIAL = "보통 파일이 아닙니다(파이프나 장치 따위)"
CALLED = {"keep": ("half", "step", "trim"), "half": ("step", "trim"), "step": ("trim",)}     # 부르는 쪽 → 거쳐서 부르는 것까지


def warned(res, code):
    return [d for d in res["diagnostics"] if d["code"] == code]


LIMIT = 512 << 20     # 자식 프로세스의 메모리 한도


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
    """기능 Keep 이 함수 Half 를, Half 가 결정표 Step 을, Step 이 함수 Trim 을 부른다."""

    def setUp(self):
        self.c = folder(self, "tub", "c99")
        for name in CALLED:
            self.assertEqual(self.c.run("check", f"{name}.goethe")["exit"], 0)
        self.assertEqual(self.c.run("test", "keep.goethe", "--impl", "keep_impl.py", "--walks", "2", "--length", "3")["exit"], 0)
        self.before = {name: self.audit(name) for name in CALLED}

    def audit(self, name):
        return self.c.run("audit", f"{name}.goethe")

    def test_approving_a_called_unit_keeps_the_evidence(self):
        for one in ("half", "step", "trim"):
            self.c.edit(f"{one}.goethe", HUMAN, LATER)
            for name in CALLED:
                with self.subTest(changed=one, audited=name):
                    now, then = self.audit(name), self.before[name]
                    if name != one:        # 제 승인 줄을 고친 것은 아래의 시험이 본다
                        self.assertEqual((now["exit"], now["stale"], warned(now, "ledger-stale")), (0, None, []))
                        self.assertEqual((now["spec_hash"], now["verified"], now["rows"]), (then["spec_hash"], then["verified"], then["rows"]))
            self.c.edit(f"{one}.goethe", LATER, HUMAN)

    def test_anything_else_in_a_called_unit_makes_it_stale(self):
        for one in ("half", "step", "trim"):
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
        for one in ("step", "trim"):     # half 는 제 명령도 돌리므로 그대로 둔다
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
        for name, exit in (("tub.goethe", 2), ("half.goethe", 2), ("trim.goethe", 2), ("small.world", 2), (LEDGER, 2), ("keep.approval", 2),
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


PAY, RECEIPT, STAMP, FOO = "in Pay cart=a", "out Receipt cart=a", "out Stamped cart=a", "out Foo cart=a"
CART = {"pay": ("c99", "cart", "pay_cart.goethe", "small.world"), "stamp": ("c99", "cart", "stamp_card.goethe", "stamp.world"), "day": ("c98", "cab", "day_shift.goethe", "day.world"),
        "yard": ("c95", "yard", "buy_yard.goethe", "one.world"), "after": ("c94", "outage", "after_over.goethe", "small.world")}
SELL, SWAP, SPENT = "in Sell cab=c price==2", "in Swap cab=c", "out Spent cab=c money==1"        # 택시 c 의 till 은 5 에서 시작한다
FARE = "out Charged ride=r fare==1"
HELD1, HELD2, SOLD2, FREED = "out Held order=o1 shelf=s", "out Held order=o2 shelf=s", "out SoldOut order=o2", "out Freed order=o1 shelf=s"    # s 의 빈자리는 1 이다
COOLED, RESTART = "in Cooled outage=o1", "out Restart outage=o1"


def close(n):
    return ["in ClockOut cab=c", f"out Settled cab=c money=={n}"]


# (경우, 기능, 로그, 고치기 전의 종료 코드, 종료 코드, 발견). 고치기 전의 것은 f8c02584 의 검사기로 본 것이고, 시험은 뒤의 둘을 본다
ROWS = (
    ("두 기능이 함께 쓴 로그", "pay", [PAY, RECEIPT, STAMP], 1, 0, []), ("같은 로그를 다른 기능으로", "stamp", [PAY, RECEIPT, STAMP], 1, 0, []),
    ("제 출력이 빠짐", "pay", [PAY, STAMP], 1, 1, [MISSING]), ("그 로그를 다른 기능으로", "stamp", [PAY, STAMP], 0, 0, []),
    ("제 출력을 두 번", "pay", [PAY, RECEIPT, STAMP, RECEIPT], 1, 1, [UNEXPECTED]), ("그 로그를 다른 기능으로 ", "stamp", [PAY, RECEIPT, STAMP, RECEIPT], 1, 0, []),
    ("이름을 잘못 낸 구현", "pay", [PAY, "out Reciept cart=a"], 1, 1, [MISSING]),
    ("첫 받은 사건 앞", "pay", [STAMP, PAY, RECEIPT], 1, 0, []), ("첫 받은 사건 앞의 제 출력", "stamp", [STAMP, PAY], 1, 1, WRONG),
    ("ignored 칸 뒤", "pay", [PAY, RECEIPT, PAY, STAMP], 1, 0, []), ("ignored 칸 뒤의 제 출력", "pay", [PAY, RECEIPT, PAY, RECEIPT], 1, 1, [UNEXPECTED]),
    ("다른 기능이 emitted 의 사건을 냄", "pay", [PAY, RECEIPT, "in Pay cart=b", "out Receipt cart=b", RECEIPT], 1, 1, [UNEXPECTED]),
    ("늦은 제 출력", "pay", [PAY, "in Pay cart=b", "out Receipt cart=b", RECEIPT], 1, 1, WRONG),
    ("다른 인스턴스의 걸음 뒤에 늦게", "pay", [PAY, RECEIPT, "in Pay cart=b", "out Receipt cart=b", STAMP], 1, 0, []),
    ("그런 출력이 없음", "pay", [PAY, RECEIPT, PAY], 0, 0, []),
    ("어휘에 없는 출력, 견주는 걸음 뒤", "pay", [PAY, RECEIPT, FOO], 1, 0, []), ("어휘에 없는 출력, 첫 받은 사건 앞", "pay", [FOO, PAY, RECEIPT], 1, 0, []),
    ("어휘에 없는 출력, 받지 않는 사건 뒤", "pay", [PAY, RECEIPT, "in Stamped cart=a", FOO], 0, 0, []), ("어휘에 없는 출력, 넘긴 칸 뒤", "day", [SELL, SWAP, "out Foo cab=c"], 0, 0, []),
    ("어휘에 없는 받은 사건", "pay", [PAY, RECEIPT, "in Foo cart=a"], 2, 2, [STOP]),
    ("drop 있는 가정을 깬 걸음", "after", [COOLED, RESTART], 1, 1, [BROKEN]), ("drop 없는 가정을 깬 걸음", "alarm", [COOLED, "out Alarm outage=o1", RESTART], 1, 1, [BROKEN]),
    ("drop 없는 가정의 경보가 빠짐", "alarm", [COOLED, RESTART], 1, 1, [BROKEN, MISSING]),
    ("대상 자신의 수", "day", [SELL, SPENT] + close(6), 1, 0, []), ("대상 자신의 수, 옛 수", "day", [SELL, SPENT] + close(7), 1, 1, WRONG),
    ("제 행이 0 으로 둔 뒤의 효과", "day", close(5) + [FARE, "+20 in Arrive ride=r fare==0"], 2, 1, [LATE]), ("첫 받은 사건 앞의 효과", "day", [SPENT] + close(4), 1, 0, []),
    ("대상 자신의 수가 한계를 벗어남", "day", [SELL, "out Charged ride=r fare==3"], 2, 2, [STOP]), ("한계를 벗어났다가 돌아옴", "day", [SELL, "out Charged ride=r fare==3", "out Spent cab=c money==4"] + close(6), 2, 0, []),
    ("다른 엔티티의 수", "yard", ["in Buy order=o1", HELD1, FREED, "in Buy order=o2", HELD2], 1, 0, []), ("다른 엔티티의 수, 옛 수", "yard", ["in Buy order=o1", HELD1, FREED, "in Buy order=o2", SOLD2], 1, 1, WRONG),
    ("양은 그 걸음 앞의 수", "yard", ["in Buy order=o1", HELD1, "out Doubled order=o1 shelf=s", "in Buy order=o2", HELD2], 1, 0, []),
    ("다른 엔티티의 수가 한계를 벗어남", "yard", ["in Buy order=o1", HELD1, "out Topped order=o1 shelf=s more==3", FREED], 1, 2, [STOP]),
    ("효과의 대상이 범위에 없음", "yard", ["in Buy order=o1", HELD1, "out Freed order=o1 shelf=z"], 1, 2, [STOP]),
)


class OthersOutputTest(unittest.TestCase):
    """37-1 의 답(결정 473). 대상이 같은 두 기능 PayCart 와 StampCard 가 로그 하나를 함께 쓴다."""

    def start(self, name):
        src, where, self.feature, self.world = CART.get(name) or CART["after"]
        self.c = folder(self, where, src)
        if name == "alarm":
            self.c.edit("after_over.goethe", "if broken: drop", "if broken: emit Alarm")

    def run_log(self, items, command="monitor", name="x.jsonl"):
        if command == "monitor":
            return self.c.write(name, log(items)).run("monitor", self.feature, self.c.path(name), "--world", self.world)
        return self.c.run(command, self.feature, "--world", self.world)

    def test_the_table(self):
        for title, name, items, _, exit, found in ROWS:
            with self.subTest(title):
                self.start(name)
                res = self.run_log(items)
                self.assertEqual((res["exit"], sorted(x for x in codes(res) if x in TOLD + (STOP,))), (exit, sorted(found)), res["errors"])

    def test_the_count_and_the_words(self):
        line = "  견주지 않음: 이 기능의 emitted 에 없는 사건은 다른 기능의 출력으로 봅니다(견주지 않은 출력 {}개)\n"
        for name, items, skipped in (("pay", [STAMP, PAY, RECEIPT, STAMP], [{"kind": "unemitted", "outputs": 2}]), ("pay", [PAY, RECEIPT], None),
                                     ("day", [SELL, SWAP, SPENT, "out Settled cab=c money==0", "in Waved cab=c", SPENT, "out Alarm cab=c"],
                                      [{"kind": "handled", "steps": 1, "outputs": 1}, {"kind": "unreceived", "steps": 1, "outputs": 1}, {"kind": "unemitted", "outputs": 2}])):
            with self.subTest(items=items):
                self.start(name)
                res = self.run_log(items)
                self.assertEqual((res["exit"], res.get("skipped")), (0, skipped))
                self.assertEqual(line.format(2) in cli.render(res), skipped is not None)

    def test_an_output_outside_the_vocabulary_is_told_once(self):
        self.start("pay")
        res = self.run_log([FOO, PAY, RECEIPT, FOO, "out Bar who=me", STAMP])
        self.assertEqual([(d["code"], d["params"]["event"], d["location"]["line"]) for d in res["warnings"]], [("log-unknown-event", "Foo", 1), ("log-unknown-event", "Bar", 5)])
        self.assertEqual((res["exit"], res["skipped"]), (0, [{"kind": "unemitted", "outputs": 4}]))
        self.assertIn("의 출력 Foo 은(는) 이 기능의 emitted 에도 어휘에도 없어 꼴과 효과를 보지 못하고 다른 기능의 출력으로 셌습니다", res["warnings"][0]["message"])

    def test_the_step_before_such_an_output_is_still_compared(self):
        """"동작을 견준 걸음은 없고"는 걸음이 모두 넘긴 칸이나 받지 않는 사건일 때만이다. 어휘에 없는 출력의 주의는 걸음이 아니다."""
        self.start("day")
        res = self.run_log([SELL, SWAP, "out Foo cab=c"])
        self.assertEqual(res["exit"], 0)
        self.assertIn("위반 없음. 견준 걸음의 동작이 진술과 일치하고", cli.render(res))

    def test_a_feature_that_emits_nothing(self):
        self.start("stamp")
        self.c.edit("stamp_card.goethe", "  emitted  : Stamped\n", "").write("stamp_card.goethe", read(self.c.path("stamp_card.goethe")).replace("Stamped()", "nothing  "))
        self.assertEqual(self.run_log(None, "check")["exit"], 0)
        res = self.run_log([STAMP, PAY, RECEIPT, STAMP])
        self.assertEqual((res["exit"], res["skipped"]), (0, [{"kind": "unemitted", "outputs": 3}]))

    def test_an_event_that_a_row_emits_is_its_own(self):
        """emitted 에 빠뜨렸어도(check 의 오류 unknown-emitted) 표가 내보내는 사건은 이 기능의 것이다."""
        self.start("pay")
        self.c.edit("pay_cart.goethe", "  emitted  : Receipt\n", "")
        self.assertEqual(self.run_log(None, "check")["exit"], 1)
        self.assertEqual(codes(self.run_log([PAY, RECEIPT, RECEIPT])).count(UNEXPECTED), 1)

    def test_only_the_shape_is_read(self):
        """결정 468 과 같다. 어휘의 선언에 맞지 않으면 그 줄에서 멈춘다."""
        for line, why in (("out Stamped cart==3", "entity"), ("out Stamped who=a", "args-keys")):
            with self.subTest(line):
                self.start("pay")
                res = self.run_log([PAY, RECEIPT, line])
                self.assertEqual((res["exit"], res["errors"][0]["location"]["line"], res["errors"][0]["params"]["why"]), (2, 3, why))
        self.start("pay")
        self.assertEqual(self.run_log([PAY, RECEIPT, "out Stamped cart=zz"])["exit"], 0)

    def test_the_bound_counts_it(self):
        self.start("day")
        self.c.edit("day.world", "  cab c: till 5\n", "  bound Cab.till: up to 7\n  cab c: till 5\n")
        for items, n in (([SELL], 0), ([SELL, FARE], 1), ([SELL, FARE, SPENT], 0), ([FARE, "out Charged ride=r fare==2"] + close(8), 0)):
            with self.subTest(items=items):
                res = self.run_log(items)
                self.assertEqual((res["exit"], res["beyond_bound"]), (0, n), res["errors"])

    def test_the_audit_judges_the_log_again(self):
        self.start("day")
        self.assertEqual(self.run_log(None, "check")["exit"], 0)
        good = [SELL, SWAP, "in Sell cab=c price==0", SPENT] + close(6) + ["+20 in Arrive ride=r fare==0"]
        self.assertEqual(self.run_log(good)["evidence"]["statements"], ["A1", "L1"])
        self.assertEqual(self.run_log(None, "audit")["voids"], [])
        self.c.write("x.jsonl", log(good[:4] + close(7) + good[-1:]))
        self.assertIn("monitored-violated", codes(self.run_log(None, "audit")))

    def test_the_implementation_test_still_compares_every_output(self):
        """구현이 emitted 에 없는 사건을 내면 test 는 전처럼 잡는다."""
        self.start("pay")
        impl = ("class Service:\n    def __init__(self, world):\n        self.state = dict.fromkeys(world['entities']['Cart'], 'Open')\n\n    def handle(self, event, cart):\n"
                "        if self.state[cart] == 'Paid':\n            return []\n        self.state[cart] = 'Paid'\n        return [('Receipt', cart)%s]\n\n"
                "    def observe(self):\n        return {'Cart.state': dict(self.state)}\n")
        for more, exit in (("", 0), (", ('Stamped', cart)", 1)):
            with self.subTest(more=more):
                res = self.c.write("impl.py", impl % more).run("test", self.feature, "--impl", self.c.path("impl.py"), "--world", self.world)
                self.assertEqual(res["exit"], exit, res["errors"])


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
