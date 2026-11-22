# -*- coding: utf-8 -*-
"""실험 4: 검사기 출력을 '글자를 바꾸지 않고' 줄 단위로 꾸미는 조판기 시제품.
  - 줄마다 종류를 붙여 <span> 으로 감싼다. 태그를 걷어낸 글자열이 원문과 같아야 한다.
  - 어떤 규칙에도 안 걸리는 줄의 수를 센다.
실험 5: lifecycle 표를 goethe.py:502 와 같은 규칙으로 쪼개 상태별로 묶는다.
실험 6: --max-states 20000 을 준 큰 범위의 시간."""
import html
import os
import re
import sys
import time

sys.dont_write_bytecode = True  # 저장소로 옮기며 더함: research/ 안에 __pycache__ 를 남기지 않는다
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner  # noqa: E402

RULES = [
    ("blank",    re.compile(r"^$")),
    ("head",     re.compile(r"^(기능|구현|로그|감사 보고:|의미 diff:) ")),
    ("step",     re.compile(r"^\[\d/\d\] ")),
    ("verdict",  re.compile(r"^(결과|판정): ")),
    ("fatal",    re.compile(r"^오류: ")),
    ("precheck", re.compile(r"^진술 자체가 check 를 통과하지 못합니다")),
    ("label",    re.compile(r"^  (오류|통과|참고|충돌|발견|주의|약화|추가|강화|변경)  ")),
    ("scenario", re.compile(r"^ +시나리오 ?: ")),
    ("rowcase",  re.compile(r"^  #\d+ +\S")),
    ("arrow",    re.compile(r"^ +⇒ ")),
    ("qhead",    re.compile(r"^  질문 \d+ / \d+ ")),
    ("qline",    re.compile(r"^    (현재 진술|변이     |어느 쪽이 의도입니까\?)")),
    ("section",  re.compile(r"^(진술 스스로 배제한 변이|이미 답한 변이|사람이 답해야 하는 질문|동작의 차이|보증의 변화|새 진술의 자체 검사|사람이 이전에 답한 예시와의 충돌|신뢰 목록|불일치 발견)")),
    ("bullet",   re.compile(r"^  - ")),
    ("before",   re.compile(r"^    (이전|이후): ")),
    ("kv",       re.compile(r"^  (전수 대조  |무작위 실행|위임 D\d|진술이 요구하는 것|구현이 한 것      |가정 \d+개|위임 \d+개|관할 밖 \d+개|다른 기능에 넘긴 칸|이 기능 밖의 문장에 기댄 것)")),
    ("audithd",  re.compile(r"^  문장 +요구 +상태 +달성한 증거$")),
    ("auditrow", re.compile(r"^  (lifecycle|[A-Z]\d+) +\S.* (충족|미달)")),
    ("plain2",   re.compile(r"^  (없음|통과|위반 없음\.|\(없음\))")),
    ("limit",    re.compile(r"^  상태 \d+개, 전이 \d+개까지만 확인했습니다|^  도달 가능한 상태 \d+개")),
]
REF = re.compile(r"lifecycle #\d+|\[[A-Z]\d+\]|\b[AEILDOT]\d+\b|#\d+")


def typeset(text):
    out, unmatched = [], []
    for ln in text.split("\n"):
        kind = next((k for k, rx in RULES if rx.search(ln)), None)
        if kind is None:
            kind = "plain"
            unmatched.append(ln)
        pos, parts = 0, []
        for m in REF.finditer(ln):            # 행·문장 번호는 표의 그 행으로 가는 고리
            parts.append(html.escape(ln[pos:m.start()]))
            parts.append('<a class="ref" href="#%s">%s</a>' % (html.escape(m.group(0).strip("[]#").replace("lifecycle #", "row")), html.escape(m.group(0))))
            pos = m.end()
        parts.append(html.escape(ln[pos:]))
        out.append('<span class="ln %s">%s</span>' % (kind, "".join(parts)))
    return "\n".join(out), unmatched


def strip(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h))


F = runner.example_files()
jobs = {
    "demo9": [["check", "place_order.goethe"], ["check", "place_order_missing_row.goethe"],
              ["test", "place_order.goethe", "--impl", "order_service.py"],
              ["test", "place_order.goethe", "--impl", "order_service_buggy.py"],
              ["questions", "place_order.goethe"], ["diff", "place_order.goethe", "place_order_v2.goethe"],
              ["monitor", "place_order.goethe", "log_ok.jsonl"], ["monitor", "place_order.goethe", "log_late.jsonl"],
              ["audit", "place_order.goethe"]],
}
total = miss = 0
kinds = set()
texts = []
for r in runner.run(F, jobs["demo9"]):
    texts.append(r["stdout"])
# 연습 6: I1 requires proved → check, audit
f6 = dict(F)
f6["place_order.goethe"] = f6["place_order.goethe"].replace(
    "given Inventory.I2\n      requires checked", "given Inventory.I2\n      requires proved", 1)
for r in runner.run(f6, [["check", "place_order.goethe"], ["audit", "place_order.goethe"]]):
    texts.append(r["stdout"])
# 상한
for r in runner.run(F, [["check", "place_order.goethe", "--max-states", "100"]]):
    texts.append(r["stdout"])
for t in texts:
    h, un = typeset(t)
    assert strip(h) == t, "글자가 달라짐"
    total += t.count("\n") + 1
    miss += len(un)
    kinds |= set(re.findall(r'class="ln (\w+)"', h))
    for u in un:
        print("   규칙 없음:", repr(u[:90]))
print("실험 4: 출력 %d건, %d줄. 태그를 걷어낸 글자열이 원문과 모두 같음. 규칙 %d개 중 쓰인 종류 %d개, 규칙에 안 걸린 줄 %d" % (
    len(texts), total, len(RULES), len(kinds), miss))
print("연습 6 audit 의 끝 5줄:")
print("\n".join(texts[10].rstrip("\n").split("\n")[-9:]))

# 실험 5: lifecycle 표
rows = []
for ln in F["place_order.goethe"].split("\n"):
    s = ln.strip()
    if s.startswith("|"):
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells[0] != "#":
            rows.append(cells)
groups = {}
for c in rows:
    groups.setdefault(c[1], []).append(c)
print("실험 5: 행 %d개, 상태별 묶음 %s, 칸 수 분포 %s" % (
    len(rows), {k: len(v) for k, v in groups.items()}, sorted({len(c) for c in rows})))
w = lambda i: max(max(len(p.strip()) for p in c[i].split(",")) for c in rows if len(c) > i)  # 쉼표에서 줄을 바꿨을 때 칸의 최대 글자 수
print("        쉼표에서 줄바꿈했을 때 칸별 최대 글자 수: on=%d when=%d next=%d emits=%d; 4칸 행의 끝말 최대 %d" % (
    w(2), w(3), w(4), w(5), max(len(c[3]) for c in rows if len(c) == 4)))

# 실험 6: 상한 20000
def world(n):
    lines = ["world w%d" % n, "  stock A: on_hand 3", "  stock B: on_hand 1", "  order o1: A x 2, B x 1", "  order o2: A x 1", "  order o3: A x 2"]
    lines += ["  order o%d: A x 1" % k for k in range(4, n + 1)]
    return "\n".join(lines) + "\n"
for n in (4, 5, 6):
    f = dict(F, **{"small.world": world(n)})
    for cmd in (["check", "place_order.goethe", "--max-states", "20000"], ["questions", "place_order.goethe", "--max-states", "20000"]):
        t0 = time.time()
        r = runner.run(f, [cmd])[0]
        tail = [l for l in r["stdout"].strip().split("\n") if "상한" in l or "도달 가능한" in l or l.startswith("오류:")]
        print("실험 6: 주문 %d개 %-9s 종료 %s  %.1fs  %s" % (n, cmd[0], r["exit"], time.time() - t0, (tail or ["-"])[0].strip()[:80]))
