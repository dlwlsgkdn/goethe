"""조판기: 검사기의 파서가 읽은 진술과 구조화된 결과 → 도판의 HTML 조각 (설계 3.3절, 3.4절. 10절 3단계).

빌드(네이티브 CPython)와, 살아 있는 도판을 맡을 워커(Pyodide)가 같은 이 파일을 쓴다(설계 8.1절 "공용").
그래서 표준 라이브러리만 쓰고, 파일을 읽지 않고, 검사기를 부르지 않는다. 재료는 부르는 쪽이 넘긴다.

  feat     goethe.load() 가 돌려준 기능의 진술. rows(행의 사전), section_lines(절 머리의 줄), 표 밖의 문장을 읽는다
  result   goethe.run([명령, …]) 의 결과(--json 이 찍는 사전). diagnostics 의 location(ref)으로 자리를 정한다
  text     goethe.render(result): CLI 가 표준 출력에 찍는 글. 교정지에 글자 그대로 싣는다

만드는 것 (3단계):
  lifecycle_table   lifecycle 절을 상태별로 묶은 괘선 표. in 칸을 묶음 머리로 올리고, # 을 왼쪽 여백에
                    내어 걸고, on 과 emits 는 쉼표 뒤에서 줄을 바꾼다. 행 아래에 그 행에 걸린 결과를 편다.
                    빈칸(empty-cell)은 그 상태 묶음 끝의 점선 빈 행이다. 새 꼴(grammar: 2)의 7칸 표는 next 와
                    emits 사이에 does 칸을 두고, does 는 세미콜론 뒤에서 줄을 바꾼다(C-37 사). 칸의 합이 판면을 넘으면
                    칸 안에서 줄을 접어 판면에 맞춘다(fold_columns, fold_html. PG-21)
  verdict_line      판정 줄: 결과와 라벨별 개수("결과: 실패 · 오류 3 · 충돌 1"). 개수는 교정지의 그 줄로 잇는다
  outside_line      "이 도판 밖": 도판이 보이지 않는 절에 걸린 결과의 절 이름과 문장 번호
  proof_sheet       교정지. 줄마다 블록으로 싸고 textContent 는 text 와 같다. base 를 주면 줄 단위로 견줘
                    달라진 줄에 표시(class chg)를 단다

더한 것 (4단계 PG-06b, 여덟 종류 결과의 자리. 설계 3.4절의 표):
  margin_html       방주의 라벨(a.mn). 행과 문장마다 하나이고, 표시가 둘 이상이면 첫 표시와 +n 이다. lifecycle_table 은
                    행의 마지막 칸 끝에, 짝 행의 문제(겹침)는 서로의 번호를 단다
  statements_html   표 밖의 절의 문장(원문의 줄 그대로. 조판은 PG-06c)과 그 아래의 결과, 방주의 라벨과 감사의 증거 표시
  places_html       진술을 싣지 않는 쪽(부록 나)의 자리별 결과: 자리의 이름, 방주의 라벨, 그 아래의 결과
  result_blocks     명령마다의 결과: 용례 목록과 예시(check), 판별 질문(questions), 의미 diff(diff), 감사 표와 신뢰 목록(audit).
                    구현 대조의 세 줄(test)은 진술이 요구한 행 아래에, 로그의 발견(monitor)은 그 문장 아래에 둔다
  parse_error_html  해석 오류: 조판하지 않은 원문, 그 줄의 별색 괘선, 줄 아래의 문장. 종료 3 은 조판자 주

더한 것 (4단계 PG-06c, 기능 파일 전체의 조판. 설계 3.3절):
  statements_html   문장의 조판: 번호(A1, I1, L1)를 왼쪽 여백에 내어 걸고(span.sn), 문장의 글을 원문의 줄마다 한 블록으로
                    pre-wrap 과 내어쓰기로 접는다. requires 줄은 방주의 증거 표시(a.mn 안의 span.ev)가 된다. 감사 결과가
                    있는 도판은 감사의 표시가 그 자리에 선다. 절 안의 문장이 아닌 줄(observes 의 received 따위)도 싣는다
  grid_html         격자: 상태 × 받는 사건의 칸마다 그 칸을 덮는 행의 번호와 결말, 빈칸은 빈 상자. 접어 둔다
  link_names, glosses_html
                    이름 풀이: 정의 이름은 그 행이나 문장 아래의 풀이로 가는 고리이고, 풀이는 어휘의 원문 정의(그 정의가
                    부르는 정의까지)다. 정의의 글은 부르는 쪽이 glossary 로 넘긴다
  feature_html      기능 파일 전체: 머리줄, 절마다의 표제와 조판된 문장, lifecycle 의 표와 requires 줄과 격자, 원문의 차례.
                    부록 가가 싣고 6단계(작업실 본판)의 조판 화면이 다시 쓴다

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

    새 꼴(grammar: 2)의 7칸 행(파서가 form 2 를 단 행)은 does 칸도 있다: {"on", "when", "next", "does": [조각],
    "emits": [조각]}. does 의 조각은 파서가 세미콜론에서 가른 갱신(does 의 text)이고 세미콜론은 앞 조각에 남는다. emits 의
    조각은 파서가 괄호 밖의 쉼표에서 가른 내보냄(sends 의 text)이다. 비었으면 원문대로 nothing 이다.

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
    if row.get("form") == 2:
        does = [u["text"] for u in row.get("does") or []] or ["nothing"]
        emits = [s["text"] for s in row.get("sends") or []] or ["nothing"]
        return {"on": on, "when": row["guard_text"], "next": row["next"], "does": commas(does, ";"), "emits": commas(emits)}
    emits = [name + (" per line" if per_line else "") for name, per_line in row["emits"]] or ["nothing"]
    return {"on": on, "when": row["guard_text"], "next": row["next"], "emits": commas(emits)}


def commas(items, mark=","):
    return [t + (mark if k < len(items) - 1 else "") for k, t in enumerate(items)]


def cell_words(cells):
    """칸의 낱말을 원문의 칸 차례(on, when, next, [does,] emits 또는 on, 끝말)로 늘어놓는다. 빌드의 대조가 쓴다."""
    if "end" in cells:
        return [" ".join(cells["on"]), cells["end"]]
    does = [" ".join(cells["does"])] if "does" in cells else []
    return [" ".join(cells["on"]), cells["when"], cells["next"]] + does + [" ".join(cells["emits"])]


def has_does(rows, feat=None):
    """표에 does 칸을 두는가. 새 꼴(grammar: 2)의 표이거나 7칸 행이 하나라도 있으면 둔다. 6칸 행은 검사기가 받지
    않는다(결정 168). 네 칸짜리 행만 있는 새 꼴의 표는 feat 의 grammar 로 안다."""
    return getattr(feat, "grammar", None) == 2 or any(r.get("form") == 2 for r in rows)


TEXT_PX = 612        # 판면 34em (설계 3.1절). 칸의 합이 이보다 넓은 표는 칸 안에서 줄을 접는다(3.3절)
HANG = 2             # 접은 줄을 내어쓰는 칸 수. 표 밖의 문장(static/book.css 의 pre.stx .l)과 같다


def cell_pieces(row, does):
    """행 하나의 칸마다의 조각(줄을 바꾸는 단위). 네 칸짜리 행은 on 칸만이다(끝말은 나머지 칸을 합친 자리에 놓인다)."""
    c = row_cells(row)
    if "end" in c:
        return {"on": c["on"]}
    out = {"on": c["on"], "when": [c["when"]], "next": [str(c["next"])]}
    if does:
        out["does"] = c.get("does", [])
    out["emits"] = c["emits"]
    return out


def fold_words(text):
    """칸의 글 한 조각을 접을 수 있는 자리에서 나눈다. [(글, 뒤의 사이)] 이고 이어 붙이면 원문 그대로다.

    접는 자리는 빈칸과 부름의 여는 괄호 뒤다. 부름 안의 '이름: 값'은 이름과 값 사이에서 접지 않는다. 그래서
    StockReserved(line: line) 은 'StockReserved(' 와 'line: line)' 으로만 나뉜다."""
    out, cur, calls = [], "", []
    for k, ch in enumerate(text):
        cur += ch
        if ch == "(":
            calls.append(bool(re.search(r"\w\($", cur)))
            if calls[-1] and text[k + 1:k + 2] not in (")", ""):
                out.append((cur, ""))
                cur = ""
        elif ch == ")" and calls:
            calls.pop()
        elif ch == " " and not (calls and calls[-1] and re.fullmatch(r"\w+: ", cur)):
            out.append((cur[:-1], " "))
            cur = ""
    return out + ([(cur, "")] if cur else [])


def fold_lines(words, room):
    """fold_words 의 낱말들을 room 칸에 앞에서부터 채울 때의 줄 수. 이어진 줄은 HANG 칸 들인다(브라우저가 접는 것과 같은 셈)."""
    n, at, gap = 1, 0, 0
    for word, after in words:
        w = width(word)
        if at and at + gap + w > room:
            n, at, gap = n + 1, HANG, 0
        at += gap + w
        gap = len(after)
    return n


def fold_least(words):
    """낱말을 자르지 않고 접을 수 있는 가장 좁은 칸 수."""
    return max(width(w) + (HANG if k else 0) for k, (w, _after) in enumerate(words)) if words else 1


def fold_columns(rows, natural, budget):
    """칸의 폭(글자 수)의 합을 budget 안으로 줄인다. natural 은 접지 않는 폭이다.

    낱말을 자르지 않는 폭까지만 줄이고, 표의 줄 수가 가장 적게 느는 칸부터 줄인다. 그러고 남은 자리는 줄 수를 다시 줄일 수
    있는 칸에 돌려준다. 가장 좁게 접어도 budget 을 넘으면 그 가장 좁은 폭들이다."""
    names = list(natural)
    does = "does" in natural
    table = [{k: [fold_words(t) for t in ts] for k, ts in cell_pieces(r, does).items()} for r in rows]
    least = {k: max([len(k)] + [fold_least(ws) for row in table for ws in row.get(k, [])]) for k in names}
    # 칸 k 를 w 칸으로 두었을 때 행마다의 줄 수
    seen = {}

    def tall(k, w):
        if (k, w) not in seen:
            seen[k, w] = [sum(fold_lines(ws, w) for ws in row.get(k, [])) for row in table]
        return seen[k, w]

    def total(cols):
        return sum(map(max, zip(*(tall(k, cols[k]) for k in names)))) if table else 0

    cols = dict(natural)
    budget = max(budget, sum(least.values()))
    while sum(cols.values()) > budget:
        now, over = total(cols), sum(cols.values()) - budget
        best = None
        for k in names:
            for w in range(cols[k] - 1, max(least[k], cols[k] - over) - 1, -1):
                cost = (total(dict(cols, **{k: w})) - now) / (cols[k] - w)
                if best is None or (cost, w - cols[k]) < best[0]:
                    best = ((cost, w - cols[k]), k, w)
        cols[best[1]] = best[2]
    while True:
        now, room = total(cols), budget - sum(cols.values())
        gains = [(total(dict(cols, **{k: w})) - now, w - cols[k], names.index(k), w)
                 for k in names for w in range(cols[k] + 1, min(natural[k], cols[k] + room) + 1)]
        gains = [g for g in gains if g[0] < 0]
        if not gains:
            return cols
        _d, _w, at, w = min(gains)
        cols[names[at]] = w


def column_px(rows, does=None):
    """on, when, next, [does,] emits 의 열 폭(px). 빌드가 센 글자 수로 고정한다(설계 3.3절, table-layout: fixed).

    does 는 does 칸을 두는지다(주지 않으면 has_does 로 정한다). 네 칸짜리 행의 끝말은 when~emits 칸을 합친 자리에
    들어야 한다. 모자라면 emits 를 판면(TEXT_PX)까지 넓힌다. 칸의 합이 판면을 넘으면 칸 안에서 줄을 접어 판면에 맞춘다
    (fold_columns). 접은 표의 emits 는 판면의 끝까지다."""
    does = has_does(rows) if does is None else does
    names = ["on", "when", "next"] + (["does"] if does else []) + ["emits"]
    cols = {k: len(k) for k in names}      # 머리글(on, when, …)은 접지 않는다
    ends = [1]
    for r in rows:
        c = row_cells(r)
        if "end" in c:
            ends.append(width(c["end"]))
        for k, ts in cell_pieces(r, does).items():
            cols[k] = max([cols[k]] + [width(t) for t in ts])
    gaps = CELL_GAP_PX * (len(names) - 1)
    folded = sum(cols.values()) * MONO_PX + gaps > TEXT_PX
    if folded:
        cols = fold_columns(rows, cols, (TEXT_PX - gaps) // MONO_PX)
    px = {k: v * MONO_PX + (CELL_GAP_PX if k != "emits" else 0) for k, v in cols.items()}
    need = max(ends) * MONO_PX - sum(v for k, v in px.items() if k != "on")
    spare = TEXT_PX - sum(px.values())
    px["emits"] += max(0, spare if folded else min(need, spare))      # 끝말도 판면까지만 넓히고, 남는 글은 접는다
    return px


def fold_html(text, room, link=esc):
    """칸의 글 한 조각의 HTML. room 칸에 들면 link(글) 그대로이고, 넘치면 접는 자리를 단 조각(span.f)이다.

    빈칸은 원문의 것이고, 부름의 괄호 뒤에는 글이 없는 <wbr> 만 둔다. 접지 않을 '이름: 값'은 span.nb 로 묶는다. 그래서
    textContent 는 원문과 같다. link 는 낱말 하나를 HTML 로 옮기는 함수다(이름 풀이의 고리)."""
    if width(text) <= room:
        return link(text)
    words = fold_words(text)
    return '<span class="f">' + "".join(
        (f'<span class="nb">{link(w)}</span>' if " " in w else link(w)) + (after or ("<wbr>" if k < len(words) - 1 else ""))
        for k, (w, after) in enumerate(words)) + "</span>"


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
#
# 결과는 네 군데에 놓인다(설계 3.4절): 판정 줄, 행과 문장 바로 아래, "이 도판 밖", 교정지. 행과 문장에는 방주의 라벨도
# 붙는다(3.2절 "방주"). 자리는 구조화된 결과의 ref(진단의 location. 구현 대조의 불일치는 params.row)가 정한다.

RANK = {"error": 0, "warning": 1, "note": 2}        # 방주에 먼저 적는 차례: 오류, 주의, 참고
PAIRED = ("overlap",)                               # 한 칸에 걸린 행 여럿의 문제. 짝 행의 방주에 서로의 번호를 적는다
SECTION_OF = (("assumes", "assumptions"), ("observes", "timers"), ("always", "invariants"), ("within", "within"),
              ("delegated", "delegated"), ("outside", "outside"), ("examples", "examples"))
STATEMENT_SECTIONS = tuple(s for s, _a in SECTION_OF)


def sections_of(part):
    """도판이 보이는 절의 튜플. part 는 절 이름 하나나 그 목록이고, 없으면 빈 튜플이다."""
    if not part:
        return ()
    return (part,) if isinstance(part, str) else tuple(part)


def ref_of(d):
    """진단이 가리키는 자리 (절, 행 번호, 문장 번호). 구조화된 결과의 location 이다(설계 3.4절의 ref).

    구현 대조의 불일치(test)는 location 이 구현 파일을 가리키므로, 진술이 요구한 행(params.row)을 자리로 삼는다
    (3.4절 표의 5: "expected.row 의 행 방주에 라벨")."""
    loc = d.get("location") or {}
    params = d.get("params") or {}
    if d.get("code") == "test-mismatch":   # 가정 위반으로 처리한 걸음처럼 행이 없으면 lifecycle 절의 머리다
        return "lifecycle", (str(params["row"]) if params.get("row") is not None else None), None
    row = loc.get("row")
    return loc.get("section"), (str(row) if row is not None else None), loc.get("statement")


def located(result, part):
    """결과의 진단을 자리별로 나눈다. (행 번호 → 진단, 빈칸 (상태, 사건) → 진단, 절 머리, 도판 밖, 문장 번호 → 진단) 이다.

    자리는 진단의 ref(ref_of)가 정한다. 도판이 보이는 절(part. 하나나 여럿)의 진단이면 행 아래나 빈칸이나 문장 아래나
    절 머리에 두고, 다른 절이면 "이 도판 밖"으로 모은다. 명령을 멈춘 진단(errors)은 표가 아니라 원문에 붙으므로
    여기에 들지 않는다. 탐색이 상태 상한에 걸린 진단(truncated)은 도판 머리에 둔다(3.4절 표의 3).
    """
    by_row, by_cell, head, away, by_stmt = {}, {}, [], [], {}
    secs = sections_of(part)
    stopped = result.get("errors") or []
    for d in result.get("diagnostics") or []:
        if d in stopped:
            continue
        section, row, stmt = ref_of(d)
        if d.get("code") == "truncated":
            if secs:
                head.append(d)
            continue
        if section not in secs:
            if section:
                away.append(d)
            continue
        params = d.get("params") or {}
        if row is not None:
            by_row.setdefault(row, []).append(d)
        elif d.get("code") in ("empty-cell", "empty-cell-reached") and "state" in params and "event" in params:
            by_cell.setdefault((params["state"], params["event"]), []).append(d)
        elif stmt is not None:
            by_stmt.setdefault(stmt, []).append(d)
        else:
            head.append(d)
    return by_row, by_cell, head, away, by_stmt


def proof_lines(text):
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def printed_as(d, line):
    """교정지의 줄 line 이 진단 d 를 찍은 줄인가. 검사기가 찍는 꼴 여섯과 글자까지 맞춰 본다.

      '  <라벨>  <문장>'          닫힘의 문제, 참고, 예시의 충돌 따위
      '  <라벨>  [<누가>] <문장>'  탐색의 문제(who 가 있음)
      '<라벨>: <자리><문장>'       명령을 멈춘 오류와 맨 앞의 주의
      '<문장>'                    문장이 라벨로 시작하는 진단(구현 대조의 '불일치 발견 …')
      '  <라벨>  <파일>:<줄>: …'   diff 의 두 진술의 자체 검사
      '  <문장>  <요구>  미달  […]'  감사 표에서 요구 증거가 모자란 문장의 줄(evidence-unmet)
    """
    label, msg, who = d.get("label") or "", d.get("message") or "", d.get("who")
    if not label or not msg:
        return False
    s = line.strip()
    if s == f"{label}  {msg}" or (who is not None and s == f"{label}  [{who}] {msg}"):
        return True
    if line == msg and msg.startswith(label):
        return True
    loc = d.get("location") or {}
    if loc.get("file") and loc.get("line"):   # diff 의 자체 검사: '  <라벨>  <파일>:<줄>: [<누가>] <문장>'
        at = f"{label}  {loc['file']}:{loc['line']}: "
        if s.startswith(at) and (s[len(at):].startswith(msg) or (who is not None and s[len(at):].startswith(f"[{who}] {msg}"))):
            return True
    if d.get("code") == "evidence-unmet":     # 감사 표의 그 문장의 줄: '  <문장>  <요구>  미달  [<증거>]'
        sid = (d.get("params") or {}).get("id")
        return bool(sid) and line.split()[:1] == [sid] and f" {label}  [" in line
    return line.startswith(f"{label}: ") and line.endswith(msg)


def proof_map(result, lines):
    """진단마다 교정지에 찍힌 줄의 번호(0부터). {id(진단): 줄} 이고 찾지 못한 진단은 들지 않는다.

    검사기는 진단을 결과의 diagnostics 차례대로 찍으므로, 앞 진단의 줄 뒤에서 차례로 찾는다. 같은 문장이 둘
    이상인 진단(행마다의 '공허함' 따위)도 제 줄을 얻는다. 차례로 찾지 못하면 처음부터 한 번 더 찾는다.
    결과의 다른 자리에 같은 진단이 다시 실린 것(test 의 mismatch, monitor 의 findings, audit 의 rows 따위)은
    diagnostics 의 그 진단과 같은 사전이므로, 그 사전의 줄도 찾을 수 있게 같은 값으로 적는다.
    """
    where, cursor = {}, 0
    diags = result.get("diagnostics") or []
    for d in diags:
        k = next((k for k in range(cursor, len(lines)) if printed_as(d, lines[k])), None)
        if k is not None:
            cursor = k + 1
        else:
            k = next((k for k in range(len(lines)) if printed_as(d, lines[k])), None)
        if k is not None:
            where[id(d)] = k
    for d in same_diagnostics(result):
        twin = next((x for x in diags if x == d), None)
        if twin is not None and id(twin) in where:
            where[id(d)] = where[id(twin)]
    return where


def same_diagnostics(result):
    """결과의 diagnostics 밖에 다시 실린 진단들(같은 사전의 다른 사본)."""
    out = []
    for key in ("mismatch", "stale", "void", "unapproved", "unbound", "approval_stale"):
        if isinstance(result.get(key), dict):
            out.append(result[key])
    for key in ("findings", "voids", "guarantees", "self_check", "conflicts", "inactive"):
        out.extend(x for x in result.get(key) or [] if isinstance(x, dict))
    for key in ("rows", "examples", "open"):
        out.extend(x["diagnostic"] for x in result.get(key) or [] if isinstance(x, dict) and isinstance(x.get("diagnostic"), dict))
    for b in result.get("behaviour") or []:
        if isinstance(b.get("diagnostic"), dict):
            out.append(b["diagnostic"])
    return out


def proof_line_of(d, result, text):
    """진단 d(result 의 diagnostics 가운데 하나)가 교정지에 찍힌 줄의 번호(0부터). 없으면 None."""
    return proof_map(result, proof_lines(text)).get(id(d))


def find_line(lines, test, start=0):
    """test(줄)가 참인 첫 줄의 번호(start 부터). 없으면 None."""
    return next((k for k in range(start, len(lines)) if test(lines[k])), None)


def heading_at(lines, k):
    """교정지의 k번째 줄에서 위로 가장 가까운 절 머리(들여 쓰지 않은 줄)의 번호. 없으면 None."""
    if k is None:
        return None
    return next((j for j in range(k, -1, -1) if lines[j] and not lines[j].startswith(" ")), None)


def proof_link(fig, k, inner):
    """교정지의 k번째 줄(0부터)로 가는 고리. k 가 없으면 inner 그대로다."""
    return inner if k is None else f'<a href="#{fig}-p{k + 1}">{inner}</a>'


def trace_text(tr):
    from goethe_lang.fmt import fmt_trace   # 검사기의 글을 그대로 쓴다. 부르는 쪽이 검사기를 sys.path 에 둔다
    return fmt_trace(tr)


def scenario(d):
    """탐색이 낸 문제의 시나리오. 교정지의 '시나리오: …' 줄과 같은 글이다(check 의 [2/4])."""
    if d.get("who") is None or d.get("trace") is None:
        return None
    return "시나리오: " + trace_text(d["trace"])


# 구현 대조의 세 줄(설계 3.4절 표의 5). 낱말은 검사기가 교정지에 찍는 머리와 같다(test_press 가 견준다)
MISMATCH = ("시나리오", "진술이 요구하는 것", "구현이 한 것")


def cmp_line(key, value, extra=""):
    return f'<p class="cmp"><span class="k">{esc(key)}</span> {code(value)}{extra}</p>'


def mismatch_lines(d):
    """구현 대조의 불일치: 시나리오 / 진술이 요구하는 것 / 구현이 한 것. 재료는 trace 와 params 의 expected, actual 이다."""
    p = d.get("params") or {}
    return (cmp_line(MISMATCH[0], trace_text(d.get("trace") or []))
            + cmp_line(MISMATCH[1], str(p.get("expected", ""))) + cmp_line(MISMATCH[2], str(p.get("actual", ""))))


def lab_html(word, spot):
    return f'<span class="lab{" spot" if spot else ""}">{esc(word)}</span>'


def is_spot(d):
    """별색을 줄 진단인가. 검사기가 고치라고 한 곳이다: 별색의 라벨 낱말이거나 오류의 무게(severity: error)다."""
    return d.get("label") in SPOT or d.get("severity") == "error"


def note_html(d, fig, where):
    """행이나 문장 바로 아래에 판면 폭으로 펴는 결과 한 건(설계 3.4절 2). 라벨 낱말을 늘 같이 적는다."""
    label = d.get("label") or ""
    k = where.get(id(d))
    lab = proof_link(fig, k, f'<span class="lab{" spot" if is_spot(d) else ""}">{esc(label)}</span>')
    out = ""
    if d.get("code") == "truncated":
        out += '<p class="tnote"><span class="lab">조판자 주</span> 탐색이 상태 상한에서 멈췄습니다. 아래 결과는 끝까지 본 것이 아닙니다.</p>'
    out += f'<p class="msg">{lab} {esc(d.get("message") or "")}</p>'
    sc = scenario(d)
    if sc:
        out += f'<p class="trace">{esc(sc)}</p>'
    if d.get("code") == "test-mismatch":
        out += mismatch_lines(d)
    for m in (d.get("params") or {}).get("findings") or [] if d.get("code") == "monitored-violated" else []:
        out += f'<p class="trace">{esc(m)}</p>'
    return out


def notes_row(ds, fig, where, lead="", span=4):
    """행 아래의 결과를 담는 행. 검사기의 문장은 한국어이므로 lang="ko" 다(표는 lang="en").

    lead 는 그 행의 방주 라벨이다. 판면보다 넓은 표는 라벨을 방주 단 대신 행 아래로 내리므로(설계 3.3절) 그때만 준다.
    span 은 # 칸 뒤의 칸 수다(does 칸이 있는 표는 5)."""
    if not ds and not lead:
        return ""
    return (f'<tr class="res"><td></td><td colspan="{span}" lang="ko">' + lead
            + "".join(note_html(d, fig, where) for d in ds) + "</td></tr>")


# ───────────────────────── 방주의 라벨 ─────────────────────────


def result_order(result):
    """결과의 diagnostics 에서 진단마다의 차례. {id(진단): 차례} 이다. 방주의 첫 표시를 고를 때 무게가 같으면 앞선 것이다."""
    return {id(d): k for k, d in enumerate(result.get("diagnostics") or [])}


def diag_marks(ds, order=None):
    """진단들의 방주 표시. (글, 별색, 무게의 순위, 결과의 차례) 의 목록이다. 라벨이 없는 진단(질문, 동작의 차이)은 표시가 없다."""
    order = order or {}
    return [(d.get("label"), is_spot(d), RANK.get(d.get("severity"), 3), order.get(id(d), 0)) for d in ds if d.get("label")]


def row_marks(by_row, order=None):
    """행마다의 방주 표시. 짝 행의 문제(겹침)는 그 진단이 놓인 행에 '<라벨> #<짝>'을, 짝 행에는
    '<라벨> #<놓인 행>'을 적는다(설계 3.4절 표의 2: "겹침은 두 행의 방주에 서로의 번호"). 짝 행의 표시에는 다섯째로 True 를
    단다: 그 글은 짝 행의 아래가 아니라 진단이 놓인 행의 아래에 있다(margin_html 의 data-pair)."""
    marks, order = {}, order or {}
    for row, ds in by_row.items():
        for d in ds:
            if not d.get("label"):
                continue
            mk = (d["label"], is_spot(d), RANK.get(d.get("severity"), 3), order.get(id(d), 0))
            rids = [str(r) for r in (d.get("params") or {}).get("rids") or []] if d.get("code") in PAIRED else []
            others = [r for r in rids if r != row]
            if others:
                mk = (f"{d['label']} #{', #'.join(others)}",) + mk[1:]
                for r in others:
                    rest = [x for x in rids if x != r]
                    marks.setdefault(r, []).append((f"{d['label']} #{', #'.join(rest)}",) + mk[1:] + (True,))
            marks.setdefault(row, []).append(mk)
    return marks


def margin_html(marks, href, ev=None):
    """방주의 라벨 하나(설계 3.2절 "방주"). 표시가 둘 이상이면 첫 표시와 +n 만 적는다. 첫 표시는 무게가 가장 큰
    것(오류, 주의, 참고의 차례) 가운데 결과의 차례(진단의 차례. 짝 행의 번호는 그 진단의 차례)로 앞선 것이다. 라벨은 그 행이나 문장으로 가는 고리다(3.8절).

    방주에는 라벨과 번호만 둔다. 검사기의 문장과 시나리오는 행과 문장 아래에 있다. 1000px 미만에서는 CSS 가 이 라벨을
    그 줄 아래로 접고, 표의 행과 부록 나의 자리에서 바로 아래의 결과가 같은 라벨을 달면 감춘다. 다른 행의 진단에서 온 표시가
    들었으면 그 말이 아래의 결과에 없으므로 data-pair 를 달아 감추지 않게 한다.

    ev 는 감사 결과가 없는 도판의 증거 표시다(4단계 PG-06c. 설계 3.3절 "requires … 는 방주의 증거 표시가 된다"). (줄 번호, 글)이고
    글은 원문의 requires 줄 그대로다. 라벨과 같은 상자 안 다음 줄에 늘 보이고 +n 에 세지 않는다. 감사가 있는 도판에서는
    감사의 표시(evidence_marks)가 그 자리에 선다."""
    if not marks and not ev:
        return ""
    lab = ""
    if marks:
        first = min(marks, key=lambda m: (m[2], m[3]))
        text, spot = first[0], first[1]
        more = f' <span class="more">+{len(marks) - 1}</span>' if len(marks) > 1 else ""
        lab = f'<span class="lab{" spot" if spot else ""}">{esc(text)}</span>{more}'
    if ev:
        lab += f'<span class="ev" lang="en" translate="no" data-line="{ev[0]}">{esc(ev[1])}</span>'
    pair = " data-pair" if any(len(m) > 4 for m in marks) else ""
    return f'<a class="mn" href="#{esc(href)}" lang="ko" data-marks="{len(marks)}"{pair}>{lab}</a>'


# ───────────────────────── 이름 풀이 (4단계 PG-06c) ─────────────────────────
#
# 조판된 진술 속 정의 이름(all_lines_fit)을 누르면 그 행이나 문장 아래에 어휘의 정의가 펴진다(설계 3.3절 "이름 풀이").
# 어떤 이름이 정의를 부르는지는 파서가 읽은 식(('call', 이름, 인자) 마디)이 정하고, 글에서는 그 이름의 자리만 찾아 고리로
# 감싼다. 낱말은 바뀌지 않는다. 정의의 글은 부르는 쪽(press/build.py)이 어휘 파일에서 원문 그대로 뽑아 glossary 로 넘긴다:
#   {"vocab": 어휘 이름, "defines": {이름: {"line": 머리줄 번호, "lines": [원문의 줄, …], "calls": [그 정의가 부르는 이름, …]}}}
# 풀이는 스크립트 없이 펴진다. 이름은 풀이로 가는 고리이고, 풀이는 고리의 과녁(:target)일 때만 보인다(static/book.css).


def calls_in(obj):
    """파서가 읽은 식(튜플의 나무)이나 진술의 사전에서 정의를 부르는 이름들. 처음 나온 차례이고 겹치지 않는다.
    부름은 옛 꼴의 ("call", 이름, [식…]) 이거나 새 꼴(grammar: 2)의 ("call", 이름, [식…], [인자 이름…]) 이다(C-37 사)."""
    out = []

    def walk(x):
        if isinstance(x, tuple):
            if len(x) in (3, 4) and x[0] == "call" and isinstance(x[1], str):
                if x[1] not in out:
                    out.append(x[1])
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for y in x.values():
                walk(y)
        elif isinstance(x, (list, set, frozenset)):
            for y in x:
                walk(y)
    walk(obj)
    return out


def glossed(obj, glossary):
    """obj 가 부르는 이름 가운데 어휘의 정의가 있는 것."""
    defs = (glossary or {}).get("defines") or {}
    return [n for n in calls_in(obj) if n in defs]


def gloss_id(fig, place, name):
    return f"{fig}-g-{place}-{re.sub(r'[^A-Za-z0-9_-]+', '-', name)}"


def link_names(text, names, fig, place):
    """글 text 를 HTML 로 옮기되, names 의 이름이 부름(이름 바로 뒤의 '(')으로 나오는 자리를 그 풀이로 가는 고리로 감싼다."""
    if not names:
        return esc(text)
    pat = re.compile(r"(?<![A-Za-z0-9_.])(" + "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r")(?=\()")
    out, at = [], 0
    for m in pat.finditer(text):
        out.append(esc(text[at:m.start()]))
        out.append(f'<a class="nm" href="#{esc(gloss_id(fig, place, m.group(1)))}">{esc(m.group(1))}</a>')
        at = m.end()
    out.append(esc(text[at:]))
    return "".join(out)


def gloss_chain(name, glossary):
    """name 의 정의와, 그 정의가 부르는 정의들(차례로, 겹치지 않게)."""
    defs = (glossary or {}).get("defines") or {}
    out = []

    def walk(n):
        if n in defs and n not in out:
            out.append(n)
            for c in defs[n].get("calls") or []:
                walk(c)
    walk(name)
    return out


def gloss_inner(name, glossary):
    """이름 하나의 풀이: 어휘의 이름과 정의의 원문(그 정의가 부르는 정의까지). 줄바꿈은 문자 참조(&#10;)로 적어 조각의
    HTML 이 한 줄이게 한다(표의 HTML 을 줄 단위로 읽는 빌드의 대조가 있다)."""
    defs = glossary["defines"]
    vocab = glossary.get("vocab")
    head = (f'<p class="gh"><span class="lab">이름 풀이</span> {code(name)}'
            + (f' · 어휘 {code(vocab)}' if vocab else "") + "</p>")
    body = "".join(f'<pre class="def" lang="en" translate="no" data-vline="{defs[n]["line"]}">{"&#10;".join(esc(t) for t in defs[n]["lines"])}</pre>'
                   for n in gloss_chain(name, glossary))
    return head + body


def glosses_html(names, glossary, fig, place, row=False, span=4):
    """행이나 문장 아래의 풀이들. 표의 행이면 표의 행(tr)으로 짓는다. span 은 그때 # 칸 뒤의 칸 수다."""
    out = []
    for n in names:
        gid = gloss_id(fig, place, n)
        if row:
            out.append(f'<tr class="gloss" id="{esc(gid)}"><td></td><td colspan="{span}" lang="ko">{gloss_inner(n, glossary)}</td></tr>')
        else:
            out.append(f'<div class="gloss" id="{esc(gid)}" lang="ko">{gloss_inner(n, glossary)}</div>')
    return "".join(out)


# ───────────────────────── 표 ─────────────────────────

def lifecycle_table(feat, result, text, fig, glossary=None):
    """lifecycle 절의 조판(설계 3.3절). feat 의 행을 상태별로 묶은 괘선 표와, 행 아래의 결과, 행의 방주 라벨이다.

    fig 는 도판의 id(예: fig-5-1)이고, 행의 id 는 <fig>-r<행 번호>, 교정지 줄의 id 는 <fig>-p<줄 번호> 다. 방주의 라벨은
    행의 마지막 칸 끝에 둔다(a.mn). 행 번호 칸은 살아 있는 도판에서 지우기 단추가 차지하기 때문이다.

    glossary 를 주면 when 칸의 정의 이름이 그 행 아래의 이름 풀이(tr.gloss)로 가는 고리가 된다(PG-06c). 살아 있는 도판은
    워커가 표를 다시 지으므로 주지 않는다(워커에는 어휘의 원문 풀이가 없다).

    상태가 없는 기능의 reactions 표는 조판하지 않는다. 책은 그 표를 코드 토막으로 싣는다(원고의 5장).
    """
    rows = feat.rows
    where = proof_map(result, proof_lines(text))
    by_row, by_cell, head, _away, _st = located(result, "lifecycle")
    order = result_order(result)
    marks = row_marks(by_row, order)
    does = has_does(rows, feat)       # 새 꼴의 7칸 표는 next 와 emits 사이에 does 칸을 둔다
    px = column_px(rows, does)
    span = len(px)                    # # 칸 뒤의 칸 수(묶음 머리, 행 아래의 결과와 풀이가 차지한다)
    hang = 4 * MONO_PX + CELL_GAP_PX
    total = hang + sum(px.values())
    subject = ".".join(feat.subject) if getattr(feat, "subject", None) else ""
    resting = ", ".join(getattr(feat, "resting", None) or [])
    # 캡션은 절의 머리줄이다. 낱말 사이에 글을 더하지 않고 resting 을 떼어 놓는 것은 CSS 다(조판 원칙 1)
    cap = esc(f"lifecycle {subject}".rstrip()) + (f' <span class="rest">resting: {esc(resting)}</span>' if resting else "")
    wide = ' wide' if total - hang > TEXT_PX else ""      # 낱말을 자르지 않고는 판면에 접을 수 없는 표
    room = {k: (v - (CELL_GAP_PX if k != "emits" else 0)) // MONO_PX for k, v in px.items()}
    room["end"] = (sum(px.values()) - px["on"]) // MONO_PX

    def cell(k, pieces, link=esc):
        return "<br>".join(fold_html(t, room[k], link) for t in pieces)
    # 방주의 라벨(a.mn)은 행의 마지막 칸에서 방주 단으로 내어 놓는다. 그 칸의 오른쪽 끝(표의 오른쪽 끝)에서 방주 단까지의
    # 거리를 CSS 가 셈하도록, 왼쪽 여백에 내어 건 # 칸을 뺀 표의 폭(--tw)을 적는다(static/book.css)
    out = [f'<table class="lc{wide}" lang="en" translate="no" style="width:{total}px;--tw:{total - hang}px">',
           f'<caption>{cap}</caption>',
           f'<colgroup><col style="width:{hang}px">' + "".join(f'<col style="width:{px[k]}px">' for k in px) + "</colgroup>",
           '<thead><tr><th scope="col" class="no">#</th>' + "".join(f'<th scope="col">{k}</th>' for k in px) + '</tr></thead>']
    if head:
        out.append('<tbody class="sec">' + notes_row(head, fig, where, span=span) + "</tbody>")
    seen_cells = set()
    for state, rs in groups(rows):
        out.append(f'<tbody data-in="{esc(state)}"><tr class="grp"><td></td>'
                   f'<th scope="rowgroup" colspan="{span}">{esc(state)}</th></tr>')
        for r in rs:
            c = row_cells(r)
            on = cell("on", c["on"])
            rid = f"{fig}-r{r['id']}"
            attrs = f'id="{esc(rid)}" data-row="{esc(r["id"])}"'
            if r.get("line") is not None:
                attrs += f' data-line="{r["line"]}"'
            mn = margin_html(marks.get(str(r["id"]), []), rid)
            lead, mn = (mn, "") if wide else ("", mn)   # 넓은 표는 라벨을 행 아래로 내린다(설계 3.3절)
            names = glossed(r.get("guard"), glossary) if "end" not in c else []
            if "end" in c:
                cells = f'<td>{on}</td><td colspan="{span - 1}" class="end">{cell("end", [c["end"]])}{mn}</td>'
            else:
                place = "r" + str(r["id"])
                when = cell("when", [c["when"]], lambda t: link_names(t, names, fig, place))
                cells = (f'<td>{on}</td><td>{when}</td><td>{cell("next", [str(c["next"])])}</td>'
                         + (f'<td>{cell("does", c.get("does", []))}</td>' if does else "")
                         + f'<td>{cell("emits", c["emits"])}{mn}</td>')
            out.append(f'<tr {attrs}><th scope="row" class="no">{esc(r["id"])}</th>{cells}</tr>')
            out.append(notes_row(by_row.get(str(r["id"]), []), fig, where, lead, span))
            out.append(glosses_html(names, glossary, fig, "r" + str(r["id"]), row=True, span=span))
        # 빈칸은 그 상태 묶음 끝의 점선 빈 행이다. 어디가 빠졌는지는 원문이 말하지 않으므로 묶음 끝에 둔다
        for (st, ev), ds in by_cell.items():
            if st in [s.strip() for s in state.split(",")] and (st, ev) not in seen_cells:
                seen_cells.add((st, ev))
                out.append(empty_row(st, ev, ds, fig, where, bool(wide), order, span))
        out.append("</tbody>")
    # 행이 하나도 없는 상태의 빈칸은 표 끝에 그 상태의 묶음 하나를 두고 모은다
    rest = {}
    for (st, ev), ds in by_cell.items():
        if (st, ev) not in seen_cells:
            rest.setdefault(st, []).append(empty_row(st, ev, ds, fig, where, bool(wide), order, span))
    for st, empties in rest.items():
        out.append(f'<tbody data-in="{esc(st)}"><tr class="grp"><td></td>'
                   f'<th scope="rowgroup" colspan="{span}">{esc(st)}</th></tr>' + "".join(empties) + "</tbody>")
    out.append("</table>")
    return "".join(out)


def cell_id(fig, state, event):
    return f"{fig}-c-{re.sub(r'[^A-Za-z0-9_-]+', '-', state)}-{re.sub(r'[^A-Za-z0-9_-]+', '-', event)}"


def empty_row(state, event, ds, fig, where, wide=False, order=None, span=4):
    """빈칸의 점선 빈 행(설계 3.4절 2). 사건 칸에 그 사건을 적고 나머지 칸은 비운다. 방주에 그 빈칸의 라벨을 둔다
    (넓은 표면 행 아래로 내린다). span 은 # 칸 뒤의 칸 수다(does 칸이 있는 표는 5)."""
    cid = cell_id(fig, state, event)
    mn = margin_html(diag_marks(ds, order), cid)
    lead, mn = (mn, "") if wide else ("", mn)
    return (f'<tr class="empty" id="{esc(cid)}" data-cell="{esc(state)} {esc(event)}"><th scope="row" class="no"></th>'
            f'<td>{esc(event)}</td>' + "<td></td>" * (span - 2) + f'<td>{mn}</td></tr>' + notes_row(ds, fig, where, lead, span))


# ───────────────────────── 격자 (4단계 PG-06c) ─────────────────────────


END_WORD = {"ignored": "ignored", "impossible": "impossible", "handled": "handled"}   # 네 칸짜리 행의 결말. 원문의 첫 낱말이다


def grid_html(feat, states, fig, result=None):
    """lifecycle 의 격자(설계 3.3절 "격자 도판"): 상태 × 받는 사건의 칸마다 그 칸을 덮는 행의 번호와 결말이고, 빈칸은 빈 상자다.

    접어 둔다(<details>). 재료는 파서의 행 목록이다. 상태는 states(어휘가 정한 상태의 차례. 부르는 쪽이 어휘에서 넘긴다)에
    행에만 나오는 상태를 더하고, 사건은 observes 의 received 에 행에만 나오는 사건을 더한다. 결말은 다음 상태나 네 칸짜리
    행의 첫 낱말(ignored, impossible, handled)이다. 행 번호는 표의 그 행으로 가는 고리이고, 결과에 빈칸의 진단이 있으면
    빈 상자는 표의 점선 빈 행으로 가는 고리다. 검사 논리는 없다: 칸을 덮는 행을 늘어놓을 뿐 겹침이나 조건은 보지 않는다."""
    rows = feat.rows
    sts = list(states or [])
    evs = list(getattr(feat, "received", None) or [])
    for r in rows:
        sts += [x for x in r["in"] if x not in sts]
        evs += [x for x in r["on"] if x not in evs]
    cover = {}
    for r in rows:
        for st in r["in"]:
            for ev in r["on"]:
                cover.setdefault((st, ev), []).append(r)
    by_cell = located(result or {}, "lifecycle")[1]
    empties = sum(1 for st in sts for ev in evs if (st, ev) not in cover)
    total = len(sts) * len(evs)
    head = "".join(f'<th scope="col">{esc(ev)}</th>' for ev in evs)
    body = []
    for st in sts:
        cells = []
        for ev in evs:
            rs = cover.get((st, ev))
            if rs:
                cells.append("<td>" + "<br>".join(
                    f'<a href="#{esc(fig)}-r{esc(r["id"])}">{esc(r["id"])}</a> '
                    f'{esc(r["next"] if r["kind"] == "transition" else END_WORD.get(r["kind"], r["kind"]))}' for r in rs) + "</td>")
            else:
                box = '<span class="box" lang="ko">빈칸</span>'
                if (st, ev) in by_cell:
                    box = f'<a href="#{esc(cell_id(fig, st, ev))}">{box}</a>'
                cells.append(f'<td class="void">{box}</td>')
        body.append(f'<tr><th scope="row">{esc(st)}</th>{"".join(cells)}</tr>')
    cap = f"상태 {len(sts)} × 사건 {len(evs)} = {total}칸 · 빈칸 {empties}"
    return (f'<details class="grid" id="{esc(fig)}-grid"><summary>격자 · {esc(cap)}</summary><div class="scroll">'
            f'<table class="grid" lang="en" translate="no"><caption lang="ko">상태(행) × 받는 사건(열). 칸마다 그 칸을 덮는 행의 번호와 결말</caption>'
            f'<thead><tr><td></td>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div></details>')


# ───────────────────────── 문장의 자리와 조판 ─────────────────────────
#
# 표 밖의 절(가정, 타이머, 불변식, 기한, 위임, 관할 밖, 예시)에 걸린 결과는 그 문장 아래에 둔다(설계 3.4절 2, 표의 3과 8).
# 자리(div.st 의 id 와 data-statement, 그 아래의 결과, 방주의 라벨)는 4단계 PG-06b 의 것이다. PG-06c 가 그 자리 안의 문장을
# 조판한다(설계 3.3절 "표 밖의 절"): 문장 번호(A1, I1, L1)는 왼쪽 여백에 내어 걸고(span.sn), 문장의 글은 원문의 줄마다 한
# 블록이고 pre-wrap 과 내어쓰기로 판면 안에서 접는다. requires 줄은 방주의 증거 표시가 된다. 주석(-- 뒤)은 싣지 않는다.
# 낱말은 바꾸지 않는다: 줄마다 data-line 을 달고, 빌드가 그 줄의 낱말을 원문의 줄과 견준다(press/build.py 의 check_lines).

STATUS = {"met": "충족", "trusted": "신뢰", "unmet": "미달"}   # 감사 표의 상태 낱말. 검사기가 찍는 낱말과 같다(test_press)


def strip_comment(line):
    """줄에서 주석(-- 의 첫 자리부터 줄 끝까지)을 지운다. 검사기가 주석을 지우는 규칙과 같다."""
    at = line.find("--")
    return line[:at] if at >= 0 else line


def statements_of(feat):
    """{문장 번호: 파서가 읽은 문장의 사전}."""
    return {st["id"]: st for _sec, attr in SECTION_OF for st in getattr(feat, attr, None) or []}


def statement_spans(feat, lines):
    """진술의 문장마다 (절, 번호, 첫 줄, 끝 줄). 줄 번호는 1부터다. 첫 줄은 파서가 읽은 문장의 line 이고, 끝 줄은 다음 문장이나
    다음 절 머리의 앞이다. 끝의 빈 줄과 주석뿐인 줄은 뺀다. lines 는 그 진술 파일의 줄 목록이다.

    파서가 문장을 묶는 규칙을 따른다(goethe_lang/syntax.py 의 parse_stmts, parse_feature). 타이머(observes 의 timer)는 한 줄이고,
    맨 앞 칸에서 시작하는 줄(머리줄)에서 문장이 끝난다. 문장 안의 'none' 줄은 statement_lines 가 뺀다."""
    starts = sorted((s["line"], sec, s["id"]) for sec, attr in SECTION_OF
                    for s in getattr(feat, attr, None) or [] if s.get("line"))
    heads = sorted((getattr(feat, "section_lines", None) or {}).values())
    tops = [n for n in range(1, len(lines) + 1) if lines[n - 1][:1].strip() and not lines[n - 1].startswith("--")]
    out = []
    for k, (ln, sec, sid) in enumerate(starts):
        nxt = ([starts[k + 1][0]] if k + 1 < len(starts) else []) + [h for h in heads if h > ln] + [t for t in tops if t > ln]
        end = ln if sec == "observes" else min(nxt + [len(lines) + 1]) - 1
        while end > ln and (not lines[end - 1].strip() or lines[end - 1].strip().startswith("--")):
            end -= 1
        out.append((sec, sid, ln, end))
    return out


def requires_words(line):
    """'requires checked, tested'(또는 'requires: …') 꼴의 줄이면 그 낱말들, 아니면 None. 파서의 부속 절 규칙과 같다."""
    m = re.match(r"^requires\b\s*:?\s*(.*)$", strip_comment(line).strip())
    if m is None:
        return None
    return {x.strip() for x in m.group(1).split(",") if x.strip()} or None


def statement_lines(lines, a, b, sid, requires=None):
    """문장 하나(a~b 줄)의 조판 재료. (번호를 내어 걸었는가, [(줄 번호, 글)], requires 줄 (줄 번호, 글) 또는 None) 이다.

    첫 줄의 맨 앞 낱말이 파서가 읽은 문장 번호이면 그것을 떼어 내어 걸고, 글은 번호 뒤의 글이다. 이어진 줄은 첫 줄의 글이
    시작하는 칸까지 들여쓰기를 걷는다(그보다 더 들인 칸은 남긴다). 주석은 지우고, 주석과 빈 줄뿐인 줄은 뺀다. 파서가 읽은
    요구 증거(requires)와 낱말이 같은 requires 줄 하나는 글에서 빼어 방주로 보낸다."""
    first = strip_comment(lines[a - 1]).rstrip()
    body = first.lstrip()
    col = len(first) - len(body)
    hung = body.split()[:1] == [sid]
    if hung:
        rest = body[len(sid):]
        body = rest.lstrip()
        col += len(sid) + len(rest) - len(body)
    out, req = [(a, body)], None
    for n in range(a + 1, b + 1):
        t = strip_comment(lines[n - 1]).rstrip()
        if not t.strip() or t.strip() == "none":   # 파서는 문장 안의 none 줄을 건너뛴다. 그 줄은 문장이 아닌 줄로 싣는다
            continue
        lead = len(t) - len(t.lstrip())
        if req is None and requires and requires_words(t) == set(requires):
            req = (n, t.strip())
            continue
        out.append((n, t[min(lead, col):]))
    return hung, out, req


def evidence_marks(audit):
    """감사 결과에서 문장마다의 증거 표시: {문장 번호: ((글, 별색, 순위), 그 행의 진단)}. 글은 '<requires> <상태>'다
    (설계 3.4절 표의 8: "증거는 문장 옆 방주에 requires 낱말과 충족/미달")."""
    out = {}
    for r in (audit or {}).get("rows") or []:
        word = STATUS.get(r.get("status"), str(r.get("status")))
        req = ", ".join(r.get("requires") or []) or "-"
        out[r["statement"]] = ((f"{req} {word}", r.get("status") == "unmet", -1, -1), r.get("diagnostic"))
    return out


def plain_html(items, fig, glossary=None):
    """문장이 아닌 줄들(observes 의 received 따위)의 조판: 들여쓰기를 걷은 원문의 줄."""
    if not items:
        return ""
    return ('<pre class="stx plain" lang="en" translate="no">'
            + "".join(f'<span class="l" data-line="{n}">{esc(t)}\n</span>' for n, t in items) + "</pre>")


def statement_block(st_dict, sec, sid, a, b, lines, fig, ds, own, order, where, glossary=None):
    """문장 하나의 조판(div.st). own 은 감사의 증거 표시(evidence_marks 의 값)이고 없으면 requires 줄을 증거 표시로 둔다."""
    hung, body, req = statement_lines(lines, a, b, sid, (st_dict or {}).get("requires"))
    names = glossed({k: v for k, v in (st_dict or {}).items() if k not in ("id", "text", "line")}, glossary)
    place = "s" + sid
    marks = ([own[0]] if own else []) + diag_marks([d for d in ds if not (own and own[1] == d)], order)
    st_id = f"{fig}-s{sid}"
    sn = f'<span class="sn" lang="en" translate="no" data-line="{a}">{esc(sid)}</span> ' if hung else ""
    text = "".join(f'<span class="l" data-line="{n}">{link_names(t, names, fig, place)}\n</span>' for n, t in body)
    ev = None if own else req
    nh = "" if hung else ' nh'   # 번호를 내어 걸지 못한 문장(timer T1 : … 처럼 번호가 맨 앞이 아닌 줄)은 판면의 첫 칸에서 시작한다
    return (f'<div class="st{nh}" id="{esc(st_id)}" data-statement="{esc(sid)}" data-section="{esc(sec)}">{sn}'
            f'<pre class="stx" lang="en" translate="no">{text}</pre>'
            + margin_html(marks, st_id, ev)
            + glosses_html(names, glossary, fig, place)
            + (f'<div class="res" lang="ko">{"".join(note_html(d, fig, where) for d in ds)}</div>' if ds else "")
            + "</div>")


def section_bounds(feat, lines, sec):
    """절 sec 의 (머리줄, 끝 줄). 끝 줄은 다음 절 머리의 앞이다."""
    heads = getattr(feat, "section_lines", None) or {}
    h = heads[sec]
    return h, min([ln for ln in heads.values() if ln > h] + [len(lines) + 1]) - 1


def statements_html(feat, lines, result, text, fig, sections, audit=None, only_marked=False, glossary=None, bound_note=True):
    """표 밖의 절의 문장과 그 아래의 결과(설계 3.4절 2). sections 의 절을 원문의 차례로 싣는다.

    절마다 머리줄(원문 그대로)을 작은 표제로 두고, 문장마다 div.st(id <fig>-s<번호>)에 조판된 문장과 방주의 라벨과 그
    문장에 걸린 결과를 둔다. 절 안의 문장이 아닌 줄(observes 의 received 따위)은 원문의 차례 그 자리에 둔다. 절 머리에 걸린
    결과(절 누락 따위)는 그 표제 아래에 둔다. 진술에 없는 절이 빠졌다는 진단이 있으면 정해진 차례의 제자리에 점선 절 머리를
    둔다(3.4절 표의 2). audit(감사 결과)를 주면 문장마다 감사의 증거 표시를 방주에 두고, 주지 않으면 원문의 requires 줄을
    둔다. only_marked 이면 결과나 감사의 증거 표시가 있는 문장만 싣는다(문장이 아닌 줄은 싣지 않는다). glossary 를 주면
    정의 이름이 이름 풀이로 가는 고리가 된다."""
    where = proof_map(result, proof_lines(text))
    _r, _c, head, _away, by_stmt = located(result, sections)
    order = result_order(result)
    ev = evidence_marks(audit)
    heads = getattr(feat, "section_lines", None) or {}
    spans = statement_spans(feat, lines)
    sts = statements_of(feat)
    missing = {(d.get("params") or {}).get("section") for d in head if d.get("code") == "missing-section"}
    out = ['<div class="stmts">']
    bound = [d for d in head if d.get("code") == "truncated"]   # 탐색의 상태 상한: 도판 머리의 조판자 주
    if bound and bound_note:
        out.append('<div class="res" lang="ko">' + "".join(note_html(d, fig, where) for d in bound) + "</div>")
    for sec in [s for s in STATEMENT_SECTIONS if s in sections_of(sections)]:
        sec_head = [d for d in head if (d.get("location") or {}).get("section") == sec]
        mine = [sp for sp in spans if sp[0] == sec]
        if only_marked:
            mine = [sp for sp in mine if sp[1] in by_stmt or sp[1] in ev]
            if not mine and not sec_head:
                continue
        if sec in heads:
            hl = strip_comment(lines[heads[sec] - 1]).rstrip()
            out.append(f'<p class="sh" id="{esc(fig)}-h-{esc(sec)}" data-line="{heads[sec]}">{code(hl)}</p>')
        elif sec in missing:
            out.append(f'<p class="sh missing" id="{esc(fig)}-h-{esc(sec)}">{code(sec)}</p>')
        if sec_head:
            sid = f"{fig}-h-{sec}"
            out.append(f'<div class="res" lang="ko">' + margin_html(diag_marks(sec_head, order), sid)
                       + "".join(note_html(d, fig, where) for d in sec_head) + "</div>")
        plain = []
        if sec in heads and not only_marked:
            h, e = section_bounds(feat, lines, sec)
            covered = set()
            for _s, sid_, a, b in spans:
                if _s == sec:
                    _hung, body, req = statement_lines(lines, a, b, sid_, (sts.get(sid_) or {}).get("requires"))
                    covered |= {n for n, _t in body} | ({req[0]} if req else set())
            plain = [(n, strip_comment(lines[n - 1]).strip()) for n in range(h + 1, e + 1)
                     if n not in covered and strip_comment(lines[n - 1]).strip()]
        items = sorted([(a, "st", sp) for sp in mine for a in [sp[2]]] + [(n, "pl", (n, t)) for n, t in plain],
                       key=lambda x: x[0])
        run = []
        for _n, kind, item in items:
            if kind == "pl":
                run.append(item)
                continue
            out.append(plain_html(run, fig))
            run = []
            _sec, sid, a, b = item
            out.append(statement_block(sts.get(sid), sec, sid, a, b, lines, fig, by_stmt.get(sid, []), ev.get(sid), order,
                                       where, glossary))
        out.append(plain_html(run, fig))
    out.append("</div>")
    return "".join(out)


# ───────────────────────── 기능 파일 전체의 조판 (4단계 PG-06c) ─────────────────────────


def lifecycle_requires_line(feat, lines):
    """lifecycle 절의 requires 줄 (줄 번호, 글). 파서가 읽은 요구 증거와 낱말이 같은 줄이다(파서는 마지막 requires 줄을 쓰므로
    뒤에서부터 찾는다). 없으면 None."""
    req = getattr(feat, "lifecycle_requires", None)
    if not req or "lifecycle" not in (getattr(feat, "section_lines", None) or {}):
        return None
    h, e = section_bounds(feat, lines, "lifecycle")
    for n in range(e, h, -1):
        if requires_words(lines[n - 1]) == set(req):
            return n, strip_comment(lines[n - 1]).strip()
    return None


def lifecycle_tail(feat, lines):
    """lifecycle 절에서 표의 줄(| 로 시작)이 아닌 줄들 [(줄 번호, 글)]. requires 줄이 여기에 든다. 표 아래에 원문 그대로 싣는다."""
    h, e = section_bounds(feat, lines, "lifecycle")
    out = []
    for n in range(h + 1, e + 1):
        t = strip_comment(lines[n - 1]).strip()
        if t and not t.startswith("|"):
            out.append((n, t))
    return out


# 기능 파일의 절의 정해진 차례(goethe-lang design.md 의 절 순서). 빠진 절의 점선 머리를 제자리에 두는 데 쓴다(3.4절 표의 2)
SECTION_ORDER = ("assumes", "observes", "lifecycle", "always", "within", "delegated", "outside", "examples")


def feature_html(feat, lines, fig, result=None, text="", audit=None, glossary=None, states=None):
    """기능 파일 전체의 조판(설계 3.3절. 10절 4단계의 산출물 "기능 파일 전체의 조판"). 부록 가가 싣고, 6단계의 조판 화면이
    다시 쓴다.

    머리줄(feature, approved:)은 원문의 줄 그대로, 절은 원문의 차례로 둔다. lifecycle 은 조판된 표(lifecycle_table)와 표가
    아닌 줄(requires 줄. 증거 표시의 꼴)과 접어 둔 격자(grid_html)이고, 표 밖의 절은 조판된 문장(statements_html)이고, 그 밖의
    절(observes)은 머리와 원문의 줄이다. result 와 text 를 주면 결과가 그 자리에 놓인다(없으면 결과 없이 진술만이다). 탐색의 상태
    상한은 머리에 한 번, 진술에 없는 절의 점선 머리는 정해진 차례의 제자리에 둔다. 주석은 싣지 않으므로 머리에 "주석 n줄은 원문
    보기에 있습니다"를 적는다(설계 3.2절 조판 원칙 3). id 는 fig 를 앞에 단다."""
    result = result or {}
    where = proof_map(result, proof_lines(text)) if result else {}
    present = sorted((ln, sec) for sec, ln in (getattr(feat, "section_lines", None) or {}).items())
    first = present[0][0] if present else len(lines) + 1
    out = [f'<div class="ftype" id="{esc(fig)}">']
    comments = sum(1 for t in lines if "--" in t)
    if comments:
        out.append(f'<p class="tnote"><span class="lab">조판자 주</span> 주석 {comments}줄은 원문 보기에 있습니다.</p>')
    bound = [d for d in result.get("diagnostics") or [] if d.get("code") == "truncated"]
    if bound:
        out.append('<div class="res" lang="ko">' + "".join(note_html(d, fig, where) for d in bound) + "</div>")
    top = [(n, strip_comment(lines[n - 1]).rstrip()) for n in range(1, first) if strip_comment(lines[n - 1]).strip()]
    if top:
        out.append('<pre class="stx fhead" lang="en" translate="no">'
                   + "".join(f'<span class="l" data-line="{n}">{esc(t)}\n</span>' for n, t in top) + "</pre>")
    # 진술에 없는데 빠졌다는 진단이 있는 절은 정해진 차례로 그 뒤에 오는 첫 절 앞에 둔다
    names = [sec for _ln, sec in present]
    missing = [(d.get("params") or {}).get("section") for d in result.get("diagnostics") or []
               if d.get("code") == "missing-section"]
    seq = list(names)
    for m in [m for m in SECTION_ORDER if m in missing and m not in names and m in STATEMENT_SECTIONS]:
        later = [k for k, sec in enumerate(seq) if sec in SECTION_ORDER and SECTION_ORDER.index(sec) > SECTION_ORDER.index(m)]
        seq.insert(later[0] if later else len(seq), m)
    for sec in seq:
        if sec == "lifecycle":
            # 상태 상한은 머리에 한 번 두었으므로 표의 머리에는 다시 두지 않는다
            lc = dict(result, diagnostics=[d for d in result.get("diagnostics") or [] if d.get("code") != "truncated"]) if bound else result
            out.append(f'<div class="scroll lcwrap">{lifecycle_table(feat, lc, text, fig, glossary)}</div>')
            for n, t in lifecycle_tail(feat, lines):
                out.append(f'<p class="req"><span class="ev" lang="en" translate="no" data-line="{n}">{esc(t)}</span></p>')
            out.append(grid_html(feat, states, fig, result))
        elif sec in STATEMENT_SECTIONS:
            out.append(statements_html(feat, lines, result, text, fig, sec, audit, glossary=glossary, bound_note=False))
        else:
            h, e = section_bounds(feat, lines, sec)
            hl = strip_comment(lines[h - 1]).rstrip()
            body = [(n, strip_comment(lines[n - 1]).strip()) for n in range(h + 1, e + 1) if strip_comment(lines[n - 1]).strip()]
            out.append(f'<div class="stmts"><p class="sh" id="{esc(fig)}-h-{esc(sec)}" data-line="{h}">{code(hl)}</p>'
                       + plain_html(body, fig) + "</div>")
    out.append("</div>")
    return "".join(out)


# ───────────────────────── 자리별 결과 (진술을 싣지 않는 쪽) ─────────────────────────


def place_key(d):
    """진술을 싣지 않는 쪽(부록 나)에서 진단을 모을 자리. 없으면 None."""
    section, row, stmt = ref_of(d)
    params = d.get("params") or {}
    if d.get("code") == "truncated":
        return ("bound",)
    if not section:
        return None
    if row is not None:
        return ("row", row)
    if d.get("code") in ("empty-cell", "empty-cell-reached") and "state" in params and "event" in params:
        return ("cell", params["state"], params["event"])
    if stmt is not None:
        return ("stmt", section, stmt)
    return ("sec", section)


def place_name(key):
    if key[0] == "row":
        return code(f"lifecycle #{key[1]}")
    if key[0] == "cell":
        return code("lifecycle") + " " + code(f"{key[1]} × {key[2]}")
    if key[0] == "stmt":
        return code(f"{key[1]} {key[2]}")
    if key[0] == "bound":
        return "탐색의 상태 상한"
    return code(key[1])


def places_html(result, text, fig, skip_sections=()):
    """진술을 싣지 않는 쪽의 결과의 자리. 자리(행, 빈칸, 문장, 절)마다 그 이름과 방주의 라벨과 그 아래의 결과다.

    자리는 결과의 차례로 처음 나온 곳의 차례다. 이름은 진술의 행과 문장 대신 선다(설계 3.4절 2). 진단의 차례와 자리는
    구조화된 결과의 ref 그대로다. skip_sections 의 절(같은 쪽의 다른 자리가 싣는 절)은 뺀다."""
    where = proof_map(result, proof_lines(text))
    stopped = result.get("errors") or []
    groups_, order = {}, []
    for d in result.get("diagnostics") or []:
        if d in stopped:
            continue
        key = place_key(d)
        if key is None or ref_of(d)[0] in skip_sections:
            continue
        if key not in groups_:
            groups_[key] = []
            order.append(key)
        groups_[key].append(d)
    if not order:
        return ""
    by_row = {k[1]: groups_[k] for k in order if k[0] == "row"}
    seq = result_order(result)
    rmarks = row_marks(by_row, seq)
    out = ['<div class="places">']
    for n, key in enumerate(order, 1):
        ds = groups_[key]
        pid = f"{fig}-at{n}"
        marks = rmarks.get(key[1], []) if key[0] == "row" else diag_marks(ds, seq)
        out.append(f'<div class="place" id="{esc(pid)}" data-place="{esc(" ".join(str(x) for x in key))}">'
                   f'<p class="pk">{place_name(key)}</p>' + margin_html(marks, pid)
                   + f'<div class="res" lang="ko">{"".join(note_html(d, fig, where) for d in ds)}</div></div>')
    out.append("</div>")
    return "".join(out)


# ───────────────────────── 명령마다의 결과 ─────────────────────────


def step_heading(lines, n):
    """check 의 [n/4] 머리줄(번호 뒤의 글)과 그 줄 번호. 없으면 (None, None)."""
    k = find_line(lines, lambda ln: ln.startswith(f"[{n}/4] "))
    return (lines[k][len(f"[{n}/4] "):], k) if k is not None else (None, None)


def usage_html(result, text, fig, linked=False):
    """행별 시나리오의 인쇄 상태: 표 뒤의 용례 목록(설계 3.4절 표의 4). 행마다 사건열과 ⇒ 결과다.

    linked 이면 행 번호가 같은 도판의 표의 그 행으로 간다."""
    rows = result.get("rows") if result.get("command") == "check" else None
    if not rows:
        return ""
    lines = proof_lines(text)
    head, k = step_heading(lines, 3)
    items = []
    for r in rows:
        no = esc(f"#{r['row']}")
        no = f'<a href="#{esc(fig)}-r{esc(r["row"])}">{no}</a>' if linked else no
        outcome = (r.get("outcome") or {}).get("text", "")
        items.append(f'<li id="{esc(fig)}-u{esc(r["row"])}"><span class="no">{no}</span> {code(trace_text(r.get("trace") or []))}'
                     f'<span class="out">⇒ {code(outcome)}</span></li>')
    return (f'<div class="usage"><p class="uh">{proof_link(fig, k, esc(head or "행별 시나리오"))}</p>'
            f'<ol>{"".join(items)}</ol></div>')


def examples_html(result, text, fig):
    """예시의 인쇄 상태: 예시마다 왼쪽에 통과(먹)나 충돌(별색)(설계 3.4절 표의 4)."""
    exs = result.get("examples") if result.get("command") == "check" else None
    if not exs:
        return ""
    lines = proof_lines(text)
    where = proof_map(result, lines)
    head, k = step_heading(lines, 4)
    items = []
    for ex in exs:
        d = ex.get("diagnostic")
        if d:
            lab = proof_link(fig, where.get(id(d)), f'<span class="lab{" spot" if is_spot(d) else ""}">{esc(d.get("label") or "")}</span>')
        else:
            lab = '<span class="lab">통과</span>'
        items.append(f'<li id="{esc(fig)}-e{esc(ex["id"])}">{lab} {code(ex["id"])} '
                     f'{code(trace_text(ex.get("trace") or []) + "  ⇒  " + str(ex.get("expect", "")))}</li>')
    return (f'<div class="exs"><p class="uh">{proof_link(fig, k, esc(head or "예시"))}</p>'
            f'<ul>{"".join(items)}</ul></div>')


QUESTION = ("시나리오", "현재 진술", "변이")   # 판별 질문의 지문. 낱말은 교정지의 머리와 같다(test_press 가 견준다)


def question_section(q, n_all, lines, fig):
    """판별 질문 하나의 지문(질문의 머리, 시나리오와 개체 내용, 현재 진술, 변이). (교정지의 그 머리줄 번호, HTML) 을 돌려준다.
    questions_html 과 문답 도판(press/build.py 의 qa_html)이 같이 쓴다."""
    k = find_line(lines, lambda ln: ln.startswith(f"  질문 {q['n']} / {n_all} "))
    obj = f' <span class="obj">[{esc(q.get("order", ""))}: {esc(q.get("lines", ""))}]</span>' if q.get("order") else ""
    return k, (f'<section class="q" id="{esc(fig)}-q{esc(q["n"])}" aria-labelledby="{esc(fig)}-q{esc(q["n"])}-h">'
               f'<p class="qh" id="{esc(fig)}-q{esc(q["n"])}-h">{proof_link(fig, k, esc("질문 %s / %s" % (q["n"], n_all)))} '
               f'{code(q.get("target", ""))}</p>'
               + cmp_line(QUESTION[0], trace_text(q.get("trace") or []), obj)
               + cmp_line(QUESTION[1], str(q.get("current", "")))
               + cmp_line(QUESTION[2], str(q.get("mutant", "")), f' <span class="obj">({esc(q.get("change", ""))})</span>')
               + "</section>")


def answered_html(result, text, fig):
    """질문을 다시 뽑은 뒤의 두 줄(문답 도판의 [현재 진술] 뒤. 10절 5단계 조건 4): 교정지의 "이미 답한 변이 n개" 머리줄과 그
    변이들, "사람이 답해야 하는 질문 n개" 머리줄. 두 머리줄은 교정지의 그 줄 그대로이고 교정지의 그 줄로 잇는다. 변이들은
    questions_html 의 끝 작은 글씨와 같은 꼴로 구조화된 결과에서 짓는다."""
    if result.get("command") != "questions":
        return ""
    lines = proof_lines(text)
    out = ['<div class="qs answered">']
    items = result.get("answered") or []
    if items:
        hk = find_line(lines, lambda ln: ln.startswith("이미 답한 변이 "))
        out.append(f'<div class="qg"><p class="rh">{proof_link(fig, hk, esc(lines[hk]) if hk is not None else "")}</p><ul>'
                   + "".join(f'<li>{code(x.get("target", ""))}: {esc(x.get("change", ""))}  ⇒  {esc(", ".join(x.get("examples") or []))}</li>'
                             for x in items) + "</ul></div>")
    k = find_line(lines, lambda ln: ln.startswith("사람이 답해야 하는 질문 "))
    if k is not None:
        out.append(f'<p class="qhead">{proof_link(fig, k, esc(lines[k]))}</p>')
    out.append("</div>")
    return "".join(out)


def questions_html(result, text, fig):
    """판별 질문의 인쇄 상태(설계 3.4절 표의 6. 7장의 본문 속 문답). 질문마다 지문(시나리오와 개체 내용), 현재 진술, 변이다.

    답 단추(현재 진술, 변이, 둘 다 아님)는 싣지 않는다. 누를 수 있는 단추는 스크립트가 붙이는 것이고(설계 3.2절 "살아 있는
    자리", 5단계의 문답 도판), 스크립트가 꺼진 쪽에 죽은 단추를 남기지 않는다. 기각한 변이, 구별되지 않는 변이, 이미 답한
    변이는 끝에 작은 글씨로 둔다. 무리의 머리는 교정지의 그 머리줄 그대로다."""
    if result.get("command") != "questions":
        return ""
    lines = proof_lines(text)
    where = proof_map(result, lines)
    opened = result.get("open") or []
    out = ['<div class="qs">']
    n_all = len(opened)
    first = None
    for q in opened:
        k, sec = question_section(q, n_all, lines, fig)
        first = k if first is None else first
        out.append(sec)
    h = heading_at(lines, first)
    if h is not None:
        out.insert(1, f'<p class="qhead">{proof_link(fig, h, esc(lines[h]))}</p>')
    rest = []

    def group(items, start, render):
        if not items:
            return
        k = find_line(lines, start(items[0]))
        hk = heading_at(lines, k)
        title = esc(lines[hk]) if hk is not None else ""
        rest.append(f'<div class="qg"><p class="rh">{proof_link(fig, hk, title)}</p><ul>'
                    + "".join(f"<li>{render(x)}</li>" for x in items) + "</ul></div>")

    def mut(x, tail=""):
        return f'{code(x.get("target", ""))}: {esc(x.get("change", ""))}{tail}'

    group(result.get("excluded") or [], lambda x: lambda ln: ln.startswith(f"  - {x.get('target')}: {x.get('change')}"),
          lambda x: mut(x, f'  ⇒  {esc(", ".join(x.get("by") or []))}'))
    inactive = result.get("inactive") or []
    if inactive:
        k = where.get(id(inactive[0]))
        hk = heading_at(lines, k)
        rest.append(f'<div class="qg"><p class="rh">{proof_link(fig, hk, esc(lines[hk]) if hk is not None else "")}</p>'
                    + "".join(note_html(d, fig, where) for d in inactive) + "</div>")
    group(result.get("indistinguishable") or [], lambda x: lambda ln: ln.startswith(f"  - {x.get('target')}: {x.get('change')}"),
          mut)
    group(result.get("answered") or [], lambda x: lambda ln: ln.startswith(f"  - {x.get('target')}: {x.get('change')}"),
          lambda x: mut(x, f'  ⇒  {esc(", ".join(x.get("examples") or []))}'))
    if rest:
        out.append('<div class="qrest">' + "".join(rest) + "</div>")
    out.append("</div>")
    return "".join(out)


# 의미 diff 의 네 무리(설계 3.4절 표의 7). 머리는 교정지의 머리줄과 같은 낱말로 시작한다(test_press 가 견준다)
DIFF_GROUPS = (("behaviour", "동작의 차이"), ("guarantees", "보증의 변화"), ("self_check", "두 진술의 자체 검사"),
               ("conflicts", "사람이 이전에 답한 예시와의 충돌"))
BEFORE_AFTER = ("이전", "이후")


def diff_html(result, text, fig):
    """의미 diff 의 인쇄 상태(설계 3.4절 표의 7. 8장 도판). 동작의 차이(시나리오와 이전, 이후 두 줄), 보증의 변화(약화는
    별색), 두 진술의 자체 검사, 예시와의 충돌, 판정이다. 무리가 비었으면 교정지의 그 무리의 첫 줄을 그대로 싣는다
    ("없음", "통과"). 판정은 교정지의 '판정:' 줄 그대로다."""
    if result.get("command") != "diff":
        return ""
    lines = proof_lines(text)
    where = proof_map(result, lines)
    out = ['<div class="diff">']
    for key, title in DIFF_GROUPS:
        k = find_line(lines, lambda ln, t=title: ln.startswith(t))
        if k is None:
            continue
        items = result.get(key) or []
        body = []
        if key == "behaviour":
            for b in items:
                body.append(f'<p class="trace">{esc("시나리오: " + trace_text(b.get("trace") or []))}</p>'
                            + cmp_line(BEFORE_AFTER[0], str(b.get("before", "")))
                            + cmp_line(BEFORE_AFTER[1], str(b.get("after", ""))))
        else:
            for d in items:
                loc = d.get("location") or {}
                at = code(f"{loc['file']}:{loc['line']}") + " " if key == "self_check" and loc.get("line") else ""
                body.append(_diff_note(d, fig, where, at))
        if not items and k + 1 < len(lines) and lines[k + 1].startswith("  "):
            body.append(f'<p class="msg">{esc(lines[k + 1].strip())}</p>')
        out.append(f'<section class="dg" data-group="{key}"><p class="dh">{proof_link(fig, k, esc(lines[k]))}</p>'
                   + "".join(body) + "</section>")
    v = find_line(lines, lambda ln: ln.startswith("판정: "))
    if v is not None:
        lab = lab_html(lines[v], bool(result.get("weakened")))
        out.append(f'<p class="dv">{proof_link(fig, v, lab)}</p>')
    out.append("</div>")
    return "".join(out)


def _diff_note(d, fig, where, at):
    """diff 의 한 줄: 라벨(별색은 고칠 곳), 자리(<파일>:<줄>), 문장. 탐색의 문제는 시나리오를 그 아래에 둔다."""
    lab = proof_link(fig, where.get(id(d)), f'<span class="lab{" spot" if is_spot(d) else ""}">{esc(d.get("label") or "")}</span>')
    who = f"[{d['who']}] " if d.get("who") is not None else ""
    out = f'<p class="msg">{lab} {at}{esc(who + (d.get("message") or ""))}</p>'
    sc = scenario(d)
    if sc:
        out += f'<p class="trace">{esc(sc)}</p>'
    return out


AUDIT_HEAD = ("문장", "요구", "상태", "달성한 증거")   # 감사 표의 머리. 교정지의 머리줄과 같은 낱말이다(test_press 가 견준다)


def audit_html(result, text, fig):
    """감사 보고의 인쇄 상태(설계 3.4절 표의 8). 장부의 무효와 로그 위반, 문장별 요구 증거와 달성 증거의 전체 표, 신뢰 목록,
    승인의 주의다. 신뢰 목록은 부록으로 밀지 않고 본문 크기로 둔다(안내서가 반드시 읽으라고 한 목록. guide-human.md 6장)."""
    if result.get("command") != "audit" or "rows" not in result:
        return ""
    lines = proof_lines(text)
    where = proof_map(result, lines)
    out = ['<div class="audit">']
    for d in [result.get("stale"), result.get("void")] + list(result.get("voids") or []):
        if d:
            out.append(f'<div class="res" lang="ko">{note_html(d, fig, where)}</div>')
    head_k = find_line(lines, lambda ln: ln.strip().startswith(AUDIT_HEAD[0]) and AUDIT_HEAD[3] in ln)
    trs = []
    for r in result["rows"]:
        word = STATUS.get(r.get("status"), str(r.get("status")))
        k = find_line(lines, lambda ln, r=r, w=word: ln.split()[:1] == [r["statement"]] and f" {w}  [" in ln,
                      head_k or 0)
        shown = "; ".join(r.get("evidence") or []) or ("증거 없음" if r.get("status") == "trusted" else "없음")
        spot = " spot" if r.get("status") == "unmet" else ""
        trs.append(f'<tr id="{esc(fig)}-a{esc(r["statement"])}"><th scope="row">{code(r["statement"])}</th>'
                   f'<td>{code(", ".join(r.get("requires") or []) or "-")}</td>'
                   f'<td>{proof_link(fig, k, lab_html(word, bool(spot)))}</td>'
                   f'<td>{code(shown).replace("@", "@<wbr>")}</td></tr>')   # 파일의 이름과 지문 사이에서 꺾인다
    cap = esc(lines[0]) if lines else ""
    out.append(f'<div class="scroll"><table class="tb audit"><caption>{proof_link(fig, 0 if lines else None, cap)}</caption>'
               '<thead><tr>' + "".join(f'<th scope="col">{esc(h)}</th>' for h in AUDIT_HEAD) + '</tr></thead>'
               f'<tbody>{"".join(trs)}</tbody></table></div>')
    empty = [r["diagnostic"] for r in result["rows"]
             if r.get("diagnostic") and r["diagnostic"].get("code") in ("requires-empty", "assumed-not-allowed")]
    if empty:
        out.append('<div class="res" lang="ko">' + "".join(note_html(d, fig, where) for d in empty) + "</div>")
    out.append(trust_html(lines, fig))
    notes = [result.get(k) for k in ("unapproved", "unbound", "approval_stale") if result.get(k)]
    if notes:
        out.append('<div class="res" lang="ko">' + "".join(note_html(d, fig, where) for d in notes) + "</div>")
    out.append("</div>")
    return "".join(out)


def audit_column_html(fig, heads, stages, text):
    """감사 열(설계 3.4절 표의 8. 10절 5단계 조건 3, PG-07c). 장부를 비운 데서 증거를 한 명령씩 쌓으며 돌린 감사를 열 하나씩
    놓은 표다. heads 는 열마다 머리의 HTML, stages 는 열마다 감사의 구조화된 결과, text 는 마지막 열의 교정지 글(캡션은 그 첫 줄,
    감사 표와 같다)이다. 행은 문장이고(마지막 감사의 차례), 칸은 그 감사의 상태 낱말(충족, 신뢰, 미달. 미달은 별색)이다. 끝 행은
    열마다의 미달 건수다. 열과 그 칸에는 data-stage 를 단다(static/book.js 가 그 열까지만 보인다). 스크립트가 없으면 모든 열이
    보인다."""
    ids = [r["statement"] for r in stages[-1]["rows"]]
    for res in stages:
        if [r["statement"] for r in res["rows"]] != ids:
            raise ValueError("감사 열의 감사마다 문장이 다릅니다.")
    by = [{r["statement"]: r for r in res["rows"]} for res in stages]
    lines = proof_lines(text)
    cap = esc(lines[0]) if lines else ""
    out = [f'<div class="scroll"><table class="tb audit column" id="{esc(fig)}-col"><caption>{cap}</caption><thead><tr>'
           + f'<th scope="col">{esc(AUDIT_HEAD[0])}</th><th scope="col">{esc(AUDIT_HEAD[1])}</th>'
           + "".join(f'<th scope="col" data-stage="{k}">{h}</th>' for k, h in enumerate(heads)) + "</tr></thead><tbody>"]
    for sid in ids:
        last = by[-1][sid]
        cells = []
        for k, rows in enumerate(by):
            r = rows[sid]
            word = STATUS.get(r.get("status"), str(r.get("status")))
            cells.append(f'<td data-stage="{k}">{lab_html(word, r.get("status") == "unmet")}</td>')
        out.append(f'<tr id="{esc(fig)}-c{esc(sid)}"><th scope="row">{code(sid)}</th>'
                   f'<td>{code(", ".join(last.get("requires") or []) or "-")}</td>' + "".join(cells) + "</tr>")
    out.append(f'</tbody><tfoot><tr><th scope="row" colspan="2">{lab_html(STATUS["unmet"], False)}</th>'
               + "".join(f'<td data-stage="{k}">{int(res.get("unmet") or 0)}건</td>' for k, res in enumerate(stages))
               + "</tr></tfoot></table></div>")
    return "".join(out)


TRUST_HEADS = ("신뢰 목록", "이 단위가 기대는 것")   # 감사 보고의 그 묶음의 머리줄. C-37 의 검사기는 뒤의 것이다(제안 문서 9절)


def trust_html(lines, fig):
    """신뢰 목록: 교정지의 '신뢰 목록'(C-37 의 검사기에서는 '이 단위가 기대는 것') 머리줄과 그 아래 줄들을 글자 그대로 목록으로
    싣는다(진술 끝의 후기, 본문 크기)."""
    k = find_line(lines, lambda ln: ln in TRUST_HEADS)
    if k is None:
        return ""
    items = []
    for j in range(k + 1, len(lines)):
        if not lines[j].strip():
            break
        items.append(f'<li>{esc(lines[j].strip())}</li>')
    return (f'<section class="trust" lang="ko"><p class="th">{proof_link(fig, k, esc(lines[k]))}</p>'
            f'<ul>{"".join(items)}</ul></section>')


def result_blocks(result, text, fig, linked=False):
    """명령마다 표와 문장 밖에 두는 결과(용례 목록, 예시, 판별 질문, 의미 diff, 감사 표와 신뢰 목록). 없으면 빈 글."""
    return (usage_html(result, text, fig, linked) + examples_html(result, text, fig) + questions_html(result, text, fig)
            + diff_html(result, text, fig) + audit_html(result, text, fig))


# ───────────────────────── 해석 오류 ─────────────────────────


def parse_error_html(files, result, fig):
    """해석 오류의 자리(설계 3.4절 표의 1). 조판하지 않고 그 파일을 고정폭 원문으로 보인다.

    files 는 {파일 이름: 글}. 오류는 결과의 errors 의 첫 진단(검사기는 첫 오류 하나만 준다)이고, 그 path 의 파일을 싣는다.
    줄이 있으면 그 줄에 class bad(왼쪽에 별색 세로 괘선)를 달고 그 줄 아래에 검사기의 문장을 둔다. 줄이 없으면(어휘 파일)
    블록의 머리에 붙인다. 종료 3(검사기가 멈춤)은 조판자 주다. 돌려주는 것은 그 HTML 이고, 오류가 없으면 빈 글이다."""
    if result.get("exit") == 3:
        return '<p class="tnote"><span class="lab">조판자 주</span> 검사기가 이 원고를 읽다가 멈췄습니다.</p>'
    errs = result.get("errors") or []
    if not errs:
        return ""
    d = errs[0]
    loc = d.get("location") or {}
    name = loc.get("file") or ""
    msg = (f'<p class="msg"><span class="lab spot">{esc(d.get("label") or "오류")}</span> {esc(d.get("message") or "")}</p>')
    text = files.get(name) if name else None
    if text is None:
        name = next((n for n in files if n.endswith(".goethe")), "")
        text = files.get(name, "")
    lines = proof_lines(text) if text else []
    line = loc.get("line")
    spans = []
    for k, t in enumerate(lines, 1):
        bad = ' bad' if line == k else ""
        spans.append(f'<span class="l{bad}" data-line="{k}">{esc(t)}\n</span>')
        if line == k:
            spans.append(f'<span class="perr" lang="ko">{msg}</span>')
    head = "" if line else f'<div class="res" lang="ko">{msg}</div>'
    return (f'<div class="perror" data-file="{esc(name)}"><p class="ph">{code(name)}</p>{head}'
            f'<div class="scroll"><pre class="src" lang="en" translate="no">{"".join(spans)}</pre></div></div>')


# ───────────────────────── 판정 줄과 도판 밖 ─────────────────────────


WORD = {"pass": "통과", "fail": "실패"}


def verdict_line(result, text, fig):
    """판정 줄(설계 3.4절 1). 결과와 라벨별 개수이고, 개수마다 교정지의 첫 그 줄로 잇는다.

    결과의 낱말은 구조화된 결과의 summary 에서 얻는다. 명령이 멈췄으면(종료 2) 교정지의 첫 '오류:' 줄을 그대로 싣는다.
    check 는 오류와 충돌을 늘 센다. 다른 명령(test, questions, diff, monitor, audit)은 결과에 나온 라벨(불일치, 약화, 발견,
    미달, 위반, 주의 따위)을 처음 나온 차례로 세고, 판별 질문은 사람이 답해야 하는 질문의 수를 더한다.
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
    diags = result.get("diagnostics") or []
    if result.get("command") in (None, "check"):
        labels = ["오류", "충돌"]   # check 는 늘 둘을 센다(0 이어도)
    else:
        # 다른 명령은 결과에 나온 라벨을 처음 나온 차례로 센다. 참고(무게 note)는 세지 않는다
        labels = []
        for d in diags:
            if d.get("label") and d.get("severity") != "note" and d["label"] not in labels:
                labels.append(d["label"])
    for label in labels:
        ds = [d for d in diags if d.get("label") == label]
        piece = lab_html(f"{label} {len(ds)}", any(is_spot(d) for d in ds) if result.get("command") not in (None, "check") else bool(ds))
        k = min((where[id(d)] for d in ds if id(d) in where), default=None)
        parts.append(proof_link(fig, k, piece))
    # 원본에서 어긋나는 예시가 있으면 questions 는 변이를 만들지 않고 충돌로 끝나 open 이 없다. 그때는 질문의 수를 적지
    # 않는다(goethe-lang C-44 의 오류 3. 작업장의 판정 줄도 "사람이 답해야 하는 질문 N개" 줄이 있을 때만 적는다)
    if result.get("command") == "questions" and "open" in result:
        opened = result.get("open") or []
        k = find_line(lines, lambda ln: ln.startswith("  질문 1 / ")) if opened else None
        parts.append(proof_link(fig, k, lab_html(f"질문 {len(opened)}", False)))
    return '<p class="verdict" role="status">' + " · ".join(parts) + "</p>"


def outside_line(result, text, fig, part):
    """도판 밖의 절에 걸린 결과(설계 3.4절 3). "이 도판 밖: observes, examples E2" 꼴이다. 없으면 빈 글.

    part 는 도판이 보이는 절 하나나 그 목록이다. 참고(무게 note)는 모으지 않는다."""
    where = proof_map(result, proof_lines(text))
    away = located(result, part)[3]
    seen, items = set(), []
    for d in away:
        if d.get("severity") == "note":
            continue
        sec, row, stmt = ref_of(d)
        name = sec + (f" {stmt}" if stmt else "") + (f" #{row}" if row is not None else "")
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


def prior_sheets(prior, fig, bases=None, legend=None):
    """앞서 돈 명령마다의 교정지(명령이 둘인 연습의 도판. PG-18). prior 는 [(argv, 출력)] 이고 bases 는 그 명령들의 인쇄 상태의
    글이다(주면 달라진 줄에 표시가 붙는다). 도판의 교정지(마지막 명령) 뒤에 div.prior 하나로 놓고, 명령마다 머리(교정지 · 명령 ·
    범례)와 출력 전문을 싣는다. 머리의 꼴은 도판의 교정지 머리와 같다(legend 는 범례의 고리. 교정지 머리마다 하나다, 설계 3.4절 4).
    앞선 명령이 없으면 빈 글이다."""
    if not prior:
        return ""
    out = []
    for k, (argv, text) in enumerate(prior):
        base = bases[k] if bases is not None and k < len(bases) else None
        link = f' · <a class="legend" href="{esc(legend)}">범례</a>' if legend else ""
        out.append(f'<p class="ph">교정지 · <code lang="en" translate="no">{esc("python3 goethe.py " + " ".join(argv))}</code>{link}</p>'
                   + proof_sheet(text, f"{fig}-c{k + 1}", base))
    return '<div class="prior">' + "".join(out) + "</div>"


# ───────────────────────── 연습: 힌트, 정답 대조 문항, 두 얼굴 (5단계 PG-07b) ─────────────────────────
#
# 글(힌트의 say, 문항의 물음과 보기와 풀이)은 부르는 쪽(press/build.py)이 원고의 인라인 꼴로 이미 찍어 넘긴다(HTML). 여기서는
# 자리를 짜기만 한다. 스크립트가 없어도 읽힌다: 인쇄 상태의 힌트가 보이고, 문항의 보기와 접은 풀이가 있다. 고른 답을 판정하고
# 힌트를 바꾸는 일은 static/book.js 가 빌드의 판정표(site/engine/proofs.json)나 워커의 채점으로 한다.


def hints_html(items, fig, shown):
    """힌트의 자리(설계 6.3절: 위에서부터 처음 맞는 것 하나만 보인다). items 는 [(힌트 id, 문항의 번호나 None, HTML)] 이고 shown 은
    인쇄 상태에 보일 힌트의 id(합격이면 "pass", 없으면 None)다. 번호가 있으면 이름표가 그 문항을 말한다("힌트 · 4번 문항").
    인쇄 상태에는 그 문단 하나만 찍고, 모든 문단(힌트마다 하나와 합격의 문단)은 <template> 에 둔다. 찍힌 쪽에 감춘 글이 없고(PG-06d),
    static/book.js 가 판정에 따라 template 의 문단 하나를 보인다."""
    para = {hid: f'<p class="hint" data-hint="{esc(hid)}"><span class="lab">힌트{f" · {no}번 문항" if no else ""}</span> {body}</p>'
            for hid, no, body in items}
    para["pass"] = '<p class="hint pass" data-hint="pass"><span class="lab">합격</span></p>'
    return (f'<div class="hints" id="{esc(fig)}-hints" aria-live="polite">{para.get(shown, "") if shown else ""}'
            f'<template>{"".join(para.values())}</template></div>')


KEYS = "①②③④⑤⑥⑦⑧⑨⑩"


def quiz_html(quiz, fig, lesson):
    """정답 대조 문항(설계 6.3절 2). form 이 choose 면 문항마다 물음과 보기의 목록과 접은 풀이, mark 면 물음 하나와 항목의 목록과
    접은 풀이다. 찍힌 쪽에는 조작이 없다(PG-06d: 단추와 입력은 스크립트가 붙인다). static/book.js 가 보기마다 고르는 칸(choose 는
    라디오, mark 는 체크 상자: 고르면 values 의 첫 값, 고르지 않으면 둘째 값)과 [답 내기]를 붙인다."""
    fid = esc(fig)
    out = [f'<div class="quiz" id="{fid}-quiz" data-form="{esc(quiz["form"])}" data-lesson="{esc(lesson)}">']
    if quiz["form"] == "choose":
        for n, it in enumerate(quiz["items"], 1):
            iid = esc(it["id"])
            out.append(f'<div class="qi" data-item="{iid}"><p class="qa" id="{fid}-{iid}-ask"><span class="no">{n}.</span> {it["ask"]}</p>'
                       f'<ul class="opts">')
            for o in it["options"]:
                out.append(f'<li class="opt" data-value="{esc(o["key"])}"><span class="key">{esc(o["key"])}</span> <span class="ot">{o["text"]}</span></li>')
            out.append(f'</ul><details class="explain"><summary>풀이</summary><p>{it["explain"]}</p></details></div>')
    else:
        on, off = quiz["values"]
        out.append(f'<div class="qi marks" data-on="{esc(on)}" data-off="{esc(off)}"><p class="ask" id="{fid}-ask">{quiz["ask"]}</p><ul class="opts">')
        for n, it in enumerate(quiz["items"]):
            out.append(f'<li class="opt" data-item="{esc(it["id"])}" data-value="{esc(on)}"><span class="key">{KEYS[n]}</span>'
                       f' <span class="ot">{it["text"]}</span></li>')
        out.append('</ul><details class="explain"><summary>풀이</summary>'
                   + "".join(f'<p>{it["explain"]}</p>' for it in quiz["items"]) + "</details></div>")
    out.append("</div>")
    return "".join(out)


def faces_html(fig, source, typeset_html):
    """두 얼굴(설계 3.3절): 원문(먼저 보인다)과 조판. 스크립트가 없으면 조판은 접어 둔 <details> 이고, static/book.js 가 이것을
    [조판 | 원문] 전환으로 바꾼다. 어느 얼굴을 보았는지는 data-face 에 남는다(PG-07f 의 독해 기록이 읽는다)."""
    return (f'<div class="faces" id="{esc(fig)}-faces" data-face="source"><div class="face src-face">{source}</div>'
            f'<details class="face ts-face"><summary>조판</summary>{typeset_html}</details></div>')
