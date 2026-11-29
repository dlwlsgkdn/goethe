# 5단계의 7장 문답 도판 (2026-11-29, PG-07d)

설계 문서 10절 5단계의 넷째 단위(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것"의 PG-07d 행)를 확인한 기록입니다. 닫는 조건은 조건 4입니다. 값은 이 단위의 `site/`(`main` bc9be44 위)에서 잰 것입니다.

> 4. 7장의 문답 도판에서 첫 문항에 [현재 진술]을 누르면 `이미 답한 변이 3개`, `사람이 답해야 하는 질문 6개`가 된다. 둘째 문항에 [둘 다 아님]을 누르면 의뢰서의 문장 번호가 보인다.

조건의 수는 이 단위에서 고쳤습니다. 처음 적은 수는 `이미 답한 변이 2개`, `사람이 답해야 하는 질문 1개`였고, 소유자가 2026-11-29에 지금 검사기의 수로 고치게 했습니다(설계 문서 2절 장면 4도 같이 고침).

## 환경

| 항목 | 값 |
| --- | --- |
| 기기 | Claude Code 클라우드 세션의 Linux 컨테이너(x86_64) |
| 네이티브 | Python 3.13(기본), 3.9.25와 3.14.6(`uv python install 3.9 3.14`로 들임) |
| 검사기 | goethe-lang 0.2.15(`main` bc9be44의 `goethe-lang/prototype/`) |
| 브라우저 | 컨테이너에 미리 깔린 헤드리스 Chromium(Playwright의 chromium-1243) |
| Pyodide | `cdn.jsdelivr.net`이 막혀 있어 `press/versions.json`과 같은 판(314.0.8)을 `npm pack pyodide@314.0.8`로 받고 Playwright의 `route`로 그 요청에 대 주었습니다 |
| 구동기 | 저장소의 `tools/selftest_browser.py`를 고치지 않고 돌렸습니다(저장소 밖 가상환경의 `playwright==1.59.0`, 실행 파일 경로와 `route`만 덧대는 감싸는 스크립트) |

## 검사기의 수 (조건 4)

프로젝트 세션이 goethe-lang 0.2.13의 사본에서 확인한 수를 이 단위의 검사기(0.2.15)로 다시 돌렸습니다. 저장소 밖 사본(`commerce.goethe`, `small.world`, `place_order.goethe`, `order_service.py`)에서 `python3 goethe.py <명령> <사본>/place_order.goethe`로 돌린 결과이고, 빌드도 같은 판을 격리 실행 층과 별도 프로세스의 CLI로 돌려 글자까지 같은지 봅니다. 모두 프로젝트 세션이 적은 것과 같았습니다.

| 판 | 명령 | 종료 | 결과 |
| --- | --- | --- | --- |
| 원본 | `questions` | 0 | 변이 35개, 기각 25개, 비활성 1개(I1), 구별되지 않는 변이 1개, 이미 답한 변이 1개, 사람이 답해야 하는 질문 8개. 질문 1 / 8은 대상 `lifecycle #2 의 emits OrderRejected`, 시나리오 `Submit(o1) → Submit(o3)` |
| 원본 + E3(`… equals 1`) | `check` | 0 | `통과  E3  Submit(o1) → Submit(o3)  ⇒  o3.state equals Draft and count of OrderRejected(o3) equals 1` |
| 원본 + E3(`… equals 1`) | `questions` | 0 | `이미 답한 변이 3개  (examples 가 배제합니다)`(정의 line_fits 의 'at least' ⇒ E1, E2, E3 / lifecycle #2 의 emits OrderRejected ⇒ E3 / lifecycle #2 의 다음 상태 Draft → Cancelled ⇒ E3), `사람이 답해야 하는 질문 6개` |
| 원본 + E3(`… equals 0`) | `check` | 1 | `충돌  E3  Submit(o1) → Submit(o3)  ⇒  o3.state equals Draft and count of OrderRejected(o3) equals 0`, `결과: 실패. 위 오류를 해결해야 합니다.` |
| 21행의 next 칸 Draft → Cancelled | `check` | 0 | 상태 1232개, 전이 11022개. `결과: 통과` |
| 21행의 next 칸 Draft → Cancelled | `questions` | 0 | 사람이 답해야 하는 질문 8개. 질문 1 / 8은 대상 `lifecycle #2 의 emits OrderRejected`, 현재 진술 `o3: Draft → Cancelled, emits OrderRejected(o3)  (lifecycle #2)`, 변이 `o3: Draft → Cancelled, emits nothing  (lifecycle #2)` |

E3를 놓은 판에서 질문이 8개에서 6개로 둘 준 것은, E3가 거절의 알림(emits)과 함께 주문의 상태(Draft)까지 적어 질문 3 / 8(lifecycle #2 의 다음 상태: Draft → Cancelled)도 배제하기 때문입니다. 승인된 결과의 글이 이것을 말합니다.

변형 진술은 빌드가 `press/slots.py`의 낱말 자리로 짓습니다(낱말 Draft를 Cancelled로 바꾸므로 그 칸은 네 글자 넓어지고 표의 세로줄은 그 행에서만 어긋납니다. 원문은 도판에 싣지 않습니다). 손으로 줄을 맞춘 사본(같은 너비의 `Cancelled       `)과 검사 결과는 같았습니다.

## 도판

- 문항 1의 인쇄 상태는 지금까지의 도판 7-1(질문 여덟과 끝의 작은 글씨, 판정 줄 `결과: 통과 · 주의 1 · 질문 8`, 교정지)입니다. 답의 자리는 질문 1 / 8의 지문 바로 뒤에 있고, 스크립트가 그 앞에 단추 셋을 붙입니다.
- 문항 2의 인쇄 상태는 도입 글, 변형 진술의 질문 1 / 8의 지문, 판정 줄 `결과: 통과 · 주의 1 · 질문 8`, 교정지(`questions place_order.goethe · 앞서 check place_order.goethe`)입니다.
- 답마다 보일 HTML은 쪽의 `<template>`에 있습니다. 교정지 머리는 쪽 전체에서 21개 → 24개입니다(문항마다 하나, 첫 문항의 [현재 진술]과 [변이] 뒤의 다시 돌린 결과에 하나씩).
- 빌드에서 이 도판은 따로 찍으면 약 36초입니다(사본 넷의 명령 다섯을 격리 실행 층과 CLI로 두 번씩). 빌드 전체에서는 원본의 questions를 다른 도판과 함께 씁니다.

## 브라우저 (조건 4와 5의 그 몫)

`tools/selftest_browser.py`(Chromium 158, 긴 판)의 결과입니다. 커밋 86922d7의 `site/`에서 188개 모두 통과했고 기준 넘음은 1개(끊긴 뒤 기다리던 작업이 1.5초 안에 받아짐: 2215ms. 실패로 치지 않음. PG-07a~c의 기록과 같은 항목)였습니다. 문답 도판의 항목은 열 개입니다.

| 항목 | 결과 |
| --- | --- |
| 문항 q1, q2 의 인쇄 상태(판정 줄, 교정지 머리, 교정지)가 빌드의 글과 같고 답은 감춰져 있다 | 둘 모두 통과 |
| 문항마다 답 단추가 질문의 지문 바로 뒤의 `fieldset`(legend "어느 쪽이 의도입니까?")에 든 실제 단추 셋이고, 이름이 교정지 그대로이며 셋의 계산된 꼴(글 크기, 굵기, 색, 바탕, 테, 여백, 높이)이 같다. 쪽에 "정답"이 없다 | 둘 모두 통과 |
| 답마다 누르면 그 답의 것만 보이고 그 HTML 이 빌드가 찍은 것과 같다. 모든 답 뒤에 의뢰서 3번의 고리(`brief.html#brief-3`)가 보이고, q1 의 [현재 진술] 뒤에 이미 답한 변이 3개와 질문 6개가 보인다. 엔진은 idle 그대로 | 여섯 모두 통과 |

첫 짧은 판에서 [현재 진술]의 견줌 1개가 실패했습니다. 빌드는 `'`를 `&#x27;`로 찍고 브라우저는 그대로 내보내기 때문이어서, 기대도 쪽의 문서에서 한 번 읽어 내보낸 꼴과 견주게 고쳤습니다. PR을 열기 전의 독립 검토로 답의 자리 전체가 알림 영역이던 것(판정 줄만 알리게 고침), 누른 단추가 채움뿐이라 인쇄에서 글이 사라지던 것(먹색 테와 밑줄로 고침), 실패하는 예시의 답에 적힌 `after`를 빌드가 말없이 버리던 것(멈추게 고침)을 고쳤습니다. 위 결과는 고친 뒤의 것입니다.

## 만든 것의 크기

| 항목 | bc9be44 | 이 단위 |
| --- | --- | --- |
| `site/ch07.html` | 28,799 | 61,503 (답마다의 글과 다시 돌린 결과의 교정지 둘이 template 에) |
| `site/engine/selftest.json` | 417,657 | 453,248 (`dialogues`) |
