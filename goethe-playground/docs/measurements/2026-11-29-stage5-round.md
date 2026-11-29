# 5단계의 서장 도판과 다리, 진행 표시, 독해 기록 (2026-11-29, PG-07f)

설계 문서 10절 5단계의 여섯째 단위(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것"의 PG-07f 행)를 확인한 기록입니다. 이 단위는 번호 붙은 조건을 닫지 않고, 조건 7의 기록(연습 1과 5에서 두 얼굴 각각으로 찾은 수)의 재료가 되는 독해 기록을 둡니다. 값은 이 단위의 `site/`(`main` 2a98cf2 위)에서 잰 것입니다.

## 환경

| 항목 | 값 |
| --- | --- |
| 기기 | Claude Code 클라우드 세션의 Linux 컨테이너(x86_64) |
| 네이티브 | Python 3.13(기본), 3.9.25와 3.14.6(`uv python install 3.9 3.14`로 들임) |
| 검사기 | goethe-lang 0.2.16(`main` 2a98cf2의 `goethe-lang/prototype/`) |
| 브라우저 | 컨테이너에 미리 깔린 헤드리스 Chromium(Playwright의 chromium-1243) |
| Pyodide | `cdn.jsdelivr.net`이 막혀 있어 `press/versions.json`과 같은 판(314.0.8)을 `npm pack pyodide@314.0.8`로 받고 Playwright의 `route`로 그 요청에 대 주었습니다 |
| 구동기 | 저장소의 `tools/selftest_browser.py`를 고치지 않고 돌렸습니다(저장소 밖 가상환경의 `playwright==1.59.0`, 실행 파일 경로와 `route`만 덧대는 감싸는 스크립트) |

## 서장 도판의 글 (검사기의 글 그대로)

도판마다 빌드가 격리 실행 층과 별도 프로세스의 CLI로 돌려 글자까지 같은지 보고, 시험(`RoundTest`)이 네이티브 CLI의 출력과 다시 견줍니다.

| 도판 | 진술 | 명령 | 종료 | 실은 것 |
| --- | --- | --- | --- | --- |
| 0-1 | 없음 | 없음 | | 의뢰서 9번 "취소된 주문에 결제 승인이 뒤늦게 오면 환불을 요청합니다. …" |
| 0-2 | `place_order_missing_row.goethe` | 없음 | | 생애 주기 표의 in 칸 Cancelled 묶음. 12행(30행) 하나 |
| 0-3 | `place_order_missing_row.goethe` | `check` | 1 | 교정지 4, 9, 10, 35행: `오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다`, `오류  [lifecycle] 빈칸에 도달: 상태 Cancelled 에서 사건 PaymentApproved`, `시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)`, `결과: 실패. 위 오류를 해결해야 합니다.` |
| 0-4 | `place_order.goethe` | `check` | 0 | 같은 묶음 11행, 12행(30–31행)과 교정지 35행 `결과: 통과. 'checked up to small' 증거를 장부에 기록했습니다.` |
| 0-5 | `place_order.goethe` | `questions` | 0 | 교정지 42–46행: `질문 1 / 8     대상: lifecycle #2 의 emits OrderRejected`부터 `어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]`까지 |
| 0-6 | `place_order.goethe` + E3 | 없음 | | `E3  trace: Submit(o1), Submit(o3)`, `expect: o3.state equals Draft and count of OrderRejected(o3) equals 1`(`manuscript/qa.json`의 q1 [현재 진술]) |
| 0-7 | `place_order.goethe` + E3 | `check`, `questions` | 0, 0 | check 36행 `통과  E3  …`, 38행 `결과: 통과. …`, questions 37행 `이미 답한 변이 3개  (examples 가 배제합니다)`, 42행 `사람이 답해야 하는 질문 6개` |

0-3의 "빈칸 오류 두 줄"은 닫힘 검사의 빈칸 줄과 유한 범위 탐색의 "빈칸에 도달" 줄로 읽었습니다. 같은 교정지의 닫힘 검사에 있는 다른 오류 한 줄(`observes 의 송신 사건 RefundRequested 을(를) 내보내는 행이 없습니다`)은 빈칸이 아니어서 싣지 않았습니다.

## 브라우저

(selftest 의 결과를 이 아래에 적습니다.)

## 만든 것의 크기

| 항목 | 2a98cf2 | 이 단위 |
| --- | --- | --- |
| `site/round.html` | 없음 | 13,248 |
| `site/index.html` | 6,762 | 7,369 (11장 아래 연습 목록) |
| `site/ch12.html` | 3,688 | 4,424 (다리) |
| `site/static/book.js` | 70,123 | 78,366 |
| `site/engine/selftest.json` | 453,280 | 499,079 (서장 도판의 견본: 교정지 다섯 벌과 도판의 HTML) |
| `site/engine/proofs.json` | 135,865 | 136,304 (연습 1, 5 의 정답표 `key`) |

본명조 조각은 그대로입니다(30개, 1,265,064바이트). 새 쪽이 하나 늘어 `static/fonts/noto-serif-kr.json`의 `basis`(쪽 목록, 고른 글자 739 → 743자, 찍힌 본문 글자 728 → 732자)만 `tools/fetch_fonts.py`로 다시 썼습니다.
