# 새 어휘 틀 (2026-11-25, PG-11)

설계 문서 10절 "새 어휘 틀"의 완료 판정 조건을 확인한 기록입니다. 작업은 `goethe-lang/docs/work/claude-code.md`의 PG-11입니다. 검사기는 PR #49(한 사건을 제약하는 가정과 타이머)와 PR #50(의미 diff의 구멍 셋)이 병합된 `main`의 것이고, 이 작업은 검사기를 고치지 않았습니다.

## 환경

| 항목 | 값 |
| --- | --- |
| 기기 | Claude Code 클라우드 세션의 Linux 컨테이너(x86_64) |
| 네이티브 | Python 3.13. `press/build.py`, `press/test_press.py` |
| 브라우저 | 컨테이너에 깔린 Playwright(Node 1.63.0)의 헤드리스 Chromium 158 |
| 엔진 | Pyodide 314.0.8(Python 3.14.2). 이 컨테이너에서는 jsDelivr에 닿지 않아, 2단계의 측정(`2026-11-23-stage2-workshop.md`)처럼 같은 판의 npm 꾸러미 `pyodide@314.0.8`의 파일을 Playwright의 `route`로 jsDelivr 주소에 대신 내주었습니다. 작업실과 워커의 코드, manifest의 주소는 그대로입니다 |

브라우저의 구동기는 `tools/selftest_browser.py`와 같은 일을 하는 일회성 Node 스크립트이고 저장소에는 넣지 않았습니다. `scripts/check.sh --full`의 selftest 항목은 Playwright가 있는 Python을 찾으므로 요약에는 "건너뜀"으로 남습니다.

## 뼈대와 카드

빌드가 카드의 입력을 뼈대(`frames/newvocab/skeleton.goethe`)와 함께 격리 실행 층으로 돌린 결과입니다(`site/engine/frames.json`). 줄 번호는 그 입력의 줄입니다. 상태 상한은 작업실과 같은 20000입니다.

| 표 | 항목 | 종료 코드 | 뼈대 밖의 오류(코드, 파일, 줄) | 남은 뼈대의 진단 |
| --- | --- | --- | --- | --- |
| (뼈대 확인) | 읽히는 어휘와 범위 | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡는 것 | `one of` 필드가 없는 어휘 (`no-state-field`) | 2 | `no-lifecycle-field` vocabulary 줄 없음 | 없음 |
| 잡는 것 | `owner`가 `human`이 아님 (`owner-robot`) | 2 | `vocabulary-owner` vocabulary 1 | 없음 |
| 잡는 것 | 사건 하나에 `effect:` 줄 둘 (`effect-twice`) | 2 | `effect-twice` vocabulary 18 | 없음 |
| 잡는 것 | 효과의 대상이 수 필드가 아님 (`effect-target`) | 2 | `effect-target` vocabulary 17 | 없음 |
| 잡는 것 | 정의의 결과 타입과 본문이 어긋남 (`define-result`) | 2 | `define-result` vocabulary 13 | 없음 |
| 잡는 것 | 범위에 어휘에 없는 필드 (`world-unknown-field`) | 2 | `world-field` world 2 | 없음 |
| 잡는 것 | 범위에 빠진 필드 값 (`world-missing-value`) | 2 | `world-field` world 2 | 없음 |
| 잡는 것 | 범위에 없는 인스턴스를 가리킴 (`world-unknown-name`) | 2 | `world-field` world 4 | 없음 |
| 잡지 못하는 것 | 알 수 없는 낱말로 시작하는 줄 묶음 (`unknown-block`) | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡지 못하는 것 | 선언되지 않은 타입 이름 (`undeclared-type`) | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡지 못하는 것 | 쓰이지 않는 타입 (`unused-type`) | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡지 못하는 것 | 쓰이지 않는 정의 본문의 없는 필드 (`unused-define-field`) | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡지 못하는 것 | 범위에 같은 인스턴스 이름 둘 (`duplicate-instance`) | 1 | 없음 | `no-exit`, `timer-exit` |
| 잡지 못하는 것 | 인스턴스가 없는 범위 (`empty-world`) | 1 | 없음 | `no-exit` |
| 알려진 한계 | 뺄셈이 있는 정의 (`subtraction-since`) | 1 | `sub-no-since` vocabulary 16 | `no-exit`, `timer-exit` |

- 빈 자리(머리줄 한 줄씩인 어휘와 범위)는 종료 코드 2이고 교정지는 `오류: vocabulary.goethe: 어휘에 생애 주기로 쓸 one of 필드가 없습니다` 한 줄입니다. 격리 실행 층의 출력이 별도 프로세스의 CLI와 같습니다.
- 읽히는 어휘와 범위에서 뼈대의 진단은 `no-exit`(닫힘 검사)와 `timer-exit`(탐색) 둘이고 자리는 뼈대의 `lifecycle` 줄(10번째 줄)입니다. 인스턴스가 없는 범위에서는 탐색할 것이 없어 `no-exit` 하나만 남습니다.
- 설계 문서가 "조용히 받아들이는 것"으로 적은 여섯 가운데 "쓰이지 않는 정의 본문의 없는 필드"는 정의에 뺄셈이 없을 때의 이야기입니다. 뺄셈이 있는 정의는 쓰이지 않아도 닫힘 검사가 본문을 풀어 `unknown-field`(종료 코드 2)로 잡습니다.
- 설계 문서에 없던 경우가 하나 있었습니다. 뺄셈이 있는 정의는 본문이 맞아도 `since` 근거가 없으면 `sub-no-since`, 뼈대의 문장을 가리키면(`since Sketch.I1`) `sub-unknown-basis`가 종료 코드 1로 남습니다. 근거가 가리킬 문장은 기능 파일에 있어야 하는데 뼈대에는 문장이 없기 때문입니다. 카드의 "알려진 한계"로 두었고, 작업실은 이것을 뼈대의 탓으로 적지 않고 어휘의 오류로 셉니다.

## 완료 판정 조건

| 조건 | 결과 | 근거 |
| --- | --- | --- |
| 1. 머리줄만 있는 원고에서 Traceback 없이 검사기의 말이 판정 줄에 실린다 | 확인 | selftest "새 어휘: 머리줄만 있는 원고에서 검사기의 말로 끝난다". `test_press`의 `test_blank_start_is_one_header_line_each` |
| 2. 해석 오류 다섯마다 틀린 자리가 그 파일과 줄을 가리키고 원문 칸에서 그 줄이 선택된다 | 확인 | selftest "새 어휘: 틀린 자리가 그 파일과 줄을 가리킨다" 다섯(`owner-robot` 어휘 1번째 줄, `effect-twice` 18, `effect-target` 17, `define-result` 13, `world-unknown-field` 범위 2). 기대하는 줄은 결과에서 읽지 않고 카드가 표시한 글이 든 줄을 원문에서 셉니다. `test_five_parse_errors_point_at_their_line` |
| 3. 읽힌 원고에서 판정 줄과 카드에 "통과", "checked up to", "증거"가 판정으로 나오지 않고 뼈대의 진단을 오류로 세지 않는다 | 확인 | selftest "새 어휘: 읽힌 원고는 통과라고 하지 않고 뼈대의 진단을 오류로 세지 않는다", "새 어휘: 카드에 통과, checked up to, 증거가 판정으로 나오지 않는다". `test_card_says_no_verdict`. 면주는 이 틀에서 `checked up to — (이 틀은 기능을 검사하지 않습니다)`입니다 |
| 4. 카드의 "잡는 것"은 종료 2, "잡지 못하는 것"은 종료 1에 뼈대의 진단만 남고, 달라지면 빌드가 멈춘다 | 확인 | 위 표. `test_card_items_are_real_output_and_sit_in_the_right_table`, `test_build_stops_when_the_card_is_wrong`(항목을 다른 표에 두거나 표시한 줄을 바꾸면 `BuildError`) |
| 5. 뼈대가 기대는 검사기의 동작이 바뀌면 `test_press`가 실패한다 | 확인 | `test_lifecycle_without_subject_takes_the_first_one_of_field`(엔티티의 차례를 바꾸면 `no-exit`가 적는 상태가 따라 바뀜), `test_readable_manuscript_leaves_only_the_skeleton_diagnostics` |
| 6. [청탁서 복사] 둘, [질문 뽑기], [직전 판과 견주기]가 꺼져 있고 까닭이 적혀 있다 | 확인 | selftest "새 어휘: 질문 뽑기, 직전 판과 견주기, 청탁서 복사가 꺼져 있고 까닭이 적혀 있다". 까닭은 단추의 `title`과 단추 아래의 글에 있고, 다른 틀로 옮기면 다시 켜집니다 |
| 7. selftest가 새 틀을 포함해 통과한다 | 확인 | 아래 "자체 검사" |
| 8. 소유자가 빈 자리에서 이커머스 밖의 어휘 하나를 써 보고 걸린 것을 남긴다 | 남음 | 소유자의 일입니다. 기록은 이 폴더에 따로 둡니다 |

## 자체 검사

위 환경에서 `selftest.html?long=1`과 폭별 배치(390·1024·1440px)를 돌렸습니다. 62개가 모두 통과했습니다. 이 PR 전의 50개(쪽 안의 47개와 폭별 배치 셋)가 그대로 통과했고, "새 어휘" 항목 열둘이 더해졌습니다. 실패로 치지 않는 측정 하나("끊긴 뒤 기다리던 작업이 1.5초 안에 받아진다", 1849ms)가 기준을 넘었는데, 이 PR 전의 `main`에서도 같은 환경에서 1857~2319ms로 넘던 항목입니다.

| 새 항목 | 결과 |
| --- | --- |
| 머리줄만 있는 원고에서 검사기의 말로 끝난다 (Traceback 없음) | 통과 |
| 뼈대는 읽기 전용이고 uses 가 어휘 첫 줄의 이름을 따른다 (카드의 입력 열다섯의 뼈대가 빌드가 찍은 것과 같음) | 통과 |
| 틀린 자리가 그 파일과 줄을 가리킨다 (해석 오류 다섯) | 다섯 모두 통과 |
| 읽힌 원고는 통과라고 하지 않고 뼈대의 진단을 오류로 세지 않는다 | 통과 |
| 카드에 통과, checked up to, 증거가 판정으로 나오지 않는다 | 통과 |
| 뼈대가 채울 수 없는 어휘의 오류는 오류로 센다 (뺄셈이 있는 정의) | 통과 |
| 질문 뽑기, 직전 판과 견주기, 청탁서 복사가 꺼져 있고 까닭이 적혀 있다 | 통과 |
| 기능 파일은 들이지 않고, 내려받기는 어휘와 범위 둘만 낸다 | 통과 |

`press/test_press.py`는 `NewVocabularyFrameTest` 아홉 개와 `FramesTest` 아홉 개가 통과합니다. 전체 검사(`scripts/check.sh --full`)의 요약은 PR 본문에 있습니다.

시험을 먼저 썼습니다. `press/test_press.py`의 `NewVocabularyFrameTest`와 selftest의 항목만 담은 첫 커밋(`483b004`)에서는 틀이 없어 `NewVocabularyFrameTest`가 준비 단계에서 멈추고 `FramesTest`의 두 시험(다섯 틀, 자체 검사가 집는 이름)이 실패했습니다.
