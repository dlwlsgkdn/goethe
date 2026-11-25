작업: 없음(소유자가 선별한 검사기 수리)
제목: 한 사건을 제약하는 가정과 타이머를 모두 함께 적용(PR #45의 "검사기에서 찾은 것" 4번, 문법 동결 안의 버그 수정)
약화: 없음
상태: C-26 완료

## 모듈: goethe-lang (끝자리)

PR #45 본문의 "프로젝트 세션에 넘길 것 > 검사기에서 찾은 것" 4번을 고쳤습니다. 소유자가 2026-11-25에 지금 고치기로 선별했습니다. 새 구문은 없고, 이미 적힌 가정과 타이머를 빠짐없이 읽는 버그 수정입니다. 예시(`place_order.goethe`와 그 밖의 `prototype/` 파일), 시연(`demo_output.txt`), playground 틀의 견본, 기존 적합성 사례 180개의 기대 출력은 한 글자도 바뀌지 않았습니다. 저장소의 기능 파일 94개 가운데 한 사건을 둘 이상이 제약하는 것은 이 수리의 고정 자료 셋뿐입니다.

- **무엇이 틀렸나.** 검사기는 사건마다 그 사건을 제약하는 가정이나 타이머를 하나만 적용했습니다(`model.py`의 `constraint_for`, 적힌 순서로 마지막 것). 그래서 `place_order.goethe`에 `A3 PaymentApproved: only after PaymentRequested, at most 2 in total`을 더하면 A1이 말없이 빠져 10행의 `impossible`이 도달 가능해졌고, 타이머 T1의 사건을 가정으로 더 좁히면 그 가정이 빠졌습니다. 한 사건에 타이머 둘을 걸면 적힌 순서에 따라 결과가 갈렸습니다. 경고도 없었습니다.
- **함께 적용.** 이제 한 사건에 걸린 가정과 타이머를 모두 적용합니다(`Model.constraints_for`, `Model.broken`, `Model.allowed`). 탐색에서 그 사건은 모두가 지켜질 때만 일어나고, 타이머 탈출과 기한의 검사도 타이머 사건을 다른 가정과 함께 봅니다. 하나라도 깨지면 가정을 깬 사건입니다.
- **함께 깨졌을 때의 동작.** 깨진 문장마다의 `if broken` 동작을 모읍니다. 같은 사건은 깨진 문장들이 그것을 적은 횟수 가운데 가장 큰 만큼 내보냅니다(A1과 A3이 모두 `emit Alert`이면 `Alert` 하나). 적힌 순서와 무관하고, 문장 하나만 깨지면 예전과 같습니다. 걸음의 설명에는 깨진 문장을 모두 적습니다(`가정 A1, A3 위반으로 처리`). `monitor`는 깨진 문장마다 발견 하나를 냅니다. 예전에는 마지막 문장만 보아 A1의 위반을 놓쳤습니다.
- **함께 적용할 수 없는 조합.** 한 사건에 `drop`이 있는 문장과 없는 문장이 걸리면 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정할 수 없습니다. 이것은 새 오류 `broken-conflict`(종료 코드 2)입니다. 기능 파일을 읽을 때 나므로 `check`, `test`, `questions`, `monitor`, `diff`가 모두 멈추고, 한쪽을 말없이 고르는 명령은 없습니다. 맞지 않는 짝마다 오류 하나이고, 자리는 파일에서 뒤에 적힌 문장의 `if broken` 줄(타이머면 그 줄)입니다. `if broken`이 없거나 비어 있는 문장은 세지 않고 닫힘 검사의 `no-if-broken`에 맡깁니다.
- **진단.** `broken-conflict`를 레지스트리의 `syntax` 구역에 올리고 §8 표에 새 행("깨졌을 때의 동작이 맞지 않습니다", 할 일: 그 사건에 걸린 문장들의 `drop`을 맞춘다, 금지: `opaque-assumption`, 사람에게 물음: 할 일에 적힌 경우)을 더했습니다. `docs/guide-ai.md` §8의 생성 구간을 다시 만들었습니다.
- **안내서.** `docs/guide-ai.md` §4(형식의 규칙)에 한 사건을 여럿이 제약할 때의 뜻과 `drop`을 맞추는 규칙을, §7(구현의 계약)에 함께 깨졌을 때 구현이 돌려줄 것을 적었습니다. `docs/guide-human.md` §4의 `only after` 행에 "한 사건에 가정이나 타이머가 여럿 걸려 있으면 모두 지켜져야 그 사건이 일어납니다"를 더했습니다.
- **시험.** 새 단위 시험은 `tests/test_fix_assume.py`(18개)입니다. 처음 13개는 수리 전에 먼저 썼고, 그때 9개가 실패했습니다. 그 뒤 수리하면서 타이머 둘의 시험 하나를 더했고, 수리를 검토하며 찾은 세 가지를 지키는 시험 넷을 더했습니다. 셋은 내보낼 사건이 문장 순서에 따라 달라지던 것, 비어 있는 `if broken:`을 충돌로 세던 것, 짝을 첫 문장하고만 견주던 것입니다. 수리 전의 사본(`main` `3b7cc58`)에서 18개를 돌리면 13개가 실패합니다. 통과하는 다섯은 지키는 시험입니다. 원본 진술, 문장 순서를 바꿔도 같음, `drop`이 같으면 충돌이 아님, `if broken`이 없거나 비어 있으면 닫힘 검사가 짚음입니다. 새 적합성 사례 다섯 개(`fix-assume-*`)가 출력째로 고정합니다. 고정 자료는 `tests/fixtures/fix_assume/`에 있습니다.

| 입력 | 수리 전 | 수리 뒤 |
| --- | --- | --- |
| `two_assumptions.goethe`(A1 뒤에 PaymentApproved의 A3, drop) | 상태 4760개, "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다", 종료 코드 1 | 상태 1232개(원본과 같음), 통과, 종료 코드 0 |
| 같은 진술에서 A3을 A1 앞에 둠 | 통과(A1이 마지막이라 A1만 적용) | 통과(둘 다 적용) |
| `timer_and_assumption.goethe`(T1의 PaymentTimeout을 `only after OrderConfirmed`로 좁히는 A3) | 통과(A3이 빠짐) | `AwaitingPayment`에서 타이머가 걸려 있지 않다는 오류 둘과 E2의 충돌, 종료 코드 1 |
| `PaymentTimeout`에 타이머 둘(T1, 그리고 `only after OrderConfirmed`의 T2) | T2를 뒤에 두면 타이머 탈출 오류, 앞에 두면 T2가 빠져 통과 | 어느 순서든 타이머 탈출 오류, 종료 코드 1 |
| `drop_conflict.goethe`(A1은 drop, A3은 drop 없음) | 충돌을 알리지 않고 A3만 적용해 상태 4760개, "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다", 종료 코드 1 | `broken-conflict`, 종료 코드 2 |
| `monitor`의 `log_two_broken.jsonl` | A3의 위반 하나와 t=6의 "진술에 없는 출력 Alert(o1)". A1의 위반 둘을 놓침 | A1의 위반 둘과 A3의 위반 하나 |
| `test two_assumptions.goethe --impl order_service.py` | check 실패로 대조하지 않음 | 통과(구현은 깨진 승인을 버리고 `Alert` 하나) |

## 모듈: goethe-playground (끝자리)

goethe-lang의 이 수리(한 사건을 제약하는 가정과 타이머를 모두 함께 적용)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았고, 틀의 견본 결과는 그대로입니다.

- **엔진**(`site/engine/goethe_lang/`): `explore.py`, `model.py`, `monitor.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 4절(한 사건을 여럿이 제약할 때), 7절(함께 깨졌을 때 구현이 돌려줄 것), 8절(`broken-conflict` 행)이 바뀌었습니다.
