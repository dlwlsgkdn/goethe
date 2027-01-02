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
사건의 횟수는 상한(Model.CAP) 없이 센다(평가 반복 9바퀴의 설계 변경 9-1의 답 (가), 결정 250, C-51). 로그는 정해진 걸음
하나를 따라가므로 탐색처럼 상태를 유한하게 묶을 까닭이 없다. 예시(결정 247)와 같은 Model.uncapped() 의 길이다.
견주지 않는 출력은 넷이다. 이 기능의 observes 의 emitted 에 없는 사건은 어디에 나오든 다른 기능의 것으로 본다(결정 473). emitted 에 있는
사건은 handled by 로 넘긴 칸 뒤(결정 461)나 이 기능이 받지 않는 사건 뒤(결정 467)에 나온 것만 견주지 않는다. opaque 가정의 if broken 의
경보는 그 가정이 깨졌는지를 알 수 없으므로 행이나 다른 가정, 타이머가 요구한 것보다 더 나온 것을 견주지 않는다(결정 474). 넷을 똑같이 다룬다: 그 수를 적고,
가정과 타이머의 only after 의 판정에는 세고(결정 463) count of 와 기한의 기점에는 세지 않으며, 어휘가 그 사건에 적은 효과(effect:)는 표의
행이 낸 것처럼 수에 반영한다(결정 465, 472, Apart). drop 없는 가정이나 타이머를 깨 요구하는 if broken 의 경보는 넘긴 칸 뒤에서도 본다.
견주지 않는 줄(받지 않는 사건과 견주지 않는 출력)은 어휘의 선언에 맞는 꼴인지만 본다. 엔티티 인자가 표의 대상이 아니거나 여럿이거나
없어도, 인스턴스가 범위에 없어도 읽는다(결정 468). 어휘에 없는 출력은 꼴도 효과도 볼 수 없어 세기만 하고 주의로 알린다. 그래서 여러 기능이
로그 하나를 함께 쓸 수 있다.
기한이 끝나는 때에 조건이 읽는 내보낸 사건의 횟수는 그때까지 로그에 정말 나온 것만이다(결정 481, sent_by). 표와 가정과 타이머가 읽는 횟수, 걸음의
상태와 효과는 전처럼 받은 사건의 줄에서 바뀐다.
위반을 본 실행은 증거를 기록하지 않지만, 감사가 그 로그를 다시 대조하도록 실행의 기록(monitored_logs)은 남긴다.
위반이 나온 로그가 하나라도 있으면 감사는 실패한다(evidence.py, 발견 4).
로그를 끝까지 읽지 못하고 멈추면(종료 코드 2) 그 전까지 본 위반을 까닭과 함께 낸다(결정 466). 위반을 하나라도 보았으면 이때도 실행의 기록을
남기고, 보지 못했으면 남기지 않는다(결정 469). 증거는 어느 쪽이든 남기지 않는다.
"""
import json
import os
from collections import Counter

from .core import effect_update
from .errors import GoetheError, Twice, WDViolation, once, whole
from .fmt import alert_owner, fmt_em, fmt_ems, fmt_ev, json_text, skipped_line
from .ir import ITEM, NV, NumType, held_back, step_of
from .ledger import hashes, ledger_forget, ledger_path, ledger_record
from .lint import load
from .model import Model, View, ev, item_entities, safe_step
from .registry import TIMER_KEPT, TIMER_UNEXERCISED, diag, guard_count, part
from .result import add, failed, finish, new, warn
from .numeric import is_member, members_text
from .syntax import UNIT_KO, closed_field, declared_whole, emitted_used, need_file, opaque_alarms, rel, utf8_file
from .table import free_names

V2_KEYS = ("v", "seq", "t", "dir", "event", "args")     # 기록 형식 2판의 줄이 가지는 키(제안 문서 5절)


def shown_deadline(w):
    """사람용 메시지의 기한: 진술에 쓴 수와 단위를 한국어로(2 days → 2일, 35 seconds → 35초). 결정 88의 5."""
    return f"{w['amount']}{UNIT_KO[w['unit']]}"


class Read(tuple):
    """횟수의 목록. 식이 읽은 자리를 at 에 적는다."""

    def __new__(cls, counts):
        new_ = super().__new__(cls, counts)
        new_.at = set()
        return new_

    def __getitem__(self, i):
        self.at.add(i)
        return super().__getitem__(i)


def missed_form(why, owed):
    """넘긴 기한의 진단에 덧붙이는 꼴: 조건의 값이 정해지지 않은 까닭 why(undefined)와, 그때까지 나오지 않아 세지 않은 출력들 owed(unsent)."""
    out = dict({"detail": why} if why else {}, **{"unsent": fmt_ems(owed)} if owed else {})
    return dict(out, form="-".join(["undefined"] * bool(why) + ["unsent"] * bool(owed))) if out else {}


def sent_by(model, st, unsent):
    """상태 st 에서 아직 나오지 않은 출력 unsent 를 횟수에서 뺀 상태. 걸음은 요구한 출력을 받은 사건의 줄에서 모두 세어 두므로, 기한의 조건이
    읽는 횟수에서만 뺀다(결정 481, C-105. 예전에는 빼지 않아 응답을 기다리는 기한이 아무리 늦은 응답에도 지켜졌다)."""
    counts = list(st[2])
    for tup, n in unsent.items():
        i = model.cidx.get(tup[:2])
        if i is not None:
            counts[i] -= n
    return st[0], st[1], Read(counts)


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
        rec = json.loads(line, parse_int=whole, object_pairs_hook=once)
    except Twice as e:          # 같은 이름을 두 번 적은 줄(결정 460, C-93. 예전에는 마지막 값만 읽었다)
        raise bad_line(no, at, "twice", name=e.name) from None
    except ValueError:
        rec = None
    except RecursionError:      # 너무 깊이 겹친 JSON(평가 반복 17바퀴의 오류 1, C-63. 예전에는 Traceback)
        raise bad_line(no, at, "deep") from None
    except GoetheError as e:    # 자릿수의 상한을 넘은 정수(whole)
        raise bad_line(no, at, "digits", **e.diagnostics[0].params) from None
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
    return x if isinstance(x, str) else json_text(x)


def raw(x):
    """꼴이 틀린 값을 오류의 글에 적는 꼴: 로그에 쓴 그대로의 JSON. 글은 따옴표를 붙여 수와 가른다("2" 와 2, 독립 검토)."""
    return json_text(x)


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
    받는 사건은 대상 하나만 엔티티 인자로 가진다(그런 선언이 아니면 check 가 읽을 때 막는다. 결정 222). 내보내는 사건의
    목록의 항목 인자는 항목의 필드를 이름으로 가진 사전이다(1단계의 사). 한 엔티티가 목록의 항목이면서 범위에 이름 있는 인스턴스로도 있으면, 대상인 인자는
    늘 인스턴스의 이름이고 나머지는 글이면 인스턴스의 이름, 사전이면 항목이다(결정 488. 예전에는 늘 항목으로 읽어 맞는 로그에서 멈추거나 죽었다). 이 기능이 견주지 않는 줄은 passed 와 sent 의 apart 가
    꼴만 보고(결정 468), 거기서는 대상인 인자도 사전이면 항목이다(결정 490. 다른 기능이 그 항목을 내보낸 줄일 수 있다)."""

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
            raise bad_line(no, self.at(no), "item-or-name" if self.m.world.ents.get(ent) else "item", event=evn, name=p, keys=", ".join(names), value=raw(x))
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
        이 기능이 받지 않는 사건은 passed 가 읽는다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events[evn]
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

    def passed(self, rec, no):
        """이 기능이 받지 않는 사건의 줄(결정 468). 이 진술이 판정하지 않으므로 어휘의 선언에 맞는 꼴인지만 본다: args 의 이름, 값의 꼴과 타입.
        엔티티 인자가 무엇을 가리키는지와 그 인스턴스가 범위에 있는지는 보지 않는다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            raise bad_line(no, self.at(no), "undeclared", event=evn)
        self.shape(rec, no, apart=True)
        for p in d["params"]:
            if isinstance(args[p], dict):
                self.item_types(no, evn, p, self.v.names.lookups[p], args[p], sent=False)
        for x in d["values"]:
            self.in_type(no, evn, x, args[x["name"]])

    def shape(self, rec, no, apart=False):
        """선언된 사건의 args 의 이름과 값의 꼴을 보고, {엔티티 인자: 모델이 내보내는 꼴로 편 값들}과 이름 붙은 값들을 돌려준다. 목록의 항목 엔티티의
        인자가 글이면 인스턴스의 이름이다. 견주는 줄(apart 가 거짓)에서 대상인 인자는 늘 이름이고(결정 488), 범위에 그 엔티티의 인스턴스가 하나도 없으면 진술이
        이름을 낼 수 없으므로, 대상이 아닌 그 인자의 글은 항목의 꼴이 틀린 것으로 본다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events[evn]
        self.keys(no, evn, args, d["params"] + [x["name"] for x in d["values"]])
        ents = {}
        for p in d["params"]:
            e = self.v.names.lookups.get(p)
            item = e in self.items and (apart or e != self.v.subject) and not (isinstance(args[p], str) and (apart or self.m.world.ents.get(e)))
            ents[p] = tuple(self.item(no, evn, p, e, args[p])) if item else (self.name(no, evn, p, args[p]),)
        return ents, tuple(NV(x["name"], self.kind(no, evn, x, args[x["name"]])) for x in d["values"])

    def sent(self, rec, no, apart=False):
        """내보낸 사건 → 모델이 내보내는 사건의 꼴로 본 후보들. 앞의 것이 먼저이고 글에도 그것을 적는다.

        어휘에 선언된 사건은 (사건, 인스턴스, 다른 엔티티의 이름이나 항목의 필드 값…, NV(이름, 값)…)이고, 다른 인자나 값이
        있으면 (사건, 인스턴스)도 후보다. 진술이 대상만 정해 내보내는 사건(if broken 의 경보)은 모델이 (사건, 인스턴스)만
        내보내기 때문이다. 기다리는 그 후보와 견줄 때는 check_rest 가 다른 인자와 값을 본다. 어휘에 없는 사건은 진술의 7칸 행이나
        if broken 의 경보가 (사건, 인스턴스)로 내보내므로, args 가 대상의 소문자 이름 하나({"machine": "m1"})이면 그 꼴이고,
        아니면 어떤 기대와도 맞지 않는 꼴(옛 꼴처럼 '진술에 없는 출력')이다.

        apart 는 이 출력을 견주지 않는가다. 그때는 첫 엔티티 인자가 대상이 아니거나 엔티티 인자가 없어도 읽는다(결정 468).
        대상을 가리키는 인자가 있으면 몇째이든 그것이 인스턴스 자리에 온다(모델이 내보내는 꼴. 결정 482, 485). 없으면 내보낸
        인스턴스를 로그가 말하지 않으므로 그 자리가 None 인 후보 하나다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events.get(evn)
        if d is None:
            key = self.m.subj_var
            if set(args) == {key} and isinstance(args[key], str):
                return [(evn, args[key])]
            return [(evn,) + tuple(f"{k}: {shown(x)}" for k, x in args.items())]
        mine = bool(d["params"]) and self.v.names.lookups.get(d["params"][0]) == self.v.subject
        if not mine and not apart:
            raise bad_line(no, self.at(no), "out-params", event=evn, subject=self.v.subject)
        ents, vals = self.shape(rec, no, apart)
        o = self.subject(rec)
        if o is None:
            return [(evn, None) + sum(ents.values(), ()) + vals]
        rest = (x for p, x in ents.items() if self.v.names.lookups.get(p) != self.v.subject or isinstance(args[p], dict))
        full = (evn, o) + sum(rest, ()) + vals
        return [full] + ([full[:2]] if len(full) > 2 else [])

    def subject(self, rec):
        """내보낸 사건의 args 가 가리키는 대상의 인스턴스. 없으면 None 이다. 대상인 인자가 몇째이든 찾는다(결정 468, 46-1). 사전으로 적은 항목은 이름이 없어
        어느 인스턴스도 가리키지 않는다(결정 490)."""
        d = self.v.events.get(rec["event"]) or {"params": ()}
        return next((rec["args"][p] for p in d["params"] if self.v.names.lookups.get(p) == self.v.subject and not isinstance(rec["args"][p], dict)), None)

    def item_types(self, no, evn, p, ent, x, sent):
        """목록의 항목 인자 x 의 필드의 값이 그 타입의 값인가. 이름과 다른 엔티티를 가리키는 필드는 타입이 값을 정하지 않아 보지 않는다."""
        for nm, _ in self.v.entities[ent].fields:
            ty, closed = self.v.field_types.get((ent, nm)), closed_field(self.v, ent, nm)
            if ty is not None:
                self.in_type(no, evn, {"name": f"{p}.{nm}", "type": ty}, x[nm], sent=sent)
            elif closed and x[nm] not in closed[1]:     # 결정 494. 예전에는 수 타입만 보았다
                raise bad_line(no, self.at(no), "value-sent" if sent else "value", event=evn, name=f"{p}.{nm}",
                               value=shown(x[nm]), type=closed[0], allowed=", ".join(closed[1]))

    def check_rest(self, rec, no):
        """대상만 정한 출력으로 견준 줄의 다른 인자와 값을 본다: 다른 엔티티 인자는 범위의 그 엔티티의 인스턴스이고, 값과 항목의 필드는
        그 타입의 값이어야 한다(받은 값처럼 log-syntax. 1단계의 사, 결정 491. 예전에는 항목의 필드의 꼴만 보았다). 그 항목이 범위의 목록에 있는지는 보지 않는다."""
        evn, args = rec["event"], rec["args"]
        d = self.v.events[evn]
        for p in d["params"][1:]:
            e = self.v.names.lookups.get(p)
            if isinstance(args[p], dict):
                self.item_types(no, evn, p, e, args[p], sent=True)
                continue
            if args[p] not in self.m.world.ents.get(e, {}):
                raise bad_line(no, self.at(no), "instance", event=evn, name=p, value=args[p], entity=e)
        for x in d["values"]:
            self.in_type(no, evn, x, args[x["name"]], sent=True)

    def named(self, rec, no, names):
        """내보낸 사건의 인자와 값 가운데 names 를 식이 읽는 꼴로 묶은 것({이름: 개체, 항목, 값}). 이 진술이 견주지 않는 출력에 쓴다(Apart).
        개체는 범위에 있고 값은 그 타입의 값이어야 한다(표의 행이 내는 것과 같다)."""
        evn, args, out = rec["event"], rec["args"], {}
        d = self.v.events[evn]
        for p in d["params"]:
            e = self.v.names.lookups.get(p)
            if p not in names:
                continue
            if isinstance(args[p], dict):
                self.item_types(no, evn, p, e, args[p], sent=True)
                owner = next(x for x in self.v.entities.values() if x.list_field() and x.spec(x.list_field())[1] == e)
                out[p] = (ITEM, (owner.name, None), owner.list_field(), tuple(self.item(no, evn, p, e, args[p])))
            elif args[p] not in self.m.world.ents.get(e, {}):
                raise bad_line(no, self.at(no), "instance", event=evn, name=p, value=args[p], entity=e)
            else:
                out[p] = (e, args[p])
        for x in d["values"]:
            if x["name"] in names:
                out[x["name"]] = self.in_type(no, evn, x, args[x["name"]], sent=True)
        return out


class Apart:
    """수신 사건 하나(첫 수신 사건 앞은 처음 상태) 뒤의 견주지 않은 출력이 바꾸는 수(결정 465, C-95. 예전에는 버려서 뒤의 걸음을 틀린 수로 판정했다).
    표의 행과 같은 규칙으로 모아 셈한다: 대상과 양은 그 걸음 앞의 상태 before 에서 읽고(결정 109), 더하는 중간값에는 한계가 없다(결정 110, 135).
    이 기능의 걸음이 바꾼 뒤의 상태가 after 이고, 그 위에 더한다(결정 473).
    한계는 무엇이든 그 수를 읽기 전에(기한의 조건, 다음 받은 사건, 로그의 끝) settle 이 본다. 표의 대상 자신의 수도 같다(결정 472, C-98. 예전에는 그대로 두었다)."""

    def __init__(self, reader, before, after):
        self.reader, self.m, self.before, self.values, self.changed = reader, reader.m, before, list(after[1]), {}

    def add(self, rec, no, st, kind):
        """출력 rec 의 효과를 더한 상태. kind 는 견주지 않는 까닭이고 멈추는 글이 쓴다."""
        u = effect_update(self.m.vocab, rec["event"])
        if u is None:
            return st
        try:
            env = self.reader.named(rec, no, free_names(u.target) + free_names(u.amount))
            i, target, amount = self.m.effect(u, env, View(self.m, self.before))
        except (WDViolation, GoetheError) as err:
            d = None if isinstance(err, WDViolation) else err.diagnostics[0]
            detail = str(err) if d is None else d.params["reason"] if d.code in ("log-syntax", "effect-target") else d.message     # 줄 번호와 효과의 글은 한 번만 적는다
            raise self.stop(kind, rec["event"], u.text, no, detail) from None
        self.values[i] += amount
        ty = self.m.vocab.types.get(self.m.vocab.field_types.get((u.entity, u.field)))
        if ty is not None:
            self.changed[i] = (f"{u.entity}({target}).{u.field}", ty, kind, rec["event"], u.text, no)
        return (st[0], tuple(self.values), st[2])

    def settle(self):
        for i, (what, ty, *where) in self.changed.items():
            try:
                self.m.settle(self.values, {i: (what, ty)})
            except WDViolation as w:
                raise self.stop(*where, str(w)) from None

    def stop(self, kind, event, text, no, detail):
        return bad_line(no, self.reader.at(no), kind, event=event, effect=text, detail=detail)


def undefined_step(model, st, o, r, step, no, at):
    """진술이 받은 사건의 다음 상태를 정하지 못한 걸음(safe_step 의 kind 가 wd 나 guard-error)의 log-syntax 오류. 그 걸음을
    아무 일도 없던 걸음으로 지나가면 '위반 없음'이나 엉뚱한 '진술에 없는 출력'이 되므로 그 줄에서 멈춘다. 범위가 열지 않은
    받은 값(1단계의 사)이나 bound 너머의 상태(결정 188), 탐색이 상한에서 멈춘 횟수 너머의 상태(결정 250)에서 탐색이 보지
    못한 걸음이 닿는다."""
    if r.kind == "wd":
        detail = r.info
    else:
        detail = guard_count(model.ostate(st, o), step[0], r.info)
    return bad_line(no, at, "undefined", event=fmt_ev(step), detail=detail)


def need_time(t, no, lpath):
    """기한을 셀 때만 t 가 수여야 한다. 기한이 없는 로그는 예전처럼 t 를 보지 않는다."""
    if isinstance(t, bool) or not isinstance(t, (int, float)) or t != t:
        raise GoetheError("log-syntax", {"file": lpath, "role": "log", "line": no}, no=no,
                          reason=part("log-syntax", "t"), why="t")


def run_monitor(args):
    res = new("monitor")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        # 포화의 주의(count-over-cap)는 탐색이 상한에서 멈춘 횟수를 읽는 비교의 주의다. monitor 는 횟수를 상한 없이 세므로
        # 그 주의가 맞지 않아 내지 않는다(9-1의 답 (가), 결정 250, C-51. C-51 의 PR 의 남은 질문)
        warn(res, [w for w in ws if w["code"] != "count-over-cap"])
    except GoetheError as e:
        return failed(res, e)
    # 사건의 횟수는 상한 없이 센다(9-1의 답 (가), 결정 250, C-51). 예전에는 상한(Model.CAP)에서 멈춘 수로 걷고, 발견이
    # 포화된 횟수를 읽었으면 그 알림을 덧붙였다(C-50). 이제 포화된 횟수를 읽는 판정이 없어 그 알림도 없다
    model = Model(vocab, feat, world).uncapped()
    st, expected, last_in, findings = model.initial(), Counter(), None, []
    deadlines, t = [], 0
    n_in = n_out = 0
    # 이 로그가 실제로 시험한 문장. 증거는 여기에 든 문장에만 기록한다. 감사는 제 집합을 넣어, 위반을 보았거나 도중에 멈춘 로그가 견준 문장도 안다
    exercised = vars(args).get("exercised", set())
    gates = {}      # 기한이 되었지만 뒤의 조건을 견주지 않은 기한 문장 → 막은 곳(held_back). 시험한 것으로 치지 않는다(결정 452, C-86)
    fpath, lpath = rel(feat.path), rel(args.log)
    stmt_line = {s["id"]: s.get("line") for s in feat.assumptions + feat.within}

    def log_at(no, sid=None, section=None):
        # 발견은 로그의 줄에서 났고, 그것이 가리키는 문장은 statement 에 적는다.
        return {"file": lpath, "role": "log", "line": no, "section": section, "statement": sid}

    def keep_run():
        """위반을 본 실행: 증거는 없고 실행의 기록만 남긴다. 감사가 이 로그를 다시 대조해 위반을 짚는다. 끝까지 읽지 못했어도 같다(결정 469)."""
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored", None, [], meta={"monitored_logs": _log_run(args)})

    def flush():
        missing = +expected
        if missing:
            late.update(missing)
            findings.append(diag("missing-output", log_at(last_in[2]), t=last_in[0], event=fmt_ev(last_in[1]),
                                 missing=fmt_ems(list(missing.elements()))))
        expected.clear()

    def begin(e, who):
        """지금 줄의 사건 e 에서 인스턴스 who 의 기한을 시작한다. 받은 사건은 그 줄에서, 내보낸 사건은 기대와 맞은 출력의 줄에서 부른다. 시각은 그
        줄의 t 다(결정 480, C-104. 예전에는 내보낸 사건의 기한도 받은 줄의 t 로 시작해, 출력이 늦게 나간 로그의 판정이 뒤집혔다)."""
        for w in feat.within:
            if e == w["event"]:
                need_time(t, no, lpath)
                deadlines.append({"w": w, "o": who, "start": t, "due": t + w["seconds"]})

    def check_deadlines(now, no, final=False):
        for d in list(deadlines):
            if now > d["due"] or (final and now >= d["due"]):
                apart.settle()
                unsent = expected + late        # 그때까지 나오지 않은 출력. 빠졌다고 알린 것도 든다(뒤늦게 나오면 그 줄에서 late 를 떠난다)
                env, v = {d["w"]["var"]: model.ref(d["o"])}, View(model, sent_by(model, st, unsent))
                gate = why = None      # 조건의 값이 정해지지 않은 까닭. check 처럼(explore.within_holds) 성립하지 않은 것이다(20바퀴의 오류 2, C-76)
                try:
                    held = ev(d["w"]["expr"], env, v)
                    gate = held_back(d["w"]["expr"], env, lambda e, env: ev(e, env, v), lambda c, env: model.coll(v.st, c, env, v)) if held else None
                except GoetheError as err:      # check 와 같이 그 기한 문장의 자리를 붙인다(발견 13)
                    raise model.place(err, model.where.get(id(d["w"]["expr"])))
                except WDViolation as w:
                    held, why = False, str(w)
                if not held:
                    owed = [x for x in unsent.elements() if model.cidx.get(x[:2]) in v.st[2].at]    # 조건이 읽은 횟수에서 뺀 것
                    findings.append(diag("deadline-missed", log_at(no, d["w"]["id"], "within"),
                                         id=d["w"]["id"], order=d["o"], start=d["start"], event=d["w"]["event"],
                                         seconds=d["w"]["seconds"], deadline=shown_deadline(d["w"]),
                                         due=d["due"], state=model.ostate(st, d["o"]), **missed_form(why, owed)))
                if gate is None:
                    exercised.add(d["w"]["id"])
                else:
                    gates[d["w"]["id"]] = max(gate, gates.get(d["w"]["id"], gate))
                deadlines.remove(d)

    def leave():
        """수신 사건 하나를 떠난다: 그 뒤의 견주지 않은 출력이 바꾼 수의 한계를 보고, bound 를 넘었는지 센다."""
        nonlocal beyond
        apart.settle()
        if n_in:
            beyond += model.beyond(st)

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
    # 이 기능이 내보내는 사건. 행이나 if broken 이 내보내는데 emitted 에 빠뜨린 것도 이 기능의 것이다(check 가 따로 알린다)
    own = {*feat.emitted, *emitted_used(feat)}
    alarms, told = opaque_alarms(feat), set()       # opaque 가정의 경보(결정 474)와, 이 로그에 더 나온 경보를 적은 가정들
    # 견주지 않은 것의 수: 넘긴 칸에 닿은 걸음과 그 뒤의 출력(결정 461), 이 기능이 받지 않는 사건과 그 뒤의 출력(결정 467), emitted 에 없는
    # 출력(결정 473)과 opaque 가정의 경보(결정 474). 뒤의 둘은 앞의 둘 뒤에 나왔어도 여기에만 센다
    aside = {"handed": {"steps": 0, "outputs": 0}, "unreceived": {"steps": 0, "outputs": 0}, "unemitted": {"outputs": 0}, "opaque": {"outputs": 0}}
    nameless = set()    # emitted 에도 어휘에도 없는 출력의 이름. 이름마다 한 번 알린다
    alerted = 0         # 넘긴 칸에 닿은 걸음에서 견준 if broken 의 경보의 수
    rest = None         # 마지막 수신 사건 뒤의 제 출력을 견주지 않는 까닭(handed, unreceived). 견주면 None 이다
    apart = Apart(reader, st, st)       # 마지막 수신 사건 뒤의 견주지 않은 출력이 바꾸는 수(결정 465)
    late = Counter()    # 진술이 요구했으나 제때 나오지 않은 출력. 뒤늦게 나오면 그 효과는 그 걸음에서 이미 셈했다
    no, over = 0, False     # over: 읽은 줄이 앞의 걸음을 끝냈는가(받은 사건의 줄, 로그의 끝). 그 줄에서 멈춰도 그 걸음에서 빠진 출력은 본 위반이다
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
                t, over = rec["t"], rec["dir"] == "in"
                if deadlines:
                    need_time(t, no, lpath)
                check_deadlines(t, no)
                if rec["dir"] == "in":
                    leave()
                    mine = rec["event"] in feat.received
                    if now == "v2" and mine:
                        evn, o, vals = reader.received(rec, no, world)
                    elif now == "v2":
                        reader.passed(rec, no)
                    else:
                        evn, o, vals = rec["event"], rec["order"], ()
                        if mine and o not in model.order_ids:   # 송신 사건의 없는 주문은 '진술에 없는 출력'이다
                            raise GoetheError("unknown-order", log_at(no), world=world.name, order=o,
                                              where=part("unknown-order", "log-line", no=no))
                    flush()
                    over = False
                    n_in += 1
                    if not mine:        # 다른 기능의 일이다. 상태와 횟수를 바꾸지 않고, 그 뒤의 제 출력도 견주지 않는다(결정 467, 468)
                        warn(res, [diag("log-unknown-event", log_at(no), no=no, event=rec["event"])])
                        aside["unreceived"]["steps"] += 1
                        rest, apart = "unreceived", Apart(reader, st, st)
                        continue
                    step = step_of(evn, o, vals)    # 글에는 로그가 실은 값을 모두 적는다
                    last_in = (t, step, no)
                    for c in model.constraints_for.get(evn, ()):   # 그 사건에 걸린 가정과 타이머 모두
                        exercised.add(c["id"])
                        if not model.constraint_ok(st, c, o):
                            timer = c in feat.timers
                            findings.append(diag("assumption-broken", log_at(no, c["id"], "observes" if timer else "assumes"), t=t,
                                                 event=fmt_ev(step), id=c["id"], **({"form": "timer"} if timer else {})))
                    r = safe_step(model, st, evn, o, model.own(evn, vals))   # 모델에는 표가 읽는 값만 넣는다
                    if r.kind in ("wd", "guard-error"):
                        raise undefined_step(model, st, o, r, step, no, log_at(no))
                    # 그 걸음이 drop 없는 가정을 깨 if broken 의 경보를 기대에 넣었으면(r.em, 평가 반복 10바퀴의 오류 3) 주의의 글이
                    # 그 경보를 판정했다고 말한다(평가 반복 11바퀴의 오류 2, C-55). 예전에는 판정에 넣지 않았다고 적었다
                    # 그 경보가 타이머의 것이면 타이머라고 적는다(결정 441, C-82)
                    alerts = {"alerts": ", ".join(fmt_em(em) for em in r.em),
                              "whose": alert_owner(model, model.broken(st, evn, o))} if r.em else {}
                    if r.kind == "no-row":   # 받는 사건인데 그 칸의 행이 없음: 상태와 횟수를 바꾸지 않는 걸음이지만 알린다(C-49, 오류 13)
                        more = {} if getattr(feat, "table", "lifecycle") == "reactions" else {"form": "lifecycle", "state": r.info[0]}
                        if alerts:
                            more["form"] = "lifecycle-alert" if more else "alert"
                        warn(res, [diag("log-no-row", log_at(no), no=no, event=fmt_ev(step), **more, **alerts)])
                    if r.kind == "impossible":      # impossible 행에 닿은 걸음도 알린다(평가 반복 9바퀴의 오류 4, C-50)
                        warn(res, [diag("log-impossible-row", log_at(no), no=no, event=fmt_ev(step),
                                        table=getattr(feat, "table", "lifecycle"), rid=r.row,
                                        **(dict(alerts, form="alert") if alerts else {}))])
                    rest, apart = "handed" if r.kind == "handled" else None, Apart(reader, st, r.st)
                    if rest:
                        aside["handed"]["steps"] += 1
                        alerted += len(r.em)
                        # handled by 칸은 상태를 그대로 둔다(결정 188의 3). 그래도 받은 사건이므로 가정의 판정은 그 사건을
                        # 센다(평가 반복 10바퀴의 오류 2, C-52). 예전에는 세지 않아 'at most 1 in total' 을 깬 로그도 지켜졌다고
                        # 냈다. drop 이 없는 깨진 가정의 if broken 사건은 기대에 넣는다(오류 3)
                        model.handed[(evn, o)] = model.handed.get((evn, o), 0) + 1
                    # handled by 칸의 r.st 는 표의 상태가 그대로이고, 그 걸음이 drop 없는 가정을 깨 낸 if broken 경보만 센
                    # 것이다(model._step). 그 경보를 count of 와 only after 뒤의 판정에 넣는다(197-1 의 답 (가), 사용자가
                    # 2026-12-20 에 정함, 결정 281). 예시처럼 센다. 예전에는 handled by 칸의 r.st 를 버려 경보를 세지 않았다
                    st = r.st
                    expected.update(r.em)
                    # 기한의 기점은 내보낸 사건이거나, count of 가 세는 받은 사건(표가 처리했거나 ignored 가 받은 걸음)이다.
                    # 예전에는 받은 사건에서 시작하는 기한을 재지 않아 늦은 로그도 '위반 없음'이었다(평가 반복 18바퀴의 오류 1, C-66)
                    # 내보낸 사건에서 시작하는 것은 그 출력의 줄에서 시작한다(결정 480). 빠진 출력, 뒤늦은 출력, 진술에 없는 출력은 그것이 이미 위반이라
                    # 시작하지 않는다
                    if r.kind in ("transition", "ignored"):
                        begin(evn, o)
                else:
                    n_out += 1
                    kind = "opaque" if rec["event"] in alarms else rest if rec["event"] in own else "unemitted"       # 견주지 않는 까닭
                    if kind == "unemitted" and rec["event"] not in vocab.events and rec["event"] not in nameless:
                        nameless.add(rec["event"])
                        warn(res, [diag("log-unknown-event", log_at(no), no=no, event=rec["event"], form="sent")])
                    if now == "v2":     # 기대에 든 후보가 있으면 그것, 없으면 앞의 것('진술에 없는 출력'의 글)
                        # 견주지 않는 출력이라도 이 걸음이 요구한 사건이면(넘긴 칸에서 깬 가정의 경보, opaque 가정과 함께 적은 경보) 견주는
                        # 출력으로 읽는다. 읽지 못하는 꼴이면(out-params) 빠졌다고 하지 않고 멈춘다(결정 474의 3, 476)
                        asked = kind is not None and any(n > 0 and x[0] == rec["event"] for x, n in expected.items())
                        cands = reader.sent(rec, no, kind is not None and not asked)
                        tup = next((c for c in cands if expected[c] > 0), cands[0])
                        if tup is not cands[0]:     # 대상만 정한 출력으로 견줌: 다른 인자와 값을 본다
                            reader.check_rest(rec, no)
                        who = tup[1:2]      # 대상을 가리키는 인자가 없는 출력은 None
                        # 뒤늦게 나온 출력인지도 후보마다 본다. 대상만 정한 출력(if broken 의 경보)은 다른 인자나 값이 있어도 그 꼴로 late 에 있다
                        # (45-1. 예전에는 앞의 후보만 보아, 값을 싣는 경보가 뒤늦게 나오면 그것인 줄 몰랐다). 글은 앞의 후보 그대로다.
                        # 로그가 내보낸 인스턴스를 말하지 않는 후보(None)는 그 자리를 빼고 견주고, 글에는 late 에 있는 것을 적는다
                        owed = tup
                        for c in cands:
                            got = next((x for x in +late if x == c or c[1:2] == (None,) and x[:1] + x[2:] == c[:1] + c[2:]), None)
                            if got is not None:
                                owed, tup = got, (got if c[1:2] == (None,) else tup)
                                break
                    else:
                        tup = owed = tuple([rec["event"], rec["order"]] + extra(rec))
                        who = tup[1:2]
                    counted = expected[tup] <= 0 and late[owed] > 0
                    if counted:
                        late[owed] -= 1
                    if expected[tup] > 0:
                        expected[tup] -= 1
                        begin(*tup[:2])
                    elif kind is not None and not (counted and kind == "unreceived"):    # 받지 않는 사건 뒤에 늦게 나온 제 출력은 전처럼 알린다(결정 467의 5)
                        aside[kind]["outputs"] += 1
                        told.update(alarms.get(rec["event"], ()))
                        if now == "v2" and not counted:
                            st = apart.add(rec, no, st, kind)
                        if who != (None,):      # 대상의 인스턴스를 가리키는 출력만 only after 의 판정에 센다(결정 463, 468)
                            model.handed_sent[tup[:1] + who] = model.handed_sent.get(tup[:1] + who, 0) + 1
                    else:
                        findings.append(diag("unexpected-output", log_at(no), t=t, event=fmt_em(tup)))
        over = True
        leave()
        flush()
        if deadlines:
            need_time(t, no, lpath)
        check_deadlines(t, no, final=True)
    except GoetheError as e:
        if over:
            flush()
        if findings:        # 멈추기 전까지 본 위반. 예전에는 버리고 멈춘 까닭만 냈다(결정 466, C-96)
            res["findings"] = [add(res, f_) for f_ in findings]
        failed(res, e)
        if findings:        # 예전에는 이 로그를 기록하지 않아, 같은 위반이 든 온전한 로그와 달리 감사가 통과했다(결정 469, C-97)
            try:
                keep_run()
            except GoetheError as err:
                return failed(res, err)
        return res
    res.update(feature=feat.name, log=os.path.basename(args.log), received=n_in, sent=n_out,
               findings=[add(res, f_) for f_ in findings], undecided=None, no_evidence=None,
               unexercised=[], evidence=None)
    res["beyond_bound"] = beyond      # 결정 188. 결과의 형식 4부터 늘 둔다(넘지 않았으면 0, 1단계의 사)
    res["unopened_values"] = reader.unopened    # 범위가 열지 않은 받은 값의 수(1단계의 사). 늘 둔다
    skipped = []        # test 의 skipped 처럼 그런 것이 있을 때만 둔다(결정 461). 받지 않는 사건은 log-unknown-event 가 알리므로 견주지 않은 출력이 있을 때만이다
    if aside["handed"]["steps"]:
        skipped.append({"kind": "handled", **aside["handed"], **({"alerts_compared": alerted} if alerted else {})})
    if aside["unreceived"]["outputs"]:
        skipped.append({"kind": "unreceived", **aside["unreceived"]})
    if aside["unemitted"]["outputs"]:
        skipped.append({"kind": "unemitted", **aside["unemitted"]})
    if aside["opaque"]["outputs"]:
        skipped.append({"kind": "opaque", **aside["opaque"], "statements": [a["id"] for a in feat.assumptions if a["id"] in told]})
    if skipped:
        res["skipped"] = skipped
    if deadlines:
        res["undecided"] = add(res, diag("deadline-undecided", {"file": lpath, "role": "log"}, n=len(deadlines)))
    if findings:
        try:
            keep_run()
        except GoetheError as e:
            return failed(res, e)
        return finish(res, 1)
    ids = [a["id"] for a in feat.assumptions if a["constraint"]] + [w["id"] for w in feat.within]
    seen = [i for i in ids if i in exercised]
    unseen = [i for i in ids if i not in exercised]
    res["exercised"] = seen
    detail = f"monitored, {os.path.basename(args.log)}"
    waiting = {d["w"]["id"] for d in deadlines}     # 기점 사건은 있었으나 기한이 끝나기 전에 로그가 끝난 문장(C-72)
    timers = [t["id"] for t in feat.timers if t["id"] in exercised]
    if feat.timers:     # 증거로 세지 않지만 시험되었는지는 알린다(결정 446, C-83). 타이머가 있을 때만 둔다
        res["timers"] = {"exercised": timers, "unexercised": [t["id"] for t in feat.timers if t["id"] not in exercised]}
    opaque = [a["id"] for a in feat.assumptions if a["opaque"]]
    if opaque:          # 지켜졌는지 기계가 알 수 없는 가정(평가 반복 39바퀴의 39-1, C-101). 사람용 줄이 지켜졌다고 하지 않게 한다
        res["opaque"] = opaque
    late = {w["id"] for w in feat.within}
    out = {}
    for i in unseen:
        form = {"form": "undecided"} if i in waiting else {}
        if i in gates:      # 기한은 되었다(결정 452)
            form = {"form": "uncompared", "reason": part("statement-unexercised", gates[i][1])}
        out[i] = diag("statement-unexercised", {"file": fpath, "role": "feature", "section": "within" if i in late else "assumes",
                                                "statement": i, "line": stmt_line.get(i)}, id=i, **form)
    if not seen:
        form = {"form": "undecided"} if waiting else {"form": "uncompared"} if gates else {}
        if timers:
            form = {"form": "timers-undecided" if waiting else "timers-uncompared" if gates else "timers", "timers": ", ".join(timers)}
        res["no_evidence"] = add(res, diag("log-no-evidence", {"file": lpath, "role": "log"}, **form))
        res["unexercised"] = [add(res, out[i]) for i in unseen if i in gates]
        try:        # 기한이 되었지만 견주지 않은 기한에 이 로그가 예전에 남긴 증거는 지운다(결정 452의 7). 다른 문장의 것은 두고 감사에 맡긴다(결정 456의 2)
            if gates:
                ledger_forget(args.feature, feat.name, hashes(feat, vocab, world), "monitored", detail, [i for i in unseen if i in gates],
                              _log_run(args))
        except GoetheError as e:
            return failed(res, e)
        return finish(res, 0)
    res["unexercised"] = [add(res, d) for d in out.values()]
    res["evidence"] = {"kind": "monitored", "detail": detail, "statements": seen}
    try:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored", detail, seen,
                      meta={"monitored_logs": _log_run(args)}, idle=[i for i in unseen if i in gates])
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


def print_timers(res, kept=True):
    """위반이 없는 로그가 타이머를 시험했는지의 줄(결정 446, C-83). 예전에는 타이머를 지킨 로그에도 타이머의 말이 없었다.
    증거의 문장이 아니고 할 일도 없으므로 진단이 아니고, 진단의 표지를 붙이지 않는다(test 의 견주지 않음 줄과 같음)."""
    timers = res.get("timers", {})
    for key, text in (("exercised", TIMER_KEPT), ("unexercised", TIMER_UNEXERCISED)):
        if timers.get(key) and (kept or key != "exercised"):
            print(f"  {text.format(ids=', '.join(timers[key]))}")


def print_monitor(res):
    if "log" not in res:
        if res.get("findings"):     # 멈춘 로그(결정 466). 까닭은 뒤의 오류 줄이다
            print(f"로그를 끝까지 대조하지 못하고 멈췄습니다. 멈추기 전까지 본 위반 {len(res['findings'])}건:\n")
            for d in res["findings"]:
                print(f"  {d['label']}  {d['message']}")
            print()
        return
    print(f"로그 {res['log']}: 수신 사건 {res['received']}개, 송신 사건 {res['sent']}개를 "
          f"기능 {res['feature']} 와(과) 대조\n")
    if res.get("beyond_bound"):     # 결정 188
        print(f"  {beyond_line(res['beyond_bound'])}")
    if res.get("unopened_values"):
        print(f"  범위가 열지 않은 값 {res['unopened_values']}개를 진술과 대조함")
    for x in res.get("skipped", []):        # 결정 461. test 의 줄과 같은 말이다
        steps = f"{'사건' if x['kind'] == 'unreceived' else '걸음'} {x['steps']}개, " if "steps" in x else ""
        print(skipped_line(x["kind"], f"{steps}견주지 않은 출력 {x['outputs']}개", x.get("statements", ())))
        if x.get("alerts_compared"):
            print(f"               다만 그 걸음이 깬 가정이나 타이머의 if broken 의 경보는 내야 하므로, "
                  f"그 경보만 견주었습니다({x['alerts_compared']}개)")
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
        for d in res["unexercised"]:        # 기한은 되었지만 견주지 않은 문장(결정 452)
            print(f"  {d['label']}  {d['message']}")
        print_timers(res, kept=False)       # 시험한 타이머는 위의 글에 있다
        print("\n결과: 위반은 없지만 증거도 없습니다. 장부에 기록하지 않았습니다.")
        return
    # 시험하지 못한 문장이나 타이머, 판정하지 못한 기한, 기계가 알 수 없는 opaque 가정이 있으면 지켜졌다는 말을 시험한 것에만 붙인다(C-72, 평가 반복
    # 19바퀴의 오류 5. 타이머와 opaque 는 C-101, 39바퀴의 39-1)
    partly = "이 로그가 시험한 " if res["unexercised"] or res["undecided"] or res.get("opaque") or res.get("timers", {}).get("unexercised") else ""
    skipped = sum(x["steps"] for x in res.get("skipped", []) if x["kind"] == "handled") + sum(d["code"] == "log-unknown-event" and d["params"].get("form") != "sent" for d in res["warnings"])
    whole = "동작이 진술과 일치하고" if "skipped" not in res else \
        "견준 걸음의 동작이 진술과 일치하고" if skipped < res["received"] else "동작을 견준 걸음은 없고"
    print(f"  위반 없음. {whole}, {partly}가정과 기한이 지켜졌습니다.")
    for d in res["unexercised"]:
        print(f"  {d['label']}  {d['message']}")
    print_timers(res)
    if res["errors"]:
        return
    seen = res["evidence"]["statements"]
    if res["unexercised"]:
        print(f"\n결과: 통과. 'monitored' 증거를 {', '.join(seen)} 에만 기록했습니다.")
    else:
        print("\n결과: 통과. 'monitored' 증거를 장부에 기록했습니다.")
