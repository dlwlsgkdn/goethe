# -*- coding: utf-8 -*-
"""로그 감시(명령 monitor).

운영 사건 로그(JSON 줄)를 진술의 모델에 차례로 넣어 빠진 출력, 진술에 없는 출력, 깨진 가정, 넘긴 기한을 찾는다.
로그의 꼴은 둘이다. 기록 형식 2판의 줄은 {"v": 2, "seq", "t", "dir", "event", "args": {…}} 이고(제안 문서 5절, 결정 125,
136. C-37 마), 받은 사건과 내보낸 사건의 값을 args 에 이름으로 싣는다. 옛 꼴의 줄은 t, dir, event 와 대상의 소문자 이름을
키로 가진다. 한 로그는 한 꼴로 쓰고, 사건의 값을 읽거나 싣는 기능은 2판으로만 대조한다. 옛 꼴은 1단계 안에서는 그대로
읽는다(옛 꼴을 오류로 올리는 것은 사).
증거(monitored)는 로그가 실제로 시험한 문장에만 기록한다.
범위의 bound 를 넘은 로그도 끊지 않고 끝까지 대조하고, 상태가 bound 를 넘은 받은 사건의 수를 출력과 audit 에 적는다
(결정 188. 탐색과 test 의 무작위 실행은 그 자리에서 끊는다, 결정 138, 163).
위반을 본 실행은 증거를 기록하지 않지만, 감사가 그 로그를 다시 대조하도록 실행의 기록(monitored_logs)은 남긴다.
위반이 나온 로그가 하나라도 있으면 감사는 실패한다(evidence.py, 발견 4).
"""
import json
import os
from collections import Counter

from .errors import GoetheError
from .fmt import fmt_em, fmt_ems, fmt_ev
from .ir import NV, NumType, step_of
from .ledger import hashes, ledger_path, ledger_record
from .lint import load
from .model import Model, View, ev, item_entities, safe_step
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import UNIT_KO, need_file, rel

V2_KEYS = ("v", "seq", "t", "dir", "event", "args")     # 기록 형식 2판의 줄이 가지는 키(제안 문서 5절)


def shown_deadline(w):
    """사람용 메시지의 기한: 진술에 쓴 수와 단위를 한국어로(2 days → 2일, 35 seconds → 35초). 결정 88의 5."""
    return f"{w['amount']}{UNIT_KO[w['unit']]}"


def read_record(line, no, lpath, key="order", valued=False):
    """로그의 한 줄 → (줄, 꼴). 꼴은 "v2"(기록 형식 2판, read_v2)나 "v1"(옛 꼴)이다. 꼴이 맞지 않으면 그 줄 번호를 단
    log-syntax 오류다.

    옛 꼴의 인스턴스의 열쇠(key)는 생애 주기 대상의 소문자 이름(document 등)이고, 예전 꼴의 "order" 도 받는다. 읽은
    인스턴스는 늘 rec["order"] 에 둔다. "v" 키가 있는 줄은 2판으로 읽되, 사건의 값을 읽거나 싣지 않는 기능(valued 가
    거짓, 고치기 전의 검사기가 받던 기능)에서 옛 꼴의 키(t, dir, event 와 인스턴스의 열쇠)를 모두 갖춘 줄은 "v" 가 있어도
    예전처럼 옛 꼴로 읽는다. 옛 꼴은 다른 키를 보지 않았으므로(대상이 V 이면 열쇠가 "v" 이고, 목록 항목의 필드나 덧붙인
    키일 수도 있다) 고치기 전의 검사기가 받던 줄의 판정은 바뀌지 않는다. 값을 다루는 기능은 2판의 줄만 받으므로 대상의
    이름이 무엇이든 "v" 가 있는 줄을 2판으로 읽는다(독립 검토. 가장 좁은 꼴, PR의 남은 질문)."""
    at = {"file": lpath, "role": "log", "line": no}
    try:
        rec = json.loads(line)
    except ValueError:
        rec = None
    if not isinstance(rec, dict):
        raise bad_line(no, at, "not-json")
    old = not valued and all(k in rec for k in ("t", "dir", "event")) and (key in rec or "order" in rec)
    if "v" in rec and not old:
        return read_v2(rec, no, at), "v2"
    if key in rec:
        rec["order"] = rec[key]
    for k in ("t", "dir", "event", "order"):
        if k not in rec:
            raise bad_line(no, at, "missing", key=key if k == "order" else k)
    return rec, "v1"


def bad_line(no, at, why, **kw):
    """로그 no 번째 줄의 log-syntax 오류. why 는 그 까닭(레지스트리의 조각)이다."""
    return GoetheError("log-syntax", at, no=no, reason=part("log-syntax", why, **kw), why=why)


def integer(x):
    return isinstance(x, int) and not isinstance(x, bool)


def shown(x):
    """글에 적는 로그의 값: 글은 그대로, 그 밖은 JSON 으로. 꼴이 맞는 값(범위가 열지 않는 값, 어휘에 없는 사건의 인자)에 쓴다."""
    return x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)


def raw(x):
    """꼴이 틀린 값을 오류의 글에 적는 꼴: 로그에 쓴 그대로의 JSON. 글은 따옴표를 붙여 수와 가른다("2" 와 2, 독립 검토)."""
    return json.dumps(x, ensure_ascii=False)


def read_v2(rec, no, at):
    """기록 형식 2판의 한 줄(제안 문서 5절). 여기서는 진술과 상관없는 꼴만 본다. seq 와 t 의 차례, 진술의 사건에 비춘
    args 는 run_monitor 가 본다. 수는 가장 작은 단위로 센 정수이고 t 는 초를 센 정수다(결정 125, 136)."""
    if not integer(rec["v"]) or rec["v"] != 2:
        raise bad_line(no, at, "v", value=raw(rec["v"]))
    for k in V2_KEYS:
        if k not in rec:
            raise bad_line(no, at, "missing", key=k)
    extra = [k for k in rec if k not in V2_KEYS]
    if extra:
        raise bad_line(no, at, "extra", keys=", ".join(extra))
    if not integer(rec["seq"]) or rec["seq"] < 0:
        raise bad_line(no, at, "seq")
    if not integer(rec["t"]) or rec["t"] < 0:
        raise bad_line(no, at, "t-int")
    if not isinstance(rec["dir"], str) or rec["dir"] not in ("in", "out"):
        raise bad_line(no, at, "dir")
    if not isinstance(rec["event"], str):
        raise bad_line(no, at, "event")
    if not isinstance(rec["args"], dict):
        raise bad_line(no, at, "args")
    return rec


class Reader:
    """기록 형식 2판의 args 를 진술의 사건에 비춰 읽는다. 꼴이 어긋나면 log-syntax, 범위에 없는 인스턴스는 unknown-order 다.
    정해지지 않은 곳은 가장 좁게 받는다: 받는 사건은 대상 하나만 엔티티 인자로 가지고, 내보내는 사건의 엔티티 인자는 대상과
    범위의 인스턴스만이다(목록의 항목은 아직 읽지 않음). PR의 남은 질문에 권고와 함께 적었다."""

    def __init__(self, model, lpath):
        self.m, self.v, self.lpath = model, model.vocab, lpath
        self.items = item_entities(self.v)      # 범위에 이름이 없어 2판의 args 로 아직 가리키지 못한다

    def at(self, no):
        return {"file": self.lpath, "role": "log", "line": no}

    def numeric(self, ty):
        return isinstance(self.v.types.get(ty), NumType)

    def keys(self, no, evn, args, want):
        if set(args) != set(want):
            raise bad_line(no, self.at(no), "args-keys", event=evn, keys=", ".join(want) or "없음",
                           got=", ".join(args) or "없음")

    def name(self, no, evn, p, x):
        if not isinstance(x, str):
            raise bad_line(no, self.at(no), "entity", event=evn, name=p, value=raw(x))
        return x

    def kind(self, no, evn, decl, x):
        """값 x 가 그 타입의 꼴인가: 수 타입은 정수(예·아니오 값과 실수는 아님), 그 밖(열거, 예·아니오)은 값의 이름(글)(결정 193)."""
        if self.numeric(decl["type"]):
            ok, want = integer(x), "kind-int"
        else:
            ok, want = isinstance(x, str), "kind-name"
        if not ok:
            raise bad_line(no, self.at(no), "value-kind", event=evn, name=decl["name"],
                           kind=part("log-syntax", want), value=raw(x))
        return x

    def received(self, rec, no, world):
        """받은 사건 → (사건, 인스턴스, ((이름, 값), …)). 값은 범위의 values 줄이나 선언된 전체가 여는 값이어야 한다
        (탐색과 test 가 넣어 보는 값과 같음, 결정 108, 150). 어휘에 선언하지 않은 받는 사건은 undeclared 다(새 꼴에서는
        받는 사건을 모두 어휘에 선언한다, 결정 190)."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            raise bad_line(no, self.at(no), "undeclared", event=evn)
        params = d["params"]
        if len(params) != 1 or self.v.names.lookups.get(params[0]) != self.v.subject:
            raise bad_line(no, self.at(no), "in-params", event=evn, subject=self.v.subject)
        self.keys(no, evn, args, params + [x["name"] for x in d["values"]])
        o = self.name(no, evn, params[0], args[params[0]])
        if o not in self.m.order_ids:
            raise GoetheError("unknown-order", self.at(no), world=world.name, order=o,
                              where=part("unknown-order", "log-line", no=no))
        vals = []
        for x in d["values"]:
            val = self.kind(no, evn, x, args[x["name"]])
            dom = self.m.domain(x["type"])
            if not any(type(val) is type(y) and val == y for y in dom):
                raise bad_line(no, self.at(no), "value", event=evn, name=x["name"], value=shown(val),
                               allowed=", ".join(str(y) for y in dom) or "없음")
            vals.append((x["name"], val))
        return evn, o, tuple(vals)

    def sent(self, rec, no):
        """내보낸 사건 → 모델이 내보내는 사건의 꼴로 본 후보들. 앞의 것이 먼저이고 글에도 그것을 적는다.

        어휘에 선언된 사건은 (사건, 인스턴스, 다른 엔티티의 이름…, NV(이름, 값)…)이고, 다른 인자나 값이 있으면
        (사건, 인스턴스)도 후보다. 진술이 대상만 정해 내보내는 사건(여섯 열의 행, 결정 113)은 모델이 (사건, 인스턴스)만
        내보내기 때문이다. 어휘에 없는 사건은 진술의 7열 행이나 if broken 의 경보가 (사건, 인스턴스)로 내보내므로, args 가
        대상의 소문자 이름 하나({"machine": "m1"})이면 그 꼴이고, 아니면 어떤 기대와도 맞지 않는 꼴(옛 꼴처럼 '진술에 없는
        출력')이다(독립 검토. 가장 좁은 꼴, PR의 남은 질문)."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            key = self.m.subj_var
            if set(args) == {key} and isinstance(args[key], str):
                return [(evn, args[key])]
            return [(evn,) + tuple(f"{k}: {shown(x)}" for k, x in args.items())]
        params = d["params"]
        ents = [self.v.names.lookups.get(p) for p in params]
        if not params or ents[0] != self.v.subject or any(e in self.items for e in ents[1:]):
            raise bad_line(no, self.at(no), "out-params", event=evn, subject=self.v.subject)
        self.keys(no, evn, args, params + [x["name"] for x in d["values"]])
        names = [self.name(no, evn, p, args[p]) for p in params]
        vals = [NV(x["name"], self.kind(no, evn, x, args[x["name"]])) for x in d["values"]]
        full = (evn,) + tuple(names) + tuple(vals)
        return [full] if len(full) == 2 else [full, full[:2]]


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
            findings.append(diag("missing-output", log_at(last_in[2]), t=last_in[0], event=fmt_ev(last_in[1]),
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

    reader, values_needed = Reader(model, lpath), model.valued
    form, prev = None, None     # 로그의 꼴("v2" 나 "v1". 첫 줄이 정하고 섞어 쓰지 않음)과 앞 줄의 (seq, t)
    beyond = 0      # 받은 사건을 넣은 뒤의 상태가 범위의 bound 를 넘은 걸음의 수(결정 189). 끊지 않고 끝까지 대조하고 그 수를 적는다(결정 188)
    no = 0
    try:
        need_file("log", args.log)
        with open(args.log, encoding="utf-8") as fh:
            for no, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                rec, now = read_record(line, no, lpath, model.subj_var, model.valued)
                if form is None:
                    form = now
                elif now != form:
                    raise bad_line(no, log_at(no), "mixed")
                if now == "v2":
                    if vocab.grammar != 2:      # 2판의 줄은 grammar: 2 의 기능에만 쓴다(결정 192)
                        raise bad_line(no, log_at(no), "grammar")
                    # 첫 seq 는 0 이상의 아무 수이고, 그 뒤는 꼭 1씩 늘며 t 는 줄지 않는다(결정 191)
                    if prev is not None and rec["seq"] != prev[0] + 1:
                        raise bad_line(no, log_at(no), "seq-order", prev=prev[0], got=rec["seq"])
                    if prev is not None and rec["t"] < prev[1]:
                        raise bad_line(no, log_at(no), "t-order", prev=prev[1])
                    prev = (rec["seq"], rec["t"])
                elif values_needed:
                    raise bad_line(no, log_at(no), "need-v2", feature=feat.name)
                t = rec["t"]
                if deadlines:
                    need_time(t, no, lpath)
                check_deadlines(t, no)
                if rec["dir"] == "in":
                    if now == "v2":
                        evn, o, vals = reader.received(rec, no, world)
                    else:
                        evn, o, vals = rec["event"], rec["order"], ()
                        if o not in model.order_ids:   # 송신 사건의 없는 주문은 '진술에 없는 출력'이다
                            raise GoetheError("unknown-order", log_at(no), world=world.name, order=o,
                                              where=part("unknown-order", "log-line", no=no))
                    flush()
                    n_in += 1
                    if evn not in feat.received:
                        warn(res, [diag("log-unknown-event", log_at(no), no=no, event=evn)])
                    step = step_of(evn, o, vals)    # 글에는 로그가 실은 값을 모두 적는다
                    last_in = (t, step, no)
                    for c in model.constraints_for.get(evn, ()):   # 그 사건에 걸린 가정과 타이머 모두
                        exercised.add(c["id"])
                        if not model.constraint_ok(st, c, o):
                            findings.append(diag("assumption-broken", log_at(no, c["id"], "assumes"), t=t,
                                                 event=fmt_ev(step), id=c["id"]))
                    r = safe_step(model, st, evn, o, model.own(evn, vals))   # 모델에는 표가 읽는 값만 넣는다
                    if model.beyond(st if r.kind == "handled" else r.st):
                        beyond += 1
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
                    if now == "v2":     # 기대에 든 후보가 있으면 그것, 없으면 앞의 것('진술에 없는 출력'의 글)
                        cands = reader.sent(rec, no)
                        tup = next((c for c in cands if expected[c] > 0), cands[0])
                    else:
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
    if beyond:      # bound 를 넘지 않은 로그의 결과는 예전과 같다(결정 188. 키의 꼴은 PR의 남은 질문)
        res["beyond_bound"] = beyond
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


def beyond_line(n):
    """bound 를 넘은 걸음을 끊지 않고 대조했다는 글(결정 188). monitor 와 audit 이 같은 글을 쓴다."""
    return f"bound 를 넘은 걸음 {n}개를 진술과 대조함"


def print_monitor(res):
    if "log" not in res:
        return
    print(f"로그 {res['log']}: 수신 사건 {res['received']}개, 송신 사건 {res['sent']}개를 "
          f"기능 {res['feature']} 와(과) 대조\n")
    if res.get("beyond_bound"):     # 결정 188
        print(f"  {beyond_line(res['beyond_bound'])}")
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
