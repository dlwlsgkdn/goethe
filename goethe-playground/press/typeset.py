"""조판기: 검사기의 파서가 읽은 진술과 구조화된 결과 → 도판의 HTML 조각 (설계 3.3절, 3.4절. 10절 3단계).

빌드(네이티브 CPython)와, 살아 있는 도판을 맡을 워커(Pyodide)가 같은 이 파일을 쓴다(설계 8.1절 "공용").
그래서 표준 라이브러리만 쓰고, 파일을 읽지 않고, 검사기를 부르지 않는다. 재료는 부르는 쪽이 넘긴다.

  feat     goethe.load() 가 돌려준 기능의 진술. rows(행의 사전), section_lines(절 머리의 줄)를 읽는다
  result   goethe.run(["check", …]) 의 결과(--json 이 찍는 사전). diagnostics 의 location 으로 자리를 정한다
  text     goethe.render(result): CLI 가 표준 출력에 찍는 글. 교정지에 글자 그대로 싣는다

만드는 것 (3단계):
  lifecycle_table   lifecycle 절을 상태별로 묶은 괘선 표. in 칸을 묶음 머리로 올리고, # 을 왼쪽 여백에
                    내어 걸고, on 과 emits 는 쉼표 뒤에서 줄을 바꾼다. 행 아래에 그 행에 걸린 결과를 편다.
                    빈칸(empty-cell)은 그 상태 묶음 끝의 점선 빈 행이다
  verdict_line      판정 줄: 결과와 라벨별 개수("결과: 실패 · 오류 3 · 충돌 1"). 개수는 교정지의 그 줄로 잇는다
  outside_line      "이 도판 밖": 도판이 보이지 않는 절에 걸린 결과의 절 이름과 문장 번호
  proof_sheet       교정지. 줄마다 블록으로 싸고 textContent 는 text 와 같다. base 를 주면 줄 단위로 견줘
                    달라진 줄에 표시(class chg)를 단다

조판의 원칙 셋(설계 3.2절)을 지킨다. 낱말을 바꾸지 않는다(row_cells 가 짓는 칸의 낱말은 빌드가 원문의 칸과
견준다). 행의 순서를 바꾸지 않는다. 조판은 파서가 읽은 결과의 함수다. 검사 논리는 없다(설계 8.3절).
시나리오의 글만 검사기의 goethe_lang.fmt.fmt_trace 를 빌려 쓴다(교정지와 같은 글이 되게).
"""
import difflib
import html
import re
import unicodedata

MONO_PX = 7          # 14px 고정폭의 반각 폭 (설계 3.3절). 열 폭을 px 로 고정하는 데 쓴다
CELL_GAP_PX = 12     # 칸 사이 (설계 3.3절)
SPOT = ("오류", "충돌", "발견", "약화", "미달")   # 별색을 주는 라벨 낱말 (설계 3.2절 "별색의 뜻")
LABEL_LINE = re.compile(r"^(\s*)(" + "|".join(SPOT) + r")(:?\s)")


def esc(s):
    return html.escape(str(s), quote=True)


def code(s):
    return f'<code lang="en" translate="no">{esc(s)}</code>'


def width(s):
    """고정폭에서의 칸 수. 한글처럼 넓은 글자는 2칸이다(Goethe Mono 는 한글 1 = 영문 2)."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in s)


# ───────────────────────── 행의 칸 ─────────────────────────


def row_cells(row):
    """파서가 읽은 행 하나의 칸. {"on": [조각], "when": 글, "next": 글, "emits": [조각]} 이거나,
    네 칸짜리 행이면 {"on": [조각], "end": 글} 이다. 조각은 쉼표 뒤에서 나눈 것이고 쉼표는 앞 조각에 남는다.

    낱말은 원문의 칸과 같아야 한다. 빌드가 원문의 칸과 견주고(press/build.py 의 check_words), 다르면 멈춘다.
    """
    on = commas(row["on"])
    kind = row["kind"]
    if kind == "ignored":
        return {"on": on, "end": "ignored"}
    if kind == "impossible":
        return {"on": on, "end": "impossible since " + ", ".join(row["since"])}
    if kind == "handled":
        return {"on": on, "end": "handled by " + str(row["handler"])}
    emits = [name + (" per line" if per_line else "") for name, per_line in row["emits"]] or ["nothing"]
    return {"on": on, "when": row["guard_text"], "next": row["next"], "emits": commas(emits)}


def commas(items):
    return [t + ("," if k < len(items) - 1 else "") for k, t in enumerate(items)]


def cell_words(cells):
    """칸의 낱말을 원문의 칸 차례(on, when, next, emits 또는 on, 끝말)로 늘어놓는다. 빌드의 대조가 쓴다."""
    if "end" in cells:
        return [" ".join(cells["on"]), cells["end"]]
    return [" ".join(cells["on"]), cells["when"], cells["next"], " ".join(cells["emits"])]


def column_px(rows):
    """on, when, next, emits 의 열 폭(px). 빌드가 센 글자 수로 고정한다(설계 3.3절, table-layout: fixed).

    네 칸짜리 행의 끝말은 when~emits 세 칸을 합친 자리에 들어야 한다. 모자라면 emits 를 넓힌다."""
    cols = {"on": 1, "when": 1, "next": 1, "emits": 1}
    ends = [1]
    for r in rows:
        c = row_cells(r)
        cols["on"] = max([cols["on"]] + [width(t) for t in c["on"]])
        if "end" in c:
            ends.append(width(c["end"]))
            continue
        cols["when"] = max(cols["when"], width(c["when"]))
        cols["next"] = max(cols["next"], width(str(c["next"])))
        cols["emits"] = max([cols["emits"]] + [width(t) for t in c["emits"]])
    px = {k: v * MONO_PX + (CELL_GAP_PX if k != "emits" else 0) for k, v in cols.items()}
    need = max(ends) * MONO_PX - (px["when"] + px["next"] + px["emits"])
    if need > 0:
        px["emits"] += need
    return px


def groups(rows):
    """in 칸이 바뀌는 자리마다 묶음을 나눈다. 행을 다시 정렬하지 않는다(설계 3.2절 조판 원칙 2)."""
    out = []
    for r in rows:
        head = ", ".join(r["in"])
        if not out or out[-1][0] != head:
            out.append((head, []))
        out[-1][1].append(r)
    return out


# ───────────────────────── 결과의 자리 ─────────────────────────


def located(result, part):
    """결과의 진단을 자리별로 나눈다. (행 번호 → 진단, 빈칸 (상태, 사건) → 진단, 절 머리 → 진단, 도판 밖) 이다.

    자리는 진단의 location 이 정한다(구조화된 결과의 ref. 설계 3.4절). 그 절(part)의 진단이면 행 아래나 빈칸이나
    절 머리에 두고, 다른 절이면 "이 도판 밖"으로 모은다. 명령을 멈춘 진단(errors)은 표가 아니라 원문에 붙으므로
    여기에 들지 않는다.
    """
    by_row, by_cell, head, away = {}, {}, [], []
    stopped = result.get("errors") or []
    for d in result.get("diagnostics") or []:
        if d in stopped:
            continue
        loc = d.get("location") or {}
        if loc.get("section") != part:
            if loc.get("section"):
                away.append(d)
            continue
        params = d.get("params") or {}
        if loc.get("row") is not None:
            by_row.setdefault(str(loc["row"]), []).append(d)
        elif d.get("code") in ("empty-cell", "empty-cell-reached") and "state" in params and "event" in params:
            by_cell.setdefault((params["state"], params["event"]), []).append(d)
        else:
            head.append(d)
    return by_row, by_cell, head, away


def proof_lines(text):
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def printed_as(d, line):
    """교정지의 줄 line 이 진단 d 를 찍은 줄인가. 검사기가 찍는 꼴 셋과 글자까지 맞춰 본다.

      '  <라벨>  <문장>'          닫힘의 문제, 참고, 예시의 충돌 따위
      '  <라벨>  [<누가>] <문장>'  탐색의 문제(who 가 있음)
      '<라벨>: <자리><문장>'       명령을 멈춘 오류와 맨 앞의 주의
    """
    label, msg, who = d.get("label") or "", d.get("message") or "", d.get("who")
    if not label or not msg:
        return False
    s = line.strip()
    if s == f"{label}  {msg}" or (who is not None and s == f"{label}  [{who}] {msg}"):
        return True
    return line.startswith(f"{label}: ") and line.endswith(msg)


def proof_map(result, lines):
    """진단마다 교정지에 찍힌 줄의 번호(0부터). {id(진단): 줄} 이고 찾지 못한 진단은 들지 않는다.

    검사기는 진단을 결과의 diagnostics 차례대로 찍으므로, 앞 진단의 줄 뒤에서 차례로 찾는다. 같은 문장이 둘
    이상인 진단(행마다의 '공허함' 따위)도 제 줄을 얻는다. 차례로 찾지 못하면 처음부터 한 번 더 찾는다.
    """
    where, cursor = {}, 0
    for d in result.get("diagnostics") or []:
        k = next((k for k in range(cursor, len(lines)) if printed_as(d, lines[k])), None)
        if k is not None:
            cursor = k + 1
        else:
            k = next((k for k in range(len(lines)) if printed_as(d, lines[k])), None)
        if k is not None:
            where[id(d)] = k
    return where


def proof_line_of(d, result, text):
    """진단 d(result 의 diagnostics 가운데 하나)가 교정지에 찍힌 줄의 번호(0부터). 없으면 None."""
    return proof_map(result, proof_lines(text)).get(id(d))


def scenario(d):
    """탐색이 낸 문제의 시나리오. 교정지의 '시나리오: …' 줄과 같은 글이다(check 의 [2/4])."""
    if d.get("who") is None or d.get("trace") is None:
        return None
    from goethe_lang.fmt import fmt_trace   # 검사기의 글을 그대로 쓴다. 부르는 쪽이 검사기를 sys.path 에 둔다
    return "시나리오: " + fmt_trace(d["trace"])


def note_html(d, fig, where):
    """행이나 문장 바로 아래에 판면 폭으로 펴는 결과 한 건(설계 3.4절 2). 라벨 낱말을 늘 같이 적는다."""
    label = d.get("label") or ""
    spot = label in SPOT
    k = where.get(id(d))
    lab = f'<span class="lab{" spot" if spot else ""}">{esc(label)}</span>'
    if k is not None:
        lab = f'<a href="#{fig}-p{k + 1}">{lab}</a>'
    out = f'<p class="msg">{lab} {esc(d.get("message") or "")}</p>'
    sc = scenario(d)
    if sc:
        out += f'<p class="trace">{esc(sc)}</p>'
    return out


def notes_row(ds, fig, where):
    """행 아래의 결과를 담는 행. 검사기의 문장은 한국어이므로 lang="ko" 다(표는 lang="en")."""
    if not ds:
        return ""
    return ('<tr class="res"><td></td><td colspan="4" lang="ko">'
            + "".join(note_html(d, fig, where) for d in ds) + "</td></tr>")


# ───────────────────────── 표 ─────────────────────────


def lifecycle_table(feat, result, text, fig):
    """lifecycle 절의 조판(설계 3.3절). feat 의 행을 상태별로 묶은 괘선 표와, 행 아래의 결과다.

    fig 는 도판의 id(예: fig-5-1)이고, 행의 id 는 <fig>-r<행 번호>, 교정지 줄의 id 는 <fig>-p<줄 번호> 다.
    """
    rows = feat.rows
    where = proof_map(result, proof_lines(text))
    by_row, by_cell, head, _away = located(result, "lifecycle")
    px = column_px(rows)
    hang = 4 * MONO_PX + CELL_GAP_PX
    total = hang + sum(px.values())
    subject = ".".join(feat.subject) if getattr(feat, "subject", None) else ""
    resting = ", ".join(getattr(feat, "resting", None) or [])
    # 캡션은 절의 머리줄이다. 낱말 사이에 글을 더하지 않고 resting 을 떼어 놓는 것은 CSS 다(조판 원칙 1)
    cap = esc(f"lifecycle {subject}".rstrip()) + (f' <span class="rest">resting: {esc(resting)}</span>' if resting else "")
    out = [f'<table class="lc" lang="en" translate="no" style="width:{total}px">',
           f'<caption>{cap}</caption>',
           f'<colgroup><col style="width:{hang}px">' + "".join(f'<col style="width:{px[k]}px">' for k in px) + "</colgroup>",
           '<thead><tr><th scope="col" class="no">#</th><th scope="col">on</th><th scope="col">when</th>'
           '<th scope="col">next</th><th scope="col">emits</th></tr></thead>']
    if head:
        out.append('<tbody class="sec">' + notes_row(head, fig, where) + "</tbody>")
    seen_cells = set()
    for state, rs in groups(rows):
        out.append(f'<tbody data-in="{esc(state)}"><tr class="grp"><td></td>'
                   f'<th scope="rowgroup" colspan="4">{esc(state)}</th></tr>')
        for r in rs:
            c = row_cells(r)
            on = "<br>".join(esc(t) for t in c["on"])
            attrs = f'id="{fig}-r{esc(r["id"])}" data-row="{esc(r["id"])}"'
            if r.get("line") is not None:
                attrs += f' data-line="{r["line"]}"'
            if "end" in c:
                cells = f'<td>{on}</td><td colspan="3" class="end">{esc(c["end"])}</td>'
            else:
                cells = (f'<td>{on}</td><td>{esc(c["when"])}</td><td>{esc(c["next"])}</td>'
                         f'<td>{"<br>".join(esc(t) for t in c["emits"])}</td>')
            out.append(f'<tr {attrs}><th scope="row" class="no">{esc(r["id"])}</th>{cells}</tr>')
            out.append(notes_row(by_row.get(str(r["id"]), []), fig, where))
        # 빈칸은 그 상태 묶음 끝의 점선 빈 행이다. 어디가 빠졌는지는 원문이 말하지 않으므로 묶음 끝에 둔다
        for (st, ev), ds in by_cell.items():
            if st in [s.strip() for s in state.split(",")] and (st, ev) not in seen_cells:
                seen_cells.add((st, ev))
                out.append(empty_row(st, ev, ds, fig, where))
        out.append("</tbody>")
    # 행이 하나도 없는 상태의 빈칸은 표 끝에 그 상태의 묶음 하나를 두고 모은다
    rest = {}
    for (st, ev), ds in by_cell.items():
        if (st, ev) not in seen_cells:
            rest.setdefault(st, []).append(empty_row(st, ev, ds, fig, where))
    for st, empties in rest.items():
        out.append(f'<tbody data-in="{esc(st)}"><tr class="grp"><td></td>'
                   f'<th scope="rowgroup" colspan="4">{esc(st)}</th></tr>' + "".join(empties) + "</tbody>")
    out.append("</table>")
    return "".join(out)


def empty_row(state, event, ds, fig, where):
    """빈칸의 점선 빈 행(설계 3.4절 2). 사건 칸에 그 사건을 적고 나머지 칸은 비운다."""
    return (f'<tr class="empty" data-cell="{esc(state)} {esc(event)}"><th scope="row" class="no"></th>'
            f'<td>{esc(event)}</td><td></td><td></td><td></td></tr>' + notes_row(ds, fig, where))


# ───────────────────────── 판정 줄과 도판 밖 ─────────────────────────


WORD = {"pass": "통과", "fail": "실패"}


def verdict_line(result, text, fig):
    """판정 줄(설계 3.4절 1). 결과와 라벨별 개수이고, 개수마다 교정지의 첫 그 줄로 잇는다.

    결과의 낱말은 구조화된 결과의 summary 에서 얻는다. 명령이 멈췄으면(종료 2) 교정지의 첫 '오류:' 줄을 그대로 싣는다.
    """
    lines = proof_lines(text)
    summary = result.get("summary") or {}
    if result.get("exit") == 3:
        return '<p class="verdict" role="status"><span class="lab spot">결과: 검사기가 멈췄습니다</span></p>'
    if summary.get("result") not in WORD:
        first = next((ln for ln in lines if ln.startswith("오류: ")), "결과: 종료 코드 " + str(result.get("exit")))
        return f'<p class="verdict" role="status"><span class="lab spot">{esc(first)}</span></p>'
    word = WORD[summary["result"]]
    where = proof_map(result, lines)
    # 별색은 고치라는 곳(라벨 낱말과 그 개수)에만 준다. 결과의 낱말은 먹이다(설계 3.2절 "별색의 뜻")
    parts = [f'<span class="lab">결과: {esc(word)}</span>']
    for label in ("오류", "충돌"):
        ds = [d for d in result.get("diagnostics") or [] if d.get("label") == label]
        piece = f'<span class="lab{" spot" if ds else ""}">{label} {len(ds)}</span>'
        k = min((where[id(d)] for d in ds if id(d) in where), default=None)
        if k is not None:
            piece = f'<a href="#{fig}-p{k + 1}">{piece}</a>'
        parts.append(piece)
    return '<p class="verdict" role="status">' + " · ".join(parts) + "</p>"


def outside_line(result, text, fig, part):
    """도판 밖의 절에 걸린 결과(설계 3.4절 3). "이 도판 밖: observes, examples E2" 꼴이다. 없으면 빈 글."""
    where = proof_map(result, proof_lines(text))
    *_, away = located(result, part)
    seen, items = set(), []
    for d in away:
        if d.get("severity") == "note":
            continue
        loc = d["location"]
        name = loc["section"] + (f" {loc['statement']}" if loc.get("statement") else "")
        if name in seen:
            continue
        seen.add(name)
        k = where.get(id(d))
        items.append(f'<a href="#{fig}-p{k + 1}">{code(name)}</a>' if k is not None else code(name))
    if not items:
        return ""
    return '<p class="away">이 도판 밖: ' + ", ".join(items) + "</p>"


# ───────────────────────── 교정지 ─────────────────────────


def changed_lines(text, base):
    """text 의 줄 가운데 base 와 견줘 달라진 줄의 번호(0부터) 집합. 줄 단위로 견준다(설계 3.4절 4)."""
    a, b = proof_lines(base), proof_lines(text)
    out = set()
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            out.update(range(j1, j2))
    return out


HANG_HEAD = re.compile(r"^\s*(?:(?:통과|오류|충돌|참고|주의|발견|약화|미달|⇒)\s+)?")


def hang_of(line):
    """줄이 접힐 때 이어진 줄을 내어쓸 칸 수. 줄 머리의 공백과 라벨 낱말(또는 ⇒) 뒤, 곧 그 줄의 글이 시작하는
    칸이다. 그런 머리가 없는 줄은 2칸이다."""
    return max(2, width(HANG_HEAD.match(line).group(0)))


def proof_sheet(text, fig, base=None):
    """교정지(설계 3.3절, 3.4절 4). 검사기의 출력 전문을 글자 그대로 싣는다.

    줄마다 블록(span.pl)으로 싸고 줄바꿈 글자를 DOM 에 그대로 두어 pre 의 textContent 가 text 와 같다.
    꾸밈은 줄 머리의 라벨 낱말에 별색을 주는 것 하나뿐이다. 접힌 줄은 그 줄의 글이 시작하는 칸으로 내어쓴다(--h). base(인쇄 상태의 글, 작업실에서는 직전 판)를 주면
    달라진 줄에 class chg 를 단다(먹색 세로줄). 인쇄 상태에서는 base 가 없다.
    """
    chg = changed_lines(text, base) if base is not None else set()
    lines = proof_lines(text)
    out = []
    for k, line in enumerate(lines):
        m = LABEL_LINE.match(line)
        body = (esc(m.group(1)) + f'<span class="lab spot">{esc(m.group(2))}</span>' + esc(line[m.end(2):])
                if m else esc(line))
        cls = "pl chg" if k in chg else "pl"
        h = hang_of(line)
        style = "" if h == 2 else f' style="--h:{h}ch"'
        nl = "\n" if k < len(lines) - 1 or text.endswith("\n") else ""
        out.append(f'<span class="{cls}" id="{fig}-p{k + 1}"{style}>{body}{nl}</span>')
    return f'<pre class="out" id="{fig}-proof">' + "".join(out) + "</pre>"
