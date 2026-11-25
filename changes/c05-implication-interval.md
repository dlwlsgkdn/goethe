작업: C-05
제목: 설계에 있는 구문(whenever, exactly when, between … inclusive)의 구현
약화: 없음
상태: C-05 완료

## 모듈: goethe-lang (끝자리)

`design.md` 6절의 규칙 2·3에 있는 세 구문을 파싱, 평가, 탐색에 넣고, `questions`에 그 변이 연산자 셋을 더했습니다. 뜻, 평가 시점, 쓸 수 있는 자리는 P-02의 결과(`design.md` 6절, `decisions.md`의 결정 62)대로입니다. 이미 설계에 있는 구문이므로 문법 동결(결정 35)의 예외입니다. 예시(`place_order.goethe`, `commerce.goethe`, `small.world`)와 시연(`demo_output.txt`)은 그대로이고, 기존 적합성 사례의 기대 출력은 한 글자도 바뀌지 않았습니다(예시에 세 구문이 없어 새 변이가 생기지 않습니다).

- **세 구문.**
  - `whenever A: B`는 한 방향 함의입니다. A가 거짓이면 참이고, 그때 B를 평가하지 않습니다(`and`처럼). A는 `and`의 단계까지이고, B는 `for every`의 본문처럼 문장 끝까지 갑니다.
  - `A exactly when B`는 양방향 함의입니다. 양쪽 모두 `and`의 단계이고 이어 쓰지 않습니다. 다른 식과 함께 쓰려면 괄호로 묶습니다.
  - `x between A and B inclusive`는 양 끝을 포함하는 구간입니다. 비교의 단계에 있고, 끝은 식입니다(`stock.on_hand` 따위). `inclusive`를 빼면 식 해석 오류(`'inclusive' 가 필요함`)입니다.
  - `sum … where`의 조건은 원래 뒤의 `and`까지 가져갑니다. 그래서 `between`의 아래 끝이나 `exactly when`의 왼쪽에 `sum … where`를 쓰면 괄호로 묶어야 합니다(묶지 않으면 `between`은 `'and' 가 필요함`으로 실패하고, `exactly when`은 `where`의 조건 안에 들어갑니다). `guide-ai.md` 5절에 적었습니다.
  - 식 트리의 새 꼬리표는 `implies`, `iff`, `between`입니다(`ir.py`의 머리말). `between`은 끝마다 포함 여부를 지니는데, 원문의 `between`은 늘 양 끝을 포함하고 한쪽 끝을 뺀 것은 변이만 만듭니다.
- **쓸 수 있는 자리.** `always` 문장, `within` 문장의 조건, `examples`의 `expect`입니다. `lifecycle`의 `when` 칸(`G`와 `not G`의 짝이므로), 어휘의 정의, 사건의 효과에 쓰면 새 진단 `construct-place`("오류", 종료 코드 2)입니다. 괄호 안이나 `sum … where` 안에 써도 같습니다. `guide-ai.md` 8절의 표에 행 `construct-place`를 더했습니다(어휘에 쓰였으면 어휘를 고치지 않고 사람에게 알립니다).
- **포화 주의.** `count of E(x) between A and B inclusive`의 두 끝을 각각 `at least`, `at most`의 비교로 보아, 포화(3) 때문에 답이 달라질 수 있으면 `count-over-cap` 주의를 냅니다(`'between … and 3' 비교`). 끝이 횟수이고 `x`가 수이면(`5 between count of E(o1) and 9 inclusive`) 그 수를 적습니다.
- **변이 연산자 셋**(`questions`). 세 구문을 쓸 수 있는 자리의 문장을 바꿉니다.
  - `converse`: `whenever A: B` → `whenever B: A`
  - `iff`: `whenever A: B` → `A exactly when B`, `A exactly when B` → `whenever A: B`와 `whenever B: A`(변이 둘)
  - `endpoint`: `between`의 아래 끝을 뺀 것과 위 끝을 뺀 것(변이 둘)
  - 대상은 `always I6 의 'whenever'`처럼 적습니다. 한 문장에 같은 구문이 여럿이면 모두에 `1번째`, `2번째`를 붙입니다.
  - 문장을 바꾼 변이는 표의 동작을 바꾸지 않으므로 사람에게 묻는 질문이 되지 않습니다. 바꾼 뜻이 이 범위에서 거짓이면 그 문장 스스로가 기각하고, 참이면 원본과 구별되지 않는 변이로 남습니다. 바꾼 문장 스스로의 기각은 그 문장이 변이를 기각한 것으로 세지 않습니다. 세면 공허한 함의가 자기 변이(방향 바꾸기)를 기각해 비활성 보고를 끌 수 있기 때문입니다. 비활성 보고의 변이 수에서도 그 문장의 변이를 뺍니다(`I8: 이 범위의 변이 43개 가운데 …`. 만든 변이는 45개).
  - `questions`가 예시를 돌릴 때 변이의 예시를 씁니다. `expect`를 바꾼 변이는 바뀐 예시로 돌아, 바꾼 뜻이 trace 뒤에 거짓이면 그 예시가 배제합니다. 다른 변이는 예시가 원본과 같으므로 결과가 그대로입니다.
  - `mutants_with_operator`의 항목 끝에 바꾼 문장의 번호(그 밖의 연산자는 `None`)를 더했습니다. `mutants()`(goethe-playground가 변이를 셉니다)의 꼴은 그대로입니다.
- **시험.** `tests/test_c05_constructs.py`(처음 38개)를 먼저 커밋했고 그때 모두 실패했습니다. 파싱(우선순위, `inclusive`·`and`·`:`가 빠진 오류, `exactly when`을 잇지 않음), 참거짓 표, 구문마다 긍정 사례(고정 자료가 통과)와 부정 사례(`whenever`가 깨짐, 반대 방향으로 읽지 않음, `exactly when`이 두 방향 각각에서 깨짐, `between`의 두 끝, `within`과 `expect`의 깨짐), 자리 밖의 진단(`when` 칸 셋, 괄호 안, 정의, 효과), 변이 연산자 셋의 분류와 비활성 보고를 봅니다. 독립 검토가 찾은 것으로 둘(끝이 횟수인 포화 주의의 수, `sum … where`를 아래 끝에 쓸 때의 괄호)을 더해 40개입니다. 고정 자료는 `tests/fixtures/c05/`(`place_order`에 `I6`~`I8`, `L2`, `E3`을 더한 것)입니다.
- **적합성 사례**(새로): `c05-check-constructs`, `c05-questions-constructs`(변이 45개, `I8`이 자기 변이 둘만 기각해 비활성으로 남음), `c05-construct-place`, `c05-json-construct-place`.
- **문서.** `guide-ai.md` 5절의 문법에 세 구문을 넣고(`곱` 단계를 뗌), 지원하지 않는 것의 목록에서 셋을 빼고 뜻, 평가 시점, 쓸 수 있는 자리의 표를 두었습니다. 10절에 "문장을 바꾼 변이"를 더했습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-05(세 구문과 그 변이 연산자)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `expr.py`, `ir.py`, `lint.py`, `model.py`, `questions.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 5절(문법과 세 구문의 표), 8절(새 행 `construct-place`), 10절("문장을 바꾼 변이")이 바뀌었습니다.
- 틀의 견본과 자체 검사가 견주는 데모의 출력은 바뀌지 않았습니다. 견본에 세 구문이 없어 변이의 수(`mutants()`)도 그대로입니다.
