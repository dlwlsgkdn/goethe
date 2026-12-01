작업: PG-19
제목: 승인 기록을 playground 빌드에 싣기(`example_names()`의 `.approval`)
약화: 없음
상태: PG-19 완료

## 모듈: goethe-playground (끝자리)

`press/build.py`의 `example_names()`가 `goethe-lang/prototype/`의 승인 기록(`<진술>.approval`)도 예시 파일로 싣습니다(`goethe-lang/docs/work/claude-code.md`의 PG-19 절. 프로젝트 세션이 2026-12-01에 PR #152의 남은 질문 3을 권고안대로 정함). `audit`은 진술 옆의 승인 기록을 읽는데, 지금까지는 `.goethe`, `.world`, `.jsonl`, `.py`만 실어 빌드의 임시 폴더(`cli_run`, `figure_runs`)와 브라우저의 작업 폴더(`engine/examples.json`. 실험 페이지와 자체 검사)에 승인 기록이 들어가지 않았습니다. 그래서 C-32가 `prototype/place_order.approval`을 더하고 `demo_output.txt`를 다시 만들면 빌드 안의 `audit`만 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"를 내어 `demo_expected()`가 멈췄을 것입니다.

- 지금 `prototype/`에는 승인 기록이 없어 빌드의 결과는 그대로입니다. `site/`를 다시 찍어도 바뀐 파일이 없습니다.
- 저장소 밖 사본에 `place_order.approval`(지금의 승인 해시 `cb39515861ed`)을 임시로 두고 `demo_output.txt`를 다시 만들면, 고친 빌드는 멈추지 않고 고치기 전의 거르개로는 `demo_expected()`가 멈추는 것을 확인했습니다. 그 파일은 C-32가 만듭니다.
- 시험(`press/test_press.py`의 `ExampleNamesTest`): 거르개가 `.approval`을 싣고 폴더와 다른 파일은 그대로 거르는지, 예시 폴더의 사본에 지금의 승인 해시로 `place_order.approval`을 두면 빌드가 예시 파일을 실어 돌린 `audit`의 출력에서 그 주의 한 줄만 빠지는지 봅니다.

## 모듈: goethe-lang (끝자리)

작업 문서만 고쳤습니다. 검사기와 그 출력, 예시, 안내서는 그대로입니다.

- `docs/work/claude-code.md`: 아래 문서 절의 변경입니다.

## 문서: goethe-lang/docs/work/claude-code.md

PR #152의 남은 질문 3을 프로젝트 세션이 권고안대로 정한 것(2026-12-01)에 따라 PG-19(승인 기록을 playground 빌드에 싣기)를 두었다.
  - 머리말에 한 문장을, 상태 표에 PG-19의 행(유지, 선행 없음)을, §4에 PG-19의 절을, §5.2에 C-31 뒤, C-32 앞의 물결 행을, §5.3에 맡는 파일을, §5.5에 빌드의 유지 행을 두었다. 상태 표 위 문단의 "유지"에 PG-19를 더했다.
  - C-32의 선행(상태 표, §4의 절, §5.2의 여는 조건)에 PG-19를 더하고, C-32 절의 할 일 5에 먼저 병합되어 있어야 하는 playground 쪽 수리가 PG-19라고 적었다. 차례는 PG-19, C-32, PG-08a이고 셋은 한 번에 하나다.
  - PG-08a의 선행(§4의 PG-08 행, "PG-08을 연 것"의 PG-08a 행, §5.2의 "playground 3단계부터" 행)에 C-32의 병합을 더했다.
