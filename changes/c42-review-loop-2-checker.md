작업: C-42
제목: 평가 반복 2바퀴의 반영 가운데 검사기
약화: 새 꼴의 범위에 bound 가 있으면 test --impl 의 무작위 실행이 그 bound 를 넘은 걸음에서 끊겨, bound 밖의 상태에서는 구현을 모델과 견주지 않는다(결정 163. 끊은 수는 test 와 audit 에 적힌다)
상태: C-42 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-06에 정한 평가 반복의 둘째 바퀴(goethe-lang 0.2.31, `main`의 `b53e8cd`. 평가는 프로젝트 세션)의 반영 가운데 검사기 쪽입니다(문서 쪽은 C-41). C-37 다(PR #169)가 병합된 `main`의 `aabe00c` 위에서 했고, 발견마다 지시에 적힌 재현을 그 커밋의 사본에서 먼저 다시 냈습니다. 고친 것마다 그 오류를 잡는 시험(`tests/test_c42_review_fixes.py`)이나 적합성 사례(`c42-` 열넷)를 더했습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-2.md`의 5절입니다.

- 발견 1: 옛 꼴에서 낱말 `event` 하나뿐인 머리 줄이 AttributeError로 멈추던 것을 `event-form` 오류 한 줄로 막았습니다. 새 꼴은 다가 이미 막아 시험만 더했습니다.
- 발견 2: 옛 꼴에서 타입이 빈 필드(`on_hand :`, `on_hand`)는 읽을 때 `entity-form` 오류(조각 `field`)이고, 탐색의 값 계산에서 종류가 맞지 않는 값을 견주거나 셈하면(`at least line`) TypeError 대신 새 코드 `value-kind` 오류 한 줄입니다. 옛 꼴의 식에 타입 규칙을 새로 두지는 않았습니다. `entity-form`의 글은 까닭을 앞에 둡니다(`entity 줄에 이름이 없습니다: entity`).
- 발견 4: UTF-8이 아닌 기능, 어휘, 범위 파일은 자리와 상관없이 새 코드 `file-encoding` 오류 한 줄입니다(그 바이트가 있는 줄을 가리킴). 예전에는 EUC-KR 어휘는 "어휘 … 을(를) 찾지 못했습니다"라는 틀린 안내였고, 뒤쪽에 그 바이트가 있는 어휘와 범위는 UnicodeDecodeError로 멈췄습니다. 어휘를 찾을 때 같은 폴더의 UTF-8이 아닌 다른 파일은 어휘를 가리지 않습니다.
- 발견 5: 옛 꼴에서 자기를 부르거나 서로 부르는 정의는 RecursionError 대신 탐색 중의 `define-cycle` 오류 한 줄입니다(새 꼴은 다가 읽을 때 막음).
- 발견 6과 결정 161: 새 꼴의 식은 `yes`, `no`를 예·아니오의 값으로 읽습니다. 예·아니오 값의 조건은 `<경로> equals yes`, `<경로> equals no`만이고, 맨 경로(`machine.lit`)는 조건의 자리(불변식, `whenever`, `not`, 표의 `when`, 결과 타입이 `yes or no`인 정의의 본문)에서 `expr-kind` 오류입니다. `is not yes`, `is not no`는 받지 않고(결정 164), 차례를 바꾼 `yes equals …`와 예·아니오 값끼리의 견주기는 소유자가 정하지 않아 지금은 오류입니다. 새 꼴의 범위는 예·아니오 필드에 `yes`나 `no`를 꼭 적습니다(다른 글이나 빠진 값은 `world-field`. 결정 165).
- 발견 14: `audit`의 겹침·빈틈 줄은 1단계의 닫힘 검사대로 "구문으로(G와 not G)"라고 적습니다.
- 다가 넘긴 멈춤: 범위의 인스턴스 줄의 위 첨자 숫자(`on_hand ²`)는 두 꼴 모두 ValueError 대신 `world-field`("수를 적어야 합니다") 오류 한 줄입니다.
- 결정 162(설계 변경 2-4)와 166: 새 꼴에서 갈래가 다른 같은 이름의 선언(`type Machine`과 `entity Machine` 따위)과 한 엔티티의 같은 이름의 필드 둘도 오류이고(같은 갈래의 둘은 다가 이미 막음), 기능이 쓰는 어휘의 이름이 같은 폴더의 파일 둘 이상에 있으면 새 코드 `vocabulary-twice` 오류입니다(`tests/fixtures/c37`에서 `vend.goethe`를 바로 돌리면 `bad_types.goethe`를 고르던 것). 아직 받지 않는 선언(`record`, `type … is text`, `list of`, `set of`, `entity … created by`, `removed by`)은 옛 꼴에서도 "아직 받지 않는 꼴"의 오류입니다. 같은 이름의 어휘 파일과 겹친 선언은 옛 꼴에서 기존 사례와 goethe-playground의 시험의 판정이 바뀌어 새 꼴에만 넣었습니다.
- 결정 163(설계 변경 2-5): `test --impl`의 무작위 실행도 범위의 `bound`를 넘은 걸음까지 견주고 그 실행을 끊습니다. 끊은 수를 `test`의 출력("범위의 끝  : …")과 `--json`의 `scope_edges`, `audit`의 범위의 끝 줄과 `reliance.walk_edges`에 적습니다(새 꼴만. `format`은 올리지 않음).
- 결정 167: 새 꼴에서 한 `one of` 안에 같은 값을 두 번 적으면 그 선언의 오류입니다(이유 조각 `one-of-twice`). 필드(`state : one of Idle, Collecting, Idle`)는 `vocab-line`, 열거 타입과 정의의 결과 타입은 `vocab-head`, 수 타입의 `one of`는 `type-limit`입니다. 예전에는 말없이 받아, 생애 주기의 대상 필드이면 닫힘 검사가 상태를 셋으로 세었습니다("상태 3 × 수신 사건 2 = 6칸"). 서로 다른 `one of`가 같은 값을 쓰는 것과 기능의 식 `is one of …`, 옛 꼴은 그대로입니다(적합성 사례 `c42-one-of-twice`).
- C-41이 넘긴 것: 제안 문서 17.2·17.3의 자판기 문장(1단계의 완료 조건은 2행을 1행의 부정으로 쓴 판, 8절 전문 그대로는 2단계)을 박는 문서 시험을 더했습니다(`ProposalVendingTest`).
- 결정 161~163과, 그 PR의 남은 질문 넷(1, 4, 5, 6)을 소유자가 2026-12-07에 권고안대로 정한 결정 164~167을 `docs/decisions.md`에 적고(161과 162에는 그것을 정한 결정을 가리킴), 제안 문서 머리의 결정 범위를 95~167로 고쳤습니다. `docs/guide-ai.md` §8의 진단표를 다시 만들었고(`value-kind`, `file-encoding`, `vocabulary-twice`), 치트북 11절의 어휘 머리 행에서 `record Line`과 머리만 있는 `event` 줄의 글을 고쳤습니다. `tests/README.md`에 이 작업의 절(사례 표와 고치기 전의 결과)을 더했습니다.

기대 출력이 바뀐 기존 적합성 사례는 넷입니다. `c03-json-vocabulary-errors`(`entity-form`의 params에 `reason`이 더해짐), `c21-json-internal-error`(예전 자료인 "불변식이 이름을 수와 비교함"이 `value-kind` 오류 한 줄이 되어, 내부 오류의 본보기를 매개변수 없는 정의의 IndexError로 바꿈), `c37-audit-declared`와 `c37-audit-reliance`(겹침·빈틈 줄의 글)입니다. C-37의 시험 가운데 맨 경로의 예·아니오 값을 조건으로 받던 것과 옛 꼴의 `record`를 버리던 것은 결정 161, 162에 맞게 바꿨습니다.

이 작업으로 닫힌 발견은 1, 2, 4, 5, 6, 8, 10, 13, 14와 다가 넘긴 위 첨자입니다. 열린 것은 다음과 같습니다.

- 발견 9("칸"과 "정의"의 낱말)와 12(`scope-edge`의 안내 글)는 C-37 사의 몫입니다. 발견 11은 다가 결정 158로 닫았습니다.
- 소유자가 정하지 않은 것: 예·아니오 값의 그 밖의 견주기(`yes equals …`, 예·아니오 값끼리)와 결과 타입이 `yes or no`인 정의(2단계 전에 소유자에게 묻습니다), 결정 167을 수 타입의 `one of`와 정의의 결과 타입에도 대고 기능의 식 `is one of`에는 대지 않은 읽기(결정 167의 4), 앞 글자로 가르는 머리(`vocabularyX Foo`, `entityX Foo`), 설계 변경 2-1과 2-3.
- 고치지 않고 남긴 멈춤 하나: 옛 꼴에서 매개변수 없는 정의의 본문에 뺄셈이 있으면(`define spare() : Count` / `  is 3 - 1`) 탐색이 IndexError로 멈춥니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-42에 맞춰 시험 둘과 자체 검사 하나를 고치고 `site/`를 다시 찍었습니다.

- `press/test_press.py`의 `test_a_checker_crash_is_a_build_error`: 본보기였던 머리만 있는 `event` 줄이 오류 한 줄(`event-form`)이 되어, 파서가 메시지 없이 멈춘 것을 흉내 내고(`mock`) 그 줄은 읽을 때의 오류로 보는지를 따로 봅니다. `test_crash_is_caught_without_traceback`은 매개변수 없는 정의의 IndexError를 본보기로 씁니다.
- `press/test_press.py`의 `test_the_page_follows_the_vocabulary_file`: 타입이 빈 필드(`memo :`)가 읽을 때의 오류가 되어, 그 필드를 뺀 어휘로 쪽을 보고 `memo :`는 빌드 오류가 되는지를 따로 봅니다.
- `static/selftest.js`: 검사기가 멈추는 원고의 사례 가운데 "불변식이 이름을 수와 비교함"이 오류 한 줄(`value-kind`)이 되어 뺐습니다.
- `site/`를 다시 찍었습니다(검사기 패키지의 `syntax.py`, `model.py`, `numeric.py`, `registry.py`, `impl.py`, `evidence.py`가 바뀌어 엔진 사본이 바뀌고, `guide-ai.md` §8의 진단표와 치트북 11절의 한 행이 바뀜).

## 문서: goethe-lang/docs/work/claude-code.md

상태 표에 C-42(평가 반복 2바퀴의 반영 가운데 검사기)의 행을 두고 §4에 그 절을 더했다. 행과 절에는 소유자가 2026-12-07에 그 PR의 남은 질문 넷을 정한 결정 164~167도 적었다. §5.3에 C-42의 행을 두고 §5.5의 단계 0을 C-25~C-42로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표에서 단계 0의 작업 열을 C-25~C-42로 고쳤다.
