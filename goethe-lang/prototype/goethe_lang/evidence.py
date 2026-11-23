# -*- coding: utf-8 -*-
"""감사(명령 audit): 문장별 요구 증거와 달성 증거, 승인, 신뢰 목록.

장부(ledger.py)의 증거를 문장별 요구(requires)와 견준다. 진술, 어휘, 범위가 바뀌었으면 장부는 모두 무효다.
감사는 장부의 기계 증거를 믿지 않는다. 장부에 적힌 실행(상태 상한, 구현과 실행 인자, 로그)으로
check, test, monitor 를 장부에 쓰지 않은 채 다시 돌려, 다시 만들어진 증거만 증거로 친다(C-20, 발견 4).
check 와 monitor 는 이 프로세스에서 다시 돌리지만, 구현(남이 쓴 코드)을 실행하는 test 는 별도 프로세스와
임시 폴더에서 시간 제한을 두고 돌려(작업 문서 §2의 9) 구현이 감사의 판정을 건드리지 못하게 한다.
그래서 이 모듈은 check, monitor 를 부르며 패키지의 모듈 가운데 맨 아래(cli 바로 위)에 있다.
기록된 monitor 실행은 증거를 준 것이든 위반을 본 것이든 모두 다시 대조한다. 위반이 나온 로그가 하나라도 있으면
그 위반이 짚은 문장의 monitored 는 다른 로그가 있어도 무효이고 감사는 실패한다(가장 나쁜 결과가 이긴다).
무작위 실행을 하지 않은(walks 나 length 가 0 인) test 의 기록은 tested 로 치지 않는다(발견 4, 0.2.0 전 수리).
requires 가 없는 문장은 미달이다. assumed 는 증거가 아니므로 충족이 아니라 신뢰(증거 없음)로 보이고,
opaque 가정 말고는 요구할 수 없다(guide-ai.md 4절). 다른 문장의 assumed 는 미달이다(C-20, 발견 4).
승인 줄이 승인이면 기능 옆의 승인 기록(<기능>.approval)의 해시와 견준다. 다르면 실패이고,
기록이 없으면 P-10 까지는 주의만 찍는다(C-20, 발견 2).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from .check import run_check
from .errors import GoetheError
from .ledger import (NO_LEDGER, approval_hash, approval_load, approval_path, approval_world, dry_run, file_hash,
                     hashes, ledger_load, ledger_path)
from .lint import load
from .monitor import run_monitor
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import rel


# ───────────────────────── 장부의 증거를 다시 만들기 ─────────────────────────

GOETHE_PY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "goethe.py")
RERUN_TIMEOUT = 600   # 초. 다시 돌리는 test 하나의 시간 제한


def _ok(res):
    return isinstance(res, dict) and res.get("exit") == 0 and isinstance(res.get("evidence"), dict)


def _quietly(run, ns):
    """명령 하나를 장부에 쓰지 않고 이 프로세스에서 돌린다. 어떤 예외든 실패(None)로 본다."""
    try:
        with dry_run():
            return run(ns)
    except Exception:   # noqa: BLE001 — 다시 돌리기의 실패는 증거가 없다는 뜻일 뿐, 감사를 멈추지 않는다
        return None


def _test_apart(args, impl, run):
    """test 를 별도 프로세스로 다시 돌려 그 JSON 결과를 데이터로만 읽는다. 구현은 이 프로세스에 들어오지 않는다.
    구현이 그 프로세스를 끝내거나 출력을 망치면 실패(None)다."""
    argv = [sys.executable, "-E", "-s", "-B", "-X", "utf8", GOETHE_PY, "test", os.path.abspath(args.feature),
            "--impl", impl, "--walks", str(run["walks"]), "--length", str(run["length"]),
            "--seed", str(run["seed"]), "--max-states", str(run["max_states"]), "--json"]
    if args.world:
        argv += ["--world", os.path.abspath(args.world)]
    work = tempfile.mkdtemp(prefix="goethe-audit-")
    try:
        p = subprocess.run(argv, cwd=work, env=dict(os.environ, **{NO_LEDGER: "1"}),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=RERUN_TIMEOUT)
        res = json.loads(p.stdout.decode("utf-8"))
    except Exception:   # noqa: BLE001 — 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)을 포함해, 다시 돌리지 못하면 증거가 없다
        return None
    finally:
        shutil.rmtree(work, True)
    return res if isinstance(res, dict) and res.get("exit") == p.returncode else None


def rerun(args, entry, items):
    """장부에 적힌 실행으로 기계 증거를 다시 만든다.
    (다시 만든 증거 {문장: {종류: {글, …}}}, [(종류, 무효의 이유)], [(로그, 위반 진단들)]) 를 돌려준다."""
    claimed = {}
    for sid, got in items.items():
        for k, d in got.items():
            claimed.setdefault(k, {})[sid] = d
    base = os.path.dirname(ledger_path(args.feature))
    made, voids, violated = {}, [], []

    def confirm(kind, res, sids=None):
        ev = res["evidence"]
        for sid in ev.get("statements", []):
            if sids is None or sid in sids:
                made.setdefault(sid, {}).setdefault(kind, set()).add(ev.get("detail"))

    def unconfirmed(kind):
        return sorted(sid for sid, d in claimed.get(kind, {}).items()
                      if not isinstance(d, str) or d not in made.get(sid, {}).get(kind, ()))

    if "checked" in claimed:
        run = entry.get("checked_run")
        if not isinstance(run, dict) or not isinstance(run.get("max_states"), int):
            voids.append(("checked", part("checked-void", "no-run")))
        else:
            r = _quietly(run_check, argparse.Namespace(cmd="check", feature=args.feature, world=args.world,
                                                       max_states=run["max_states"], json=True))
            if _ok(r):
                confirm("checked", r)
            else:
                voids.append(("checked", part("checked-void", "failed")))
    if "tested" in claimed:
        run = entry.get("tested_impl", {})
        keys = ("walks", "length", "seed", "max_states")
        if not isinstance(run.get("path"), str) or not all(isinstance(run.get(k), int) for k in keys):
            voids.append(("tested", part("tested-void", "no-run")))
        elif run["walks"] < 1 or run["length"] < 1:
            # 걷지 않은 test 는 도달한 상태마다 사건 하나씩만 견준다. 긴 실행에서만 드러나는 차이를 보지 못한다
            voids.append(("tested", part("tested-void", "no-walks", walks=run["walks"], length=run["length"])))
        else:
            r = _test_apart(args, os.path.join(base, run["path"]), run)
            if _ok(r):
                confirm("tested", r)
            else:
                voids.append(("tested", part("tested-void", "failed", path=run["path"])))
    # 로그의 기록은 장부 폴더에서 본 경로로 묶인다. 증거의 글은 'monitored, <로그 파일 이름>' 이다.
    # 위반을 본 monitor 도 실행을 기록하므로(monitor.py), 증거를 준 로그가 없어도 기록된 로그는 모두 다시 대조한다.
    logs = entry.get("monitored_logs") if isinstance(entry.get("monitored_logs"), dict) else {}
    paths = sorted({r["path"] for r in logs.values() if isinstance(r, dict) and isinstance(r.get("path"), str)})
    if "monitored" in claimed or paths:
        names = sorted({d.split(", ", 1)[-1] for d in claimed.get("monitored", {}).values() if isinstance(d, str)})
        trouble = {}
        for p in paths:
            name = os.path.basename(p)
            full = os.path.join(base, p)
            if not os.path.exists(full):
                if name in names:
                    trouble.setdefault(name, part("monitored-void", "missing", path=p))
                continue
            r = _quietly(run_monitor, argparse.Namespace(cmd="monitor", feature=args.feature, world=args.world,
                                                         log=full, json=True))
            if _ok(r):
                confirm("monitored", r)
                continue
            if isinstance(r, dict) and r.get("exit") == 1 and r.get("findings"):
                violated.append((p, r["findings"]))
            if name in names:
                trouble.setdefault(name, part("monitored-void", "failed", log=p))
        left = unconfirmed("monitored") if "monitored" in claimed else []
        if left:
            name = next((d.split(", ", 1)[-1] for sid, d in sorted(claimed["monitored"].items())
                         if sid in left and isinstance(d, str)), None)
            if name is not None and name in trouble:
                voids.append(("monitored", trouble[name]))
            elif name is not None and not any(os.path.basename(p) == name for p in paths):
                voids.append(("monitored", part("monitored-void", "no-run", log=name)))
    for kind in sorted(claimed):
        if kind not in ("checked", "tested", "monitored") or any(k == kind for k, _ in voids):
            continue
        differ = unconfirmed(kind)
        if differ:
            voids.append((kind, _differs(kind, ", ".join(differ))))
    return made, voids, violated


def _differs(kind, statements):
    if kind == "checked":
        return part("checked-void", "differs", statements=statements)
    if kind == "tested":
        return part("tested-void", "differs", statements=statements)
    return part("monitored-void", "differs", statements=statements)


def _void(kind, at, why):
    if kind == "checked":
        return diag("checked-void", at, reason=why)
    if kind == "tested":
        return diag("tested-void", at, reason=why)
    return diag("monitored-void", at, reason=why)


# ───────────────────────── 명령: audit ─────────────────────────

def run_audit(args):
    res = new("audit")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
    except GoetheError as e:
        return failed(res, e)
    shash = hashes(feat, vocab, world)
    # 승인은 장부를 다시 만들기 전에 판정한다. 기록이 깨졌으면 감사는 여기서 오류로 멈춘다.
    ahash = approval_hash(feat, vocab, approval_world(args.feature, world.path))
    approved, record = feat.approval.startswith("approved"), None
    try:
        if approved:
            record = approval_load(args.feature)
        entry = ledger_load(args.feature).get(feat.name, {})
    except GoetheError as e:
        return failed(res, e)
    stale = bool(entry) and entry.get("spec_hash") != shash
    items = {} if stale else entry.get("items", {})
    lpath, fpath = rel(ledger_path(args.feature)), rel(feat.path)
    res.update(feature=feat.name, spec_hash=shash, approval=feat.approval, stale=None, void=None, voids=[],
               verified=[])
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
    # 남은 기계 증거는 장부를 믿지 않고 다시 만들어 본다. 다시 만들어진 것만 증거다.
    items = {sid: {k: d for k, d in got.items() if k in ("checked", "tested", "monitored")}
             for sid, got in items.items()}
    try:
        made, voids, violated = rerun(args, {} if stale else entry, items)
    except GoetheError as e:
        return failed(res, e)
    for kind, why in voids:
        res["voids"].append(add(res, _void(kind, {"file": lpath, "role": "ledger"}, why)))
    # 위반이 관측된 문장의 monitored 는 다른 로그가 다시 만들었어도 무효다. 위반은 문장이 없어도 감사를 실패시킨다
    for log, findings in violated:
        sids = []
        for f_ in findings:
            sid = (f_.get("location") or {}).get("statement")
            if sid and sid not in sids:
                sids.append(sid)
        for sid in sids:
            made.get(sid, {}).pop("monitored", None)
        which = sids + ([part("monitored-violated", "lifecycle")]
                        if any(not (f_.get("location") or {}).get("statement") for f_ in findings) else [])
        res["voids"].append(add(res, diag("monitored-violated", {"file": lpath, "role": "ledger"}, log=log,
                                          n=len(findings), which=", ".join(which), statements=sids,
                                          findings=[f_["message"] for f_ in findings])))
    res["verified"] = sorted({k for got in made.values() for k in got})
    items = {sid: {k: d for k, d in got.items() if isinstance(d, str) and d in made.get(sid, {}).get(k, ())}
             for sid, got in items.items()}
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
    res["approved"] = approved
    res["unapproved"] = res["unbound"] = res["approval_stale"] = None
    apath = rel(approval_path(args.feature))
    res["approval_record"] = {"path": apath, "exists": False, "hash": None, "current_hash": ahash, "bound": False}
    at = {"file": apath, "role": "approval"}
    if not approved:
        res["unapproved"] = add(res, diag("unapproved", {"file": fpath, "role": "feature", "line": None}))
    elif record is None:      # P-10 까지는 주의만 찍는다(소유자가 PR #20 에서 정함)
        res["unbound"] = add(res, diag("approval-unbound", at, path=apath, hash=ahash))
    else:
        res["approval_record"].update(exists=True, hash=record["hash"], bound=record["hash"] == ahash)
        if record["hash"] != ahash:
            res["approval_stale"] = add(res, diag("approval-stale", at, path=apath, recorded=record["hash"],
                                                  current=ahash))
    return finish(res, 1 if (unmet or violated or not res["approved"] or res["approval_stale"]) else 0)


def print_audit(res):
    if "feature" not in res:
        return
    print(f"감사 보고: {res['feature']}   진술 해시 {res['spec_hash']}   {res['approval']}")
    for d in [res["stale"], res["void"]] + res["voids"]:
        if d:
            print(f"  {d['label']}  {d['message']}")
            for m in d["params"].get("findings", []) if d["code"] == "monitored-violated" else []:
                print(f"        {m}")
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
    for key in ("unapproved", "unbound", "approval_stale"):
        if res[key]:
            print(f"\n  {res[key]['label']}  {res[key]['message']}")
    if res["exit"]:
        why = [f"요구 증거 미달 {res['unmet']}건."] if res["unmet"] else []
        seen = sum(1 for d in res["voids"] if d["code"] == "monitored-violated")
        why += [f"기록된 로그 {seen}개에서 위반이 관측되었습니다."] if seen else []
        why += ["승인되지 않은 진술입니다."] if res["unapproved"] else []
        why += ["승인 뒤에 진술이 바뀌었습니다."] if res["approval_stale"] else []
        print(f"\n결과: 실패. {' '.join(why)}")
    elif res["taken_on_trust"]:
        t, n = res["taken_on_trust"], len(res["rows"])
        print(f"\n결과: 통과. 문장 {n}개 가운데 {n - len(t)}개가 요구한 증거를 갖췄고, "
              f"{len(t)}개({', '.join(t)})는 증거 없이 신뢰합니다.")
    else:
        print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")
