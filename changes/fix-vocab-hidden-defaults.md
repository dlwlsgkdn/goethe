작업: 없음(프로젝트 세션이 분배한 검사기 수리)
제목: 어휘의 숨은 기본값과 읽히지 않던 글의 수리(P-06 전, 문법 동결 안의 버그 수정)
약화: 없음

## 모듈: goethe-lang (끝자리)

어휘 문법 제안의 평가 보고서 `docs/reviews/2026-11-24-proposal-vocabulary-grammar.md`의 발견 2, 3, 12와 "소유자가 내릴 결정" 2번의 앞부분을 반영했습니다. 소유자가 2026-11-24에 그 권고를 채택했고(`docs/decisions.md`의 결정 38), 이 수리는 새 구문 없이 지금 어휘에 적힌 글을 읽는 버그 수정입니다(결정 35의 예외). 예시 어휘 `commerce.goethe`, 기존 예시와 시연(`demo_output.txt`)은 한 글자도 바꾸지 않았고 그대로 통과합니다.

- **(가) 정의의 결과 타입.** `define <이름>(<인자>) : <결과 타입>`의 결과 타입을 읽어 본문의 종류와 견줍니다. 수 타입(`Count`, 어휘가 `integer`나 `decimal`로 선언한 타입)이면 본문이 수, `yes or no`면 조건, 그 밖이면 수도 조건도 아닌 값이어야 하고, 맞지 않으면 새 오류 `define-result`(종료 코드 2)입니다. 인자의 이름이 엔티티의 소문자 이름이면 그 엔티티로 읽어 `stock.on_hand` 같은 경로의 종류를 알고, 다른 정의를 부르는 본문은 그 정의의 결과 타입을 따릅니다. 결과 타입을 적지 않았거나 본문의 종류를 알 수 없으면 예전처럼 견주지 않습니다. 보고서의 M4, 실험 e5입니다.
- **(나) 어휘의 owner.** 어휘의 머리줄에 적은 `owner:`가 `human`이 아니면 새 오류 `vocabulary-owner`입니다. 값이 비었거나 둘째 `owner:`가 `human`이 아니어도 오류입니다. `owner:`를 적지 않은 어휘(시험 자료의 `BadEffect`, `BadList`, `NoEnum`)는 예전처럼 읽습니다. 소유자가 이 PR에서 정했습니다. M2, 실험 e6입니다.
- **(다) 숨은 기본값을 없앰.** 어휘가 선언하지 않은 `Stock`과 `OrderLine`(`ir.PRELUDE`)과, 목록 필드가 없는 대상 엔티티의 `lines : list of OrderLine`을 검사기가 더는 두지 않습니다. 식의 파서도 어휘가 선언하지 않은 목록 필드 `lines`를 알지 않습니다(어휘 없이 만든 파서의 `LEGACY_NAMES`는 그대로). 그래서 재고가 없는 어휘의 기능에 쓴 `stocks`는 "알 수 없는 이름"이고, 목록 필드가 없는 엔티티의 `A x 1` 항목은 "범위에 없는 재고"가 아니라 목록 필드가 없다는 `world-field` 오류입니다. 구현에 넘기는 범위(`world["entities"]`, `world["stocks"]`, `world["orders"]`)는 예전과 같습니다. 발견 2, 실험 x2입니다.
- **(라) 둘째 effect: 줄.** 사건 아래의 둘째 `effect:` 줄이 첫째를 말없이 덮던 것을 새 오류 `effect-twice`로 바꿨습니다. 사건은 버리지 않으므로 같은 어휘의 다른 오류와 함께 보입니다. 발견 12, 실험 x1입니다.
- **진단.** 새 코드 셋(`define-result`, `vocabulary-owner`, `effect-twice`)을 레지스트리의 `syntax` 구역에 올렸습니다. 모두 §8 표의 "사람이 쓰는 어휘나 범위 파일을 읽지 못한다" 행(`human-file`, 늘 사람에게 물음)에 묶이고, `docs/guide-ai.md` §8의 생성 구간을 다시 만들었습니다.
- **안내서.** `docs/guide-ai.md` §5에서 "어휘가 `Stock`이나 `OrderLine`을 선언하지 않으면 검사기는 예전의 주문 접수 꼴을 둔다"를 지우고, 선언한 것만 있다는 것, 사건마다 효과 하나, 결과 타입의 대조, `owner`를 적었습니다.
- **결정 기록.** `docs/decisions.md`에 결정 38을 더하고, 문법 동결의 결정 35와 동결을 푼 결정 31에서 서로 링크했습니다.
- **시험.** 새 적합성 사례 아홉 개(`fix-vocab-*`)가 있습니다. 여덟 개는 보고서의 실험 x1, x2(두 기제), e5, e6과 x1, e5, e6의 `--json` 판을 고정하고, 나머지 `fix-vocab-json-effect-item`은 `effect-target`의 "목록의 항목" 이유를 지킵니다. 고정 자료는 `tests/fixtures/fix_vocab/`에 있습니다. 새 단위 시험 `tests/test_fix_vocab.py`(28개)는 수리 전에 먼저 썼고, 그때 쓴 24개 가운데 18개가 수리 전에 실패했습니다. 나머지 넷은 수리 뒤의 검토에서 더했습니다. 결과 타입 `one of …`가 어휘의 열거값을 늘리지 않는 것, `yes  or no`처럼 빈칸 수가 다른 결과 타입, 빈 `owner:`, 머리줄의 둘째 `owner:`를 봅니다.
- **바뀐 기대 출력.** `c06-json-effect-target` 하나입니다. 그 어휘 `BadEffect`는 목록 필드를 선언하지 않는데, `effect: line quantity increases by 1`이 예전에는 끼어든 `lines`로 읽혀 "효과로 목록의 항목을 바꿀 수는 없습니다"였고 이제는 "효과의 대상이 어휘에 선언된 수 필드가 아닙니다"입니다. 코드(`effect-target`), 종료 코드, 자리는 그대로입니다. 소유자가 이 PR에서 다시 만들기를 승인했습니다. 단위 시험 `test_c06_domains.py`의 `test_fallback_stock_without_effects`는 없앤 동작을 지키던 시험이어서, 같은 어휘가 이제 오류라는 `test_no_fallback_stock`으로 바꿨습니다.

#### 이전 평가의 실험을 다시 돌린 결과

보고서의 실험을 이 브랜치의 사본에서 다시 돌렸습니다(보고서의 "사실 주장의 재현" 표와 x1~x3).

| 실험 | 수리 전 | 수리 뒤 | 발견 |
| --- | --- | --- | --- |
| e5 결과 타입 `: Count` | 통과 | `define-result`, 종료 코드 2 | M4 닫힘 |
| e6 `owner: robot` | 통과 | `vocabulary-owner`, 종료 코드 2 | M2 닫힘 |
| x1 둘째 `effect:` 줄 | 기능의 `[L1]`, `[I2]` 따위로 실패 | `effect-twice`, 종료 코드 2 | 발견 12의 첫째 부분 닫힘 |
| x2 재고 없는 어휘의 재고 불변식 | 공허하게 통과 | "알 수 없는 이름: stocks", 종료 코드 2 | 발견 2의 `PRELUDE` 부분 닫힘 |
| x2 목록 필드 없는 엔티티의 `A x 1` | "범위에 없는 재고 A" | 목록 필드가 없다는 `world-field` | 발견 2의 `lines` 부분 닫힘 |
| 기준선, e1a, e1b, e2, e3a~e3d, e4a~e4d, x3 | 보고서와 같음 | 같음 | 이번 범위 밖 |

열린 채로 남은 것은 소유자가 아직 정하지 않은 것입니다. e2(`Skuu`가 통과, M1), e3b(`since Nowhere.I1`이 통과, M5), e4a와 e4b(목록의 개수와 `unique by`, M3), e1a와 e1b(M7), 쓰이지 않는 `Money`(M6), e4c(경계의 뜻), e3d((다)의 구조), 발견 12의 나머지 둘(범위의 `A x 2` 꼴, 출력 머리줄의 "주문", "재고")입니다. x2의 머리줄도 그대로 "주문 2개, 재고 0종"입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 이 수리(어휘의 숨은 기본값과 읽히지 않던 글)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `expr.py`, `impl.py`, `ir.py`, `model.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 5절(선언한 것만 있음, 사건마다 효과 하나, 결과 타입, `owner`)과 8절(어휘 파일 행의 새 코드 셋)이 바뀌었습니다.
- `research/`의 좌석 어휘 셋(`research/frames/h4-seats/seats.goethe`, `research/roundtrip/quota-1/seats.goethe`, `quota-2/seats.goethe`)은 `entity Order`만 선언하고 없앤 `Stock`, `OrderLine`, `lines`에 기대므로, 이제 `check`가 종료 코드 2로 멈춥니다. `research/frames/run_frames.py`의 h4-seats 결과와 `research/README.md`의 "통과" 기록은 예전 검사기의 것입니다. 연구 기록이고 `scripts/check.sh`의 검사가 아니어서, C 작업의 몫(§5.3)대로 고치지 않았습니다.
- 틀의 견본(`frames.json`)과 실험 페이지의 기대 출력(`lab/expected.json`)은 그대로입니다. 할 일 틀의 어휘는 목록 필드가 없지만 끼어든 `lines`를 쓰지 않았고, 좌석 틀의 어휘는 목록 필드를 스스로 선언합니다.
