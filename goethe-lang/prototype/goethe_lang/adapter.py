# -*- coding: utf-8 -*-
"""어댑터 프로토콜 jsonl 2(C-18. design.md §11, 결정 12, 105): Python 이 아닌 구현과 기록 형식 2판의 줄을 주고받는다.

명령 test 의 --impl 이 Python 이 불러올 확장자(.py, .pyc, 확장 모듈. is_adapter)로 끝나지 않는 파일이면 그 파일이 어댑터
프로그램이다. 검사기는 그 파일을 인자 없이 직접 실행하고(실행 권한과 첫 줄의 #!), 새 임시 폴더를 작업 폴더로 준다. 표준 입력으로 요청을 보내고 표준 출력으로 답을
받으며, 어댑터의 표준 오류는 검사기의 표준 오류로 그대로 나간다. 줄마다 UTF-8 의 JSON 객체 하나이고, 요청 하나에 답
한 줄이다. 꼴은 docs/adapter-protocol.md 에 있다.

  요청                                                  답
  {"v": 2, "op": "reset", "world": 범위}                {"v": 2, "op": "reset"}
  {"v": 2, "op": "handle", "record": 받은 사건의 줄}    {"v": 2, "op": "handle", "records": [내보낸 사건의 줄, …]}
  {"v": 2, "op": "observe"}                             {"v": 2, "op": "observe", "state": 관찰}

사건의 줄은 기록 형식 2판의 줄 그대로다(제안 문서 5절, 결정 125, 136, 191, 193, 208). reset 뒤 첫 받은 줄의 seq 는 0 이고,
내보낸 줄의 seq 는 받은 줄의 seq 에 1, 2, … 를 더한 수, t 는 받은 줄의 t 와 같다. 그래서 reset 부터 다음 reset 까지
주고받은 줄을 차례로 놓으면 monitor 가 읽는 2판의 로그 하나가 된다. 시험에는 시계가 없어 검사기는 t 를 늘 0 으로 보낸다
(타이머는 받는 사건이다, design.md §11).

AdapterProcess 는 implhost 의 프로세스(impl.ImplProcess)와 같은 접점(post, receive, request, close)으로 구현 대조의 내부
묶음(world, cases, walks)을 받아, 어댑터와 걸음마다 주고받은 결과를 같은 꼴의 답으로 돌려준다. 그래서 전수 대조와 무작위
실행, 프로세스가 끝났을 때 하나씩 다시 넣어 시나리오를 찾는 일(impl.Runner)을 그대로 쓴다. 내보낸 사건의 줄은 로그
감시(monitor.Reader)처럼 읽어 진술의 사건 꼴로 바꾸고, 프로토콜을 어긴 답은 그 걸음의 불일치(답의 fail 에 protocol)다.
"""
import atexit
import importlib.machinery
import json
import os
import queue
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

from .errors import GoetheError, Twice, once, whole
from .fmt import json_text
from .monitor import Reader, integer, read_v2
from .registry import part
from .syntax import rel

PROTOCOL = "jsonl 2"     # 프로토콜의 이름. 줄마다 싣는 v 는 기록 형식의 판 번호 2 다
OPS = {"reset": (), "handle": ("records",), "observe": ("state",)}   # 답이 v, op 말고 가지는 키
SHOWN = 120              # 프로토콜을 어긴 답의 줄을 글에 적는 길이
GRACE = 1                # 초. 대조를 마치고 표준 입력을 닫은 뒤 어댑터가 끝나기를 기다리는 시간. 검사기가 끝날 때
                         # (exit_live) 띄우는 중인 스레드가 그 통로를 LIVE 에 넣기를 기다리는 시간도 된다
GROUPS = hasattr(os, "killpg")   # 어댑터를 새 프로세스 그룹으로 띄워 그 자식들까지 함께 끝낸다(POSIX)
WATCH = 0.05             # 초. 답을 기다리며 어댑터가 끝났는지 보는 틈(POSIX. 표준 출력을 select 로 읽음)
SURROGATE = re.compile(r"\\u[dD][89a-fA-F]")   # JSON 글의 서로게이트 탈출(짝이 없으면 UTF-8 로 적을 수 없음)
LIVE = set()             # 아직 치우지 않은 통로들. 검사기가 정리 없이 끝날 때 그 어댑터들을 끝낸다(end_live)
GUARD = {"exit": False, "signals": False}
SPAWN = {"busy": {}, "held": [], "ints": [], "int": None, "stop": 0, "ending": False, "exiting": False,
         "pid": os.getpid()}
# busy: 어댑터를 띄우는 중인 스레드(threading.get_ident)마다 그 표지를 쥔 틀(맨 바깥에서 띄우는 Channel.__init__). 비어
# 있지 않으면 SIGTERM, SIGHUP 을 미룬다. held: 미룬 SIGTERM, SIGHUP. ints: 주 스레드가 미룬 Ctrl-C 와 그때 미루던 틀의
# 쌍. int: 주 스레드에서 Ctrl-C 를 미루는 틀(어댑터를 띄우는 Channel.__init__ 이나 치우는 Channel.close. 아니면 None).
# stop: 검사기를 끝내는 신호(SIGTERM, SIGHUP)를 받았다(그 번호. 새로 띄우지 않음). ending: 끝내기로 한 on_signal 이 받은
# 틀(아니면 False. 그 틀은 None 일 수 있음). exiting: 검사기가 끝나는 중이다(atexit. 다른 스레드는 새로 띄우지 않음).
# pid: 이 상태를 비운 프로세스(fork 한 자식의 forget 은 이 번호가 다를 때만 물려받은 상태를 비우고 적음)


def end_live():
    """아직 치우지 않은 어댑터들을 그 자식들과 함께 끝내고 그 작업 폴더를 지운다. 어댑터는 새 세션이라 검사기의 프로세스
    그룹에 온 신호(터미널의 Ctrl-C, timeout 따위)를 받지 못한다. 그래서 검사기가 잡히지 않은 예외(KeyboardInterrupt
    따위)로 끝날 때(atexit)와 SIGTERM, SIGHUP 을 받았을 때 여기서 끝낸다."""
    for ch in list(LIVE):
        ch.kill()
        remove(ch.work)     # 지운 뒤에 뺀다. 지우는 동안 또 신호가 와도 그 처리가 마저 지운다
        LIVE.discard(ch)


def remove(path):
    """작업 폴더를 지운다. 지우지 못한 것(OSError)은 넘기고, 다른 예외(부른 프로그램이 둔 처리기의 것)는 다시 내어 그
    통로가 LIVE 에 남아 다시 치우게 한다(Python 3.9 의 rmtree 는 ignore_errors 로 그런 예외도 삼켜 폴더를 남김). 처리기의
    예외가 OSError(TimeoutError 따위)면 지우기의 실패와 가르지 못해 삼킨다. 그래서 다 지우지 못했으면 한 번 더 지운다."""
    for _ in (1, 2):
        shutil.rmtree(path, **KEEP)
        if not os.path.lexists(path):
            return


def skip(func, path, exc):
    """rmtree 의 오류 처리. OSError 만 넘기고 다른 예외는 다시 낸다(exc 는 3.12 부터 예외, 그 전에는 sys.exc_info())."""
    exc = exc[1] if isinstance(exc, tuple) else exc
    if not isinstance(exc, OSError):
        raise exc


KEEP = {"onexc" if sys.version_info >= (3, 12) else "onerror": skip}   # 3.12 부터 onerror 는 낡음(onexc)


PID = [os.getpid()]     # on_signal 이 신호를 보내는 프로세스. 보내기 전에 함수를 부르지 않게 적어 둔다(on_signal 과 forget 이 고침)
OWN = [os.getpid()]     # 표(LIVE, SPAWN)의 주인인 프로세스. fork 한 자식은 forget 을 마친 뒤에 제 번호를 적는다
GONE = set()            # fork 한 자식이 물려받아 표준 입출력을 아직 돌리지 않은 통로(forget 이 끊겨도 다음 것이 마저 돌림)


def forget():
    """fork 로 갈라진 자식에서 부른다(os.register_at_fork 의 after_in_child. 그 전에 받은 SIGTERM, SIGHUP 에는 on_signal 이,
    끝날 때는 exit_live 가, 어댑터를 띄울 때는 Channel.__init__ 이 먼저 부름). 자식은 부모의 어댑터와 띄우기를 물려받지
    않는다. 그래서 자식이 끝나거나 SIGTERM 을 받아도 부모의 어댑터를 끝내거나 그 작업 폴더를 지우지 않고 부모에게 신호를
    보내지 않으며, 자식에 없는 스레드가 띄우던 표지가 자식의 신호를 미루지 않는다(Ctrl-C 를 미루던 hold_int 는 미루는 틀이
    없어 기본 처리처럼 굴고 다음 띄우기가 돌려놓음). 자식이 물려받은 어댑터의 표준 입출력은 /dev/null 로 돌린다(쥐고 있으면
    부모가 표준 입력을 닫거나 검사기가 끝나도 자식이 끝날 때까지 어댑터가 알지 못함). 닫지 않고 돌려, 자식에 남은 쓰기의
    버퍼는 어댑터에 가지 않고 그 번호를 나중에 닫아도 다른 파일을 닫지 않는다. 마친 뒤에 OWN 을 적는다. 그 전에
    끊기면(Ctrl-C 따위) 다음에 부르는 것이 처음부터 다시 한다(돌릴 통로는 GONE 에 남음). 마쳤으면 아무것도 하지 않는다.
    옮기는 통로는 다른 프로세스가 띄운 것뿐이고(home), 띄우기의 상태는 SPAWN 의 pid 가 이 프로세스가 아닐 때만 비운다.
    그래서 이것을 끊은 신호 처리기나 다른 스레드가 띄운 자식의 통로는 겹쳐 부른 forget 이 마친 뒤 이것이 이어 돌아도 그대로다.
    다만 Python 3.9 는 번호를 견준 뒤 비우기 전의 몇 opcode 에서도 스레드가 바뀌어(3.10, 3.11 은 그 사이의 할당에서 gc 가
    마무리 함수를 부를 때만), 그사이 다른 스레드가 forget 을 마치고 띄우기 시작했으면 그 표지와 미룬 SIGTERM, SIGHUP 을
    비운다(forget 을 마치지 못한 자식에서 두 스레드가 함께 부를 때). 자식이 처음 띄울 때 exit_live 를 다시 건다
    (multiprocessing 의 fork 방식은 3.13부터 자식의 atexit 을 비우고 끝에 돌림)."""
    pid = os.getpid()
    if OWN[0] == pid:
        return
    PID[0] = pid
    if SPAWN["pid"] != pid:     # 비우고 번호를 적는 것은 한 번의 호출이다(견주기 전에 멈췄다 이어 돌면 비우지 않음. 위의 설명)
        SPAWN.update(busy={}, held=[], ints=[], int=None, stop=0, ending=False, exiting=False, pid=pid)
    GONE.update([ch for ch in list(LIVE) if ch.home != pid])
    LIVE.difference_update(GONE)
    GUARD["exit"] = False       # 자식이 처음 띄울 때 exit_live 를 다시 건다(multiprocessing 은 3.13부터 자식의 atexit 을 비움)
    try:
        null = os.open(os.devnull, os.O_RDWR)
    except OSError:
        null = None
    if null is not None:
        try:
            for ch in list(GONE):
                for f in (ch.p.stdin, ch.p.stdout):
                    try:
                        if f is not None and not f.closed:
                            os.dup2(null, f.fileno(), inheritable=False)
                    except (OSError, ValueError):
                        pass
        finally:
            os.close(null)
    GONE.clear()
    OWN[0] = pid


# 자식 쪽에만 건다. 부모 쪽에 건 Python 함수는 fork 하는 동안 온 신호를 그 안에서 처리해, CPython 이 그 예외(Ctrl-C 의
# KeyboardInterrupt, 부른 프로그램의 처리기가 낸 것)를 찍고 버린다. 그래서 os.fork 를 부른 쪽이 그 예외를 받지 못한다
if hasattr(os, "register_at_fork"):
    for _ in (1, 2):    # 두 번 건다. 앞의 것이 Ctrl-C 에 끊겨도(CPython 은 그 예외를 찍고 다음 것을 부름) 뒤의 것이 마저 한다
        os.register_at_fork(after_in_child=forget)


def exit_live():
    """검사기가 끝날 때(atexit)의 end_live. 이때 남은 다른 스레드는 데몬뿐이다. exiting 을 세워 그 스레드들이 새로 띄우지
    않게 하고, 띄우는 중인 스레드가 있으면 그 통로를 LIVE 에 넣기를 GRACE 초까지 기다린다. 주 스레드는 그 뒤에도 띄운다
    (이보다 먼저 건 atexit 의 처리기가 띄우고 치울 수 있음. 치우지 않은 통로는 남는다). 남은 것이 있으면 치우는 동안 온
    Ctrl-C 는 받지 않는다(치우기를 끊지 않게. on_signal 과 같음). 주 스레드에서 Ctrl-C 가 기본 처리(또는 hold_int)일 때만
    그렇게 한다. 그 전에 온 Ctrl-C 가 끊었으면 한 번 더 치운다. fork 한 자식이 forget 을 마치지 못한 채(둘 다 끊김) 끝나면
    먼저 forget 을 마저 한다(부모의 어댑터를 끝내지 않음). os.fork 한 자식이 어댑터를 띄웠으면 물려받은 것과 자식이 다시 건
    것이 모두 돈다(띄운 갈래의 세대마다 하나씩 더 걸림. 뒤에 도는 것도 GRACE 초까지 기다리고, 앞의 것이 놓친 통로를 치움)."""
    for last in (False, True):
        try:
            if OWN[0] != os.getpid():
                forget()
            SPAWN["exiting"] = True
            SPAWN["busy"].pop(threading.get_ident(), None)  # 주 스레드가 띄우다 그친 표지(atexit 에는 띄우는 틀이 없음)
            if LIVE or SPAWN["busy"]:
                ignore_ctrl_c()
            until = time.monotonic() + GRACE
            while SPAWN["busy"] and time.monotonic() < until:
                time.sleep(0.01)
            end_live()
            return
        except BaseException:
            if last:
                raise


def ignore_ctrl_c():
    """주 스레드에서 Ctrl-C 가 기본 처리(또는 hold_int)면 받지 않게 한다. 부른 프로그램이 둔 처리기는 건드리지 않는다."""
    if threading.current_thread() is threading.main_thread():
        try:
            if signal.getsignal(signal.SIGINT) in (signal.default_int_handler, hold_int):
                signal.signal(signal.SIGINT, signal.SIG_IGN)
        except (ValueError, OSError):
            pass


def on_signal(signum, frame):
    """검사기를 끝내는 신호. 어댑터들을 끝내고, 기본 처리로 돌려 같은 신호로 끝난다(종료 상태는 그대로). 어댑터를 띄우는
    중이면(프로세스를 만들고 LIVE 에 넣기 전) 띄운 뒤로 미룬다. 그래야 그 어댑터도 끝낸다. 먼저 stop 을 세워 다른
    스레드가 새로 띄우지 않게 한다(띄우려는 통로는 표에 적은 뒤 stop 을 본다. 그래서 이 처리가 표를 보고 end_live 를
    하는 동안 아무도 새로 띄우지 않는다). 끝내기로 하면 Ctrl-C 를 받지 않고(KeyboardInterrupt 가 정리를 끊지 않게)
    곧바로 치운다. 그 뒤로는 무엇이 끊어도 끝낸다(finally). 부른 프로그램이 둔 다른 처리기의 예외가 치우기를 끊으면 두
    번까지 다시 치우고, 그 신호로 끝내지 못하면 그 신호의 종료 코드로 끝낸다. 끝내기로 하기 전에 Ctrl-C 따위가 끊으면 그
    신호를 다시 보내 곧 다시 처리한다(stop 만 남아 다른 스레드가 띄우지 못하고 기다리지 않게). 신호는 이 프로세스에
    보낸다(스레드에 보내면 주 스레드가 그 신호를 막아 둔 동안 처리되지 않음). 보내기 전에 다른 함수를 부르지 않고(번호는
    PID 에 적어 둠. 그 자리에서 둘째 Ctrl-C 가 끊으면 신호를 잃음), 보낸 신호는 그 뒤의 KeyboardInterrupt 에도 남아 곧
    처리된다. 끝내기로 한 것은 이 처리가 받은 틀(frame)로 적는다. 이 처리 안에서 겹쳐
    받은 신호의 틀은 이 처리의 틀이나 그 안쪽이라 다르다. 끝내기로 한 뒤 finally 의 첫머리(견줌, 다시 치우기의 머리)에서는
    함수를 부르지 않는다(Python 3.13 은 함수를 부른 자리에서 신호를 처리함). fork 한 자식이 forget 을 마치기 전에 받았으면
    (먼저 건 fork 의 처리가 도는 동안 따위) 먼저 이 프로세스의 번호를 적고 forget 을 마저 한다. 그래서 부모의 어댑터와 작업
    폴더를 건드리지 않고, 끊겨도 다시 보내는 신호는 자식에 간다(번호를 알아보는 자리에서 끊긴 때만 빼고)."""
    try:        # 맨 앞의 try(Python 3.9 는 그 앞에서 신호를 처리하지 않음)
        PID[0] = os.getpid()
        if OWN[0] != PID[0]:
            forget()
        SPAWN["stop"] = signum
        drop_stale(frame)
        if SPAWN["busy"]:
            SPAWN["held"].append(signum)
            return
        try:
            signal.signal(signal.SIGINT, signal.SIG_IGN)    # 이 뒤로는 Ctrl-C 가 끊지 않는다
        except (ValueError, OSError):
            pass
        SPAWN["ending"] = frame     # 끝내기로 했다
        end_live()
        signal.signal(signum, signal.SIG_DFL)
        os.kill(PID[0], signum)
    except BaseException:
        if SPAWN["ending"] is not frame:    # 끝내기로 하기 전에 끊겼다
            os.kill(PID[0], signum)
            raise
    finally:
        if SPAWN["ending"] is frame:
            try:
                try:        # 부른 프로그램이 둔 처리기(SIGALRM 따위)의 예외가 끊었으면 두 번까지 다시 치운다
                    end_live()
                except BaseException:
                    try:
                        end_live()
                    except BaseException:
                        pass
                signal.signal(signum, signal.SIG_DFL)
                os.kill(PID[0], signum)
            finally:
                os._exit(128 + signum)      # 그 신호로 끝나지 않았으면(받지 않는 곳, 끊김) 그 신호의 종료 코드로 끝낸다


def on_stack(frame, target):
    """target 이 frame 이거나 그 위의 틀인가."""
    while frame is not None:
        if frame is target:
            return True
        frame = frame.f_back
    return False


def mark(frame):
    """frame(띄우는 Channel.__init__)이 이 스레드에서 어댑터를 띄우는 중이라고 표에 적는다. 이 스레드의 바깥 띄우기가
    표지를 쥐고 있으면(그 틀이 스택에 있음. 신호 처리기 안에서 띄움) 그대로 둔다. 미룬 신호는 그쪽이 거둔다."""
    ident = threading.get_ident()
    owner = SPAWN["busy"].get(ident)
    if owner is None or not on_stack(frame, owner):
        SPAWN["busy"][ident] = frame


def unmark(frame):
    """frame 이 쥔 표지를 뺀다(바깥 띄우기가 쥐었으면 그대로 둔다)."""
    ident = threading.get_ident()
    if SPAWN["busy"].get(ident) is frame:
        SPAWN["busy"].pop(ident, None)


def drop_stale(frame):
    """이 스레드의 표지를 쥔 틀이 스택에 없으면(띄우다 부른 프로그램이 둔 처리기의 예외로 그침) 그 표지를 뺀다."""
    ident = threading.get_ident()
    owner = SPAWN["busy"].get(ident)
    if owner is not None and not on_stack(frame, owner):
        SPAWN["busy"].pop(ident, None)


def must_wait(frame):
    """frame(띄우는 Channel.__init__)이 띄우지 않고 검사기가 끝나기를 기다릴 때인가. SIGTERM, SIGHUP 으로 끝나는 중이면
    (stop) 기다린다. 다만 주 스레드에서 바깥 띄우기가 표지를 쥐고 있으면(신호 처리기 안에서 띄움) 그대로 띄운다. 바깥이
    미룬 신호를 거두어 끝낸다. 검사기가 끝날 때(exiting)는 다른 스레드만 기다린다(주 스레드는 먼저 건 atexit 의 처리기가
    띄울 수 있음)."""
    if threading.current_thread() is not threading.main_thread():
        return bool(SPAWN["stop"] or SPAWN["exiting"])
    return bool(SPAWN["stop"]) and SPAWN["busy"].get(threading.get_ident()) is frame


def take_held(into):
    """띄우는 중인 통로가 없으면 미룬 SIGTERM, SIGHUP 을 into 로 옮긴다(있으면 마지막으로 마치는 통로가 거둔다). into 를 돌려준다.
    통로는 표에서 자기를 뺀 뒤에 이것을 부르므로, 마지막으로 빼는 통로는 표가 빈 것을 본다. 옮긴 뒤에 표에서 뺀다(그사이
    부른 프로그램의 처리기가 끊어도 잃지 않음. 두 번 거두어 두 번 보내도 한 번 끝난다)."""
    if not SPAWN["busy"]:
        n = len(SPAWN["held"])
        into.extend(SPAWN["held"][:n])
        del SPAWN["held"][:n]
    return into


def take_ints(into, owner):
    """주 스레드에서 owner(Ctrl-C 를 미루는 틀)가 미룬 Ctrl-C 를 into 로 옮긴다. into 를 돌려준다. 다른 틀(바깥이나
    안쪽의 띄우기, 치우기)이 미룬 것은 그 틀이 거둔다."""
    for held in list(SPAWN["ints"]):
        if held[0] is owner:
            SPAWN["ints"].remove(held)
            into.append(held[1])
    return into


def prune_ints(frame):
    """미룬 Ctrl-C 가운데 미룬 틀이 스택에 없는 것(그 틀이 거두기 전에 끊김)을 버린다."""
    SPAWN["ints"][:] = [held for held in SPAWN["ints"] if on_stack(frame, held[0])]


def hold_int(signum, frame):
    """어댑터를 띄우거나 치우는 동안(주 스레드)의 Ctrl-C. 그 일을 마친 뒤로 미룬다(Channel 이 그 통로를 치우고
    KeyboardInterrupt 를 낸다). 미룬 Ctrl-C 에는 미루는 틀을 함께 적는다. 그 밖에는 기본 처리(KeyboardInterrupt)와 같다.
    미루던 일이 다른 처리기의 예외로 끊겨 미루기만 남았으면(띄우거나 치우는 틀이 없음) 미루기를 그친다."""
    owner = SPAWN["int"]
    if owner is not None and on_stack(frame, owner):
        SPAWN["ints"].append((owner, signum))
        return
    SPAWN["int"] = None
    raise KeyboardInterrupt


def guard():
    """처음 어댑터를 띄울 때 end_live 를 건다(atexit 에는 exit_live 로). 신호의 처리기는 주 스레드에서, 기본 처리인
    신호에만 둔다(이 모듈을 부른 프로그램이 둔 처리기는 건드리지 않는다. signal 모듈 밖에서 둔 것은 caught). PID 이름 공간의 첫 프로세스(PID 1. 컨테이너
    따위)에는 두지 않는다. 그 프로세스에는 기본 처리의 신호가 닿지 않아 예전처럼 대조를 마치고, 그 프로세스가 끝나면
    커널이 이름 공간의 프로세스를 모두 끝낸다."""
    if not GROUPS:
        return
    if not GUARD["exit"]:
        GUARD["exit"] = True
        atexit.register(exit_live)
    if not GUARD["signals"] and threading.current_thread() is threading.main_thread() and os.getpid() != 1:
        for name in ("SIGTERM", "SIGHUP"):
            sig = getattr(signal, name, None)
            if sig is not None and signal.getsignal(sig) == signal.SIG_DFL and not caught(sig):
                signal.signal(sig, on_signal)
        GUARD["signals"] = True     # 다 둔 뒤에 세운다(두는 동안 신호 처리기 안에서 띄우는 것도 처리기를 둠)


def caught(sig):
    """signal 모듈 밖에서 sig 에 처리기를 두거나 무시하게 했는가(faulthandler.register, 내장한 호스트, 확장 모듈 따위).
    signal.getsignal 은 그것을 기본 처리로 본다. Linux 의 /proc 으로만 알아본다(그 밖의 곳에서는 거짓). 바이트로 읽는다
    (첫 줄의 프로세스 이름은 아무 바이트나 될 수 있음. #! 로 바로 실행한 한글 이름의 스크립트, prctl 따위)."""
    try:
        with open("/proc/self/status", "rb") as fh:
            for line in fh:
                if line.startswith((b"SigCgt:", b"SigIgn:")) and int(line.split()[1], 16) >> (sig - 1) & 1:
                    return True
    except (OSError, ValueError, IndexError):
        pass
    return False


def is_adapter(path):
    """--impl 의 파일이 어댑터 프로그램인가. Python 이 불러올 수 있는 확장자(.py, .pyc, 확장 모듈.
    importlib.machinery.all_suffixes())로 끝나는 파일은 예전처럼 Python 클래스(guide-ai.md §7)다."""
    return not path.endswith(tuple(importlib.machinery.all_suffixes()))


class HostDied(Exception):
    """구현의 프로세스가 답하지 않고 끝났다. code 는 그 종료 코드(알 수 없으면 None)다. at_reset 은 어댑터가 시나리오의
    첫 사건을 넣기 전의 reset 에서 끝났는지다(Python 클래스의 프로세스는 늘 거짓). done 은 끝난 시나리오에서 이미 받은 걸음마다의
    답이고, 그 시나리오를 시작하지 못했거나(reset, Service 를 만드는 중) 답을 걸음마다 받지 않았으면 None 이다. out 은 그동안 찍은 글이다
    (impl.Runner.alone, C-64)."""

    def __init__(self, code, at_reset=False, done=None, out=""):
        super().__init__(code)
        self.code, self.at_reset, self.done, self.out = code, at_reset, done, out


class Broken(Exception):
    """어댑터가 프로토콜을 어겼다. 인자는 그 까닭의 글(레지스트리 test-mismatch 의 proto- 조각)이다."""


def world_of(vocab, wd):
    """reset 에 싣는 범위: {엔티티: {인스턴스: {필드: 값}}}. 값은 범위 파일에 적힌 그대로이고(수는 정수, 그 밖은 이름),
    목록 필드는 항목의 필드를 이름으로 가진 사전의 목록이다(결정 208과 같은 꼴). wd 는 impl.world_dict 의 꼴이다."""
    out = {}
    for kind, recs in wd["entities"].items():
        ent = vocab.entities[kind]
        lst = ent.list_field()
        names = [nm for nm, _ in vocab.entities[ent.spec(lst)[1]].fields] if lst else []
        out[kind] = {i: {k: ([dict(zip(names, x)) for x in v] if k == lst else v) for k, v in rec.items()}
                     for i, rec in recs.items()}
    return out


def in_record(model, step, seq):
    """받은 사건 하나(내부의 걸음 [사건, 인스턴스] 이나 [사건, 인스턴스, {이름: 값}])의 2판의 줄. args 에는 대상 인자와
    사건이 선언한 값을 모두 싣는다(monitor 의 Reader.received 가 읽는 꼴). 걸음에 없는 값(표가 읽지 않아 탐색의
    시나리오에 없는 값)은 그 값의 모임의 첫 값이다(impl.full 과 같음)."""
    evn, inst = step[0], step[1]
    have = step[2] if len(step) > 2 else {}
    d = model.vocab.events[evn]
    args = {d["params"][0]: inst}
    for x in d["values"]:
        if x["name"] in have:
            args[x["name"]] = have[x["name"]]
        else:
            dom = model.domain(x["type"])
            if dom:
                args[x["name"]] = dom[0]
    return {"v": 2, "seq": seq, "t": 0, "dir": "in", "event": evn, "args": args}


def no_constant(name):
    raise ValueError(name)      # JSON 에 없는 NaN, Infinity 는 받지 않는다


def shown_line(raw):
    text = raw.decode("utf-8", "replace").rstrip("\n")
    return json.dumps(text[:SHOWN] + ("…" if len(text) > SHOWN else ""), ensure_ascii=False)


def parse_reply(raw, op):
    """답의 줄 하나(바이트) → 사전. 꼴이 틀리면 Broken. 너무 깊이 겹친 JSON(RecursionError)과 짝이 없는 서로게이트를
    탈출로 적은 글(UTF-8 로 적을 수 없어 글로 옮기지 못함)도 JSON 객체 한 줄이 아닌 것으로 본다. 한 사전에 같은 이름을 두 번 적은
    답도 어긴 것이다(결정 460, C-93. 예전에는 마지막 값만 읽어, 앞에 적은 틀린 상태를 모른 채 tested 를 남겼다)."""
    try:
        text = raw.decode("utf-8")
        reply = json.loads(text, parse_constant=no_constant, parse_int=whole, object_pairs_hook=once)
        if "\\" in text and SURROGATE.search(text):
            json.dumps(reply, ensure_ascii=False).encode("utf-8")
    except Twice as e:
        raise Broken(part("test-mismatch", "proto-twice", op=op, name=e.name)) from None
    except (ValueError, RecursionError, GoetheError):     # UnicodeDecodeError 와 UnicodeEncodeError 도 ValueError 다
        reply = None
    if not isinstance(reply, dict):
        raise Broken(part("test-mismatch", "proto-line", op=op, line=shown_line(raw)))
    want = ("v", "op") + OPS[op]
    if set(reply) != set(want):
        raise Broken(part("test-mismatch", "proto-keys", op=op, keys=", ".join(want),
                          got=", ".join(reply) or "없음"))
    if not integer(reply["v"]) or reply["v"] != 2:
        raise Broken(part("test-mismatch", "proto-v", op=op, value=json_text(reply["v"])))
    if reply["op"] != op:
        raise Broken(part("test-mismatch", "proto-op", op=op, value=json_text(reply["op"])))
    return reply


def out_records(reader, records, sent):
    """handle 의 답의 records → 진술의 사건 꼴(monitor.Reader.sent 의 첫 후보)의 목록. sent 는 검사기가 보낸 받은 줄이다.
    내보낸 줄은 2판의 줄이고(read_v2), dir 은 out, seq 는 받은 줄의 seq 에 1, 2, … 를 더한 수, t 는 받은 줄의 t 와 같으며,
    args 는 2판의 로그처럼 사건의 선언에 맞는다(Reader.sent). 아니면 Broken."""
    if not isinstance(records, list):
        raise Broken(part("test-mismatch", "proto-records"))
    got = []
    for k, r in enumerate(records, 1):
        try:
            if not isinstance(r, dict):
                raise Broken(part("test-mismatch", "proto-object"))
            if "v" not in r:
                raise Broken(part("log-syntax", "missing", key="v"))
            read_v2(r, k, None)
            if r["dir"] != "out":
                raise Broken(part("test-mismatch", "proto-dir"))
            if r["seq"] != sent["seq"] + k:
                raise Broken(part("test-mismatch", "proto-seq", want=sent["seq"] + k, got=r["seq"]))
            if r["t"] != sent["t"]:
                raise Broken(part("test-mismatch", "proto-t", want=sent["t"], got=r["t"]))
            got.append(reader.sent(r, k)[0])
        except GoetheError as e:        # read_v2 와 Reader.sent 의 log-syntax: 그 까닭의 글을 쓴다
            raise Broken(part("test-mismatch", "proto-record", k=k, reason=e.diagnostics[0].params["reason"]))
        except Broken as e:
            raise Broken(part("test-mismatch", "proto-record", k=k, reason=e.args[0]))
    return got


def pending(fd):
    """파이프에 쓰였고 아직 읽지 않은 바이트 수(FIONREAD). 알 수 없으면 None."""
    try:
        import array
        import fcntl
        import termios
        n = array.array("i", [0])
        fcntl.ioctl(fd, termios.FIONREAD, n, True)
        return n[0]
    except (ImportError, OSError, AttributeError):
        return None


def hold_ctrl_c():
    """주 스레드에서 Ctrl-C 가 기본 처리(KeyboardInterrupt)면 띄우거나 치우는 동안 hold_int 로 바꾸고 예전 처리기를
    돌려준다. 아니면(다른 스레드, 바깥의 띄우기나 치우기가 미루는 중, 부른 프로그램이 둔 처리기, 무시) None. 돌려받은
    처리기는 let_ctrl_c 로 돌려놓는다. 미루는 틀은 부른 틀(Channel.__init__ 이나 Channel.close)이다. 앞서 미루다 끊긴
    것(hold_int 가 남고 미루던 틀이 스택에 없음)은 이번에 기본 처리로 돌려놓는다. 미루던 틀이 스택에 없는 미룬 Ctrl-C 는
    버린다(스택에 있는 틀의 것은 그 틀이 거둔다)."""
    if not GROUPS or threading.current_thread() is not threading.main_thread():
        return None
    try:
        me = sys._getframe(1)
        now = signal.getsignal(signal.SIGINT)
        if now is hold_int:
            owner = SPAWN["int"]
            if owner is not None and on_stack(me, owner):    # 바깥 틀이 미루는 중이다. 그쪽이 그친다
                return None
            prune_ints(me)
            SPAWN["int"] = me       # 앞서 돌려놓지 못하고 남은 것. 이번에 기본 처리로 돌려놓는다
            return signal.default_int_handler
        if now is not signal.default_int_handler:
            return None
        prune_ints(me)
        SPAWN["int"] = me       # 바꾸기 전에 세운다. 바꾼 바로 뒤의 Ctrl-C 도 미룬다
        try:
            held = signal.signal(signal.SIGINT, hold_int)
        except BaseException:
            SPAWN["int"] = None
            raise
        SPAWN["int"] = me       # 바꾸기 전에 신호 처리기가 띄우고 치우며 미루기를 그쳤을 수 있다
        return held
    except (ValueError, OSError, AttributeError):
        return None


def let_ctrl_c(held_int):
    """hold_ctrl_c 가 돌려준 처리기로 돌려놓고 미루기를 그친다(None 이면 아무것도 하지 않음)."""
    if held_int is not None:
        try:
            signal.signal(signal.SIGINT, held_int)
        finally:
            SPAWN["int"] = None


class Channel:
    """어댑터 프로그램 하나와 주고받는 통로. 요청을 쓰고 답의 줄을 읽기만 한다(시간 제한은 부르는 쪽이 진다).
    어댑터는 새 프로세스 그룹으로 띄운다. 그래서 exec 하지 않는 껍데기(sh, npx 따위) 아래의 프로그램까지 close 가 함께
    끝내고, 그 프로그램이 쥔 표준 출력 때문에 검사기가 기다리지 않는다. 그룹을 떠난 자손(setsid 따위)은 끝내지 못하지만,
    그 자손이 표준 입출력을 쥐고 있어도 close 는 기다리지 않는다(읽거나 쓰던 스레드에 그 통로를 맡김)."""

    def __init__(self, path, argv=None, prefix="goethe-adapter-"):
        """argv 를 주면 path 대신 그 명령을 띄운다. Python 클래스의 구현을 돌리는 별도 프로세스(impl.ImplProcess)도 이 통로로
        띄워, 시간 제한에 걸리면 그 프로세스가 띄운 자식들까지 함께 끝낸다(PR #185 가 넘긴 결함, C-50). prefix 는 작업 폴더의
        이름 머리다."""
        self.home = os.getpid()     # 띄운 프로세스. fork 한 자식의 forget 은 다른 프로세스가 띄운 통로만 옮긴다
        self.path = os.path.abspath(path)
        self.argv = list(argv) if argv is not None else [self.path]
        self.lock = threading.Lock()
        self.reading = self.writing = self.shut = self.cleared = False
        self.buf = bytearray()      # 표준 출력에서 읽고 아직 줄로 내주지 않은 것
        self.left = None            # 어댑터가 끝난 것을 본 뒤 마저 읽을 바이트 수(POSIX). 그 전에는 None
        if OWN[0] != os.getpid():   # fork 한 자식이 forget 을 마치지 못했다(둘 다 끊김, C 수준의 fork). 띄우기 전에 마저 한다
            forget()                # (나중의 forget 이 물려받은 띄우기의 상태와 함께 이 띄우기의 표지를 비우지 않게)
        guard()
        # 이 틀(띄우는 표지와 미루기의 주인)은 지역 변수에 두지 않는다. 두면 틀이 스스로를 쥐어 gc 가 돌 때까지 이 통로와
        # 부른 틀들이 남고, 끝에 비우면 띄우기를 마친 뒤 돌아가는 자리가 늘어난다(그 자리의 Ctrl-C 는 이 통로를 LIVE 에 남김).
        # settle 에도 넘기지 않고 settle 이 부른 틀로 꺼낸다(넘기려 꺼내면 settle 의 try 앞에 신호를 처리하는 자리가 생김)
        held_int, stopping = None, False
        try:
            mark(sys._getframe())       # 띄우는 동안 온 SIGTERM, SIGHUP 은 LIVE 에 넣은 뒤에 처리한다
            held_int = hold_ctrl_c()        # 주 스레드면 Ctrl-C 도 미룬다
            if must_wait(sys._getframe()):      # 검사기가 끝나는 중이다. 띄우지 않고 그 끝을 기다린다
                stopping = True
            else:
                self.work = tempfile.mkdtemp(prefix=prefix)
                try:
                    self.p = subprocess.Popen(self.argv, cwd=self.work, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                              start_new_session=GROUPS)
                except BaseException:
                    remove(self.work)
                    raise
                LIVE.add(self)
        finally:
            self.settle(held_int, stopping)

    def settle(self, held_int, stopping):
        """띄우기를 마친다(띄우지 못했어도). 띄우는 틀(표지와 미루기의 주인)은 부른 틀(Channel.__init__)이다. 미룬 신호를
        거두어 처리한다. SIGTERM, SIGHUP 은 다시 보내 on_signal 이 이 어댑터까지 끝낸다. 주 스레드가 미룬 Ctrl-C 는 이
        통로를 치우고 KeyboardInterrupt 로 낸다. 주 스레드에서는 거두고 치우는 동안에도 Ctrl-C 를 미루다가, 끝에 미루기를
        그치고 그사이 온 것을 다시 거둔다. 그 뒤에 온 Ctrl-C 나 다른 예외에도 이 통로를 치우고(부른 쪽에 가지 않음. 치우는
        동안은 close 가 다시 미룸) 표에서 빼고 거둔 SIGTERM, SIGHUP 을 다시 보낸다. 바깥 띄우기가 표지를 쥐었으면(신호
        처리기 안에서 띄움) 미룬 SIGTERM, SIGHUP 은 그쪽이 거둔다. stopping 이면(띄우지 않음) 검사기가 끝나기를 기다린다. 주
        스레드에서 띄우는 중인 스레드가 없으면 그 신호를 다시 보내고(끝내기가 끊겨 stop 만 남았어도 끝나게), 다른 스레드는
        1초마다 다시 보낸다(주 스레드가 미룬 신호를 거두기 전에 부른 프로그램의 처리기가 끊어 그 신호가 남았어도 끝나게.
        그 처리기를 on_signal 이 아닌 것으로 바꾸었으면 보내지 않음)."""
        got, ints = [], []
        try:
            me = sys._getframe(1)
            try:
                unmark(me)      # 이 통로는 LIVE 에 있거나 띄우지 못했다. 이 뒤의 SIGTERM, SIGHUP 은 곧 처리한다
                n = k = 0
                while True:     # 거둔 것이 더 늘지 않을 때까지(치우는 동안 온 것도 거둔다)
                    take_held(got)
                    if held_int is not None:
                        take_ints(ints, me)
                    if len(got) == n and len(ints) == k:
                        break
                    if len(got) > n:        # on_signal 이 이 어댑터까지 끝내고 같은 신호로 끝난다
                        os.kill(os.getpid(), got[n])
                    if len(ints) > k and self in LIVE:  # 이 통로는 부른 쪽에 가지 않는다. Ctrl-C 를 미루는 동안 치운다
                        self.close()
                    n, k = len(got), len(ints)
            finally:        # 다른 예외에도 표에서 빼고 Ctrl-C 를 돌려놓는다. 이 뒤의 Ctrl-C 는 곧바로 KeyboardInterrupt 다
                unmark(me)
                try:            # 돌려놓기 바로 전에 미룬 Ctrl-C 가 있으면 미루는 동안 치운다
                    if held_int is not None and take_ints(ints, me) and self in LIVE:
                        self.close()
                finally:
                    let_ctrl_c(held_int)
            if held_int is not None:
                late = take_held([])        # 그치기 바로 전에 미뤄진 것
                if late:
                    got.extend(late)
                    os.kill(os.getpid(), late[0])
                if take_ints(ints, me):
                    raise KeyboardInterrupt
            while stopping:
                if threading.current_thread() is threading.main_thread():
                    if not SPAWN["busy"]:
                        os.kill(os.getpid(), SPAWN["stop"])
                    time.sleep(1)
                else:
                    time.sleep(1)
                    sig = SPAWN["stop"]
                    if sig and signal.getsignal(sig) is on_signal:
                        os.kill(os.getpid(), sig)
        except BaseException:
            try:
                if self in LIVE:
                    self.close()
            finally:
                unmark(sys._getframe(1))        # 표에서 빼기 전에 끊겼으면 빼야 미룬 것을 거둔다
                again = got + take_held([])     # 거두고 아직 보내지 못했을 수 있는 것(두 번 보내도 한 번 끝난다)
                if again:
                    os.kill(os.getpid(), again[0])
            raise

    def send(self, *msgs):
        """요청들을 한꺼번에 쓴다. 프로세스가 이미 끝났으면 받을 때 답이 없는 것으로 드러난다. close 가 통로를 치웠으면
        쓰지 않는다."""
        data = "".join(json.dumps(m, ensure_ascii=False, separators=(",", ":")) + "\n" for m in msgs)
        with self.lock:
            if self.shut:
                return
            self.writing = True
        try:
            self.p.stdin.write(data.encode("utf-8"))
            self.p.stdin.flush()
        except (OSError, ValueError):
            pass
        finally:
            self.writing = False

    def line(self):
        """답의 줄 하나(바이트). 표준 출력이 닫혔거나, 어댑터가 끝나고 남은 답이 없거나, close 가 통로를 치웠으면 None.
        어댑터는 검사기가 띄운 프로세스다(POSIX). 그 프로세스가 끝난 것을 보면 그때 표준 출력에 와 있던 것만 마저 읽고(그 뒤로
        이 통로에서 읽는 것도 그만큼까지), 그 자식이나 그룹을 떠난 자손이 표준 출력을 쥐고 있어도 기다리지 않는다. 그래서
        대조하다 끝난 어댑터는 시간 제한까지 기다리지 않고 끝난 것으로 드러난다. 그 자식이나 자손이 그 전에 표준 출력에 쓴
        줄은 답으로 읽히고(표준 출력은 답만 쓰는 곳), 그 뒤에 쓴 줄은 읽지 않는다."""
        with self.lock:
            if self.shut:
                return None
            self.reading = True
        try:
            if not GROUPS:      # select 가 파이프를 읽지 못하는 곳(Windows)
                return self.p.stdout.readline() or None
            return self._line()
        except (OSError, ValueError):
            return None
        finally:
            self.reading = False

    def _line(self):
        fd = self.p.stdout.fileno()
        while True:
            k = self.buf.find(b"\n")
            if k >= 0:
                raw = bytes(self.buf[:k + 1])
                del self.buf[:k + 1]
                return raw
            if self.shut or self.left == 0:
                break
            if self.left is None and self.p.poll() is not None:     # 끝났다. 그때 파이프에 있던 것만 마저 읽는다
                self.left = pending(fd)
                if self.left is None:       # 남은 양을 모르는 곳: 한 번만 읽는다. 이 읽기(select 가 파이프를 읽는 곳,
                    self.left = 0           # 곧 FIONREAD 가 있는 POSIX)에는 오지 않는다
                    if select.select([fd], [], [], 0)[0]:
                        self.buf += os.read(fd, 65536)
                continue
            if self.left is None:
                if not select.select([fd], [], [], WATCH)[0]:
                    continue
                chunk = os.read(fd, 65536)
            else:
                chunk = os.read(fd, min(self.left, 65536))
                self.left -= len(chunk)
            if not chunk:
                break
            self.buf += chunk
        raw = bytes(self.buf)
        del self.buf[:]
        return raw or None

    def end(self, wait):
        """표준 입력을 닫고 wait 초까지 끝나기를 기다린다. 종료 코드(끝나지 않았으면 None)."""
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            return self.p.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            return None

    def kill(self):
        """어댑터와 그 자식들(같은 프로세스 그룹)을 끝낸다. 어댑터가 이미 끝났어도 남은 자식은 끝낸다."""
        if GROUPS:
            try:
                os.killpg(self.p.pid, signal.SIGKILL)
            except OSError:
                pass
        if self.p.poll() is None:
            try:
                self.p.kill()
            except OSError:
                pass

    def close(self):
        """어댑터와 그 자식들을 끝내고 통로를 치운다. 표준 입력을 닫고 기다리는 일(end)은 부르는 쪽이 먼저 한다. 두 번째부터는
        아무것도 하지 않는다. 다른 스레드가 아직 답의 줄을 읽거나 요청을 쓰고 있으면(그룹을 떠난 자손이 표준 출력이나 표준
        입력을 쥐고 있음) 그 통로는 닫지 않는다. 닫으면 그 읽기나 쓰기가 끝날 때까지 기다리게 된다. 그 스레드는 자손이
        끝나면 돌아온다. 주 스레드에서는 치우는 동안 온 Ctrl-C 를 미루었다가 다 치운 뒤에 KeyboardInterrupt 로 낸다(치우다
        만 통로가 LIVE 에 남지 않게. 띄우며 미루는 중이면 그쪽이 그친다)."""
        if self.cleared:
            return
        me = sys._getframe()
        held_int = hold_ctrl_c()
        try:
            self.cleared = True
            self.kill()
            self.p.wait()
            until = time.monotonic() + 0.2      # 끝낸 어댑터의 통로가 닫혀 읽거나 쓰던 스레드가 곧 돌아오는 때
            while True:
                with self.lock:
                    self.shut = True
                    reading, writing = self.reading, self.writing
                if not (reading or writing) or time.monotonic() > until:
                    break
                time.sleep(0.01)
            for f in ([] if writing else [self.p.stdin]) + ([] if reading else [self.p.stdout]):
                try:
                    f.close()
                except OSError:
                    pass
            remove(self.work)       # 지운 뒤에 LIVE 에서 뺀다. 그 사이에 신호가 와도 end_live 가 이 폴더를 지운다
            LIVE.discard(self)
        finally:
            try:
                if held_int is not None:
                    try:
                        let_ctrl_c(held_int)
                    finally:        # 돌려놓은 바로 뒤에 온 Ctrl-C 가 끊어도 미룬 것을 거둔다
                        if take_ints([], me):
                            raise KeyboardInterrupt
            finally:
                me = None       # 틀이 스스로를 쥐지 않게(Channel.__init__ 의 설명. 다 치운 뒤라 끝의 자리가 늘어도 됨)


class Session:
    """어댑터와 걸음마다 주고받는다: reset, handle(받은 사건 하나와 그 뒤의 observe), seq 의 이음."""

    def __init__(self, channel, model, deadline=None):
        self.ch, self.model, self.deadline = channel, model, deadline
        self.reader = Reader(model, rel(channel.path))
        self.seq = 0

    def reply(self, op):
        raw = self.ch.line()
        if raw is None:
            code = None
            try:
                code = self.ch.p.wait(timeout=max((self.deadline or time.monotonic() + 5) - time.monotonic(), 0.001))
            except subprocess.TimeoutExpired:
                pass
            raise HostDied(code)
        return parse_reply(raw, op)

    def reset(self, world):
        self.ch.send({"v": 2, "op": "reset", "world": world})
        self.reply("reset")
        self.seq = 0

    def handle(self, step, observe=True):
        """받은 사건 하나를 넣는다. (진술의 사건 꼴로 본 내보낸 사건들, 관찰(observe 가 거짓이면 None), 받은 줄, 답의 줄들)."""
        sent = in_record(self.model, step, self.seq)
        msgs = [{"v": 2, "op": "handle", "record": sent}]
        if observe:     # observe 는 handle 의 답을 기다리지 않고 함께 보낸다(요청은 받은 차례대로 답한다)
            msgs.append({"v": 2, "op": "observe"})
        self.ch.send(*msgs)
        records = self.reply("handle")["records"]
        got = out_records(self.reader, records, sent)
        self.seq = sent["seq"] + len(records) + 1
        obs = None
        if observe:
            obs = self.reply("observe")["state"]
            if not isinstance(obs, dict):
                raise Broken(part("test-mismatch", "proto-state"))
        return got, obs, sent, records


class Closing(Exception):
    """검사기가 이 프로세스를 그만 쓴다(AdapterProcess.close). 일꾼은 다음 걸음을 보내지 않는다."""


class AdapterProcess:
    """어댑터를 띄운 프로세스 하나. impl.ImplProcess 와 같은 접점으로 구현 대조의 내부 묶음을 받는다. 주고받는 일은 일꾼
    스레드가 하고, 검사기는 앞 묶음을 견주는 동안 다음 묶음을 보내 둘 수 있다(impl.Runner.post)."""

    def __init__(self, path, deadline, model, seconds):
        self.deadline, self.model, self.seconds = deadline, model, seconds
        at = {"file": rel(path), "role": "impl"}
        try:
            self.ch = Channel(path)
        except OSError as e:     # 실행 권한이 없음, #! 의 해석기가 없음 따위
            raise GoetheError("impl-load", at, path=rel(path),
                              detail=part("impl-load", "exec", error=f"{type(e).__name__}: {e.strerror or e}"))
        except Exception as e:   # noqa: BLE001 — 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)
            raise GoetheError("impl-process", detail=f"{type(e).__name__}: {e}")
        self.session = Session(self.ch, model, deadline)
        self.world = None
        self.closing = False
        self.jobs, self.replies = queue.Queue(), queue.Queue()
        self.thread = threading.Thread(target=self._work, daemon=True)
        self.thread.start()

    def _work(self):
        while True:
            msg = self.jobs.get()
            if msg is None:
                return
            try:
                reply = self._serve(msg)
            except HostDied as e:
                reply = e
            except BaseException as e:  # noqa: BLE001 — 검사기의 결함은 부르는 쪽에서 다시 낸다
                reply = e
            self.replies.put(reply)
            if isinstance(reply, BaseException):
                return

    def _go(self):
        """걸음 하나를 보내기 전. 검사기가 이 프로세스를 그만 쓰면(close) 하던 묶음을 그 자리에서 멈춘다. 그래서 일꾼이
        앞서 보내 둔 묶음을 돌던 중이어도 걸음 하나를 마치면 멈추고, close 가 표준 입력을 닫을 수 있다."""
        if self.closing:
            raise Closing()

    def _reset(self):
        """시나리오 하나의 앞의 reset. 여기서 끝난 어댑터는 그 시나리오의 첫 사건을 받지 못했다(HostDied.at_reset)."""
        self._go()
        try:
            self.session.reset(self.world)
        except HostDied as e:
            raise HostDied(e.code, True)

    def _serve(self, msg):
        s = self.session
        if "world" in msg:
            self.world = world_of(self.model.vocab, msg["world"])
            try:
                s.reset(self.world)
            except Broken as e:
                return {"ok": False, "protocol": e.args[0]}
            return {"ok": True}
        results, fail = [], None
        try:
            if "cases" in msg:
                for i, case in enumerate(msg["cases"]):
                    trace, last = case[0], case[1:]
                    step = 0
                    try:
                        self._reset()
                        for step, x in enumerate(trace):
                            self._go()
                            s.handle(x, observe=False)
                        step = len(trace)
                        self._go()
                        got, obs, _, _ = s.handle(last)
                        results.append([got, obs, 0])
                    except Broken as e:
                        fail = {"at": [i, step], "protocol": e.args[0]}
                        break
            else:
                for i, walk in enumerate(msg["walks"]):
                    out, step = [], 0
                    if not walk:    # 걸음이 없는 무작위 실행(--length 0 따위)에는 견줄 것이 없다. reset 도 보내지 않는다
                        results.append(out)
                        continue
                    try:
                        self._reset()
                        try:
                            for step, x in enumerate(walk):
                                self._go()
                                got, obs, _, _ = s.handle(x)
                                out.append([got, obs, 0])
                        except HostDied as e:
                            raise HostDied(e.code, done=out)
                        results.append(out)
                    except Broken as e:
                        results.append(out)
                        fail = {"at": [i, step], "protocol": e.args[0]}
                        break
        except Closing:     # 검사기가 대조를 그만두었다. 이 답은 아무도 읽지 않는다
            pass
        # 어댑터가 찍는 글은 표준 오류로 그대로 나가므로 모으지 않는다
        return {"results": results, "out": "", "fail": fail}

    def request(self, msg=None):
        if msg is not None:
            self.post(msg)
        return self.receive()

    def post(self, msg):
        self.jobs.put(msg)

    def receive(self):
        try:
            reply = self.replies.get(timeout=max(self.deadline - time.monotonic(), 0.001))
        except queue.Empty:
            self.close(grace=0)     # 답하지 않는 어댑터는 표준 입력을 닫아도 끝나기를 기다리지 않는다
            raise GoetheError("impl-timeout", seconds=self.seconds)
        if isinstance(reply, BaseException):
            if not isinstance(reply, HostDied):
                self.close(grace=0)
            raise reply
        if reply.get("fail"):   # 프로토콜을 어긴 어댑터의 다음 답은 믿을 수 없다. 이 프로세스에는 더 보내지 않는다
            self.jobs.put(None)
        return reply

    def close(self, grace=GRACE):
        """일꾼을 멈추고 어댑터를 끝낸다. grace 가 있으면 일꾼이 하던 걸음 하나를 마치기를 grace 초까지 기다린 뒤 표준 입력을
        닫고, 어댑터가 grace 초 안에 끝나지 않으면 그 자식들과 함께 끝낸다. 걸음 하나를 grace 초 안에 마치지 못하면 표준
        입력을 닫지 않고 끝낸다(docs/adapter-protocol.md 1절). 두 번째부터는 아무것도 하지 않는다(시간 제한에서 닫은 뒤
        검사기가 정리하며 다시 부를 때 기다리지 않음)."""
        if self.closing:
            return
        self.closing = True
        self.jobs.put(None)
        if grace:
            self.thread.join(grace)
            if not self.thread.is_alive():
                self.ch.end(grace)
        self.ch.close()


def start(path, wd, deadline, model, seconds):
    """어댑터를 띄우고 첫 reset 을 주고받은 프로세스와 불러올 때 찍은 글(늘 빈 글). 띄우지 못하거나, reset 의 답 전에
    끝나거나, 그 답이 프로토콜을 어기면 GoetheError(impl-load)."""
    at = {"file": rel(path), "role": "impl"}
    host = AdapterProcess(path, deadline, model, seconds)
    try:
        reply = host.request({"world": wd})
    except HostDied as e:
        host.close()
        raise GoetheError("impl-load", at, path=rel(path), detail=part("test-mismatch", "exited", status=e.code))
    except BaseException:   # 시간 제한(GoetheError)과 검사기의 중단(KeyboardInterrupt 따위)에도 어댑터를 남기지 않는다
        host.close(grace=0)
        raise
    if not reply["ok"]:
        host.close()
        raise GoetheError("impl-load", at, path=rel(path),
                          detail=part("test-mismatch", "protocol", detail=reply["protocol"]))
    return host, ""
