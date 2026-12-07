작업: C-43
제목: 평가 반복 3바퀴의 반영
약화: 없음
상태: C-43 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-06에 정한 평가 반복의 셋째 바퀴(`main`의 `a4d00f9`. 평가는 프로젝트 세션)의 반영입니다. C-37 라(PR #172)가 병합된 `main`의 `b358722` 위에서 했고, 발견마다 그 커밋에서 먼저 다시 낸 뒤에 고쳤습니다. 문법과 의미는 다르게 정하지 않았습니다. 고친 것마다 시험(`tests/test_c43_review_fixes.py`)이나 적합성 사례(`c43-` 아홉)를 더했고, 둘 다 `b358722`의 사본에서 실패하는 것을 먼저 보았습니다(예시 셋의 사례는 새 파일이라 그 사본에서도 통과). 기존 적합성 사례의 기대 출력은 바뀌지 않았습니다. 짧은 기록은 `docs/reviews/2026-12-07-review-loop-3.md`입니다.

- 오류 2: 어휘의 다른 선언이 `yes`나 `no`를 값 이름으로 쓰면(`type Answer is one of yes, no`) 바르게 쓴 `machine.lit equals yes`가 `expr-kind` 오류였습니다. 예·아니오 값의 오른쪽(`equals`의 오른쪽)에 온 맨 이름 `yes`, `no`는 같은 이름의 열거 값보다 먼저 예·아니오의 값으로 읽습니다(결정 161의 1). 같은 까닭으로 막혔던 이웃 둘(`does`의 `becomes yes`, 예·아니오 타입의 사건 값)도 고쳤습니다. 열거 타입의 자리의 `yes`는 지금처럼 그 열거의 값이고, 묶인 변수와, 결정 186이 막는 인스턴스 이름과 매개변수 없는 정의의 이름은 그대로입니다.
- 오류 6: `observes`의 `emitted : none`(과 `nothing`)이 사건 이름으로 읽혀 "송신 사건 none 을(를) 내보내는 행이 없습니다"였습니다. 받지 않는 것은 그대로이고, 새 코드 `emitted-none`이 그 줄을 빼라고 알립니다(옛 꼴도 같음). `docs/guide-ai.md` 4절과 치트북의 `observes` 행에 한 문장씩 더했습니다.
- 오류 7: `whenever (A) and (B): …`가 "':' 가 필요함"이라고만 했습니다. 판정(`expr-syntax`)은 그대로이고, 괄호를 한 겹 더 둘러 `whenever ((A) and (B)): C`나 `whenever A: ((B) and (C))`로 쓰라고 알립니다. 결과 쪽의 `and`(예전에는 "해석되지 않은 부분이 남음")도 같은 안내입니다.
- 멈춤 가(PR #172가 넘긴 것): `sum of … for x in <수>`처럼 모음이 아닌 것을 돌면 탐색이 TypeError로 멈췄습니다. 새 꼴은 읽을 때 `expr-kind`("… 은(는) 모음이 아닙니다")이고 `for every`, `for some`의 `in`도 같습니다. 옛 꼴은 판정을 읽을 때로 당기지 않고(결정 140), 탐색이 그 식을 평가할 때 새 코드 `not-collection` 오류 한 줄입니다.
- 멈춤 다(PR #172가 넘긴 것): `test --impl`에서 구현이 사건의 값에 목록을 실으면 대조(`impl.compare`)가 TypeError로 멈췄습니다. 멈추지 않고 불일치로 보고합니다. 같은 자리의 이웃 셋(사건 대신 수 하나나 빈 값을 내보냄, `observe()`가 사전이 아닌 값을 돌려줌)도 불일치로 보고합니다(예전에는 TypeError, IndexError, AttributeError).
- 문서(오류 3, 4, 5, 7): 제안 문서 `docs/proposals/goethe-2-core-grammar.md`의 17.2에 할 일 13(`does`와 내보낸 값의 변이 연산자. 라가 넣은 결정 171, 172, 183, 184, 187의 변이 말고는 사의 몫)을 더하고 단위 표의 사와 16.3의 표 아래에 적었습니다. 머리의 "고치지 않은 것"에 C-42의 PR(결정 161~167)과 C-37 라의 PR(결정 168~187)을, 15절의 표에 행 넷(결정 150, 161~167)을, 12절의 전수 표에 결정 150을, 부록의 덧붙임에 넷을 더했습니다. 10절의 괄호 규칙에 `whenever`의 한 문장을 더했습니다. 13절과 17.2의 완료 조건이 새 예시 자리를 가리킵니다.
- 예시(오류 5): `docs/proposals/goethe-2-examples/`에 1단계 꼴의 카운터(`counter/`), 신호등(`light/`), 번호표(`dispenser/`)와 그 README를 넣었습니다. 카운터와 신호등은 `c37-table-counter`, `c37-table-light`의 시험 자료를 옮겼고, 번호표는 `reactions` 표입니다. 번호표의 2행 `when`은 명세의 `dispenser.upcoming equals 3`이 아니라 1행의 부정 `not (dispenser.upcoming less than 3)`입니다(1단계의 `when` 갈래는 한쪽이 다른 쪽의 `not`인 짝만 받음). 셋 모두 `check`를 통과하고 적합성 사례 `c43-example-*`가 지킵니다. `docs/decisions.md`의 폴더 표에 그 자리를 적었습니다.
- `docs/guide-ai.md` §8의 진단표를 다시 만들었고(`emitted-none`, `not-collection`), `tests/README.md`에 이 작업의 절을 더했습니다.

이번 바퀴의 발견 가운데 닫힌 것은 오류 1(C-37 라의 결정 181), 2, 3, 4, 5, 6, 7과 멈춤 가, 다입니다. 열린 것은 다음과 같습니다.

- 오류 8(`diff`의 같은 글 두 줄)은 C-37 사로 넘겼습니다.
- 소유자가 정하지 않은 것: 열거 값의 이름으로 `yes`, `no`를 막을지, 멈춤 나(grammar 2 어휘의 효과의 양에 쓴 없는 이름이 탐색에 가서야 "알 수 없는 이름"이 됨). 둘 다 그 PR의 남은 질문에 권고와 함께 적었습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-43에 맞춰 `site/`를 다시 찍었습니다(검사기 패키지의 `numeric.py`, `closure.py`, `syntax.py`, `expr.py`, `model.py`, `impl.py`, `registry.py`가 바뀌어 엔진 사본이 바뀌고, `guide-ai.md`의 4절 한 줄과 §8의 진단표, 치트북의 `observes` 행이 바뀜).

## 문서: goethe-lang/docs/work/claude-code.md

상태 표에 C-43(평가 반복 3바퀴의 반영)의 행을 두고 §4에 그 절을 더했다. §5.3에 C-43의 행을 두고 §5.5의 단계 0을 C-25~C-43으로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표에서 단계 0의 작업 열을 C-25~C-43으로 고쳤다.
