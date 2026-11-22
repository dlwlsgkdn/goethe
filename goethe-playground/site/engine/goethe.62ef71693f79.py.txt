#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Goethe 프로토타입 검사기.

설계안의 일부를 실제로 돌려 보기 위한 최소 구현이다. 표준 라이브러리만 쓴다.
이 파일은 명령줄의 인자를 해석해 같은 폴더의 goethe_lang 패키지에 넘긴다. 검사는 모두 그 패키지가 한다.

  check      닫힘 검사, 유한 범위 탐색, 불변식, 행별 시나리오, 예시
  test       구현을 진술과 대조 (전수 전이 대조 + 무작위 실행)
  questions  진술의 변이를 만들어 판별 질문 생성
  diff       두 진술의 의미 차이
  monitor    사건 로그를 진술과 대조하고 가정과 기한을 감시
  audit      문장별 요구 증거와 달성 증거, 신뢰 목록

모든 명령에 --json 을 주면 같은 결과를 사람이 읽는 글 대신 JSON 으로 찍는다(goethe_lang/result.py).
"""
import argparse
import sys

from goethe_lang import cli
from goethe_lang.explore import MAX_STATES
# goethe-playground 의 press/runner.py 가 goethe.load 와 goethe.mutants 를 부른다.
from goethe_lang.questions import mutants  # noqa: F401
from goethe_lang.syntax import load  # noqa: F401


def main():
    ap = argparse.ArgumentParser(description="Goethe 프로토타입 검사기")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "questions", "audit"):
        p = sub.add_parser(name)
        p.add_argument("feature")
        p.add_argument("--world")
    p = sub.add_parser("test")
    p.add_argument("feature")
    p.add_argument("--impl", required=True)
    p.add_argument("--world")
    p.add_argument("--walks", type=int, default=2000)
    p.add_argument("--length", type=int, default=30)
    p.add_argument("--seed", type=int, default=0)
    p = sub.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--world")
    p = sub.add_parser("monitor")
    p.add_argument("feature")
    p.add_argument("log")
    p.add_argument("--world")
    for p in sub.choices.values():
        p.add_argument("--json", action="store_true",
                       help="결과를 사람이 읽는 글 대신 JSON 으로 찍습니다. 종료 코드는 같습니다")
    for name in ("check", "test", "questions", "diff"):
        sub.choices[name].add_argument(
            "--max-states", type=int, default=MAX_STATES,
            help="탐색할 상태의 상한. 여기에 걸리면 통과가 아니라 실패로 처리합니다")
    args = ap.parse_args()
    return cli.run(args)


if __name__ == "__main__":
    sys.exit(main())
