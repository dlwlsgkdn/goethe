작업: C-106
제목: 진술이 답하지 않는 걸음이 있는 예시를 `check`가 통과로 말하지 않고 까닭과 함께 충돌로 적음
약화: 없음
상태: C-106 완료

## 모듈: goethe-lang (끝자리)

평가 반복 49바퀴의 기록 5절이 넘긴 것입니다. 프로젝트 세션이 50바퀴 앞에 먼저 고치기로 했습니다. **강화: 기능의 예시에 진술이 답하지 않는 걸음이 있으면 통과하던 `check`가 충돌로 실패합니다(결정 486). 예시가 어긋난 진술에는 기능의 `test`도 구현을 돌리지 않고 `tested` 증거를 남기지 않습니다(결정 487).** 저장소의 진술 가운데 `check`가 새로 실패하는 것은 시험 자료 하나(`tests/fixtures/c50/counter/count_up_down.goethe`)입니다.

- **맞는 행이 없거나, 둘 이상이거나, `impossible` 행에 닿거나, 값이 정해지지 않는 걸음이 있는 예시는 충돌입니다.** 까닭과 몇째 걸음인지를 적고, 종료 코드는 1이며, 증거를 남기지 않습니다. 까닭의 글은 `diff`가 이전 예시에 쓰는 것과 같습니다.
  - 전에는 그 걸음을 상태를 바꾸지 않은 것으로 치고 지나갔습니다. 예시의 값이 타입에는 들고 범위의 `values`에는 없으면 탐색도 그 걸음을 보지 못하므로, `expect`가 우연히 맞으면 "통과 E1"이라 하고 `checked` 증거를 남겼습니다.
  - 범위의 `values`에 없는 값을 예시에 적는 것은 그대로 받습니다. 그 걸음에 맞는 행이 하나이면 전과 같습니다.
  - `ignored`와 `handled by`로 끝난 걸음, 버린 사건, 깨진 가정이 `impossible` 행이나 빈 칸에 닿아 경보만 내는 걸음은 진술이 정한 답이라 그대로 돌립니다. `drop` 없는 가정을 깬 사건을 표대로 처리하다 맞는 행이 하나가 아니면 답이 없는 것입니다. `monitor`가 전부터 그렇게 봅니다.
- **진단 코드 `example-step-skipped`를 없앴습니다.** 값이 정해지지 않는 걸음(한계 밖의 셈, 0으로 나눔)에 C-50이 붙이던 주의입니다. 그 주의가 말하던 것(어느 식이 왜 정해지지 않는지와 몇째 걸음인지)은 충돌의 까닭에 그대로 있습니다.
- **기능의 `test`는 예시가 하나라도 어긋나면 구현을 불러오지 않고 1로 끝납니다.** `expect`가 거짓인 예시, 답이 없는 걸음이 있는 예시, 거짓인 명제를 인용한 예시(결정 407)가 그렇습니다. "진술 자체가 check 를 통과하지 못합니다."를 적고, 예시만 어긋난 때에는 그 아래에 어긋난 예시를 `check`와 같은 줄로 적습니다. 함수와 결정표의 `test`는 전부터 돌리지 않았고, 이제 같은 줄을 함께 적습니다. 예시가 범위에 없는 개체를 가리키면 `check`처럼 2로 멈춥니다.
- **`questions`는 그런 예시가 있는 진술에서 변이를 만들지 않고 충돌로 끝납니다.** 변이에서만 답이 없는 걸음은 전처럼 그 변이를 기각하지 않으므로, 질문의 수는 그대로입니다.
- **`diff`의 자체 검사가 그런 예시를 두 진술에 저마다 적습니다.** 전에는 같은 꼴의 두 진술을 "동치"라고 했습니다. 이전 예시의 충돌의 글은 "새 표에 1번째 걸음 …"이 "표에 1번째 걸음 …"으로 바뀌었습니다. 깨진 가정을 표대로 처리하던 걸음의 행이 새 진술에서 없어진 것도 이제 충돌로 적습니다.
- **`audit`은 전의 `check`와 `test`가 그런 진술에 남긴 증거를 다시 돌려 무효로 합니다.** `tested`의 까닭은 "진술이 check 를 통과하지 못해 구현 … 을(를) 다시 대조하지 않았습니다"입니다. 전에는 진술이 통과하지 못한 때에도 구현을 다시 돌린 것이 통과하지 않았다고 했습니다.
- `--json`에서는 `example-conflict`의 `params.form`이 `unanswered`이고 까닭이 `params.detail`입니다. 예시만 어긋나 돌리지 않은 `test`의 결과에는 `conflicts`가 있습니다.
- 함수와 결정표의 `check`는 전부터 같은 꼴을 충돌로 적었고 그대로입니다. `monitor`의 판정도 그대로입니다.
- `guide-ai.md` 6절과 8절, `guide-human.md` 7절, 언어 안내서 11장 4절과 12장 4절에 이 규칙을 적었습니다.
- 시험 `tests/test_c106_example_steps.py`와 적합성 사례 `c106-*` 21개를 더했습니다. 기대나 자료가 바뀐 기존 시험은 셋입니다. `test_c50_review_fixes.py`는 주의를 기대하던 둘을 충돌을 기대하도록 고치고, 같은 자료로 포화의 알림을 보던 것은 그 예시만 뺀 `fixtures/c50/counter-fit/`으로 옮겼습니다. `test_c105_review_loop_44.py`는 답이 없는 걸음이 있는 예시를 그대로 둔 새 진술의 `check`가 통과하기를 기대하던 것을 고쳤습니다. `test_c65_principles.py`의 20번은 예시의 충돌만으로도 1이 되므로 표의 오류가 나는 것까지 봅니다. `prototype/demo_output.txt`의 2단계도 그 충돌의 줄 하나가 바뀌었습니다. 기대가 바뀐 기존 사례는 열아홉이고 종료 코드는 모두 그대로입니다. 열둘(`c01-demo-2-check-missing-row`, `c01-guard-overlap`, `c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c20-f13-diff-both-fail`, `c20-f13-diff-old-fails`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c56-json-reactions-impossible-reached`, `c56-reactions-impossible-reached`, `c56-reactions-unknown-basis`, `c105-diff-example-lost`)은 전부터 실패하던 진술의 충돌에 까닭이 붙거나 그 까닭의 "새 표에"가 "표에"로 바뀌었습니다. 다섯(`c03-json-spec-not-checked`, `c61-json-questions-spec-broken`, `c76-json-check-undefined-reason`, `c105-json-diff-example-renamed`, `c105-json-diff-example-unreceived`)은 `--json`에 실리는 `guide-ai.md` 8절의 대응의 글이 바뀌었습니다. 둘(`c50-limit-saturated`, `c50-json-limit-saturated`)은 9번째 걸음에서 한계를 넘는 예시 E2만 뺀 `fixtures/c50/counter-fit/`으로 옮겨, 보던 것(포화의 알림과 통과)을 그대로 봅니다.

이전 평가의 실험: 49바퀴의 기록 5절의 실험(`test_c105_review_loop_44.py`의 `LostExampleTest`)과 9바퀴의 오류 1과 3의 시험(`test_c50_review_fixes.py`)을 다시 돌렸습니다. 이 일의 기록은 `docs/reviews/2027-01-01-review-loop-49.md` 7절입니다.

- 49바퀴의 기록 5절이 넘긴 것(기능의 `check`가 답이 없는 걸음을 말하지 않음): 닫힘
- 9바퀴의 오류 3(예시의 걸음이 한계를 넘으면 말없이 건너뜀): C-50이 주의로 닫은 것을 충돌로 올림. 결정 486이 그 주의를 대체함

## 모듈: goethe-playground (끝자리)

- 검사기와 언어 안내서가 바뀌어 `site/`를 다시 찍었습니다. 화면의 동작은 바꾸지 않았습니다. `static/workshop.js`는 없어진 주의를 말하던 주석만 고쳤고, `static/selftest.js`의 행 하나는 그 주의 대신 까닭이 붙은 충돌 둘이 저마다 제 예시의 줄로 가는 것을 봅니다. 행 하나를 지운 진술의 출력에서 예시의 충돌에 까닭이 붙어, 그 줄을 인용한 `docs/design.md` 2절과 `test_press.py`의 기대 하나를 고쳤습니다.

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-106의 행을, §4에 C-106 절을, §5.3에 C-106의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-106을 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-106을 넣었다.
