# -*- coding: utf-8 -*-
"""평가 반복 11바퀴의 반영(C-55): 오류 셋의 고침, 소유자의 답 넷(11-1, 11-2, 11-3, PR #191의 남은 질문 4), 예제 넷.

  cd goethe-lang
  python3 -m unittest tests.test_c55_review_fixes

(가) 오류 1: reactions 표의 행의 unknown-received 글이 표의 이름(reactions #n)을 쓴다. 예전에는 늘 lifecycle #n 이었다.
     오류 2: monitor 의 log-impossible-row 와 행이 없는 칸의 log-no-row 가, 그 걸음의 if broken 경보를 기대에 넣어 판정했으면
     '상태는 그대로이고 가정의 경보 … 만 판정했습니다' 라고 한다(PR #191의 남은 질문 7). 예전에는 '아무 일도 일으키지
     않았습니다 … 판정에 넣지 않았습니다' 였다. 판정은 그대로다. C-96 이 "만"을 빼고 시각이 지난 것을 더했다(평가 반복 34바퀴의 오류 3).
     오류 4: assumption-form 의 글이 받는 꼴을 덧붙인다(가정은 고정된 꼴과 opaque, 타이머는 고정된 꼴).
(나) 11-1의 답 (가), 결정 264: 가정과 타이머의 콜론 앞의 사건은 observes 의 received 에, only after 뒤의 사건은 received 나
     emitted 에 있어야 한다. 콜론 앞의 빈 항목도 같은 코드다(assumption-event, 종료 코드 2). 겹친 이름은 예전처럼 받는다.
     11-2의 답 (다), 결정 265: 가정의 꼴은 그대로 두고 한쪽만 뜻할 때 적는 법을 안내서에 적는다.
     11-3의 답 (가), 결정 266: observes 의 state 줄의 none 은 줄 전체가 none 일 때만 받는다(state-undeclared 의 꼴 none).
     PR #191의 남은 질문 4의 답, 결정 267: 탐색이 하나도 닿지 않은 handled by 행에도 unreached-cells 의 주의를 낸다.
(다) 결정 268: 예제 넷(주차 정산기 52, 재시도 횟수 제한 54, 환율 표시 55, 구독 일시정지 56).

출력째로 지키는 것은 적합성 사례 c55-* 이다. 고정 자료는 tests/fixtures/c55/ 에 있다.
"""
import os
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, codes, read
from tests.test_c48_review_fixes import plain

GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C50 = os.path.join(FIXTURES, "c50")
C52 = os.path.join(FIXTURES, "c52")
C55 = os.path.join(FIXTURES, "c55")
ORDER = ("commerce.goethe", "small.world", "place_order.goethe")     # prototype/ 의 새 꼴 주문(가정 A1, 타이머 T1)


def example(test, folder, names):
    return Copy(test, names, os.path.join(EXAMPLES, folder))


def place(c, src, name=None):
    """src(경로)의 파일을 사본 c 에 name 으로 둔다."""
    with open(src, encoding="utf-8") as fh:
        c.write(name or os.path.basename(src), fh.read())
    return c


def warnings(res, code=None):
    return [d for d in res["diagnostics"] if d["severity"] == "warning" and (code is None or d["code"] == code)]


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def check(c, feature, world):
    return cli.run(["check", c.path(feature), "--world", c.path(world)])


def monitor(c, feature, log, world):
    return cli.run(["monitor", c.path(feature), c.path(log), "--world", c.path(world)])


# ───────────────────────────── 오류 1: reactions 표의 이름 ─────────────────────────────

class ReactionsTableNameTest(unittest.TestCase):
    """도어벨 음소거(예제 33)의 reactions 표에 observes 에 없는 Zap 의 9행을 더한 것(평가의 재현)."""

    def test_the_reactions_row(self):
        c = place(example(self, "bell", ("bell.goethe", "bell.world")), os.path.join(C55, "bell", "mute_doorbell.goethe"))
        res = check(c, "mute_doorbell.goethe", "bell.world")
        self.assertEqual(res["exit"], 1, res["diagnostics"])    # 판정은 그대로(닫힘의 오류와 9행의 공허함)
        got = [d for d in res["diagnostics"] if d["code"] == "unknown-received"]
        self.assertEqual([d["message"] for d in got], ["reactions #9: observes 에 없는 수신 사건 Zap"])
        self.assertEqual((got[0]["location"]["section"], got[0]["location"]["row"]), ("reactions", "9"))
        self.assertEqual(got[0]["params"]["table"], "reactions")

    def test_a_lifecycle_row_keeps_its_name(self):
        """lifecycle 표의 글은 그대로다(PIN 잠금의 7행, C-52의 고정 자료)."""
        c = example(self, "access", ("access.goethe", "access.world"))
        place(c, os.path.join(C52, "unknown", "zap.goethe"), "pin_lock.goethe")
        res = check(c, "pin_lock.goethe", "access.world")
        self.assertEqual([d["message"] for d in res["diagnostics"] if d["code"] == "unknown-received"],
                         ["lifecycle #7: observes 에 없는 수신 사건 Zap"])

    def test_a_blank_item_in_a_reactions_row(self):
        """on 칸의 빈 항목(꼴 empty)은 전부터 표의 이름을 썼다. 그대로다."""
        c = example(self, "bell", ("bell.goethe", "bell.world", "mute_doorbell.goethe"))
        c.edit("mute_doorbell.goethe", "  | 3 | Mute   |", "  | 3 | Mute,  |")
        res = check(c, "mute_doorbell.goethe", "bell.world")
        self.assertIn("reactions #3:", " ".join(d["message"] for d in res["diagnostics"]
                                                if d["code"] == "unknown-received"))


# ───────────────────────────── 오류 2: 경보를 판정한 걸음의 주의 ─────────────────────────────

ALERT_IMPOSSIBLE = ("로그 1번째 줄의 수신 사건 Pickup(o1) 이(가) lifecycle #6 의 impossible 행에 닿았습니다. 진술은 이 걸음이 "
                    "일어나지 않는다고 적었습니다. 상태는 그대로이고 가정의 경보 AssumptionAlert(o1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다")


class AlertStepTextTest(unittest.TestCase):
    """KitchenFlow 의 A1 을 drop 없는 `if broken: emit AssumptionAlert` 로 바꾼 것(C-52의 alert/, norow/). 가정을 깬 Pickup 이
    impossible 행이나 행이 없는 칸에 닿으면 경보를 기대에 넣어 판정한다(평가 반복 10바퀴의 오류 3). 그 걸음의 주의 글."""

    def kitchen(self, folder):
        c = Copy(self, ("delivery.goethe", "delivery.world"), os.path.join(C52, "delivery"))
        return place(c, os.path.join(C52, folder, "kitchen_flow.goethe"))

    def test_the_evaluation_repro(self):
        """평가의 재현: 경보가 없는 한 줄 로그. 판정(가정의 발견과 경보가 없다는 발견, 종료 코드 1)은 그대로다."""
        c = place(self.kitchen("alert"), os.path.join(C55, "alert", "pickup_only.jsonl"))
        res = monitor(c, "kitchen_flow.goethe", "pickup_only.jsonl", "delivery.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([d["message"] for d in warnings(res, "log-impossible-row")], [ALERT_IMPOSSIBLE])
        self.assertEqual(sorted(d["code"] for d in errors(res)), ["assumption-broken", "missing-output"])

    def test_with_the_alert(self):
        c = place(self.kitchen("alert"), os.path.join(C52, "alert", "pickup_alert.jsonl"))
        res = monitor(c, "kitchen_flow.goethe", "pickup_alert.jsonl", "delivery.world")
        self.assertEqual([d["message"] for d in warnings(res, "log-impossible-row")], [ALERT_IMPOSSIBLE])
        self.assertEqual([d["code"] for d in errors(res)], ["assumption-broken"])

    def test_a_lifecycle_cell_without_a_row(self):
        c = place(self.kitchen("norow"), os.path.join(C52, "norow", "cancelled_alert.jsonl"))
        res = monitor(c, "kitchen_flow.goethe", "cancelled_alert.jsonl", "delivery.world")
        self.assertEqual([d["message"] for d in warnings(res, "log-no-row")],
                         ["로그 3번째 줄의 수신 사건 Pickup(o1) 에 맞는 lifecycle 표의 행이 상태 Cancelled 에 없습니다(check 의 "
                          "empty-cell). 상태는 그대로이고 가정의 경보 AssumptionAlert(o1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다"])

    def test_a_reactions_cell_without_a_row(self):
        """도어벨 음소거에 drop 없는 A1(Unmute: only after Mute)을 두고 Unmute 의 행을 뺀 것. 먼저 온 Unmute 가 가정을 깬다."""
        c = example(self, "bell", ("bell.goethe", "bell.world"))
        place(c, os.path.join(C55, "bell", "norow_doorbell.goethe"))
        place(c, os.path.join(C55, "bell", "unmute_alert.jsonl"))
        res = monitor(c, "norow_doorbell.goethe", "unmute_alert.jsonl", "bell.world")
        self.assertEqual(res["exit"], 1)
        self.assertEqual([d["message"] for d in warnings(res, "log-no-row")],
                         ["로그 1번째 줄의 수신 사건 Unmute(b1) 에 맞는 reactions 표의 행이 없습니다(check 의 "
                          "reactions-missing). 상태는 그대로이고 가정의 경보 Silenced(b1) 을(를) 판정했습니다. 시각은 지난 것으로 봅니다"])
        self.assertEqual([d["code"] for d in errors(res)], ["assumption-broken"])

    def test_without_an_alert_the_text_is_kept(self):
        """경보를 기대하지 않은 걸음(회전문의 impossible since I2 에 Empty, C-50)의 글은 그대로다."""
        c = example(self, "gate", ("gate.goethe", "gate.world"))
        place(c, os.path.join(C50, "gate", "pass_turnstile.goethe"))
        place(c, os.path.join(C50, "gate", "log.jsonl"))
        res = monitor(c, "pass_turnstile.goethe", "log.jsonl", "gate.world")
        self.assertEqual(res["exit"], 0)
        self.assertEqual([d["message"] for d in warnings(res, "log-impossible-row")],
                         ["로그 3번째 줄의 수신 사건 Empty(t1) 이(가) lifecycle #7 의 impossible 행에 닿아 상태와 횟수를 바꾸지 "
                          "않았습니다. 진술은 이 걸음이 일어나지 않는다고 적었습니다. 시각은 지난 것으로 봅니다"])


# ───────────────────────────── 오류 4: assumption-form 의 글 ─────────────────────────────

FORM = ("{id}: 가정의 형식을 해석하지 못했습니다: {text!r}. 가정은 '<사건>, <사건>: only after <사건>, at most <n> in total'(콜론 "
        "앞의 사건은 하나 이상, n 은 0 이상의 정수)이나 'opaque: <글>' 로 적습니다")
TIMER_FORM = ("{id}: 타이머의 형식을 해석하지 못했습니다: {text!r}. 타이머는 'timer <번호> : <사건>, <사건>: only after <사건>, at "
              "most <n> in total; if broken: <동작>'(콜론 앞의 사건은 하나 이상, n 은 0 이상의 정수)로 적습니다. opaque 는 가정에만 "
              "씁니다")
A1 = "PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total"
T1 = "PaymentTimeout: only after PaymentRequested, at most 1 in total"


class AssumptionFormTextTest(unittest.TestCase):
    """평가의 재현 넷(at most 가 없음, only after 뒤의 사건 둘, 음수, 소수)과 타이머. 종료 코드 2 는 그대로다."""

    VARIANTS = ("PaymentApproved, PaymentDeclined: only after PaymentRequested",
                "PaymentApproved, PaymentDeclined: only after PaymentRequested, Submit, at most 1 in total",
                "PaymentApproved, PaymentDeclined: only after PaymentRequested, at most -1 in total",
                "PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1.5 in total")

    def test_assumptions(self):
        for text in self.VARIANTS:
            with self.subTest(text=text):
                c = Copy(self, ORDER).edit("place_order.goethe", "A1  " + A1, "A1  " + text)
                res = check(c, "place_order.goethe", "small.world")
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["message"], d["location"]["line"]) for d in errors(res)],
                                 [("assumption-form", FORM.format(id="A1", text=text), 5)])

    def test_a_timer(self):
        text = "PaymentTimeout: only after PaymentRequested"
        c = Copy(self, ORDER).edit("place_order.goethe", T1, text)
        res = check(c, "place_order.goethe", "small.world")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([(d["code"], d["message"]) for d in errors(res)],
                         [("assumption-form", TIMER_FORM.format(id="T1", text=text))])

    def test_an_opaque_timer(self):
        """타이머의 opaque 도 같은 꼴의 글이다(언어 안내서 8장의 상자와 같은 앞부분)."""
        c = Copy(self, ORDER).edit("place_order.goethe", T1, "opaque: the clock ticks")
        res = check(c, "place_order.goethe", "small.world")
        self.assertEqual([d["message"] for d in errors(res)],
                         [TIMER_FORM.format(id="T1", text="opaque: the clock ticks")])


# ───────────────────────────── 11-1의 답 (가): 가정과 타이머의 사건 ─────────────────────────────

RECEIVED = "Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout"
BOTH = RECEIVED + (", StockReserved, StockReleased, PaymentRequested, OrderRejected, OrderConfirmed, RefundRequested, "
                   "AssumptionAlert")
PLAN_RECEIVED = "Pause, Resume, Renew, Quit"
EMPTY_OF = ("{what} {id} 의 콜론 앞의 쉼표 앞이나 뒤에 사건이 없습니다. 콜론 앞에는 observes 의 received 의 사건을 쓰거나, "
            "여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")
EMPTY = EMPTY_OF.format(what="가정", id="A1")


def unknown(what, sid, event, received=RECEIVED):
    return (f"{what} {sid} 의 콜론 앞에 적은 {event} 은(는) observes 의 received 에 없는 사건입니다. 콜론 앞에는 이 기능이 받는 "
            f"사건({received}) 가운데 제약할 것을 씁니다")


def after(event, what="가정", sid="A1"):
    return (f"{what} {sid} 의 only after 뒤에 적은 {event} 은(는) observes 의 received 에도 emitted 에도 없는 사건입니다. only after "
            f"뒤에는 이 기능이 받거나 내보내는 사건({BOTH}) 가운데 하나를 씁니다")


class AssumptionEventTest(unittest.TestCase):
    """고정 자료는 prototype/ 의 주문(place_order)과 구독 일시정지(예제 56)의 A1, T1 을 바꾼 것이다. 고치기 전에는 주문의 여섯이
    종료 코드 1(impossible 의 도달, 공허함, 기한 L1 의 오류, only after 뒤의 오타는 예시 E2 의 어긋남도), 타이머의 빈 항목과 구독의 셋이 종료 코드 0 이었다."""

    ORDER_CASES = {
        "unknown_event.goethe": ("assumes", "A1", 5, unknown("가정", "A1", "PaymentDecline")),
        "emitted_event.goethe": ("assumes", "A1", 5, unknown("가정", "A1", "OrderConfirmed")),
        "unknown_after.goethe": ("assumes", "A1", 5, after("PaymentRequestd")),
        "blank_item.goethe": ("assumes", "A1", 5, EMPTY),
        "timer_unknown.goethe": ("observes", "T1", 16, unknown("타이머", "T1", "PaymentTimout")),
        "timer_after.goethe": ("observes", "T1", 16, after("PaymentRequestd", "타이머", "T1")),     # 독립 검토가 더함
        "timer_blank.goethe": ("observes", "T1", 16, EMPTY_OF.format(what="타이머", id="T1")),
    }
    PLAN_CASES = {
        "plan_unknown.goethe": unknown("가정", "A1", "Goo", PLAN_RECEIVED),
        "plan_emitted.goethe": unknown("가정", "A1", "Halted", PLAN_RECEIVED),
        "plan_blank.goethe": EMPTY,
    }

    def plan(self):
        return example(self, "plan", ("plan.goethe", "plan.world", "pause_subscription.goethe"))

    def test_the_order(self):
        for name, (section, sid, line, message) in self.ORDER_CASES.items():
            with self.subTest(fixture=name):
                c = place(Copy(self, ORDER), os.path.join(C55, "events", name), "place_order.goethe")
                res = check(c, "place_order.goethe", "small.world")
                self.assertEqual(res["exit"], 2)
                got = [(d["code"], d["kind"], d["location"]["section"], d["location"]["statement"], d["location"]["line"],
                        d["message"]) for d in errors(res)]
                self.assertEqual(got, [("assumption-event", "syntax", section, sid, line, message)])

    def test_the_plan(self):
        for name, message in self.PLAN_CASES.items():
            with self.subTest(fixture=name):
                c = place(self.plan(), os.path.join(C55, "events", name), "pause_subscription.goethe")
                res = check(c, "pause_subscription.goethe", "plan.world")
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["message"]) for d in errors(res)], [("assumption-event", message)])

    def test_every_command_reads_it(self):
        """읽을 때의 오류라 check 밖의 명령도 같은 오류로 멈춘다."""
        c = place(self.plan(), os.path.join(C55, "events", "plan_unknown.goethe"), "pause_subscription.goethe")
        c.write("log.jsonl", "")
        feature, world = c.path("pause_subscription.goethe"), c.path("plan.world")
        for argv in (["questions", feature, "--world", world], ["monitor", feature, c.path("log.jsonl"), "--world", world],
                     ["diff", feature, feature, "--world", world],
                     ["test", feature, "--impl", c.path("none.py"), "--world", world]):   # 구현을 보기 전에 멈춘다
            with self.subTest(command=argv[0]):
                res = cli.run(argv)
                self.assertEqual((res["exit"], codes(res)), (2, ["assumption-event"]))

    def test_each_name_once_and_both_sides(self):
        """같은 모르는 이름은 한 번, 콜론 앞과 only after 뒤가 함께 틀리면 둘 다 알린다."""
        c = self.plan().edit("pause_subscription.goethe", "A1  Resume: only after Pause,", "A1  Goo, Resume, Goo: only after Paus,")
        res = check(c, "pause_subscription.goethe", "plan.world")
        self.assertEqual(codes(res), ["assumption-event", "assumption-event"])
        self.assertEqual([d["params"]["event"] for d in errors(res)], ["Goo", "Paus"])

    def test_what_is_kept(self):
        """only after 뒤의 내보내는 사건, 겹친 이름(예전처럼 받음), opaque 가정은 이 오류가 아니다."""
        for text in ("Resume: only after Halted", "Resume, Resume: only after Pause"):
            with self.subTest(text=text):
                c = self.plan().edit("pause_subscription.goethe", "A1  Resume: only after Pause", "A1  " + text)
                res = check(c, "pause_subscription.goethe", "plan.world")
                self.assertNotEqual(res["exit"], 2, res["diagnostics"])
                self.assertNotIn("assumption-event", codes(res))
        res = check(Copy(self, ORDER), "place_order.goethe", "small.world")   # A2 는 opaque
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_without_observes(self):
        """observes 절이 없으면 모르는 이름은 보지 않는다. 닫힘 검사가 그 절이 없다고 알리는 것이 먼저다(독립 검토가 찾음.
        table.check_rows 의 모르는 수신 사건과 같다. 결정 264의 6). 고치기 전과 같은 종료 코드 1이다."""
        c = self.plan()
        c.edit("pause_subscription.goethe", "observes\n  received : Pause, Resume, Renew, Quit\n"
               "  emitted  : Halted, PauseDenied, Resumed, Charged, Skipped, Closed, Stray\n"
               "  state    : Subscription.state, Subscription.pauses_left\n\n", "")
        c.edit("pause_subscription.goethe", "  E1  trace: Pause(s1),", "  none\n  X1  trace: Pause(s1),")
        text = read(c.path("pause_subscription.goethe"))
        c.write("pause_subscription.goethe", text[:text.index("  X1  trace:")])   # 예시도 받는 사건을 찾으므로 none
        res = check(c, "pause_subscription.goethe", "plan.world")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertNotIn("assumption-event", codes(res))
        self.assertIn("절 'observes' 이(가) 없습니다", " ".join(d["message"] for d in errors(res)))

    def test_an_empty_item_without_observes(self):
        """observes 절이 없어도 콜론 앞의 빈 항목은 이 오류(꼴 empty)다. 답 (가)는 빈 항목을 observes 와 상관없이 오류로
        했다(두 번째 독립 검토가 찾음. 결정 264의 6)."""
        c = self.plan()
        c.edit("pause_subscription.goethe", "observes\n  received : Pause, Resume, Renew, Quit\n"
               "  emitted  : Halted, PauseDenied, Resumed, Charged, Skipped, Closed, Stray\n"
               "  state    : Subscription.state, Subscription.pauses_left\n\n", "")
        c.edit("pause_subscription.goethe", "A1  Resume: only after Pause", "A1  Resume, : only after Pause")
        res = check(c, "pause_subscription.goethe", "plan.world")
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertEqual([d["message"] for d in errors(res) if d["code"] == "assumption-event"], [EMPTY])

    def test_none_as_a_real_event(self):
        """received 는 거르지 않고(받는 사건은 어휘에 선언함, 결정 190), emitted 의 none 은 어느 행이나 if broken(타이머의
        것과 opaque 가정의 것)이 내보내면 사건 이름이다(닫힘 검사와 같음, 결정 264의 6). 모두 고치기 전처럼 통과한다(두 번째와
        세 번째 독립 검토가 찾음)."""
        quiet = ("lamp.goethe", "lamp.world", "toggle.goethe"), os.path.join(FIXTURES, "c43", "quiet")
        with self.subTest(side="received"):
            c = Copy(self, *quiet)
            c.edit("lamp.goethe", "event Press(lamp)", "event Press(lamp)\nevent none(lamp)")
            c.edit("toggle.goethe", "assumes\n  none", "assumes\n  A1  none: only after Press, at most 2 in total\n"
                   "      if broken: drop")
            c.edit("toggle.goethe", "  received : Press\n  emitted  : none\n", "  received : Press, none\n")
            c.edit("toggle.goethe", "  requires checked", "  | 3 | Off, On | none | ignored |\n  requires checked")
            res = check(c, "toggle.goethe", "lamp.world")
            self.assertEqual(res["exit"], 0, res["diagnostics"])
        with self.subTest(side="emitted"):
            c = Copy(self, *quiet)
            c.edit("lamp.goethe", "event Press(lamp)", "event Press(lamp)\nevent Reset(lamp)")
            c.edit("toggle.goethe", "assumes\n  none", "assumes\n  A1  Reset: only after none, at most 3 in total\n"
                   "      if broken: drop")
            c.edit("toggle.goethe", "  received : Press\n", "  received : Press, Reset\n")
            c.edit("toggle.goethe", "| 1 | Off | Press | any  | On   | nothing | nothing |",
                   "| 1 | Off | Press | any  | On   | nothing | none()  |")
            c.edit("toggle.goethe", "  requires checked", "  | 3 | Off, On | Reset | ignored |\n  requires checked")
            res = check(c, "toggle.goethe", "lamp.world")
            self.assertEqual(res["exit"], 0, res["diagnostics"])

        for side, broken in (("timer", "  timer T1 : Reset: only after none, at most 2 in total; if broken: emit none\n"),
                             ("opaque", None)):
            with self.subTest(side=side):
                c = Copy(self, *quiet)
                c.edit("lamp.goethe", "event Press(lamp)", "event Press(lamp)\nevent Reset(lamp)")
                c.edit("toggle.goethe", "  received : Press\n", "  received : Press, Reset\n")
                if broken:
                    c.edit("toggle.goethe", "  emitted  : none\n", "  emitted  : none\n" + broken)
                    row = "  | 3 | Off, On | Reset | impossible since T1 |\n"
                else:
                    c.edit("toggle.goethe", "assumes\n  none", "assumes\n  A1  Reset: only after none, at most 2 in total\n"
                           "      if broken: drop\n  A2  opaque: the lamp is sane\n      if broken: emit none")
                    row = "  | 3 | Off, On | Reset | impossible since A1 |\n"
                c.edit("toggle.goethe", "  requires checked", row + "  requires checked")
                res = check(c, "toggle.goethe", "lamp.world")
                self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_none_is_not_an_event(self):
        """emitted 의 none 은 어느 행이나 if broken 도 내보내지 않으면 닫힘 검사처럼 사건 이름으로 보지 않는다(독립 검토가 찾음). 'only after
        none' 은 이 오류이고, 글의 사건 목록에 none 이 없다."""
        c = Copy(self, ("lamp.goethe", "lamp.world", "toggle.goethe"), os.path.join(FIXTURES, "c43", "quiet"))
        c.edit("toggle.goethe", "assumes\n  none", "assumes\n  A1  Press: only after none, at most 2 in total\n"
               "      if broken: drop")
        res = check(c, "toggle.goethe", "lamp.world")
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertEqual([d["message"] for d in errors(res)],
                         ["가정 A1 의 only after 뒤에 적은 none 은(는) observes 의 received 에도 emitted 에도 없는 사건입니다. "
                          "only after 뒤에는 이 기능이 받거나 내보내는 사건(Press) 가운데 하나를 씁니다"])


# ───────────────────────────── 11-3의 답 (가): state 줄의 none ─────────────────────────────

NONE = ("observes 의 state 에 적은 none 은(는) 줄 전체가 none 하나일 때만 씁니다. 바꾸는 필드가 없으면 줄 전체를 'state : none' "
        "으로 쓰고, 바꾸는 필드가 있으면 none 을 빼고 '<엔티티>.<필드>' 만 씁니다")


class StateNoneTest(unittest.TestCase):
    """counter 의 `state : Counter.state, Counter.value` 를 바꾼 셋. 고치기 전에는 모두 말없이 통과했다(종료 코드 0)."""

    def counter(self, name):
        c = example(self, "counter", ("counter.goethe", "counter.world"))
        return place(c, os.path.join(C55, "state", name), "count_up_down.goethe")

    def test_mixed_lines(self):
        for name in ("none_first.goethe", "none_last.goethe", "none_twice.goethe"):
            with self.subTest(fixture=name):
                res = check(self.counter(name), "count_up_down.goethe", "counter.world")
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["location"]["section"], d["location"]["line"], d["message"])
                                  for d in errors(res)], [("state-undeclared", "observes", 10, NONE)])

    def test_the_whole_line_is_kept(self):
        c = example(self, "counter", ("counter.goethe", "counter.world"))
        place(c, os.path.join(C52, "observes", "state_none.goethe"), "count_up_down.goethe")
        self.assertEqual(check(c, "count_up_down.goethe", "counter.world")["exit"], 0)


# ───────────────────────────── PR #191의 남은 질문 4의 답: 닿지 않은 넘긴 행 ─────────────────────────────

class HandedUnreachedTest(unittest.TestCase):
    """KitchenFlow 의 5행(OnTheWay 의 Arrive 를 RiderFlow 로 넘김)에는 탐색이 하나도 닿지 않는다. 결정 254의 주의를 같은 글과
    audit 의 자리로 낸다. 판정과 종료 코드는 그대로다."""

    def kitchen(self):
        return Copy(self, ("delivery.goethe", "delivery.world", "kitchen_flow.goethe"), os.path.join(C52, "delivery"))

    def test_check_warns(self):
        c = self.kitchen()
        res = check(c, "kitchen_flow.goethe", "delivery.world")
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        got = warnings(res, "unreached-cells")
        self.assertEqual([d["location"]["row"] for d in got], ["5", "7", "8", "9", "11"])
        self.assertEqual(got[0]["message"], "lifecycle #5: 이 행이 묶는 칸 가운데 상태 OnTheWay 에서 사건 Arrive 에는 탐색이 닿지 "
                                            "않았습니다. 그 칸의 동작은 확인하지 않았습니다")

    def test_a_reached_handed_row_says_nothing(self):
        """4행(Ready 의 Pickup 을 넘김)은 닿으므로 주의가 없다. impossible 행(6, 10)도 그대로 보지 않는다."""
        res = check(self.kitchen(), "kitchen_flow.goethe", "delivery.world")
        rows = [d["location"]["row"] for d in warnings(res, "unreached-cells")]
        for r in ("4", "6", "10"):
            self.assertNotIn(r, rows)

    def test_audit_lists_it(self):
        c = self.kitchen()
        with mock.patch.dict(os.environ):
            os.environ.pop("GOETHE_NO_LEDGER", None)
            self.assertEqual(check(c, "kitchen_flow.goethe", "delivery.world")["exit"], 0)
            res = cli.run(["audit", c.path("kitchen_flow.goethe"), "--world", c.path("delivery.world")])
        self.assertEqual(res["reliance"]["unreached_cells"][0], {"row": "5", "cells": [{"state": "OnTheWay",
                                                                                          "event": "Arrive"}]})

    def test_an_earlier_fixture_row(self):
        """예전부터 있던 시험 자료 guard_overlap 의 넘긴 8행(Paid 의 Cancel 을 handled by 로 넘김)도 같다(적합성 사례
        c01-guard-overlap)."""
        c = Copy(self, ("guard_overlap.goethe",), FIXTURES)
        for name in ("commerce.goethe", "small.world"):
            place(c, os.path.join(conformance.PROTOTYPE, name))
        res = check(c, "guard_overlap.goethe", "small.world")
        self.assertIn("8", [d["location"]["row"] for d in warnings(res, "unreached-cells")])


# ───────────────────────────── 11-2의 답 (다): 안내서 ─────────────────────────────

class GuideTest(unittest.TestCase):
    def test_the_ai_guide(self):
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        for piece in ("가정의 고정된 꼴은 `only after`와 `at most`를 늘 함께 적는다(결정 265)",
                      "`only after Y`는 그 인스턴스에 `Y`가 한 번이라도 있은 뒤라는 뜻이고",
                      "순서만 뜻할 때는 `at most` 뒤에 이 기능에서 참인 횟수의 위쪽 끝을 적고",
                      "횟수만 뜻할 때는 `only after` 뒤에 이 기능에서 그 사건보다 늘 먼저 오는 사건을 적는다",
                      "(`assumption-event`, 결정 264)", "(`none`을 다른 이름과 섞으면 `state-undeclared`, 결정 266)"):
            self.assertIn(piece, ai)
        # C-55는 줄을 더하지 않고 그 자리의 줄에 이어 적었다(386줄). C-56이 5절에 count of 의 셈과 단위의 항목 둘(25줄)을
        # 더해 411줄이었다(평가 반복 12바퀴의 오류 1, 3). C-58이 4절에 함수 파일과 결정표 파일의 꼴과 규칙(36줄)을 더하고
        # 10절의 그 설명을 4절을 가리키는 짧은 글로 줄여 447줄이었다(평가 반복 14바퀴의 오류 3). C-54 바가 3절의 본보기에서 policy 절
        # 세 줄을 지워 444줄이었고, C-67이 8절에 쓰지 않는 어휘의 참고 한 줄을 더해 445줄이었다. C-72가
        # 검사기가 since 를 읽는 자리의 한 줄을 더해 446줄이었고(결정 397), C-75가 8절의 unknown-instance 를 예시와 로그의 행에서
        # 떼어 447줄이었다(결정 415). C-80이 8절의 금지된 수리에 state 줄에서 필드를 빼는 것을 더해 448줄이었고(결정 433),
        # C-83이 8절에 시험할 것이 없는 test 의 한 줄을(결정 444), C-87이 test 에서 성립하지 않은 문장의 한 줄을(결정 454) 더해 450줄이다
        self.assertEqual(len(ai.splitlines()), 450)

    def test_the_language_guide(self):
        ch9 = read(os.path.join(DOCS, "language", "09-assumptions.md"))
        for piece in ("`only after PickupNotice`는 그 꾸러미에 `PickupNotice`가 한 번이라도 있은 뒤라는 뜻입니다",
                      "꼴은 `only after`와 `at most`를 늘 함께 적습니다(결정 265)",
                      "그 밖의 이름과 콜론 앞의 빈 항목(`Collect, :`)은 읽지 못합니다(종료 코드 2, 결정 264)"):
            self.assertIn(piece, ch9)
        self.assertIn("다른 이름과 섞으면(`state : none, Counter.value`) 읽지 못합니다",
                      read(os.path.join(DOCS, "language", "05-lifecycle.md")))


# ───────────────────────────── 결정 268: 예제 넷 ─────────────────────────────

FOUR = {"paystation": ("pay_parking", 52, 24, 192), "retry": ("retry_job", 54, 39, 156),
        "fxboard": ("show_rate", 55, 22, 154), "plan": ("pause_subscription", 56, 212, 736)}
NOTES = {   # 읽을 때의 lint 주의(횟수끼리 견줌, C-48)와 탐색의 포화의 주의
    "paystation": ["I3: 사건 횟수는 3 에서 멈추므로(포화) 횟수 GateOpened, Settled"],
    "retry": ["사건 GaveUp 의 횟수가 상한 3 에 이른 뒤에도"],
    "fxboard": ["I1: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Unchanged, SetRate", "사건 SetRate 의 횟수가 상한 3 에",
                "사건 Unchanged 의 횟수가 상한 3 에"],
    "plan": ["I2: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Resumed, Halted", "사건 Charged 의 횟수가 상한 3 에",
             "사건 Pause 의 횟수가 상한 3 에", "사건 PauseDenied 의 횟수가 상한 3 에"],
}


class FourExamplesTest(unittest.TestCase):
    def test_they_have_cases(self):
        for d in FOUR:
            with self.subTest(folder=d):
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c55-example-{d}")))

    def test_they_pass_as_written(self):
        for d, (f, _, states, edges) in FOUR.items():
            with self.subTest(folder=d):
                c = example(self, d, (d + ".goethe", f + ".goethe", d + ".world"))
                code, out, err = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)
                notes = [ln for ln in (out + err).splitlines() if "주의" in ln]
                self.assertEqual(len(notes), len(NOTES[d]), notes)
                for note, piece in zip(notes, NOTES[d]):
                    self.assertIn(piece, note)

    def test_the_numbers_the_owner_confirmed(self):
        """소유자가 2026-12-18에 원고 그대로 확인한 수 타입의 한계와 범위의 값."""
        def text(d, n):
            return read(os.path.join(EXAMPLES, d, n))
        paystation = text("paystation", "paystation.goethe")
        self.assertIn("type Won  is integer KRW, between 0 and 2500 inclusive, step 500", paystation)
        self.assertIn("type Coin is integer KRW, one of 500, 1000", paystation)
        self.assertEqual(text("paystation", "paystation.world"),
                         "world small\n  values Coin: all\n  ticket t1: fee 2000, inserted 0\n  ticket t2: fee 1000, inserted 0\n")
        self.assertIn("type Tries is integer attempts, between 0 and 3 inclusive", text("retry", "retry.goethe"))
        self.assertEqual(text("retry", "retry.world"), "world small\n  job j1: attempts 0\n")
        fx = text("fxboard", "fxboard.goethe")
        for piece in ("type Rate  is integer KRW, one of 1200, 1300, 1400",
                      "type Won   is integer KRW, between 0 and 13000 inclusive, step 1000",
                      "type Cents is integer cents, between 0 and 1100 inclusive"):
            self.assertIn(piece, fx)
        self.assertEqual(text("fxboard", "fxboard.world"),
                         "world small\n  values Won: 0, 1000, 7000, 13000\n  values Rate: all\n  board b1: rate 1300\n")
        self.assertIn("type Pauses is integer times, between 0 and 2 inclusive", text("plan", "plan.goethe"))
        self.assertEqual(text("plan", "plan.world"), "world small\n  subscription s1: pauses_left 2\n")

    def test_the_first_assumption_is_explained(self):
        """예제 56은 새 꼴 예시 가운데 처음으로 assumes 를 쓴다. at most 2 가 이 기능에서 참인 수이고 only after Pause 가 멈춤이
        한 번이라도 있은 뒤라는 것을 어휘의 머리 주석과 README 에 적는다(지시)."""
        head = read(os.path.join(EXAMPLES, "plan", "plan.goethe")).splitlines()[2:4]
        self.assertTrue(all(ln.startswith("-- ") for ln in head), head)
        joined = " ".join(ln[3:] for ln in head)
        self.assertIn("A1 의 at most 2 는 지어낸 수가 아니라 참인 수다(멈춤은 두 번까지, 재개는 멈춘 구독에만 옴)", joined)
        self.assertIn("only after Pause 는 멈춤이 한 번이라도 있은 뒤라는 뜻", joined)
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("`at most 2 in total`은 꼴을 채우려고 적은 수가 아니라 이 기능에서 참인 수다", readme)
        self.assertIn("2는 재개를 멈춘 구독에만 보낸다는 이 가정 아래 참인 수다", readme)
        self.assertIn("`only after Pause`는 재개마다 그 앞에 짝이 되는 멈춤이 있다는 뜻이 아니라 멈춤이 한 번이라도 있은 뒤라는 "
                      "뜻이다", readme)
        self.assertIn("A1  Resume: only after Pause, at most 2 in total",
                      read(os.path.join(EXAMPLES, "plan", "pause_subscription.goethe")))

    def test_the_readme(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("기능 서른일곱이다. 서른일곱 모두", readme)   # C-56이 셋을 더함(예전에는 서른넷)
        self.assertIn("평가 반복 11바퀴의 예제 53과 57은 `next` 칸의 `same`이 없어 넣지 않았다", readme)
        for d, (f, n, states, edges) in FOUR.items():
            with self.subTest(folder=d):
                self.assertIn(f"| `{d}/` |", readme)
                self.assertIn(f"(예제 {n})", readme)
                self.assertIn(f"`c55-example-{d}`", readme)


# ───────────────────────────── 기록 ─────────────────────────────

class DecisionTest(unittest.TestCase):
    """결정 264~268 은 소유자가 직접 정했다(2026-12-18)."""

    def test_the_decisions(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in (264, 265, 266, 267, 268):
            with self.subTest(n=n):
                self.assertIn(f'<a id="d{n}"></a>', text)
                self.assertIn(f"| [{n}](#d{n}) |", text)
                body = text.split(f'<a id="d{n}"></a>', 1)[1].split("<a id=", 1)[0]
                self.assertIn("누가: 사용자가 직접 정했다", body)
                self.assertIn("2026-12-18", body)
        self.assertIn("3단계의 타이머 꼴(제안 문서 17.4)을 만들 때 다시 본다", text)

    def test_the_review_record(self):
        text = read(os.path.join(DOCS, "reviews", "2026-12-18-review-loop-11.md"))
        self.assertIn("C-55", text)
        for n in (264, 265, 266, 267, 268):
            self.assertIn(f"결정 {n}", text)


if __name__ == "__main__":
    unittest.main()
