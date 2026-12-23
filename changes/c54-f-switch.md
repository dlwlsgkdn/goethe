작업: C-54 바
제목: goethe 2 2단계의 바. 전환
약화: 없음
상태: C-54 완료

## 모듈: goethe-lang (가운데)

goethe 2 2단계의 마지막 단위 바(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 바. 전환)입니다. 2단계의 옛 꼴 셋이 오류가 되었고, 저장소의 새 꼴(`grammar: 2`) 진술을 옮겼습니다. 앞 단위들이 미룬 출력도 함께 넣었습니다(결정 317). 옛 꼴 셋을 쓴 진술은 이 버전에서 읽지 못합니다.

#### 오류가 된 옛 꼴

- **맨 부름**(결정 260의 2): 결과 타입이 `yes or no`인 정의, 함수, 결정표의 부름을 조건으로 쓸 때는 `<부름> equals yes`나 `<부름> equals no`로 적습니다. `when fits(…)`, `not fits(…)`처럼 부름만 적으면 `expr-kind`입니다. 정의의 본문, 함수의 `gives` 값, 결정표의 `result` 칸에서도 같습니다. 부름끼리의 견주기(결정 275)와 결정표 머리의 부름 열(결정 302)은 그대로 받습니다.
- **값의 이름**(결정 261): 기능이 `received`에 적은 사건의 값의 이름이 표의 행에서 문법이 낱말로 읽는 것(`by`, `of`, `in`, `to` 따위)이면 `event-value`입니다. 어휘의 그 사건 줄에서 알립니다.
- **`policy` 절**: `none`만 적어도 `policy-unsupported`입니다. 기능의 절은 `examples`를 뺀 일곱입니다.
- 조건이 아닌 값을 조건의 자리에 쓴 오류(`expr-kind`)의 글이 `either … or`도 알려 줍니다(PR #205의 남은 질문 10).

#### 옮긴 것

- `prototype/`, `tests/fixtures/`, `docs/language/examples/`, `docs/proposals/goethe-2-examples/`의 새 꼴 진술에서 `policy` 절을 지우고 맨 부름에 `equals yes`나 `equals no`를 붙였습니다. 받는 사건 다섯의 값의 이름 `by`는 `customer`로 바꿨습니다(좌석 시험 자료의 `Book`과 `Cancel`, 극장 예시의 `Hold`, `Confirm`, `Release`. 결정 128의 절차로 소유자가 PR의 표를 확인합니다). 표지 없는 옛 꼴의 연구 자료는 옮기지 않았습니다.
- 옮긴 진술마다 옮기기 전과 뒤의 의미 `diff`, `check`와 `test`의 결과, 질문 수를 견준 것은 PR 본문에 있습니다. 진술의 글이 바뀌어 승인 기록 셋(`prototype/place_order.approval`, `tests/fixtures/c20_approved.approval`, `docs/language/examples/ch13/share_basket.approval`)이 낡았습니다. 기록은 고치지 않았고, 소유자가 돌릴 명령도 PR 본문에 있습니다.
- 이전 도구(`tools/migrate_stage1.py`)가 옛 꼴을 옮길 때 예·아니오를 내는 정의의 맨 부름에 `equals yes`나 `equals no`를 붙이고 `policy` 절을 지웁니다. 절 안의 주석은 남깁니다.

#### 앞 단위들이 미룬 것(결정 317)

- `questions`가 갈래 둘인 구문 짝(`G`와 그 부정)에서도 경계를 한 자리 옮긴 변이를 만듭니다. 그런 칸이 있는 기능은 질문이 늘 수 있습니다.
- 기능의 `audit`이 셋을 더 적습니다. `impossible` 행이 근거로 든 문장의 글, 표의 조건에 적은 경계의 양쪽 값에 탐색이 닿았는지(`경계`), 리터럴과 견준 비교만으로 된 갈래가 선언된 전체에서도 저마다 하나에 맞는다는 것입니다. `--json`에서는 `reliance.impossible`, `reliance.edges`, `reliance.branches[].whole`입니다. 셋 다 보고이고 판정은 바꾸지 않습니다. 선언된 전체를 볼 때 생애 주기의 상태는 그 행들이 선 칸의 상태만 넣습니다. 전에는 그 칸에 올 수 없는 상태나, 짝인 `impossible` 행이 맡은 칸의 값을 빈틈이나 겹침의 예로 들 수 있었습니다.
- 기능의 `diff`가 부른 함수나 결정표 파일의 내용이 바뀐 것을 `called-changed`로 적습니다. 종료 코드는 그대로입니다. 그 파일의 승인 줄만 바뀐 것은 기능의 승인과 상관없어 적지 않으며, 함수와 결정표의 `diff`도 이제 적지 않습니다.
- 손으로 쓴 횟수의 `is one of`에도 포화의 주의를 냅니다. 멈춘 수가 목록과 맞거나 어긋나 거짓 통과가 날 수 있는 꼴만입니다.

#### 문서와 시험

- 소유자가 2026-12-23에 답한 것과 이 단위의 지시를 결정 312~317에 적었습니다. `docs/guide-ai.md`, 제안 문서, 언어 안내서, `README.md`, `docs/cheatsheet.md`의 경로의 글 한 칸, `docs/guide-human.md` 5장이 `place_order.goethe`에서 옮긴 행 하나를 고쳤습니다.
- 새 시험 `tests/test_c54_switch.py`, 새 적합성 사례 `c54-switch-*`, 고정 자료 `tests/fixtures/c54/switch/`를 더했습니다. 기대 출력이 바뀐 기존 사례와 그 이유는 PR 본문의 표에 있습니다. `prototype/demo_output.txt`의 9단계는 승인이 낡아 `오류` 한 줄이 늘었습니다.

## 모듈: goethe-playground (끝자리)

C-54 바(goethe 2 2단계의 전환)의 검사기와 옮긴 진술로 `site/`를 다시 찍었습니다. 결정 274의 범위에서 틀과 연구 자료의 새 꼴 진술을 옮기고(`policy` 절 삭제, 맨 부름에 `equals yes`나 `equals no`), 검사 통과에 필요한 조판 파일(`press/typeset.py`, `press/build.py`, `press/test_press.py`, `manuscript/`의 지시서 셋, 틀 `booking`의 카드)만 고쳤습니다. 잘못된 입력 97종의 생성기(`research/bad-inputs-97/robust.py`)는 여덟 사례가 찾는 글을 같은 뜻의 새 글로 바꿨습니다. `when` 칸이 길어져 주문 접수 표의 칸 폭의 합은 937px에서 1014px가 되었습니다(판면은 뒤의 PG 작업이 정함. 결정 230). 책과 치트북의 가르치는 글은 그대로입니다. 도판 3-1은 원고의 절 표에 아직 있는 `policy` 행을 건너뜁니다(`manuscript/imposition.json`의 `gone`).
