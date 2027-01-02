# -*- coding: utf-8 -*-
"""C-66 의 시험. 평가 반복 18바퀴의 오류 1~7, 9(출력 쪽)와 소유자의 답 18-1, 18-2, 221-3, 221-4(결정 361~363)이다.

  cd goethe-lang
  python3 -m unittest tests.test_c66_review_loop_18

출력째로 지키는 것은 적합성 사례 c66-* 이다.
"""
import json
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, errors, read
from tests.test_c61_review_fixes import DOCS, EXAMPLES, copy, messages
from tests.test_c63_review_fixes import FIX

from goethe_lang import registry

C66 = os.path.join(FIX, "c66")
ORDER = ("place_order.goethe", "commerce.goethe", "small.world")
INNER = re.compile(r"guard-error|no-row|상태 없음|\.None|→ None")      # 사람용 글에 나오면 안 되는 내부의 이름(오류 7)


def found(res, severity="error"):
    return [(d["code"], d["params"].get("form")) for d in res["diagnostics"] if d["severity"] == severity]


def folder(test, name, *more):
    src = os.path.join(C66, name)
    return copy(test, src, *(n for n in sorted(os.listdir(src)) if os.path.isfile(os.path.join(src, n))), *more)


def log(*steps):
    """(시각, 방향, 사건)마다 기록 형식 2판의 한 줄. 대상은 모두 a1 이다."""
    return "".join(json.dumps({"v": 2, "seq": i, "t": t, "dir": way, "event": event, "args": {"pill": "a1"}}) + "\n"
                   for i, (t, way, event) in enumerate(steps))


class ReceivedDeadlineTest(unittest.TestCase):
    """오류 1: 받는 사건에서 시작하는 기한. 고치기 전에는 내보낸 사건에서만 기한을 걸어 어긴 로그도 '위반 없음'(0)이었다."""

    def watch(self, steps):
        c = copy(self, os.path.join(EXAMPLES, "dose"), "dose.goethe", "dose.world")
        c.write("take_pill.goethe", read(os.path.join(C66, "dose", "take_pill.goethe")))
        self.assertEqual(c.check("take_pill.goethe", "--world", "dose.world")["exit"], 0)
        c.write("x.jsonl", log(*steps))
        res = c.run("monitor", "take_pill.goethe", c.path("x.jsonl"), "--world", "dose.world")
        return res["exit"], [(d["code"], d["params"].get("id")) for d in errors(res)], res

    TAKEN = ((0, "in", "Remind"), (0, "out", "Reminded"))

    def test_kept_and_missed(self):
        for late, want in ((1799, (0, [])), (1800, (0, [])), (1801, (1, [("deadline-missed", "L1")])),
                           (7200, (1, [("deadline-missed", "L1")]))):
            with self.subTest(take=late):
                code, ids, _ = self.watch(self.TAKEN + ((late, "in", "Take"), (late, "out", "Done")))
                self.assertEqual((code, ids), want)

    def test_kept_is_evidence(self):
        """기한이 찬 뒤까지 이어진 로그는 L1 을 시험한 것으로 센다. 그 앞에서 끝난 로그는 판정하지 못했다고 적는다. 고치기 전에는
        둘 다 '시험하는 사건이 없다'였다."""
        done = self.TAKEN + ((60, "in", "Take"), (60, "out", "Done"))
        _, _, res = self.watch(done + ((1800, "in", "Take"),))
        self.assertEqual((res["evidence"]["statements"], res["undecided"]), (["L1"], None))
        _, _, res = self.watch(done)
        self.assertEqual((res["evidence"], res["undecided"]["params"]["n"]), (None, 1))

    IGNORED = ("within 30 minutes of Remind(pill): pill.state is one of Late, Taken, Missed",
               "within 30 minutes of Take(pill): pill.state is one of Taken, Missed")

    def test_an_ignored_step_starts_it_too(self):
        """count of 에 드는 것과 같은 규칙이다. Planned 의 Take 는 ignored 행이 받는다. 이 진술의 check 는 L1 을 통과하지
        못하지만(어긴 로그가 있으므로) 감시는 돈다."""
        c = copy(self, os.path.join(EXAMPLES, "dose"), "dose.goethe", "dose.world")
        c.write("take_pill.goethe", read(os.path.join(C66, "dose", "take_pill.goethe"))).edit("take_pill.goethe", *self.IGNORED)
        for steps, want in ((((0, "in", "Take"), (3600, "in", "Remind"), (3600, "out", "Reminded")), ["deadline-missed"]),
                            (((0, "in", "Take"), (60, "in", "Remind"), (60, "out", "Reminded"), (90, "in", "Take"), (90, "out", "Done")), [])):
            c.write("x.jsonl", log(*steps))
            res = c.run("monitor", "take_pill.goethe", c.path("x.jsonl"), "--world", "dose.world")
            self.assertEqual([d["code"] for d in errors(res)], want)

    def test_a_dropped_event_starts_nothing(self):
        """drop 으로 버린 사건은 count of 에 들지 않으므로 기한도 걸지 않는다. 깨진 타이머만 알린다."""
        c = copy(self, os.path.join(EXAMPLES, "dose"), "dose.goethe", "dose.world")
        c.write("take_pill.goethe", read(os.path.join(C66, "dose", "take_pill.goethe")))
        c.edit("take_pill.goethe", self.IGNORED[0], "within 30 minutes of Nudge(pill): pill.state is one of Late, Taken, Missed")
        c.write("x.jsonl", log((0, "in", "Nudge"), (0, "out", "Alarm"), (7200, "in", "Remind"), (7200, "out", "Reminded")))
        res = c.run("monitor", "take_pill.goethe", c.path("x.jsonl"), "--world", "dose.world")
        self.assertEqual([d["code"] for d in errors(res)], ["assumption-broken"])


class OtherTableDiffTest(unittest.TestCase):
    """오류 2: 표의 대상이나 상태 필드가 다른 두 진술의 diff. 고치기 전에는 KeyError, no-row 뿐인 비교(0), 이전 범위를 읽지
    못한 오류(2)였다."""

    def diff(self, old, new, call):
        c = Copy(self)
        for side, name in (("old", old), ("new", new)):
            os.makedirs(c.path(side))
            body = read(os.path.join(C66, "shop", *(("calls",) if call else ()), name + ".goethe"))
            c.write(f"{side}/use.goethe", body).write(f"{side}/small.world", read(os.path.join(C66, "shop", name + ".world")))
            c.write(f"{side}/shop.goethe", read(os.path.join(C66, "shop", "shop.goethe")))
            c.write(f"{side}/step.goethe", read(os.path.join(C66, "shop", "calls", "step.goethe")))
            self.assertEqual(c.check(f"{side}/use.goethe")["exit"], 0)
        return c.run("diff", "old/use.goethe", c.path("new/use.goethe"))

    def test_every_pair(self):
        for old, new in (("cup", "jar"), ("cup", "life"), ("life", "cup"), ("jar", "life"), ("life", "jar")):
            for call in (False, True):
                with self.subTest(old=old, new=new, call=call):
                    res = self.diff(old, new, call)
                    self.assertEqual((res["exit"], res["behaviour"], res["changed"]), (1, None, True), messages(res))
                    self.assertEqual([d["code"] for d in res["diagnostics"]].count("behaviour-uncompared"), 1)
                    self.assertIsNone(INNER.search(" ".join(messages(res))), messages(res))

    def test_the_examples_of_another_subject(self):
        """이전 예시는 이전 대상의 개체를 읽는다. 견주지 못한 까닭은 대상이 다른 것이지 예시의 개체가 없는 것이 아니다(독립 검토가 찾은 것).
        새 진술에서 읽지 못하는 예시는 까닭과 함께 충돌이다(결정 484, C-105. 예전에는 말없이 뺐다)."""
        for trace, expect, why in (("Fill(c1)", "c1.n equals 1", "새 진술은 사건 Fill 을(를) 받지 않습니다"),
                                   ("", "(count of Fill(c1)) equals 0", "c1 은(는) count of 의 사건 인자가 될 수 없습니다")):
            with self.subTest(trace=trace):
                c = Copy(self).write("both.world", "world small\n  cup c1: state Empty, n 0\n  jar j1: n 0\n")
                for name in ("cup", "jar", "shop"):
                    c.write(name + ".goethe", read(os.path.join(C66, "shop", name + ".goethe")))
                c.edit("cup.goethe", "examples\n  none\n", f"examples\n  E1  trace: {trace}\n      expect: {expect}\n")
                self.assertEqual(c.check("cup.goethe", "--world", "both.world")["exit"], 0)
                res = c.run("diff", "cup.goethe", c.path("jar.goethe"), "--world", "both.world")
                self.assertEqual((res["weakened"], [d["params"]["id"] for d in res["conflicts"]]), (["E1"], ["E1"]), messages(res))
                self.assertIn(why, res["conflicts"][0]["message"])
                self.assertIn("(Cup c1 → Jar j1)", " ".join(messages(res)))

    def test_the_same_table_is_still_compared(self):
        for name in ("cup", "jar", "life"):
            with self.subTest(name=name):
                res = self.diff(name, name, True)
                self.assertEqual((res["exit"], res["behaviour"], res["changed"]), (0, [], False), messages(res))


class RowsWithoutNextTest(unittest.TestCase):
    """오류 3: 모든 행이 ignored, impossible, handled by 로 끝나면 새 꼴의 표로 보지 않아 어휘의 바른 effect 가 오류(2)였다."""

    def test_each_ending(self):
        for ending in ("ignored", "handled by Other"):
            with self.subTest(ending=ending):
                c = folder(self, "pack").edit("hand.goethe", "| ignored |", f"| {ending} |")
                self.assertEqual(c.check("hand.goethe", "--world", "pack.world")["exit"], 0)
        c = folder(self, "pack")
        c.edit("hand.goethe", "assumes\n  none", "assumes\n  A1  Pick, Arrive: only after Pick, at most 1 in total\n"
                                                "      if broken: drop\n      requires monitored")
        c.edit("hand.goethe", "  received : Pick\n", "  received : Pick, Arrive\n")
        c.edit("hand.goethe", "| ignored |", "| impossible since A1 |\n  | 2 | Loose, Packed | Arrive | impossible since A1 |")
        c.edit("pack.goethe", "event Pick(unit)\n", "event Pick(unit)\nevent Arrive(unit)\n")
        res = c.check("hand.goethe", "--world", "pack.world")
        self.assertNotEqual(res["exit"], 2, messages(res))      # 두 사건이 서로를 기다려 아무것도 일어나지 않지만 읽기는 한다


class ImplementationStateTest(unittest.TestCase):
    """오류 4: 내보낸 사건이 다르면 '구현이 한 것'이 바뀐 상태를 빠뜨렸다."""

    def actual(self, body):
        c = Copy(self, ORDER + ("order_service.py",))
        c.write("impl.py", "from order_service import Service as _S\n\n\nclass Service(_S):\n" + body)
        res = c.run("test", "place_order.goethe", "--world", "small.world", "--impl", "impl.py")
        self.assertEqual(res["exit"], 1, messages(res))
        return res["mismatch"]["params"]["actual"]

    def test_states_and_fields(self):
        self.assertEqual(self.actual("    def handle(self, event, o):\n        super().handle(event, o)\n        return []\n"),
                         "o1: Draft → AwaitingPayment, A.reserved 0 → 2, B.reserved 0 → 1, emits nothing")

    def test_an_observation_that_cannot_be_read(self):
        """observe() 가 돌려준 것이 꼴에 맞지 않아도 글을 짓다가 멈추지 않는다."""
        head = "    def handle(self, event, o):\n        return []\n\n    def observe(self):\n        return "
        for value, want in (("None", "o1: observe() null, emits nothing"),
                            ("{}", "o1: observe() 에 Order.state 없음, observe() 에 Stock.reserved 없음, emits nothing")):
            with self.subTest(value=value):
                self.assertEqual(self.actual(head + value + "\n"), want)


class HumanFileGuideTest(unittest.TestCase):
    """오류 5: 어휘나 범위에서 난 식과 꼴의 오류는 사람에게 묻고 그 파일을 고치지 않는다. 기능에서 나면 예전과 같다."""

    def one(self, c, code):
        res = c.check("place_order.goethe", "--world", "small.world")
        self.assertEqual(res["exit"], 2, messages(res))
        return next(d for d in res["diagnostics"] if d["code"] == code)

    CASES = [
        ("commerce.goethe", "  is stock.reserved at least line.quantity", "  is stock.reserved at at line.quantity", "expr-syntax",
         "vocabulary"),
        ("commerce.goethe", "  is stock.reserved at least line.quantity", "  is stock.price at least line.quantity", "unit-mismatch",
         "vocabulary"),
        ("commerce.goethe", "between 0 and 1000000 inclusive", "between 0 and " + "9" * 4301 + " inclusive", "number-digits", "vocabulary"),
        ("commerce.goethe", "  grammar: 2", "", "grammar-form", "vocabulary"),
        ("small.world", "stock A: on_hand 3", "stock A: on_hand " + "9" * 4301, "number-digits", "world"),
    ]

    def test_the_human_files(self):
        for name, old, new, code, role in self.CASES:
            with self.subTest(code=code, role=role):
                c = Copy(self, ORDER)
                if code == "unit-mismatch":     # 단위가 있는 필드를 하나 둔다
                    c.edit(name, "  on_hand      : Count\n", "  on_hand      : Count\n  price        : Money\n")
                    for sku in "AB":
                        c.edit(ORDER[2], f"stock {sku}: ", f"stock {sku}: price 100, ")
                text = read(c.path(name))
                self.assertIn(old, text)
                d = self.one(c.write(name, text.replace(old, new, 1)), code)
                self.assertEqual((d["location"]["role"], d["ask_human"]), (role, "always"), d)
                self.assertIn("edit-human-files", [f["id"] for f in d["repairs"]["forbidden"]])
                self.assertEqual(d["repairs"]["allowed"], [registry.with_guide(x) for x in registry.lookup("world-field").guide.allowed])

    def test_the_feature_is_as_before(self):
        c = Copy(self, ORDER).edit(ORDER[0], "(count of PaymentRequested(order)) at most 1", "(count of PaymentRequested(order)) at most 1 or or")
        d = self.one(c, "expr-syntax")
        self.assertEqual((d["location"]["role"], d["ask_human"]), ("feature", "never"))
        self.assertNotIn("edit-human-files", [f["id"] for f in d["repairs"]["forbidden"]])


class OtherInstanceTest(unittest.TestCase):
    """오류 6: 표의 대상이 아닌 인스턴스에 바로 붙인 필드. 판정(2)은 그대로이고 글이 expect 의 것과 같다."""

    def said(self, old, new):
        c = folder(self, "desk")
        if old:
            c.edit("use.goethe", old, new)
        res = c.check("use.goethe", "--world", "desk.world")
        self.assertEqual(res["exit"], 2)
        return messages(res)[-1]

    def test_the_invariant_and_the_example_say_the_same(self):
        text = self.said(None, None)
        self.assertIn("표의 대상 Cup 의 인스턴스가 아니라 Shelf 의 인스턴스라서", text)
        self.assertNotIn("알 수 없는 필드", text)
        shown = self.said("outside\n  none", "outside\n  none\n\nexamples\n  E1  trace: Fill(c1)\n      expect: s1.limit equals 3")
        self.assertIn("Shelf 의 인스턴스", shown)

    def test_a_field_that_is_not_there(self):
        """대상의 인스턴스에 없는 필드는 예전처럼 알 수 없는 필드다."""
        self.assertIn("알 수 없는 필드", self.said("s1.limit", "c1.limit"))


class NoInnerNamesTest(unittest.TestCase):
    """오류 7: diff 와 questions 의 글에 내부의 이름이 없다. 갈린 것이 경보뿐이면 경보를 적는다."""

    def kitchen(self):
        src = os.path.join(FIX, "c52", "delivery")
        c = copy(self, src, "delivery.goethe", "delivery.world")
        for n in ("gap.goethe", "gap_alert.goethe"):
            c.write(n, read(os.path.join(C66, "kitchen", n)))
        return c

    def test_only_the_alert_differs(self):
        c = self.kitchen()
        res = c.run("diff", "gap.goethe", c.path("gap_alert.goethe"), "--world", "delivery.world")
        self.assertEqual(len(res["behaviour"]), 3)
        for x in res["behaviour"]:
            self.assertIn("emits AssumptionAlert(o1)", x["before"])
            self.assertIn("emits Accepted(o1), AssumptionAlert(o1)", x["after"])
            self.assertIsNone(INNER.search(x["before"] + x["after"]), x)

    def test_a_missing_row_names_its_table(self):
        """reactions 표에는 상태가 없고, 행의 번호 앞에는 그 표의 이름이 선다."""
        c = folder(self, "stall")
        text = read(c.path("sell.goethe"))
        c.write("less.goethe", "\n".join(ln for ln in text.split("\n") if not ln.startswith("  | 2 ")))
        res = c.run("diff", "sell.goethe", c.path("less.goethe"), "--world", "stall.world", "--max-states", "50")
        got = " ".join(x["before"] + " " + x["after"] for x in res["behaviour"])
        self.assertIsNone(INNER.search(got), got)
        self.assertIn("(reactions #2)", got)
        self.assertNotIn("lifecycle", got)

    def test_an_empty_cell_of_a_table_without_states(self):
        """탐색이 닿은 빈칸의 글도 같다. --json 의 state 는 그대로다."""
        for name, want in (("reactions", "빈칸에 도달: 사건 Sell"), ("lifecycle", "빈칸에 도달: 상태 Draft 에서 사건 Submit")):
            text = registry.diag("empty-cell-reached", state=registry.REST if name == "reactions" else "Draft",
                                 event=want.split()[-1])["message"]
            with self.subTest(table=name):
                self.assertEqual(text, want)


class ValueOnlyQuestionTest(unittest.TestCase):
    """오류 9 의 출력 쪽: 두 선택지가 내보낸 값만 다르면 예시로 남길 수 없다고 적는다. expect 가 그 값을 읽지 못한다."""

    def test_pricing(self):
        src = os.path.join(EXAMPLES, "pricing")
        res = copy(self, src, "pricing.goethe", "pricing.world", "bulk_price.goethe").run("questions", "bulk_price.goethe", "--world", "pricing.world")
        self.assertEqual(res["exit"], 0)
        names = re.compile(r"\w+(?=\()")
        for q in res["open"]:
            alike = names.findall(q["current"].split("emits")[-1]) == names.findall(q["mutant"].split("emits")[-1])
            with self.subTest(n=q["n"]):
                self.assertEqual(q.get("recordable", True), not alike, q)
                self.assertEqual("함수의 예시로 남길 수 있습니다" in q.get("note", ""), alike)
        self.assertEqual(sum(q.get("recordable") is False for q in res["open"]), 6)

    def test_a_longer_scenario_that_can_be_kept(self):
        """가장 짧은 시나리오에서는 값만 갈려도, 상태가 갈리는 다른 시나리오가 있으면 그것으로 묻는다(독립 검토가 찾은 것).
        그 답은 예시로 남고, 남기면 그 변이는 이미 답한 것이 된다."""
        res = folder(self, "task").run("questions", "run.goethe", "--world", "job.world")
        got = {q["target"]: q for q in res["open"] if "조건" in q["target"]}
        flipped = got["lifecycle #1, #2, #3 의 조건"]
        self.assertNotIn("recordable", flipped)
        self.assertIn("Open → Shut", flipped["mutant"])
        self.assertEqual([t for t, q in got.items() if q.get("recordable") is False],
                         ["lifecycle #1 의 조건 'k at most 1', lifecycle #2 의 조건 'k more than 1' (Idle, Go)"])
        c = folder(self, "task").edit("run.goethe", "examples\n  none\n",
                                      "examples\n  E1  trace: Move(a), Go(a, k: 0)\n      expect: a.state equals Open\n")
        after = c.run("questions", "run.goethe", "--world", "job.world")
        self.assertIn(flipped["change"], [x["change"] for x in after["answered"]], messages(after))


class UnfinishedMutantTest(unittest.TestCase):
    """18-2 의 답(결정 362): 변이 하나가 상한에 걸려도 나머지 질문은 낸다. 고치기 전에는 상한의 글과 종료 코드 2였다."""

    def ask(self, *more):
        return folder(self, "stall").run("questions", "sell.goethe", "--world", "stall.world", "--max-states", "300", *more)

    def test_the_others_are_asked(self):
        res = self.ask()
        self.assertEqual((res["exit"], len(res["open"]), res["unjudged"]), (0, 4, 1), messages(res))
        self.assertEqual([(x["change"], x["asked"]) for x in res["unfinished"]], [("decreases by → increases by", True)])
        self.assertEqual(found(res, "warning")[0][0], "mutant-unfinished")
        self.assertNotIn("decreases by → increases by", [x["change"] for x in res["excluded"] + res["indistinguishable"]])

    def test_an_inactive_statement_counts_only_finished_mutants(self):
        """탐색을 끝내지 않은 변이를 그 문장이 기각하는지는 모른다. 비활성의 수에서 뺀다(독립 검토가 찾은 것)."""
        src = os.path.join(EXAMPLES, "dose")
        for cap in ("8", "200000"):
            res = copy(self, src, "dose.goethe", "dose.world", "take_pill.goethe").run(
                "questions", "take_pill.goethe", "--world", "dose.world", "--max-states", cap)
            early = sum(bool(x.get("partial")) for x in res["excluded"]) + res.get("unjudged", 0)
            with self.subTest(cap=cap):
                self.assertEqual(bool(early), cap == "8")
                for d in res["inactive"]:
                    self.assertLessEqual(d["params"]["n"], res["mutants"] - early, d["message"])

    def test_the_statement_itself_still_stops(self):
        """진술 자체의 탐색이 상한에 걸리면 예전처럼 멈춘다. 끝나지 않은 탐색 위에서 변이를 만들지 않는다."""
        res = folder(self, "stall").run("questions", "sell.goethe", "--world", "stall.world", "--max-states", "2")
        self.assertEqual((res["exit"], [d["code"] for d in errors(res)]), (2, ["truncated"]))


class SilentLineTest(unittest.TestCase):
    """18-1, 221-3, 221-4 의 답(결정 361, 363): 뜻 없이 통과하던 줄은 읽을 때의 오류다. 주문 접수 예제에 하나씩 넣어 본다."""

    I3 = "  I3  for every order in orders: (count of PaymentRequested(order)) at most 1\n"
    L1 = "  L1  within 35 seconds of PaymentRequested(order): order.state is one of Paid, Cancelled\n"
    D2 = "  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order\n"
    O1 = "  O1  latency, throughput, cost, availability: SLO catalog and load tests\n"
    E1 = "      expect: o1.state equals AwaitingPayment\n"
    A2 = "  A2  opaque: PaymentGateway charges at most once per idempotency key\n"
    BROKEN = "      if broken: emit AssumptionAlert\n"
    CLAUSE = {"if-broken": "      if broken: emit AssumptionAlert\n", "expect": "      expect: o1.state equals Paid\n",
              "given": "      given Inventory.I2\n", "since": "      since A1\n"}

    def put(self, old, new, name=ORDER[0]):
        c = Copy(self, ORDER)
        text = read(c.path(name))
        self.assertIn(old, text)
        res = c.write(name, text.replace(old, new, 1)).check("place_order.goethe", "--world", "small.world")
        return res["exit"], found(res)

    def test_clauses_nobody_reads(self):
        for section, line, names in (("assumes", self.A2, ("expect", "since")), ("always", self.I3, ("if-broken", "expect")),
                                     ("within", self.L1, ("if-broken", "expect", "since")),
                                     ("delegated", self.D2, ("if-broken", "expect", "given", "since")),
                                     ("outside", self.O1, ("if-broken", "expect", "given", "since")),
                                     ("examples", self.E1, ("if-broken", "given", "since"))):
            for name in names:
                with self.subTest(section=section, clause=name):
                    self.assertEqual(self.put(line, line + self.CLAUSE[name]), (2, [("clause-unread", f"{section}-{name}")]))

    def test_the_same_line_twice(self):
        for line, want in ((self.BROKEN, ("clause-twice", "if-broken")), ("      requires assumed\n", ("clause-twice", "requires")),
                           ("  requires checked, tested\n", ("clause-twice", "requires")), (self.E1, ("clause-twice", "expect")),
                           ("  received : Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout\n", ("observes-twice", None)),
                           ("  emitted  : StockReserved, StockReleased, PaymentRequested, OrderRejected, OrderConfirmed, "
                            "RefundRequested, AssumptionAlert\n", ("observes-twice", None)),
                           ("  state    : Order.state, Stock.reserved\n", ("observes-twice", None))):
            with self.subTest(line=line):
                self.assertEqual(self.put(line, line + line), (2, [want]))

    def test_the_same_line_twice_in_a_function_or_a_table(self):
        """함수와 결정표도 뒤의 줄만 읽었다. 틀린 expect 를 앞에 적어도 통과했다."""
        call = "examples\n  E1  call: ParcelFee(weight: 1, zone: Local)\n      expect: result equals 3000\n"
        names = ("parcel_fee.goethe", "parcel.goethe", "parcel.world")
        for old, new, want in (
                ("      requires checked\n", "      requires proved\n      requires checked\n", ("clause-twice", "fn-requires")),
                (None, call.replace("      expect", "      expect: result equals 1\n      expect"), ("clause-twice", "expect")),
                (None, call, None)):
            with self.subTest(new=new):
                c = copy(self, os.path.join(EXAMPLES, "parcel"), *names)
                text = read(c.path(names[0]))
                res = c.write(names[0], text.replace(old, new, 1) if old else text + new).check(names[0], "--world", names[2])
                self.assertEqual((res["exit"], found(res)), (2, [want]) if want else (0, []), messages(res))

    def test_a_section_twice(self):
        for name in ("assumes", "always", "within", "delegated", "outside", "examples"):
            with self.subTest(section=name):
                code, got = self.put("\ndelegated\n", f"\n{name}\n  none\n\ndelegated\n")
                self.assertEqual((code, got), (2, [("section-twice", None)]))

    def test_empty_sections(self):
        text = read(os.path.join(conformance.PROTOTYPE, ORDER[0]))
        for name in ("delegated", "outside"):
            body = re.search(rf"\n{name}\n((?:  .*\n)+)", text).group(1)
            with self.subTest(section=name):
                self.assertEqual(self.put(body, ""), (2, [("section-empty", None)]))
                self.assertEqual(self.put(body, "  none\n")[0], 0)

    def test_text_after_the_head(self):
        for name, old, new, want in (
                (ORDER[0], "uses Commerce  grammar: 2", "uses Commerce and more  grammar: 2", ("feature-header", "trailing")),
                (ORDER[0], "uses Commerce  grammar: 2", "uses Commerce  grammar: 2 today", ("feature-header", "trailing")),
                (ORDER[1], "owner: human  grammar: 2", "owner: human  grammar: 2 today", ("vocabulary-form", "trailing")),
                (ORDER[1], "owner: human  grammar: 2", "of the shop  owner: human  grammar: 2", ("vocabulary-form", "trailing")),
                (ORDER[2], "world small", "world small and more", ("world-syntax", "trailing"))):
            with self.subTest(new=new):
                self.assertEqual(self.put(old, new, name), (2, [want]))

    def test_a_comment_after_the_head_is_not_text(self):
        for name, old in ((ORDER[0], "uses Commerce  grammar: 2"), (ORDER[1], "owner: human  grammar: 2"), (ORDER[2], "world small")):
            with self.subTest(name=name):
                self.assertEqual(self.put(old, old + "  -- 덧붙인 글", name), (0, []))

    def test_text_after_a_type(self):
        for new in ("Count at most 1", "Count unique by sku", "Count, at most 1"):
            with self.subTest(new=new):
                code, got = self.put("  on_hand      : Count\n", f"  on_hand      : {new}\n", ORDER[1])
                self.assertEqual((code, [c for c, _ in got]), (2, ["vocab-line"]))

    def test_blank_values_of_a_type(self):
        for new in ("one of Red,, Blue", "one of Red, Blue,", "one of , Red"):
            with self.subTest(new=new):
                code, got = self.put("type Money is", f"type Colour is {new}\ntype Money is", ORDER[1])
                self.assertEqual((code, [c for c, _ in got]), (2, ["vocab-head"]))
        self.assertEqual(self.put("type Money is", "type Colour is one of Red, Blue\ntype Money is", ORDER[1])[0], 0)

    def test_a_world_without_its_head(self):
        self.assertEqual(self.put("world small\n", "", ORDER[2]), (2, [("world-head", None)]))

    def test_an_empty_opaque(self):
        self.assertEqual(self.put(self.A2, "  A2  opaque:\n"), (2, [("assumption-form", "opaque-empty")]))
        self.assertEqual(self.put(self.A2, "  A2  opaque:\n      the gateway charges once\n")[0], 0)      # 이어 쓴 글이 있다


class OpaqueBrokenTest(unittest.TestCase):
    """221-3 의 답(결정 363): opaque 가정의 if broken 에는 drop 을 적지 않는다. 할 일이 없으면 줄을 뺀다."""

    def run_with(self, line):
        c = Copy(self, ORDER).edit(ORDER[0], SilentLineTest.BROKEN, line)
        res = c.check("place_order.goethe", "--world", "small.world")
        return res["exit"], found(res)

    def test_drop(self):
        for text in ("drop", "drop, emit AssumptionAlert", "emit AssumptionAlert, drop"):
            with self.subTest(text=text):
                self.assertEqual(self.run_with(f"      if broken: {text}\n"), (2, [("broken-action", "opaque-drop")]))

    def test_no_line(self):
        self.assertEqual(self.run_with(""), (0, []))

    def test_the_message_does_not_offer_drop(self):
        """읽지 못한 글의 오류가 opaque 에서 쓸 수 없는 drop 을 권하지 않는다."""
        for text in ("emit", "shout loudly"):
            with self.subTest(text=text):
                self.assertEqual(self.run_with(f"      if broken: {text}\n"), (2, [("broken-action", "opaque")]))
        self.assertNotIn("drop", registry.ENTRIES["broken-action"].forms["opaque"])

    def test_the_fixed_form_still_needs_it(self):
        c = Copy(self, ORDER)
        text = read(c.path(ORDER[0]))
        c.write(ORDER[0], text.replace("      if broken: drop, emit AssumptionAlert\n", "", 1))
        res = c.check("place_order.goethe", "--world", "small.world")
        self.assertEqual((res["exit"], [d["code"] for d in errors(res)]), (1, ["no-if-broken"]))

    def test_the_lending_example(self):
        c = Copy(self, ("lend_book.goethe", "library.goethe", "library.world"))
        res = c.check("lend_book.goethe", "--world", "library.world")
        self.assertEqual((res["exit"], res["exploration"]["states"], res["exploration"]["edges"]), (0, 12512, 182820), messages(res))


class WarningTest(unittest.TestCase):
    """18-1 의 답 가운데 주의만 내는 둘(결정 361의 10). 종료 코드는 그대로다."""

    def test_both(self):
        c = folder(self, "silent")
        res = c.check("warned.goethe", "--world", "gate.world")
        self.assertEqual((res["exit"], [x for x in found(res, "warning") if x[0] != "saturated"]),
                         (0, [("emitted-undeclared", None), ("broken-unlisted", None)]), messages(res))

    def test_a_timer(self):
        c = Copy(self, ORDER).edit(ORDER[0], "at most 1 in total; if broken: drop, emit AssumptionAlert",
                                   "at most 1 in total; if broken: drop, emit Elsewhere")
        res = c.check("place_order.goethe", "--world", "small.world")
        self.assertEqual(res["exit"], 0, messages(res))
        self.assertEqual([d["params"]["id"] for d in res["diagnostics"] if d["code"] == "broken-unlisted"], ["T1"])

    def test_an_opaque_assumption_is_not_looked_at(self):
        """opaque 의 다른 if broken 꼴은 건드리지 않았다(지시). 탐색이 그 사건을 내보내지 않는다."""
        c = Copy(self, ORDER).edit(ORDER[0], SilentLineTest.BROKEN, "      if broken: emit Elsewhere\n")
        res = c.check("place_order.goethe", "--world", "small.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["code"] == "broken-unlisted"]), (0, []))


class DocsTest(unittest.TestCase):
    def test_the_answers_are_recorded(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in range(361, 368):
            part = text.split(f'<a id="d{n}"></a>\n', 1)[1].split('<a id="', 1)[0]
            self.assertIn("누가: 사용자가 직접 정했다", part)
            self.assertRegex(text, rf"(?m)^\| \[{n}\]\(#d{n}\) \| .+ \| 채택 \| 2026-12-2[67] \|$")

    def test_what_is_no_longer_silent(self):
        """이번에 남겼던 둘(문장이 있는 절의 none, 머리만 둔 절 넷)은 결정 371대로 C-67 이 오류로 올렸다. 까닭은 그 하나뿐이다."""
        bare = read(os.path.join(C66, "silent", "bare.goethe")).replace("\ndelegated\n", "\ndelegated\n  none\n").replace(
            "\noutside\n", "\noutside\n  none\n")
        for name in ("assumes", "always", "within", "examples"):
            with self.subTest(section=name):
                c = folder(self, "silent").write("b.goethe", bare.replace(f"\n{name}\n  none\n", f"\n{name}\n"))
                self.assertEqual(found(c.check("b.goethe", "--world", "gate.world")), [("section-empty", None)])
        c = Copy(self, ORDER).edit(ORDER[0], "\ndelegated\n", "\ndelegated\n  none\n")
        self.assertEqual(found(c.check(ORDER[0], "--world", ORDER[2])), [("section-none", None)])


if __name__ == "__main__":
    unittest.main()
