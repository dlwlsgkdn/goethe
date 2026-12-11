# -*- coding: utf-8 -*-
"""증거 장부와 승인 기록.

명령(check, test, monitor)은 얻은 증거를 .goethe-evidence.json 에 진술의 해시와 함께 적는다.
진술, 어휘, 범위 중 하나라도 바뀌면 이전 증거는 무효다. 명령은 증거와 함께 그것을 다시 만들 실행의 기록
(checked_run, tested_impl, monitored_logs)을 남기고, 감사(evidence.py)는 그 기록으로 증거를 다시 만들어 본다.
감사가 다시 돌릴 때는 dry_run() 안에서 돌리거나(check, monitor), 환경 변수 GOETHE_NO_LEDGER 를 준 별도
프로세스로 돌려(test) 장부를 쓰지 않는다.

승인 기록은 기능 파일 옆의 <기능>.approval 이다. 사람이 쓰고 검사기는 읽기만 한다.
해시는 0열의 approved:/unapproved 줄을 뺀 진술과 어휘, 기본 범위로 계산한다(C-20, 발견 2).
"""
import contextlib
import hashlib
import json
import os
import re
import shutil

from .errors import GoetheError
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


def spec_hash(*paths):
    h = hashlib.sha256()
    for p in paths:
        _hash_lines(h, p)
    return h.hexdigest()[:12]


def hashes(feat, vocab, world):
    return spec_hash(feat.path, vocab.path, world.path)


def approval_world(feature_path, world_path):
    """승인이 묶이는 범위 파일: 기능과 같은 폴더의 small.world(명령의 기본 범위). 없으면 감사가 받은 범위.
    다른 범위로 감사해도 승인은 기본 범위에 대한 것이므로 그대로 맞는다."""
    p = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    return p if os.path.exists(p) else world_path


def approval_hash(feat, vocab, world_path):
    """승인 기록이 묶이는 해시. 승인 줄은 승인 자신이므로 뺀다. 그래서 승인 줄만 고쳐도 기록은 그대로 맞는다."""
    h = hashlib.sha256()
    _hash_lines(h, feat.path, skip_approval=True)
    _hash_lines(h, vocab.path)
    _hash_lines(h, world_path)
    return h.hexdigest()[:12]


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


# ───────────────────────── 장부 ─────────────────────────

def ledger_path(feature_path):
    return os.path.join(os.path.dirname(os.path.abspath(feature_path)), ".goethe-evidence.json")


def ledger_load(feature_path, feat_name=None):
    """장부를 읽는다. feat_name 을 주면 그 기능의 항목이 도구가 쓰는 꼴인지도 본다. 어긋나면 ledger-syntax 오류다.
    장부를 읽는 명령(check, test --impl, monitor, audit)은 모두 여기를 거친다(평가 반복 5바퀴의 오류 1, C-46).
    읽지 못하는 장부(폴더, 권한이 없는 파일, 아주 깊이 겹친 JSON)도 Traceback 이 아니라 ledger-syntax 다(6바퀴의 오류 1, 2, C-47)."""
    p = ledger_path(feature_path)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8") as fh:
            led = json.load(fh)
    except ValueError:      # UTF-8 이 아닌 바이트(UnicodeDecodeError)도 여기다
        why = part("ledger-syntax", "json")
    except RecursionError:  # 읽어 낼 수 있는 깊이는 파이썬의 판과 스택에 따라 다르다(3.9 는 약 1000겹, 3.13 은 약 10000겹, 3.14 는 약 45000겹)
        why = part("ledger-syntax", "deep")
    except OSError:         # 열거나 읽지 못함. 장부 자리가 폴더이면 그렇다고 적는다
        why = part("ledger-syntax", "folder" if os.path.isdir(p) else "unreadable")
    else:
        if not isinstance(led, dict):
            why = part("ledger-syntax", "top")
        elif feat_name is not None and feat_name in led:
            why = _entry_trouble(led[feat_name], feat_name)
        else:
            why = None
    if why:
        raise GoetheError("ledger-syntax", {"file": rel(p), "role": "ledger"}, path=rel(p), reason=why)
    return led


def _entry_trouble(entry, name):
    """기능 항목의 꼴이 어긋난 곳(글) 하나. 맞으면 None.

    명령이 손대는 자리만 본다: 항목, items 와 그 안의 문장마다의 증거, tested_impl 의 path 와 hash,
    monitored_logs 의 로그마다의 path. 증거의 글, spec_hash, checked_run 은 보지 않는다. 그것이 어긋난 장부는
    지금처럼 감사가 증거를 무효로 판정한다(판정은 바꾸지 않는다).
    tested_impl 의 실행 인자(walks, length, seed, max_states)는 적혀 있으면 정수인지만 본다. 감사가 그 값을 test 의
    인자로 다시 넘기는데 test 는 정수만 받기 때문이다(6바퀴의 오류 4, C-47). 값의 크기와 부호, 빠진 인자는 보지 않는다.
    test 가 받는 값이므로 지금처럼 감사가 다룬다(1 보다 작으면 무효, 빠지면 다시 돌리지 못함)."""
    if not isinstance(entry, dict):
        return part("ledger-syntax", "entry", feature=name)
    items = entry.get("items")
    if not isinstance(items, dict):
        return part("ledger-syntax", "items", feature=name)
    for sid, got in items.items():
        if not isinstance(got, dict):
            return part("ledger-syntax", "item", feature=name, statement=sid)
    if "tested_impl" in entry:
        impl = entry["tested_impl"]
        if not (isinstance(impl, dict) and isinstance(impl.get("path"), str) and isinstance(impl.get("hash"), str)):
            return part("ledger-syntax", "tested_impl", feature=name)
        for key in TESTED_RUN:
            # JSON 의 true, false 는 파이썬에서 int 의 갈래(bool)지만 test 는 받지 않는다
            if key in impl and (not isinstance(impl[key], int) or isinstance(impl[key], bool)):
                return part("ledger-syntax", "tested_run", feature=name, key=key, flag=key.replace("_", "-"))
    if "monitored_logs" in entry:
        logs = entry["monitored_logs"]
        if not (isinstance(logs, dict)
                and all(isinstance(r, dict) and isinstance(r.get("path"), str) for r in logs.values())):
            return part("ledger-syntax", "monitored_logs", feature=name)
    return None


_DRY = []
MERGED = ("monitored_logs",)   # 로그마다 따로 쌓이는 실행 기록. 덮어쓰지 않고 더한다
TESTED_RUN = ("walks", "length", "seed", "max_states")   # test --impl 이 tested_impl 에 남기는 실행 인자(정수)


@contextlib.contextmanager
def dry_run():
    """이 안에서 부른 명령은 장부를 쓰지 않는다. 감사가 증거를 다시 만들어 볼 때 쓴다."""
    _DRY.append(True)
    try:
        yield
    finally:
        _DRY.pop()


NO_LEDGER = "GOETHE_NO_LEDGER"   # 감사가 test 를 별도 프로세스로 다시 돌릴 때 그 프로세스가 장부를 쓰지 않게 한다


def ledger_record(feature_path, feat_name, shash, kind, detail, stmt_ids, meta=None):
    if _DRY or os.environ.get(NO_LEDGER):
        return
    led = ledger_load(feature_path, feat_name)
    entry = led.get(feat_name)
    if not entry or entry.get("spec_hash") != shash:
        entry = {"spec_hash": shash, "items": {}}   # 진술이 바뀌면 이전 증거는 무효
    for k, v in (meta or {}).items():
        if k in MERGED and isinstance(entry.get(k), dict):
            entry[k].update(v)
        else:
            entry[k] = v
    for sid in stmt_ids:
        entry["items"].setdefault(sid, {})[kind] = detail
    led[feat_name] = entry
    ledger_write(feature_path, led)


def ledger_write(feature_path, led):
    """장부를 통째로 다시 쓴다. 글을 먼저 다 지은 뒤 같은 폴더의 새 파일에 쓰고 os.replace 로 바꿔 끼우므로, 쓰다가 멈춰도
    원래 장부가 그대로 남는다(평가 반복 6바퀴의 오류 3, C-47). 예전에는 장부를 비운 뒤 쓰다가 멈춰, 다른 기능의 항목과
    이미 쌓인 증거를 잃고 깨진 JSON 이 남았다.

    글로 짓지 못하는 장부(처리하지 않는 기능의 항목에 든 아주 깊이 겹친 값)는 파일을 건드리지 않고 ledger-syntax 로
    끝난다. 읽을 때 같은 까닭으로 멈추는 것과 같은 글이다. 들여쓰기를 주는 json.dump 는 파이썬으로 지어 약 1000겹에서
    멈추지만, json.dumps 는 3.13 부터 들여쓰기도 C 로 지어 그 판이 읽어 낸 깊이를 모두 쓴다(3.9 는 읽기가 먼저 멈춘다).
    폴더에 새 파일을 만들 수 없으면(폴더에는 쓸 수 없고 장부 파일에만 쓸 수 있는 따위) 예전처럼 그 자리에 쓴다."""
    p = ledger_path(feature_path)
    try:
        text = json.dumps(led, ensure_ascii=False, indent=2)
    except RecursionError:
        raise GoetheError("ledger-syntax", {"file": rel(p), "role": "ledger"}, path=rel(p),
                          reason=part("ledger-syntax", "deep")) from None
    target = os.path.realpath(p)          # 장부가 링크이면 예전처럼 링크가 가리키는 파일을 바꾼다
    made = _new_beside(target)
    if made is None:
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text)
        return
    tmp, fd = made
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        if os.path.exists(target):
            shutil.copymode(target, tmp)  # 예전처럼 있던 장부의 권한을 그대로 둔다
        os.replace(tmp, target)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(tmp)
        raise


def _new_beside(target):
    """target 과 같은 폴더에 새 임시 파일을 만들어 (경로, 파일 기술자)를 돌려준다. 만들 수 없으면 None.
    권한은 open(…, "w") 로 새로 만든 파일과 같다(umask 를 따름)."""
    for n in range(100):
        tmp = f"{target}.{os.getpid()}-{n}.tmp"
        try:
            return tmp, os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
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
    """승인 기록을 읽는다. 없으면 None. 줄마다 '<이름>: <값>' 이고 # 으로 시작하는 줄과 빈 줄은 건너뛴다."""
    p = approval_path(feature_path)
    if not os.path.exists(p):
        return None
    at = {"file": rel(p), "role": "approval"}
    rec = {}
    for ln in read_lines(p):
        s, no = ln.strip(), ln.no
        if not s or s.startswith("#"):
            continue
        m = re.match(r"^([a-z][a-z ]*[a-z]):\s*(\S.*)$", s)
        if not m or m.group(1) not in APPROVAL_KEYS:
            raise GoetheError("approval-syntax", dict(at, line=no), path=rel(p),
                              reason=part("approval-syntax", "line", no=no))
        rec[m.group(1)] = m.group(2).strip()
    for k in APPROVAL_KEYS:
        if k not in rec:
            raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "missing", key=k))
    if not rec["questions"].isdigit():
        raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "questions"))
    if not re.match(r"^[0-9a-f]{12}$", rec["hash"]):
        raise GoetheError("approval-syntax", at, path=rel(p), reason=part("approval-syntax", "hash"))
    return rec
