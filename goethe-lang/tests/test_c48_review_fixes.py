# -*- coding: utf-8 -*-
"""평가 반복 7바퀴의 반영(C-48). 프로젝트 세션이 main a55524d 에서 한 평가(cd2cdc4 에서 다시 확인)의 오류 1~6과 W-1.

  cd goethe-lang
  python3 -m unittest tests.test_c48_review_fixes

오류 1은 횟수의 포화다. 횟수끼리 더하거나 견주는 참인 문장이 포화(Model.CAP = 3) 때문에 거짓 위반이 났다. 판정은 그대로
두고(종료 코드 1), 그 문장이 읽은 횟수가 포화되어 있으면 오류 줄에 그 뜻을 붙인다. lint 의 count-over-cap 주의를 횟수끼리의
비교와 횟수의 합으로 넓히고, 문서에 "포화 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가한다"를 적었다.
오류 2~5는 파일을 열다 난 OSError 의 Traceback 이다(뿌리는 하나). 폴더이거나 읽을 수 없는 승인 기록은 approval-syntax,
감사 때 읽을 수 없는 구현은 tested-void, 쓸 수 없는 증거 장부는 새 코드 ledger-write, 읽을 수 없는 기능, 어휘, 범위, 로그는
새 코드 file-unreadable 한 줄이다(종료 코드 2. --json 은 internal-error 가 아니다). root 는 권한을 넘어 읽고 쓰므로 권한
쪽은 여는 자리를 꾸며 보고, 권한을 내려놓을 수 있으면(root 가 아닌 POSIX 사용자, 또는 root 가 setpriv 로 능력을 내려놓음)
지시의 재현 그대로 실제 권한으로도 본다.
오류 6은 모음 이름의 규칙이 제안 문서에 없던 것이다. 문법은 그대로 두고 제안 문서에 적었으며, 모음의 자리에 쓴 모르는 이름의
오류 줄에 그 규칙을 붙인다.
W-1(결정 245)은 test 의 --walks 와 --length 의 위 한계 2000 과 60 이다. 넘으면 test 는 bad-arguments, 장부의
tested_impl 에 적힌 그런 값은 ledger-syntax 다.
예제 여덟(평가 반복 7바퀴의 원고)은 docs/proposals/goethe-2-examples/ 에 넣었다. 출력째로 지키는 것은 적합성 사례
c48-* 이다. 발견의 목록과 처리는 docs/reviews/2026-12-14-review-loop-7.md 에 있다.
"""
import errno
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import ORDER, Copy, cli, codes, errors
from tests.test_c46_review_fixes import COMMANDS, FORMS, Folder, ledger_of
from tests.test_c47_review_fixes import leftovers, raw, read, reason

from goethe_lang import explore, ledger, registry, syntax  # noqa: E402
from goethe_lang.model import Model  # noqa: E402

LEDGER = conformance.LEDGER
GOETHE_LANG = conformance.GOETHE_LANG
DOCS = os.path.join(GOETHE_LANG, "docs")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
GATE = os.path.join(EXAMPLES, "gate")
LAUNDRY = os.path.join(EXAMPLES, "laundry")
COUNTER = os.path.join(EXAMPLES, "counter")
OFFPATH = os.path.join(conformance.HERE, os.pardir, "fixtures", "c48", "offpath")
APPROVAL = os.path.join(conformance.HERE, os.pardir, "fixtures", "approval")

GATE_FILES = ("gate.goethe", "pass_turnstile.goethe", "gate.world")
GATE_I1 = "(count of Passed(turnstile)) at most (count of Opened(turnstile))"
# 평가의 재현: 참인 문장인데 Coin 이 3에서 멈춰 깨진다고 본다(Coin 4번, Opened 1번, Returned 3번)
SUM_I1 = "((count of Opened(turnstile)) + (count of Returned(turnstile))) equals (count of Coin(turnstile))"
SATURATED = "불변식이 깨집니다. 포화된 횟수 {} 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다"
TERMS = ("I1: 사건 횟수는 3 에서 멈추므로(포화) 횟수 {} 을(를) 더하거나 견주는 '{}' 비교는 실제 횟수와 다를 수 "
         "있습니다")
UNREADABLE_INPUT = "파일 {} 을(를) 열어 읽을 수 없습니다(읽을 권한 따위)"
NOT_WRITTEN = "증거 장부 {} 에 쓰지 못했습니다(쓸 권한 따위). 증거를 기록하지 않았습니다"


def gate(test, i1=None):
    """회전문 예시의 사본. i1 을 주면 불변식 I1 을 그것으로 바꾼다."""
    c = Copy(test, GATE_FILES, GATE)
    if i1 is not None:
        c.edit("pass_turnstile.goethe", GATE_I1, i1)
    return c


def check_gate(c):
    return c.check("pass_turnstile.goethe", "--world", "gate.world")


def warned(res, code="count-over-cap"):
    return [d for d in res["diagnostics"] if d["code"] == code and d["severity"] == "warning"]


def terms(res):
    """횟수끼리 견주거나 더한 비교의 주의(C-48 의 count-over-cap 의 꼴 terms)."""
    return [d for d in warned(res) if d["params"].get("form") == "terms"]


def broken(test, res):
    """오류가 invariant-broken 하나뿐이고 종료 코드 1(판정)이다. 그 진단을 돌려준다."""
    test.assertEqual((res["exit"], codes(res)), (1, ["invariant-broken"]), res["diagnostics"])
    return errors(res)[0]


def unprivileged():
    """권한을 넘지 못하게 명령을 돌리는 앞말. root 가 아닌 POSIX 사용자는 빈 목록, root 는 setpriv 로 권한을 넘는
    능력(dac_override, dac_read_search)을 내려놓은 앞말이다(지시의 재현과 같음). 둘 다 안 되면 None."""
    if os.name == "nt" or not hasattr(os, "geteuid"):
        return None
    if os.geteuid() != 0:
        return []
    sp = shutil.which("setpriv")
    if not sp:
        return None
    pre = [sp, "--bounding-set=-dac_override,-dac_read_search"]
    # 앞말이 돌기만 하는지가 아니라 권한 000 의 파일을 정말 읽지 못하는지 본다. root 의 상속 능력에 dac_override 가
    # 있으면 bounding set 을 줄여도 권한을 넘으므로, 그때는 재현 시험을 건너뛴다(C-48 의 독립 검토)
    fd, probe = tempfile.mkstemp(prefix="goethe-c48-")
    try:
        os.write(fd, b"x")
        os.close(fd)
        os.chmod(probe, 0)
        ok = subprocess.run(pre + [sys.executable, "-c", "import sys; open(sys.argv[1]).read()", probe],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    finally:
        os.chmod(probe, 0o600)
        os.remove(probe)
    return pre if ok.returncode != 0 else None


PRE = unprivileged()
NEED_PRE = unittest.skipIf(PRE is None, "권한을 내려놓을 수 없다(Windows, 또는 setpriv 가 없는 root)")


def plain(cwd, *argv, pre=(), timeout=600):
    """사람용 CLI(goethe.py)를 별도 프로세스로 돌린다. pre 는 명령의 앞말이다."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(list(pre) + [sys.executable, os.path.join(conformance.PROTOTYPE, "goethe.py")] + list(argv),
                       cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


def human(cwd, *argv, timeout=600):
    """사람용 CLI 를 권한을 내려놓은 별도 프로세스로 돌린다. 지시의 재현과 같다."""
    return plain(cwd, *argv, pre=PRE, timeout=timeout)


def closed(test, path, mode):
    """path 의 권한을 mode 로 바꾸고 시험이 끝나면 되돌린다."""
    before = stat.S_IMODE(os.stat(path).st_mode)
    os.chmod(path, mode)
    test.addCleanup(os.chmod, path, before)


def refusing(names, writing=False):
    """basename 이 names 에 든 파일을 열면 PermissionError 를 내는 open(writing 이면 쓰려고 열 때만)."""
    real = open

    def fake(path, mode="r", *a, **k):
        if os.path.basename(str(path)) in names and (not writing or "w" in mode):
            raise PermissionError(errno.EACCES, "Permission denied", path)
        return real(path, mode, *a, **k)

    return fake


def only_error(test, out, err, code=2):
    """사람용 출력의 마지막 줄이 오류 한 줄이고 Traceback 이 없다. 그 줄을 돌려준다."""
    test.assertNotIn("Traceback", out + err)
    test.assertEqual(err, "", out)
    lines = out.rstrip("\n").splitlines()
    test.assertEqual([ln for ln in lines if ln.startswith("오류:")], lines[-1:], out)
    return lines[-1]


class SaturatedVerdictTest(unittest.TestCase):
    """오류 1의 (1): 위반을 낸 상태에서 그 문장이 읽은 횟수가 포화되어 있으면 오류 줄에 그 뜻을 붙인다. 판정은 그대로다.
    고치기 전에는 '불변식이 깨집니다'만 찍어, 참인 문장을 지우거나 약하게 고치라는 뜻으로 읽혔다."""

    def test_the_evaluation_repro(self):
        res = check_gate(gate(self, SUM_I1))
        d = broken(self, res)
        self.assertEqual(d["params"], {"form": "saturated", "counts": "Coin(t1)"})
        self.assertEqual(d["message"], SATURATED.format("Coin(t1)"))
        # 시나리오는 그대로다: Coin 이 실제로는 4번이다
        self.assertEqual([step[0] for step in d["trace"]].count("Coin"), 4)

    def test_the_human_line(self):
        c = gate(self, SUM_I1)
        code, text, _ = plain(c.dir, "check", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertEqual(code, 1, text)
        self.assertIn("  오류  [I1] " + SATURATED.format("Coin(t1)") + "\n", text)
        self.assertIn("결과: 실패. 위 오류를 해결해야 합니다.", text)

    def test_no_note_without_saturation(self):
        """포화되지 않은 횟수로 깨진 문장(Coin 한 번 뒤의 Opened 1, Passed 0)은 예전 글 그대로다."""
        d = broken(self, check_gate(gate(self, "(count of Opened(turnstile)) at most (count of Passed(turnstile))")))
        self.assertEqual((d["params"], d["message"]), ({}, "불변식이 깨집니다"))

    def test_no_note_when_the_real_count_breaks_it_too(self):
        """읽은 횟수가 상한(3)에 있어도 실제 횟수가 상한을 넘지 않았으면 붙이지 않는다(Coin 3번은 실제로 3번)."""
        d = broken(self, check_gate(gate(self, "(count of Coin(turnstile)) at most 2")))
        self.assertEqual((d["params"], d["message"]), ({}, "불변식이 깨집니다"))

    def test_the_laundry_sum(self):
        """세탁기 예시(예제 35)의 I2, I3 을 원고가 피한 한 문장(끝남과 취소의 합은 시작 이하)으로 적으면 같은 거짓 위반이다."""
        c = Copy(self, ("laundry.goethe", "run_course.goethe", "laundry.world"), LAUNDRY)
        world = ("--world", "laundry.world")
        self.assertEqual(c.check("run_course.goethe", *world)["exit"], 0)
        text = read(c.path("run_course.goethe"))
        start = text.index("  I2  ")
        end = text.index("\n\nwithin")
        c.write("run_course.goethe", text[:start] + "  I2  for every washer in washers: ((count of Finished(washer)) "
                "+ (count of Aborted(washer))) at most (count of Started(washer))\n      requires checked" + text[end:])
        d = broken(self, c.check("run_course.goethe", *world))
        self.assertEqual(d["message"], SATURATED.format("Started(w1)"))

    def test_no_note_when_the_real_count_breaks_it_too_after_the_cap(self):
        """실제 횟수가 상한을 넘었어도 그 횟수로 다시 걸은 상태에서 문장이 거짓이면 진짜 위반이라 붙이지 않는다. 예시 counter 의
        I2 를 '한 번이라도 올렸으면 값은 3 이하'로 바꾸면 네 번 올린 뒤 값은 4 이고 Incremented 도 실제로 네 번이다
        (C-48 의 독립 검토)."""
        c = Copy(self, ("counter.goethe", "count_up_down.goethe", "counter.world"), COUNTER)
        c.edit("count_up_down.goethe", "whenever (count of DecrementRefused(counter)) at least 1: (count of Decrement("
               "counter)) at least 1", "whenever (count of Incremented(counter)) at least 1: counter.value at most 3")
        d = broken(self, c.check("count_up_down.goethe", "--world", "counter.world"))
        self.assertEqual((d["params"], d["message"]), ({}, "불변식이 깨집니다"))
        self.assertEqual([step[0] for step in d["trace"]], ["Increment"] * 4)

    def test_a_replay_off_the_explored_path_keeps_the_verdict(self):
        """상한 없이 다시 걸으면 행의 조건을 실제 횟수로 다시 갈라 탐색이 걷지 않은 길로 간다. fixtures/c48/offpath/ 는
        다섯째 Increment 에서 실제 횟수(4)로 2행을 타 Frozen 에 가고, 그 행의 조건이 탐색이 추적하지 않던 횟수
        (IncrementRefused)를 읽는다. 다시 걷다 멈추면 알리지 않을 뿐 판정은 고치기 전과 같다(C-48 의 독립 검토.
        고치기 전의 초안은 Traceback, --json 은 internal-error 종료 코드 3). C-49(평가 반복 8바퀴의 오류 1)부터 표의 칸이
        읽는 횟수도 세므로 다시 걷기가 멈추지 않고 끝까지 가, Frozen 에서 문장이 성립해 포화의 글이 붙는다. 판정은 그대로다.
        다시 걷다 멈추는 갈래는 tests/test_c49_review_fixes.py 의 TableCountTest 가 fixtures/c49/offpath-halt/ 로 지킨다."""
        c = Copy(self, ("counter.goethe", "freeze_counter.goethe", "counter.world"), OFFPATH)
        res = c.check("freeze_counter.goethe", "--world", "counter.world")
        # 탐색은 Frozen 에 가지 않으므로 2, 4, 5, 6행은 고치기 전에도 공허하다
        self.assertEqual((res["exit"], codes(res)), (1, ["invariant-broken"] + ["vacuous"] * 4), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual((d["params"], d["message"]), ({"form": "saturated", "counts": "Incremented(c1)"},
                                                        SATURATED.format("Incremented(c1)")))
        code, text, err = plain(c.dir, "check", "freeze_counter.goethe", "--world", "counter.world")
        self.assertEqual((code, err), (1, ""), text)
        self.assertIn("  오류  [I1] " + SATURATED.format("Incremented(c1)") + "\n", text)

    def test_the_model_is_left_as_it_was(self):
        """실제 횟수는 상한 없는 사본으로 센다. 다시 걸은 뒤에도 검사가 쓰는 모델의 상한과 memo 는 그대로이고(사본 대신
        그 모델을 고치면 이 시험이 깨진다. C-48 의 독립 검토), 같은 검사를 두 번 돌려도 같다."""
        seen, real = [], explore.saturated_reads

        def spy(model, *a):
            memo = model.memo
            out = real(model, *a)
            seen.append((bool(out), model.CAP, "CAP" in vars(model), model.memo is memo))
            return out

        c = gate(self, SUM_I1)
        with mock.patch.object(explore, "saturated_reads", spy):
            first = check_gate(c)
        self.assertIn(True, [s[0] for s in seen], seen)       # 다시 걸어 알렸다
        self.assertEqual({s[1:] for s in seen}, {(3, False, True)})
        self.assertEqual(first["diagnostics"], check_gate(c)["diagnostics"])
        self.assertEqual(Model.CAP, 3)

    def test_the_repairs_say_keep_the_sentence(self):
        """진단의 할 일 칸(guide-ai.md 8절, JSON 의 repairs.allowed)이 참인 문장을 지우거나 약하게 고치지 말라고 한다."""
        allowed = registry.lookup("invariant-broken").guide.allowed
        self.assertIn("오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 참인 문장을 지우거나 약하게 고치지 말고 "
                      "9절의 보고에 적는다.", allowed)
        d = broken(self, check_gate(gate(self, SUM_I1)))
        self.assertEqual(d["repairs"]["allowed"], [registry.with_guide(x) for x in allowed])


class TermsWarningTest(unittest.TestCase):
    """오류 1의 (2): lint 의 count-over-cap 주의를 횟수끼리의 비교와 횟수의 합으로 넓힌다. 고치기 전에는 횟수와 수의
    비교만 보아(lint.over_cap) 평가의 재현에 주의가 없었다. 가정이 상한 아래로 묶은 사건의 횟수는 멈추지 않으므로 알리지 않는다."""

    def test_the_evaluation_repro(self):
        res = check_gate(gate(self, SUM_I1))
        [d] = terms(res)
        self.assertEqual(d["message"], TERMS.format("Opened, Returned, Coin", "equals"))
        self.assertEqual(d["params"], {"where": "I1", "cap": 3, "op": "equals", "events": "Opened, Returned, Coin",
                                       "form": "terms"})

    def test_count_against_count(self):
        """회전문 예시의 I1. 판정은 그대로(통과)이고 주의만 더해진다."""
        res = check_gate(gate(self))
        self.assertEqual(res["exit"], 0)
        self.assertEqual([d["message"] for d in terms(res)], [TERMS.format("Passed, Opened", "at most")])

    def test_between_with_a_count_end(self):
        res = check_gate(gate(self, "(count of Passed(turnstile)) between 0 and (count of Opened(turnstile)) inclusive"))
        self.assertEqual([d["message"] for d in terms(res)], [TERMS.format("Passed, Opened", "between … and")])

    def test_a_sum_against_a_number(self):
        """횟수만 더한 쪽과 수의 비교는 한 횟수와 수의 비교와 같은 문턱에서만 알린다(at most 3 은 갈리고 2 는 갈리지 않음)."""
        sum_ = "((count of Opened(turnstile)) + (count of Returned(turnstile)))"
        self.assertEqual([d["message"] for d in terms(check_gate(gate(self, sum_ + " at most 3")))],
                         [TERMS.format("Opened, Returned", "at most")])
        self.assertEqual(terms(check_gate(gate(self, sum_ + " at most 2"))), [])

    def test_counts_bounded_by_an_assumption_are_quiet(self):
        """prototype/place_order.goethe 의 I5(환불 요청 수와 결제 승인 수)는 가정 A1 이 결제 승인을 한 번으로 묶는다."""
        res = Copy(self, ORDER).check("place_order.goethe")
        self.assertEqual(res["exit"], 0)
        self.assertEqual(terms(res), [])

    def test_an_example_counts_past_a_bound_without_drop(self):
        """가정이 상한 아래로 묶은 사건도, 깨졌을 때 drop 이 없으면 예시는 그 사건을 표대로 처리해 센다(탐색은 가정을 깨는
        사건을 넣지 않음). 그래서 예시의 기대와 행의 조건에서는 drop 이 있는 가정만 횟수를 멈추지 않게 묶는다. 예시 counter
        에 Decrement 를 두 번으로 묶는 가정과, Decrement 세 번(실제로는 세 번 모두 셈)의 예시를 더했다(C-48 의 독립 검토).
        C-49(결정 247)부터 예시는 횟수를 상한 없이 세므로 예시의 기대에는 drop 이 없어도 이 주의가 없다(예전에는
        'E1: 사건 횟수는 3 에서 멈추므로(포화) 횟수 Decrement, Incremented 을(를) 더하거나 견주는 ...')."""
        for broken, expected in (("emit DecrementRefused", []), ("drop", [])):
            with self.subTest(broken=broken):
                c = Copy(self, ("counter.goethe", "count_up_down.goethe", "counter.world"), COUNTER)
                c.edit("count_up_down.goethe", "assumes\n  none\n",
                       "assumes\n  A1  Decrement: only after Increment, at most 2 in total\n      if broken: %s\n"
                       "      requires checked\n" % broken)
                c.append("count_up_down.goethe", (
                    "\nexamples\n  E1  trace: Increment(c1), Increment(c1), Increment(c1), Increment(c1), Decrement(c1), "
                    "Decrement(c1), Decrement(c1)\n      expect: (count of Decrement(c1)) less than (count of "
                    "Incremented(c1))\n"))
                res = c.check("count_up_down.goethe", "--world", "counter.world")
                self.assertEqual([d["message"] for d in terms(res)], expected, res["diagnostics"])

    def test_a_sum_below_the_cap_is_quiet(self):
        """tests/fixtures/approval/approve_doc.goethe 의 I4 는 두 횟수의 합이 1 이하다."""
        res = Copy(self, ("approval.goethe", "approve_doc.goethe", "small.world"), APPROVAL).check("approve_doc.goethe")
        self.assertEqual(terms(res), [])

    def test_the_human_line(self):
        c = gate(self, SUM_I1)
        code, out, _ = plain(c.dir, "check", "pass_turnstile.goethe", "--world", "gate.world")
        self.assertIn("주의: pass_turnstile.goethe:24: " + TERMS.format("Opened, Returned, Coin", "equals") + "\n", out)


class GuideRowsTest(unittest.TestCase):
    """C-48 의 독립 검토: 새 코드와 넓힌 주의의 할 일(guide-ai.md 8절, JSON 의 repairs 와 ask_human)."""

    def test_count_over_cap_is_reported_not_weakened(self):
        """넓힌 count-over-cap 은 참인 문장에도 붙으므로 할 일이 "줄을 고친다"가 아니라 포화의 행이다."""
        g = registry.lookup("count-over-cap").guide
        self.assertIs(g, registry.lookup("saturated").guide)
        self.assertIn("weaken-invariant", g.forbidden)
        self.assertIn("상한 너머의 횟수가 뜻을 가르는 문장이면 지우거나 약하게 고치지 말고 사람에게 알린다.", g.allowed)
        [d] = terms(check_gate(gate(self, SUM_I1)))
        self.assertIn("weaken-invariant", [f["id"] for f in d["repairs"]["forbidden"]])
        self.assertEqual(d["ask_human"], "conditional")

    def test_an_unreadable_file_asks_when_written(self):
        """not-found 의 할 일이 "사람에게 알린다"를 적으므로 묻기는 conditional 이다(다른 행과 같은 꼴)."""
        g = registry.lookup("file-unreadable").guide
        self.assertEqual(g.ask, "conditional")
        self.assertIn("읽을 권한이 없는 파일이면 권한을 바꾸지 말고 사람에게 알린다.", g.allowed)

    def test_a_ledger_not_written(self):
        g = registry.lookup("ledger-write").guide
        self.assertIn("장부가 깨졌거나 장부에 쓰지 못했으면 사람에게 알린다. 장부는 도구가 쓰므로 손으로 고치지 않고, "
                      "쓸 권한도 바꾸지 않는다.", g.allowed)


class SaturationDocsTest(unittest.TestCase):
    """오류 1의 (3): 포화 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가하고, 그래서 횟수끼리 더하거나 견주는 문장은
    거짓 위반이 날 수 있다. 고치기 전의 글은 '3까지만 확인된 것'이라 적어 확인하지 않는 것으로 읽혔다."""

    def test_the_proposal(self):
        text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))
        self.assertIn("포화 너머는 확인하지 않는 것이 아니라 멈춘 수(3)로 평가합니다. 그래서 횟수끼리 더하거나 견주는 문장은 "
                      "포화 때문에 거짓 위반이 날 수 있습니다", text)

    def test_the_ai_guide(self):
        text = read(os.path.join(DOCS, "guide-ai.md"))
        # C-50(평가 반복 9바퀴의 오류 1)이 이 행의 뜻에 필드, 칸, 한계를 이어 적었으므로 행의 끝(|)은 보지 않는다.
        # 이어 적은 글은 test_c50_review_fixes.DocsTest 가 본다.
        self.assertIn("| `count-over-cap`, `saturated` | 탐색이 사건의 횟수를 상한에서 멈춰 셌다. 상한 너머는 확인하지 않는 것이 아니라 멈춘 수로 "
                      "평가한다. 그래서 횟수끼리 더하거나 견주는 문장은 거짓 위반이 날 수 있다.", text)
        self.assertIn("  포화      <사건>   횟수를 3에서 멈춰 셈(넘은 뒤도 3으로 평가). 그 횟수를 쓰는 문장: <번호>", text)
        self.assertNotIn("횟수를 3까지만 셈", text)
        self.assertIn("3을 넘은 뒤는 확인하지 않는 것이 아니라 멈춘 수 3으로 평가하므로", text)
        self.assertIn("그 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다.", text)

    def test_the_human_guide(self):
        text = read(os.path.join(DOCS, "guide-human.md"))
        self.assertIn("3을 넘은 뒤는 확인하지 않는 것이 아니라 멈춘 수 3으로 평가합니다. 그래서 횟수끼리 더하거나 견주는 "
                      "문장은 포화 때문에 거짓 위반이 날 수 있습니다.", text)
        self.assertNotIn("그 사건의 횟수를 쓰는 문장은 3까지만 확인된 것입니다", text)


class ApprovalFileTest(unittest.TestCase):
    """오류 2: 승인 기록(<기능>.approval)이 폴더이거나 읽을 수 없는 파일. 고치기 전에는 audit 가 IsADirectoryError
    (권한이 없으면 PermissionError)의 Traceback 이었다. 이제 approval-syntax 한 줄, 종료 코드 2 다."""

    def folder(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        return w

    def one(self, res):
        self.assertEqual((res["exit"], codes(res)), (2, ["approval-syntax"]), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual(d["location"]["role"], "approval")
        return d["message"]

    def test_a_folder(self):
        w = self.folder()
        os.mkdir(w.path("place_order.approval"))
        self.assertTrue(self.one(w.run("audit")).endswith("파일이 아니라 폴더입니다"))

    def test_an_unreadable_file(self):
        w = self.folder()
        shutil.copy(os.path.join(conformance.PROTOTYPE, "place_order.approval"), w.dir)
        with mock.patch.object(ledger, "open", refusing({"place_order.approval"}), create=True):
            self.assertTrue(self.one(w.run("audit")).endswith("파일을 열어 읽을 수 없습니다"))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "이름 있는 파이프는 POSIX 에만 있다")
    def test_a_pipe(self):
        """보통 파일이 아닌 기록은 열지 않는다(열면 쓰는 쪽을 끝없이 기다림). 고친 것이 풀려도 시험이 멈추지 않게 별도
        프로세스로 시간을 두고 돌린다."""
        w = self.folder()
        os.mkfifo(w.path("place_order.approval"))
        code, out, err = plain(w.dir, "audit", "place_order.goethe", timeout=120)
        self.assertEqual(code, 2, out)
        self.assertTrue(only_error(self, out, err).endswith("보통 파일이 아닙니다(파이프나 장치 따위)"))

    @NEED_PRE
    def test_the_evaluation_repro(self):
        """지시의 재현: 승인 기록 자리에 폴더, 또는 권한 000 의 기록. 한 줄 오류, 종료 코드 2."""
        w = self.folder()
        os.mkdir(w.path("place_order.approval"))
        code, out, err = human(w.dir, "audit", "place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertTrue(only_error(self, out, err).endswith("파일이 아니라 폴더입니다"))
        os.rmdir(w.path("place_order.approval"))
        shutil.copy(os.path.join(conformance.PROTOTYPE, "place_order.approval"), w.dir)
        closed(self, w.path("place_order.approval"), 0)
        code, out, err = human(w.dir, "audit", "place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertTrue(only_error(self, out, err).endswith("파일을 열어 읽을 수 없습니다"))


class ApprovalWorldTest(unittest.TestCase):
    """오류 5의 남은 자리(C-48 의 독립 검토): audit 이 다른 --world 를 받아도 승인은 기능 옆의 small.world 에 묶이므로
    그 파일을 읽는다. 그 파일을 읽을 수 없거나 폴더이면 초안은 GoetheError 의 Traceback(--json 은 internal-error), 그 전에는
    PermissionError, IsADirectoryError 의 Traceback 이었다. 이제 그 범위 파일의 file-unreadable 한 줄, 종료 코드 2 다."""

    def folder(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        shutil.copy(w.path("small.world"), w.path("other.world"))
        return w

    def one(self, res):
        self.assertEqual((res["exit"], codes(res)), (2, ["file-unreadable"]), res["diagnostics"])
        d = errors(res)[0]
        self.assertEqual((d["location"]["role"], os.path.basename(d["location"]["file"])), ("world", "small.world"))
        return d

    def audit(self, w):
        return cli.run(["audit", w.path("place_order.goethe"), "--world", w.path("other.world")])

    def test_unreadable(self):
        w = self.folder()
        with mock.patch.object(syntax, "open", refusing({"small.world"}), create=True):
            self.one(self.audit(w))

    def test_a_folder(self):
        w = self.folder()
        os.remove(w.path("small.world"))
        os.mkdir(w.path("small.world"))
        self.one(self.audit(w))

    @NEED_PRE
    def test_the_review_repro(self):
        w = self.folder()
        closed(self, w.path("small.world"), 0)
        code, out, err = human(w.dir, "audit", "place_order.goethe", "--world", "other.world")
        self.assertEqual(code, 2, out)
        self.assertEqual(only_error(self, out, err), "오류: " + UNREADABLE_INPUT.format("small.world"))


class ImplUnreadableTest(unittest.TestCase):
    """오류 3: 감사 때 tested_impl 의 구현 파일을 읽을 수 없다. 고치기 전에는 PermissionError 의 Traceback 이었다. 이제
    찾을 수 없는 구현(missing)과 같은 갈래로 tested 를 무효로 처리하는 주의이고, 판정은 그 tested 가 없는 것과 같다."""

    def folder(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        w.put(ledger_of("old"))
        return w

    def void(self, res):
        self.assertEqual(res["exit"], 1, res["diagnostics"])
        self.assertNotIn("internal-error", [d["code"] for d in res["diagnostics"]])
        [d] = [d for d in res["diagnostics"] if d["code"] == "tested-void"]
        return d["message"]

    def test_unreadable(self):
        w = self.folder()
        with mock.patch.object(ledger, "file_hash", side_effect=PermissionError(errno.EACCES, "Permission denied")):
            msg = self.void(w.run("audit"))
        self.assertIn("구현 order_service.py 을(를) 열어 읽을 수 없습니다", msg)

    @NEED_PRE
    def test_the_evaluation_repro(self):
        w = self.folder()
        closed(self, w.path("order_service.py"), 0)
        code, out, err = human(w.dir, "audit", "place_order.goethe")
        self.assertEqual((code, err), (1, ""), out)
        self.assertNotIn("Traceback", out)
        self.assertIn("구현 order_service.py 을(를) 열어 읽을 수 없습니다", out)


class LedgerWriteTest(unittest.TestCase):
    """오류 4: 증거 장부에 쓸 수 없다(읽기 전용 장부, 쓸 수 없는 폴더). 고치기 전에는 check, test --impl, monitor 가
    PermissionError 의 Traceback 이었다. 이제 새 코드 ledger-write 한 줄, 종료 코드 2 이고 증거는 기록하지 않는다.
    check 는 검사의 보고를 찍은 뒤 증거를 적으려다 멈추므로 판정 줄(결과: …)이 없다(PR 의 남은 질문)."""

    def test_all_writing_commands(self):
        for form in FORMS:
            for c in ("check", "test", "monitor"):
                with self.subTest(form=form, command=c):
                    w = Folder(form)
                    self.addCleanup(w.remove)
                    w.put(ledger_of(form))
                    before = raw(w.path(LEDGER))
                    with mock.patch.object(ledger.os, "access", return_value=False), \
                            mock.patch.object(ledger, "open", refusing({LEDGER}, writing=True), create=True):
                        res = w.run(c)
                    self.assertEqual((res["exit"], codes(res)), (2, ["ledger-write"]), res["diagnostics"])
                    d = errors(res)[0]
                    self.assertEqual(d["location"]["role"], "ledger")
                    self.assertTrue(d["message"].startswith("증거 장부 ") and
                                    d["message"].endswith(" 에 쓰지 못했습니다(쓸 권한 따위). 증거를 기록하지 않았습니다"),
                                    d["message"])
                    self.assertEqual(raw(w.path(LEDGER)), before)
                    self.assertEqual(leftovers(w.dir), [])

    def test_monitor_with_findings(self):
        """monitor 가 위반을 본 로그에서도 장부에 쓰지 못했으면 판정 줄(결과: …)이 없다. 통과 쪽과 check 와 같은 꼴이다
        (C-48 의 독립 검토. 고치기 전의 초안은 '결과: 위반이 관측되었습니다.' 뒤에 오류 줄을 찍었다)."""
        w = Folder("old")
        self.addCleanup(w.remove)
        w.put(ledger_of("old"))
        shutil.copy(os.path.join(conformance.PROTOTYPE, "log_late.jsonl"), w.dir)
        with mock.patch.object(ledger.os, "access", return_value=False), \
                mock.patch.object(ledger, "open", refusing({LEDGER}, writing=True), create=True):
            res = cli.run(["monitor", w.path("place_order.goethe"), w.path("log_late.jsonl")])
        self.assertEqual((res["exit"], codes(res)), (2, ["deadline-missed", "assumption-broken", "ledger-write"]),
                         res["diagnostics"])
        self.assertTrue(res["findings"])
        text = cli.render(res)
        self.assertIn("  발견  ", text)
        self.assertNotIn("결과:", text)
        self.assertTrue(text.rstrip("\n").endswith(NOT_WRITTEN.format(w.path(LEDGER)).split(LEDGER, 1)[1]), text)
        self.assertEqual([ln for ln in text.splitlines() if ln.startswith("오류:")], text.rstrip("\n").splitlines()[-1:])

    @NEED_PRE
    def test_the_evaluation_repro(self):
        """지시의 재현: check 로 장부를 만든 뒤 chmod 444 하고 check, test --impl, monitor. 장부 없는 폴더를 555 로."""
        w = Folder("old")
        self.addCleanup(w.remove)
        self.assertEqual(w.run("check")["exit"], 0)
        before = raw(w.path(LEDGER))
        os.chmod(w.path(LEDGER), 0o444)
        for argv in (["check", "place_order.goethe"],
                     ["test", "place_order.goethe", "--impl", "order_service.py", "--walks", "20", "--length", "10"],
                     ["monitor", "place_order.goethe", "log_ok.jsonl"]):
            with self.subTest(command=argv[0]):
                code, out, err = human(w.dir, *argv)
                self.assertEqual(code, 2, out)
                self.assertEqual(only_error(self, out, err), "오류: .goethe-evidence.json: " + NOT_WRITTEN.format(LEDGER))
                self.assertNotIn("결과:", out)
                self.assertEqual(raw(w.path(LEDGER)), before)
        os.chmod(w.path(LEDGER), 0o644)
        os.remove(w.path(LEDGER))
        closed(self, w.dir, 0o555)
        code, out, err = human(w.dir, "check", "place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertEqual(only_error(self, out, err), "오류: .goethe-evidence.json: " + NOT_WRITTEN.format(LEDGER))


class UnreadableInputTest(unittest.TestCase):
    """오류 5: 기능, 어휘, 범위, 로그 파일을 읽을 수 없거나 어휘 파일 자리가 폴더다. 고치기 전에는 PermissionError,
    IsADirectoryError 의 Traceback 이었고 --json 은 internal-error(종료 코드 3)였다. 이제 '찾지 못했습니다'와 같은 갈래의
    한 줄(file-unreadable, 어휘 폴더는 vocabulary-not-found), 종료 코드 2 다."""

    ROLES = {"place_order.goethe": "feature", "commerce.goethe": "vocabulary", "small.world": "world",
             "log_ok.jsonl": "log"}

    def one(self, res, code):
        self.assertEqual((res["exit"], codes(res)), (2, [code]), res["diagnostics"])
        self.assertNotIn("internal-error", [d["code"] for d in res["diagnostics"]])
        return errors(res)[0]

    def test_each_file(self):
        for name, role in self.ROLES.items():
            with self.subTest(file=name):
                w = Folder("old")
                self.addCleanup(w.remove)
                # 로그도 C-49(평가 반복 8바퀴의 오류 9)부터 syntax.utf8_file 로 연다(UTF-8 이 아닌 로그의 file-encoding)
                with mock.patch.object(syntax, "open", refusing({name}), create=True):
                    res = w.run("monitor" if role == "log" else "check")
                d = self.one(res, "file-unreadable")
                self.assertEqual(d["location"]["role"], role)
                self.assertEqual(os.path.basename(d["location"]["file"]), name)
                self.assertTrue(d["message"].startswith("파일 ") and d["message"].endswith(
                    " 을(를) 열어 읽을 수 없습니다(읽을 권한 따위)"), d["message"])

    def test_a_vocabulary_folder(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        os.remove(w.path("commerce.goethe"))
        os.mkdir(w.path("commerce.goethe"))
        self.one(w.run("check"), "vocabulary-not-found")

    def test_an_unreadable_file_beside_the_vocabulary(self):
        """어휘를 찾을 때 열지 못한 다른 .goethe 파일은 같은 이름의 어휘일 수 있으므로, 어휘를 찾았어도 그 파일의
        file-unreadable 이다(결정 162 의 "말없이 고르지 않는다". C-48 의 독립 검토). 고치기 전의 초안은 건너뛰어 통과하고
        증거를 기록했으며, 그 전에는 Traceback 이었다."""
        for name in ("a_note.goethe", "zz.goethe"):     # 이름 차례로 어휘의 앞과 뒤
            with self.subTest(file=name):
                w = Folder("old")
                self.addCleanup(w.remove)
                shutil.copy(w.path("commerce.goethe"), w.path(name))
                with mock.patch.object(syntax, "open", refusing({name}), create=True):
                    d = self.one(w.run("check"), "file-unreadable")
                self.assertEqual((d["location"]["role"], os.path.basename(d["location"]["file"])), ("vocabulary", name))
                self.assertFalse(os.path.exists(w.path(LEDGER)))

    @NEED_PRE
    def test_an_unreadable_twin_vocabulary(self):
        """리뷰의 재현: 어휘와 같은 글의 둘째 파일을 권한 000 으로. 한 줄 오류, 종료 코드 2, 장부 없음."""
        w = Folder("old")
        self.addCleanup(w.remove)
        shutil.copy(w.path("commerce.goethe"), w.path("zz.goethe"))
        closed(self, w.path("zz.goethe"), 0)
        code, out, err = human(w.dir, "check", "place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertEqual(only_error(self, out, err), "오류: " + UNREADABLE_INPUT.format("zz.goethe"))
        self.assertFalse(os.path.exists(w.path(LEDGER)))

    def test_a_registered_code(self):
        e = registry.lookup("file-unreadable")
        self.assertEqual(e.severity, "error")
        self.assertIs(e.guide, registry.lookup("file-not-found").guide)
        self.assertIs(registry.lookup("ledger-write").guide, registry.lookup("ledger-syntax").guide)

    @NEED_PRE
    def test_the_evaluation_repro(self):
        for name, role in self.ROLES.items():
            with self.subTest(file=name):
                w = Folder("old")
                self.addCleanup(w.remove)
                closed(self, w.path(name), 0)
                argv = ["monitor", "place_order.goethe", "log_ok.jsonl"] if role == "log" else \
                    ["check", "place_order.goethe"]
                code, out, err = human(w.dir, *argv)
                self.assertEqual(code, 2, out)
                self.assertEqual(only_error(self, out, err), "오류: " + UNREADABLE_INPUT.format(name))
                code, out, err = human(w.dir, *argv, "--json")
                self.assertEqual(code, 2, out)
                self.assertIn('"code": "file-unreadable"', out)
                self.assertNotIn("internal-error", out)


class CollectionNameTest(unittest.TestCase):
    """오류 6: 모음의 이름은 엔티티 이름의 소문자 뒤에 s 만 붙인다(guide-ai.md 5절). 고치기 전에는 제안 문서에 그 규칙이
    없었고, 다른 이름(turnstilees, copies)은 '알 수 없는 이름' 한 줄이었다. 문법은 그대로이고 판정(종료 코드 2)도 그대로다."""

    def test_the_hint(self):
        res = check_gate(gate(self).edit("pass_turnstile.goethe", "for every turnstile in turnstiles: (count of Passed",
                                         "for every turnstile in turnstilees: (count of Passed"))
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-name"]))
        self.assertEqual(errors(res)[0]["message"],
                         "알 수 없는 이름: turnstilees. 모음은 엔티티 이름의 소문자 뒤에 s 만 붙여 부릅니다(영어의 복수형이 "
                         "달라도 s 만. Copy 의 모음은 copys)")

    def test_no_hint_elsewhere(self):
        res = check_gate(gate(self, "turnstile.held at most zero"))
        self.assertEqual((res["exit"], codes(res)), (2, ["unknown-name"]))
        self.assertEqual(errors(res)[0]["message"], "알 수 없는 이름: zero")

    def test_the_proposal(self):
        text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))
        self.assertIn("| 모음 | 엔티티 이름의 소문자 뒤에 `s`. 영어의 복수형이 달라도 `s`만 붙입니다(`Copy`의 모음은 `copies`가 "
                      "아니라 `copys`입니다).", text)
        self.assertIn("- `collection`의 `Name`(`for every`, `for some`, `sum of`의 `in` 뒤)은 모음의 이름입니다.", text)
        guide = read(os.path.join(DOCS, "guide-ai.md"))
        self.assertIn("| 모음 | 엔티티 이름의 소문자 뒤에 `s`. 영어의 복수형이 달라도 `s`만 붙인다(`Copy`의 모음은 `copies`가 "
                      "아니라 `copys`다.", guide)


class RunLimitTest(unittest.TestCase):
    """W-1(결정 245, 소유자가 2026-12-11에 직접 정함): test 의 --walks 와 --length 의 위 한계는 2000 과 60(지금의
    기본값)이다. 넘으면 test 는 bad-arguments, 장부의 tested_impl 에 적힌 그런 값은 ledger-syntax 다. 고치기 전에는 어떤
    큰 값도 받아(장부의 walks 3000000 은 감사가 끝나지 않음, 6바퀴의 남은 질문) 한계가 없었다. 0 과 음수는 그대로였다(음수는 C-49 의 결정 249 부터 인자 오류다. tests/test_c49_review_fixes.py)."""

    def test_the_limits_are_the_defaults(self):
        self.assertEqual(ledger.RUN_MAX, {"walks": 2000, "length": 60})
        args = cli.arg_parser().parse_args(["test", "f.goethe", "--impl", "i.py"])
        self.assertEqual((args.walks, args.length), (2000, 60))

    def test_over_the_limit(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        # 평가의 3000000 은 쓰지 않는다: 한계가 풀리면 끝나지 않는다
        for flag, value, most in (("--walks", "2001", 2000), ("--length", "61", 60)):
            with self.subTest(flag=flag, value=value):
                res = cli.run(["test", w.path("place_order.goethe"), "--impl", w.path("order_service.py"), flag, value])
                self.assertEqual((res["exit"], codes(res)), (2, ["bad-arguments"]))
                self.assertIn(f"argument {flag}: {most} 보다 클 수 없습니다(받은 값 {value})", errors(res)[0]["message"])
                self.assertFalse(os.path.exists(w.path(LEDGER)))

    def test_the_human_cli(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        code, out, err = plain(w.dir, "test", "place_order.goethe", "--impl", "order_service.py", "--walks", "2001")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("argument --walks: 2000 보다 클 수 없습니다(받은 값 2001)", err)

    def test_at_the_limit(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        for more in (["--walks", "2000", "--length", "1"], ["--walks", "1", "--length", "60"],
                     ["--walks", "0", "--length", "0"]):
            with self.subTest(more=more):
                res = cli.run(["test", w.path("place_order.goethe"), "--impl", w.path("order_service.py")] + more)
                self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_over_the_limit_in_the_ledger(self):
        for form in FORMS:
            name = FORMS[form]["name"]
            for key, value in (("walks", 2001), ("length", 61)):
                for c in COMMANDS:
                    with self.subTest(form=form, key=key, command=c):
                        w = Folder(form)
                        self.addCleanup(w.remove)
                        led = ledger_of(form)
                        led[name]["tested_impl"][key] = value
                        w.put(led)
                        most = ledger.RUN_MAX[key]
                        self.assertEqual(reason(self, w.run(c), (form, key, c)),
                                         f"기능 {name} 의 tested_impl 의 {key} {value} 이(가) test 의 --{key} 의 위 한계 "
                                         f"{most} 보다 큽니다")
                        self.assertEqual(w.ledger(), led)

    def test_at_the_limit_in_the_ledger(self):
        w = Folder("old")
        self.addCleanup(w.remove)
        led = ledger_of("old")
        led["PlaceOrder"]["tested_impl"]["length"] = 60
        w.put(led)
        self.assertEqual(ledger.ledger_load(w.path("place_order.goethe"), "PlaceOrder"), led)

    def test_the_decision(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        # 4(0과 음수)는 2026-12-15에 결정 249가 대신했다(C-49)
        self.assertIn("| [245](#d245) | `test`의 `--walks`와 `--length`의 위 한계는 2000과 60이다 | 채택(일부 대체됨) | "
                      "2026-12-11 |", text)
        self.assertIn("- 상태: 채택(일부 대체됨). 날짜: 2026-12-11. 누가: 사용자가 직접 정했다(평가 반복 7바퀴의 W-1).", text)


EIGHT = {  # 폴더: (기능 파일, 예제 번호, 상태 수, 전이 수). 프로젝트 세션이 cd2cdc4 에서 잰 수
    "vending": ("dispense_can", 27, 4, 16), "social": ("toggle_like", 28, 64, 128),
    "lamp": ("set_brightness", 30, 5, 25), "card": ("authorize_charge", 31, 6, 42),
    "bell": ("mute_doorbell", 33, 5, 15), "loyalty": ("redeem_points", 34, 6, 24),
    "laundry": ("run_course", 35, 111, 444), "crossing": ("cross_on_request", 36, 15, 30),
}


class EightExamplesTest(unittest.TestCase):
    """(나): 평가 반복 7바퀴의 예제 여덟을 원고 그대로 넣었다. 기존 예시 열의 관례(폴더 이름은 어휘 이름의 소문자,
    <폴더>.world, 머리 주석 두 줄, README 의 표, 적합성 사례 c48-example-<폴더>)를 따른다. 원고 그대로 check 를 통과하고
    상태와 전이의 수가 프로젝트 세션이 잰 것과 같다."""

    def test_the_folders(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        for d, (f, n, _, _) in EIGHT.items():
            with self.subTest(folder=d):
                here = os.path.join(EXAMPLES, d)
                # 장부(.goethe-evidence.json)처럼 점으로 시작하는 파일은 README 의 명령이 남긴 것이라 빼고 견준다(C-50)
                files = [x for x in os.listdir(here) if not x.startswith(".")]
                self.assertEqual(sorted(files), sorted([d + ".goethe", f + ".goethe", d + ".world"]))
                vocab = read(os.path.join(here, d + ".goethe")).splitlines()
                self.assertEqual(vocab[0].split()[:2], ["vocabulary", d.capitalize()])
                self.assertIn(f"(평가 반복 7바퀴의 반영 C-48, 예제 {n})", vocab[2])
                self.assertEqual(read(os.path.join(here, d + ".world")).splitlines()[0], "world small")
                self.assertIn(f"docs/proposals/goethe-2-examples/{d}/{f}.goethe --world "
                              f"docs/proposals/goethe-2-examples/{d}/{d}.world", readme)
                self.assertIn(f"`c48-example-{d}`", readme)
                self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c48-example-{d}")))

    def test_they_pass_as_written(self):
        for d, (f, _, states, edges) in EIGHT.items():
            with self.subTest(folder=d):
                c = Copy(self, (d + ".goethe", f + ".goethe", d + ".world"), os.path.join(EXAMPLES, d))
                code, out, _ = plain(c.dir, "check", f + ".goethe", "--world", d + ".world")
                self.assertEqual(code, 0, out)
                self.assertIn(f"  도달 가능한 상태 {states}개, 전이 {edges}개를 모두 확인했습니다\n", out)

    def test_the_laundry_split_is_explained(self):
        readme = read(os.path.join(EXAMPLES, "README.md"))
        self.assertIn('세탁기의 I2와 I3은 원고에서 "끝남과 취소의 합은 시작 이하" 한 문장 대신 둘로 나눠 적은 것이다.', readme)


if __name__ == "__main__":
    unittest.main()
