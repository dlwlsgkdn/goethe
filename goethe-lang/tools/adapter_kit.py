# -*- coding: utf-8 -*-
"""어댑터 적합성 키트(C-18): 어댑터 프로그램이 어댑터 프로토콜 jsonl 2(docs/adapter-protocol.md)를 지키는지 본다.

  cd goethe-lang
  python3 tools/adapter_kit.py <기능> <어댑터> [--world <범위>] [--steps <걸음 수>] [--seed <씨앗>]

기능과 범위는 그 어댑터가 구현하는 진술이다. 키트는 진술의 받는 사건과 범위의 인스턴스로 요청을 만들어 어댑터와
주고받고, 답의 꼴만 본다. 진술과 같은 일을 하는지는 보지 않는다(그것은 goethe.py test <기능> --impl <어댑터> 가 본다).
보는 것은 여섯이다.

  1. 띄우기와 reset    파일을 실행하고 reset 에 {"v": 2, "op": "reset"} 한 줄로 답한다
  2. observe 의 꼴     관찰이 진술의 state 줄의 '<엔티티>.<필드>' 를 모두 열쇠로 가지고, 그 값과 돌려준 다른 필드의 값이
                       범위의 인스턴스마다 그 꼴의 값(수는 정수, 그 밖은 이름)이다
  3. handle 의 꼴      받는 사건마다, 대상의 인스턴스마다, 사건의 값의 조합마다 reset 뒤 한 걸음을 넣는다. 답의 줄이 기록
                       형식 2판의 줄이고 seq, t, dir, args 가 프로토콜대로다(검사기가 test 에서 보는 것과 같음, adapter.py).
                       걸음 뒤의 관찰도 2의 꼴이다
  4. seq 의 이음       reset 뒤 무작위 걸음(test 의 무작위 실행처럼 진술이 받는 걸음만)을 이어 넣는다. 걸음마다 3처럼 본다
  5. reset 뒤 같은 답  4의 걸음을 reset 뒤 다시 넣으면 답의 줄과 관찰이 처음과 같다(검사기는 시나리오를 새 프로세스와
                       reset 뒤에 다시 넣어 가장 짧은 것을 찾는다)
  6. 끝내기            표준 입력을 닫으면 표준 출력에 다른 줄 없이 종료 코드 0 으로 끝난다

요청 하나의 답은 10초 안에 와야 한다. 앞 항목이 띄우지 못하거나 답이 끊겨 뒤 항목을 볼 수 없으면 뒤 항목은 건너뛴다.
종료 코드: 0 은 모두 통과, 1 은 실패한 항목이 있음, 2 는 쓰는 법의 오류나 진술을 읽지 못함이다.
Python 3.14 의 표준 라이브러리만 쓴다.
"""
import argparse
import json
import os
import random
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(GOETHE_LANG, "prototype"))

from goethe_lang import adapter  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.fmt import fmt_ev  # noqa: E402
from goethe_lang.impl import typed, unseen, watched, world_dict  # noqa: E402
from goethe_lang.ir import step_of  # noqa: E402
from goethe_lang.lint import load  # noqa: E402
from goethe_lang.model import Model, safe_step  # noqa: E402
from goethe_lang.registry import part  # noqa: E402

WAIT = 10       # 초. 요청 하나의 답과 끝내기를 기다리는 시간
SKIP = ("handled", "impossible", "no-row", "guard-error", "wd")   # test 의 무작위 실행이 넣지 않는 걸음(impl.compare_all)


class Stop(Exception):
    """이 항목에서 어댑터와 더 주고받을 수 없다(띄우지 못함, 끝남, 시간 제한). 뒤 항목은 건너뛴다."""


class Fail(Exception):
    """이 항목의 실패. 뒤 항목은 본다."""


class Kit:
    def __init__(self, path, model, world):
        self.path, self.model, self.world = path, model, world
        self.ch = self.session = None

    def call(self, fn, *args):
        """fn 을 WAIT 초 안에 끝낸다. 어댑터가 끝났거나, 답하지 않았거나, 프로토콜을 어기면 그 글로 멈춘다."""
        box = {}

        def run():
            try:
                box["ok"] = fn(*args)
            except BaseException as e:  # noqa: BLE001
                box["err"] = e
        t = threading.Thread(target=run, daemon=True)
        t.start()
        t.join(WAIT)
        if t.is_alive():
            self.ch.close()
            raise Stop(f"{WAIT}초 안에 답하지 않았습니다")
        err = box.get("err")
        if isinstance(err, adapter.HostDied):
            raise Stop(part("test-mismatch", "exited", status=err.code))
        if isinstance(err, adapter.Broken):
            raise Fail(part("test-mismatch", "protocol", detail=err.args[0]))
        if err is not None:
            raise err
        return box.get("ok")

    def start(self):
        try:
            self.ch = adapter.Channel(self.path)
        except OSError as e:
            raise Stop(part("impl-load", "exec", error=f"{type(e).__name__}: {e.strerror or e}"))
        self.session = adapter.Session(self.ch, self.model)
        self.call(self.session.reset, self.world)

    def restart(self):
        """실패한 항목 뒤에는 남은 답의 줄을 믿을 수 없으므로 새 프로세스에서 다음 항목을 본다."""
        self.ch.close()
        self.start()

    def observe(self):
        def ask():
            self.ch.send({"v": 2, "op": "observe"})
            state = self.session.reply("observe")["state"]
            if not isinstance(state, dict):
                raise adapter.Broken(part("test-mismatch", "proto-state"))
            return state
        return self.call(ask)


def item_names(model, key):
    """목록 필드 key('<엔티티>.<필드>')의 항목이 가진 필드의 이름들. 목록 필드가 아니면 빈 집합."""
    kind, _, field = key.partition(".")
    spec = model.vocab.entities[kind].spec(field)
    return {nm for nm, _ in model.vocab.entities[spec[1]].fields} if spec[0] == "list" else set()


def state_form(model, state):
    """관찰의 꼴이 틀린 곳의 글들. 진술이 보는 열쇠마다 범위의 인스턴스를 모두 가지고 값이 진술의 값과 같은 꼴이어야 한다. state 줄에 없는
    필드는 test 에서처럼 돌려주지 않아도 된다(결정 427, C-78)."""
    states, dyn = watched(model, model.initial(), True)
    want = dict(dyn)
    if model.state_field is not None:
        want[f"{model.subject}.{model.state_field}"] = states
    bad, loose = [], unseen(model, dyn, state, True)
    for key, inits in sorted(want.items()):
        if key in loose:
            continue
        got = state.get(key)
        if not isinstance(got, dict):
            bad.append(f"{key} 이(가) 없거나 사전이 아닙니다")
            continue
        if set(got) != set(inits):
            bad.append(f"{key} 의 인스턴스는 {', '.join(sorted(inits)) or '없음'} 이어야 합니다"
                       f"(받은 것: {', '.join(sorted(map(str, got))) or '없음'})")
            continue
        items = item_names(model, key)
        for inst, v in sorted(inits.items()):
            if typed(got[inst])[0] != typed(v)[0] or items and not all(isinstance(x, dict) and set(x) == items for x in got[inst]):
                kind = {"int": "가장 작은 단위로 센 정수", "list": "항목의 필드를 이름으로 가진 사전의 목록"}.get(typed(v)[0], "값의 이름(글)")
                bad.append(f"{key} 의 {inst} 은(는) {kind} 이어야 합니다"
                           f"(받은 값: {json.dumps(got[inst], ensure_ascii=False)})")
    return bad


def received_steps(model, feat):
    """받는 사건마다, 대상의 인스턴스마다, 사건의 값의 조합마다 한 걸음([사건, 인스턴스, {이름: 값}])."""
    out = []
    for evn in feat.received:
        names = [d["name"] for d in model.declared(evn)]
        for o in model.order_ids:
            for vals in model.inputs(evn, names):
                out.append([evn, o] + ([dict(vals)] if vals else []))
    return out


def walk(model, feat, n, seed):
    """test 의 무작위 실행처럼 진술이 받는 걸음만 n 개(막히면 그 앞까지)."""
    rng = random.Random(seed)
    combos = {evn: model.inputs(evn, [d["name"] for d in model.declared(evn)]) for evn in feat.received}
    st, steps = model.initial(), []
    for _ in range(n * 20):
        if len(steps) >= n:
            break
        o, evn = rng.choice(model.order_ids), rng.choice(feat.received)
        vals = rng.choice(combos[evn])
        r = safe_step(model, st, evn, o, model.own(evn, vals))
        if r.kind in SKIP:
            continue
        steps.append([evn, o] + ([dict(vals)] if vals else []))
        st = r.st
    return steps


def shown_step(x):
    return fmt_ev(step_of(x[0], x[1], tuple(x[2].items()) if len(x) > 2 else ()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="adapter_kit.py", description="어댑터 프로토콜 jsonl 2 의 적합성 키트")
    ap.add_argument("feature")
    ap.add_argument("adapter")
    ap.add_argument("--world")
    ap.add_argument("--steps", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    if args.steps < 1:
        ap.error("--steps 는 1 이상입니다")
    if not os.path.isfile(args.adapter):
        print(f"오류: 어댑터 {args.adapter} 이(가) 없습니다", file=sys.stderr)
        return 2
    if not adapter.is_adapter(args.adapter):    # goethe.py test 는 이 파일을 Python 클래스로 불러온다(어댑터가 아님)
        print(f"오류: {args.adapter} 은(는) Python 이 불러올 확장자로 끝나 goethe.py test 가 Python 클래스로 불러옵니다. "
              "어댑터 프로그램은 다른 이름(예: 확장자 없음)으로 두세요(docs/adapter-protocol.md 1절)", file=sys.stderr)
        return 2
    try:
        vocab, feat, world, _ = load(args.feature, args.world)
        model = Model(vocab, feat, world)
    except GoetheError as e:
        for d in e.diagnostics:
            print(f"오류: {d.message}", file=sys.stderr)
        return 2
    kit = Kit(args.adapter, model, adapter.world_of(vocab, world_dict(vocab, world)))
    print(f"어댑터 프로토콜 {adapter.PROTOCOL} 의 적합성 키트: {os.path.basename(args.adapter)} 을(를) "
          f"기능 {feat.name} 와(과) 범위 {world.name} 로 봅니다\n")
    trail = {}

    def observed(obs):
        bad = state_form(model, obs)
        if bad:
            raise Fail("observe 의 꼴: " + "; ".join(bad))

    def item1():
        kit.start()
        return "띄우기와 reset"

    def item2():
        bad = state_form(model, kit.observe())
        if bad:
            raise Fail("; ".join(bad))
        return "observe 의 꼴"

    def item3():
        steps = received_steps(model, feat)
        for x in steps:
            try:
                kit.call(kit.session.reset, kit.world)
                _, obs, _, _ = kit.call(kit.session.handle, x)
                observed(obs)
            except Fail as e:
                raise Fail(f"{shown_step(x)}: {e}")
        return f"handle 의 꼴(받는 사건과 인스턴스와 값의 조합 {len(steps)}건)"

    def run_walk(steps):
        kit.call(kit.session.reset, kit.world)
        seen = []
        for k, x in enumerate(steps):
            try:
                _, obs, sent, records = kit.call(kit.session.handle, x)
                observed(obs)
            except Fail as e:
                raise Fail(f"{k + 1}번째 걸음 {shown_step(x)}: {e}")
            seen.append((records, obs))
        return seen

    def item4():
        steps = walk(model, feat, args.steps, args.seed)
        trail["steps"], trail["seen"] = steps, run_walk(steps)
        return f"seq 의 이음(무작위 {len(steps)}걸음)"

    def item5():
        if "seen" not in trail:
            raise Fail("4번이 실패해 견줄 첫 답이 없습니다")
        again = run_walk(trail["steps"])
        for k, (a, b) in enumerate(zip(trail["seen"], again)):
            if typed(a) != typed(b):
                raise Fail(f"{k + 1}번째 걸음 {shown_step(trail['steps'][k])} 의 답이 처음과 다릅니다"
                           f"(처음: {json.dumps(a, ensure_ascii=False)}, 다시: {json.dumps(b, ensure_ascii=False)})")
        return "reset 뒤 같은 답"

    def item6():
        code = kit.ch.end(WAIT)
        rest = []
        if code is not None:
            while len(rest) < 3:        # 셋까지만 적는다
                raw = kit.ch.line()
                if raw is None:
                    break
                rest.append(adapter.shown_line(raw))
        kit.ch.close()
        if code is None:
            raise Fail(f"표준 입력을 닫은 뒤 {WAIT}초 안에 끝나지 않았습니다")
        if rest:
            raise Fail(f"답이 아닌 줄을 표준 출력에 썼습니다: {', '.join(rest[:3])}")
        if code != 0:
            raise Fail(f"종료 코드가 0 이 아닙니다({code})")
        return "끝내기(표준 입력을 닫으면 다른 줄 없이 종료 코드 0)"

    names = ["띄우기와 reset", "observe 의 꼴", "handle 의 꼴", "seq 의 이음", "reset 뒤 같은 답", "끝내기"]
    items = [item1, item2, item3, item4, item5, item6]
    passed, failed, stopped = 0, 0, None
    try:
        for k, (name, fn) in enumerate(zip(names, items), 1):
            head = f"[{k}/{len(items)}]"
            if stopped is not None:
                print(f"{head} 건너뜀 {name}: {stopped}번이 어댑터와 더 주고받지 못하게 했습니다")
                continue
            try:
                title = fn()
                passed += 1
                print(f"{head} 통과   {title}")
            except Fail as e:
                failed += 1
                print(f"{head} 실패   {name}: {e}")
                if k < len(items):
                    try:
                        kit.restart()
                    except (Fail, Stop):
                        stopped = k
            except Stop as e:
                failed += 1
                stopped = k
                print(f"{head} 실패   {name}: {e}")
    finally:    # 중단(Ctrl-C 따위)에도 어댑터를 남기지 않는다. 어댑터는 새 세션이라 터미널의 신호를 받지 못한다
        if kit.ch is not None:
            kit.ch.close()
    print(f"\n결과: {len(items)}개 가운데 통과 {passed}개, 실패 {failed}개, 건너뜀 {len(items) - passed - failed}개. "
          f"진술과 같은 일을 하는지는 goethe.py test <기능> --impl <어댑터> 로 봅니다.")
    return 0 if passed == len(items) else 1


if __name__ == "__main__":
    sys.exit(main())
