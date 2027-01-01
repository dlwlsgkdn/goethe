작업: C-106
제목: 진술이 답하지 않는 걸음이 있는 예시를 `check`가 통과로 말하지 않고 까닭과 함께 충돌로 적음
약화: 없음
상태: C-106 완료

## 모듈: goethe-lang (끝자리)

평가 반복 49바퀴의 기록 5절이 넘긴 것입니다. 프로젝트 세션이 50바퀴 앞에 먼저 고치기로 했습니다. **강화: 기능의 예시에 진술이 답하지 않는 걸음이 있으면 통과하던 `check`가 충돌로 실패합니다(결정 486).** 저장소의 진술 가운데 새로 실패하는 것은 없습니다.

- **맞는 행이 없거나, 둘 이상이거나, `impossible` 행에 닿은 걸음이 있는 예시는 충돌입니다.** 까닭과 몇째 걸음인지를 적고, 종료 코드는 1이며, 증거를 남기지 않습니다. 까닭의 글은 `diff`가 이전 예시에 쓰는 것과 같습니다.
  - 전에는 그 걸음을 상태를 바꾸지 않은 것으로 치고 말없이 지나갔습니다. 예시의 값이 타입에는 들고 범위의 `values`에는 없으면 탐색도 그 걸음을 보지 못하므로, `expect`가 우연히 맞으면 "통과 E1"이라 하고 `checked` 증거를 남겼습니다.
  - 범위의 `values`에 없는 값을 예시에 적는 것은 그대로 받습니다. 그 걸음에 맞는 행이 하나이면 전과 같습니다.
  - `ignored`와 `handled by`로 끝난 걸음, 버린 사건, 깨진 가정이 `impossible` 행이나 빈 칸에 닿아 경보만 내는 걸음은 진술이 정한 답이라 그대로 돌립니다. `drop` 없는 가정을 깬 사건을 표대로 처리하다 맞는 행이 하나가 아니면 답이 없는 것입니다. `monitor`가 전부터 그렇게 봅니다.
- **`questions`는 그런 예시가 있는 진술에서 변이를 만들지 않고 충돌로 끝납니다.** 변이에서만 답이 없는 걸음은 전처럼 그 변이를 기각하지 않으므로, 질문의 수는 그대로입니다.
- **`diff`의 자체 검사가 그런 예시를 두 진술에 저마다 적습니다.** 전에는 같은 꼴의 두 진술을 "동치"라고 했습니다. 이전 예시의 충돌의 글은 "새 표에 1번째 걸음 …"이 "표에 1번째 걸음 …"으로 바뀌었습니다. 깨진 가정을 표대로 처리하던 걸음의 행이 새 진술에서 없어진 것도 이제 충돌로 적습니다.
- **`audit`은 전의 `check`가 그런 진술에 남긴 증거를 다시 돌려 무효로 합니다.**
- `--json`에서는 `example-conflict`의 `params.form`이 `unanswered`이고 까닭이 `params.detail`입니다.
- 함수와 결정표는 전부터 같은 꼴을 충돌로 적었고 그대로입니다. `monitor`와 `test --impl`의 판정도 그대로입니다.
- 값이 정해지지 않는 걸음(한계 밖의 셈, 나눗셈)은 전처럼 주의(`example-step-skipped`)이고 판정은 그대로입니다. 충돌로 판정하지 않은 예시에는 그 주의를 적지 않습니다. 주의의 글이 `expect`를 판정했다고 말하기 때문입니다.
- `guide-ai.md` 6절과 8절, `guide-human.md` 7절, 언어 안내서 11장 4절에 이 규칙을 적었습니다.
- 시험 `tests/test_c106_example_steps.py`와 적합성 사례 `c106-*`를 더했습니다. 기대가 바뀐 기존 시험은 `test_c105_review_loop_44.py`의 하나입니다. 답이 없는 걸음이 있는 예시를 그대로 둔 새 진술의 `check`가 통과하기를 기대하던 것을 충돌을 기대하도록 고쳤습니다. `prototype/demo_output.txt`의 2단계도 그 충돌의 줄 하나가 바뀌었습니다. 기대가 바뀐 기존 사례는 열다섯이고 종료 코드는 모두 그대로입니다. 열하나(`c01-demo-2-check-missing-row`, `c01-guard-overlap`, `c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c20-f13-diff-both-fail`, `c20-f13-diff-old-fails`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c56-json-reactions-impossible-reached`, `c56-reactions-impossible-reached`, `c56-reactions-unknown-basis`)는 전부터 실패하던 진술의 충돌에 까닭이 붙었습니다. `c105-diff-example-lost`는 "새 표에"가 "표에"로 바뀌었습니다. 셋(`c105-json-diff-example-renamed`, `c105-json-diff-example-unreceived`, `c76-json-check-undefined-reason`)은 `--json`에 실리는 `guide-ai.md` 8절의 대응의 글이 바뀌었습니다.

이전 평가의 실험: 49바퀴의 기록 5절의 실험(`test_c105_review_loop_44.py`의 `LostExampleTest`)과 9바퀴의 오류 3의 시험(`test_c50_review_fixes.py`)을 다시 돌렸습니다. 이 일의 기록은 `docs/reviews/2027-01-01-review-loop-49.md` 7절입니다.

- 49바퀴의 기록 5절이 넘긴 것(기능의 `check`가 답이 없는 걸음을 말하지 않음): 닫힘

## 모듈: goethe-playground (끝자리)

- 검사기와 언어 안내서가 바뀌어 `site/`를 다시 찍었습니다. 화면의 코드는 바꾸지 않았습니다. 행 하나를 지운 진술의 출력에서 예시의 충돌에 까닭이 붙어, 그 줄을 인용한 `docs/design.md` 2절과 `test_press.py`의 기대 하나를 고쳤습니다.

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-106의 행을, §4에 C-106 절을, §5.3에 C-106의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-106을 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-106을 넣었다.
