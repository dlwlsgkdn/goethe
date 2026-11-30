"""자리를 원문에 적용하고, 자리를 적용한 도판을 다시 짓는다 (설계 3.5절, 4절. 10절 3단계, 5단계).

빌드(네이티브 CPython)와 책의 워커(Pyodide)가 같은 이 파일을 쓴다(설계 8.1절 "공용"). 자리를 원문에 적용하는 코드는
여기 한 곳이다. 브라우저는 {plate, slots: {row11: {deleted: true}}} 만 워커에 보내고, 원문은 워커의 파이썬이 짓는다.
자바스크립트가 하는 일은 삭제선 같은 즉시 표시와 이벤트 전달뿐이다(설계 3.5절).

자리는 네 종류와 원문 입력이다(설계 3.5절. 5단계 PG-07a. 3단계는 행 지우기 하나였다). 자리의 정의는 빌드가 짓는다.
줄(line, after)과 그 줄의 원문(text, lines)은 빌드가 원문에서 적는다. 이 파일은 원문을 읽는 규칙을 갖지 않는다. 적힌
줄이 적힌 글과 글자까지 같을 때만 고치고, 다르면 멈춘다(SlotError). 줄 번호는 모두 원문의 것이고 1부터 센다.

  row      행을 지우고 되살리기. {"id", "kind": "row", "file", "row", "line", "text"}
           값 {"deleted": 참/거짓}. 지운 행의 줄을 통째로(줄 끝의 줄바꿈과 함께) 뺀다
  word     낱말을 주어진 후보로 바꾸기. {"id", "kind": "word", "file", "line", "text", "at", "old", "choices"}
           at 은 그 줄에서 old 가 시작하는 자리(0부터)이고 old 는 choices 의 하나다. 값 {"choice": 후보}
  number   수 바꾸기. {"id", "kind": "number", "file", "line", "text", "at", "old", "min", "max"}
           old 는 그 자리의 숫자열이다. 값 {"value": min 이상 max 이하의 정수}
  compose  서식으로 한 행 짓기. {"id", "kind": "compose", "file", "after", "text", "label", "template", "fields", "raw"}
           after 번째 줄(그 글이 text) 뒤에 한 줄을 넣는다. template 의 {이름} 마다 fields 의 그 이름의 후보 하나를
           넣는다. 값 {"fields": {이름: 후보}} 이거나, raw 가 참이면 원문 한 줄 {"raw": 글} 이다. {"fields": null} 과
           빈 원문은 짓지 않은 것이다
  text     원문 입력. {"id", "kind": "text", "file", "line", "lines", "multiline"}
           line 번째 줄부터 lines 의 줄들을 독자가 쓴 글로 바꾼다. multiline 이 거짓이면 한 줄이다. 값 {"text": 글}

고른 값이 원문 그대로인 자리(지우지 않은 행, old 를 고른 낱말과 수, 짓지 않은 행, 원문과 같은 글)는 고친 것이 아니다.
같은 줄의 낱말과 수는 겹치지 않아야 하고, 원문 입력의 줄은 다른 자리와 겹치지 않아야 한다. 지운 행의 줄에 걸린 낱말과
수는 그 줄과 함께 빠진다.

plate_job 은 워커의 요청 하나다. 자리를 적용한 원문으로 작업 하나를 열어(press/runner.py, 작업 하나 = 폴더 하나)
check 를 돌리고, 같은 폴더에서 검사기의 파서로 진술을 읽어 조판기(press/typeset.py)로 도판의 살아 있는 부분을 짓는다.
진술을 읽지 못하면(해석 오류) 표를 짓지 않고 해석 오류의 자리(typeset.parse_error_html)를 짓는다. 빌드는 같은 함수로
견본의 기대 결과를 찍고, 자리를 적용하지 않은 판이 인쇄 상태와 바이트까지 같은지 본다. 그래서 인쇄 상태와 교정 상태가
한 코드에서 나온다(설계 4절 "결과의 형식").

검사 논리는 없다(설계 8.3절). 조판기와 채점기(press/grade.py)를 부를 뿐이다.
"""
import contextlib
import io
import json
import os
import re
import sys

import grade
import runner
import typeset

KINDS = ("row", "word", "number", "compose", "text")

SPEC_FIELDS = {
    "row": {"row": str, "line": int, "text": str},
    "word": {"line": int, "text": str, "at": int, "old": str, "choices": list},
    "number": {"line": int, "text": str, "at": int, "old": str, "min": int, "max": int},
    "compose": {"after": int, "text": str, "label": str, "template": str, "fields": list, "raw": bool},
    "text": {"line": int, "lines": list, "multiline": bool},
}
PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


class SlotError(ValueError):
    """자리가 정의와 맞지 않는다(모르는 자리, 모르는 값, 원문이 바뀌어 줄이 다름)."""


def one_line(s):
    return isinstance(s, str) and "\n" not in s and "\r" not in s


def typed(value, t):
    return isinstance(value, t) and not (t is not bool and isinstance(value, bool))


def check_spec(spec):
    """자리 정의 하나가 꼴에 맞는지 본다. 맞지 않으면 SlotError 다."""
    if not isinstance(spec, dict):
        raise SlotError(f"자리 정의는 사전입니다: {spec!r}")
    for k in ("id", "kind", "file"):
        if not isinstance(spec.get(k), str) or not spec[k]:
            raise SlotError(f"자리 정의의 {k} 가 올바르지 않습니다: {spec!r}")
    kind = spec["kind"]
    if kind not in KINDS:
        raise SlotError(f"모르는 자리의 종류입니다: {kind}")
    need = SPEC_FIELDS[kind]
    for k, t in need.items():
        if not typed(spec.get(k), t):
            raise SlotError(f"자리 정의의 {k} 가 올바르지 않습니다: {spec!r}")
    extra = set(spec) - set(need) - {"id", "kind", "file"}
    if extra:
        raise SlotError(f"자리 {spec['id']} 의 정의에 모르는 것이 있습니다: {', '.join(sorted(extra))}")
    sid = spec["id"]
    bad = SlotError(f"자리 정의의 줄이 올바르지 않습니다: {sid}")
    if kind in ("row", "word", "number"):
        if spec["line"] < 1 or not spec["text"].strip() or not one_line(spec["text"]):
            raise bad
    if kind in ("word", "number"):
        at, old = spec["at"], spec["old"]
        if at < 0 or not old or spec["text"][at:at + len(old)] != old:
            raise SlotError(f"자리 {sid} 의 at 에 old 가 없습니다: {old!r}")
    if kind == "word":
        ch = spec["choices"]
        if len(ch) < 2 or len(set(ch)) != len(ch) or not all(one_line(c) and c.strip() == c and c for c in ch) or spec["old"] not in ch:
            raise SlotError(f"자리 {sid} 의 후보가 올바르지 않습니다(둘 이상, 겹침 없이, old 를 포함): {ch!r}")
    if kind == "number":
        if not re.fullmatch(r"[0-9]+", spec["old"]) or not 0 <= spec["min"] <= int(spec["old"]) <= spec["max"]:
            raise SlotError(f"자리 {sid} 의 수가 올바르지 않습니다: {spec['old']!r} ({spec['min']}~{spec['max']})")
    if kind == "compose":
        if spec["after"] < 1 or not one_line(spec["text"]) or not one_line(spec["template"]) or not spec["label"].strip():
            raise bad
        names = []
        for f in spec["fields"]:
            if (not isinstance(f, dict) or set(f) != {"name", "choices"} or not isinstance(f["name"], str)
                    or not PLACEHOLDER.fullmatch("{" + f["name"] + "}") or not isinstance(f["choices"], list) or not f["choices"]
                    or len(set(f["choices"])) != len(f["choices"]) or not all(one_line(c) and c for c in f["choices"])):
                raise SlotError(f"자리 {sid} 의 칸이 올바르지 않습니다: {f!r}")
            names.append(f["name"])
        holes = PLACEHOLDER.findall(spec["template"])
        if not names or len(set(names)) != len(names) or sorted(holes) != sorted(names):
            raise SlotError(f"자리 {sid} 의 서식의 칸({', '.join(holes)})이 fields({', '.join(names)})와 하나씩 맞지 않습니다.")
    if kind == "text":
        ls = spec["lines"]
        if spec["line"] < 1 or not ls or not all(one_line(t) for t in ls) or (not spec["multiline"] and len(ls) != 1):
            raise bad


def spans(spec):
    """자리가 차지하는 원문의 줄 번호들(0부터). compose 는 넣는 자리 앞의 줄을 차지하지 않는다."""
    if spec["kind"] == "text":
        return range(spec["line"] - 1, spec["line"] - 1 + len(spec["lines"]))
    if spec["kind"] == "compose":
        return range(0)
    return range(spec["line"] - 1, spec["line"])


def check_specs(specs):
    """자리 정의의 목록을 보고 {id: 정의} 를 돌려준다. id 가 겹치거나 자리끼리 겹치면 SlotError 다."""
    if not isinstance(specs, list):
        raise SlotError("자리 정의는 목록입니다.")
    by_id = {}
    for s in specs:
        check_spec(s)
        if s["id"] in by_id:
            raise SlotError(f"자리 id 가 겹칩니다: {s['id']}")
        by_id[s["id"]] = s
    for a in specs:
        for b in specs:
            if a is b or a["file"] != b["file"]:
                continue
            if a["kind"] == "text":
                if set(spans(a)) & set(spans(b)) or (b["kind"] == "compose" and b["after"] - 1 in list(spans(a))[:-1]):
                    raise SlotError(f"원문 입력 {a['id']} 의 줄에 다른 자리 {b['id']} 가 걸립니다.")
            if a["kind"] in ("word", "number") and b["kind"] in ("word", "number") and a["line"] == b["line"]:
                if a["at"] < b["at"] + len(b["old"]) and b["at"] < a["at"] + len(a["old"]):
                    raise SlotError(f"같은 줄의 자리 {a['id']} 와 {b['id']} 가 겹칩니다.")
    return by_id


def composed(spec, value):
    """compose 자리의 값으로 지은 한 줄. 짓지 않은 것이면 None 이다."""
    if "raw" in value:
        return value["raw"] if value["raw"].strip() else None
    if value["fields"] is None:
        return None
    return PLACEHOLDER.sub(lambda m: value["fields"].get(m.group(1), m.group(0)), spec["template"])


def check_value(spec, value):
    """고른 값 하나가 자리의 종류에 맞는지 보고, 원문 그대로이면 False, 고친 것이면 True 를 돌려준다."""
    sid, kind = spec["id"], spec["kind"]
    if not isinstance(value, dict):
        raise SlotError(f"자리의 값은 사전입니다: {sid} = {value!r}")
    if kind == "row":
        if set(value) != {"deleted"} or not isinstance(value["deleted"], bool):
            raise SlotError(f"행 지우기의 값은 {{\"deleted\": 참/거짓}} 입니다: {sid} = {value!r}")
        return value["deleted"]
    if kind == "word":
        if set(value) != {"choice"} or value["choice"] not in spec["choices"]:
            raise SlotError(f"낱말 바꾸기의 값은 {{\"choice\": 후보}} 입니다(후보: {', '.join(spec['choices'])}): {sid} = {value!r}")
        return value["choice"] != spec["old"]
    if kind == "number":
        v = value.get("value")
        if set(value) != {"value"} or not typed(v, int) or not spec["min"] <= v <= spec["max"]:
            raise SlotError(f"수 바꾸기의 값은 {{\"value\": {spec['min']}~{spec['max']}}} 입니다: {sid} = {value!r}")
        return str(v) != spec["old"]
    if kind == "compose":
        if set(value) == {"raw"}:
            if not spec["raw"] or not one_line(value["raw"]):
                raise SlotError(f"한 행 짓기 {sid} 의 원문은 {'한 줄입니다' if spec['raw'] else '받지 않습니다'}: {value!r}")
            return bool(value["raw"].strip())
        f = value.get("fields", 0)
        if set(value) != {"fields"} or not (f is None or isinstance(f, dict)):
            raise SlotError(f"한 행 짓기의 값은 {{\"fields\": {{칸: 후보}}}} 나 {{\"raw\": 한 줄}} 입니다: {sid} = {value!r}")
        if f is None:
            return False
        choices = {x["name"]: x["choices"] for x in spec["fields"]}
        if set(f) != set(choices) or any(f[k] not in choices[k] for k in f):
            raise SlotError(f"한 행 짓기 {sid} 의 칸마다 후보 하나를 고릅니다: {f!r}")
        return True
    t = value.get("text")
    if set(value) != {"text"} or not isinstance(t, str) or "\r" in t or (not spec["multiline"] and "\n" in t):
        raise SlotError(f"원문 입력의 값은 {{\"text\": {'여러 줄' if spec['multiline'] else '한 줄'}}} 입니다: {sid} = {value!r}")
    return t != "\n".join(spec["lines"])


def edits(specs, chosen):
    """독자가 고친 자리의 (정의, 값) 목록. 정의의 차례이다. 모르는 자리나 모르는 값이면 SlotError 다."""
    by_id = check_specs(specs)
    if not isinstance(chosen, dict):
        raise SlotError("고른 자리는 {자리 id: 값} 이어야 합니다.")
    for sid in chosen:
        if sid not in by_id:
            raise SlotError(f"모르는 자리입니다: {sid}")
    return [(s, chosen[s["id"]]) for s in specs if s["id"] in chosen and check_value(s, chosen[s["id"]])]


def chosen_rows(specs, chosen):
    """독자가 고른 자리 가운데 지운 행의 자리 정의 목록. 모르는 자리나 모르는 값이면 SlotError 다."""
    return [s for s, _v in edits(specs, chosen) if s["kind"] == "row"]


def apply(files, specs, chosen):
    """자리를 적용한 원문. files 는 {파일 이름: 글}, specs 는 자리 정의의 목록, chosen 은 {자리 id: 값} 이다.

    고친 줄 말고는 글자 하나 바꾸지 않는다. 줄 번호는 모두 원문의 것이다. 같은 줄의 낱말과 수는 뒤의 것부터 바꾸고, 지운
    줄의 낱말과 수는 함께 빠진다. 지은 행은 after 번째 줄 뒤에 정의의 차례로 넣는다(그 줄을 지워도 그 자리다)."""
    out = dict(files)
    by_file = {}
    for s, v in edits(specs, chosen):
        by_file.setdefault(s["file"], []).append((s, v))
    for name, items in by_file.items():
        if name not in out:
            raise SlotError(f"자리가 가리키는 파일이 없습니다: {name}")
        lines = out[name].split("\n")

        def need(k, text, sid):
            if k >= len(lines) or lines[k] != text:
                raise SlotError(f"{name} 의 {k + 1}번째 줄이 자리 {sid} 의 글과 다릅니다. 원문이 바뀌었으면 빌드를 다시 돌려 주십시오.")

        deleted, cols, repl, ins = set(), {}, {}, {}
        for s, v in items:
            kind, sid = s["kind"], s["id"]
            if kind == "text":
                for j, t in enumerate(s["lines"]):
                    need(s["line"] - 1 + j, t, sid)
                repl[s["line"] - 1] = (len(s["lines"]), v["text"].split("\n"))
            elif kind == "compose":
                need(s["after"] - 1, s["text"], sid)
                ins.setdefault(s["after"] - 1, []).append(composed(s, v))
            else:
                need(s["line"] - 1, s["text"], sid)
                if kind == "row":
                    deleted.add(s["line"] - 1)
                else:
                    new = v["choice"] if kind == "word" else str(v["value"])
                    cols.setdefault(s["line"] - 1, []).append((s["at"], len(s["old"]), new))
        out_lines, i = [], 0
        while i < len(lines):
            if i in repl:
                n, new_lines = repl[i]
                out_lines += new_lines
                i += n
                out_lines += ins.get(i - 1, [])
                continue
            if i not in deleted:
                ln = lines[i]
                for at, n, new in sorted(cols.get(i, []), reverse=True):
                    ln = ln[:at] + new + ln[at + n:]
                out_lines.append(ln)
            out_lines += ins.get(i, [])
            i += 1
        out[name] = "\n".join(out_lines)
    return out


def struck(specs, chosen):
    """지운 행의 번호 목록(원문의 차례). 브라우저가 삭제선을 그을 행이다."""
    rows = chosen_rows(specs, chosen)
    return [s["row"] for s in sorted(rows, key=lambda s: (s["file"], s["line"]))]


# ───────────────────────── 도판 다시 짓기 ─────────────────────────


def load_feature(job_dir, feature):
    """작업 폴더에서 검사기의 파서로 진술을 읽는다. 읽지 못하면 None 이다(그때 조판하지 않는다: 설계 3.4절 1)."""
    import goethe
    saved_cwd, saved_modules = os.getcwd(), set(sys.modules)
    try:
        os.chdir(job_dir)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            _vocab, feat, _world = goethe.load(os.path.join(job_dir, feature))
        return feat
    except Exception:  # noqa: BLE001  읽지 못한 원문은 조판하지 않는다. 교정지와 판정 줄은 남는다
        return None
    finally:
        os.chdir(saved_cwd)
        for name in set(sys.modules) - saved_modules:
            del sys.modules[name]


def plate_parts(feat, result, text, fig, part, base=None, files=None, prior=None, prior_base=None, legend=None):
    """도판의 살아 있는 부분의 HTML. {table, verdict, outside, perror, proof} 이고, prior 를 주면 prior 가 더해진다.

    table 은 조판된 표(typeset.lifecycle_table)이고 진술을 읽지 못했으면 None 이다. verdict 는 판정 줄, outside 는 "이 도판
    밖"(없으면 빈 글), perror 는 해석 오류의 자리(typeset.parse_error_html. 진술을 읽었거나 files 를 주지 않으면 빈 글),
    proof 는 교정지의 pre 다. base(인쇄 상태의 글)를 주면 교정지의 달라진 줄에 표시가 붙는다.

    prior 는 앞서 돈 명령들의 [(argv, 출력)] 이다(명령이 둘인 연습의 도판, PG-18). 주면 그 명령마다의 교정지(typeset.prior_sheets)를
    prior 에 싣는다. prior_base 는 그 명령들의 인쇄 상태의 글이다(달라진 줄의 표시). legend 는 그 머리의 범례 고리다.

    files 는 자리를 적용한 원문이다. 해석 오류는 조판하지 않고 그 파일을 고정폭 원문으로 보이므로(설계 3.4절 표의 1) 원문이
    든다. 표는 브라우저가 마지막으로 읽은 판을 흐리게 남긴다."""
    out = {
        "table": typeset.lifecycle_table(feat, result, text, fig) if feat is not None else None,
        "verdict": typeset.verdict_line(result, text, fig),
        "outside": typeset.outside_line(result, text, fig, part),
        "perror": typeset.parse_error_html(files, result, fig) if feat is None and files is not None else "",
        "proof": typeset.proof_sheet(text, fig, base),
    }
    if prior is not None:
        out["prior"] = typeset.prior_sheets(prior, fig, prior_base, legend)
    return out


# 워커가 같은 원문과 명령을 다시 받으면(문항의 답만 바꿔 다시 채점할 때) 명령을 다시 돌리지 않는다. 가장 최근 하나만 둔다.
# 워커(plate_request)만 쓴다. 빌드는 build.py 의 lesson_state_run 이 따로 캐시한다.
_REUSE = {}


def plate_job(plate, chosen, root="/run", expect=None, quiz=None, progress=None, reuse=False):
    """도판 하나에 자리를 적용해 다시 짓는다. 워커와 빌드가 부른다.

    plate 는 빌드가 찍은 도판의 정의(site/engine/plates.json 의 원소)다: id, fig, part, feature, argv, files, slots,
    printed(인쇄 상태의 교정지 글). chosen 은 {자리 id: 값}. expect 를 주면 채점기로 평가한 값을 grade 에 싣는다.
    연습의 도판(5단계 PG-07b)은 둘을 더 가질 수 있다. runs 는 한 작업(폴더 하나)에서 차례로 돌릴 명령들이고(없으면 argv
    하나. 도판은 마지막 명령의 결과다), grading 은 연습의 채점이다(press/grade.py 의 verdict). grading 이 있으면 lesson 에
    {pass, hint, fired} 를 싣는다. 채점과 grade 의 sources 는 작업 폴더에서 읽은 진술(feature)의 grade.source_view 다.
    prior 가 참인 도판(명령이 둘인 연습, PG-18)은 앞서 돈 명령마다의 교정지를 html 의 prior 에 싣는다. legend 는 그 교정지 머리의 범례 고리이고, printed_prior 는 그
    명령들의 인쇄 상태의 글이다.

    quiz 는 정답 대조 문항의 답 {문항: 답} 이다(자리와 문항이 함께 있는 연습 7, 9. PG-18). 채점과 expect 의 평가에 넘긴다.
    progress 를 주면 명령 하나가 끝날 때마다 {"i", "run": {exit, ms}} 를, questions 가 변이 하나를 끝낼 때마다
    {"i", "mutant": {…}} 를 JSON 글로 넘긴다. 책의 감시 장치가 이 알림을 진전으로 센다(설계 4절). reuse 가 참이면 같은 원문과
    명령의 결과를 다시 쓴다(위 _REUSE).

    돌려주는 것: {runs: [run, …], html: {table, verdict, outside, perror, proof[, prior]}, struck: [행 번호], grade, ms[, lesson]}.
    자리를 하나도 고치지 않은 판에서는 교정지를 인쇄 상태와 견주지 않는다(base 없음). 그 판이 곧 인쇄 상태다."""
    files = apply(plate["files"], plate["slots"], chosen)
    rows = struck(plate["slots"], chosen)
    touched = bool(edits(plate["slots"], chosen))
    argvs = plate.get("runs") or [plate["argv"]]
    key = json.dumps([plate.get("id"), files, argvs], ensure_ascii=False, sort_keys=True) if reuse else None
    if key is not None and key in _REUSE:
        runs, feat = _REUSE[key]
    else:
        d = runner.open_job(json.dumps(files, ensure_ascii=False), root)
        try:
            runs = []
            for i, a in enumerate(argvs):
                cb = None
                if progress is not None:
                    def cb(text, i=i):
                        progress(json.dumps({"i": i, "mutant": json.loads(text)}, ensure_ascii=False))
                r = json.loads(runner.run(d, json.dumps(a, ensure_ascii=False), cb))
                runs.append(r)
                if progress is not None:
                    progress(json.dumps({"i": i, "run": {"exit": r["exit"], "ms": r["ms"]}}))
            run = runs[-1]
            feat = load_feature(d, plate["feature"]) if run["exit"] in (0, 1) and not run["crash"] else None
        finally:
            runner.close_job(d)
        if key is not None:
            _REUSE.clear()
            _REUSE[key] = (runs, feat)
    run = runs[-1]
    base = plate["printed"] if touched else None
    prior = [(r["argv"], r["stdout"]) for r in runs[:-1]] if plate.get("prior") else None
    prior_base = plate.get("printed_prior") if touched else None
    html = plate_parts(feat, run["result"], run["stdout"], plate["fig"], plate["part"], base, files, prior, prior_base,
                       plate.get("legend"))
    sources = {plate["feature"]: grade.source_view(feat)} if feat is not None else {}
    out = {"runs": runs, "html": html, "struck": rows,
           "grade": grade.evaluate(expect, runs, sources, quiz) if expect is not None else None, "ms": sum(r["ms"] for r in runs)}
    if plate.get("grading") is not None:
        out["lesson"] = grade.verdict(plate["grading"], runs, sources, quiz)
    return out


def plate_request(request_json, root="/run", progress=None):
    """워커의 입구. JSON 글 {plate, slots, expect, quiz} 를 받아 plate_job 의 결과를 JSON 글로 돌려준다. progress 는 워커가
    넘긴 알림 함수다(plate_job). 같은 원문과 명령을 다시 받으면 결과를 다시 쓴다(reuse)."""
    req = json.loads(request_json)
    return json.dumps(plate_job(req["plate"], req.get("slots") or {}, root, req.get("expect"), req.get("quiz") or None,
                                progress, reuse=True), ensure_ascii=False)
