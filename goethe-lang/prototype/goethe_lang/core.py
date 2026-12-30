# -*- coding: utf-8 -*-
"""핵심 꼴: 생애 주기 표의 행을 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)로 펼친 IR(C-37 가, 결정 115).

제안 문서 docs/proposals/goethe-2-core-grammar.md 8절의 "핵심 꼴로 펼치기"를 따른다. 검사기는 표면의 표기를
이 꼴로 펼친 뒤에만 판정한다. 실행(model.Model.step), 닫힘 검사(closure), 탐색이 읽지 않은 행(explore)이
이것을 읽는다. 이 단위는 지금 문법(옛 문법)을 그대로 펼치므로 판정은 펼치기 전과 같다(결정 140).

  Cond(states, events, guard, guard_text)
      in 칸(상태 필드가 states 가운데 하나), on 칸(받은 사건이 events 가운데 하나), when 칸의 논리곱.
      guard 는 표면의 식 그대로이고(None 이면 always, 참), 자리를 붙이려고 같은 객체를 가리킨다.
  Emit(event, foreach, args, values)
      내보냄 목록의 한 자리. foreach 는 None 이거나 (변수, 대상의 목록 필드)이고, 목록의 차례대로 펼친다.
      목록 필드가 없으면 (변수, None)이고 실행할 때 오류다(지금과 같다). args 는 그 사건의 인자마다
      (이름, 값의 식)이고 이름의 묶음(결정 113)이 풀린 채로 들어온다. 값의 식 EACH 는 foreach 의 지금 원소다.
      values 는 내보낸 사건이 싣는 (이름, 식)이다. 지금 문법에서는 줄마다 내보낸 사건이 그 줄의 필드를 싣는다.
      새 꼴의 행(C-37 라)이면 named 가 참이다. foreach 는 None 이거나 (변수, 모음의 식)이고, args 는 엔티티 인자마다
      (이름, 식)(적지 않은 대상의 인자는 대상), values 는 사건이 선언한 차례의 (이름, 식)이며 이름으로 싣는다.
  Update(entity, field, op, target, amount, via, text, foreach)
      갱신 묶음의 한 자리: target 이 가리키는 개체의 field 를 amount 만큼 op("+" 늘림, "-" 줄임)하거나
      amount 로 바꾼다(op "=", becomes. C-37 라). via 는 이 갱신을 낳은 내보냄 목록의 자리(어휘의 effect:, 결정 135)이고,
      does 칸의 갱신이면 None 이다. 이름은 via 의 내보냄과 같은 환경에서 풀린다. text 는 어휘나 does 칸의 그 글이다.
      foreach 는 does 칸의 'for every <변수> in <모음>:' 의 (변수, 모음의 식)이고 모음의 원소마다의 양을 더한다(결정 114).
  Transition(id, kind, cond, updates, emits, next, line, form, binds)
      처리로 끝나는 행(kind "transition")과 ignored 행(kind "ignored". 갱신 묶음과 내보냄 목록이 비고
      next 가 None, 곧 이전 상태 그대로다). form 은 표면의 꼴이다(1 은 6칸 행, 2 는 7칸 행과 reactions 표의 행).
      binds 는 새 꼴의 처리 행이 묶는 받은 값의 이름이다(결정 113. 표를 읽을 때 on 칸으로 정하고, 변이가 on 칸을
      줄여도 그대로다). 6칸 행과 ignored 행은 None 이다.
  End(id, kind, cond, since, handler, line)
      전이가 없는 끝. kind "impossible" 은 since 의 문장이 성립하는 모든 상태에서 조건이 거짓이라는 의무,
      kind "handled" 는 handler 의 기능이 같은 칸을 처리한다는 의무다. 같은 칸의 조건 행과 짝인 impossible 행(결정 263,
      impossible_pair)의 조건은 그 칸의 조건 행이 하나도 성립하지 않는 것이다.

갱신 묶음의 새 값은 모두 이전 상태로 셈하고(8절 "한 행의 식은 모두 이전 값을 읽습니다"), 같은 필드에 여러
번 닿는 늘림과 줄임은 더한다(결정 114). 지금 문법의 0 아래로 내려가지 않는 검사는 지금처럼 더하는 차례대로
본다(model.Model._step).

펼친 꼴을 보는 명령은 expand.py 의 expand 다(결정 106의 4, 2단계의 마).
"""
from collections import namedtuple

Cond = namedtuple("Cond", "states events guard guard_text")
Emit = namedtuple("Emit", "event foreach args values named", defaults=(False,))
Update = namedtuple("Update", "entity field op target amount via text foreach", defaults=(None,))
Transition = namedtuple("Transition", "id kind cond updates emits next line form binds", defaults=(1, None))
End = namedtuple("End", "id kind cond since handler line")

EACH = ("each",)        # Emit.args 의 값의 식: foreach 의 지금 원소
LINE = "line"           # 지금 문법의 'per line' 이 목록의 원소에 붙이는 이름


def impossible_pair(entries):
    """한 칸의 항목들 entries 가 조건 행들과 impossible since 행 하나의 짝이면 그 impossible 행(End), 아니면 None(결정 263,
    2단계의 다). 짝인 impossible 행은 그 칸의 조건 행이 하나도 성립하지 않는 경우를 맡는다(model.Model._step). 가장 좁은
    꼴이다. 조건이 없는 행(any), ignored 행이나 handled by 행이 섞이거나 impossible 행이 둘 이상이면 짝이 아니고, 닫힘 검사는
    지금처럼 겹침이다."""
    ends = [x for x in entries if x.kind != "transition"]
    trans = [x for x in entries if x.kind == "transition"]
    if len(ends) == 1 and ends[0].kind == "impossible" and trans and all(t.cond.guard is not None for t in trans):
        return ends[0]
    return None


class Core:
    """기능 하나를 펼친 꼴. entries 는 표의 행 차례이고, cells 는 (상태, 사건) → 그 칸의 항목들(행 차례)이다."""

    def __init__(self, subject, state_field, var, entries):
        self.subject, self.state_field, self.var = subject, state_field, var
        self.entries = list(entries)
        self._index()

    def _index(self):
        self.transitions = [x for x in self.entries if isinstance(x, Transition)]
        self.ends = [x for x in self.entries if isinstance(x, End)]
        self.cells = {}
        for x in self.entries:
            for s in x.cond.states:
                for e in x.cond.events:
                    self.cells.setdefault((s, e), []).append(x)

    def replace(self, old, new):
        """항목 old 를 new 로 바꾼다(시험이 펼친 꼴을 고쳐 판정이 그것을 따르는지 볼 때 쓴다)."""
        self.entries = [new if x is old else x for x in self.entries]
        self._index()


def expand(feat, vocab):
    """기능 feat 의 생애 주기 표를 펼친다. vocab 은 syntax.bind_subject 를 거친 어휘다.

    어휘에 없는 상태, 받지 않는 사건 따위는 닫힘 검사(closure)가 보고하므로 여기서는 멈추지 않고 그대로 펼친다."""
    subj = vocab.entities.get(vocab.subject)
    lst = subj.list_field() if subj else None
    item_fields = []
    if lst:
        item_fields = [nm for nm, _ in vocab.entities[subj.spec(lst)[1]].fields]
    var = vocab.subject_var
    entries = []
    for r in feat.rows:
        cond = Cond(tuple(r["in"]), tuple(r["on"]), r["guard"], r["guard_text"])
        line = r.get("line")
        form = r.get("form", 1)
        if r["kind"] == "transition" and form == 2:
            entries.append(expand_new(r, cond, vocab, var, line))
        elif r["kind"] == "transition":
            emits, updates = [], []
            for name, per in r["emits"]:
                emit, update = expand_emit(name, per, vocab, var, lst, item_fields, len(emits))
                emits.append(emit)
                if update is not None:
                    updates.append(update)
            entries.append(Transition(r["id"], "transition", cond, tuple(updates), tuple(emits), r["next"], line))
        elif r["kind"] == "ignored":
            entries.append(Transition(r["id"], "ignored", cond, (), (), None, line, form))
        else:
            entries.append(End(r["id"], r["kind"], cond, tuple(r["since"]), r["handler"], line))
    return Core(vocab.subject, vocab.state_field, var, entries)


def expand_emit(name, per, vocab, var, lst, item_fields, at):
    """emits 칸의 한 자리를 내보냄 하나와, 어휘의 effect: 가 있으면 갱신 하나로 펼친다.

    지금 문법의 이름의 묶음: 사건 선언의 첫 인자는 대상, 줄마다 내보내면 둘째 인자와 'line' 은 그 줄이다
    (지금까지 model 의 걸음이 하던 것과 같은 차례로 묶는다)."""
    decl = vocab.events.get(name, {})
    params = decl.get("params", [])
    args = {}           # 같은 이름이 둘이면 나중 것이 이긴다(지금까지의 걸음과 같다)
    if params:
        args[params[0]] = ("var", var)
    if per:
        args[LINE] = EACH
        if len(params) > 1:
            args[params[1]] = EACH
    values = tuple((f, ("field", ("var", LINE), f)) for f in item_fields) if per else ()
    emit = Emit(name, (LINE, lst) if per else None, tuple(args.items()), values)
    eff = decl.get("effect")
    if not eff:
        return emit, None
    op = "+" if eff["sign"] > 0 else "-"
    return emit, Update(eff.get("kind"), eff["field"], op, eff["target"], eff["amount"], at, eff["text"])


def effect_update(vocab, event, via=None):
    """사건 event 에 어휘의 effect: 가 있으면 그 갱신, 없으면 None. via 는 그것을 낳은 내보냄의 자리다. 표의 행이 내보내지 않는 사건은 None 이다
    (monitor 가 넘긴 칸 뒤의 출력을 읽을 때, 결정 465)."""
    eff = vocab.events.get(event, {}).get("effect")
    if not eff:
        return None
    return Update(eff.get("kind"), eff["field"], "+" if eff["sign"] > 0 else "-", eff["target"], eff["amount"], via, eff["text"])


def expand_new(r, cond, vocab, var, line):
    """새 꼴의 행(7칸 행과 reactions 표의 행, C-37 라)을 전이 하나로 펼친다. does 칸의 갱신이 먼저이고, 내보낸 사건마다
    어휘의 효과가 뒤따른다. 이름의 묶음은 syntax 의 check_rows 가 풀어 둔 대로다(내보냄의 entities 와 values)."""
    updates = [Update(vocab.subject, u["field"], u["op"], ("var", var), u["amount"], None, u["text"], u["foreach"])
               for u in r["does"]]
    emits = []
    for s in r["sends"]:
        values = tuple((a["name"], a["expr"]) for a in s.get("values", []))
        emits.append(Emit(s["event"], s["foreach"], tuple(s.get("entities", [])), values, True))
        u = effect_update(vocab, s["event"], len(emits) - 1)
        if u is not None:
            updates.append(u)
    if "binds" in r:
        binds = tuple(r["binds"])
    else:
        from .table import row_values
        binds = tuple(row_values(vocab, r)[0])
    return Transition(r["id"], "transition", cond, tuple(updates), tuple(emits), r["next"], line, 2, binds)
