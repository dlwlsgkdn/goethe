# -*- coding: utf-8 -*-
"""goethe 2 1단계의 마: 기록 형식 2판과 구현 접점(C-37 마).

  cd goethe-lang
  python3 -m unittest tests.test_c37_log

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 9를 본다. monitor 가 기록 형식 2판의 줄
{"v": 2, "seq": …, "t": …, "dir": …, "event": …, "args": {…}} 을 읽고(5절, 결정 125, 136), test --impl 의 접점이 받은
사건의 값을 구현에 넣고 내보낸 사건의 값을 받는다. 그래서 라가 두었던 values-not-yet 을 거둔다.
옛 로그 꼴은 1단계의 사부터 grammar 2 의 기능에서 오류다(log-syntax 의 why old). 옛 꼴의 로그를 옮기는 것은 이전 도구다.

시험 자료는 tests/fixtures/c37/ 의 자판기(vending.goethe, vend_table.goethe, vending.world)와 신호등(light.goethe,
cycle_table.goethe, light.world), 장보기(pantry.goethe, pick_table.goethe, pantry.world)이고, 이 단위가 더한 로그와 구현은
tests/fixtures/c37-log/ 에 있다. 출력째로 지키는 것은 적합성 사례 c37-log-* 와 c37-test-impl-* 다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

from tests import conformance

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "c37")
LOG = os.path.join(HERE, "fixtures", "c37-log")

VEND = {"vending.goethe": "vending.goethe", "vend_table.goethe": "vend_table.goethe", "vending.world": "vending.world"}
LIGHT = {"light.goethe": "light.goethe", "cycle_table.goethe": "cycle_table.goethe", "light.world": "light.world"}
PANTRY = {"pantry.goethe": "pantry.goethe", "pick_table.goethe": "pick_table.goethe", "pantry.world": "pantry.world"}


def fixture(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def files(base, **extra):
    """시험 자료 한 벌(이름 → 내용). base 의 파일은 tests/fixtures/c37/ 에서, extra 의 값은 그대로 둔다."""
    out = {name: fixture(os.path.join(FIX, src)) for name, src in base.items()}
    out.update(extra)
    return out


def run(fs, *argv):
    """파일을 임시 폴더에 두고 검사기의 명령 하나를 돌린다(종료 코드, 표준 출력과 표준 오류)."""
    d = tempfile.mkdtemp(prefix="goethe-c37-log-")
    try:
        for name, t in fs.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(t)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv),
                           cwd=d, capture_output=True, text=True, encoding="utf-8", env=env)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, True)


def lines(*recs):
    """로그의 줄들. 사전은 JSON 한 줄로, 글은 그대로 적는다."""
    return "".join((r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)) + "\n" for r in recs)


def rec(seq, t, d, event, **args):
    return {"v": 2, "seq": seq, "t": t, "dir": d, "event": event, "args": args}


def monitor(fs, feature="vend_table.goethe", world="vending.world", log="x.jsonl"):
    code, out = run(fs, "monitor", feature, log, "--world", world, "--json")
    return code, json.loads(out)


class Monitor(unittest.TestCase):
    """monitor 가 기록 형식 2판의 로그를 진술의 모델에 넣는다. 받은 사건의 값은 표가 읽는 만큼 모델에 들어가고,
    나간 사건의 값은 모델이 내보낸 사건의 값과 견준다."""

    def test_v2_log_passes_and_records_evidence(self):
        fs = files(VEND, **{"vend_watch.goethe": fixture(os.path.join(LOG, "vend_watch.goethe")),
                            "x.jsonl": fixture(os.path.join(LOG, "vend_ok.jsonl"))})
        code, res = monitor(fs, feature="vend_watch.goethe")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["received"], res["sent"]), (4, 3))
        self.assertEqual(res["findings"], [])
        self.assertEqual(res["evidence"]["statements"], ["W1"])

    def test_violation_names_the_values(self):
        fs = files(VEND, **{"x.jsonl": fixture(os.path.join(LOG, "vend_bad.jsonl"))})
        code, res = monitor(fs)
        self.assertEqual(code, 1, res)
        messages = " / ".join(f["message"] for f in res["findings"])
        self.assertIn("ChangeGiven(m1, amount: 1000)", messages)     # 진술에 없는 출력
        self.assertIn("Insert(m1, coin: 1000)", messages)            # 빠진 출력의 원인 사건
        self.assertIn("ChangeGiven(m1, amount: 500)", messages)      # 빠진 출력
        self.assertEqual(sorted(f["code"] for f in res["findings"]), ["missing-output", "unexpected-output"])

    def test_values_the_table_does_not_read_still_match(self):
        # Refund 는 값을 싣지 않고, Vended 는 값 없이 대상만 싣는다. 값이 있는 사건과 섞여도 짝이 맞는다
        log = lines(rec(1, 0, "in", "Insert", machine="m1", coin=1000), rec(2, 1, "in", "Refund", machine="m1"),
                    rec(3, 1, "out", "ChangeGiven", machine="m1", amount=1000))
        code, res = monitor(files(VEND, **{"x.jsonl": log}))
        self.assertEqual(code, 0, res)
        self.assertEqual(res["findings"], [])

    def test_empty_log_of_a_valued_feature_has_no_evidence(self):
        # 라에서는 values-not-yet(종료 코드 2)이었다. 이제 받으므로 빈 로그는 '증거도 없음'이다
        code, res = monitor(files(VEND, **{"x.jsonl": ""}))
        self.assertEqual(code, 0, res)
        self.assertIsNotNone(res["no_evidence"])
        self.assertNotIn("values-not-yet", json.dumps(res))

    def test_light_reads_only_the_new_form(self):
        """값을 다루지 않는 기능도 1단계의 사부터 2판의 줄만 받는다. 예전에는 같은 로그의 옛 꼴(light_old.jsonl)도
        똑같이 읽었다(c37-log-light-old)."""
        def watch(name):
            return monitor(files(LIGHT, **{"x.jsonl": fixture(os.path.join(LOG, name))}),
                           feature="cycle_table.goethe", world="light.world")
        code, res = watch("light_ok.jsonl")
        self.assertEqual((code, res["received"], res["sent"], res["findings"]), (0, 2, 2, []))
        code, res = watch("light_old.jsonl")
        self.assertEqual(code, 2, res)
        err = res["errors"][0]
        self.assertEqual((err["code"], err["params"]["why"], err["location"]["line"]), ("log-syntax", "old", 1))


class Syntax(unittest.TestCase):
    """기록 형식 2판의 꼴. 맞지 않으면 그 줄 번호를 단 log-syntax 이고, 까닭(why)마다 글이 있다. 결정 190~193이 정한 곳 말고
    정해지지 않은 곳은 가장 좁게 받는다(PR의 남은 질문)."""

    def why(self, log, base=VEND, **kw):
        code, res = monitor(files(base, **{"x.jsonl": log}), **kw)
        self.assertEqual(code, 2, res)
        err = res["errors"][0]
        return err["code"], err["params"].get("why"), err["location"]["line"], err["message"]

    def test_version(self):
        self.assertEqual(self.why(lines(dict(rec(1, 0, "in", "Refund", machine="m1"), v=3)))[1], "v")
        self.assertEqual(self.why(lines(dict(rec(1, 0, "in", "Refund", machine="m1"), v=True)))[1], "v")
        self.assertEqual(self.why(lines(dict(rec(1, 0, "in", "Refund", machine="m1"), v="2")))[1], "v")

    def test_keys(self):
        r = rec(1, 0, "in", "Refund", machine="m1")
        del r["seq"]
        self.assertEqual(self.why(lines(r))[:2], ("log-syntax", "missing"))
        self.assertEqual(self.why(lines(dict(rec(1, 0, "in", "Refund", machine="m1"), note="m1")))[1], "extra")

    def test_seq(self):
        self.assertEqual(self.why(lines(rec(-1, 0, "in", "Refund", machine="m1")))[1], "seq")
        self.assertEqual(self.why(lines(rec(1.0, 0, "in", "Refund", machine="m1")))[1], "seq")
        got = self.why(lines(rec(1, 0, "in", "Refund", machine="m1"), rec(3, 0, "in", "Refund", machine="m1")))
        self.assertEqual(got[1:3], ("seq-order", 2))

    def test_huge_seq(self):
        # json 이 읽는 가장 큰 정수(4300자리)에 1을 더한 수는 글로 바꾸지 못한다. 글에는 앞 줄의 seq 를 적는다(독립 검토)
        big = int("9" * 4300)
        got = self.why(lines(rec(big, 0, "in", "Refund", machine="m1"), rec(0, 0, "in", "Refund", machine="m1")))
        self.assertEqual(got[:3], ("log-syntax", "seq-order", 2))

    def test_wrong_kinds_are_shown_as_written(self):
        # 꼴이 틀린 값은 로그에 쓴 그대로의 JSON 으로 적는다. 글로 쓴 수는 따옴표가 붙는다(독립 검토)
        self.assertIn('(받은 값: "2")', self.why(lines(dict(rec(1, 0, "in", "Refund", machine="m1"), v="2")))[3])
        got = self.why(lines(rec(1, 0, "in", "Insert", machine="m1", coin="500")))
        self.assertEqual(got[1], "value-kind")
        self.assertIn('(받은 값: "500")', got[3])
        self.assertIn("(받은 값: 5)", self.why(lines(rec(1, 0, "in", "Refund", machine=5)))[3])

    def test_time(self):
        self.assertEqual(self.why(lines(rec(1, 1.5, "in", "Refund", machine="m1")))[1], "t-int")
        self.assertEqual(self.why(lines(rec(1, -1, "in", "Refund", machine="m1")))[1], "t-int")
        got = self.why(lines(rec(1, 5, "in", "Refund", machine="m1"), rec(2, 3, "in", "Refund", machine="m1")))
        self.assertEqual(got[1:3], ("t-order", 2))

    def test_direction_event_and_args(self):
        self.assertEqual(self.why(lines(rec(1, 0, "IN", "Refund", machine="m1")))[1], "dir")
        self.assertEqual(self.why(lines(rec(1, 0, "in", 5, machine="m1")))[1], "event")
        self.assertEqual(self.why(lines(dict(rec(1, 0, "in", "Refund"), args=["m1"])))[1], "args")

    def test_forms_are_not_mixed(self):
        # 1단계의 사부터 grammar 2 의 기능은 옛 꼴의 줄을 어디에 있든 그 줄에서 받지 않는다(why old). 예전에는 첫 줄이 꼴을
        # 정하고 다른 꼴의 줄이 mixed 였다(mixed 는 이제 옛 꼴의 기능을 읽는 이전 도구에만 남는다)
        old = '{"t": 0, "dir": "in", "event": "Tick", "light": "l1"}'
        new = rec(2, 0, "in", "Tick", light="l1")
        for log, at in ((lines(old, new), 1), (lines(new, old), 2)):
            got = self.why(log, base=LIGHT, feature="cycle_table.goethe", world="light.world")
            self.assertEqual(got[1:3], ("old", at))

    def test_old_form_is_refused_for_a_valued_feature(self):
        # 1단계의 사부터 grammar 2 의 기능은 옛 꼴의 로그를 모두 받지 않는다(why old). 예전에는 값을 다루는 기능만 need-v2 였다
        code, why, line, message = self.why(fixture(os.path.join(LOG, "vend_old.jsonl")))
        self.assertEqual((code, why, line), ("log-syntax", "old", 1))
        self.assertIn("기록 형식 2판", message)

    def test_v2_needs_a_grammar_2_feature(self):
        # 표지가 없는 옛 꼴의 기능은 1단계의 사부터 로그를 읽기 전에 진술의 오류다(grammar-form). 예전에는 옛 꼴의 기능에
        # 2판의 줄을 주면 log-syntax 의 why grammar 였다
        fs = {"vend.goethe": fixture(os.path.join(FIX, "vend_nomark.goethe")),
              "wallet.goethe": fixture(os.path.join(FIX, "wallet.goethe")),
              "small.world": fixture(os.path.join(FIX, "small.world")),
              "x.jsonl": lines(rec(1, 0, "in", "Insert", machine="m1"))}
        code, res = monitor(fs, feature="vend.goethe", world="small.world")
        self.assertEqual(code, 2, res)
        self.assertEqual([e["code"] for e in res["errors"]], ["grammar-form"])

    def test_received_events(self):
        self.assertEqual(self.why(lines(rec(1, 0, "in", "Kick", machine="m1")))[1], "undeclared")
        # 기능이 받는 사건을 어휘에 선언하지 않으면 1단계의 사부터 로그를 읽기 전에 진술의 오류다(결정 190, received-undeclared).
        # 예전에는 진술을 받고 그 줄이 2판의 log-syntax undeclared 였다
        fs = files(VEND, **{"x.jsonl": lines(rec(1, 0, "in", "Refund", machine="m1"))})
        fs["vending.goethe"] = fs["vending.goethe"].replace("event Refund(machine)\n", "")
        self.assertNotIn("event Refund", fs["vending.goethe"])
        code, res = monitor(fs)
        self.assertEqual(code, 2, res)
        self.assertEqual([(e["code"], e["params"]["event"]) for e in res["errors"]], [("received-undeclared", "Refund")])
        self.assertEqual(self.why(lines(rec(1, 0, "in", "Insert", machine="m1")))[1], "args-keys")
        self.assertEqual(self.why(lines(rec(1, 0, "in", "Insert", machine="m1", coin=500, note="x")))[1], "args-keys")
        self.assertEqual(self.why(lines(rec(1, 0, "in", "Refund", machine=5)))[1], "entity")
        self.assertEqual(self.why(lines(rec(1, 0, "in", "Refund", machine="m9")))[:2], ("unknown-order", None))

    def test_received_values(self):
        for coin in ("500", True, 500.0, None):
            self.assertEqual(self.why(lines(rec(1, 0, "in", "Insert", machine="m1", coin=coin)))[1], "value-kind", coin)
        code, why, line, message = self.why(fixture(os.path.join(LOG, "vend_coin.jsonl")))
        self.assertEqual((why, line), ("value", 2))
        self.assertIn("100, 500, 1000", message)

    def test_sent_events(self):
        log = [rec(1, 0, "in", "Insert", machine="m1", coin=1000), rec(2, 0, "in", "Insert", machine="m1", coin=1000)]
        self.assertEqual(self.why(lines(*log, rec(3, 0, "out", "ChangeGiven", machine="m1")))[1:3], ("args-keys", 3))
        for amount in (1.5, True, "500"):
            got = self.why(lines(*log, rec(3, 0, "out", "ChangeGiven", machine="m1", amount=amount)))
            self.assertEqual(got[1:3], ("value-kind", 3), amount)
        self.assertEqual(self.why(lines(*log, rec(3, 0, "out", "Vended", machine=["m1"])))[1:3], ("entity", 3))

    def test_word_values_are_names(self):
        # 열거 값과 예·아니오 값은 그 이름(글)만 받는다. JSON 의 true 나 수는 value-kind 다(결정 193)
        fs = files(VEND)
        fs["vending.goethe"] += "type Tone is one of High, Low\n\nevent Beep(machine, loud: yes or no, tone: Tone)\n"
        for loud, tone in ((True, "High"), (1, "High"), ("yes", 0), ("yes", True)):
            fs["x.jsonl"] = lines(rec(1, 0, "out", "Beep", machine="m1", loud=loud, tone=tone))
            code, res = monitor(fs)
            self.assertEqual(code, 2, res)
            self.assertEqual(res["errors"][0]["params"]["why"], "value-kind", (loud, tone))
            self.assertIn("이름", res["errors"][0]["message"], (loud, tone))
        fs["x.jsonl"] = lines(rec(1, 0, "out", "Beep", machine="m1", loud="yes", tone="High"))
        code, res = monitor(fs)
        self.assertEqual((code, res["skipped"]), (0, [{"kind": "unemitted", "outputs": 1}]), res)   # 꼴은 맞고, 이 기능의 emitted 에 없는 출력이다(C-99, 결정 473. 예전에는 1)

    def test_item_argument_is_read(self):
        """목록의 항목을 싣는 사건(Reserved(order, line))은 1단계의 사부터 2판이 항목을 필드의 사전으로 읽는다(S-4).
        예전(C-37 마)에는 아직 읽지 않아 log-syntax out-params 였다."""
        def watch(log):
            return monitor(files(PANTRY, **{"x.jsonl": log}), feature="pick_table.goethe", world="pantry.world")
        code, res = watch(fixture(os.path.join(LOG, "pick_item.jsonl")))      # 항목 A 하나만 실은 로그
        self.assertEqual(code, 1, res)
        self.assertEqual([f["code"] for f in res["findings"]], ["missing-output"], res)
        self.assertIn("Reserved(o1, B, 1)", res["findings"][0]["message"])
        full = [rec(1, 0, "in", "Place", order="o1"), rec(2, 0, "out", "Reserved", order="o1", line={"sku": "A", "quantity": 2}),
                rec(3, 0, "out", "Reserved", order="o1", line={"sku": "B", "quantity": 1}),
                rec(4, 0, "out", "OrderPlaced", order="o1", count=3)]
        code, res = watch(lines(*full))
        self.assertEqual((code, res["findings"], res["sent"]), (0, [], 3), res)
        full[2] = rec(3, 0, "out", "Reserved", order="o1", line={"sku": "B", "quantity": "1"})
        got = self.why(lines(*full), base=PANTRY, feature="pick_table.goethe", world="pantry.world")
        self.assertEqual(got[:3], ("log-syntax", "value-kind", 3))

    def test_sent_event_outside_the_vocabulary_is_told_once(self):
        # 어휘에도 emitted 에도 없는 출력은 다른 기능의 것으로 세고 주의로 알린다(C-99, 결정 473. 예전에는 '진술에 없는 출력', 1).
        # 받는 사건은 인스턴스를 읽을 수 없어 오류다
        log = lines(rec(1, 0, "out", "Beep", machine="m1", loud="yes"), rec(2, 0, "out", "Beep", machine="m1", loud="no"))
        code, res = monitor(files(VEND, **{"x.jsonl": log}))
        self.assertEqual((code, res["skipped"]), (0, [{"kind": "unemitted", "outputs": 2}]), res)
        self.assertEqual([(d["code"], d["params"]["form"], d["params"]["event"], d["location"]["line"]) for d in res["warnings"]], [("log-unknown-event", "sent", "Beep", 1)])


IMPL = """
PRICE = 1500


class Service:
    def __init__(self, world):
        self.state = {m: "Idle" for m in world["entities"]["Machine"]}
        self.credit = {m: 0 for m in world["entities"]["Machine"]}
        self.seen = []

    def handle(self, event, machine, **values):
        self.seen.append(sorted(values.items()))
        if event == "Insert":
            total = self.credit[machine] + values["coin"]
            if total < PRICE:
                self.state[machine], self.credit[machine] = "Collecting", total
                return []
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("Vended", machine), ("ChangeGiven", machine, {"amount": total - PRICE})]
        if event == "Refund" and self.state[machine] == "Collecting" and REFUND:
            amount = self.credit[machine]
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("ChangeGiven", machine, {"amount": amount})]
        return []

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}
"""


def test_impl(fs, impl, feature="vend_table.goethe", world="vending.world"):
    fs = dict(fs, **{"impl.py": impl})
    code, out = run(fs, "test", feature, "--impl", "impl.py", "--world", world, "--json")
    return code, json.loads(out)


class Implementation(unittest.TestCase):
    """test --impl 이 받은 사건의 값을 이름 붙은 인자로 넣고(handle(사건, 인스턴스, 이름=값)), 값을 싣는 사건은 끝의
    {이름: 값} 사전으로 받는다. 값을 싣지 않는 사건은 예전처럼 handle(사건, 인스턴스)로 부른다."""

    def test_values_go_in_and_come_out(self):
        code, res = test_impl(files(VEND), fixture(os.path.join(LOG, "vend_impl.py")))
        self.assertEqual(code, 0, res)
        self.assertIsNone(res["mismatch"])
        self.assertNotIn("values-not-yet", json.dumps(res))

    def test_every_value_of_a_read_value_is_tried(self):
        code, res = test_impl(files(VEND), fixture(os.path.join(LOG, "vend_impl_coin.py")))
        self.assertEqual(code, 1, res)
        self.assertEqual(res["mismatch"]["trace"], [["Insert", "m1", {"coin": 100}]])

    def test_sent_values_need_their_names(self):
        code, res = test_impl(files(VEND), fixture(os.path.join(LOG, "vend_impl_plain.py")))
        self.assertEqual(code, 1, res)
        p = res["mismatch"]["params"]
        self.assertIn("ChangeGiven(m1, amount: ", p["expected"])
        self.assertRegex(p["actual"], r"ChangeGiven\(m1, \d+\)")

    def test_values_the_table_does_not_read_are_tried_too(self):
        # Refund 에 표가 읽지 않는 예·아니오 값 all 을 더한다. all 이 no 일 때 다르게 하는 구현을 잡는다
        fs = files(VEND)
        fs["vending.goethe"] = fs["vending.goethe"].replace("event Refund(machine)", "event Refund(machine, all: yes or no)")
        code, res = test_impl(fs, IMPL.replace("REFUND", 'values["all"] == "yes"'))
        self.assertEqual(code, 1, res)
        self.assertEqual(res["mismatch"]["trace"][-1], ["Refund", "m1", {"all": "no"}])
        code, res = test_impl(fs, IMPL.replace("REFUND", 'values["all"] in ("yes", "no")'))
        self.assertEqual(code, 0, res)

    def test_values_are_named_in_the_mismatch(self):
        code, out = run(dict(files(VEND), **{"impl.py": fixture(os.path.join(LOG, "vend_impl_coin.py"))}),
                        "test", "vend_table.goethe", "--impl", "impl.py", "--world", "vending.world")
        self.assertEqual(code, 1, out)
        self.assertIn("시나리오          : Insert(m1, coin: 100)", out)

    def test_an_implementation_without_values_raises(self):
        # 옛 접점(handle(사건, 인스턴스))만 둔 구현은 값을 싣는 사건에서 예외를 내고, 그 시나리오가 불일치다
        impl = IMPL.replace("REFUND", "True").replace("def handle(self, event, machine, **values):",
                                                      "def handle(self, event, machine):\n        values = {}")
        code, res = test_impl(files(VEND), impl)
        self.assertEqual(code, 1, res)
        self.assertEqual(res["mismatch"]["trace"], [["Insert", "m1", {"coin": 100}]])
        self.assertIn("TypeError", res["mismatch"]["params"]["actual"])

    def test_floats_never_pass_for_numbers(self):
        # 0.0 == 0 이지만 수는 가장 작은 단위로 센 정수다(결정 125). 실수로 실은 값은 어긋남이다
        impl = IMPL.replace("REFUND", "True").replace('{"amount": total - PRICE}', '{"amount": float(total - PRICE)}')
        code, res = test_impl(files(VEND), impl)
        self.assertEqual(code, 1, res)
        self.assertIn(", emits ChangeGiven(", res["mismatch"]["params"]["actual"])
        self.assertIn("amount: 0.0", res["mismatch"]["params"]["actual"])

    def test_bools_never_pass_for_numbers(self):
        # True == 1 이지만 예·아니오 값은 수가 아니다. 구현의 출력을 진술의 사건과 견줄 꼴로 바꾸는 곳을 바로 본다
        sys.path.insert(0, conformance.PROTOTYPE)
        from goethe_lang.impl import emitted
        from goethe_lang.ir import NV
        decl = {"ChangeGiven": [("amount", "number")], "Lit": [("on", "word")]}
        want = ("ChangeGiven", "m1", NV("amount", 1))
        self.assertEqual(emitted([["ChangeGiven", "m1", {"amount": 1}]], decl), [want])
        self.assertNotEqual(emitted([["ChangeGiven", "m1", {"amount": True}]], decl), [want])
        self.assertNotEqual(emitted([["ChangeGiven", "m1", ["amount", 1]]], decl), [want])   # 짝의 목록은 사전이 아니다
        self.assertNotEqual(emitted([["ChangeGiven", "m1", 1]], decl), [want])
        self.assertEqual(emitted([["Lit", "m1", {"on": "yes"}]], decl), [("Lit", "m1", NV("on", "yes"))])
        self.assertNotEqual(emitted([["Lit", "m1", {"on": True}]], decl), [("Lit", "m1", NV("on", "yes"))])

    def test_features_without_values_keep_the_old_interface(self):
        # 사건이 값을 선언해도 표가 그 값을 읽지 않고 값을 싣지 않으면 예전처럼 handle(사건, 인스턴스)로 부르고
        # 값의 조합을 세지 않는다. 고치기 전의 검사기와 같은 판정과 같은 수다(독립 검토)
        fs = dict(files(VEND), **{"vend_noread.goethe": fixture(os.path.join(LOG, "vend_noread.goethe"))})
        code, res = test_impl(fs, fixture(os.path.join(LOG, "vend_noread_impl.py")), feature="vend_noread.goethe")
        self.assertEqual(code, 0, res)
        self.assertEqual((res["exhaustive"], res["cases"]), (4, 120004), res)

    def test_a_value_may_be_named_like_a_parameter(self):
        # 값은 이름 붙은 인자로 오므로, 앞의 인자를 위치로만 받으면(/) 값의 이름이 event 나 self 여도 받는다
        fs = files(VEND)
        fs["vending.goethe"] = fs["vending.goethe"].replace("coin: Coin", "event: Coin")
        fs["vend_table.goethe"] = re.sub(r"\bcoin\b", "event", fs["vend_table.goethe"])
        impl = IMPL.replace("REFUND", "True").replace('values["coin"]', 'values["event"]')
        code, res = test_impl(fs, impl)
        self.assertEqual(code, 1, res)
        self.assertIn("multiple values for argument 'event'", res["mismatch"]["params"]["actual"])
        impl = impl.replace("def handle(self, event, machine, **values):", "def handle(self, event, machine, /, **values):")
        code, res = test_impl(fs, impl)
        self.assertEqual(code, 0, res)

    def test_numbers_sent_as_words_are_quoted(self):
        impl = IMPL.replace("REFUND", "True").replace('{"amount": total - PRICE}', '{"amount": str(total - PRICE)}')
        code, res = test_impl(files(VEND), impl)
        self.assertEqual(code, 1, res)
        self.assertRegex(res["mismatch"]["params"]["actual"], r'ChangeGiven\(m1, amount: "\d+"\)')



class SubjectOnlyOutputs(unittest.TestCase):
    """진술이 대상만 정해 내보내는 사건(7열 행이나 if broken 이 내보내는 어휘에 없는 사건. 여섯 열의 행은 1단계의 사부터 오류)을 모델은
    (사건, 인스턴스)로 내보낸다. 2판의 로그와 구현이 다른 인자나 값까지 실어도 사건과 대상으로 견준다(독립 검토)."""

    def test_undeclared_output_of_a_row_matches_by_subject(self):
        feat = fixture(os.path.join(LOG, "vend_watch.goethe"))
        feat = feat.replace("| ChangeGiven(amount: machine.credit)                                        |",
                            "| ChangeGiven(amount: machine.credit), Beep()                                |")
        feat = feat.replace("emitted  : Vended, ChangeGiven", "emitted  : Vended, ChangeGiven, Beep")
        self.assertIn("Beep()", feat)
        log = [rec(1, 0, "in", "Insert", machine="m1", coin=500), rec(2, 9, "in", "Refund", machine="m1"),
               rec(3, 9, "out", "ChangeGiven", machine="m1", amount=500)]
        code, res = monitor(files(VEND, **{"vw.goethe": feat, "x.jsonl": lines(*log, rec(4, 9, "out", "Beep",
                                                                                           machine="m1"))}),
                            feature="vw.goethe")
        self.assertEqual((code, res["findings"]), (0, []), res)
        # 대상의 이름 하나가 아니면 예전처럼 어떤 기대와도 맞지 않는다(진술에 없는 출력과 빠진 출력)
        code, res = monitor(files(VEND, **{"vw.goethe": feat, "x.jsonl": lines(*log, rec(4, 9, "out", "Beep"))}),
                            feature="vw.goethe")
        self.assertEqual(sorted(f["code"] for f in res["findings"]), ["missing-output", "unexpected-output"], res)

    def test_entity_argument_output_matches_in_full(self):
        """예전(6칸 행)의 pay_table 은 대상만 정해 Paid 를 내보내 (사건, 인스턴스)로 견주었다. 1단계의 사에서 7칸 행으로 옮겨
        Paid(bank: machine.bank)를 온전히 내보내므로, 기계의 은행이 아닌 은행을 실은 줄은 맞지 않는다."""
        fs = {name: fixture(os.path.join(LOG, name)) for name in ("pay.goethe", "pay_table.goethe", "pay.world")}

        def watch(*recs):
            return monitor(dict(fs, **{"x.jsonl": lines(*recs)}), feature="pay_table.goethe", world="pay.world")
        code, res = watch(rec(1, 0, "in", "Insert", machine="m1"), rec(2, 0, "out", "Paid", machine="m1", bank="b1"))
        self.assertEqual((code, res["findings"]), (0, []), res)
        code, res = watch(rec(1, 0, "in", "Insert", machine="m1"), rec(2, 0, "out", "Paid", machine="m1"))
        self.assertEqual((code, res["errors"][0]["params"]["why"]), (2, "args-keys"), res)   # 인자는 모두 싣는다
        code, res = watch(rec(1, 0, "in", "Insert", machine="m1"), rec(2, 0, "out", "Paid", machine="m2", bank="b1"))
        self.assertEqual(sorted(f["code"] for f in res["findings"]), ["missing-output", "unexpected-output"], res)
        fs["pay.world"] = fs["pay.world"].replace("  bank b1: name Main\n", "  bank b1: name Main\n  bank b2: name Side\n")
        code, res = watch(rec(1, 0, "in", "Insert", machine="m1"), rec(2, 0, "out", "Paid", machine="m1", bank="b2"))
        self.assertEqual(sorted(f["code"] for f in res["findings"]), ["missing-output", "unexpected-output"], res)

    def test_statement_values_are_still_compared_in_full(self):
        # 7열 행이 값을 정해 내보내면 (사건, 인스턴스)로 물러서지 않는다
        log = lines(rec(1, 0, "in", "Insert", machine="m1", coin=1000), rec(2, 0, "in", "Insert", machine="m1", coin=1000),
                    rec(3, 0, "out", "Vended", machine="m1"), rec(4, 0, "out", "ChangeGiven", machine="m1", amount=400))
        code, res = monitor(files(VEND, **{"x.jsonl": log}))
        self.assertEqual(sorted(f["code"] for f in res["findings"]), ["missing-output", "unexpected-output"], res)

    def test_implementation_alert_with_a_value(self):
        # if broken 이 내보내는 경보 Beep(machine, loud: yes or no)는 진술이 대상만 정한다. 구현은 값을 실어도, 싣지 않아도
        # 맞고, 꼴이 틀린 값(예·아니오 값에 true)은 어긋남이다
        fs = files(VEND)
        fs["vending.goethe"] += "event Beep(machine, loud: yes or no)\n"
        fs["vend_table.goethe"] = fs["vend_table.goethe"].replace("assumes\n  none\n", (
            "assumes\n  A1  Refund: only after Insert, at most 1 in total\n      if broken: drop, emit Beep\n"
            "      requires monitored\n"), 1).replace("emitted  : Vended, ChangeGiven", "emitted  : Vended, ChangeGiven, Beep", 1)
        impl = fixture(os.path.join(LOG, "vend_impl.py"))
        impl = impl.replace(
            '        self.credit = {m: f.get("credit", 0) for m, f in machines.items()}\n',
            '        self.credit = {m: f.get("credit", 0) for m, f in machines.items()}\n'
            '        self.inserts = {m: 0 for m in machines}\n'
            '        self.refunds = {m: 0 for m in machines}\n').replace(
            '        if event == "Insert":\n            total',
            '        if event == "Refund":\n'
            '            if self.inserts[machine] == 0 or self.refunds[machine] >= 1:\n'
            '                return [("Beep", machine, BEEP)]\n'
            '            self.refunds[machine] += 1\n'
            '        if event == "Insert":\n'
            '            self.inserts[machine] += 1\n'
            '            total')
        self.assertIn("BEEP", impl)
        self.assertIn("A1  Refund", fs["vend_table.goethe"])
        for beep, code in (('{"loud": "yes"}', 0), ("", 0), ('{"loud": True}', 1), ('"zzz", 42', 1), ('"zzz"', 1)):
            got, res = test_impl(fs, impl.replace("BEEP" if beep else ", BEEP", beep))
            self.assertEqual(got, code, (beep, res))
        got, res = test_impl(fs, impl.replace("BEEP", '{"loud": True}'))
        self.assertIn("Beep(m1, loud: True (수나 글이 아닌 객체))", res["mismatch"]["params"]["actual"])      # C-108(55-3)까지는 loud: true 였다

    def test_implementation_outputs_carry_only_declared_arguments(self):
        # 7열 행이 내보내는 Vended(machine)는 선언에 다른 인자도 값도 없어 온전한 꼴이 (사건, 인스턴스)다. 구현이 더
        # 실으면 2판의 줄의 args 의 키가 틀린 것처럼 어긋남이다(독립 검토의 두 번째 바퀴)
        impl = fixture(os.path.join(LOG, "vend_impl.py"))
        self.assertIn('("Vended", machine)', impl)
        for extra in (', "m9", 42', ', {"amount": 999}', ', "zzz"'):
            code, res = test_impl(files(VEND), impl.replace('("Vended", machine)', '("Vended", machine%s)' % extra))
            self.assertEqual(code, 1, (extra, res))
            self.assertIn("Vended(m1, ", res["mismatch"]["params"]["actual"])

    def test_events_the_log_cannot_carry_are_compared_as_stated(self):
        # 2판이 아직 읽지 않는 사건(첫 엔티티 인자가 대상이 아닌 Owed(bank, order))을 if broken 이 내보내면 구현은 진술의 꼴
        # (사건, 인스턴스) 그대로 돌려준다(세 번째 바퀴. 가장 좁은 꼴). 목록의 항목을 싣는 Held(order, line)은 1단계의 사부터
        # 2판이 항목을 읽으므로(S-4), 항목의 필드 값을 그 꼴대로 모두 실은 것도 (사건, 인스턴스)로 견준다. 전에는 효과가 있는
        # Reserved 로 보았으나, 그런 사건은 if broken 이 내보내지 못한다(결정 426)
        fs = files(PANTRY)
        fs["pantry.goethe"] = fs["pantry.goethe"].replace("event Reset(order)\n", (
            "event Reset(order)\nevent Poke(order)\nevent Held(order, line)\nentity Bank\n  name : one of Main, Side\nevent Owed(bank, order)\n"), 1)
        fs["pantry.world"] += "\nbank b1: name Main\n"
        base = fs["pick_table.goethe"].replace("  received : Place, Reset\n", "  received : Place, Reset, Poke\n", 1) \
            .replace("  requires checked\n", "  | 6 | Draft, Placed | Poke | ignored |\n  requires checked\n", 1)
        impl = (
            "class Service:\n"
            "    def __init__(self, world):\n"
            "        self.orders = world['entities']['Order']\n"
            "        self.state = {o: 'Draft' for o in self.orders}\n"
            "        self.picked = {o: f.get('picked', 0) for o, f in self.orders.items()}\n"
            "        self.reserved = {s: f.get('reserved', 0) for s, f in world['entities']['Stock'].items()}\n"
            "        self.places = {o: 0 for o in self.orders}\n"
            "        self.pokes = {o: 0 for o in self.orders}\n\n"
            "    def handle(self, event, order, /, **values):\n"
            "        lines = self.orders[order]['lines']\n"
            "        if event == 'Poke':\n"
            "            if self.places[order] == 0 or self.pokes[order] >= 1:\n"
            "                return [ALERT]\n"
            "            self.pokes[order] += 1\n"
            "            return []\n"
            "        if event == 'Place':\n"
            "            self.places[order] += 1\n"
            "            if self.state[order] != 'Draft':\n"
            "                return []\n"
            "            total = sum(q for _, q in lines)\n"
            "            if self.picked[order] + total > 9:\n"
            "                return []\n"
            "            self.picked[order] += total\n"
            "            for s, q in lines:\n"
            "                self.reserved[s] += q\n"
            "            self.state[order] = 'Placed'\n"
            "            return [('Reserved', order, s, q) for s, q in lines] + [('OrderPlaced', order, {'count': total})]\n"
            "        if event == 'Reset' and self.state[order] == 'Placed':\n"
            "            self.state[order] = 'Draft'\n"
            "        return []\n\n"
            "    def observe(self):\n"
            "        return {'Order.state': dict(self.state), 'Order.picked': dict(self.picked),\n"
            "                'Stock.reserved': dict(self.reserved)}\n")
        for event, cases in (("Held", (("(EV, order)", 0), ("(EV, order, 'A', 2)", 0), ("(EV, order, 'zzz')", 1),
                                       ("(EV, order, 'A', 'x')", 1), ("(EV, order, 2, 'A')", 1))),
                             ("Owed", (("(EV, order)", 0), ("(EV, order, 'b1')", 1), ("(EV, 'b1', order)", 1)))):
            fs["pick_table.goethe"] = base.replace("assumes\n  none\n", (
                "assumes\n  A1  Poke: only after Place, at most 1 in total\n      if broken: drop, emit %s\n"
                "      requires monitored\n" % event), 1)
            fs["pick_table.goethe"] = fs["pick_table.goethe"].replace("emitted  : ", f"emitted  : {event}, ", 1)
            self.assertIn("emit " + event, fs["pick_table.goethe"])
            self.assertIn("Poke", fs["pick_table.goethe"])
            for alert, code in cases:
                got, res = test_impl(fs, impl.replace("ALERT", alert.replace("EV", repr(event))), feature="pick_table.goethe",
                                     world="pantry.world")
                self.assertEqual(got, code, (event, alert, res))

    def test_implementation_outputs_fall_back_to_the_subject(self):
        sys.path.insert(0, conformance.PROTOTYPE)
        from types import SimpleNamespace
        from goethe_lang.impl import same
        from goethe_lang.ir import NV, NumType
        # 1단계의 사부터 다른 엔티티 인자는 범위의 인스턴스여야 하고 값은 그 타입의 값이어야 한다(impl.short 의 in_type)
        vocab = SimpleNamespace(events={"CreditAdded": {"params": ["machine"], "values": [{"name": "amount", "type": "Won"}]},
                                        "Paid": {"params": ["machine", "bank"], "values": []},
                                        "Vended": {"params": ["machine"], "values": []},
                                        "Sent": {"params": ["machine", "bank", "shop"], "values": []},
                                        "Owed": {"params": ["bank", "machine"], "values": []}},
                                subject="Machine", entities={},
                                types={"Won": NumType("Won", None, 0, 3000, 1, None, None)}, bool_types=set(), enum_types={},
                                names=SimpleNamespace(lookups={"machine": "Machine", "bank": "Bank", "shop": "Shop"}))
        world = SimpleNamespace(ents={"Machine": {"m1": {}}, "Bank": {"b1": {}}, "Shop": {"s1": {}}})
        model = SimpleNamespace(valued=True, vocab=vocab, world=world)
        full = ("CreditAdded", "m1", NV("amount", 5))
        self.assertTrue(same(model, Counter([("CreditAdded", "m1")]), [full]))
        self.assertTrue(same(model, Counter([("Paid", "m1")]), [("Paid", "m1", "b1")]))
        # 선언된 인자와 값을 모두, 그 꼴로 실은 것만 (사건, 인스턴스)로 견준다
        self.assertFalse(same(model, Counter([("Vended", "m1")]), [("Vended", "m1", "m9", 42)]))
        self.assertFalse(same(model, Counter([("Paid", "m1")]), [("Paid", "m1", "b1", "zzz")]))
        self.assertFalse(same(model, Counter([("Paid", "m1")]), [("Paid", "m1", 7)]))
        self.assertFalse(same(model, Counter([("Paid", "m1")]), [("Paid", "m1", "b9")]))     # 범위에 없는 인스턴스
        self.assertFalse(same(model, Counter([("CreditAdded", "m1")]), [("CreditAdded", "m1", NV("amount", 5000))]))  # 한계 밖
        self.assertFalse(same(model, Counter([("CreditAdded", "m1")]), [("CreditAdded", "m1", ("amount", 5))]))
        self.assertFalse(same(model, Counter([("CreditAdded", "m1")]), [("CreditAdded", "m1", NV("coin", 5))]))
        self.assertTrue(same(model, Counter([("Sent", "m1")]), [("Sent", "m1", "b1", "s1")]))
        self.assertFalse(same(model, Counter([("Sent", "m1")]), [("Sent", "m1", "b1")]))      # 선언된 인자가 빠짐
        # 첫 엔티티 인자가 대상이 아닌 사건은 2판이 읽지 않으므로 물러서지 않는다(세 번째 바퀴)
        self.assertTrue(same(model, Counter([("Owed", "m1")]), [("Owed", "m1")]))
        for got in (("Owed", "m1", "b1"), ("Owed", "b1", "m1"), ("Owed", "m1", "b1", "m1")):
            self.assertFalse(same(model, Counter([("Owed", "m1")]), [got]), got)
        self.assertTrue(same(model, Counter([full]), [full]))
        self.assertFalse(same(model, Counter([full]), [("CreditAdded", "m1", NV("amount", 6))]))
        self.assertFalse(same(model, Counter([("CreditAdded", "m1")]), [full, full]))
        self.assertFalse(same(model, Counter([("Beep", "m1")]), [("Beep", "m1", "x")]))   # 어휘에 없는 사건
        # 값을 다루지 않는 기능은 예전처럼 돌려준 꼴 그대로 견준다
        self.assertFalse(same(SimpleNamespace(valued=False, vocab=vocab), Counter([("Paid", "m1")]),
                              [("Paid", "m1", "b1")]))


class OldFormLogs(unittest.TestCase):
    """대상이나 키의 이름이 2판의 키(v, seq, t …)와 겹쳐도 판정은 그대로다(독립 검토). 1단계의 사부터 grammar 2 의 기능은
    2판의 줄만 받으므로, 옛 꼴의 키를 갖춘 줄을 "v" 가 있어도 옛 꼴로 읽던 규칙은 이전 도구에만 남는다
    (tests/test_c37_migrate.py). 옛 꼴의 기능에 기대던 두 시험(test_an_extra_key_named_v, test_an_item_field_named_v)은 거두었다."""

    def result(self, fs, feature, world, log):
        code, res = monitor(fs, feature=feature, world=world, log=log)
        return code, res.get("received"), res.get("sent"), [f["code"] for f in res.get("findings", [])], \
            res.get("exercised")

    def test_a_subject_named_v(self):
        src = os.path.join(HERE, "fixtures", "approval")
        edits = (("Document.state", "V.state"), ("entity Document", "entity V"),
                 ("for every document in documents", "for every v in vs"), ("(document)", "(v)"),
                 ("document.state", "v.state"), ("  document ", "  v "), ('"document"', '"v"'))
        for log, code in (("approval_ok.jsonl", 0), ("approval_late.jsonl", 1)):
            fs = {name: fixture(os.path.join(src, name)) for name in ("approval.goethe", "approve_doc.goethe",
                                                                      "small.world", log)}
            want = self.result(fs, "approve_doc.goethe", "small.world", log)
            for old, new in edits:
                fs = {name: t.replace(old, new) for name, t in fs.items()}
            self.assertIn('"v": "d1"', fs[log])
            self.assertEqual(self.result(fs, "approve_doc.goethe", "small.world", log), want)
            self.assertEqual(want[0], code, want)

    def test_a_valued_feature_with_a_subject_named_like_a_key(self):
        # 사건의 값을 다루는 기능은 2판의 줄만 받으므로, 대상의 소문자 이름이 2판의 키(v, seq, t …)여도 2판으로 읽는다
        # (독립 검토의 두 번째 바퀴)
        fs = files(VEND, **{"vend_watch.goethe": fixture(os.path.join(LOG, "vend_watch.goethe")),
                            "x.jsonl": fixture(os.path.join(LOG, "vend_ok.jsonl"))})
        want = self.result(fs, "vend_watch.goethe", "vending.world", "x.jsonl")
        self.assertEqual(want[0], 0, want)
        for name in ("V", "Seq", "T", "Event"):
            low = name.lower()
            got = {f: t.replace('"machine"', '"%s"' % low) if f.endswith(".jsonl") else
                   t.replace("machines", low + "s").replace("Machine", name).replace("machine", low)
                   for f, t in fs.items()}
            self.assertIn('"args": {"%s": "m1"' % low, got["x.jsonl"])
            self.assertEqual(self.result(got, "vend_watch.goethe", "vending.world", "x.jsonl"), want, name)


BOUND = os.path.join(HERE, "fixtures", "c42", "bound", "bound.world")


def bound_files(log):
    """결정 188 의 시험 자료: bound Machine.credit 1000 의 범위와, Insert 마다 credit 에 500 을 더하는 VendBound."""
    return {"purse.goethe": fixture(os.path.join(LOG, "purse.goethe")),
            "vend_bound.goethe": fixture(os.path.join(LOG, "vend_bound.goethe")),
            "bound.world": fixture(BOUND), "x.jsonl": log}


def inserts(n, last="CreditAdded", old=False):
    """Insert 와 그 CreditAdded 를 n 번. 셋째 걸음부터 credit 이 bound 1000 을 넘는다. last 가 None 이면 마지막 출력을 뺀다."""
    out = []
    for i in range(n):
        for d, e in (("in", "Insert"), ("out", "CreditAdded" if i < n - 1 else last)):
            if e is None:
                continue
            seq = len(out) + 1
            out.append({"t": i * 20, "dir": d, "event": e, "machine": "m1"} if old
                       else rec(seq, i * 20, d, e, machine="m1"))
    return lines(*out)


def run_many(fs, *cmds):
    """한 임시 폴더에서 명령을 차례로 돌리고 마지막 명령의 (종료 코드, 출력)을 돌려준다."""
    d = tempfile.mkdtemp(prefix="goethe-c37-log-")
    try:
        for name, t in fs.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(t)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        for argv in cmds:
            p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv),
                               cwd=d, capture_output=True, text=True, encoding="utf-8", env=env)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, True)


class BeyondBound(unittest.TestCase):
    """결정 188: monitor 는 범위의 bound 를 넘은 로그를 끊지 않고 끝까지 대조하고, 상태가 bound 를 넘은 받은 사건의 수를
    출력과 audit 에 적는다. bound 를 넘지 않은 로그의 출력은 예전과 같다."""

    def watch(self, log, json_out=True):
        argv = ["monitor", "vend_bound.goethe", "x.jsonl", "--world", "bound.world"] + (["--json"] if json_out else [])
        code, out = run(bound_files(log), *argv)
        return code, (json.loads(out) if json_out else out)

    def test_steps_beyond_the_bound_are_counted(self):
        code, res = self.watch(inserts(4))      # credit 500, 1000, 1500, 2000: 셋째와 넷째 걸음이 넘음
        self.assertEqual(code, 0, res)
        self.assertEqual((res["received"], res["beyond_bound"]), (4, 2))
        self.assertEqual(res["evidence"]["statements"], ["W1"])
        code, out = self.watch(inserts(4), json_out=False)
        self.assertEqual(out.splitlines()[2], "  bound 를 넘은 걸음 2개를 진술과 대조함", out)
        self.assertEqual(out.count("bound 를 넘은"), 1, out)

    def test_logs_within_the_bound_are_unchanged(self):
        log = fixture(os.path.join(LOG, "bound_under.jsonl"))   # credit 500, 1000: bound 를 넘지 않음
        self.assertEqual(log, inserts(2))
        code, res = self.watch(log)
        self.assertEqual(code, 0, res)
        self.assertEqual(res["beyond_bound"], 0)        # 결과의 형식 4부터 키는 늘 있다(1단계의 사)
        code, out = self.watch(log, json_out=False)
        self.assertNotIn("bound 를 넘은", out)

    def test_the_log_is_not_cut_at_the_bound(self):
        # 넷째 걸음의 출력이 빠진 것은 bound 를 넘은 뒤의 일이어도 위반이다. 넘은 걸음도 그대로 센다
        code, res = self.watch(inserts(4, last=None))
        self.assertEqual(code, 1, res)
        self.assertEqual([f["code"] for f in res["findings"]], ["missing-output"])
        self.assertEqual(res["beyond_bound"], 2)

    def test_old_form_logs_are_refused(self):
        # 1단계의 사부터 옛 꼴의 로그는 세지 않고 첫 줄에서 오류다. 예전에는 옛 꼴도 bound 를 넘은 걸음을 셌다.
        # 옛 꼴의 기능(grammar 1)에 bound 가 없던 시험은 옛 꼴의 기능이 오류가 되어 거두었다(test_v2_needs_a_grammar_2_feature)
        code, res = self.watch(inserts(4, old=True))
        self.assertEqual(code, 2, res)
        self.assertEqual((res["errors"][0]["code"], res["errors"][0]["params"]["why"]), ("log-syntax", "old"))

    def test_audit_lists_the_steps_beyond_the_bound(self):
        base = ["vend_bound.goethe", "--world", "bound.world"]
        cmds = (["check"] + base, ["monitor", "vend_bound.goethe", "x.jsonl", "--world", "bound.world"])
        code, out = run_many(bound_files(inserts(4)), *cmds, ["audit"] + base + ["--json"])
        self.assertEqual(json.loads(out)["reliance"]["log_edges"], [{"log": "x.jsonl", "count": 2}], out)
        code, out = run_many(bound_files(inserts(4)), *cmds, ["audit"] + base)
        self.assertIn("            x.jsonl: bound 를 넘은 걸음 2개를 진술과 대조함\n", out)
        code, out = run_many(bound_files(inserts(2)), *cmds, ["audit"] + base + ["--json"])
        self.assertEqual(json.loads(out)["reliance"]["log_edges"], [])     # 형식 4부터 키는 늘 있다(1단계의 사)


if __name__ == "__main__":
    unittest.main()
