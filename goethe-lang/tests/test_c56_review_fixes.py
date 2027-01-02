# -*- coding: utf-8 -*-
"""평가 반복 12바퀴의 반영(C-56): 오류 셋의 고침, 앞 PR에서 넘어온 것(194-1, 194-2, 17.3의 넷), 예제 셋.

  cd goethe-lang
  python3 -m unittest tests.test_c56_review_fixes

(가) 오류 1: 받은 사건 가운데 count of 와 가정·타이머의 at most 가 세는 것을 안내서 네 곳(언어 안내서 6장과 9장, guide-ai.md,
     치트시트)에 표로 적었다. 셈은 바꾸지 않았다. 구독 일시정지(예제 56)의 README 와 결정 268의 3을 "버려지지 않은
     Resume 을 모두"로 좁혔다.
     오류 2: test 의 무작위 실행에서 찾은 반례는 '무작위 실행에서 찾은 반례' 라고 한다(--json 의 params.form 은 walk).
     예전에는 전수 대조처럼 '가장 짧은 반례' 라고 했다. 반례를 줄이지는 않는다. 판정과 종료 코드는 그대로다.
     오류 3: 제안 문서 10절의 단위의 규칙 가운데 구현된 것을 guide-ai.md 5절에 표로 옮기고, 수 타입의 표에 단위의 꼴을 더했다.
(나) 194-1: unknown-emitted, unknown-basis, impossible-reached 의 글이 표의 이름(reactions #n)을 쓴다(C-55의 unknown-received 처럼).
     194-2(소유자가 2026-12-19에 직접 정함, 결정 276): 가정과 타이머의 콜론 앞에 겹쳐 적은 이름은 읽을 때의 주의
     assumption-twice 만 낸다. 판정과 셈은 그대로다.
     17.3의 '먼저 정할 것' 넷(소유자가 2026-12-18에 권고대로 정함, 결정 272~275).
(다) 결정 277: 예제 셋(일회용 인증 코드 58, 차량 5부제 61, 한 차로 다리 62).

출력째로 지키는 것은 적합성 사례 c56-* 이다. 고정 자료는 tests/fixtures/c56/ 에 있다.
"""
import os
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, read
from tests.test_c48_review_fixes import plain

GOETHE_LANG = conformance.GOETHE_LANG
REPO = os.path.dirname(GOETHE_LANG)
DOCS = os.path.join(GOETHE_LANG, "docs")
LANGUAGE = os.path.join(DOCS, "language")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C56 = os.path.join(FIXTURES, "c56")


def example(test, folder, names):
    return Copy(test, names, os.path.join(EXAMPLES, folder))


def place(c, src, name=None):
    """src(경로)의 파일을 사본 c 에 name 으로 둔다."""
    with open(src, encoding="utf-8") as fh:
        c.write(name or os.path.basename(src), fh.read())
    return c


def fixtures(test, folder, names):
    return Copy(test, names, os.path.join(C56, folder))


def warnings(res, code=None):
    return [d for d in res["diagnostics"] if d["severity"] == "warning" and (code is None or d["code"] == code)]


def coded(res, code):
    return [d for d in res["diagnostics"] if d["code"] == code]


def check(c, feature, world):
    return cli.run(["check", c.path(feature), "--world", c.path(world)])


def monitor(c, feature, log, world):
    return cli.run(["monitor", c.path(feature), c.path(log), "--world", c.path(world)])


# ───────────────────────────── 오류 1: 받은 사건의 셈 ─────────────────────────────

ROWS_PLAIN = (      # guide-ai.md 의 표(센다/세지 않는다)
    "| 처리로 끝나는 행(`lifecycle`의 7칸 행, `reactions` 표의 행)이 처리함 | 센다 | 센다 |",
    "| `ignored` 행이 처리함 | 센다 | 센다 |",
    "| 가정이나 타이머를 깨고 `if broken`의 `drop`으로 버려짐 | 세지 않는다 | 세지 않는다 |",
    "| 가정이나 타이머가 깨졌지만 `drop`이 없어 처리로 끝나는 행이나 `ignored` 행이 처리함 | 센다 | 센다 |",
    "| `impossible` 행에 닿음 | 세지 않는다 | 세지 않는다 |",
    "| 행이 없는 칸에 닿음 | 세지 않는다 | 세지 않는다 |",
    "| `handled by` 행에 닿음 | 세지 않는다 | `check`, 예시, `test`는 그 칸을 따라가지 않아 세지 않는다. `monitor`는 센다 |",
)


def polite(row):
    """언어 안내서의 표는 같은 칸을 합니다체로 적는다."""
    return (row.replace("세지 않는다", "세지 않습니다").replace("센다", "셉니다")
            .replace("`check`, 예시, `test`는", "`check`와 예시, `test`는"))


class CountDocsTest(unittest.TestCase):
    """셈의 규칙을 네 곳에 적었다(지시). 표의 칸은 네 곳이 같다."""

    HEAD = "| 받은 사건이 지난 길 | `count of` | 가정과 타이머의 `at most` |"

    def test_the_ai_guide(self):
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("  " + self.HEAD + "\n", ai)
        for row in ROWS_PLAIN:
            self.assertIn("  " + row + "\n", ai)
        self.assertIn("버린 사건은 `at most <n> in total`의 셈에도 `count of`에도 들지 않는다", ai)
        self.assertIn("어느 받은 사건이 셈에 드는지는 5절의 `count of` 항목의 표를 따른다", ai)
        # handled by 행의 경보는 예시와 monitor 가 똑같이 센다(197-1 의 답 (가), 결정 281, C-57. C-56 에서는 예시만 셌다.
        # CountBehaviourTest.test_the_alert_of_a_handled_by_row)
        self.assertIn("`handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 `if broken` 사건도 예시와 `monitor`가 "
                      "똑같이 `count of`와, 그 사건을 `only after` 뒤에 적은 가정과 타이머의 판정에 넣는다.", ai)
        self.assertNotIn("예시와 `monitor`의 판정이 갈릴 수 있다", ai)

    def test_the_language_guide(self):
        for chapter in ("06-conditions.md", "09-assumptions.md"):
            with self.subTest(chapter=chapter):
                text = read(os.path.join(LANGUAGE, chapter))
                self.assertIn("\n" + self.HEAD + "\n", text)
                for row in ROWS_PLAIN:
                    self.assertIn("\n" + polite(row) + "\n", text)
        self.assertIn("`handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 경보도 예시와 `monitor`가 똑같이 "
                      "`count of`와, 그 경보를 `only after` 뒤에 적은 가정과 타이머의 판정에 넣습니다.",
                      read(os.path.join(LANGUAGE, "06-conditions.md")))     # 197-1 의 답 (가), 결정 281, C-57
        self.assertIn("`only after` 뒤에 `if broken`의 경보를 적었을 때, `handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 "
                      "걸음의 경보도 예시와 `monitor`가 똑같이 그 판정에 넣습니다(6장 10절).",
                      read(os.path.join(LANGUAGE, "09-assumptions.md")))

    def test_the_cheatsheet(self):
        text = read(os.path.join(DOCS, "cheatsheet.md"))
        # n번은 받은 것만 센다(결정 489). "`count of`와 같은 규칙" 이라던 글은 내보낸 것도 드는 것으로 읽혔다(평가 반복 52바퀴의 52-3, C-106)
        self.assertNotIn("n번은 `count of`와 같은 규칙으로 셉니다", text)
        self.assertIn("n번은 이 기능이 받은 것만 셉니다. 이 기능이 내보낸 같은 이름의 사건은 세지 않습니다. 받은 것 가운데 "
                      "처리로 끝나는 행이나 `ignored` 행이 처리한 사건(가정이 깨졌지만 `drop`이 없는 것도)은 세고, `drop`으로 버린 "
                      "사건과 `impossible` 행이나 행이 없는 칸에 닿은 사건은 세지 않습니다. `handled by` 행에 닿은 사건은 `monitor`만 셉니다 |", text)
        self.assertIn("내보낸 사건은 내보낼 때마다 셉니다(`handled by` 행에 닿아 가정이나 타이머를 깬 걸음의 `if broken` 사건도 "
                      "예시와 `monitor`가 똑같이 `count of`와 `only after`의 판정에 넣음).", text)     # 197-1, C-57
        self.assertIn("받은 사건은 처리로 끝나는 행이나 `ignored` 행이 처리한 것(가정이 깨졌지만 `drop`이 없는 것도)만 세고, 가정을 "
                      "깨고 `drop`으로 버려진 것과 `impossible` 행, 행이 없는 칸, `handled by` 행에 닿은 것은 세지 않습니다 |", text)

    def test_the_plan_wording_is_narrowed(self):
        """README 의 plan/ 문단과 결정 268의 3은 '버려지지 않은 Resume 을 모두' 로 좁혔다. 예전 글은 남지 않는다."""
        readme = read(os.path.join(EXAMPLES, "README.md"))
        decisions = read(os.path.join(DOCS, "decisions.md"))
        for text in (readme, decisions):
            self.assertIn("A1은 버려지지 않은 `Resume`을 모두 세므로", text)
            self.assertNotIn("받는 `Resume`을 모두 세므로", text)

    def test_the_repro_is_test_data_only(self):
        """평가의 E2, E3 은 시험 자료로만 쓰고 저장소의 예시 파일에는 넣지 않는다(지시)."""
        kept = read(os.path.join(EXAMPLES, "plan", "pause_subscription.goethe"))
        self.assertNotIn("  E2  ", kept)
        self.assertNotIn("  E3  ", kept)
        repro = read(os.path.join(C56, "plan", "pause_subscription.goethe"))
        self.assertIn("  E2  ", repro)
        self.assertIn("  E3  ", repro)


class CountBehaviourTest(unittest.TestCase):
    """안내서의 표는 지금의 셈을 적은 것이다. 표의 칸마다 그 셈을 돌려 본다(셈은 바꾸지 않았다)."""

    NOTIFY = ("notify.goethe", "notify.world")

    def test_the_plan_repro(self):
        c = example(self, "plan", ("plan.goethe", "plan.world"))
        place(c, os.path.join(C56, "plan", "pause_subscription.goethe"))
        res = check(c, "pause_subscription.goethe", "plan.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(coded(res, "example-conflict"), [])

    def test_a_dropped_event_is_not_counted(self):
        c = fixtures(self, "count", self.NOTIFY + ("notice_drop.goethe",))
        res = check(c, "notice_drop.goethe", "notify.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        # 버린 첫 Notice 를 셌다면 이랬을 것이다(맞지 않음)
        c.edit("notice_drop.goethe", "((count of Notice(p1)) equals 2) and ((count of Alert(p1)) equals 1)",
               "((count of Notice(p1)) equals 3) and ((count of Alert(p1)) equals 2)")
        res = check(c, "notice_drop.goethe", "notify.world")
        self.assertEqual([d["params"]["id"] for d in coded(res, "example-conflict")], ["E1"])

    def test_ignored_counts_and_impossible_does_not(self):
        c = fixtures(self, "count", self.NOTIFY + ("notice_alert.goethe",))
        res = check(c, "notice_alert.goethe", "notify.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_monitor_does_not_count_a_dropped_event(self):
        c = fixtures(self, "count", self.NOTIFY + ("notice_drop.goethe", "notice_drop.jsonl"))
        res = monitor(c, "notice_drop.goethe", "notice_drop.jsonl", "notify.world")
        self.assertEqual(res["exit"], 1)
        broken = [d for d in res["diagnostics"] if d["severity"] == "error"]
        self.assertEqual(len(broken), 1, broken)        # 첫 줄의 Notice 하나만 A1 을 깬다
        self.assertIn("t=1s", broken[0]["message"])

    def test_monitor_does_not_count_an_impossible_row(self):
        c = fixtures(self, "count", self.NOTIFY + ("notice_alert.goethe", "notice_alert.jsonl"))
        res = monitor(c, "notice_alert.goethe", "notice_alert.jsonl", "notify.world")
        self.assertEqual(res["exit"], 1)
        broken = [d["message"] for d in res["diagnostics"] if d["severity"] == "error"]
        self.assertEqual(len(broken), 2, broken)        # t=1s(impossible 행)과 t=4s(결제 뒤 둘째 Notice)
        self.assertIn("t=1s", broken[0])
        self.assertIn("t=4s", broken[1])
        self.assertEqual(len(warnings(res, "log-impossible-row")), 1)

    def test_monitor_does_not_count_a_cell_without_a_row(self):
        """행이 없는 칸에 닿은 Notice 는 at most 1 에 들지 않는다. 셌다면 둘째 Notice 에 경보 Alert 를 기대했을 것이다."""
        c = fixtures(self, "count", self.NOTIFY + ("notice_alert.goethe",))
        c.edit("notice_alert.goethe", "  | 3 | Paid    | Pay, Notice | ignored |", "  | 3 | Paid    | Pay    | ignored |")
        log = ('{"v": 2, "seq": 1, "t": 1, "dir": "in", "event": "Pay", "args": {"payment": "p1"}}\n'
               '{"v": 2, "seq": 2, "t": 1, "dir": "out", "event": "Thanks", "args": {"payment": "p1"}}\n'
               '{"v": 2, "seq": 3, "t": 2, "dir": "in", "event": "Notice", "args": {"payment": "p1"}}\n'
               '{"v": 2, "seq": 4, "t": 3, "dir": "in", "event": "Notice", "args": {"payment": "p1"}}\n')
        c.write("norow.jsonl", log)
        res = monitor(c, "notice_alert.goethe", "norow.jsonl", "notify.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(len(warnings(res, "log-no-row")), 2)
        c.write("alert.jsonl", log + '{"v": 2, "seq": 5, "t": 3, "dir": "out", "event": "Alert", "args": {"payment": "p1"}}\n')
        res = monitor(c, "notice_alert.goethe", "alert.jsonl", "notify.world")
        self.assertEqual(res["exit"], 1)
        self.assertIn("진술에 없는 출력 Alert(p1)", " ".join(d["message"] for d in res["diagnostics"]))

    def test_a_handled_by_row(self):
        """handled by 행에 닿은 Notice 는 count of 에 들지 않고, at most 는 예시가 세지 않고 monitor 가 센다(표의 끝 행)."""
        c = fixtures(self, "count", self.NOTIFY + ("notice_handed.goethe", "notice_handed.jsonl"))
        res = check(c, "notice_handed.goethe", "notify.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        res = monitor(c, "notice_handed.goethe", "notice_handed.jsonl", "notify.world")
        self.assertEqual(res["exit"], 1)
        errors = [d for d in res["diagnostics"] if d["severity"] == "error"]
        broken = [d["message"] for d in errors]
        self.assertEqual(len(broken), 1, broken)        # 둘째 Notice(t=3s)가 A1 을 깨고, 그 경보 Alert 는 기대에 들어 맞는다
        self.assertEqual(errors[0]["code"], "assumption-broken")   # monitor 가 handled by 의 Notice 를 A1 의 at most 에 셌다
        self.assertIn("t=3s", broken[0])
        self.assertIn("가정 A1 이(가) 깨진 것이 관측되었습니다", broken[0])
        self.assertNotIn("진술에 없는 출력", " ".join(broken))
        # 예시가 handled by 의 Notice 를 at most 에 셌다면 둘째 Notice 가 A1 을 깨 경보가 하나였을 것이다(맞지 않음)
        c.edit("notice_handed.goethe", "((count of Alert(p1)) equals 0)", "((count of Alert(p1)) equals 1)")
        res = check(c, "notice_handed.goethe", "notify.world")
        self.assertEqual([d["params"]["id"] for d in coded(res, "example-conflict")], ["E1"])

    def test_the_alert_of_a_handled_by_row(self):
        """handled by 행에 닿아 drop 없는 가정을 깬 걸음의 if broken 경보는 예시가 세고, monitor 도 기대에 넣어 판정하고
        count of 에도 넣는다(197-1 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 281. C-57 이 맞췄다. C-56 에서는 monitor 가
        count of 에 넣지 않아 예시와 판정이 갈렸다)."""
        c = fixtures(self, "count", self.NOTIFY + ("notice_handed.goethe",))
        c.edit("notify.goethe", "event Alert(payment)\n", "event Alert(payment)\nevent Seen(payment)\nevent Unseen(payment)\n")
        c.edit("notice_handed.goethe", "  emitted  : Thanks, Alert\n", "  emitted  : Thanks, Alert, Seen, Unseen\n")
        c.edit("notice_handed.goethe", "  | 1 | Waiting | Pay    | any  | Paid | nothing | Thanks() |\n"
                                       "  | 2 | Waiting | Notice | impossible since A1 |\n",
               "  | 1 | Waiting | Pay    | (count of Alert(payment)) at least 1 | Paid | nothing | Seen() |\n"
               "  | 2 | Waiting | Notice | handled by Other |\n"
               "  | 5 | Waiting | Pay    | (count of Alert(payment)) equals 0 | Paid | nothing | Unseen() |\n")
        c.edit("notice_handed.goethe", "  E1  trace: Pay(p1), Notice(p1), Notice(p1)\n"
                                       "      expect: ((count of Notice(p1)) equals 0) and ((count of Alert(p1)) equals 0)\n",
               "  E1  trace: Notice(p1), Pay(p1)\n"
               "      expect: ((count of Alert(p1)) equals 1) and ((count of Seen(p1)) equals 1)\n")
        res = check(c, "notice_handed.goethe", "notify.world")
        self.assertEqual(coded(res, "example-conflict"), [])     # 예시는 경보를 센다
        self.assertEqual([(e["id"], e["ok"]) for e in res["examples"]], [("E1", True)])
        line = '{{"v": 2, "seq": {}, "t": {}, "dir": "{}", "event": "{}", "args": {{"payment": "p1"}}}}\n'
        log = line.format(1, 1, "in", "Notice") + line.format(2, 1, "out", "Alert") + line.format(3, 2, "in", "Pay")
        c.write("seen.jsonl", log + line.format(4, 2, "out", "Seen"))
        c.write("unseen.jsonl", log + line.format(4, 2, "out", "Unseen"))
        seen = " ".join(d["message"] for d in monitor(c, "notice_handed.goethe", "seen.jsonl", "notify.world")["diagnostics"])
        self.assertNotIn("진술에 없는 출력", seen)               # monitor 도 경보를 count of 에 넣었다(예시와 같음)
        self.assertNotIn("진술이 요구한 출력이 없습니다", seen)  # 경보 Alert 는 기대에 들어 맞았다
        unseen = " ".join(d["message"] for d in monitor(c, "notice_handed.goethe", "unseen.jsonl", "notify.world")["diagnostics"])
        self.assertIn("진술에 없는 출력 Unseen(p1)", unseen)
        self.assertIn("진술이 요구한 출력이 없습니다: Seen(p1)", unseen)

    def test_only_after_the_alert_of_a_handled_by_row(self):
        """같은 경보를 only after 뒤에 적은 가정도 그렇다. 예시도 monitor 도 경보를 넣어 A2 가 지켜졌다고 본다(197-1 의 답 (가),
        결정 281. C-56 에서는 monitor 가 넣지 않아 A2 가 깨졌다고 보았고, 같은 사건열에서 둘의 판정이 갈렸다)."""
        c = fixtures(self, "count", self.NOTIFY + ("notice_handed.goethe",))
        c.edit("notice_handed.goethe", "      requires monitored\n",
               "      requires monitored\n"
               "  A2  Pay: only after Alert, at most 9 in total\n"
               "      if broken: drop\n"
               "      requires monitored\n")
        c.edit("notice_handed.goethe", "  A1  Notice: only after Pay, at most 1 in total\n",
               "  A1  Notice: only after Pay, at most 9 in total\n")
        c.edit("notice_handed.goethe", "  | 2 | Waiting | Notice | impossible since A1 |\n",
               "  | 2 | Waiting | Notice | handled by Other |\n")
        c.edit("notice_handed.goethe", "  E1  trace: Pay(p1), Notice(p1), Notice(p1)\n"
                                       "      expect: ((count of Notice(p1)) equals 0) and ((count of Alert(p1)) equals 0)\n",
               "  E1  trace: Notice(p1), Pay(p1)\n"
               "      expect: (p1.state equals Paid) and ((count of Alert(p1)) equals 1)\n")
        res = check(c, "notice_handed.goethe", "notify.world")
        self.assertEqual([(e["id"], e["ok"]) for e in res["examples"]], [("E1", True)], res["diagnostics"])   # A2 를 지킴
        line = '{{"v": 2, "seq": {}, "t": {}, "dir": "{}", "event": "{}", "args": {{"payment": "p1"}}}}\n'
        c.write("paid.jsonl", line.format(1, 1, "in", "Notice") + line.format(2, 1, "out", "Alert")
                + line.format(3, 2, "in", "Pay") + line.format(4, 2, "out", "Thanks"))
        res = monitor(c, "notice_handed.goethe", "paid.jsonl", "notify.world")
        self.assertEqual(res["exit"], 1)
        broken = [d["message"] for d in coded(res, "assumption-broken")]
        self.assertEqual(len(broken), 1, res["diagnostics"])
        self.assertIn("t=1s Notice(p1): 가정 A1 이(가) 깨진 것이 관측되었습니다", broken[0])   # A2 는 경보 Alert 를 넣어 지켜짐
        self.assertNotIn("진술에 없는 출력", " ".join(d["message"] for d in res["diagnostics"]))   # Pay 를 버리지 않아 Thanks 가 맞음


# ───────────────────────────── 오류 2: 무작위 실행의 반례 ─────────────────────────────

OTP = ("otp.goethe", "verify_code.goethe", "otp.world")


class WalkCounterexampleTest(unittest.TestCase):
    """버린 Expire 도 세는 틀린 구현(tests/fixtures/c56/otp/). 가장 짧은 반례는 Expire, Issue, Expire 의 사건 3개다."""

    def otp(self):
        c = example(self, "otp", OTP)
        return place(c, os.path.join(C56, "otp", "otp_impl_drop_counted.py"))

    def run_test(self, c, *more):
        return cli.run(["test", c.path("verify_code.goethe"), "--impl", c.path("otp_impl_drop_counted.py"),
                        "--world", c.path("otp.world")] + list(more))

    def test_each_seed(self):
        c = self.otp()
        for seed, n in (("1", 7), ("2", 9), ("3", 7)):
            with self.subTest(seed=seed):
                res = self.run_test(c, "--seed", seed)
                self.assertEqual(res["exit"], 1)
                got = coded(res, "test-mismatch")
                self.assertEqual(len(got), 1, res["diagnostics"])
                self.assertEqual(got[0]["message"], f"불일치 발견  (무작위 실행에서 찾은 반례, 사건 {n}개)")
                self.assertEqual(got[0]["params"].get("form"), "walk")
                self.assertNotIn("가장 짧은", got[0]["message"])

    def test_without_walks_the_exhaustive_pass_does_not_reach_it(self):
        c = self.otp()
        res = self.run_test(c, "--walks", "0")
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_the_exhaustive_counterexample_is_still_the_shortest(self):
        """전수 대조(탐색한 상태마다 가장 짧은 사건열에 한 걸음을 더해 너비 우선으로 넣음)의 반례는 예전처럼 가장 짧은
        반례다(prototype/ 의 틀린 주문 구현). 그 가운데 가장 짧은 것이라는 뜻이다(독립 검토)."""
        c = Copy(self, ("place_order.goethe", "commerce.goethe", "small.world", "order_service.py", "order_service_buggy.py"))
        res = cli.run(["test", c.path("place_order.goethe"), "--impl", c.path("order_service_buggy.py"),
                       "--world", c.path("small.world")])
        self.assertEqual(res["exit"], 1)
        got = coded(res, "test-mismatch")
        self.assertEqual(len(got), 1, res["diagnostics"])
        self.assertTrue(got[0]["message"].startswith("불일치 발견  (가장 짧은 반례, 사건 "), got[0]["message"])
        self.assertNotEqual(got[0]["params"].get("form"), "walk")

    def test_the_docs(self):
        ch12 = read(os.path.join(LANGUAGE, "12-evidence.md"))
        self.assertIn("거기서 찾은 반례는 그 가운데 가장 짧은 것이고 \"가장 짧은 반례\"로 나옵니다(구현이 진술에 없는 것, 예를 들어 "
                      "버린 사건의 수를 따로 기억하면 다른 길로만 닿는 더 짧은 반례가 있을 수 있습니다). 무작위 실행에서만 찾은 "
                      "반례는 씨앗(`--seed`)마다 길이가 달라, \"무작위 실행에서 찾은 반례\"로 나옵니다.", ch12)
        self.assertNotIn("구현이 틀리면 가장 짧은 반례를 보여 줍니다", ch12)
        protocol = read(os.path.join(DOCS, "adapter-protocol.md"))
        self.assertIn("무작위 실행에서 찾은 반례는 \"무작위 실행에서 찾은 반례\"로 적는다(무작위 실행의 반례는 줄이지 않는다)", protocol)
        # 6절도 둘을 가른다(둘째 독립 검토)
        self.assertIn("끝나게 한 시나리오를 찾는다(전수 대조에서는 끝나게 한 가장 짧은 시나리오, 무작위 실행에서는 그 실행을 "
                      "프로세스가 끝난 걸음까지 자른 것. 7절)", protocol)
        self.assertNotIn("끝나게 한 가장 짧은 시나리오를 찾는다", protocol)
        self.assertIn("무작위 실행에서는 그 실행을 프로세스가 끝난 걸음까지 자른 것을 \"무작위 실행에서 찾은 반례\"로 적는다", protocol)
        self.assertNotIn("끝나게 한 가장 짧은 시나리오의 불일치", protocol)
        self.assertNotIn("적힌 가장 짧은 반례", protocol)


# ───────────────────────────── 오류 3: 단위의 규칙 ─────────────────────────────

UNITS = ("wallet.goethe", "vend.goethe", "units.world")
FEATURE_TAIL = "always\n  I1  for every machine in machines: machine.credit at most 3000\n      requires checked\n"

# guide-ai.md 5절의 단위 항목의 표(예의 credit 과 price 는 KRW, weight 는 g, count 는 단위 없는 수). 불변식 I9 하나를 더해 돌린다.
# 값: 그 식을 읽는가(True) 아니면 단위의 오류(unit-mismatch)인가(False)
INVARIANTS = {
    # 단위 없는 수 리터럴은 더하고 빼고 견주고 담을 때 상대의 단위를 받는다
    "(machine.credit + 100) at most 3100": True,
    "100 less than (machine.credit + 200)": True,
    "machine.credit is one of 0, 500, 1000, 1500, 2000, 2500, 3000": True,
    # 리터럴만으로 된 식도 리터럴처럼 상대의 단위를 받는다(독립 검토)
    "(machine.credit + (2 times 100)) at most 5000": True,
    "(machine.credit + (larger of 7 and 3)) at most 5000": True,
    "(machine.credit + (machine.count times 100)) at most 5000": False,
    # +, -, 견주기, larger of, smaller of 는 양쪽의 단위가 같아야 한다
    "(machine.credit + machine.weight) at most 5000": False,
    "machine.credit less than machine.weight": False,
    "machine.credit equals machine.weight": False,
    "machine.credit between 0 and machine.weight inclusive": False,
    "(larger of machine.credit and machine.weight) at most 5000": False,
    "(smaller of machine.credit and machine.price) at most 3000": True,
    # remainder of A by B 는 B 가 단위 없는 수(리터럴도)면 A 의 단위, 그 밖에는 양쪽이 같아야 한다(독립 검토)
    "(remainder of machine.credit by machine.weight) equals 0": False,
    "(remainder of machine.credit by 500) at most machine.price": True,
    "(remainder of machine.credit by machine.count) at most machine.price": True,
    "(remainder of machine.credit by machine.count) at most machine.weight": False,
    "(remainder of machine.count by machine.credit) at most 3000": False,
    "(remainder of machine.credit by machine.price) at most 3000": True,
    "(machine.count + machine.credit) at most 5000": False,
    # count of 는 더하고 빼고 견줄 때 리터럴처럼 상대의 단위를 받는다(2단계의 라, 5-3 의 (가). 그 전에는 오류였다)
    "(count of Insert(machine)) at most machine.credit": True,
    "((count of Insert(machine)) + machine.credit) at most 5000": True,
    "machine.count at most machine.credit": False,
    "(larger of (count of Insert(machine)) and machine.credit) at most 5000": False,
    "(count of Insert(machine)) at least 0": True,
    # 한쪽이 단위 없는 수인 times, divided by 는 다른 쪽의 단위를 이어받는다
    "(machine.credit times machine.count) at most (machine.price times 10)": True,
    "(machine.credit times machine.count) at most machine.weight": False,
    "(machine.count times machine.weight) at least machine.weight": True,
    "(machine.credit divided by machine.count rounded down to 1) at most machine.credit": True,
    # 같은 단위끼리의 divided by 는 단위 없는 수
    "(machine.credit divided by machine.price rounded down to 1) at most (machine.count times 2)": True,
    "(machine.credit divided by machine.price rounded down to 1) at most machine.credit": False,
    # 그 밖의 times, divided by(같은 단위끼리의 times 도)는 오류. as 로 결과의 단위를 적는다
    "(machine.credit times machine.weight) at least 0": False,
    "(machine.credit times machine.price) at least 0": False,
    "(machine.credit divided by machine.weight rounded down to 1) at least 0": False,
    "((machine.credit times machine.weight) as pieces) at least 0": True,
    "((machine.credit divided by machine.weight rounded down to 1) as pieces) at least 0": True,
    # as 는 단위가 있든 없든 수에 붙고, 적은 단위가 된다
    "(machine.credit as g) at least (machine.weight times 0)": True,
    "(machine.credit as g) at most machine.price": False,
    "((count of Insert(machine)) as KRW) at most (machine.credit + 3000)": True,
}

# 담는 자리: 정의의 결과
DEFINES = {
    "define d(machine) : Won\n  is 100": True,
    "define d(machine) : Won\n  is machine.weight": False,
    "define d(machine) : Won\n  is machine.count": False,
    "define d(machine) : Won\n  is 2 times 100": True,
    "define d(machine) : Won\n  is machine.count times 100": False,
    "define d(machine) : Count\n  is machine.weight": False,
}


class UnitRulesTest(unittest.TestCase):
    """guide-ai.md 에 옮긴 단위의 규칙은 구현대로다(지시: 규칙마다 먼저 돌려 보고 다른 것은 빼고 옮긴다)."""

    def units(self):
        return fixtures(self, "units", UNITS)

    def unit_errors(self, c):
        res = check(c, "vend.goethe", "units.world")
        return res, coded(res, "unit-mismatch")

    def test_the_fixture_passes(self):
        res, bad = self.unit_errors(self.units())
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual(bad, [])

    def test_invariants(self):
        for expr, ok in INVARIANTS.items():
            with self.subTest(expr=expr):
                c = self.units()
                c.edit("vend.goethe", FEATURE_TAIL,
                       FEATURE_TAIL + f"  I9  for every machine in machines: {expr}\n      requires checked\n")
                res, bad = self.unit_errors(c)
                if ok:
                    self.assertEqual(bad, [], res["diagnostics"])
                    self.assertNotEqual(res["exit"], 2, res["diagnostics"])
                else:
                    self.assertTrue(bad, res["diagnostics"])
                    self.assertEqual(res["exit"], 2)

    def test_defines(self):
        for text, ok in DEFINES.items():
            with self.subTest(define=text):
                c = self.units()
                c.append("wallet.goethe", "\n" + text + "\n")
                res, bad = self.unit_errors(c)
                self.assertEqual(not bad, ok, res["diagnostics"])

    def test_other_places_that_hold_a_value(self):
        """does 의 갱신, 내보내는 사건의 값, 사건의 효과, 함수에 준 인자도 담는 자리의 단위를 본다."""
        places = (
            ("vend.goethe", "machine.credit increases by 500 since guard", "machine.credit increases by machine.weight since guard"),
            ("vend.goethe", "machine.credit becomes 0                   ", "machine.credit becomes machine.count       "),
            ("wallet.goethe", "event Refund(machine)\n",
             "event Refund(machine)\nevent Bonus(machine)\n  effect: machine.credit increases by machine.weight\n"),
        )
        for name, old, new in places:
            with self.subTest(new=new):
                c = self.units()
                c.edit(name, old, new)
                res, bad = self.unit_errors(c)
                self.assertTrue(bad, res["diagnostics"])
        c = self.units()
        c.edit("wallet.goethe", "event CreditAdded(machine)", "event CreditAdded(machine, amount: Won)")
        c.edit("vend.goethe", "| CreditAdded()   |", "| CreditAdded(amount: machine.weight) |")
        res, bad = self.unit_errors(c)
        self.assertTrue(bad, res["diagnostics"])
        # 함수에 준 인자(독립 검토). 같은 단위면 받는다
        for arg, ok in (("machine.credit", True), ("machine.weight", False), ("machine.count", False)):
            with self.subTest(arg=arg):
                c = self.units()
                c.write("bump.goethe", "function Bump(x: Won) : Won                   uses Wallet  grammar: 2\n"
                                       "unapproved\n\nrequires\n  none\n\ngives\n  x\n\nalways\n  none\n")
                c.edit("vend.goethe", FEATURE_TAIL, FEATURE_TAIL +
                       f"  I9  for every machine in machines: (Bump(x: {arg})) at least 0\n      requires checked\n")
                res, bad = self.unit_errors(c)
                self.assertEqual(not bad, ok, res["diagnostics"])
                self.assertEqual(res["exit"], 0 if ok else 2, res["diagnostics"])

    def test_questions_lists_the_as_sites(self):
        c = example(self, "rota", ("rota.goethe", "plate_rota.goethe", "rota.world"))
        res = cli.run(["questions", c.path("plate_rota.goethe"), "--world", c.path("rota.world")])
        self.assertEqual([s["target"] for s in res["as_sites"]], ["reactions #1 의 'as days'", "reactions #2 의 'as days'"])

    def test_the_ai_guide(self):
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("단위를 붙인 `type Won is integer KRW, between 0 and 3000 inclusive`", ai)
        self.assertIn("단위의 규칙은 아래의 단위 항목", ai)
        for piece in ("  | 식 | 단위 | 예 |\n",
                      "  | 한쪽이 단위 없는 수인 `times`, `divided by` | 다른 쪽의 단위를 이어받는다 |",
                      "  | `remainder of A by B` | B가 단위 없는 수(리터럴도)면 A의 단위다. 그 밖에는 양쪽의 단위가 같아야 한다",
                      "리터럴만으로 된 식(`2 times 100`, `larger of 7 and 3` 따위)도 리터럴처럼 상대의 단위를 받는다",
                      "  | 담는 자리(정의의 결과, `does`의 갱신, 내보내는 사건의 값, 효과, 함수에 준 인자) |",
                      "  | 같은 단위끼리의 `divided by` | 단위 없는 수 |",
                      "  | 그 밖의 `times`, `divided by`(같은 단위끼리의 `times`도) | 오류. 결과의 단위를 `(<식>) as <단위>`로 적는다 |",
                      "(`unit-mismatch`, 종료 코드 2)",
                      "`questions`가 그 자리를 \"단위를 바꿔 붙인 식\"으로 모두 보이고 자리마다 변이를 만든다",
                      "오류를 없애려고 단위를 지어 붙이지 않는다"):
            self.assertIn(piece, ai)


# ───────────────────────────── 194-1: 표의 이름 ─────────────────────────────

BELL = ("bell.goethe", "bell.world")


class TableNameTest(unittest.TestCase):
    """도어벨 음소거(예제 33)의 reactions 표를 한 군데씩 바꾼 것. 글이 reactions #n 을 쓰고 params 에 table 이 붙는다."""

    def bell(self, fixture):
        c = example(self, "bell", BELL)
        place(c, os.path.join(C56, "bell", fixture))
        return check(c, fixture, "bell.world")

    def test_each_code(self):
        for fixture, code, message in (
                ("emitted_doorbell.goethe", "unknown-emitted", "reactions #3: observes 에 없는 송신 사건 MissedReport"),
                ("basis_doorbell.goethe", "unknown-basis", "reactions #4: 근거 A9 이(가) 이 기능에 없습니다"),
                ("reached_doorbell.goethe", "impossible-reached", "reactions #4 은 impossible 이라고 했지만 도달할 수 있습니다")):
            with self.subTest(code=code):
                res = self.bell(fixture)
                self.assertEqual(res["exit"], 1, res["diagnostics"])     # 판정은 그대로
                got = coded(res, code)
                self.assertTrue(got, res["diagnostics"])
                self.assertEqual(got[0]["message"], message)
                self.assertEqual(got[0]["params"]["table"], "reactions")
                self.assertNotIn("lifecycle #", " ".join(d["message"] for d in res["diagnostics"]))

    def test_a_lifecycle_table_keeps_its_name(self):
        """c03-json-* 의 기대 출력은 lifecycle 표의 글을 그대로 두고 params 에 table: lifecycle 만 더했다."""
        closure = read(os.path.join(conformance.HERE, "c03-json-closure", "expected_stdout"))
        self.assertIn("lifecycle #5: observes 에 없는 송신 사건 OrderConfirm", closure)
        self.assertIn("lifecycle #10: 근거 A9 이(가) 이 기능에 없습니다", closure)
        self.assertIn('"table": "lifecycle"', closure)
        reached = read(os.path.join(conformance.HERE, "c03-json-impossible-reachable", "expected_stdout"))
        self.assertIn("lifecycle #7 은 impossible 이라고 했지만 도달할 수 있습니다", reached)


# ───────────────────────────── 194-2: 겹쳐 적은 이름 ─────────────────────────────

class AssumptionTwiceTest(unittest.TestCase):
    """결정 276: 가정과 타이머의 콜론 앞에 같은 이름을 겹쳐 적으면 읽을 때의 주의만 낸다. 판정과 셈은 그대로다."""

    ORDER = ("commerce.goethe", "small.world")

    def order(self, fixture):
        c = Copy(self, self.ORDER)
        place(c, os.path.join(C56, "twice", fixture))
        return check(c, fixture, "small.world")

    def test_an_assumption(self):
        res = self.order("assumption_twice.goethe")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        got = warnings(res, "assumption-twice")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["params"], {"what": "가정", "id": "A1", "name": "PaymentApproved", "n": 2, "max": 1})
        self.assertEqual(got[0]["message"],
                         "가정 A1 의 콜론 앞에 PaymentApproved 을(를) 2번 적었습니다. PaymentApproved 은(는) 한 번 일어날 때마다 "
                         "at most 1 in total 의 셈에 2번 들어갑니다. 그렇게 셀 뜻이 아니면 한 번만 적습니다")
        self.assertEqual((got[0]["location"]["section"], got[0]["location"]["statement"]), ("assumes", "A1"))

    def test_a_timer(self):
        res = self.order("timer_twice.goethe")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        got = warnings(res, "assumption-twice")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["params"], {"what": "타이머", "id": "T1", "name": "PaymentTimeout", "n": 3, "max": 1})
        self.assertIn("셈에 3번 들어갑니다", got[0]["message"])

    def test_without_a_repeat_there_is_no_warning(self):
        c = Copy(self, ("place_order.goethe",) + self.ORDER)
        self.assertEqual(warnings(check(c, "place_order.goethe", "small.world"), "assumption-twice"), [])
        c = example(self, "plan", ("plan.goethe", "plan.world", "pause_subscription.goethe"))
        self.assertEqual(warnings(check(c, "pause_subscription.goethe", "plan.world"), "assumption-twice"), [])

    def test_the_count_is_kept(self):
        """겹친 Resume 은 예전처럼 한 번에 둘로 센다. 그래서 두 번째 재개는 A1 을 깨 버려진다(E2 는 맞고, 2행과 8행은 공허하다)."""
        c = example(self, "plan", ("plan.goethe", "plan.world"))
        place(c, os.path.join(C56, "twice", "pause_twice.goethe"))
        res = check(c, "pause_twice.goethe", "plan.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(sorted(d["params"]["rid"] for d in coded(res, "vacuous")), ["2", "8"])
        self.assertEqual([d["params"]["id"] for d in coded(res, "example-conflict")], ["E1"])
        self.assertEqual(warnings(res, "assumption-twice")[0]["params"]["max"], 2)

    def test_the_docs(self):
        self.assertIn("`assumption-twice`, 결정 276", read(os.path.join(DOCS, "guide-ai.md")))
        self.assertIn("콜론 앞에 같은 이름을 겹쳐 적으면(`Collect, Collect`) 읽기는 하지만, 그 사건이 한 번 올 때마다 적은 수만큼 "
                      "`at most`의 셈에 들어간다는 `주의`를 냅니다(결정 276). 판정은 바뀌지 않습니다.",
                      read(os.path.join(LANGUAGE, "09-assumptions.md")))


# ───────────────────────────── 결정 277: 예제 셋 ─────────────────────────────

THREE = {"otp": ("verify_code", 58, 11, 49), "rota": ("plate_rota", 61, 128, 640), "span": ("cross_bridge", 62, 96, 864)}
NOTES = {   # 탐색이 닿지 않은 칸의 주의(결정 254), 읽을 때의 lint 주의(횟수끼리 견줌, C-48), 탐색의 포화의 주의
    "otp": ["lifecycle #8: 이 행이 묶는 칸 가운데 상태 Expired 에서 사건 Expire 에는 탐색이 닿지 않았습니다"],
    "rota": ["I2: 사건 횟수는 3 에서 멈추므로(포화) 횟수 DayChanged, NextDay", "사건 Admitted 의 횟수가 상한 3 에",
             "사건 DayChanged 의 횟수가 상한 3 에", "사건 NextDay 의 횟수가 상한 3 에", "사건 TurnedAway 의 횟수가 상한 3 에"],
    "span": ["I2: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Left, Entered", "사건 Held 의 횟수가 상한 3 에"],
}


class ThreeExamplesTest(unittest.TestCase):
    def test_they_have_cases(self):
        for d in THREE:
            with self.subTest(folder=d):
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c56-example-{d}")))

    def test_they_pass_with_the_given_counts(self):
        """지시가 적은 수(otp 11/49, rota 128/640, span 96/864, 모두 종료 코드 0)."""
        for d, (f, _, states, edges) in THREE.items():
            with self.subTest(folder=d):
                c = example(self, d, (d + ".goethe", f + ".goethe", d + ".world"))
                code, out, err = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)
                notes = [ln for ln in (out + err).splitlines() if "주의" in ln]
                self.assertEqual(len(notes), len(NOTES[d]), notes)
                for note, piece in zip(notes, NOTES[d]):
                    self.assertIn(piece, note)

    def test_the_manuscript_is_kept(self):
        """원고의 글자와 값은 바꾸지 않았다. 줄 안의 겹친 빈칸을 하나로 줄이면 원고의 줄이다(머리 주석 두 줄은 더한 것). 다만
        예·아니오를 내는 맨 부름은 2단계의 바가 equals yes 와 equals no 로 옮겼다(결정 260의 2)."""
        def squash(line):
            indent = len(line) - len(line.lstrip(" "))
            return line[:indent] + " ".join(line.split())
        manuscript = {
            "otp/verify_code.goethe": ["| 7 | Idle | Expire | impossible since T1 |",
                                       "  timer T1 : Expire: only after Sent, at most 1 in total; if broken: drop, emit Stray"],
            "rota/plate_rota.goethe": ["| 3 | NextDay | any | gate.today becomes (remainder of (gate.today + 1) by 5) | "
                                       "DayChanged(today: (remainder of (gate.today + 1) by 5)) |"],
            "span/cross_bridge.goethe": ["| 5 | Crossing | Exit | clear(bridge: bridge of car.via) equals no | Across | nothing | Left() |"],
        }
        for name, lines in manuscript.items():
            with self.subTest(name=name):
                text = [squash(ln) for ln in read(os.path.join(EXAMPLES, name)).splitlines()]
                for line in lines:
                    self.assertTrue(any(line.strip() == ln.strip() for ln in text), line)
        for d in THREE:
            with self.subTest(head=d):
                head = read(os.path.join(EXAMPLES, d, d + ".goethe")).splitlines()[2:4]
                self.assertTrue(all(ln.startswith("-- ") for ln in head), head)
                self.assertIn(f"평가 반복 12바퀴의 반영 C-56, 예제 {THREE[d][1]}", head[0])

    def test_the_numbers_the_owner_confirmed(self):
        """소유자가 2026-12-19에 원고 그대로 확인한 수 타입의 한계와 범위의 값."""
        def text(d, n):
            return read(os.path.join(EXAMPLES, d, n))
        self.assertIn("type Digit is integer digits, between 0 and 2 inclusive", text("otp", "otp.goethe"))
        self.assertEqual(text("otp", "otp.world"), "world small\n  values Digit: all\n  challenge c1: secret 2\n")
        rota = text("rota", "rota.goethe")
        self.assertIn("type Day   is integer days, between 0 and 4 inclusive", rota)
        self.assertIn("type Plate is integer digits, between 0 and 9 inclusive", rota)
        self.assertEqual(text("rota", "rota.world"), "world small\n  values Plate: 0, 3, 8, 9\n  gate g1: today 3\n")
        self.assertIn("type Load is integer cars, between 0 and 1 inclusive", text("span", "span.goethe"))
        self.assertEqual(text("span", "span.world"),
                         "world small\n  bridge north: on_deck 0\n  bridge south: on_deck 0\n  car k1: via north\n"
                         "  car k2: via north\n  car k3: via south\n")

    def test_the_readme(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("기능 서른일곱이다. 서른일곱 모두", readme)
        self.assertIn("일회용 인증 코드, 차량 5부제, 한 차로 다리는 평가 반복 12바퀴의 반영(C-56)이 들였다", readme)
        self.assertIn("뒤의 셋은 2026-12-19에 원고 그대로", readme)
        for d, (f, n, states, edges) in THREE.items():
            with self.subTest(folder=d):
                self.assertIn(f"| `{d}/` |", readme)
                self.assertIn(f"(예제 {n})", readme)
                self.assertIn(f"`c56-example-{d}`", readme)
                self.assertIn(f"{states}개와 {edges}개", readme)


# ───────────────────────────── 기록 ─────────────────────────────

class DecisionTest(unittest.TestCase):
    """결정 272~275 는 소유자가 2026-12-18에, 276 과 277 은 2026-12-19에 직접 정했다."""

    DATES = {272: "2026-12-18", 273: "2026-12-18", 274: "2026-12-18", 275: "2026-12-18", 276: "2026-12-19",
             277: "2026-12-19"}

    def test_the_decisions(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n, date in self.DATES.items():
            with self.subTest(n=n):
                self.assertIn(f'<a id="d{n}"></a>', text)
                self.assertIn(f"| [{n}](#d{n}) |", text)
                body = text.split(f'<a id="d{n}"></a>', 1)[1].split("<a id=", 1)[0]
                self.assertIn("누가: 사용자가 직접 정했다", body)
                self.assertIn(date, body)

    def test_the_proposal_answers_17_3(self):
        text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))
        section = text.split("### 17.3", 1)[1].split("\n### ", 1)[0]
        for n in (272, 273, 274, 275):
            self.assertIn(f"결정 {n}", section)

    def test_the_review_record(self):
        text = read(os.path.join(DOCS, "reviews", "2026-12-19-review-loop-12.md"))
        self.assertIn("C-56", text)
        for n in (272, 273, 274, 275, 276, 277):
            self.assertIn(f"결정 {n}", text)


if __name__ == "__main__":
    unittest.main()
