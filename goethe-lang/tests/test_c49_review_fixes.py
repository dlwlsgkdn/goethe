# -*- coding: utf-8 -*-
"""평가 반복 8바퀴의 반영(C-49). 프로젝트 세션이 main ace0e5d 에서 한 평가(abcd449 에서 다시 확인)의 오류 1~13과
소유자가 2026-12-15에 직접 정한 설계 변경 8-1, 8-4.

  cd goethe-lang
  python3 -m unittest tests.test_c49_review_fixes

오류 1은 표의 when, does, emits 칸의 count of 가 추적되지 않던 것, 오류 2는 표의 대상 인스턴스의 id, 오류 3은 expect 의
필드 뒤의 필드, 오류 12는 다른 엔티티의 필드를 읽는 길의 안내다. 오류 6, 7, 8, 11, 13은 글(판정은 그대로), 오류 9는 멈춤
셋(로그의 바이트, 폴더의 목록, 끊긴 출력. 괄호의 깊이는 남은 질문), 오류 10은 test 의 음수 인자(결정 249)다. 8-4(결정
246)는 resting: 의 모르는 상태와 define 의 결과 타입 뒤의 글을 오류로, 8-1(결정 247)은 examples 의 expect 를 상한 없이
센 횟수로 평가한다. 발견의 목록과 처리는 docs/reviews/2026-12-15-review-loop-8.md 에 있다. 출력째로 지키는 것은 적합성
사례 c49-* 이다.
"""
import errno
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import Copy, cli, codes, errors, read
from tests.test_c48_review_fixes import NEED_PRE, closed, human, plain

from goethe_lang import syntax  # noqa: E402

GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.HERE, os.pardir, "fixtures")
C49 = os.path.join(FIXTURES, "c49")
GATE = os.path.join(EXAMPLES, "gate")
COUNTER = os.path.join(EXAMPLES, "counter")
BASKET = os.path.join(EXAMPLES, "basket")
BELL = os.path.join(EXAMPLES, "bell")
CARD = os.path.join(EXAMPLES, "card")
ORDER = ("commerce.goethe", "place_order.goethe", "small.world")

GATE_FILES = ("gate.goethe", "pass_turnstile.goethe", "gate.world")
COUNTER_FILES = ("counter.goethe", "count_up_down.goethe", "counter.world")


def example(test, folder, names, **fixtures):
    """예시 폴더의 사본. fixtures 는 {사본의 파일 이름: tests/fixtures/c49 아래의 경로} 로 바꿔 놓는다."""
    c = Copy(test, names, folder)
    for name, rel in fixtures.items():
        shutil.copy(os.path.join(C49, rel), c.path(name))
    return c


def gate(test, **fixtures):
    return example(test, GATE, GATE_FILES, **fixtures)


def counter(test, **fixtures):
    return example(test, COUNTER, COUNTER_FILES, **fixtures)


def check_gate(c, *more):
    return c.check("pass_turnstile.goethe", "--world", "gate.world", *more)


def check_counter(c, *more):
    return c.check("count_up_down.goethe", "--world", "counter.world", *more)


def one(test, res, code, exit_code=2):
    """오류가 code 하나뿐이고 종료 코드가 exit_code 다. 그 진단을 돌려준다."""
    test.assertEqual((res["exit"], codes(res)), (exit_code, [code]), res["diagnostics"])
    return errors(res)[0]


def monitor(c, feature, log, world=None):
    """monitor 의 결과. Copy.run 은 로그의 자리를 사본으로 옮기지 않으므로 경로를 모두 적는다."""
    return cli.run(["monitor", c.path(feature), c.path(log)] + (["--world", c.path(world)] if world else []))


def warnings(res, code):
    return [d for d in res["diagnostics"] if d["code"] == code and d["severity"] == "warning"]


class CollectionInStateTest(unittest.TestCase):
    """오류 6: 모음의 자리의 모르는 이름 뒤에 'in <상태>' 가 오면 고치기 전에는 "식을 해석하지 못했습니다 (':' 가 필요함)"
    이었고 모음 이름의 규칙(제안 문서 8절)이 붙지 않았다. 판정(종료 코드 2)은 그대로다."""

    RULE = ("알 수 없는 이름: turnstilees. 모음은 엔티티 이름의 소문자 뒤에 s 만 붙여 부릅니다(영어의 복수형이 달라도 s 만. "
            "Copy 의 모음은 copys)")

    def test_the_evaluation_repro(self):
        d = one(self, check_gate(gate(self, **{"pass_turnstile.goethe": "collection/pass_turnstile.goethe"})),
                "unknown-name")
        self.assertEqual(d["message"], self.RULE)

    def test_without_the_state_it_was_already_so(self):
        c = gate(self)
        c.edit("pass_turnstile.goethe", "for every turnstile in turnstiles: whenever",
               "for every turnstile in turnstilees: whenever")
        self.assertEqual(one(self, check_gate(c), "unknown-name")["message"], self.RULE)

    def test_a_known_collection_with_a_state_still_reads(self):
        c = gate(self)
        c.edit("pass_turnstile.goethe",
               "I2  for every turnstile in turnstiles: whenever turnstile.state equals Unlocked: turnstile.held more than 0",
               "I2  for every turnstile in turnstiles in Unlocked: turnstile.held more than 0")
        self.assertEqual(check_gate(c)["exit"], 0)

    def test_a_bound_name_is_not_a_collection(self):
        """식 안에서 묶인 이름(for every 의 변수) 뒤의 'in' 은 모음의 자리가 아니다. 그 꼴의 글은 그대로다."""
        c = gate(self)
        c.edit("pass_turnstile.goethe",
               "I2  for every turnstile in turnstiles: whenever turnstile.state equals Unlocked: turnstile.held more than 0",
               "I2  for every turnstile in turnstiles: for every x in turnstile in Unlocked: turnstile.held more than 0")
        res = check_gate(c)
        self.assertEqual(res["exit"], 2)
        self.assertNotIn("모음은 엔티티 이름의 소문자", errors(res)[0]["message"])


class LeftoverWordsTest(unittest.TestCase):
    """오류 7: 출력에 남은 주문 접수의 낱말과 옛 표의 이름. 글만 고쳤다."""

    def test_the_check_header(self):
        code, out, err = plain(gate(self).dir, "check", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual(code, 0, out)
        self.assertIn("기능 PassTurnstile  (어휘 Gate, 범위 small: 대상의 인스턴스 1개)\n", out)
        self.assertNotIn("주문", out)
        self.assertNotIn("재고", out)

    def test_the_json_keys_stay(self):
        """JSON 의 키(orders, stocks)는 그대로다(형식 4). 글만 바뀌었다."""
        res = check_gate(gate(self))
        self.assertEqual((res["world"]["orders"], res["world"]["stocks"]), (1, 0))

    def test_the_timer_exit(self):
        c = Copy(self, ORDER)
        shutil.copy(os.path.join(FIXTURES, "no_timer.goethe"), c.dir)
        res = c.check("no_timer.goethe")
        ds = [d for d in res["diagnostics"] if d["code"] == "timer-exit"]
        self.assertTrue(ds, res["diagnostics"])
        for d in ds:
            self.assertRegex(d["message"], r"가 걸려 있지 않습니다 \(인스턴스 o\d\)$")

    def test_the_test_line(self):
        c = Copy(self, ORDER + ("order_service.py",))
        code, out, err = plain(c.dir, "test", "place_order.goethe", "--impl", "order_service.py", "--walks", "2",
                               "--length", "3")
        self.assertEqual(code, 0, out + err)
        self.assertIn("  사건의 차례: 한 걸음에 내보낸 사건은 차례를 보지 않고 견주었습니다\n", out)
        self.assertNotIn("위임 D1", out)

    def test_the_reactions_ending(self):
        c = example(self, BASKET, ("basket.goethe", "cart_quantity.goethe", "basket.world"),
                    **{"cart_quantity.goethe": "ending/cart_quantity.goethe"})
        d = one(self, c.check("cart_quantity.goethe", "--world", "basket.world"), "unknown-ending")
        self.assertEqual(d["message"], "reactions #5: 알 수 없는 결과 'refused'")

    def test_the_reactions_line(self):
        c = example(self, BASKET, ("basket.goethe", "cart_quantity.goethe", "basket.world"),
                    **{"cart_quantity.goethe": "line/cart_quantity.goethe"})
        d = one(self, c.check("cart_quantity.goethe", "--world", "basket.world"), "lifecycle-line")
        self.assertEqual(d["message"], "reactions 안의 알 수 없는 줄: junk line here")
        self.assertEqual(d["location"]["section"], "reactions")

    def test_the_lifecycle_keeps_its_name(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "| not (counter.value less than 5) | Active | nothing                                  "
               "| IncrementRefused() |", "| refused |")
        d = one(self, check_counter(c), "unknown-ending")
        self.assertTrue(d["message"].startswith("lifecycle #2: 알 수 없는 결과"), d["message"])

    def test_the_guides(self):
        for name in ("guide-ai.md", "guide-human.md"):
            text = read(os.path.join(DOCS, name))
            self.assertNotIn("주문 N개, 재고 M종", text, name)


class AuditAloneTest(unittest.TestCase):
    """오류 8: 조건 행이 하나뿐인 칸의 겹침·빈틈을 고치기 전에는 '구문으로(G와 not G)'라 적었다. 그 칸은 짝이 없고 탐색이
    도달한 값에서 조건이 늘 성립하는지 본다. 판정은 그대로다."""

    def test_the_evaluation_repro(self):
        c = Copy(self, ORDER)
        code, out, err = plain(c.dir, "check", "place_order.goethe")
        self.assertEqual(code, 0, out)
        code, out, err = plain(c.dir, "audit", "place_order.goethe")
        self.assertIn("  겹침·빈틈  #1·#2: 구문으로(X equals yes와 X equals no)\n            #6: 탐색으로(도달한 값에서 조건이 늘 성립)\n",
                      out)
        self.assertNotIn("#6: 구문으로", out)


class LogEncodingTest(unittest.TestCase):
    """오류 9의 하나: UTF-8 이 아닌 로그. 고치기 전에는 monitor 가 Traceback(UnicodeDecodeError)으로 멈췄다."""

    def bell(self):
        c = example(self, BELL, ("bell.goethe", "mute_doorbell.goethe", "bell.world"))
        shutil.copy(os.path.join(C49, "log", "bad.jsonl"), c.dir)
        return c

    def test_the_evaluation_repro(self):
        d = one(self, monitor(self.bell(), "mute_doorbell.goethe", "bad.jsonl", "bell.world"), "file-encoding")
        self.assertEqual(d["message"], "UTF-8이 아닌 로그입니다: 바이트 ff 을(를) UTF-8 로 읽을 수 없습니다. 로그의 줄은 "
                                       "UTF-8 로 적은 JSON 입니다")
        self.assertEqual((d["location"]["role"], d["location"]["line"]), ("log", 1))

    def test_a_later_line(self):
        c = self.bell()
        c.write_bytes("bad.jsonl", b'{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Ring", "args": {"doorbell": "b1"}}\n'
                                   b"\xc3\x28\n")
        d = one(self, monitor(c, "mute_doorbell.goethe", "bad.jsonl", "bell.world"), "file-encoding")
        self.assertEqual(d["location"]["line"], 2)

    def test_the_human_cli(self):
        c = self.bell()
        code, out, err = plain(c.dir, "monitor", "mute_doorbell.goethe", "bad.jsonl", "--world", "bell.world")
        self.assertEqual((code, err), (2, ""))
        self.assertNotIn("Traceback", out)
        self.assertEqual(out.strip().splitlines()[-1][:3], "오류:")


class FolderListingTest(unittest.TestCase):
    """오류 9의 하나: 기능 옆의 파일 목록을 읽을 수 없는 폴더(chmod 311). 고치기 전에는 어휘를 찾다 Traceback
    (PermissionError)으로 멈췄다. root 는 권한을 넘어 읽으므로 목록을 읽는 자리를 꾸며 보고, 권한을 내려놓을 수 있으면
    지시의 재현 그대로 실제 권한으로도 본다."""

    MESSAGE = "기능 파일이 있는 폴더 {} 의 파일 목록을 읽을 수 없어 어휘 Gate 을(를) 찾지 못했습니다(읽을 권한 따위)"

    def test_a_refused_listing(self):
        c = gate(self)
        real = os.listdir

        def refuse(path="."):
            if os.path.realpath(str(path)) == os.path.realpath(c.dir):
                raise PermissionError(errno.EACCES, "Permission denied", path)
            return real(path)

        with mock.patch.object(syntax.os, "listdir", refuse):
            res = check_gate(c)
        d = one(self, res, "file-unreadable")
        self.assertEqual(d["params"]["form"], "folder")
        self.assertEqual(d["message"], self.MESSAGE.format(d["params"]["path"]))

    @NEED_PRE
    def test_the_evaluation_repro(self):
        c = gate(self)
        closed(self, c.dir, 0o311)
        code, out, err = human(c.dir, "check", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual((code, err), (2, ""), out)
        self.assertNotIn("Traceback", out)
        self.assertIn("의 파일 목록을 읽을 수 없어 어휘 Gate 을(를) 찾지 못했습니다(읽을 권한 따위)", out)


class BrokenPipeTest(unittest.TestCase):
    """오류 9의 하나: 출력을 받는 쪽이 먼저 닫힘(questions … | head -1). 고치기 전에는 cli.py 의 show 가
    BrokenPipeError 의 Traceback 을 냈다(head 가 일찍 닫을 때만이라 여러 번 돌려야 났다). 여기서는 읽는 쪽을 먼저 닫아
    늘 그 자리에 닿게 한다. 결과는 다 만들었으므로 종료 코드는 그 결과의 것이다."""

    def closed_reader(self, c, *argv):
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.Popen([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv),
                             cwd=c.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p.stdout.close()
        err = p.stderr.read().decode("utf-8")
        p.stderr.close()
        return p.wait(timeout=600), err

    def test_the_human_cli(self):
        code, err = self.closed_reader(gate(self), "check", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertNotIn("Traceback", err)
        self.assertEqual(err, "goethe.py: 출력을 받는 쪽이 먼저 닫혀 나머지 출력을 찍지 않았습니다\n")
        self.assertEqual(code, 0)

    def test_questions(self):
        code, err = self.closed_reader(gate(self), "questions", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertNotIn("Traceback", err)
        self.assertTrue(err.endswith("출력을 받는 쪽이 먼저 닫혀 나머지 출력을 찍지 않았습니다\n"), err)

    def test_json(self):
        code, err = self.closed_reader(gate(self), "check", "pass_turnstile.goethe", "--world", "gate.world", "--json")
        self.assertNotIn("Traceback", err)
        self.assertEqual(code, 0)

    def test_stderr_on_the_same_pipe(self):
        """2>&1 | head -1: 표준 오류도 같은 관이면 알림 한 줄도 닫힌 관에 걸린다. 그것까지 막아야 종료 코드가 결과의 것으로
        남는다(독립 검토가 찾음. 고치기 전에는 알림을 쓰다 다시 난 BrokenPipeError 로 종료 코드 1)."""
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        c = gate(self)
        for cmd in ("check", "questions"):
            p = subprocess.Popen([sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py"), cmd,
                                  "pass_turnstile.goethe", "--world", "gate.world"],
                                 cwd=c.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            p.stdout.close()
            self.assertEqual(p.wait(timeout=600), 0, cmd)


class RunArgsTest(unittest.TestCase):
    """오류 10(결정 249): test 의 음수 --walks/--length 는 위 한계(결정 245)와 같은 자리(cli.py 의 _AtMost)에서 막는다.
    고치기 전에는 '통과, 증거 기록'을 찍고 감사가 곧 무효로 쳤다. 0 은 받고, 결과 줄이 감사가 tested 로 치지 않는다고 말한다."""

    def order(self):
        return Copy(self, ORDER + ("order_service.py",))

    def test_negative(self):
        c = self.order()
        for flag, value in (("--walks", "-5"), ("--length", "-1"), ("--walks", "-2001")):
            with self.subTest(flag=flag, value=value):
                more = ["--walks", "2", "--length", "3"]
                more[more.index(flag) + 1] = value
                res = cli.run(["test", c.path("place_order.goethe"), "--impl", c.path("order_service.py")] + more)
                d = one(self, res, "bad-arguments")
                self.assertIn(f"argument {flag}: 0 보다 작을 수 없습니다(받은 값 {value})", d["message"])
                self.assertFalse(os.path.exists(c.path(conformance.LEDGER)))

    def test_the_evaluation_repro(self):
        c = self.order()
        code, out, err = plain(c.dir, "test", "place_order.goethe", "--impl", "order_service.py", "--walks", "-5",
                               "--length", "10")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("argument --walks: 0 보다 작을 수 없습니다(받은 값 -5)", err)
        self.assertFalse(os.path.exists(c.path(conformance.LEDGER)))

    def test_zero(self):
        c = self.order()
        for more, shown in ((["--walks", "0", "--length", "10"], "--walks 0 --length 10"),
                            (["--walks", "3", "--length", "0"], "--walks 3 --length 0")):
            with self.subTest(more=more):
                code, out, err = plain(c.dir, "test", "place_order.goethe", "--impl", "order_service.py", *more)
                self.assertEqual(code, 0, out + err)
                last = out.strip().splitlines()[-1]
                self.assertTrue(last.startswith("결과: 통과. 'tested "), last)
                self.assertTrue(last.endswith(f"에 묶어 기록했지만, 무작위 실행을 하지 않아({shown}) 감사는 이 증거를 "
                                              "tested 로 치지 않습니다."), last)

    def test_one_walk_keeps_the_line(self):
        c = self.order()
        code, out, err = plain(c.dir, "test", "place_order.goethe", "--impl", "order_service.py", "--walks", "1",
                               "--length", "1")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(out.strip().endswith("에 묶어 기록했습니다."), out)


class HintTest(unittest.TestCase):
    """오류 11: 고칠 꼴을 알려 주지 않던 글 넷. 글만 고쳤고 판정은 그대로다."""

    def test_an_empty_owner(self):
        d = one(self, check_counter(counter(self, **{"counter.goethe": "owner/counter.goethe"})), "vocabulary-owner")
        self.assertIn("의 owner 가 (빈칸) 입니다", d["message"])
        self.assertNotIn("grammar:", d["message"])

    def test_owner_values_that_are_not_blank(self):
        """빈칸으로 치는 것은 머리줄의 다음 키(grammar:, 붙여 쓴 grammar:2 도)뿐이다. human: 처럼 콜론으로 끝난 다른 값은
        예전처럼 그대로 보인다(독립 검토가 찾음)."""
        for head, owner in (("owner:  grammar:2", "(빈칸)"), ("owner: human:  grammar: 2", "human:")):
            with self.subTest(head=head):
                c = counter(self)
                c.edit("counter.goethe", "owner: human  grammar: 2", head)
                d = one(self, check_counter(c), "vocabulary-owner")
                self.assertIn(f"의 owner 가 {owner} 입니다", d["message"])

    def test_symbol_comparisons(self):
        for sym, use in (("<=", "'A at most B'"), ("≤", "'A at most B'"), (">=", "'A at least B'"),
                         ("≥", "'A at least B'"), ("==", "'A equals B'"), ("=", "'A equals B'"),
                         ("<", "'A less than B'"), (">", "'A more than B'"), ("!=", "'A is not B'"),
                         ("≠", "'A is not B'"), ("<>", "'A is not B'")):
            # C-50: 다름은 수에서도 'A is not B' 로 쓴다(평가 반복 9바퀴의 오류 6. 예전에는 'not (A equals B)' 를 권함)
            with self.subTest(sym=sym):
                c = counter(self)
                c.edit("count_up_down.goethe", "counter.value at most 5", f"counter.value {sym} 5")
                d = one(self, check_counter(c), "expr-syntax")
                self.assertIn(f"(비교를 기호 '{sym}' 로 쓰지 않음. {use} 로 씀)", d["message"])

    def test_an_unknown_pair_gets_no_word(self):
        """=< 와 => 는 표에 없다. 앞 글자 '=' 만 보고 'A equals B' 를 권하면 뜻이 바뀐다(독립 검토가 찾음). 예전의 꼴 그대로다."""
        for sym in ("=<", "=>"):
            with self.subTest(sym=sym):
                c = counter(self)
                c.edit("count_up_down.goethe", "counter.value at most 5", f"counter.value {sym} 5")
                d = one(self, check_counter(c), "expr-syntax")
                self.assertNotIn("비교를 기호", d["message"])
                self.assertIn("(해석되지 않은 부분이 남음)", d["message"])

    def test_the_evaluation_repro(self):
        d = one(self, check_counter(counter(self, **{"count_up_down.goethe": "symbol/count_up_down.goethe"})),
                "expr-syntax")
        self.assertTrue(d["message"].startswith("식을 해석하지 못했습니다 (비교를 기호 '<=' 로 쓰지 않음. 'A at most B' 로 "
                                                "씀)"), d["message"])

    def test_other_syntax_errors_keep_their_text(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "counter.value at most 5", "counter.value at most 5 5")
        d = one(self, check_counter(c), "expr-syntax")
        self.assertNotIn("기호", d["message"])

    def test_a_trailing_comma_in_the_in_cell(self):
        d = one(self, check_counter(counter(self, **{"count_up_down.goethe": "in-comma/count_up_down.goethe"})),
                "unknown-state")
        self.assertEqual(d["message"], "lifecycle #1: in 칸의 쉼표 앞이나 뒤에 상태가 없습니다. in 칸에는 Counter.state 의 "
                                       "상태(Active) 가운데 하나를 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)")

    def test_a_blank_in_cell_says_it_is_blank(self):
        """쉼표가 없이 빈 in 칸은 쉼표의 글을 받지 않는다(독립 검토가 찾음). C-50부터는 빈 칸이라고 말한다(평가 반복
        9바퀴의 오류 5. 예전 글은 'in 칸의  은(는) 어휘에 없는 상태입니다')."""
        c = counter(self)
        c.edit("count_up_down.goethe", "| 1 | Active | Increment", "| 1 |  | Increment")
        d = one(self, check_counter(c), "unknown-state")
        self.assertNotIn("쉼표", d["message"])
        self.assertEqual(d["message"], "lifecycle #1: in 칸이 비었습니다. in 칸에는 Counter.state 의 상태(Active) 가운데 "
                                       "하나를 씁니다")

    def test_an_unknown_state_in_the_in_cell_keeps_its_text(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "| 1 | Active | Increment", "| 1 | Activ | Increment")
        d = one(self, check_counter(c), "unknown-state")
        self.assertTrue(d["message"].startswith("lifecycle #1: in 칸의 Activ 은(는) 어휘에 없는 상태입니다."), d["message"])

    def test_a_world_line_without_a_colon(self):
        d = one(self, check_counter(counter(self, **{"counter.world": "colon/counter.world"})), "world-syntax")
        self.assertEqual(d["message"], "세계 파일을 해석하지 못했습니다: counter c1 value 0 (인스턴스 줄은 '<엔티티> <이름>:' "
                                       "뒤에 필드를 적습니다. 필드가 없어도 콜론은 적습니다: 'counter c1: value 0')")

    def test_a_world_line_without_fields(self):
        c = counter(self)
        c.write("counter.world", "world counter\n  counter c1\n")
        d = one(self, check_counter(c), "world-syntax")
        self.assertIn("필드가 없어도 콜론은 적습니다: 'counter c1:'", d["message"])


class NoRowTest(unittest.TestCase):
    """오류 13: monitor 가 표에 행이 없는 받는 사건을 '위반 없음'으로 말없이 지났다. 판정은 그대로 두고 그 걸음을 주의로
    적는다. observes 에 없는 사건은 예전처럼 log-unknown-event 하나만 낸다."""

    def bell(self):
        return example(self, BELL, ("bell.goethe", "mute_doorbell.goethe", "bell.world"),
                       **{"mute_doorbell.goethe": "norow/mute_doorbell.goethe", "mute.jsonl": "norow/mute.jsonl"})

    def test_the_evaluation_repro(self):
        res = monitor(self.bell(), "mute_doorbell.goethe", "mute.jsonl", "bell.world")
        self.assertEqual((res["exit"], errors(res)), (0, []))
        ws = warnings(res, "log-no-row")
        self.assertEqual(len(ws), 1, res["diagnostics"])
        self.assertEqual(ws[0]["message"], "로그 1번째 줄의 수신 사건 Mute(b1) 에 맞는 reactions 표의 행이 없어 상태와 "
                                           "횟수를 바꾸지 않았습니다(check 의 reactions-missing). 시각은 지난 것으로 봅니다")
        self.assertEqual((ws[0]["location"]["role"], ws[0]["location"]["line"]), ("log", 1))

    def test_the_lifecycle_form(self):
        c = counter(self, **{"count_up_down.goethe": "norow-lifecycle/count_up_down.goethe",
                             "decrement.jsonl": "norow-lifecycle/decrement.jsonl"})
        res = monitor(c, "count_up_down.goethe", "decrement.jsonl", "counter.world")
        self.assertEqual(res["exit"], 0)
        ws = warnings(res, "log-no-row")
        self.assertEqual([w["params"].get("state") for w in ws], ["Active"])

    def test_a_handled_step_is_quiet(self):
        c = example(self, BELL, ("bell.goethe", "mute_doorbell.goethe", "bell.world"),
                    **{"mute.jsonl": "norow/mute.jsonl"})
        res = monitor(c, "mute_doorbell.goethe", "mute.jsonl", "bell.world")
        self.assertEqual((res["exit"], warnings(res, "log-no-row")), (0, []))

    def test_an_unobserved_event_warns_once(self):
        c = Copy(self, ORDER)
        shutil.copy(os.path.join(FIXTURES, "c03_monitor_quiet.jsonl"), c.dir)
        res = monitor(c, "place_order.goethe", "c03_monitor_quiet.jsonl")
        self.assertEqual(len(warnings(res, "log-unknown-event")), 1)
        self.assertEqual(warnings(res, "log-no-row"), [])


class RestingTest(unittest.TestCase):
    """8-4 (가)(결정 246): lifecycle 머리줄의 resting: 에 적은 모르는 상태는 오류(종료 코드 2)다. 고치기 전에는 말없이
    통과했다. 쉼표 사이나 끝의 빈 항목과 빈 목록은 C-49 에서 예전처럼 두었고(가장 좁은 꼴, 남은 질문), 9-2의 답 (가)(결정
    251, C-51)로 같은 코드의 오류가 되었다(tests.test_c51_review_answers)."""

    def test_the_evaluation_repro(self):
        d = one(self, check_gate(gate(self, **{"pass_turnstile.goethe": "resting/pass_turnstile.goethe"})),
                "unknown-state")
        self.assertEqual(d["params"]["form"], "resting")
        self.assertEqual(d["message"], "lifecycle 머리줄의 resting: 에 적은 Bogus 은(는) 어휘에 없는 상태입니다. resting: 에는 "
                                       "Turnstile.state 의 상태(Locked, Unlocked) 가운데 머물 수 있는 것을 씁니다")
        self.assertEqual((d["location"]["section"], d["location"]["line"]), ("lifecycle", 12))

    def test_each_unknown_state(self):
        c = gate(self)
        c.edit("pass_turnstile.goethe", "resting: Locked, Unlocked", "resting: Lockd, Unlocked, Open")
        res = check_gate(c)
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-state", "unknown-state"]))
        self.assertEqual([d["params"]["state"] for d in errors(res)], ["Lockd", "Open"])

    def test_empty_items_became_errors(self):
        """C-49 에서는 앞의 둘이 종료 코드 0, 빈 목록이 1(닫힘 검사)이었다. C-51(결정 251)부터 모두 종료 코드 2다."""
        for head, form in (("resting: Locked, Unlocked,", "resting-empty"), ("resting: Locked,, Unlocked", "resting-empty"),
                           ("resting:", "resting-blank")):
            with self.subTest(head=head):
                c = gate(self)
                c.edit("pass_turnstile.goethe", "resting: Locked, Unlocked", head)
                d = one(self, check_gate(c), "unknown-state")
                self.assertEqual(d["params"]["form"], form)


class DefineTrailingTest(unittest.TestCase):
    """8-4 (가)(결정 246): define 의 결과 타입 뒤에 덧붙은 글은 오류(define-form 의 조각 trailing, 종료 코드 2)다.
    고치기 전에는 그 글을 말없이 버렸다('Won between 0 and 10 inclusive' 의 한계도)."""

    def card(self, define):
        c = example(self, CARD, ("card.goethe", "authorize_charge.goethe", "card.world"))
        c.append("card.goethe", f"\n{define}\n  is 500\n")
        return c, c.check("authorize_charge.goethe", "--world", "card.world")

    def test_the_evaluation_repro(self):
        c, res = self.card("define half : Won junk")
        d = one(self, res, "define-form")
        self.assertEqual(d["message"], "define 줄을 해석하지 못했습니다. 결과 타입 Won 뒤에 글 'junk' 이(가) 덧붙어 있습니다. "
                                       "결과 타입에는 타입 이름(또는 one of …, yes or no)만 적고, 본문은 다음 줄의 is 뒤에 "
                                       "적습니다(결정 246): define half : Won junk")
        self.assertEqual(d["location"]["role"], "vocabulary")

    def test_other_trailing_text(self):
        for define, typ, rest in (("define half : Won is 500", "Won", "is 500"),
                                  ("define half : Won between 0 and 10 inclusive", "Won", "between 0 and 10 inclusive"),
                                  ("define ok : yes or no maybe", "yes or no", "maybe")):
            with self.subTest(define=define):
                c, res = self.card(define)
                self.assertEqual(res["exit"], 2)
                d = [x for x in errors(res) if x["code"] == "define-form"][0]
                self.assertIn(f"결과 타입 {typ} 뒤에 글 '{rest}' 이(가) 덧붙어 있습니다", d["message"])

    def test_punctuation_after_a_multi_word_type(self):
        """여러 낱말의 타입 바로 뒤의 문장 부호는 그 타입 전체 뒤에 덧붙은 글이다. 첫 낱말(yes, list)만 타입으로 남겨
        글을 잘못 짚고 define-result 를 덧붙이던 것을 고쳤다(독립 검토가 찾음)."""
        for define, typ, rest in (("define ok : yes or no;", "yes or no", ";"),
                                  ("define half : list of Won.", "list of Won", ".")):
            with self.subTest(define=define):
                c, res = self.card(define)
                self.assertEqual(res["exit"], 2)
                d = [x for x in errors(res) if x["code"] == "define-form"]
                self.assertEqual(len(d), 1, res["diagnostics"])
                self.assertIn(f"결과 타입 {typ} 뒤에 글 '{rest}' 이(가) 덧붙어 있습니다", d[0]["message"])
                first = typ.split()[0]
                self.assertFalse([x for x in errors(res) if f"결과 타입 {first} 은(는)" in x["message"]], res["diagnostics"])

    def test_plain_result_types_still_read(self):
        """뒤에 글이 없는 꼴은 그대로다. 판정이 바뀌는 것은 덧붙은 글이 있는 define 뿐이다. 빈칸의 수는 가리지 않는다
        (test_c37_expr 의 'one  of'. 이 반영의 첫 초안은 빈칸 둘의 one of 를 덧붙은 글로 막았다)."""
        for define in ("define half : Won", "define half : integer KRW", "define ok : yes or no",
                       "define ok : yes  or  no", "define p : one of Approved, Declined",
                       "define p : one  of Approved, Declined", "define half : list  of Won"):
            with self.subTest(define=define):
                c, res = self.card(define)
                self.assertNotIn("define-form", codes(res), res["diagnostics"])


C37 = os.path.join(FIXTURES, "c37")
TILL_FILES = ("shop_step.goethe", "till_step.goethe", "shop_step.world")
FOUR = "Increment(c1), Increment(c1), Increment(c1), Increment(c1)"


def till(test, **fixtures):
    return example(test, C37, TILL_FILES, **fixtures)


def check_till(c, *more):
    return c.check("till_step.goethe", "--world", "shop_step.world", *more)


def with_example(c, name, expect, trace="Increment(c1)", xid="E1"):
    c.append(name, "\nexamples\n  %s  trace: %s\n      expect: %s\n" % (xid, trace, expect))
    return c


def outcomes(res):
    return [(x["id"], x["ok"]) for x in res["examples"]]


class TableCountTest(unittest.TestCase):
    """오류 1: 표의 when, does, emits 칸에만 쓴 count of 의 사건도 센다(model.table_exprs). 고치기 전에는 불변식, 기한,
    예시, 가정과 타이머가 세는 사건만 세어, 탐색이 그 칸을 평가하면 untracked-count(종료 코드 2)로 멈췄다. 기본 한계에서
    판정이 바뀌는 것은 고치기 전에 종료 코드 2로 멈추던 글이다. 다만 세는 사건은 글에서 모으므로, 탐색이 한 번도 평가하지
    않는 칸의 횟수도 상태를 늘린다(상태의 수와 포화의 주의가 달라지고, --max-states 가 빠듯하면 그 상한에 걸릴 수 있다.
    독립 검토가 찾음. 남은 질문)."""

    def test_a_count_in_a_when_cell(self):
        """평가의 재현(fixtures/c49/when-count/). 같은 표에 Blocked 를 세는 불변식(I3)을 더했을 때와 같은 상태 76개,
        전이 228개로 통과한다."""
        res = check_gate(gate(self, **{"pass_turnstile.goethe": "when-count/pass_turnstile.goethe"}))
        self.assertEqual(res["exit"], 0, res["diagnostics"])
        self.assertNotIn("untracked-count", codes(res))
        self.assertEqual((res["exploration"]["states"], res["exploration"]["edges"]), (76, 228))
        c = gate(self, **{"pass_turnstile.goethe": "when-count/pass_turnstile.goethe"})
        c.edit("pass_turnstile.goethe", "turnstile.held more than 0\n      requires checked\n",
               "turnstile.held more than 0\n      requires checked\n"
               "  I3  for every turnstile in turnstiles: (count of Blocked(turnstile)) at most 3\n      requires checked\n")
        res = check_gate(c)
        self.assertEqual((res["exit"], res["exploration"]["states"], res["exploration"]["edges"]), (0, 76, 228))

    def test_a_count_in_a_does_cell(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "| Active | nothing                                  | IncrementRefused() |",
               "| Active | counter.value becomes (count of IncrementRefused(counter)) | IncrementRefused() |")
        res = check_counter(c)
        self.assertNotIn("untracked-count", codes(res))
        self.assertIn("exploration", res)

    def test_a_count_in_an_emits_cell(self):
        c = gate(self)
        c.edit("pass_turnstile.goethe", "Emptied(coins: turnstile.held) |",
               "Emptied(coins: (count of Blocked(turnstile)) as coins) |")
        res = check_gate(c)
        self.assertNotIn("untracked-count", codes(res))
        self.assertEqual(res["exploration"]["states"], 76, res["diagnostics"])

    def test_an_unobserved_event_in_a_does_or_emits_cell(self):
        """observes 에 없는 사건(Blockd 는 Blocked 의 오타)의 횟수를 does 나 emits 칸에서 읽으면 늘 0 이다. when 칸과 같은
        주의(count-unknown-event)를 낸다. 고친 직후에는 말없이 통과했다(독립 검토가 찾음. 고치기 전에는 종료 코드 2).
        어휘에도 없는 사건은 C-51(9-2의 답 (가), 결정 251)부터 읽을 때의 오류 count-undeclared 라, 주의를 지키려고 어휘에
        Blockd 를 선언한다(observes 에는 없음)."""
        for old, new in (("| Emptied(coins: turnstile.held) |",
                          "| Emptied(coins: ((smaller of (count of Blockd(turnstile)) and 3) as coins) since I1) |"),
                         ("| turnstile.held becomes 0                  |",
                          "| turnstile.held becomes ((smaller of (count of Blockd(turnstile)) and 0) as coins) since I1 |")):
            with self.subTest(cell=new[:30]):
                c = gate(self)
                c.edit("pass_turnstile.goethe", old, new)
                c.append("gate.goethe", "event Blockd(turnstile)\n")
                res = check_gate(c)
                self.assertEqual(res["exit"], 0, res["diagnostics"])
                got = [(d["params"]["where"], d["params"]["event"]) for d in warnings(res, "count-unknown-event")]
                self.assertEqual(got, [("lifecycle #6", "Blockd")])

    def test_an_unobserved_event_in_a_vocabulary_effect(self):
        """내보내는 사건의 어휘 effect: 도 걸음에서 평가하므로 같다. 주의의 자리는 어휘 파일의 그 줄이다. 위처럼 어휘에
        Blockd 를 선언한다(C-51)."""
        c = Copy(self, ORDER)
        c.edit("commerce.goethe", "effect: stock of line.sku reserved increases by line.quantity",
               "effect: stock of line.sku reserved increases by (count of Blockd(order))")
        c.append("commerce.goethe", "event Blockd(order)\n")
        res = c.check("place_order.goethe", "--world", "small.world")
        self.assertNotIn("untracked-count", codes(res))
        got = warnings(res, "count-unknown-event")
        self.assertEqual([(d["params"]["where"], d["params"]["event"]) for d in got],
                         [("StockReserved 의 effect", "Blockd")])
        at = got[0]["location"]
        self.assertEqual((os.path.basename(at["file"]), at["role"], at["line"]), ("commerce.goethe", "vocabulary", 62))

    def test_a_replay_that_halts_off_the_path_keeps_the_verdict(self):
        """포화의 글을 고를 때 상한 없이 다시 걸으면 탐색이 걷지 않은 길로 갈 수 있고, 그 길에서 평가가 멈추면 글을 붙이지
        않을 뿐 판정은 그대로다(explore.saturated_reads). C-48 의 fixtures/c48/offpath/ 는 그 멈춤을 추적하지 않던 횟수로
        냈는데 오류 1을 고쳐 멈추지 않게 되었다(독립 검토가 찾음). fixtures/c49/offpath-halt/ 가 그 갈래를 다시 지킨다. 거기에는
        계산할 때만 나는 읽기의 오류를 두고 그 오류가 읽을 때의 것이 될 때마다 옮겼는데(결정 392, 403, 409), 이제 그런 식은 남지
        않아(결정 412) 값에 따라 멈추는 식을 둔다. I1 이 그 길에서만 닿는 Frozen 에서 4 를 0 으로 나눈다."""
        c = Copy(self, ("freeze_counter.goethe", "counter.goethe", "counter.world"), os.path.join(C49, "offpath-halt"))
        res = c.check("freeze_counter.goethe", "--world", "counter.world")
        self.assertEqual((res["exit"], codes(res)), (1, ["invariant-broken"] + ["vacuous"] * 3), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual((d["params"], d["message"]), ({}, "불변식이 깨집니다"))
        self.assertEqual([step[0] for step in d["trace"]], ["Increment"] * 5 + ["Decrement"])

    def test_the_counted_events(self):
        """모델이 세는 사건(Model.tracked)에 표의 칸이 읽는 사건이 든다. fixtures/c48/offpath/ 의 5, 6행은
        IncrementRefused 를 읽지만 다른 곳은 세지 않는다."""
        from goethe_lang.lint import load
        from goethe_lang.model import Model
        off = os.path.join(FIXTURES, "c48", "offpath")
        vocab, feat, world, _ = load(os.path.join(off, "freeze_counter.goethe"), os.path.join(off, "counter.world"))
        self.assertIn("IncrementRefused", Model(vocab, feat, world).tracked)

    def test_the_guard_stays(self):
        """세지 않는 사건의 횟수를 읽으면 모형은 여전히 untracked-count 를 낸다. 검사기의 식으로는 닿지 않게 되어
        (tests/test_diagnostics.py 의 UNREACHABLE) 모형에 바로 묻는다. 적합성 사례 c03-json-untracked-count 의 기능은 이제
        통과한다."""
        from goethe_lang.errors import GoetheError
        from goethe_lang.lint import load
        from goethe_lang.model import Model
        vocab, feat, world, _ = load(os.path.join(COUNTER, "count_up_down.goethe"), os.path.join(COUNTER, "counter.world"))
        m = Model(vocab, feat, world)
        self.assertNotIn("IncrementRefused", m.tracked)
        with self.assertRaises(GoetheError) as cm:
            m.count(m.initial(), "IncrementRefused", "c1")
        self.assertEqual(cm.exception.diagnostics[0].code, "untracked-count")


class SubjectIdTest(unittest.TestCase):
    """오류 2: 표의 대상 인스턴스의 id 는 그 이름이다(guide-ai.md 5절). 고치기 전에는 탐색이 대상의 인스턴스를
    (엔티티, 이름)의 짝으로, id 를 이름의 글로 읽어 견주어 늘 거짓이었다(model.same)."""

    def test_the_invariant_and_the_example(self):
        """평가의 재현(fixtures/c49/subject-id/). 고치기 전에는 [I2] 불변식이 깨지고 E1 이 충돌했다."""
        res = check_counter(counter(self, **{"count_up_down.goethe": "subject-id/count_up_down.goethe"}))
        self.assertEqual((res["exit"], codes(res), outcomes(res)), (0, [], [("E1", True)]), res["diagnostics"])

    def test_is_not_and_another_name(self):
        c = counter(self)
        c.edit("count_up_down.goethe", "  I2  for every counter in counters: whenever (count of DecrementRefused(counter)) "
               "at least 1: (count of Decrement(counter)) at least 1", "  I2  for every counter in counters: counter.id is not c1")
        self.assertEqual(check_counter(c)["exit"], 1)
        res = check_counter(with_example(counter(self), "count_up_down.goethe", "c1.id is not c1"))
        self.assertEqual(outcomes(res), [("E1", False)])
        # 이름을 담는 필드처럼 열거 값과는 견주지 못한다(결정 423, C-77). 그 전에는 늘 거짓이었다
        res = check_counter(with_example(counter(self), "count_up_down.goethe", "c1.id equals Active"))
        self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]), res["diagnostics"])

    def test_a_field_naming_another_entity_as_before(self):
        """다른 엔티티를 가리키는 필드의 값은 예전에도 이름의 글이어서 이름끼리 견주었다. 그대로다."""
        c = till(self)
        c.edit("till_step.goethe", "  I3  for every machine in machines: gap(left: machine, right: machine) equals 0",
               "  I3  for every machine in machines: machine.drawer equals d1")
        self.assertEqual(check_till(c)["exit"], 0)

    def test_a_bound_instance_of_another_entity(self):
        """대상이 아닌 엔티티의 모음을 도는 변수와 <엔티티> of <경로> 로 찾은 인스턴스(Model.lookup)도 (엔티티, 이름)의
        짝이어서, 고치기 전에는 이름과 견주면 늘 달랐다(d equals d1 이 거짓, s is not A 가 참). same 은 이 비교도 이름끼리
        본다. 그런 글의 판정이 바뀐다(독립 검토와 PR 본문의 대조가 찾음)."""
        for text, code in (("for every d in drawers: d equals d1", 0), ("for every d in drawers: d is not d1", 1),
                           ("for every machine in machines: (drawer of machine.drawer) equals d1", 0),
                           ("for every machine in machines: (drawer of machine.drawer) equals machine.drawer", 0)):
            with self.subTest(text=text):
                c = till(self)
                c.edit("till_step.goethe",
                       "  I3  for every machine in machines: gap(left: machine, right: machine) equals 0", f"  I3  {text}")
                self.assertEqual(check_till(c)["exit"], code)
        c = example(self, C37, ("pantry.goethe", "pick_table.goethe", "pantry.world"))
        c.edit("pick_table.goethe", "      requires checked\n\nwithin",
               "      requires checked\n  I2  for every s in stocks: s is not A\n      requires checked\n\nwithin")
        res = c.check("pick_table.goethe", "--world", "pantry.world")
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertIn("I2", [d["who"] for d in errors(res)])


class ChainedFieldTest(unittest.TestCase):
    """오류 3과 12: 경로의 .필드 뒤에 다시 붙인 .필드. expect 에서는 결정 223의 읽을 때의 오류(example-expect, 종료 코드
    2)이고(고치기 전에는 평가되면 그 예시의 충돌, 종료 코드 1), 다른 자리의 평가 오류 unknown-field 는 다른 엔티티의
    필드를 읽는 길을 알린다. 2단계의 라(결정 262, 소유자의 8-2)부터 expect 가 아닌 읽는 자리에서는 엔티티 타입의 필드를
    한 겹 거치는 경로를 읽는다(tests/test_c54_expr.PathTest). C-59(결정 305)부터 expect 도 한 겹을 읽고, 두 겹은 가장
    좁게 지금처럼 오류다."""

    def expect_error(self, res, name, piece):
        d = one(self, res, "example-expect")
        self.assertEqual(d["params"]["name"], name)
        self.assertIn(piece, d["message"])

    def test_a_value_path_in_expect(self):
        """평가의 재현(fixtures/c49/chained/)."""
        res = check_counter(counter(self, **{"count_up_down.goethe": "chained/count_up_down.goethe"}))
        self.expect_error(res, "c1.value.zzz", "c1.value 은(는) 인스턴스가 아니라서 .필드를 붙이지 못합니다")

    def test_where_it_is_not_evaluated(self):
        res = check_counter(with_example(counter(self), "count_up_down.goethe",
                                         "whenever c1.value equals 5: c1.value.zzz equals 1"))
        self.expect_error(res, "c1.value.zzz", "인스턴스가 아니라서")

    def test_a_reference_path_in_expect(self):
        """C-59(PR #205 의 남은 질문 5, 결정 305)부터 expect 도 참조 필드를 한 겹 거치는 경로를 읽어 평가한다. Insert 두 번
        뒤의 m1.drawer.total 은 1000 이라 equals 1000 은 통과하고 equals 500 은 그 예시의 충돌이다(예전에는 둘 다
        example-expect, 종료 코드 2). 가리키는 엔티티에 없는 필드는 지금처럼 example-expect 다."""
        for expect, want in (("m1.drawer.total equals 1000", (0, [])),
                             ("m1.drawer.total equals 500", (1, ["example-conflict"])),
                             ("for some machine in machines: machine.drawer.total equals 1000", (0, [])),
                             ("for some machine in machines: machine.drawer.total equals 500", (1, ["example-conflict"]))):
            with self.subTest(expect=expect):
                c = till(self)
                c.edit("till_step.goethe", "      expect: m1.credit equals 1000", "      expect: " + expect)
                res = check_till(c)
                # 이 기능이 쓰지 않는 어휘의 참고(결정 367, C-67)는 빼고 견준다
                self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["code"] != "vocabulary-unused"]), want)
        c = till(self)
        c.edit("till_step.goethe", "      expect: m1.credit equals 1000", "      expect: m1.drawer.zzz equals 1")
        self.expect_error(check_till(c), "m1.drawer.zzz", "Drawer 에는 필드 zzz 이(가) 없습니다")

    def test_the_route_passes(self):
        c = till(self)
        c.edit("till_step.goethe", "      expect: m1.credit equals 1000", "      expect: room(drawer: drawer of m1.drawer) equals yes")
        self.assertEqual(check_till(c)["exit"], 0)

    def test_a_missing_field_first(self):
        """안쪽 필드부터 없으면 예전 글(no-field)이 먼저다."""
        res = check_counter(with_example(counter(self), "count_up_down.goethe", "c1.zzz.yyy equals 1"))
        self.expect_error(res, "c1.zzz", "Counter 에는 필드 zzz")

    def test_the_route_in_an_invariant(self):
        """오류 12의 재현(fixtures/c49/path/). 2단계의 라(결정 262)부터 불변식의 machine.drawer.total 은 한 겹이라 읽고
        통과한다. 그 전에는 unknown-field(종료 코드 2)였고 글이 "알 수 없는 필드: total. machine.drawer 의 값은 Drawer 의
        인스턴스 이름이라 …"였다. 그 글은 두 겹(tests/fixtures/c54/expr/path_deep.goethe)에서 그대로 난다."""
        res = check_till(till(self, **{"till_step.goethe": "path/till_step.goethe"}))
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_other_unknown_fields_as_before(self):
        for i3 in ("machine.zzz at most 3000", "machine.credit.zzz at most 3000"):
            with self.subTest(i3=i3):
                c = till(self)
                c.edit("till_step.goethe", "gap(left: machine, right: machine) equals 0", i3)
                self.assertEqual(one(self, check_till(c), "unknown-field")["message"], "알 수 없는 필드: zzz")

    def test_the_guide_does_not_chain(self):
        """guide-ai.md 의 경로 문법이 경로를 아무렇게나 잇지 않는다. 고치기 전에는 '경로 := <이름>.<필드>.<필드>' 였다.
        2단계의 라(결정 262)부터 참조 필드 뒤의 한 겹만 적는다. 그 전에는 '경로   := <이름> | <이름>.<필드>' 였다."""
        text = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertNotIn("<이름>.<필드>.<필드>", text)
        self.assertIn("경로   := <이름> | <이름>.<필드> | <이름>.<참조 필드>.<필드>\n", text)
        self.assertIn("`room(drawer: drawer of machine.drawer)`", text)


class ExampleCountTest(unittest.TestCase):
    """8-1(결정 247): 예시의 expect 는 trace 를 상한 없이 걸어 센 횟수로 평가한다(explore.run_example 이
    Model.uncapped 의 사본으로 걷는다). 탐색(always, within)은 그대로 3에서 멈춘다."""

    def test_four_increments(self):
        """평가의 재현(fixtures/c49/uncapped/). 고치기 전에는 equals 4 가 충돌(종료 코드 1)이고 equals 3 이 통과했다."""
        res = check_counter(counter(self, **{"count_up_down.goethe": "uncapped/count_up_down.goethe"}))
        self.assertEqual((res["exit"], outcomes(res)), (0, [("E2", True)]), res["diagnostics"])
        res = check_counter(with_example(counter(self), "count_up_down.goethe", "(count of Incremented(c1)) equals 3",
                                         FOUR))
        self.assertEqual((res["exit"], outcomes(res)), (1, [("E1", False)]))

    def test_no_saturation_warning_on_expect(self):
        """예시의 expect 에는 lint 의 포화 주의(count-over-cap)가 없다. 불변식에는 그대로다."""
        res = check_counter(with_example(counter(self), "count_up_down.goethe", "(count of Incremented(c1)) equals 4",
                                         FOUR))
        self.assertEqual(warnings(res, "count-over-cap"), [])
        c = counter(self)
        c.edit("count_up_down.goethe", "(count of Decrement(counter)) at least 1",
               "(count of Decrement(counter)) at least 4")
        self.assertNotEqual(warnings(check_counter(c), "count-over-cap"), [])

    def test_exploration_still_saturates(self):
        """탐색은 그대로 멈춰 세고 포화의 주의도 그대로다. 예시를 돌린 뒤에도 모델의 상한과 memo 는 그대로다."""
        from goethe_lang import explore
        from goethe_lang.model import Model
        seen, real = [], explore.run_example

        def spy(model, *a, **kw):
            memo = model.memo
            out = real(model, *a, **kw)
            seen.append((model.CAP, "CAP" in vars(model), model.memo is memo))
            return out

        with mock.patch.object(explore, "run_example", spy), mock.patch("goethe_lang.check.run_example", spy):
            res = check_counter(with_example(counter(self), "count_up_down.goethe",
                                             "(count of Incremented(c1)) equals 4", FOUR))
        self.assertEqual(set(seen), {(3, False, True)})
        self.assertIn("Incremented", [d["params"]["event"] for d in warnings(res, "saturated")])
        self.assertEqual(Model.CAP, 3)

    def test_an_assumption_above_the_cap(self):
        """예시의 걸음에서는 가정도 실제 횟수를 읽는다. at most 4 의 가정은 멈춘 수(3)로는 깨지지 않아 예전에는 다섯째
        Decrement 도 처리했다(값 0, 충돌). 이제 다섯째를 버려 값이 1 이다."""
        c = counter(self)
        c.edit("count_up_down.goethe", "assumes\n  none\n",
               "assumes\n  A1  Decrement: only after Increment, at most 4 in total\n      if broken: drop\n"
               "      requires checked\n")
        with_example(c, "count_up_down.goethe", "c1.value equals 1",
                     FOUR + ", Increment(c1), " + ", ".join(["Decrement(c1)"] * 5))
        res = check_counter(c)
        self.assertEqual((res["exit"], outcomes(res)), (0, [("E1", True)]), res["diagnostics"])

    def test_the_guides_say_so(self):
        """guide-human.md 의 '예시의 충돌과 기한에는 붙지 않습니다' 를 고쳤다(예시에는 포화가 없다)."""
        self.assertNotIn("예시의 충돌과 기한에는 붙지 않습니다", read(os.path.join(DOCS, "guide-human.md")))
        self.assertIn("예시(`examples`)는 이 상한 없이 실제 횟수로 센다(결정 247)", read(os.path.join(DOCS, "guide-ai.md")))


FIVE = {  # 폴더: (기능 파일, 예제 번호, 상태 수, 전이 수). 프로젝트 세션이 잰 수(소유자가 2026-12-15에 값을 확인)
    "safe": ("open_dial", 37, 5, 20), "access": ("pin_lock", 39, 64, 192), "pricing": ("bulk_price", 40, 1, 5),
    "bank": ("move_money", 41, 12, 96), "watch": ("run_stopwatch", 32, 11, 44),
}


class FiveExamplesTest(unittest.TestCase):
    """(다): 평가 반복 8바퀴의 예제 다섯을 원고 그대로 넣었다(스톱워치의 사건 Stopped 는 소유자가 Halted 로 바꿈). 기존
    예시의 관례(폴더 이름은 어휘 이름의 소문자, <폴더>.world, 머리 주석 두 줄, README 의 표, 적합성 사례 c49-example-<폴더>)를
    따른다. 원고 그대로 check 를 통과하고 상태와 전이의 수가 프로젝트 세션이 잰 것과 같다."""

    def test_the_folders(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        for d, (f, n, _, _) in FIVE.items():
            with self.subTest(folder=d):
                here = os.path.join(EXAMPLES, d)
                # 장부(.goethe-evidence.json)처럼 점으로 시작하는 파일은 README 의 명령이 남긴 것이라 빼고 견준다(C-50)
                files = [x for x in os.listdir(here) if not x.startswith(".")]
                self.assertEqual(sorted(files), sorted([d + ".goethe", f + ".goethe", d + ".world"]))
                vocab = read(os.path.join(here, d + ".goethe")).splitlines()
                self.assertEqual(vocab[0].split()[:2], ["vocabulary", d.capitalize()])
                self.assertIn(f"(평가 반복 8바퀴의 반영 C-49, 예제 {n})", vocab[2])
                self.assertEqual(read(os.path.join(here, d + ".world")).splitlines()[0], "world small")
                self.assertIn(f"docs/proposals/goethe-2-examples/{d}/{f}.goethe --world "
                              f"docs/proposals/goethe-2-examples/{d}/{d}.world", readme)
                self.assertIn(f"`c49-example-{d}`", readme)
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c49-example-{d}")))

    def test_they_pass_as_written(self):
        for d, (f, _, states, edges) in FIVE.items():
            with self.subTest(folder=d):
                c = Copy(self, (d + ".goethe", f + ".goethe", d + ".world"), os.path.join(EXAMPLES, d))
                code, out, _ = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)

    def test_the_stopwatch_event(self):
        vocab = read(os.path.join(EXAMPLES, "watch", "watch.goethe"))
        self.assertIn("event Halted(stopwatch, elapsed: Ticks)", vocab)
        self.assertNotIn("event Stopped", vocab)

    def test_the_bulk_price_basis_is_explained(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn("수량 할인 견적의 2행에서 할인한 금액에 붙은 `since guard`는 실제 까닭이 아니다.", readme)
        self.assertIn("검사기는 같은 식을 묶어 보지 않고", readme)


if __name__ == "__main__":
    unittest.main()
