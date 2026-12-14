# -*- coding: utf-8 -*-
"""Goethe 참조 엔진의 본체. prototype/goethe.py 가 cli.main 을 부른다.

모듈마다 한 가지 일을 한다. 아래 순서는 의존의 순서다(위의 모듈은 아래의 모듈을 부르지 않는다).

  registry   진단 레지스트리: 모든 진단의 코드, 문안 틀, 할 일과 금지된 수리
  errors     검사기의 오류 두 가지(레지스트리의 코드로 만든다)
  result     명령 결과의 꼴(--json 이 찍는 것)과 그 공통 부분
  expr       조건식의 구문: 토큰과 파서(옛 꼴과 새 꼴 grammar: 2)
  ir         구문이 만드는 자료형(어휘, 기능, 범위)과 식 트리의 모양
  numeric    새 꼴의 수: 호출 인자의 이름, 단위, 리터럴 0 으로 나눔, 담는 자리와 나누는 수의 근거(C-37 나)
  syntax     어휘·범위·기능 파일을 읽어 IR 로
  core       핵심 꼴: 생애 주기 표의 행과 어휘의 효과를 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)로 펼친다
  model      진술의 실행 의미: 식의 평가와 사건 하나의 전이
  fmt        사건, 시나리오, 전이를 사람이 읽는 글로
  closure    닫힘 검사(정적)
  lint       조용히 받던 입력의 경고, 범위에 없는 주문을 가리키는 예시(명령은 이것의 load 로 읽는다)
  explore    유한 범위 탐색
  ledger     증거 장부와 승인 기록(<기능>.approval)을 읽고 쓰고, 진술과 승인의 해시를 계산한다
  check      명령 check
  questions  변이와 판별 질문(명령 questions), 비활성 문장, 두 진술이 갈리는 가장 짧은 시나리오
  diff       의미 diff(명령 diff)
  monitor    로그 감시(명령 monitor)
  adapter    어댑터 프로토콜 jsonl 2(C-18): Python 이 아닌 구현의 프로그램과 기록 형식 2판의 줄을 주고받는다.
             내보낸 사건의 줄은 monitor 처럼 읽는다
  impl       구현 대조(명령 test). 구현은 implhost 의 별도 프로세스(Python 클래스)나 adapter 의 프로그램에서 돌리고
             그 출력만 견준다
  implhost   구현을 불러 돌리는 별도 프로세스의 스크립트. 패키지의 다른 모듈을 가져오지 않는다
  evidence   감사(명령 audit). 장부의 기계 증거를 check, monitor 로 다시 만들고 test 는 별도 프로세스로 다시 돌린다
  cli        명령줄 인자를 해석해 명령 이름을 위 모듈의 run_X(결과 만들기)와 print_X(찍기)에 잇고, --json 을 처리한다.
             같은 인터프리터의 입구 run(argv, progress)·render(결과)·main(argv) 도 여기에 있다(goethe.py 가 내보낸다)
"""
