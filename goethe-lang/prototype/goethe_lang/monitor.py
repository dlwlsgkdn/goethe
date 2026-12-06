# -*- coding: utf-8 -*-
"""로그 감시(명령 monitor).

운영 사건 로그(JSON 줄)를 진술의 모델에 차례로 넣어 빠진 출력, 진술에 없는 출력, 깨진 가정, 넘긴 기한을 찾는다.
증거(monitored)는 로그가 실제로 시험한 문장에만 기록한다.
위반을 본 실행은 증거를 기록하지 않지만, 감사가 그 로그를 다시 대조하도록 실행의 기록(monitored_logs)은 남긴다.
위반이 나온 로그가 하나라도 있으면 감사는 실패한다(evidence.py, 발견 4).
"""
import json
import os
from collections import Counter

from .errors import GoetheError
from .fmt import fmt_em, fmt_ems, fmt_ev
from .ledger import hashes, ledger_path, ledger_record
from .lint import load
from .model import Model, View, ev, safe_step
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import UNIT_KO, need_file, rel
from .table import refuse_values


def shown_deadline(w):
    """사람용 메시지의 기한: 진술에 쓴 수와 단위를 한국어로(2 days → 2일, 35 seconds → 35초). 결정 88의 5."""
    return f"{w['amount']}{UNIT_KO[w['unit']]}"


def read_record(line, no, lpath, key="order"):
    """로그의 한 줄. 꼴이 맞지 않으면 그 줄 번호를 단 log-syntax 오류다.

    인스턴스의 열쇠(key)는 생애 주기 대상의 소문자 이름(document 등)이고, 예전 꼴의 "order" 도 받는다.
    읽은 인스턴스는 늘 rec["order"] 에 둔다.
    """
    at = {"file": lpath, "role": "log", "line": no}
    try:
        rec = json.loads(line)
    except ValueError:
        rec = None
    if not isinstance(rec, dict):
        raise GoetheError("log-syntax", at, no=no, reason=part("log-syntax", "not-json"), why="not-json")
    if key in rec:
        rec["order"] = rec[key]
    for k in ("t", "dir", "event", "order"):
        if k not in rec:
            k = key if k == "order" else k
            raise GoetheError("log-syntax", at, no=no, reason=part("log-syntax", "missing", key=k), why="missing")
    return rec


def need_time(t, no, lpath):
    """기한을 셀 때만 t 가 수여야 한다. 기한이 없는 로그는 예전처럼 t 를 보지 않는다."""
    if isinstance(t, bool) or not isinstance(t, (int, float)) or t != t:
        raise GoetheError("log-syntax", {"file": lpath, "role": "log", "line": no}, no=no,
                          reason=part("log-syntax", "t"), why="t")


def run_monitor(args):
    res = new("monitor")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        refusal = refuse_values(feat, "monitor")     # 받는 사건의 값을 싣는 로그는 아직 없다(C-37 라)
        if refusal is not None:
            raise refusal
    except GoetheError as e:
        return failed(res, e)
    model = Model(vocab, feat, world)
    st, expected, last_in, findings = model.initial(), Counter(), None, []
    deadlines, t = [], 0
    n_in = n_out = 0
    exercised = set()   # 이 로그가 실제로 시험한 문장. 증거는 여기에 든 문장에만 기록한다.
    fpath, lpath = rel(feat.path), rel(args.log)
    stmt_line = {s["id"]: s.get("line") for s in feat.assumptions + feat.within}

    def log_at(no, sid=None, section=None):
        # 발견은 로그의 줄에서 났고, 그것이 가리키는 문장은 statement 에 적는다.
        return {"file": lpath, "role": "log", "line": no, "section": section, "statement": sid}

    def flush():
        missing = +expected
        if missing:
            findings.append(diag("missing-output", log_at(last_in[3]), t=last_in[0], event=fmt_ev(last_in[1:3]),
                                 missing=fmt_ems(list(missing.elements()))))
        expected.clear()

    def check_deadlines(now, no, final=False):
        for d in list(deadlines):
            if now > d["due"] or (final and now >= d["due"]):
                env = {d["w"]["var"]: model.ref(d["o"])}
                try:
                    held = ev(d["w"]["expr"], env, View(model, st))
                except GoetheError as err:      # check 와 같이 그 기한 문장의 자리를 붙인다(발견 13)
                    raise model.place(err, model.where.get(id(d["w"]["expr"])))
                if not held:
                    findings.append(diag("deadline-missed", log_at(no, d["w"]["id"], "within"),
                                         id=d["w"]["id"], order=d["o"], start=d["start"], event=d["w"]["event"],
                                         seconds=d["w"]["seconds"], deadline=shown_deadline(d["w"]),
                                         due=d["due"], state=model.ostate(st, d["o"])))
                exercised.add(d["w"]["id"])
                deadlines.remove(d)

    def extra(rec):
        # per line 사건의 항목 값. 예전 꼴은 "sku" 와 "qty" 이고, 새 꼴은 항목 엔티티의 필드 이름이다.
        if "sku" in rec and "qty" in rec:
            return [rec["sku"], rec["qty"]]
        if rec["event"] not in model.per_line:
            return []
        return [rec[f] for f in model.item_fields if f in rec]

    no = 0
    try:
        need_file("log", args.log)
        with open(args.log, encoding="utf-8") as fh:
            for no, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                rec = read_record(line, no, lpath, model.subj_var)
                t = rec["t"]
                if deadlines:
                    need_time(t, no, lpath)
                check_deadlines(t, no)
                if rec["dir"] == "in":
                    if rec["order"] not in model.order_ids:   # 송신 사건의 없는 주문은 '진술에 없는 출력'이다
                        raise GoetheError("unknown-order", log_at(no), world=world.name, order=rec["order"],
                                          where=part("unknown-order", "log-line", no=no))
                    flush()
                    n_in += 1
                    evn, o = rec["event"], rec["order"]
                    if evn not in feat.received:
                        warn(res, [diag("log-unknown-event", log_at(no), no=no, event=evn)])
                    last_in = (t, evn, o, no)
                    for c in model.constraints_for.get(evn, ()):   # 그 사건에 걸린 가정과 타이머 모두
                        exercised.add(c["id"])
                        if not model.constraint_ok(st, c, o):
                            findings.append(diag("assumption-broken", log_at(no, c["id"], "assumes"), t=t,
                                                 event=fmt_ev((evn, o)), id=c["id"]))
                    r = safe_step(model, st, evn, o)
                    if r.kind == "handled":
                        continue
                    st = r.st
                    expected.update(r.em)
                    for em in r.em:
                        for w in feat.within:
                            if em[0] == w["event"]:
                                need_time(t, no, lpath)
                                deadlines.append({"w": w, "o": em[1], "start": t, "due": t + w["seconds"]})
                else:
                    n_out += 1
                    tup = tuple([rec["event"], rec["order"]] + extra(rec))
                    if expected[tup] > 0:
                        expected[tup] -= 1
                    else:
                        findings.append(diag("unexpected-output", log_at(no), t=t, event=fmt_em(tup)))
        flush()
        if deadlines:
            need_time(t, no, lpath)
        check_deadlines(t, no, final=True)
    except GoetheError as e:
        return failed(res, e)
    res.update(feature=feat.name, log=os.path.basename(args.log), received=n_in, sent=n_out,
               findings=[add(res, f_) for f_ in findings], undecided=None, no_evidence=None,
               unexercised=[], evidence=None)
    if deadlines:
        res["undecided"] = add(res, diag("deadline-undecided", {"file": lpath, "role": "log"}, n=len(deadlines)))
    if findings:
        try:        # 증거는 없고 실행의 기록만 남긴다. 감사가 이 로그를 다시 대조해 위반을 짚는다
            ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored", None, [],
                          meta={"monitored_logs": _log_run(args)})
        except GoetheError as e:
            return failed(res, e)
        return finish(res, 1)
    ids = [a["id"] for a in feat.assumptions if a["constraint"]] + [w["id"] for w in feat.within]
    seen = [i for i in ids if i in exercised]
    unseen = [i for i in ids if i not in exercised]
    res["exercised"] = seen
    if not seen:
        res["no_evidence"] = add(res, diag("log-no-evidence", {"file": lpath, "role": "log"}))
        return finish(res, 0)
    for i in unseen:
        sec = "within" if i in {w["id"] for w in feat.within} else "assumes"
        res["unexercised"].append(add(res, diag("statement-unexercised", {"file": fpath, "role": "feature",
                                                                          "section": sec, "statement": i,
                                                                          "line": stmt_line.get(i)}, id=i)))
    res["evidence"] = {"kind": "monitored", "detail": f"monitored, {os.path.basename(args.log)}",
                       "statements": seen}
    try:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored",
                      res["evidence"]["detail"], seen, meta={"monitored_logs": _log_run(args)})
    except GoetheError as e:
        return failed(res, e)
    return finish(res, 0)


def _log_run(args):
    """감사가 다시 대조할 로그의 기록. 장부 폴더에서 본 경로로 묶는다(이름이 같은 로그가 여럿일 수 있다)."""
    try:
        log_rel = os.path.relpath(os.path.abspath(args.log), os.path.dirname(ledger_path(args.feature)))
    except ValueError:      # 다른 드라이브(Windows)
        log_rel = os.path.abspath(args.log)
    return {log_rel: {"path": log_rel}}


def print_monitor(res):
    if "log" not in res:
        return
    print(f"로그 {res['log']}: 수신 사건 {res['received']}개, 송신 사건 {res['sent']}개를 "
          f"기능 {res['feature']} 와(과) 대조\n")
    for d in res["findings"]:
        print(f"  {d['label']}  {d['message']}")
    if res["undecided"]:
        print(f"  {res['undecided']['label']}  {res['undecided']['message']}")
    if res["findings"]:
        print("\n결과: 위반이 관측되었습니다.")
        return
    if res["no_evidence"]:
        print(f"  {res['no_evidence']['message']}")
        print("\n결과: 위반은 없지만 증거도 없습니다. 장부에 기록하지 않았습니다.")
        return
    print("  위반 없음. 동작이 진술과 일치하고, 가정과 기한이 지켜졌습니다.")
    for d in res["unexercised"]:
        print(f"  {d['label']}  {d['message']}")
    if res["errors"]:
        return
    seen = res["evidence"]["statements"]
    if res["unexercised"]:
        print(f"\n결과: 통과. 'monitored' 증거를 {', '.join(seen)} 에만 기록했습니다.")
    else:
        print("\n결과: 통과. 'monitored' 증거를 장부에 기록했습니다.")
