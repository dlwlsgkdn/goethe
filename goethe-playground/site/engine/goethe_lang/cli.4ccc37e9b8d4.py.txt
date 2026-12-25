# -*- coding: utf-8 -*-
"""명령줄과, 같은 인터프리터에서 부르는 입구(goethe-playground 설계 5.1절의 G1, G4, G7). prototype/goethe.py 가 내보낸다.

  main(argv=None)           명령줄. 사람용 출력, 종료 코드, Traceback 은 예전 CLI 그대로다. --json 을 주면 run() 의 결과를 찍는다
  run(argv, progress=None)  결과(result 의 꼴)를 돌려준다. 아무것도 찍지 않고, 어떤 예외도 밖으로 내지 않는다
  render(res)               결과를 CLI 가 표준 출력에 찍는 것과 같은 글로 돌려준다

명령마다 두 함수가 있다. run_X(args) 는 결과를 만들고 아무것도 찍지 않으며, print_X(res) 는 그 결과를 사람이 읽는 글로 찍는다.
검사기 오류(GoetheError)는 결과의 errors 에 들어가고, 사람용 출력에서는 '오류: …' 줄과 종료 코드 2가 된다.
run() 은 그 밖의 결과 둘을 더 만든다. 인자 오류는 bad-arguments(종료 코드 2), 검사기가 메시지를 달지 못한 예외는
internal-error(종료 코드 3)다. CLI 라면 앞의 것은 표준 오류의 usage, 뒤의 것은 Traceback 이고 표준 출력은 비어 있으므로
render() 는 둘에 빈 글을 돌려준다.
"""
import argparse
import contextlib
import io
import json
import os
import sys

from .check import print_check, run_check
from .diff import print_diff, run_diff
from .errors import MAX_DIGITS
from .evidence import print_audit, run_audit
from .expand import print_expand, run_expand
from .explore import MAX_STATES
from .formatter import print_fmt, run_fmt
from .impl import print_test, run_test
from .ledger import RUN_MAX
from .monitor import print_monitor, run_monitor
from .questions import print_questions, run_questions
from .registry import diag
from .result import add, finish, new, print_errors, print_warnings


COMMANDS = {"check": (run_check, print_check), "test": (run_test, print_test),
            "questions": (run_questions, print_questions), "diff": (run_diff, print_diff),
            "monitor": (run_monitor, print_monitor), "audit": (run_audit, print_audit),
            "expand": (run_expand, print_expand), "fmt": (run_fmt, print_fmt)}
PROG = "goethe.py"                              # usage 와 도움말의 프로그램 이름. 명령줄에서 부를 때와 같다
QUIET = {"bad-arguments", "internal-error"}     # CLI 의 표준 출력에는 아무것도 나오지 않는 결과


class UsageError(Exception):
    """run() 의 파서가 인자 오류에서 SystemExit 대신 낸다. text 는 argparse 가 표준 오류에 찍었을 글이다."""

    def __init__(self, message, text):
        super().__init__(message)
        self.message, self.text = message, text


class _AtMost(argparse.Action):
    """정수 인자의 위 한계(결정 245, C-48)와 아래 한계 0(결정 249, C-49). 벗어나면 그 명령의 파서가 인자 오류로
    멈춘다(run() 에서는 bad-arguments)."""

    def __init__(self, option_strings, dest, most=None, **kw):
        super().__init__(option_strings, dest, **kw)
        self.most = most

    def __call__(self, parser, namespace, value, option_string=None):
        if value > self.most:
            parser.error(f"argument {option_string}: {self.most} 보다 클 수 없습니다(받은 값 {value})")
        if value < 0:
            parser.error(f"argument {option_string}: 0 보다 작을 수 없습니다(받은 값 {value})")
        setattr(namespace, self.dest, value)


class _RunParser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message, self.format_usage() + f"{self.prog}: error: {message}\n")


def whole_arg(text):
    """정수 인자. 파일의 정수처럼 4300자리까지 받는다. Python 의 상한에 기대지 않아 그 상한이 없는 판과 환경에서도 같다. 더 긴
    수를 장부에 적으면 다음 명령이 그 장부를 읽지 못한다(C-63 의 독립 검토)."""
    n = int(text)
    if abs(n) >= 10 ** MAX_DIGITS:
        raise ValueError(text)
    return n


whole_arg.__name__ = "int"      # argparse 의 글(invalid int value)은 예전 그대로다


def arg_parser(parser_class=argparse.ArgumentParser):
    ap = parser_class(prog=PROG, description="Goethe 프로토타입 검사기")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "questions", "audit"):
        p = sub.add_parser(name)
        p.add_argument("feature")
        p.add_argument("--world")
    p = sub.add_parser("test")
    p.add_argument("feature")
    p.add_argument("--impl", required=True)
    p.add_argument("--world")
    # 위 한계는 기본값이다(결정 245, C-48). 음수는 받지 않고, 0 은 받되 결과 줄이 tested 로 치지 않는다고 적는다
    # (결정 249, C-49. 감사는 걸음 없는 test 로 무효)
    p.add_argument("--walks", type=whole_arg, default=RUN_MAX["walks"], action=_AtMost, most=RUN_MAX["walks"])
    # C-20 비교(발견 7): 30에서 60으로. 사건 40개 뒤의 버그에 닿게 한다
    p.add_argument("--length", type=whole_arg, default=RUN_MAX["length"], action=_AtMost, most=RUN_MAX["length"])
    p.add_argument("--seed", type=whole_arg, default=0)
    p = sub.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--world")
    p = sub.add_parser("monitor")
    p.add_argument("feature")
    p.add_argument("log")
    p.add_argument("--world")
    # 2단계의 마: 펼친 꼴을 보는 명령(결정 106의 4)과 식을 한 꼴로 쓰는 포매터
    for name in ("expand", "fmt"):
        p = sub.add_parser(name)
        p.add_argument("feature")
        p.add_argument("--world")
    for p in sub.choices.values():
        p.add_argument("--json", action="store_true",
                       help="결과를 사람이 읽는 글 대신 JSON 으로 찍습니다. 종료 코드는 같습니다")
    for name in ("check", "test", "questions", "diff"):
        sub.choices[name].add_argument(
            "--max-states", type=whole_arg, default=MAX_STATES,
            help="탐색할 상태의 상한. 여기에 걸리면 통과가 아니라 실패로 처리합니다")
    return ap


@contextlib.contextmanager
def any_digits():
    """이 안에서는 정수를 글로 바꿀 때 자릿수의 상한(Python 3.10.7 부터 4300)을 두지 않는다. 파일에 적는 수는 읽을 때 4300자리까지만
    받지만(errors.whole), 그 수로 셈한 값(한계를 넘은 값 따위)은 글에 적다가 ValueError 로 멈출 수 있다(C-63)."""
    if not hasattr(sys, "set_int_max_str_digits"):
        yield
        return
    old = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(0)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(old)


def execute(args, progress=None):
    """해석한 인자로 명령 하나를 돌려 결과를 돌려준다. 아무것도 찍지 않는다. progress 는 questions 만 쓴다."""
    fn = COMMANDS[args.cmd][0]
    if progress is not None and args.cmd == "questions":
        return fn(args, progress=progress)
    return fn(args)


def internal(command, e):
    """검사기가 메시지를 달지 못한 예외 e 의 결과(G4). 예외가 난 가장 안쪽 함수의 이름을 싣는다."""
    tb = e.__traceback__
    while tb is not None and tb.tb_next is not None:
        tb = tb.tb_next
    function = tb.tb_frame.f_code.co_name if tb is not None else None
    res = new(command)
    res["errors"].append(add(res, diag("internal-error", exception=type(e).__name__, function=function,
                                       detail=str(e)[:300])))
    return finish(res, 3)


def run(argv, progress=None):
    """argv(명령 이름부터)를 CLI 처럼 한 번 돌려 결과를 돌려준다. 아무것도 찍지 않는다.

    KeyboardInterrupt 말고는 어떤 예외도 밖으로 내지 않는다. 구현 파일이 부르는 sys.exit 와 progress 가 던진
    예외도 internal-error 가 된다. --help 의 결과는 도움말의 글(help)을 담는다.
    """
    argv = list(argv)
    out, err = io.StringIO(), io.StringIO()
    command = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            try:
                args = arg_parser(_RunParser).parse_args(argv)
            except UsageError as e:
                res = new(None)
                res["usage"] = e.text
                res["errors"].append(add(res, diag("bad-arguments", detail=e.message)))
                return finish(res, 2)
            except SystemExit as e:      # --help: argparse 가 도움말을 찍고 끝냈다
                res = new(None)
                res["help"] = out.getvalue()
                return finish(res, e.code if isinstance(e.code, int) else 0)
            command = args.cmd
            with any_digits():
                return execute(args, progress)
        except KeyboardInterrupt:
            raise
        except BaseException as e:   # noqa: BLE001  검사기 안에서 난 모든 예외를 여기서 멈춘다
            return internal(command, e)


def show(res, as_json=False):
    """결과를 찍는다. 사람용 출력은 명령이 도중에 멈췄으면 멈추기 전까지 찍고 '오류: …' 줄을 붙인다."""
    if "help" in res:
        print(res["help"], end="")
    elif as_json:
        # UTF-8 이 아닌 표준 출력에는 글자를 모두 JSON 의 이스케이프로 적는다(backslashreplace 의 \\xd7 은 JSON 이 아님)
        print(dumps(res, ascii=not (getattr(sys.stdout, "encoding", None) or "utf-8").lower().startswith("utf")))
    elif not any(d["code"] in QUIET for d in res["errors"]):
        print_warnings(res)
        COMMANDS[res["command"]][1](res)
        print_errors(res)


def render(res):
    """결과를 CLI 가 표준 출력에 찍는 것과 같은 글로 돌려준다. 인자 오류와 internal-error 는 빈 글이다. 짝 없는 대리 문자도 CLI 처럼
    \\ud800 의 꼴로 적어, 돌려준 글은 늘 UTF-8 로 옮길 수 있다(C-63)."""
    buf = io.StringIO()
    with any_digits(), contextlib.redirect_stdout(buf):
        show(res)
    return buf.getvalue().encode("utf-8", "backslashreplace").decode("utf-8")


def dumps(res, ascii=False):
    return json.dumps(res, ensure_ascii=ascii, indent=2)


def main(argv=None):
    """명령줄. argv 가 없으면 sys.argv[1:] 을 읽는다. 종료 코드를 돌려준다.

    사람용 출력은 예전과 같다. 인자 오류는 argparse 가 usage 를 찍고 SystemExit(2) 로 끝내고, 검사기 안의 예외는
    Traceback 으로 올라간다. --json 을 주면 run() 의 결과를 찍는다(인자 오류의 usage 는 전처럼 표준 오류로 간다).
    """
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--json" in argv:
        res = run(argv)
        if "usage" in res:
            sys.stderr.write(res["usage"])
        with any_digits():
            _show_to_pipe(res, as_json=True)
        return res["exit"]
    args = arg_parser().parse_args(argv)
    with any_digits():
        res = execute(args)
        _show_to_pipe(res)
    return res["exit"]


def _show_to_pipe(res, as_json=False):
    """결과를 표준 출력에 찍는다. 받는 쪽이 먼저 닫히면(questions … | head -1 따위) Traceback 대신 표준 오류에 한 줄을
    적고 나머지를 버린다. 결과는 다 만들었으므로 종료 코드는 그 결과의 것이다(평가 반복 8바퀴의 오류 9, C-49).
    표준 출력의 부호로 적을 수 없는 글자(로그나 구현이 준 짝 없는 대리 문자, UTF-8 이 아닌 파일 이름)는 \\ud800 처럼 이스케이프로
    적는다(평가 반복 17바퀴의 오류 1, C-63. 예전에는 UnicodeEncodeError). JSON 에서도 같은 글자의 이스케이프다."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        show(res, as_json=as_json)
        sys.stdout.flush()
    except BrokenPipeError:
        _to_devnull(sys.stdout)     # 끝날 때 남은 출력을 비우다 다시 나는 BrokenPipeError 를 막는다
        try:    # 표준 오류도 같은 관을 받던 것이면(2>&1 | head) 이 한 줄도 닫힌 관에 걸린다. 그때는 버린다
            sys.stderr.write(f"{PROG}: 출력을 받는 쪽이 먼저 닫혀 나머지 출력을 찍지 않았습니다\n")
            sys.stderr.flush()
        except (OSError, ValueError):
            _to_devnull(sys.stderr)


def _to_devnull(stream):
    """stream 의 파일 서술자를 /dev/null 로 돌린다. 버퍼에 남은 것은 끝날 때 거기로 비워진다."""
    try:
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, stream.fileno())
        os.close(null)
    except (OSError, ValueError, AttributeError):
        pass
