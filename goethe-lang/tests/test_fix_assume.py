# -*- coding: utf-8 -*-
"""한 사건을 제약하는 가정과 타이머가 여럿일 때 모두 함께 적용하는지(PR #45 의 '검사기에서 찾은 것' 4번).

  cd goethe-lang
  python3 -m unittest tests.test_fix_assume

예전에는 사건마다 마지막 가정이나 타이머 하나만 적용해(model.py 의 constraint_for) 앞의 것이 말없이 빠졌다.
소유자가 2026-11-25에 문법 동결 안의 버그 수정으로 고치기로 선별했다. 이제는
  - 한 사건에 걸린 가정과 타이머를 모두 함께 적용한다. 하나라도 깨지면 그 사건은 가정을 깬 사건이다.
  - 함께 깨지면 깨진 문장마다의 동작을 모은다. 내보낼 사건은 같은 사건이면 한 번이다.
  - drop 이 있는 문장과 없는 문장이 한 사건에 걸리면 함께 깨졌을 때 정할 수 없으므로 자리를 짚는 오류다.
고정 자료는 fixtures/fix_assume/ 에 있고, 같은 입력을 적합성 사례 fix-assume-* 가 출력째로 고정한다.
"""
import json
import os
import shutil
import sys
import unittest

from tests.test_c06_domains import FIXTURES, Domain

FIX = os.path.join(FIXTURES, "fix_assume")
PROTO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prototype")


class FixAssume(Domain):
    def use(self, name):
        shutil.copy(os.path.join(FIX, name), os.path.join(self.dir, name))
        return name

    def json(self, line):
        code, out = self.run_goethe(line + " --json")
        return code, json.loads(out)


class TwoAssumptionsTest(FixAssume):
    """A1 뒤에 같은 PaymentApproved 를 제약하는 A3 을 더한 진술(PR #45 의 예)."""

    def test_both_apply_in_exploration(self):
        # 예전: A1 이 빠져 Submit → PaymentApproved → PaymentApproved 로 10행에 도달했다(상태 4760개)
        code, out = self.run_goethe(f"check {self.use('two_assumptions.goethe')}")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)   # A1 이 더 좁으므로 원본과 같은 상태 공간
        self.assertNotIn("impossible 이라고 했지만", out)

    def test_order_of_statements_does_not_matter(self):
        # A3 을 A1 앞에 두어도 같다(예전에는 순서에 따라 결과가 갈렸다)
        name = self.use("two_assumptions.goethe")
        path = os.path.join(self.dir, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        a1 = text[text.index("  A1 "):text.index("  A2 ")]
        a3 = text[text.index("  A3 "):text.index("\nobserves")]
        text = text.replace(a1, "").replace(a3, a3 + "\n" + a1.rstrip("\n"))
        self.assertLess(text.index("  A3 "), text.index("  A1 "))
        self.write(name, text)
        code, out = self.run_goethe(f"check {name}")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개", out)

    def test_step_reports_every_broken_assumption(self):
        sys.path.insert(0, self.dir)
        self.addCleanup(sys.path.remove, self.dir)
        from goethe_lang.check import load
        from goethe_lang.model import Model
        self.use("two_assumptions.goethe")
        cwd = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, cwd)
        vocab, feat, world, _ = load("two_assumptions.goethe", None)
        m = Model(vocab, feat, world)
        st = m.initial()
        # PaymentRequested 전의 승인은 A1 과 A3 을 함께 깬다. 둘 다 drop, emit AssumptionAlert 이므로 AssumptionAlert 는 한 번
        r = m.step(st, "PaymentApproved", "o1")
        self.assertEqual(r.kind, "broken")
        self.assertEqual(r.info, "A1, A3")
        self.assertEqual(r.em, [("AssumptionAlert", "o1")])
        # 한 번 승인한 뒤의 둘째 승인은 A1 만 깬다(A3 은 두 번까지)
        st = m.step(st, "Submit", "o1").st
        st = m.step(st, "PaymentApproved", "o1").st
        r = m.step(st, "PaymentApproved", "o1")
        self.assertEqual((r.kind, r.info), ("broken", "A1"))

    def test_merged_emits_do_not_depend_on_statement_order(self):
        # 한 문장이 같은 사건을 두 번 적었을 때(emit AssumptionAlert, emit AssumptionAlert) 어느 문장이 그렇든 결과가 같다.
        # 사건마다 문장들이 내보내는 횟수 가운데 가장 큰 만큼이다
        sys.path.insert(0, self.dir)
        self.addCleanup(sys.path.remove, self.dir)
        from goethe_lang.check import load
        from goethe_lang.model import Model
        name = self.use("two_assumptions.goethe")
        cwd = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, cwd)
        with open(name, encoding="utf-8") as fh:
            text = fh.read()
        got = []
        for k in (0, 1):   # A1(첫째) 또는 A3(둘째)의 if broken 에 AssumptionAlert 를 두 번
            head, sep, tail = text.partition("if broken: drop, emit AssumptionAlert\n")
            if k == 1:
                head2, sep2, tail2 = tail.partition("if broken: drop, emit AssumptionAlert\n")
                new = head + sep + head2 + "if broken: drop, emit AssumptionAlert, emit AssumptionAlert\n" + tail2
            else:
                new = head + "if broken: drop, emit AssumptionAlert, emit AssumptionAlert\n" + tail
            fn = f"dup{k}.goethe"
            self.write(fn, new)
            vocab, feat, world, _ = load(fn, None)
            r = Model(vocab, feat, world).step(Model(vocab, feat, world).initial(), "PaymentApproved", "o1")
            got.append((r.kind, r.info, sorted(r.em)))
        self.assertEqual(got[0], got[1])
        self.assertEqual(got[0], ("broken", "A1, A3", [("AssumptionAlert", "o1"), ("AssumptionAlert", "o1")]))

    def test_correct_implementation_still_matches(self):
        # 구현은 깨진 승인을 버리고 AssumptionAlert 하나를 낸다. 두 가정이 함께 깨져도 같다
        name = self.use("two_assumptions.goethe")
        code, out = self.run_goethe(f"test {name} --impl order_service.py --walks 20")
        self.assertEqual(code, 0, out)
        self.assertIn("결과: 통과.", out)

    def test_monitor_reports_each_broken_assumption(self):
        # o1 의 둘째 승인은 A1 을, 결제를 요청하지 않은 o2 의 승인은 A1 과 A3 을 함께 깬다.
        # 예전에는 A3 만 보아 A1 의 위반을 보지 못했다
        name = self.use("two_assumptions.goethe")
        log = self.use("log_two_broken.jsonl")
        code, doc = self.json(f"monitor {name} {log}")
        self.assertEqual(code, 1)
        found = [(d["params"]["t"], d["params"]["id"]) for d in doc["findings"]]
        self.assertEqual(found, [(6, "A1"), (7, "A1"), (7, "A3")])
        self.assertEqual([d["code"] for d in doc["findings"]], ["assumption-broken"] * 3)


class TimerAndAssumptionTest(FixAssume):
    """타이머 T1 의 사건 PaymentTimeout 을 가정 A3 도 제약한다. 예전에는 T1 만 남아 A3 이 빠졌다."""

    def test_assumption_on_timer_event_applies(self):
        # A3 은 PaymentTimeout 을 OrderConfirmed 뒤로 미룬다. 그러면 AwaitingPayment 에서 타이머가 울릴 수 없다
        code, out = self.run_goethe(f"check {self.use('timer_and_assumption.goethe')}")
        self.assertEqual(code, 1, out)
        self.assertIn("타이머가 걸려 있지 않습니다", out)


class TwoTimersTest(FixAssume):
    """한 사건에 타이머 둘. 예전에는 적힌 순서로 마지막 타이머만 남아, 순서를 바꾸면 결과가 달라졌다."""

    T1 = "  timer T1 : PaymentTimeout: only after PaymentRequested, at most 1 in total; if broken: drop, emit AssumptionAlert\n"
    T2 = "  timer T2 : PaymentTimeout: only after OrderConfirmed, at most 1 in total; if broken: drop, emit AssumptionAlert\n"

    def test_both_orders_apply_both_timers(self):
        for new in (self.T1 + self.T2, self.T2 + self.T1):   # 예전에는 T2 를 앞에 두면 T2 가 빠져 통과했다
            with self.subTest(first=new.split()[1]):
                self.edit("place_order.goethe", self.T1, new)
                code, out = self.run_goethe("check place_order.goethe")
                self.assertEqual(code, 1, out)
                self.assertIn("상태 AwaitingPayment 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다", out)
                self.edit("place_order.goethe", new, self.T1)


class DropConflictTest(FixAssume):
    """A1 은 drop 이 있고 A3 은 없다. 함께 깨진 승인을 버릴지 표대로 처리할지 정할 수 없다."""

    def test_conflict_is_an_error_at_the_clause(self):
        name = self.use("drop_conflict.goethe")
        code, out = self.run_goethe(f"check {name}")
        self.assertEqual(code, 2, out)
        self.assertIn(f"오류: {name}:12: A3: 사건 PaymentApproved 에 걸린 A1 와(과) 깨졌을 때의 동작이 "
                      "맞지 않습니다", out)
        self.assertNotIn("[1/4]", out)

    def test_conflict_json(self):
        name = self.use("drop_conflict.goethe")
        code, doc = self.json(f"check {name}")
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual(d["code"], "broken-conflict")
        self.assertEqual(d["location"], {"file": name, "role": "feature", "line": 12, "section": "assumes",
                                         "row": None, "statement": "A3"})
        self.assertEqual(d["params"]["event"], "PaymentApproved")
        self.assertEqual((d["params"]["drop_id"], d["params"]["keep_id"]), ("A1", "A3"))
        self.assertEqual(d["ask_human"], "conditional")

    def test_every_command_refuses(self):
        # 오류는 읽을 때 나므로 test, questions, monitor 도 말없이 한쪽을 고르지 않는다
        name = self.use("drop_conflict.goethe")
        for line in (f"test {name} --impl order_service.py", f"questions {name}",
                     f"monitor {name} log_ok.jsonl", f"diff place_order.goethe {name}"):
            code, out = self.run_goethe(line)
            self.assertEqual(code, 2, (line, out))
            self.assertIn("깨졌을 때의 동작이 맞지 않습니다", out, line)

    def test_timer_conflict_points_at_timer(self):
        # T1 은 drop 이 있다. 같은 PaymentTimeout 에 drop 없는 가정을 걸면 뒤에 적힌 쪽(타이머)을 짚는다
        self.edit("place_order.goethe", "      requires assumed\n",
                  "      requires assumed\n"
                  "  A3  PaymentTimeout: only after PaymentRequested, at most 1 in total\n"
                  "      if broken: emit AssumptionAlert\n"
                  "      requires monitored\n")
        code, doc = self.json("check place_order.goethe")
        self.assertEqual(code, 2)
        d, = doc["diagnostics"]
        self.assertEqual(d["code"], "broken-conflict")
        self.assertEqual((d["location"]["section"], d["location"]["statement"]), ("observes", "T1"))
        self.assertEqual((d["params"]["drop_id"], d["params"]["keep_id"]), ("T1", "A3"))

    def test_same_drop_is_not_a_conflict(self):
        # 둘 다 drop 이 없어도 함께 적용할 수 있다
        self.edit("place_order.goethe", "      if broken: drop, emit AssumptionAlert\n      requires monitored\n",
                  "      if broken: emit AssumptionAlert\n      requires monitored\n"
                  "  A3  PaymentApproved: only after PaymentRequested, at most 2 in total\n"
                  "      if broken: emit AssumptionAlert\n"
                  "      requires monitored\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertNotIn("깨졌을 때의 동작이 맞지 않습니다", out)
        self.assertNotEqual(code, 2, out)

    def test_every_incompatible_pair_is_reported(self):
        # A1(drop), A3(drop), A4(drop 없음): 맞지 않는 짝은 (A1, A4)와 (A3, A4) 둘이고, 둘 다 뒤에 적힌 A4 의 자리다
        self.edit("place_order.goethe", "      requires assumed\n",
                  "      requires assumed\n"
                  "  A3  PaymentApproved: only after PaymentRequested, at most 2 in total\n"
                  "      if broken: drop, emit AssumptionAlert\n"
                  "      requires monitored\n"
                  "  A4  PaymentApproved: only after PaymentRequested, at most 3 in total\n"
                  "      if broken: emit AssumptionAlert\n"
                  "      requires monitored\n")
        code, doc = self.json("check place_order.goethe")
        self.assertEqual(code, 2)
        got = [(d["location"]["statement"], d["params"]["other"]) for d in doc["diagnostics"]]
        self.assertEqual(got, [("A4", "A1"), ("A4", "A3")])

    def test_later_written_statement_when_observes_comes_first(self):
        # observes 절을 assumes 절 앞에 적으면 타이머가 먼저 적힌 문장이다. 오류는 뒤에 적힌 가정 A3 에 둔다
        with open(os.path.join(self.dir, "place_order.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        a = text.index("assumes\n")
        o = text.index("observes\n")
        lc = text.index("lifecycle ")
        assumes, observes = text[a:o], text[o:lc]
        assumes += ("  A3  PaymentTimeout: only after PaymentRequested, at most 1 in total\n"
                    "      if broken: emit AssumptionAlert\n"
                    "      requires monitored\n")
        self.write("place_order.goethe", text[:a] + observes + assumes + text[lc:])
        code, doc = self.json("check place_order.goethe")
        self.assertEqual(code, 2, doc)
        d, = doc["diagnostics"]
        self.assertEqual((d["location"]["section"], d["location"]["statement"]), ("assumes", "A3"))
        self.assertEqual(d["params"]["other"], "T1")

    def test_empty_if_broken_is_left_to_closure(self):
        # 'if broken:' 뒤가 비어 있으면 동작을 적지 않은 것이다. 충돌이 아니라 no-if-broken 이다
        self.edit("place_order.goethe", "      requires assumed\n",
                  "      requires assumed\n"
                  "  A3  PaymentApproved: only after PaymentRequested, at most 2 in total\n"
                  "      if broken:\n"
                  "      requires monitored\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("가정 A3: 깨졌을 때의 동작(if broken)이 없습니다", out)
        self.assertNotIn("맞지 않습니다", out)

    def test_missing_if_broken_is_left_to_closure(self):
        # if broken 이 없는 문장은 충돌로 세지 않는다. 닫힘 검사의 no-if-broken 이 짚는다
        self.edit("place_order.goethe", "      requires assumed\n",
                  "      requires assumed\n"
                  "  A3  PaymentApproved: only after PaymentRequested, at most 2 in total\n"
                  "      requires monitored\n")
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("가정 A3: 깨졌을 때의 동작(if broken)이 없습니다", out)
        self.assertNotIn("맞지 않습니다", out)


class ReferenceTest(FixAssume):
    def test_reference_feature_unchanged(self):
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("도달 가능한 상태 1232개, 전이 11022개", out)


if __name__ == "__main__":
    unittest.main()
