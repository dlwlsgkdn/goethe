# 3단계의 표 조판과 인쇄 상태 (2026-11-26, PG-05b)

설계 문서 10절 3단계의 완료 판정 조건 2를 확인한 기록입니다. 작업은 `goethe-lang/docs/work/claude-code.md`의 PG-05b(3단계의 둘째 단위)입니다. 검사기와 원고(`goethe-lang/docs/guide-human.md`)는 고치지 않았습니다.

> 조건 2. 스크립트를 끈 브라우저에서 12행이 상태별 표로 보이고, 교정지의 `textContent`가 `demo_output.txt:6-40`과 같다.

## 환경

| 항목 | 값 |
| --- | --- |
| 기기 | Claude Code 클라우드 세션의 Linux 컨테이너(x86_64) |
| 네이티브 | Python 3.13(기본), 3.9.25와 3.14.6(`uv python install 3.9 3.14`로 들임) |
| 브라우저 | 컨테이너에 깔린 Playwright(Node)의 헤드리스 Chromium. `javaScriptEnabled: false`로 열었습니다. 엔진(Pyodide)은 싣지 않습니다 |

## 찍는 것

| 항목 | 값 |
| --- | --- |
| 도판 5-1 | `goethe-lang/prototype/place_order.goethe`의 lifecycle 절(18–32행)을 빌드가 check로 돌린 인쇄 상태. 상태별로 묶은 표, 행 아래의 결과, 원문 보기(`<details>`), 판정 줄, 교정지의 차례입니다(설계 3.1절) |
| 재료 | 표는 `goethe.load()`의 행(`feat.rows`), 결과의 자리는 `goethe.run(["check", …])`의 진단의 `location`, 교정지는 `goethe.render()`의 글입니다. 빌드는 작업실과 같은 격리 실행 층(`press/runner.py`)으로 돌리고, 같은 파일을 별도 프로세스의 CLI로도 돌려 글자까지 같은지 봅니다 |
| 산출물 | `site/ch05.html`이 6,070바이트에서 13,323바이트가 되었습니다. 빌드가 찍는 산출물(`build.py --check`가 세는 것)은 40개 그대로이고, 손으로 쓴 표지와 견본까지 든 `site/`의 파일은 47개 그대로입니다 |
| 시간 | `build_chapters()` 전체(check 두 번: 격리 실행 층과 CLI)가 3.13에서 약 0.4초. 조판기의 세 조각(표, 교정지, 판정 줄)은 한 번에 0.2ms 안팎입니다 |

## 표의 칸 폭

열 폭은 빌드가 센 글자 수로 px를 고정합니다(설계 3.3절, `table-layout: fixed`). 반각은 7px, 칸 사이는 12px입니다.

| 열 | 가장 긴 조각 | 글자 | 폭 |
| --- | --- | --- | --- |
| # (왼쪽 여백에 내어 걺) | — | 4 | 40px |
| on | `PaymentApproved,` | 16 | 124px |
| when | `not all_lines_fit(order)` | 24 | 180px |
| next | `AwaitingPayment` | 15 | 117px |
| emits | `StockReserved per line,` | 23 | 161px |

진술의 네 열은 582px이고 612px 판면에 30px 남기고 듭니다. 설계 3.3절의 계산(16 + 24 + 15 + 23 = 78자, 594px)과 글자 수가 같고, 마지막 열 뒤의 칸 사이를 두지 않아 12px 좁습니다.

## 조건 2: 스크립트를 끈 브라우저

| 폭 | 상태 묶음(행 수) | 보이는 행 | 교정지 `textContent` = `demo_output.txt:6-40` | 쪽의 가로 스크롤 | 표 블록의 가로 밂 | 바깥 출처의 요청 |
| --- | --- | --- | --- | --- | --- | --- |
| 390px | Draft 4, AwaitingPayment 3, Paid 3, Cancelled 2 | 12 | 같음 | 없음 | 264px | 0 |
| 1024px | 같음 | 12 | 같음 | 없음 | 없음 | 0 |
| 1440px | 같음 | 12 | 같음 | 없음 | 없음 | 0 |

- 판정 줄은 세 폭 모두 "결과: 통과 · 오류 0 · 충돌 0"입니다. 8행 아래에는 탐색의 참고("lifecycle #8 은 RefundOrder 기능으로 넘겨서 …")가 판면 폭으로 펴집니다.
- 1024px과 1440px에서 행 번호 칸은 판면의 왼쪽 끝에서 40px 왼쪽(여백)에 놓이고, 진술의 칸은 판면의 왼쪽 끝에서 시작합니다.
- 교정지의 빈 줄은 한 줄 높이(21px)이고, 긴 줄은 접혀 1024px 이상에서 두 줄, 390px에서 네 줄 높이까지 됩니다. 줄 끝의 줄바꿈 글자가 빈 줄을 더 만들지 않습니다. 접힌 줄은 그 줄의 글이 시작하는 칸(라벨 낱말이나 `⇒` 뒤)으로 내어씁니다.
- 실린 글꼴은 Goethe Mono 400과 700(묶음 머리)입니다. 본명조는 아직입니다(PG-05d).
- 390px에서는 표가 판면(358px)보다 넓어 블록 안에서 가로로 밉니다. 행마다 on / when / next / emits를 쌓는 배치(설계 3.7절)는 4단계의 폭별 배치입니다.

## 11행을 지운 진술

조판기가 결과의 자리를 제대로 고르는지 `place_order_missing_row.goethe`로도 찍어 봤습니다(시험 `PlateTest.test_another_statement_typesets_its_own_results`, `TypesetTest`). 살아 있는 도판에서 11행을 지우는 일은 PG-05c입니다.

- 교정지의 `textContent`가 `demo_output.txt:47-81`과 같습니다.
- 빈칸 (Cancelled, PaymentApproved)은 Cancelled 묶음 끝의 점선 빈 행이고, 그 아래에 닫힘의 "빈칸: …"과 탐색의 "빈칸에 도달: …", 시나리오 `Submit(o1) → Cancel(o1) → PaymentApproved(o1)`이 놓입니다.
- 판정 줄은 "결과: 실패 · 오류 3 · 충돌 1", 그 아래 "이 도판 밖: observes, examples E2"입니다. 설계 3.1절의 와이어프레임과 글자까지 같습니다.
- 인쇄 상태(통과한 판)의 글과 줄 단위로 견주면 달라진 줄 일곱에만 표시가 붙습니다(시험 `test_proof_sheet_marks_lines_changed_from_the_printed_state`).

## 낱말을 바꾸지 않음

조판된 칸은 파서가 읽은 행에서 짓습니다. 빌드는 조판기가 실제로 찍은 표의 HTML에서 행마다 번호, 묶음 머리(`in`), 칸의 글을 차례대로 읽어 원문의 칸(주석을 지우고 공백을 하나로 줄인 것)과 견주고, 다르면 멈춥니다. 열의 차례가 바뀌거나 행이 빠져도 멈춥니다(시험 `test_build_stops_when_the_table_would_change_words`). 저장소에서 읽히는 진술 가운데 lifecycle이 있는 11개(`goethe-lang/`과 `frames/`의 `.goethe`)에서 모두 같았습니다(시험 `test_cells_keep_the_words_of_the_source`). 표의 캡션도 절의 머리줄의 낱말 그대로이고, `resting:` 앞의 사이는 CSS가 띄웁니다.

## 검토로 고친 것

PR을 열기 전에 독립된 검토(코드의 정확성, 설계와의 일치, 시험의 타당성, 렌더링의 네 갈래와 발견마다의 반박 검증)를 돌려 확인된 넷을 고쳤습니다.

- 교정지의 줄로 가는 고리가 같은 문장의 진단(행마다의 "공허함")이나 앞부분이 같은 문장(사건 `Cancel`과 `CancelNow`)에서 첫 줄을 가리키던 것. 이제 진단의 차례대로, 검사기가 찍는 꼴과 글자까지 맞춰 줄을 찾습니다.
- 행이 하나도 없는 상태의 빈칸이 칸마다 묶음 머리를 따로 만들던 것. 이제 상태마다 묶음 하나입니다.
- 표의 칸에 `lang="en"`이 없던 것(설계 3.8절). 표에 `lang="en"`을, 행 아래의 검사기 문장에 `lang="ko"`를 줍니다.
- 낱말 대조가 찍힌 칸이 아니라 칸을 짓는 중간값을 보던 것. 위 "낱말을 바꾸지 않음"대로 찍힌 HTML을 봅니다.

## 조건 1을 다시 봄

이 작업의 커밋을 `git archive`로 빈 폴더에 풀고 `site/ch05.html`과 `site/static/book.css`를 지운 뒤 판마다 찍고 대조했습니다.

| 판 | `build.py` | `build.py --check` | 저장소의 `site/`와 |
| --- | --- | --- | --- |
| Python 3.9.25 | 두 파일을 씀 | 종료 0 (파일 40개) | 바이트까지 같음 |
| Python 3.14.6 | 두 파일을 씀 | 종료 0 (파일 40개) | 바이트까지 같음 |
