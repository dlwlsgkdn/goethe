# -*- coding: utf-8 -*-
"""평가 반복 10바퀴의 반영(C-52): 오류 일곱의 고침, 소유자의 답 셋(10-1, 10-2, PR #189의 남은 질문 5), 예제 넷.

  cd goethe-lang
  python3 -m unittest tests.test_c52_review_fixes

(가) 오류 1: 범위를 읽을 때 목록 항목의 이름(묶음의 줄 `A x 2` 따위)을 늘 Stock 에서 찾던 것을, 정의와 효과가 실제로 찾는
     엔티티(`<엔티티> of <경로>`)에서 본다. check, test, questions, diff 가 같은 길이다.
     오류 2: monitor 가 handled by 로 넘긴 칸의 받는 사건도 가정의 판정(at most N in total, only after)에 센다. 넘긴 칸이
     상태를 그대로 두는 것(결정 188의 3)과 식의 count of 는 그대로다.
     오류 3: drop 없는 가정이 깨진 사건이 impossible 행, handled by 칸, 행이 없는 칸에 닿아도 if broken 의 사건을 기대에 넣는다.
     오류 4: 포화된 횟수를 읽은 '값이 정해지지 않음'에 포화의 알림과 행 번호를 붙인다(판정은 그대로).
     오류 5: Python 클래스의 구현의 답을 어댑터와 같은 읽기(adapter.Channel)로 받는다. 구현이 fork 한 자식이 관을 쥐어도 곧
     끝남을 알아챈다.
     오류 6: audit 가 test 를 다시 돌리다 시간 제한에 걸리면 그 test 가 띄운 구현까지 끝낸다.
     오류 7: 같은 모르는 사건을 행마다 한 번만 알리고, on 칸의 사건 이름이 observes 에 없으면 그것을 먼저 알린다.
(나) 10-1의 답 (나), 결정 254: 행이 묶는 칸 가운데 탐색이 닿지 않은 칸을 check 가 주의로 알리고 audit 가 적는다.
     10-2의 답 (다), 결정 255: 안내서의 문장. PR #189의 남은 질문 5의 답, 결정 256: observes 의 빈 항목은 읽을 때의 오류다.
(다) 결정 257: 예제 넷(마이너스 통장 47, 이중 결재 48, 묶음 출고 49, 알람 미루기 50).

출력째로 지키는 것은 적합성 사례 c52-* 이다.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import types
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, codes, read
from tests.test_c48_review_fixes import plain
from tests.test_c50_review_fixes import kill_marked, left, marked, reaped

from goethe_lang import adapter, evidence  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C50 = os.path.join(FIXTURES, "c50")
C52 = os.path.join(FIXTURES, "c52")
DELIVERY = os.path.join(C52, "delivery")


def example(test, folder, names):
    return Copy(test, names, os.path.join(EXAMPLES, folder))


def put(c, fixture, *names, rename=None):
    """tests/fixtures/c52/<fixture>/<name> 을 사본 c 에 둔다. rename 을 주면 첫 파일을 그 이름으로 둔다."""
    for i, name in enumerate(names):
        shutil.copy(os.path.join(C52, fixture, name), c.path(rename if (rename and i == 0) else name))
    return c


def delivery(test, feature="delivery", *more):
    """KitchenFlow 고정 자료(어휘와 범위는 delivery/)의 사본. feature 폴더의 kitchen_flow.goethe 와 more 를 함께 둔다."""
    c = Copy(test, ("delivery.goethe", "delivery.world", "kitchen_flow.goethe"), DELIVERY)
    return put(c, feature, "kitchen_flow.goethe", *more)


def log_lines(rows):
    """(방향, 사건) 들로 2판 로그의 줄들. 인자는 모두 order o1, seq 와 t 는 0부터 하나씩."""
    return "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": d, "event": e, "args": {"order": "o1"}}) + "\n"
                   for i, (d, e) in enumerate(rows))


def monitor(c, log, feature="kitchen_flow.goethe", world="delivery.world"):
    return cli.run(["monitor", c.path(feature), c.path(log), "--world", c.path(world)])


def findings(res):
    return [(d["code"], d["message"]) for d in res["diagnostics"] if d["severity"] == "error"]


def warnings(res, code=None):
    return [d for d in res["diagnostics"] if d["severity"] == "warning" and (code is None or d["code"] == code)]


BROKEN = "t={}s Pickup(o1): 가정 A1 이(가) 깨진 것이 관측되었습니다"


# ───────────────────────────── 오류 1: 목록 항목의 이름을 찾는 엔티티 ─────────────────────────────

class ItemLookupTest(unittest.TestCase):
    """묶음 출고(예제 49)의 범위는 줄의 이름을 Shelf 에서 찾는다(`shelf of line.sku`). 예전에는 늘 Stock 에서 찾아 '범위에 없는
    재고 A' 로 거절했다."""

    NAMES = ("depot.goethe", "pick_batch.goethe", "depot.world")
    MISSING = "범위 small 의 Batch b2 이(가) 범위에 없는 Shelf C 을(를) 가리킵니다"

    def missing(self):
        c = example(self, "depot", self.NAMES)
        return put(c, "depot", "missing.world")

    def test_the_example_passes(self):
        c = example(self, "depot", self.NAMES)
        res = cli.run(["check", c.path("pick_batch.goethe"), "--world", c.path("depot.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertNotIn("unknown-stock", [d["code"] for d in res["diagnostics"]])

    def test_a_missing_item_names_the_entity_looked_up(self):
        c = self.missing()
        feature, world = c.path("pick_batch.goethe"), c.path("missing.world")
        for argv in (["check", feature, "--world", world], ["questions", feature, "--world", world],
                     ["test", feature, "--world", world, "--impl", c.path("none.py")],
                     ["diff", feature, feature, "--world", world]):
            with self.subTest(command=argv[0]):
                res = cli.run(argv)
                self.assertEqual(res["exit"], 2, res["diagnostics"])
                got = [(d["code"], d["message"], d["location"]["line"]) for d in res["diagnostics"]
                       if d["severity"] == "error"]
                self.assertIn(("unknown-stock", self.MISSING, 5), got)

    def test_the_order_and_stock_text_is_kept(self):
        """주문 접수의 Order 와 Stock 은 예전 글 그대로다(c03-json-unknown-stock 의 입력을 검사기로 돌림. C-52의 독립
        검토가 기대 출력만 읽던 것을 바로잡음)."""
        c = Copy(self, ("commerce.goethe", "place_order.goethe"))
        shutil.copy(os.path.join(FIXTURES, "c03_unknown_stock.world"), c.path("c03_unknown_stock.world"))
        res = cli.run(["check", c.path("place_order.goethe"), "--world", c.path("c03_unknown_stock.world")])
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertIn(("unknown-stock", "범위 small 의 주문 o2 이(가) 범위에 없는 재고 Z 을(를) 가리킵니다"),
                      findings(res))

    def test_a_define_the_feature_never_calls(self):
        """기능이 부르지 않는 정의의 조회(`supplier of line.sku`)는 평가되지 않으므로 범위의 검사가 보지 않는다. 고친
        뒤의 첫 판은 어휘의 모든 정의를 보아 공급자가 없는 맞는 범위를 거절했다(C-52의 독립 검토. 3dd7c59 는 통과)."""
        names = ("pantry.goethe", "pick_table.goethe", "pantry.world")
        c = put(Copy(self), "lookup_unused", *names)
        res = cli.run(["check", c.path("pick_table.goethe"), "--world", c.path("pantry.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertNotIn("unknown-stock", codes(res))

    def test_a_parameter_is_read_by_its_type(self):
        """정의의 매개변수 `s: Shelf` 의 `s.sku` 는 묶음의 줄이 찾는 것이 아니다. 고친 뒤의 첫 판은 변수의 이름만 보아
        매개변수의 이름이 shelf 가 아니면 줄의 이름을 Supplier 에서 찾았다(C-52의 독립 검토)."""
        names = ("depot.goethe", "pick_batch.goethe", "depot.world")
        c = put(Copy(self), "lookup_param", *names)
        res = cli.run(["check", c.path("pick_batch.goethe"), "--world", c.path("depot.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertNotIn("unknown-stock", codes(res))
        # 줄이 찾는 선반(`shelf of line.sku`)은 그대로 본다
        c.edit("depot.world", "  batch b2: A x 2\n", "  batch b2: C x 2\n")
        res = cli.run(["check", c.path("pick_batch.goethe"), "--world", c.path("depot.world")])
        self.assertEqual(res["exit"], 2, res["diagnostics"])
        self.assertEqual(findings(res), [("unknown-stock", self.MISSING)])


# ───────────────────────────── 오류 2와 3: 가정의 판정과 if broken 의 사건 ─────────────────────────────

class HandedCountTest(unittest.TestCase):
    """오류 2: 넘긴 칸(Ready 의 Pickup, handled by RiderFlow)의 둘째 Pickup 이 'at most 1 in total' 을 깬다."""

    def test_the_double_pickup(self):
        c = delivery(self, "delivery", "double_pickup.jsonl")
        res = monitor(c, "double_pickup.jsonl")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(findings(res), [("assumption-broken", BROKEN.format(5)),
                                         ("missing-output", "t=5s Pickup(o1): 진술이 요구한 출력이 없습니다: "
                                          "AssumptionAlert(o1)")])
        self.assertFalse(res["evidence"], "깨진 로그로 monitored 증거를 적지 않는다")

    def test_with_the_alert_only_the_assumption_is_found(self):
        c = delivery(self, "delivery", "double_pickup_alert.jsonl")
        res = monitor(c, "double_pickup_alert.jsonl")
        self.assertEqual(findings(res), [("assumption-broken", BROKEN.format(5))])

    def test_one_pickup_is_kept(self):
        """넘긴 칸의 사건 하나는 가정 안이다. 넘긴 칸은 상태를 그대로 두므로(결정 188의 3) 그 뒤의 Cancel 은 Ready 의
        무시하는 행(7행)이다."""
        c = delivery(self)
        c.write("one.jsonl", log_lines([("in", "Accept"), ("out", "Accepted"), ("in", "Finish"), ("out", "FoodReady"),
                                        ("in", "Pickup"), ("in", "Cancel")]))
        res = monitor(c, "one.jsonl")
        self.assertEqual((res["exit"], findings(res)), (0, []))

    def test_a_handed_event_counts_for_only_after(self):
        """넘긴 칸의 사건은 'only after' 의 앞 사건으로도 센다. after/ 는 A2(Arrive: only after Pickup)를 더한 판이다.
        Pickup 을 넘긴 뒤의 Arrive 는 A2 를 깨지 않고 Ready 의 무시하는 행(11행)에 닿는다. 예전에는 Pickup 을 세지 않아
        '가정 A2 이(가) 깨진 것' 으로 냈다(종료 코드 1에서 0이 됨. C-52의 독립 검토). check 의 탐색은 그대로라 넘긴 칸 뒤의
        Arrive 를 따라가지 않아 11행이 공허함으로 남는다."""
        c = delivery(self, "after", "arrive.jsonl")
        res = monitor(c, "arrive.jsonl")
        self.assertEqual((res["exit"], findings(res)), (0, []))
        res = cli.run(["check", c.path("kitchen_flow.goethe"), "--world", c.path("delivery.world")])
        self.assertEqual(findings(res), [("vacuous", "공허함: 이 행에 도달하는 시나리오가 없습니다")])

    def test_check_is_unchanged(self):
        """check 의 탐색은 넘긴 칸의 사건을 세지 않는다(그 칸 뒤를 따라가지 않음). 지시의 수 그대로다."""
        c = delivery(self)
        code, out, _ = plain(c.dir, "check", "kitchen_flow.goethe", "--world", "delivery.world")
        self.assertEqual(code, 0, out)
        self.assertIn("  도달 가능한 상태 4개, 전이 17개를 모두 확인했습니다\n", out)


class IfBrokenEmitTest(unittest.TestCase):
    """오류 3: A1 이 `if broken: emit AssumptionAlert`(drop 없음)이면 깨진 사건이 어느 칸에 닿든 경보를 기대한다. 예전에는
    표의 결과가 전이나 ignored 가 아니면 모아 둔 경보를 버려 '진술에 없는 출력' 이 함께 났다."""

    def test_an_impossible_row(self):
        c = delivery(self, "alert", "pickup_alert.jsonl")
        res = monitor(c, "pickup_alert.jsonl")
        self.assertEqual((res["exit"], findings(res)), (1, [("assumption-broken", BROKEN.format(0))]))
        self.assertEqual([w["code"] for w in warnings(res)], ["log-impossible-row"])

    def test_a_handed_cell(self):
        c = delivery(self, "alert", "double_pickup_alert.jsonl")
        res = monitor(c, "double_pickup_alert.jsonl")
        self.assertEqual((res["exit"], findings(res)), (1, [("assumption-broken", BROKEN.format(5))]))

    def test_a_cell_without_a_row(self):
        c = delivery(self, "norow", "cancelled_alert.jsonl")
        res = monitor(c, "cancelled_alert.jsonl")
        self.assertEqual((res["exit"], findings(res)), (1, [("assumption-broken", BROKEN.format(2))]))

    def test_check_still_passes_with_the_drop_less_assumption(self):
        """drop 없는 가정을 근거로 든 impossible 행을 check 가 알릴지는 고르지 않았다(지시). 예전처럼 통과한다."""
        c = delivery(self, "alert")
        res = cli.run(["check", c.path("kitchen_flow.goethe"), "--world", c.path("delivery.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])


# ───────────────────────────── 오류 4: 포화된 판정의 '값이 정해지지 않음' ─────────────────────────────

class SaturatedNegativeTest(unittest.TestCase):
    NAMES = ("counter.goethe", "counter.world", "count_up_down.goethe")

    def test_the_evaluation_repro(self):
        c = put(example(self, "counter", self.NAMES), "negative", "count_up_down.goethe")
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        self.assertEqual(res["exit"], 1)
        d = [d for d in res["diagnostics"] if d["code"] == "negative-reached"]
        self.assertEqual(len(d), 1)
        self.assertEqual(d[0]["message"], "값이 정해지지 않음: Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 "
                         "밖입니다. 포화된 횟수 Incremented(c1) 을(를) 읽은 판정이라 실제 횟수로는 값이 정해질 수 있습니다")
        self.assertEqual((d[0]["who"], d[0]["location"]["row"], d[0]["location"]["line"]), ("lifecycle #1", "1", 14))

    def test_a_real_one_gets_its_row_too(self):
        """포화가 아닌 경우에도 그 걸음의 행 번호를 적고, 글은 예전 그대로다."""
        c = example(self, "counter", self.NAMES)
        c.edit("count_up_down.goethe", "| counter.value less than 5       |", "| counter.value less than 6       |")
        c.edit("count_up_down.goethe", "| not (counter.value less than 5) |", "| not (counter.value less than 6) |")
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        d = [d for d in res["diagnostics"] if d["code"] == "negative-reached"]
        self.assertEqual(len(d), 1, res["diagnostics"])
        self.assertEqual(d[0]["message"], "값이 정해지지 않음: Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다")
        self.assertEqual((d[0]["who"], d[0]["location"]["row"]), ("lifecycle #1", "1"))

    def test_an_undefined_guard_gets_its_row(self):
        """행 1의 조건이 부르는 정의 after_one 의 값이 한계 밖이면 그 행을 적는다. 고친 뒤의 첫 판은 조건을 평가하다 값이
        정해지지 않은 걸음에 행을 적지 못해 '[lifecycle]' 이었다(C-52의 독립 검토)."""
        c = put(example(self, "counter", ("counter.world",)), "negative_guard", "counter.goethe", "count_up_down.goethe")
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        d = [d for d in res["diagnostics"] if d["code"] == "negative-reached"]
        self.assertEqual(len(d), 1, res["diagnostics"])
        self.assertEqual(d[0]["message"], "값이 정해지지 않음: 정의 after_one 의 값 6 이(가) Number 의 한계 0~5 밖입니다")
        self.assertEqual((d[0]["who"], d[0]["location"]["row"], d[0]["location"]["line"]), ("lifecycle #1", "1", 14))

    def test_a_real_one_behind_a_saturated_one(self):
        """같은 자리(Counter(c1).value 의 값 6)에서 포화된 횟수를 읽은 1행의 걸음이 먼저 나도, 포화와 상관없이 나는 5행
        (Bump)의 걸음을 찾아 그것을 알림 없이 낸다. 찾지 않으면 1행과 포화의 알림이 나서 실제로 나는 넘침을 '정해질 수
        있다' 고 읽게 된다(explore.other_wd. C-52의 독립 검토가 이 길의 시험이 없다고 찾음). negative_other/ 는 Bump 와
        그 두 행을 더한 판이다."""
        c = put(example(self, "counter", ("counter.world",)), "negative_other", "counter.goethe", "count_up_down.goethe")
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        d = [d for d in res["diagnostics"] if d["code"] == "negative-reached"]
        self.assertEqual(len(d), 1, res["diagnostics"])
        self.assertEqual(d[0]["message"], "값이 정해지지 않음: Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다")
        self.assertEqual((d[0]["who"], d[0]["location"]["row"], d[0]["location"]["line"]), ("lifecycle #5", "5", 18))
        self.assertEqual(d[0]["trace"], [["Increment", "c1"]] * 5 + [["Bump", "c1"]])

    def test_the_ai_guide_row(self):
        guide = read(os.path.join(DOCS, "guide-ai.md"))
        row = [ln for ln in guide.splitlines() if ln.startswith("| `… 의 한계 … 밖입니다`, `0 으로 나눕니다` |")]
        self.assertEqual(len(row), 1)
        self.assertIn("오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 표와 불변식을 고치지 말고 9절의 보고에 적는다.",
                      row[0])


# ───────────────────────────── 오류 5와 6: 구현의 프로세스 ─────────────────────────────

def killed(pid):
    """pid 가 끝났는가(없거나 좀비). /proc 을 읽는다."""
    try:
        with open("/proc/%d/status" % pid, encoding="utf-8") as fh:
            return any(ln.startswith("State:") and "Z" in ln.split()[1] for ln in fh)
    except OSError:
        return True


@unittest.skipUnless(adapter.GROUPS and os.path.isdir("/proc") and hasattr(os, "fork"),
                     "fork 와 프로세스 그룹과 /proc 이 있는 곳에서 본다")
class ForkedChildTest(unittest.TestCase):
    """오류 5: handle 이 fork 한 자식이 답의 관을 쥔 채 남고 구현의 프로세스는 종료 코드 7로 끝난다. 예전에는 600초 뒤에
    impl-timeout(종료 코드 2)으로 났고, 자식이 setsid 로 그룹을 벗어났으면 명령이 끝나지 않았다. 이제 곧 그 끝남을
    불일치(종료 코드 1)로 낸다. 명령은 별도 프로세스로 돌리고 120초를 넘으면 실패로 친다(고치기 전의 코드에서 멈추지 않게).
    출력은 관이 아니라 파일로 받는다. setsid 한 자식은 검사기의 표준 오류를 물려받아 쥐고 있어서, 관으로 받으면 검사기가
    끝난 뒤에도 그 자식이 끝날 때까지 관이 닫히지 않는다(검사기 밖의 일이다)."""

    def run_fork(self, setsid):
        c = example(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        put(c, "impl", "fork_service.py")
        pids = c.path("pids")
        self.addCleanup(self.kill_children, pids)
        env = {"C52_PIDS": pids}
        if setsid:
            env["C52_SETSID"] = "1"
        env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        argv = [sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py"), "test", "cart_quantity.goethe",
                "--world", "basket.world", "--impl", "fork_service.py"]
        start = time.monotonic()
        with open(c.path("out"), "wb") as out, open(c.path("err"), "wb") as err:
            p = subprocess.Popen(argv, cwd=c.dir, env=dict(os.environ, **env), stdout=out, stderr=err)
            try:
                code = p.wait(timeout=120)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                self.fail("test 가 120초 안에 끝나지 않았습니다")
        secs = time.monotonic() - start
        return code, read(c.path("out")), read(c.path("err")), secs, pids

    @staticmethod
    def kill_children(pids):
        if os.path.exists(pids):
            for ln in read(pids).split():
                try:
                    os.kill(int(ln), 9)
                except OSError:
                    pass

    def test_a_forked_child(self):
        code, out, err, secs, pids = self.run_fork(False)
        self.assertEqual(code, 1, out + err)
        self.assertIn("  구현이 한 것      : 구현의 프로세스가 끝났습니다 (종료 코드 7)\n", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Exception in thread", err)
        self.assertLess(secs, 60)
        children = [int(p) for p in read(pids).split()]
        self.assertTrue(children)
        self.assertEqual([p for p in children if not killed(p)], [], "그룹 안의 자식은 함께 끝낸다")

    def test_a_child_that_left_the_group(self):
        code, out, err, secs, _ = self.run_fork(True)
        self.assertEqual(code, 1, out + err)
        self.assertIn("  구현이 한 것      : 구현의 프로세스가 끝났습니다 (종료 코드 7)\n", out)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("Exception in thread", err)
        self.assertLess(secs, 60)


@unittest.skipUnless(adapter.GROUPS, "프로세스 그룹이 있는 곳에서 본다")
class ReaderRaceTest(unittest.TestCase):
    """오류 5와 함께 고친 드문 경합: close 가 읽는 중인 관을 닫으면 읽는 스레드가 예외를 냈다(Exception in thread
    Thread-1 (_read)). 쉬지 않고 줄을 쓰는 가짜 implhost 를 띄워 읽는 동안 닫기를 400번 되풀이한다. 3dd7c59 의 읽기는
    400번에 15번(Python 3.13)에서 50번(3.9) 예외를 냈다(C-52의 독립 검토가 잰 수. 모두 놓칠 확률은 e^-15 쯤)."""

    def test_close_while_reading(self):
        import threading
        from goethe_lang import impl
        errs = []
        old = threading.excepthook
        threading.excepthook = lambda a: errs.append(repr(a.exc_value))
        self.addCleanup(setattr, threading, "excepthook", old)
        with mock.patch.object(impl, "HOST", os.path.join(C52, "impl", "chatty_host.py")):
            for _ in range(400):
                h = impl.ImplProcess(os.path.join(C52, "impl", "quiet_service.py"), time.monotonic() + 30)
                try:
                    h.receive()
                finally:
                    h.close()
        time.sleep(0.5)
        self.assertEqual(errs, [])


# SIGTERM 을 막고 goethe.py 를 돌리는 test 의 명령(_stop 의 SIGKILL 의 길을 본다)
DEAF_TEST = """import runpy, signal, sys
signal.pthread_sigmask(signal.SIG_BLOCK, {{signal.SIGTERM}})
sys.path.insert(0, {prototype!r})
sys.argv[0] = {goethe!r}
runpy.run_path({goethe!r}, run_name="__main__")
"""


@unittest.skipUnless(adapter.GROUPS and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서 본다")
class AuditRerunTimeoutTest(unittest.TestCase):
    """오류 6: audit 가 test 를 다시 돌리다 바깥의 시간 제한(RERUN_TIMEOUT)에 걸리면 그 test 만 끝내고 구현의 프로세스를
    남겼다. 이제 그 test 의 프로세스 그룹에 SIGTERM 을 보내 test 가 구현까지 치우게 하고, 그래도 남으면 그룹을 끝낸다. 시간
    제한은 이 시험에서만 줄인다(C-50 의 멈추는 구현 spawn_service.py, 자식에 표시를 붙임)."""

    def stopped(self, grace, wrap=None):
        """멈추는 구현으로 다시 돌리기가 바깥 제한(8초)에 걸리게 한다. 고치기 전의 코드에 없는 이름도 바꾸어(create) 그
        코드에서는 남은 프로세스로 실패한다. wrap 을 주면 그 글을 test 의 명령(GOETHE_PY) 대신 돌린다."""
        mark = reaped(self)
        c = example(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        impl = c.path("spawn_service.py")
        shutil.copy(os.path.join(C50, "impl", "spawn_service.py"), impl)
        self.addCleanup(kill_marked, impl)
        args = types.SimpleNamespace(feature=c.path("cart_quantity.goethe"), world=c.path("basket.world"))
        run = {"walks": 5, "length": 5, "seed": 0, "max_states": 100000}
        goethe_py = evidence.GOETHE_PY
        if wrap is not None:
            c.write("deaf.py", wrap.format(prototype=conformance.PROTOTYPE,
                                           goethe=os.path.join(conformance.PROTOTYPE, "goethe.py")))
            goethe_py = c.path("deaf.py")
        start = time.monotonic()
        with mock.patch.object(evidence, "RERUN_TIMEOUT", 8, create=True), \
                mock.patch.object(evidence, "STOP_GRACE", grace, create=True), \
                mock.patch.object(evidence, "GOETHE_PY", goethe_py, create=True), \
                mock.patch.dict(os.environ, {"C50_MARK": mark}):
            got = evidence._test_apart(args, impl, run)
        self.assertIsNone(got)
        self.assertLess(time.monotonic() - start, 60)
        self.assertEqual(left(impl), [], "다시 돌린 test 와 implhost(명령줄에 구현의 경로가 있음)")
        self.assertEqual(left(mark), [])

    def test_nothing_is_left(self):
        self.stopped(10)

    def test_nothing_is_left_after_sigkill(self):
        """다시 돌린 test 가 SIGTERM 을 받지 못하면(막음) STOP_GRACE 뒤의 SIGKILL 이 그 test 의 그룹을 끝낸다. 그 test 가
        새 세션으로 띄운 implhost 와 그 자식도 함께 끝낸다. 처음 판은 test 의 그룹만 끝내 그것들이 남았다(C-52의 독립
        검토)."""
        self.stopped(2, DEAF_TEST)

    def test_the_outer_limit_is_longer_than_the_inner_one(self):
        from goethe_lang import impl
        self.assertGreater(evidence.RERUN_TIMEOUT, impl.IMPL_TIMEOUT)

    def test_a_daemon_holding_stderr_does_not_stall_it(self):
        """구현이 띄운 새 세션의 자식이 test 의 표준 오류를 쥐어도 다시 돌리기는 test 가 끝나면 곧 돌아온다. 고친 뒤의 첫
        판은 표준 오류를 관으로 받아 그 자식이 끝날 때(40초)까지 기다렸고, 그보다 바깥의 시간 제한이 짧으면 통과한 test 의
        증거를 버렸다(C-52의 독립 검토)."""
        mark = reaped(self)
        c = example(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        put(c, "impl", "daemon_service.py")
        args = types.SimpleNamespace(feature=c.path("cart_quantity.goethe"), world=c.path("basket.world"))
        run = {"walks": 5, "length": 5, "seed": 0, "max_states": 100000}
        start = time.monotonic()
        with mock.patch.dict(os.environ, {"C52_MARK": mark}):
            got = evidence._test_apart(args, c.path("daemon_service.py"), run)
        self.assertLess(time.monotonic() - start, 20)
        self.assertIsNotNone(got)
        self.assertEqual((got["exit"], got["evidence"]["kind"]), (0, "tested"))
        self.assertTrue(marked(mark), "자식은 아직 자고 있다(그래도 기다리지 않음)")


# audit 처럼 evidence._test_apart 를 부르는 프로세스. Ctrl-C 를 기본 처리(KeyboardInterrupt)로 둔다(백그라운드로 돈
# 시험에서 물려받은 무시를 풂)
AUDIT_LIKE = """
import signal, sys, types
signal.signal(signal.SIGINT, signal.default_int_handler)
sys.path.insert(0, sys.argv[1])
from goethe_lang import evidence
args = types.SimpleNamespace(feature=sys.argv[2], world=sys.argv[3])
evidence._test_apart(args, sys.argv[4], {"walks": 5, "length": 5, "seed": 0, "max_states": 100000})
"""

# 띄우는 중(Popen 의 안)에 신호가 온 audit. 진짜 Popen 으로 test 를 띄운 뒤 제게 신호를 보내, 그 처리기가 Popen 이 돌아오기
# 전에 돌게 한다
AUDIT_IN_POPEN = """
import os, signal, subprocess, sys, types
signal.signal(signal.SIGINT, signal.default_int_handler)
sys.path.insert(0, sys.argv[1])
from goethe_lang import evidence
real = subprocess.Popen
def popen(*a, **k):
    p = real(*a, **k)
    with open(sys.argv[6], "w") as fh:
        fh.write(str(p.pid))
    os.kill(os.getpid(), int(sys.argv[5]))
    for _ in range(1000):
        pass
    return p
subprocess.Popen = popen
args = types.SimpleNamespace(feature=sys.argv[2], world=sys.argv[3])
evidence._test_apart(args, sys.argv[4], {"walks": 5, "length": 5, "seed": 0, "max_states": 100000})
"""


@unittest.skipUnless(adapter.GROUPS and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서 본다")
class AuditRerunSignalTest(unittest.TestCase):
    """audit 가 다시 돌리는 test 는 새 세션이라 audit 의 프로세스 그룹에 온 신호(터미널의 Ctrl-C 와 끊김, timeout(1))를
    받지 못한다. audit 가 그런 신호로 끝나도 그 test 와 구현이 남지 않는다(adapter.LIVE 의 evidence.Rerun). 고친 뒤의 첫
    판은 남겼다(C-52의 독립 검토. 3dd7c59 에서는 같은 그룹이라 함께 끝났음). audit 처럼 _test_apart 를 부르는 프로세스를 새
    그룹으로 띄우고, 멈추는 구현(C-50 의 spawn_service.py)이 자식을 띄우면 그 그룹에 신호를 보낸다."""

    def run_signal(self, sig):
        mark = reaped(self)
        c = example(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        impl = c.path("spawn_service.py")
        shutil.copy(os.path.join(C50, "impl", "spawn_service.py"), impl)
        self.addCleanup(kill_marked, impl)
        argv = [sys.executable, "-c", AUDIT_LIKE, conformance.PROTOTYPE, c.path("cart_quantity.goethe"),
                c.path("basket.world"), impl]
        with open(c.path("err"), "wb") as err:
            p = subprocess.Popen(argv, cwd=c.dir, env=dict(os.environ, C50_MARK=mark), stdout=subprocess.DEVNULL,
                                 stderr=err, start_new_session=True)
        try:
            until = time.monotonic() + 60
            while not marked(mark) and p.poll() is None and time.monotonic() < until:
                time.sleep(0.1)
            self.assertTrue(marked(mark), read(c.path("err")))
            os.killpg(p.pid, sig)
            p.wait(timeout=60)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
        self.assertEqual(left(mark), [])
        self.assertEqual(left(impl), [], "다시 돌린 test 와 implhost(명령줄에 구현의 경로가 있음)")

    def test_sigterm(self):
        self.run_signal(signal.SIGTERM)

    def test_sighup(self):
        self.run_signal(signal.SIGHUP)

    def test_ctrl_c(self):
        self.run_signal(signal.SIGINT)

    def run_while_spawning(self, sig):
        """신호가 test 를 띄우는 중(Popen 에서 LIVE 에 넣기까지)에 와도 LIVE 에 넣은 뒤에 처리해, audit 가 끝날 때는 그
        test 를 이미 끝내고 거두었다. 그 사이에 처리하던 판은 그 test 를 모른 채 끝나 고아로 남겼다(SIGTERM, SIGHUP 에는
        test 와 구현이 남음. Ctrl-C 에는 작업 폴더가 지워져 곧 끝났지만 audit 가 끝날 때는 살아 있었음. C-52의 독립 검토)."""
        mark = reaped(self)
        c = example(self, "basket", ("basket.goethe", "cart_quantity.goethe", "basket.world"))
        impl = c.path("spawn_service.py")
        shutil.copy(os.path.join(C50, "impl", "spawn_service.py"), impl)
        self.addCleanup(kill_marked, impl)
        argv = [sys.executable, "-c", AUDIT_IN_POPEN, conformance.PROTOTYPE, c.path("cart_quantity.goethe"),
                c.path("basket.world"), impl, str(int(sig)), c.path("pid")]
        with open(c.path("err"), "wb") as err:
            p = subprocess.Popen(argv, cwd=c.dir, env=dict(os.environ, C50_MARK=mark), stdout=subprocess.DEVNULL,
                                 stderr=err, start_new_session=True)
        try:
            p.wait(timeout=60)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
        self.assertNotEqual(p.returncode, 0, read(c.path("err")))
        rerun = int(read(c.path("pid")))
        self.assertFalse(os.path.exists("/proc/%d" % rerun), "audit 가 끝날 때 다시 돌린 test 가 남았다")
        self.assertEqual(left(impl), [], "다시 돌린 test 와 implhost(명령줄에 구현의 경로가 있음)")
        self.assertEqual(left(mark), [])

    def test_sigterm_while_spawning(self):
        self.run_while_spawning(signal.SIGTERM)

    def test_sighup_while_spawning(self):
        self.run_while_spawning(signal.SIGHUP)

    def test_ctrl_c_while_spawning(self):
        self.run_while_spawning(signal.SIGINT)


# ───────────────────────────── 오류 7: 모르는 사건의 글 ─────────────────────────────

class UnknownEventTextTest(unittest.TestCase):
    NAMES = ("access.goethe", "access.world", "pin_lock.goethe")

    def test_once_per_row(self):
        """7행이 Ready, Warned, LastChance 셋을 묶어도 모르는 사건 Zap 은 한 번만 알린다(예전에는 상태마다 세 번)."""
        c = put(example(self, "access", self.NAMES), "unknown", "zap.goethe", rename="pin_lock.goethe")
        res = cli.run(["check", c.path("pin_lock.goethe"), "--world", c.path("access.world")])
        got = [d["message"] for d in res["diagnostics"] if d["code"] == "unknown-received"]
        self.assertEqual(got, ["lifecycle #7: observes 에 없는 수신 사건 Zap"])

    def test_the_typo_comes_first(self):
        """on 칸의 Entr 은 observes 에 없다. 그 줄이 행의 이름 오류(correct 이 묶이지 않음)보다 먼저 나온다."""
        c = put(example(self, "access", self.NAMES), "unknown", "entr.goethe", rename="pin_lock.goethe")
        res = cli.run(["check", c.path("pin_lock.goethe"), "--world", c.path("access.world")])
        self.assertEqual(res["exit"], 2)
        self.assertEqual(codes(res)[:2], ["unknown-received", "row-name"])
        self.assertEqual(res["errors"][0]["message"], "lifecycle #1: observes 에 없는 수신 사건 Entr")


# ───────────────────────────── 10-1의 답 (나): 닿지 않은 칸 ─────────────────────────────

FROZEN = "lifecycle #{}: 이 행이 묶는 칸 가운데 상태 Frozen 에서 사건 {} 에는 탐색이 닿지 않았습니다. 그 칸의 동작은 확인하지 " \
         "않았습니다"


class UnreachedCellsTest(unittest.TestCase):
    """counter 에 상태 Frozen 을 더하고 네 행의 in 칸을 `Active, Frozen` 으로 묶는다. Frozen 으로 가는 행이 없어 그 칸들에는
    탐색이 닿지 않는다. 판정과 종료 코드는 그대로(통과)이고 check 가 주의를 낸다. 예전에는 말없이 통과했다."""

    def frozen(self):
        c = example(self, "counter", ("counter.world",))
        return put(c, "frozen", "counter.goethe", "count_up_down.goethe")

    def test_check_warns(self):
        c = self.frozen()
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        got = [(d["location"]["row"], d["message"]) for d in warnings(res, "unreached-cells")]
        self.assertEqual(got, [("1", FROZEN.format(1, "Increment")), ("2", FROZEN.format(2, "Increment")),
                               ("3", FROZEN.format(3, "Decrement")), ("4", FROZEN.format(4, "Decrement"))])

    def test_a_cut_exploration_says_nothing(self):
        """상태의 수(--max-states)나 범위의 끝(bound)에서 끊은 탐색은 그 너머에서 닿을 칸을 모르므로 주의를 내지 않는다
        (결정 254의 3. C-52의 독립 검토가 이를 지키는 시험이 없다고 찾음. 빼면 두 실행에 주의가 넷씩 붙는다)."""
        c = self.frozen()
        c.write("bound.world", "world counter_bound\n  bound Counter.value: up to 2\n  counter c1: value 0\n")
        cut = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world"), "--max-states", "3"])
        edge = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("bound.world")])
        self.assertEqual((codes(cut), cut["exit"]), (["truncated"], 1))
        self.assertIn("scope-edge", [d["code"] for d in warnings(edge)])
        self.assertEqual(edge["exit"], 0)
        self.assertEqual((warnings(cut, "unreached-cells"), warnings(edge, "unreached-cells")), ([], []))

    def test_audit_lists_them(self):
        """audit 는 다시 만든 checked 증거가 있을 때 탐색하므로 check 로 증거를 쌓은 뒤에 본다(장부는 사본의 폴더에)."""
        c = self.frozen()
        with mock.patch.dict(os.environ):
            os.environ.pop("GOETHE_NO_LEDGER", None)
            self.assertEqual(cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
                             ["exit"], 0)
            res = cli.run(["audit", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
            code, out, _ = plain(c.dir, "audit", "count_up_down.goethe", "--world", "counter.world")
        self.assertEqual(res["reliance"]["unreached_cells"],
                         [{"row": r, "cells": [{"state": "Frozen", "event": e}]}
                          for r, e in (("1", "Increment"), ("2", "Increment"), ("3", "Decrement"),
                                       ("4", "Decrement"))])
        self.assertIn("  닿지 않은 칸 #1: Frozen 에서 Increment (탐색이 닿지 않아 확인하지 않음)\n"
                      "            #2: Frozen 에서 Increment (탐색이 닿지 않아 확인하지 않음)\n", out)

    def test_nothing_new_without_such_cells(self):
        """그런 칸이 없는 기능의 출력은 --json 까지 그대로다(키를 두지 않음)."""
        c = example(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        with mock.patch.dict(os.environ):
            os.environ.pop("GOETHE_NO_LEDGER", None)
            res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
            self.assertEqual(warnings(res, "unreached-cells"), [])
            res = cli.run(["audit", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        self.assertTrue(res["reliance"]["explored"])
        self.assertNotIn("unreached_cells", res["reliance"])

    def test_a_reactions_row(self):
        """reactions 표의 칸은 받는 사건 하나다. 상태 자리(REST)를 상태처럼 적지 않고, audit 의 JSON 은 state 가 null 이다.
        고친 뒤의 첫 판은 '상태 (상태 없음) 에서 사건 Poke' 라고 적었다(C-52의 독립 검토)."""
        c = put(Copy(self), "reactions", "overdraft.goethe", "use_overdraft.goethe", "overdraft.world")
        argv = [c.path("use_overdraft.goethe"), "--world", c.path("overdraft.world")]
        with mock.patch.dict(os.environ):
            os.environ.pop("GOETHE_NO_LEDGER", None)
            res = cli.run(["check"] + argv)
            self.assertEqual(res["exit"], 0, res["diagnostics"])
            self.assertEqual([d["message"] for d in warnings(res, "unreached-cells")],
                             ["reactions #5: 이 행이 묶는 칸 가운데 사건 Poke 에는 탐색이 닿지 않았습니다. 그 칸의 동작은 "
                              "확인하지 않았습니다"])
            res = cli.run(["audit"] + argv)
            code, out, _ = plain(c.dir, "audit", "use_overdraft.goethe", "--world", "overdraft.world")
        self.assertEqual(res["reliance"]["unreached_cells"], [{"row": "5", "cells": [{"state": None, "event": "Poke"}]}])
        self.assertIn("  닿지 않은 칸 #5: Poke (탐색이 닿지 않아 확인하지 않음)\n", out)
        self.assertNotIn("상태 없음", out)

    def test_the_delivery_fixture(self):
        """KitchenFlow 는 넘긴 칸이 상태를 그대로 두어 OnTheWay 와 Delivered 에 닿지 않는다(10-2의 경우). 일부 칸만 닿는 행이
        주의를 받고, impossible 행(6, 10)과 닿는 넘긴 행(4)은 받지 않는다. 하나도 닿지 않는 넘긴 행(5)은 C-55(PR #191의 남은
        질문 4의 답, 결정 267)부터 받는다(예전에는 7, 8, 9, 11)."""
        c = delivery(self)
        res = cli.run(["check", c.path("kitchen_flow.goethe"), "--world", c.path("delivery.world")])
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertEqual([d["location"]["row"] for d in warnings(res, "unreached-cells")], ["5", "7", "8", "9", "11"])


# ───────────────────────────── 10-2의 답 (다): 안내서의 문장 ─────────────────────────────

class GuideTest(unittest.TestCase):
    def test_the_sentence(self):
        ai = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("한 생애 주기의 전이 행은 한 기능에 둔다. `handled by`는 이 기능의 탐색이 닿는 칸에서 끝나는 것만 "
                      "넘긴다", ai)
        human = read(os.path.join(DOCS, "guide-human.md"))
        self.assertIn("한 생애 주기의 전이 행은 한 기능에 두고, `handled by`는 이 기능의 탐색이 닿는 칸에서 끝나는 것만 "
                      "넘깁니다", human)


# ───────────────────────────── PR #189의 남은 질문 5의 답: observes 의 빈 항목 ─────────────────────────────

class ObservesBlankTest(unittest.TestCase):
    """received, emitted, state 줄의 빈 항목과 빈 `state :` 는 읽을 때의 오류(종료 코드 2)다. 예전에는 말없이 받았다.
    `state : none` 은 그대로 받는다."""

    CASES = {
        "received_comma.goethe": (8, "observes 의 received 의 쉼표 앞이나 뒤에 사건이 없습니다. received 에는 어휘에 "
                                     "선언한 받는 사건을 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)"),
        "emitted_comma.goethe": (9, "observes 의 emitted 의 쉼표 앞이나 뒤에 사건이 없습니다. emitted 에는 내보내는 사건을 "
                                    "쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)"),
        "state_comma.goethe": (10, "observes 의 state 의 쉼표 앞이나 뒤에 이름이 없습니다. state 에는 어휘의 필드를 "
                                   "'<엔티티>.<필드>' 로 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)"),
        "state_blank.goethe": (10, "observes 의 state 가 비었습니다. 'state : Counter.value' 이라고 적습니다. state 에는 이 "
                                   "기능이 바꾸는 필드를 모두 적고, 없으면 none 을 적습니다"),
    }

    def run_variant(self, name):
        c = example(self, "counter", ("counter.goethe", "counter.world"))
        put(c, "observes", name, rename="count_up_down.goethe")
        return cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])

    def test_blank_items(self):
        for name, (line, message) in self.CASES.items():
            with self.subTest(variant=name):
                res = self.run_variant(name)
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["location"]["line"], d["message"]) for d in res["errors"]],
                                 [("observes-empty", line, message)])

    def test_state_none_is_kept(self):
        res = self.run_variant("state_none.goethe")
        self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_each_blank_item_is_told_once(self):
        c = example(self, "counter", ("counter.goethe", "counter.world", "count_up_down.goethe"))
        c.edit("count_up_down.goethe", "  received : Increment, Decrement\n", "  received : , Increment,, Decrement\n")
        res = cli.run(["check", c.path("count_up_down.goethe"), "--world", c.path("counter.world")])
        self.assertEqual(codes(res), ["observes-empty", "observes-empty"])


# ───────────────────────────── 결정 257: 예제 넷 ─────────────────────────────

FOUR = {"overdraft": ("use_overdraft", 47, 81, 648), "signoff": ("two_signatures", 48, 18, 72),
        "depot": ("pick_batch", 49, 5, 20), "bedside": ("snooze_alarm", 50, 9, 27)}


class FourExamplesTest(unittest.TestCase):
    def test_they_have_cases(self):
        for d in FOUR:
            with self.subTest(folder=d):
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c52-example-{d}")))

    def test_they_pass_as_written(self):
        for d, (f, _, states, edges) in FOUR.items():
            with self.subTest(folder=d):
                c = example(self, d, (d + ".goethe", f + ".goethe", d + ".world"))
                code, out, err = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)
                notes = [ln for ln in (out + err).splitlines() if "주의" in ln]
                if d == "signoff":      # 지시가 적은 Duplicate 의 포화의 주의 하나
                    self.assertEqual(len(notes), 1, notes)
                    self.assertIn("사건 Duplicate 의 횟수가 상한 3 에 이른 뒤에도 일어나", notes[0])
                elif d == "bedside":    # 횟수끼리 견주는 I3 의 읽을 때의 주의(C-48)
                    self.assertEqual(len(notes), 1, notes)
                    self.assertIn("I3: 사건 횟수는 3 에서 멈추므로(포화)", notes[0])
                else:
                    self.assertEqual(notes, [])

    def test_the_numbers_the_owner_confirmed(self):
        """소유자가 2026-12-16에 원고 그대로 확인한 수 타입의 한계와 범위의 값."""
        overdraft = read(os.path.join(EXAMPLES, "overdraft", "overdraft.goethe"))
        self.assertIn("type Balance is integer KRW, between -300 and 500 inclusive, step 100", overdraft)
        self.assertIn("type Amount  is integer KRW, one of 100, 200", overdraft)
        self.assertEqual(read(os.path.join(EXAMPLES, "overdraft", "overdraft.world")),
                         "world small\n  values Amount: all\n  account a1: balance 0\n  account a2: balance -300\n")
        self.assertIn("type Approver is one of Lead, Finance",
                      read(os.path.join(EXAMPLES, "signoff", "signoff.goethe")))
        self.assertEqual(read(os.path.join(EXAMPLES, "signoff", "signoff.world")),
                         "world small\n  values Approver: all\n  document d1:\n")
        self.assertIn("type Units is integer pieces, between 0 and 3 inclusive",
                      read(os.path.join(EXAMPLES, "depot", "depot.goethe")))
        self.assertEqual(read(os.path.join(EXAMPLES, "depot", "depot.world")),
                         "world small\n  shelf A: on_hand 3\n  shelf B: on_hand 1\n  batch b1: A x 2, B x 1\n"
                         "  batch b2: A x 2\n")
        self.assertEqual(read(os.path.join(EXAMPLES, "bedside", "bedside.world")), "world small\n  alarm a1:\n")


if __name__ == "__main__":
    unittest.main()
