# 5단계의 감사 열, 살아 있는 별지, 연습 5의 전환 도판 (2026-11-28, PG-07c)

설계 문서 10절 5단계의 셋째 단위(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것"의 PG-07c 행)를 확인한 기록입니다. 닫는 조건은 조건 3 가운데 감사 도판의 미달 8 → 5 → 2 → 0이고, 이것으로 연습 5를 화면에서 끝낼 수 있습니다. 값은 이 단위의 `site/`(`main` 35b6d0b 위)에서 잰 것입니다.

> 3. 6장의 감사 도판에서 미달이 8 → 5 → 2 → 0으로 준다(cur 3절 레슨 11). 연습 6에서 미달 6건이 나온다(재실행 15).

## 환경

| 항목 | 값 |
| --- | --- |
| 기기 | Claude Code 클라우드 세션의 Linux 컨테이너(x86_64) |
| 네이티브 | Python 3.13(기본), 3.9.25와 3.14.6(`uv python install 3.9 3.14`로 들임) |
| 브라우저 | 컨테이너에 미리 깔린 헤드리스 Chromium(Playwright의 chromium-1243, Chromium 158) |
| Pyodide | `cdn.jsdelivr.net`이 막혀 있어 `press/versions.json`과 같은 판(314.0.8)을 `npm pack pyodide@314.0.8`로 받고 Playwright의 `route`로 그 요청에 대 주었습니다 |
| 구동기 | 저장소의 `tools/selftest_browser.py`를 고치지 않고 돌렸습니다(저장소 밖 가상환경의 `playwright==1.59.0`, 실행 파일 경로와 `route`만 덧대는 감싸는 스크립트) |

## 감사 열 (조건 3의 감사 도판)

도판 6-3은 도판 6-2 바로 뒤에 있습니다. 열 k는 한 폴더의 빈 장부에서 쌓는 명령의 앞 k개와 `audit place_order.goethe`를 차례로 돌린 것입니다. 빌드가 열마다 격리 실행 층과 별도 프로세스의 CLI를 함께 돌려 글자까지 같은지 보고, 미달 건수가 조판 지시서의 `expect`와 다르면 멈춥니다.

| 열 | 앞서 돈 명령 | 명령별 종료 코드 | 감사의 결과 줄 | 미달 |
| --- | --- | --- | --- | --- |
| 빈 장부 | 없음 | 1 | `결과: 실패. 요구 증거 미달 8건.` | 8 (lifecycle, A1, I1~I5, L1) |
| `check` | `check place_order.goethe` | 0, 1 | `결과: 실패. 요구 증거 미달 5건.` | 5 (lifecycle, A1, I2, I5, L1) |
| `test` | 위에 `test place_order.goethe --impl order_service.py` | 0, 0, 1 | `결과: 실패. 요구 증거 미달 2건.` | 2 (A1, L1) |
| `monitor` | 위에 `monitor place_order.goethe log_ok.jsonl` | 0, 0, 0, 0 | `결과: 통과. 문장 9개 가운데 8개가 요구한 증거를 갖췄고, 1개(A2)는 증거 없이 신뢰합니다.` | 0 |

A2(`requires assumed`)는 네 열 모두 "신뢰"입니다. 감사마다 "주의 1"(승인이 기록 파일에 묶여 있지 않음)이 있습니다(원본 그대로).

워커는 이 열을 돌리지 못합니다. PG-07b에서 워커의 `test --impl`이 종료 2로 끝났고(구현을 별도 프로세스로 돌리는데 Pyodide에는 프로세스가 없음), 감사도 장부의 `test`를 별도 프로세스로 다시 돌려 확인합니다(`goethe_lang/evidence.py`의 `_test_apart`. 다시 돌리지 못하면 증거가 없는 것으로 봄). 그래서 빌드가 열마다의 결과를 `plates.json`의 `stages`에 싣고 책은 그것을 놓습니다(연습 6과 같은 꼴). 빌드에서 이 열은 한 번에 약 15초입니다(같은 프로세스에서는 도판 6-2와 결과를 함께 씀).

## 연습 5의 전환 도판

`place_order.goethe`(68행)와 `place_order_v2.goethe`(67행)를 줄 단위로 견준 달라진 줄은 원본 30, 31, 48행, v2 30, 47행입니다(11행이 빠지고 12행에 PaymentApproved가 더해짐, I5의 `requires checked, tested` → `requires tested`). 조판에서는 원본의 11행과 12행의 행, I5의 `requires` 줄, v2의 12행과 `requires` 줄, 그리고 두 판의 원문의 그 줄입니다.

## 브라우저 (조건 3과 5의 그 몫)

(selftest 결과를 여기에 적는다)

## 만든 것의 크기

| 항목 | 35b6d0b | 이 단위 |
| --- | --- | --- |
| `site/ch06.html` | 29,635 | 37,454 (도판 6-3) |
| `site/ch11.html` | 115,058 | 144,694 (연습 5의 두 판의 조판과 원문) |
| `site/engine/plates.json` | 96,182 | 109,692 (감사 열의 네 열) |
| `site/engine/selftest.json` | 398,310 | 417,657 (감사 열의 견본 넷) |

## 시험 시간

묶음 PR #114(`main` 35b6d0b)의 `--full`에서 `goethe-playground: 빌드의 테스트`(3.9)가 1172.1초로 검사마다의 제한 1200초에 28초 남았습니다. 이 단위를 시작할 때 같은 커밋을 이 세션에서 `--full`로 돌리면 894.0초였습니다(동시에 도는 검사의 부하로 크게 흔들립니다). 시험마다의 시간은 `unittest.TextTestResult`의 startTest/stopTest로 3.9 단독(다른 검사 없이)에서 쟀습니다.

| 시험 | `main` 35b6d0b | 이 단위 |
| --- | --- | --- |
| `test_press` 전체 | 506.2초(시험 267개) | 365.2초(시험 277개) |
| `BuildTest.test_check_passes_on_committed_site` | 153.0초(별도 프로세스의 `build.py --check`) | 같은 프로세스의 빌드 한 번을 세 시험이 함께 씀 |
| `BuildTest.test_check_flags_files_the_build_did_not_write` | 59.1초(같은 프로세스의 `build.main(["--check"])`) | (위와 같음) |
| `AuditColumnTest`(새로) | — | 21.8초(감사 열을 처음 돌리는 몫. 그 뒤의 빌드는 결과를 다시 씀) |

별도 프로세스의 `build.py --check`는 `scripts/check.py`의 검사 `pg-site`(커밋된 site/ 와 원본의 일치)가 두 판(3.9, 3.14)에서 같은 명령으로 돌리므로 `test_press`에서는 돌리지 않습니다. 남은 파일은 진짜 `site/`에 파일을 만들지 않고 산출물에서 한 파일을 빼서 봅니다. 이 단위의 `--full`에서 잰 값은 PR 본문의 확인 칸에 적습니다.

## 글꼴

`tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`를 새로 썼습니다(고른 글자 632 → 642자, 찍힌 본문 글자 620 → 630자). 더해진 글자는 PG-07b의 승인본 글자(①~⑧, 밀, 펴)이고, 이 단위의 새 글(열 머리 "빈 장부", 방주의 안내)은 새 글자를 더하지 않았습니다. 고른 조각은 27개 그대로이고 woff2와 `book.css`의 본명조 구간은 바뀌지 않았습니다. 그 뒤 `fetch_fonts.py --check`가 통과합니다.
