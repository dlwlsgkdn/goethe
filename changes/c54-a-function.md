작업: C-54 가
제목: goethe 2 2단계의 가. 함수(`function` 파일의 `check`와 기능에서 함수 부르기)
약화: 없음

## 모듈: goethe-lang (끝자리)

goethe 2 2단계의 첫 단위 가(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 가. 함수)입니다. 기존 진술의 글과 통과하던 파일의 판정은 바꾸지 않았고, 기존 적합성 사례 521개의 기대 출력은 그대로입니다. 17.3의 "먼저 정할 것" 넷은 소유자가 2026-12-18에 모두 권고대로 정했습니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 함수 파일의 `check`

새 모듈 `prototype/goethe_lang/function.py`가 함수 파일(첫 낱말이 `function`인 파일)을 읽고 판정합니다. 머리줄은 `function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2`입니다(`refuses`는 하나, 이름은 영문자, 숫자, `_`). 승인 줄 다음에 절 `requires`, `gives`, `always`를 이 차례로 적습니다(내용이 없으면 `none`). `requires`는 명제의 자리라 `whenever`, `exactly when`, `between … inclusive`를 받고(결정 120), `when` 갈래의 조건은 받지 않습니다(결정 137). `gives`는 갈래 없는 식 하나이거나 `when <조건>: <식>`과 `when <조건>: refused <사유>`의 갈래들입니다. 갈래 없는 `gives`는 조건이 늘 참인 갈래 하나로 펼쳐 같은 판정을 받습니다(8절의 "함수와 결정표", 결정 115). `check`의 출력은 셋입니다.

- [1/3] 갈래: 범위가 연 값의 곱 가운데 `requires`가 성립하는 입력마다 맞는 갈래가 정확히 하나입니다(`function-overlap`, `function-gap`). 맞는 입력이 없는 갈래는 공허합니다(`function-vacuous`, 발견 19). 머리줄의 `refuses`와 갈래의 `refused`가 맞아야 합니다(`function-refuses`).
- [2/3] 담는 자리와 근거: `since`가 없는 값과 함수에 준 인자는 입력의 선언된 전체에서 결과 타입과 입력 타입에 담겨야 합니다(결정 133, 8절의 판정. `no-basis`의 새 조각 `function`, `function-member`, `function-argument`, `function-argument-member`). `when` 갈래의 값 끝에 적은 `since guard`는 선언된 전체 가운데 `requires`와 그 갈래의 조건이 성립하는 입력마다 정해지고 결과 타입에 담겨야 합니다(결정 111, `function-negative`). 그 입력에서 `requires`나 조건의 값이 정해지지 않으면(부른 함수의 빈틈 따위) 그 자리에 알립니다. 선언된 전체는 펼치기 전에 세어 20만 가지를 넘으면 확인하지 않았다고 알립니다.
- [3/3] 명제: `always`는 값을 내는 열거한 입력에서만 봅니다(평가 반복 1바퀴의 설계 변경 3. `function-always`). 근거는 `requires checked`만 받고, 문장 번호는 한 번만 씁니다(`duplicate-statement-id`의 꼴 `function`).

결과 타입이 `yes or no`인 함수의 `gives`에 조건을 적은 것이 통과합니다(2-2의 (가)). 범위에 그 타입의 `values` 줄이 없는 입력은 오류입니다(`function-values`. 예·아니오와 열거 타입도. 발견 22의 가장 좁은 꼴). 함수는 상태와 `now`를 읽거나 어휘의 정의나 기능을 부르지 못하고(`function-reads`), 자기 자신이나 서로를 부르는 고리가 없습니다(`function-form`의 조각 `cycle`). 같은 폴더의 기능과 이름이 같은 함수는 오류입니다(`function-form`의 조각 `clash-feature`). 함수의 `since`는 `when` 갈래의 값 끝의 `since guard` 하나뿐입니다(식 안쪽의 `since`는 조각 `since-inner`). 함수의 증거는 아직 장부에 적지 않습니다(마). 함수 파일에 `check` 밖의 명령(`audit`, `test`, `questions`, `diff`, `monitor`)을 주면 `function-form`의 꼴 `command`(종료 코드 2)입니다.

#### 기능에서 함수 부르기

`grammar: 2`의 기능은 같은 폴더에서 같은 어휘를 쓰는 함수를 정의처럼 부릅니다. 탐색은 함수의 갈래로 값을 냅니다(`model.py`). 거절할 수 있는 함수를 부르는 것은 기능에서도 함수에서도 오류입니다(`function-call`. 발견 20의 가장 좁은 꼴). `requires`가 있는 함수는 부르는 쪽이 `since`로 근거를 보여야 합니다(`requires-since`. 함수 안에서는 자리에 따라 꼴 `guard`, `bare`, `nowhere`, `inner`로 적을 곳을 알립니다). 기능이 함수에 준 인자도 닫힘 검사가 입력 타입으로 확인합니다(`no-basis`의 `function-argument`). 같은 폴더의 함수 파일이 다른 어휘를 쓰면 `function-reads`의 꼴 `feature`입니다. 어휘의 정의와 사건의 `effect:`는 함수를 부르지 못합니다(기능이 그 함수를 따로 불러도 `unknown-define`). 같은 폴더에 함수 파일이 없는 기능의 판정은 예전 그대로입니다.

기능이 부르는 함수 파일은 진술의 해시와 승인의 해시에 듭니다(`ledger.py`. 함수의 승인 줄은 빼고, 함수를 부르지 않는 기능의 해시는 예전과 같음). 함수를 고치면 감사가 `approval-stale`의 꼴 `functions`로 알립니다. `diff`는 새 진술을 제 폴더의 함수로 돌립니다(`diff.py`. 예전 작업본에서는 어휘의 글이 같으면 이전 쪽의 어휘를 써서 함수가 바뀐 것을 동치로 보았습니다).

#### 예시와 문서

- 1절의 덧셈과 나눗셈을 `docs/proposals/goethe-2-examples/basics/`에, 6절의 온도 변환을 `weather/`에 두었습니다. 셋 다 `check`를 통과합니다. 수 타입 `Int`(-100..100)와 `Sum`(-200..200), 두 범위의 `values` 줄은 제안 문서에 없어 새로 골랐고, 소유자가 확인할 초안입니다(결정 128). `weather.goethe`의 `Celsius`와 `Fahrenheit`는 제안 문서 그대로입니다.
- `goethe-2-examples/README.md`에 2단계의 함수 절을, 제안 문서 6절에 거절할 수 있는 함수의 `always`(1-3의 문장)를, 17.3의 가에 이 PR이 정한 자리와 가장 좁게 둔 것을 적었습니다. 머리의 상태 줄은 고치지 않았습니다.
- `guide-ai.md` §8의 생성 구간에 새 코드 열하나(`function-form`, `function-refuses`, `function-overlap`, `function-gap`, `function-vacuous`, `function-reads`, `function-values`, `function-always`, `function-negative`, `requires-since`, `function-call`)를 기존 행에 더했고, §10의 2단계 문장을 이 PR의 동작에 맞췄습니다. 줄 수는 그대로입니다.
- 새 시험 `tests/test_c54_function.py`(37개)와 적합성 사례 `tests/conformance/c54-*` 68개, 고정 자료 `tests/fixtures/c54/`를 더했습니다. 기존 시험 둘을 고쳤습니다. `tests/test_c51_review_answers.py`의 예시 폴더의 필드 이름 시험은 함수 파일을 건너뛰고, `tests/test_c50_review_fixes.py`의 §8 행 시험은 공허함 행의 코드 칸에 더한 `function-vacuous`를 열쇠에 넣었습니다.

## 모듈: goethe-playground (끝자리)

C-54 가의 검사기(새 모듈 `function.py`와 고친 `check.py`, `closure.py`, `diff.py`, `evidence.py`, `ledger.py`, `model.py`, `numeric.py`, `registry.py`, `syntax.py`)로 `site/`를 다시 찍었습니다. playground의 자료와 글은 고치지 않았습니다.
