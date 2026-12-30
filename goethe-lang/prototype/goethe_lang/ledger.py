# -*- coding: utf-8 -*-
"""증거 장부와 승인 기록.

명령(check, test, monitor)은 얻은 증거를 .goethe-evidence.json 에 진술의 해시와 함께 적는다.
진술, 어휘, 범위 중 하나라도 바뀌면 이전 증거는 무효다. 명령은 증거와 함께 그것을 다시 만들 실행의 기록
(checked_run, tested_impl, monitored_logs)을 남기고, 감사(evidence.py)는 그 기록으로 증거를 다시 만들어 본다.
감사가 다시 돌릴 때는 dry_run() 안에서 돌리거나(check, monitor), 환경 변수 GOETHE_NO_LEDGER 를 준 별도
프로세스로 돌려(test) 장부를 쓰지 않는다.

함수와 결정표의 check 와 test 도 같은 장부에 단위의 이름으로 적는다(결정 316, C-60). 장부의 꼴은 그대로이고, 실행 인자가 없는
명령이라 checked_run 과 tested_impl 의 실행 인자는 없다.

승인 기록은 기능 파일 옆의 <기능>.approval 이다(함수와 결정표도 같다). 사람이 쓰고 검사기는 읽기만 한다.
해시는 0열의 approved:/unapproved 줄을 뺀 진술과 어휘, 기본 범위로 계산한다(C-20, 발견 2). 기능이 같은 폴더의 함수를
부르면(C-54 가) 그 함수 파일도 진술의 해시와 승인의 해시에 든다(called_files). 그 파일의 승인 줄은 두 해시에서 모두 뺀다
(결정 329의 2, _hash_called).
"""
import contextlib
import hashlib
import json
import os
import re
import stat

from .errors import GoetheError, Twice, once, whole
from .registry import part
from .syntax import read_lines, rel


def is_approval_line(ln):
    """기능 파일의 승인 줄: 0열에서 approved 나 unapproved 로 시작하는 줄(syntax.parse_feature 가 읽는 것과 같다).
    들여쓴 줄은 절의 내용이므로 approved 로 시작해도 승인 줄이 아니다."""
    words = ln.split()
    return bool(words) and not ln[0].isspace() and words[0].rstrip(":") in ("approved", "unapproved")


def _hash_lines(h, path, skip_approval=False):
    for ln in read_lines(path):
        norm = " ".join(ln.split())
        if not norm:
            continue
        if skip_approval and is_approval_line(ln):
            continue
        h.update(norm.encode("utf-8") + b"\n")


def _hash_called(h, paths):
    """부르는 단위들의 파일. 그 단위의 승인 줄은 그 단위의 승인이라 뺀다(결정 329의 2). 진술의 해시와 승인의 해시가 이것을 함께 쓴다
    (평가 반복 37바퀴의 오류 1, C-99. 예전에는 진술의 해시가 그 줄을 빼지 않아, 함수를 승인하면 부르는 기능의 증거가 모두 무효였다)."""
    for p in sorted(paths):
        _hash_lines(h, p, skip_approval=True)


def spec_hash(paths, called=()):
    """증거가 묶이는 진술의 해시. paths 는 진술, 어휘, 범위이고 called 는 부르는 단위들의 파일이다. 진술 자신의 승인 줄은 든다: 빼면 있던 장부의 해시가
    모두 바뀌므로 그대로 두었다(CHANGELOG 0.1.14). 그래서 그 줄을 고치면 check, test, monitor 를 다시 돌린다."""
    h = hashlib.sha256()
    for p in paths:
        _hash_lines(h, p)
    _hash_called(h, called)
    return h.hexdigest()[:12]


def called_files(vocab):
    """기능이 부르는 같은 폴더의 함수 파일들(C-54 가). 함수가 기능의 동작을 정하므로 어휘의 정의처럼 해시에 든다."""
    return [fn["function"].path for fn in (getattr(vocab, "functions", None) or {}).values()]


def hashes(feat, vocab, world):
    return spec_hash((feat.path, vocab.path, world.path), called_files(vocab))


def unit_hashes(f, called, world):
    """함수나 결정표 f 의 진술의 해시. called 는 f 가 부르는 단위들(function.unit_calls)이고 그 파일도 든다."""
    return spec_hash((f.path, f.vocab.path, world.path), [g.path for g in called])


def approval_world(feature_path, world_path):
    """승인이 묶이는 범위 파일: 기능과 같은 폴더의 small.world(명령의 기본 범위). 없으면 감사가 받은 범위.
    다른 범위로 감사해도 승인은 기본 범위에 대한 것이므로 그대로 맞는다."""
    p = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    return p if os.path.exists(p) else world_path


def approval_hash(feat, vocab, world_path, called=None):
    """승인 기록이 묶이는 해시. 승인 줄은 승인 자신이므로 뺀다. 그래서 승인 줄만 고쳐도 기록은 그대로 맞는다.
    기능이 부르는 함수 파일(C-54 가)도 든다(_hash_called). 함수를 부르지 않는 기능의 해시는 예전과 같다. 함수와 결정표의 승인도 같은 셈이다(결정 316, C-60). 그때 called 는 그 단위가 부르는 단위들이다."""
    h = hashlib.sha256()
    _hash_lines(h, feat.path, skip_approval=True)
    _hash_lines(h, vocab.path)
    _hash_lines(h, world_path)
    _hash_called(h, called_files(vocab) if called is None else [g.path for g in called])
    return h.hexdigest()[:12]


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def impl_hash(path):
    """test --impl 이 대조할 구현의 해시. 대조를 시작하기 전에 셈한다. 증거는 대조한 그 파일의 것이고, 대조하는 동안 구현이
    스스로를 지우거나 바꿀 수 있기 때문이다(평가 반복 16바퀴의 오류 4, C-61. 예전에는 통과한 뒤에 읽다가 Traceback 으로
    멈췄다). 읽지 못하는 파일은 불러오지 못하는 구현이다(impl-load)."""
    try:
        return file_hash(path)
    except OSError as e:
        raise GoetheError("impl-load", {"file": rel(path), "role": "impl"}, path=rel(path),
                          detail=f"{type(e).__name__}: {e}") from None


# ───────────────────────── 장부 ─────────────────────────

def ledger_path(feature_path):
    return os.path.join(os.path.dirname(os.path.abspath(feature_path)), ".goethe-evidence.json")


def ledger_load(feature_path, feat_name=None, noun="기능"):
    """장부를 읽는다. feat_name 을 주면 그 기능(함수나 결정표이면 noun 으로 부름)의 항목이 도구가 쓰는 꼴인지도 본다. 어긋나면
    ledger-syntax 오류다.
    장부를 읽는 명령(check, test --impl, monitor, audit)은 모두 여기를 거친다(평가 반복 5바퀴의 오류 1, C-46).
    읽지 못하는 장부(폴더, 파이프 같은 보통 파일이 아닌 것, 권한이 없는 파일, 아주 깊이 겹친 JSON)도 Traceback 이 아니라
    ledger-syntax 다(6바퀴의 오류 1, 2, C-47). 짝 없는 대리 문자가 든 글도 같다(16바퀴의 오류 4, C-61). 그런 글은 UTF-8 로 적을
    수 없어, 장부를 다시 쓰거나(다른 단위의 항목에 든 것도) 감사가 문장의 이름을 찍을 때 UnicodeEncodeError 로 멈췄다. 한 사전에 같은
    이름을 두 번 적은 장부도 같다(결정 460, C-93). 예전에는 마지막 것만 읽었고, 장부를 다시 쓸 때 앞의 것이 지워졌다."""
    p = ledger_path(feature_path)
    if not os.path.exists(p):
        return {}
    led = None
    if not os.path.isfile(p):   # 폴더, 파이프, 장치는 열지 않는다(파이프는 열면 기다리고, 장치는 끝없이 읽힌다)
        why = part("ledger-syntax", "folder" if os.path.isdir(p) else "special")
    else:
        try:
            with open(p, encoding="utf-8") as fh:
                led = json.load(fh, parse_int=whole, object_pairs_hook=once)
        except Twice as e:
            why = part("ledger-syntax", "twice", name=e.name)
        except (ValueError, GoetheError):   # 자릿수의 상한을 넘은 정수(errors.whole)와 UTF-8 이 아닌 바이트(UnicodeDecodeError)도 여기다
            why = part("ledger-syntax", "json")
        except RecursionError:  # 읽어 낼 수 있는 깊이는 파이썬의 판과 스택에 따라 다르다(3.9 는 약 1000겹, 3.13 은 약 10000겹, 3.14 는 8MB 스택에서 약 40000겹이고 스택이 크면 더 깊다)
            why = part("ledger-syntax", "deep")
        except OSError:         # 열거나 읽지 못함(권한 따위)
            why = part("ledger-syntax", "unreadable")
        else:
            if not isinstance(led, dict):
                why = part("ledger-syntax", "top")
            elif lone_surrogate(led):
                why = part("ledger-syntax", "surrogate")
            elif feat_name is not None and feat_name in led:
                why = _entry_trouble(led[feat_name], feat_name, noun)
            else:
                why = None
    if why:
        raise GoetheError("ledger-syntax", {"file": rel(p), "role": "ledger"}, path=rel(p), reason=why)
    return led


SURROGATE = re.compile("[\ud800-\udfff]")


def lone_surrogate(value):
    """JSON 에서 읽은 값의 글(열쇠와 값) 가운데 짝 없는 대리 문자가 든 것이 있는가. JSON 의 escape 로 쓴 짝 맞는 대리 문자는
    읽을 때 문자 하나가 된다. 깊이 겹친 값에서도 멈추지 않게 재귀하지 않고 걷는다."""
    todo = [value]
    while todo:
        x = todo.pop()
        if isinstance(x, str):
            if SURROGATE.search(x):
                return True
        elif isinstance(x, dict):
            todo += x
            todo += x.values()
        elif isinstance(x, list):
            todo += x
    return False


def _entry_trouble(entry, name, noun="기능"):
    """기능(noun) 항목의 꼴이 어긋난 곳(글) 하나. 맞으면 None.

    명령이 손대는 자리만 본다: 항목, items 와 그 안의 문장마다의 증거, tested_impl 의 path 와 hash,
    monitored_logs 의 로그마다의 path. 증거의 글, spec_hash, checked_run 은 보지 않는다. 그것이 어긋난 장부는
    지금처럼 감사가 증거를 무효로 판정한다(판정은 바꾸지 않는다).
    tested_impl 의 실행 인자(walks, length, seed, max_states)는 적혀 있으면 정수인지 본다. 감사가 그 값을 test 의
    인자로 다시 넘기는데 test 는 정수만 받기 때문이다(6바퀴의 오류 4, C-47). walks 와 length 는 test 가 받는 위 한계
    (RUN_MAX, 결정 245)도 본다(C-48). 음수도 본다(test 가 받지 않음, 결정 249. 186-3의 답, 결정 252, C-51). 그 밖의
    크기와 부호, 빠진 인자는 보지 않는다. test 가 받는 값이므로 지금처럼 감사가 다룬다(walks 나 length 가 0 이면 무작위
    실행을 하지 않은 것, max_states 가 1 보다 작으면 다시 돌린 test 가 통과하지 않아 무효이고, 빠지면 다시 돌리지 못함)."""
    if not isinstance(entry, dict):
        return part("ledger-syntax", "entry", noun=noun, feature=name)
    items = entry.get("items")
    if not isinstance(items, dict):
        return part("ledger-syntax", "items", noun=noun, feature=name)
    for sid, got in items.items():
        if not isinstance(got, dict):
            return part("ledger-syntax", "item", noun=noun, feature=name, statement=sid)
    if "tested_impl" in entry:
        impl = entry["tested_impl"]
        if not (isinstance(impl, dict) and isinstance(impl.get("path"), str) and isinstance(impl.get("hash"), str)):
            return part("ledger-syntax", "tested_impl", noun=noun, feature=name)
        for key in TESTED_RUN:
            # JSON 의 true, false 는 파이썬에서 int 의 갈래(bool)지만 test 는 받지 않는다
            if key in impl and (not isinstance(impl[key], int) or isinstance(impl[key], bool)):
                return part("ledger-syntax", "tested_run", noun=noun, feature=name, key=key, flag=key.replace("_", "-"))
            if key in RUN_MAX and key in impl and impl[key] < 0:     # 결정 252(C-51)
                return part("ledger-syntax", "tested_min", noun=noun, feature=name, key=key, flag=key, value=impl[key])
            if key in RUN_MAX and key in impl and impl[key] > RUN_MAX[key]:     # 결정 245(C-48)
                return part("ledger-syntax", "tested_max", noun=noun, feature=name, key=key, flag=key, most=RUN_MAX[key],
                            value=impl[key])
    if "monitored_logs" in entry:
        logs = entry["monitored_logs"]
        if not (isinstance(logs, dict)
                and all(isinstance(r, dict) and isinstance(r.get("path"), str) for r in logs.values())):
            return part("ledger-syntax", "monitored_logs", noun=noun, feature=name)
    return None


def impl_trouble(feature_path, entry):
    """항목의 tested 증거가 묶인 구현(tested_impl)이 없거나 테스트한 뒤에 바뀌었으면 그 까닭(tested-void 의 조각), 아니면 None."""
    impl = entry.get("tested_impl")
    if not impl:
        return part("tested-void", "no-record")
    p = os.path.join(os.path.dirname(ledger_path(feature_path)), impl["path"])
    if not os.path.isfile(p):       # 있지만 보통 파일이 아니면 그렇게 적는다(폴더를 가리키는 빈 글과 "." 도. 37바퀴의 오류 2, C-99)
        return part("tested-void", "not-file" if os.path.exists(p) else "missing", path=impl["path"])
    try:
        now = file_hash(p)
    except OSError:     # 읽을 권한이 없음 따위(C-48, 평가 반복 7바퀴의 오류 3. 예전에는 Traceback)
        return part("tested-void", "unreadable", path=impl["path"])
    if now != impl["hash"]:
        return part("tested-void", "changed", path=impl["path"], recorded=impl["hash"], current=now)
    return None


_DRY = []
MERGED = ("monitored_logs",)   # 로그마다 따로 쌓이는 실행 기록. 덮어쓰지 않고 더한다
TESTED_RUN = ("walks", "length", "seed", "max_states")   # test --impl 이 tested_impl 에 남기는 실행 인자(정수)
# test 의 --walks 와 --length 의 위 한계(결정 245, 평가 반복 7바퀴의 W-1, C-48). 지금의 기본값이다. 더 큰 값은 test 가
# bad-arguments 로 받지 않고(cli), 장부의 tested_impl 에 적힌 그런 값은 ledger-syntax 다. 음수도 같다(결정 249, 252).
# 더 작은 값은 받고 기록하지만 감사가 tested 로 치지 않는다(short_run)
RUN_MAX = {"walks": 2000, "length": 60}


def short_run(run):
    """기능의 test 의 실행 인자 run(walks, length)이 기본 크기(RUN_MAX)보다 작으면 그 까닭의 조각 이름, 아니면 None. 그런 기록은 감사가 tested 로 치지
    않는다(결정 475, C-101. 결정 249 는 0 만 그랬다). 짧은 실행은 기본 크기가 닿는 차이와 깨지는 불변식에 닿지 않기 때문이다."""
    if run["walks"] < 1 or run["length"] < 1:
        return "no-walks"
    return "short-walks" if any(run[k] < most for k, most in RUN_MAX.items()) else None


@contextlib.contextmanager
def dry_run():
    """이 안에서 부른 명령은 장부를 쓰지 않는다. 감사가 증거를 다시 만들어 볼 때 쓴다."""
    _DRY.append(True)
    try:
        yield
    finally:
        _DRY.pop()


NO_LEDGER = "GOETHE_NO_LEDGER"   # 감사가 test 를 별도 프로세스로 다시 돌릴 때 그 프로세스가 장부를 쓰지 않게 한다


def ledger_record(feature_path, feat_name, shash, kind, detail, stmt_ids, meta=None, noun="기능", idle=()):
    """문장 stmt_ids 의 kind 증거를 적는다. idle 은 이 실행이 견주지 않아 그 증거를 남기지 않는 문장들이고, 장부에 남아 있던 것도 지운다(결정 450,
    452. _forget)."""
    if _DRY or os.environ.get(NO_LEDGER):
        return
    led = ledger_load(feature_path, feat_name, noun)
    entry = led.get(feat_name)
    if idle and not entry and not stmt_ids:     # 견준 문장이 없고 지울 것도 없다
        return
    if not entry or entry.get("spec_hash") != shash:
        entry = {"spec_hash": shash, "items": {}}   # 진술이 바뀌면 이전 증거는 무효
    for k, v in (meta or {}).items():
        if k in MERGED and isinstance(entry.get(k), dict):
            entry[k].update(v)
        else:
            entry[k] = v
    for sid in stmt_ids:
        entry["items"].setdefault(sid, {})[kind] = detail
    _forget(entry, kind, detail, idle, (meta or {}).get("monitored_logs", ()))
    led[feat_name] = entry
    ledger_write(feature_path, led)


def ledger_forget(feature_path, feat_name, shash, kind, detail, idle, logs):
    """적을 증거가 하나도 없는 실행이, 견주지 않은 문장들 idle 의 옛 증거만 지운다(결정 452의 7, 평가 반복 26바퀴의 오류 2). monitor 의 idle 은
    기한이 되었지만 견주지 않은 기한뿐이다(결정 456의 2). 지울 것이 없으면 장부를 건드리지 않는다. 다른 판의 진술에 대한 장부는 이미 모두 무효다."""
    if _DRY or os.environ.get(NO_LEDGER):
        return
    led = ledger_load(feature_path, feat_name)
    entry = led.get(feat_name)
    if entry and entry.get("spec_hash") == shash and _forget(entry, kind, detail, idle, logs):
        ledger_write(feature_path, led)


def _forget(entry, kind, detail, idle, logs):
    """장부의 항목 entry 에서 문장들 idle 의 kind 증거를 지우고, 지운 것이 있는지 돌려준다. monitored 는 로그마다의 증거이므로 이 로그(logs: 장부
    폴더에서 본 경로)가 남긴 것만 지운다. 증거의 글에는 로그의 파일 이름만 있어, 이름이 같은 다른 경로의 로그가 기록되어 있으면 어느 로그의 것인지
    모르므로 두고 감사에 맡긴다. 감사는 기록된 로그를 모두 다시 대조한다(평가 반복 26바퀴의 오류 1)."""
    if kind == "monitored":
        names = {os.path.basename(p) for p in logs}
        if any(os.path.basename(p) in names for p in entry.get("monitored_logs", ()) if p not in logs):
            return False
    gone = [sid for sid in idle if kind in entry["items"].get(sid, {}) and (kind != "monitored" or entry["items"][sid][kind] == detail)]
    for sid in gone:
        del entry["items"][sid][kind]
        if not entry["items"][sid]:
            del entry["items"][sid]
    return bool(gone)


def ledger_write(feature_path, led):
    """장부를 통째로 다시 쓴다. 글을 먼저 다 지은 뒤 같은 폴더의 새 파일에 쓰고 os.replace 로 바꿔 끼우므로, 쓰다가 멈춰도
    원래 장부가 그대로 남는다(평가 반복 6바퀴의 오류 3, C-47). 예전에는 장부를 비운 뒤 쓰다가 멈춰, 다른 기능의 항목과
    이미 쌓인 증거를 잃고 깨진 JSON 이 남았다.

    글은 예전의 json.dump 와 같은 파이썬 인코더로 짓는다(바이트까지 같은 글). 그래서 약 1000겹이 넘는 값(처리하지 않는
    기능의 항목에 든 것 따위)은 어느 판에서도 RecursionError 로 멈추고, 파일을 건드리지 않고 ledger-syntax 로 끝난다.
    읽을 때 같은 까닭으로 멈추는 것과 같은 글이다. json.dumps 는 3.13 부터 들여쓰기도 C 로 지어 그런 값을 끝까지 쓰지만,
    들여쓰기가 깊이의 제곱으로 늘어 작은 장부가 수백 MB 가 되므로 쓰지 않는다.

    있던 장부의 권한은 예전(그 자리에 다시 씀)처럼 잇는다: 모드와 접근 ACL, 소유자(root 일 때)와 그룹(쓰는 사람이 그
    그룹에 들면). tools/migrate_stage1.py 의 write_new 와 같다. 장부가 링크이면 링크가 가리키는 파일을 바꾼다.
    바꿔 끼울 수 없거나 바꿔 끼우면 예전과 달라지는 곳에서는 예전처럼 그 자리에 쓴다: 폴더에 새 파일을 만들 수 없을 때
    (폴더에는 쓸 수 없고 장부 파일에만 쓸 수 있는 따위), 있던 장부에 쓸 수 없을 때(읽기 전용. 예전처럼 쓰지 못하고
    멈춘다), 장부가 다른 이름과 하드 링크로 이어져 있을 때(그 이름도 새 글을 보게)."""
    p = ledger_path(feature_path)
    try:
        text = "".join(json.JSONEncoder(ensure_ascii=False, indent=2).iterencode(led))
    except RecursionError:
        raise GoetheError("ledger-syntax", {"file": rel(p), "role": "ledger"}, path=rel(p),
                          reason=part("ledger-syntax", "deep")) from None
    if SURROGATE.search(text):      # UTF-8 이 아닌 이름의 로그나 구현의 경로(C-63. 예전에는 쓰다가 UnicodeEncodeError)
        raise GoetheError("ledger-write", {"file": rel(p), "role": "ledger"}, path=rel(p), form="name")
    target = os.path.realpath(p)
    try:
        st = os.stat(target)
    except OSError:
        st = None
    in_place = st is not None and (not os.access(target, os.W_OK) or st.st_nlink > 1)
    made = None if in_place else _new_beside(target)
    if made is None:
        try:
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(text)
        except OSError:     # 쓸 권한이 없음 따위(C-48, 평가 반복 7바퀴의 오류 4. 예전에는 Traceback)
            raise GoetheError("ledger-write", {"file": rel(p), "role": "ledger"}, path=rel(p)) from None
        return
    tmp, fd = made
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        if st is not None:
            _keep_access(target, tmp, st)
        os.replace(tmp, target)
    except BaseException as e:
        with contextlib.suppress(OSError):
            os.remove(tmp)
        if isinstance(e, OSError):
            raise GoetheError("ledger-write", {"file": rel(p), "role": "ledger"}, path=rel(p)) from None
        raise


def _keep_access(target, tmp, st):
    """tmp 에 있던 장부 target 의 소유자, 그룹, 접근 ACL, 모드를 옮긴다. 옮기지 못하는 것은 두고 지나간다."""
    try:
        os.chown(tmp, st.st_uid, st.st_gid)     # root 가 아니면 소유자는 대개 못 바꾼다
    except (AttributeError, OSError):
        with contextlib.suppress(AttributeError, OSError):
            os.chown(tmp, -1, st.st_gid)        # 그룹만이라도(쓰는 사람이 그 그룹에 들면 된다)
    try:
        acl = os.getxattr(target, "system.posix_acl_access")
    except (AttributeError, OSError):
        acl = None
    if acl is None:                             # ACL 이 없던 장부이면 폴더의 기본 ACL 에서 받은 것을 지운다
        with contextlib.suppress(AttributeError, OSError):
            os.removexattr(tmp, "system.posix_acl_access")
    os.chmod(tmp, stat.S_IMODE(st.st_mode))
    if acl is not None:                         # 접근 ACL 을 그대로 옮긴다(모드의 그룹 칸은 ACL 의 mask)
        with contextlib.suppress(AttributeError, OSError):
            os.setxattr(tmp, "system.posix_acl_access", acl)


def _new_beside(target):
    """target 과 같은 폴더에 새 임시 파일을 만들어 (경로, 파일 기술자)를 돌려준다. 만들 수 없으면 None.
    권한은 open(…, "w") 로 새로 만든 파일과 같다(umask 를 따름). Windows 에서는 open(…, "w") 처럼 바이너리로 열어
    줄 끝을 한 번만 바꾼다(tempfile 과 같음)."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    for n in range(100):
        tmp = f"{target}.{os.getpid()}-{n}.tmp"
        try:
            return tmp, os.open(tmp, flags, 0o666)
        except FileExistsError:
            continue
        except OSError:
            return None
    return None


# ───────────────────────── 승인 기록 ─────────────────────────

APPROVAL_KEYS = ("approved by", "date", "questions", "hash")


def approval_path(feature_path):
    return os.path.splitext(os.path.abspath(feature_path))[0] + ".approval"


def approval_load(feature_path):
    """승인 기록을 읽는다. 없으면 None. 줄마다 '<이름>: <값>' 이고 # 으로 시작하는 줄과 빈 줄은 건너뛴다. 이름마다 한 줄이다(결정 460,
    C-93). 예전에는 낡은 hash 줄 뒤에 맞는 hash 줄을 더하면 감사가 승인 뒤의 변경을 알리지 않았다."""
    p = approval_path(feature_path)
    if not os.path.exists(p):
        return None
    at = {"file": rel(p), "role": "approval"}
    # 열지 못하는 기록(폴더, 파이프 같은 보통 파일이 아닌 것, 읽을 권한이 없는 파일)도 Traceback 이 아니라 approval-syntax 다
    # (C-48, 평가 반복 7바퀴의 오류 2). 장부의 ledger_load 와 같은 갈래다
    if not os.path.isfile(p):
        raise GoetheError("approval-syntax", at, path=rel(p),
                          reason=part("approval-syntax", "folder" if os.path.isdir(p) else "special"))
    try:
        with open(p, "rb"):
            pass
    except OSError:
        raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "unreadable")) from None
    rec = {}
    for ln in read_lines(p):
        s, no = ln.strip(), ln.no
        if not s or s.startswith("#"):
            continue
        m = re.match(r"^([a-z][a-z ]*[a-z]):\s*(\S.*)$", s)
        if not m or m.group(1) not in APPROVAL_KEYS:
            raise GoetheError("approval-syntax", dict(at, line=no), path=rel(p),
                              reason=part("approval-syntax", "line", no=no))
        if m.group(1) in rec:
            raise GoetheError("approval-syntax", dict(at, line=no), path=rel(p),
                              reason=part("approval-syntax", "twice", no=no, key=m.group(1)))
        rec[m.group(1)] = m.group(2).strip()
    for k in APPROVAL_KEYS:
        if k not in rec:
            raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "missing", key=k))
    if not rec["questions"].isdigit():
        raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "questions"))
    if not re.match(r"^[0-9a-f]{12}$", rec["hash"]):
        raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "hash"))
    return rec
