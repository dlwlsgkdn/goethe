# -*- coding: utf-8 -*-
"""C-97 의 시험: 평가 반복 35바퀴의 오류 셋과 설계 변경 35-2 의 답.

1. 이 기능이 견주지 않는 줄은 어휘의 선언에 맞는 꼴인지만 보는 것. 대상이 다른 기능들이 로그 하나를 함께 쓴다(결정 468).
2. 위반을 보고 멈춘 로그도 장부에 남아 audit 이 실패하는 것(결정 469).
3. 다시 읽을 수 없는 로그(파이프, 장치, 폴더)를 audit 이 없어진 파일처럼 다루는 것(결정 470).
4. 치트북 8절이 인스턴스 줄로 적지 않은 목록의 항목을 견주지 않는다고 말하는 것(오류 3).

  cd goethe-lang
  python3 -m unittest tests.test_c97_review_loop_35
"""
import json
import os
import re
import subprocess
import sys
import unittest

from tests import conformance
from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder
from goethe_lang import cli

UNEXPECTED, MISSING, BROKEN, LATE, STOP = "unexpected-output", "missing-output", "assumption-broken", "deadline-missed", "log-syntax"
TOLD = (UNEXPECTED, MISSING, BROKEN, LATE)
VIOLATED, STOPPED, VOID = "monitored-violated", "monitored-stopped", "monitored-void"
WRONG = [UNEXPECTED, MISSING]

SERVED = ["in Order guest=g", "out Poured guest=g shelf=s"]     # s 의 잔이 1 에서 0 이 된다
BOTH = SERVED + ["in Leave guest=g", "in Lock shelf=s", "out Locked shelf=s"]
FILL = ["in Fill shelf=s more==1", "out Filled shelf=s more==1"]
HANDED = SERVED + ["in Complain guest=g"]
POURED, SOLD = ["in Order guest=h", "out Poured guest=h shelf=s"], ["in Order guest=h", "out SoldOut guest=h"]
LINE = 'line=={"shelf":"s","count":1}'
GOOD, BAD = SERVED + ["in Leave guest=g"], ["in Leave guest=g"]
CUT = '{"v": 2, "seq": 1, "t"\n'                                 # 쓰다 만 줄


def log(items):
    """'[+초] in|out 사건 이름=글 이름==JSON …' 의 목록을 2판의 로그로 쓴다. 앞 줄과의 초가 없으면 1초다."""
    lines, t = [], 0
    for i, item in enumerate(items):
        words = item.split()
        t += int(words.pop(0)) if words[0].startswith("+") else 1
        args = {}
        for w in words[2:]:
            name, value = re.split("==?", w, maxsplit=1)
            args[name] = json.loads(value) if "==" in w else value
        lines.append(json.dumps({"v": 2, "seq": i, "t": t, "dir": words[0], "event": words[1], "args": args}))
    return "\n".join(lines) + "\n"


class Cafe(unittest.TestCase):
    """손님의 기능 Pour(생애 주기 표), 선반의 기능 LockUp, 손님의 기능 Serve(reactions 표)가 로그 하나를 함께 쓴다."""
    WORLDS = {"pour.goethe": "one.world", "lock_up.goethe": "two.world", "serve.goethe": "three.world"}

    def setUp(self):
        self.c = folder(self, "cafe", "c97")

    def on(self, command, feature, *more):
        return self.c.run(command, feature, *more, "--world", self.WORLDS[feature])

    def monitor(self, items, feature="pour.goethe", more=""):
        return self.on("monitor", feature, self.c.write("x.jsonl", log(items) + more).path("x.jsonl"))

    def same(self, cases, feature="pour.goethe"):
        for title, items, want in cases:
            with self.subTest(title):
                res = self.monitor(items, feature)
                self.assertEqual((res["exit"], [x for x in codes(res) if x in TOLD]), want, res["errors"])

    def stops(self, cases, feature="pour.goethe"):
        for items, line, why in cases:
            with self.subTest(items[line - 1]):
                res = self.monitor(items, feature)
                d = res["errors"][0]
                self.assertEqual((res["exit"], d["code"], d["location"]["line"], d["params"].get("why")), (2, STOP, line, why))


class SharedLogTest(Cafe):
    """결정 468."""

    def test_two_features_with_different_subjects_share_a_log(self):
        for feature in ("pour.goethe", "lock_up.goethe"):
            with self.subTest(feature):
                self.setUp()
                self.assertEqual(self.on("check", feature)["exit"], 0)
                res = self.monitor(BOTH, feature)
                self.assertEqual((res["exit"], res["errors"], res["skipped"][-1]["kind"], res["skipped"][-1]["outputs"]), (0, [], "unemitted", 1))    # C-99 전에는 unreceived(결정 473)
                self.assertEqual({d["code"] for d in res["warnings"]}, {"log-unknown-event"})
        self.setUp()            # 앞의 세 줄로 증거를 남긴 뒤 다른 기능의 두 줄이 쌓인다
        self.assertEqual((self.on("check", "pour.goethe")["exit"], self.monitor(GOOD)["exit"]), (0, 0))
        self.c.write("x.jsonl", log(BOTH))
        res = self.on("audit", "pour.goethe")
        self.assertEqual((res["exit"], res["voids"]), (0, []))

    def test_an_event_this_feature_does_not_receive(self):
        """엔티티 인자가 대상이 아니거나, 여럿이거나, 목록의 항목이거나, 없어도 읽는다. 인스턴스가 범위에 없어도 같다."""
        for line in ("in Lock shelf=s", "in Seat shelf=s guest=g", "in Close sure=yes", "in Lock shelf=z", "in Seat shelf=z guest=z", "in Wave guest=z",
                     "in Pack " + LINE, 'in Pack line=={"shelf":"z","count":1}'):
            with self.subTest(line):
                res = self.monitor([line] + GOOD)
                self.assertEqual((res["exit"], [d["code"] for d in res["warnings"]]), (0, ["log-unknown-event"]))
                self.assertEqual((res["received"], res["sent"], "skipped" in res), (3, 1, False))

    def test_its_shape_is_still_read(self):
        self.stops([([line], 1, why) for line, why in (
            ("in Lock guest=g", "args-keys"), ("in Lock shelf==3", "entity"), ("in Close", "args-keys"), ("in Close sure=maybe", "value"), ("in Close sure==1", "value-kind"),
            ("in Fill shelf=s more=two", "value-kind"), ("in Fill shelf=s more==99", "value"), ('in Pack line=={"shelf":"s"}', "item"),
            ('in Pack line=={"shelf":"s","count":99}', "value"), ("in Nope shelf=s", "undeclared"))])
        self.assertEqual(self.monitor(["in Order guest=z"])["errors"][0]["code"], "unknown-order")      # 받는 사건은 전처럼 범위의 인스턴스여야 한다

    def test_which_outputs_are_read(self):
        """emitted 에 없는 출력은 어디에 나오든 읽는다(C-99, 결정 473. 예전에는 받지 않는 사건 뒤와 넘긴 칸 뒤의 것만이고, 첫 받은 사건 앞과
        넘기지 않은 칸 뒤의 것은 out-params 로 멈췄다)."""
        lines = ("out Locked shelf=s", "out Locked shelf=z", "out Closed", "out Seated shelf=s guest=g", "out Seated shelf=z guest=z", "out Packed " + LINE.replace("1}", "0}"))
        for span, steps in ((HANDED, 1), (SERVED + ["in Lock shelf=s"], 0), ([], 0), (SERVED, 0), (HANDED + ["in Leave guest=g"], 1)):
            for line in lines:
                with self.subTest(span=span, line=line):
                    res = self.monitor(span + [line])
                    self.assertEqual((res["exit"], res["skipped"]), (0, [{"kind": "handled", "steps": 1, "outputs": 0}] * steps + [{"kind": "unemitted", "outputs": 1}]))
        self.stops([(HANDED + [line], 4, why) for line, why in (("out Locked guest=g", "args-keys"), ("out Locked shelf==3", "entity"), ("out Filled shelf=s more=two", "value-kind"))])

    def test_their_effects_change_the_numbers(self):
        """s 의 잔은 0 이다. 하나를 채우면 다음 손님은 Poured 이고 SoldOut 은 틀리다."""
        for kind, go in (("넘긴 칸", HANDED + FILL[1:]), ("받지 않는 사건", SERVED + FILL)):
            self.same(((kind + " 뒤의 Poured", go + POURED, (0, [])), (kind + " 뒤의 SoldOut", go + SOLD, (1, WRONG))))
        self.same((("옳음", SERVED + FILL + POURED, (0, [])), ("틀림", SERVED + FILL + SOLD, (1, WRONG))), "serve.goethe")
        self.same((("항목의 수만큼 줄어듦", ["in Pack " + LINE, "out Packed " + LINE, "in Order guest=g", "out SoldOut guest=g"], (0, [])),
                   ("효과가 없음", SERVED + ["in Lock shelf=s", "out Locked shelf=s"] + SOLD, (0, []))))

    def test_the_effect_reads_only_what_is_in_the_world(self):
        for go in (HANDED, SERVED + ["in Lock shelf=s"], SERVED):       # 까닭은 C-99 부터 자리가 아니라 사건을 따른다(결정 473)
            self.stops([(go + [line], len(go) + 1, "unemitted") for line in ("out Filled shelf=z more==1", "out Filled shelf=s more==99", "out Packed " + LINE, 'out Packed line=={"shelf":"z","count":1}')])
        self.stops([(["out Filled shelf=z more==1"], 1, "unemitted")])

    def test_a_deadline_reads_the_number(self):
        self.c.edit("pour.goethe", "within\n  none", "within\n  L1  within 5 seconds of SoldOut(guest): guest.shelf.cups equals 0\n      requires monitored")
        sold = ["in Order guest=k", "out SoldOut guest=k"]
        self.same((("기한 앞에 채움", sold + ["in Fill shelf=w more==1", "out Filled shelf=w more==1", "+9 in Lock shelf=s"], (1, [LATE])),
                   ("채우지 않음. 대상이 다른 사건의 시각으로 판정됨", sold + ["+9 in Lock shelf=s"], (0, []))))
        self.assertIsNone(self.monitor(sold + ["+9 in Lock shelf=s"])["undecided"])

    def test_only_after_counts_the_guest_it_names(self):
        """A1 을 'only after Seated' 로 바꾼다. Seated 의 첫 엔티티 인자는 선반이고 손님은 둘째다. 선반의 이름이 손님의 이름과 같아도 섞이지 않는다."""
        self.c.edit("pour.goethe", "only after Poured", "only after Seated").edit("pour.goethe", "emitted  : Poured, SoldOut", "emitted  : Poured, SoldOut, Seated")
        self.c.edit("one.world", "shelf w:", "shelf g: cups 0, door yes\n  shelf w:")
        go = SERVED + ["in Lock shelf=s"]
        self.same((("그 손님", go + ["out Seated shelf=s guest=g", "in Leave guest=g"], (0, [])), ("다른 손님", go + ["out Seated shelf=s guest=h", "in Leave guest=g"], (1, [BROKEN])),
                   ("이름이 같은 선반", go + ["out Seated shelf=g guest=h", "in Leave guest=g"], (1, [BROKEN])), ("손님이 없는 출력", go + ["out Locked shelf=g", "in Leave guest=g"], (1, [BROKEN]))))

    def test_an_output_of_its_own_that_comes_late(self):
        """SoldOut 을 내는 행이 선반을 하나 채우게 한다. 제때 나오지 않은 Filled 는 그 걸음에서 이미 셈했으므로, 뒤늦게 나와도 효과를 더하지 않는다."""
        self.c.edit("pour.goethe", "| SoldOut()                           |", "| SoldOut(), Filled(shelf: shelf of guest.shelf, more: 1) |").edit("pour.goethe", "emitted  : Poured, SoldOut", "emitted  : Poured, SoldOut, Filled")
        self.c.edit("one.world", "guest k: shelf w", "guest m: shelf w\n  guest k: shelf w")
        self.c.edit("pour.goethe", "| 6 | Waiting, Left | Complain | ignored |\n", "").edit("pour.goethe", "| 7 | Served        |", "| 7 | Waiting, Served, Left |")
        late = ["out Filled shelf=w more==1"]
        rest = ["in Order guest=k", "out Poured guest=k shelf=w", "in Order guest=m", "out SoldOut guest=m"]      # w 의 잔이 1 이면 옳고 2 이면 틀리다
        for away, found in ("in Lock shelf=s", [MISSING, UNEXPECTED, MISSING]), ("in Complain guest=g", [MISSING, MISSING]):
            self.same(((away, ["in Order guest=k", "out SoldOut guest=k", away] + late + rest, (1, found)),))

    def test_a_log_without_such_lines_is_as_before(self):
        self.same((("옳음", GOOD, (0, [])), ("가정이 깨짐", BAD, (1, [BROKEN])), ("틀린 출력", ["in Order guest=g", "out SoldOut guest=g"], (1, WRONG))))
        self.assertNotIn("skipped", self.monitor(GOOD))


class LedgerTest(Cafe):
    """결정 469, 470. 증거는 ok.jsonl 이 준다."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.on("check", "pour.goethe")["exit"], 0)

    def put(self, name, text, exit):
        self.assertEqual(self.on("monitor", "pour.goethe", self.c.write(name, text).path(name))["exit"], exit)

    def ledger(self):
        return json.loads(read(self.c.path(".goethe-evidence.json")))["Pour"]

    def audit(self):
        res = self.on("audit", "pour.goethe")
        return res["exit"], res["unmet"], [d["code"] for d in res["voids"]], cli.render(res)

    def test_a_log_that_stopped_after_a_violation_is_recorded(self):
        for names in (("ok.jsonl", "cut.jsonl"), ("cut.jsonl", "ok.jsonl")):
            with self.subTest(names):
                self.setUp()
                for name in names:
                    self.put(name, *((log(GOOD), 0) if name == "ok.jsonl" else (log(BAD) + CUT, 2)))
                led = self.ledger()
                self.assertEqual((set(led["monitored_logs"]), led["items"]["A1"]), ({"ok.jsonl", "cut.jsonl"}, {"monitored": "monitored, ok.jsonl"}))
                exit, _, found, shown = self.audit()
                self.assertEqual((exit, found), (1, [VIOLATED, STOPPED]))
                self.assertIn("cut.jsonl", shown)

    def test_a_log_that_stopped_without_one_is_not(self):
        self.put("ok.jsonl", log(GOOD), 0)
        before = self.ledger()
        for text in (log(GOOD) + CUT, CUT, log(["in Order guest=g"]) + CUT):
            self.put("cut.jsonl", text, 2)
            self.assertEqual(self.ledger(), before)
        self.assertEqual(self.audit()[:3], (0, 0, []))

    def test_the_reason_of_the_stop_comes_first(self):
        """장부에 쓰지 못해도 로그가 멈춘 까닭과 위반을 낸다."""
        self.c.write(".goethe-evidence.json", "[")
        res = self.monitor(BAD, more=CUT)
        self.assertEqual((res["exit"], [d["code"] for d in res["findings"]], [d["code"] for d in res["errors"]]), (2, [BROKEN], [STOP, "ledger-syntax"]))

    def test_a_log_that_cannot_be_read_again_is_as_a_missing_one(self):
        for how, reason in (("gone", "찾을 수 없습니다"), ("folder", "보통 파일이 아니라서"), ("pipe", "보통 파일이 아니라서")):
            for others in (True, False):
                with self.subTest(how=how, others=others):
                    self.setUp()
                    self.put("old.jsonl", log(GOOD), 0)
                    if others:
                        self.put("ok.jsonl", log(GOOD), 0)
                    os.remove(self.c.path("old.jsonl"))
                    if how != "gone":
                        (os.mkdir if how == "folder" else os.mkfifo)(self.c.path("old.jsonl"))
                    exit, unmet, found, shown = self.audit()
                    self.assertEqual((exit, unmet, found), (0, 0, []) if others else (1, 1, [VOID]))
                    self.assertEqual(reason in shown, not others)

    def test_a_log_given_through_the_standard_input(self):
        """/dev/stdin 은 파일을 넣었어도 감사가 다시 읽을 때는 그 로그가 아니다."""
        def cmd(*argv, stdin):
            with open(self.c.path(stdin), encoding="utf-8") as fh:
                return subprocess.run([sys.executable, "-W", "ignore", os.path.join(conformance.PROTOTYPE, "goethe.py"), *argv, "--world", "one.world"],
                                      cwd=self.c.dir, stdin=fh, capture_output=True, text=True, encoding="utf-8")
        self.c.write("ok.jsonl", log(GOOD)).write("bad.jsonl", log(BAD))
        self.assertEqual(cmd("monitor", "pour.goethe", "/dev/stdin", stdin="ok.jsonl").returncode, 0)
        for stdin in ("ok.jsonl", "bad.jsonl"):
            got = cmd("audit", "pour.goethe", stdin=stdin)
            self.assertEqual((got.returncode, "보통 파일이 아니라서(파이프, 장치, 폴더) 다시 읽을 수 없습니다" in got.stdout), (1, True), got.stdout)
        self.assertEqual(cmd("monitor", "pour.goethe", "ok.jsonl", stdin="bad.jsonl").returncode, 0)
        self.assertEqual(cmd("audit", "pour.goethe", stdin="bad.jsonl").returncode, 0)


class CheatsheetTest(Cafe):
    """오류 3. 인스턴스 줄로 적지 않은 lines 를 읽는 for every 는 말없이 통과하지 않는다."""

    def test_an_empty_collection_is_not_compared(self):
        self.c.edit("pour.goethe", "always\n  none", "always\n  I1  for every x in lines: x.count at least 1\n      requires checked")
        res = self.on("check", "pour.goethe")
        self.assertEqual((res["exit"], [d["params"]["id"] for d in res["diagnostics"] if d["code"] == "statement-uncompared"]), (0, ["I1"]))
        self.assertNotIn("I1", json.loads(read(self.c.path(".goethe-evidence.json")))["Pour"]["items"])
        text = read(os.path.join(os.path.dirname(conformance.PROTOTYPE), "docs", "cheatsheet.md"))
        self.assertNotIn("말없이 통과", text)
        self.assertIn("인스턴스 줄로 적지 않은 `lines`는 비어 있습니다. 그런 문장은 견준 것이 없어 `주의`가 나오고 증거가 남지 않습니다", text)


if __name__ == "__main__":
    unittest.main()
