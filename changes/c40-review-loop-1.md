작업: C-40
제목: 평가 반복 1바퀴의 반영
약화: 없음
상태: C-40 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-06에 정한 평가 반복의 첫 바퀴(goethe-lang 0.2.31, `main`의 `5b4a7fb`와 PR #167의 브랜치)의 발견 가운데 아홉을 고쳤습니다. 문법과 의미는 바꾸지 않았고, 기존 파일의 판정과 기존 적합성 사례 241개의 기대 출력은 하나도 바뀌지 않았습니다. 고친 것마다 그 오류를 잡는 시험(`tests/test_c40_review_fixes.py`)과 적합성 사례(`c40-*` 넷)를 더했고, 둘 다 고치기 전의 커밋(`157f69a`)에서 실패하는 것을 먼저 보았습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-1.md`입니다.

- 발견 1: 기능 이름이 `uses`로 끝나면(`feature Bonuses uses Commerce`) 첫 줄의 `uses`를 낱말 안에서 찾아 없는 어휘 `uses`를 찾았습니다. 이름 뒤의 `uses`를 먼저 보고 낱말 경계로 찾습니다(`c40-check-uses-suffix`).
- 발견 2~4와 그 이웃: 검사기가 오류 대신 내부 오류(Traceback)를 내던 넷을 읽을 때 오류 한 줄로 막았습니다. opaque 가정의 `if broken: emit`(사건 이름 없음)은 `broken-action`, 옛 꼴의 정의 아래 `since`만 있는 줄은 `define-form`, `event`로 시작하지만 꼴이 틀린 머리(`eventually …`, `eventRefundTimeout(…)`, `event (refund)`)는 새 코드 `event-form`, 이름이 없는 `vocabulary` 줄은 새 코드 `vocabulary-form`입니다. 마지막 것은 어휘·가정·범위의 줄을 변이로 훑어 찾았습니다(`c40-reading-errors`, `c40-json-reading-errors`). 읽을 때 막으므로 같은 파일을 읽는 다른 명령(`monitor`, `questions`, `audit`)도 같은 오류를 냅니다(opaque의 이름 없는 `emit`은 그 명령들에서는 죽지 않고 지나갔습니다). opaque 가정의 `if broken`에서 그 밖의 낱말은 지금처럼 해석하지 않습니다. 머리만 있는 `event` 줄 하나는 막지 않았습니다(아래 열린 것).
- 발견 10: 새 꼴의 `either (A) or (B)`를 호출로 읽어 "인자에 이름이 필요함"이라고 안내하던 것을, 지금처럼 받지 않되 "either … or 는 아직 받지 않는 꼴임"으로 알립니다(`expr-syntax`의 새 조각 `not-yet`, `c40-expr-either`). 이미 받지 않던 식의 안내만 바꾸므로, `either`와 `or`를 이름으로 쓴 식처럼 받던 식은 그대로 받습니다.
- 발견 5~8(문서): `docs/guide-human.md` §4의 머리 문장을 아래 표의 `always` 두 행에 맞췄고(뜻은 쓰인 자리가 같을 때 하나), 제안 문서 `docs/proposals/goethe-2-core-grammar.md`에서 8절 `Vend`의 `I1`, `I2`에 9절 `audit` 예와 맞는 `requires checked, tested`를 더했으며, 레코드와 글을 쓰는 쿠폰 할인과 FizzBuzz(와 7절 표의 두 실수의 사례)를 15절 표와 17.3의 2단계에서 4단계(17.5)로 옮기고 2단계에는 덧셈, 나눗셈, 온도 변환을 두었고, 12절의 경계 보고 예가 `shop_small`이 열거하지 않는 범위의 본보기라고 한 줄로 적었습니다.
- `docs/guide-ai.md` §8의 진단표를 다시 만들었습니다(`entity-form` 행에 `event-form`, `vocabulary-form`).
- `tests/README.md`에 이 작업의 절(사례 표와 고치기 전의 결과)을 더했습니다.

평가의 실험을 다시 돌린 결과, 닫힌 발견은 1~8과 10입니다. 열린 것은 넷입니다.

- 발견 9(새 꼴에서 어휘 효과의 `increases by`/`decreases by` 양이 타입 한계를 넘을 수 있어도 근거 없이 지나가고, `since guard`를 쓰면 `always` 행에서 `since-guard` 오류가 남. C-37 나의 근거 판정과 부딪힘)와 발견 11(타입 한계는 음수를 받지만 식과 범위에 음수 리터럴의 꼴이 없음)은 설계 변경으로 옮겨 소유자의 답을 기다립니다.
- 소유자의 답을 기다리는 설계 변경 다섯: 음수 리터럴의 꼴, 범위에서 받은 사건의 예-아니요 값을 여는 꼴, 거절하는 함수의 `always`에서 `result`의 뜻, `when` 칸의 `always`와 결정표의 `any`, 근거 규칙의 문장과 효과의 근거를 적는 꼴.
- 같은 꼴 가운데 머리만 있는 `event` 줄: goethe-playground의 `press/test_press.py`가 이 멈춤으로 "검사기가 어휘를 읽다가 멈췄습니다"를 보고, C 작업은 생성물 `site/` 말고는 playground를 고치지 않으므로 남겼습니다. 그 시험의 본보기가 바뀌면 한 줄로 막을 수 있고, 어느 길로 갈지는 소유자의 답을 기다립니다.
- 변이로 훑다 찾은 다른 꼴의 내부 오류 하나: 옛 꼴에서 타입이 없는 필드나 타입이 맞지 않는 식(`is available(stock) at least line`)이 탐색의 값 계산(`model.ev`)에서 TypeError를 냅니다. 옛 꼴의 식에 타입 규칙을 정해야 고칠 수 있어 고치지 않았습니다.

## 모듈: goethe-playground (끝자리)

`site/`를 다시 찍었습니다(goethe-lang의 C-40. 검사기 패키지의 `syntax.py`, `registry.py`, `expr.py`가 바뀌어 엔진 사본이 바뀌고, `guide-human.md` §4의 머리 문장과 `guide-ai.md` §8의 진단표가 바뀜).

## 문서: goethe-lang/docs/work/claude-code.md

상태 표에 C-40(평가 반복 1바퀴의 반영)의 행을 두고 §4에 그 절을 더했다. §5.3에 C-40의 행을 두고 §5.5의 단계 0을 C-25~C-40으로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표에서 단계 0의 작업 열을 C-25~C-40으로 고쳤다.
