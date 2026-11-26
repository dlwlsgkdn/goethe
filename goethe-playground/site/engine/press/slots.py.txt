"""자리를 원문에 적용하고, 자리를 적용한 도판을 다시 짓는다 (설계 3.5절, 4절. 10절 3단계).

빌드(네이티브 CPython)와 책의 워커(Pyodide)가 같은 이 파일을 쓴다(설계 8.1절 "공용"). 자리를 원문에 적용하는 코드는
여기 한 곳이다. 브라우저는 {plate, slots: {row11: {deleted: true}}} 만 워커에 보내고, 원문은 워커의 파이썬이 짓는다.
자바스크립트가 하는 일은 삭제선 같은 즉시 표시와 이벤트 전달뿐이다(설계 3.5절).

3단계의 자리는 한 종류, 행 지우기(kind "row")다. 도판 5-1 의 11행과 7행이다. 자리의 정의는 빌드가 짓는다.

  {"id": "row11", "kind": "row", "file": "place_order.goethe", "row": "11", "line": 30, "text": "  | 11 | …"}

line 과 text 는 빌드가 검사기의 파서가 읽은 행(feat.rows 의 line)과 그 줄의 원문에서 적는다. 이 파일은 원문을 읽는
규칙을 갖지 않는다. 적힌 줄이 적힌 글과 글자까지 같을 때만 그 줄을 지우고, 다르면 멈춘다(SlotError).

plate_job 은 워커의 요청 하나다. 자리를 적용한 원문으로 작업 하나를 열어(press/runner.py, 작업 하나 = 폴더 하나)
check 를 돌리고, 같은 폴더에서 검사기의 파서로 진술을 읽어 조판기(press/typeset.py)로 도판의 살아 있는 부분을 짓는다.
빌드는 같은 함수로 견본의 기대 결과를 찍고, 자리를 적용하지 않은 판이 인쇄 상태와 바이트까지 같은지 본다. 그래서
인쇄 상태와 교정 상태가 한 코드에서 나온다(설계 4절 "결과의 형식").

검사 논리는 없다(설계 8.3절). 조판기와 채점기(press/grade.py)를 부를 뿐이다.
"""
import contextlib
import io
import json
import os
import sys

import grade
import runner
import typeset

KINDS = ("row",)


class SlotError(ValueError):
    """자리가 정의와 맞지 않는다(모르는 자리, 모르는 값, 원문이 바뀌어 줄이 다름)."""


def check_spec(spec):
    """자리 정의 하나가 꼴에 맞는지 본다. 맞지 않으면 SlotError 다."""
    need = {"id": str, "kind": str, "file": str, "row": str, "line": int, "text": str}
    for k, t in need.items():
        if not isinstance(spec.get(k), t) or isinstance(spec.get(k), bool):
            raise SlotError(f"자리 정의의 {k} 가 올바르지 않습니다: {spec!r}")
    if spec["kind"] not in KINDS:
        raise SlotError(f"모르는 자리의 종류입니다: {spec['kind']}")
    if spec["line"] < 1 or not spec["text"].strip() or "\n" in spec["text"]:
        raise SlotError(f"자리 정의의 줄이 올바르지 않습니다: {spec['id']}")


def chosen_rows(specs, chosen):
    """독자가 고른 자리 가운데 지운 행의 자리 정의 목록. 모르는 자리나 모르는 값이면 SlotError 다."""
    by_id = {}
    for s in specs:
        check_spec(s)
        if s["id"] in by_id:
            raise SlotError(f"자리 id 가 겹칩니다: {s['id']}")
        by_id[s["id"]] = s
    if not isinstance(chosen, dict):
        raise SlotError("고른 자리는 {자리 id: 값} 이어야 합니다.")
    out = []
    for sid, value in chosen.items():
        if sid not in by_id:
            raise SlotError(f"모르는 자리입니다: {sid}")
        if not isinstance(value, dict) or set(value) != {"deleted"} or not isinstance(value["deleted"], bool):
            raise SlotError(f"행 지우기의 값은 {{\"deleted\": 참/거짓}} 입니다: {sid} = {value!r}")
        if value["deleted"]:
            out.append(by_id[sid])
    return out


def apply(files, specs, chosen):
    """자리를 적용한 원문. files 는 {파일 이름: 글}, specs 는 자리 정의의 목록, chosen 은 {자리 id: 값} 이다.

    지운 행의 줄을 통째로(줄 끝의 줄바꿈과 함께) 뺀다. 다른 줄은 글자 하나 바꾸지 않는다. 같은 파일의 여러 줄을
    지우면 뒤의 줄부터 뺀다. 줄 번호는 모두 원문의 것이다."""
    out = dict(files)
    rows = chosen_rows(specs, chosen)
    by_file = {}
    for s in rows:
        by_file.setdefault(s["file"], []).append(s)
    for name, ss in by_file.items():
        if name not in out:
            raise SlotError(f"자리가 가리키는 파일이 없습니다: {name}")
        lines = out[name].split("\n")
        for s in sorted(ss, key=lambda s: -s["line"]):
            k = s["line"] - 1
            if k >= len(lines) or lines[k] != s["text"]:
                raise SlotError(f"{name} 의 {s['line']}번째 줄이 자리 {s['id']} 의 글과 다릅니다. 원문이 바뀌었으면 빌드를 다시 돌려 주십시오.")
            del lines[k]
        out[name] = "\n".join(lines)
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


def plate_parts(feat, result, text, fig, part, base=None):
    """도판의 살아 있는 부분 넷의 HTML. {table, verdict, outside, proof} 이다.

    table 은 조판된 표(typeset.lifecycle_table)이고 진술을 읽지 못했으면 None 이다. verdict 는 판정 줄, outside 는 "이 도판
    밖"(없으면 빈 글), proof 는 교정지의 pre 다. base(인쇄 상태의 글)를 주면 교정지의 달라진 줄에 표시가 붙는다."""
    return {
        "table": typeset.lifecycle_table(feat, result, text, fig) if feat is not None else None,
        "verdict": typeset.verdict_line(result, text, fig),
        "outside": typeset.outside_line(result, text, fig, part),
        "proof": typeset.proof_sheet(text, fig, base),
    }


def plate_job(plate, chosen, root="/run", expect=None):
    """도판 하나에 자리를 적용해 다시 짓는다. 워커와 빌드가 부른다.

    plate 는 빌드가 찍은 도판의 정의(site/engine/plates.json 의 원소)다: id, fig, part, feature, argv, files, slots,
    printed(인쇄 상태의 교정지 글). chosen 은 {자리 id: 값}. expect 를 주면 채점기로 평가한 값을 grade 에 싣는다.

    돌려주는 것: {runs: [run], html: {table, verdict, outside, proof}, struck: [행 번호], grade, ms}.
    자리를 하나도 적용하지 않은 판에서는 교정지를 인쇄 상태와 견주지 않는다(base 없음). 그 판이 곧 인쇄 상태다."""
    files = apply(plate["files"], plate["slots"], chosen)
    rows = struck(plate["slots"], chosen)
    d = runner.open_job(json.dumps(files, ensure_ascii=False), root)
    try:
        run = json.loads(runner.run(d, json.dumps(plate["argv"], ensure_ascii=False)))
        feat = load_feature(d, plate["feature"]) if run["exit"] in (0, 1) and not run["crash"] else None
    finally:
        runner.close_job(d)
    base = plate["printed"] if rows else None
    html = plate_parts(feat, run["result"], run["stdout"], plate["fig"], plate["part"], base)
    return {"runs": [run], "html": html, "struck": rows,
            "grade": grade.evaluate(expect, [run]) if expect is not None else None, "ms": run["ms"]}


def plate_request(request_json, root="/run"):
    """워커의 입구. JSON 글 {plate, slots, expect} 를 받아 plate_job 의 결과를 JSON 글로 돌려준다."""
    req = json.loads(request_json)
    return json.dumps(plate_job(req["plate"], req.get("slots") or {}, root, req.get("expect")), ensure_ascii=False)
