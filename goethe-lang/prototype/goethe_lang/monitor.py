# -*- coding: utf-8 -*-
"""로그 감시(명령 monitor).

운영 사건 로그(JSON 줄)를 진술의 모델에 차례로 넣어 빠진 출력, 진술에 없는 출력, 깨진 가정, 넘긴 기한을 찾는다.
로그는 기록 형식 2판의 줄 {"v": 2, "seq", "t", "dir", "event", "args": {…}} 로 쓰고(제안 문서 5절, 결정 125, 136.
C-37 마), 받은 사건과 내보낸 사건의 인자와 값을 args 에 이름으로 싣는다. 목록의 항목 인자는 항목의 필드를 이름으로 가진
사전이다. t, dir, event 와 대상의 소문자 이름을 키로 가진 옛 꼴의 줄은 오류다(결정 140, 1단계의 사). 옛 꼴의 줄은 옛 꼴의
기능을 읽는 이전 도구(tools/migrate_stage1.py)만 읽는다.
증거(monitored)는 로그가 실제로 시험한 문장에만 기록한다.
범위의 bound 를 넘은 로그도 끊지 않고 끝까지 대조하고, 상태가 bound 를 넘은 받은 사건의 수를 출력과 audit 에 적는다
(결정 188. 탐색과 test 의 무작위 실행은 그 자리에서 끊는다, 결정 138, 163).
받은 사건에서 진술이 다음 상태를 정하지 못하면(값이 정해지지 않음, 조건이 정확히 하나만 성립하지 않음) 그 걸음을 지나가지
않고 그 줄의 log-syntax 오류로 멈춘다(undefined_step).
위반을 본 실행은 증거를 기록하지 않지만, 감사가 그 로그를 다시 대조하도록 실행의 기록(monitored_logs)은 남긴다.
위반이 나온 로그가 하나라도 있으면 감사는 실패한다(evidence.py, 발견 4).
"""
import json
import os
from collections import Counter

from .errors import GoetheError, WDViolation
from .fmt import fmt_em, fmt_ems, fmt_ev
from .ir import NV, NumType, step_of
from .ledger import hashes, ledger_path, ledger_record
from .lint import load
from .model import Model, View, ev, item_entities, safe_step
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .numeric import is_member, members_text
from .syntax import UNIT_KO, declared_whole, need_file, rel, utf8_file

V2_KEYS = ("v", "seq", "t", "dir", "event", "args")     # 기록 형식 2판의 줄이 가지는 키(제안 문서 5절)


def shown_deadline(w):
    """사람용 메시지의 기한: 진술에 쓴 수와 단위를 한국어로(2 days → 2일, 35 seconds → 35초). 결정 88의 5."""
    return f"{w['amount']}{UNIT_KO[w['unit']]}"


def read_record(line, no, lpath, key="order", valued=False, old_ok=True):
    """로그의 한 줄 → (줄, 꼴). 꼴은 "v2"(기록 형식 2판, read_v2)나 "v1"(옛 꼴)이다. 꼴이 맞지 않으면 그 줄 번호를 단
    log-syntax 오류다.

    1단계의 사부터 새 꼴(grammar: 2)의 기능의 로그는 2판의 줄만 받는다(old_ok 가 거짓). "v" 키가 있으면 2판이고, 없는 줄은
    옛 꼴의 줄이라 오류다(결정 140, 192). 옛 꼴의 줄을 읽는 것은 옛 꼴의 기능을 읽는 이전 도구뿐이다(old_ok 가 참). 그때
    옛 꼴의 인스턴스의 열쇠(key)는 생애 주기 대상의 소문자 이름(document 등)이고, 예전 꼴의 "order" 도 받는다. 읽은
    인스턴스는 늘 rec["order"] 에 둔다. 사건의 값을 읽거나 싣지 않는 옛 꼴의 기능(valued 가 거짓)에서 옛 꼴의 키를 모두
    갖춘 줄은 "v" 가 있어도 옛 꼴로 읽는다(고치기 전의 검사기가 받던 판정)."""
    at = {"file": lpath, "role": "log", "line": no}
    try:
        rec = json.loads(line)
    except ValueError:
        rec = None
    if not isinstance(rec, dict):
        raise bad_line(no, at, "not-json")
    if not old_ok:      # 새 꼴: "v" 키가 있으면 2판(PR #174의 남은 질문 (2)의 10의 권고, 1단계의 사)
        if "v" in rec:
            return read_v2(rec, no, at), "v2"
        raise bad_line(no, at, "old")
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
    받는 사건은 대상 하나만 엔티티 인자로 가진다(다른 엔티티 인자는 모델이 쓸 자리가 없다. 그런 선언을 check 가 거절할지는 1단계의 사의 PR의 남은 질문). 내보내는 사건의
    목록의 항목 인자는 항목의 필드를 이름으로 가진 사전이다(1단계의 사)."""

    def __init__(self, model, lpath):
        self.m, self.v, self.lpath = model, model.vocab, lpath
        self.items = item_entities(self.v)      # 목록의 항목 엔티티. 2판의 args 에는 필드의 사전으로 싣는다
        self.unopened = 0       # 그 타입의 값이지만 범위가 열지 않은 받은 값의 수(받아 대조한다, 1단계의 사)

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

    def whole(self, ty):
        """타입 ty 의 값의 글(오류에 적음)과 x 가 그 값인지 보는 함수. 이름 타입(Sku 따위)은 글이면 그 값이다."""
        t = self.v.types.get(ty)
        if isinstance(t, NumType):
            return members_text(t), lambda x: is_member(t, x)
        dom = declared_whole(ty, self.v)
        if dom is None:
            return None, lambda x: True
        return ", ".join(dom), lambda x: x in dom

    def in_type(self, no, evn, decl, x, sent=False):
        """값 x 가 그 타입의 값(한계, step, one of, 열거의 값, yes·no)인가. 아니면 log-syntax 의 value 다."""
        text, ok = self.whole(decl["type"])
        if not ok(x):
            raise bad_line(no, self.at(no), "value-sent" if sent else "value", event=evn, name=decl["name"],
                           value=shown(x), type=decl["type"], allowed=text or "없음")
        return x

    def item(self, no, evn, p, ent, x):
        """목록의 항목 인자 → 모델이 내보내는 꼴의 필드 값들(항목 엔티티의 필드 차례). 2판의 args 에는 항목의 필드를
        이름으로 가진 사전으로 싣는다(1단계의 사. 옛 꼴이 줄에 펼쳐 싣던 값과 같다)."""
        fields = self.v.entities[ent].fields
        names = [nm for nm, _ in fields]
        if not isinstance(x, dict) or set(x) != set(names):
            raise bad_line(no, self.at(no), "item", event=evn, name=p, keys=", ".join(names), value=raw(x))
        out = []
        for nm, sp in fields:
            if sp[0] == "num":
                if not integer(x[nm]):
                    raise bad_line(no, self.at(no), "value-kind", event=evn, name=f"{p}.{nm}",
                                   kind=part("log-syntax", "kind-int"), value=raw(x[nm]))
            elif not isinstance(x[nm], str):
                raise bad_line(no, self.at(no), "value-kind", event=evn, name=f"{p}.{nm}",
                               kind=part("log-syntax", "kind-name"), value=raw(x[nm]))
            out.append(x[nm])
        return out

    def received(self, rec, no, world):
        """받은 사건 → (사건, 인스턴스, ((이름, 값), …)). 값은 그 타입의 값이어야 한다. 범위의 values 줄이나 선언된 전체가
        열지 않은 값도 그 타입의 값이면 받아 대조하고 그 수를 센다(로그는 운영에서 일어난 일이라 탐색의 범위 밖이어도
        대조할 수 있다. 결정 188과 같은 까닭, 1단계의 사). 받는 사건은 모두 어휘에 선언되어 check 가 먼저 거른다(결정 190).
        undeclared 는 이 기능이 받지 않는 사건을 로그가 받은 경우다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            raise bad_line(no, self.at(no), "undeclared", event=evn)
        params = d["params"]
        # 1단계의 사(PR #180 남은 질문 21, 결정 222)부터는 check 가 같은 조건의 받는 사건을 읽을 때 막는다(event-value).
        # 그래서 새 꼴의 입력으로는 여기에 닿지 않는다. 지키는 줄로 둔다
        if len(params) != 1 or self.v.names.lookups.get(params[0]) != self.v.subject:
            raise bad_line(no, self.at(no), "in-params", event=evn, subject=self.v.subject)
        self.keys(no, evn, args, params + [x["name"] for x in d["values"]])
        o = self.name(no, evn, params[0], args[params[0]])
        if o not in self.m.order_ids:
            raise GoetheError("unknown-order", self.at(no), world=world.name, order=o,
                              where=part("unknown-order", "log-line", no=no))
        vals = []
        for x in d["values"]:
            val = self.in_type(no, evn, x, self.kind(no, evn, x, args[x["name"]]))
            dom = self.m.domain(x["type"])
            if not any(type(val) is type(y) and val == y for y in dom):
                self.unopened += 1
            vals.append((x["name"], val))
        return evn, o, tuple(vals)

    def sent(self, rec, no):
        """내보낸 사건 → 모델이 내보내는 사건의 꼴로 본 후보들. 앞의 것이 먼저이고 글에도 그것을 적는다.

        어휘에 선언된 사건은 (사건, 인스턴스, 다른 엔티티의 이름이나 항목의 필드 값…, NV(이름, 값)…)이고, 다른 인자나 값이
        있으면 (사건, 인스턴스)도 후보다. 진술이 대상만 정해 내보내는 사건(if broken 의 경보)은 모델이 (사건, 인스턴스)만
        내보내기 때문이다. 그 후보로 견줄 때는 check_rest 가 다른 인자와 값을 본다. 어휘에 없는 사건은 진술의 7칸 행이나
        if broken 의 경보가 (사건, 인스턴스)로 내보내므로, args 가 대상의 소문자 이름 하나({"machine": "m1"})이면 그 꼴이고,
        아니면 어떤 기대와도 맞지 않는 꼴(옛 꼴처럼 '진술에 없는 출력')이다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            key = self.m.subj_var
            if set(args) == {key} and isinstance(args[key], str):
                return [(evn, args[key])]
            return [(evn,) + tuple(f"{k}: {shown(x)}" for k, x in args.items())]
        params = d["params"]
        ents = [self.v.names.lookups.get(p) for p in params]
        if not params or ents[0] != self.v.subject:
            raise bad_line(no, self.at(no), "out-params", event=evn, subject=self.v.subject)
        self.keys(no, evn, args, params + [x["name"] for x in d["values"]])
        names = [self.name(no, evn, params[0], args[params[0]])]
        for p, e in zip(params[1:], ents[1:]):
            if e in self.items:
                names += self.item(no, evn, p, e, args[p])
            else:
                names.append(self.name(no, evn, p, args[p]))
        vals = [NV(x["name"], self.kind(no, evn, x, args[x["name"]])) for x in d["values"]]
        full = (evn,) + tuple(names) + tuple(vals)
        return [full] if len(full) == 2 else [full, full[:2]]

    def check_rest(self, rec, no):
        """대상만 정한 출력으로 견준 줄의 다른 인자와 값을 본다: 다른 엔티티 인자는 범위의 그 엔티티의 인스턴스이고, 값은
        그 타입의 값이어야 한다(받은 값처럼 log-syntax. 1단계의 사). 항목 인자는 sent 가 꼴을 보았다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events[evn]
        for p in d["params"][1:]:
            e = self.v.names.lookups.get(p)
            if e in self.items:
                continue
            if args[p] not in self.m.world.ents.get(e, {}):
                raise bad_line(no, self.at(no), "instance", event=evn, name=p, value=args[p], entity=e)
        for x in d["values"]:
            self.in_type(no, evn, x, args[x["name"]], sent=True)


def undefined_step(model, st, o, r, step, no, at, counts=None):
    """진술이 받은 사건의 다음 상태를 정하지 못한 걸음(safe_step 의 kind 가 wd 나 guard-error)의 log-syntax 오류. 그 걸음을
    아무 일도 없던 걸음으로 지나가면 '위반 없음'이나 엉뚱한 '진술에 없는 출력'이 되므로 그 줄에서 멈춘다. 범위가 열지 않은
    받은 값(1단계의 사)이나 bound 너머의 상태(결정 188)에서 탐색이 보지 못한 걸음이 닿는다. counts 는 '조건이 정확히
    하나만' 이 포화된 횟수를 읽은 판정이고 상한 없이 걸으면 행이 하나일 때 그 횟수들이다(C-50의 독립 검토)."""
    if r.kind == "wd":
        detail = r.info
    elif counts:
        detail = part("log-syntax", "guard-count-saturated", state=model.ostate(st, o), n=len(r.info), counts=counts)
    else:
        detail = part("log-syntax", "guard-count", state=model.ostate(st, o), n=len(r.info))
    return bad_line(no, at, "undefined", event=fmt_ev(step), detail=detail)


def real_step(model, real, st, rst, r, evn, o, args, real_expected):
    """로그의 받은 사건 하나를 상한 없는 사본 real 로도 걷는다(run_monitor). (real, 다음 상태, 포화된 횟수들)을 돌려준다.
    포화된 횟수는 상한에서 멈춘 걸음(st 에서 r)이 읽은 횟수 가운데 st 에서 상한에 있고 실제 횟수(rst)로는 상한을 넘은
    것들이다. 두 걸음이 같으면(결과의 갈래, 행, 출력, 횟수 밖의 상태) 빈 목록이다. 상한 없는 걸음이 값을 정하지 못하면
    real 은 None 이다(그 뒤로는 견주지 않음). 상한에서 멈춘 걸음의 출력(r.em)은 run_monitor 가 따로 셈한다(C-50)."""
    from .explore import over_cap, recording
    try:
        r2 = real.step(rst, evn, o, args=args)
    except (WDViolation, GoetheError):
        return None, rst, []
    if r2.kind in ("guard-error",):
        return None, rst, []
    sat = []
    same = (Counter(r2.em) == Counter(r.em) and r2.kind == r.kind and r2.row == r.row
            and (r.kind == "handled" or r2.st[:2] == r.st[:2]))
    if not same:
        rec = recording(model)
        try:
            rec.step(st, evn, o, args=args)
        except (WDViolation, GoetheError):
            pass
        sat = over_cap(model, rec.seen, st, rst)
    if r2.kind != "handled":
        rst = r2.st
        real_expected.update(r2.em)
    return real, rst, sat


def guard_counts(model, real, st, rst, evn, o, args, div):
    """상한에서 멈춘 걸음이 '조건이 정확히 하나만' 으로 멈췄을 때, 같은 걸음을 상한 없이 걸으면 행이 하나로 정해지면 그
    걸음이 읽어 상한을 넘은 횟수들(없으면 앞에서 처음 갈린 걸음의 것 div). 아니면 빈 목록이다(C-50의 독립 검토)."""
    from .explore import over_cap, recording
    if real is None:
        return []
    try:
        r2 = real.step(rst, evn, o, args=args)
    except (WDViolation, GoetheError):
        return []
    if r2.kind == "guard-error":
        return []
    rec = recording(model)
    try:
        rec.step(st, evn, o, args=args)
    except (WDViolation, GoetheError):
        pass
    return over_cap(model, rec.seen, st, rst) or div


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
    # 같은 로그를 횟수의 상한(Model.CAP) 없이도 걷는다. 판정은 상한에서 멈춘 수로 하고, 발견의 출력을 정한 걸음이 포화된
    # 횟수를 읽었으며 실제 횟수로는 그 발견이 나지 않으면 덧붙인다(평가 반복 9바퀴의 오류 1, C-50. explore.saturated_reads 의
    # 다시 걷기). 상한 없이 걷다 값이 정해지지 않는 걸음을 만나면 그 뒤로는 견주지 않는다(real 이 None)
    real = model.uncapped()
    rst, real_expected, sat = real.initial(), Counter(), []
    # 상한 있는 걸음과 처음 갈린 걸음이 읽어 상한을 넘은 횟수들. 그 뒤의 걸음이 갈린 필드나 상태를 읽어 난 발견에 쓴다
    # (그 걸음 자신은 포화된 횟수를 읽지 않음. C-50의 독립 검토)
    div = []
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
            more = {}
            if (sat or div) and real is not None and not (+real_expected):
                more = {"form": "saturated", "counts": ", ".join(sat or div)}
            findings.append(diag("missing-output", log_at(last_in[2]), t=last_in[0], event=fmt_ev(last_in[1]),
                                 missing=fmt_ems(list(missing.elements())), **more))
        expected.clear()
        real_expected.clear()

    def deadline_counts(w, o):
        """기한의 조건이 포화된 횟수를 읽어 거짓이고 상한 없이 걸은 상태(rst)에서는 참이면 그 알림(check 의 기한과 같음.
        평가 반복 9바퀴의 오류 2, C-50의 독립 검토). 아니면 빈 사전이다."""
        from .explore import over_cap, recording
        if real is None:
            return {}
        try:
            if not real.truth(w["expr"], w["var"], o, rst):
                return {}
        except (WDViolation, GoetheError):
            return {}
        rec = recording(model)
        try:
            rec.truth(w["expr"], w["var"], o, st)
        except (WDViolation, GoetheError):
            pass
        names = over_cap(model, rec.seen, st, rst) or div
        return {"form": "saturated", "counts": ", ".join(names)} if names else {}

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
                                         due=d["due"], state=model.ostate(st, d["o"]),
                                         **deadline_counts(d["w"], d["o"])))
                exercised.add(d["w"]["id"])
                deadlines.remove(d)

    def extra(rec):
        # per line 사건의 항목 값. 예전 꼴은 "sku" 와 "qty" 이고, 새 꼴은 항목 엔티티의 필드 이름이다.
        if "sku" in rec and "qty" in rec:
            return [rec["sku"], rec["qty"]]
        if rec["event"] not in model.per_line:
            return []
        return [rec[f] for f in model.item_fields if f in rec]

    reader = Reader(model, lpath)
    form, prev = None, None     # 로그의 꼴("v2" 나 "v1". 첫 줄이 정하고 섞어 쓰지 않음)과 앞 줄의 (seq, t)
    beyond = 0      # 받은 사건을 넣은 뒤의 상태가 범위의 bound 를 넘은 걸음의 수(결정 189). 끊지 않고 끝까지 대조하고 그 수를 적는다(결정 188)
    no = 0
    try:
        need_file("log", args.log)
        # 읽을 권한이 없음 따위는 file-unreadable(C-48, 평가 반복 7바퀴의 오류 5), UTF-8 이 아닌 바이트는 그 줄의
        # file-encoding 한 줄이다(평가 반복 8바퀴의 오류 9, C-49). 예전에는 둘 다 Traceback 이었다
        with utf8_file(args.log, "log") as fh:
            for no, line in enumerate(fh, 1):
                if not line.strip():
                    continue
                if vocab.grammar == 2:  # 새 꼴의 로그는 기록 형식 2판의 줄만 받는다. 옛 꼴의 줄은 오류다(결정 140, 1단계의 사)
                    rec, now = read_record(line, no, lpath, model.subj_var, True, old_ok=False)
                else:                   # 옛 꼴의 기능은 이전 도구만 읽는다(syntax.reading_old_form)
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
                    if r.kind in ("wd", "guard-error"):
                        counts = (guard_counts(model, real, st, rst, evn, o, model.own(evn, vals), div)
                                  if r.kind == "guard-error" else [])
                        raise undefined_step(model, st, o, r, step, no, log_at(no), ", ".join(counts))
                    if real is not None:
                        real, rst, sat = real_step(model, real, st, rst, r, evn, o, model.own(evn, vals),
                                                   real_expected)
                        if sat and not div:
                            div = sat
                    if r.kind == "no-row" and evn in feat.received:   # 받는 사건인데 그 칸의 행이 없음: 아무 일도 없던 걸음이지만 알린다(C-49, 오류 13). 받지 않는 사건은 위의 log-unknown-event 가 알린다
                        more = {} if getattr(feat, "table", "lifecycle") == "reactions" else {"form": "lifecycle", "state": r.info[0]}
                        warn(res, [diag("log-no-row", log_at(no), no=no, event=fmt_ev(step), **more)])
                    if r.kind == "impossible":      # impossible 행에 닿은 걸음도 알린다(평가 반복 9바퀴의 오류 4, C-50)
                        warn(res, [diag("log-impossible-row", log_at(no), no=no, event=fmt_ev(step),
                                        table=getattr(feat, "table", "lifecycle"), rid=r.row)])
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
                        if tup is not cands[0]:     # 대상만 정한 출력으로 견줌: 다른 인자와 값을 본다
                            reader.check_rest(rec, no)
                    else:
                        tup = tuple([rec["event"], rec["order"]] + extra(rec))
                    rtup = None
                    if real is not None:    # 상한 없이 걸은 기대에서도 같은 출력을 지운다
                        rtup = next((c for c in cands if real_expected[c] > 0), None) if now == "v2" else (
                            tup if real_expected[tup] > 0 else None)
                        if rtup is not None:
                            real_expected[rtup] -= 1
                    if expected[tup] > 0:
                        expected[tup] -= 1
                    else:
                        more = ({"form": "saturated", "counts": ", ".join(sat or div)}
                                if (sat or div) and rtup is not None else {})
                        findings.append(diag("unexpected-output", log_at(no), t=t, event=fmt_em(tup), **more))
        flush()
        if deadlines:
            need_time(t, no, lpath)
        check_deadlines(t, no, final=True)
    except GoetheError as e:
        return failed(res, e)
    res.update(feature=feat.name, log=os.path.basename(args.log), received=n_in, sent=n_out,
               findings=[add(res, f_) for f_ in findings], undecided=None, no_evidence=None,
               unexercised=[], evidence=None)
    res["beyond_bound"] = beyond      # 결정 188. 결과의 형식 4부터 늘 둔다(넘지 않았으면 0, 1단계의 사)
    res["unopened_values"] = reader.unopened    # 범위가 열지 않은 받은 값의 수(1단계의 사). 늘 둔다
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
    if res.get("unopened_values"):
        print(f"  범위가 열지 않은 값 {res['unopened_values']}개를 진술과 대조함")
    for d in res["findings"]:
        print(f"  {d['label']}  {d['message']}")
    if res["undecided"]:
        print(f"  {res['undecided']['label']}  {res['undecided']['message']}")
    if res["findings"]:
        if not res["errors"]:   # 장부에 쓰지 못했으면(ledger-write) 통과 쪽처럼 결과 줄을 찍지 않는다(C-48 의 독립 검토)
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
