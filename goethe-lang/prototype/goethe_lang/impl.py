# -*- coding: utf-8 -*-
"""구현 대조(명령 test): 진술의 모델과 구현을 같은 사건열로 돌려 출력과 관찰 상태를 견준다.

도달 가능한 모든 상태에서 모든 사건을 넣어 보고(전수 대조), 무작위 실행을 더한다.
구현은 Service(world), handle(사건, 인스턴스), observe() 세 접점을 가진 Python 클래스다.
접점의 꼴은 guide-ai.md 7절에 있다. 주문 접수의 예전 꼴(world["orders"], order_state, reserved)도 받는다.
"""
import contextlib
import importlib.util
import io
import os
import random
import sys
from collections import Counter

from .closure import closure
from .errors import GoetheError
from .ledger import file_hash, hashes, ledger_path, ledger_record
from .explore import exploration_problems, explore
from .fmt import describe, fmt_ems, fmt_trace
from .lint import check_world_stocks, load
from .model import Model, safe_step
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import need_file, rel


def load_impl(path):
    path = os.path.abspath(path)
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("goethe_impl_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Service


def world_dict(vocab, world):
    """구현에 넘기는 범위. entities 는 범위 파일에 적힌 값 그대로이고, 목록 필드는 (값, 값) 항목의 목록이다."""
    ents = {}
    for kind, recs in world.ents.items():
        ent = vocab.entities[kind]
        lst = ent.list_field()
        ents[kind] = {}
        for i, rec in recs.items():
            d = dict(rec["fields"])
            if lst and lst not in ent.implicit_fields:
                d[lst] = list(rec["items"])
            ents[kind][i] = d
    return {"stocks": dict(world.stocks), "orders": {o: list(l) for o, l in world.orders.items()},
            "entities": ents}


def compare(model, r, got, obs):
    states, dyn = model.observe(r.st)
    if Counter(r.em) != Counter(tuple(x) for x in got):
        return part("test-mismatch", "emits", emits=fmt_ems([tuple(x) for x in got]))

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
    exp = dict(dyn, **{f"{model.subject}.{model.state_field}": states})
    if any(obs.get(k) != v for k, v in exp.items()):
        return fields(sorted(exp))
    return None


def run_test(args):
    res = new("test")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world)
        model = Model(vocab, feat, world)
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
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        Service = load_impl(args.impl)
    res["impl_output"]["load"] = buf.getvalue()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            return compare_all(args, res, model, rep, feat, vocab, world, Service)
    finally:
        res["impl_output"]["run"] = buf.getvalue()


def compare_all(args, res, model, rep, feat, vocab, world, Service):
    """도달 가능한 모든 상태의 모든 사건(전수 대조)과 무작위 실행으로 구현을 진술과 견준다."""
    wd = world_dict(vocab, world)
    skip = ("handled", "impossible", "no-row", "guard-error", "wd")

    def fail(tr, pre, r, o, what):
        d = diag("test-mismatch", {"file": rel(args.impl), "role": "impl"}, trace=tr, n=len(tr),
                 expected=describe(model, pre, r, o), actual=what, row=r.row)
        res["mismatch"] = add(res, d)
        return finish(res, 1)

    cases = 0
    for st in rep["order"]:                      # 너비 우선 순서라 처음 찾은 반례가 가장 짧다
        tr = rep["trace"](st)
        for o in model.order_ids:
            for evn in feat.received:            # 가정을 깨는 사건도 포함한다 (if broken 대조)
                r = safe_step(model, st, evn, o)
                if r.kind in skip:
                    continue
                svc = Service(wd)
                for e, oo in tr:
                    svc.handle(e, oo)
                what = compare(model, r, svc.handle(evn, o), svc.observe())
                cases += 1
                if what:
                    return fail(tr + [(evn, o)], st, r, o, what)
    exhaustive = cases
    rng = random.Random(args.seed)
    for _ in range(args.walks):
        svc, st, tr = Service(wd), model.initial(), []
        for _ in range(args.length):
            o, evn = rng.choice(model.order_ids), rng.choice(feat.received)
            r = safe_step(model, st, evn, o)
            if r.kind in skip:
                continue
            what = compare(model, r, svc.handle(evn, o), svc.observe())
            cases += 1
            if what:
                return fail(tr + [(evn, o)], st, r, o, what)
            tr.append((evn, o))
            st = r.st
    res.update(states=rep["states"], exhaustive=exhaustive, walks=args.walks, length=args.length,
               random=cases - exhaustive, cases=cases)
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
    print(f"  위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다")
    print(f"\n결과: 통과. 'tested {res['cases']} cases' 증거를 구현 해시 {res['evidence']['impl_hash']} 에 묶어 기록했습니다.")
