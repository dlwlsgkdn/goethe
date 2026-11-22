# -*- coding: utf-8 -*-
"""증거 장부와 감사(명령 audit).

명령이 얻은 증거를 .goethe-evidence.json 에 진술의 해시와 함께 적고, audit 가 문장별 요구와 견준다.
진술, 어휘, 범위 중 하나라도 바뀌면 이전 증거는 무효다. tested 증거는 구현 파일의 해시에도 묶인다.
"""
import hashlib
import json
import os

from .syntax import load, read_lines


# ───────────────────────── 증거 장부 ─────────────────────────

def spec_hash(*paths):
    h = hashlib.sha256()
    for p in paths:
        for ln in read_lines(p):
            norm = " ".join(ln.split())
            if norm:
                h.update(norm.encode("utf-8") + b"\n")
    return h.hexdigest()[:12]


def ledger_path(feature_path):
    return os.path.join(os.path.dirname(os.path.abspath(feature_path)), ".goethe-evidence.json")


def ledger_load(feature_path):
    p = ledger_path(feature_path)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def ledger_record(feature_path, feat_name, shash, kind, detail, stmt_ids, meta=None):
    led = ledger_load(feature_path)
    entry = led.get(feat_name)
    if not entry or entry.get("spec_hash") != shash:
        entry = {"spec_hash": shash, "items": {}}   # 진술이 바뀌면 이전 증거는 무효
    entry.update(meta or {})
    for sid in stmt_ids:
        entry["items"].setdefault(sid, {})[kind] = detail
    led[feat_name] = entry
    with open(ledger_path(feature_path), "w", encoding="utf-8") as fh:
        json.dump(led, fh, ensure_ascii=False, indent=2)


def hashes(feat, vocab, world):
    return spec_hash(feat.path, vocab.path, world.path)


# ───────────────────────── 명령: audit ─────────────────────────

def cmd_audit(args):
    vocab, feat, world = load(args.feature, args.world)
    shash = hashes(feat, vocab, world)
    entry = ledger_load(args.feature).get(feat.name, {})
    stale = bool(entry) and entry.get("spec_hash") != shash
    items = {} if stale else entry.get("items", {})
    print(f"감사 보고: {feat.name}   진술 해시 {shash}   {feat.approval}")
    if stale:
        print("  주의  장부의 증거는 다른 판의 진술에 대한 것이어서 모두 무효로 처리했습니다.")
    void = None   # tested 증거는 구현의 해시에도 묶인다. 구현이 바뀌었으면 무효다.
    if any("tested" in got for got in items.values()):
        impl = entry.get("tested_impl")
        if not impl:
            void = "어느 구현을 테스트했는지 장부에 기록이 없습니다"
        else:
            p = os.path.join(os.path.dirname(ledger_path(args.feature)), impl["path"])
            if not os.path.exists(p):
                void = f"구현 {impl['path']} 을(를) 찾을 수 없습니다"
            elif file_hash(p) != impl["hash"]:
                void = (f"구현 {impl['path']} 이(가) 테스트한 뒤에 바뀌었습니다 "
                        f"(기록 {impl['hash']}, 현재 {file_hash(p)})")
    if void:
        print(f"  주의  tested 증거를 무효로 처리했습니다: {void}.")
        items = {sid: {k: d for k, d in got.items() if k != "tested"} for sid, got in items.items()}
    rows = [("lifecycle", feat.lifecycle_requires)]
    rows += [(a["id"], a["requires"]) for a in feat.assumptions]
    rows += [(i["id"], i["requires"]) for i in feat.invariants]
    rows += [(w["id"], w["requires"]) for w in feat.within]
    unmet = 0
    print(f"\n  {'문장':<8}{'요구':<18}{'상태':<4}달성한 증거")
    for sid, req in rows:
        got = dict(items.get(sid, {}))
        if "assumed" in req:
            got["assumed"] = "assumed"
        ok = all(k in got for k in req)
        unmet += not ok
        shown = "; ".join(got[k] for k in sorted(got)) or "없음"
        print(f"  {sid:<10}{', '.join(sorted(req)) or '-':<20}{'충족' if ok else '미달'}  [{shown}]")
    print("\n신뢰 목록")
    opq = [a["id"] for a in feat.assumptions if a["opaque"]]
    print(f"  가정 {len(feat.assumptions)}개: {', '.join(a['id'] for a in feat.assumptions)}"
          + (f"   (그중 기계가 확인할 수 없는 것: {', '.join(opq)})" if opq else ""))
    print(f"  위임 {len(feat.delegated)}개: {', '.join(d['id'] for d in feat.delegated)}")
    print(f"  관할 밖 {len(feat.outside)}개: {', '.join(d['id'] for d in feat.outside)}")
    handed = [(r["id"], r["handler"]) for r in feat.rows if r["kind"] == "handled"]
    print(f"  다른 기능에 넘긴 칸 {len(handed)}개: "
          + ", ".join(f"#{i} → {h}" for i, h in handed))
    ext = [(i["id"], i["given"]) for i in feat.invariants if i["given"]]
    print(f"  이 기능 밖의 문장에 기댄 것 {len(ext)}개 (확인하지 않음): "
          + ", ".join(f"{i} given {g}" for i, g in ext))
    approved = feat.approval.startswith("approved")
    if not approved:
        print("\n  주의  승인되지 않은 진술입니다.")
    if unmet or not approved:
        print(f"\n결과: 실패. 요구 증거 미달 {unmet}건.")
        return 1
    print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")
    return 0
