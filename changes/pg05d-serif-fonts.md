작업: PG-05 (PG-05d)
제목: 본명조 조각의 자체 호스팅과 빌드의 글자 포함 검사
약화: 없음

## 모듈: goethe-playground (끝자리)

설계 문서 10절 3단계(조판기와 5장 한 장)의 넷째이자 마지막 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-05를 연 것"). 3단계의 완료 판정 조건 6의 나머지(글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB 이하)를 닫고, 조건 4를 새 글꼴로 다시 보았습니다. 3단계에서 남은 것은 소유자가 직접 하는 조건 8(처음 보는 사람 한 명에게 5장을 5분 보이고 막히는 곳을 기록)입니다. 검사기, 원고, 조판기, 조판 지시서, `static/book.js`는 고치지 않았습니다.

- **`tools/fetch_fonts.py`.** 본문 글꼴 본명조(Noto Serif KR 가변, wght 200–900)의 unicode-range 조각을 받은 그대로 `static/fonts/`에 둡니다(서브셋 없음, 설계 8.2절). 출처는 판 번호가 있는 npm 꾸러미 `@fontsource-variable/noto-serif-kr@5.3.1`이고, 크기와 SHA-256과 npm의 integrity(SHA-512)를 스크립트에 고정해 대조합니다. 고지는 Google Fonts 저장소의 `ofl/notoserifkr/OFL.txt`를 그대로 `OFL-NotoSerifKR.txt`로 둡니다(예약 글꼴 이름이 없음을 확인). 124조각 가운데 원고 `guide-human.md` 전부와 찍힌 장·살아 있는 도판의 견본·`book.js`에서 본문으로 찍히는 글자를 담은 조각 24개(975,972바이트)만 두고, 조각마다의 unicode-range와 실제 cmap과 해시를 `static/fonts/noto-serif-kr.json`에 적고, `static/book.css`의 본명조 구간을 씁니다. fontTools와 brotli는 cmap을 읽을 때만 씁니다(`subset_fonts.py`와 같은 `requirements-fonts.txt`). `--tgz`, `--ofl`로 받아 둔 파일을 쓰고, `--check`는 쓰지 않고 커밋된 산출물과 바이트까지 견줍니다.
- **`static/book.css`의 글꼴 선언.** 조각마다 `@font-face`(`font-family: "Noto Serif KR"`, `font-weight: 200 900`, `font-display: swap`, `unicode-range`)를 둡니다. `local()`은 쓰지 않으므로 기기에 깔린 같은 이름의 글꼴 대신 늘 같은 조각으로 찍힙니다. 고정폭(Goethe Mono, `block`)은 그대로입니다.
- **빌드(`press/build.py`).** 싣는 글꼴 파일을 두 글꼴 기록(`goethe-mono.json`, `noto-serif-kr.json`)에서 정하고, 해시나 크기가 다르거나 `book.css`의 본명조 구간이 기록에서 지은 글과 다르면 멈춥니다. 판에 찍히는 모든 글자가 커밋된 글꼴에 있는지 봅니다(설계 8.2절, 8.4절 press): 찍은 장의 쪽, 살아 있는 도판의 견본마다 조판기가 지은 표와 교정지, `book.js`의 글을 `book.css`의 갈래(고정폭: `code`, `pre`, `table.lc`, `.trace`)로 나눠, 본문 글자는 그 글자를 unicode-range에 담은 조각의 cmap에(브라우저처럼 뒤의 조각부터), 고정폭 글자는 Goethe Mono의 글자 목록에 있어야 합니다. 없으면 그 글자와 자리를 알리고 멈춥니다. 알고 둔 예외는 `KNOWN_FALLBACK`에 까닭과 함께 적고, 지금은 `book.js`가 방주의 안내에 붙이는 `▸` 하나입니다(본명조에도 Goethe Mono에도 없어 기기의 기호 글꼴로 찍힘). `site/fonts/`에 조각 24개와 `OFL-NotoSerifKR.txt`가 더해졌습니다(산출물 45개 → 70개).
- **자체 검사.** `tools/selftest_browser.py`가 5장을 390·1024·1440px로 열어 글꼴 요청의 출처와 전송 합계(한도 1,500,000바이트), 본명조 조각을 실제로 받았는지, 받지 못한 글꼴이 없는지 봅니다. 책 폭의 배치 항목(조건 4)은 이제 글꼴을 받은 뒤에 잽니다.
- **시험.** `press/test_press.py`에 `FontTest`(범위 꼴의 왕복, 기록과 도구의 고정값, 해시와 `book.css` 구간의 대조, 갈래의 규칙, 스크립트 문자열의 추출, 뒤의 조각부터 보는 대조, 없는 글자에서 멈춤, 5장의 글자가 모두 글꼴에 있음)를 더하고, 같은 출처 시험이 본명조 조각의 `url()`까지 보게 고쳤습니다.
- **잰 것.** `docs/measurements/2026-11-26-stage3-fonts.md`. 헤드리스 Chromium 158에서 세 폭 모두 글꼴 요청 16개(본명조 조각 14개와 Goethe Mono 둘)가 같은 출처이고 전송 822,138바이트였습니다. 첫 그리기(68ms)는 엔진을 받기 시작한 때(141ms)보다 먼저였고, 11행을 지운 뒤의 판정 줄은 세 폭 모두 스크롤 없이 보였습니다.
