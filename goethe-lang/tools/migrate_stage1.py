# -*- coding: utf-8 -*-
"""goethe 2 1단계의 이전 도구(C-37 바): 옛 꼴의 어휘, 기능, 범위, 로그를 1단계의 꼴(grammar: 2)로 옮긴다.

  cd goethe-lang
  python3 tools/migrate_stage1.py <폴더나 파일>...                 미리 보기: 아무 파일도 쓰지 않고 보고만 낸다
  python3 tools/migrate_stage1.py <폴더나 파일>... --out <폴더>    옮긴 파일을 <폴더>에 쓴다(원본은 고치지 않음)
  python3 tools/migrate_stage1.py <폴더나 파일>... --json          보고를 JSON 으로 낸다

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 10이다. 묶음은 폴더 하나다(기능은 같은 폴더의 어휘를
쓰므로). 파일을 주면 그 파일이 든 폴더 하나(그 아래의 폴더는 빼고)를 옮기고, 폴더를 주면 그 폴더와 그 아래의 폴더를 모두
옮긴다. 원본은 고치지 않고, --out 이나 그 안의 쓸 자리가 원본과 겹치거나 원본 파일이나 폴더와 같으면(심볼릭 링크, 하드
링크, 바인드 마운트 포함. 같은지는 장치와 아이노드로 봄) 아무것도 쓰지 않고 멈춘다. 쓸 때는 같은 폴더의 임시 파일에 쓰고
이름을 바꿔 끼우므로(os.replace), 쓸 자리가 묶음 밖의 파일과 하드 링크로 이어져 있어도 그 파일은 바뀌지 않는다. 새 파일의
권한은 open(dest, "w") 와 같고(umask 나 폴더의 기본 ACL), 이미 있던 파일은 그 권한(모드와 접근 ACL. ACL 이 없던 파일은
폴더의 기본 ACL 도 받지 않음. 소유자는 root 일 때, 그룹은 쓰는 사람이 그 그룹에 들면)을 잇는다. 쓰다 멈추면 보고의 머리와 JSON 의 write_error 에 쓴 파일과 쓰지 않은 파일을 적는다. 승인 기록(.approval)은 읽지도 쓰지도 않고, 기능의 approved: 줄도 그대로 둔다(결정 127,
141). 옮기기 전과 뒤의 의미 diff 와 소유자가 돌릴 승인 기록 명령은 옮긴 파일을 커밋하는 PR(1단계의 사)이 적는다.

기계적으로 옮기는 것(뜻이 같음):
  - 어휘와 기능의 머리줄에 grammar: 2 를 단다.
  - 수 타입의 decimal <단위> → integer <단위>(결정 146).
  - 효과가 바꾸는 필드에 (changes) 를 단다(결정 135). 필드의 엔티티는 그 사건을 내보내는 기능의 옛 꼴의 묶음으로 정하고,
    내보내는 기능이 없으면 이 어휘를 쓰는 기능 모두의 묶음으로 정한다(옛 꼴의 dynamic 과 같음).
  - 사건 인자의 이름: 옛 꼴은 차례로 묶었다(첫 인자는 생애 주기의 대상, per line 사건의 둘째 인자는 목록의 항목). 그
    엔티티의 소문자 이름으로 바꾸고, 효과 안의 이름도 따라 바꾼다(결정 113).
  - 대상 자신의 필드를 바꾸는 효과는 어휘에서 지우고, 그 사건을 내보내는 행의 does 칸으로 옮긴다. 조건이 있는 행이면 효과의
    근거였던 그 행의 when 을 since guard 로 양 전체에 잇는다(결정 112, 169). 다른 엔티티에 주는 효과는 어휘에 남긴다.
    그 사건을 내보내는 행을 모두 옮길 때만 지운다. 한 행이 같은 필드를 두 번 바꾸게 되거나(새 꼴은 받지 않음) 옮기지 못하는
    행이 있거나 그 사건을 내보내는 행이 없으면(if broken 만 내보내면) 사건의 블록과 그 행을 원래 글로 두고 넘긴다.
  - 6칸 행 → 7칸 행: 갱신 없는 행의 does 는 nothing, when 의 always → any(결정 168. 조건 없는 행이 바꾸거나 내보내는 값은
    since 근거 없이 타입으로 확인되어야 하므로(결정 169) 판정이 바뀔 수 있음. 검증에서 주의로 적음), <사건> per line →
    for every <항목> in <대상>.<목록>: <사건>(<항목>: <항목>)(결정 114), 내보내는 사건의 괄호.
  - 식: 정의 호출의 위치 인자 → 이름 붙은 인자(결정 116), 비교와 and 둘레의 괄호(결정 117), 양쪽을 띄운 뺄셈(결정 149),
    정의의 since 줄 → 본문의 꼬리.
  - 결과 타입이 yes or no 인 정의의 맨 부름이 조건이면 <부름> equals yes, not <부름> 이면 <부름> equals no(not 뒤의 부름을
    괄호로 싼 원본은 not (<부름> equals yes)). 새 꼴은 맨 부름을 조건으로 받지 않는다(결정 260, 2단계의 바).
  - 기능의 policy 절(옛 꼴은 none 만 받음)을 지운다. 새 꼴에는 이 절이 없다(2단계의 바). 그 절의 주석은 그 자리에 남긴다.
  - 기능이 받는데 어휘에 선언이 없는 사건의 선언(결정 190): 그 사건을 받거나 내보내는 기능들의 대상이 하나로 정해지면
    event <사건>(<대상>) 를
    어휘 끝에 더하고 보고에 따로 적는다(PR #174 의 남은 질문 (3)의 3. 이 도구의 PR 이 권고와 함께 정함).
  - 로그의 옛 꼴 → 기록 형식 2판({"v": 2, "seq", "t", "dir", "event", "args"}). 줄의 사건이 선언한 인자가 대상 하나일
    때만 옮긴다(옛 꼴의 로그는 대상 하나만 실었고, 2판은 선언한 인자를 모두 싣는다).
옮겼지만 뜻(판정)이 바뀔 수 있는 곳은 보고에 따로 적는다(주의): 뺄셈(옛 꼴은 결과가 음수면 잘 정의되지 않아 실패했고, 새
꼴은 담는 자리의 한계만 봄. 결정 110. 결과 타입의 아래 한계가 0 이 아니거나 one of 나 1 이 아닌 step 이 있으면 정의도), 한 행이 같은 필드를 더하고 빼는 효과를 함께 내는 곳,
옛 꼴이 읽지 않던 타입 줄의 한계(옛 꼴은 타입의 이름만 읽고 수 필드는 음수가 되는지만 봄(결정 140). 새 꼴이 처음 보는
at most, 0 이 아닌 at least, 1 이 아닌 step, between, one of. 타입의 값에 음수가 있으면 옛 꼴이 막던 그 음수를 받는 것도 적음),
옮기기 전과 뒤의 닫힘 검사(closure)를 견주어 옮긴 뒤에만 나는 문제(조건 없는 행의 does 와 그 행이 내보내는 효과, since 근거가 없는 정의 따위. 결정 169. 옮긴 묶음이 새 꼴로 읽히지
않아 견주지 못하면 값을 바꾸거나 효과가 있는 사건을 내보내는 조건 없는 행을 글로 찾아 적음), 옮기기 전과 뒤의 로그 감시의
판정이 다른 로그.
옮기지 않고 사람에게 넘기는 것: 옛 꼴로 읽히지 않는 파일, 대상이 여럿이라 이름을 정하지 못하는 사건 인자, 목록 필드의
제약(unique by, at least 1 item), 소수가 있는 decimal, 받는 사건의 효과, per line 의 항목을 싣지 못하는 사건, sum of … where
의 조건에 새 꼴이 받지 않는 꼴(결정 120), 새 꼴이 받지 않는 범위의 값(예·아니오 필드의 다른 이름, 타입의 값이 아닌 수),
로그의 줄마다 내보낸 사건(2판의 꼴은 결정 208 이 정했지만 이 도구는 옮기지 않음. 손으로 옮긴다)과 선언한 인자를 다
싣지 못하는 줄, 대상의 소문자 이름이 기록 형식 2판의 키와 같은 로그, 옮긴 탓으로 새 꼴의 로그 감시가 읽지 못하는
로그 따위. 넘긴 곳은 원래 글을 그대로 둔다.
사람이 정할 새 값(수 타입의 위 한계와 옛 꼴에 없던 아래 한계, 범위의 bound 줄, 범위에 꼭 적어야 하는 처음 값)은
파일에 넣지 않고, 초안과 그 근거를 보고에 따로 적는다(결정 128). 처음 값은 새 꼴이 꼭 적게 하는 예·아니오와 이름 붙은
열거 필드(결정 165, 181)와, 적지 않으면 0 인데 0 이 새 타입의 값이 아닌 (changes) 수 필드다. 초안은 새 꼴이 받는 값이다
(한계는 step 의 배수, 결정 155).
검증: 옮긴 묶음을 사람이 정할 값만 채운 사본(한계는 초안이나 넉넉한 임시 값, 처음 값은 no 나 첫 열거 값 따위의 임시 값)에
두고 기능마다 새 꼴의 검사기로 읽어 본다(그 기능으로 읽히는 범위가 없으면 범위 없이). 범위의 줄에서 난 오류는 그 줄을
넘기고, 기능과 어휘는 읽혔으므로 닫힘 검사는 범위 없이 견준다. 읽히면 옮기기 전(원본)과 뒤(사본)의 닫힘 검사를 견주어
옮긴 뒤에만 나는 문제를 주의로 적는다. 옮긴 로그는 옮기기 전(옛 꼴의 기능과 로그)과 뒤(옮긴 기능과 로그)에 로그 감시를
돌린다. 범위는 그 기능과 새 꼴로 함께 읽힌 범위 하나하나이고(그런 범위가 없으면 돌리지 못했다고 적음), 범위마다 옛 꼴은
읽는데 새 꼴이 읽지 못하거나, 둘 다 읽지 못하되 새 꼴이 옛 꼴이 읽은 줄에서 멈추면(옛 꼴이 로그의 줄이 아닌 곳에서 멈추면
새 꼴이 멈춘 줄까지 둔 옛 로그 뒤에 JSON 이 아닌 줄 하나를 두고, 옛 꼴이 그 줄에서 멈추는지로 봄) 옮긴 탓이므로 그 로그를 넘긴다(--out 에 쓰지 않음). 둘 다 같은 줄(이나 새 꼴이 더 뒤)에서 멈추면 옮긴 탓이 아니고 그 앞의 줄로
판정을 견준다. 감시가 예외로 멈추면 그 범위에서 로그의 줄이 아닌 곳에서 멈춘 것으로 본다(묶음은 잃지 않음). 새 꼴이 읽은
범위가 없으면 검증의 오류로 적고, 판정이 다르면 주의로 적는다. 승인 기록은 이 사본에도
두지 않는다. 보고의 글에서 사본의 임시 경로는 지운다.

종료 코드: 0 은 모두 옮겼고 사람에게 남은 것이 없음, 1 은 사람이 정할 값, 넘긴 곳, 뜻이 바뀔 수 있는 곳, 옮기지 않은 파일이나
검증의 오류가 있음, 2 는 쓰는 법의 오류(원본과 겹치는 --out 따위)나 --out 에 다 쓰지 못함(쓴 파일과 쓰지 않은 파일을 적음)이다.
Python 3.14 의 표준 라이브러리만 쓴다.
"""
import argparse
import contextlib
import copy
import difflib
import json
import os
import re
import secrets
import shutil
import stat
import sys
import tempfile
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(GOETHE_LANG, "prototype"))

from goethe_lang import closure, monitor, syntax  # noqa: E402
from goethe_lang.errors import GoetheError, Twice, once  # noqa: E402
from goethe_lang.expr import Parser, Parser2  # noqa: E402

MARK = "  grammar: 2"
DECL_COMMENT = "-- 기능이 받는 사건의 선언. 옛 꼴은 선언 없이 받았고 새 꼴은 모두 선언한다(결정 190). 이전 도구가 더했다."
CLAUSE = re.compile(r"^(if broken|requires|given|expect|since)\b")
STMT = re.compile(r"^([A-Z]\d+)(\s+)")
TOK = re.compile(r"\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(\S))")    # expr.TOK 와 같다
FILL_SPAN = 10 ** 6         # 검증용 사본에서 초안이 없는 위 한계를 채우는 폭(step 의 배수)


SUB_NOTE = ("뺄셈이 있음. 옛 꼴은 뺄셈의 결과가 음수면 검사가 실패했고(잘 정의되지 않음), 새 꼴은 식의 중간값에 한계가 "
            "없어 값을 담는 자리의 타입 한계만 봄(결정 110). 음수가 되는 걸음이 있으면 판정이 바뀜")
MINUS_SEEN = []             # convert_core 가 옮긴 식의 뺄셈 수. 자리를 아는 쪽이 took_minus 로 읽고 비운다


def minus_count(tree):
    """옛 꼴의 식 트리에 든 뺄셈의 수."""
    if isinstance(tree, tuple):
        here = 1 if len(tree) > 1 and tree[0] == "bin" and tree[1] == "-" else 0
        return here + sum(minus_count(x) for x in tree[1:])
    if isinstance(tree, list):
        return sum(minus_count(x) for x in tree)
    return 0


def took_minus():
    n = sum(MINUS_SEEN)
    MINUS_SEEN.clear()
    return n


class HandOver(Exception):
    """이 자리는 기계적으로 옮기지 않는다. 글은 그대로 두고 사람에게 넘긴다."""


# ───────────────────────── 보고 ─────────────────────────

class Report:
    def __init__(self, base):
        self.base = base
        self.files, self.human, self.handed, self.added, self.verification, self.notes = [], [], [], [], [], []
        self.cautions = []      # 옮겼지만 새 꼴의 규칙으로 뜻(판정)이 바뀔 수 있는 곳
        self.write_error = None  # --out 에 쓰다 멈췄으면 {file, error, written, not_written}

    def rel(self, path):
        return os.path.relpath(path, self.base).replace(os.sep, "/")

    def file(self, path, kind, status, changed=0, why=None):
        self.files.append({"file": self.rel(path), "kind": kind, "status": status, "changed_lines": changed,
                           "why": why})

    def snapshot(self):
        return {k: len(getattr(self, k)) for k in ("files", "human", "handed", "added", "verification", "notes",
                                                   "cautions")}

    def restore(self, mark):
        for k, n in mark.items():
            del getattr(self, k)[n:]

    def hand(self, path, line, why, text=None):
        self.handed.append({"file": self.rel(path), "line": line, "why": why, "text": text})

    def value(self, path, line, what, place, draft, basis):
        self.human.append({"file": self.rel(path), "line": line, "what": what, "place": place,
                           "draft": draft, "basis": basis})

    def restatus(self, path, kind, status, why):
        for f in self.files:
            if f["file"] == self.rel(path) and f["kind"] == kind:
                f["status"], f["why"] = status, why
                if status != "migrated":
                    f["changed_lines"] = 0

    def caution(self, path, line, why):
        self.cautions.append({"file": self.rel(path), "line": line, "why": why})

    def add(self, path, line, text, basis):
        self.added.append({"file": self.rel(path), "line": line, "text": text, "basis": basis})

    def as_json(self):
        out = {"files": self.files, "human_values": self.human, "handed_over": self.handed,
               "added_declarations": self.added, "meaning_may_change": self.cautions,
               "verification": self.verification, "notes": self.notes}
        if self.write_error:
            out["write_error"] = self.write_error
        return out

    def problems(self):
        return (bool(self.human) or bool(self.handed) or bool(self.cautions)
                or any(f["status"] in ("unreadable", "handed-over")
                                                             for f in self.files)
                or any(not v["ok"] for v in self.verification))


STATUS_KO = {"migrated": "옮김", "unchanged": "그대로", "already-new": "이미 새 꼴", "unreadable": "옮기지 않음",
             "handed-over": "넘김"}
KIND_KO = {"vocabulary": "어휘", "feature": "기능", "world": "범위", "log": "로그", "other": "그 밖"}
WHAT_KO = {"upper": "위 한계", "lower": "아래 한계", "bound": "bound 줄", "initial": "처음 값"}


def print_report(rep, out_dir):
    w = sys.stdout.write
    w("이전 도구(goethe 2 1단계, C-37 바): 옛 꼴 → 1단계의 꼴(grammar: 2)\n")
    if rep.write_error:
        e = rep.write_error
        w(f"  --out {out_dir} 에 다 쓰지 못했습니다({e['file']}: {e['error']}). 쓴 파일: {', '.join(e['written']) or '없음'}. "
          f"쓰지 않은 파일: {', '.join(e['not_written'])}. 아래 표의 '옮김'은 옮긴 글이고 쓴 파일이 아닙니다\n\n")
    else:
        w(f"  {'옮긴 파일을 ' + out_dir + ' 에 썼습니다' if out_dir else '미리 보기: 파일을 쓰지 않았습니다(--out 을 주면 씀)'}\n\n")
    w("파일\n")
    for f in rep.files:
        extra = f"  바꾼 줄 {f['changed_lines']}" if f["status"] == "migrated" else ""
        why = f"  ({f['why']})" if f["why"] else ""
        w(f"  {STATUS_KO[f['status']]:<6} {f['file']}  [{KIND_KO[f['kind']]}]{extra}{why}\n")
    w("\n사람이 정할 새 값 (결정 128: 도구는 파일에 넣지 않습니다. 소유자가 확인한 값만 파일에 넣습니다)\n")
    if rep.human:
        w("  | 파일 | 줄 | 자리 | 무엇 | 초안 | 근거 |\n  | --- | --- | --- | --- | --- | --- |\n")
        for h in rep.human:
            w(f"  | {h['file']} | {h['line'] or ''} | {h['place']} | {WHAT_KO[h['what']]} | "
              f"{h['draft'] if h['draft'] is not None else '초안 없음'} | {h['basis']} |\n")
    else:
        w("  없음\n")
    w("\n사람에게 넘긴 곳 (원래 글을 그대로 두었습니다)\n")
    for h in rep.handed:
        w(f"  - {h['file']}:{h['line'] or ''}  {h['why']}\n")
    if not rep.handed:
        w("  없음\n")
    w("\n옮겼지만 뜻이 바뀔 수 있는 곳 (새 꼴의 규칙이 옛 꼴과 달라 판정이 바뀔 수 있음. 소유자가 옮기기 전과 뒤의 check 결과를 "
      "진술마다 대조합니다)\n")
    for c in rep.cautions:
        w(f"  - {c['file']}:{c['line'] or ''}  {c['why']}\n")
    if not rep.cautions:
        w("  없음\n")
    w("\n기계적으로 더한 받는 사건의 선언 (결정 190. 옛 꼴의 묶음대로 더했습니다. 소유자가 다시 승인할 때 확인합니다)\n")
    for a in rep.added:
        w(f"  - {a['file']}:{a['line']}  {a['text']}  ({a['basis']})\n")
    if not rep.added:
        w("  없음\n")
    w("\n새 꼴의 검사기로 읽어 본 결과 (사람이 정할 값만 초안이나 임시 값으로 채운 사본. 줄은 옮긴 파일의 줄. 로그는 옮기기 "
      "전과 뒤에 로그 감시를 돌려 견줌)\n")
    for v in rep.verification:
        w(f"  {'읽힘' if v['ok'] else '읽히지 않음'}  {v['file']}\n")
        for e in v["errors"]:
            w(f"    {e}\n")
        if v.get("note"):
            w(f"    ({v['note']})\n")
    if not rep.verification:
        w("  옮긴 기능 없음\n")
    for n in rep.notes:
        w(f"\n참고: {n}\n")
    n = {s: sum(1 for f in rep.files if f["status"] == s) for s in STATUS_KO}
    w(f"\n요약: 파일 {len(rep.files)}개 (" + ", ".join(f"{STATUS_KO[s]} {k}" for s, k in n.items() if k) +
      f"). 사람이 정할 값 {len(rep.human)}, 넘긴 곳 {len(rep.handed)}, 뜻이 바뀔 수 있는 곳 {len(rep.cautions)}, "
      f"더한 선언 {len(rep.added)}.\n")


# ───────────────────────── 원본의 줄 ─────────────────────────

class Src:
    """파일의 줄들. 줄마다 식이 읽는 부분(code, -- 앞)과 그 뒤(rest, 주석)를 가른다."""

    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8") as fh:
            self.text = fh.read()
        self.lines = self.text.split("\n")

    @staticmethod
    def split(raw):
        i = raw.find("--")
        code = raw if i < 0 else raw[:i]
        body = code.rstrip()
        return body, raw[len(body):]

    def code(self, i):
        return self.split(self.lines[i])[0]

    def rest(self, i):
        return self.split(self.lines[i])[1]


def changed_lines(a, b):
    sm = difflib.SequenceMatcher(None, a.split("\n"), b.split("\n"), autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")


# ───────────────────────── 식 ─────────────────────────

def token_spans(s):
    """expr.tokenize 와 같은 토큰들의 (시작, 끝). s 는 앞뒤 빈칸을 지운 글이다."""
    out, pos = [], 0
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m:
            break
        pos = m.end()
        out.append((m.start(m.lastindex), m.end(m.lastindex)))
    return out


class SpanParser(Parser):
    """옛 꼴의 식(expr.Parser)을 읽으며 노드마다 토큰의 자리를 적는다. 원본에서 괄호로 싼 노드도 적는다."""

    def __init__(self, text, enums, names):
        super().__init__(text, enums, names)
        self.spans = token_spans(text.strip())
        if len(self.spans) != len(self.t):
            raise HandOver("식의 토큰을 맞추지 못함")
        self.inner, self.outer, self.paren, self.varat, self.minus, self.keep = {}, {}, set(), {}, [], []

    def rec(self, fn):
        i0 = self.i
        node = fn()
        if isinstance(node, tuple):
            self.inner.setdefault(id(node), (i0, self.i))
            self.outer[id(node)] = (i0, self.i)
            self.keep.append(node)
        return node

    def bool(self):
        return self.rec(super().bool)

    def conj(self):
        return self.rec(super().conj)

    def neg(self):
        return self.rec(super().neg)

    def cmp(self):
        return self.rec(super().cmp)

    def arith(self):
        return self.rec(super().arith)

    def term(self):
        paren = self.peek() == ("sym", "(")
        node = self.rec(super().term)
        if paren:
            self.paren.add(id(node))
        return node

    def path(self):
        i0 = self.i
        node = self.rec(super().path)
        x = node
        while x[0] == "field":
            x = x[1]
        self.varat[id(x)] = i0
        self.keep.append(x)
        return node


TERMS = {"num", "call", "lookup", "var", "field"}
BARE = {"bin", "sum", "count"}
LOOSE = {"and", "implies", "iff", "forall", "forsome"}


def needs_paren(tag, ctx):
    """새 꼴에서 그 자리(ctx)에 괄호 없이 둘 수 없는 노드인가(expr.Parser2 의 prop, pitem, unit, operand, term)."""
    if ctx in ("prop", "arg", "chain", "andchain"):
        return False
    if ctx == "pitem":
        return tag in ("and", "implies", "iff")
    if ctx == "unit":
        return tag in LOOSE
    if ctx == "atom":
        return tag not in ("call", "not")
    if ctx == "operand":
        return tag in BARE or tag in LOOSE or tag in ("not", "cmp", "between", "oneof")
    return tag not in TERMS     # term


CONDS = ("prop", "pitem", "unit", "atom", "andchain")      # 조건이 오는 자리. 나머지(인자, 비교의 항, 산술의 항)는 값의 자리다


def yesno_defines(vocab):
    """결과 타입이 yes or no(그 이름을 붙인 타입 포함)인 정의의 이름들."""
    return {nm for nm, d in vocab.defines.items()
            if " ".join((d["result"] or "").split()) == "yes or no" or d["result"] in vocab.bool_types}


def plan(sp, tree, params, rename, lead, yesno=(), root="prop"):
    """옛 꼴의 식 트리 → 글에 넣을 것들 [(자리, 차례, 끝, 글)]. 차례: -1 ' equals yes', 0 ')', 1 빈칸, 2 인자의 이름, 3 '(',
    4 바꿈. yesno 는 결과 타입이 yes or no 인 정의의 이름들이고, 조건의 자리에 그대로 온 그 부름에 equals 를 붙인다(결정 260)."""
    edits = []

    def bare(n):
        return n[0] == "call" and n[1] in yesno

    def start(n):
        return sp.spans[sp.outer[id(n)][0]][0] + lead

    def end(n):
        return sp.spans[sp.outer[id(n)][1] - 1][1] + lead

    def go(n, ctx):
        tag = shape = n[0]
        if tag == "not" and bare(n[1]) and id(n[1]) not in sp.paren and id(n) not in sp.paren:
            edits.append((start(n), 4, start(n[1]), ""))        # not f(…) → f(…) equals no
            edits.append((end(n), -1, None, " equals no"))
            if needs_paren("cmp", ctx):
                edits.append((start(n), 3, None, "("))
                edits.append((end(n), 0, None, ")"))
            return go(n[1], "arg")
        if ctx in CONDS and bare(n):                            # f(…) → f(…) equals yes. 원본의 괄호가 있으면 그 안에 붙인다
            edits.append((sp.spans[sp.inner[id(n)][1] - 1][1] + lead, -1, None, " equals yes"))
            shape = "cmp"
        if id(n) not in sp.paren and needs_paren(shape, ctx):
            edits.append((start(n), 3, None, "("))
            edits.append((end(n), 0, None, ")"))
        if tag in ("forall", "forsome"):
            if n[1] in rename or n[1] in rename.values():
                raise HandOver(f"이름 {n[1]} 를 바꾸는 식 안에서 같은 이름을 다시 묶음")
            coll(n[2])
            go(n[3], "prop")
        elif tag == "implies":
            go(n[1], "pitem")
            go(n[2], "pitem")
        elif tag == "iff":
            go(n[1], "unit")
            go(n[2], "pitem")
        elif tag == "and":
            go(n[1], "andchain" if n[1][0] == "and" and id(n[1]) not in sp.paren else "atom")
            go(n[2], "atom")
        elif tag == "not":
            go(n[1], "atom")
        elif tag == "cmp":
            go(n[2], "operand")
            go(n[3], "operand")
        elif tag == "between":
            go(n[1], "operand")
            go(n[2], "term")
            go(n[3], "term")
        elif tag == "oneof":
            go(n[1], "operand")
        elif tag == "bin":
            go(n[2], "chain" if n[2][0] == "bin" and id(n[2]) not in sp.paren else "term")
            go(n[3], "term")
        elif tag == "count":
            go(n[2], "term")
        elif tag == "sum":
            if n[2] in rename or n[2] in rename.values():
                raise HandOver(f"이름 {n[2]} 를 바꾸는 식 안에서 같은 이름을 다시 묶음")
            go(n[1], "term")
            coll(n[3])
            if n[4] is not None:
                go(n[4], "prop")
        elif tag == "call":
            nm, args = n[1], n[2]
            if nm not in params:
                raise HandOver(f"부르는 정의 {nm} 가 어휘에 없음")
            if len(params[nm]) != len(args):
                raise HandOver(f"정의 {nm} 의 인자 수가 매개변수 수와 다름")
            for p, a in zip(params[nm], args):
                edits.append((start(a), 2, None, p + ": "))
                go(a, "arg")
        elif tag == "lookup":
            go(n[2], "term")
        elif tag == "field":
            go(n[1], "term")
        elif tag == "var" and n[1] in rename:
            i = sp.varat[id(n)]
            edits.append((sp.spans[i][0] + lead, 4, sp.spans[i][1] + lead, rename[n[1]]))

    def coll(c):
        if c[0] == "listof":
            coll(c[2])
        elif c[0] == "pathcoll":
            go(c[1], "term")
    go(tree, root)
    text = sp.text.strip()
    for k, (k_kind, v) in enumerate(sp.t):     # 뺄셈은 양쪽을 띄운다(결정 149). 옛 꼴의 '-' 는 뺄셈뿐이다
        if (k_kind, v) == ("sym", "-"):
            s, e = sp.spans[k]
            if s > 0 and not text[s - 1].isspace():
                edits.append((s + lead, 1, None, " "))
            if e < len(text) and not text[e].isspace():
                edits.append((e + lead, 1, None, " "))
    return edits


def apply_edits(text, edits):
    out, pos = [], 0
    for off, rank, endpos, t in sorted(edits, key=lambda x: (x[0], x[1])):
        out.append(text[pos:off])
        pos = max(pos, off)
        out.append(t)
        if rank == 4:
            pos = endpos
    out.append(text[pos:])
    return "".join(out)


def rename_tree(x, rename):
    if isinstance(x, list):
        return [rename_tree(y, rename) for y in x]
    if not isinstance(x, tuple):
        return x
    if x and x[0] == "var" and x[1] in rename:
        return ("var", rename[x[1]])
    return tuple(rename_tree(y, rename) for y in x)


def norm_new(x, params, yesno=()):
    """새 꼴의 트리를 옛 꼴의 트리와 견줄 꼴로: 호출 ("call", 이름, 인자, 이름들) → ("call", 이름, 인자). 예·아니오를 내는
    부름의 equals yes 는 그 부름으로, equals no 는 그 부름의 not 으로 읽는다(결정 260)."""
    if isinstance(x, list):
        return [norm_new(y, params, yesno) for y in x]
    if not isinstance(x, tuple):
        return x
    if x and x[0] == "cmp" and x[2][0] == "call" and x[2][1] in yesno and x[3] in (("var", "yes"), ("var", "no")):
        call = norm_new(x[2], params, yesno)
        return call if x[3][1] == "yes" else ("not", call)
    if x and x[0] == "call" and len(x) == 4:
        if list(x[3]) != list(params.get(x[1], [])):
            raise HandOver(f"정의 {x[1]} 의 인자 이름이 매개변수의 차례와 다름")
        return ("call", x[1], norm_new(x[2], params, yesno))
    return tuple(norm_new(y, params, yesno) for y in x)


def new_names(vocab, params):
    names = copy.copy(vocab.names)
    names.bare = {nm for nm, ps in params.items() if not ps}
    return names


def parse_new(text, vocab, params, mode, bound=()):
    names = new_names(vocab, params)
    try:
        p = Parser2(text, vocab.enums, names)
        p.bound = frozenset(bound)
        e = p.cond() if mode == "cond" else p.expr() if mode == "expr" else p.prop()
        p.done()
    except GoetheError as err:
        raise HandOver(f"옮긴 식을 새 꼴로 읽지 못함: {err}") from None
    try:
        syntax.check_where(e, None, "식")
    except GoetheError as err:
        raise HandOver(f"새 꼴에서 sum of … where 의 조건에 쓸 수 없는 꼴(결정 120): {err}") from None
    return syntax.bare_calls(e, names, bound)


def convert_core(text, vocab, params, mode="cond", rename=None, bound=(), since=None):
    """옛 꼴의 식 글 → (옮길 것들, 옛 트리). since 를 주면 본문의 꼬리로 붙인다. 옮긴 글은 새 꼴로 다시 읽어 옛 트리와
    같은지(호출의 인자 이름과 바꾼 이름을 빼면) 본다. 다르면 HandOver."""
    rename = rename or {}
    lead = len(text) - len(text.lstrip())
    try:
        sp = SpanParser(text, vocab.enums, vocab.names)
        tree = sp.bool() if mode != "expr" else sp.arith()
        sp.done()
    except GoetheError as err:
        raise HandOver(f"옛 꼴의 식으로 읽지 못함: {err}") from None
    yesno = yesno_defines(vocab)
    edits = plan(sp, tree, params, rename, lead, yesno, "arg" if mode == "expr" else "prop")
    if since is not None:
        if tree[0] not in ("bin", "num", "var", "field", "call", "lookup", "sum", "count"):
            raise HandOver("since 가 붙은 정의의 본문이 수가 아니라 근거의 자리를 정하지 못함")
        end = len(text.rstrip())
        if tree[0] in BARE and id(tree) not in sp.paren:
            edits += [(lead, 3, None, "("), (end, 0, None, ")")]
        edits.append((end, 0, None, f" since {since}"))
    new = apply_edits(text, edits)
    got = parse_new(new, vocab, params, mode, bound)
    if since is not None:
        if got[0] != "since" or ", ".join(got[2]) != ", ".join(x.strip() for x in since.split(",")):
            raise HandOver("since 를 본문의 꼬리로 옮기지 못함")
        got = got[1]
    if norm_new(got, params, yesno) != rename_tree(tree, rename):
        raise HandOver("옮긴 식이 옛 식과 같은 뜻으로 읽히지 않음")
    MINUS_SEEN.append(minus_count(tree))
    return edits, tree


def convert_expr(text, vocab, params, mode="cond", rename=None, bound=(), since=None):
    """옛 꼴의 식 글 하나 → 새 꼴의 식 글."""
    edits, _ = convert_core(text, vocab, params, mode, rename, bound, since)
    return apply_edits(text, edits)


def convert_segments(lines, segs, vocab, params, mode="cond", rename=None, bound=(), since=None, skip=0):
    """여러 줄에 걸친 식. segs 는 [(줄, 시작, 끝)] 이고 글은 그 조각들을 빈칸 하나로 이은 것이다(syntax.parse_stmts 와 같음).
    skip 은 이은 글에서 식이 시작하는 자리다(within 의 머리 따위). lines 의 줄을 바꿔 쓴다."""
    joined, offs = "", []
    for k, (i, s, e) in enumerate(segs):
        if k:
            joined += " "
        offs.append(len(joined))
        joined += lines[i][s:e]
    edits, _ = convert_core(joined[skip:], vocab, params, mode, rename, bound, since)
    per = {}
    for off, rank, endpos, t in edits:
        o = off + skip
        k = max(j for j in range(len(segs)) if offs[j] <= o)
        i, s, e = segs[k]
        loc = s + (o - offs[k])
        if loc > e:
            raise HandOver("여러 줄의 식에서 넣을 자리를 정하지 못함")
        per.setdefault(i, []).append((loc, rank, None if endpos is None else s + (endpos + skip - offs[k]), t))
    for i, es in per.items():
        lines[i] = apply_edits(lines[i], es)


# ───────────────────────── 옛 꼴을 읽기 ─────────────────────────

def read_text(path):
    """UTF-8 로 읽은 글. 읽을 수 없으면 None(그 파일은 옮기지 않음)."""
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (UnicodeDecodeError, OSError):
        return None


def first_words(path):
    with open(path, "rb") as fh:
        return fh.readline().decode("utf-8", "replace").split()


def error_text(err):
    d = err.diagnostics[0]
    line = d.at.get("line") if d.at else None
    return (f"{line}행: " if line else "") + d.message


class Feat:
    """옛 꼴로 읽은 기능 하나와 그 어휘(이 기능에 묶은 사본)."""

    def __init__(self, path, vocab_path):
        self.path, self.vocab_path = path, vocab_path
        self.v = syntax.parse_vocab(vocab_path)
        self.f = syntax.parse_feature(path, self.v.enums, names=self.v.names)
        syntax.bind_subject(self.v, self.f)
        self.subject, self.svar = self.v.subject, self.v.subject_var
        subj = self.v.entities[self.subject]
        self.lst = subj.list_field()
        self.item = subj.spec(self.lst)[1] if self.lst else None
        self.emits = []         # (행, 사건, per)
        for r in self.f.rows:
            if r["kind"] == "transition":
                for name, per in r["emits"]:
                    self.emits.append((r, name, per))
        self.broken = set()     # if broken 이 내는 사건
        for s in self.f.assumptions + self.f.timers:
            for m in re.finditer(r"\bemit\s+(\w+)", s.get("broken") or ""):
                self.broken.add(m.group(1))
        self.received = set(self.f.received) | {e for r in self.f.rows for e in r["on"]}

    def uses(self, event):
        return (any(n == event for _, n, _ in self.emits) or event in self.broken or event in self.received)

    def per_line(self, event):
        return any(n == event and per for _, n, per in self.emits)


def received_line(path, evn):
    """기능 파일에서 사건을 받는다고 적은 줄: observes 의 received 줄, 없으면 그 사건을 on 칸에 적은 첫 행."""
    lines = (read_text(path) or "").split("\n")
    codes = [Src.split(line)[0] for line in lines]          # 줄 끝의 -- 주석은 뺀다
    for no, line in enumerate(codes, 1):
        m = re.match(r"\s*received\s*:(.*)$", line)
        if m and evn in [x.strip() for x in m.group(1).split(",")]:
            return no
    for no, line in enumerate(codes, 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if len(cells) > 2 and evn in [x.strip() for x in cells[2].split(",")]:
            return no
    return None


# ───────────────────────── 어휘 ─────────────────────────

def vocab_blocks(src):
    """syntax.parse_vocab 와 같은 블록: 들여 쓰지 않은 줄이 머리이고 들여 쓴 줄이 그 아래다. 주석만 있는 줄은 뺀다."""
    blocks, cur = [], None
    for i in range(len(src.lines)):
        code = src.code(i)
        if not code.strip():
            continue
        if not code[0].isspace():
            cur = [i]
            blocks.append(cur)
        elif cur is not None:
            cur.append(i)
    return blocks


class VocabPlan:
    """어휘 하나를 옮기는 계획: 사건 인자의 새 이름, 행으로 옮길 효과, (changes) 필드, 더할 선언."""

    def __init__(self, v, feats, rep, path):
        self.v, self.feats, self.rep, self.path = v, feats, rep, path
        self.rename = {}        # 사건 → {옛 인자: 새 인자}
        self.params = {}        # 사건 → 새 인자 목록
        self.kept = set()       # 블록째 그대로 두는 사건
        self.kept_notes = {}    # 사건 → (줄, 넘긴 까닭). 어휘를 옮길 때(migrate_event) 보고에 적는다
        self.failed = {}        # 사건 → [그 사건을 내보내는데 넘긴 행]. 기능을 옮길 때 채운다
        self.moved = {}         # 사건 → {"field", "op", "amount", "line"}
        self.changes = set()
        self.declare = []       # (사건, 대상의 소문자 이름, 근거)
        self.add_param = {}     # 인자 없는 받는 사건 → 대상의 소문자 이름
        self.lines = {nm: d["line"] for nm, d in v.events.items()}
        for evn, d in v.events.items():
            self.event(evn, d)
        self.receive_decls()

    def users(self, evn):
        return [f for f in self.feats if f.uses(evn)]

    def keep(self, evn, why, line=None):
        """사건의 블록을 원래 글 그대로 두고 넘긴다. 그 사건을 내보내는 행과 로그의 줄도 따라 넘어간다."""
        self.kept.add(evn)
        self.kept_notes.setdefault(evn, (line or self.lines[evn], f"사건 {evn}: {why}"))
        self.params[evn] = list(self.v.events[evn]["params"])
        self.rename.pop(evn, None)
        self.moved.pop(evn, None)

    def event(self, evn, d):
        params, users = list(d["params"]), self.users(evn)
        if d["effect"]:
            # 효과가 바꾸는 필드: 그 사건을 내보내는 기능마다 옛 꼴의 묶음(syntax.bind_subject)이 정한 엔티티. 내보내는
            # 기능이 없으면 이 어휘를 쓰는 기능 모두의 것(옛 꼴의 dynamic 과 같음). 효과를 그대로 두는 사건도 센다
            senders = [f for f in users if any(n == evn for _, n, _ in f.emits) or evn in f.broken] or self.feats
            self.changes.update((f.v.events[evn]["effect"]["kind"], d["effect"]["field"]) for f in senders)
        subjects = sorted({f.subject for f in users})
        lookups = self.v.names.lookups
        new = list(params)
        if params:
            if len(subjects) == 1:
                new[0] = subjects[0].lower()
            elif lookups.get(params[0]) is None:
                why = (f"첫 인자 {params[0]} 의 엔티티를 정하지 못함(이 사건을 쓰는 기능의 대상이 "
                       + (", ".join(subjects) if subjects else "없음") + ")")
                return self.keep(evn, why)
        if len(params) > 1:
            items = sorted({f.item for f in users if f.per_line(evn) and f.item})
            if len(items) == 1:
                new[1] = items[0].lower()
            elif lookups.get(params[1]) is None:
                return self.keep(evn, f"둘째 인자 {params[1]} 의 엔티티를 정하지 못함")
        for p in params[2:]:
            if lookups.get(p) is None:
                return self.keep(evn, f"인자 {p} 는 엔티티의 이름이 아니고 옛 꼴의 묶음에도 없음")
        if len(set(new)) != len(new):
            return self.keep(evn, "새 인자의 이름이 겹침(" + ", ".join(new) + ")")
        if not params and evn in {e for f in users for e in f.received} and len(subjects) == 1:
            new = [subjects[0].lower()]
            self.add_param[evn] = new[0]
        self.params[evn] = new
        ren = {a: b for a, b in zip(params, new) if a != b}
        eff = d["effect"]
        if eff and "line" not in params and re.search(r"(?<![\w.])line\b", str(eff["text"])):
            # 옛 꼴은 per line 사건의 효과에서 목록의 항목을 line 으로도 불렀다(core.expand_emit)
            per = [f for f in users if f.per_line(evn)]
            if len(new) > 1 and per and len({f.item for f in per}) == 1:
                ren["line"] = new[1]
            else:
                return self.keep(evn, "효과가 per line 의 항목 이름 line 을 쓰는데 새 꼴의 인자로 정하지 못함")
        if not eff:
            self.rename[evn] = ren
            return
        if any(evn in f.received for f in users):
            return self.keep(evn, "받는 사건의 효과(옛 꼴에서는 쓰이지 않았고 새 꼴에서는 오류, 결정 135)")
        target = eff["target"]
        own = target[0] == "var" and (target[1] == (params[0] if params else None)
                                      or target[1] in {f.svar for f in users})
        if own:
            rows = [f for f in users if any(n == evn for _, n, _ in f.emits)]
            if not rows:
                return self.keep(evn, "대상 자신의 필드를 바꾸는 효과인데 표의 행이 이 사건을 내보내지 않음" +
                                 ("(if broken 이 내보내는 사건의 효과는 옛 꼴에서도 쓰이지 않았음)"
                                  if any(evn in f.broken for f in users) else ""))
            self.moved[evn] = {"field": eff["field"], "op": "increases" if eff["sign"] > 0 else "decreases",
                               "text": eff["text"], "params": params, "line": getattr(eff["text"], "no", None)}
        self.rename[evn] = ren

    def receive_decls(self):
        declared = set(self.v.events)
        want = {}
        for f in self.feats:
            for evn in sorted(f.received):
                if evn not in declared:
                    want.setdefault(evn, []).append(f)
        for evn in sorted(want, key=lambda e: min(self.order(f, e) for f in want[e])):
            fs = want[evn]
            users = self.users(evn)         # 받는 기능과 함께 내보내는 기능(if broken 포함)의 대상도 본다
            subjects = sorted({f.subject for f in users})
            names = ", ".join(sorted({f.f.name for f in fs}))
            if len(subjects) != 1:
                at = min(fs, key=lambda f: f.f.name)
                self.rep.hand(at.path, received_line(at.path, evn),
                              f"받는 사건 {evn} 의 선언을 어휘 {os.path.basename(self.path)} 에 더하지 않음: 이 사건을 쓰는 "
                              f"기능({', '.join(sorted({f.f.name for f in users}))})의 대상이 {', '.join(subjects)} 로 갈림")
                continue
            self.declare.append((evn, subjects[0].lower(), f"{names} 가 받음. 대상 {subjects[0]}"))

    @staticmethod
    def order(f, evn):
        """받는 사건을 더하는 차례: 기능 파일의 received 줄의 차례(없으면 표의 차례)."""
        if evn in f.f.received:
            return f.f.received.index(evn)
        return len(f.f.received) + 1


def type_limits(rest):
    """수 타입 줄의 꼬리(단위와 한계) → (단위, 한계 항목들, 아래 한계가 있음, 위 한계가 있음, one of 가 있음). one of 의 값은
    검사기(syntax.parse_num_type)처럼 쉼표로 이어지므로 한 항목('one of 1, 2, 3')으로 묶는다."""
    unit, _, tail = rest.strip().partition(",")
    items = []
    for x in ([x.strip() for x in tail.split(",")] if tail.strip() else []):
        if items and items[-1].startswith("one of") and re.match(r"^-?\d+$", x):
            items[-1] += ", " + x
        else:
            items.append(x)
    lower = any(x.startswith(("at least", "between")) for x in items)
    upper = any(x.startswith(("at most", "between")) for x in items)
    oneof = any(x.startswith("one of") for x in items)
    return unit.strip(), items, lower, upper, oneof


def lower_limit(items):
    """적은 한계로 정해지는 아래 한계(one of 이면 그 가장 작은 값). 정해지지 않거나 정수가 아니면 None."""
    for x in items:
        mo = re.match(r"^one of\s+(.*)$", x)
        if mo:
            vals = [v.strip() for v in mo.group(1).split(",")]
            return min(int(v) for v in vals) if all(re.match(r"^-?\d+$", v) for v in vals) else None
    for x in items:
        m = (re.match(r"^at least\s+(-?\d+)$", x)
             or re.match(r"^between\s+(-?\d+)\s+and\s+-?\d+\s+inclusive$", x))
        if m:
            return int(m.group(1))
    return None


def migrate_vocab(src, vp, worlds, rep):
    """어휘의 글을 옮긴다. 돌려주는 것: (새 글, 검증용 글, 수 필드의 타입 낱말)."""
    v, lines = vp.v, list(src.lines)
    verify = {}             # 줄 → 검증용 사본의 그 줄(사람이 정할 값을 채움)
    drop = set()            # 지울 줄
    field_words, declared, type_lo = {}, set(), {}
    blocks = vocab_blocks(src)
    for b in blocks:        # 먼저 필드의 타입 낱말(초안의 근거)과 선언한 수 타입, 그 아래 한계를 모은다
        head = src.code(b[0]).strip()
        m = re.match(r"type\s+(\w+)\s+is\s+(integer|decimal)\b(.*)$", head)
        if m:
            declared.add(m.group(1))
            _, items, _, _, oneof = type_limits(m.group(3))
            plain = not oneof and not any(re.match(r"^step\s+\d+$", x) and int(x.split()[1]) != 1 for x in items)
            if plain and not re.search(r"\d\.\d", m.group(3)):
                # 정의의 뺄셈을 옛 꼴의 검사(음수인지)와 같다고 볼 수 있는 결과 타입: one of 도, 1 이 아닌 step 도, 소수도 없음
                type_lo[m.group(1)] = lower_limit(items)
        if head.split()[:1] == ["entity"] and len(head.split()) >= 2:
            for i in b[1:]:
                nm, _, ty = src.code(i).strip().partition(":")
                words = ty.split(",")[0].split()
                if words:
                    field_words[(head.split()[1], nm.strip())] = words[0]
    for b in blocks:
        h = b[0]
        head = src.code(h).strip()
        word = head.split()[0]
        if word == "vocabulary":
            body, rest = Src.split(lines[h])
            lines[h] = body + MARK + rest
        elif word == "type":
            migrate_type(src, lines, h, head, verify, field_words, worlds, rep)
        elif word == "entity":
            ename = head.split()[1]
            for i in b[1:]:
                migrate_field(src, lines, i, ename, declared, vp, rep)
        elif word == "define":
            migrate_define(src, lines, b, v, vp, drop, rep, type_lo)
        elif word == "event":
            migrate_event(src, lines, b, v, vp, drop, rep)
        else:
            rep.hand(src.path, h + 1, f"옛 꼴이 버리던 머리줄 '{head}'(새 꼴은 오류)")
    keep = [i for i in range(len(lines)) if i not in drop]
    out = [lines[i] for i in keep]
    ver = [verify.get(i, lines[i]) for i in keep]
    if vp.declare:
        for seq in (out, ver):
            while seq and seq[-1] == "":
                seq.pop()
        base = len(out)
        tail = ["", DECL_COMMENT] + [f"event {evn}({s})" for evn, s, _ in vp.declare] + [""]
        out += tail
        ver += tail
        for k, (evn, s, basis) in enumerate(vp.declare):
            rep.add(src.path, base + 3 + k, f"event {evn}({s})", basis)
    return "\n".join(out), "\n".join(ver), field_words


def world_values(worlds, field_words, tname):
    """범위들에 적힌, 타입 tname 인 수 필드의 값들 [(값, 근거)]. 목록의 항목(A x 2)의 수도 센다. 적지 않아 0 인 효과
    필드는 세지 않는다(위 한계의 초안이 0 이 되지 않게. 아래 한계의 초안은 늘 0 이하다)."""
    out = []
    for wpath, w, vb in worlds:
        wn = os.path.basename(wpath)
        for ename, recs in w.ents.items():
            ent = vb.entities[ename]
            lst = ent.list_field()
            elem = vb.entities[ent.spec(lst)[1]] if lst else None
            for iid, rec in recs.items():
                for f, val in rec["fields"].items():
                    if field_words.get((ename, f)) == tname and isinstance(val, int):
                        out.append((val, f"{wn} 의 {ename} {iid}.{f}"))
                for item in rec["items"] if elem is not None else []:
                    for (f, sp), val in zip(elem.fields, item):
                        if sp[0] == "num" and field_words.get((elem.name, f)) == tname:
                            out.append((val, f"{wn} 의 {ename} {iid} 의 {elem.name}.{f}"))
    return out


def migrate_type(src, lines, h, head, verify, field_words, worlds, rep):
    m = re.match(r"type\s+(\w+)\s+is\s+(integer|decimal)\b(.*)$", head)
    if m is None:
        sm = re.match(r"type\s+(\w+)\s+is\s+(one of\b|yes or no\b)", " ".join(head.split()))
        if sm:
            rep.hand(src.path, h + 1, f"type {sm.group(1)}: 옛 꼴은 이 줄을 버리고 그 타입의 필드를 이름으로 읽었으나 "
                                      f"새 꼴은 {sm.group(2).strip()} 타입으로 읽는다(뜻이 바뀜)")
        else:
            rep.hand(src.path, h + 1, f"옛 꼴이 버리던 type 줄 '{head}'")
        return
    name, base, rest = m.group(1), m.group(2), m.group(3)
    if re.search(r"\d\.\d", rest):
        return rep.hand(src.path, h + 1, f"type {name}: 소수가 있는 {base} 는 가장 작은 단위의 integer 로 사람이 옮긴다"
                                         f"(결정 145, 146)")
    unit, items, lower, upper, oneof = type_limits(rest)
    body, tail = Src.split(lines[h])
    new = re.sub(r"\bis(\s+)decimal\b", r"is\1integer", body, count=1)
    vals = world_values(worlds, field_words, name)
    fill, values = [], []
    step = next((int(x.split()[1]) for x in items if re.match(r"^step\s+\d+$", x)), 1)
    grid = "" if step == 1 else f". step {step} 의 눈금(0 에서 셈, 결정 155)에 맞춤"
    if not oneof and not lower:
        least = min([x for x, _ in vals] + [0])
        lo = (least // step) * step
        values.append(("lower", str(lo), ("범위에 나온 값이 모두 0 이상" if least == 0 else f"범위에 나온 가장 작은 값({least})")
                       + (grid if lo != least else "")))
        fill.append(f"at least {lo}")
    if not oneof and not upper:
        if vals:
            most, basis = max(vals)
            hi = -(-most // step) * step
            values.append(("upper", str(hi), f"범위에 나온 가장 큰 값({basis})" + (grid if hi != most else "")))
        else:
            hi = 0
            values.append(("upper", None, "이 타입의 값이 범위에 없음"))
        fill.append(f"at most {((max(hi, 0) + step * FILL_SPAN) // step) * step}")
    vline = new + "".join(", " + x for x in fill)
    try:
        nt = syntax.parse_num_type(name, re.split(r"\bis\s+integer\b", vline, maxsplit=1)[1],
                                   syntax.numbered(vline.strip(), h + 1))
    except (GoetheError, IndexError) as err:
        return rep.hand(src.path, h + 1, f"type {name}: 새 꼴의 한계로 읽히지 않음({err})")
    for what, draft, basis in values:
        rep.value(src.path, h + 1, what, f"type {name}", draft, basis)
    newly = [x for x in items if x.startswith(("at most", "between", "one of"))
             or (re.match(r"^at least\s+-?\d+$", x) and int(x.split()[2]) != 0)
             or (re.match(r"^step\s+\d+$", x) and int(x.split()[1]) != 1)]
    if newly:
        if nt.values:
            negs = [x for x in nt.values if x < 0]
            what = f"음수 값 {', '.join(map(str, negs))}" if negs else ""
        elif nt.lo < 0:
            what = (f"{nt.lo} 이상 {min(nt.hi, -1)} 이하의 값" if nt.step == 1 else
                    f"{nt.lo} 이상 {min(nt.hi, -1)} 이하의 step {nt.step} 눈금 위의 값")
        else:
            what = ""
        neg = f". 옛 꼴이 음수라서 막던 {what}을 새 꼴은 받음" if what else ""
        rep.caution(src.path, h + 1, f"type {name}: 옛 꼴은 타입 줄의 한계를 읽지 않았고(이름만 읽음, 결정 140. 수 필드는 "
                                     f"음수가 되는지만 봄) 새 꼴은 담는 값마다 {'; '.join(newly)} 을(를) 봄. 탐색이 닿는 "
                                     f"값이 그 밖이면 판정이 바뀜{neg}")
    lines[h] = new + tail
    verify[h] = vline + tail


def migrate_field(src, lines, i, ename, declared, vp, rep):
    body, tail = Src.split(lines[i])
    nm, colon, ty = body.strip().partition(":")
    nm, ty = nm.strip(), ty.strip()
    if "," in ty and not ty.startswith("one of"):
        return rep.hand(src.path, i + 1, f"{ename}.{nm}: 필드 타입 뒤의 제약 '{ty.split(',', 1)[1].strip()}' 는 새 꼴에 "
                                         f"없음(지우거나 다른 문장으로 옮기는 것은 사람이 정함)")
    if not syntax.field_line_ok(nm, ty, body.strip()):
        return rep.hand(src.path, i + 1, f"{ename}.{nm}: 새 꼴의 필드 줄로 읽히지 않음")
    if ty.split()[:1] and ty.split()[0] in syntax.UNBOUNDED and ty.split()[0] not in declared:
        return rep.hand(src.path, i + 1, f"{ename}.{nm}: 선언 없는 수 타입 {ty.split()[0]} 는 새 꼴에서 쓸 수 없음"
                                         f"(한계를 단 타입을 사람이 선언함, 결정 109, 146)")
    if (ename, nm) in vp.changes:
        lines[i] = body + " (changes)" + tail


def body_segments(src, lines, idxs, start_at=None):
    """정의의 본문 조각들 [(줄, 시작, 끝)]: is 줄은 is 뒤부터, 이어지는 줄은 들여쓰기 뒤부터."""
    segs = []
    for k, i in enumerate(idxs):
        code = Src.split(lines[i])[0]
        s = len(code) - len(code.lstrip())
        if k == 0:
            m = re.match(r"\s*is\s+", code)
            s = m.end()
        segs.append((i, s, len(code)))
    return segs


def migrate_define(src, lines, b, v, vp, drop, rep, type_lo=None):
    type_lo = type_lo or {}
    head = src.code(b[0]).strip()
    m = re.match(r"define\s+(\w+)\(([\w, ]*)\)\s*(?::\s*(.*\S))?", head)
    name = m.group(1)
    if not m.group(3):
        return rep.hand(src.path, b[0] + 1, f"정의 {name}: 결과 타입이 없음(새 꼴은 늘 적음)")
    d = v.defines[name]
    bad = [p for p in d["params"] if v.names.lookups.get(p) is None]
    if bad:
        return rep.hand(src.path, b[0] + 1, f"정의 {name}: 매개변수 {', '.join(bad)} 는 엔티티의 이름이 아님"
                                            f"(타입을 적는 것은 사람이 정함, 결정 103)")
    body, since_line, before = [], None, []
    in_body = False
    for i in b[1:]:
        code = src.code(i).strip()
        if code.startswith("since"):
            since_line, in_body = i, False
        elif code.startswith("is "):
            body.append(i)
            in_body = True
        elif in_body:
            body.append(i)
        else:
            before.append(i)
    if before or not body:
        return rep.hand(src.path, b[0] + 1, f"정의 {name}: is 앞에 다른 줄이 있음(옛 꼴은 버렸고 새 꼴은 오류)")
    try:
        syntax.define_reads(name, d["expr"], set(d["params"]), v, d["head"], set(v.defines))
    except GoetheError as err:
        msg = err.diagnostics[0].message
        return rep.hand(src.path, b[0] + 1, msg if msg.startswith(f"정의 {name}") else f"정의 {name}: {msg}")
    since = d["since"]
    work = list(lines)
    params = {nm: dd["params"] for nm, dd in v.defines.items()}
    took_minus()
    try:
        convert_segments(work, body_segments(src, work, body), v, params, mode="prop", bound=d["params"],
                         since=since)
    except HandOver as h:
        return rep.hand(src.path, body[0] + 1, f"정의 {name}: {h}")
    n = took_minus()
    root = isinstance(d["expr"], tuple) and d["expr"][:2] == ("bin", "-")
    if n and not (n == 1 and root and type_lo.get(d.get("result")) == 0):
        # 본문 전체가 뺄셈 하나이고 결과 타입의 아래 한계가 0 이면(one of, 1 이 아닌 step, 소수가 없는 타입), 결과를 담는
        # 자리의 아래 한계가 옛 꼴의 검사(음수인지)와 같다. 0 보다 크면 옛 꼴이 받던 0 이상의 작은 값을 새 꼴이 받지 않고,
        # 0 보다 작으면 그 반대다. one of 와 step 은 담는 값의 소속도 본다
        rep.caution(src.path, body[0] + 1, f"정의 {name}: {SUB_NOTE}")
    for i in body:
        lines[i] = work[i]
    if since_line is not None:
        comment = src.rest(since_line).strip()
        if comment:
            gap = src.rest(since_line)[:len(src.rest(since_line)) - len(src.rest(since_line).lstrip())]
            last = body[-1]
            lbody, ltail = Src.split(lines[last])
            if ltail.strip():
                lines[since_line] = " " * (len(src.lines[since_line]) - len(src.lines[since_line].lstrip())) + comment
                return
            lines[last] = lbody + gap + comment
        drop.add(since_line)


def migrate_event(src, lines, b, v, vp, drop, rep):
    head = src.code(b[0]).strip()
    m = re.match(r"event\s+(\w+)", head)
    evn = m.group(1)
    if evn in vp.kept:
        line, why = vp.kept_notes.get(evn, (b[0] + 1, f"사건 {evn}: 넘김"))
        return rep.hand(src.path, line, why)
    body, tail = Src.split(lines[b[0]])
    indent = body[:len(body) - len(body.lstrip())]
    lines[b[0]] = f"{indent}event {evn}({', '.join(vp.params[evn])})" + tail
    if evn in vp.add_param:
        rep.add(src.path, b[0] + 1, f"event {evn}({vp.add_param[evn]})",
                "인자 없이 선언된 받는 사건에 대상을 더함(받는 사건의 인자는 대상 하나, 결정 190)")
    for i in b[1:]:
        code = src.code(i).strip()
        if not code.startswith("effect:"):
            continue
        if evn in vp.moved:
            drop.add(i)
            continue
        ren = vp.rename.get(evn, {})
        raw, rest = Src.split(lines[i])
        k = raw.index("effect:") + len("effect:")
        em = re.match(r"^(\s*)(.*\S)\s+(\w+)\s+(increases|decreases)\s+by\s+(.+)$", raw[k:])
        try:
            if em is None:
                raise HandOver("효과 줄을 읽지 못함")
            params = {nm: dd["params"] for nm, dd in v.defines.items()}
            tgt = convert_target(raw[k + em.start(2):k + em.end(2)], v, ren)
            took_minus()
            amt = convert_expr(raw[k + em.start(5):], v, params, mode="expr", rename=ren)
            if took_minus():
                rep.caution(src.path, i + 1, f"사건 {evn} 의 효과: {SUB_NOTE}")
        except HandOver as h:
            # 블록째 원래 글로 둔다. 그 사건을 내보내는 행과 로그의 줄도 따라 넘어간다(머리와 행의 인자 이름이 맞게)
            for k in b:
                lines[k] = src.lines[k]
                drop.discard(k)
            vp.keep(evn, str(h), line=i + 1)
            line, why = vp.kept_notes[evn]
            return rep.hand(src.path, line, why)
        lines[i] = raw[:k + em.start(2)] + tgt + raw[k + em.end(2):k + em.start(5)] + amt + rest


def convert_target(text, v, rename):
    """효과의 대상(옛 꼴의 term, 새 꼴도 같은 파서로 읽음)의 이름을 바꾼다."""
    if not rename:
        return text
    try:
        sp = SpanParser(text, v.enums, v.names)
        tree = sp.term()
        sp.done()
    except GoetheError as err:
        raise HandOver(f"효과의 대상을 읽지 못함: {err}") from None
    edits = [e for e in plan(sp, tree, {}, rename, 0) if e[1] == 4]
    return apply_edits(text, edits)


# ───────────────────────── 기능 ─────────────────────────

def feature_sections(src):
    """syntax.parse_feature 와 같은 절: 이름 → 그 절의 들여 쓴 줄 번호들. 머리줄과 승인 줄도 돌려준다."""
    secs, cur = {}, None
    for i in range(len(src.lines)):
        code = src.code(i)
        if not code.strip():
            continue
        if not code[0].isspace():
            w = code.split()[0]
            cur = w if w in syntax.SECTIONS else None
            if cur:
                secs[cur] = []
        elif cur is not None:
            secs[cur].append(i)
    return secs


def statements(src, idxs):
    """번호 붙은 문장들: [{"id", "first", "segs": [(줄, 시작, 끝)], "clauses": {이름: (줄, 시작, 끝)}}]."""
    out, cur = [], None
    for i in idxs:
        code = src.code(i)
        s = len(code) - len(code.lstrip())
        text = code.strip()
        m = STMT.match(text)
        if m:
            cur = {"id": m.group(1), "first": i, "segs": [(i, s + m.end(), len(code))], "clauses": {}}
            out.append(cur)
            continue
        if text == "none" or cur is None:
            continue
        mc = re.match(r"^(if broken|requires|given|expect|since)\b\s*:?\s*", text)
        if mc:
            cur["clauses"][mc.group(1)] = (i, s + mc.end(), len(code))
        else:
            cur["segs"].append((i, s, len(code)))
    return out


def cells_of(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render_table(indent, rows, widths):
    out = []
    for cells in rows:
        if len(cells) == 7:
            out.append(indent + "| " + " | ".join(c.ljust(widths[k]) for k, c in enumerate(cells)) + " |")
        else:
            out.append(indent + "| " + " | ".join(c.ljust(widths[k]) for k, c in enumerate(cells[:3])) +
                       " | " + cells[3] + " |")
    return out


def drop_policy(src, lines):
    """policy 절(머리부터 마지막 none 까지)과 그 뒤의 빈 줄을 지운다(2단계의 바). 옛 꼴은 none 만 받으므로(policy-unsupported) 다른
    내용은 여기 오지 않는다. 그 사이의 주석은 그 자리에 남기고, 주석이 있으면 빈 줄도 그대로 둔다. 줄을 지운 자리는 None 이다."""
    heads = [i for i in range(len(src.lines)) if src.code(i)[:1].strip() and src.code(i).split()[0] == "policy"]
    for h in heads:
        end = next((i for i in range(h + 1, len(src.lines)) if src.code(i)[:1].strip()), len(src.lines))
        last = max(i for i in range(h, end) if src.code(i).strip())
        kept = any(src.rest(i).strip() for i in range(h, last + 1))
        for i in range(h, last + 1):
            if src.code(i).strip():
                lines[i] = src.rest(i).strip() or None
            elif not kept:
                lines[i] = None
        for i in range(last + 1, end) if not kept else ():
            if src.lines[i].strip():
                break
            lines[i] = None


def migrate_feature(fe, vp, rep):
    src = Src(fe.path)
    lines = list(src.lines)
    v = fe.v
    params = {nm: d["params"] for nm, d in v.defines.items()}
    body, tail = Src.split(lines[0])
    lines[0] = body + MARK + tail
    secs = feature_sections(src)
    drop_policy(src, lines)
    rows_by_line = {r["line"]: r for r in fe.f.rows}
    fe.any_rows = []        # 값을 바꾸거나 효과가 있는 사건을 내보내는 조건 없는 행(결정 169. 검증이 견주지 못할 때 씀)
    table = [i for i in secs.get("lifecycle", []) if src.code(i).strip().startswith("|")]
    if table:
        new_rows, kept, plan_rows = [], {}, []
        for i in table:
            cells = cells_of(src.code(i))
            if cells[0] == "#":
                if len(cells) != 6:
                    rep.hand(src.path, i + 1, "표의 머리 행이 6칸이 아님")
                    kept[i] = True
                    plan_rows.append((i, None))
                    continue
                plan_rows.append((i, cells[:5] + ["does"] + cells[5:]))
                continue
            r = rows_by_line.get(i + 1)
            if len(cells) == 4 or r is None or r["kind"] != "transition":
                plan_rows.append((i, cells))
                continue
            notes = []
            try:
                new = migrate_row(r, cells, fe, vp, params, notes)
                plan_rows.append((i, new))
                if cells[3] == "always":
                    what = (["does 로 필드를 바꿈"] if new[5] != "nothing" else []) + [
                        f"효과가 있는 사건 {n} 을(를) 내보냄" for n, _ in r["emits"]
                        if (v.events.get(n) or {}).get("effect") and n not in vp.moved]
                    if what:
                        fe.any_rows.append((i + 1, r["id"], ", ".join(what)))
                for why in notes:
                    rep.caution(src.path, i + 1, f"lifecycle #{r['id']}: {why}")
            except HandOver as h:
                for n, _ in r["emits"]:
                    at = f"{os.path.basename(src.path)} #{r['id']}: {h}"
                    if at not in vp.failed.setdefault(n, []):
                        vp.failed[n].append(at)
                hint = [f"{n} 의 효과 '{vp.moved[n]['text']}'" for n, _ in r["emits"] if n in vp.moved]
                rep.hand(src.path, i + 1, f"lifecycle #{r['id']}: {h}" +
                         (" (이 행의 does 로 옮길 것: " + ", ".join(hint) + ")" if hint else ""))
                plan_rows.append((i, None))
        # 새 꼴의 표는 머리 행을 행보다 먼저 적는다(결정 301, C-59 의 독립 검토 parse-1). 옛 꼴은 머리 행이 없거나 행 뒤에
        # 있어도 받으므로, 없으면 더하고 행 뒤에 있으면 첫 행 앞으로 옮긴다
        heads = [i for i in table if cells_of(src.code(i))[0] == "#"]
        rows_at = [i for i in table if cells_of(src.code(i))[0] != "#"]
        head = syntax.HEAD_ROWS["lifecycle"] if not heads and rows_at else None
        widths = [0] * 7
        for i, cells in plan_rows + ([(None, head)] if head else []):
            if cells is None:
                continue
            for k, c in enumerate(cells if len(cells) == 7 else cells[:3]):
                widths[k] = max(widths[k], len(c))
        indent = src.code(table[0])[:len(src.code(table[0])) - len(src.code(table[0]).lstrip())]
        for i, cells in plan_rows:
            if cells is not None:
                lines[i] = render_table(indent, [cells], widths)[0] + src.rest(i)
        if head:
            lines[rows_at[0]] = render_table(indent, [head], widths)[0] + "\n" + lines[rows_at[0]]
            rep.caution(src.path, rows_at[0] + 1, "표에 머리 행이 없어 새 꼴의 머리 행을 더함(결정 301)")
        elif heads and rows_at and heads[0] > rows_at[0]:
            lines[rows_at[0]] = lines[heads[0]] + "\n" + lines[rows_at[0]]
            lines[heads[0]] = None
            rep.caution(src.path, heads[0] + 1, "머리 행이 행 뒤에 있어 첫 행 앞으로 옮김(결정 301)")
    for sec in ("always", "within", "examples"):
        for st in statements(src, secs.get(sec, [])):
            took_minus()
            try:
                if sec == "always":
                    convert_segments(lines, st["segs"], v, params, mode="cond")
                elif sec == "within":
                    joined = " ".join(src.lines[i][s:e] for i, s, e in st["segs"])
                    m = syntax.WITHIN.match(joined)
                    if m is None:
                        raise HandOver("within 문장의 꼴을 읽지 못함")
                    convert_segments(lines, st["segs"], v, params, mode="cond", bound=(m.group(4),), skip=m.start(5))
                elif "expect" in st["clauses"]:
                    convert_segments(lines, [st["clauses"]["expect"]], v, params, mode="cond")
            except HandOver as h:
                rep.hand(src.path, st["first"] + 1, f"{sec} {st['id']}: {h}")
                continue
            if took_minus():
                rep.caution(src.path, st["first"] + 1, f"{sec} {st['id']}: {SUB_NOTE}")
    return "\n".join(x for x in lines if x is not None)      # None 은 옮긴 머리 행의 자리(결정 301)


def migrate_row(r, cells, fe, vp, params, notes=None):
    """6칸 행 하나 → 7칸 행의 칸들. 옮길 수 없으면 HandOver. 옮기되 뜻이 바뀔 수 있는 곳은 notes 에 적는다."""
    v = fe.v
    rid, guard = cells[0], cells[3]
    took_minus()
    when = "any" if guard == "always" else convert_expr(guard, v, params, mode="cond")
    does, sends = [], []
    updated = set()         # does 가 갱신하는 대상의 필드
    signs = {}              # (엔티티, 필드) → 이 행이 내보내는 사건들의 효과가 더하고 빼는 쪽
    for name, per in r["emits"]:
        decl = v.events.get(name)
        if name in vp.kept:
            why = vp.kept_notes.get(name, (None, ""))[1]
            raise HandOver(f"내보내는 사건 {name} 의 블록을 어휘에 원래 글로 두었으므로 이 행도 옮기지 않음"
                           + (f"({why})" if why else ""))
        loop = None
        if per:
            if not fe.lst:
                raise HandOver(f"{name} per line: 대상에 목록 필드가 없음")
            iv = fe.item.lower()
            if iv == fe.svar:
                raise HandOver(f"{name} per line: 항목의 이름이 대상의 이름과 같음")
            loop = f"for every {iv} in {fe.svar}.{fe.lst}: "
        if decl is None:
            if per:
                raise HandOver(f"{name} per line: 어휘에 없는 사건은 항목의 값을 싣지 못함(새 꼴은 {name}() 만 받음)")
            sends.append(f"{name}()")
        else:
            ps = vp.params[name]
            if not ps or ps[0] != fe.svar:
                raise HandOver(f"내보내는 사건 {name} 의 첫 인자가 대상({fe.svar})이 아님")
            if per:
                if len(ps) != 2 or ps[1] != fe.item.lower():
                    raise HandOver(f"{name} per line: 둘째 인자가 목록의 항목({fe.item.lower()})이 아님"
                                   f"(옛 꼴은 항목의 필드를 실었음)")
                sends.append(f"{loop}{name}({ps[1]}: {ps[1]})")
            else:
                if len(ps) > 1:
                    raise HandOver(f"내보내는 사건 {name}: 옛 꼴은 첫 인자만 묶었고 새 꼴은 나머지 인자를 적어야 함")
                sends.append(f"{name}()")
        eff = decl["effect"] if decl is not None and name not in vp.kept else None
        if eff:
            kind = fe.subject if name in vp.moved else fe.v.events[name]["effect"]["kind"]
            signs.setdefault((kind, eff["field"]), set()).add(eff["sign"] > 0)
        if name in vp.moved:
            mv = vp.moved[name]
            if mv["field"] in updated:
                raise HandOver(f"한 행에서 필드 {fe.svar}.{mv['field']} 를 두 번 바꿈(새 꼴은 한 행에서 같은 필드를 한 번만 "
                               f"갱신함. 합치는 것은 사람이 정함)")
            updated.add(mv["field"])
            old = mv["params"]
            ren = {}
            if old:
                ren[old[0]] = fe.svar
            if per:
                ren["line"] = fe.item.lower()
                if len(old) > 1:
                    ren[old[1]] = fe.item.lower()
            ren = {a: b for a, b in ren.items() if a != b}
            m = re.match(r"^(.*\S)\s+(\w+)\s+(increases|decreases)\s+by\s+(.+)$", str(mv["text"]))
            amount = convert_expr(m.group(4), v, params, mode="expr", rename=ren,
                                  since=None if guard == "always" else "guard")
            does.append((loop or "") + f"{fe.svar}.{mv['field']} {mv['op']} by {amount}")
    if notes is not None:
        if took_minus():
            notes.append(SUB_NOTE)
        for (kind, field), ss in sorted(signs.items()):
            if len(ss) > 1:
                notes.append(f"{kind}.{field} 를 더하고 빼는 효과가 한 행에 함께 있음. 옛 꼴은 효과를 하나씩 더할 때마다 "
                             f"음수인지 보았고 새 꼴은 행의 갱신을 마친 값만 봄(결정 110)")
    return [rid, cells[1], cells[2], when, cells[4], "; ".join(does) or "nothing", ", ".join(sends) or "nothing"]


# ───────────────────────── 범위와 로그 ─────────────────────────

def world_items(vtext_path, worlds, vp, rep):
    """범위에 사람이 정할 값과 범위의 넘길 줄. 사람이 정할 값은 (changes) 수 필드의 bound 줄과, 새 꼴이 꼭 적게 하는 처음
    값(예·아니오와 이름 붙은 열거 필드, 적지 않은 0 이 새 타입의 값이 아닌 (changes) 수 필드)이다. 넘길 줄은 옛 꼴이 받고
    새 꼴이 받지 않는 값이 적힌 줄이다. 돌려주는 것: 검증 사본에만 채울 임시 값 {범위: {줄: [항목]}}."""
    # bound 줄은 범위 파일에 적는다(syntax.parse_world). 범위마다 하나씩 내고, 범위가 없으면 어휘의 자리로 낸다
    for (ename, field) in sorted(vp.changes):
        for wpath in sorted(p for p, _, _ in worlds) or [None]:
            rep.value(wpath or vp.path, None, "bound", f"{ename}.{field}", None,
                      "(changes) 수 필드. bound 줄은 고를 수 있고, 적지 않으면 타입의 위 한계까지 탐색함(결정 109)"
                      + ("" if wpath else ". 이 어휘로 읽히는 범위가 폴더에 없음"))
    try:
        nv = syntax.parse_vocab(vtext_path)
    except GoetheError:
        # 옮긴 어휘가 새 꼴로 읽히지 않으면(넘긴 곳이 있으면) 그 글의 type 줄과 엔티티의 필드 줄만 따로 읽는다. 옛 꼴의
        # 어휘는 이름 붙은 타입(field_words, enum_types, types)을 담지 않는다
        nv = vocab_shape(vtext_path, vp.v)
    new = True
    # 효과가 바꾸는 수 필드: 이 도구가 (changes) 를 단 필드와 새 꼴의 어휘에 이미 (changes) 가 적힌 필드. 어휘만 읽은
    # nv.dynamic 은 기능의 행을 묶기 전이라 does 가 바꾸는 필드를 담지 않는다
    dynamic = set(vp.changes) | set(getattr(nv, "changes", ()))
    fills = {}
    for wpath, w, vb in worlds:
        for ename, recs in w.ents.items():
            ent = nv.entities.get(ename)
            if ent is None:
                continue
            for iid, rec in recs.items():
                no = rec["line"].no
                for f, val in rec["fields"].items():
                    why = world_value_problem(nv, new, ename, f, val)
                    if why:
                        rep.hand(wpath, no, f"{ename} {iid} 의 {f} {val}: {why}")
                for f, sp in ent.fields:
                    if f in rec["fields"] or (ename == vb.subject and f == vb.state_field):
                        continue
                    named = nv.enum_types.get(nv.field_words.get((ename, f)))
                    temp, why = None, None
                    if (ename, f) in nv.bool_fields:
                        temp = "no"
                    elif named is not None:
                        temp = named[0]
                    elif new and sp[0] == "num" and (ename, f) in dynamic:
                        over = syntax.out_of_type(nv, ename, f, 0) or syntax.off_type(nv, ename, f, 0)
                        if not over:
                            continue
                        ty = nv.types[nv.field_types[(ename, f)]]
                        temp = min(sorted(ty.values) if ty.values else [ty.lo, ty.hi], key=abs)
                        why = (f"효과가 바꾸는 수 필드는 적지 않으면 0 인데 0 이 새 꼴의 타입 {ty.name} 의 값이 아님. 옛 꼴은 "
                               f"범위의 값을 타입의 한계와 견주지 않았음(C-37 나)")
                    else:
                        continue
                    rep.value(wpath, no, "initial", f"{ename} {iid}: {f}", None,
                              why or "새 꼴은 예·아니오와 이름 붙은 열거 필드를 꼭 적음(결정 165, 181). 옛 꼴은 인스턴스의 "
                                     "이름이 값이었음")
                    fills.setdefault(wpath, {}).setdefault(no, []).append(f"{f} {temp}")
    return fills


def vocab_shape(path, old):
    """새 꼴로 읽히지 않는 옮긴 어휘에서 범위를 보는 데 쓰는 것만 읽는다: 수 타입의 한계, 이름 붙은 열거 타입, 엔티티
    필드의 타입 낱말과 (changes). 읽히지 않는 type 줄은 건너뛴다. 엔티티와 예·아니오 필드는 옛 꼴의 어휘(old)의 것이다."""
    shape = SimpleNamespace(entities=old.entities, bool_fields=set(old.bool_fields), enum_types={}, types={},
                            field_words={}, field_types={}, changes=set(), grammar=2)
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    ent, bool_types = None, set()
    for no, raw in enumerate(lines, 1):
        code = Src.split(raw)[0]
        m = re.match(r"type\s+(\w+)\s+is\s+(.*)$", code)
        if m:
            ent = None
            name, rest = m.group(1), " ".join(m.group(2).split())    # 낱말 사이의 빈칸 수는 검사기처럼 보지 않는다
            if rest.startswith("one of "):
                shape.enum_types[name] = [x.strip() for x in rest[len("one of "):].split(",") if x.strip()]
            elif rest.startswith("yes or no"):
                shape.enum_types.pop(name, None)
                bool_types.add(name)
            elif re.match(r"(integer|decimal)\b", rest):
                try:
                    shape.types[name] = syntax.parse_num_type(name, re.split(r"^(?:integer|decimal)\b", rest)[1],
                                                              syntax.numbered(code.strip(), no))
                except GoetheError:
                    pass
            continue
        m = re.match(r"entity\s+(\w+)", code)
        if m:
            ent = m.group(1)
            continue
        m = re.match(r"\s+(\w+)\s*:\s*(\w+)(.*)$", code)
        if ent and m and code.startswith((" ", "\t")):
            shape.field_words[(ent, m.group(1))] = m.group(2)
            if "(changes)" in m.group(3):
                shape.changes.add((ent, m.group(1)))
        elif code.strip() and not code.startswith((" ", "\t")):
            ent = None
    for key, word in shape.field_words.items():
        if word in shape.types:
            shape.field_types[key] = word
    shape.bool_fields |= {k for k, w in shape.field_words.items() if w == "yes" or w in bool_types}  # yes or no 와 그 이름
    return shape


def world_value_problem(nv, new, ename, f, val):
    """범위에 적힌 값을 새 꼴이 받지 않으면 그 까닭(옛 꼴은 받았음). 받으면 None."""
    if (ename, f) in nv.bool_fields and str(val) not in ("yes", "no"):
        return "새 꼴의 예·아니오 필드는 yes 나 no 만 받음(결정 161, 165). 옛 꼴은 아무 이름이나 받았음"
    named = nv.enum_types.get(nv.field_words.get((ename, f)))
    if named is not None and str(val) not in named:
        return f"새 꼴의 이름 붙은 열거 필드는 그 타입의 값({', '.join(named)})만 받음(결정 173, 177)"
    ty = nv.types.get(nv.field_types.get((ename, f)))
    if new and isinstance(val, int) and ty is not None:
        # 검증 사본의 위 한계는 임시 값일 수 있으므로 글에는 어긋난 쪽의 한계만 적는다(아래 한계는 적힌 값이나 초안)
        if val < ty.lo:
            return f"타입 {ty.name} 의 아래 한계 {ty.lo} 보다 작음(옛 꼴은 범위의 값을 한계와 견주지 않았음)"
        if val > ty.hi:
            return f"타입 {ty.name} 의 위 한계 {ty.hi} 보다 큼(옛 꼴은 범위의 값을 한계와 견주지 않았음)"
        if syntax.off_type(nv, ename, f, val):
            what = "one of 의 값" if ty.values else f"step {ty.step} 의 눈금(0 에서 셈, 결정 155) 위의 값"
            return f"타입 {ty.name} 의 {what}이 아님(결정 173. 옛 꼴은 보지 않았음)"
    return None


def fill_world(text, fills):
    """범위의 글에 검증 사본에만 쓸 임시 값을 채운다. fills: {줄 번호: [항목]}."""
    lines = text.split("\n")
    for no, items in fills.items():
        body, tail = Src.split(lines[no - 1])
        head, _, rest = body.partition(":")
        rest = rest.strip()
        lines[no - 1] = (f"{head}: {', '.join(items)}" if rest in ("", "-")
                         else f"{body}, {', '.join(items)}") + tail
    return "\n".join(lines)


def log_feature(events, feats):
    """로그의 사건을 모두 다루는 기능들의 대상이 하나면 그 대상의 기능 하나."""
    cands = [f for f in feats if all(f.uses(e) for e in events)]
    subjects = {f.subject for f in cands}
    return cands[0] if len(subjects) == 1 else None


V2_KEYS = ("v", "seq", "t", "dir", "event", "args")


def migrate_log(path, feats, vplans, rep):
    """옛 꼴의 로그 → 기록 형식 2판의 글. 돌려주는 것: (글 | None, [(줄, 까닭)], 상태 | None, 기능 | None). 옮기지 못하는
    줄이 하나라도 있으면 글은 None 이고 로그 전체를 넘긴다. 줄이 옛 꼴인지는 검사기의 로그 감시(monitor.read_record)와 같은
    규칙으로 가른다: t, dir, event 와 인스턴스의 열쇠(대상의 소문자 이름이나 order)를 모두 갖춘 줄은 "v" 키가 있어도 옛 꼴이다
    (옛 꼴의 기능은 사건의 값을 다루지 않음)."""
    recs, bad = [], []
    text = read_text(path)
    if text is None:
        return None, [(None, "UTF-8 로 읽히지 않음")], None, None
    for no, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line, object_pairs_hook=once)
        except Twice as e:      # 옮기면 앞의 값이 말없이 사라진다(결정 460, C-93)
            return None, [(no, f"이름 {e.name!r} 을(를) 두 번 적음(결정 460)")], None, None
        except ValueError:
            return None, [(no, "JSON 이 아님")], None, None
        if not isinstance(rec, dict):
            return None, [(no, "JSON 객체가 아님")], None, None
        if "event" in rec and not isinstance(rec["event"], str):
            return None, [(no, "event 가 글이 아님")], None, None
        recs.append((no, rec))
    if not recs:
        return None, [(None, "줄이 없음")], None, None
    fe = log_feature({r["event"] for _, r in recs if "event" in r}, feats)
    keys = {fe.svar, "order"} if fe is not None else {"order"} | {f.svar for f in feats}

    def old_shape(rec):
        return all(k in rec for k in ("t", "dir", "event")) and any(k in rec for k in keys)

    v2 = [(no, rec) for no, rec in recs if "v" in rec and not old_shape(rec)]
    if v2 and len(v2) == len(recs):
        if all(rec.get("v") == 2 and all(k in rec for k in V2_KEYS) for _, rec in recs):
            return None, [], "already-new", None
        return None, [(no, "옛 꼴의 줄이 아니고 기록 형식 2판의 키도 다 갖추지 않음") for no, rec in v2
                      if not (rec.get("v") == 2 and all(k in rec for k in V2_KEYS))], None, None
    if v2:
        return None, [(no, "기록 형식 2판의 줄이 옛 꼴의 줄과 섞임(한 로그에는 한 꼴만 씀, 결정 192)") for no, _ in v2], None, None
    if fe is None:
        return None, [(None, "로그의 사건을 모두 다루는 기능의 대상이 하나로 정해지지 않음")], None, None
    if fe.svar in V2_KEYS:
        return None, [(None, f"대상의 소문자 이름 {fe.svar} 이(가) 기록 형식 2판의 키와 같음. 새 꼴의 로그 감시는 t, dir, "
                             f"event 와 인스턴스의 열쇠 {fe.svar} 를 갖춘 줄을 옛 꼴로 읽으므로 옮긴 줄이 옛 꼴로 읽힘"
                             f"(monitor.read_record)")], None, None
    vp = vplans.get(fe.vocab_path)
    declared = {evn: name for evn, name, _ in (vp.declare if vp is not None else [])}
    out, last_t = [], 0
    for seq, (no, rec) in enumerate(recs):
        key = fe.svar if fe.svar in rec else "order" if "order" in rec else None
        if key is None or any(k not in rec for k in ("t", "dir", "event")):
            bad.append((no, f"옛 꼴의 열쇠(t, dir, event, {fe.svar})가 없음"))
            continue
        t = rec["t"]
        if isinstance(t, bool) or not isinstance(t, int) or t < 0:
            bad.append((no, "t 가 0 이상의 정수가 아님(2판의 t 는 초를 센 정수, 결정 136)"))
            continue
        if t < last_t:
            bad.append((no, "t 가 앞 줄보다 작음"))
            continue
        last_t = t
        extra = sorted(k for k in rec if k not in ("t", "dir", "event", key))
        evn = rec["event"]
        if rec["dir"] == "out" and (fe.per_line(evn) or ("sku" in rec and "qty" in rec)):
            bad.append((no, f"줄마다 내보낸 사건 {evn} 의 항목은 이 도구가 2판의 args 로 옮기지 않음(꼴은 결정 208: "
                            f"항목의 필드를 이름으로 가진 사전. 손으로 옮김)"))
            continue
        if extra:
            bad.append((no, f"옛 꼴이 보지 않던 키 {', '.join(extra)}(2판은 받지 않음)"))
            continue
        if rec["dir"] not in ("in", "out"):
            bad.append((no, "dir 이 in 이나 out 이 아님"))
            continue
        if vp is not None and evn in vp.kept:
            bad.append((no, f"사건 {evn} 의 선언을 넘겼으므로 2판의 args 의 이름이 정해지지 않음"))
            continue
        if vp is not None and evn in vp.params:
            ps = vp.params[evn]
            if len(ps) != 1:
                bad.append((no, f"사건 {evn} 의 인자가 {len(ps)}개({', '.join(ps) or '없음'})인데 옛 꼴의 로그는 대상 "
                                f"하나만 실음(2판은 선언한 인자를 모두 실음. 빠진 값은 지어내지 않음)"))
                continue
            name = ps[0]
        elif evn in declared:
            name = declared[evn]
        elif rec["dir"] == "in":
            bad.append((no, f"받는 사건 {evn} 의 선언을 더하지 못했으므로(어휘의 넘긴 곳) 2판으로 옮기지 않음"))
            continue
        else:
            name = fe.svar         # 어휘에 없는 내보낸 사건은 대상의 소문자 이름 하나를 싣는다(C-37 마, 결정 190)
        out.append(json.dumps({"v": 2, "seq": seq, "t": t, "dir": rec["dir"], "event": evn,
                               "args": {name: rec[key]}}, ensure_ascii=False))
    if bad:
        return None, bad, None, None
    return "\n".join(out) + "\n", [], None, fe


# ───────────────────────── 검증 ─────────────────────────

def write_group(tmp, outputs, vtexts):
    for path, text in outputs.items():
        with open(os.path.join(tmp, os.path.basename(path)), "w", encoding="utf-8") as fh:
            fh.write(vtexts.get(path, text))


def diag_text(d):
    f = os.path.basename(d.at.get("file") or "") if d.at else ""
    ln = d.at.get("line") if d.at else None
    return f, ln, f"{f}{':' + str(ln) if ln else ''}: {scrub(d.message)}"


NO_WORLD = ".goethe-migrate-no-world"   # 범위 없이 읽을 때 검사기에 주는 없는 범위 파일(폴더의 다른 small.world 를 집지 않게)
TMP_PATH = re.compile(r"[^\s'\"()]*goethe-migrate-(?:[a-z]-)?[A-Za-z0-9_]+[/\\]")


def scrub(text):
    """검사기의 글에 실린 임시 폴더의 경로를 뺀다(보고가 나올 때는 지워지고 없는 폴더)."""
    return TMP_PATH.sub("", str(text))


def verify_group(outputs, vtexts, feats, worlds_of, rep):
    """옮긴 묶음을 임시 폴더에 두고(사람이 정할 값과 처음 값은 초안이나 임시 값으로 채운 사본) 기능마다 새 꼴의 검사기로
    읽어 본다. 범위의 줄에서 난 오류는 그 줄을 넘긴다. 이 기능으로 읽히는 범위가 없으면 범위 없이 읽는다(폴더에 다른 어휘의
    small.world 가 있어도 집지 않음). 기능과 어휘가 읽히면(범위의 줄만 받지 않아도) 옮기기 전과 뒤의 닫힘 검사를 견주고,
    읽히지 않으면 글로 찾은 조건 없는 행(결정 169)을 주의로 적는다. 돌려주는 것: {기능: 새 꼴로 함께 읽힌 범위들}(기능과
    어휘가 읽히지 않은 기능은 없음. 로그 감시는 그 범위로만 돌림)."""
    tmp, seen, readable = tempfile.mkdtemp(prefix="goethe-migrate-"), set(), {}
    world_paths = {os.path.basename(w): w for ws in worlds_of.values() for w in ws}
    try:
        write_group(tmp, outputs, vtexts)
        for fe in feats:
            fp = fe.path
            if fp not in outputs:
                continue
            worlds = worlds_of.get(fp) or []
            errs, no_world, loaded, world_only, ok_worlds = [], False, None, True, []
            for wp in worlds or [None]:
                try:
                    vocab, feat, _ = syntax.load(os.path.join(tmp, os.path.basename(fp)),
                                                 os.path.join(tmp, os.path.basename(wp) if wp else NO_WORLD))
                    loaded = loaded or (vocab, feat)
                    if wp:
                        ok_worlds.append(wp)
                except GoetheError as err:
                    for d in err.diagnostics:
                        f, ln, text = diag_text(d)
                        if wp is None and d.code == "file-not-found" and f == NO_WORLD:
                            # 이 기능으로 읽히는 범위가 폴더에 없다. 옮긴 결과의 오류가 아니므로 범위 없이 읽은 것으로 적는다
                            no_world = True
                            continue
                        errs.append(text)
                        wpath = world_paths.get(f)
                        if wpath is None:
                            world_only = False
                        elif ln and not any(h["file"] == rep.rel(wpath) and h["line"] == ln for h in rep.handed):
                            rep.hand(wpath, ln, f"새 꼴의 검사기가 이 줄을 받지 않음: {scrub(d.message)}")
            errs = sorted(set(errs), key=errs.index)
            if loaded or not errs or world_only:
                readable[fp] = ok_worlds
                compare_closure(fp, loaded or os.path.join(tmp, os.path.basename(fp)), outputs, rep)
            else:
                for line, rid, what in getattr(fe, "any_rows", []):
                    rep.caution(fp, line, f"lifecycle #{rid}: 조건 없는 행(when 의 always → any)이 {what}. 새 꼴은 이 값을 "
                                          f"since 근거 없이 타입으로 확인해야 하고(결정 169) 옛 꼴은 탐색으로 보았음. 옮긴 묶음이 "
                                          f"새 꼴로 읽히지 않아 닫힘 검사를 견주지 못했으므로 글로 찾은 자리(타입으로 확인되면 "
                                          f"판정이 같음)")
            fresh = [e for e in errs if e not in seen]
            seen.update(errs)
            if errs and not fresh:
                fresh = ["위의 기능과 같은 오류(같은 어휘)"]
            entry = {"file": rep.rel(fp), "ok": not errs, "errors": fresh}
            if no_world:
                entry["note"] = ("범위 없이 읽음: 이 기능으로 읽히는 범위 파일이 폴더에 없어, 범위가 있어야 도는 "
                                 "새 꼴의 검사(호출 인자, 단위, 정의의 근거 따위)는 돌지 않았습니다")
            elif errs and world_only and not loaded:
                entry["note"] = ("범위의 줄을 새 꼴이 받지 않아 닫힘 검사는 범위 없이 견줌(정의의 근거 따위는 범위가 있어야 "
                                 "봄)")
            rep.verification.append(entry)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return readable


def closure_of(feature_path):
    """기능 하나의 닫힘 검사(closure.closure: 새 꼴이면 담는 자리의 근거, 결정 169 도 봄). 범위 없이 돈다."""
    with open(feature_path, encoding="utf-8") as fh:
        first = fh.readline()
    m = re.match(r"\s*feature\s+\w+\s+uses\s+(\w+)", first)
    v = syntax.parse_vocab(syntax.find_vocab(feature_path, m.group(1), syntax.grammar_mark(first) == "2"))
    f = syntax.parse_feature(feature_path, v.enums, names=v.names)
    syntax.bind_subject(v, f)
    return closure.closure(f, v)


def closure_key(d):
    """옮기기 전과 뒤의 같은 문제를 가르는 열쇠. 줄은 옮기며 바뀌므로 보지 않고, 어휘의 문제는 정의의 이름(name)으로 가른다."""
    loc = d.get("location") or {}
    return (d["code"], loc.get("role"), loc.get("section"), loc.get("row"), loc.get("statement"),
            str((d.get("params") or {}).get("name")))


def compare_closure(fp, new, outputs, rep):
    """옮기기 전(원본)과 뒤(검증 사본)의 닫힘 검사를 견준다. 옮긴 뒤에만 나는 문제는 뜻이 바뀔 수 있는 곳으로 적는다. 예:
    조건 없는 행(when 이 always 였던 any)이 바꾸거나 내보내는 값은 since 근거를 쓸 수 없어 타입으로 확인되어야 하는데
    (결정 169), 옛 꼴은 탐색으로 보았다. 검증 사본은 사람이 정할 값을 초안이나 임시 값으로 채운 것이므로 한계에 기대는
    문제는 소유자가 정한 값에서 달라질 수 있다. new 는 syntax.load 가 돌려준 (어휘, 기능)이다(새 꼴의 호출 풀기와 정의의
    bounds 는 범위와 함께 읽을 때 정해짐). 범위가 없어 읽지 못했으면 검증 사본의 기능 경로이고, 그때는 범위 없이 본다."""
    try:
        old_keys = {closure_key(d) for d in closure_of(fp)}
        new_probs = closure_of(new) if isinstance(new, str) else closure.closure(new[1], new[0])
    except Exception as err:  # noqa: BLE001  검사기의 내부 오류가 이 묶음의 보고를 막지 않게 한다
        rep.caution(fp, None, f"옮기기 전과 뒤의 닫힘 검사를 견주지 못함({type(err).__name__}: {err}). 소유자가 check "
                              f"결과를 진술마다 대조합니다")
        return
    by_name = {os.path.basename(p): p for p in outputs}
    for d in new_probs:
        if closure_key(d) in old_keys:
            continue
        loc = d.get("location") or {}
        src = by_name.get(os.path.basename(loc.get("file") or ""), fp)
        why = (f"옮긴 뒤의 닫힘 검사에만 나는 문제(검증 사본에서 봄. 위 한계가 없던 타입은 초안에 step×10^6 을 더한 임시 "
               f"한계로 채웠으므로 글 안의 그 한계 숫자는 임시 값이고, 소유자가 정한 한계에서는 결과가 다를 수 있음. 줄은 옮긴 "
               f"파일의 줄): {d.get('message')}")
        if not any(c["file"] == rep.rel(src) and c["line"] == loc.get("line") and c["why"] == why
                   for c in rep.cautions):
            rep.caution(src, loc.get("line"), why)


def monitor_once(tmp, feature, world, log, old=False):
    """임시 폴더의 기능과 로그로 로그 감시를 돌린다. 장부는 그 임시 폴더에 남는다. 감시가 오류로 끝내지 못하고 예외로
    멈추면 로그의 줄이 아닌 곳에서 멈춘 것으로 돌려준다. 범위 하나의 감시가
    멈췄다고 묶음 전체를 잃지 않으려는 것이다."""
    args = SimpleNamespace(feature=os.path.join(tmp, os.path.basename(feature)),
                           world=os.path.join(tmp, os.path.basename(world)) if world else None,
                           log=os.path.join(tmp, os.path.basename(log)))
    try:
        # 옛 꼴은 명령에서 오류이므로(결정 140) 옮기기 전의 감시만 옛 꼴을 읽는 길에서 돌린다
        with syntax.reading_old_form() if old else contextlib.nullcontext():
            return monitor.run_monitor(args)
    except Exception as e:      # noqa: BLE001 - 검사기의 내부 오류도 그 범위의 결과로 적는다
        return {"exit": 2, "errors": [{"code": "internal-error", "location": {},
                                       "message": f"로그 감시가 끝까지 돌지 못하고 멈춤({type(e).__name__}: {e})"}]}


def verdict(res):
    """로그 감시의 판정을 견줄 꼴: (끝 코드, 발견의 (코드, 문장)들, 받은 수, 보낸 수)."""
    found = sorted((d["code"], (d.get("location") or {}).get("statement") or "") for d in res.get("findings") or [])
    return res["exit"], found, res.get("received"), res.get("sent")


def log_stop(res):
    """감시가 멈춘 로그의 줄(로그의 줄에서 난 오류가 없으면 None)."""
    ns = [(d.get("location") or {}).get("line") for d in res.get("errors") or []
          if (d.get("location") or {}).get("role") == "log"]
    ns = [n for n in ns if isinstance(n, int)]
    return min(ns) if ns else None


def verify_logs(outputs, vtexts, logs_of, readable, worlds_of, files, rep):
    """옮긴 로그마다 옮기기 전(옛 꼴의 기능과 로그)과 뒤(옮긴 기능과 로그)에 로그 감시를 돌려 본다. 범위는 그 기능과 새 꼴로
    함께 읽힌 범위(readable) 하나하나다(small.world 하나만 보면 다른 범위에서만 드러나는 옮긴 탓을 놓침). 그 기능으로
    읽히는 범위가 없으면 돌리지 못했다고 적는다(폴더에 다른 어휘의 small.world 가 있어도 집지 않음. 감시는 범위가 있어야 돎).
    범위마다 셋 가운데 하나다.
      - 새 꼴이 읽음: 판정(끝 코드, 발견, 사건의 수)이 옛 꼴과 다르면 뜻이 바뀔 수 있는 곳으로 적는다.
      - 옮긴 탓으로 읽지 못함: 옛 꼴은 읽는데 새 꼴이 읽지 못하거나, 둘 다 읽지 못하되 새 꼴이 옛 꼴보다 앞의 줄(옛 꼴이 읽은
        줄)에서 멈추거나(옛 꼴이 로그의 줄이 아닌 곳에서 멈추면, 새 꼴이 멈춘 줄까지 둔 옛 로그 뒤에 둔 JSON 이 아닌 줄에서
        옛 꼴이 멈춤), 옛 꼴이
        멈춘 줄의 앞까지만 둔 로그를 옛 꼴은 읽는데 새 꼴이 읽지 못함.
      - 둘 다 같은 줄이나 새 꼴이 더 뒤에서 멈춤: 옮긴 탓이 아니다. 옛 꼴이 멈춘 줄의 앞까지만 둔 로그로 판정을 견준다.
    옮긴 탓으로 읽지 못한 범위가 하나라도 있으면 그 로그를 넘기고(--out 에 쓰지 않음), 새 꼴이 읽은 범위가 없으면 검증의
    오류로 적는다. 옛 꼴의 사본에는 승인 기록(.approval)을 두지 않는다."""
    for lp, fp in sorted(logs_of.items()):
        if fp not in outputs:
            continue
        if fp not in readable:
            rep.verification.append({"file": rep.rel(lp), "ok": False,
                                     "errors": [f"이 로그를 읽는 기능 {rep.rel(fp)} 이(가) 새 꼴로 읽히지 않아 로그 감시를 "
                                                f"돌리지 못함"]})
            continue
        if not worlds_of.get(fp):
            # 옛 꼴과 새 꼴의 로그 감시 모두 범위가 있어야 돈다. 견줄 수 없으므로 돌리지 못했다고 적는다(넘기지 않음)
            rep.verification.append({"file": rep.rel(lp), "ok": False,
                                     "errors": [f"이 로그를 읽는 기능 {rep.rel(fp)} 으로 읽히는 범위 파일이 폴더에 없어 로그 "
                                                f"감시를 돌리지 못함(옛 꼴의 감시도 범위가 있어야 돎)"]})
            continue
        worlds = [w for w in worlds_of[fp] if w in readable[fp]]
        skipped = [os.path.basename(w) for w in worlds_of[fp] if w not in readable[fp]]
        notes = ([f"범위 {', '.join(skipped)} 에는 새 꼴이 받지 않는 줄이 있어(그 줄은 넘김) 견주지 않음"] if skipped else [])
        if not worlds:
            rep.verification.append({"file": rep.rel(lp), "ok": False, "note": notes[0],
                                     "errors": [f"이 로그를 읽는 기능 {rep.rel(fp)} 으로 새 꼴이 함께 읽는 범위가 없어 로그 "
                                                f"감시를 돌리지 못함"]})
            continue
        names = [os.path.basename(w) for w in worlds]
        choices = worlds
        old_nos = [no for no, line in enumerate((read_text(lp) or "").split("\n"), 1) if line.strip()]
        kinds, blamed, both_errs = [], [], []
        for world in choices:
            at = f"범위 {os.path.basename(world)}: " if world and len(choices) > 1 else ""
            kind, note, errs, prefix = compare_log(lp, fp, world, outputs, vtexts, files, old_nos)
            kinds.append(kind)
            if note:
                notes.append(at + note)
            if kind == "new":
                blamed += [at + e for e in errs]
            elif kind == "both":
                both_errs += [at + e for e in errs]
            for old, new in prefix:
                if verdict(old) != verdict(new):
                    rep.caution(lp, None, f"{at}로그 감시의 판정이 옮기기 전과 다름(옛 꼴 {verdict_text(old)}, "
                                          f"새 꼴 {verdict_text(new)})")
        unread = "new" in kinds
        errors = blamed + ([] if "read" in kinds else both_errs)
        entry = {"file": rep.rel(lp), "ok": not unread and "read" in kinds, "errors": errors}
        if len(choices) > 1:
            notes.insert(0, f"범위 {len(choices)}개({', '.join(names)})마다 견줌")
        if notes:
            entry["note"] = "; ".join(notes)
        rep.verification.append(entry)
        if unread:
            # 옮긴 탓으로 새 꼴의 감시가 읽지 못하는 로그는 옮겼다고 하지 않는다. 원래 글로 두고(--out 에 쓰지 않음) 넘긴다.
            del outputs[lp]
            rep.hand(lp, None, "옮긴 로그를 새 꼴의 로그 감시가 읽지 못함(옛 꼴의 감시는 그 줄을 읽음): " + "; ".join(blamed))
            rep.restatus(lp, "log", "handed-over", "옮긴 로그를 새 꼴의 로그 감시가 읽지 못함(--out 에 쓰지 않음)")


def compare_log(lp, fp, world, outputs, vtexts, files, old_nos):
    """범위 하나에서 옮기기 전과 뒤의 로그 감시를 돌려 견준다. 돌려주는 것: (종류, 적을 말, 새 꼴의 오류들, 판정을 견줄
    (옛 꼴, 새 꼴)들). 종류는 read(새 꼴이 읽음), new(옮긴 탓으로 읽지 못함), both(둘 다 읽지 못함. 옮긴 탓이 아님)다.
    옮긴 로그의 k 번째 줄은 옛 로그의 빈 줄이 아닌 k 번째 줄이다(old_nos)."""
    new_tmp, old_tmp = tempfile.mkdtemp(prefix="goethe-migrate-l-"), tempfile.mkdtemp(prefix="goethe-migrate-o-")
    try:
        write_group(new_tmp, outputs, vtexts)
        for p in files:
            if not p.endswith(".approval"):
                shutil.copyfile(p, os.path.join(old_tmp, os.path.basename(p)))
        new = monitor_once(new_tmp, fp, world, lp)
        old = monitor_once(old_tmp, fp, world, lp, old=True)
        errs = [diag_line(d) for d in new.get("errors") or []]
        if new["exit"] != 2:
            if old["exit"] == 2:
                return ("read", "옛 꼴의 로그 감시는 이 로그를 읽지 못해 판정을 견주지 않았습니다: "
                        + "; ".join(diag_line(d) for d in old.get("errors") or []), [], [])
            return "read", None, [], [(old, new)]
        if old["exit"] != 2:
            return "new", None, errs, []
        sn, so = log_stop(new), log_stop(old)
        sn_old = old_nos[sn - 1] if sn and sn <= len(old_nos) else None
        olds = "; ".join(diag_line(d) for d in old.get("errors") or [])
        if so is None:
            # 옛 꼴은 로그의 줄이 아닌 곳에서 멈췄다(어느 줄을 걷다 멈췄는지 모름). 새 꼴이 멈춘 줄까지 둔 옛 로그 뒤에 JSON 이
            # 아닌 줄 하나를 두고 옛 꼴을 돌려, 옛 꼴이 그 줄에서 멈추면 새 꼴이 멈춘 줄은 옛 꼴이 읽은 줄이므로 옮긴 탓이다.
            # 끝에 둔 줄이 로그의 끝에서 하는 기한 검사(기한과 같은 때도 봄)를 막는다. 걸음 사이의 기한 검사는 기한을 넘긴
            # 때만 보므로, 로그를 그 줄에서 끊기만 하면 옛 꼴이 그 줄을 읽고도 멈출 수 있다
            if sn_old is None:
                return ("both", f"옛 꼴과 새 꼴의 로그 감시 모두 로그의 줄이 아닌 곳에서 멈춰 판정을 견주지 않았습니다: "
                                f"{olds}", errs, [])
            head = [line for no, line in enumerate(read_text(lp).split("\n"), 1) if no <= sn_old]
            with open(os.path.join(old_tmp, os.path.basename(lp)), "w", encoding="utf-8") as fh:
                fh.write("\n".join(head + ["x"]) + "\n")
            if log_stop(monitor_once(old_tmp, fp, world, lp, old=True)) == sn_old + 1:
                return ("new", f"옛 꼴의 로그 감시는 {sn_old}번째 줄까지를 읽고 그 뒤에 로그의 줄이 아닌 곳에서 멈춤: "
                               f"{olds}", errs, [])
            return ("both", f"옛 꼴의 로그 감시도 로그의 줄이 아닌 곳에서 멈춰(새 꼴이 멈춘 줄인 {sn_old}번째 줄을 다 읽기 전에 멈춤) "
                            f"판정을 견주지 않았습니다: {olds}", errs, [])
        if sn_old is not None and sn_old < so:
            return ("new", f"옛 꼴의 로그 감시는 {sn_old}번째 줄을 읽었고 {so}번째 줄에서 멈춤: {olds}", errs, [])
        # 옛 꼴이 멈춘 줄의 앞까지만 둔 로그로 다시 견준다(옮긴 로그는 같은 줄들)
        head_old = [line for no, line in enumerate(read_text(lp).split("\n"), 1) if no < so]
        keep = sum(1 for no in old_nos if no < so)
        head_new = outputs[lp].split("\n")[:keep]
        note = f"옛 꼴의 로그 감시도 이 로그의 {so}번째 줄에서 멈춤(옮긴 탓이 아님): {olds}"
        if not keep:
            return "both", note, errs, []
        for tmp, lines in ((old_tmp, head_old), (new_tmp, head_new)):
            with open(os.path.join(tmp, os.path.basename(lp)), "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
        new_h = monitor_once(new_tmp, fp, world, lp)
        old_h = monitor_once(old_tmp, fp, world, lp, old=True)
        if new_h["exit"] == 2 and old_h["exit"] != 2:
            return ("new", f"옛 꼴의 로그 감시는 {so}번째 줄의 앞까지를 읽는데 새 꼴은 읽지 못함",
                    [diag_line(d) for d in new_h.get("errors") or []], [])
        if new_h["exit"] != 2 and old_h["exit"] != 2:
            return "both", note + f". 그 앞의 {keep}줄로 판정을 견줌", errs, [(old_h, new_h)]
        return "both", note, errs, []
    finally:
        shutil.rmtree(new_tmp, ignore_errors=True)
        shutil.rmtree(old_tmp, ignore_errors=True)


def diag_line(d):
    loc = d.get("location") or {}
    f = os.path.basename(loc.get("file") or "")
    return f"{f}{':' + str(loc['line']) if loc.get('line') else ''}: {scrub(d.get('message'))}"


def verdict_text(res):
    code, found, n_in, n_out = verdict(res)
    head = {0: "통과", 1: "위반", 2: "오류"}.get(code, str(code))
    return f"{head}, 발견 {len(found)}개, 받은 사건 {n_in}개, 보낸 사건 {n_out}개"


# ───────────────────────── 묶음 ─────────────────────────

def migrate_dir(d, files, rep, out_dir):
    """폴더 하나(묶음)를 옮긴다. 돌려주는 것: {원본 경로: 옮긴 글}."""
    vocabs, feats_paths, worlds, logs = [], [], [], []
    for p in files:
        if p.endswith(".goethe"):
            w = first_words(p)[:1]
            (vocabs if w == ["vocabulary"] else feats_paths if w == ["feature"] else []).append(p)
            if w not in (["vocabulary"], ["feature"]):
                rep.file(p, "other", "unreadable", why="첫 줄이 vocabulary 나 feature 가 아님")
        elif p.endswith(".world"):
            worlds.append(p)
        elif p.endswith(".jsonl"):
            logs.append(p)
        elif p.endswith(".approval"):
            rep.notes.append(f"{rep.rel(p)}: 승인 기록은 옮기지 않습니다. 글이 바뀌므로 소유자가 다시 승인합니다"
                             f"(결정 127, 141)")
    old_vocab, outputs, vtexts, new_vocabs = {}, {}, {}, []
    for p in vocabs:
        text = read_text(p)
        if text is None:
            rep.file(p, "vocabulary", "unreadable", why="UTF-8 로 읽히지 않음")
            continue
        if syntax.grammar_mark(text.split("\n")[0]) is not None:
            rep.file(p, "vocabulary", "already-new")
            new_vocabs.append(p)
            continue
        try:
            old_vocab[p] = syntax.parse_vocab(p)
        except GoetheError as err:
            rep.file(p, "vocabulary", "unreadable", why="옛 꼴로 읽히지 않음: " + error_text(err))
    feats, by_vocab = [], {}
    for p in feats_paths:
        text = read_text(p)
        if text is None:
            rep.file(p, "feature", "unreadable", why="UTF-8 로 읽히지 않음")
            continue
        first = text.split("\n")[0]
        if syntax.grammar_mark(first) is not None:
            rep.file(p, "feature", "already-new")
            continue
        m = re.match(r"\s*feature\s+\w+\s+uses\s+(\w+)", first)
        try:
            vpath = syntax.find_vocab(p, m.group(1)) if m else None
        except GoetheError:
            vpath = None
        if vpath not in old_vocab:
            why = "어휘를 찾지 못함" if vpath is None else "어휘가 옮겨지지 않음"
            rep.file(p, "feature", "unreadable", why=why)
            continue
        try:
            fe = Feat(p, vpath)
        except GoetheError as err:
            rep.file(p, "feature", "unreadable", why="옛 꼴로 읽히지 않음: " + error_text(err))
            continue
        feats.append(fe)
        by_vocab.setdefault(vpath, []).append(fe)
    world_reads = {}            # 범위 → (경로, World, 묶은 어휘)
    worlds_of = {}              # 기능 → [범위]
    for wp in worlds:
        for fe in feats:
            vb = syntax.parse_vocab(fe.vocab_path)
            syntax.bind_subject(vb, fe.f)
            try:
                w = syntax.parse_world(wp, vb)
            except GoetheError:
                continue
            world_reads.setdefault(wp, (wp, w, vb))
            worlds_of.setdefault(fe.path, []).append(wp)
    vplans, ws_of = {}, {}
    for vpath, v in old_vocab.items():
        fs = by_vocab.get(vpath, [])
        vplans[vpath] = VocabPlan(v, fs, rep, vpath)
        ws_of[vpath] = [world_reads[w] for w in worlds
                        if w in world_reads and any(w in worlds_of.get(f.path, []) for f in fs)]
    # 대상 자신의 필드를 바꾸는 효과는 그 사건을 내보내는 행이 모두 does 로 받을 때만 어휘에서 지운다. 받지 못한 행이 있으면
    # 그 사건의 블록과 그 사건을 내보내는 행을 모두 원래 글로 둔다(효과를 잃거나 두 번 쓰지 않게). 넘긴 행이 더 생기지 않을
    # 때까지 보고를 남기지 않고 옮겨 본다.
    mark = rep.snapshot()
    while True:
        for vpath, vp in vplans.items():
            migrate_vocab(Src(vpath), vp, ws_of[vpath], rep)
            vp.failed = {}
        for fe in feats:
            migrate_feature(fe, vplans[fe.vocab_path], rep)
        rep.restore(mark)
        grew = False
        for vp in vplans.values():
            for evn in sorted(vp.moved):
                if evn in vp.failed:
                    line = vp.moved[evn]["line"]
                    vp.keep(evn, f"대상 자신의 필드를 바꾸는 효과를 옮길 행({', '.join(vp.failed[evn])})을 옮기지 "
                                 f"못해 블록째 둠(이 사건을 내보내는 행도 그대로 둠)", line=line)
                    grew = True
        if not grew:
            break
    fills = {}                  # 범위 → {줄: [검증 사본에만 채울 처음 값]}
    for vpath, vp in vplans.items():
        fs = by_vocab.get(vpath, [])
        ws = ws_of[vpath]
        src = Src(vpath)
        text, vtext, _ = migrate_vocab(src, vp, ws, rep)
        outputs[vpath], vtexts[vpath] = text, vtext
        rep.file(vpath, "vocabulary", "migrated", changed_lines(src.text, text))
        tmp = tempfile.mkdtemp(prefix="goethe-migrate-v-")
        try:
            tp = os.path.join(tmp, os.path.basename(vpath))
            with open(tp, "w", encoding="utf-8") as fh:
                fh.write(vtext)
            for wp, by_line in world_items(tp, ws, vp, rep).items():
                for no, items in by_line.items():
                    fills.setdefault(wp, {}).setdefault(no, []).extend(items)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        if not fs:
            rep.notes.append(f"{rep.rel(vpath)}: 이 어휘를 쓰는 기능이 묶음에 없어 사건 인자의 이름과 효과의 자리를 옛 꼴의 "
                             f"묶음으로 정하지 못했습니다")
    for fe in feats:
        text = migrate_feature(fe, vplans[fe.vocab_path], rep)
        outputs[fe.path] = text
        rep.file(fe.path, "feature", "migrated", changed_lines(read_text(fe.path), text))
    for wp in worlds:
        if wp in world_reads:
            outputs[wp] = read_text(wp)
            if wp in fills:
                vtexts[wp] = fill_world(outputs[wp], fills[wp])
            rep.file(wp, "world", "unchanged")
        elif new_vocabs and not old_vocab:
            rep.file(wp, "world", "already-new")
        else:
            rep.file(wp, "world", "unreadable", why="옛 꼴의 기능 어느 것으로도 읽히지 않음")
    logs_of = {}                # 옮긴 로그 → 그 로그를 읽는 기능
    for lp in logs:
        text, bad, status, lfe = migrate_log(lp, feats, vplans, rep)
        if status == "already-new":
            rep.file(lp, "log", "already-new")
        elif text is None:
            rep.file(lp, "log", "handed-over", why=bad[0][1] if len(bad) == 1 else f"옮기지 못하는 줄 {len(bad)}개")
            for no, why in bad:
                rep.hand(lp, no, why)
        else:
            outputs[lp] = text
            logs_of[lp] = lfe.path
            rep.file(lp, "log", "migrated", changed_lines(read_text(lp), text))
    readable = verify_group(outputs, vtexts, feats, worlds_of, rep)
    verify_logs(outputs, vtexts, logs_of, readable, worlds_of, files, rep)
    for wp in worlds:           # 새 꼴이 받지 않는 값이 적힌 범위는 넘긴다
        n = sum(1 for h in rep.handed if h["file"] == rep.rel(wp))
        if wp in world_reads and n:
            rep.restatus(wp, "world", "handed-over", f"새 꼴이 받지 않는 줄 {n}개(--out 에는 그대로 옮겨 씀)")
    return outputs


def collect(paths):
    """인자 → {폴더: [파일]}. 파일을 주면 그 파일이 든 폴더 하나(아래 폴더는 빼고), 폴더를 주면 그 폴더와 그 아래의
    폴더 모두. 폴더는 실제 경로(심볼릭 링크를 푼 것)이고, 파일을 주면 링크가 가리키는 파일의 폴더가 아니라 그 링크가 든
    폴더다(main 의 roots 와 같음)."""
    groups = {}

    def take(root, names):
        fs = [os.path.join(root, n) for n in sorted(names)
              if n.endswith((".goethe", ".world", ".jsonl", ".approval")) and os.path.isfile(os.path.join(root, n))]
        if fs:
            groups[root] = fs

    for p in paths:
        if os.path.isfile(p):
            d = arg_root(p)
            take(d, os.listdir(d))
            continue
        for root, dirs, names in os.walk(os.path.realpath(p)):
            dirs[:] = sorted(x for x in dirs if not x.startswith(".") and x != "__pycache__")
            take(root, names)
    return groups


def arg_root(p):
    """인자의 묶음 뿌리: 폴더면 그 실제 경로, 파일이면 그 파일이 든 폴더의 실제 경로. 파일의 폴더는 글자로 '..' 를 지우지
    않고(abspath) 운영 체제처럼 앞의 링크를 먼저 풀어 정한다(link/../x 의 .. 는 링크가 가리키는 폴더의 위)."""
    if os.path.isdir(p):
        return os.path.realpath(p)
    return os.path.realpath(os.path.dirname(p) or os.curdir)


def stat_key(p):
    """같은 파일인지 견줄 열쇠(장치, 아이노드). 없으면 None."""
    try:
        st = os.stat(p)
    except OSError:
        return None
    return st.st_dev, st.st_ino


def inside(a, b):
    """경로 a 가 b 와 같거나 b 안에 있는가. 실제 경로로 견주고, a 의 있는 조상이 b 와 같은 파일인지로도 견준다(대소문자를
    가리지 않는 파일 시스템, b 자신의 바인드 마운트). b 의 아래 폴더의 다른 이름은 check_dests 가 원본의 폴더 모두로 본다."""
    a, b = os.path.realpath(a), os.path.realpath(b)
    if a == b or a.startswith(b.rstrip(os.sep) + os.sep):
        return True
    kb = stat_key(b)
    if kb is None:
        return False
    while True:
        if stat_key(a) == kb:
            return True
        up = os.path.dirname(a)
        if up == a:
            return False
        a = up


def overlaps(a, b):
    """두 경로가 같거나 한쪽이 다른 쪽 안에 있는가."""
    return inside(a, b) or inside(b, a)


def source_dirs(roots):
    """원본의 폴더(인자의 뿌리와 그 아래의 폴더 모두)의 같은 파일 열쇠. 링크는 따라가지 않는다."""
    keys = set()
    for r in roots:
        for d, _, _ in os.walk(r):
            k = stat_key(d)
            if k:
                keys.add(k)
    return keys


def check_dests(out, dests, roots, sources):
    """쓸 자리마다 원본을 덮지 않는지 본다. 문제가 있으면 그 글, 없으면 None. 아무것도 쓰기 전에 본다. 쓸 자리는 --out
    안이어야 하고(링크로 밖을 가리키면 안 됨), 원본의 폴더 안이 아니어야 하고(쓸 자리의 있는 조상 가운데 원본의 폴더와 같은
    폴더가 없어야 함: 바인드 마운트 따위의 다른 이름), 이미 있으면 원본 파일 어느 것과도 같은 파일이 아니어야 한다(하드
    링크, 원본에서 --out 안을 가리키는 링크). 묶음 밖의 파일과 이어진 하드 링크는 main 이 새 파일로 바꿔 써서 끊는다."""
    src_keys = {k for k in map(stat_key, sources) if k}
    src_dirs = source_dirs(roots)
    for dest in dests:
        if os.path.islink(dest):
            return f"{dest} 이(가) 심볼릭 링크입니다"
        real = os.path.realpath(dest)
        if not inside(real, out):
            return f"{dest} 은(는) --out 밖을 가리킵니다(심볼릭 링크)"
        if any(inside(real, r) for r in roots):
            return f"{dest} 은(는) 원본의 폴더 안을 가리킵니다(심볼릭 링크)"
        if os.path.exists(dest) and not os.path.isfile(dest):
            return f"{dest} 이(가) 파일이 아닙니다"
        if stat_key(dest) in src_keys:
            return f"{dest} 은(는) 원본 파일과 같은 파일입니다(하드 링크나 원본이 가리키는 파일)"
        a = os.path.dirname(dest)
        while True:
            if stat_key(a) in src_dirs:
                return f"{dest} 의 폴더 {a} 이(가) 원본의 폴더와 같은 폴더입니다(바인드 마운트 따위)"
            up = os.path.dirname(a)
            if up == a:
                break
            a = up
        d = os.path.dirname(dest)
        while d and d != os.path.dirname(d) and not os.path.exists(d):
            d = os.path.dirname(d)
        if d and os.path.exists(d) and not os.path.isdir(d):
            return f"{d} 이(가) 폴더가 아닙니다"
    return None


def write_new(dest, text):
    """dest 에 text 를 쓴다. 같은 폴더의 새 파일에 쓰고 이름을 바꿔 넣으므로, dest 가 다른 파일과 하드 링크로 이어져 있어도
    그 파일은 바뀌지 않는다. 새 파일은 open(dest, "w") 처럼 만들고(umask 나 폴더의 기본 ACL 을 따름), dest 가 이미 있으면
    그 권한을 잇는다: 모드와 접근 ACL(ACL 이 없던 파일은 폴더의 기본 ACL 도 받지 않음), 소유자(root 일 때)와 그룹(쓰는
    사람이 그 그룹에 들면)."""
    d = os.path.dirname(dest)
    os.makedirs(d, exist_ok=True)
    while True:
        tmp = os.path.join(d, ".migrate-" + secrets.token_hex(8))
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
            break
        except FileExistsError:
            continue
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        try:
            st = os.lstat(dest)
        except FileNotFoundError:
            st = None
        if st is not None and stat.S_ISREG(st.st_mode):
            try:
                os.chown(tmp, st.st_uid, st.st_gid)     # root 가 아니면 소유자는 대개 못 바꿈
            except OSError:
                try:
                    os.chown(tmp, -1, st.st_gid)        # 그룹만이라도(쓰는 사람이 그 그룹에 들면 됨)
                except OSError:
                    pass
            try:
                acl = os.getxattr(dest, "system.posix_acl_access")
            except (AttributeError, OSError):
                acl = None
            if acl is None:                             # ACL 이 없던 파일이면 폴더의 기본 ACL 에서 받은 것을 지운다
                try:
                    os.removexattr(tmp, "system.posix_acl_access")
                except (AttributeError, OSError):
                    pass
            os.chmod(tmp, stat.S_IMODE(st.st_mode))
            if acl is not None:                         # 접근 ACL 을 그대로 옮긴다(모드의 그룹 칸은 ACL 의 mask)
                try:
                    os.setxattr(tmp, "system.posix_acl_access", acl)
                except (AttributeError, OSError):
                    pass
        os.replace(tmp, dest)
    except BaseException:
        if os.path.lexists(tmp):
            os.unlink(tmp)
        raise


def main(argv=None):
    ap = argparse.ArgumentParser(prog="migrate_stage1.py",
                                 description="옛 꼴의 어휘, 기능, 범위, 로그를 goethe 2 1단계의 꼴로 옮긴다(C-37 바).")
    ap.add_argument("paths", nargs="+", help="옮길 폴더나 파일(폴더면 그 아래의 폴더까지, 파일이면 그 파일이 든 폴더 하나)")
    ap.add_argument("--out", help="옮긴 파일을 쓸 폴더. 주지 않으면 미리 보기만 한다")
    ap.add_argument("--json", action="store_true", help="보고를 JSON 으로 낸다")
    args = ap.parse_args(argv)
    for p in args.paths:
        if not os.path.exists(p):
            sys.stderr.write(f"오류: {p} 이(가) 없습니다\n")
            return 2
    roots = [arg_root(p) for p in args.paths]
    base = os.path.commonpath(roots)
    out = None
    if args.out:
        out = os.path.realpath(args.out)
        if any(overlaps(out, r) for r in roots):
            sys.stderr.write("오류: --out 은 원본의 폴더와 겹칠 수 없습니다(이 도구는 원본을 고치지 않습니다)\n")
            return 2
        if os.path.exists(out) and not os.path.isdir(out):
            sys.stderr.write(f"오류: --out {args.out} 은(는) 폴더가 아닙니다\n")
            return 2
    rep = Report(base)
    groups = collect(args.paths)
    written = {}
    for d in sorted(groups):
        mark = rep.snapshot()
        try:
            written.update(migrate_dir(d, groups[d], rep, out))
        except Exception as err:  # noqa: BLE001  한 폴더의 내부 오류가 다른 폴더의 보고를 막지 않게 한다
            rep.restore(mark)
            for p in groups[d]:
                rep.file(p, "other", "unreadable", why="이 폴더를 옮기다 도구의 내부 오류가 남")
            rep.hand(d, None, f"이 폴더를 옮기다 도구의 내부 오류가 났습니다({type(err).__name__}: {err}). 이 폴더의 "
                              f"파일은 하나도 쓰지 않았습니다")
            sys.stderr.write(f"오류: {d}: 도구의 내부 오류 {type(err).__name__}: {err}\n")
    if out:
        dests = {path: os.path.join(out, os.path.relpath(path, base)) for path in written}
        why = check_dests(out, dests.values(), roots, [p for fs in groups.values() for p in fs])
        if why:
            sys.stderr.write(f"오류: {why}. 아무 파일도 쓰지 않았습니다(이 도구는 원본을 고치지 않습니다)\n")
            return 2
        done = []
        for path, text in written.items():
            try:
                write_new(dests[path], text)
            except OSError as err:
                rep.write_error = {"file": dests[path], "error": str(err), "written": done,
                                   "not_written": [dests[p] for p in written if dests[p] not in done]}
                break
            done.append(dests[path])
    if args.json:
        sys.stdout.write(json.dumps(rep.as_json(), ensure_ascii=False, indent=1) + "\n")
    else:
        print_report(rep, args.out)
    if rep.write_error:
        e = rep.write_error
        sys.stderr.write(f"오류: {e['file']} 을(를) 쓰지 못했습니다({e['error']}). --out 에 쓴 파일: "
                         f"{', '.join(e['written']) or '없음'}. 쓰지 않은 파일: {', '.join(e['not_written'])}. "
                         f"원본은 고치지 않았습니다\n")
        return 2
    return 1 if rep.problems() else 0


if __name__ == "__main__":
    sys.exit(main())
