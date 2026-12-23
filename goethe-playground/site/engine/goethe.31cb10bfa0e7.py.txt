#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Goethe 프로토타입 검사기.

설계안의 일부를 실제로 돌려 보기 위한 최소 구현이다. 표준 라이브러리만 쓴다.
이 파일은 같은 폴더의 goethe_lang 패키지를 부른다. 인자의 해석과 검사는 모두 그 패키지가 한다.

  check      닫힘 검사, 유한 범위 탐색, 불변식, 행별 시나리오, 예시
  test       구현을 진술과 대조 (전수 전이 대조 + 무작위 실행)
  questions  진술의 변이를 만들어 판별 질문 생성
  diff       두 진술의 의미 차이
  monitor    사건 로그를 진술과 대조하고 가정과 기한을 감시
  audit      문장별 요구 증거와 달성 증거, 이 단위가 기대는 것
  expand     표의 행과 갈래를 펼친 꼴(조건, 갱신 묶음, 내보냄, 다음 상태)
  fmt        식을 한 꼴로 쓴 진술의 글. 파일은 고치지 않는다

모든 명령에 --json 을 주면 같은 결과를 사람이 읽는 글 대신 JSON 으로 찍는다(goethe_lang/result.py).

같은 인터프리터에서 부를 때(goethe-playground):
  goethe.run(argv, progress=None)  결과를 돌려준다. 아무것도 찍지 않고 어떤 예외도 밖으로 내지 않는다
  goethe.render(결과)              CLI 가 표준 출력에 찍는 것과 같은 글
  goethe.main(argv=None)           명령줄. 종료 코드를 돌려준다
"""
import sys

# 명령줄(main)과, goethe-playground 가 같은 인터프리터에서 부르는 입구(run, render)는 goethe_lang/cli.py 에 있다.
from goethe_lang.cli import main, render, run  # noqa: F401
# goethe-playground 의 press/runner.py 가 goethe.load 와 goethe.mutants 를 부르고, 조판기가 load 의 속성을 읽는다.
from goethe_lang.questions import mutants  # noqa: F401
from goethe_lang.syntax import load  # noqa: F401


if __name__ == "__main__":
    sys.exit(main())
