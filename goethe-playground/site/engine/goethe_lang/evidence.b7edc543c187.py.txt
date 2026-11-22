# -*- coding: utf-8 -*-
"""증거 장부와 감사(명령 audit).

명령이 얻은 증거를 .goethe-evidence.json 에 진술의 해시와 함께 적고, audit 가 문장별 요구와 견준다.
진술, 어휘, 범위 중 하나라도 바뀌면 이전 증거는 무효다. tested 증거는 구현 파일의 해시에도 묶인다.
requires 가 없는 문장은 미달이다. assumed 는 증거가 아니므로 충족이 아니라 신뢰(증거 없음)로 보이고,
opaque 가정 말고는 요구할 수 없다(guide-ai.md 4절). 다른 문장의 assumed 는 미달이다(C-20, 발견 4).
"""
import hashlib
import json
import os

from .errors import GoetheError
from .lint import load
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import read_lines, rel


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
            try:
                led = json.load(fh)
            except ValueError:
                led = None
        if not isinstance(led, dict):
            raise GoetheError("ledger-syntax", {"file": rel(p), "role": "ledger"}, path=rel(p))
        return led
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

def run_audit(args):
    res = new("audit")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
    except GoetheError as e:
        return failed(res, e)
    shash = hashes(feat, vocab, world)
    try:
        entry = ledger_load(args.feature).get(feat.name, {})
    except GoetheError as e:
        return failed(res, e)
    stale = bool(entry) and entry.get("spec_hash") != shash
    items = {} if stale else entry.get("items", {})
    lpath, fpath = rel(ledger_path(args.feature)), rel(feat.path)
    res.update(feature=feat.name, spec_hash=shash, approval=feat.approval, stale=None, void=None)
    if stale:
        res["stale"] = add(res, diag("ledger-stale", {"file": lpath, "role": "ledger"}))
    void = None   # tested 증거는 구현의 해시에도 묶인다. 구현이 바뀌었으면 무효다.
    if any("tested" in got for got in items.values()):
        impl = entry.get("tested_impl")
        if not impl:
            void = part("tested-void", "no-record")
        else:
            p = os.path.join(os.path.dirname(ledger_path(args.feature)), impl["path"])
            if not os.path.exists(p):
                void = part("tested-void", "missing", path=impl["path"])
            elif file_hash(p) != impl["hash"]:
                void = part("tested-void", "changed", path=impl["path"], recorded=impl["hash"],
                            current=file_hash(p))
    if void:
        res["void"] = add(res, diag("tested-void", {"file": lpath, "role": "ledger"}, reason=void))
        items = {sid: {k: d for k, d in got.items() if k != "tested"} for sid, got in items.items()}
    sections = [("lifecycle", "lifecycle", feat.lifecycle_requires, feat.section_lines.get("lifecycle"))]
    sections += [(a["id"], "assumes", a["requires"], a.get("line")) for a in feat.assumptions]
    sections += [(i["id"], "always", i["requires"], i.get("line")) for i in feat.invariants]
    sections += [(w["id"], "within", w["requires"], w.get("line")) for w in feat.within]
    may_assume = {a["id"] for a in feat.assumptions if a["opaque"]}   # guide-ai.md 4절: assumed 는 opaque 가정에만
    res["rows"], unmet, on_trust = [], 0, []
    for sid, sec, req, line in sections:
        got = {k: d for k, d in items.get(sid, {}).items() if k != "assumed"}   # assumed 는 증거가 아니다
        misused = "assumed" in req and sid not in may_assume
        ok = bool(req) and not misused and all(k in got for k in req if k != "assumed")
        status = "unmet" if not ok else "trusted" if "assumed" in req else "met"
        row = {"statement": sid, "requires": sorted(req), "ok": ok, "status": status,
               "evidence": [got[k] for k in sorted(got)], "trusted": sorted(req & {"assumed"}),
               "diagnostic": None}
        where = {"file": fpath, "role": "feature", "section": sec, "line": line,
                 "statement": None if sid == "lifecycle" else sid}
        if not req:     # 요구가 없는 문장은 무엇으로도 확인되지 않는다. 충족으로 치지 않는다
            unmet += 1
            row["diagnostic"] = add(res, diag("requires-empty", where, id=sid))
        elif misused:   # 증거가 있어야 하는 문장을 증거 없이 믿고 넘기지 않는다
            unmet += 1
            row["diagnostic"] = add(res, diag("assumed-not-allowed", where, id=sid,
                                              missing=sorted(k for k in req if k not in got and k != "assumed")))
        elif not ok:
            unmet += 1
            missing = sorted(k for k in req if k not in got and k != "assumed")
            row["diagnostic"] = add(res, diag("evidence-unmet", where, id=sid, missing=", ".join(missing),
                                              kinds=missing))
        elif status == "trusted":
            on_trust.append(sid)
        res["rows"].append(row)
    res["taken_on_trust"] = on_trust
    res["unmet"] = unmet
    handed = [(r["id"], r["handler"]) for r in feat.rows if r["kind"] == "handled"]
    res["trust"] = {
        "assumptions": [a["id"] for a in feat.assumptions],
        "opaque": [a["id"] for a in feat.assumptions if a["opaque"]],
        "delegated": [d["id"] for d in feat.delegated], "outside": [d["id"] for d in feat.outside],
        "handed": [{"row": i, "feature": h} for i, h in handed],
        "given": [{"statement": i["id"], "given": i["given"]} for i in feat.invariants if i["given"]]}
    res["approved"] = feat.approval.startswith("approved")
    res["unapproved"] = None
    if not res["approved"]:
        res["unapproved"] = add(res, diag("unapproved", {"file": fpath, "role": "feature", "line": None}))
    return finish(res, 1 if (unmet or not res["approved"]) else 0)


def print_audit(res):
    if "feature" not in res:
        return
    print(f"감사 보고: {res['feature']}   진술 해시 {res['spec_hash']}   {res['approval']}")
    for key in ("stale", "void"):
        if res[key]:
            print(f"  {res[key]['label']}  {res[key]['message']}")
    print(f"\n  {'문장':<8}{'요구':<18}{'상태':<4}달성한 증거")
    for r in res["rows"]:
        shown = "; ".join(r["evidence"]) or ("증거 없음" if r["status"] == "trusted" else "없음")
        state = {"met": "충족", "trusted": "신뢰", "unmet": "미달"}[r["status"]]
        print(f"  {r['statement']:<10}{', '.join(r['requires']) or '-':<20}{state}  [{shown}]")
    empty = [r["diagnostic"] for r in res["rows"]
             if r["diagnostic"] and r["diagnostic"]["code"] in ("requires-empty", "assumed-not-allowed")]
    if empty:
        print()
    for d in empty:
        print(f"  {d['label']}  {d['message']}")
    tr = res["trust"]
    print("\n신뢰 목록")
    print(f"  가정 {len(tr['assumptions'])}개: {', '.join(tr['assumptions'])}"
          + (f"   (그중 기계가 확인할 수 없는 것: {', '.join(tr['opaque'])})" if tr["opaque"] else ""))
    print(f"  위임 {len(tr['delegated'])}개: {', '.join(tr['delegated'])}")
    print(f"  관할 밖 {len(tr['outside'])}개: {', '.join(tr['outside'])}")
    print(f"  다른 기능에 넘긴 칸 {len(tr['handed'])}개: "
          + ", ".join(f"#{h['row']} → {h['feature']}" for h in tr["handed"]))
    print(f"  이 기능 밖의 문장에 기댄 것 {len(tr['given'])}개 (확인하지 않음): "
          + ", ".join(f"{g['statement']} given {g['given']}" for g in tr["given"]))
    if res["unapproved"]:
        print(f"\n  {res['unapproved']['label']}  {res['unapproved']['message']}")
    if res["exit"]:
        print(f"\n결과: 실패. 요구 증거 미달 {res['unmet']}건.")
    elif res["taken_on_trust"]:
        t, n = res["taken_on_trust"], len(res["rows"])
        print(f"\n결과: 통과. 문장 {n}개 가운데 {n - len(t)}개가 요구한 증거를 갖췄고, "
              f"{len(t)}개({', '.join(t)})는 증거 없이 신뢰합니다.")
    else:
        print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")
