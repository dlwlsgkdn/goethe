# -*- coding: utf-8 -*-
"""명령 check: 닫힘 검사, 유한 범위 탐색, 행별 시나리오, 예시를 차례로 보인다.

모두 통과하면 'checked up to <범위>' 증거를 장부에 기록한다.
"""
from .closure import closure
from .evidence import hashes, ledger_record
from .explore import exploration_problems, explore, run_example
from .fmt import describe, fmt_trace
from .model import Model
from .syntax import load


def cmd_check(args):
    vocab, feat, world = load(args.feature, args.world)
    print(f"기능 {feat.name}  (어휘 {vocab.name}, 범위 {world.name}: "
          f"주문 {len(world.orders)}개, 재고 {len(world.stocks)}종)\n")
    bad = False

    print("[1/4] 닫힘 검사")
    problems = closure(feat, vocab)
    for p in problems:
        print(f"  오류  {p}")
    if not problems:
        cells = len(vocab.states) * len(feat.received)
        print(f"  통과  상태 {len(vocab.states)} × 수신 사건 {len(feat.received)} = {cells}칸이 모두 채워져 있습니다")
    bad |= bool(problems)

    print("\n[2/4] 유한 범위 탐색")
    model = Model(vocab, feat, world)
    rep = explore(model, args.max_states)
    if rep["truncated"]:
        print(f"  상태 {rep['states']}개, 전이 {rep['edges']}개까지만 확인했습니다")
    else:
        print(f"  도달 가능한 상태 {rep['states']}개, 전이 {rep['edges']}개를 모두 확인했습니다")
    probs = exploration_problems(model, rep)
    for who, msg, tr in probs:
        print(f"  오류  [{who}] {msg}")
        if tr is not None:
            print(f"        시나리오: {fmt_trace(tr)}")
    if not probs:
        n, k = len(feat.invariants), len(feat.within)
        print(f"  통과  불변식 {n}개, 기한 {k}개의 조건, impossible 주장, 타이머 탈출, "
              f"뺄셈의 근거가 모든 상태에서 성립합니다")
    bad |= bool(probs)
    for row, handler in sorted(rep["frontier"].items(), key=lambda x: int(x[0])):
        print(f"  참고  lifecycle #{row} 은 {handler} 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다")

    print("\n[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)")
    for r in feat.rows:
        if r["id"] in rep["reached"]:
            tr, pre, res, o = rep["reached"][r["id"]]
            print(f"  #{r['id']:<3}{fmt_trace(tr)}")
            print(f"       ⇒ {describe(model, pre, res, o)}")

    print("\n[4/4] 예시 (사람이 답한 판별 질문)")
    for ex in feat.examples:
        ok = run_example(model, ex)
        bad |= not ok
        tr = fmt_trace(ex["trace"])
        print(f"  {'통과' if ok else '충돌'}  {ex['id']}  {tr}  ⇒  {ex['expect_text']}")
    if not feat.examples:
        print("  (없음)")

    if bad:
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
        return 1
    ids = ["lifecycle"] + [i["id"] for i in feat.invariants] + [w["id"] for w in feat.within]
    ledger_record(args.feature, feat.name, hashes(feat, vocab, world),
                  "checked", f"checked up to {world.name}", ids)
    print(f"\n결과: 통과. 'checked up to {world.name}' 증거를 장부에 기록했습니다.")
    return 0
