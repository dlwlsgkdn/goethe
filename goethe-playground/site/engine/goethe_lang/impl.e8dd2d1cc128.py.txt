# -*- coding: utf-8 -*-
"""구현 대조(명령 test): 진술의 모델과 구현을 같은 사건열로 돌려 출력과 관찰 상태를 견준다.

도달 가능한 모든 상태에서 모든 사건을 넣어 보고(전수 대조), 무작위 실행을 더한다.
구현은 Service(world), handle(사건, 인스턴스), observe() 세 접점을 가진 Python 클래스다.
접점의 꼴은 guide-ai.md 7절에 있다. 주문 접수의 예전 꼴(world["orders"], order_state, reserved)도 받는다.
값을 싣는 사건(C-37 마)은 handle(사건, 인스턴스, 이름=값, …)으로 넣고, 구현은 그런 사건을 끝에 {이름: 값} 사전을 붙여
돌려준다. 받은 사건의 값은 표가 읽지 않는 것까지 모두 넣으며, 전수 대조는 그 값의 모든 조합을 넣어 본다.

구현(남이 쓴 코드)은 별도 프로세스(implhost.py)와 임시 폴더에서 시간 제한을 두고 돌린다(작업 문서 §2의 9,
C-20 비교, 발견 7). 이 프로세스는 구현이 돌려준 출력만 데이터로 받아 진술과 견주므로, 구현이 검사기의 함수를
바꿔치기하거나 결과를 꾸며 찍어도 판정에 닿지 못한다. 사건을 처리하다 예외를 내거나 프로세스가 끝난 구현은
그 시나리오의 불일치로 보고한다.

--impl 이 Python 이 불러올 확장자(.py, .pyc 따위. adapter.is_adapter)로 끝나지 않는 파일이면 어댑터 프로그램이다(C-18).
그 프로세스와는 어댑터 프로토콜 jsonl 2 로 기록 형식 2판의 줄을 주고받고(adapter.py, docs/adapter-protocol.md), 내보낸
사건은 로그 감시처럼 대상만 정한 출력과도 견주며, 관찰한 값은 꼴까지 견준다(수는 정수, 그 밖은 이름. 결정 193).
프로토콜을 어긴 답은 그 시나리오의 불일치다.
"""
import json
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from itertools import product

from .adapter import HostDied, is_adapter
from . import adapter
from .closure import closure
from .errors import GoetheError, WDViolation
from .ledger import RUN_MAX, hashes, impl_hash, ledger_path, ledger_record, short_run
from .explore import exploration_problems, explore, failing_examples, untested_notes
from .fmt import SKIPPED, Thing, describe, fmt_em, fmt_ems, fmt_trace, json_text, skipped_line
from .function import is_unit
from .ir import NV, NumType, args_of, step_of
from .lint import check_example_orders, check_world_stocks, load
from .model import Model, in_type, item_entities, placed, safe_step
from .registry import diag, guard_count, part
from .result import add, failed, finish, new, warn
from .syntax import need_file, rel


HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "implhost.py")
IMPL_TIMEOUT = 600   # 초. 구현의 프로세스가 대조를 끝내야 하는 시간
CHUNK = 2000         # 한 번에 보내는 전수 대조의 건수
WALK_CHUNK = 200     # 한 번에 보내는 무작위 실행의 수
OBJECT = "\0object"  # implhost.OBJECT. 그 스크립트는 패키지를 가져오지 않으므로 따로 적는다


def thing(d):
    """implhost 가 객체 대신 보낸 사전이면 Thing, 아니면 그대로(json.loads 의 object_hook)."""
    return Thing(d[OBJECT]) if d.keys() == {OBJECT} else d


class ImplProcess:
    """구현을 불러 둔 별도 프로세스 하나. request() 로 줄 하나를 보내고 답 하나를 받는다.

    어댑터처럼 새 프로세스 그룹으로 띄운다(adapter.Channel). 그래서 close 가 구현이 띄운 자식 프로세스들까지 함께 끝낸다.
    예전에는 시간 제한에 걸려 끝낸 뒤에도 handle 이 띄운 자식이 남았다(PR #185 가 넘긴 결함, 평가 반복 9바퀴의 오류 11, C-50).
    검사기가 끝나거나 SIGTERM, SIGHUP 을 받으면 어댑터처럼 남은 것을 끝낸다(adapter.end_live). 답은 이 클래스의 읽는
    스레드가 어댑터와 같은 읽기(adapter.Channel.line)로 받는다. 그래서 구현이 fork 한 자식이나 setsid 로 그룹을 벗어난 자식이
    답의 관을 쥐고 남아도 구현의 프로세스가 끝난 것을 곧 알아채고, close 가 그 자식을 기다리지 않는다. 예전에는 표준 출력을
    직접 읽어 앞의 것은 시간 제한(IMPL_TIMEOUT)까지 기다렸고 뒤의 것은 명령이 끝나지 않았으며, close 가 읽는 중인 관을 닫아
    드물게 읽는 스레드가 예외를 냈다(평가 반복 10바퀴의 오류 5, C-52)."""

    def __init__(self, impl_path, deadline, unit=None):
        self.deadline = deadline
        # implhost.py 가 자기 폴더(goethe_lang/)를 sys.path 에서 빼므로 구현의 import 가 검사기의 모듈에 걸리지 않는다.
        # PYTHONPATH 와 사용자 site-packages 는 예전(같은 프로세스)처럼 구현에 닿는다
        # unit 은 함수나 결정표의 이름이다(2단계의 마, fn_impl). 있으면 Service 대신 그 이름의 함수를 부른다
        argv = [sys.executable, "-B", "-X", "utf8", HOST, os.path.abspath(impl_path)] + ([unit] if unit else [])
        try:
            self.ch = adapter.Channel(HOST, argv=argv, prefix="goethe-impl-")
        except Exception as e:   # noqa: BLE001 — 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)
            raise GoetheError("impl-process", detail=f"{type(e).__name__}: {e}")
        self.p, self.work = self.ch.p, self.ch.work
        self.lines = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:     # 표준 출력이 닫혔거나, 구현의 프로세스가 끝나고 남은 답이 없거나, close 가 치웠으면 None
            line = self.ch.line()
            if line is None:
                break
            self.lines.put(line)
        self.lines.put(None)

    def request(self, msg=None):
        if msg is not None:
            self.post(msg)
        return self.receive()

    def post(self, msg):
        self.ch.send(msg)   # 프로세스가 이미 끝났으면 받을 때 답이 없는 것으로 드러난다. close 가 치운 뒤에는 쓰지 않는다

    def receive(self):
        """다음 답. 걸음마다 바로 보낸 답(live)은 모아 두었다가, 프로세스가 끝나면 HostDied 에 싣는다."""
        done, out = None, ""
        while True:
            try:
                reply = self._receive()
            except HostDied as e:
                raise HostDied(e.code, done=done, out=out)
            if "step" not in reply:
                return reply
            if reply["step"] is None:       # 시나리오를 시작했다
                done = []
            else:
                done.append(reply["step"])
            out += reply.get("out", "")

    def _receive(self):
        try:
            line = self.lines.get(timeout=max(self.deadline - time.monotonic(), 0.001))
        except queue.Empty:
            self.close()
            raise GoetheError("impl-timeout", seconds=IMPL_TIMEOUT)
        if line is None:    # 끝난 프로세스의 종료 코드. 표준 출력만 닫고 살아 있으면 시간 제한까지 기다린다(어댑터의 Session.reply)
            try:
                code = self.p.wait(timeout=max(self.deadline - time.monotonic(), 0.001))
            except subprocess.TimeoutExpired:
                self.close()
                raise GoetheError("impl-timeout", seconds=IMPL_TIMEOUT)
            raise HostDied(code)
        try:
            reply = json.loads(line.decode("utf-8"), object_hook=thing)
        except (ValueError, RecursionError):
            reply = None
        if not isinstance(reply, dict):   # 구현이 답의 통로에 다른 것을 썼다
            self.close()
            raise HostDied(None)
        return reply

    def close(self):
        """구현의 프로세스와 그 자식들(같은 프로세스 그룹)을 끝내고 작업 폴더를 지운다. 두 번째부터는 아무것도 하지 않는다."""
        self.ch.close()


def start_impl(path, wd, deadline, model, first=True):
    """구현을 불러 둔 프로세스와 불러올 때 찍은 글. 불러오지 못하면 GoetheError(impl-load). 어댑터 프로그램(Python 이 불러올
    확장자가 아닌 파일. adapter.is_adapter)은 adapter.start 가 띄운다(C-18). first 는 이 대조에서 처음 불러오는가다. 끝난 뒤
    다시 띄울 때(Runner.send)는 이미 한 번 불러와 돌았으므로 불러오는 동안의 시간 제한에 어댑터의 안내를 붙이지 않는다."""
    if is_adapter(path):
        return adapter.start(path, wd, deadline, model, IMPL_TIMEOUT)
    host = ImplProcess(path, deadline)
    at = {"file": rel(path), "role": "impl"}
    try:
        try:
            first = host.request()
        except GoetheError as e:
            if e.code != "impl-timeout" or not first:
                raise
            # 불러오는 동안 걸린 시간 제한(평가 반복 9바퀴의 오류 10, C-50). 이름이 .py 로 끝나는 어댑터 프로그램이면 그렇다
            raise GoetheError("impl-timeout", at, seconds=IMPL_TIMEOUT, form="loading", path=rel(path)) from None
        if not first.get("loaded"):
            raise GoetheError("impl-load", at, path=rel(path),
                              detail=f"{first.get('exception')}: {first.get('detail')}")
        host.request({"world": wd})
    except HostDied as e:
        host.close()
        raise GoetheError("impl-load", at, path=rel(path), detail=part("test-mismatch", "exited", status=e.code))
    except BaseException:       # 시간 제한, Ctrl-C 따위에도 띄운 프로세스와 그 자식들을 끝낸다
        host.close()
        raise
    return host, first.get("out", "")


def world_dict(vocab, world):
    """구현에 넘기는 범위. entities 는 범위 파일에 적힌 값 그대로이고, 목록 필드는 (값, 값) 항목의 목록이다."""
    ents = {}
    for kind, recs in world.ents.items():
        ent = vocab.entities[kind]
        lst = ent.list_field()
        ents[kind] = {}
        for i, rec in recs.items():
            d = dict(rec["fields"])
            if lst:
                d[lst] = list(rec["items"])
            ents[kind][i] = d
    return {"stocks": dict(world.stocks), "orders": {o: list(l) for o, l in world.orders.items()},
            "entities": ents}


BAD = object()      # 진술의 어떤 사건이나 값과도 같지 않은 것의 표지: 값을 싣는 사건을 정해진 꼴로 돌려주지 않은 출력, 수가 아닌 예·아니오 값과 실수,
                    # 수나 글이 아닌 객체


def frozen(x):
    """구현이 JSON 으로 돌려준 값을 셀 수 있는 꼴로. 목록은 튜플로, 사전은 (열쇠, 값)의 튜플로 바꾼다. 예·아니오 값과 실수와 객체(Thing)는 표지를 붙인다. 진술이 내보내는
    수는 정수인데 Python 에서는 True 가 1 과, 2.0 이 2 와 같아, 목록의 항목의 수로 돌려준 것이 맞음이었다(결정 193, 208, 평가 반복 55바퀴의 55-1)."""
    if isinstance(x, (bool, float, Thing)):
        return BAD, x
    if isinstance(x, list):
        return tuple(frozen(y) for y in x)
    if isinstance(x, dict):
        return tuple(sorted((str(k), frozen(v)) for k, v in x.items()))
    return x


def value_decls(model):
    """값을 싣는 사건마다 [(값의 이름, "number" 나 "word")](선언의 차례). 구현의 출력을 진술의 사건과 견줄 때 쓴다.
    값을 읽거나 싣는 기능(model.valued)만 새 접점으로 견주고, 그 밖의 기능은 예전처럼 돌려준 꼴 그대로 견준다(빈 사전.
    고치기 전의 검사기가 받던 기능의 판정을 바꾸지 않음, 독립 검토)."""
    out = {}
    for evn in getattr(model.vocab, "events", {}) if model.vocab.grammar == 2 and model.valued else ():
        decl = model.declared(evn)
        if decl:
            out[evn] = [(d["name"], "number" if isinstance(model.vocab.types.get(d["type"]), NumType) else "word")
                        for d in decl]
    return out


def named(x, decl):
    """값을 싣는 사건 하나(구현이 돌려준 목록이나 튜플)를 진술의 사건 꼴로. 끝의 사전이 선언한 값을 모두, 그 이름만 싣고
    수는 정수(예·아니오 값과 실수는 아님), 그 밖(열거, 예·아니오)은 값의 이름(글)이어야 한다(결정 193, 194). 아니면 None."""
    if len(x) < 2 or not isinstance(x[-1], dict) or set(x[-1]) != {n for n, _ in decl}:
        return None
    vals = []
    for n, kind in decl:
        v = x[-1][n]
        ok = isinstance(v, int) and not isinstance(v, bool) if kind == "number" else isinstance(v, str) and not isinstance(v, Thing)
        if not ok:
            return None
        vals.append(NV(n, v))
    return tuple(frozen(y) for y in x[:-1]) + tuple(vals)


def emitted(got, decls=None):
    """구현이 내보낸 사건들을 진술의 사건(튜플)과 견줄 꼴로. 사건의 값에 목록이나 사전을 실어도 멈추지 않고 어긋남이
    된다(진술의 사건은 싣지 않음). 예전에는 Counter 가 목록을 셀 수 없어 TypeError 로 멈췄다(평가 반복 3바퀴의 멈춤 다).
    목록이 아닌 사건은 글과 사전이면 예전처럼 글자나 열쇠로 나누고, 수 따위(예전에는 TypeError)는 그 값 하나로 본다.
    decls(value_decls) 의 사건, 곧 값을 싣는 사건은 끝의 {이름: 값} 사전을 NV 로 바꾸고, 그 사전의 꼴이 틀리면 어긋남이다
    (C-37 마). 끝에 사전이 없고 글과 수만 실었으면 돌려준 꼴 그대로다. 진술이 값을 정해 내보내면 어긋나고, 대상만 정해 내보내면(여섯 열의 행,
    if broken 의 경보) 선언된 인자와 값을 모두 실었을 때 맞는다(same, short. 독립 검토)."""
    out = []
    for x in got:
        if isinstance(x, (list, tuple)):
            decl = (decls or {}).get(x[0]) if x and isinstance(x[0], str) else None
            # 목록이나 튜플을 실은 것은 NV(이름 붙은 튜플)와 같다고 셈될 수 있어 사전이 없어도 어긋남으로 둔다
            if decl is not None and any(isinstance(y, (list, tuple, dict)) for y in x[1:]):
                out.append(named(x, decl) or (BAD, frozen(x)))
            else:
                out.append(tuple(frozen(y) for y in x))
        elif isinstance(x, (str, dict)) and not isinstance(x, Thing):
            out.append(tuple(x))
        else:
            out.append((frozen(x),))
    return out


NUMERAL = re.compile(r"-?\d+")
PLAIN = re.compile(r'[^\s,():"]+')      # 그대로 적어도 한 자리의 이름으로 읽히는 글


def told(v, kind):
    """구현이 돌려준 값 v 의 글. kind 는 그 자리의 타입이 수면 "number", 이름이면 "word" 다. 꼴이 맞으면 그대로, 아니면 JSON 으로 적어 글로
    돌려준 수 "2" 와 2 를 가른다. 이름의 자리에 온 수는 JSON 으로도 이름 7 과 같은 글이라 '수 7' 로 적는다(평가 반복 54바퀴의 54-3). True, False, None
    도 열거 값의 이름 true, false, null 과 같은 글이라 함수의 결과처럼 'True (수나 글이 아닌 객체)' 로 적는다(55바퀴의 55-3).
    타입을 모르는 자리(kind 가 없음. 선언과 자리의 수가 다름)는 돌려준 글 그대로이고, 수로 읽히는 글만 따옴표를 붙인다. 쉼표나 빈칸이 든 글
    ('Large, 2')은 두 자리로 읽히므로 어느 자리에서든 JSON 이다. 수나 글이 아닌 객체(Thing)는 어느 자리에서든 그렇다고 적는다."""
    if isinstance(v, Thing):
        return str(v)
    number = isinstance(v, int) and not isinstance(v, bool)
    if kind == "number":
        return str(v) if number else json_text(v)
    if kind == "word":
        if isinstance(v, str):
            return v if PLAIN.fullmatch(v) else json_text(v)
        if isinstance(v, bool) or v is None:
            return part("test-mismatch", "object", text=v)
        return f"수 {json_text(v)}" if isinstance(v, (int, float)) else json_text(v)
    return json_text(v) if isinstance(v, str) and (NUMERAL.fullmatch(v) or not PLAIN.fullmatch(v)) else str(v)


def place_kinds(model, evn, n):
    """사건 evn 의 이름 뒤 n 자리(대상의 인스턴스, 다른 엔티티의 이름이나 목록의 항목의 필드들)마다 그 타입의 "number" 나 "word"(told). 선언과
    자리의 수가 맞지 않으면 대상 뒤는 모두 None 이다. 목록의 항목이기도 한 엔티티는 이름 하나이거나 항목이라(결정 488), 자리의 수가 맞는
    꼴끼리 갈리는 자리도 None 이다."""
    vocab, items = model.vocab, item_entities(model.vocab)
    others = [e for e in map(vocab.names.lookups.get, (vocab.events.get(evn) or {}).get("params", ())) if e != vocab.subject]
    found = []
    for forms in product(*[(True, False) if e in items else (False,) for e in others]):
        kinds = [k for e, item in zip(others, forms)
                 for k in (["number" if sp[0] == "num" else "word" for _, sp in vocab.entities[e].fields] if item else ["word"])]
        if len(kinds) == n - 1:
            found.append(kinds)
    return ["word"] + ([ks[0] if len(set(ks)) == 1 else None for ks in zip(*found)] if found else [None] * (n - 1))


def shown(got, model, decls=None, want=()):
    """불일치의 글에 적을 구현의 사건들(fmt_ems 의 꼴). 실은 값은 구현이 돌려준 꼴 그대로 적고, 사건의 꼴이 아닌 것(수, 빈
    목록 따위)은 JSON 으로 적는다(예전에는 빈 목록에서 IndexError). 값을 싣는 사건의 끝 사전은 '이름: 값' 으로 적는다.
    값과 인스턴스와 목록의 항목의 필드는 그 자리의 타입에 꼴이 맞으면 그대로, 아니면 갈라 적는다(told). 예전에는 사건의 값만 갈라, 항목의 수를
    글 '2' 로 돌려주면 진술이 요구하는 것과 구현이 한 것이 같은 글이었다(평가 반복 54바퀴의 54-3). want 는 그 걸음에 진술이 요구하는 사건들이다. 그래도
    두 글이 같으면(타입을 모르는 자리, 사건의 이름이나 사전의 열쇠에 쉼표나 괄호를 넣은 것) 돌려준 것을 통째로 JSON 으로 적는다(55바퀴의 55-3)."""
    def one(x):
        t = tuple(x) if isinstance(x, (list, tuple, str, dict)) and not isinstance(x, Thing) else ()
        if len(t) > 1 and isinstance(x, (list, tuple)) and isinstance(t[0], str):
            tail = ()
            if isinstance(t[-1], dict) and t[0] in (decls or {}):
                kinds = dict(decls[t[0]])
                t, tail = t[:-1], tuple(f"{k}: {told(v, kinds[k]) if k in kinds else json_text(v)}" for k, v in t[-1].items())
            t = t[:1] + tuple(told(v, k) for v, k in zip(t[1:], place_kinds(model, t[0], len(t) - 1))) + tail
        return fmt_em(t) if t else json_text(x)
    text = ", ".join(sorted(one(x) for x in got)) or "nothing"
    return text if text != fmt_ems(want) else ", ".join(sorted(json_text(x) for x in got))


def short(model, g):
    """구현의 출력 g(emitted 의 꼴)가 어휘에 선언된 사건의 온전한 꼴(사건, 인스턴스, 다른 엔티티의 이름이나 목록의 항목의
    필드 값…, NV(이름, 값)…)이고 그 꼴이 (사건, 인스턴스)보다 길면 (사건, 인스턴스), 아니면 None. 기록 형식 2판의 줄이
    args 의 키와 꼴을 갖추어야 (사건, 인스턴스)로도 견주는 것(monitor 의 Reader.sent)과 같다. 선언에 없는 인자나 값을 더
    실은 것은 맞지 않는다(독립 검토의 두 번째 바퀴). 다른 엔티티 인자는 범위의 그 엔티티의 인스턴스이고 값과 항목의 필드는 그 타입의
    값이어야 한다(Reader.check_rest 와 같음, 1단계의 사, 결정 491). 첫 엔티티 인자가 대상이 아니거나 엔티티 인자가 없는 사건(2판이
    아직 읽지 않는 사건. Reader.sent 의 out-params)은 물러서지 않고 진술의 꼴 그대로 견준다."""
    if not (isinstance(g, tuple) and len(g) > 2 and isinstance(g[0], str)):
        return None
    vocab = model.vocab
    d = (getattr(vocab, "events", None) or {}).get(g[0])
    if not isinstance(d, dict):
        return None
    params, values = d.get("params", []), d.get("values", [])
    if not params or vocab.names.lookups.get(params[0]) != vocab.subject or len(g) < 2 + len(values) or not isinstance(g[1], str):
        return None
    vals = g[len(g) - len(values):]
    if placed(vocab, model.world, g[0], g[2:len(g) - len(values)]) is None:
        return None
    if [v.name if isinstance(v, NV) else None for v in vals] != [x["name"] for x in values]:
        return None
    if not all(in_type(vocab, x["type"], v.value) for x, v in zip(values, vals)):
        return None
    return g[:2]


def same(model, want, got, always=False):
    """구현의 출력(got, emitted 의 꼴)이 진술의 출력(want, Counter)과 같은가. 값을 읽거나 싣는 기능(model.valued)에서는
    진술이 대상만 정해 내보내는 사건(if broken 의 경보. 모델은 (사건, 인스턴스)만 내보냄)을 구현이 선언된 인자와 값을
    모두 실어 돌려주어도(short) 사건과 대상으로 견준다. 기록 형식 2판의 로그(monitor)와 같다. 그 밖의 기능은 예전처럼
    돌려준 꼴 그대로 견준다(새 꼴의 기능을 모두 새 접점으로 할지는 1단계의 사의 PR의 남은 질문)."""
    if want == Counter(got):
        return True
    if not (model.valued or always):
        return False
    left, extra = unmatched(model, want, got, True)
    return not extra and not left


def unmatched(model, want, got, loose):
    """진술의 출력 want(Counter)와 구현의 출력 got 을 짝지은 뒤에 남는 것: (구현이 내지 않은 것(Counter), 진술에 없는 것의 목록).
    loose 가 참이면 대상만 정한 출력과도 짝짓는다(short)."""
    left, rest, extra = Counter(want), [], []
    for g in got:
        if left[g] > 0:
            left[g] -= 1
        else:
            rest.append(g)
    for g in rest:
        s = short(model, g) if loose else None
        if s is None or left[s] <= 0:
            extra.append(g)
        else:
            left[s] -= 1
    return +left, extra


DEEP = 50     # typed 가 들어가는 깊이. 진술의 값은 이보다 얕으므로 더 깊은 값은 어떤 기대와도 다르다


def typed(x, depth=0):
    """값을 그 꼴과 함께 견줄 꼴로. 1 과 1.0 과 true, 글 "1" 과 수 1 을 가른다(어댑터의 관찰. 결정 193의 꼴, C-18).
    DEEP 보다 깊이 겹친 값은 그 자체로만 같다(어댑터가 돌려준 깊은 JSON 에 검사기가 멈추지 않게)."""
    if depth > DEEP:
        return ("deep", id(x))
    if isinstance(x, bool):
        return ("bool", x)
    if isinstance(x, (int, float, str)):
        return (type(x).__name__, x)
    if isinstance(x, dict):
        return ("dict", tuple(sorted((str(k), typed(v, depth + 1)) for k, v in x.items())))
    if isinstance(x, (list, tuple)):
        return ("list", tuple(typed(v, depth + 1) for v in x))
    return (type(x).__name__, repr(x))


def shown_value(x, as_json=False):
    """불일치의 글에 적는 관찰한 값. 너무 깊이 겹쳐 글로 옮기지 못하면 줄임표다. as_json 이면 어댑터가 보낸 값이라 JSON 의
    표기다({"c1": 1.0}, true, null. 평가 반복 9바퀴의 오류 6, C-50. 예전에는 Python 의 표기였다)."""
    try:
        return json.dumps(x, ensure_ascii=False) if as_json else str(x)
    except (RecursionError, ValueError, TypeError):
        return "…"


def watched(model, st, records=False):
    """상태 st 에서 견줄 것: ({인스턴스: 상태}, {"<엔티티>.<필드>": {인스턴스: 값}}). 모형이 따라가는 필드(Model.observe)에, observes 의 state
    줄에 적었지만 이 기능의 행도 어휘의 효과도 바꾸지 않는 필드를 더한다. 그 값은 범위의 값 그대로여야 한다(결정 427, 429). 예전에는 그런
    필드 가운데 어휘에 (changes) 가 없는 것을 말없이 견주지 않았다(평가 반복 22바퀴의 오류 1, C-79)."""
    states, dyn = model.observe(st)
    for name in model.f.observed_state:
        kind, dot, field = name.partition(".")      # state : none 의 none 에는 점이 없다
        if dot and name not in dyn and (kind, field) != (model.subject, model.state_field):
            dyn[name] = {i: held(model, st, (kind, i), field, records) for i in model.world.ents.get(kind, {})}
    return states, dyn


def expected_of(model, states, dyn):
    """watched 의 둘을 observe() 의 열쇠 하나로 묶은 {"<엔티티>.<필드>": {인스턴스: 값}}. reactions 표(상태 없는 feature)에는 상태 필드가
    없다(독립 검토)."""
    return dyn if model.state_field is None else {**dyn, f"{model.subject}.{model.state_field}": states}


def held(model, st, ent, field, records):
    """개체 ent 의 필드의 값을 구현이 observe() 로 돌려주는 꼴로. 목록 필드는 범위로 받은 꼴 그대로다: Python 클래스는 [이름, 수]의 목록
    (world_dict 의 짝이 JSON 을 거친 것), 어댑터(records)는 항목의 필드를 이름으로 가진 사전의 목록(adapter.world_of)이다."""
    spec = model.vocab.entities[ent[0]].spec(field)
    if spec[0] != "list":
        return model.field(st, ent, field)
    names = [nm for nm, _ in model.vocab.entities[spec[1]].fields]
    return [dict(zip(names, x)) if records else list(x) for x in model.world.ents[ent[0]][ent[1]]["items"]]


def unseen(model, dyn, obs, records):
    """observe() 가 돌려주지 않았고 state 줄에도 없어 견주지 않는 필드들(결정 427, C-78). 꼭 돌려줘야 하는 것은 state 줄의 필드만이다. 예전에는
    이 기능이 내보내지 않는 사건의 효과가 바꾸는 필드도 없으면 불일치였다."""
    main = [] if model.state_field is None else [f"{model.subject}.{model.state_field}"]
    have = set(obs)
    if "order_state" in obs and not records:      # 예전 꼴: 생애 주기 대상의 상태와 재고의 reserved
        have |= {*main, "Stock.reserved"} if "reserved" in obs else set(main)
    return {k for k in main + list(dyn) if k not in have and k not in model.f.observed_state}


def moved(model, pre, o, obs, records):
    """내보낸 사건이 다른 걸음의 글에 붙이는, 구현의 observe() 가 돌려준 상태. 진술이 요구하는 것의 글(fmt.describe)과 같은 꼴로
    앞 상태 pre 에서 바뀐 것을 적는다(평가 반복 18바퀴의 오류 4, C-66. 예전에는 내보낸 사건만 적어, 구현이 상태를 바꾼 것이
    보이지 않았다). 앞 상태는 진술의 것이다. 구현은 그 앞의 걸음까지 진술과 맞았다. 대상의 상태는 그대로여도 적는다."""
    states, dyn = watched(model, pre, records)
    main = f"{model.subject}.{model.state_field}"
    was = dict(dyn) if model.state_field is None else {main: states, **dyn}
    if not was:
        return []
    if not isinstance(obs, dict):
        return [f"observe() {json_text(obs)}"]
    if "order_state" in obs and not records:      # 예전 꼴: 생애 주기 대상의 상태와 재고의 reserved
        obs = {**obs, main: obs["order_state"], **({"Stock.reserved": obs["reserved"]} if "reserved" in obs else {})}
    out, loose = [], unseen(model, dyn, obs, records)
    for key, old in was.items():
        if key in loose:
            continue
        kind, _, field = key.partition(".")
        new = obs.get(key)
        if key not in obs:
            out.append(f"observe() 에 {key} 없음")
        elif not isinstance(new, dict) or set(new) != set(old):
            out.append(f"{key} {shown_value(new, records)}")
        else:
            for i in sorted(old, key=lambda i: i != o):     # 사건의 대상을 먼저 적는다
                mine = kind == model.subject and i == o
                if key == main and mine or (typed(new[i]) != typed(old[i]) if records else new[i] != old[i]):
                    name = "" if key == main and mine else f"{field} " if mine else f"{i}.{field} "
                    # 글 "2" 와 수 2, 이름 true 와 True 를 가른다(54-3, 55-3). 수의 자리에 온 글이 아닌 것은 이미 갈린다
                    kind = "word" if isinstance(old[i], str) else "number" if isinstance(new[i], str) else None
                    value = shown_value(new[i], records) if records or kind is None else told(new[i], kind)
                    out.append(f"{name}{old[i]} → {value}")
    return out


def compare(model, r, got, obs, cache=None, records=False, pre=None):
    """구현의 출력(got, obs)이 진술의 걸음 r 과 다르면 그 다름의 글, 같으면 None. cache 는 r 마다의 기대를 모은다.
    pre 는 그 걸음의 (앞 상태, 인스턴스)다. 주면 내보낸 사건이 다를 때 구현이 바꾼 상태도 함께 적는다(moved).
    records 가 참이면 어댑터의 출력이다(C-18): got 은 내보낸 사건의 줄을 진술의 사건 꼴로 읽은 것(adapter.out_records)
    이고, 로그 감시처럼 대상만 정한 출력과도 견주며(값을 읽거나 싣지 않는 기능도), 관찰한 값은 꼴까지 견준다.
    구현이 돌려주지 않아 견주지 않은 필드(unseen)는 cache 의 "unseen" 에 모은다."""
    hit = cache.get(id(r)) if cache is not None else None
    if hit is None:
        hit = (r, Counter(r.em), watched(model, r.st, records))
        if cache is not None:
            cache[id(r)] = hit   # r 을 함께 두어 id 가 다시 쓰이지 않게 한다
    _, want, (states, dyn) = hit
    decls = cache.get("decls") if cache is not None else None
    if decls is None:
        decls = value_decls(model)
        if cache is not None:
            cache["decls"] = decls
    if not (same(model, want, got, always=True) if records else same(model, want, emitted(got, decls))):
        text = part("test-mismatch", "emits", emits=fmt_ems(got) if records else shown(got, model, decls, r.em))
        return text if pre is None else f"{pre[1]}: " + ", ".join(moved(model, *pre, obs, records) + [text])
    if not isinstance(obs, dict):
        # 사전이 아닌 observe() 가 예전에 멈추던 때만 불일치로 알린다(평가 반복 3바퀴의 멈춤 다의 이웃): 견줄 것이 있을 때
        # (obs.get 의 AttributeError, obs["order_state"] 의 TypeError)와 in 을 받지 않는 값(수, null, 예·아니오. in 의
        # TypeError)일 때다. 견줄 것이 없는 걸음(상태 필드도 바뀌는 필드도 없는 reactions 표)의 목록이나 글은 예전처럼
        # 맞음이다(판정을 바꾸지 않음)
        try:
            legacy = "order_state" in obs
        except TypeError:
            legacy = True
        if legacy or dyn or model.state_field is not None:
            return part("test-mismatch", "observe", value=json_text(obs))
        return None

    def off(k, v):      # 관찰한 k 의 값이 진술의 값 v 와 다른가. 어댑터의 값은 꼴까지 견준다
        return typed(obs.get(k)) != typed(v) if records else obs.get(k) != v

    def fields(keys):
        text = ", ".join(f"{k} {shown_value(obs.get(k), records)}" for k in keys)
        # 진술이 요구하는 것의 글은 이 걸음이 바꾸는 것만 적으므로, 이 걸음이 바꾸지 않는 필드가 다르면 있어야 할 값을 여기에 적는다(C-79).
        # 이 기능이 다른 걸음에서 바꾸는 필드와 표의 대상의 상태도 같다(결정 440, C-82. 예전에는 이 기능이 바꾸지 않는 필드만 적었다)
        was = {} if pre is None else expected_of(model, *watched(model, pre[0], records))
        still = [x for k in keys if k in exp and k in was and off(k, exp[k]) for x in kept(k, was[k])]
        if not still:
            return part("test-mismatch", "fields", fields=text)
        return part("test-mismatch", "fields-still", fields=text, still=", ".join(still))

    def kept(k, old):
        """다르게 관찰한 필드 k 에서 이 걸음이 바꾸지 않는 값의 글들. old 는 걸음 앞의 값이다. 이 걸음이 다른 인스턴스의 k 를 바꾸면,
        바꾸지 않는 인스턴스 가운데 다른 것만 적는다(결정 445, C-83. 예전에는 그 필드를 통째로 빼고 적지 않았다)."""
        if exp[k] == old:
            return [f"{k} {shown_value(exp[k], records)}"]
        have = obs.get(k) if isinstance(obs.get(k), dict) else {}
        same_as = (lambda a, b: typed(a) == typed(b)) if records else (lambda a, b: a == b)
        return [f"{i}.{k.partition('.')[2]} {shown_value(v, records)}" for i, v in exp[k].items()
                if i in old and v == old[i] and not (i in have and same_as(have[i], v))]

    exp, loose = expected_of(model, states, dyn), unseen(model, dyn, obs, records)
    if loose and cache is not None:
        cache.setdefault("unseen", set()).update(loose)
    if "order_state" in obs and not records:      # 예전 꼴: 생애 주기 대상의 상태와 재고의 reserved
        reserved = dyn.get("Stock.reserved", {s: 0 for s in model.world.stocks})
        if obs["order_state"] != states or "Stock.reserved" not in loose and obs.get("reserved") != reserved:
            return part("test-mismatch", "state", orders=obs["order_state"], reserved=obs.get("reserved"))
        other = sorted(k for k in dyn if k != "Stock.reserved" and k not in loose)   # 예전 꼴에 없는 열쇠는 새 꼴로 견준다
        if any(off(k, dyn[k]) for k in other):
            return fields(other)
        return None
    seen = [k for k in exp if k not in loose]
    if any(off(k, exp[k]) for k in seen):
        return fields(sorted(seen))
    return None


def run_test(args):
    if is_unit(args.feature):       # 함수와 결정표(2단계의 마)
        from .fn_impl import run_unit_test
        return run_unit_test(args)
    res = new("test")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world, vocab, feat)
        check_example_orders(feat, world)
        model = Model(vocab, feat, world, memo={})   # 무작위 실행이 같은 상태를 거듭 지나므로 걸음을 모은다
        rep = explore(model, args.max_states)
        sound = not closure(feat, vocab, world=world) and not exploration_problems(model, rep, notes=False)
        lost = failing_examples(model) if sound else []     # 사람이 답한 것과 어긋난 진술로 구현의 증거를 남기지 않는다(결정 487)
    except GoetheError as e:
        return failed(res, e)
    res.update(feature=feat.name, impl=os.path.basename(args.impl), mismatch=None, evidence=None)
    if not sound or lost:
        return refused(res, {"file": rel(feat.path), "role": "feature"}, lost)
    res["spec_ok"] = True
    try:
        need_file("impl", args.impl)
        ih = impl_hash(args.impl)       # 대조하는 동안 구현이 스스로를 지우거나 바꿀 수 있다
    except GoetheError as e:
        return failed(res, e)
    # 구현이 스스로 찍는 글은 모아 두었다가 예전과 같은 자리에 찍는다(불러올 때는 머리 앞, 돌릴 때는 머리 뒤).
    # --json 의 출력이 구현의 글로 깨지지 않게 하려는 것이기도 하다.
    res["impl_output"] = {"load": "", "run": ""}
    wd = world_dict(vocab, world)
    deadline = time.monotonic() + IMPL_TIMEOUT
    try:
        host, res["impl_output"]["load"] = start_impl(args.impl, wd, deadline, model)
    except GoetheError as e:
        return failed(res, e)
    run = Runner(args.impl, wd, deadline, host, model)
    try:
        return compare_all(args, res, model, rep, feat, vocab, world, run, ih)
    except GoetheError as e:
        return failed(res, e)
    finally:
        res["impl_output"]["run"] = "".join(run.out)
        run.close()


def refused(res, at, lost):
    """check 를 통과하지 못하는 진술이라 구현을 돌리지 않은 test 의 결과. lost 는 예시만 어긋난 때의 그 진단들이다. 그 밖의 문제는 check 가 말한다."""
    res["spec_ok"] = False
    res["refusal"] = add(res, diag("spec-not-checked", at))
    if lost:
        res["conflicts"] = [add(res, d) for d in lost]
    return finish(res, 1)


def print_refused(res):
    print(res["refusal"]["message"])
    for d in res.get("conflicts", ()):
        who = f"[{d['who']}] " if d["code"] == "cited-false" else ""
        print(f"  {d['label']}  {who}{d['message']}")
        if "actual" in d["params"]:     # 함수와 결정표의 예시. check 의 print_examples 와 같은 줄이다
            print(f"        지금 진술: {d['params']['actual']}")


class Runner:
    """구현의 프로세스에 전수 대조와 무작위 실행을 묶어 보낸다. 프로세스가 도중에 끝나면 새 프로세스에서
    그 묶음을 하나씩 다시 보내 어느 건에서 끝나는지 찾는다."""

    def __init__(self, path, wd, deadline, host, model):
        self.path, self.wd, self.deadline, self.host, self.model = path, wd, deadline, host, model
        self.records = is_adapter(path)     # 어댑터는 기록 형식 2판의 줄로 돌려준다(C-18)
        self.out, self.pending = [], None
        self.at_reset = False       # 보고할 끝남이 시나리오 앞의 reset 에서였는가(어댑터, C-18)

    def close(self):
        if self.host is not None:
            self.host.close()
            self.host = None

    def post(self, key, items):
        """묶음 하나를 보내 두고 답은 collect() 로 받는다. 검사기가 앞 묶음을 견주는 동안 구현이 다음 묶음을 돈다."""
        self.pending = (key, items)
        self.host.post({key: items})

    def collect(self):
        """보내 둔 묶음의 (항목마다의 결과, 글, 예외가 난 자리, 끝남). 끝남은 (프로세스가 끝난 항목, 종료 코드,
        끝나게 한 걸음의 수)다. 하나씩 다시 보내도 끝나지 않으면(앞선 건들에 기대어 끝나는 구현) 끝난 항목이 None 이다."""
        key, items = self.pending
        self.pending = None
        try:
            reply = self.host.receive()
            return reply.get("results", []), reply.get("out", ""), reply.get("fail"), None
        except HostDied as e:
            first = e.code
            self.close()
        results, out, self.at_reset = [], "", False
        for i, item in enumerate(items):        # 하나씩 다시 보내 프로세스가 끝나는 항목을 찾는다
            try:
                reply = self.send(key, item)
            except HostDied as e:
                self.at_reset = e.at_reset      # shortest 가 끝남을 다시 일으키지 못해도 이 항목에서 본 끝남의 자리를 쓴다
                n, before = self.shortest(steps_of(key, item))
                if key == "walks" and before is not None:   # 끝나기 전의 걸음들도 견준다. 앞선 불일치가 먼저다
                    base = len(out)
                    out += before.get("out", "")
                    results += [shift(r, base, key) for r in before.get("results", [])]
                return results, out, None, (i, e.code, n)
            base = len(out)
            out += reply.get("out", "")
            results += [shift(r, base, key) for r in reply.get("results", [])]
            if reply.get("fail"):
                fault = dict(reply["fail"])
                fault["at"] = [i, fault["at"][1]]
                return results, out, fault, None
        return results, out, None, (None, first, None)

    def alone(self, steps):
        """시나리오 하나를 한 번 넣는다. 답의 꼴은 collect 와 같다. 걸음마다 답을 바로 받으므로 프로세스가 끝나면 어느 걸음에서 끝났는지를
        그대로 안다. 앞부분을 다시 넣어 찾으면 그 다시 넣기가 구현에 남은 상태를 움직여 다른 자리를 짚거나 끝남을 놓친다(C-64 의 네 번째
        독립 검토). 시나리오를 시작하기도 전에 끝난 것은 앞 시나리오의 답을 마친 뒤 끝난 프로세스일 수 있어, 새 프로세스에 한 번 더 넣는다."""
        while True:
            used = self.host is not None
            try:
                reply = self.send("walks", steps, live=True)
            except HostDied as e:       # send 가 닫았다
                if used and e.done is None:
                    continue
                self.at_reset = e.at_reset
                return [e.done or []], e.out, None, (0, e.code, len(e.done or []) + 1)
            fault = reply.get("fail") or None
            if fault and "protocol" in fault:       # 프로토콜을 어긴 어댑터의 프로세스에는 더 보낼 수 없다(adapter.receive)
                self.close()
            return reply.get("results", []), reply.get("out", ""), fault, None

    def send(self, key, item, live=False):
        if self.host is None:
            self.host, _ = start_impl(self.path, self.wd, self.deadline, self.model, first=False)
        try:
            return self.host.request({key: [item], **({"live": True} if live else {})})
        except HostDied:
            self.close()
            raise

    def confirm(self, steps):
        """시나리오 steps(구현에 보낼 꼴의 걸음들)만 새 프로세스에 넣어 구현의 프로세스가 다시 끝나는가. 적은 반례(전수 대조의
        가장 짧은 반례나 무작위 실행에서 찾은 반례)를 한 번 확인한다(평가 반복 9바퀴의 오류 11, C-50). 하나씩 다시 넣는
        동안(collect, shortest)은 앞선 건들을 같은 프로세스에 넣으므로, 대조 사이에 남는 상태(전역 변수 따위)가 있으면 그
        반례만으로는 끝나지 않을 수 있다."""
        self.close()
        try:
            self.send("walks", steps)
        except HostDied:
            return True
        except GoetheError:
            # 이 확인에서 시간 제한 따위에 걸리면 확인하지 못한 것이다. 이미 찾은 불일치(종료 코드 1)를 그대로 두고 덧붙이지
            # 않는다(판정은 그대로다. C-50의 독립 검토)
            return True
        finally:
            self.close()
        return False

    def shortest(self, steps):
        """새 프로세스에 사건열 steps 의 앞부분을 넣어 가며 프로세스가 끝나는 가장 짧은 길이 n 과, 길이 n - 1 의
        답(끝나기 전의 걸음들. 없으면 None)을 돌려준다. 다시 끝나지 않으면 n 은 None 이다. 다시 끝나면 그 끝남이 reset
        에서였는지를 at_reset 에 적는다."""
        before = None
        for n in range(1, len(steps) + 1):
            try:
                reply = self.send("walks", steps[:n])
            except HostDied as e:
                self.at_reset = e.at_reset
                return n, before
            if reply.get("fail"):
                return None, before
            before = reply
        return None, before


def wire_step(x):
    """시나리오의 한 걸음을 구현의 프로세스에 보낼 꼴로: [사건, 인스턴스] 이고, 값이 있으면 셋째에 {이름: 값}."""
    return [x[0], x[1]] + ([dict(args_of(x))] if args_of(x) else [])


def wire(key, chunk):
    """묶음 하나를 구현의 프로세스에 보낼 꼴로."""
    if key == "cases":
        return [[[wire_step(x) for x in tr], evn, o] + ([dict(args)] if args else [])
                for tr, evn, o, _, _, args in chunk]
    return [[wire_step(step_of(evn, o, args)) for evn, o, _, _, args in w] for w in chunk]


def steps_of(key, item):
    """항목 하나가 구현에 넣는 사건열."""
    return item[0] + [[item[1], item[2]] + item[3:]] if key == "cases" else item


def shift(r, base, key):
    """하나씩 다시 보낸 답의 글 자리를 앞선 답들의 글 뒤로 민다."""
    if key == "cases":
        return [r[0], r[1], r[2] + base]
    return [[x[0], x[1], x[2] + base] for x in r]


def full(model, evn, args):
    """구현에 넣는 받은 사건의 값: 사건이 선언한 값 모두((이름, 값), …, 선언의 차례). args 에 없는 값(표가 읽지 않아
    탐색의 시나리오에 없는 값)은 그 값의 모임의 첫 값으로 채운다. 마지막 걸음은 모든 조합을 넣어 본다(compare_all).
    값을 읽거나 싣지 않는 기능(model.valued 가 아님)은 예전처럼 값을 넣지 않는다(독립 검토)."""
    if not model.valued:
        return ()
    have = dict(args)
    out = []
    for d in model.declared(evn):
        dom = model.domain(d["type"])
        if d["name"] in have:
            out.append((d["name"], have[d["name"]]))
        elif dom:
            out.append((d["name"], dom[0]))
    return tuple(out)


def names_of(model, evn):
    """구현에 넣어 볼 받은 사건의 값의 이름들. 값을 읽거나 싣지 않는 기능은 없다(예전처럼 handle(사건, 인스턴스))."""
    return [d["name"] for d in model.declared(evn)] if model.valued else []


NO_EVIDENCE = "\n결과: 위반은 없지만 증거도 없습니다. 장부에 기록하지 않았습니다."


def judged(r):
    """진술의 걸음 r 이 구현이 할 일을 정하는가. drop 없는 가정을 깬 사건이 impossible 행에 닿은 걸음은 상태가 그대로이고 if broken
    의 경보만 내는 것이므로 monitor 처럼 견준다(평가 반복 17바퀴의 오류 5, C-63. 예전에는 말없이 건너뛰어, 그 걸음에서 틀린 구현이
    통과했다)."""
    return r.kind not in SKIPPED or r.kind == "impossible" and bool(r.em)


def alerting(model, evn):
    """사건 evn 이 가정이나 타이머를 깨면 진술이 if broken 의 경보를 요구하는가. handled by 칸에 닿은 걸음에서도 그렇다(결정 188의 3)."""
    return any(c["broken_emits"] for c in model.constraints_for.get(evn, ()))


def dropping(model, evn):
    """그 가정과 타이머에 drop 이 있는가(한 사건에 걸린 것끼리는 모두 있거나 모두 없다. syntax.check_broken_together). 그런 경보는
    견주지 않는다. test 의 셈(결정 327의 1)으로는 넘긴 칸의 사건이 at most 를 깬 것을 모르고, monitor 만 안다."""
    return any(c["drop"] for c in model.constraints_for.get(evn, ()) if c["broken_emits"])


def handed_alerts(model, st, evn, o, args, others=()):
    """상태 st 에서 handled by 칸에 닿는 사건 evn 이 drop 없는 가정이나 타이머를 깰 때 진술이 요구하는 if broken 의 경보(219-3 의 답,
    결정 338, C-64). 구현에 넣을 넘긴 사건들과 요구하는 경보의 짝들 [([(사건, 값), …], {그 몇 번째(0부터): (앞 상태, 걸음, 깨진 문장들)})]
    를 돌려준다. 첫 짝은 evn 을 거듭 넣는 것이고, 나머지는 같은 문장이 함께 세는 다른 넘긴 사건(others 의 (사건, 값))을 한도까지 넣은 뒤
    evn 을 한 번 넣는 것이다.

    test 의 셈은 넘긴 칸의 받은 사건을 세지 않는다(결정 327의 1). 그 셈으로는 'at most 1 in total' 을 깨는 두 번째 사건을 알 수
    없다. 그래서 monitor 처럼 상태 밖에서 센 수(Model.handed)를 이 자리에서만 쓰고 버린다. 전수 대조와 무작위 실행의 걸음, 식의
    count of, 증거에 적는 건수에는 들어가지 않는다. 문장이 깨질 때까지만 넣는다(많아야 Model.MOST 번 남짓)."""
    if not alerting(model, evn) or dropping(model, evn):
        return []
    m, out = model.uncapped(), []
    limits = {c["id"]: c for c in m.constraints_for[evn]}

    def step(s, e, vals):
        """넘긴 사건 하나의 (앞 상태, 결과, 깨진 문장들). 넘긴 칸이 아니면 None."""
        r = safe_step(m, s, e, o, model.own(e, vals))
        return (s, r, [c["id"] for c in m.broken(s, e, o)]) if r.kind == "handled" else None

    def count(e):
        m.handed[(e, o)] = m.handed.get((e, o), 0) + 1
    s, due, first = st, {}, None
    for k in range(m.MOST + 1):
        x = step(s, evn, args)
        if x is None:
            break
        first = first or x
        if x[1].em:
            due[k] = x
        if set(limits) <= set(x[2]):
            break
        count(evn)
        s = x[1].st
    if due:
        out.append(([(evn, args)] * (max(due) + 1), due))
    for c in limits.values():
        if first is None or c["id"] in first[2]:    # 처음부터 깨져 있으면(only after) 다른 사건을 앞세울 것이 없다
            continue
        for other, vals in others:
            if other == evn or other not in c["events"]:
                continue
            s, m.handed = st, {}
            for n in range(1, m.MOST + 1):
                x = step(s, other, vals)
                if x is None:       # 다른 사건이 넘긴 칸에 닿지 않는다
                    break
                count(other)
                s = x[1].st
                if any(b["id"] == c["id"] for b in m.broken(s, evn, o)):
                    x = step(s, evn, args)
                    if x is not None:
                        out.append(([(other, vals)] * n + [(evn, args)], {n: x}))
                    break
    return out


def compare_all(args, res, model, rep, feat, vocab, world, run, ih):
    """도달 가능한 모든 상태의 모든 사건(전수 대조)과 무작위 실행으로 구현을 진술과 견준다. ih 는 대조하기 전에 셈한 구현의 해시다."""
    skipped = Counter()     # (갈래, 전수 대조인가) → 견주지 않은 걸음의 수
    alerts = set()          # 그런 걸음 가운데 handled by 칸에 닿은 사건으로, if broken 의 경보가 걸린 것(alerting)
    handed = []             # 그 경보만 견줄 시나리오(handed_alerts): (앞의 사건열, 대상, 넣을 넘긴 사건들, 요구하는 경보)
    # 요구하는 경보는 대상 자신의 상태와 횟수만으로 정해진다. 다른 개체만 다른 상태마다 넣으면 상태의 수만큼 느려지므로, 대상 자신의
    # 상태와 필드와 횟수가 같은 것은 처음 닿은(사건열이 가장 짧은) 상태에서 한 번만 넣는다(C-64 의 독립 검토)
    given = set()
    own = {o: ([j for j, (k, i, _) in enumerate(model.dyn) if (k, i) == (model.subject, o)],
               [j for (_, i), j in (*model.cidx.items(), *model.ridx.items()) if i == o]) for o in model.order_ids}

    def skip(m, evn, r, exhaustive):
        skipped[(r.kind, exhaustive)] += 1
        if r.kind == "handled" and alerting(m, evn):
            alerts.add(evn)

    def fail(tr, pre, r, o, what, got=None, obs=None, m=model, bad=None):
        """m 은 그 걸음을 정한 모형이다. 전수 대조는 탐색의 모형(상한에서 멈춘 횟수), 무작위 실행은 상한 없는 사본이다.
        bad 가 있으면 handled by 칸의 경보만 견준 걸음이고, 그 걸음이 깬 가정과 타이머다(handed_alerts)."""
        more = {}
        if got is not None and m is model:
            # 전수 대조의 진술이 요구하는 것이 포화된 횟수를 읽었으면 덧붙인다(평가 반복 9바퀴의 오류 1, C-50). 무작위
            # 실행은 횟수를 상한 없이 세므로 포화된 횟수를 읽지 않는다(9-1의 답 (가), 결정 250, C-51)
            sat = saturated_mismatch(model, tr, pre, o, got, obs, run.records)
            more = {"form": "saturated", "counts": ", ".join(sat)} if sat else {}
        if m is not model:
            # 무작위 실행에서 찾은 반례는 가장 짧은 반례가 아니다(평가 반복 12바퀴의 오류 2, C-56). 전수 대조의 반례는 탐색한
            # 상태마다 그곳에 이르는 가장 짧은 사건열에 한 걸음을 더해 너비 우선 차례로 넣어 본 것이라 그 가운데 가장 짧다.
            # 걸음을 줄이지는 않는다(지시: 판정을 바꾸지 않고 글만 좁힘)
            more = {"form": "walk"}
        expected = describe(m, pre, r, o, alert=not bad)
        if bad:
            more = {"form": "alert"}
            expected = part("test-mismatch", "alert-due", step=expected, ids=", ".join(bad), emits=fmt_ems(r.em))
        d = diag("test-mismatch", {"file": rel(args.impl), "role": "impl"}, trace=tr, n=len(tr),
                 expected=expected, actual=what, row=r.row, **more)
        res["mismatch"] = add(res, d)
        return finish(res, 1)

    def broke(tr, fault, died, m=model):
        """구현이 시나리오 tr 의 마지막 사건에서 예외를 내거나 프로세스가 끝났다(어댑터는 프로토콜을 어겼다). m 은 그
        시나리오를 정한 모형이다(fail 과 같음)."""
        st = m.initial()
        for x in tr[:-1]:
            st = safe_step(m, st, x[0], x[1], m.own(x[0], args_of(x))).st
        r = safe_step(m, st, tr[-1][0], tr[-1][1], m.own(tr[-1][0], args_of(tr[-1])))
        return fail(tr, st, r, tr[-1][1], stopped(tr, fault, died), m=m)

    def stopped(tr, fault, died):
        """시나리오 tr 의 마지막 사건에서 구현이 멈춘 까닭의 글."""
        if fault is not None and "protocol" in fault:     # 어댑터가 프로토콜을 어긴 걸음(C-18)
            return part("test-mismatch", "protocol", detail=fault["protocol"])
        if fault is not None:
            return part("test-mismatch", "raised", exception=fault["exception"], detail=fault["detail"])
        # 어댑터가 그 시나리오의 첫 사건을 받기 전의 reset 에서 끝났으면 그렇게 적는다(C-18)
        key = "exited-reset" if run.at_reset else "exited"
        # Python 클래스의 구현은 그 반례만 새 프로세스에 넣어 다시 끝나는지 본다(평가 반복 9바퀴의 오류 11, C-50)
        if not run.records and not run.confirm([wire_step(x) for x in tr]):
            key = "exited-unconfirmed"
        return part("test-mismatch", key, status=died[1])

    def unstable(died):
        if died is not None and died[0] is None:   # 하나씩 다시 넣으면 끝나지 않는다. 시나리오를 댈 수 없다
            raise GoetheError("impl-unstable", {"file": rel(args.impl), "role": "impl"}, status=died[1])

    def cut(steps, fault, died):
        """예외가 났거나 프로세스가 끝난 걸음까지의 시나리오."""
        n = fault["at"][1] + 1 if fault is not None else (died[2] or len(steps))
        return steps[:n]

    def nothing(**form):
        """견준 것이 없다. monitor 의 log-no-evidence 처럼 통과(0)이고 증거를 남기지 않는다(결정 444, 448)."""
        res["no_evidence"] = add(res, diag("test-no-evidence", {"file": rel(feat.path), "role": "feature"}, name=feat.name, **form))
        return finish(res, 0)

    if not feat.received:       # 넣을 사건이 없다(C-83)
        return nothing()
    if not model.order_ids:     # 사건을 받을 대상이 없다(C-84. 예전에는 IndexError 로 멈추고, --walks 0 이면 0건을 통과로 적었다)
        return nothing(form="no-instance", world=world.name, subject=model.subject)
    # 받은 사건의 값의 조합(표가 읽지 않는 값까지). 값을 싣지 않는 사건과, 값을 읽거나 싣지 않는 기능은 [()] 하나다
    combos = {evn: model.inputs(evn, names_of(model, evn)) for evn in feat.received}
    cases = []                                   # 너비 우선 순서라 처음 찾은 반례가 가장 짧다
    for st in rep["order"]:
        # 구현에는 받은 사건의 값을 모두 넣는다. 탐색의 시나리오가 싣지 않은 값(표가 읽지 않음)은 첫 값으로 채운다
        tr = [step_of(x[0], x[1], full(model, x[0], args_of(x))) for x in rep["trace"](st)]
        for o in model.order_ids:
            for evn in feat.received:            # 가정을 깨는 사건도 포함한다 (if broken 대조)
                # 받은 사건의 값은 표가 읽지 않는 것까지 모든 조합을 넣는다. 모델에는 표가 읽는 값만 넣는다(C-37 마)
                for vals in combos[evn]:
                    r = safe_step(model, st, evn, o, model.own(evn, vals))
                    if judged(r):
                        cases.append((tr, evn, o, st, r, vals))
                    else:
                        skip(model, evn, r, True)
                        mine = (o, model.ostate(st, o), tuple(st[1][j] for j in own[o][0]),
                                tuple(st[2][j] for j in own[o][1]), evn, vals)
                        if r.kind == "handled" and mine not in given:
                            given.add(mine)
                            others = [(e, (combos[e] or [()])[0]) for e in feat.received]
                            handed += [(tr, o, fed, due) for fed, due in handed_alerts(model, st, evn, o, vals, others)]
    exhaustive = len(cases)
    jobs = [("cases", cases[k:k + CHUNK]) for k in range(0, len(cases), CHUNK)]
    if jobs:
        run.post(jobs[0][0], wire(*jobs[0]))   # 구현이 첫 묶음을 도는 동안 무작위 실행을 정한다

    rng = random.Random(args.seed)
    walks = []                                   # 걸음은 모델만으로 미리 정한다. 구현의 출력은 걸음을 바꾸지 않는다
    edges = {}      # (엔티티, 필드) → 범위의 끝에서 끊은 무작위 실행의 수(결정 163)
    # 무작위 실행은 사건의 횟수를 상한(Model.CAP) 없이 세며 걷는다(평가 반복 9바퀴의 설계 변경 9-1의 답 (가), 결정 250,
    # C-51. 예시의 Model.uncapped() 의 길, 결정 247). 예전에는 탐색의 모형으로 걸어 상한에서 멈춘 횟수를 읽었다. 전수 대조는
    # 탐색이 낸 상태에서 한 걸음씩이라 그대로 탐색의 모형이다. 같은 걸음을 거듭 지나므로 상한 없는 사본에도 걸음을 모은다
    # (memo 의 열쇠에는 상한이 없어 탐색의 memo 와 나눠 쓰지 않는다)
    real = model.uncapped()
    real.memo = {}
    # 상한 없는 횟수로는 진술이 다음 상태를 정하지 못하는 걸음(wd, guard-error)은 견줄 기대가 없어 건너뛰지만, 그 수와 처음
    # 걸음을 주의로 알린다(C-51 의 독립 검토. explore.limit_notes 처럼 판정은 바꾸지 않는다. PR 의 남은 질문)
    undefined = [0, None]
    for _ in range(args.walks):
        st, steps = real.initial(), []
        for _ in range(args.length):
            o, evn = rng.choice(real.order_ids), rng.choice(feat.received)
            # 값을 싣는 사건만 값을 고른다. 값이 없는 기능의 무작위 실행은 예전과 같은 걸음이다
            vals = rng.choice(combos[evn]) if combos[evn] and combos[evn] != [()] else ()
            r = safe_step(real, st, evn, o, real.own(evn, vals))
            if r.kind in ("wd", "guard-error"):
                if undefined[1] is None:
                    undefined[1] = ([step_of(e, oo, a) for e, oo, _, _, a in steps] + [step_of(evn, o, vals)], st, o, r)
                undefined[0] += 1
            if not judged(r):
                skip(real, evn, r, False)
                continue
            steps.append((evn, o, st, r, vals))
            st = r.st
            if real.bounds and real.beyond(st):
                # 범위의 끝: bound 를 넘는 걸음까지 견주고 그 뒤로는 걷지 않는다. 탐색이 그 자리에서 끊는 것과 같다
                # (결정 138을 test 에 그대로 댐, 결정 163). 전수 대조는 탐색이 끊은 상태에서 나아가지 않으므로 이미 그렇다
                for field in {real.dyn[j][::2] for j, n in real.bounds.items() if st[1][j] > n}:
                    edges[field] = edges.get(field, 0) + 1
                break
        walks.append(steps)
    if any(walks):      # 견줄 걸음이 하나도 없으면 구현을 돌리지 않는다. 사건 없는 시나리오의 멈춤에는 댈 걸음이 없다(C-84)
        jobs += [("walks", walks[k:k + WALK_CHUNK]) for k in range(0, len(walks), WALK_CHUNK)]
    if jobs and run.pending is None:
        run.post(jobs[0][0], wire(*jobs[0]))
    expected = {}
    for n_job, (key, chunk) in enumerate(jobs):
        results, out, fault, died = run.collect()
        if fault is None and died is None and n_job + 1 < len(jobs):
            run.post(jobs[n_job + 1][0], wire(*jobs[n_job + 1]))   # 이 묶음을 견주는 동안 구현은 다음 묶음을 돈다
        if key == "cases":
            for j, (got, obs, pos) in enumerate(results):
                tr, evn, o, st, r, vals = chunk[j]
                what = compare(model, r, got, obs, expected, run.records, pre=(st, o))
                if what:
                    run.out.append(out[:pos])
                    return fail(tr + [step_of(evn, o, vals)], st, r, o, what, got, obs)
        else:
            for j, got_steps in enumerate(results):
                for n, (got, obs, pos) in enumerate(got_steps):
                    evn, o, st, r, _ = chunk[j][n]
                    what = compare(real, r, got, obs, expected, run.records, pre=(st, o))
                    if what:
                        run.out.append(out[:pos])
                        return fail([step_of(e, oo, a) for e, oo, _, _, a in chunk[j][:n + 1]], st, r, o, what,
                                    got, obs, m=real)
        run.out.append(out)
        unstable(died)
        if fault is not None or died is not None:
            i = fault["at"][0] if fault is not None else died[0]
            if key == "cases":
                tr, evn, o, _, _, vals = chunk[i]
                return broke(cut(tr + [step_of(evn, o, vals)], fault, died), fault, died)
            steps = [step_of(e, oo, a) for e, oo, _, _, a in chunk[i]]
            return broke(cut(steps, fault, died), fault, died, m=real)
    seen = Counter()        # 넘긴 칸의 경보: 견준 것(True)과 구현이 그 앞의 넘긴 칸에서 멈춰 견주지 못한 것(False)
    for tr, o, fed, due in handed:          # 마지막에 하나씩 넣는다. 다른 불일치가 있으면 위에서 그것을 먼저 알렸다
        steps = tr + [step_of(e, o, vals) for e, vals in fed]
        results, out, fault, died = run.alone([wire_step(x) for x in steps])
        run.out.append(out)
        got_steps = results[0] if results else []
        for k in sorted(due):
            n = len(tr) + k
            if n >= len(got_steps):
                break
            pre, r, bad = due[k]
            got = got_steps[n][0] if run.records else emitted(got_steps[n][0], value_decls(model))
            if unmatched(model, Counter(r.em), got, model.valued or run.records)[0]:
                seen_as = fmt_ems(got) if run.records else shown(got_steps[n][0], model, value_decls(model), r.em)
                return fail(steps[:n + 1], pre, r, o, part("test-mismatch", "emits", emits=seen_as), bad=bad)
            seen[True] += 1
        if fault is not None or died is not None:
            # 경보를 내야 하는 걸음이나 그 앞의 견주는 걸음에서 멈추면 불일치다. 경보가 아직 걸리지 않은 넘긴 걸음에서 멈추면
            # 이 진술이 정하지 않은 동작이라 판정하지 않고, 견주지 못한 수만 적는다
            n = fault["at"][1] if fault is not None else died[2] - 1
            if n < len(tr):
                return broke(steps[:n + 1], fault, died)
            if n - len(tr) in due:
                pre, r, bad = due[n - len(tr)]
                return fail(steps[:n + 1], pre, r, o, stopped(steps[:n + 1], fault, died), bad=bad)
            seen[False] += sum(1 for k in due if k > n - len(tr))
    if undefined[1] is not None:
        tr, pre, o, r = undefined[1]
        detail = r.info if r.kind == "wd" else guard_count(real.ostate(pre, o), tr[-1][0], r.info)
        warn(res, [diag("saturated", {"file": rel(args.feature), "role": "feature"}, form="walk", count=undefined[0],
                        scenario=fmt_trace(tr), detail=detail, trace=tr)])
    cases = exhaustive + sum(len(w) for w in walks)
    res.update(states=rep["states"], exhaustive=exhaustive, walks=args.walks, length=args.length,
               random=cases - exhaustive, cases=cases)
    if skipped:     # 견주지 않은 걸음이 있을 때만 둔다(C-63)
        res["skipped"] = [{"kind": k, "exhaustive": skipped[(k, True)], "random": skipped[(k, False)],
                           **({"alerts": sorted(alerts), "alerts_compared": seen[True], "alerts_blocked": seen[False],
                               "alerts_dropped": sorted(e for e in alerts if dropping(model, e))}
                              if k == "handled" and alerts else {})}
                          for k in SKIPPED if skipped[(k, True)] or skipped[(k, False)]]
    if expected.get("unseen"):      # 구현이 돌려주지 않아 견주지 않은 필드가 있을 때만 둔다(결정 427, C-78)
        res["unseen"] = sorted(expected["unseen"])
    # 범위의 끝에서 끊은 무작위 실행(결정 163). 결과의 형식 4부터 늘 둔다(1단계의 사)
    res["scope_edges"] = [{"field": f"{k}.{f}", "n": world.bounds[(k, f)], "count": c}
                          for (k, f), c in sorted(edges.items())]
    if not cases:       # 걸음이 모두 이 진술이 정하지 않는 칸에 닿았다. 넘긴 칸의 경보는 건수에 들지 않는다(결정 338의 3, 448)
        where = {"where": ", ".join(SKIPPED[x["kind"]] for x in res["skipped"])}
        return nothing(form="handed-alerts", count=seen[True], **where) if seen[True] else nothing(form="handed", **where)
    idle = [add(res, d)["location"]["statement"] for d in untested_notes(model, rep, real, walks)]     # 결정 452, 454
    ids = [feat.table] + [i["id"] for i in feat.invariants if i["id"] not in idle]     # 표의 이름(lifecycle 이나 reactions, 1단계의 사)
    rel_impl = os.path.relpath(os.path.abspath(args.impl), os.path.dirname(ledger_path(args.feature)))
    detail = f"tested {cases} cases, {os.path.basename(args.impl)}@{ih}"
    res["evidence"] = {"kind": "tested", "detail": detail, "statements": ids, "impl_hash": ih}
    try:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "tested", detail, ids,
                      meta={"tested_impl": {"path": rel_impl, "hash": ih, "walks": args.walks, "length": args.length,
                                             "seed": args.seed, "max_states": args.max_states,
                                             **({"unseen": res["unseen"]} if "unseen" in res else {})}},     # 결정 430
                      idle=idle)
    except GoetheError as e:
        return failed(res, e)
    return finish(res, 0)


def saturated_mismatch(model, tr, pre, o, got, obs, records):
    """불일치한 걸음(시나리오 tr 의 마지막, 앞 상태 pre)에서 진술의 걸음이 읽은 횟수 가운데 포화된 것들. 시나리오를 상한 없이
    다시 걸어 그 걸음의 기대가 구현이 한 것(got, obs)과 맞을 때만 고른다(explore.saturated_reads 와 같은 다시 걷기, 평가 반복
    9바퀴의 오류 1, C-50). 판정은 바꾸지 않는다. 모델에는 표가 읽는 값만 넣는다(model.own)."""
    from .explore import over_cap, recording, walk_real
    if not any(c >= model.CAP for c in pre[2]):
        return []
    steps = [step_of(x[0], x[1], model.own(x[0], args_of(x))) for x in tr]
    last = steps[-1]
    rec = recording(model)
    try:
        rec.step(pre, last[0], o, args=args_of(last))
    except (WDViolation, GoetheError):
        pass
    real = model.uncapped()
    try:
        s = walk_real(real, steps[:-1])
        r2 = safe_step(real, s, last[0], o, args_of(last))
        if not judged(r2):
            return []
        if compare(real, r2, got, obs, None, records) is not None:
            return []
    except GoetheError:
        return []
    return over_cap(model, rec.seen, pre, s)


def print_untested(res):
    """견주지 않았거나 성립하지 않아 증거를 남기지 않은 문장들의 줄(결정 452, 454). 기능, 함수, 결정표의 test 가 함께 쓴다."""
    for d in res["diagnostics"]:
        if d["code"] in ("statement-uncompared", "statement-unheld"):
            print(f"  {d['label']}  {d['message']}")
            if d["trace"] is not None:
                print(f"        시나리오: {fmt_trace(d['trace'])}")


def print_test(res):
    if "unit" in res:       # 함수와 결정표(2단계의 마)
        from .fn_impl import print_unit_test
        return print_unit_test(res)
    if "spec_ok" not in res:
        return
    if not res["spec_ok"]:
        return print_refused(res)
    if "impl_output" not in res:
        return
    print(res["impl_output"]["load"], end="")
    print(f"구현 {res['impl']} 을(를) 기능 {res['feature']} 와(과) 대조\n")
    print(res["impl_output"]["run"], end="")
    m = res["mismatch"]
    if m:
        print(m["message"])
        print(f"  시나리오          : {fmt_trace(m['trace'])}")
        print(f"  진술이 요구하는 것: {m['params']['expected']}")
        print(f"  구현이 한 것      : {m['params']['actual']}")
        print("\n결과: 실패. 증거를 기록하지 않았습니다.")
        return
    if res["errors"]:
        return
    nothing = res.get("no_evidence")
    if nothing and "cases" not in res:      # 구현에 보낼 사건이 없었다
        print(f"  {nothing['message']}")
        print(NO_EVIDENCE)
        return
    print(f"  전수 대조  : 도달 가능한 상태 {res['states']}개 × 모든 사건 = {res['exhaustive']}건")
    print(f"  무작위 실행: {res['walks']}회 × 최대 {res['length']}걸음 = {res['random']}건")
    for x in res.get("skipped", []):
        print(skipped_line(x["kind"], f"전수 대조 {x['exhaustive']}건, 무작위 실행 {x['random']}건"))
        left = x.get("alerts_dropped", [])
        kept = [e for e in x.get("alerts", []) if e not in left]
        if kept:
            blocked = f", 구현이 그 앞에서 멈춰 견주지 못한 것 {x['alerts_blocked']}건" if x["alerts_blocked"] else ""
            print(f"               다만 {', '.join(kept)} 이(가) 가정이나 타이머를 깨면 if broken 의 경보는 내야 하므로, "
                  f"그 경보만 따로 견주었습니다({x['alerts_compared']}건{blocked})")
        if left:
            print(f"               다만 {', '.join(left)} 이(가) 가정이나 타이머를 깨면 if broken 의 경보는 내야 합니다. "
                  "그 경보는 test 가 아니라 monitor 가 봅니다")
    if "unseen" in res:
        print(f"  견주지 않음: {', '.join(res['unseen'])} 은(는) 이 기능의 state 줄에 없고 구현의 observe() 가 돌려주지 않았습니다. "
              "지킬 필드이면 state 줄에 더 적습니다")
    for e in res.get("scope_edges", []):
        print(f"  범위의 끝  : {e['field']} 이(가) bound {e['n']} 을(를) 넘은 걸음에서 무작위 실행 {e['count']}회를 끊었습니다")
    if nothing:     # 걸음은 있었지만 견준 것이 0건이다(결정 448)
        print(f"  {nothing['message']}")
        print(NO_EVIDENCE)
        return
    # 한 걸음에 내보낸 사건은 어느 기능이든 차례 없이 견준다(compare). 옛 글은 주문 접수의 위임 D1 을 늘 찍었다(C-49)
    print("  사건의 차례: 한 걸음에 내보낸 사건은 차례를 보지 않고 견주었습니다")
    print_untested(res)
    tail = "기록했습니다."
    short = short_run(res)
    if short:       # 감사가 tested 로 치지 않는 크기다(결정 249, 475). 앞서 기본 크기로 돌린 기록도 이 기록으로 바뀐다
        why = "무작위 실행을 하지 않아" if short == "no-walks" else "무작위 실행을 기본 크기보다 줄여"
        tail = (f"기록했지만, {why}(--walks {res['walks']} --length {res['length']}) 감사는 이 증거를 tested 로 치지 않습니다"
                f"(기본 크기는 --walks {RUN_MAX['walks']} --length {RUN_MAX['length']}). 장부에는 마지막 test 의 기록만 남습니다.")
    print(f"\n결과: 통과. 'tested {res['cases']} cases' 증거를 구현 해시 {res['evidence']['impl_hash']} 에 묶어 {tail}")
