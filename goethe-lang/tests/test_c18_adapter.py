# -*- coding: utf-8 -*-
"""C-18 어댑터 프로토콜: Python 이 아닌 구현과 기록 형식 2판의 줄을 주고받는 표준 입출력 JSON 줄 프로토콜 jsonl 2.

  cd goethe-lang
  python3 -m unittest tests.test_c18_adapter

작업 문서(docs/work/claude-code.md)의 C-18 할 일 넷을 본다. 1 프로토콜(reset, handle, observe. design.md §11,
docs/adapter-protocol.md), 2 검사기 쪽 클라이언트(prototype/goethe_lang/adapter.py. test --impl 이 .py 가 아닌 파일이면
씀), 3 어댑터 적합성 키트(tools/adapter_kit.py), 4 Python 이 아닌 예시 구현(adapters/cart_quantity.js, Node.js).
시험 자료는 장바구니 수량(docs/proposals/goethe-2-examples/basket/)과 그 어댑터 tests/fixtures/c18/cart_adapter 다. 어댑터는
Python 으로 썼지만 파일 이름이 .py 가 아니라 검사기가 프로그램으로 실행한다. 환경 변수 C18_BUG 로 결함을 일부러 낸다.
출력째로 지키는 것은 적합성 사례 c18-* 다. Node.js 가 없으면 4의 시험은 건너뛴다.
"""
import contextlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

from tests import conformance

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)
BASKET = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples", "basket")
FIX = os.path.join(HERE, "fixtures", "c18")
ADAPTER = os.path.join(FIX, "cart_adapter")
PY_IMPL = os.path.join(HERE, "fixtures", "c44", "impl", "cart_impl.py")
NODE_EXAMPLE = os.path.join(GOETHE_LANG, "adapters", "cart_quantity.js")
DOC = os.path.join(GOETHE_LANG, "docs", "adapter-protocol.md")
NODE = shutil.which("node")

sys.path.insert(0, os.path.join(GOETHE_LANG, "tools"))
import adapter_kit  # noqa: E402

sys.path.insert(0, conformance.PROTOTYPE)
from goethe_lang import adapter, impl  # noqa: E402
from goethe_lang.lint import load  # noqa: E402
from goethe_lang.model import Model  # noqa: E402


class Base(unittest.TestCase):
    """장바구니 수량의 진술과 어댑터를 임시 폴더에 두고 검사기를 돌린다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c18-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        for fn in ("basket.goethe", "cart_quantity.goethe", "basket.world"):
            shutil.copy(os.path.join(BASKET, fn), self.dir)
        shutil.copy(ADAPTER, self.dir)
        shutil.copy(PY_IMPL, self.dir)

    def goethe(self, *argv, bug="", prog=None):
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", C18_BUG=bug)
        p = subprocess.run([sys.executable] + (prog or [os.path.join(conformance.PROTOTYPE, "goethe.py")]) + list(argv),
                           cwd=self.dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=300)
        return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")

    def judge(self, impl="cart_adapter", bug="", walks=30):
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", impl, "--world", "basket.world",
                                     "--walks", str(walks), "--json", bug=bug)
        res = json.loads(out)
        self.assertEqual(res["exit"], code, err)
        return res, err

    def mismatch(self, bug, walks=30):
        res, _ = self.judge(bug=bug, walks=walks)
        self.assertEqual(res["exit"], 1, res)
        m = res["mismatch"]
        return m["trace"], m["params"]["actual"]


class Client(Base):
    """할 일 2: 검사기 쪽 클라이언트. test --impl 이 .py 로 끝나지 않는 파일이면 그 파일을 실행해 프로토콜로 주고받는다."""

    def test_adapter_is_judged_like_the_python_implementation(self):
        """같은 일을 하는 Python 클래스(c44 의 cart_impl.py)와 어댑터는 같은 건수를 대조해 통과한다. 증거는 어댑터 파일의
        해시에 묶인다."""
        a, _ = self.judge("cart_adapter", walks=50)
        b, _ = self.judge("cart_impl.py", walks=50)
        self.assertEqual((a["exit"], b["exit"]), (0, 0), (a, b))
        for k in ("states", "exhaustive", "walks", "length", "random", "cases"):
            self.assertEqual(a[k], b[k], k)
        self.assertEqual(a["impl"], "cart_adapter")
        self.assertIn("cart_adapter@", a["evidence"]["detail"])

    def test_behaviour_mismatch_has_the_shortest_scenario(self):
        trace, actual = self.mismatch("total")
        self.assertEqual(trace, [["Add", "c1", {"amount": 1}]])
        self.assertEqual(actual, "emits Updated(c1, quantity: 1, total: 2000)")

    def test_protocol_violations_are_mismatches_of_that_step(self):
        """프로토콜을 어긴 답은 그 걸음의 불일치이고 어긴 까닭을 적는다. 첫 걸음에서 어기는 결함들이다."""
        cases = {
            "seq": "handle 의 답의 1번째 줄: seq 는 받은 줄의 seq 에 이어 1 이어야 합니다(받은 값: 2)",
            "t": "handle 의 답의 1번째 줄: t 는 받은 줄의 t 0 와(과) 같아야 합니다(받은 값: 1)",
            "dir": "handle 의 답의 1번째 줄: 내보낸 사건의 줄의 dir 은 out 이어야 합니다",
            "json": "handle 의 답이 JSON 객체 한 줄이 아닙니다(받은 줄: \"handled Add\")",
            "stdout": "handle 의 답이 JSON 객체 한 줄이 아닙니다(받은 줄: \"debug: Add\")",
            "keys": "handle 의 답은 키 v, op, records 을(를) 가져야 합니다(받은 키: v, op, records, count)",
            "op": "handle 의 답의 op 는 handle 이어야 합니다(받은 값: \"Handle\")",
            "v": "handle 의 답의 v 는 2 여야 합니다(받은 값: 1)",
            "records": "handle 의 답의 records 는 내보낸 사건의 줄의 목록이어야 합니다",
            "state": "observe 의 답의 state 는 '<엔티티>.<필드>' 를 열쇠로 하는 사전이어야 합니다",
            "subject-only": "handle 의 답의 1번째 줄: 사건 Updated 의 args 는 cart, quantity, total 을(를) 가져야 합니다"
                            "(받은 키: cart)",
            "string-number": "handle 의 답의 1번째 줄: 사건 Updated 의 quantity 은(는) 가장 작은 단위로 센 정수 이어야 "
                             "합니다(받은 값: \"1\")",
        }
        for bug, why in cases.items():
            with self.subTest(bug=bug):
                trace, actual = self.mismatch(bug)
                self.assertEqual(trace, [["Add", "c1", {"amount": 1}]])
                self.assertEqual(actual, "어댑터가 프로토콜 jsonl 2 를 어겼습니다: " + why)

    def test_json_constants_outside_json_are_refused(self):
        """NaN 과 Infinity 는 JSON 이 아니다(Python 의 json 은 받지만 프로토콜은 받지 않음)."""
        _, actual = self.mismatch("nan")
        self.assertTrue(actual.startswith("어댑터가 프로토콜 jsonl 2 를 어겼습니다: observe 의 답이 JSON 객체 한 줄이 "
                                          "아닙니다"), actual)

    def test_observed_values_keep_their_kind(self):
        """관찰한 값은 꼴까지 견준다. 수 필드의 1.0 은 1 이 아니다(결정 193의 꼴. Python 클래스는 예전처럼 같은 값으로 봄)."""
        _, actual = self.mismatch("float")
        self.assertEqual(actual, "사건은 같지만 상태가 다릅니다: Cart.quantity {'c1': 1.0}")

    def test_more_observed_keys_than_the_feature_reads_are_ignored(self):
        """진술이 보지 않는 열쇠를 더 돌려주어도 된다(같은 어댑터가 여러 기능을 구현할 수 있음. Python 클래스와 같음)."""
        res, _ = self.judge(bug="extra-state")
        self.assertEqual(res["exit"], 0, res)

    def test_undeclared_output_is_an_unexpected_output(self):
        trace, actual = self.mismatch("beep")
        self.assertEqual(trace, [["Clear", "c1"]])
        self.assertEqual(actual, "emits Beep(c1), Updated(c1, quantity: 0, total: 0)")

    def test_exiting_adapter_gives_the_shortest_scenario(self):
        """대조하다 끝난 어댑터는 새 프로세스에 하나씩 다시 넣어 끝나게 한 가장 짧은 시나리오를 찾는다."""
        trace, actual = self.mismatch("exit-clear")
        self.assertEqual(trace, [["Add", "c1", {"amount": 2}], ["Add", "c1", {"amount": 2}], ["Clear", "c1"]])
        self.assertEqual(actual, "구현의 프로세스가 끝났습니다 (종료 코드 3)")

    def test_adapters_that_cannot_start_are_load_errors(self):
        res, _ = self.judge(bug="exit-start")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-load"])
        self.assertTrue(res["errors"][0]["message"].endswith("구현의 프로세스가 끝났습니다 (종료 코드 4)"), res)
        res, _ = self.judge(bug="reset")
        self.assertEqual(res["exit"], 2)
        self.assertIn("reset 의 답은 키 v, op 을(를) 가져야 합니다(받은 키: v, op, ready)", res["errors"][0]["message"])
        path = os.path.join(self.dir, "cart_adapter")
        os.chmod(path, os.stat(path).st_mode & ~(stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH))
        res, _ = self.judge()
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-load"])
        self.assertIn("실행하지 못했습니다(PermissionError", res["errors"][0]["message"])
        self.assertIn("어댑터 프로그램은 실행 권한과 첫 줄의 #! 이 있어야 합니다", res["errors"][0]["message"])

    def test_time_limit(self):
        """답하지 않는 어댑터는 시간 제한에서 멈춘다(implhost 의 구현과 같음). 제한을 2초로 줄여 본다."""
        with open(os.path.join(self.dir, "short.py"), "w", encoding="utf-8") as fh:
            fh.write(f"import sys\nsys.path.insert(0, {conformance.PROTOTYPE!r})\nimport goethe_lang.impl as impl\n"
                     "impl.IMPL_TIMEOUT = 2\nimport goethe\nsys.exit(goethe.main(sys.argv[1:]))\n")
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world",
                                     "basket.world", "--json", bug="hang", prog=["short.py"])
        self.assertEqual(code, 2, err)
        res = json.loads(out)
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-timeout"])
        self.assertIn("2초", res["errors"][0]["message"])

    def test_standard_error_passes_through(self):
        """어댑터의 표준 오류는 검사기의 표준 오류로 그대로 나가고 판정에 닿지 않는다(--json 의 출력도 깨지지 않음)."""
        res, err = self.judge(bug="stderr")
        self.assertEqual(res["exit"], 0, res)
        self.assertIn("handle Add\n", err)

    def test_audit_reruns_the_adapter(self):
        """감사는 test 를 별도 프로세스로 다시 돌려 어댑터의 tested 증거를 다시 만들고, 어댑터 파일이 바뀌면 무효로 한다."""
        res, _ = self.judge()
        self.assertEqual(res["exit"], 0, res)
        code, out, err = self.goethe("audit", "cart_quantity.goethe", "--world", "basket.world")
        self.assertIn("[tested 1830 cases, cart_adapter@", out, err)
        with open(os.path.join(self.dir, "cart_adapter"), "a", encoding="utf-8") as fh:
            fh.write("# 바뀜\n")
        code, out, err = self.goethe("audit", "cart_quantity.goethe", "--world", "basket.world")
        self.assertIn("tested 증거를 무효로 처리했습니다: 구현 cart_adapter 이(가) 테스트한 뒤에 바뀌었습니다", out)

    def test_python_files_still_load_as_classes(self):
        """.py 로 끝나는 파일은 예전처럼 implhost 가 클래스를 불러온다(실행 권한이 없어도 됨)."""
        self.assertFalse(adapter.is_adapter("cart_impl.py"))
        self.assertTrue(adapter.is_adapter("cart_adapter"))
        self.assertTrue(adapter.is_adapter("cart_quantity.js"))
        res, _ = self.judge("cart_impl.py")
        self.assertEqual(res["exit"], 0, res)


class Lines(unittest.TestCase):
    """할 일 1: 주고받는 줄. reset 부터 다음 reset 까지 주고받은 사건의 줄은 monitor 가 읽는 2판의 로그 하나다."""

    def setUp(self):
        vocab, feat, world, _ = load(os.path.join(BASKET, "cart_quantity.goethe"), os.path.join(BASKET, "basket.world"))
        self.model = Model(vocab, feat, world)
        self.ch = adapter.Channel(ADAPTER)
        self.addCleanup(self.ch.close)
        self.session = adapter.Session(self.ch, self.model)
        self.session.reset({"Cart": {"c1": {"quantity": 0}}})

    def test_received_line_carries_every_declared_value(self):
        """받은 줄의 args 는 대상 인자와 사건이 선언한 값을 모두 이름으로 싣고, 첫 seq 는 0, t 는 0 이다."""
        got, obs, sent, records = self.session.handle(["Add", "c1", {"amount": 2}])
        self.assertEqual(sent, {"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Add",
                                "args": {"cart": "c1", "amount": 2}})
        self.assertEqual(records, [{"v": 2, "seq": 1, "t": 0, "dir": "out", "event": "Updated",
                                    "args": {"cart": "c1", "quantity": 2, "total": 6000}}])
        self.assertEqual(obs, {"Cart.quantity": {"c1": 2}})
        got, obs, sent, records = self.session.handle(["Clear", "c1"])
        self.assertEqual((sent["seq"], records[0]["seq"]), (2, 3))

    def test_a_session_is_a_record_format_2_log(self):
        """주고받은 줄을 차례로 적으면 monitor 가 위반 없이 읽는다(프로토콜의 줄이 2판의 줄 그대로라는 것)."""
        lines = []
        for x in (["Add", "c1", {"amount": 2}], ["Add", "c1", {"amount": 2}], ["Add", "c1", {"amount": 2}],
                  ["Remove", "c1", {"amount": 1}], ["Clear", "c1"]):
            _, _, sent, records = self.session.handle(x)
            lines += [sent] + records
        d = tempfile.mkdtemp(prefix="goethe-c18-log-")
        self.addCleanup(shutil.rmtree, d, True)
        for fn in ("basket.goethe", "cart_quantity.goethe", "basket.world"):
            shutil.copy(os.path.join(BASKET, fn), d)
        with open(os.path.join(d, "x.jsonl"), "w", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(x) + "\n" for x in lines))
        p = subprocess.run([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py"), "monitor",
                            "cart_quantity.goethe", "x.jsonl", "--world", "basket.world", "--json"],
                           cwd=d, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        res = json.loads(p.stdout.decode("utf-8"))
        self.assertEqual((res["exit"], res["findings"], res["received"], res["sent"]), (0, [], 5, 5), res)

    def test_world_lists_carry_items_by_field_name(self):
        """reset 의 범위에서 목록 필드는 항목의 필드를 이름으로 가진 사전의 목록이다(결정 208의 꼴). 장보기(c37)의 범위다."""
        c37 = os.path.join(HERE, "fixtures", "c37")
        vocab, _, world, _ = load(os.path.join(c37, "pick_table.goethe"), os.path.join(c37, "pantry.world"))
        self.assertEqual(adapter.world_of(vocab, impl.world_dict(vocab, world)), {
            "Stock": {"A": {"sku": "A", "reserved": 0}, "B": {"sku": "B", "reserved": 0}},
            "Order": {"o1": {"picked": 0, "lines": [{"sku": "A", "quantity": 2}, {"sku": "B", "quantity": 1}]}}})


class Kit(unittest.TestCase):
    """할 일 3: 어댑터 적합성 키트(tools/adapter_kit.py). 항목 여섯을 보고, 모두 통과하면 종료 코드 0, 아니면 1 이다."""

    def kit(self, bug="", path=ADAPTER, wait=None):
        old_bug, old_wait = os.environ.get("C18_BUG"), adapter_kit.WAIT
        os.environ["C18_BUG"] = bug
        if wait:
            adapter_kit.WAIT = wait
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = adapter_kit.main([os.path.join(BASKET, "cart_quantity.goethe"), path,
                                         "--world", os.path.join(BASKET, "basket.world"), "--steps", "250"])
        finally:
            adapter_kit.WAIT = old_wait
            if old_bug is None:
                os.environ.pop("C18_BUG", None)
            else:
                os.environ["C18_BUG"] = old_bug
        text = out.getvalue()
        marks = re.findall(r"^\[\d/6\] (통과|실패|건너뜀)", text, re.M)
        return code, marks, text

    def test_good_adapter_passes_every_item(self):
        code, marks, text = self.kit()
        self.assertEqual((code, marks), (0, ["통과"] * 6), text)
        self.assertIn("handle 의 꼴(받는 사건과 인스턴스와 값의 조합 5건)", text)

    def test_each_item_catches_its_fault(self):
        cases = {
            "exit-start": ["실패"] + ["건너뜀"] * 5,
            "float": ["통과", "실패", "통과", "통과", "통과", "통과"],
            "seq": ["통과", "통과", "실패", "실패", "실패", "통과"],
            "exit-clear": ["통과", "통과", "통과", "실패", "건너뜀", "건너뜀"],
            "drift": ["통과", "통과", "통과", "통과", "실패", "통과"],
            "goodbye": ["통과"] * 5 + ["실패"],
            "exit-code": ["통과"] * 5 + ["실패"],
        }
        for bug, want in cases.items():
            with self.subTest(bug=bug):
                code, marks, text = self.kit(bug)
                self.assertEqual((code, marks), (1, want), text)
        _, _, text = self.kit("goodbye")
        self.assertIn("답이 아닌 줄을 표준 출력에 썼습니다: \"bye\"", text)
        _, _, text = self.kit("drift")
        self.assertIn("의 답이 처음과 다릅니다", text)

    def test_a_silent_adapter_stops_at_the_time_limit(self):
        code, marks, text = self.kit("hang", wait=1)
        self.assertEqual((code, marks), (1, ["통과", "통과", "실패", "건너뜀", "건너뜀", "건너뜀"]), text)
        self.assertIn("1초 안에 답하지 않았습니다", text)

    def test_usage_errors(self):
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            self.assertEqual(adapter_kit.main([os.path.join(BASKET, "cart_quantity.goethe"),
                                               os.path.join(FIX, "nope")]), 2)
            self.assertEqual(adapter_kit.main([os.path.join(BASKET, "nope.goethe"), ADAPTER]), 2)


@unittest.skipUnless(NODE, "Node.js(node)가 없어 Python 이 아닌 예시 구현을 돌리지 못합니다")
class NodeExample(Base):
    """할 일 4: Python 이 아닌 예시 구현(adapters/cart_quantity.js). 표준 모듈만 쓰는 Node.js 프로그램이다."""

    def setUp(self):
        super().setUp()
        shutil.copy(NODE_EXAMPLE, self.dir)

    def test_example_passes_the_comparison_like_the_python_implementation(self):
        """기본 길이의 대조(전수 30건과 무작위 2000회 × 60걸음)가 c44 의 Python 클래스와 같은 건수로 통과한다."""
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_quantity.js", "--world",
                                     "basket.world", "--json")
        res = json.loads(out)
        self.assertEqual((code, res["exit"]), (0, 0), (res, err))
        self.assertEqual((res["states"], res["exhaustive"], res["cases"]), (6, 30, 120030))

    def test_example_passes_the_kit(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = adapter_kit.main([os.path.join(BASKET, "cart_quantity.goethe"), NODE_EXAMPLE,
                                     "--world", os.path.join(BASKET, "basket.world")])
        self.assertEqual(code, 0, out.getvalue())


class Files(unittest.TestCase):
    """예시와 시험 자료는 검사기가 직접 실행하므로 실행 권한과 첫 줄의 #! 이 있다(저장소에 그 모드로 들어 있어야 함)."""

    def test_programs_are_executable(self):
        progs = [NODE_EXAMPLE] + [os.path.join(FIX, fn) for fn in sorted(os.listdir(FIX))]
        for path in progs:
            with self.subTest(path=os.path.basename(path)):
                self.assertTrue(os.access(path, os.X_OK), path)
                with open(path, encoding="utf-8") as fh:
                    self.assertTrue(fh.readline().startswith("#!/usr/bin/env "), path)

    def test_protocol_doc_example_is_what_the_adapter_says(self):
        """docs/adapter-protocol.md 의 주고받는 예(검사기의 줄 '→', 어댑터의 줄 '←')를 시험 자료의 어댑터에 그대로 보내면
        적힌 답이 그대로 온다. 문서의 예가 프로토콜과 어긋나지 않게 지킨다."""
        with open(DOC, encoding="utf-8") as fh:
            text = fh.read()
        pairs = re.findall(r"^(→|←) (\{.*\})$", text, re.M)
        self.assertGreater(len(pairs), 6)
        ch = adapter.Channel(ADAPTER)
        self.addCleanup(ch.close)
        for mark, line in pairs:
            if mark == "→":
                ch.send(json.loads(line))
            else:
                self.assertEqual(json.loads(ch.line().decode("utf-8")), json.loads(line), line)


if __name__ == "__main__":
    unittest.main()
