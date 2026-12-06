작업: C-41
제목: 평가 반복 2바퀴의 반영 가운데 문서
약화: 없음
상태: C-41 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-06에 정한 평가 반복의 둘째 바퀴(goethe-lang 0.2.31, `main`의 `b53e8cd`. 평가는 프로젝트 세션)의 반영 가운데 문서만 고치는 부분입니다. 검사기, 적합성 사례의 기대 출력, 진술·어휘·범위·예시 파일, 승인 기록은 고치지 않았고, 문법과 의미도 다르게 정하지 않았습니다. 검사기 쪽의 반영은 같은 모듈을 고치는 C-37의 다가 병합된 뒤에 따로 합니다. 고친 발견 셋은 먼저 `b53e8cd`의 사본에서 다시 냈습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-2.md`입니다.

- 발견 3: 치트북 `docs/cheatsheet.md` 11절의 "오류도 `주의`도 없이 넘기는 것" 가운데 두 행을 지금 구현이 하는 대로 고쳤습니다. 어휘의 머리 행은 다섯 낱말로 시작하지 않는 머리(`typo Foo is integer`, `record Line`)와 수 타입의 꼴이 아닌 `type` 머리(`types Foo is integer`)는 버리지만, 머리를 앞 글자로 가르므로 `entity`나 `vocabulary`로 시작하는 머리는 둘째 낱말을 이름으로 읽고(`entityX Foo`는 `entity Foo`), 이름이 없는 그 머리와 꼴이 틀린 `define`·`event` 머리(`definedX foo`, `eventually X(order)`)는 읽지 못한다고 적었습니다. 지시는 `entityX Foo`도 버려진다고 적었지만 다시 내 보니 엔티티 `Foo`로 읽혀서 그렇게 적었습니다. `opaque` 가정의 `if broken` 행은 "해석하지 않습니다"를, `emit`으로 시작하는 낱말 하나뿐인 동작(`emit`, `drop, emit`)만 읽지 못하고 그 밖(`explode loudly`, `emit Nope`)은 받는다고 고쳤습니다.
- 발견 5의 문서 쪽: 제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 할 일 6에 `define`의 고리(자기 자신을 부르거나 서로 부르는 정의)를 쓰이지 않는 정의라도 읽을 때 오류로 막는 일을 더했습니다. 지금 검사기는 새 꼴에서는 쓰이지 않는 고리에도, 옛 꼴에서는 그 정의가 쓰일 때 RecursionError로 멈춥니다. 검사기의 고침은 다 뒤에 합니다.
- 발견 7: 같은 문서 17.2의 1단계 완료 조건을, 8절 자판기의 2행을 1행의 부정(`not ((machine.credit + coin) less than price)`)으로 쓴 판의 통과로 고치고, 8절 전문 그대로(`less than price`와 `at least price`. `G`와 `not G`의 짝이 아님)의 통과는 여러 갈래 조건의 확인이 들어오는 2단계(17.3)의 완료 조건으로 옮겼습니다. 15절의 "옮기는 차례" 표 아래에 그 사정을 한 문단으로 적었습니다. 8절의 예와 문법, 단계에 든 할 일의 자리는 바꾸지 않았습니다.

이 PR로 닫힌 발견은 3과 7이고, 발견 5는 문서 쪽만 닫혔습니다. 셋 모두 고치기 전의 `b53e8cd` 사본에서 다시 낸 것을 고친 글과 견주었습니다. 열린 것은 다음과 같습니다.

- 검사기 쪽이라 다 뒤에 반영할 것: 발견 1(옛 꼴의 머리만 있는 `event` 줄이 AttributeError. 그 전에 goethe-playground의 `test_a_checker_crash_is_a_build_error`의 본보기를 바꿔야 함), 발견 2(옛 꼴에서 타입이 빈 필드와 타입이 맞지 않는 비교가 탐색 중 TypeError), 발견 4(UTF-8이 아닌 파일의 반응이 자리마다 다르고 둘은 UnicodeDecodeError), 발견 5의 검사기 쪽, 발견 6(새 꼴의 식에서 `equals yes`, `equals no`가 "알 수 없는 이름").
- 발견 9("칸"과 "정의"가 문서와 메시지에서 여러 뜻)는 기대 출력이 바뀌므로 C-37의 사와 함께 고칩니다.
- 발견 10~14는 C-37 다의 브랜치에만 있어 다의 PR에서 다시 확인합니다.
- 소유자의 답을 기다리는 설계 변경 다섯: 처음 상태를 범위에 적는지, 조건을 값으로 쓰는 자리, `as`가 붙은 식과 판별 질문, 겹친 선언(발견 8)과 아직 받지 않는 선언을 오류로 올릴지, `test --impl`과 `bound`(발견 13).

이번 바퀴에는 저장소에 넣을 통과 예제가 없습니다. 평가의 예제 14개는 goethe 2 원고 그대로는 `main`에서 모두 쓸 수 없었습니다.

## 모듈: goethe-playground (끝자리)

`site/cheatsheet.html`을 다시 찍었습니다(goethe-lang의 C-41. 원고 `docs/cheatsheet.md` 11절의 두 행이 바뀜).

## 문서: goethe-lang/docs/work/claude-code.md

상태 표에 C-41(평가 반복 2바퀴의 반영 가운데 문서)의 행을 두고 §4에 그 절을 더했다. §5.3에 C-41의 행을 두고 §5.5의 단계 0을 C-25~C-41로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표에서 단계 0의 작업 열을 C-25~C-41로 고쳤다.
