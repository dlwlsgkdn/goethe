# -*- coding: utf-8 -*-
"""구현 대조(명령 test): 진술의 모델과 구현을 같은 사건열로 돌려 출력과 관찰 상태를 견준다.

도달 가능한 모든 상태에서 모든 사건을 넣어 보고(전수 대조), 무작위 실행을 더한다.
구현은 Service(world), handle(사건, 인스턴스), observe() 세 접점을 가진 Python 클래스다.
접점의 꼴은 guide-ai.md 7절에 있다. 주문 접수의 예전 꼴(world["orders"], order_state, reserved)도 받는다.

구현(남이 쓴 코드)은 별도 프로세스(implhost.py)와 임시 폴더에서 시간 제한을 두고 돌린다(작업 문서 §2의 9,
C-20 비교, 발견 7). 이 프로세스는 구현이 돌려준 출력만 데이터로 받아 진술과 견주므로, 구현이 검사기의 함수를
바꿔치기하거나 결과를 꾸며 찍어도 판정에 닿지 못한다. 사건을 처리하다 예외를 내거나 프로세스가 끝난 구현은
그 시나리오의 불일치로 보고한다.
"""
import json
import os
import queue
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter

from .closure import closure
from .errors import GoetheError
from .ledger import file_hash, hashes, ledger_path, ledger_record
from .explore import exploration_problems, explore
from .fmt import describe, fmt_em, fmt_trace
from .lint import check_world_stocks, load
from .model import Model, safe_step
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import need_file, rel
from .table import refuse_values


HOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "implhost.py")
IMPL_TIMEOUT = 600   # 초. 구현의 프로세스가 대조를 끝내야 하는 시간
CHUNK = 2000         # 한 번에 보내는 전수 대조의 건수
WALK_CHUNK = 200     # 한 번에 보내는 무작위 실행의 수


class HostDied(Exception):
    """구현의 프로세스가 답하지 않고 끝났다. code 는 그 종료 코드(알 수 없으면 None)다."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


class ImplProcess:
    """구현을 불러 둔 별도 프로세스 하나. request() 로 줄 하나를 보내고 답 하나를 받는다."""

    def __init__(self, impl_path, deadline):
        self.deadline = deadline
        self.work = tempfile.mkdtemp(prefix="goethe-impl-")
        # implhost.py 가 자기 폴더(goethe_lang/)를 sys.path 에서 빼므로 구현의 import 가 검사기의 모듈에 걸리지 않는다.
        # PYTHONPATH 와 사용자 site-packages 는 예전(같은 프로세스)처럼 구현에 닿는다
        argv = [sys.executable, "-B", "-X", "utf8", HOST, os.path.abspath(impl_path)]
        try:
            self.p = subprocess.Popen(argv, cwd=self.work, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        except Exception as e:   # noqa: BLE001 — 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)
            shutil.rmtree(self.work, True)
            raise GoetheError("impl-process", detail=f"{type(e).__name__}: {e}")
        self.lines = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            self.lines.put(line)
        self.lines.put(None)

    def request(self, msg=None):
        if msg is not None:
            self.post(msg)
        return self.receive()

    def post(self, msg):
        try:
            self.p.stdin.write((json.dumps(msg) + "\n").encode("utf-8"))
            self.p.stdin.flush()
        except OSError:
            pass   # 프로세스가 이미 끝났다. 받을 때 답이 없는 것으로 드러난다

    def receive(self):
        try:
            line = self.lines.get(timeout=max(self.deadline - time.monotonic(), 0.001))
        except queue.Empty:
            self.close()
            raise GoetheError("impl-timeout", seconds=IMPL_TIMEOUT)
        if line is None:
            raise HostDied(self.p.wait())
        try:
            reply = json.loads(line.decode("utf-8"))
        except ValueError:
            reply = None
        if not isinstance(reply, dict):   # 구현이 답의 통로에 다른 것을 썼다
            self.close()
            raise HostDied(None)
        return reply

    def close(self):
        if self.p.poll() is None:
            self.p.kill()
        self.p.wait()
        for f in (self.p.stdin, self.p.stdout):
            try:
                f.close()
            except OSError:
                pass
        shutil.rmtree(self.work, True)


def start_impl(path, wd, deadline):
    """구현을 불러 둔 프로세스와 불러올 때 찍은 글. 불러오지 못하면 GoetheError(impl-load)."""
    host = ImplProcess(path, deadline)
    at = {"file": rel(path), "role": "impl"}
    try:
        first = host.request()
        if not first.get("loaded"):
            raise GoetheError("impl-load", at, path=rel(path),
                              detail=f"{first.get('exception')}: {first.get('detail')}")
        host.request({"world": wd})
    except HostDied as e:
        host.close()
        raise GoetheError("impl-load", at, path=rel(path), detail=part("test-mismatch", "exited", status=e.code))
    except GoetheError:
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


def frozen(x):
    """구현이 JSON 으로 돌려준 값을 셀 수 있는 꼴로. 목록은 튜플로, 사전은 (열쇠, 값)의 튜플로 바꾼다."""
    if isinstance(x, list):
        return tuple(frozen(y) for y in x)
    if isinstance(x, dict):
        return tuple(sorted((str(k), frozen(v)) for k, v in x.items()))
    return x


def emitted(got):
    """구현이 내보낸 사건들을 진술의 사건(튜플)과 견줄 꼴로. 사건의 값에 목록이나 사전을 실어도 멈추지 않고 어긋남이
    된다(진술의 사건은 싣지 않음). 예전에는 Counter 가 목록을 셀 수 없어 TypeError 로 멈췄다(평가 반복 3바퀴의 멈춤 다).
    목록이 아닌 사건은 글과 사전이면 예전처럼 글자나 열쇠로 나누고, 수 따위(예전에는 TypeError)는 그 값 하나로 본다."""
    out = []
    for x in got:
        if isinstance(x, (list, tuple)):
            out.append(tuple(frozen(y) for y in x))
        elif isinstance(x, (str, dict)):
            out.append(tuple(x))
        else:
            out.append((x,))
    return out


def shown(got):
    """불일치의 글에 적을 구현의 사건들(fmt_ems 의 꼴). 실은 값은 구현이 돌려준 꼴 그대로 적고, 사건의 꼴이 아닌 것(수, 빈
    목록 따위)은 JSON 으로 적는다(예전에는 빈 목록에서 IndexError)."""
    def one(x):
        t = tuple(x) if isinstance(x, (list, tuple, str, dict)) else ()
        return fmt_em(t) if t else json.dumps(x, ensure_ascii=False)
    return ", ".join(sorted(one(x) for x in got)) or "nothing"


def compare(model, r, got, obs, cache=None):
    """구현의 출력(got, obs)이 진술의 걸음 r 과 다르면 그 다름의 글, 같으면 None. cache 는 r 마다의 기대를 모은다."""
    hit = cache.get(id(r)) if cache is not None else None
    if hit is None:
        hit = (r, Counter(r.em), model.observe(r.st))
        if cache is not None:
            cache[id(r)] = hit   # r 을 함께 두어 id 가 다시 쓰이지 않게 한다
    _, want, (states, dyn) = hit
    if want != Counter(emitted(got)):
        return part("test-mismatch", "emits", emits=shown(got))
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
            return part("test-mismatch", "observe", value=json.dumps(obs, ensure_ascii=False))
        return None

    def fields(keys):
        return part("test-mismatch", "fields", fields=", ".join(f"{k} {obs.get(k)}" for k in keys))

    if "order_state" in obs:      # 예전 꼴: 생애 주기 대상의 상태와 재고의 reserved
        reserved = dyn.get("Stock.reserved", {s: 0 for s in model.world.stocks})
        if obs["order_state"] != states or obs.get("reserved") != reserved:
            return part("test-mismatch", "state", orders=obs["order_state"], reserved=obs.get("reserved"))
        other = sorted(k for k in dyn if k != "Stock.reserved")   # 예전 꼴에 없는 열쇠는 새 꼴로 견준다
        if any(obs.get(k) != dyn[k] for k in other):
            return fields(other)
        return None
    exp = dict(dyn)
    if model.state_field is not None:   # reactions 표(상태 없는 feature)에는 상태 필드가 없다(독립 검토)
        exp[f"{model.subject}.{model.state_field}"] = states
    if any(obs.get(k) != v for k, v in exp.items()):
        return fields(sorted(exp))
    return None


def run_test(args):
    res = new("test")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world)
        refusal = refuse_values(feat, "test --impl")    # 받는 사건의 값을 싣는 구현 접점은 아직 없다(C-37 라)
        if refusal is not None:
            raise refusal
        model = Model(vocab, feat, world, memo={})   # 무작위 실행이 같은 상태를 거듭 지나므로 걸음을 모은다
        rep = explore(model, args.max_states)
    except GoetheError as e:
        return failed(res, e)
    res.update(feature=feat.name, impl=os.path.basename(args.impl), mismatch=None, evidence=None)
    if closure(feat, vocab) or exploration_problems(model, rep):
        res["spec_ok"] = False
        res["refusal"] = add(res, diag("spec-not-checked", {"file": rel(feat.path), "role": "feature"}))
        return finish(res, 1)
    res["spec_ok"] = True
    try:
        need_file("impl", args.impl)
    except GoetheError as e:
        return failed(res, e)
    # 구현이 스스로 찍는 글은 모아 두었다가 예전과 같은 자리에 찍는다(불러올 때는 머리 앞, 돌릴 때는 머리 뒤).
    # --json 의 출력이 구현의 글로 깨지지 않게 하려는 것이기도 하다.
    res["impl_output"] = {"load": "", "run": ""}
    wd = world_dict(vocab, world)
    deadline = time.monotonic() + IMPL_TIMEOUT
    try:
        host, res["impl_output"]["load"] = start_impl(args.impl, wd, deadline)
    except GoetheError as e:
        return failed(res, e)
    run = Runner(args.impl, wd, deadline, host)
    try:
        return compare_all(args, res, model, rep, feat, vocab, world, run)
    except GoetheError as e:
        return failed(res, e)
    finally:
        res["impl_output"]["run"] = "".join(run.out)
        run.close()


class Runner:
    """구현의 프로세스에 전수 대조와 무작위 실행을 묶어 보낸다. 프로세스가 도중에 끝나면 새 프로세스에서
    그 묶음을 하나씩 다시 보내 어느 건에서 끝나는지 찾는다."""

    def __init__(self, path, wd, deadline, host):
        self.path, self.wd, self.deadline, self.host = path, wd, deadline, host
        self.out, self.pending = [], None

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
        results, out = [], ""
        for i, item in enumerate(items):        # 하나씩 다시 보내 프로세스가 끝나는 항목을 찾는다
            try:
                reply = self.send(key, item)
            except HostDied as e:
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

    def send(self, key, item):
        if self.host is None:
            self.host, _ = start_impl(self.path, self.wd, self.deadline)
        try:
            return self.host.request({key: [item]})
        except HostDied:
            self.close()
            raise

    def shortest(self, steps):
        """새 프로세스에 사건열 steps 의 앞부분을 넣어 가며 프로세스가 끝나는 가장 짧은 길이 n 과, 길이 n - 1 의
        답(끝나기 전의 걸음들. 없으면 None)을 돌려준다. 다시 끝나지 않으면 n 은 None 이다."""
        before = None
        for n in range(1, len(steps) + 1):
            try:
                reply = self.send("walks", steps[:n])
            except HostDied:
                return n, before
            if reply.get("fail"):
                return None, before
            before = reply
        return None, before


def wire(key, chunk):
    """묶음 하나를 구현의 프로세스에 보낼 꼴로."""
    if key == "cases":
        return [[tr, evn, o] for tr, evn, o, _, _ in chunk]
    return [[[evn, o] for evn, o, _, _ in w] for w in chunk]


def steps_of(key, item):
    """항목 하나가 구현에 넣는 사건열."""
    return item[0] + [[item[1], item[2]]] if key == "cases" else item


def shift(r, base, key):
    """하나씩 다시 보낸 답의 글 자리를 앞선 답들의 글 뒤로 민다."""
    if key == "cases":
        return [r[0], r[1], r[2] + base]
    return [[x[0], x[1], x[2] + base] for x in r]


def compare_all(args, res, model, rep, feat, vocab, world, run):
    """도달 가능한 모든 상태의 모든 사건(전수 대조)과 무작위 실행으로 구현을 진술과 견준다."""
    skip = ("handled", "impossible", "no-row", "guard-error", "wd")

    def fail(tr, pre, r, o, what):
        d = diag("test-mismatch", {"file": rel(args.impl), "role": "impl"}, trace=tr, n=len(tr),
                 expected=describe(model, pre, r, o), actual=what, row=r.row)
        res["mismatch"] = add(res, d)
        return finish(res, 1)

    def broke(tr, fault, died):
        """구현이 시나리오 tr 의 마지막 사건에서 예외를 내거나 프로세스가 끝났다."""
        st = model.initial()
        for e, oo in tr[:-1]:
            st = safe_step(model, st, e, oo).st
        r = safe_step(model, st, tr[-1][0], tr[-1][1])
        if fault is not None:
            what = part("test-mismatch", "raised", exception=fault["exception"], detail=fault["detail"])
        else:
            what = part("test-mismatch", "exited", status=died[1])
        return fail(tr, st, r, tr[-1][1], what)

    def unstable(died):
        if died is not None and died[0] is None:   # 하나씩 다시 넣으면 끝나지 않는다. 시나리오를 댈 수 없다
            raise GoetheError("impl-unstable", {"file": rel(args.impl), "role": "impl"}, status=died[1])

    def cut(steps, fault, died):
        """예외가 났거나 프로세스가 끝난 걸음까지의 시나리오."""
        n = fault["at"][1] + 1 if fault is not None else (died[2] or len(steps))
        return steps[:n]

    cases = []                                   # 너비 우선 순서라 처음 찾은 반례가 가장 짧다
    for st in rep["order"]:
        tr = rep["trace"](st)
        for o in model.order_ids:
            for evn in feat.received:            # 가정을 깨는 사건도 포함한다 (if broken 대조)
                r = safe_step(model, st, evn, o)
                if r.kind not in skip:
                    cases.append((tr, evn, o, st, r))
    exhaustive = len(cases)
    jobs = [("cases", cases[k:k + CHUNK]) for k in range(0, len(cases), CHUNK)]
    if jobs:
        run.post(jobs[0][0], wire(*jobs[0]))   # 구현이 첫 묶음을 도는 동안 무작위 실행을 정한다

    rng = random.Random(args.seed)
    walks = []                                   # 걸음은 모델만으로 미리 정한다. 구현의 출력은 걸음을 바꾸지 않는다
    edges = {}      # (엔티티, 필드) → 범위의 끝에서 끊은 무작위 실행의 수(결정 163)
    for _ in range(args.walks):
        st, steps = model.initial(), []
        for _ in range(args.length):
            o, evn = rng.choice(model.order_ids), rng.choice(feat.received)
            r = safe_step(model, st, evn, o)
            if r.kind in skip:
                continue
            steps.append((evn, o, st, r))
            st = r.st
            if model.bounds and model.beyond(st):
                # 범위의 끝: bound 를 넘는 걸음까지 견주고 그 뒤로는 걷지 않는다. 탐색이 그 자리에서 끊는 것과 같다
                # (결정 138을 test 에 그대로 댐, 결정 163). 전수 대조는 탐색이 끊은 상태에서 나아가지 않으므로 이미 그렇다
                for field in {model.dyn[j][::2] for j, n in model.bounds.items() if st[1][j] > n}:
                    edges[field] = edges.get(field, 0) + 1
                break
        walks.append(steps)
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
                tr, evn, o, st, r = chunk[j]
                what = compare(model, r, got, obs, expected)
                if what:
                    run.out.append(out[:pos])
                    return fail(tr + [(evn, o)], st, r, o, what)
        else:
            for j, got_steps in enumerate(results):
                for n, (got, obs, pos) in enumerate(got_steps):
                    evn, o, st, r = chunk[j][n]
                    what = compare(model, r, got, obs, expected)
                    if what:
                        run.out.append(out[:pos])
                        return fail([(e, oo) for e, oo, _, _ in chunk[j][:n + 1]], st, r, o, what)
        run.out.append(out)
        unstable(died)
        if fault is not None or died is not None:
            i = fault["at"][0] if fault is not None else died[0]
            if key == "cases":
                tr, evn, o, _, _ = chunk[i]
                steps = tr + [(evn, o)]
            else:
                steps = [(e, oo) for e, oo, _, _ in chunk[i]]
            return broke(cut(steps, fault, died), fault, died)
    cases = exhaustive + sum(len(w) for w in walks)
    res.update(states=rep["states"], exhaustive=exhaustive, walks=args.walks, length=args.length,
               random=cases - exhaustive, cases=cases)
    if vocab.grammar == 2:      # 범위의 끝에서 끊은 무작위 실행(결정 163). 옛 꼴의 범위에는 bound 가 없어 키를 두지 않는다(결정 140)
        res["scope_edges"] = [{"field": f"{k}.{f}", "n": world.bounds[(k, f)], "count": c}
                              for (k, f), c in sorted(edges.items())]
    ih = file_hash(args.impl)
    ids = ["lifecycle"] + [i["id"] for i in feat.invariants]
    rel_impl = os.path.relpath(os.path.abspath(args.impl), os.path.dirname(ledger_path(args.feature)))
    detail = f"tested {cases} cases, {os.path.basename(args.impl)}@{ih}"
    res["evidence"] = {"kind": "tested", "detail": detail, "statements": ids, "impl_hash": ih}
    try:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "tested", detail, ids,
                      meta={"tested_impl": {"path": rel_impl, "hash": ih, "walks": args.walks, "length": args.length,
                                             "seed": args.seed, "max_states": args.max_states}})
    except GoetheError as e:
        return failed(res, e)
    return finish(res, 0)


def print_test(res):
    if "spec_ok" not in res:
        return
    if not res["spec_ok"]:
        print(res["refusal"]["message"])
        return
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
    print(f"  전수 대조  : 도달 가능한 상태 {res['states']}개 × 모든 사건 = {res['exhaustive']}건")
    print(f"  무작위 실행: {res['walks']}회 × 최대 {res['length']}걸음 = {res['random']}건")
    for e in res.get("scope_edges", []):
        print(f"  범위의 끝  : {e['field']} 이(가) bound {e['n']} 을(를) 넘은 걸음에서 무작위 실행 {e['count']}회를 끊었습니다")
    print(f"  위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다")
    print(f"\n결과: 통과. 'tested {res['cases']} cases' 증거를 구현 해시 {res['evidence']['impl_hash']} 에 묶어 기록했습니다.")
