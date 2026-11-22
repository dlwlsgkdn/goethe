# -*- coding: utf-8 -*-
"""로그 감시(명령 monitor).

운영 사건 로그(JSON 줄)를 진술의 모델에 차례로 넣어 빠진 출력, 진술에 없는 출력, 깨진 가정, 넘긴 기한을 찾는다.
증거(monitored)는 로그가 실제로 시험한 문장에만 기록한다.
"""
import json
import os
from collections import Counter

from .evidence import hashes, ledger_record
from .fmt import fmt_em, fmt_ems, fmt_ev
from .model import Model, View, ev, safe_step
from .syntax import load


def cmd_monitor(args):
    vocab, feat, world = load(args.feature, args.world)
    model = Model(vocab, feat, world)
    st, expected, last_in, findings = model.initial(), Counter(), None, []
    deadlines, t = [], 0
    n_in = n_out = 0
    exercised = set()   # 이 로그가 실제로 시험한 문장. 증거는 여기에 든 문장에만 기록한다.

    def flush():
        missing = +expected
        if missing:
            findings.append(f"t={last_in[0]}s {fmt_ev(last_in[1:])}: 진술이 요구한 출력이 없습니다: "
                            f"{fmt_ems(list(missing.elements()))}")
        expected.clear()

    def check_deadlines(now, final=False):
        for d in list(deadlines):
            if now > d["due"] or (final and now >= d["due"]):
                env = {d["w"]["var"]: ("order", d["o"])}
                if not ev(d["w"]["expr"], env, View(model, st)):
                    findings.append(f"기한 {d['w']['id']} 위반: {d['o']} 가 {d['start']}s 의 "
                                    f"{d['w']['event']} 이후 {d['w']['seconds']}초 안에 조건을 만족하지 못했습니다 "
                                    f"(t={d['due']}s 시점 상태 {model.ostate(st, d['o'])})")
                exercised.add(d["w"]["id"])
                deadlines.remove(d)

    with open(args.log, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            t = rec["t"]
            check_deadlines(t)
            if rec["dir"] == "in":
                flush()
                n_in += 1
                evn, o = rec["event"], rec["order"]
                last_in = (t, evn, o)
                c = model.constraint_for.get(evn)
                if c:
                    exercised.add(c["id"])
                if c and not model.constraint_ok(st, c, o):
                    findings.append(f"t={t}s {fmt_ev((evn, o))}: 가정 {c['id']} 이(가) 깨진 것이 관측되었습니다")
                r = safe_step(model, st, evn, o)
                if r.kind == "handled":
                    continue
                st = r.st
                expected.update(r.em)
                for em in r.em:
                    for w in feat.within:
                        if em[0] == w["event"]:
                            deadlines.append({"w": w, "o": em[1], "start": t, "due": t + w["seconds"]})
            else:
                n_out += 1
                tup = tuple([rec["event"], rec["order"]] + ([rec["sku"], rec["qty"]] if "sku" in rec else []))
                if expected[tup] > 0:
                    expected[tup] -= 1
                else:
                    findings.append(f"t={t}s: 진술에 없는 출력 {fmt_em(tup)}")
    flush()
    check_deadlines(t, final=True)
    print(f"로그 {os.path.basename(args.log)}: 수신 사건 {n_in}개, 송신 사건 {n_out}개를 기능 {feat.name} 와(과) 대조\n")
    for f_ in findings:
        print(f"  발견  {f_}")
    if deadlines:
        print(f"  참고  로그가 끝나서 판정하지 못한 기한 {len(deadlines)}건")
    if findings:
        print("\n결과: 위반이 관측되었습니다.")
        return 1
    ids = [a["id"] for a in feat.assumptions if a["constraint"]] + [w["id"] for w in feat.within]
    seen = [i for i in ids if i in exercised]
    unseen = [i for i in ids if i not in exercised]
    if not seen:
        print("  위반 없음. 다만 이 로그에는 감시 대상 문장을 시험하는 사건이 하나도 없습니다.")
        print("\n결과: 위반은 없지만 증거도 없습니다. 장부에 기록하지 않았습니다.")
        return 0
    print("  위반 없음. 동작이 진술과 일치하고, 가정과 기한이 지켜졌습니다.")
    for i in unseen:
        print(f"  참고  {i}: 이 로그에는 이 문장을 시험하는 사건이 없어 증거를 기록하지 않습니다")
    ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored",
                  f"monitored, {os.path.basename(args.log)}", seen)
    if unseen:
        print(f"\n결과: 통과. 'monitored' 증거를 {', '.join(seen)} 에만 기록했습니다.")
    else:
        print("\n결과: 통과. 'monitored' 증거를 장부에 기록했습니다.")
    return 0
