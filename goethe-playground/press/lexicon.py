"""도메인별 어휘 정리(PG-15)의 재료. 어휘 파일 하나에서 엔티티와 필드, 사건, 낱말의 정의를 뽑는다.

무엇이 엔티티이고 필드이고 사건이고 정의인지는 검사기의 파서(goethe_lang/syntax.py 의 parse_vocab)가 정한다
(goethe-lang/docs/decisions.md 의 결정 66의 바). 검사기는 고치지 않는다. 이 모듈은 파서가 읽은 것을 그 파서가 읽은
원문의 줄(syntax.read_lines: 주석을 지우고 줄 끝 공백을 지운 줄)에서 찾아, 보일 글만 가져온다.

  - 엔티티와 필드: 이름은 파서의 것이다. 필드의 타입은 파서가 종류로만 남기므로(Count 인지 Sku 인지, 쉼표 뒤의
    제약은 남지 않는다) 그 필드의 줄에서 첫 ':' 뒤의 글을 그대로 가져온다.
  - 낱말의 정의: 파서가 읽은 식을 다시 찍지 않고 원문 그대로 보인다(결정 66의 바). 정의의 머리줄(파서가 적은 줄 번호)부터
    그 선언 묶음의 끝까지의 줄이다.
  - 사건: 이름, 인자, 효과의 글(effect: 뒤)은 모두 파서가 읽은 글이다. 인자는 사건이 가리키는 엔티티(booking)와 이름 붙은
    값(n: Count)이고, 머리줄에 적은 차례다.

선언 묶음의 경계(줄의 맨 앞에서 시작하는 줄이 선언의 머리이고 들여쓴 줄이 그 내용이다)는 파서의 것과 같다. 찾은 글이
파서가 읽은 것과 다르면 멈춘다. 필드의 이름과 차례가 다를 때, 사건의 머리줄이 파서가 읽은 인자로 지은 글과 다를 때, 파서가 버린 글(머리줄의 ')' 뒤에서 ':' 로 시작하지 않는
글, 'is' 앞의 줄, since 뒤에 이어 쓴 줄 따위)이 정의의 묶음에 있을 때, 같은 이름의 엔티티, 정의, 사건 선언이 둘일 때(파서는 뒤의 것으로
앞의 것을 덮는다)다.
그래서 원문을 읽는 규칙은 파서에만 있고, 이 모듈은 파서와 어긋나는 글을 쪽에 싣지 않는다(설계 8.3절).

주석(-- 뒤)은 검사기가 읽지 않으므로 싣지 않는다. 쓰는 쪽(press/build.py)이 검사기를 sys.path 에 둔다.
"""


class LexiconError(Exception):
    """어휘를 읽지 못했거나, 원문에서 찾은 글이 파서가 읽은 것과 다르다. line 은 원문의 줄 번호(모르면 None)다."""

    def __init__(self, what, line=None):
        super().__init__(what)
        self.what, self.line = what, line


def _blocks(lines):
    """{머리줄 번호: 그 선언 묶음의 줄들(머리줄 포함, 빈 줄 뺌)}. 파서(parse_vocab)가 묶는 규칙과 같다."""
    out, cur = {}, None
    for ln in lines:
        if not ln.strip():
            continue
        if not ln[0].isspace():
            cur = [ln]
            out[ln.no] = cur
        elif cur is not None:
            cur.append(ln)
    return out


def _parse(path):
    from goethe_lang import syntax
    from goethe_lang.errors import GoetheError
    try:
        vocab = syntax.parse_vocab(path)
    except GoetheError as e:
        d = e.diagnostics[0]
        raise LexiconError(f"검사기가 어휘를 읽지 못합니다: {d.message}", (d.at or {}).get("line"))
    except Exception as e:  # noqa: BLE001  메시지를 달지 못한 검사기의 예외
        raise LexiconError(f"검사기가 어휘를 읽다가 멈췄습니다 ({type(e).__name__})")
    return vocab, syntax.read_lines(path)


def _words(s):
    return " ".join(s.split())


def _params(d, head):
    """정의의 매개변수를 파서가 읽은 대로 적는다. 새 꼴(grammar: 2)은 매개변수에 타입을 적을 수 있다(p: T. C-37 다).
    파서는 타입을 적은 매개변수와 이름으로 엔티티를 찾은 매개변수를 같은 ptypes 에 남기므로, 원문의 그 자리에 ':'
    이 있을 때만 파서가 읽은 타입을 붙인다. 원문의 타입이 파서가 읽은 것과 다르면 머리줄의 대조가 멈춘다."""
    ptypes = d.get("ptypes") or {}
    inside = "".join(head.split()).partition("(")[2].partition(")")[0]
    written = inside.split(",") if inside else []
    out = []
    for k, p in enumerate(d["params"]):
        typed = k < len(written) and ":" in written[k] and ptypes.get(p)
        out.append(f"{p}: {ptypes[p]}" if typed else p)
    return out


def _event_params(name, d, head):
    """사건의 인자를 머리줄에 적은 차례로 돌려준다. 파서는 사건이 가리키는 엔티티(params)와 이름 붙은 값(values. 새 꼴의
    'n: Count'. C-37 다)을 따로 남긴다. 머리줄의 인자마다 둘 가운데 다음 것을 짝지어 파서의 글로 적고, 그렇게 지은 머리줄이
    원문과 다르면(짝이 없거나, 남았거나, 괄호 뒤에 읽지 않은 글이 있으면) 멈춘다."""
    ents, vals = list(d["params"]), [f"{v['name']}: {v['type']}" for v in d.get("values") or []]
    flat = "".join(head.split())
    inside = flat.partition("(")[2].partition(")")[0]
    out = []
    for piece in inside.split(",") if inside else []:
        rest = vals if ":" in piece else ents
        out.append(rest.pop(0) if rest else "")
    want = f"event{name}" + (f"({','.join(out)})" if "(" in flat else "")
    if ents or vals or flat != "".join(want.split()):
        raise LexiconError(f"사건 {name} 의 머리줄이 검사기가 읽은 인자"
                           f"({', '.join(list(d['params']) + [v['name'] for v in d.get('values') or []]) or '없음'})와 다릅니다", d["line"])
    return out


def _same_count(kind, word, heads, read):
    """머리줄이 word 로 시작하는 선언의 수와 파서가 읽은 수가 같은지 본다. 이름이 겹치면 파서는 뒤의 것으로 앞의 것을 덮는다."""
    if heads != read:
        raise LexiconError(f"어휘 파일의 {word} 선언 {heads}개를 검사기가 {kind} {read}개로 읽었습니다"
                           f"(이름이 겹치는 {word} 선언은 뒤의 것이 앞의 것을 덮으므로 쪽에 하나씩 싣지 못합니다)")


def extract(path):
    """어휘 파일 하나를 읽어 쪽에 실을 것을 돌려준다.

    {"name": 어휘 이름,
     "entities": [{"name", "line", "fields": [{"name", "type"}]}],
     "events": [{"name", "params": ["booking", "n: Count", ...], "effect": 효과의 글 또는 None}],
     "defines": [{"name", "line", "lines": [원문의 줄, ...]}]}
    차례는 모두 파서가 읽은 차례(어휘 파일의 차례)다.
    """
    vocab, lines = _parse(path)
    if vocab.name is None:
        raise LexiconError("검사기가 어휘의 이름을 읽지 못했습니다(첫 줄이 vocabulary <이름> 이어야 합니다)", 1)
    blocks = _blocks(lines)
    _same_count("엔티티", "entity", sum(1 for b in blocks.values() if b[0].startswith("entity")), len(vocab.entities))
    entities = []
    for ent in vocab.entities.values():
        heads = [no for no, b in blocks.items() if b[0].split()[:2] == ["entity", ent.name]]
        if len(heads) != 1:
            raise LexiconError(f"엔티티 {ent.name} 의 선언을 {len(heads)}개 찾았습니다 (하나여야 합니다)",
                               heads[1] if len(heads) > 1 else None)
        fields = []
        for ln in blocks[heads[0]][1:]:
            name, _colon, ty = ln.partition(":")   # 파서도 필드의 줄을 첫 ':' 에서 가른다
            fields.append({"name": name.strip(), "type": ty.strip()})
        got = [f["name"] for f in fields]
        want = [nm for nm, _sp in ent.fields]
        if got != want:
            raise LexiconError(f"엔티티 {ent.name} 의 필드 줄이 검사기가 읽은 필드({', '.join(want) or '없음'})와 "
                               f"다릅니다({', '.join(got) or '없음'})", heads[0])
        entities.append({"name": ent.name, "line": heads[0], "fields": fields})
    defines = []
    for name, d in vocab.defines.items():
        block = blocks.get(d["line"])
        if not block or block[0].strip() != d["head"]:
            raise LexiconError(f"정의 {name} 의 머리줄이 검사기가 읽은 줄과 다릅니다", d["line"])
        # 보이는 줄이 모두 파서가 읽은 글인지 본다. 파서가 읽은 조각(이름, 인자와 그 타입, 결과 타입, 본문, 근거)으로 지은 글이
        # 묶음의 글과 같아야 한다(띄어쓰기는 가리지 않음). 머리줄의 ')' 뒤에서 ': ' 로 시작하지 않는 글, 'is' 앞의 줄,
        # since 뒤에 이어 쓴 줄, since 가 둘인 정의처럼 파서가 버린 글이 있으면 쪽이 검사기와 다른 것을 보이게 되므로 멈춘다
        # 새 꼴은 매개변수가 없으면 괄호를 빼도 된다(결정 158). 파서처럼 이름 바로 뒤에 '(' 가 있을 때 괄호를 적고, 파서가
        # 매개변수를 읽었으면 늘 적는다(괄호 없는 원문과는 대조에서 멈춘다)
        opened = "".join(block[0].split()).startswith(f"define{name}(")
        args = f"({', '.join(_params(d, block[0]))})" if opened or d["params"] else ""
        head = f"define {name}{args}" + (f" : {d['result']}" if d["result"] else "")
        if "".join(block[0].split()) != "".join(head.split()):
            raise LexiconError(f"정의 {name} 의 머리줄에 검사기가 읽지 않은 글이 있습니다(검사기가 읽은 것: {head!r})", d["line"])
        body = "is " + d["text"]
        reads = [body] if d["since"] is None else [body + " since " + d["since"], "since " + d["since"] + " " + body]
        if _words(" ".join(block[1:])) not in [_words(r) for r in reads]:
            raise LexiconError(f"정의 {name} 에 검사기가 읽지 않은 줄이 있습니다(검사기가 읽은 것: {_words(reads[0])!r})", d["line"])
        defines.append({"name": name, "line": d["line"], "lines": [str(ln) for ln in block]})
    _same_count("정의", "define", sum(1 for b in blocks.values() if b[0].startswith("define")), len(vocab.defines))
    _same_count("사건", "event", sum(1 for b in blocks.values() if b[0].startswith("event")), len(vocab.events))
    events = [{"name": name, "params": _event_params(name, d, blocks[d["line"]][0] if d["line"] in blocks else ""),
               "effect": str(d["effect"]["text"]) if d["effect"] else None}
              for name, d in vocab.events.items()]
    return {"name": vocab.name, "entities": entities, "events": events, "defines": defines}
