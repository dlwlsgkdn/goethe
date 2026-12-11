# -*- coding: utf-8 -*-
"""승인 기록 명령(결정 127, 141). 소유자만 돌린다.

  cd goethe-lang
  python3 tools/write_approval.py <기능 파일> --by <승인한 사람> --questions <답한 판별 질문의 수> [--date YYYY-MM-DD]

기능 파일 옆에 승인 기록 <기능>.approval 을 지금 해시로 쓴다. 해시는 감사(audit)가 견주는 것과 같다
(ledger.approval_hash: 0열의 approved:/unapproved 줄을 뺀 진술과 어휘, 기능과 같은 폴더의 small.world).
있던 기록은 새 기록으로 바꾼다(다시 승인).

이 명령은 사람이 승인을 적는 자리다. Claude Code 세션과 AI 작업자는 이 명령을 돌리지 않는다
(docs/guide-ai.md §8의 금지된 수리 write-approval). 세션의 시험은 임시 폴더의 사본에서만 돌린다.

쓰지 않고 멈추는 경우(종료 코드 2, 기록을 건드리지 않음):
  - 기능, 어휘, 범위를 읽지 못하거나 오류가 있다(검사기가 받지 않는 진술은 승인할 수 없다).
  - 기능 파일에 0열의 approved 줄이 없다(감사는 승인되지 않은 기능의 기록을 읽지 않는다).
  - --by, --questions, --date 의 값이 기록의 꼴(ledger.approval_load)에 맞지 않는다.
  - 기능과 같은 폴더에 small.world 가 없다(승인이 묶일 범위가 없다).
"""
import argparse
import contextlib
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "prototype"))

from goethe_lang import ledger, syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402

HEAD = "# 사람이 쓰는 승인 기록. 검사기는 이 파일을 쓰지 않는다"


class Refused(Exception):
    pass


def record_text(by, date, questions, digest):
    return f"{HEAD}\napproved by: {by}\ndate: {date}\nquestions: {questions}\nhash: {digest}\n"


def check_values(by, questions, date):
    if not by or by != by.strip() or "\n" in by or "\r" in by:
        raise Refused("--by 는 앞뒤 빈칸 없는 한 줄의 이름이어야 합니다")
    if not questions.isdigit():
        raise Refused("--questions 는 0 이상의 정수여야 합니다")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        raise Refused("--date 는 YYYY-MM-DD 꼴이어야 합니다")
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise Refused(f"--date 의 {date} 는 있는 날짜가 아닙니다") from None


def approve(feature, by, questions, date):
    """기록을 쓰고 (기록 경로, 해시)를 돌려준다. 쓰지 못하면 Refused."""
    check_values(by, questions, date)
    world = os.path.join(os.path.dirname(os.path.abspath(feature)), "small.world")
    if not os.path.exists(world):
        raise Refused(f"{syntax.rel(feature)} 와 같은 폴더에 small.world 가 없습니다. 승인은 그 범위에 묶입니다")
    try:
        vocab, feat, _ = syntax.load(feature)
    except GoetheError as e:
        raise Refused("\n".join(f"오류: {d.message}" for d in e.diagnostics)) from None
    if not feat.approval.startswith("approved"):
        raise Refused(f"{syntax.rel(feature)} 에 0열의 approved 줄이 없습니다(지금: {feat.approval}). "
                      "승인 줄을 먼저 적습니다")
    digest = ledger.approval_hash(feat, vocab, ledger.approval_world(feature, world))
    path = ledger.approval_path(feature)
    write_atomic(path, record_text(by, date, questions, digest))
    rec = ledger.approval_load(feature)   # 감사가 읽는 꼴인지 다시 읽어 본다
    assert rec["hash"] == digest, rec
    return path, digest


def write_atomic(path, text):
    tmp = f"{path}.{os.getpid()}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(tmp)
        raise


def main(argv=None):
    ap = argparse.ArgumentParser(prog="write_approval.py",
                                 description="승인 기록 <기능>.approval 을 지금 해시로 쓴다. 소유자만 돌린다.")
    ap.add_argument("feature", help="기능 파일(.goethe)")
    ap.add_argument("--by", required=True, help="승인한 사람")
    ap.add_argument("--questions", required=True, help="답한 판별 질문의 수")
    ap.add_argument("--date", default=None, help="승인한 날(YYYY-MM-DD). 주지 않으면 오늘")
    a = ap.parse_args(argv)
    date = a.date if a.date is not None else datetime.date.today().isoformat()
    try:
        path, digest = approve(a.feature, a.by, a.questions, date)
    except Refused as e:
        print(str(e) if str(e).startswith("오류: ") else f"오류: {e}", file=sys.stderr)
        print("승인 기록을 쓰지 않았습니다.", file=sys.stderr)
        return 2
    print(f"승인 기록을 썼습니다: {syntax.rel(path)} (해시 {digest}, 승인한 사람 {a.by}, 날짜 {date}, "
          f"답한 질문 {a.questions})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
