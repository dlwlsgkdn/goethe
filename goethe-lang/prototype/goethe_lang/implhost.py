# -*- coding: utf-8 -*-
"""구현을 돌리는 별도 프로세스(명령 test 가 띄운다. C-20 비교, 발견 7).

검사기의 패키지를 가져오지 않는 독립 스크립트다. 구현(남이 쓴 코드)은 이 프로세스에만 들어오고,
검사기는 이 프로세스가 돌려준 출력(내보낸 사건과 observe() 의 값)만 데이터로 읽어 진술과 견준다.
그래서 구현이 검사기의 함수를 바꿔치기하거나 결과를 꾸며 찍어도 검사기의 판정에 닿지 못한다.

  python3 implhost.py <구현 파일> [<함수나 결정표의 이름>]

구현 파일의 폴더가 sys.path 의 맨 앞에 들어간다. 이 스크립트의 폴더(goethe_lang/)는 sys.path 에서 빼서 구현의 import 가
검사기의 모듈에 걸리지 않게 한다. PYTHONPATH 와 사용자 site-packages 는 예전처럼 구현에 닿는다.

주고받는 것은 줄마다 JSON 하나다. 이 프로세스의 표준 출력(파일 기술자 1)은 시작할 때 표준 오류로 돌려 두고,
그 전에 복제해 둔 기술자로만 답한다. 구현이 print 로 찍는 글은 모아 두었다가 답에 실어 보낸다.

  받는 것                                  답
  (시작)                                    {"loaded": true, "out": 글} 또는 {"loaded": false, "exception", "detail", "out"}
  {"world": 범위}                           {"ok": true}
  {"cases": [[시나리오, 사건, 인스턴스], …]}  {"results": [[내보낸 것, 관찰, 글의 끝 자리], …], "out": 글, "fail": 멈춤}
  {"walks": [[[사건, 인스턴스], …], …]}     {"results": [[[내보낸 것, 관찰, 글의 끝 자리], …], …], "out", "fail"}
  {"walks": [시나리오], "live": true}      위의 답 앞에 {"step": null}(새 Service 를 만듦)과 걸음마다 {"step": 그 걸음의 결과, "out": 그
                                            걸음까지 새로 찍은 글}을 바로 보낸다. 끝난 자리를 검사기가 안다(C-64)
  {"calls": [{입력: 값}, …]}                {"results": [["value", 수나 글, 끝 자리] 나 ["other", repr, 끝 자리] 나
                                                        ["huge", 비트 수, 끝 자리] 나
                                                        ["raised", 예외, 글, 끝 자리], …], "out"}

내보낸 것과 관찰에 든, JSON 으로 옮기지 못하는 객체는 {"\\0object": repr} 로 보낸다(OBJECT).
case 하나는 새 Service 에 시나리오를 차례로 넣고 마지막 사건의 결과를 낸다. walk 하나는 새 Service 에
사건을 차례로 넣으며 걸음마다 결과를 낸다. 구현이 예외를 내면 거기서 멈추고 fail 에 그 자리
{"at": [case 또는 walk 의 차례, 걸음], "exception", "detail"} 를 싣는다.
값을 싣는 사건(C-37 마)은 걸음이 [사건, 인스턴스, {이름: 값}] 이고 case 의 넷째에 마지막 사건의 {이름: 값} 이 있다.
그런 사건은 handle(사건, 인스턴스, 이름=값, …)으로 넣고, 값이 없는 사건은 예전처럼 handle(사건, 인스턴스)로 넣는다.
둘째 인자(함수나 결정표의 이름, 2단계의 마)가 있으면 모듈에서 Service 대신 그 이름의 함수를 찾고 calls 만 받는다. 거절은 예외의
이름으로 알리므로 예외가 나도 멈추지 않는다.
"""
import os
import sys

# 이 스크립트의 폴더(goethe_lang/)를 다른 모듈을 가져오기 전에 sys.path 에서 뺀다. os 와 sys 는 이미 올라와 있다
if sys.path and os.path.abspath(sys.path[0] or ".") == os.path.dirname(os.path.abspath(__file__)):
    del sys.path[0]

import contextlib  # noqa: E402
import importlib.util  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402


DEEP = 50               # 돌려준 값을 옮기는 깊이. 진술의 값은 이보다 얕으므로 더 깊은 값은 어떤 기대와도 다르다(impl.DEEP)
TOO_BIG = 10 ** 4300    # 자릿수가 4300을 넘는 정수는 글로 바꾸지 못한다(ValueError). 진술의 수도 4300자리까지다(errors.whole)


OBJECT = "\0object"     # JSON 으로 옮기지 못하는 객체를 싣는 사전의 열쇠. 검사기(impl.OBJECT)와 같아야 한다


def _jsonable(v):
    """JSON 으로 옮기지 못하는 객체. 검사기가 이름과 가르도록 repr 을 사전에 담아 보낸다(결정 499). 예전에는 repr 의 글만 보내, 그 글이 값의 이름과
    같은 객체가 그 이름과 맞음이었다. 글이나 정수의 하위 타입(class K(str, Enum))은 JSON 이 글과 수로 옮기므로 여기에 오지 않는다."""
    return {OBJECT: _text(repr, v)}


def _plain(v, depth=0, above=()):
    """글이 아닌 열쇠를 타입이 드러나는 글로 바꾼다. JSON 은 수 열쇠 1 을 글 "1" 로 바꿔 이름과 같아지게 하므로
    수 열쇠는 "int:1" 이 되어 진술의 이름과 맞지 않는다(observe() 가 이름 대신 수를 쓰면 예전처럼 불일치다).
    DEEP 보다 깊은 곳과 아주 큰 정수는 줄인 글로 바꾼다. 그대로 보내면 이 프로세스나 검사기가 JSON 으로 옮기다 멈춘다(평가 반복
    17바퀴의 오류 1, C-63). 자기를 담은 값은 예외다(예전의 RecursionError 와 같은 판정). 깊이만 보면 갈래가 둘인 순환에서 2의 50제곱
    번을 옮긴다. above 는 v 를 담은 값들이다."""
    if isinstance(v, (dict, list, tuple)):
        if any(v is x for x in above):
            raise ValueError("구현이 자기 자신을 담은 값을 돌려주었습니다")
        if depth >= DEEP:
            return "…"
        above = (*above, v)
    if isinstance(v, dict):
        return {k if isinstance(k, str) else f"{type(k).__name__}:{_text(repr, k)}": _plain(x, depth + 1, above)
                for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x, depth + 1, above) for x in v]
    if isinstance(v, int) and abs(v) >= TOO_BIG:
        return f"<{type(v).__name__}, {v.bit_length()} bits>"
    return v


def _events(got):
    """handle 이 돌려준 사건들. 목록이나 사전을 실은 사건만 _plain 으로 옮긴다."""
    return [_plain(x) if isinstance(x, dict) or isinstance(x, (list, tuple))
            and any(isinstance(y, (list, tuple, dict)) for y in x) else x for x in got]


def _handle(svc, step):
    """걸음 하나([사건, 인스턴스] 이나 [사건, 인스턴스, {이름: 값}])를 구현에 넣는다. 값은 이름 붙은 인자로 넣는다(결정 195)."""
    if len(step) > 2:
        return svc.handle(step[0], step[1], **step[2])
    return svc.handle(step[0], step[1])


def _text(show, x):
    """구현의 객체를 적은 글. 구현의 __str__ 이나 __repr__ 이 예외를 내면 타입의 이름으로 적는다."""
    try:
        return show(x)[:300]
    except BaseException:   # noqa: BLE001
        return f"<{type(x).__name__}>"


def _call(fn, given, buf):
    """함수나 결정표의 구현을 입력 하나로 부른 결과(2단계의 마). 수와 글만 값으로 보내고, 그 밖의 객체는 other 로 가른다(repr 가
    값의 이름과 같은 글을 내는 객체가 이름으로 보이지 않게)."""
    try:
        got = fn(**given)
        if isinstance(got, int) and abs(got) >= TOO_BIG:
            return ["huge", got.bit_length(), buf.tell()]
        if isinstance(got, (int, str)) and not isinstance(got, bool):
            return ["value", got, buf.tell()]
        return ["other", _text(repr, got), buf.tell()]
    except BaseException as e:   # noqa: BLE001 — 거절도 예외다. 진술의 사유와 견주는 것은 검사기가 한다
        return ["raised", type(e).__name__, _text(str, e), buf.tell()]


class Output(io.StringIO):
    """구현이 찍는 글을 받는 곳. 구현이 sys.stdout 을 닫아도 이 프로세스는 이어서 읽는다."""

    def close(self):
        pass


def main(path, unit=None):
    proto = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)              # 구현이 기술자 1(sys.stdout)에 쓰는 것은 표준 오류로 간다

    def send(obj):
        try:
            text = json.dumps(obj, default=_jsonable)
        except (TypeError, ValueError):   # 글이 아닌 열쇠(튜플 따위)를 가진 observe() 의 값
            text = json.dumps(_plain(obj), default=_jsonable)
        proto.write(text + "\n")
        proto.flush()

    buf = Output()
    try:
        with contextlib.redirect_stdout(buf):
            path = os.path.abspath(path)
            sys.path.insert(0, os.path.dirname(path))
            spec = importlib.util.spec_from_file_location("goethe_impl_" + os.path.basename(path)[:-3], path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            service = getattr(mod, unit or "Service")
    except BaseException as e:   # noqa: BLE001 — SystemExit 를 포함해 불러오기의 실패는 모두 검사기에 알린다
        send({"loaded": False, "exception": type(e).__name__, "detail": _text(str, e), "out": buf.getvalue()})
        return
    send({"loaded": True, "out": buf.getvalue()})
    world = None
    while True:
        line = sys.stdin.readline()
        if not line:
            return
        msg = json.loads(line)
        if "world" in msg:
            world = msg["world"]
            # JSON 이 튜플을 목록으로 바꾸므로 되돌린다. 예전 꼴의 주문 내용과 목록 필드는 (값, 값) 튜플의 목록이다
            world["orders"] = {k: [tuple(x) for x in v] for k, v in world["orders"].items()}
            for recs in world["entities"].values():
                for rec in recs.values():
                    for k, v in rec.items():
                        if isinstance(v, list):
                            rec[k] = [tuple(x) for x in v]
            send({"ok": True})
            continue
        buf = Output()
        results, fail = [], None
        with contextlib.redirect_stdout(buf):
            if "calls" in msg:
                results = [_call(service, given, buf) for given in msg["calls"]]
            elif "cases" in msg:
                for i, case in enumerate(msg["cases"]):
                    trace, last = case[0], case[1:]
                    step = 0
                    try:
                        svc = service(world)
                        for step, s in enumerate(trace):
                            _handle(svc, s)
                        step = len(trace)
                        got = _handle(svc, last)
                        obs = _plain(svc.observe())
                        results.append([_events(got), obs, buf.tell()])
                    except BaseException as e:   # noqa: BLE001
                        fail = {"at": [i, step], "exception": type(e).__name__, "detail": _text(str, e)}
                        break
            else:
                for i, walk in enumerate(msg["walks"]):
                    out, step = [], 0
                    try:
                        svc = service(world)
                        if msg.get("live"):
                            send({"step": None})
                        for step, s in enumerate(walk):
                            got = _handle(svc, s)
                            out.append([_events(got), _plain(svc.observe()), buf.tell()])
                            if msg.get("live"):
                                send({"step": out[-1], "out": buf.getvalue()[out[-2][2] if step else 0:]})
                        results.append(out)
                    except BaseException as e:   # noqa: BLE001
                        results.append(out)
                        fail = {"at": [i, step], "exception": type(e).__name__, "detail": _text(str, e)}
                        break
        send({"results": results, "out": buf.getvalue(), "fail": fail})


if __name__ == "__main__":
    main(*sys.argv[1:3])
