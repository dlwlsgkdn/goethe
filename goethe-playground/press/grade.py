"""채점기의 골격: 조건 언어의 평가 (설계 6.3절. 10절 3단계에 골격, 5단계에 전부).

빌드(네이티브 CPython)와 워커(Pyodide)가 같은 이 파일을 쓴다(설계 8.1절 "공용"). 표준 라이브러리만 쓰고, 파일을
읽지 않고, 검사기를 부르지 않는다. 재료는 부르는 쪽이 넘긴다.

  runs     명령마다의 결과 목록. press/runner.py 의 run 이 돌려주는 사전({argv, exit, stdout, result, …})이다
  sources  {파일 이름: 사전}. 파서가 읽은 진술의 구조를 부르는 쪽이 사전으로 넘긴다(5단계. 3단계에는 없다)
  quiz     {문항: 답}. 정답 대조 문항의 답(5단계. 3단계에는 없다)

조건은 JSON 하나다(설계 6.3절의 "이것이 전부다").

  {"all": [조건, …]}  {"any": [조건, …]}  {"not": 조건}
  {"run": n, "path": 길, "eq" | "ne" | "in" | "gte" | "lte": 값}
  {"run": n, "path": 길, "some" | "none": 부분 일치}
  {"run": n, "path": 길, "count": n}
  {"source": 파일, "path": 길, "eq" | "ne": 값}
  {"quiz": 문항, "eq": 답}

길(path)은 점으로 나눈 열쇠의 열이다. 목록에서는 수가 자리이고 "*" 는 모든 원소다(뒤의 열쇠를 원소마다 따라가 목록을
모은다). 예: "result.summary.result", "result.diagnostics.*.code". 길이 닿지 않으면 값이 없는 것(MISSING)이고, 그때
eq·in·gte·lte·some·count 는 거짓, ne·none 은 참이다.

부분 일치(some, none 의 값)는 사전이다. 목록의 원소가 그 사전의 열쇠를 모두 같은 값으로 가지면 맞는다. 값이 사전이면
안으로 들어가 같은 규칙으로 본다. 출력의 문자열에는 묶지 않는다. 결과의 필드(exit, problems 의 code 와 ref,
error.code)로 판정한다(설계 6.3절 1).

검사 논리는 없다(설계 8.3절). 이 파일은 사람이 적은 조건을 검사기가 낸 결과에 대어 볼 뿐이다.

연습의 채점(5단계 PG-07b. 설계 6.3절). 연습 하나의 채점은 {"pass": 조건, "hints": [{"id", "when": 조건}, …]} 이다.

  verdict  합격 조건과 힌트를 모두 평가한다. 합격이면 힌트를 보이지 않고, 아니면 위에서부터 처음 맞는 힌트 하나다
           (설계 6.2절 "순서가 뜻을 갖는다"). 틀린 조건을 빠짐없이 잡으려고 맞는 힌트를 찾은 뒤에도 끝까지 평가한다
  first_is 힌트 k 가 처음 맞는 힌트라는 조건(조건 언어로 지은 것). 자체 검사가 워커의 채점을 한 번의 참/거짓으로 견준다
  source_view  파서가 읽은 진술(goethe.load 의 기능)을 {source: …} 조건이 길로 읽는 사전으로 옮긴다. 파서를 부르지
           않는다. 부르는 쪽이 읽은 것을 넘긴다(빌드는 네이티브의 파서, 워커는 Pyodide 의 같은 파서)

힌트의 글(say)과 견본(fires), 전 조합의 기대(expect)는 lesson.json 에 있고 빌드(press/build.py)가 이 함수로 증명한다.
"""

MISSING = object()

COMPARE = ("eq", "ne", "in", "gte", "lte")
MATCH = ("some", "none")


class GradeError(ValueError):
    """조건이 조건 언어에 맞지 않는다. 빌드는 이것으로 멈춘다."""


def lookup(value, path):
    """value 에서 길을 따라간 값. 닿지 않으면 MISSING 이다. "*" 를 지나면 목록이다."""
    if path in (None, ""):
        return value
    if not isinstance(path, str):
        raise GradeError(f"길은 글이어야 합니다: {path!r}")
    return _walk(value, path.split("."))


def _walk(value, keys):
    for k, key in enumerate(keys):
        if key == "*":
            if not isinstance(value, list):
                return MISSING
            out = []
            for item in value:
                got = _walk(item, keys[k + 1:])
                if got is MISSING:
                    continue
                out.append(got)
            return out
        if isinstance(value, dict):
            value = value.get(key, MISSING)
        elif isinstance(value, list) and key.lstrip("-").isdigit():
            i = int(key)
            value = value[i] if -len(value) <= i < len(value) else MISSING
        else:
            return MISSING
        if value is MISSING:
            return MISSING
    return value


def matches(item, pattern):
    """item 이 부분 일치 pattern 에 맞는가. pattern 의 열쇠를 모두 같은 값으로 가져야 한다."""
    if isinstance(pattern, dict):
        return isinstance(item, dict) and all(k in item and matches(item[k], v) for k, v in pattern.items())
    return item == pattern


def _compare(op, got, want):
    # 값의 꼴은 길이 닿든 닿지 않든 먼저 본다. 길이 없는 견본에서도 틀린 조건이 빌드를 지나가지 않게 한다
    if op == "in" and not isinstance(want, list):
        raise GradeError(f"in 의 값은 목록이어야 합니다: {want!r}")
    if op in ("gte", "lte") and not _number(want):
        raise GradeError(f"{op} 의 값은 수여야 합니다: {want!r}")
    if got is MISSING:
        return op == "ne"
    if op == "eq":
        return got == want
    if op == "ne":
        return got != want
    if op == "in":
        return got in want
    if not _number(got):
        return False
    return got >= want if op == "gte" else got <= want


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _ops(cond, allowed):
    found = [k for k in allowed if k in cond]
    if len(found) != 1:
        raise GradeError(f"조건에는 {', '.join(allowed)} 가운데 하나만 적습니다: {cond!r}")
    return found[0]


def _need(cond, allowed):
    extra = sorted(set(cond) - set(allowed))
    if extra:
        raise GradeError(f"모르는 열쇠입니다: {', '.join(extra)} ({cond!r})")


def evaluate(cond, runs, sources=None, quiz=None):
    """조건 cond 가 참인가. 조건 언어에 맞지 않으면 GradeError 다."""
    if not isinstance(cond, dict) or not cond:
        raise GradeError(f"조건은 비지 않은 사전이어야 합니다: {cond!r}")
    if "all" in cond or "any" in cond:
        key = "all" if "all" in cond else "any"
        _need(cond, (key,))
        parts = cond[key]
        if not isinstance(parts, list) or not parts:
            raise GradeError(f"{key} 의 값은 비지 않은 목록이어야 합니다.")
        got = [evaluate(c, runs, sources, quiz) for c in parts]   # 모두 평가해 틀린 조건을 빠짐없이 잡는다
        return all(got) if key == "all" else any(got)
    if "not" in cond:
        _need(cond, ("not",))
        return not evaluate(cond["not"], runs, sources, quiz)
    if "run" in cond:
        _need(cond, ("run", "path") + COMPARE + MATCH + ("count",))
        n = cond["run"]
        if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n < len(runs or []):
            raise GradeError(f"run 은 명령의 차례(0부터)여야 합니다: {n!r} (명령 {len(runs or [])}개)")
        got = lookup(runs[n], cond.get("path"))
        op = _ops(cond, COMPARE + MATCH + ("count",))
        if op in MATCH:
            if not isinstance(cond[op], dict):
                raise GradeError(f"{op} 의 값은 부분 일치(사전)여야 합니다: {cond[op]!r}")
            hit = isinstance(got, list) and any(matches(x, cond[op]) for x in got)
            return hit if op == "some" else not hit
        if op == "count":
            want = cond["count"]
            if not isinstance(want, int) or isinstance(want, bool) or want < 0:
                raise GradeError(f"count 의 값은 0 이상의 수여야 합니다: {want!r}")
            return isinstance(got, list) and len(got) == want
        return _compare(op, got, cond[op])
    if "source" in cond:
        _need(cond, ("source", "path", "eq", "ne"))
        if sources is None or cond["source"] not in sources:
            raise GradeError(f"진술의 구조가 넘어오지 않았습니다: {cond['source']!r}")
        op = _ops(cond, ("eq", "ne"))
        return _compare(op, lookup(sources[cond["source"]], cond.get("path")), cond[op])
    if "quiz" in cond:
        _need(cond, ("quiz", "eq"))
        if "eq" not in cond:
            raise GradeError(f"quiz 에는 eq 를 적습니다: {cond!r}")
        return _compare("eq", (quiz or {}).get(cond["quiz"], MISSING), cond["eq"])
    raise GradeError(f"모르는 조건입니다: {cond!r}")


# ───────────────────────── 연습의 채점 (5단계 PG-07b) ─────────────────────────


def check_grading(grading):
    """연습의 채점 {"pass": 조건, "hints": [{"id", "when"}, …]} 의 꼴을 본다. 조건의 뜻은 평가할 때 본다."""
    if not isinstance(grading, dict) or set(grading) != {"pass", "hints"}:
        raise GradeError(f"채점은 {{pass, hints}} 입니다: {grading!r}")
    hints = grading["hints"]
    if not isinstance(hints, list):
        raise GradeError("hints 는 목록입니다.")
    seen = set()
    for h in hints:
        if not isinstance(h, dict) or set(h) != {"id", "when"} or not isinstance(h["id"], str) or not h["id"]:
            raise GradeError(f"힌트는 {{id, when}} 입니다: {h!r}")
        if h["id"] in seen or h["id"] == "pass":
            raise GradeError(f"힌트의 id 가 겹치거나 'pass' 입니다: {h['id']}")
        seen.add(h["id"])


def verdict(grading, runs, sources=None, quiz=None):
    """채점 하나를 평가한다. {"pass": 참/거짓, "hint": 보일 힌트의 id 나 None, "fired": 맞는 힌트의 id 들} 이다.

    합격이면 hint 는 None 이다. 아니면 위에서부터 처음 맞는 힌트이고, 맞는 것이 없으면 None 이다(검사기의 글만 보인다)."""
    check_grading(grading)
    ok = evaluate(grading["pass"], runs, sources, quiz)
    fired = [h["id"] for h in grading["hints"] if evaluate(h["when"], runs, sources, quiz)]
    return {"pass": ok, "hint": None if ok else (fired[0] if fired else None), "fired": fired}


def first_is(grading, hint):
    """'보일 힌트가 hint 다'(hint 가 "pass" 이면 '합격이다', None 이면 '합격도 힌트도 아니다')를 조건 언어 하나로 짓는다."""
    check_grading(grading)
    if hint == "pass":
        return grading["pass"]
    ids = [h["id"] for h in grading["hints"]]
    if hint is not None and hint not in ids:
        raise GradeError(f"모르는 힌트입니다: {hint}")
    k = ids.index(hint) if hint is not None else len(ids)
    parts = [{"not": grading["pass"]}] + [{"not": h["when"]} for h in grading["hints"][:k]]
    if hint is not None:
        parts.append(grading["hints"][k]["when"])
    return {"all": parts}


def _emit_name(e):
    name, per_line = (e[0], e[1]) if isinstance(e, (list, tuple)) else (e, False)
    return f"{name} per line" if per_line else str(name)


def _emits(r):
    """행의 emits 칸의 항목. 새 꼴(grammar: 2)의 7칸 행은 파서가 괄호 밖의 쉼표에서 가른 내보냄의 글(sends 의 text)이다."""
    if r.get("form") == 2:
        return [str(s["text"]) for s in r.get("sends") or []]
    return [_emit_name(e) for e in r.get("emits") or []]


def source_view(feat):
    """파서가 읽은 기능을 {source: …} 조건의 길이 닿는 사전으로 옮긴다.

      sections              진술에 있는 절의 이름(원문의 차례)
      lifecycle.resting     resting 의 상태들
      lifecycle.rows.<id>   행마다 {kind, in, on, when, next, emits, since, handler}. kind 는 transition, ignored,
                            impossible, handled 가운데 하나이고 emits 는 원문의 emits 칸의 항목이다. 새 꼴(grammar: 2)은
                            "for every line in order.lines: StockReserved(line: line)" 꼴이고 옛 꼴은 "StockReserved per line" 꼴이다
      lifecycle.requires    lifecycle 의 요구 증거(낱말의 정렬된 목록)
      statements.<id>       표 밖의 문장마다 {section, requires}. requires 는 낱말의 정렬된 목록이다
    """
    heads = sorted((ln, sec) for sec, ln in (getattr(feat, "section_lines", None) or {}).items())
    rows = {}
    for r in getattr(feat, "rows", None) or []:
        rows[str(r["id"])] = {"kind": r.get("kind"), "in": list(r.get("in") or []), "on": list(r.get("on") or []),
                              "when": r.get("guard_text"), "next": r.get("next"),
                              "emits": _emits(r),
                              "since": list(r.get("since") or []), "handler": r.get("handler")}
    statements = {}
    for sec, attr in (("assumes", "assumptions"), ("always", "invariants"), ("within", "within")):
        for st in getattr(feat, attr, None) or []:
            if isinstance(st, dict) and st.get("id"):
                statements[str(st["id"])] = {"section": sec, "requires": sorted(st.get("requires") or [])}
    return {"sections": [sec for _ln, sec in heads],
            "lifecycle": {"resting": list(getattr(feat, "resting", None) or []), "rows": rows,
                          "requires": sorted(getattr(feat, "lifecycle_requires", None) or [])},
            "statements": statements}
