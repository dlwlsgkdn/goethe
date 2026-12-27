작업: C-66
제목: 평가 반복 18바퀴의 오류를 고치고, 뜻 없이 통과하던 나머지 줄을 오류로 올림
약화: `questions`가 상태 상한에 걸린 변이가 있어도 0으로 끝날 수 있음(예전에는 2). `if broken`이 없는 `opaque` 가정을 `check`가 막지 않음(예전에는 `no-if-broken`, 1)
상태: C-66 완료

## 모듈: goethe-lang (끝자리)

평가 반복 18바퀴의 오류 1~7과 9(출력 쪽), 소유자가 2026-12-26과 27에 정한 것(결정 361~367)의 반영입니다. 새 문법은 없습니다.

#### 통과하던 것이 실패로 바뀝니다

- **받는 사건에서 시작하는 기한.** `monitor`가 받는 사건에서 시작하는 기한(`within 30 minutes of Remind(pill)`)을 잽니다. 예전에는 내보낸 사건에서만 재어, 어긴 로그도 "위반 없음"(0)이었습니다. 표가 처리했거나 `ignored`가 받은 사건에서 겁니다.
- **대상이나 표의 종류가 다른 두 진술의 `diff`.** 이전 범위를 새 진술로 읽지 못하면 동작을 견주지 못했다고 적고(`behaviour-uncompared`) 1로 끝납니다. 예전에는 `KeyError`로 멈추거나, 있는 행을 없다고 적으며 0으로 끝나거나, 이전 범위를 읽지 못한다고 했습니다(2).
- **뜻 없이 통과하던 줄(결정 361).** 읽을 때의 오류(2)입니다. 예전에는 검사기가 말없이 버리거나 받았습니다.
  - `clause-unread`: 가정이 아닌 문장의 `if broken`, 예시가 아닌 문장의 `expect`, 위임과 관할 밖과 예시의 `given`, 불변식이 아닌 문장의 `since`.
  - `clause-twice`, `observes-twice`, `section-twice`: 두 번 적은 `requires`, `if broken`, `expect`와 `received`, `emitted`, `state`와 절. 함수와 결정표의 문장도 같습니다(예전에는 뒤의 것만 읽어, 틀린 `expect`를 앞에 적어도 통과했습니다).
  - `section-empty`: `none` 없이 머리만 둔 `delegated`와 `outside`.
  - `feature-header`, `vocabulary-form`, `world-syntax`: 첫 줄에 덧붙은 글. `world-head`: `world` 줄이 없는 범위.
  - `vocab-line`: `Count` 뒤의 글(`Count at most 1`). `vocab-head`: `type` 줄의 `one of`의 빈 항목. `assumption-form`: 글이 없는 `opaque:`.
- **`opaque` 가정의 `if broken: drop`(결정 363).** `broken-action`(2)입니다. 할 일이 없으면 줄을 뺍니다.

`diff`는 이전 진술도 같은 규칙으로 읽습니다. 이전 판에 위의 줄이 있으면 그 판과의 `diff`는 2로 끝납니다.

#### 막던 것이 통과합니다

- 모든 행이 `ignored`, `impossible since`, `handled by`로 끝나는 `lifecycle` 표가 있어도 어휘의 바른 `effect`를 읽습니다. 예전에는 효과의 대상이 수 필드가 아니라는 오류(2)였습니다.
- `questions`는 변이 하나가 상태 상한에 걸려도 나머지 질문을 냅니다(결정 362). 걸린 변이는 "탐색을 끝내지 못한 변이"로 따로 세고(`mutant-unfinished`), 갈리는 시나리오를 이미 찾았으면 묻습니다. 진술 자체의 탐색이 상한에 걸리면 예전처럼 멈춥니다(2).
- `opaque` 가정은 `if broken`이 없어도 됩니다(결정 363). `prototype/lend_book.goethe`의 A2와 A3에서 `if broken: drop`을 지웠습니다. 판정, 상태와 전이의 수는 그대로입니다.

#### 출력이 바뀝니다(판정과 종료 코드는 그대로)

- 어휘에 선언하지 않은 `emitted` 사건(`emitted-undeclared`)과, `emitted`에 없는 사건을 내보내는 가정과 타이머의 `if broken`(`broken-unlisted`)을 `주의`로 알립니다. 주문 접수는 어휘 `commerce.goethe`가 사건 넷을 선언하지 않아 명령마다 이 주의가 한 줄 붙습니다.
- `test`의 "구현이 한 것"이 내보낸 사건과 함께 구현이 바꾼 상태와 필드를 적습니다.
- 어휘나 범위에서 난 `expr-syntax`, `unit-mismatch`, `number-digits`, `grammar-form`의 할 일이 `world-field`와 같습니다(`ask_human: always`, 금지에 `edit-human-files`). 꼴과 식의 다른 진단도 자리가 어휘나 범위이면 같습니다.
- 표의 대상이 아닌 인스턴스에 바로 붙인 필드의 오류가 그 까닭과 고치는 꼴을 적습니다.
- `diff`와 `questions`의 글에서 내부의 이름(`guard-error`, `no-row`, `Cup.None`)이 없어졌습니다. `reactions` 표의 빈칸에 `(상태 없음)`을 적지 않습니다. `reactions` 표의 행은 `reactions #n`으로 적고, 갈린 것이 경보뿐이면 경보를 적습니다.
- `questions`는 두 선택지가 내보낸 값만 다른 시나리오의 답을 예시로 남길 수 없다고 적습니다. 상태까지 갈리는 더 긴 시나리오가 있으면 그것으로 묻습니다.
- `questions`가 비활성인 문장에 적는 변이의 수에서 탐색을 일찍 멈춘 변이를 뺍니다. 그 문장이 기각하는지 모르기 때문입니다. 주문 접수는 41개에서 40개가 됩니다.
- `--json`의 `format`은 4 그대로입니다. `questions`에 `unfinished`, `unjudged`, `open` 항목에 `recordable`, `note`가 있을 때만 붙습니다.

#### 문서와 기록

- 결정 361~367을 더했습니다. 364(없는 기능을 가리키는 `given`은 막지 않음), 365(넘긴 칸의 경보의 셈은 이대로), 366(포화된 횟수의 주의를 기한에 대는 것은 필요할 때)은 기록만이고, 367(쓰이지 않는 어휘 줄의 참고)의 구현은 다음 작업의 것입니다. 344~360은 PR #222가 씁니다.
- 바퀴 기록 `docs/reviews/2026-12-27-review-loop-18.md`를 더했습니다.
- 새 규칙 때문에 틀리게 된 줄을 고쳤습니다(`docs/design.md`, `docs/guide-ai.md`, `docs/guide-human.md`, `docs/cheatsheet.md`, 언어 안내서 2장, 4장, 7장, 9장, 13장, 14장, 부록 가, 나, 다, 라). 언어 안내서 1장과 12장, 두 `README.md`의 출력 상자도 맞췄습니다.

이전 평가의 실험: 17바퀴의 독립 검토가 넘긴 것 가운데 어휘와 범위에서 난 `number-digits`의 할 일은 닫혔습니다. 열린 것 가운데 아는 것은 치트북 12절의 표에 있습니다.

새 시험은 `tests/test_c66_review_loop_18.py`, 새 적합성 사례는 `c66-*` 24개, 고정 자료는 `tests/fixtures/c66/`입니다. 기대 출력이 바뀐 기존 사례는 221개이고 종료 코드는 모두 그대로입니다. 191개는 새 주의 한 줄과 주의의 수만 다릅니다. 까닭은 `tests/README.md`에 있습니다.

## 모듈: goethe-playground (끝자리)

- 연습 9에서 A1을 `opaque` 가정으로 바꾼 답이 이제 해석 오류(2)입니다. 그 줄 아래에 남는 `if broken: drop`을 검사기가 읽지 못하기 때문입니다(goethe-lang 결정 363). 이 답에는 힌트 9-1 대신 9-5가 뜹니다. 9-1의 글이 이 오류의 말과 다르기 때문입니다. 문항 2의 풀이 ③이 말하는 결과는 `drop`을 뺀 사본으로 빌드가 확인합니다. 승인된 글은 그대로입니다.
- 빌드가 견본의 교정지와 예시 파일의 CLI 출력을 견줄 때 파일 이름의 차이를 뺍니다. 새 주의가 진술의 파일 이름을 적습니다.
- 주문 접수를 돌리는 도판의 판정 줄에 "이 도판 밖: observes"가 붙고, 주의를 세는 판정 줄은 하나 늡니다. 새 주의가 표 밖의 `observes` 절에 걸리기 때문입니다. 도판 5-1에서 11행을 지운 교정지는 `demo_output.txt`의 49~85행과 주의 줄의 파일 이름만 다릅니다. 설계 문서와 자체 검사의 행 번호를 맞췄습니다.
- C-66의 검사기와 문서로 `site/`를 다시 찍었습니다. 작업실의 검사기도 위의 새 오류와 주의를 냅니다.

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-66의 행을, §4에 C-66 절을, §5.3에 C-66의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-66을 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-66을 넣었다.
