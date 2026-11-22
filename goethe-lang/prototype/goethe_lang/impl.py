# -*- coding: utf-8 -*-
"""구현 대조(명령 test): 진술의 모델과 구현을 같은 사건열로 돌려 출력과 관찰 상태를 견준다.

도달 가능한 모든 상태에서 모든 사건을 넣어 보고(전수 대조), 무작위 실행을 더한다.
구현은 Service(world), handle(사건, 주문), observe() 세 접점을 가진 Python 클래스다.
"""
import importlib.util
import os
import random
import sys
from collections import Counter

from .closure import closure
from .evidence import file_hash, hashes, ledger_path, ledger_record
from .explore import exploration_problems, explore
from .fmt import describe, fmt_ems, fmt_trace
from .model import Model, safe_step
from .syntax import load


def load_impl(path):
    path = os.path.abspath(path)
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("goethe_impl_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Service


def world_dict(world):
    return {"stocks": dict(world.stocks), "orders": {o: list(l) for o, l in world.orders.items()}}


def compare(model, r, got, obs):
    exp_os, exp_rs = model.observe(r.st)
    if Counter(r.em) != Counter(tuple(x) for x in got):
        return f"emits {fmt_ems([tuple(x) for x in got])}"
    if obs["order_state"] != exp_os or obs["reserved"] != exp_rs:
        return f"사건은 같지만 상태가 다릅니다: 주문 {obs['order_state']}, 예약 {obs['reserved']}"
    return None


def cmd_test(args):
    vocab, feat, world = load(args.feature, args.world)
    model = Model(vocab, feat, world)
    rep = explore(model, args.max_states)
    if closure(feat, vocab) or exploration_problems(model, rep):
        print("진술 자체가 check 를 통과하지 못합니다. 먼저 check 를 실행해 고쳐야 합니다.")
        return 1
    Service = load_impl(args.impl)
    wd = world_dict(world)
    skip = ("handled", "impossible", "no-row", "guard-error", "wd")
    print(f"구현 {os.path.basename(args.impl)} 을(를) 기능 {feat.name} 와(과) 대조\n")

    def fail(tr, pre, r, o, what):
        print(f"불일치 발견  (가장 짧은 반례, 사건 {len(tr)}개)")
        print(f"  시나리오          : {fmt_trace(tr)}")
        print(f"  진술이 요구하는 것: {describe(model, pre, r, o)}")
        print(f"  구현이 한 것      : {what}")
        print("\n결과: 실패. 증거를 기록하지 않았습니다.")
        return 1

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
    print(f"  전수 대조  : 도달 가능한 상태 {rep['states']}개 × 모든 사건 = {exhaustive}건")
    print(f"  무작위 실행: {args.walks}회 × 최대 {args.length}걸음 = {cases - exhaustive}건")
    print(f"  위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다")
    ih = file_hash(args.impl)
    ids = ["lifecycle"] + [i["id"] for i in feat.invariants]
    rel = os.path.relpath(os.path.abspath(args.impl), os.path.dirname(ledger_path(args.feature)))
    ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "tested",
                  f"tested {cases} cases, {os.path.basename(args.impl)}@{ih}", ids,
                  meta={"tested_impl": {"path": rel, "hash": ih}})
    print(f"\n결과: 통과. 'tested {cases} cases' 증거를 구현 해시 {ih} 에 묶어 기록했습니다.")
    return 0
