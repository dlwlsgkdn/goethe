작업: C-54 다
제목: goethe 2 2단계의 다. 생애 주기 한 칸과 `reactions` 표의 여러 갈래
약화: 한 칸(`reactions` 표에서는 한 사건)의 여러 갈래를 구문의 짝 대신 탐색이 도달한 값에서 확인하므로, 짝이 아닌 갈래는 범위가 작으면 겹침이나 빈틈을 놓칠 수 있다(결정 259의 알려진 한계. 짝으로 쓴 진술의 판정은 그대로)

## 모듈: goethe-lang (끝자리)

goethe 2 2단계의 셋째 단위 다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 다. 생애 주기 한 칸과 `reactions` 표의 여러 갈래)입니다. 통과하던 기존 진술의 판정과 글은 바꾸지 않았습니다(결정 273). 바뀐 것은 지금 오류인 꼴을 받게 한 것(결정 259, 263)과, 그 오류를 고정한 사례와 시험, 2행을 되돌린 번호표 예시, PR #199의 남은 질문 6대로 고친 `construct-place`의 공통 글입니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 여러 갈래(결정 259)

닫힘 검사의 `guard-pair`("조건 확인 필요: … 구문만으로는 알 수 없습니다")를 지웠습니다. 한 칸(`lifecycle` 표의 상태와 사건, `reactions` 표의 사건)에 조건 행을 몇 개든 둘 수 있고, 탐색이 도달한 값마다 정확히 하나가 성립하는지만 봅니다(이미 있던 탐색의 `guard`. "조건이 정확히 하나만 성립해야 하는데 n개가 성립합니다"). `less than 3`과 `equals 3`, 세 갈래, 쪽을 바꾼 `3 equals …`과 `… is not 3`, 열거의 값을 모두 적은 갈래가 통과합니다. 범위가 작으면 겹침이나 빈틈을 놓칠 수 있습니다(결정 259의 알려진 한계, 위 약화). 진단 레지스트리에서 `guard-pair`를 지웠고, `guard`의 안내는 "같은 칸의 조건이 탐색이 도달한 값에서 겹치거나 빈다", "함께 나온 시나리오의 값에서 조건이 정확히 하나만 성립하도록 조건을 고친다"로, `overlap`의 안내는 "조건으로 나눌 때는 when 칸에 겹치지 않고 모두 덮는 조건을 쓴다", "생애 주기 표와 `reactions` 표에서 조건 행과 한 칸에 둘 수 있는 끝은 근거가 있는 `impossible since <근거>` 행 하나다"로 고쳤습니다.

#### 조건 행과 `impossible since <근거>` 행(결정 263)

조건 행들과 `impossible since <근거>` 행 하나가 같은 칸에 있으면 짝으로 받습니다. 그 `impossible` 행은 "조건 행이 하나도 성립하지 않음"을 덮습니다. 탐색에서 조건이 하나 성립하면 그 행, 하나도 성립하지 않으면 `impossible` 행에 닿아 `impossible-reached`, 둘 이상이면 `guard`입니다. 가장 좁은 꼴로, 모든 전이 행에 `when`이 있고 끝이 `impossible` 행 하나일 때만 짝으로 봅니다(새 `core.impossible_pair`를 닫힘 검사, 모델의 걸음, 탐색이 함께 씀). 조건 행이 `ignored`나 `handled by` 행, 둘 이상의 `impossible` 행과 섞인 칸과, 조건 없는 행(`any`)이 `impossible` 행과 함께 있는 칸은 지금처럼 `overlap`입니다. 짝인 칸에서 실제 횟수로 다시 걸어 `impossible` 행에 닿는 걸음에는 포화의 알림을 붙이지 않습니다(그 걸음은 실제로도 오류).

#### `audit`의 겹침·빈틈

`G`와 `not G`, 결정 199의 두 짝은 그대로 `구문으로(…)`이고, 조건 행 하나는 그대로 `탐색으로(도달한 값에서 조건이 늘 성립)`입니다. 구문 짝이 아닌 여러 갈래는 `탐색으로(도달한 값에서 정확히 한 갈래가 성립)`로 적습니다(고치기 전에는 짝이 아닌데도 `구문으로(G와 not G)`라고 적었음). `--json`의 `reliance.branches`에는 그런 갈래에만 `by: "explored"`를 더하고, 결과의 판은 올리지 않았습니다(C-52의 `unreached_cells`처럼 있을 때만 있는 키). `impossible` 행은 갈래에 들지 않습니다.

#### `construct-place`의 공통 글(PR #199의 남은 질문 6, 결정 288)

"쓸 수 있는 자리는 always 문장, within 문장의 조건, examples 의 expect 입니다"를 "…, examples 의 expect, 함수의 requires 이고, 결정표의 칸은 between A and B inclusive 만 받습니다"로 고쳤습니다(결정 120, 290). 결정표의 머리 행의 꼴(`decision-head`)의 끝도 함수의 `requires`를 적습니다. 안내의 "`when` 칸이면 `G`와 `not G`의 짝으로 쓴다."는 "`when` 칸이면 그 구문 없이 쓴 조건으로 고친다."로 고쳤습니다.

#### 예시와 문서

- 번호표(`docs/proposals/goethe-2-examples/dispenser/issue_ticket.goethe`)의 2행의 `when`을 제안 문서대로 `dispenser.upcoming equals 3`으로 되돌렸습니다. `check`의 출력은 같습니다.
- 8절의 자판기 전문 `Vend`를 `docs/proposals/goethe-2-examples/vend/`(어휘 `vend.goethe`, 기능 `sell.goethe`, 범위 `vend.world`)에 두었습니다. 8절의 글 그대로에 머리줄의 `grammar: 2`와, 바 전의 검사기가 요구하는 `policy none`만 더했습니다. 범위의 `values Coin`(100, 500, 1000)은 9절의 `audit` 예의 값이고, 새로 고른 값은 처음 값 `m1: credit 0` 하나입니다.
- 짝의 규칙을 적은 17.1의 문서를 고쳤습니다. `docs/guide-ai.md`(§5의 쓸 수 있는 자리와 `when` 칸, §6의 조건 행의 규칙, §8의 생성 구간. 줄 수와 굵은 글은 그대로), 언어 안내서 `docs/language/`의 `05-lifecycle.md`(6절, 8절, 12절, 요약. 8절의 두 상자의 `검사:` 줄), `06-conditions.md`(9절), `14-mistakes.md`(`조건 확인 필요` 행), `appendix-a-grammar.md`(4절), `README.md`(5장의 줄), `02-vocabulary.md`(`construct-place`를 인용한 `검사:` 줄), `docs/cheatsheet.md`(`in`·`on`·`when` 행과 `any` 상자의 `검사:` 줄)입니다. 상자, `검사:` 문단, 표의 칸의 수는 그대로입니다.
- 제안 문서의 8절의 "1단계의 검사기는" 서술 셋과 17.3의 다의 덧붙임을 고쳤습니다. 머리의 상태 줄은 고치지 않았습니다. `goethe-2-examples/README.md`의 번호표 문단을 고치고 2단계의 여러 갈래 절을 더했습니다.
- 새 시험 `tests/test_c54_cells.py`(19개)와 적합성 사례 23개(`c54-cell-*`, `c54-event-*`, `c54-example-vend`), 고정 자료 `tests/fixtures/c54/cells/`를 더했습니다. 기대 출력이 바뀐 기존 사례는 열다섯이고 종료 코드는 모두 그대로입니다(`tests/README.md`의 그 절). 기존 시험은 `test_c37_tables.py`, `test_c44_review_fixes.py`, `test_c50_review_fixes.py`, `test_c51_review_answers.py`의 그 자리와 `test_c37_switch.py`의 주석, `test_c05_constructs.py`의 머리글을 고쳤습니다.

## 모듈: goethe-playground (끝자리)

C-54 다의 검사기와 고친 `goethe-lang/docs/`(`guide-ai.md`, 언어 안내서, 치트시트)로 `site/`를 다시 찍었습니다. 결정 274의 1이 허락한 두 곳을 가장 좁게 고쳤습니다.

- `press/test_press.py`의 `ResultPlacesTest`: 방주의 견본 `fig-m-1`의 1행에 있던 `guard-pair`("조건 확인 필요")가 없어져 1행에는 결과와 라벨이 없고, 2행의 라벨은 그 짝 번호가 빠져 `오류 #1 +4`에서 `오류 +3`이 되었습니다(결과 넷 가운데 첫 표시가 공허함). 그 단언과 스냅숏의 1행·2행과 주석만 고쳤습니다.
- `frames/booking/card.json`의 쓸 수 없는 것 `three-way`: 2행을 거절의 까닭 둘로 나눈 입력은 견본의 범위에서 두 까닭이 함께 성립하는 예약이 없어 결정 259 뒤에는 `check`를 통과합니다. 범위의 고침 하나(`r3`을 같은 방 `R1`로 옮김)를 더해 두 행이 겹치는 값에 닿게 했고(탐색의 `guard`, "2개가 성립합니다"), 제목과 까닭을 "같은 칸의 조건은 도달한 값마다 정확히 하나만 성립해야 한다"는 규칙으로 고쳤습니다.
