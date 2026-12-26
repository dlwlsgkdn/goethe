작업: C-64
제목: 뜻 없이 통과하는 줄을 오류로 올리고, 소유자가 정한 검사기의 판정과 출력을 넣음
약화: 없음
상태: C-64 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-26에 정한 것의 반영입니다(결정 334의 2~4, 336~342). 2026-12-06에 정했으나 기록에 빠져 있던 결정 343도 적습니다. 새 문법은 없습니다.

#### 통과하던 것이 실패로 바뀝니다

- **뜻 없이 통과하던 줄(결정 336).** 검사기가 뜻을 읽지 않고 말없이 통과시키던 줄이 읽을 때의 오류(종료 코드 2)가 됩니다. 예전에는 모두 0이었습니다.
  - `clause-unread`: 위임, 관할 밖, 예시의 문장 아래 `requires`. 기한과 가정의 문장 아래 `given`. 불변식의 문장 아래 `since`.
  - `observes-line`: `observes`에서 `received`, `emitted`, `state`, `timer`가 아닌 줄. 맨 `none`도 듭니다. 읽는 필드가 없으면 `state : none`으로 적습니다.
  - `section-text`: 절의 머리 줄에서 절 이름 뒤의 글(`within the hour`). `lifecycle`의 대상과 `resting:`, `reactions`의 엔티티는 그대로 받습니다.
  - `given-twice`: 같은 불변식의 둘째 `given` 줄. 예전에는 앞의 것을 버렸습니다. 한 줄에 쉼표로 이어 적습니다.
  - `broken-action`(있던 코드): `opaque` 가정의 `if broken`에서 `emit <사건>`으로 읽히지 않는 글(`shout loudly`). `drop`은 예전처럼 받습니다.
- **넘긴 칸의 경보(결정 338).** `handled by` 칸에 닿은 사건이 `drop` 없는 가정이나 타이머를 깨면 `test`가 `if broken`의 경보가 있는지 견줍니다. 빠뜨린 구현은 실패(1)입니다. 예전에는 `monitor`만 보았습니다. 서로 다른 상태의 넘긴 칸에 나눠 닿아 깨지는 것과, `drop`이 있는 가정이 그 칸의 사건 수로 깨지는 것은 여전히 `monitor`만 봅니다. 그 칸의 다른 동작과 상태는 견주지 않고, `tested N cases`의 건수도 그대로입니다. 어댑터에도 그 칸의 사건이 갑니다. 경보가 걸리기 전에 끝나거나 프로토콜을 어기면 판정하지 않고 수만 적습니다(`docs/adapter-protocol.md` 2절과 7절). 그 칸에서 시간 제한 안에 답하지 않는 구현은 다른 칸에서처럼 오류(2)입니다. 예전에는 그 칸의 사건을 넣지 않아 드러나지 않았습니다.

소유자가 정한 열한 꼴 가운데 없는 기능을 가리키는 `given`(`given Nowhere.I9`)은 고치지 않았습니다. 무엇이 없는 기능인지 지금 규칙으로 정해지지 않습니다.

#### 출력이 늘어납니다(판정과 종료 코드는 그대로)

- `expand`와 `audit`가 적지 않아도 정해지는 것 둘을 "적지 않음"으로 한 번 적습니다(결정 337). 행에 적지 않은 `(changes)` 필드는 그대로라는 것과, 범위에 적지 않아 0에서 시작하는 필드의 이름입니다. `--json`에는 `unwritten`(`audit`는 `reliance.unwritten`)이 있습니다.
- 불변식이 포화된 횟수를 읽어 탐색에서는 성립했지만 실제 횟수로는 깨지는 시나리오를 찾으면, `check`가 그 불변식의 번호와 시나리오를 `주의`(`saturated`의 꼴 `invariant`)로 적습니다(결정 334의 4). 찾지 못했다고 성립한다는 뜻은 아닙니다.
- `test`의 "견주지 않음" 줄이 넘긴 칸의 경보를 따로 견준 수를 적습니다. `--json`의 `skipped`에 `alerts_compared`, `alerts_blocked`, `alerts_dropped`가 늘었습니다.
- `observes` 절이 없다는 오류(`missing-section`)가 `none` 대신 `state : none`을 권합니다. 맨 `none`은 이제 읽지 못합니다.
- 넘긴 칸의 걸음을 적는 글이 `reactions` 표의 행을 `reactions #n`으로 적습니다. 예전에는 표와 상관없이 `lifecycle #n`이었습니다.
- `--json`의 `format`은 4 그대로입니다.

#### 문서와 기록

- 결정 334의 2와 3에서 초안 표시를 뗐습니다. 아직 묶이지 않은 C-63의 항목이 초안이라고 적은 것(상한 100, 넘으면 오류, 식의 `count of`는 3에서 멈춤)을 소유자가 그대로 정했습니다.
- 결정 336~343을 더했습니다. 언어의 대원칙과 부딪칠 때의 차례(339), 법칙의 표를 둘 곳(340), 내보내는 사건의 차례에는 뜻이 없다는 것(341), 새 문서 `docs/principles.md`(342), 치트북의 산술 관용구 표(343)입니다. 그 글과 표는 다음 작업이 씁니다. 결정 230의 임시 단언(937px)이 판면 612px의 단언으로 대체된 것도 적었습니다.
- 말없이 넘긴다고 적은 글을 지금 동작대로 고쳤습니다(`docs/guide-ai.md`, `docs/guide-human.md`, `docs/cheatsheet.md`, `docs/adapter-protocol.md`, 언어 안내서 머리말, 1장, 4장, 6장, 7장, 9장, 12장, 13장, 14장, 부록 가, 다, 라).
- 새 규칙에 걸린 시험 자료 `tests/fixtures/c54/switch/take.goethe`의 `if broken: escalate to human`을 `emit Waved`로 고쳤습니다.
- macOS의 Python 3.14에서 실패하던 시험 하나(`tests/test_c18_adapter.py`의 `test_replies_the_checker_cannot_hold_are_protocol_violations`)의 고정 자료 `tests/fixtures/c18/cart_adapter`가 보내는 JSON을 10만 겹에서 40만 겹으로 올렸습니다. 그곳의 스레드는 스택이 16MB라 3.14가 10만 겹을 읽어 냈습니다. 검사기는 바뀌지 않았습니다. 그 어댑터의 해시를 적는 기대 출력 `c18-test-adapter-pass`의 한 줄도 맞췄습니다.

새 시험은 `tests/test_c64_silent_lines.py`이고, 주문 접수의 기능, 어휘, 범위의 줄을 하나씩 지워 어느 명령의 출력도 그대로인 줄이 없는지 보는 '지워 보기'가 듭니다. 새 적합성 사례는 `c64-*` 14개이고 고정 자료는 `tests/fixtures/c64/`입니다. 기대 출력이 바뀐 기존 사례는 51개이고 종료 코드는 모두 그대로입니다. 까닭은 `tests/README.md`에 있습니다.

## 모듈: goethe-playground (끝자리)

- 새 어휘 틀의 뼈대(`frames/newvocab/skeleton.goethe`)에서 `observes` 아래의 `none`을 `state : none`으로 고쳤습니다. 맨 `none`은 이제 읽지 못합니다(goethe-lang 결정 336). 틀의 카드가 보이는 진단은 그대로입니다.
- C-64의 검사기와 문서로 `site/`를 다시 찍었습니다. 작업실의 검사기도 위의 새 오류를 냅니다.

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-64의 행을, §4에 C-64 절을, §5.3에 C-64의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-64를 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-64를 넣었다.
