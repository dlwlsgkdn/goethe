# -*- coding: utf-8 -*-
"""사건, 시나리오, 한 걸음의 결과(model.Res)를 사람이 읽는 글로 바꾼다.

여러 명령의 출력이 같은 꼴을 쓰도록 한곳에 둔다.
"""


def fmt_ev(e):
    return f"{e[0]}({e[1]})"


def fmt_em(t):
    return f"{t[0]}({', '.join(str(x) for x in t[1:])})"


def fmt_ems(em):
    return ", ".join(sorted(fmt_em(x) for x in em)) or "nothing"


def fmt_trace(tr):
    return " → ".join(fmt_ev(e) for e in tr) if tr else "(시작 상태)"


def describe(m, pre, r, o):
    if r.kind == "broken":
        return f"가정 {r.info} 위반으로 처리: 사건을 버리고 emits {fmt_ems(r.em)}"
    # 가정이 깨졌지만 drop 이 없어 표대로 처리한 걸음은 info 에 그 가정이 있다(C-20 비교, 발견 12)
    kept = f", 가정 {r.info} 위반이지만 사건을 버리지 않음" if r.info else ""
    if r.kind == "ignored":
        return f"무시{(' (emits ' + fmt_ems(r.em) + ')') if r.em else ''}  (lifecycle #{r.row}{kept})"
    if r.kind == "transition":
        return (f"{o}: {m.ostate(pre, o)} → {m.ostate(r.st, o)}, emits {fmt_ems(r.em)}"
                f"  (lifecycle #{r.row}{kept})")
    if r.kind == "handled":
        return f"{r.info} 기능이 처리  (lifecycle #{r.row})"
    if r.kind == "impossible":
        return f"일어날 수 없다고 진술한 칸  (lifecycle #{r.row})"
    if r.kind == "wd":
        return f"잘 정의되지 않음: {r.info}"
    return f"{r.kind} {r.info}"
