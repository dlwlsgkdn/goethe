# 세 브라우저와 휴대 기기 (2026-11-30, PG-07g)

설계 문서 10절 5단계의 완료 판정 조건 5(selftest가 책 전체로 통과), 6의 세 브라우저 몫(키보드만으로 연습 2, 한글 조합 중의 Enter), 8(전화기 한 대)을 확인한 기록입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것"의 PG-07g 행과 "조건 6과 8"). 조건 6의 두 가지는 Chromium, Firefox, WebKit 모두에서 통과해야 5단계가 끝난 것으로 보고, 나머지 selftest 항목의 Firefox와 WebKit 실패는 설계 8.4절대로 기록만 합니다(결정 72의 7).

클라우드 세션이 할 수 있는 몫(Chromium)은 이 작업이 쟀습니다. 할 수 없는 몫(Firefox와 WebKit, 실제 한글 입력기, 전화기)은 소유자가 돌리고 결과를 아래 "소유자의 결과" 칸에 적습니다. 비운 칸은 아직 재지 않은 것입니다.

## 환경 (클라우드 세션)

| 항목 | 값 |
| --- | --- |
| 기계 | 클라우드 세션의 4코어 Linux 컨테이너 |
| 브라우저 | 컨테이너에 미리 깔린 헤드리스 Chromium 158.0.8127.36. Firefox와 WebKit은 없고 새로 받지 않았습니다 |
| Pyodide | 314.0.8(Python 3.14.2). `cdn.jsdelivr.net`이 막혀 있어 `npm pack pyodide@314.0.8`로 받은 파일을 Playwright의 `route`로 대 주었습니다 |
| 구동 | 저장소 밖 가상환경의 Playwright 1.59.0. 저장소의 `tools/selftest_browser.py`를 고치지 않고 import해 브라우저의 실행 파일, Pyodide의 `route`, Google Fonts 요청을 끊는 `route`를 덧댔습니다(책과 작업실의 글꼴은 같은 출처이고, 받지 못하는 것은 selftest 쪽의 글꼴뿐입니다) |

## 조건 5: selftest가 책 전체로

PG-07g 전의 `main`(04d4c47)의 `site/`에서 긴 판(`selftest.html?long=1`과 폭별 배치, 방주, 자리 키보드, 글꼴, 폭별 배치와 대비, 스크립트 없는 책)은 263개(통과 262, 기준 넘음 1)였습니다. 기준을 넘은 것은 전부터 있던 "끊긴 뒤 기다리던 작업이 1.5초 안에 받아진다"(3240ms. 워커를 새로 띄우는 시간이고 1단계 조건 3대로 측정으로만 적습니다)입니다.

앞 단위들이 selftest에 넣지 않은 도판을 찾으려고 책의 쪽마다 `figure.plate`를 세어 selftest의 확인과 견주었습니다. 책의 도판은 26개(서장 0-1~0-7, 3-1, 4-1, 5-1, 6-1~6-3, 7-1, 8-1, 11-1~11-9, 11-7-q, 11-9-q)이고, 다음이 빠져 있었습니다.

| 도판 | 무엇 | 빠진 것 |
| --- | --- | --- |
| 6-1, 6-2 | 6장의 인쇄 상태만 있는 도판(`test --impl`, `check`·`test --impl`·`audit`) | 아무 확인도 보지 않았습니다 |
| 8-1 | 8장의 의미 diff 도판 | 아무 확인도 보지 않았습니다 |
| 3-1 | 3장의 기능 전문의 별지(교정지 없음) | 폭별 배치(`selftest_browser.py`)만 보고 시작 상태의 글은 보지 않았습니다 |
| 11-5 | 연습 5의 전환 도판 | 문항의 판정과 전환은 보지만 교정지(diff)를 워커로 다시 돌리지 않았습니다 |

`static/selftest.js`에 셋을 더했습니다.

- 인쇄 상태만 있는 도판의 명령을 작업실의 워커로 다시 돌려 마지막 명령의 교정지가 쪽에 찍힌 빌드의 글과 글자까지 같은지 봅니다(설계 8.4절 selftest의 (가)). 8-1과 11-5는 같았습니다(640자, 종료 1, 워커 1060ms와 760ms. 11-5는 `proofs.json`의 시작 상태의 견본과 종료 코드도 같음). 6-1과 6-2는 워커가 `test --impl`을 돌리지 못해(종료 2. 검사기가 구현을 별도 프로세스로 돌리는데 Pyodide에는 프로세스가 없습니다) 건너뛴 것으로 적힙니다. 쪽에는 빌드가 네이티브로 돌린 결과가 찍혀 있습니다. 명령은 조판 지시서의 `run`을 옮겨 적은 것이라, 마지막 명령이 쪽의 교정지 머리와 다르면 실패로 적어 옮겨 적은 것이 낡았음을 알립니다.
- 원문 얼굴(`pre.src`)이 있는 도판 16개마다 줄이 워커가 받는 원문(`engine/plates.json`의 `files`, 없으면 `engine/examples.json`)의 그 줄과 같은지 봅니다. 서장 3줄, 3장 68줄, 4장 15줄, 5장 15줄, 6장 30줄, 11장 320줄이 모두 같았습니다. 교정지가 없는 도판(3-1)은 이것이 시작 상태의 견줌입니다.
- 끝에 "책의 도판 26개가 모두 자체 검사의 어느 확인에 든다"를 둡니다. 차례가 가리키는 쪽의 도판을 모두 모아, 앞 단위들의 확인과 위의 둘이 본 도판(`cover`)과 견줍니다. 앞으로 도판을 더하고 selftest에 넣지 않으면 이 항목이 실패합니다. 워커로 다시 돌리지 못한 도판(6-1, 6-2)은 그 항목의 자세한 글에 따로 적힙니다.

이 작업의 `site/`(커밋 d27bd4b와 같은 `static/selftest.js`)에서 긴 판은 274개(통과 271, 건너뜀 2, 기준 넘음 1)였고 실패는 없었습니다. 건너뜀은 위의 6-1과 6-2이고, 기준을 넘은 것은 같은 항목(2953ms)입니다. 위의 시간도 이 실행의 값입니다.

## 조건 6: 키보드만으로 연습 2, 조합 중의 Enter

| 확인 | 어디서 | Chromium 158 (이 작업) |
| --- | --- | --- |
| 11장을 처음부터 Tab으로 지나 연습 2의 7행 번호에서 Enter를 누르면 합격의 문단이 보인다 | `selftest_browser.py`의 `run_lesson_keyboard`(실제 키 입력) | 통과. Tab 12번 |
| 자리의 견본을 실제 키 입력만으로 다 쓴다(지우기와 되살리기, 낱말, 수, 한 줄 칸의 Enter, 여러 줄 칸의 Enter와 Ctrl+Enter와 [찍기]) | `selftest_browser.py`의 `run_book_slots` | 다섯 항목 모두 통과 |
| 합성한 조합 사건: 한 줄 칸에서 `compositionstart` 뒤 `isComposing: true`인 Enter와 `keyCode` 229인 Enter는 찍지 않고, `compositionend` 뒤의 Enter가 찍는다 | `selftest.html`(`specimenChecks`). 세 브라우저 모두에서 돈다 | 통과 |
| 조합을 연 채 친 Enter는 찍지 않는다 | `selftest_browser.py`(CDP의 `Input.imeSetComposition`). Chromium에서만 됩니다 | 통과. 찍은 수 0, 도판은 인쇄 상태, 칸에 "가"가 남음 |

Playwright는 Firefox와 WebKit에서 입력기의 조합을 여는 길이 없습니다. 그 두 브라우저에서 조합의 확인은 `selftest.html`의 합성한 사건과 소유자의 손 확인입니다. `selftest_browser.py`는 그 항목을 "건너뜀"으로 적고 그렇게 밝힙니다.

### macOS에서 돌릴 때

`selftest_browser.py`의 키보드 확인은 macOS에서 그 플랫폼의 키로 칩니다(`keys`). Linux와 Windows에서는 이 작업 전과 같은 키입니다(여러 줄 칸의 찍기는 이름만 `ControlOrMeta+Enter`이고 Playwright가 Ctrl+Enter로 칩니다). 이 작업 뒤의 구동기로 자리 키보드와 연습 2의 일곱 항목을 Linux의 Chromium에서 다시 돌려 모두 통과했습니다. 클라우드 세션에는 macOS가 없어 macOS의 갈래는 돌려 보지 못했습니다.

- WebKit은 기본 설정에서 Tab이 글 칸과 고르기 칸에만 가고 단추를 건너뜁니다(Safari의 "Tab 키로 웹 페이지의 각 항목 강조" 설정이 꺼진 상태). 그래서 ⌥+Tab으로 옮깁니다. 사람이 Safari에서 키보드만으로 연습 2를 할 때도 ⌥+Tab을 쓰거나 그 설정을 켜야 합니다. 이것은 책이 아니라 플랫폼의 기본값입니다.
- Firefox는 macOS의 키보드 탐색 설정을 따르므로 띄울 때 `accessibility.tabfocus`를 7(모든 것)로 줍니다.
- 글 칸에서 줄 끝과 글 끝은 ⌘+→, ⌘+↓로 옮기고(End는 커서를 옮기지 않습니다), 여러 줄 칸은 ⌘+Enter로 찍습니다. 책은 Ctrl+Enter와 ⌘+Enter를 함께 받습니다.
- 닫힌 고르기 칸(낱말 자리)에서 ↑, ↓는 macOS의 Chromium과 WebKit에서 값을 바꾸지 않고 목록을 펼칩니다. 그래서 후보의 첫 글자(m, a)를 쳐서 고릅니다. 사람이 키보드만으로 고를 때는 Space나 ↓로 목록을 펼치고 고른 뒤 Enter를 누르면 됩니다.

## 정적 점검: 세 엔진에서 고르지 않은 기능

`static/book.js`, `static/worker.js`, `static/book.css`에서 세 엔진의 지원이 고르지 않은 기능을 찾아보았습니다. 모듈 워커(Firefox 114, Safari 15)와 컨테이너 질의(`@container`, Firefox 110, Safari 16)는 세 엔진의 지금 판이 모두 지원하고, `text-wrap: balance`는 없으면 보통의 줄바꿈으로 남습니다. `Promise.withResolvers`, `Set`의 집합 연산, 반복자 도우미, 정규식의 뒤보기, `:has()`, `popover` 같은 것은 쓰지 않았습니다. 이것으로 어긋남이 없다고 말할 수는 없고, 실제 확인은 아래 소유자의 결과입니다.

## 소유자의 결과

### 소유자가 돌릴 명령

자기 컴퓨터의 저장소 최상위에서 한 번:

```bash
python3 -m venv ~/.venvs/goethe-selftest
```

```bash
~/.venvs/goethe-selftest/bin/pip install playwright==1.59.0
```

```bash
~/.venvs/goethe-selftest/bin/python -m playwright install chromium firefox webkit
```

그리고 브라우저마다(결과 파일은 PR이나 프로젝트 세션에 넘깁니다):

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser chromium --out selftest-chromium.json
```

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser firefox --out selftest-firefox.json
```

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser webkit --out selftest-webkit.json
```

Actions에서는 `ci.yml`의 주 1회 예약 실행(월요일 06:00 KST)이 `main`의 selftest를 세 브라우저로 돌리므로, 이 작업의 병합 뒤 첫 예약 실행의 결과 파일(`selftest-<브라우저>`)을 가져와도 됩니다. 다만 예약 실행은 Linux 러너라 macOS의 키는 보지 않습니다.

### selftest (조건 5, 6의 기계 몫)

| 브라우저 | 판 | 기계 | 통과·건너뜀·기준 넘음 / 전체 | 실패한 항목 | "연습 2 를 키보드만으로" | 합성한 조합 사건 |
| --- | --- | --- | --- | --- | --- | --- |
| Chromium | 158.0.8127.36 | 클라우드 Linux | 274개: 통과 271, 건너뜀 2, 기준 넘음 1 | 없음 | 통과 | 통과 |
| Chromium (소유자) | | | | | | |
| Firefox | | | | | | |
| WebKit | | | | | | |

### 손으로 할 것 (조건 6)

`python3 -m http.server -d goethe-playground/site`를 띄우고 세 브라우저에서 `http://localhost:8000/ch11.html`을 엽니다.

1. 키보드만으로 연습 2: 마우스를 쓰지 않고 Tab(Safari는 ⌥+Tab)으로 연습 2의 도판의 7행 번호에 가서 Enter를 누르면 합격의 문단이 보입니다.
2. 조합 중의 Enter, 한 줄 칸(연습 9의 A1 칸): 한글 입력기로 칸 끝에 "가"를 치고, 글자가 조합 중(밑줄)일 때 Enter를 누릅니다. 도판이 다시 돌지 않고(판정 줄과 교정지가 그대로) "가"가 칸에 남으면 통과입니다. 그다음 Enter를 한 번 더 누르면 찍힙니다(한글이 든 원문이라 해석 오류가 정상입니다).
3. 조합 중의 Enter, 여러 줄 칸(연습 7의 범위 칸, 연습 8의 E3 칸): 조합 중에 Enter를 누르면 찍히지 않고, 조합 중에 ⌘+Enter(Windows와 Linux는 Ctrl+Enter)를 눌러도 찍히지 않으면 통과입니다.

볼 것: macOS의 한글 입력기는 조합 중의 Enter로 글자를 확정하면서 Enter를 칸에도 넘기는 일이 있습니다. 그때 한 줄 칸에서 Enter 한 번에 글자가 확정되고 곧바로 찍히면, 그 브라우저가 보낸 둘째 keydown(`isComposing`이 거짓이고 `keyCode`가 13)을 책이 확정으로 받은 것입니다. 그렇게 되면 실패로 적고 브라우저와 입력기를 함께 적어 주십시오. 고치는 것은 이 단위의 일입니다.

| 브라우저 (판) | 입력기 | 1. 키보드만으로 연습 2 | 2. 한 줄 칸의 조합 중 Enter | 3. 여러 줄 칸의 조합 중 Enter, ⌘/Ctrl+Enter | 메모 |
| --- | --- | --- | --- | --- | --- |
| Chrome | | | | | |
| Firefox | | | | | |
| Safari | | | | | |

### 전화기 (조건 8)

전화기 한 대로 병합된 가제본(설계 9절. `main`이 배포됩니다)의 5장을 열어 도판 5-1의 11행 번호를 누릅니다. 도판이 돌아 판정 줄이 바뀌거나, 엔진을 받지 못하면 인쇄 상태 안내가 뜨면 통과입니다. 가제본은 Vercel Authentication 뒤에 있으므로 소유자가 로그인하거나 계정당 하나인 Shareable Link를 씁니다(설계 9절의 2).

| 기기와 OS | 브라우저 (판) | 망 | 엔진을 받은 시간(대강) | 결과 (돌았음 / 인쇄 상태 안내 / 그 밖) | 메모 |
| --- | --- | --- | --- | --- | --- |
| | | | | | |
