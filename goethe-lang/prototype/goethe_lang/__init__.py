# -*- coding: utf-8 -*-
"""Goethe 참조 엔진의 본체. prototype/goethe.py 가 명령줄 인자를 해석해 cli.run 에 넘긴다.

모듈마다 한 가지 일을 한다. 아래 순서는 의존의 순서다(위의 모듈은 아래의 모듈을 부르지 않는다).

  errors     검사기의 오류 두 가지
  expr       조건식의 구문: 토큰과 파서
  ir         구문이 만드는 자료형(어휘, 기능, 범위)과 식 트리의 모양
  syntax     어휘·범위·기능 파일을 읽어 IR 로
  model      진술의 실행 의미: 식의 평가와 사건 하나의 전이
  fmt        사건, 시나리오, 전이를 사람이 읽는 글로
  closure    닫힘 검사(정적)
  explore    유한 범위 탐색
  evidence   증거 장부와 감사(명령 audit)
  check      명령 check
  impl       구현 대조(명령 test)
  questions  변이와 판별 질문(명령 questions), 두 진술이 갈리는 가장 짧은 시나리오
  diff       의미 diff(명령 diff)
  monitor    로그 감시(명령 monitor)
  cli        명령 이름을 위 모듈의 명령 함수에 잇는다
"""
