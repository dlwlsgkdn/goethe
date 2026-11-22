# 무수정 goethe.py 의 parse_feature 만으로 상태별 묶음 표와 격자를 지을 수 있는지 확인
import sys, unicodedata
sys.path.insert(0, ".")
import goethe
def w(s):  # 한글 2칸
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)
for name in ["place_order.goethe", "place_order_missing_row.goethe", "place_order_v2.goethe"]:
    vocab, feat, world = goethe.load(name)
    rows = feat.rows
    groups, prev = [], None
    for r in rows:
        key = ", ".join(r["in"])
        if key != prev:
            groups.append([key, []]); prev = key
        groups[-1][1].append(r)
    def cells(r):
        on = r["on"]
        if r["kind"] == "transition":
            em = [n + (" per line" if per else "") for n, per in r["emits"]] or ["nothing"]
            return on, r["guard_text"], r["next"], em
        tail = {"ignored": "ignored", "impossible": "impossible since " + ", ".join(r["since"]),
                "handled": "handled by " + (r["handler"] or "")}[r["kind"]]
        return on, tail, None, None
    mx = {"on": 0, "when": 0, "next": 0, "emits": 0, "tail": 0}
    for g, rs in groups:
        for r in rs:
            on, when, nxt, em = cells(r)
            mx["on"] = max(mx["on"], max(w(x) + 1 for x in on) - 1 + (1 if len(on) > 1 else 0))
            if nxt is None:
                mx["tail"] = max(mx["tail"], w(when))
            else:
                mx["when"] = max(mx["when"], w(when)); mx["next"] = max(mx["next"], w(nxt))
                mx["emits"] = max(mx["emits"], max(w(x) for x in em) + (1 if len(em) > 1 else 0))
    print(name, "rows", len(rows), "groups", [(g, len(rs)) for g, rs in groups], mx)
    # 격자: 상태 x 사건
    states = vocab.enums["OrderState"] if hasattr(vocab, "enums") and "OrderState" in vocab.enums else None
    grid = {}
    for r in rows:
        for s in r["in"]:
            for e in r["on"]:
                grid.setdefault((s, e), []).append(r["id"])
    sts = sorted({s for s, _ in grid}); evs = feat.received
    empty = [(s, e) for s in sts for e in evs if (s, e) not in grid]
    print("   grid", len(sts), "x", len(evs), "empty cells:", empty)
