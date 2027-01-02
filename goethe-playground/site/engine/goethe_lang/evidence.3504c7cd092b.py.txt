# -*- coding: utf-8 -*-
"""감사(명령 audit): 문장별 요구 증거와 달성 증거, 승인, 이 단위가 기대는 것.

장부(ledger.py)의 증거를 문장별 요구(requires)와 견준다. 진술, 어휘, 범위가 바뀌었으면 장부는 모두 무효다.
감사는 장부의 기계 증거를 믿지 않는다. 장부에 적힌 실행(상태 상한, 구현과 실행 인자, 로그)으로
check, test, monitor 를 장부에 쓰지 않은 채 다시 돌려, 다시 만들어진 증거만 증거로 친다(C-20, 발견 4).
check 와 monitor 는 이 프로세스에서 다시 돌리지만, 구현(남이 쓴 코드)을 실행하는 test 는 별도 프로세스와
임시 폴더에서 시간 제한을 두고 돌려(작업 문서 §2의 9) 구현이 감사의 판정을 건드리지 못하게 한다.
그래서 이 모듈은 check, monitor 를 부르며 패키지의 모듈 가운데 맨 아래(cli 바로 위)에 있다.
기록된 monitor 실행은 증거를 준 것이든 위반을 본 것이든 모두 다시 대조한다. 위반이 나온 로그가 하나라도 있으면
그 위반이 짚은 문장의 monitored 는 다른 로그가 있어도 무효이고 감사는 실패한다(가장 나쁜 결과가 이긴다).
끝까지 다시 대조하지 못하고 멈춘 로그가 있어도 감사는 실패한다. 그 뒤에 위반이 있는지 모르기 때문이다(결정 466, C-96).
무작위 실행을 하지 않았거나 기본 크기보다 줄인 test 의 기록은 tested 로 치지 않는다(ledger.short_run, 결정 475).
견준 것이 0건인 test 의 기록도 치지 않는다(결정 448, C-84).
requires 가 없는 문장은 미달이다. assumed 는 증거가 아니므로 충족이 아니라 신뢰(증거 없음)로 보이고,
opaque 가정 말고는 요구할 수 없다(guide-ai.md 4절). 다른 문장의 assumed 는 미달이다(C-20, 발견 4).
승인 줄이 승인이면 기능 옆의 승인 기록(<기능>.approval)의 해시와 견준다. 다르면 실패이고,
기록이 없으면 P-10 까지는 주의만 찍는다(C-20, 발견 2).
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile

from . import adapter, boundary
from .check import run_check
from .closure import other_pair
from .errors import GoetheError
from .explore import explore, unreached_cells
from .fn_audit import (approvals, explained, hidden, hidden_lines, print_unit_audit, run_unit_audit, sinces, uncompared,
                       unmet_diag)
from .fn_questions import reached_text
from .function import is_unit, resting_on
from .ir import sentence_texts, walk
from .ledger import (NO_LEDGER, RUN_MAX, TESTED_RUN, approval_hash, approval_load, approval_world, dry_run, hashes, impl_trouble,
                     ledger_load, ledger_path, short_run)
from .lint import load
from .model import Model, unwritten, unwritten_lines
from .monitor import beyond_line, run_monitor
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import declared_whole, named_enum, rel
from .whole import beyond_lines, of_cell


# ───────────────────────── 장부의 증거를 다시 만들기 ─────────────────────────

GOETHE_PY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "goethe.py")
# 초. 다시 돌리는 test 하나의 시간 제한. 그 test 의 안쪽 제한(impl.IMPL_TIMEOUT 600초, 탐색을 마친 뒤부터 잼)보다 넉넉히
# 길게 둔다. 예전에는 같은 600초라 바깥이 먼저 걸려 안쪽 test 만 끝내고 구현의 프로세스를 남겼다(평가 반복 10바퀴의 오류 6, C-52)
RERUN_TIMEOUT = 1200
STOP_GRACE = 10       # 초. 시간 제한에 걸린 test 에 SIGTERM 을 보낸 뒤 스스로 정리하고 끝나기를 기다리는 시간
GROUPS = hasattr(os, "killpg")   # 다시 돌리는 test 를 새 프로세스 그룹으로 띄워 그룹째 끝낸다(POSIX, adapter.GROUPS 와 같음)


def _ok(res):
    return isinstance(res, dict) and res.get("exit") == 0 and isinstance(res.get("evidence"), dict)


def _quietly(run, ns):
    """명령 하나를 장부에 쓰지 않고 이 프로세스에서 돌린다. 어떤 예외든 실패(None)로 본다."""
    try:
        with dry_run():
            return run(ns)
    except Exception:   # noqa: BLE001 — 다시 돌리기의 실패는 증거가 없다는 뜻일 뿐, 감사를 멈추지 않는다
        return None


def _test_apart(args, impl, run):
    """test 를 별도 프로세스로 다시 돌려 그 JSON 결과를 데이터로만 읽는다. 구현은 이 프로세스에 들어오지 않는다.
    구현이 그 프로세스를 끝내거나 출력을 망치면 실패(None)다. run 에 없는 실행 인자는 주지 않는다(함수와 결정표의 test 에는
    실행 인자가 없다)."""
    argv = [sys.executable, "-E", "-s", "-B", "-X", "utf8", GOETHE_PY, "test", os.path.abspath(args.feature),
            "--impl", impl, *(x for k in TESTED_RUN if k in run for x in ("--" + k.replace("_", "-"), str(run[k]))), "--json"]
    if args.world:
        argv += ["--world", os.path.abspath(args.world)]
    work = tempfile.mkdtemp(prefix="goethe-audit-")
    live = None
    try:
        adapter.guard()     # audit 가 SIGTERM, SIGHUP 을 받거나 잡히지 않은 예외로 끝날 때 LIVE 의 것을 끝낸다(아래의 Rerun)
        # 띄우는 동안(Popen 에서 LIVE 에 넣기까지) 온 SIGTERM, SIGHUP 과 Ctrl-C 는 LIVE 에 넣은 뒤에 처리한다. 그사이에
        # 처리하면 그 test 를 모른 채 끝나 새 세션의 test 와 구현이 남는다(어댑터의 Channel.__init__ 과 같은 미루기. C-52의
        # 독립 검토). 이 틀은 지역 변수에 두지 않는다(Channel.__init__ 의 설명)
        adapter.mark(sys._getframe())
        held_int = adapter.hold_ctrl_c()        # 주 스레드면 Ctrl-C 도 미룬다
        ints = []
        try:
            # 표준 오류는 읽지 않으므로 관으로 받지 않는다. 관으로 받으면 communicate 가 그 끝(EOF)을 기다려, 구현이 띄운
            # 새 세션의 자손이 그 관을 쥐는 동안 통과한 test 도 RERUN_TIMEOUT 까지 기다렸다 버렸다(C-52의 독립 검토)
            p = subprocess.Popen(argv, cwd=work, env=dict(os.environ, **{NO_LEDGER: "1"}),
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=GROUPS)
            live = Rerun(p, work)
            adapter.LIVE.add(live)
        finally:
            adapter.unmark(sys._getframe())
            if held_int is not None:
                adapter.take_ints(ints, sys._getframe())
            adapter.let_ctrl_c(held_int)
            late = adapter.take_held([])
            if late:        # on_signal 이 LIVE 의 이 test 까지 끝내고 같은 신호로 끝난다
                os.kill(os.getpid(), late[0])
            if ints and live is None:       # 띄우지 못했다. 미룬 Ctrl-C 를 낸다
                raise KeyboardInterrupt
        try:
            if ints:        # 미룬 Ctrl-C. 이 test 를 끝내고 낸다
                raise KeyboardInterrupt
            out, _ = p.communicate(timeout=RERUN_TIMEOUT)
        except subprocess.TimeoutExpired:
            _stop(p)
            return None
        except BaseException:   # Ctrl-C 의 KeyboardInterrupt 따위. 새 세션의 test 에는 그 신호가 닿지 않았다
            _stop(p)
            raise
        res = json.loads(out.decode("utf-8"))
    except Exception:   # noqa: BLE001 — 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)을 포함해, 다시 돌리지 못하면 증거가 없다
        return None
    finally:
        if live is not None and live.p.returncode is not None:    # 끝내지 못했으면 LIVE 에 남겨 끝날 때(exit_live) 끝낸다
            adapter.LIVE.discard(live)
        shutil.rmtree(work, True)
    return res if isinstance(res, dict) and res.get("exit") == p.returncode else None


class Rerun:
    """audit 가 다시 돌리는 test 를 어댑터의 표(adapter.LIVE)에 넣는 것. 그 test 는 새 세션이라 audit 의 프로세스 그룹에
    온 신호(터미널의 Ctrl-C 와 끊김, timeout(1) 따위)를 받지 못한다. audit 가 SIGTERM, SIGHUP 을 받거나(adapter.on_signal)
    잡히지 않은 예외로 끝날 때(adapter.exit_live) adapter.end_live 가 kill 을 부르고 작업 폴더(work)를 지운다. kill 은
    _stop 이다(먼저 SIGTERM 으로 그 test 가 띄운 구현까지 스스로 끝내게 함). 고친 뒤의 첫 판은 새 세션으로 띄우기만 해,
    그런 신호에 audit 만 끝나고 test 와 구현이 남았다(C-52의 독립 검토. 3dd7c59 에서는 같은 그룹이라 함께 끝났음).
    home 과 p 는 fork 한 자식의 adapter.forget 이 본다."""

    def __init__(self, p, work):
        self.p, self.work, self.home = p, work, os.getpid()

    def kill(self):
        _stop(self.p)


def _stop(p):
    """시간 제한에 걸린 다시 돌리기 p 를 끝낸다. 먼저 그 프로세스 그룹에 SIGTERM 을 보내 그 test 가 띄운 구현의 프로세스(새
    세션이라 이 그룹 밖)까지 스스로 끝내게 하고(adapter.on_signal 의 end_live), STOP_GRACE 초 안에 끝나지 않으면 그룹을
    SIGKILL 로 끝낸다. SIGKILL 에는 그 test 가 구현을 치우지 못하므로, 그 test 의 자식 가운데 그룹 밖의 것(새 세션의
    implhost 따위)의 그룹도 함께 SIGKILL 로 끝낸다(/proc 이 있는 곳. 처음 판은 test 의 그룹만 끝내 implhost 가 남았음.
    C-52의 독립 검토). 예전에는 subprocess.run 이 test 하나만 SIGKILL 로 끝내 구현의 프로세스가 남았다(오류 6, C-52).
    그룹을 쓰지 못하는 곳(Windows)은 그 프로세스만 끝낸다. 끝낸 뒤에는 그 출력을 읽지 않는다(남은 자손이 관을 쥐어도
    기다리지 않음)."""
    for sig in (signal.SIGTERM, getattr(signal, "SIGKILL", None)):
        apart = child_groups(p.pid) if GROUPS and sig is not None and sig != signal.SIGTERM else []
        try:
            if GROUPS and sig is not None:
                os.killpg(p.pid, sig)
            else:
                p.kill()
        except OSError:
            pass
        for group in apart:
            try:
                os.killpg(group, sig)
            except OSError:
                pass
        try:
            p.wait(timeout=STOP_GRACE)
            break
        except subprocess.TimeoutExpired:
            continue
    for f in (p.stdout, p.stderr):
        if f is None:
            continue
        try:
            f.close()
        except OSError:
            pass


def child_groups(pid):
    """프로세스 pid 의 자식 가운데 그 프로세스 그룹(pid) 밖에 있는 것들의 그룹 번호(/proc 을 읽는다. 없는 곳에서는 빈
    목록). audit 가 다시 돌린 test 가 새 세션으로 띄운 implhost(adapter.Channel) 따위다."""
    try:
        names = os.listdir("/proc")
    except OSError:
        return []
    out = set()
    for name in names:
        if not name.isdigit():
            continue
        try:
            with open(os.path.join("/proc", name, "stat"), "rb") as fh:
                rest = fh.read().rsplit(b")", 1)[1].split()     # 상태, 부모, 그룹, 세션, …(이름에 괄호가 있어도 마지막 ")" 뒤)
            if int(rest[1]) == pid and int(rest[2]) != pid:
                out.add(int(rest[2]))
        except (OSError, IndexError, ValueError):
            continue
    return sorted(out)


def lasting(path):
    """로그의 경로가 나중에 다시 읽을 수 있는 보통 파일인가. 파이프, 장치, 폴더는 아니다. /dev/stdin 은 파일로 넣었어도 그때의 로그가 아니라 지금 이
    명령에 들어온 것이라 /dev 와 /proc 의 경로는 모두 아니다(결정 470, C-97)."""
    return os.path.isfile(path) and not os.path.abspath(path).startswith(("/dev/", "/proc/"))


def rerun(args, entry, items, runs=None):
    """장부에 적힌 실행으로 기계 증거를 다시 만든다.
    (다시 만든 증거 {문장: {종류: {글, …}}}, [(종류, 무효의 이유)], [(로그, 위반 진단들)], [(로그, 멈춘 까닭)]) 를 돌려준다. 멈춘 로그가
    그 전까지 본 위반은 위반에도 든다(결정 466).
    runs(사전)를 주면 다시 만든 tested 의 test 결과를 runs["tested"] 에 둔다(범위의 끝에서 끊은 무작위 실행, 결정 163). 다시 돌린 check 가 한 번도
    견주지 않은 문장은 runs["idle"] 에 {종류: {문장: 그 진단}} 으로 둔다(결정 450, 452. test 와 monitor 도 같고, test 에서 성립하지 않은 문장도 든다, 결정 454).
    다시 대조한 로그가 bound 를 넘은 걸음을 대조했으면 runs["log_edges"] 에 [{"log", "count"}, …] 로 둔다(결정 188)."""
    claimed = {}
    for sid, got in items.items():
        for k, d in got.items():
            claimed.setdefault(k, {})[sid] = d
    base = os.path.dirname(ledger_path(args.feature))
    made, voids, violated, stopped, idle = {}, [], [], [], {"checked": {}, "tested": {}, "monitored": {}}
    cut = set()     # 멈춘 로그가 남긴 증거의 (종류, 문장). 그 로그의 줄(monitored-stopped)이 까닭과 무효를 함께 말하므로 무효의 줄을 따로 두지 않는다
    if runs is not None:
        runs["idle"] = idle

    def confirm(kind, res, sids=None):
        ev = res["evidence"]
        for sid in ev.get("statements", []):
            if sids is None or sid in sids:
                made.setdefault(sid, {}).setdefault(kind, set()).add(ev.get("detail"))

    def unconfirmed(kind):
        return sorted(sid for sid, d in claimed.get(kind, {}).items()
                      if (not isinstance(d, str) or d not in made.get(sid, {}).get(kind, ())) and (kind, sid) not in cut)

    if "checked" in claimed:
        run = entry.get("checked_run")
        if not isinstance(run, dict) or not isinstance(run.get("max_states"), int):
            voids.append(("checked", part("checked-void", "no-run")))
        else:
            r = _quietly(run_check, argparse.Namespace(cmd="check", feature=args.feature, world=args.world,
                                                       max_states=run["max_states"], json=True))
            if _ok(r):
                confirm("checked", r)
                idle["checked"].update(uncompared(r["diagnostics"]))
            else:
                voids.append(("checked", part("checked-void", "failed")))
    if "tested" in claimed:
        run = entry.get("tested_impl", {})
        keys = ("walks", "length", "seed", "max_states")
        if not isinstance(run.get("path"), str) or not all(isinstance(run.get(k), int) for k in keys):
            voids.append(("tested", part("tested-void", "no-run")))
        elif short_run(run):
            voids.append(("tested", part("tested-void", short_run(run), walks=run["walks"], length=run["length"],
                                         full_walks=RUN_MAX["walks"], full_length=RUN_MAX["length"])))
        else:
            r = _test_apart(args, os.path.join(base, run["path"]), run)
            if _ok(r):
                confirm("tested", r)
                idle["tested"].update(uncompared(r["diagnostics"]))
                if runs is not None:
                    runs["tested"] = r
            else:       # 통과했지만 견준 것이 없었으면 그렇게 적는다(결정 448, C-84)
                empty = isinstance(r, dict) and r.get("exit") == 0 and r.get("no_evidence")
                voids.append(("tested", part("tested-void", "no-cases" if empty else _unrun(r), path=run["path"])))
    # 로그의 기록은 장부 폴더에서 본 경로로 묶인다. 증거의 글은 'monitored, <로그 파일 이름>' 이다.
    # 위반을 본 monitor 도 실행을 기록하므로(monitor.py), 증거를 준 로그가 없어도 기록된 로그는 모두 다시 대조한다.
    logs = entry.get("monitored_logs") if isinstance(entry.get("monitored_logs"), dict) else {}
    paths = sorted({r["path"] for r in logs.values() if isinstance(r, dict) and isinstance(r.get("path"), str)})
    if "monitored" in claimed or paths:
        names = sorted({d.split(", ", 1)[-1] for d in claimed.get("monitored", {}).values() if isinstance(d, str)})
        trouble, compared = {}, set()       # compared: 어느 로그에서든 견준 문장. 위반을 본 로그도 든다(평가 반복 26바퀴의 오류 3)
        for p in paths:
            name = os.path.basename(p)
            full = os.path.join(base, p)
            if not lasting(full):       # 없어진 로그와, 다시 읽을 수 없는 것(결정 466의 4, 470)
                if name in names:
                    trouble.setdefault(name, part("monitored-void", "not-file" if os.path.exists(full) else "missing", path=p))
                continue
            exercised = set()
            r = _quietly(run_monitor, argparse.Namespace(cmd="monitor", feature=args.feature, world=args.world,
                                                         log=full, json=True, exercised=exercised))
            compared |= exercised
            if runs is not None and isinstance(r, dict) and r.get("beyond_bound"):   # 위반을 본 로그도 대조는 했다
                runs.setdefault("log_edges", []).append({"log": p, "count": r["beyond_bound"]})
            if isinstance(r, dict) and r.get("exit") == 0:      # 위반이 없는 대조. 증거를 남기지 않은 문장은 아래에서 그 까닭으로 무효다(결정 452)
                idle["monitored"].update(uncompared(r["diagnostics"]))
                if _ok(r):
                    confirm("monitored", r)
                continue
            if isinstance(r, dict) and r.get("findings"):
                violated.append((p, r["findings"]))
            if not isinstance(r, dict) or r.get("exit") != 1:     # 끝까지 대조하지 못했다. 예전에는 이 로그의 증거가 필요할 때만 알렸다(결정 466, C-96)
                stopped.append((p, r["errors"][0]["message"] if isinstance(r, dict) else part("monitored-stopped", "crash")))
                cut |= {("monitored", sid) for sid, d in claimed.get("monitored", {}).items() if isinstance(d, str) and d.split(", ", 1)[-1] == name}
            elif name in names:
                trouble.setdefault(name, part("monitored-void", "failed", log=p))
        idle["monitored"] = {sid: d for sid, d in idle["monitored"].items() if sid not in compared}
        left = unconfirmed("monitored") if "monitored" in claimed else []
        if left:
            name = next((d.split(", ", 1)[-1] for sid, d in sorted(claimed["monitored"].items())
                         if sid in left and isinstance(d, str)), None)
            if name is not None and name in trouble:
                voids.append(("monitored", trouble[name]))
            elif name is not None and not any(os.path.basename(p) == name for p in paths):
                voids.append(("monitored", part("monitored-void", "no-run", log=name)))
    for kind in sorted(claimed):
        if kind not in ("checked", "tested", "monitored") or any(k == kind for k, _ in voids):
            continue
        voids += _unmade(kind, unconfirmed(kind), idle[kind])
    return made, voids, violated, stopped


def _unrun(r):
    """다시 돌린 test 의 결과 r 이 통과하지 않은 까닭의 조각(tested-void). 진술이 check 를 통과하지 못해 구현을 돌리지 않은 것은 대조한 것이 아니다."""
    return "refused" if isinstance(r, dict) and r.get("spec_ok") is False else "failed"


def _unmade(kind, sids, idle):
    """장부에 있지만 다시 만들지 못한 문장 sids 의 무효의 이유들. 다시 돌린 명령이 한 번도 견주지 않았거나 성립하지 않는 것을 본 문장(idle: {문장: 그
    진단})은 따로 적는다(결정 450, 452, 454)."""
    unheld = [s for s in sids if s in idle and idle[s]["code"] == "statement-unheld"]
    never = [s for s in sids if s in idle and s not in unheld]
    differ = [s for s in sids if s not in idle]
    return ([(kind, _never(kind, ", ".join(never)))] if never else []) \
        + ([(kind, part("tested-void", "unheld-input" if "examples" in idle[unheld[0]]["params"] else "unheld", statements=", ".join(unheld)))]
           if unheld else []) \
        + ([(kind, _differs(kind, ", ".join(differ)))] if differ else [])


def rerun_unit(args, entry, items, checked, idle=()):
    """함수나 결정표의 장부의 증거를 다시 만든다: ({문장: tested 의 글}, [(종류, 무효의 이유)]). checked 는 그 자리에서 다시 돌린
    check 가 만든 {문장: 글}이라(run_unit_audit) 장부에 적힌 것과 견주기만 한다. idle 은 그 check 가 견주지 않은 문장이다.
    tested 는 기능처럼 별도 프로세스에서 다시 돌린다(결정 316, C-60). 함수와 결정표는 monitor 를 받지 않으므로 그 밖의 종류는 보지 않는다."""
    def claims(kind):
        return {sid: got[kind] for sid, got in items.items() if kind in got}

    def differ(kind, made, idle):
        return _unmade(kind, sorted(sid for sid, d in claims(kind).items() if made.get(sid) != d), idle)
    voids, tested = differ("checked", checked, idle), {}
    if claims("tested"):
        run = entry["tested_impl"]
        r = _test_apart(args, os.path.join(os.path.dirname(ledger_path(args.feature)), run["path"]), {})
        if _ok(r):
            tested = {sid: r["evidence"]["detail"] for sid in r["evidence"]["statements"]}
            voids += differ("tested", tested, uncompared(r["diagnostics"]))
            tested = {sid: d for sid, d in tested.items() if claims("tested").get(sid) == d}
        else:
            voids.append(("tested", part("tested-void", _unrun(r), path=run["path"])))
    return tested, voids


def _never(kind, statements):
    if kind == "checked":
        return part("checked-void", "uncompared", statements=statements)
    if kind == "tested":
        return part("tested-void", "uncompared", statements=statements)
    return part("monitored-void", "uncompared", statements=statements)


def _differs(kind, statements):
    if kind == "checked":
        return part("checked-void", "differs", statements=statements)
    if kind == "tested":
        return part("tested-void", "differs", statements=statements)
    return part("monitored-void", "differs", statements=statements)


def _void(kind, at, why):
    if kind == "checked":
        return diag("checked-void", at, reason=why)
    if kind == "tested":
        return diag("tested-void", at, reason=why)
    return diag("monitored-void", at, reason=why)


# ───────────────────────── 새 꼴의 단위가 기대는 것 (C-37 다) ─────────────────────────
# 제안 문서 9절의 "이 단위가 기대는 것"의 꼴. 범위의 bound(축소, 결정 109), 범위의 끝(결정 138), 전수의 셋(입력의
# 열거한 값, 상태의 도달한 값, 타입의 선언된 전체, 결정 107), 겹침·빈틈, 타입 한계, since(타입으로 확인, 결정 133;
# 탐색으로 확인, 결정 111)를 적는다. 도달한 값은 다시 만든 checked 증거와 같은 실행(상태 상한)으로 탐색해 센다.
# 경계와 검사기의 판은 아직 적지 않는다(남은 질문). 옛 꼴은 이제 읽지 않는다(1단계의 사).

def declared_order(vocab, k, f, values):
    """도달한 값을 보일 차례. 열거 필드(인라인 one of 와 이름 붙은 열거 타입)와 예·아니오 필드는 타입에 적은 차례(yes,
    no)이고, 수는 작은 것부터다(1단계의 사, PR #172의 남은 질문의 권고 (나). 예전에는 모두 글자의 차례였다)."""
    sp = vocab.entities[k].spec(f)
    named = named_enum(vocab, k, f)
    if sp and sp[0] == "enum":
        order = list(sp[1])
    elif named is not None:     # type Lamp is one of … 의 필드(Entity.spec 은 ("name",)이다)
        order = list(named)
    elif (k, f) in vocab.bool_fields:
        order = ["yes", "no"]
    else:
        return sorted(values)
    rank = {v: i for i, v in enumerate(order)}
    return sorted(values, key=lambda v: (rank.get(v, len(order)), str(v)))


def reliance(vocab, feat, world, max_states, tested=None, log_edges=None):
    """새 꼴의 기능이 기대는 것의 사전. max_states 가 None 이면(다시 만든 checked 증거가 없음) 탐색하지 않는다.
    tested 는 다시 만든 tested 의 test 결과다. 없으면(다시 만든 tested 증거가 없음) walk_edges 는 None 이다.
    log_edges 는 다시 대조한 로그 가운데 bound 를 넘은 걸음을 대조한 것이다(결정 188). 없으면 빈 목록이다(결과의 형식 4)."""
    rep = model = None
    if max_states is not None:
        model = Model(vocab, feat, world)
        model.grounds = set()
        rep = explore(model, max_states)

    def shown_by(e, row=None):
        """식 e(행 row 의 것)에 단 근거의 how(결정 462). 탐색이 근거를 단 값을 모두 한 번은 셈했을 때만 "확인"(explored)이다."""
        if rep is None or all(id(n) in model.grounds for n in walk(e) if n[0] == "since"):
            return "explored"
        return "not-reached" if row is not None and row not in rep["reached"] else "not-computed"
    out = {"explored": rep is not None,
           "bounds": [{"field": f"{k}.{f}", "n": n} for (k, f), n in world.bounds.items()],
           "scope_edges": [], "inputs": [], "states": [], "branches": [], "limits": {}, "since": []}
    law = unwritten(vocab, world)       # 적지 않아도 정해지는 것 둘. (changes) 필드가 있을 때만 키를 둔다(결정 337, C-64)
    if law:
        out["unwritten"] = law
    if rep is not None:
        out["scope_edges"] = [{"field": f"{k}.{f}", "n": world.bounds[(k, f)], "count": c}
                              for (k, f), (c, _, _) in sorted(rep["scope_edges"].items())]
        # 행이 묶는 칸 가운데 탐색이 닿지 않은 칸(10-1의 답 (나), 결정 254, C-52). 그런 칸이 있을 때만 키를 둔다(C-44 의
        # questions 의 conflicts 처럼 판을 올리지 않음. 그런 칸이 없는 기능의 출력은 --json 까지 그대로)
        # reactions 표의 칸에는 상태가 없어 state 가 null 이다(상태 자리 REST 는 적지 않는다. C-52의 독립 검토)
        missed = unreached_cells(model, rep)
        if missed:
            bare = getattr(feat, "table", "lifecycle") == "reactions"
            out["unreached_cells"] = [{"row": rid, "cells": [{"state": None if bare else s, "event": e} for s, e in miss]}
                                      for rid, miss in missed]
    # test 의 무작위 실행이 범위의 끝에서 끊은 수(결정 163). 탐색의 끊은 곳과 따로 센다
    out["walk_edges"] = list(tested.get("scope_edges") or []) if isinstance(tested, dict) else None
    # monitor 는 bound 를 넘은 로그도 끊지 않고 대조한다(결정 188). 결과의 형식 4부터 늘 둔다(1단계의 사)
    out["log_edges"] = list(log_edges or [])
    for evn in feat.received:     # values 줄이 연 값이거나, 줄이 없으면 선언된 전체(yes or no 와 열거 타입, 결정 150)
        for val in (vocab.events.get(evn) or {}).get("values", []):
            ty = val["type"]
            vals, opened = world.values.get(ty), "values"
            if vals is None:
                vals, opened = declared_whole(ty, vocab), "declared"
            item = {"event": evn, "name": val["name"], "type": ty, "values": vals, "opened": opened}
            if val["name"] in (getattr(feat, "reads", {}) or {}).get(evn, ()):
                item["read"] = True     # 새 꼴의 표가 읽는 값: 탐색이 값마다 가른다(C-37 라, model.Model.inputs)
            out["inputs"].append(item)
    if rep is not None:
        for k, f in vocab.dynamic:
            idx = [j for j, (k2, _, f2) in enumerate(model.dyn) if (k2, f2) == (k, f)]
            if idx:
                out["states"].append({"field": f"{k}.{f}",
                                      "values": declared_order(vocab, k, f, {st[1][j] for st in rep["order"]
                                                                             for j in idx})})
    cells = {}      # 칸(상태, 사건)마다 조건이 있는 행들. 같은 행들의 칸은 한 번만 적는다
    for r in feat.rows:
        if r.get("guard") is not None:
            for s in r["in"]:
                for e in r["on"]:
                    cells.setdefault((s, e), []).append(r["id"])
    groups = []
    for ids in cells.values():
        if ids not in groups:
            groups.append(ids)
    guards = {r["id"]: r.get("guard") for r in feat.rows}
    # 갈래의 조건이 읽는 받은 값(평가 반복 15바퀴의 오류 1, C-59). 사람용 줄에만 쓰고 --json 의 키는 그대로다(WithReceived)
    from .table import free_names
    byid = {r["id"]: r for r in feat.rows}
    opened = {(i["event"], i["name"]): i for i in out["inputs"]}
    out["branches"] = []
    for ids in groups:
        branch = WithReceived(rows=ids)
        # 그 묶음이 선 칸의 사건만 본다. 행의 on 칸이 사건 여럿이면 묶음마다 다른 칸에 설 수 있다(C-59 의 독립 검토 evidence-1)
        events = [e for (s, e), i in cells.items() if i == ids]
        for rid in ids:
            r = byid[rid]
            binds = set(r.get("binds") or ())
            for n in free_names(r["guard"]) if binds else ():
                for evn in dict.fromkeys(events):
                    i = opened.get((evn, n))
                    if n in binds and i is not None and i not in branch.received:
                        branch.received.append(i)
        # 결정 199의 짝(G 와 not G 가 아닌 것)이면 그 꼴을 적는다. G 와 not G 의 기록은 고치기 전 그대로다
        kind = other_pair(guards[ids[0]], guards[ids[1]]) if len(ids) == 2 and vocab.grammar == 2 else None
        if kind:
            branch["pair"] = kind
        elif len(ids) > 1 and not (len(ids) == 2 and (guards[ids[0]] == ("not", guards[ids[1]])
                                                      or guards[ids[1]] == ("not", guards[ids[0]]))):
            # 구문 짝이 아닌 여러 갈래(2단계의 다, 결정 259)는 탐색이 도달한 값마다 정확히 하나가 성립하는지 본다. 결과의 판은
            # 올리지 않는다(C-52 의 unreached_cells 처럼 있을 때만 있는 키. result.py)
            branch["by"] = "explored"
        if rep is not None and (len(ids) == 1 or "by" in branch) \
                and not any(c in rep["cells"] for c, i in cells.items() if i == ids):
            branch["by"] = "not-reached"    # 탐색이 그 칸에 닿지 않아 조건을 셈한 적이 없다(결정 462)
        # 조건이 리터럴과의 비교뿐이면 선언된 전체에서도 겹침과 빈틈을 본다(2단계의 마, whole.py). 볼 수 있을 때만 있는 키다. 판정은
        # 그대로다. 둘 다 없으면 없다는 줄을 적는다(2단계의 바, PR #208 의 남은 질문 2). 구문 짝은 구문이 이미 모든 값에서 정하므로
        # 적지 않는다
        at = [c for c, i in cells.items() if i == ids]
        if vocab.grammar == 2 and (len(ids) == 1 or "by" in branch):
            states = list(dict.fromkeys(s for s, _ in at if s is not None))
            bare = [s for s, e in at if not any(r["kind"] == "impossible" and s in r["in"] and e in r["on"] for r in feat.rows)]
            beyond = of_cell(vocab, feat, [byid[r] for r in ids], events, states, bare)
            if beyond:
                branch["whole"] = beyond
        out["branches"].append(branch)
    # impossible 행이 근거로 든 문장(번호와 글. 발견 34, 2단계의 바)과, 조건에 적은 경계의 양쪽 값에 탐색이 닿았는가(9절의 경계 줄).
    # 그런 행과 경계가 있을 때만 있는 키다. 탐색하지 않았으면 edges 는 None 이다
    texts = sentence_texts(feat)
    ends = [{"row": r["id"], "since": [{"id": s, "text": texts.get(s, "")} for s in r["since"]]}
            for r in feat.rows if r["kind"] == "impossible"]
    if ends:
        out["impossible"] = ends
    if any(boundary.spots(r.get("guard")) for r in feat.rows if r["kind"] == "transition"):
        out["edges"] = boundary.row_edges(model, rep["order"]) if rep is not None else None
    declared = [nm for nm, d in vocab.defines.items() if d.get("basis") == "type"]
    reached = [nm for nm, d in vocab.defines.items() if d.get("bounds") is not None and d.get("basis") != "type"]
    fields = [f"{k}.{f}" for k, f in vocab.dynamic if (k, f) in vocab.field_types]
    # 결과를 한 번도 셈하지 않은 정의와 인스턴스가 없는 필드의 한계는 도달한 값에서 본 것이 아니다(결정 462). 그런 것이 있을 때만 있는 키다
    empty = [f"정의 {nm}" for nm in reached if shown_by(vocab.defines[nm]["expr"]) != "explored"]
    empty += [f"필드 {k}.{f}" for k, f in vocab.dynamic if (k, f) in vocab.field_types and rep is not None and not world.ents.get(k)]
    out["limits"] = {"declared": declared, "reached": [nm for nm in reached if f"정의 {nm}" not in empty],
                     "fields": [f for f in fields if f"필드 {f}" not in empty], **({"uncomputed": empty} if empty else {})}
    if declared:
        out["since"].append({"places": ["정의 " + ", ".join(declared)], "refs": [], "how": "type"})
    for nm, d in vocab.defines.items():
        refs = since_refs_of(d["expr"])
        if refs:
            out["since"].append({"places": [f"정의 {nm}"], "refs": refs, "how": shown_by(d["expr"])})
    verdict = {}
    out["since"] += row_since(vocab, feat, verdict, opened, shown_by)
    # 부른 함수와 결정표(13-3 의 답 (가), 결정 280). 부르는 것이 있을 때만 키를 둔다(unreached_cells 처럼. 부르지 않는 기능의
    # 출력은 --json 까지 그대로). 담는 자리와 근거는 기능의 check 가 함께 보고, 갈래와 명제는 그 파일의 check 에 기댄다
    units = [d["function"] for nm, d in sorted((getattr(vocab, "functions", None) or {}).items())
             if d.get("function") is not None]
    if units:
        # 승인되지 않은 단위와 그 단위의 열거가 닿지 않는 경계도 함께 올린다(제안 문서 9절의 여덟 가지. 평가 반복 16바퀴의
        # 오류 7, C-61). 승인 기록이 낡은 것은 적지 않는다(PR #212 의 남은 질문 7의 답)
        out["calls"] = [{"name": g.name, "kind": g.KIND, "file": rel(g.path), **hidden(g, world)} for g in units]
        # 부른 단위의 값이 다른 단위의 명제를 since 로 인용하면 그 근거도 따라 올린다(발견 18, 17.7, 2단계의 마). 있을 때만 있는 키다
        for g, c in zip(units, out["calls"]):
            got = sinces(g, world if rep is not None else None)
            if got:
                c["since"] = got
    # 근거 없는 효과: 담는 필드의 한계는 탐색이 도달한 값에서만 본다(결정 111의 1. 효과의 근거는 라의 does).
    # 탐색이 한 번도 내보내지 않은 사건의 효과는 셈한 적이 없으므로 "확인"이라 하지 않는다(not-occurred)
    unbased, quiet = [], []
    senders = row_senders(feat)
    for evn, d in vocab.events.items():
        eff = d.get("effect")
        if not eff:
            continue
        if evn in senders:      # 새 꼴의 행이 내보내는 사건의 효과: 근거는 내보내는 행의 when 이다(결정 169)
            guarded = [r for r in senders[evn] if r["guard"] is not None]
            unraised = rep is not None and evn not in rep["raised"]
            parts = {}      # 그 사건을 한 번도 내보내지 않은 행의 when 은 확인한 근거가 아니다(결정 462)
            for r in guarded:
                how = "not-occurred" if unraised else "explored" if rep is None or (r["id"], evn) in rep["raisers"] else \
                    "not-computed" if r["id"] in rep["reached"] else "not-reached"
                parts.setdefault(how, []).append(r)
            for how, rows in parts.items():
                item = WithReceived(places=[f"사건 {evn} 의 효과"], refs=[f"{feat.table} #{r['id']} 의 when" for r in rows], how=how)
                for r in rows:
                    args = [a["expr"] for s in r["sends"] if s["event"] == evn for a in s.get("args", ())]
                    item.received += [i for i in received_by(r, args, opened) if i not in item.received]
                out["since"].append(item)
            if len(guarded) < len(senders[evn]):    # 조건 없는 행(any)이 내보내면 타입으로 확인되어야 한다
                ok = verdict.get(("effect", evn), False)    # 확인되지 않았으면 닫힘 검사의 no-basis 다(독립 검토)
                out["since"].append({"places": [f"사건 {evn} 의 효과"], "refs": [], "how": "type" if ok else "unbased"})
            continue
        refs = since_refs_of(eff["amount"])
        typed = (eff.get("kind"), eff["field"]) in vocab.field_types
        unraised = rep is not None and evn not in rep["raised"]
        if refs:
            out["since"].append({"places": [f"사건 {evn} 의 효과"], "refs": refs,
                                 "how": "not-occurred" if unraised else "explored"})
        elif typed:
            (quiet if unraised else unbased).append(evn)
    if unbased:
        out["since"].append({"places": [f"사건 {', '.join(unbased)} 의 효과"], "refs": [], "how": "unbased"})
    if quiet:
        out["since"].append({"places": [f"사건 {', '.join(quiet)} 의 효과"], "refs": [], "how": "not-occurred"})
    return out


def new_rows(feat):
    return [r for r in feat.rows if r.get("form") == 2 and r["kind"] == "transition"]


def row_senders(feat):
    """새 꼴의 행이 내보내는 사건마다 그 행들."""
    out = {}
    for r in new_rows(feat):
        for snd in r["sends"]:
            if r not in out.setdefault(snd["event"], []):
                out[snd["event"]].append(r)
    return out


def received_by(r, exprs, opened):
    """행 r 의 조건이나 식 exprs 가 읽는 받은 값의 inputs 항목들. opened 는 {(사건, 값의 이름): 항목}."""
    from .table import free_names
    binds, out = set(r.get("binds") or ()), []
    for e in ([r["guard"]] if r["guard"] is not None else []) + list(exprs) if binds else ():
        for n in free_names(e):
            for evn in r["on"]:
                i = opened.get((evn, n))
                if n in binds and i is not None and i not in out:
                    out.append(i)
    return out


def row_since(vocab, feat, verdict=None, opened=None, shown_by=lambda e, row: "explored"):
    """새 꼴의 행이 담는 값(does 의 새 값, 내보낸 사건의 수 값)의 근거(결정 169). since 가 있으면 탐색이 보고, 없으면
    구간 산술(numeric.row_basis)이 타입으로 확인한 것만 "타입으로 확인"이다. 확인되지 않은 것은 근거 없음이다(닫힘 검사의
    no-basis. 독립 검토: 예전에는 since 가 없으면 모두 타입으로 확인이라 적었다). verdict 에 행의 판정을 모은다. opened 는 받은
    값의 inputs 항목들이다. 탐색으로 확인한 근거는 그 행이 읽는 받은 값이 범위가 연 값일 때만 본 것이므로 함께 적는다(C-61).
    shown_by(식, 행의 번호)는 그 근거를 탐색이 확인했는지의 how 다(결정 462)."""
    from .numeric import row_basis
    from .function import call_names
    verdict = {} if verdict is None else verdict
    typed, unbased, out, calls = [], [], [], []
    for r in new_rows(feat):
        row_basis(vocab, feat, r, verdict)
        where = f"{feat.table} #{r['id']}"
        places = [(f"{where} 의 {u['field']}", u["amount"], u) for u in r["does"]
                  if (vocab.subject, u["field"]) in vocab.field_types]
        places += [(f"{where} 의 {snd['event']}.{a['name']}", a["expr"], a) for snd in r["sends"]
                   for a in snd.get("values", []) if a.get("type") in vocab.types]
        # 수가 아닌 값(열거 값, 예·아니오)을 담는 자리도 함수나 결정표를 부르면 그 단위의 check 에 기댄다고 적는다(PR #203 의
        # 넘길 것 5, C-59). 예전에는 수의 자리만 보아 FreePass(band: BandOf(age: age)) 의 부름을 늘어놓지 않았다
        others = [(f"{where} 의 {u['field']}", u["amount"], u) for u in r["does"]
                  if (vocab.subject, u["field"]) not in vocab.field_types]
        others += [(f"{where} 의 {snd['event']}.{a['name']}", a["expr"], a) for snd in r["sends"]
                   for a in snd.get("values", []) if a.get("type") not in vocab.types]
        if not getattr(vocab, "functions", None):
            others = []
        for name, e, obj in places + others:
            refs = since_refs_of(e)
            called = call_names(vocab, e) if getattr(vocab, "functions", None) else []
            if not called and (name, e, obj) in others:
                continue        # 수가 아닌 값의 자리는 부름이 있을 때만 적는다
            if refs:
                out.append(WithReceived(places=[name], refs=refs, how=shown_by(e, r["id"])))
                out[-1].received = received_by(r, [e], opened or {})
            elif called and (verdict.get(id(obj)) or (name, e, obj) in others):
                # 부른 함수나 결정표의 결과 타입으로 확인한 자리는 그 단위의 check 에 기댄다(13-3 의 답 (가), 사용자가
                # 2026-12-20 에 정함, 결정 280). 예전에는 "타입으로 확인"이라 적었다. 같은 단위들에 기대는 자리를 묶는다
                got = next((x for x in calls if x["calls"] == called), None)
                if got is None:
                    calls.append({"places": [name], "refs": [], "how": "call", "calls": called})
                else:
                    got["places"].append(name)
            elif verdict.get(id(obj)):
                typed.append(name)
            else:
                unbased.append(name)
    return (([{"places": typed, "refs": [], "how": "type"}] if typed else []) + calls
            + ([{"places": unbased, "refs": [], "how": "unbased"}] if unbased else []) + out)


def since_refs_of(e):
    """식 안의 since 근거들(나온 차례, 겹치지 않게)."""
    out = []

    def visit(x):
        if isinstance(x, list):
            for y in x:
                visit(y)
        elif isinstance(x, tuple):
            if x[0] == "since":
                out.extend(r for r in x[2] if r not in out)
            for y in x[1:]:
                visit(y)
    visit(e)
    return out


class WithReceived(dict):
    """reliance 의 branches 와 since 의 항목. 사람용 줄이 쓰는 받은 값(received: 갈래의 조건이나 담는 값이 읽는 inputs 의
    항목들)을 dict 밖에 두어 --json 의 키를 그대로 둔다(평가 반복 15바퀴의 오류 1, C-59. since 는 C-61)."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.received = []


def opened_values(received):
    """갈래 조건이나 담는 값이 읽는 받은 값의 연 값. 범위의 values 줄이 연 값은 '열거한 값', 줄이 없으면 '선언된 전체'다(결정 150)."""
    return ", ".join(f"{i['event']}.{i['name']} 의 " + ("선언된 전체" if i["opened"] == "declared" else "열거한 값")
                     for i in received)


def spread(values):
    """도달한 값들을 짧게: 고르게 떨어지면 '0부터 1000까지 500 간격 3개', 여덟 개 이하면 그 값들, 아니면 양 끝과 개수."""
    if len(values) == 1:
        return str(values[0])
    if not all(isinstance(x, int) for x in values):    # 열거 값, 예·아니오 값(결정 177)은 그 값들을 적는다
        return ", ".join(map(str, values))
    steps = {b - a for a, b in zip(values, values[1:])}
    if len(steps) == 1:
        return f"{values[0]}부터 {values[-1]}까지 {steps.pop()} 간격 {len(values)}개"
    if len(values) <= 8:
        return ", ".join(map(str, values))
    return f"{values[0]}부터 {values[-1]}까지 {len(values)}개"


LABELS = {"가정": "가정      ", "위임": "위임      ", "관할 밖": "관할 밖   ", "넘긴 칸": "넘긴 칸   ",
          "닿지 않은 칸": "닿지 않은 칸 ", "적지 않음": "적지 않음 ",
          "밖의 문장": "밖의 문장  ", "축소": "축소      ", "범위의 끝": "범위의 끝  ", "전수": "전수      ", "겹침·빈틈": "겹침·빈틈  ",
          "타입 한계": "타입 한계  ", "since": "since     ", "impossible": "impossible  ", "경계": "경계      ", "부른 단위": "부른 단위  "}


# 탐색이 한 번도 셈하지 않아 확인하지 않은 근거(since 의 how)의 까닭(결정 462)
NOT_SHOWN = {"not-occurred": "탐색에서 일어나지 않은 사건", "not-reached": "탐색이 그 행에 닿지 않음",
             "not-computed": "탐색이 그 값을 셈한 적이 없음"}


def print_reliance(rel, tr):
    """감사 보고의 "이 단위가 기대는 것"(9절). 예전의 신뢰 목록(tr, --json 의 trust)을 이 묶음의 첫 줄들로
    합쳤다(1단계의 사, PR #169의 남은 질문 (2)의 2)."""
    print("\n이 단위가 기대는 것")
    unexplored = "탐색하지 않음(다시 만든 checked 증거가 없음)"

    def seen(b):
        got = getattr(b, "received", None)
        return "도달한 값과 " + opened_values(got) if got else "도달한 값"

    def print_block(label, lines):
        lines = lines or ["없음"]
        print(f"  {LABELS[label]}{lines[0]}")
        for ln in lines[1:]:
            print(f"            {ln}")
    # 타이머도 이 줄에 적되 타이머라고 밝힌다(결정 443의 4, C-82). --json 의 trust.assumptions 는 번호만 든 전의 꼴이다
    timers = tr.get("timers", ())
    print_block("가정", [", ".join(f"타이머 {i}" if i in timers else i for i in tr["assumptions"])
                       + (f"   (그중 기계가 확인할 수 없는 것: {', '.join(tr['opaque'])})" if tr["opaque"] else "")]
                if tr["assumptions"] else [])
    print_block("위임", [", ".join(tr["delegated"])] if tr["delegated"] else [])
    print_block("관할 밖", [", ".join(tr["outside"])] if tr["outside"] else [])
    print_block("넘긴 칸", [", ".join(f"#{h['row']} → {h['feature']}" for h in tr["handed"])] if tr["handed"] else [])
    if rel.get("unreached_cells"):  # 그런 칸이 있을 때만 적는다(10-1의 답 (나), 결정 254, C-52)
        print_block("닿지 않은 칸", [f"#{u['row']}: " + ", ".join(c["event"] if c["state"] is None
                                                              else f"{c['state']} 에서 {c['event']}" for c in u["cells"])
                                + " (탐색이 닿지 않아 확인하지 않음)" for u in rel["unreached_cells"]])
    print_block("밖의 문장", [", ".join(f"{g['statement']} given {g['given']}" for g in tr["given"]) + " (확인하지 않음)"]
                if tr["given"] else [])
    if rel.get("unwritten"):        # (changes) 필드가 있을 때만 적는다(결정 337, C-64)
        print_block("적지 않음", unwritten_lines(rel["unwritten"]))
    print_block("축소", [f"bound {b['field']}: up to {b['n']}" for b in rel["bounds"]])
    walked = [f"{e['field']}: bound {e['n']} 을(를) 넘은 걸음에서 test 의 무작위 실행 {e['count']}회를 끊음"
              for e in rel.get("walk_edges") or []]
    walked += [f"{e['log']}: {beyond_line(e['count'])}" for e in rel.get("log_edges") or []]   # 결정 188
    if rel["explored"]:
        print_block("범위의 끝", [f"{e['field']}: bound {e['n']} 을(를) 넘는 갱신 {e['count']}곳에서 탐색을 끊음"
                         for e in rel["scope_edges"]] + walked)
    else:
        print_block("범위의 끝", [unexplored] + walked)
    lines = []
    for i in rel["inputs"]:
        vals = ", ".join(map(str, i["values"])) if i["values"] is not None else "없음"
        split = ("표가 이 값을 읽어 탐색은 값마다 가름" if i.get("read")      # C-37 라
                 else "이 값을 읽는 식이 아직 없어 탐색은 값마다 가르지 않음")
        if i["opened"] == "declared":
            lines.append(f"입력 {i['event']}.{i['name']}: 선언된 전체 {vals} (values 줄 없이 엶. {split})")
        else:
            lines.append(f"입력 {i['event']}.{i['name']}: 열거한 값 {vals} ({split})")
    if rel["explored"]:
        lines += [f"상태 {s['field']}: 도달한 값 {spread(s['values'])}" for s in rel["states"]]
    elif rel["limits"]["fields"]:
        lines.append(f"상태: {unexplored}")
    print_block("전수", lines)
    where = "도달한 값에서" if rel["explored"] else unexplored
    # 한 칸의 두 조건이 G 와 not G 의 짝이면 배타와 덮음을 구문으로 안다(C-42, 평가 반복 2바퀴의 발견 14). 새 꼴은 결정 199의
    # 두 짝도 그 꼴로 적는다(C-44). 1단계의 닫힘 검사는 한 칸에 조건 행이 둘 이상이면 이 짝만 받았다
    # 조건 행이 하나뿐인 칸은 짝이 없다. 그 칸은 탐색이 도달한 상태마다 조건이 성립하는지 본다(model 의 step 이
    # 성립하는 행의 수를 센다). 예전에는 이 칸도 "구문으로(G와 not G)"라 적었다(평가 반복 8바퀴의 오류 8, C-49)
    # 2단계의 다(결정 259)부터 한 칸의 조건 행이 구문 짝이 아니어도 받는다(셋 이상의 갈래, 'less than 3' 과 'equals 3' 따위).
    # 그 칸은 탐색이 도달한 값마다 정확히 한 갈래가 성립하는지 본다(branches 의 by 'explored'). 조건 행과 짝인 impossible 행은
    # 조건 행이 하나도 성립하지 않는 경우를 맡고 거기에 닿으면 오류이므로(결정 263) 갈래에 적지 않는다
    # 갈래의 조건이 받은 값을 읽으면 그 값은 범위가 연 값(열거한 값, values 줄이 없으면 선언된 전체)에서만 본다. 그 값을 함께
    # 적는다(평가 반복 15바퀴의 오류 1, C-59). 예전에는 '도달한 값에서'만 적어 받은 값의 근거를 가렸다
    pair = {"yes-no": "X equals yes와 X equals no", "equals-is-not": "A equals V와 A is not V"}

    def basis(b):
        if not rel["explored"] and (len(b["rows"]) == 1 or b.get("by") == "explored"):
            return unexplored
        if b.get("by") == "not-reached":
            return "확인하지 않음(탐색이 그 칸에 닿지 않음)"
        if len(b["rows"]) == 1:
            return f"탐색으로({seen(b)}에서 조건이 늘 성립)"
        return (f"탐색으로({seen(b)}에서 정확히 한 갈래가 성립)" if b.get("by") == "explored"
                else f"구문으로({pair.get(b.get('pair'), 'G와 not G')})")
    print_block("겹침·빈틈", [f"{'·'.join('#' + r for r in b['rows'])}: {ln}" for b in rel["branches"]
                          for ln in [basis(b)] + beyond_lines(b.get("whole"), "행")])
    lim, lines = rel["limits"], []
    if lim["declared"]:
        lines.append(f"정의 {', '.join(lim['declared'])}: 선언된 전체에서(타입으로 확인)")
    if lim["reached"]:
        lines.append(f"정의 {', '.join(lim['reached'])}: {where}")
    if lim["fields"]:
        lines.append(f"필드 {', '.join(lim['fields'])}: {where}")
    if lim.get("uncomputed"):
        lines.append(f"{', '.join(lim['uncomputed'])}: 확인하지 않음({NOT_SHOWN['not-computed']})")
    print_block("타입 한계", lines)
    lines = []
    for s in rel["since"]:
        if s["how"] == "type":
            lines.append(f"{', '.join(s['places'])}: 타입으로 확인")
        elif s["how"] == "call":    # 13-3 의 답 (가), 결정 280
            lines.append(f"{', '.join(s['places'])}: 부른 {', '.join(s['calls'])} 의 check 에 기댐")
        else:
            how = f"탐색으로 확인({seen(s)}에서)" if rel["explored"] else "확인하지 않음"
            if s["how"] in NOT_SHOWN:
                how = f"확인하지 않음({NOT_SHOWN[s['how']]})"
                lines.append(f"{', '.join(s['places'])}: 근거 {', '.join(s['refs']) or '없음'}, {how}")
            elif s["how"] == "unbased":
                lines.append(f"{', '.join(s['places'])}: " + ("근거 없이 " + how if rel["explored"] else "근거 없음, " + how))
            else:
                lines.append(f"{', '.join(s['places'])}: 근거 {', '.join(s['refs'])}, {how}")
    print_block("since", lines)
    if rel.get("impossible"):       # 그런 행이 있을 때만 적는다(2단계의 바, PR #208 의 남은 질문 2)
        print_block("impossible", [f"#{x['row']}: 근거 {s['id']}  {s['text']}".rstrip()
                                   for x in rel["impossible"] for s in x["since"]])
    if "edges" in rel:      # 조건에 적은 경계가 있을 때만 적는다(9절의 경계 줄, 2단계의 바)
        print_block("경계", [unexplored] if rel["edges"] is None else
                    [f"#{e['row']} 의 조건 '{e['cond']}': {reached_text(e)}" for e in rel["edges"]])
    if rel.get("calls"):    # 부른 함수와 결정표가 있을 때만 적는다(13-3 의 답 (가), 결정 280)
        noun = {"function": "함수", "decision": "결정표"}
        print_block("부른 단위", [ln for c in rel["calls"] for ln in hidden_lines(c, noun[c["kind"]])]
                    + [f"{noun[c['kind']]} {c['name']} 의 {s['branch']} 의 since: 근거 {', '.join(s['refs'])}"
                       + (f" 이(가) 성립하는 모든 값에서{resting_on(s)}" if s["how"] == "cited" else
                          ", 확인하지 않음(범위가 연 입력 가운데 이 갈래에 맞는 것이 없음)" if s["how"] == "not-computed" else
                          " 만으로는 보이지 못해 범위가 연 입력에서 본 것(탐색)에 기댐")
                       for c in rel["calls"] for s in c.get("since", ())]
                    + ["담는 자리와 근거는 이 단위의 check 가 함께 보고, 갈래와 명제는 그 파일의 check 에 기댐"])


# ───────────────────────── 명령: audit ─────────────────────────

def run_audit(args):
    if is_unit(args.feature):       # 함수와 결정표(2단계의 마)
        return run_unit_audit(args)
    res = new("audit")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
    except GoetheError as e:
        return failed(res, e)
    shash = hashes(feat, vocab, world)
    # 승인은 장부를 다시 만들기 전에 판정한다. 기록이 깨졌으면 감사는 여기서 오류로 멈춘다.
    approved, record = feat.approval.startswith("approved"), None
    try:
        # 승인이 묶이는 범위(기본 small.world)를 열지 못하면 그 범위 파일의 오류다(C-48 의 독립 검토. 예전에는 Traceback)
        try:
            ahash = approval_hash(feat, vocab, approval_world(args.feature, world.path))
        except GoetheError as e:
            raise e.locate(role="world")
        if approved:
            record = approval_load(args.feature)
        entry = ledger_load(args.feature, feat.name).get(feat.name, {})   # 기능 항목의 꼴은 읽을 때 본다(C-46)
    except GoetheError as e:
        return failed(res, e)
    stale = bool(entry) and entry.get("spec_hash") != shash
    items = {} if stale else entry.get("items", {})
    lpath, fpath = rel(ledger_path(args.feature)), rel(feat.path)
    res.update(feature=feat.name, spec_hash=shash, approval=feat.approval, stale=None, void=None, voids=[],
               verified=[])
    if stale:
        res["stale"] = add(res, diag("ledger-stale", {"file": lpath, "role": "ledger"}))
    void = None   # tested 증거는 구현의 해시에도 묶인다. 구현이 바뀌었으면 무효다.
    if any("tested" in got for got in items.values()):
        void = impl_trouble(args.feature, entry)
    if void:
        res["void"] = add(res, diag("tested-void", {"file": lpath, "role": "ledger"}, reason=void))
        items = {sid: {k: d for k, d in got.items() if k != "tested"} for sid, got in items.items()}
    # 남은 기계 증거는 장부를 믿지 않고 다시 만들어 본다. 다시 만들어진 것만 증거다.
    items = {sid: {k: d for k, d in got.items() if k in ("checked", "tested", "monitored")}
             for sid, got in items.items()}
    try:
        runs = {}
        made, voids, violated, stopped = rerun(args, {} if stale else entry, items, runs)
    except GoetheError as e:
        return failed(res, e)
    for kind, why in voids:
        res["voids"].append(add(res, _void(kind, {"file": lpath, "role": "ledger"}, why)))
    # 위반이 관측된 문장의 monitored 는 다른 로그가 다시 만들었어도 무효다. 위반은 문장이 없어도 감사를 실패시킨다
    for log, findings in violated:
        sids = []
        for f_ in findings:
            sid = (f_.get("location") or {}).get("statement")
            if sid and sid not in sids:
                sids.append(sid)
        for sid in sids:
            made.get(sid, {}).pop("monitored", None)
        which = sids + ([part("monitored-violated", feat.table)]
                        if any(not (f_.get("location") or {}).get("statement") for f_ in findings) else [])
        res["voids"].append(add(res, diag("monitored-violated", {"file": lpath, "role": "ledger"}, log=log,
                                          n=len(findings), which=", ".join(which), statements=sids,
                                          findings=[f_["message"] for f_ in findings])))
    for log, reason in stopped:
        res["voids"].append(add(res, diag("monitored-stopped", {"file": lpath, "role": "ledger"}, log=log, reason=reason)))
    res["verified"] = sorted({k for got in made.values() for k in got})
    items = {sid: {k: d for k, d in got.items() if isinstance(d, str) and d in made.get(sid, {}).get(k, ())}
             for sid, got in items.items()}
    # 표의 문장 칸은 표의 이름이다(reactions 표의 기능도 lifecycle 로 적던 것을 고침, 4바퀴의 오류 5, 1단계의 사)
    sections = [(feat.table, feat.table, feat.lifecycle_requires, feat.section_lines.get(feat.table))]
    sections += [(a["id"], "assumes", a["requires"], a.get("line")) for a in feat.assumptions]
    sections += [(i["id"], "always", i["requires"], i.get("line")) for i in feat.invariants]
    sections += [(w["id"], "within", w["requires"], w.get("line")) for w in feat.within]
    may_assume = {a["id"] for a in feat.assumptions if a["opaque"]}   # guide-ai.md 4절: assumed 는 opaque 가정에만
    res["rows"], unmet, on_trust = [], 0, []
    for sid, sec, req, line in sections:
        got = {k: d for k, d in items.get(sid, {}).items() if k != "assumed"}   # assumed 는 증거가 아니다
        misused = "assumed" in req and sid not in may_assume
        ok = bool(req) and not misused and all(k in got for k in req if k != "assumed")
        status = "unmet" if not ok else "trusted" if "assumed" in req else "met"
        row = {"statement": sid, "requires": sorted(req), "ok": ok, "status": status,
               "evidence": [got[k] for k in sorted(got)], "trusted": sorted(req & {"assumed"}),
               "diagnostic": None}
        where = {"file": fpath, "role": "feature", "section": sec, "line": line,
                 "statement": None if sid == feat.table else sid}
        if not req:     # 요구가 없는 문장은 무엇으로도 확인되지 않는다. 충족으로 치지 않는다
            unmet += 1
            row["diagnostic"] = add(res, diag("requires-empty", where, id=sid))
        elif misused:   # 증거가 있어야 하는 문장을 증거 없이 믿고 넘기지 않는다
            unmet += 1
            row["diagnostic"] = add(res, diag("assumed-not-allowed", where, id=sid,
                                              missing=sorted(k for k in req if k not in got and k != "assumed")))
        elif not ok:
            unmet += 1
            missing = sorted(k for k in req if k not in got and k != "assumed")
            row["diagnostic"] = add(res, unmet_diag(where, sid, missing, runs.get("idle") or {}))
        elif status == "trusted":
            on_trust.append(sid)
        res["rows"].append(row)
    if any("tested" in got for got in items.values()) and runs["tested"].get("unseen"):
        res["unseen"] = runs["tested"]["unseen"]       # 다시 돌린 test 가 견주지 않은 필드. 있을 때만 둔다(결정 430, C-79)
    res["taken_on_trust"] = on_trust
    res["unmet"] = unmet
    handed = [(r["id"], r["handler"]) for r in feat.rows if r["kind"] == "handled"]
    res["trust"] = {
        # 타이머도 환경에 거는 약속이다. 예전에는 빼고 "없음" 이라 적었다(평가 반복 22바퀴의 오류 3, C-79)
        "assumptions": [c["id"] for c in feat.assumptions + feat.timers],
        **({"timers": [t["id"] for t in feat.timers]} if feat.timers else {}),
        "opaque": [a["id"] for a in feat.assumptions if a["opaque"]],
        "delegated": [d["id"] for d in feat.delegated], "outside": [d["id"] for d in feat.outside],
        "handed": [{"row": i, "feature": h} for i, h in handed],
        "given": [{"statement": i["id"], "given": i["given"]} for i in feat.invariants if i["given"]]}
    # 단위가 기대는 것(9절, C-37 다). 탐색은 다시 만든 checked 와 같은 상한으로 한다
    run = entry.get("checked_run") if not stale else None
    max_states = run.get("max_states") if isinstance(run, dict) and "checked" in res["verified"] else None
    try:
        res["reliance"] = reliance(vocab, feat, world, max_states, runs.get("tested"), runs.get("log_edges"))
    except GoetheError as e:
        return failed(res, e)
    # 기능이 함수를 부르면(C-54 가) 그 함수 파일도 해시에 든다(ledger.approval_hash). 글에 적는다
    # 부르는 것에 결정표가 있으면 결정표도 적는다(C-54 나, 독립 검토 INT-3)
    called = list((getattr(vocab, "functions", None) or {}).values())
    form = "decisions" if any(c["function"].KIND == "decision" for c in called) else "functions" if called else None
    approvals(res, args.feature, {"file": fpath, "role": "feature", "line": None}, approved, record, ahash, form)
    return finish(res, 1 if (unmet or violated or stopped or not res["approved"] or res["approval_stale"]) else 0)


def print_audit(res):
    if "unit" in res:
        return print_unit_audit(res)
    if "feature" not in res:
        return
    print(f"감사 보고: {res['feature']}   진술 해시 {res['spec_hash']}   {res['approval']}")
    for d in [res["stale"], res["void"]] + res["voids"]:
        if d:
            print(f"  {d['label']}  {d['message']}")
            for m in d["params"].get("findings", []) if d["code"] == "monitored-violated" else []:
                print(f"        {m}")
    print(f"\n  {'문장':<8}{'요구':<18}{'상태':<4}달성한 증거")
    for r in res["rows"]:
        shown = "; ".join(r["evidence"]) or ("증거 없음" if r["status"] == "trusted" else "없음")
        state = {"met": "충족", "trusted": "신뢰", "unmet": "미달"}[r["status"]]
        print(f"  {r['statement']:<10}{', '.join(r['requires']) or '-':<20}{state}  [{shown}]")
    if "unseen" in res:
        print(f"  견주지 않음: {', '.join(res['unseen'])} 은(는) state 줄에 없고 구현이 돌려주지 않아 test 가 견주지 않았습니다")
    empty = [r["diagnostic"] for r in res["rows"]
             if r["diagnostic"] and (r["diagnostic"]["code"] in ("requires-empty", "assumed-not-allowed") or explained(r["diagnostic"]))]
    if empty:
        print()
    for d in empty:
        print(f"  {d['label']}  {d['message']}")
    if "reliance" in res:
        print_reliance(res["reliance"], res["trust"])
    for key in ("unapproved", "unbound", "approval_stale"):
        if res[key]:
            print(f"\n  {res[key]['label']}  {res[key]['message']}")
    if res["exit"]:
        why = [f"요구 증거 미달 {res['unmet']}건."] if res["unmet"] else []
        seen = sum(1 for d in res["voids"] if d["code"] == "monitored-violated")
        why += [f"기록된 로그 {seen}개에서 위반이 관측되었습니다."] if seen else []
        cut = sum(1 for d in res["voids"] if d["code"] == "monitored-stopped")
        why += [f"기록된 로그 {cut}개를 끝까지 다시 대조하지 못했습니다."] if cut else []
        why += ["승인되지 않은 진술입니다."] if res["unapproved"] else []
        why += ["승인 뒤에 진술이 바뀌었습니다."] if res["approval_stale"] else []
        print(f"\n결과: 실패. {' '.join(why)}")
    elif res["taken_on_trust"]:
        t, n = res["taken_on_trust"], len(res["rows"])
        print(f"\n결과: 통과. 문장 {n}개 가운데 {n - len(t)}개가 요구한 증거를 갖췄고, "
              f"{len(t)}개({', '.join(t)})는 증거 없이 신뢰합니다.")
    else:
        print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")
