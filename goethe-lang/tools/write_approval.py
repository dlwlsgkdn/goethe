# -*- coding: utf-8 -*-
"""승인 기록 명령(결정 127, 141). 소유자만 돌린다.

  cd goethe-lang
  python3 tools/write_approval.py <기능, 함수, 결정표 파일> --by <승인한 사람> --questions <답한 판별 질문의 수> [--date YYYY-MM-DD]

기능 파일 옆에 승인 기록 <기능>.approval 을 지금 해시로 쓴다. 해시는 감사(audit)가 견주는 것과 같다
(ledger.approval_hash: 0열의 approved:/unapproved 줄을 뺀 진술과 어휘, 기능과 같은 폴더의 small.world).
함수 파일과 결정표 파일에도 같게 쓴다(결정 316, C-60). 그 단위가 부르는 함수와 결정표의 파일도 해시에 든다.
있던 기록은 새 기록으로 바꾼다(다시 승인).

이 명령은 사람이 승인을 적는 자리다. Claude Code 세션과 AI 작업자는 이 명령을 돌리지 않는다
(docs/guide-ai.md §8의 금지된 수리 write-approval). 세션의 시험은 임시 폴더의 사본에서만 돌린다.

쓰지 않고 멈추는 경우(종료 코드 2, 기록을 건드리지 않음):
  - 기능, 어휘, 범위를 읽지 못하거나 오류가 있다(검사기가 받지 않는 진술은 승인할 수 없다). check 가 읽을 때 보는 것
    (예시와 범위가 가리키는 주문과 재고)도 본다.
  - 기능 파일에 0열의 approved 줄이 없다(감사는 승인되지 않은 기능의 기록을 읽지 않는다).
  - --by, --questions, --date 의 값이 기록의 꼴(ledger.approval_load)에 맞지 않는다. 기록을 읽을 때 '--' 뒤는 주석으로
    지워지므로 --by 에 '--' 를 쓰지 않는다.
  - 기능과 같은 폴더에 small.world 가 없다(승인이 묶일 범위가 없다).
  - 승인 기록의 자리(<기능>.approval)가 폴더이거나, 그 밖의 까닭으로 기록 파일을 쓰지 못한다.
"""
import argparse
import contextlib
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "prototype"))

from goethe_lang import function, ledger, lint, syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402

HEAD = "# 사람이 쓰는 승인 기록. 검사기는 이 파일을 쓰지 않는다"


class Refused(Exception):
    pass


def record_text(by, date, questions, digest):
    return f"{HEAD}\napproved by: {by}\ndate: {date}\nquestions: {questions}\nhash: {digest}\n"


def check_values(by, questions, date):
    if not by or by != by.strip() or "\n" in by or "\r" in by:
        raise Refused("--by 는 앞뒤 빈칸 없는 한 줄의 이름이어야 합니다")
    if "--" in by:      # 기록을 읽을 때(syntax.read_lines) '--' 뒤는 주석이라 쓴 이름과 감사가 읽는 이름이 달라진다
        raise Refused("--by 에는 '--' 를 쓰지 않습니다. 승인 기록을 읽을 때 '--' 뒤는 주석으로 지워집니다")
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
    try:        # check 가 읽을 때와 같다(check.run_check): 읽기, 범위의 재고, 예시의 주문
        if function.is_unit(feature):       # 함수와 결정표(C-60). 읽는 것이 check 와 같다(function.examine)
            feat, _ = function.load(feature, world)
            vocab, called = feat.vocab, function.unit_calls(feat)
        else:
            vocab, feat, scope, _ = lint.load(feature)
            lint.check_world_stocks(scope, vocab, feat)
            lint.check_example_orders(feat, scope)
            called = None
    except GoetheError as e:
        raise Refused("\n".join(f"오류: {d.message}" for d in e.diagnostics)) from None
    if not feat.approval.startswith("approved"):
        raise Refused(f"{syntax.rel(feature)} 에 0열의 approved 줄이 없습니다(지금: {feat.approval}). "
                      "승인 줄을 먼저 적습니다")
    digest = ledger.approval_hash(feat, vocab, ledger.approval_world(feature, world), called)
    path = ledger.approval_path(feature)
    if os.path.isdir(path):
        raise Refused(f"승인 기록의 자리 {syntax.rel(path)} 이(가) 파일이 아니라 폴더입니다")
    try:
        write_atomic(path, record_text(by, date, questions, digest))
    except OSError as e:        # write_atomic 은 임시 파일을 지우고, 있던 기록은 바꾸지 않은 채 남는다
        raise Refused(f"승인 기록 {syntax.rel(path)} 을(를) 쓰지 못했습니다: {e.strerror or e}") from None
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
                                 description="기능, 함수, 결정표 파일의 승인 기록(파일 이름의 .goethe 를 .approval 로 "
                                             "바꾼 파일)을 지금 해시로 쓴다. 소유자만 돌린다.")
    ap.add_argument("feature", help="기능, 함수, 결정표 파일(.goethe)")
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
