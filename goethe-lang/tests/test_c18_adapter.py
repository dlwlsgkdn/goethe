# -*- coding: utf-8 -*-
"""C-18 어댑터 프로토콜: Python 이 아닌 구현과 기록 형식 2판의 줄을 주고받는 표준 입출력 JSON 줄 프로토콜 jsonl 2.

  cd goethe-lang
  python3 -m unittest tests.test_c18_adapter

작업 문서(docs/work/claude-code.md)의 C-18 할 일 넷을 본다. 1 프로토콜(reset, handle, observe. design.md §11,
docs/adapter-protocol.md), 2 검사기 쪽 클라이언트(prototype/goethe_lang/adapter.py. test --impl 이 Python 이 불러올
확장자가 아닌 파일이면 씀), 3 어댑터 적합성 키트(tools/adapter_kit.py), 4 Python 이 아닌 예시 구현(adapters/cart_quantity.js, Node.js).
시험 자료는 장바구니 수량(docs/proposals/goethe-2-examples/basket/)과 그 어댑터 tests/fixtures/c18/cart_adapter 다. 어댑터는
Python 으로 썼지만 파일 이름이 .py 가 아니라 검사기가 프로그램으로 실행한다. 환경 변수 C18_BUG 로 결함을 일부러 낸다.
출력째로 지키는 것은 적합성 사례 c18-* 다. Node.js 가 없으면 4의 시험은 건너뛴다.
"""
import contextlib
import dis
import gc
import inspect
import io
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import weakref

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
UNWRITTEN = "world small\n  values Step: 1, 2\n  cart c1: -\n"    # (changes) 수 필드를 적지 않은 범위(처음 값은 0)

sys.path.insert(0, os.path.join(GOETHE_LANG, "tools"))
import adapter_kit  # noqa: E402

sys.path.insert(0, conformance.PROTOTYPE)
from goethe_lang import adapter, impl  # noqa: E402
from goethe_lang.lint import load  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402
from goethe_lang.monitor import Reader  # noqa: E402


def marked(mark):
    """명령 줄이 'sleep <mark>' 인 프로세스들(/proc). 시험이 띄운 sleep 만 알아보는 표시로 남은 프로세스를 찾는다."""
    left = []
    for pid in os.listdir("/proc"):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as fh:
                if fh.read().split(b"\0")[:2] == [b"sleep", mark.encode()]:
                    left.append(int(pid))
        except (OSError, ValueError):
            pass
    return left


def gone(mark, seconds=5):
    """표시한 sleep 이 seconds 초 안에 모두 사라지면 참(끝낸 신호가 닿는 데 걸리는 틈을 둠)."""
    until = time.monotonic() + seconds
    while marked(mark):
        if time.monotonic() > until:
            return False
        time.sleep(0.05)
    return True


# opcode 마다 도는 추적을 한 번 켜고 끈다. Python 3.12.3 은 프로세스에서 처음 그 추적을 켠 틀에 opcode 사건을 주지 않는다
# (그 뒤의 틀에는 줌). 시험이 쫓는 함수가 처음 켠 틀이 되지 않게 먼저 부른다. 띄운 프로세스의 스크립트에도 같은 줄을 둔다
WARM = ("def nothing():\n"
        "    return None\n"
        "def warm(frame, event, arg):\n"
        "    frame.f_trace_opcodes = True\n"
        "    return warm\n"
        "sys.settrace(lambda frame, event, arg: warm if frame.f_code is nothing.__code__ else None)\n"
        "nothing()\n"
        "sys.settrace(None)\n")


def warm_opcodes():
    """WARM 을 이 프로세스에서 한다(부른 쪽의 추적 함수는 돌려놓음)."""
    old = sys.gettrace()
    try:
        exec(WARM, {"sys": sys})
    finally:
        sys.settrace(old)


def sweep(mark):
    """시험이 남긴 표시한 sleep 을 끝낸다(검사기가 끝내지 못했거나, 그룹을 떠난 자손이라 끝낼 수 없는 것)."""
    for pid in marked(mark):
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def program(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(path, 0o755)
    return path


def watch(case, ch, seconds=60):
    """어댑터와 직접 주고받는 시험이 답을 기다리다 멈추지 않게, seconds 초 뒤에도 끝나지 않았으면 어댑터를 끝낸다(그러면
    읽던 줄이 끊겨 시험이 실패한다)."""
    timer = threading.Timer(seconds, ch.kill)
    timer.daemon = True
    timer.start()
    case.addCleanup(timer.cancel)


class Base(unittest.TestCase):
    """장바구니 수량의 진술과 어댑터를 임시 폴더에 두고 검사기를 돌린다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c18-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        for fn in ("basket.goethe", "cart_quantity.goethe", "basket.world"):
            shutil.copy(os.path.join(BASKET, fn), self.dir)
        shutil.copy(ADAPTER, self.dir)
        shutil.copy(PY_IMPL, self.dir)
        with open(os.path.join(self.dir, "unwritten.world"), "w", encoding="utf-8") as fh:
            fh.write(UNWRITTEN)

    def env(self, bug="", **more):
        return dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", C18_BUG=bug,
                    **more)

    def goethe(self, *argv, bug="", prog=None, limit=300, **more):
        """검사기를 돌린다. limit 초 안에 끝나지 않으면 subprocess.TimeoutExpired 로 시험이 실패한다."""
        p = subprocess.run([sys.executable] + (prog or [os.path.join(conformance.PROTOTYPE, "goethe.py")]) + list(argv),
                           cwd=self.dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env(bug, **more),
                           timeout=limit)
        return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")

    def judge(self, impl="cart_adapter", bug="", walks=30, world="basket.world"):
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", impl, "--world", world,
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
    """할 일 2: 검사기 쪽 클라이언트. test --impl 이 Python 이 불러올 확장자(.py, .pyc 따위)로 끝나지 않는 파일이면 그 파일을
    실행해 프로토콜로 주고받는다."""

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
        self.assertEqual(actual, "c1: quantity 0 → 1, emits Updated(c1, quantity: 1, total: 2000)")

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
        """관찰한 값은 꼴까지 견준다. 수 필드의 1.0 은 1 이 아니다(결정 193의 꼴. Python 클래스는 예전처럼 같은 값으로 봄).
        글은 어댑터가 보낸 JSON 의 표기다(평가 반복 9바퀴의 오류 6, C-50. 예전에는 Python 의 표기 {'c1': 1.0})."""
        _, actual = self.mismatch("float")
        self.assertEqual(actual, '사건은 같지만 상태가 다릅니다: Cart.quantity {"c1": 1.0}')

    def test_more_observed_keys_than_the_feature_reads_are_ignored(self):
        """진술이 보지 않는 열쇠를 더 돌려주어도 된다(같은 어댑터가 여러 기능을 구현할 수 있음. Python 클래스와 같음)."""
        res, _ = self.judge(bug="extra-state")
        self.assertEqual(res["exit"], 0, res)

    def test_undeclared_output_is_an_unexpected_output(self):
        trace, actual = self.mismatch("beep")
        self.assertEqual(trace, [["Clear", "c1"]])
        self.assertEqual(actual, "c1: emits Beep(c1), Updated(c1, quantity: 0, total: 0)")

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

    def short(self):
        """시간 제한을 2초로 줄여 검사기를 돌리는 작은 진입점."""
        with open(os.path.join(self.dir, "short.py"), "w", encoding="utf-8") as fh:
            fh.write(f"import sys\nsys.path.insert(0, {conformance.PROTOTYPE!r})\nimport goethe_lang.impl as impl\n"
                     "impl.IMPL_TIMEOUT = 2\nimport goethe\nsys.exit(goethe.main(sys.argv[1:]))\n")
        return ["short.py"]

    def test_time_limit(self):
        """답하지 않는 어댑터는 시간 제한에서 멈춘다(implhost 의 구현과 같음). 제한을 2초로 줄여 본다."""
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world",
                                     "basket.world", "--json", bug="hang", prog=self.short())
        self.assertEqual(code, 2, err)
        res = json.loads(out)
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-timeout"])
        self.assertIn("2초", res["errors"][0]["message"])

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX 에서만")
    def test_adapters_get_their_own_process_group_on_posix(self):
        """POSIX 에서는 어댑터를 새 프로세스 그룹으로 띄운다. 아래 그룹의 시험이 이 값으로 건너뛰지 않게 따로 본다."""
        self.assertTrue(adapter.GROUPS)

    def mark(self, lead):
        """이 시험이 띄운 sleep 만 알아보는 표시. 시험이 끝나면 남은 것을 끝낸다."""
        mark = f"{lead}{os.getpid() % 100000}.5"
        self.addCleanup(sweep, mark)
        return mark

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_time_limit_ends_the_wrapped_program_too(self):
        """exec 하지 않는 껍데기(sh) 아래의 프로그램이 답하지 않아도 시간 제한에서 멈추고, 그 프로그램까지 끝낸다(새 프로세스
        그룹). 고치기 전에는 껍데기만 끝내고 남은 프로그램이 표준 출력을 쥐고 있어 그 프로그램이 끝날 때까지 기다렸다."""
        mark = self.mark("6")
        program(os.path.join(self.dir, "wrapped"), f"#!/bin/sh\nsleep {mark}\n")
        began = time.monotonic()
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "wrapped", "--world", "basket.world",
                                     "--json", prog=self.short(), limit=30)
        self.assertLess(time.monotonic() - began, 30)
        self.assertEqual([d["code"] for d in json.loads(out)["errors"]], ["impl-timeout"], err)
        self.assertTrue(gone(mark))

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_children_left_by_an_ended_adapter_are_ended(self):
        """어댑터가 뒤에 띄워 둔 자식은 대조를 마치고 어댑터가 끝난 뒤에도 끝낸다(그 그룹을 끝냄)."""
        mark = self.mark("7")
        program(os.path.join(self.dir, "with_child"),
                f'#!/bin/sh\nsleep {mark} >/dev/null 2>&1 &\nexec "$(dirname "$0")/cart_adapter"\n')
        res, err = self.judge(impl="with_child", walks=5)
        self.assertEqual(res["exit"], 0, err)
        self.assertTrue(gone(mark))

    @unittest.skipUnless(hasattr(os, "setsid") and os.path.isdir("/proc"), "setsid 와 /proc 이 있는 곳에서만")
    def test_an_adapter_that_ends_is_seen_even_if_its_children_hold_its_output(self):
        """대조하다 끝난 어댑터의 자식(같은 그룹)이나 그룹을 떠난 자손이 어댑터의 표준 출력을 쥐고 있어도, 검사기는 어댑터가
        끝난 것을 보고 가장 짧은 시나리오를 찾는다(exit-clear). 고치기 전에는 그 출력이 닫히기를 기다리다 시간 제한에
        걸렸다(impl-timeout, 기본 600초)."""
        _, plain, _ = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world", "basket.world",
                                  "--walks", "30", "--json", bug="exit-clear")
        want = json.loads(plain)["mismatch"]
        launchers = {
            "child": "#!/bin/sh\nsleep {mark} 2>/dev/null &\nexec \"$(dirname \"$0\")/cart_adapter\"\n",
            "detached": f"#!{sys.executable}\nimport os, sys\nif os.fork() == 0:\n    os.setsid()\n"
                        "    os.dup2(os.open(os.devnull, os.O_WRONLY), 2)\n    os.execvp('sleep', ['sleep', '{mark}'])\n"
                        "os.execv(os.path.join(os.path.dirname(sys.argv[0]), 'cart_adapter'), [sys.argv[0]])\n",
        }
        for k, (name, text) in enumerate(launchers.items()):
            with self.subTest(holder=name):
                mark = self.mark(f"5{k}")
                program(os.path.join(self.dir, name), text.replace("{mark}", mark))
                began = time.monotonic()
                code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", name, "--world", "basket.world",
                                             "--walks", "30", "--json", bug="exit-clear", prog=self.short(), limit=60)
                self.assertLess(time.monotonic() - began, 30)
                res = json.loads(out)
                self.assertEqual((code, (res.get("mismatch") or {}).get("trace")), (1, want["trace"]), err)
                self.assertEqual(res["mismatch"]["params"]["actual"], want["params"]["actual"])

    @unittest.skipUnless(hasattr(os, "setsid") and os.path.isdir("/proc"), "setsid 와 /proc 이 있는 곳에서만")
    def test_a_descendant_outside_the_group_does_not_hold_the_time_limit(self):
        """그룹을 떠난 자손(setsid)은 검사기가 끝내지 못한다. 그래도 그 자손이 어댑터의 표준 입출력을 쥐고 있다고 시간
        제한을 넘겨 기다리지 않는다. 고치기 전에는 답을 읽던 스레드(작은 범위)나 파이프에 다 들어가지 않는 첫 reset 을
        쓰던 스레드(큰 범위)가 쥔 통로를 닫느라 그 자손이 끝날 때까지 기다렸다."""
        with open(os.path.join(self.dir, "big.world"), "w", encoding="utf-8") as fh:
            fh.write("world big\n  values Step: 1, 2\n  cart c1: -\n  cart c" + "x" * 70000 + ": -\n")
        for k, world in enumerate(["basket.world", "big.world"]):
            with self.subTest(world=world):
                mark = self.mark(f"8{k}")
                program(os.path.join(self.dir, f"detached{k}"),
                        f"#!{sys.executable}\nimport os, time\nif os.fork() == 0:\n    os.setsid()\n"
                        f"    os.dup2(os.open(os.devnull, os.O_WRONLY), 2)\n"     # 어댑터의 표준 입출력만 쥔다
                        f"    os.execvp('sleep', ['sleep', {mark!r}])\ntime.sleep(600)\n")
                began = time.monotonic()
                code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", f"detached{k}", "--world",
                                             world, "--json", prog=self.short(), limit=30)
                self.assertLess(time.monotonic() - began, 15)
                self.assertEqual([d["code"] for d in json.loads(out)["errors"]], ["impl-timeout"], err)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_stopped_checker_leaves_no_adapter(self):
        """어댑터는 새 세션이라 검사기의 그룹에 온 신호(터미널의 Ctrl-C, timeout)를 받지 못한다. 그래서 검사기나 키트가
        SIGINT(KeyboardInterrupt)나 SIGTERM 으로 멈추면 어댑터를 끝낸다. 고치기 전에는 첫 reset 을 기다리다 멈춘 검사기가
        어댑터를 남겼다. 대조하다 받은 Ctrl-C 로 어댑터를 닫으며 기다리는 동안 Ctrl-C 를 한 번 더 받아도(표준 입력이
        닫혀도 끝나지 않는 linger) 검사기가 끝날 때 남은 어댑터를 끝낸다(atexit). 어느 쪽이든 어댑터의 작업 폴더도 지운다."""
        launch = os.path.join(self.dir, "launch.py")    # SIGINT 는 KeyboardInterrupt, SIGHUP 은 기본 처리로(물려받은
        with open(launch, "w", encoding="utf-8") as fh:  # 무시를 걷음. nohup 따위)
            fh.write("import os, runpy, signal, sys\nsignal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "signal.signal(signal.SIGHUP, signal.SIG_DFL)\n"
                     "sys.argv = sys.argv[1:]\nsys.path.insert(0, os.path.dirname(sys.argv[0]))\n"
                     "runpy.run_path(sys.argv[0], run_name='__main__')\n")
        progs = {"test": [os.path.join(conformance.PROTOTYPE, "goethe.py"), "test", "cart_quantity.goethe", "--impl"],
                 "kit": [os.path.join(GOETHE_LANG, "tools", "adapter_kit.py"), "cart_quantity.goethe"]}
        cases = [("test", [signal.SIGINT], ""), ("test", [signal.SIGTERM], ""), ("test", [signal.SIGHUP], ""),
                 ("kit", [signal.SIGINT], ""), ("kit", [signal.SIGTERM], ""),
                 ("test", [signal.SIGINT, signal.SIGINT], "linger")]
        for k, (name, sigs, bug) in enumerate(cases):
            sig = sigs[0]
            with self.subTest(prog=name, signals=[x.name for x in sigs]):
                mark = self.mark(f"9{k}")
                if bug:     # 어댑터와 같은 그룹의 sleep 이 표시. 대조가 돌고 있을 때 Ctrl-C 를 0.3초 사이로 두 번
                    stuck = program(os.path.join(self.dir, f"stuck{k}"),
                                    f'#!/bin/sh\nsleep {mark} >/dev/null 2>&1 &\n'
                                    f'exec "$(dirname "$0")/cart_adapter" 2>/dev/null\n')
                else:
                    stuck = program(os.path.join(self.dir, f"stuck{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")     # 어댑터의 작업 폴더가 생기는 곳
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.Popen([sys.executable, launch] + progs[name] + [stuck, "--world", "basket.world"],
                                     cwd=self.dir, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                     env=self.env(bug, TMPDIR=tmp))
                until = time.monotonic() + 20
                while not marked(mark) and time.monotonic() < until:
                    time.sleep(0.05)
                self.assertTrue(marked(mark), "어댑터가 뜨지 않았습니다")
                if len(sigs) > 1:
                    time.sleep(1.5)
                for n, x in enumerate(sigs):
                    if n:
                        time.sleep(0.3)
                    p.send_signal(x)
                try:
                    _, err = p.communicate(timeout=20)
                finally:
                    p.kill()
                self.assertNotEqual(p.returncode, 0, err)
                if sig != signal.SIGINT:     # 같은 신호로 끝난다
                    self.assertEqual(p.returncode, -sig, err)
                self.assertTrue(gone(mark), err)
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [], err)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_signal_while_spawning_leaves_no_adapter(self):
        """어댑터를 띄우는 동안(프로세스를 만들고 LIVE 에 넣기 전) 온 Ctrl-C 와 SIGTERM 은 띄운 뒤로 미룬다. Ctrl-C 면 그
        통로를 치우고 KeyboardInterrupt 를 내고, SIGTERM 이면 그 어댑터까지 끝내고 같은 신호로 끝난다. 고치기 전에는
        그 어댑터가 남았다(LIVE 에 없어 아무도 끝내지 않음). 신호는 Popen 이 프로세스를 만든 바로 뒤에 스스로 보낸다."""
        script = os.path.join(self.dir, "spawn.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "sig = getattr(signal, sys.argv[2])\n"
                     "real = subprocess.Popen\n"
                     "class Late(real):\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        os.kill(os.getpid(), sig)\n"
                     "subprocess.Popen = Late\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(adapter.LIVE))\n"
                     "    sys.exit(0)\n"
                     "print('spawned')\n")
        for k, sig in enumerate([signal.SIGINT, signal.SIGTERM]):
            with self.subTest(signal=sig.name):
                mark = self.mark(f"82{k}")
                stuck = program(os.path.join(self.dir, f"spawned{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, sig.name], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                if sig == signal.SIGINT:
                    self.assertEqual((p.returncode, out), (0, "interrupted 0\n"), err)
                else:
                    self.assertEqual(p.returncode, -sig, out + err)
                self.assertTrue(gone(mark), out + err)
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [], out + err)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_two_signals_while_spawning_leave_no_adapter(self):
        """띄우는 동안 미룬 신호를 거두고 치우는 동안 온 Ctrl-C 도 미룬다(거둘 때 Ctrl-C 를 미루는 중임을 적어 본다). 미룬
        SIGTERM 을 거둔 바로 뒤의 Ctrl-C 에도 그 SIGTERM 으로 끝나고(고치기 전에는 KeyboardInterrupt 만 나고 SIGTERM 을
        잃음), 미룬 Ctrl-C 로 그 통로를 치우는 동안 온 둘째 Ctrl-C 에도 그 어댑터를 남기지 않는다(고치기 전에는 LIVE 에
        남고 어댑터가 돌았음)."""
        script = os.path.join(self.dir, "spawn2.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "first = getattr(signal, sys.argv[2])\n"
                     "real = subprocess.Popen\n"
                     "class Late(real):\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        os.kill(os.getpid(), first)\n"
                     "subprocess.Popen = Late\n"
                     "if first == signal.SIGTERM:      # 거둔 바로 뒤의 Ctrl-C\n"
                     "    take = adapter.take_held\n"
                     "    def taken(*a, n=[]):\n"
                     "        r = take(*a)\n"
                     "        if r and not n:\n"
                     "            n.append(1)\n"
                     "            holding = signal.getsignal(signal.SIGINT) is adapter.hold_int\n"
                     "            print('held', holding and adapter.SPAWN['int'] is not None, flush=True)\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "        return r\n"
                     "    adapter.take_held = taken\n"
                     "else:      # 치우기를 시작할 때의 둘째 Ctrl-C\n"
                     "    kill = adapter.Channel.kill\n"
                     "    def killed(ch, n=[]):\n"
                     "        if not n:\n"
                     "            n.append(1)\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "        kill(ch)\n"
                     "    adapter.Channel.kill = killed\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(adapter.LIVE))\n"
                     "    sys.exit(0)\n"
                     "print('spawned')\n")
        for k, sig in enumerate([signal.SIGTERM, signal.SIGINT]):
            with self.subTest(first=sig.name):
                mark = self.mark(f"2{k}")
                stuck = program(os.path.join(self.dir, f"spawned2{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, sig.name], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                if sig == signal.SIGTERM:
                    self.assertEqual((p.returncode, out), (-sig, "held True\n"), err)
                else:
                    self.assertEqual((p.returncode, out), (0, "interrupted 0\n"), err)
                self.assertTrue(gone(mark), out + err)
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [], out + err)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_sigterm_while_threads_spawn_leaves_no_adapter(self):
        """다른 스레드들이 어댑터를 잇달아 띄우는 동안 SIGTERM 을 받아도 어댑터와 작업 폴더를 남기지 않는다. 끝내는 동안
        새로 띄우지 않는다(on_signal 이 stop 을 세움). 고치기 전에는 end_live 가 LIVE 를 본 뒤에 띄운 것이 남았다."""
        script = os.path.join(self.dir, "threads.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import sys, threading, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "adapter.guard()\n"
                     "def work():\n"
                     "    while True:\n"
                     "        adapter.Channel(sys.argv[1]).close()\n"
                     "for _ in range(2):\n"
                     "    threading.Thread(target=work, daemon=True).start()\n"
                     "print('ready', flush=True)\n"
                     "while True:\n"
                     "    time.sleep(0.01)\n")
        for k in range(3):
            with self.subTest(run=k):
                mark = self.mark(f"1{k}")
                prog = program(os.path.join(self.dir, f"spun{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.Popen([sys.executable, script, prog], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     env=dict(os.environ, TMPDIR=tmp, PYTHONDONTWRITEBYTECODE="1"))
                self.addCleanup(lambda p=p: p.poll() is None and p.kill())
                self.assertEqual(p.stdout.readline(), b"ready\n")
                time.sleep(0.3)
                p.send_signal(signal.SIGTERM)
                out, err = p.communicate(timeout=60)
                self.assertEqual(p.returncode, -signal.SIGTERM, err.decode("utf-8", "replace"))
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_as_spawning_ends_leaves_no_adapter(self):
        """띄우기를 마치며 Ctrl-C 를 기본 처리로 돌려놓은 바로 뒤에 온 Ctrl-C(KeyboardInterrupt)도 그 통로를 치운다(LIVE 에
        넣은 통로가 부른 쪽에 가지 않음). 띄우는 중인 표와 미룬 신호도 남지 않는다. 고치기 전에는 그 통로가 LIVE 에
        남았다. 돌려놓는 signal.signal 이 KeyboardInterrupt 를 내게 해 그때를 만든다."""
        if signal.getsignal(signal.SIGINT) is not signal.default_int_handler:
            self.skipTest("Ctrl-C 가 기본 처리가 아닙니다")
        mark = self.mark("3")
        stuck = program(os.path.join(self.dir, "spawned"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        before = set(adapter.LIVE)
        self.addCleanup(lambda: [ch.close() for ch in set(adapter.LIVE) - before])
        made, real_mkdtemp, real_signal = [], adapter.tempfile.mkdtemp, adapter.signal.signal

        def mkdtemp(*a, **k):
            made.append(real_mkdtemp(*a, **k))
            return made[-1]

        def late(sig, handler):
            old = real_signal(sig, handler)
            if sig == signal.SIGINT and handler is signal.default_int_handler:
                raise KeyboardInterrupt
            return old
        adapter.tempfile.mkdtemp, adapter.signal.signal = mkdtemp, late
        try:
            with self.assertRaises(KeyboardInterrupt):
                adapter.Channel(stuck)
        finally:
            adapter.tempfile.mkdtemp, adapter.signal.signal = real_mkdtemp, real_signal
        self.assertEqual(set(adapter.LIVE), before)
        self.assertEqual((adapter.SPAWN["busy"], adapter.SPAWN["held"], adapter.SPAWN["ints"], adapter.SPAWN["int"]),
                         ({}, [], [], None))
        self.assertIs(signal.getsignal(signal.SIGINT), signal.default_int_handler)
        self.assertTrue(gone(mark))
        self.assertEqual(len(made), 1)
        self.assertFalse(os.path.exists(made[0]))

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_while_closing_finishes_the_clearing(self):
        """주 스레드에서 통로를 치우는 동안 온 Ctrl-C 는 다 치운 뒤에 KeyboardInterrupt 로 낸다. 고치기 전에는 치우다 만
        통로가 LIVE 에 남고 작업 폴더도 남았다(Python 3.9 의 shutil.rmtree 는 그 KeyboardInterrupt 에 파일 기술자를 두 번
        닫아, 다른 스레드가 쓰던 기술자를 닫기도 함)."""
        script = os.path.join(self.dir, "closing.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, shutil, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "real = shutil.rmtree\n"
                     "def rmtree(path, *a, **k):\n"
                     "    if path == ch.work:\n"
                     "        os.kill(os.getpid(), signal.SIGINT)\n"
                     "        time.sleep(0.05)\n"
                     "    return real(path, *a, **k)\n"
                     "shutil.rmtree = rmtree\n"
                     "try:\n"
                     "    ch.close()\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(adapter.LIVE), os.path.exists(ch.work),\n"
                     "          signal.getsignal(signal.SIGINT) is signal.default_int_handler)\n"
                     "    sys.exit(0)\n"
                     "print('closed')\n")
        mark = self.mark("5")
        stuck = program(os.path.join(self.dir, "closed"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (0, "interrupted 0 False True\n"), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_while_exiting_still_clears(self):
        """검사기가 끝나며(atexit) 남은 어댑터를 치우는 동안 온 Ctrl-C 는 받지 않아 그 작업 폴더를 마저 지운다. 받지 않게
        하기 전에 온 Ctrl-C 에는 한 번 더 치운다. 고치기 전에는 그 KeyboardInterrupt 가 치우기를 끊어 작업 폴더가
        남았다(받지 않게 하기 전의 것은 어댑터도 남음)."""
        script = os.path.join(self.dir, "exiting.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, shutil, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "if sys.argv[2] == 'during':\n"
                     "    real = shutil.rmtree\n"
                     "    def rmtree(path, *a, **k):\n"
                     "        if path == ch.work:\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "            time.sleep(0.05)\n"
                     "        return real(path, *a, **k)\n"
                     "    shutil.rmtree = rmtree\n"
                     "else:\n"
                     "    ignore = adapter.ignore_ctrl_c\n"
                     "    def before(n=[]):\n"
                     "        if not n:\n"
                     "            n.append(1)\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "            time.sleep(0.05)\n"
                     "        ignore()\n"
                     "    adapter.ignore_ctrl_c = before\n"
                     "print('leaving')\n")
        for k, when in enumerate(["during", "before"]):
            with self.subTest(when=when):
                mark = self.mark(f"4{k}")
                stuck = program(os.path.join(self.dir, f"left{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, when], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out, err), (0, "leaving\n", ""))
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_daemon_thread_spawning_at_exit_leaves_no_adapter(self):
        """검사기가 끝날 때(atexit) 데몬 스레드가 어댑터를 띄우는 중이면 그 어댑터를 LIVE 에 넣기를 기다린 뒤 치우고, 그
        뒤로는 데몬 스레드가 새로 띄우지 않는다(잇달아 띄우고 닫는 스레드). 고치기 전에는 치우는 동안 띄운 어댑터와 작업
        폴더가 남았다(치우기가 느릴 때 그사이에 띄움)."""
        script = os.path.join(self.dir, "daemon.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import subprocess, sys, threading, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "kill = adapter.Channel.kill\n"
                     "def slow(c):\n"
                     "    if c is ch:\n"
                     "        time.sleep(1)\n"
                     "    kill(c)\n"
                     "adapter.Channel.kill = slow\n"
                     "if sys.argv[3] == 'once':      # 끝날 때 띄우는 중\n"
                     "    real = subprocess.Popen\n"
                     "    class Slow(real):\n"
                     "        def __init__(self, *a, **k):\n"
                     "            time.sleep(0.5)\n"
                     "            super().__init__(*a, **k)\n"
                     "    subprocess.Popen = Slow\n"
                     "    work = lambda: adapter.Channel(sys.argv[2])\n"
                     "else:      # 끝나는 동안에도 잇달아 띄우고 닫음\n"
                     "    def work():\n"
                     "        while True:\n"
                     "            c = adapter.Channel(sys.argv[2])\n"
                     "            time.sleep(0.02)\n"
                     "            c.close()\n"
                     "threading.Thread(target=work, daemon=True).start()\n"
                     "time.sleep(0.1)\n"
                     "print('leaving')\n")
        for k, how in enumerate(["once", "loop"]):
            with self.subTest(how=how):
                first, second = self.mark(f"83{k}0"), self.mark(f"83{k}1")
                a = program(os.path.join(self.dir, f"first{k}"), f"#!/bin/sh\nexec sleep {first} 2>/dev/null\n")
                b = program(os.path.join(self.dir, f"second{k}"), f"#!/bin/sh\nexec sleep {second} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, a, b, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out, err), (0, "leaving\n", ""))
                self.assertTrue(gone(first))
                self.assertTrue(gone(second))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_spawn_after_the_exit_clearing_still_runs(self):
        """검사기가 끝나며 남은 어댑터를 치운 뒤(exit_live)에도 주 스레드는 어댑터를 띄우고 닫는다(이보다 먼저 건 atexit 의
        처리기). 남은 어댑터가 있어 Ctrl-C 를 받지 않게 했어도 같다. 고치기 전에는 그 띄우기가 검사기가 끝나기를 끝없이
        기다렸다(끝날 때의 표지를 SIGTERM 으로 끝나는 중과 같이 봄)."""
        script = os.path.join(self.dir, "after_exit.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import atexit, signal, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "def final():\n"
                     "    adapter.Channel(sys.argv[1]).close()\n"
                     "    print('final', flush=True)\n"
                     "atexit.register(final)     # 검사기의 exit_live 보다 먼저 걸어 그 뒤에 돈다\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "if sys.argv[2] == 'closed':\n"
                     "    ch.close()\n"
                     "print('leaving', flush=True)\n")
        for k, left in enumerate(["closed", "open"]):
            with self.subTest(left=left):
                mark = self.mark(f"88{k}")
                stuck = program(os.path.join(self.dir, f"after{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, left], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out, err), (0, "leaving\nfinal\n", ""))
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_channel_spawned_in_a_signal_handler_while_spawning(self):
        """부른 프로그램이 둔 신호 처리기가 어댑터를 띄우는 중인 주 스레드에서 또 어댑터를 띄워도(겹친 띄우기) 그 안쪽
        띄우기가 바깥의 미루기를 그치지 않는다(안쪽을 띄운 뒤의 Ctrl-C 도 바깥이 미뤄 그 어댑터를 치움). 안쪽을 띄우는
        동안 온 SIGTERM 도 바깥 어댑터를 LIVE 에 넣은 뒤로 미뤄 둘 다 끝낸다. 바깥이 표에서 빠진 뒤에 안쪽을 띄우면 안쪽이
        미룬 SIGTERM 을 거두고, 바깥이 SIGTERM 을 미룬 뒤에 띄우는 안쪽은 기다리지 않고 띄운다(바깥이 거두어 끝냄). 고치기
        전에는 안쪽이 띄우는 중인 표에서 주 스레드를 빼, 바깥 어댑터를 LIVE 에 넣기 전에 SIGTERM 을 처리해 그 어댑터와 작업
        폴더가 남았다. 그 고침의 첫판(스택의 Channel.__init__ 을 셈)은 바깥이 표에서 빠진 뒤의 안쪽이 SIGTERM 을 미룬 채
        두었고, 바깥이 SIGTERM 을 미룬 뒤의 안쪽은 끝나기를 끝없이 기다렸다."""
        script = os.path.join(self.dir, "nested.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "mode, inner = sys.argv[3], []\n"
                     "def handler(s, f):\n"
                     "    inner.append(adapter.Channel(sys.argv[2]))\n"
                     "    holding = signal.getsignal(signal.SIGINT) is adapter.hold_int\n"
                     "    print('holding', holding and adapter.SPAWN['int'] is not None, flush=True)\n"
                     "    if mode == 'int':     # 안쪽을 띄운 뒤, 바깥 어댑터를 LIVE 에 넣기 전의 Ctrl-C\n"
                     "        os.kill(os.getpid(), signal.SIGINT)\n"
                     "signal.signal(signal.SIGUSR1, handler)\n"
                     "real = subprocess.Popen\n"
                     "class Late(real):\n"
                     "    n = []\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        Late.n.append(1)\n"
                     "        if len(Late.n) == 1:      # 바깥 어댑터를 띄운 바로 뒤\n"
                     "            if mode.startswith('held'):\n"
                     "                os.kill(os.getpid(), signal.SIGTERM)\n"
                     "            if mode in ('during', 'int', 'held'):\n"
                     "                os.kill(os.getpid(), signal.SIGUSR1)\n"
                     "        elif len(Late.n) == 2 and mode in ('during', 'after'):    # 안쪽을 띄운 바로 뒤의 SIGTERM\n"
                     "            os.kill(os.getpid(), signal.SIGTERM)\n"
                     "subprocess.Popen = Late\n"
                     "if mode.endswith('after'):     # 바깥이 표에서 빠진 바로 뒤에 안쪽을 띄운다\n"
                     "    unmark = adapter.unmark\n"
                     "    def unmarked(frame, n=[]):\n"
                     "        unmark(frame)\n"
                     "        if not n:\n"
                     "            n.append(1)\n"
                     "            os.kill(os.getpid(), signal.SIGUSR1)\n"
                     "    adapter.unmark = unmarked\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(inner), len(adapter.LIVE), flush=True)\n"
                     "    inner[0].close()\n"
                     "    sys.exit(0)\n"
                     "print('spawned', len(inner))\n")
        cases = [("during", -signal.SIGTERM, "holding True\n"), ("after", -signal.SIGTERM, ""),
                 ("held", -signal.SIGTERM, "holding True\n"), ("held-after", -signal.SIGTERM, ""),
                 ("int", 0, "holding True\ninterrupted 1 1\n")]
        for k, (mode, code, said) in enumerate(cases):
            with self.subTest(mode=mode):
                outer, nested = self.mark(f"84{k}0"), self.mark(f"84{k}1")
                a = program(os.path.join(self.dir, f"outer{k}"), f"#!/bin/sh\nexec sleep {outer} 2>/dev/null\n")
                b = program(os.path.join(self.dir, f"nested{k}"), f"#!/bin/sh\nexec sleep {nested} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, a, b, mode], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (code, said), err)
                self.assertTrue(gone(outer))
                self.assertTrue(gone(nested))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_held_before_a_nested_spawn_is_not_lost(self):
        """미루기를 그치기 바로 전에 미룬 Ctrl-C 를 그 띄우기나 치우기가 거두기 전에 부른 프로그램의 신호 처리기가 어댑터를
        띄워도, 그 Ctrl-C 는 미룬 쪽이 거두어 KeyboardInterrupt 로 낸다(미룬 Ctrl-C 에 미룬 틀을 적음). 고치기 전에는 안쪽
        띄우기가 그것을 남은 것으로 보고 버려 Ctrl-C 를 잃었다."""
        script = os.path.join(self.dir, "lost_int.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "inner = []\n"
                     "signal.signal(signal.SIGUSR1, lambda s, f: inner.append(adapter.Channel(sys.argv[2])))\n"
                     "ch = adapter.Channel(sys.argv[1]) if sys.argv[3] == 'close' else None\n"
                     "let = adapter.let_ctrl_c\n"
                     "def restored(held, n=[]):\n"
                     "    if held is not None and not n:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGINT)     # 돌려놓기 바로 전의 Ctrl-C(미룸)\n"
                     "        let(held)\n"
                     "        os.kill(os.getpid(), signal.SIGUSR1)    # 돌려놓은 바로 뒤에 신호 처리기가 띄움\n"
                     "        return\n"
                     "    let(held)\n"
                     "adapter.let_ctrl_c = restored\n"
                     "try:\n"
                     "    if ch is None:\n"
                     "        adapter.Channel(sys.argv[1])\n"
                     "    else:\n"
                     "        ch.close()\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(inner), len(adapter.LIVE), flush=True)\n"
                     "    inner[0].close()\n"
                     "    sys.exit(0)\n"
                     "print('returned', len(inner), len(adapter.LIVE))\n")
        for k, where in enumerate(["spawn", "close"]):
            with self.subTest(where=where):
                first, nested = self.mark(f"87{k}0"), self.mark(f"87{k}1")
                a = program(os.path.join(self.dir, f"held{k}"), f"#!/bin/sh\nexec sleep {first} 2>/dev/null\n")
                b = program(os.path.join(self.dir, f"inner{k}"), f"#!/bin/sh\nexec sleep {nested} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, a, b, where], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (0, "interrupted 1 1\n"), err)
                self.assertTrue(gone(first))
                self.assertTrue(gone(nested))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_channel_spawned_while_installing_the_handlers(self):
        """처리기를 두는 signal.signal 이 그 전에 처리한 신호의 처리기가 어댑터를 띄워도, 바깥의 Ctrl-C 미루기(hold_int)와
        SIGTERM, SIGHUP 의 처리기(on_signal)를 잃지 않는다. 고치기 전에는 안쪽 띄우기가 미루는 틀을 지워 바깥 어댑터를
        띄우는 동안의 Ctrl-C 가 Popen 안에서 KeyboardInterrupt 가 되어 그 어댑터를 놓쳤고(LIVE 에 없어 아무도 끝내지 않음),
        처리기를 두기 전에 둔 것으로 적어 안쪽을 띄우는 동안의 SIGTERM 이 검사기를 곧바로 끝내 안쪽 어댑터와 작업 폴더가
        남았다."""
        script = os.path.join(self.dir, "installing.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "what, inner = sys.argv[3], []\n"
                     "signal.signal(signal.SIGUSR1, lambda s, f: inner.append(adapter.Channel(sys.argv[2])))\n"
                     "sig, handler = (signal.SIGINT, adapter.hold_int) if what == 'hold' else (signal.SIGTERM, adapter.on_signal)\n"
                     "install = signal.signal\n"
                     "def installing(s, h, n=[]):\n"
                     "    if (s, h) == (sig, handler) and not n:    # 바꾸기 전에 처리한 신호의 처리기가 띄움\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGUSR1)\n"
                     "    return install(s, h)\n"
                     "signal.signal = installing\n"
                     "real = subprocess.Popen\n"
                     "class Late(real):\n"
                     "    n = []\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        Late.n.append(1)\n"
                     "        if what == 'hold' and len(Late.n) == 2:     # 바깥 어댑터를 띄운 바로 뒤의 Ctrl-C\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "        if what == 'guard' and len(Late.n) == 1:    # 안쪽을 띄운 바로 뒤의 SIGTERM\n"
                     "            os.kill(os.getpid(), signal.SIGTERM)\n"
                     "subprocess.Popen = Late\n"
                     "if what == 'hold':\n"
                     "    adapter.guard()\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(inner), len(adapter.LIVE), flush=True)\n"
                     "    inner[0].close()\n"
                     "    sys.exit(0)\n"
                     "print('spawned', len(inner))\n")
        for k, (what, code, said) in enumerate([("hold", 0, "interrupted 1 1\n"), ("guard", -signal.SIGTERM, "")]):
            with self.subTest(what=what):
                outer, nested = self.mark(f"7{k + 5}0"), self.mark(f"7{k + 5}1")
                a = program(os.path.join(self.dir, f"installed{k}"), f"#!/bin/sh\nexec sleep {outer} 2>/dev/null\n")
                b = program(os.path.join(self.dir, f"installing{k}"), f"#!/bin/sh\nexec sleep {nested} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, a, b, what], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (code, said), err)
                self.assertTrue(gone(outer))
                self.assertTrue(gone(nested))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_before_ending_still_ends_with_the_signal(self):
        """SIGTERM 을 받아 끝내기로 하기 전에(띄우는 중인지 보는 동안) Ctrl-C 가 끊어도 그 SIGTERM 을 다시 보내 곧(그
        KeyboardInterrupt 를 잡은 프로그램이 다음 줄로 가기 전에) 어댑터를 치우고 SIGTERM 으로 끝난다. 다시 보내지 않으면
        SIGTERM 을 잃고 끝나는 중이라는 표지(stop)만 남아, 그 KeyboardInterrupt 를 잡고 계속하는 프로그램이 어댑터를 남긴 채
        돌다가 다음 띄우기에서야 끝난다(고치기 전에는 그 띄우기도 끝없이 기다렸다)."""
        script = os.path.join(self.dir, "early.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "stale = adapter.drop_stale\n"
                     "def early(*a, n=[]):\n"
                     "    if not n:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGINT)\n"
                     "        time.sleep(0.05)\n"
                     "    return stale(*a)\n"
                     "adapter.drop_stale = early\n"
                     "try:\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "except KeyboardInterrupt:\n"
                     "    pass\n"
                     "print('caught', len(adapter.LIVE), flush=True)\n"
                     "adapter.Channel(sys.argv[1]).close()\n"
                     "time.sleep(2)\n"
                     "print('alive')\n")
        mark = self.mark("850")
        stuck = program(os.path.join(self.dir, "early"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (-signal.SIGTERM, ""), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_two_ctrl_cs_while_closing_leave_no_later_interrupt(self):
        """치우는 동안 미룬 Ctrl-C 와, 미루기를 그친 바로 뒤에 온 둘째 Ctrl-C 가 겹쳐도 KeyboardInterrupt 는 한 번이고 미룬
        것이 남지 않는다. 그래서 다음 띄우기와 치우기는 KeyboardInterrupt 를 내지 않는다. 고치기 전에는 미룬 Ctrl-C 가 남아
        다음 띄우기가 아무도 누르지 않은 Ctrl-C 로 끊겼다."""
        script = os.path.join(self.dir, "twice.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "kill, let = adapter.Channel.kill, adapter.let_ctrl_c\n"
                     "def killed(c):\n"
                     "    os.kill(os.getpid(), signal.SIGINT)\n"
                     "    time.sleep(0.05)\n"
                     "    kill(c)\n"
                     "def second(*a, n=[]):\n"
                     "    let(*a)\n"
                     "    if not n:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGINT)\n"
                     "        time.sleep(0.05)\n"
                     "adapter.Channel.kill, adapter.let_ctrl_c = killed, second\n"
                     "try:\n"
                     "    ch.close()\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(adapter.LIVE), adapter.SPAWN['held'], adapter.SPAWN.get('ints'),\n"
                     "          flush=True)\n"
                     "adapter.Channel.kill = kill\n"
                     "adapter.Channel(sys.argv[1]).close()\n"
                     "print('spawned', len(adapter.LIVE))\n")
        mark = self.mark("860")
        stuck = program(os.path.join(self.dir, "twice"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (0, "interrupted 0 [] []\nspawned 0\n"), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_spawn_cut_short_does_not_hold_later_signals(self):
        """부른 프로그램이 둔 처리기(SIGALRM 으로 시간을 재는 따위)의 예외가 띄우기를 마치기 전에 와도, 띄우는 중인 표에
        남은 그 스레드의 표지와 남은 Ctrl-C 의 미루기가 뒤의 신호를 미루지 않는다. 그 스레드가 다시 띄우면 표가 비고
        Ctrl-C 가 기본 처리로 돌아오며, 다시 띄우지 않아도 Ctrl-C 는 KeyboardInterrupt 이고 SIGTERM 에는 곧 끝난다.
        고치기 전에는 그 표지가 남아 SIGTERM 을 끝없이 미루었고(띄우는 중인 표를 스레드마다로 하기 전), Ctrl-C 를 끝없이
        미루어 다음 띄우기가 돌아오지 않았다(미루기를 그칠 틀을 보기 전)."""
        script = os.path.join(self.dir, "cut.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "real = adapter.Channel.settle\n"
                     "def cut(self, *a):\n"
                     "    adapter.Channel.settle = real\n"
                     "    raise RuntimeError('handler')\n"
                     "adapter.Channel.settle = cut\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except RuntimeError:\n"
                     "    pass\n"
                     "print(len(adapter.SPAWN['busy']), flush=True)\n"
                     "if sys.argv[2] == 'spawn':\n"
                     "    adapter.Channel(sys.argv[1]).close()\n"
                     "    print(len(adapter.SPAWN['busy']), signal.getsignal(signal.SIGINT) is signal.default_int_handler,\n"
                     "          adapter.SPAWN['int'], flush=True)\n"
                     "if sys.argv[2] == 'term':\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "    print('alive')\n"
                     "else:\n"
                     "    try:\n"
                     "        os.kill(os.getpid(), signal.SIGINT)\n"
                     "        time.sleep(2)\n"
                     "        print('not interrupted')\n"
                     "    except KeyboardInterrupt:\n"
                     "        print('interrupted', adapter.SPAWN['int'], flush=True)\n"
                     "    adapter.Channel(sys.argv[1]).close()\n"
                     "    print('spawned')\n")
        for k, then in enumerate(["spawn", "term", "int"]):
            with self.subTest(then=then):
                mark = self.mark(f"6{k}")
                stuck = program(os.path.join(self.dir, f"cut{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, then], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                if then == "spawn":
                    self.assertEqual((p.returncode, out), (0, "1\n0 True None\ninterrupted None\nspawned\n"), err)
                elif then == "term":
                    self.assertEqual((p.returncode, out), (-signal.SIGTERM, "1\n"), err)
                else:
                    self.assertEqual((p.returncode, out), (0, "1\ninterrupted None\nspawned\n"), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_sigterm_cut_while_clearing_still_ends_with_it(self):
        """SIGTERM 을 받아 남은 어댑터를 치우는 동안 Ctrl-C 가 (세 번) 오거나, 부른 프로그램이 둔 다른 처리기(SIGALRM
        따위)가 (두 번까지) 예외를 내도 그 어댑터와 작업 폴더를 남기지 않고 SIGTERM 으로 끝난다. 다 치우고 기본 처리로
        돌려놓은 바로 뒤에 그 예외가 와도 다시 돌려놓아 SIGTERM 으로 끝나고, 돌려놓을 때마다(두 번) 와도 검사기는 끝난다(그
        신호의 종료 코드 143). 고치기 전에는 그 예외가 정리를 끊고 검사기가 Ctrl-C 를 무시한 채 계속 돌았다(뒤의 띄우기는
        끝나기를 기다리며 멈춤). 치우는 동안 Ctrl-C 를 받으면 세 번째가 마지막 다시 치우기를 끊어 어댑터가 남는다. 한 번만
        다시 치울 때는 두 번째 예외에 어댑터가 남았고, 돌려놓은 뒤의 예외에는 검사기가 계속 돌았다."""
        script = os.path.join(self.dir, "termcut.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "def alarm(s, f):\n"
                     "    raise Alarm()\n"
                     "signal.signal(signal.SIGALRM, alarm)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "cut, times = sys.argv[2], int(sys.argv[3])\n"
                     "kill = adapter.Channel.kill\n"
                     "def killed(c, n=[]):\n"
                     "    if cut != 'SIG_DFL' and len(n) < times:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), getattr(signal, cut))\n"
                     "        time.sleep(0.05)\n"
                     "    kill(c)\n"
                     "adapter.Channel.kill = killed\n"
                     "if cut == 'SIG_DFL':      # 기본 처리로 돌려놓은 바로 뒤의 예외(times 번)\n"
                     "    install = signal.signal\n"
                     "    def late(s, h, n=[]):\n"
                     "        old = install(s, h)\n"
                     "        if (s, h) == (signal.SIGTERM, signal.SIG_DFL) and len(n) < times:\n"
                     "            n.append(1)\n"
                     "            raise Alarm()\n"
                     "        return old\n"
                     "    signal.signal = late\n"
                     "try:\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "    print('alive')\n"
                     "except BaseException as e:\n"
                     "    print('cut', type(e).__name__)\n"
                     "    sys.exit(3)\n")
        cases = [("SIGINT", 3, -signal.SIGTERM), ("SIGALRM", 1, -signal.SIGTERM), ("SIGALRM", 2, -signal.SIGTERM),
                 ("SIG_DFL", 1, -signal.SIGTERM), ("SIG_DFL", 2, 128 + signal.SIGTERM)]
        for k, (cut, times, code) in enumerate(cases):
            with self.subTest(cut=cut, times=times):
                mark = self.mark(f"7{k}")
                stuck = program(os.path.join(self.dir, f"termcut{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, cut, str(times)], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (code, ""), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_an_exception_on_any_line_of_the_sigterm_handler_still_ends_with_it(self):
        """SIGTERM 을 받은 on_signal 의 줄 첫머리에서 부른 프로그램의 처리기가 예외를 내도(추적 함수로 흉내 냄) 그 어댑터와
        작업 폴더를 남기지 않고 끝난다. 곧은 길(앞선 예외 없음)에서는 try 의 줄마다 한 번 내고 SIGTERM 으로 끝난다. 끝내기로
        한 뒤 치우기가 한 번 끊겼으면(어댑터를 끝내다 예외) finally 의 다시 치우는 줄, 기본 처리로 돌리는 줄, 그 신호를
        보내는 줄에서 한 번 더 낸다. 다시 치우는 줄이면 SIGTERM 으로, 다 치운 뒤의 두 줄이면 그 신호의 종료 코드(143)로
        끝난다. 줄마다 그 예외를 정말 냈는지도 본다. 빼는 줄: try, except, finally 의 머리 줄(Python 은 거기서 신호를
        처리하지 않고 추적 함수만 거기서 예외를 냄), 띄우는 중이라 미루는 곳과 Ctrl-C 를 둘 수 없을 때의 pass, fork 한
        자식에서만 부르는 forget(이 길로 가지 않음. 미루기와 자식은 다른 시험이 봄), 끝내기로 하기 전에 끊긴 뒤의 except 의 줄과 끝내기로 한 뒤 finally 의 첫 줄(둘째
        예외의 자리. Python 3.13 은 거기서 신호를 처리하지 않고, 3.9 에서는 남은 틈), 셋째 예외의 자리(두 번째로 다시 치우는
        줄과 그 뒤, os._exit). 함수를 부른 자리마다의 예외는 다음 시험이 본다. 고치기 전에는 다 치운 뒤 기본 처리로 돌리거나
        그 신호를 보내는 try 의 줄에서 예외가 오면 그 신호 대신 143 으로 끝났다."""
        script = os.path.join(self.dir, "termline.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "line, cuts, code = int(sys.argv[2]), int(sys.argv[3]), adapter.on_signal.__code__\n"
                     "kill = adapter.Channel.kill\n"
                     "def killed(c, n=[]):\n"
                     "    if len(n) < cuts:     # 끝내기로 한 뒤 치우기를 끊는 앞선 예외\n"
                     "        n.append(1)\n"
                     "        raise Alarm()\n"
                     "    kill(c)\n"
                     "adapter.Channel.kill = killed\n"
                     "def local(frame, event, arg):\n"
                     "    if event == 'line' and frame.f_lineno == line:\n"
                     "        sys.settrace(None)\n"
                     "        frame.f_trace = None\n"
                     "        sys.stderr.write('fired\\n')\n"
                     "        raise Alarm()\n"
                     "    return local\n"
                     "def calls(frame, event, arg):\n"
                     "    return local if frame.f_code is code else None\n"
                     "sys.settrace(calls)\n"
                     "try:\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "    print('alive')\n"
                     "except BaseException as e:\n"
                     "    print('cut', type(e).__name__)\n"
                     "    sys.exit(3)\n")
        source, first = inspect.getsourcelines(adapter.on_signal)
        texts = [text.split("#")[0].strip() for text in source]
        body = next(i for i, text in enumerate(source) if text.rstrip().endswith('"""') and i > 0) + 1
        catch = texts.index("except BaseException:", body)
        final = texts.index("finally:", catch)
        straight = [i for i in range(body, catch) if texts[i] and not texts[i].startswith(("try:", "except"))
                    and texts[i] not in ("return", "pass", "forget()") and not texts[i].startswith('SPAWN["held"]')]
        retry = texts.index("end_live()", final)
        restore = texts.index("signal.signal(signum, signal.SIG_DFL)", retry)
        resend = texts.index("os.kill(PID[0], signum)", restore)
        cases = ([(i, 0, -signal.SIGTERM) for i in straight]
                 + [(retry, 1, -signal.SIGTERM), (restore, 1, 128 + signal.SIGTERM), (resend, 1, 128 + signal.SIGTERM)])
        self.assertEqual(len(straight), 10)
        for k, (i, cuts, code) in enumerate(cases):
            with self.subTest(line=first + i, cuts=cuts, text=texts[i]):
                mark = self.mark(f"96{k:02d}")
                stuck = program(os.path.join(self.dir, f"termline{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, str(first + i), str(cuts)], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (code, ""), err)
                self.assertIn("fired", err.splitlines())
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_an_exception_after_any_call_of_the_sigterm_handler_still_ends_with_it(self):
        """SIGTERM 을 받은 on_signal 에서 부른 함수가 돌아온 자리마다(Python 3.13 이 신호를 처리하는 자리. 3.9 는 이보다
        많음) 부른 프로그램의 처리기가 한 번 예외를 내도(명령마다 도는 추적 함수로 흉내 냄) 어댑터와 작업 폴더를 남기지 않고
        SIGTERM 이나 그 종료 코드(143)로 끝난다. 앞선 예외 없이, 끝내기로 한 뒤 치우기가 한 번 끊긴 뒤, 두 번 끊긴 뒤, 끝내기로
        하기 전에 끊긴 뒤(그 신호를 다시 보낸 처리 안의 자리까지)를 본다. 고치기 전(f6bbb2e)에는 끝내기로 한 뒤 치우기 전에
        finally 의 첫머리에서 함수를 불러(끝내기로 했는지 견주기, 다시 치우는 고리의 range), 앞선 예외가 없어도 그 자리에 온
        예외가 on_signal 을 빠져나가거나(검사기가 Ctrl-C 를 무시한 채 계속 돎) 치우지 않고 143 으로 끝나 어댑터가 남았다. 끝내기로
        하기 전에 끊긴 뒤에는 그 신호를 다시 보내기 전에 프로세스 번호를 묻는 함수를 불러, 그 자리에 온 예외에 그 SIGTERM 을
        잃었다(검사기가 어댑터를 남긴 채 계속 돎)."""
        script = os.path.join(self.dir, "termcall.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import dis, os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "where, cuts, target = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])\n"
                     "code, kill, stale = adapter.on_signal.__code__, adapter.Channel.kill, adapter.drop_stale\n"
                     "def killed(c, n=[]):\n"
                     "    if where == 'kill' and len(n) < cuts:     # 끝내기로 한 뒤 치우기를 끊는 앞선 예외\n"
                     "        n.append(1)\n"
                     "        raise Alarm()\n"
                     "    kill(c)\n"
                     "def early(*a, n=[]):\n"
                     "    if where == 'stale' and len(n) < cuts:    # 끝내기로 하기 전의 앞선 예외\n"
                     "        n.append(1)\n"
                     "        raise Alarm()\n"
                     "    return stale(*a)\n"
                     "adapter.Channel.kill, adapter.drop_stale = killed, early\n"
                     + WARM +
                     "CALLS = ('CALL', 'CALL_KW', 'CALL_FUNCTION_EX',      # 3.13\n"
                     "         'CALL_FUNCTION', 'CALL_FUNCTION_KW', 'CALL_METHOD')     # 3.9\n"
                     "ins = list(dis.get_instructions(code))\n"
                     "after = {a.offset: b.offset for a, b in zip(ins, ins[1:]) if a.opname in CALLS}\n"
                     "seen, last = [0], {}\n"
                     "def local(frame, event, arg):\n"
                     "    frame.f_trace_opcodes = True      # 3.13 은 call 사건에서 세우면 듣지 않음\n"
                     "    if event == 'opcode':\n"
                     "        prev, last[id(frame)] = last.get(id(frame)), frame.f_lasti\n"
                     "        if prev in after and after[prev] == frame.f_lasti:     # 부른 함수가 돌아왔다\n"
                     "            if seen[0] == target:\n"
                     "                sys.settrace(None)\n"
                     "                frame.f_trace = None\n"
                     "                sys.stderr.write('fired\\n')\n"
                     "                raise Alarm()\n"
                     "            seen[0] += 1\n"
                     "    return local\n"
                     "def calls(frame, event, arg):\n"
                     "    return local if frame.f_code is code else None\n"
                     "sys.settrace(calls)\n"
                     "try:\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "    print('alive')\n"
                     "except BaseException as e:\n"
                     "    print('cut', type(e).__name__)\n"
                     "    sys.exit(3)\n")
        fired = {}
        for j, (where, cuts) in enumerate([("kill", 0), ("kill", 1), ("kill", 2), ("stale", 1)]):
            fired[where, cuts] = 0
            for target in range(20):
                with self.subTest(where=where, cuts=cuts, target=target):
                    mark = self.mark(f"97{j}{target:02d}")
                    stuck = program(os.path.join(self.dir, f"termcall{j}{target}"),
                                    f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                    tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                    self.addCleanup(shutil.rmtree, tmp, True)
                    p = subprocess.run([sys.executable, script, stuck, where, str(cuts), str(target)],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                                       env=dict(os.environ, TMPDIR=tmp))
                    out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                    self.assertIn(p.returncode, (-signal.SIGTERM, 128 + signal.SIGTERM), err)
                    self.assertEqual(out, "", err)
                    self.assertTrue(gone(mark))
                    self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])
                if "fired" not in err.splitlines():     # 부른 자리를 다 보았다
                    break
                fired[where, cuts] = target + 1
        self.assertEqual(fired, {("kill", 0): 5, ("kill", 1): 5, ("kill", 2): 5, ("stale", 1): 6})

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_an_exception_after_collecting_a_sigterm_still_ends_with_it(self):
        """띄우는 동안 미룬 SIGTERM 을 거둔 바로 뒤에 부른 프로그램이 둔 처리기(SIGALRM 따위)가 예외를 내도, 그 통로를
        치우고 거둔 SIGTERM 을 다시 보내 그 신호로 끝난다. KeyboardInterrupt 만 그렇게 다루면 그 SIGTERM 을 잃고
        끝나는 중이라는 표지만 남는다."""
        script = os.path.join(self.dir, "collected.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "def alarm(s, f):\n"
                     "    raise Alarm()\n"
                     "signal.signal(signal.SIGALRM, alarm)\n"
                     "real = subprocess.Popen\n"
                     "class Late(real):\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        os.kill(os.getpid(), signal.SIGTERM)     # 띄우는 동안이라 미룬다\n"
                     "subprocess.Popen = Late\n"
                     "take = adapter.take_held\n"
                     "def taken(*a, n=[]):\n"
                     "    r = take(*a)\n"
                     "    if r and not n:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGALRM)\n"
                     "    return r\n"
                     "adapter.take_held = taken\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except Alarm:\n"
                     "    print('alarm', flush=True)\n"
                     "time.sleep(2)\n"
                     "print('alive', adapter.SPAWN['stop'], len(adapter.LIVE))\n")
        mark = self.mark("890")
        stuck = program(os.path.join(self.dir, "collected"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (-signal.SIGTERM, ""), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_left_by_a_cut_close_is_dropped(self):
        """치우는 동안 미룬 Ctrl-C 를 거두기 바로 전에 또 Ctrl-C 가 와 close 가 끊기면 미룬 것이 남는다. 다음 띄우기는
        그것을 거두지 않고(미룬 틀이 아님) 버린다. 그래서 뒤의 띄우기와 치우기에 아무도 누르지 않은 KeyboardInterrupt 가
        나지 않고, 끝난 틀을 붙들지도 않는다."""
        script = os.path.join(self.dir, "stale.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import signal, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "take = adapter.take_ints\n"
                     "def cut(into, owner, n=[]):\n"
                     "    if not n and owner.f_code is adapter.Channel.close.__code__:\n"
                     "        n.append(1)\n"
                     "        adapter.SPAWN['ints'].append((owner, signal.SIGINT))    # 치우는 동안 미룬 Ctrl-C\n"
                     "        raise KeyboardInterrupt     # 그것을 거두기 바로 전의 Ctrl-C\n"
                     "    return take(into, owner)\n"
                     "adapter.take_ints = cut\n"
                     "try:\n"
                     "    ch.close()\n"
                     "except KeyboardInterrupt:\n"
                     "    print('interrupted', len(adapter.SPAWN['ints']), flush=True)\n"
                     "adapter.Channel(sys.argv[1]).close()\n"
                     "print('spawned', adapter.SPAWN['ints'], len(adapter.LIVE))\n")
        mark = self.mark("891")
        stuck = program(os.path.join(self.dir, "stale"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (0, "interrupted 1\nspawned [] 0\n"), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_channel_spawned_while_ending_is_ended_too(self):
        """SIGTERM 을 받아 남은 어댑터를 치우는 동안 부른 프로그램의 신호 처리기가 주 스레드에서 어댑터를 띄우면, 그
        띄우기는 띄우지 않고 그 신호를 다시 보내(띄우는 스레드가 없음) 어댑터와 작업 폴더를 남기지 않고 SIGTERM 으로
        끝난다. 고치기 전에는 그 띄우기가 끝나기를 끝없이 기다렸다(끝내는 것이 그 아래의 on_signal 임)."""
        script = os.path.join(self.dir, "ending.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "inner = []\n"
                     "signal.signal(signal.SIGUSR1, lambda s, f: inner.append(adapter.Channel(sys.argv[2])))\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "kill = adapter.Channel.kill\n"
                     "def killed(c, n=[]):\n"
                     "    if not n:\n"
                     "        n.append(1)\n"
                     "        os.kill(os.getpid(), signal.SIGUSR1)\n"
                     "    kill(c)\n"
                     "adapter.Channel.kill = killed\n"
                     "os.kill(os.getpid(), signal.SIGTERM)\n"
                     "time.sleep(2)\n"
                     "print('alive', len(inner))\n")
        first, nested = self.mark("892"), self.mark("893")
        a = program(os.path.join(self.dir, "ending"), f"#!/bin/sh\nexec sleep {first} 2>/dev/null\n")
        b = program(os.path.join(self.dir, "ended"), f"#!/bin/sh\nexec sleep {nested} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, a, b], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (-signal.SIGTERM, ""), err)
        self.assertTrue(gone(first))
        self.assertTrue(gone(nested))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_stop_left_behind_still_ends(self):
        """끝내기가 끊겨 끝나는 중이라는 표지(stop)만 남았어도(부른 프로그램의 처리기가 끝내기에서 벗어나게 한 따위) 주
        스레드의 다음 띄우기는 끝없이 기다리지 않고, 띄우는 스레드가 없으면 그 신호를 다시 보내 끝난다."""
        script = os.path.join(self.dir, "left_stop.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import signal, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "adapter.SPAWN['stop'] = signal.SIGTERM      # 끝내기가 끊겨 남은 표지\n"
                     "adapter.Channel(sys.argv[1])\n"
                     "print('spawned')\n")
        mark = self.mark("894")
        stuck = program(os.path.join(self.dir, "left_stop"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (-signal.SIGTERM, ""), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_ctrl_c_held_by_a_cut_spawn_is_dropped_when_the_next_spawn_takes_over(self):
        """띄우는 동안 미룬 Ctrl-C 가 남은 채 그 띄우기가 부른 프로그램의 처리기의 예외로 끊기면(Ctrl-C 를 미루는 처리기가
        남음), 다음 띄우기는 그 미루기를 넘겨받아 기본 처리로 돌려놓으며 남은 Ctrl-C 를 버린다(미룬 틀이 스택에 없음).
        닫기도 새로 미루며 버리므로 닫기 전에 본다."""
        script = os.path.join(self.dir, "takeover.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "real = adapter.Channel.settle\n"
                     "def cut(self, *a):\n"
                     "    adapter.Channel.settle = real\n"
                     "    os.kill(os.getpid(), signal.SIGINT)      # 띄우는 동안 미룬 Ctrl-C\n"
                     "    time.sleep(0.05)\n"
                     "    raise RuntimeError('handler')\n"
                     "adapter.Channel.settle = cut\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except RuntimeError:\n"
                     "    pass\n"
                     "now = signal.getsignal\n"
                     "print(len(adapter.SPAWN['ints']), now(signal.SIGINT) is adapter.hold_int, flush=True)\n"
                     "ch = adapter.Channel(sys.argv[1])      # 닫기 전에 본다(닫기의 미루기도 버림)\n"
                     "print(len(adapter.SPAWN['ints']), now(signal.SIGINT) is signal.default_int_handler, flush=True)\n"
                     "ch.close()\n")
        mark = self.mark("895")
        stuck = program(os.path.join(self.dir, "takeover"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, stuck], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
                           env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (0, "1 True\n0 True\n"), err)
        self.assertTrue(gone(mark))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "fork") and hasattr(os, "killpg") and os.path.isdir("/proc"),
                         "fork, 프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_forked_child_leaves_the_parents_adapter_alone(self):
        """부른 프로그램이 fork 로 가른 자식이 끝나거나(atexit) SIGTERM 을 받아도 부모의 어댑터를 끝내거나 그 작업 폴더를
        지우지 않는다. 다른 스레드가 띄우는 중에 갈랐어도 자식은 SIGTERM 에 곧 끝난다. 자식의 forget 이 둘 다 끊겨도(Ctrl-C
        따위) 끝날 때 마저 한다(cut). 그 자식이 제 어댑터를 띄우면 띄우기 전에 마저 해, 끝나거나 SIGTERM 을 받을 때 그 어댑터와
        폴더를 치운다(own, ownterm). 두 forget 이 무엇을 비우기도 전에 끊긴 자식이 띄우는 동안(LIVE 에 넣기 전) SIGTERM 을
        받아도 그 어댑터를 치우고 끝난다(spawnterm). 자식의 forget 을 끊은 신호 처리기가 제 어댑터를 띄워도(겹쳐 부른 forget
        이 마친 뒤 바깥의 forget 이 이어 돎) 그 어댑터와 폴더를 치운다(띄우기의 상태를 비운 바로 뒤: nested, nestedterm. 옮길
        통로를 고른 바로 뒤: nestedafter). 고치기 전에는 자식이 물려받은 LIVE 의 어댑터를 끝내고 그 폴더를 지웠고, 띄우는
        중이라는 표지를 물려받은 자식은 SIGTERM 을 끝없이 미루었다. 띄우기 전에 마저 하지 않으면 나중의 forget 이 자식의
        어댑터를 부모의 것으로 알고 LIVE 에서 빼거나(f6efea3) 띄우는 중이라는 표지를 지워(spawnterm) 그 어댑터와 폴더가
        남았고, forget 이 LIVE 를 다 비우면 이어 도는 바깥의 forget 이 처리기가 띄운 것을 빼 남았다(8dbc521)."""
        script = os.path.join(self.dir, "fork.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "class Cut(set):\n"
                     "    home, done = os.getpid(), []\n"
                     "    def difference_update(self, *a):\n"
                     "        if os.getpid() != self.home and len(self.done) < 2:\n"
                     "            self.done.append(1)\n"
                     "            os.write(1, b'cut\\n')     # 넣은 것이 일어났다(시험이 표준 출력에서 그 줄을 본다)\n"
                     "            raise KeyboardInterrupt     # 자식의 두 forget 이 LIVE 를 비우기 전의 Ctrl-C\n"
                     "        super().difference_update(*a)\n"
                     "def poke(kind):\n"
                     "    class Poke(kind):\n"
                     "        def update(self, *a, **k):\n"
                     "            super().update(*a, **k)\n"
                     "            if os.getpid() != Cut.home and not Poke.done:\n"
                     "                Poke.done = True\n"
                     "                os.write(1, b'poke\\n')\n"
                     "                os.kill(os.getpid(), signal.SIGUSR1)    # 자식의 forget 을 끊은 처리기가 제 어댑터를 띄운다\n"
                     "    Poke.done = False\n"
                     "    return Poke\n"
                     "class Os:\n"
                     "    entry = []\n"
                     "    def __getattr__(self, name):\n"
                     "        return getattr(os, name)\n"
                     "    def getpid(self):\n"
                     "        if sys._getframe(1).f_code is adapter.forget.__code__ and os.getpid() != Cut.home \\\n"
                     "                and len(self.entry) < 2:\n"
                     "            self.entry.append(1)\n"
                     "            os.write(1, b'entry\\n')\n"
                     "            raise KeyboardInterrupt     # 자식의 두 forget 이 무엇을 비우기도 전의 Ctrl-C\n"
                     "        return os.getpid()\n"
                     "real = adapter.subprocess.Popen\n"
                     "def popen(*a, **k):\n"
                     "    p = real(*a, **k)\n"
                     "    if os.getpid() != Cut.home:\n"
                     "        os.write(1, b'term\\n')\n"
                     "        os.kill(os.getpid(), signal.SIGTERM)    # 자식이 띄운 바로 뒤(LIVE 에 넣기 전)의 SIGTERM\n"
                     "    return p\n"
                     "mine = []\n"
                     "how = sys.argv[2]\n"
                     "if how in ('cut', 'own', 'ownterm'):\n"
                     "    adapter.LIVE = Cut()\n"
                     "if how in ('nested', 'nestedterm'):      # 띄우기의 상태를 비운 바로 뒤\n"
                     "    adapter.SPAWN = poke(dict)(adapter.SPAWN)\n"
                     "if how == 'nestedafter':      # 옮길 통로를 GONE 에 넣은 바로 뒤\n"
                     "    adapter.GONE = poke(set)()\n"
                     "if how.startswith('nested'):\n"
                     "    def spawn(*a):\n"
                     "        mine.append(adapter.Channel(sys.argv[1]))\n"
                     "        os.write(1, b'spawned\\n')\n"
                     "    signal.signal(signal.SIGUSR1, spawn)\n"
                     "if how == 'spawnterm':\n"
                     "    adapter.os = Os()\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "if how == 'busy':\n"
                     "    adapter.SPAWN['busy'][-1] = sys._getframe()     # 다른 스레드가 띄우는 중(자식에는 없음)\n"
                     "pid = os.fork()\n"
                     "if pid == 0:\n"
                     "    if how in ('own', 'ownterm'):\n"
                     "        mine = adapter.Channel(sys.argv[1])     # 두 forget 이 끊긴 자식이 제 어댑터를 띄운다\n"
                     "    if how == 'spawnterm':\n"
                     "        adapter.subprocess.Popen = popen\n"
                     "        mine = adapter.Channel(sys.argv[1])     # 두 forget 이 끊긴 자식이 띄우는 동안 SIGTERM 을 받는다\n"
                     "    if how in ('exit', 'cut', 'own', 'nested', 'nestedafter'):\n"
                     "        sys.exit(0)\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "    os._exit(7)\n"
                     "adapter.SPAWN['busy'].pop(-1, None)\n"
                     "_, status = os.waitpid(pid, 0)\n"
                     "print(os.waitstatus_to_exitcode(status), ch.p.poll() is None, os.path.isdir(ch.work),\n"
                     "      len(adapter.LIVE), flush=True)\n"
                     "ch.close()\n")
        term, cut, nested = -signal.SIGTERM, "cut\ncut\n", "poke\nspawned\n"
        # 자식이 넣은 끊김이나 신호가 일어났는지도 본다(그 줄이 없으면 그 꼴은 끊기지 않은 꼴과 같아져 아무것도 보지 않음)
        for k, (how, code, seen) in enumerate([("exit", 0, ""), ("term", term, ""), ("busy", term, ""), ("cut", 0, cut),
                                               ("own", 0, cut), ("ownterm", term, cut), ("nested", 0, nested),
                                               ("nestedterm", term, nested), ("nestedafter", 0, nested),
                                               ("spawnterm", term, "entry\nentry\nterm\n")]):
            with self.subTest(how=how):
                mark = self.mark(f"88{k}")
                stuck = program(os.path.join(self.dir, f"fork{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (0, f"{seen}{code} True True 1\n"), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "fork") and hasattr(os, "killpg") and os.path.isdir("/proc")
                         and sys.version_info >= (3, 13),
                         "fork, 프로세스 그룹과 /proc 이 있고 multiprocessing 의 fork 일꾼이 atexit 을 돌리는 곳(3.13부터)에서만")
    def test_a_multiprocessing_fork_worker_clears_its_own_adapter_at_exit(self):
        """어댑터를 띄운 프로세스가 multiprocessing 의 fork 방식으로 띄운 일꾼이 제 어댑터를 닫지 않고 끝나도 그 어댑터와
        작업 폴더를 치운다(부모의 것은 그대로). 그 일꾼은 물려받은 atexit 을 비우고 끝에 돌리므로, 자식이 처음 띄울 때
        exit_live 를 다시 건다. 고치기 전에는 물려받은 표지(GUARD) 때문에 다시 걸지 않아 일꾼의 어댑터와 폴더가 남았다."""
        script = os.path.join(self.dir, "mpwork.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import multiprocessing, os, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "def work(path):\n"
                     "    adapter.Channel(path)      # 닫지 않고 끝난다\n"
                     "if __name__ == '__main__':\n"
                     "    ch = adapter.Channel(sys.argv[1])\n"
                     "    p = multiprocessing.get_context('fork').Process(target=work, args=(sys.argv[2],))\n"
                     "    p.start()\n"
                     "    p.join()\n"
                     "    print(p.exitcode, ch.p.poll() is None, os.path.isdir(ch.work), flush=True)\n"
                     "    ch.close()\n")
        mine, theirs = self.mark("8990"), self.mark("8991")
        parent = program(os.path.join(self.dir, "mpparent"), f"#!/bin/sh\nexec sleep {mine} 2>/dev/null\n")
        worker = program(os.path.join(self.dir, "mpworker"), f"#!/bin/sh\nexec sleep {theirs} 2>/dev/null\n")
        tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
        self.addCleanup(shutil.rmtree, tmp, True)
        p = subprocess.run([sys.executable, script, parent, worker], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=30, env=dict(os.environ, TMPDIR=tmp))
        out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
        self.assertEqual((p.returncode, out), (0, "0 True True\n"), err)
        self.assertTrue(gone(theirs))
        self.assertTrue(gone(mine))
        self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "fork") and hasattr(os, "killpg") and os.path.isdir("/proc"),
                         "fork, 프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_forked_child_does_not_keep_the_adapters_input_open(self):
        """fork 로 가른 자식이 살아 있는 동안에도 부모가 어댑터의 표준 입력을 닫으면 어댑터가 곧 안다(EOF 에 끝남). 자식의 첫
        forget 이 LIVE 를 비운 바로 뒤에 끊겨도(Ctrl-C 따위) 둘째 forget 이 마저 돌린다(cut). 고치기 전에는 자식이 물려받은
        파이프를 쥐어 어댑터가 EOF 를 받지 못했고, 부모는 GRACE 를 다 기다린 뒤 어댑터를 죽였다. cut 은 돌릴 통로를 첫
        forget 만 쥐던 때(52e46d9) 그랬다."""
        script = os.path.join(self.dir, "forkpipe.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "class Cut(set):\n"
                     "    home, done = os.getpid(), []\n"
                     "    def difference_update(self, *a):\n"
                     "        super().difference_update(*a)\n"
                     "        if os.getpid() != self.home and not self.done:\n"
                     "            self.done.append(1)\n"
                     "            os.write(1, b'cut\\n')     # 넣은 것이 일어났다\n"
                     "            raise KeyboardInterrupt     # 자식의 첫 forget 이 LIVE 를 비운 바로 뒤의 Ctrl-C\n"
                     "if sys.argv[3] == 'cut':\n"
                     "    adapter.LIVE = Cut()\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "pid = os.fork()\n"
                     "if pid == 0:\n"
                     "    time.sleep(2)\n"
                     "    os._exit(0)\n"
                     "print(ch.end(adapter.GRACE), os.path.exists(sys.argv[2]), flush=True)\n"
                     "ch.close()\n"
                     "os.waitpid(pid, 0)\n")
        for k, how in enumerate(["plain", "cut"]):
            with self.subTest(how=how):
                seen = os.path.join(self.dir, f"eof-seen{k}")
                eof = program(os.path.join(self.dir, f"forkpipe{k}"), f"#!/bin/sh\ncat >/dev/null\n: > '{seen}'\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, eof, seen, how], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (0, ("cut\n" if how == "cut" else "") + "0 True\n"), err)
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and hasattr(signal, "pthread_sigmask") and os.path.isdir("/proc"),
                         "프로세스 그룹, pthread_sigmask 와 /proc 이 있는 곳에서만")
    def test_a_sigterm_while_the_main_thread_blocks_it_still_ends_with_it(self):
        """주 스레드가 SIGTERM 을 막아 둔 동안(multiprocessing 의 resource_tracker 따위) 다른 스레드가 받은 SIGTERM 에도
        어댑터를 치우고 SIGTERM 으로 끝난다. 끝내기로 하기 전에 Ctrl-C 가 끊어도 같다(다시 보낸 신호는 다른 스레드가 받음).
        그 신호를 이 스레드에만 보내던 때(signal.raise_signal)에는 막힌 주 스레드에 남아, 곧은 길은 143 으로 끝났고 Ctrl-C
        가 끊은 뒤에는 그 KeyboardInterrupt 를 잡은 프로그램이 어댑터를 남긴 채 계속 돌았다."""
        script = os.path.join(self.dir, "masked.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, threading, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "threading.Thread(target=time.sleep, args=(30,), daemon=True).start()\n"
                     "signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})\n"
                     "if sys.argv[2] == 'cut':\n"
                     "    stale = adapter.drop_stale\n"
                     "    def early(*a, n=[]):\n"
                     "        if not n:\n"
                     "            n.append(1)\n"
                     "            os.kill(os.getpid(), signal.SIGINT)\n"
                     "            time.sleep(0.05)\n"
                     "        return stale(*a)\n"
                     "    adapter.drop_stale = early\n"
                     "try:\n"
                     "    os.kill(os.getpid(), signal.SIGTERM)\n"
                     "    time.sleep(2)\n"
                     "except KeyboardInterrupt:\n"
                     "    pass\n"
                     "time.sleep(2)\n"
                     "print('alive', flush=True)\n")
        for k, how in enumerate(["plain", "cut"]):
            with self.subTest(how=how):
                mark = self.mark(f"85{k + 1}")
                stuck = program(os.path.join(self.dir, f"masked{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (-signal.SIGTERM, ""), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isfile("/proc/self/status"), "프로세스 그룹과 Linux 의 /proc 에서만")
    def test_a_sigterm_handler_set_outside_the_signal_module_is_kept(self):
        """부른 프로그램이 signal 모듈 밖에서 둔 SIGTERM 의 처리(faulthandler.register: 스택을 찍고 계속 돎)는 건드리지
        않는다(signal.getsignal 은 그것을 기본 처리로 봄). 그런 처리가 없는 SIGHUP 에는 처리기를 둔다(물려받은 무시는
        걷고 봄). 프로세스 이름이 ASCII 가 아니어도(#! 로 바로 실행한 한글 이름의 스크립트 따위) 같다. 고치기 전에는 그
        처리를 on_signal 로 바꾸어 SIGTERM 에 검사기가 끝났고, 그 뒤에도 이름이 ASCII 가 아니면 그랬다(/proc 의 상태를
        ASCII 로 읽다 실패함)."""
        script = os.path.join(self.dir, "outside.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import faulthandler, os, signal, sys, time\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "signal.signal(signal.SIGHUP, signal.SIG_DFL)      # 물려받은 무시를 걷음(nohup 따위)\n"
                     "if sys.argv[2] == 'name':\n"
                     "    try:\n"
                     "        with open('/proc/self/comm', 'wb') as fh:\n"
                     "            fh.write('검사기'.encode('utf-8'))\n"
                     "    except OSError:\n"
                     "        print('unnamed')\n"
                     "        sys.exit(0)\n"
                     "faulthandler.register(signal.SIGTERM)\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "mine, now = adapter.on_signal, signal.getsignal\n"
                     "print(now(signal.SIGTERM) is mine, now(signal.SIGHUP) is mine, flush=True)\n"
                     "os.kill(os.getpid(), signal.SIGTERM)\n"
                     "time.sleep(0.2)\n"
                     "print('alive', ch.p.poll() is None, flush=True)\n"
                     "ch.close()\n")
        for k, how in enumerate(["plain", "name"]):
            with self.subTest(how=how):
                mark = self.mark(f"86{2 + k}")
                stuck = program(os.path.join(self.dir, f"outside{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                if out == "unnamed\n":
                    self.skipTest("/proc/self/comm 에 쓸 수 없는 곳")
                self.assertEqual((p.returncode, out), (0, "False True\nalive True\n"), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "fork") and hasattr(os, "killpg") and hasattr(signal, "pthread_sigmask")
                         and os.path.isdir("/proc"), "fork, 프로세스 그룹, pthread_sigmask 와 /proc 이 있는 곳에서만")
    def test_a_sigterm_to_a_child_before_it_forgets_reaches_only_the_child(self):
        """fork 로 가른 자식이 forget 보다 먼저 건 fork 의 처리(threading 따위)가 도는 동안 SIGTERM 을 받아도 부모와 그
        어댑터, 작업 폴더는 남고 자식만 SIGTERM 으로 끝난다(그보다 앞서 CPython 이 fork 뒤에 신호를 정리하기 전에 온 것은
        파이썬의 처리기를 둔 다른 프로그램처럼 사라진다. multiprocessing 의 Process.start() 바로 뒤의 terminate() 따위). 자식의
        on_signal 이 스스로 알아보고 forget 을 먼저 한다. 그 forget 이 LIVE 를 비우기 전에 끊기거나(cut) 번호를 적기 전에
        끊겨도(entry. Ctrl-C 따위) 같다(on_signal 이 먼저 번호를 적어 다시 보내는 신호는 자식에 감). 부모의 신호 가림은
        그대로다. 고치기 전(b373af2)에는 그 자식의 on_signal 이 그 신호를 부모에게 보내 부모가 끝났고, 그
        전(e60d6c4)에는 부모의 어댑터를 끝내고 그 작업 폴더를 지웠다. cut 은 fork 하는 동안 신호를 막고 forget 의 끝에 풀던
        때(52e46d9) 부모의 어댑터를 끝내고 그 작업 폴더를 지웠다."""
        script = os.path.join(self.dir, "forkearly.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, sys, time\n"
                     "os.register_at_fork(after_in_child=lambda: os.kill(os.getpid(), signal.SIGTERM))    # 먼저 건 처리\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "class Cut(set):\n"
                     "    home, done = os.getpid(), []\n"
                     "    def difference_update(self, *a):\n"
                     "        if os.getpid() != self.home and not self.done:\n"
                     "            self.done.append(1)\n"
                     "            os.write(1, b'cut\\n')     # 넣은 것이 일어났다\n"
                     "            raise KeyboardInterrupt     # 자식의 forget 이 LIVE 를 비우기 전의 Ctrl-C\n"
                     "        super().difference_update(*a)\n"
                     "class Os:\n"
                     "    def __getattr__(self, name):\n"
                     "        return getattr(os, name)\n"
                     "    def getpid(self):\n"
                     "        if sys._getframe(1).f_code is adapter.forget.__code__ and not Cut.done \\\n"
                     "                and os.getpid() != Cut.home:\n"
                     "            Cut.done.append(1)\n"
                     "            os.write(1, b'entry\\n')\n"
                     "            raise KeyboardInterrupt     # 자식의 forget 이 번호를 적기 전의 Ctrl-C\n"
                     "        return os.getpid()\n"
                     "if sys.argv[2] == 'cut':\n"
                     "    adapter.LIVE = Cut()\n"
                     "elif sys.argv[2] == 'entry':\n"
                     "    adapter.os = Os()\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "pid = os.fork()\n"
                     "if pid == 0:\n"
                     "    time.sleep(2)\n"
                     "    os._exit(7)\n"
                     "_, status = os.waitpid(pid, 0)\n"
                     "print(os.waitstatus_to_exitcode(status), ch.p.poll() is None, os.path.isdir(ch.work),\n"
                     "      signal.SIGTERM in signal.pthread_sigmask(signal.SIG_BLOCK, ()), flush=True)\n"
                     "ch.close()\n")
        for k, how in enumerate(["plain", "cut", "entry"]):
            with self.subTest(how=how):
                mark = self.mark(f"86{4 + 5 * k}")
                stuck = program(os.path.join(self.dir, f"forkearly{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                seen = {"plain": "", "cut": "cut\n", "entry": "entry\n"}[how]
                self.assertEqual((p.returncode, out), (0, f"{seen}{-signal.SIGTERM} True True False\n"), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "fork") and hasattr(os, "killpg") and os.path.isdir("/proc"),
                         "fork, 프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_signal_during_fork_reaches_the_caller(self):
        """fork 하는 동안 온 신호(Ctrl-C, 부른 프로그램이 처리기를 둔 SIGTERM)의 예외는 os.fork 를 부른 쪽에 간다. 이 모듈은
        부모 쪽에서 fork 를 감싸는 처리를 걸지 않는다. 그런 처리를 걸던 때(52e46d9)는 그 예외가 그 처리 안에서 나 CPython 이
        찍고 버려, 그 프로그램은 Ctrl-C 를 받지 못한 채 계속 돌았다. 신호는 C 로 된 fork 의 처리(ctypes 의 kill)가 보내
        파이썬 코드가 그 사이에 돌지 않게 한다. 물려받은 Ctrl-C 의 무시(sh 의 & 따위)는 기본 처리로 돌려놓는다. logging 이
        먼저 불린 곳에서는 그 모듈이 부모 쪽에 건 파이썬 함수가 예외를 삼켜 건너뛴다(표준 라이브러리에서 그런 함수를 거는
        것은 logging 뿐이다. 다른 모듈이 건 것은 알아보지 않아 실패함)."""
        try:
            import ctypes
            ctypes.CDLL(None).kill
        except (ImportError, OSError, AttributeError):
            self.skipTest("ctypes 로 libc 의 kill 을 부를 수 있는 곳에서만")
        script = os.path.join(self.dir, "forksig.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import ctypes, functools, os, signal, sys\n"
                     "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
                     "if 'logging' in sys.modules:     # 부모 쪽에 파이썬 함수를 건다(그 함수가 예외를 찍고 버림)\n"
                     "    print('logging', flush=True)\n"
                     "    sys.exit(0)\n"
                     "sig = signal.SIGINT if sys.argv[2] == 'int' else signal.SIGTERM\n"
                     "if sig == signal.SIGTERM:\n"
                     "    signal.signal(signal.SIGTERM, lambda *a: sys.exit(3))     # 부른 프로그램의 처리기\n"
                     "os.register_at_fork(before=functools.partial(ctypes.CDLL(None).kill, os.getpid(), sig))\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "try:\n"
                     "    if os.fork() == 0:\n"
                     "        os._exit(0)\n"
                     "    said = 'swallowed'\n"
                     "except KeyboardInterrupt:\n"
                     "    said = 'raised'\n"
                     "except SystemExit as e:\n"
                     "    said = f'raised {e.code}'\n"
                     "os.wait()\n"
                     "ch.close()\n"
                     "print(said, flush=True)\n")
        for k, (how, said) in enumerate([("int", "raised\n"), ("term", "raised 3\n")]):
            with self.subTest(how=how):
                mark = self.mark(f"89{8 + k}")
                stuck = program(os.path.join(self.dir, f"forksig{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, how], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                if (p.returncode, out) == (0, "logging\n"):
                    self.skipTest("logging 이 먼저 불려 부모 쪽에 파이썬 fork 처리가 걸린 곳(sitecustomize 따위)")
                self.assertEqual((p.returncode, out), (0, said), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_held_sigterm_cut_before_it_is_collected_still_ends_with_it(self):
        """띄우는 동안 미룬 SIGTERM 을 거두기 전에 부른 프로그램의 처리기가 예외를 내도 그 SIGTERM 을 잃지 않는다. settle 에
        들자마자 오면(그 예외는 부른 쪽에 가고 SIGTERM 은 표에 남음) 다른 스레드의 띄우기가 기다리며 그 신호를 다시 보내
        SIGTERM 으로 끝난다. settle 이 띄우는 틀을 꺼낼 때 오면 표에서 빼고 곧 다시 보낸다. 띄운 뒤의 Channel.__init__ 은
        틀을 꺼내지 않는다(init. settle 의 try 밖이라 그 자리의 예외는 settle 에 들자마자 온 것과 같음). 고치기 전에는 settle
        에 들자마자 온 예외 뒤에 그 SIGTERM 을 처리하지 않은 채 돌았고 다른 스레드의 띄우기는 끝없이 기다렸다. init 은
        __init__ 이 꺼낸 틀을 settle 에 넘기던 때(b373af2) 그 자리에서 끊겼다."""
        script = os.path.join(self.dir, "heldcut.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, signal, subprocess, sys, threading\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "sent, real = [], subprocess.Popen\n"
                     "class Late(real):\n"
                     "    def __init__(self, *a, **k):\n"
                     "        super().__init__(*a, **k)\n"
                     "        if not sent:\n"
                     "            sent.append(1)\n"
                     "            os.kill(os.getpid(), signal.SIGTERM)     # 띄우는 동안이라 미룬다\n"
                     "subprocess.Popen = Late\n"
                     "if sys.argv[2] == 'entry':\n"
                     "    settle = adapter.Channel.settle\n"
                     "    def cut(self, *a):     # settle 에 들자마자 온 처리기의 예외\n"
                     "        adapter.Channel.settle = settle\n"
                     "        raise Alarm()\n"
                     "    adapter.Channel.settle = cut\n"
                     "else:\n"
                     "    code = adapter.Channel.settle if sys.argv[2] == 'frame' else adapter.Channel.__init__\n"
                     "    code = code.__code__\n"
                     "    class Sys:\n"
                     "        def __getattr__(self, name):\n"
                     "            return getattr(sys, name)\n"
                     "        def _getframe(self, depth=0):\n"
                     "            if sys._getframe(1).f_code is code and len(sent) == 1:\n"
                     "                sent.append(2)\n"
                     "                raise Alarm()     # 띄운 뒤에 띄우는 틀을 꺼낼 때 온 처리기의 예외\n"
                     "            return sys._getframe(depth + 1)\n"
                     "    adapter.sys = Sys()\n"
                     "try:\n"
                     "    adapter.Channel(sys.argv[1])\n"
                     "except Alarm:\n"
                     "    print('cut', flush=True)\n"
                     "t = threading.Thread(target=adapter.Channel, args=(sys.argv[1],), daemon=True)\n"
                     "t.start()\n"
                     "t.join(10)\n"
                     "print('stuck', flush=True)\n")
        for k, (where, said) in enumerate([("entry", "cut\n"), ("frame", ""), ("init", "")]):
            with self.subTest(where=where):
                mark = self.mark(f"86{5 + k}")
                stuck = program(os.path.join(self.dir, f"heldcut{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, where], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (-signal.SIGTERM, said), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    def test_collecting_held_signals_loses_none_at_any_opcode(self):
        """미룬 SIGTERM, SIGHUP 을 거두는 동안(take_held) 어느 opcode 에서 부른 프로그램의 처리기가 예외를 내도 그 신호는
        거둔 쪽이나 표에 남는다(끊긴 settle 은 둘에서 모아 다시 보냄). 고치기 전에는 표에서 뺀 바로 뒤, 거둔 쪽에 넣기
        전에 끊기면 그 신호를 잃었다."""
        class Cut(Exception):
            pass

        code, saved, old = adapter.take_held.__code__, dict(adapter.SPAWN), sys.gettrace()
        self.addCleanup(adapter.SPAWN.update, saved)
        warm_opcodes()
        k = 0
        while True:
            adapter.SPAWN.update(busy={}, held=[signal.SIGTERM])
            got, seen = [], [0]

            def opcode(frame, event, arg):
                frame.f_trace_opcodes = True        # 3.13 은 call 사건에서 세우면 듣지 않음
                if event == "opcode":
                    seen[0] += 1
                    if seen[0] > k:
                        raise Cut()
                return opcode

            def call(frame, event, arg):
                return opcode if frame.f_code is code else None

            sys.settrace(call)
            try:
                adapter.take_held(got)
                cut = False
            except Cut:
                cut = True
            finally:
                sys.settrace(old)
            with self.subTest(opcode=k):
                self.assertIn(signal.SIGTERM, got + adapter.SPAWN["held"])
            if not cut:
                break
            k += 1
        self.assertGreater(k, 5)        # 예외를 정말 냈다

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_an_exception_while_removing_the_folder_leaves_no_folder(self):
        """작업 폴더를 지우는 동안 부른 프로그램의 처리기가 예외를 내도 폴더가 남지 않는다. OSError 가 아닌 예외는 부른
        쪽에 가고 그 통로는 LIVE 에 남아 검사기가 끝날 때 지운다. OSError 인 예외(TimeoutError 따위)는 지우기의 실패와
        가르지 못해 삼키지만 한 번 더 지운다. 고치기 전에는 Python 3.9 의 rmtree 가 그 예외를 삼켜 폴더를 남긴 채 그 통로를
        LIVE 에서 뺐다(TimeoutError 면 3.13 도)."""
        script = os.path.join(self.dir, "rmcut.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("import os, sys\n"
                     f"sys.path.insert(0, {conformance.PROTOTYPE!r})\n"
                     "from goethe_lang import adapter\n"
                     "class Alarm(Exception):\n"
                     "    pass\n"
                     "kind = {'Alarm': Alarm, 'TimeoutError': TimeoutError}[sys.argv[2]]\n"
                     "ch = adapter.Channel(sys.argv[1])\n"
                     "real = os.lstat\n"
                     "def lstat(path, *a, n=[], **k):\n"
                     "    if path == ch.work and not n:     # 지우기 시작에 온 처리기의 예외\n"
                     "        n.append(1)\n"
                     "        raise kind()\n"
                     "    return real(path, *a, **k)\n"
                     "os.lstat = lstat\n"
                     "try:\n"
                     "    ch.close()\n"
                     "    print('closed', os.path.isdir(ch.work), ch in adapter.LIVE)\n"
                     "except Alarm:\n"
                     "    print('cut', os.path.isdir(ch.work), ch in adapter.LIVE)\n")
        for k, (kind, want) in enumerate([("Alarm", "cut True True\n"), ("TimeoutError", "closed False False\n")]):
            with self.subTest(kind=kind):
                mark = self.mark(f"89{k}")
                stuck = program(os.path.join(self.dir, f"rmcut{k}"), f"#!/bin/sh\nexec sleep {mark} 2>/dev/null\n")
                tmp = tempfile.mkdtemp(prefix="goethe-c18-tmp-")
                self.addCleanup(shutil.rmtree, tmp, True)
                p = subprocess.run([sys.executable, script, stuck, kind], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=30, env=dict(os.environ, TMPDIR=tmp))
                out, err = p.stdout.decode("utf-8"), p.stderr.decode("utf-8", "replace")
                self.assertEqual((p.returncode, out), (0, want), err)
                self.assertTrue(gone(mark))
                self.assertEqual([f for f in os.listdir(tmp) if f.startswith("goethe-adapter-")], [])

    @unittest.skipUnless(hasattr(os, "killpg"), "프로세스 그룹이 있는 곳에서만")
    def test_a_closed_channel_is_freed_without_the_garbage_collector(self):
        """띄우고 치운 통로와 그 Popen, 부른 틀의 지역 변수는 gc 없이도 곧 놓인다. 고치기 전에는 띄우는 틀과 치우는 틀이
        스스로를 지역 변수로 쥐어(Ctrl-C 를 미루는 틀) gc 가 돌 때까지 그것들과 부른 틀들이 남았다."""
        idle = program(os.path.join(self.dir, "idle"), "#!/bin/sh\nexec sleep 30\n")

        class Big:
            pass

        def use():
            big = Big()
            ch = adapter.Channel(idle)
            ch.close()
            return weakref.ref(ch), weakref.ref(ch.p), weakref.ref(big)
        gc.collect()
        gc.disable()
        try:
            refs = use()
            alive = [r() is not None for r in refs]
        finally:
            gc.enable()
        self.assertEqual(alive, [False, False, False])

    def test_a_second_signal_while_clearing_still_removes_the_folder(self):
        """end_live 는 작업 폴더를 지운 뒤에 그 통로를 LIVE 에서 뺀다. 지우기 전에 또 신호가 와 그 처리(end_live)가 검사기를
        끝내도 그 처리가 폴더를 지운다. 고치기 전에는 먼저 LIVE 에서 빼 그 폴더가 남았다."""
        class Ended:
            def kill(self):
                pass
        ch = Ended()
        ch.work = tempfile.mkdtemp(prefix="goethe-c18-live-")
        self.addCleanup(shutil.rmtree, ch.work, True)
        calls, real_rmtree, real_live = [], adapter.shutil.rmtree, adapter.LIVE

        def second_signal(path, *a, **k):
            calls.append(path)
            if len(calls) == 1:     # 첫 처리가 지우기 전에 온 둘째 신호. 그 처리가 검사기를 끝낸다
                adapter.end_live()
                raise SystemExit(143)
            return real_rmtree(path, *a, **k)
        adapter.shutil.rmtree, adapter.LIVE = second_signal, {ch}
        try:
            with self.assertRaises(SystemExit):
                adapter.end_live()
        finally:
            adapter.shutil.rmtree, adapter.LIVE = real_rmtree, real_live
        self.assertFalse(os.path.exists(ch.work))

    def test_the_adapter_sees_its_input_close(self):
        """대조를 마치면 표준 입력을 닫고 기다린다. 그래서 어댑터는 끝날 때의 일을 할 수 있다(eof-mark 가 표시를 남김).
        표준 입력이 닫혀도 끝나지 않는 어댑터(linger)는 잠깐(adapter.GRACE) 기다린 뒤 끝낸다."""
        mark = os.path.join(self.dir, "eof")
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world",
                                     "basket.world", "--walks", "5", bug="eof-mark", C18_MARK=mark)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.exists(mark))
        began = time.monotonic()
        res, _ = self.judge(bug="linger", walks=5)
        self.assertEqual(res["exit"], 0, res)
        self.assertLess(time.monotonic() - began, 30)

    def test_an_adapter_that_dies_at_a_later_reset(self):
        """첫 reset 뒤의 reset 에서 끝나는 어댑터(reset 을 처음 준비로만 여김)는 그 시나리오의 첫 사건을 받지 못했다.
        고치기 전에는 그 사건을 처리하다 끝난 것처럼 적었다. 가장 짧은 반례를 찾는 새 프로세스에서 다시 끝나지 않아도
        (reset-third: 셋째 reset 에서 끝남) 하나씩 다시 넣다 본 끝남의 자리를 적는다."""
        reset = "시나리오의 첫 사건을 넣기 전의 reset 에서 구현의 프로세스가 끝났습니다 (종료 코드 7)"
        trace, actual = self.mismatch("reset-again")
        self.assertEqual(trace, [["Add", "c1", {"amount": 1}]])
        self.assertEqual(actual, reset)
        trace, actual = self.mismatch("reset-third")
        self.assertEqual(trace, [["Add", "c1", {"amount": 2}]])
        self.assertEqual(actual, reset)

    def test_replies_the_checker_cannot_hold_are_protocol_violations(self):
        """아주 깊이 겹친 JSON 과 짝이 없는 서로게이트는 검사기를 멈추지 않고 프로토콜 위반이나 다른 관찰이다(고치기 전에는
        RecursionError 와 UnicodeEncodeError 로 멈춤)."""
        res, _ = self.judge(bug="deep")
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-load"], res)
        self.assertIn("reset 의 답이 JSON 객체 한 줄이 아닙니다", res["errors"][0]["message"])
        _, actual = self.mismatch("deep-state")
        self.assertTrue(actual.startswith('사건은 같지만 상태가 다릅니다: Cart.quantity {"c1": [[['), actual[:80])
        _, actual = self.mismatch("surrogate")
        self.assertTrue(actual.startswith("어댑터가 프로토콜 jsonl 2 를 어겼습니다: handle 의 답이 JSON 객체 한 줄이 "
                                          "아닙니다"), actual)
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world",
                                     "basket.world", "--walks", "5", bug="surrogate")
        self.assertEqual(code, 1, err)
        self.assertNotIn("Traceback", err)

    def test_standard_error_passes_through(self):
        """어댑터의 표준 오류는 검사기의 표준 오류로 그대로 나가고 판정에 닿지 않는다(--json 의 출력도 깨지지 않음)."""
        res, err = self.judge(bug="stderr")
        self.assertEqual(res["exit"], 0, res)
        self.assertIn("handle Add\n", err)

    def test_the_adapter_runs_in_a_fresh_folder(self):
        """작업 폴더는 검사기가 만든 새 임시 폴더이고(진술이 있는 폴더가 아님), 대조가 끝나면 지운다."""
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_adapter", "--world", "basket.world",
                                     "--walks", "5", bug="cwd")
        self.assertEqual(code, 0, out + err)
        cwd = re.search(r"^cwd (.+)$", err, re.M).group(1)
        self.assertNotEqual(os.path.realpath(cwd), os.path.realpath(self.dir))
        self.assertTrue(os.path.basename(cwd).startswith("goethe-adapter-"), cwd)
        self.assertFalse(os.path.exists(cwd), cwd)

    def test_audit_reruns_the_adapter(self):
        """감사는 test 를 별도 프로세스로 다시 돌려 어댑터의 tested 증거를 다시 만들고, 어댑터 파일이 바뀌면 무효로 한다.
        감사가 치는 크기(기본, 결정 475)로 돌린다."""
        res, _ = self.judge(walks=2000)
        self.assertEqual(res["exit"], 0, res)
        code, out, err = self.goethe("audit", "cart_quantity.goethe", "--world", "basket.world")
        self.assertIn("[tested 120030 cases, cart_adapter@", out, err)
        with open(os.path.join(self.dir, "cart_adapter"), "a", encoding="utf-8") as fh:
            fh.write("# 바뀜\n")
        code, out, err = self.goethe("audit", "cart_quantity.goethe", "--world", "basket.world")
        self.assertIn("tested 증거를 무효로 처리했습니다: 구현 cart_adapter 이(가) 테스트한 뒤에 바뀌었습니다", out)

    def test_unwritten_fields_are_not_sent(self):
        """범위 파일에 적지 않은 필드는 reset 의 world 에 싣지 않는다. 어댑터는 그 처음 값을 guide-ai.md 5절의 표대로 둔다
        (Python 클래스와 같음)."""
        _, wd = self.loaded("unwritten.world")
        self.assertEqual(wd, {"Cart": {"c1": {}}})
        for impl in ("cart_adapter", "cart_impl.py"):
            with self.subTest(impl=impl):
                res, _ = self.judge(impl, world="unwritten.world")
                self.assertEqual(res["exit"], 0, res)

    def loaded(self, world):
        vocab, feat, w, _ = load(os.path.join(self.dir, "cart_quantity.goethe"), os.path.join(self.dir, world))
        return Model(vocab, feat, w), adapter.world_of(vocab, impl.world_dict(vocab, w))

    def test_python_files_still_load_as_classes(self):
        """Python 이 불러올 수 있는 확장자(.py, .pyc 따위)로 끝나는 파일은 예전처럼 implhost 가 클래스를 불러온다(실행
        권한이 없어도 됨). 그 밖의 파일이 어댑터 프로그램이다."""
        import py_compile
        self.assertFalse(adapter.is_adapter("cart_impl.py"))
        self.assertFalse(adapter.is_adapter("cart_impl.pyc"))
        self.assertTrue(adapter.is_adapter("cart_adapter"))
        self.assertTrue(adapter.is_adapter("cart_quantity.js"))
        res, _ = self.judge("cart_impl.py")
        self.assertEqual(res["exit"], 0, res)
        py_compile.compile(os.path.join(self.dir, "cart_impl.py"), cfile=os.path.join(self.dir, "cart_impl_c.pyc"),
                           doraise=True)
        res, _ = self.judge("cart_impl_c.pyc")
        self.assertEqual(res["exit"], 0, res)


class Lines(unittest.TestCase):
    """할 일 1: 주고받는 줄. reset 부터 다음 reset 까지 주고받은 사건의 줄은 monitor 가 읽는 2판의 로그 하나다."""

    def setUp(self):
        vocab, feat, world, _ = load(os.path.join(BASKET, "cart_quantity.goethe"), os.path.join(BASKET, "basket.world"))
        self.model = Model(vocab, feat, world)
        self.ch = adapter.Channel(ADAPTER)
        self.addCleanup(self.ch.close)
        watch(self, self.ch)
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

    def test_values_the_table_does_not_read_are_sent_too(self):
        """받은 사건이 선언한 값 가운데 표가 읽지 않아 탐색의 걸음에 없는 값도 싣는다. 그 값은 값의 모임의 첫 값이다."""
        d = tempfile.mkdtemp(prefix="goethe-c18-unread-")
        self.addCleanup(shutil.rmtree, d, True)
        for fn in ("basket.goethe", "cart_quantity.goethe", "basket.world"):
            shutil.copy(os.path.join(BASKET, fn), d)
        path = os.path.join(d, "basket.goethe")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace("event Clear(cart)\n", "event Clear(cart, amount: Step)\n"))
        vocab, feat, world, _ = load(os.path.join(d, "cart_quantity.goethe"), os.path.join(d, "basket.world"))
        model = Model(vocab, feat, world)
        self.assertEqual(adapter.in_record(model, ["Clear", "c1"], 4)["args"], {"cart": "c1", "amount": 1})
        self.assertEqual(adapter.in_record(model, ["Clear", "c1", {"amount": 2}], 4)["args"], {"cart": "c1", "amount": 2})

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

    def host(self, bug, seconds=60, **more):
        """시험 자료의 어댑터를 bug 로 띄우고 첫 reset 을 주고받은 프로세스(adapter.start). more 는 더 줄 환경 변수다."""
        olds = {k: os.environ.get(k) for k in ["C18_BUG"] + list(more)}
        os.environ.update(C18_BUG=bug, **more)
        try:
            host, _ = adapter.start(ADAPTER, {"entities": {"Cart": {"c1": {"quantity": 0}}}},
                                    time.monotonic() + seconds, self.model, seconds)
        finally:
            for k, v in olds.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.addCleanup(host.close)
        return host

    def test_empty_walks_send_nothing(self):
        """걸음이 없는 무작위 실행(--length 0 따위)에는 reset 도 보내지 않는다. 고치기 전에는 그 reset 이 어긋나면 견줄 사건이
        없는 시나리오를 적다가 IndexError 로 멈췄다(잇단 reset 에 키를 더하는 dirty-reset 으로 본다)."""
        host = self.host("dirty-reset")
        self.assertEqual(host.request({"walks": [[], []]}), {"results": [[], []], "out": "", "fail": None})
        reply = host.request({"walks": [[["Add", "c1", {"amount": 1}]]]})
        self.assertEqual(reply["fail"]["at"], [0, 0])
        self.assertIn("reset 의 답은 키 v, op 을(를) 가져야 합니다(받은 키: v, op, dirty)", reply["fail"]["protocol"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "파이프의 크기를 늘리는 곳(Linux)에서만")
    def test_a_long_last_reply_is_read_whole(self):
        """어댑터가 끝난 것을 본 뒤에는 그때 표준 출력에 남은 것을 모두 읽는다. 파이프가 64 KiB 보다 크면(F_SETPIPE_SZ,
        페이지가 큰 기계) 끝나기 직전에 쓴 긴 답이 한 번에 읽히지 않는다. 고치기 전에는 끝난 것을 본 뒤 한 번만 읽어
        그 답을 잘라 프로토콜 어김으로 보았다. 기다리는 틈(select)이 비고 그사이 어댑터가 쓰고 끝난 때를 만든다."""
        d = tempfile.mkdtemp(prefix="goethe-c18-long-")
        self.addCleanup(shutil.rmtree, d, True)
        reply = b'{"pad": "' + b"x" * 300000 + b'"}\n'
        prog = program(os.path.join(d, "long_last"),
                       f"#!{sys.executable}\nimport fcntl, sys\n"
                       "try:\n    fcntl.fcntl(1, 1031, 1 << 20)\nexcept OSError:\n    sys.exit(5)\n"
                       f"sys.stdout.buffer.write({reply!r})\nsys.stdout.buffer.flush()\n")
        ch = adapter.Channel(prog)
        self.addCleanup(ch.close)
        watch(self, ch)
        if ch.p.wait(timeout=30) == 5:
            self.skipTest("파이프를 늘리지 못했습니다")
        real = adapter.select.select
        calls = []

        def quiet_first(*a):
            calls.append(a)
            return ([], [], []) if len(calls) == 1 else real(*a)
        adapter.select.select = quiet_first
        self.addCleanup(setattr, adapter.select, "select", real)
        self.assertEqual(ch.line(), reply)
        self.assertIsNone(ch.line())

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX 에서만")
    def test_lines_written_after_the_end_is_seen_are_not_read(self):
        """어댑터가 끝난 것을 본 뒤로는 그때 표준 출력에 와 있던 것까지만 읽는다. 그 뒤에 어댑터의 자식이 쓴 줄은 이 통로에서
        다시 읽어도 읽지 않는다. 고치기 전에는 읽을 때마다 그때 와 있는 것을 다시 세어 그 줄을 어댑터의 답으로 읽었다."""
        d = tempfile.mkdtemp(prefix="goethe-c18-late-")
        self.addCleanup(shutil.rmtree, d, True)
        go, done = os.path.join(d, "go"), os.path.join(d, "done")
        prog = program(os.path.join(d, "late_child"),
                       f"#!{sys.executable}\nimport os, sys, time\n"
                       "sys.stdout.buffer.write(b'a\\n')\nsys.stdout.buffer.flush()\n"
                       "if os.fork() == 0:\n"
                       "    until = time.monotonic() + 30\n"
                       f"    while not os.path.exists({go!r}) and time.monotonic() < until:\n"
                       "        time.sleep(0.01)\n"
                       "    os.write(1, b'late\\n')\n"
                       f"    open({done!r}, 'w').close()\n"
                       "    os._exit(0)\n")
        ch = adapter.Channel(prog)
        self.addCleanup(ch.close)
        watch(self, ch)
        ch.p.wait(timeout=30)
        self.assertEqual(ch.line(), b"a\n")
        open(go, "w").close()
        until = time.monotonic() + 30
        while not os.path.exists(done) and time.monotonic() < until:
            time.sleep(0.01)
        self.assertGreater(adapter.pending(ch.p.stdout.fileno()), 0)     # 늦은 줄은 파이프에 와 있다
        self.assertIsNone(ch.line())

    def test_no_grace_at_the_time_limit(self):
        """시간 제한에 걸린 어댑터는 일꾼이 걸음을 마치기도, 표준 입력을 닫고 끝나기도 기다리지 않고 곧 끝낸다."""
        host = self.host("hang", seconds=1)
        waits = []
        join, end = host.thread.join, host.ch.end
        host.thread.join = lambda timeout=None: waits.append(("join", timeout)) or join(timeout)
        host.ch.end = lambda wait: waits.append(("end", wait)) or end(wait)
        with self.assertRaises(adapter.GoetheError) as cm:
            host.request({"walks": [[["Add", "c1", {"amount": 1}], ["Remove", "c1", {"amount": 1}]]]})
        self.assertEqual(cm.exception.diagnostics[0].code, "impl-timeout")
        host.close()        # 검사기가 정리하며 다시 닫아도(impl.Runner.close) 기다리지 않는다
        self.assertEqual(waits, [])

    def test_an_interrupted_start_leaves_no_adapter(self):
        """첫 reset 을 기다리다 중단(KeyboardInterrupt)되어도 start 가 어댑터를 치운다(검사기를 부른 프로그램이 그 중단을
        잡고 계속 돌아도 어댑터가 남지 않음)."""
        before = set(adapter.LIVE)
        real = adapter.AdapterProcess.request

        def interrupted(host, msg=None):
            raise KeyboardInterrupt
        adapter.AdapterProcess.request = interrupted
        self.addCleanup(setattr, adapter.AdapterProcess, "request", real)
        with self.assertRaises(KeyboardInterrupt):
            adapter.start(ADAPTER, {"entities": {"Cart": {"c1": {"quantity": 0}}}}, time.monotonic() + 60,
                          self.model, 60)
        self.assertEqual(set(adapter.LIVE), before)

    def test_stopping_mid_batch_still_closes_the_input(self):
        """검사기가 앞서 보낸 묶음을 어댑터가 돌던 중에 그 프로세스를 그만 쓰면(불일치를 보았을 때 따위), 일꾼은 걸음 하나를
        마치고 멈추고 표준 입력을 닫는다(slow: 걸음마다 0.05초). 고치기 전에는 걸음 사이가 아니라 시나리오 사이에서만
        멈춰, 시나리오 하나가 1초(adapter.GRACE)를 넘으면 표준 입력을 닫지 않고 끝냈다. 무작위 실행의 묶음(walks)과 전수
        대조의 묶음(cases. 앞 걸음은 관찰 없이 넣음)을 모두 본다."""
        steps = [["Add", "c1", {"amount": 1}], ["Remove", "c1", {"amount": 1}]] * 40
        for key, batch in [("walks", [steps] * 5), ("cases", [[steps, "Add", "c1", {"amount": 1}]] * 5)]:
            with self.subTest(batch=key):
                mark = os.path.join(tempfile.mkdtemp(prefix="goethe-c18-"), "eof")
                self.addCleanup(shutil.rmtree, os.path.dirname(mark), True)
                host = self.host("slow", C18_MARK=mark)
                host.post({key: batch})
                time.sleep(0.3)
                began = time.monotonic()
                host.close()
                self.assertLess(time.monotonic() - began, adapter.GRACE + 0.5)
                self.assertTrue(os.path.exists(mark))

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
            "float": ["통과", "실패", "실패", "실패", "실패", "통과"],
            "late-float": ["통과", "통과", "실패", "실패", "실패", "통과"],
            "extra-instance": ["통과", "실패", "실패", "실패", "실패", "통과"],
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
        _, _, text = self.kit("extra-instance")
        self.assertIn("Cart.quantity 의 인스턴스는 c1 이어야 합니다(받은 것: c1, c9)", text)
        _, _, text = self.kit("late-float")     # 처음 관찰만이 아니라 걸음마다의 관찰도 꼴을 본다
        self.assertIn("observe 의 꼴: Cart.quantity 의 c1 은(는) 가장 작은 단위로 센 정수 이어야 합니다(받은 값: 1.0)", text)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_child_holding_the_output_does_not_hold_the_kit(self):
        """끝내기(6번)는 어댑터가 끝난 뒤 표준 출력에 남은 줄을 읽는다. 어댑터의 자식이 표준 출력을 쥐고 있어도 어댑터가
        끝났으면 기다리지 않는다. 고치기 전에는 그 자식이 끝날 때까지 키트가 멈췄다."""
        work = tempfile.mkdtemp(prefix="goethe-c18-")
        self.addCleanup(shutil.rmtree, work, True)
        mark = f"4{os.getpid() % 100000}.5"
        self.addCleanup(sweep, mark)
        path = program(os.path.join(work, "with_child"), f"#!/bin/sh\nsleep {mark} 2>/dev/null &\nexec {ADAPTER!r}\n")
        p = subprocess.run([sys.executable, os.path.join(GOETHE_LANG, "tools", "adapter_kit.py"),
                            os.path.join(BASKET, "cart_quantity.goethe"), path, "--world",
                            os.path.join(BASKET, "basket.world")],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, C18_BUG="", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
        text = p.stdout.decode("utf-8")
        self.assertEqual((p.returncode, re.findall(r"^\[\d/6\] (통과|실패|건너뜀)", text, re.M)), (0, ["통과"] * 6), text)

    @unittest.skipUnless(hasattr(os, "killpg") and os.path.isdir("/proc"), "프로세스 그룹과 /proc 이 있는 곳에서만")
    def test_a_child_still_writing_when_the_adapter_ends_does_not_hold_the_kit(self):
        """끝내기(6번)는 어댑터가 끝난 것을 본 때 표준 출력에 와 있던 줄만 읽고 셋까지 적는다. 어댑터가 끝날 때 그 자식이
        줄을 쉬지 않고 쓰고 있어도(파이프가 가득 참) 키트가 멈추지 않는다. 고치기 전에는 그 줄을 끝없이 읽었다. 자식은
        키트가 어댑터를 치울 때 함께 끝난다(같은 그룹). 껍데기(sh)가 어댑터를 자식으로 돌리고, 어댑터가 끝나면 yes 를
        띄우고 잠깐 기다렸다 끝난다."""
        work = tempfile.mkdtemp(prefix="goethe-c18-")
        self.addCleanup(shutil.rmtree, work, True)
        word = f"noise{os.getpid()}"
        path = program(os.path.join(work, "chatty_child"), f"#!/bin/sh\n{ADAPTER!r}\nyes {word} &\nsleep 0.3\n")

        def chatty():
            for pid in os.listdir("/proc"):
                try:
                    with open(f"/proc/{pid}/cmdline", "rb") as fh:
                        if fh.read().split(b"\0")[:2] == [b"yes", word.encode()]:
                            yield int(pid)
                except (OSError, ValueError):
                    pass

        def stop():
            for pid in chatty():
                try:
                    os.kill(pid, 9)
                except OSError:
                    pass
        self.addCleanup(stop)
        p = subprocess.run([sys.executable, os.path.join(GOETHE_LANG, "tools", "adapter_kit.py"),
                            os.path.join(BASKET, "cart_quantity.goethe"), path, "--world",
                            os.path.join(BASKET, "basket.world")],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                           env=dict(os.environ, C18_BUG="", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
        text = p.stdout.decode("utf-8")
        marks = re.findall(r"^\[\d/6\] (통과|실패|건너뜀)", text, re.M)
        self.assertEqual((p.returncode, marks), (1, ["통과"] * 5 + ["실패"]), text)
        last = re.search(r"^\[6/6\] .*$", text, re.M).group(0)
        self.assertIn("답이 아닌 줄", last)
        self.assertEqual(last.count(f'"{word}"'), 3, last)
        until = time.monotonic() + 5
        while list(chatty()) and time.monotonic() < until:
            time.sleep(0.05)
        self.assertEqual(list(chatty()), [], text)

    def test_an_interrupted_kit_leaves_no_adapter(self):
        """항목을 보다 중단(KeyboardInterrupt)되어도 키트가 어댑터를 치운다."""
        before = set(adapter.LIVE)
        real = adapter_kit.state_form

        def interrupted(model, state):
            raise KeyboardInterrupt
        adapter_kit.state_form = interrupted
        self.addCleanup(setattr, adapter_kit, "state_form", real)
        with self.assertRaises(KeyboardInterrupt):
            self.kit()
        self.assertEqual(set(adapter.LIVE), before)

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
            with tempfile.TemporaryDirectory() as d:     # test 가 Python 클래스로 불러올 파일은 어댑터로 보지 않는다
                py = os.path.join(d, "cart_adapter.py")
                shutil.copy(ADAPTER, py)
                self.assertEqual(adapter_kit.main([os.path.join(BASKET, "cart_quantity.goethe"), py]), 2)
        self.assertIn("Python 이 불러올 확장자로 끝나 goethe.py test 가 Python 클래스로 불러옵니다", out.getvalue())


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

    def test_example_starts_unwritten_fields_at_their_first_value(self):
        code, out, err = self.goethe("test", "cart_quantity.goethe", "--impl", "cart_quantity.js", "--world",
                                     "unwritten.world", "--walks", "30", "--json")
        self.assertEqual((code, json.loads(out)["exit"]), (0, 0), (out, err))

    def test_example_passes_the_kit(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = adapter_kit.main([os.path.join(BASKET, "cart_quantity.goethe"), NODE_EXAMPLE,
                                     "--world", os.path.join(BASKET, "basket.world")])
        self.assertEqual(code, 0, out.getvalue())


class Compare(unittest.TestCase):
    """생애 주기와 목록의 항목이 있는 기능(prototype/place_order.goethe)에서 어댑터의 줄과 관찰을 진술과 견준다. 목록의 항목
    인자는 항목의 필드를 이름으로 가진 사전이고(결정 208), 생애 주기 대상의 상태는 관찰의 '<대상>.<상태 필드>' 다."""

    def setUp(self):
        vocab, feat, world, _ = load(os.path.join(conformance.PROTOTYPE, "place_order.goethe"),
                                     os.path.join(conformance.PROTOTYPE, "small.world"))
        self.model = Model(vocab, feat, world)
        self.r = safe_step(self.model, self.model.initial(), "Submit", "o1", self.model.own("Submit", ()))
        self.sent = adapter.in_record(self.model, ["Submit", "o1"], 0)

    def judge(self, lines, obs):
        recs = [{"v": 2, "seq": k, "t": 0, "dir": "out", "event": e, "args": a} for k, (e, a) in enumerate(lines, 1)]
        got = adapter.out_records(Reader(self.model, "x"), recs, self.sent)
        return impl.compare(self.model, self.r, got, obs, records=True)

    def test_values_too_deep_to_show(self):
        """글로 옮기지 못할 만큼 깊이 겹친 관찰한 값은 줄임표로 적는다(검사기를 멈추지 않음)."""
        class Deep:
            def __str__(self):
                raise RecursionError("too deep")
        self.assertEqual(impl.shown_value(Deep()), "…")
        self.assertEqual(impl.shown_value({"c1": [1]}), "{'c1': [1]}")

    def test_items_and_lifecycle_state(self):
        good = [("StockReserved", {"order": "o1", "line": {"sku": "A", "quantity": 2}}),
                ("StockReserved", {"order": "o1", "line": {"sku": "B", "quantity": 1}}),
                ("PaymentRequested", {"order": "o1"})]
        obs = {"Order.state": {"o1": "AwaitingPayment", "o2": "Draft", "o3": "Draft"},
               "Stock.reserved": {"A": 2, "B": 1}}
        self.assertEqual(self.sent["args"], {"order": "o1"})
        self.assertIsNone(self.judge(good, obs))
        self.assertIsNone(self.judge([good[1], good[2], good[0]], obs))     # 차례는 보지 않는다(내보낸 사건의 모음)
        wrong = [good[0], ("StockReserved", {"order": "o1", "line": {"sku": "B", "quantity": 2}}), good[2]]
        self.assertIn("StockReserved(o1, B, 2)", self.judge(wrong, obs))
        self.assertIn("Order.state", self.judge(good, dict(obs, **{"Order.state": {"o1": "Paid", "o2": "Draft",
                                                                                  "o3": "Draft"}})))
        self.assertIn("Stock.reserved", self.judge(good, dict(obs, **{"Stock.reserved": {"A": 2.0, "B": 1}})))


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
        marks = [m for m, _ in pairs]
        self.assertEqual(marks.count("→"), marks.count("←"), "요청마다 답이 한 줄이다")
        ch = adapter.Channel(ADAPTER)
        self.addCleanup(ch.close)
        watch(self, ch)
        for mark, line in pairs:
            if mark == "→":
                ch.send(json.loads(line))
            else:
                self.assertEqual(json.loads(ch.line().decode("utf-8")), json.loads(line), line)


if __name__ == "__main__":
    unittest.main()
