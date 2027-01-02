# -*- coding: utf-8 -*-
"""함수와 결정표의 구현 대조(명령 test --impl. 2단계의 마, 제안 문서 17.3 의 할 일 9).

구현은 Python 모듈이고, 진술의 이름과 같은 이름의 함수 하나를 접점으로 둔다.
  def Discount(subtotal, kind): …     입력마다 이름 붙은 인자 하나. 수는 int, 열거 값과 예·아니오는 그 이름(글, 결정 193과 194)
  돌려준 값                           결과 타입의 값(수는 int, 그 밖은 이름)
  거절                                머리줄의 refuses 에 적은 사유와 이름이 같은 예외를 냄
범위가 연 입력 가운데 requires 가 성립하는 것과 예시의 입력을 모두 넣어 진술의 결과와 견준다. requires 가 거짓인 입력은 부르는
쪽의 몫이라 넣지 않는다(6절). 함수는 같은 입력에 늘 같은 결과를 내야 하므로(6절) 같은 프로세스에서 거꾸로 한 번 더 부른다. 구현은
기능의 구현처럼 별도 프로세스(implhost.py)에서 돌린다. 어댑터 프로그램은 아직 받지 않는다(프로토콜 jsonl 2 에 함수를 부르는
요청이 없다).

통과하면 'tested <부른 입력의 수> cases, <구현>@<해시>' 증거를 기능처럼 장부에 적는다(결정 316, C-60. function.recorded). 같은
진술과 구현이면 늘 같은 대조라 실행 인자는 적지 않는다."""
import json
import os
import time

from .adapter import HostDied, is_adapter
from .errors import GoetheError
from .fn_examples import answer_text
from .fn_questions import required
from .function import examine, load, problems, recorded, recorded_line, unopened, untested_notes
from .impl import CHUNK, IMPL_TIMEOUT, PLAIN, ImplProcess, print_refused, print_untested, refused
from .ledger import impl_hash, ledger_path
from .registry import clean, diag, part
from .result import add, failed, finish, new
from .syntax import need_file, rel


def start(path, name, deadline):
    """구현의 모듈을 불러 함수 name 을 찾아 둔 프로세스와, 불러올 때 찍은 글."""
    at = {"file": rel(path), "role": "impl"}
    host = ImplProcess(path, deadline, name)
    try:
        try:
            first = host.request()
        except GoetheError as e:
            if e.code != "impl-timeout":
                raise
            raise GoetheError("impl-timeout", at, seconds=IMPL_TIMEOUT, form="loading-unit", path=rel(path)) from None
        if not first.get("loaded"):
            raise GoetheError("impl-load", at, path=rel(path), detail=clean(f"{first.get('exception')}: {first.get('detail')}"))
    except HostDied as e:
        host.close()
        raise GoetheError("impl-load", at, path=rel(path), detail=part("test-mismatch", "exited", status=e.code))
    except BaseException:
        host.close()
        raise
    return host, clean(first.get("out", ""))


def said(f, reply):
    """구현의 답 하나를 진술의 결과(function.Function.answer)와 견줄 꼴과, 보일 글로."""
    kind, x = reply[0], reply[1]
    if kind == "raised":
        if x in f.refuses:
            return ("refused", x), f"refused {x}"
        return ("raised", x), part("test-mismatch", "raised", exception=x, detail=reply[2])
    if kind == "huge":
        return ("other", None), part("test-mismatch", "huge", bits=x)
    if kind == "other":
        return ("other", None), part("test-mismatch", "object", text=x)
    want_num = f.vocab.types.get(f.result) is not None and hasattr(f.vocab.types[f.result], "lo")
    ok = isinstance(x, int if want_num else str)
    # 글로 돌려준 'refused Bad' 나 'Small ' 은 따옴표가 없으면 진술의 답과 같은 글이다(평가 반복 54바퀴의 54-3 을 결과가 이름인 함수에도 댐)
    plain = ok and (want_num or PLAIN.fullmatch(x))
    return ("value", x) if ok else ("other", None), str(x) if plain else json.dumps(x, ensure_ascii=False)


def run_unit_test(args):
    res = new("test")
    try:
        f, world = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    res["unit"] = {"kind": f.KIND, "name": f.name}
    res.update(impl=os.path.basename(args.impl), mismatch=None, evidence=None)
    got = examine(f, world)
    wrong = problems(got)
    if wrong:
        lost = [d for _, d in got["examples"] if d is not None]
        return refused(res, {"file": rel(f.path), "role": "feature"}, lost if len(lost) == len(wrong) else [])
    res["spec_ok"] = True
    at = {"file": rel(args.impl), "role": "impl"}
    inputs = required(f, world)
    extra = []      # 범위가 열지 않은 예시의 입력. 사람이 답한 것이므로 함께 견준다
    for x in f.examples:
        given = tuple(x["args"])
        if given not in inputs and given not in extra and f.answer(given)[0] != "none":
            extra.append(given)
    once = inputs + extra
    twice = once + once[::-1]
    deadline = time.monotonic() + IMPL_TIMEOUT
    host = None
    try:
        need_file("impl", args.impl)
        if is_adapter(args.impl):
            raise GoetheError("impl-load", at, path=rel(args.impl), detail=part("impl-load", "unit"))
        ih = impl_hash(args.impl)       # 대조하는 동안 구현이 스스로를 지우거나 바꿀 수 있다
        res["impl_output"] = {"load": "", "run": ""}
        host, res["impl_output"]["load"] = start(args.impl, f.name, deadline)
        for k in range(0, len(twice), CHUNK):
            chunk = twice[k:k + CHUNK]
            again = max(0, len(once) - k)       # 이 묶음에서 두 번째 부름이 시작하는 자리. 그 글은 다시 싣지 않는다
            died = None
            try:
                reply = host.request({"calls": [dict(zip(f.params, x)) for x in chunk]})
                results, out = reply["results"], reply["out"]
            except HostDied as e:
                host.close()
                host, results, out, died = one_by_one(args.impl, f, chunk, deadline)
                if died is None:
                    raise GoetheError("impl-unstable", at, form="unit", status=e.code) from None
            shown = out if again >= len(results) else out[:results[again - 1][-1]] if again else ""
            for i, (x, (*answer, pos)) in enumerate(zip(chunk, results)):
                want = f.answer(x)
                have, text = said(f, answer)
                if have != want:
                    res["impl_output"]["run"] += clean(shown[:pos])
                    return mismatch(res, f, at, x, want, text, i >= again)
            res["impl_output"]["run"] += clean(shown)
            if died is not None:
                return mismatch(res, f, at, chunk[len(results)], f.answer(chunk[len(results)]),
                                part("test-mismatch", "exited", status=died), len(results) >= again)
    except GoetheError as e:
        return failed(res, e)
    finally:
        if host is not None:
            host.close()
    res["inputs"] = len(inputs)
    if extra:
        res["example_inputs"] = len(extra)
    path = os.path.relpath(os.path.abspath(args.impl), os.path.dirname(ledger_path(args.feature)))
    idle = [add(res, d)["location"]["statement"] for d in untested_notes(f, got["inputs"], unopened(f, inputs))]     # 결정 452, 454
    return recorded(res, args.feature, f, world, "tested", f"tested {len(once)} cases, {res['impl']}@{ih}", impl_hash=ih,
                    meta={"tested_impl": {"path": path, "hash": ih}}, idle=idle)


def one_by_one(path, f, chunk, deadline):
    """프로세스가 끝난 묶음을 새 프로세스에 입력 하나씩 다시 넣는다. (프로세스, 끝나기 전의 결과들, 글, 끝난 코드나 None)."""
    host, _ = start(path, f.name, deadline)
    results, out = [], ""
    for x in chunk:
        try:
            reply = host.request({"calls": [dict(zip(f.params, x))]})
        except HostDied as e:
            return host, results, out, e.code
        results += [r[:-1] + [r[-1] + len(out)] for r in reply["results"]]
        out += reply["out"]
    return host, results, out, None


def mismatch(res, f, at, args, want, text, again=False):
    if again:
        text += part("test-mismatch", "again")
    d = diag("test-mismatch", at, form="unit", expected=answer_text(want), actual=clean(text), input=f.shown(args),
             row=next((b["line"] for b in f.matched(dict(zip(f.params, args)))), None))
    res["mismatch"] = add(res, d)
    return finish(res, 1)


def print_unit_test(res):
    if "spec_ok" not in res:
        return
    if not res["spec_ok"]:
        return print_refused(res)
    if "impl_output" not in res:
        return
    noun = {"function": "함수", "decision": "결정표"}[res["unit"]["kind"]]
    print(res["impl_output"]["load"], end="")
    print(f"구현 {res['impl']} 을(를) {noun} {res['unit']['name']} 와(과) 대조\n")
    print(res["impl_output"]["run"], end="")
    m = res["mismatch"]
    if m:
        print(m["message"])
        print(f"  입력              : {m['params']['input']}")
        print(f"  진술이 요구하는 것: {m['params']['expected']}")
        print(f"  구현이 한 것      : {m['params']['actual']}")
        print("\n결과: 실패. 증거를 기록하지 않았습니다.")
        return
    if "inputs" not in res:     # 구현을 끝까지 부르지 못함
        return
    more = f"와 예시의 입력 {res['example_inputs']}가지" if res.get("example_inputs") else ""
    print(f"  전수 대조  : 열거한 입력 {res['inputs']}가지 (requires 가 성립하는 것 모두){more}. 같은 입력에 늘 같은 결과인지 보려고 "
          "거꾸로 한 번 더 부름")
    print_untested(res)
    if not res["errors"]:       # 장부에 쓰지 못했으면(ledger-write) 결과 줄을 찍지 않는다
        codes = [d["code"] for d in res["diagnostics"]]
        print(recorded_line(res["evidence"], codes.count("statement-uncompared"), "statement-unheld" in codes))
