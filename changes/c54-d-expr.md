작업: C-54 라
제목: goethe 2 2단계의 라. 식과 조건
약화: `count of`를 단위가 붙은 수와 더하고 빼고 견줄 때 `as` 없이 상대의 단위를 받으므로, 횟수를 금액 같은 양과 잘못 견준 문장을 단위 검사가 잡지 않는다(평가 반복 5바퀴의 설계 변경 5-3의 (가). 담는 자리, `times`, `divided by`, `remainder of`, `larger of`, `smaller of`, `sum of`에서는 그대로 단위 없는 수)

## 모듈: goethe-lang (끝자리)

goethe 2 2단계의 넷째 단위 라(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 라. 식과 조건)입니다. 통과하던 기존 진술의 판정과 글은 바꾸지 않았습니다(결정 273). 바뀐 것은 지금 오류인 꼴을 받게 한 것(`either … or`, 결정 260의 1, 결정 262, 5-3의 (가))과, 그 오류를 고정한 사례와 시험입니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다. 위에서 넘겨받은 199-5, 13-2의 (가), 14-1의 (가)는 넣지 않았습니다.

#### `either … or`와 괄호 규칙

조건 하나의 자리(문장 전체, `for every`와 `for some`의 본문, 괄호 안, 표의 `when` 칸, 함수의 `when` 갈래, 결정표의 머리, 정의의 본문)에서 `either <묶음> or <묶음>`을 받습니다(10절, 부록의 `cond`). 두 항은 묶음(괄호로 묶은 조건, `not`, 부름)이고 정확히 둘입니다. 셋은 `either (A) or (either (B) or (C))`처럼 겹쳐 씁니다. 평가는 `and`처럼 앞쪽이 참이면 뒤쪽을 보지 않습니다. 괄호의 오류는 `expr-syntax`의 새 부분 셋입니다. 두 항이 묶음이 아니면 `either-atom`("괄호가 필요함. either … or 의 두 항은 괄호로 묶은 조건, not, 부름임"), 셋을 잇거나 다른 조건과 `and`로 잇거나 `not`, `whenever`, `exactly when`의 항으로 괄호 없이 쓰면 `either-mix`, 항 자리(`a equals either (b) or (c)`)의 `either`는 `either-form`입니다. 예전의 부분 `not-yet`("either … or 는 아직 받지 않는 꼴임")은 지웠습니다. `either` 없는 `or`는 지금처럼 "해석되지 않은 부분이 남음"이고, 이름으로 쓴 `either`(묶은 변수, `either(x: …)` 호출)와 1단계 꼴은 그대로이고, 이름이 `either`인 묶은 변수나 매개변수가 있어도 `either <묶음> or <묶음>`은 `either … or`입니다.

#### 예·아니오를 내는 부름의 `equals yes`, `equals no`(결정 260의 1, 3)

결과 타입이 `yes or no`인 정의, 함수, 결정표의 부름에 `equals yes`, `equals no`를 붙인 조건을 받습니다. 가장 좁게 부름 그 자체가 왼쪽일 때만입니다. 결정표에서 부름을 머리에 둔 열의 칸에 `equals yes`, `equals no`를 적는 꼴도 이로써 통과하고, 칸에 `yes`, `no`만 적는 꼴은 지금처럼 `decision-form`입니다(글은 `equals yes` 칸을 안내하게 고침). 쪽을 바꾼 꼴(`yes equals <부름>`)과 `<부름> is not yes`, `<부름> is not no`는 지금처럼 오류이고, 글은 `expr-kind`의 새 부분 `yesno-call`("예·아니오를 내는 부름은 '<부름> equals yes' 나 '<부름> equals no' 로만 견줍니다(결정 260)")입니다. 예·아니오 값끼리의 견주기와 예·아니오의 상수는 지금처럼 결정 161의 글과 `condition`입니다. 부름끼리의 견주기(결정 275)와 맨 부름(바까지)은 그대로입니다.

#### 엔티티 타입의 필드를 거치는 경로(결정 262)

읽는 자리(표의 칸, 문장, 효과의 값)에서 다른 엔티티를 가리키는 필드 뒤의 `.필드` 한 겹(`booking.room.taken`)을 그 인스턴스의 필드로 읽습니다. 가리키는 인스턴스가 범위에 없으면(목록의 항목의 참조) `unknown-instance`입니다. 가장 좁게 두 겹(`booking.room.wing.open`), 갱신의 대상(효과의 대상과 그 안의 조회의 열쇠), 어휘의 정의의 본문(정의는 인자로 받은 개체의 필드만 읽음, 결정 103)은 지금처럼 평가의 `unknown-field`(꼴 `path`)이고, `examples`의 `expect`는 지금처럼 읽을 때의 `example-expect`입니다. 다른 `unknown-field`도 판정은 그대로이고, 글은 둘이 바뀝니다. 두 겹은 이제 둘째 겹을 짚고(`booking.room.wing`의 값에 `.open`을 붙이지 못함. 고치기 전에는 첫 겹 `wing`을 짚음), 참조 필드 뒤의 없는 필드(`booking.room.zzz`)는 꼴 `path`의 안내 없이 "알 수 없는 필드: zzz"입니다(가리키는 엔티티에서 찾으므로).

#### `count of`의 단위(5-3의 (가))

`count of`는 `+`, `-`, 견주기(`between … inclusive` 포함)에서 리터럴처럼 상대의 단위를 받습니다(위 약화). 담는 자리, `times`, `divided by`, `remainder of`, `larger of`, `smaller of`, `sum of`에서는 지금처럼 단위 없는 수입니다.

#### 문서와 시험

- `docs/guide-ai.md`의 §5(조건식의 문법의 `either`와 경로, 괄호 규칙과 경로의 문단, 단위의 표의 `count of`, `or`와 `either`의 줄과 `either`와 `not`의 표준형)와 §10(뒤 단계의 구문에서 `either … or`를 뺌)을 고쳤습니다. 표준형(발견 23의 나머지)은 글로만 적었습니다. 줄 수와 굵은 글, 느슨한 목록은 그대로입니다.
- 제안 문서의 17.3의 라의 덧붙임과 부록의 덧붙임(경로, 결정표의 머리, 리터럴의 단위, 예·아니오 값)을 고쳤습니다. 머리의 상태 줄은 고치지 않았습니다.
- 새 시험 `tests/test_c54_expr.py`(40개)와 적합성 사례 8개(`c54-expr-*`), 고정 자료 `tests/fixtures/c54/expr/`를 더했습니다. 기대 출력이 바뀐 기존 사례는 둘입니다. `c40-expr-either`는 괄호로 묶은 줄을 받고 묶지 않은 줄의 글이 바뀌며(종료 코드 2 그대로), `c49-json-field-path`는 한 겹이라 통과합니다(종료 코드 2에서 0). 기존 시험은 `test_c40_review_fixes.py`, `test_c49_review_fixes.py`, `test_c54_decision.py`, `test_c56_review_fixes.py`, `test_c37_expr.py`의 그 자리를 고쳤습니다(`tests/README.md`의 그 절).

## 모듈: goethe-playground (끝자리)

C-54 라의 검사기와 고친 `goethe-lang/docs/guide-ai.md`로 `site/`를 다시 찍었습니다.
