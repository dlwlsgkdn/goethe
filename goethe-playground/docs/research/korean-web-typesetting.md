# 한글 책 조판을 웹에서 구현하는 기술: 조사 보고 (2026-11-22)

## 0. 조사 기준과 저장소 실측

- **브라우저 지원**은 MDN browser-compat-data(BCD) main 의 JSON 을 직접 조회했다(https://github.com/mdn/browser-compat-data , `css/properties/*.json`, `browsers/*.json`). 현재 안정판은 Chrome 158(2026-11-17), Firefox 160(2026-11-10), Safari 27.2(2026-10-26, 27.3 베타)이다.
- **글꼴 크기**는 오늘 Google Fonts CSS API 응답을 받아 조각별 `content-length` 를 합산했고, jsDelivr 패키지 메타데이터와 GitHub 릴리스 자산도 조회했다.
- **라이선스 문구**는 대부분 페이지 요약 도구를 거쳐 읽었다. 채택 전에 원문을 다시 확인해야 한다. 글꼴 바이너리는 내려받지 않았으므로 글리프 폭을 직접 잰 값은 없다.
- **저장소 실측(읽기만 함)**:
  - 한글을 2칸으로 세면 `place_order.goethe` 의 최대 줄 폭은 165칸, `commerce.goethe` 86칸, `demo_output.txt` 130칸이다.
  - 비ASCII 기호는 `═`(1,224회), `→`(74), `⇒`(28), `×`(3)이고 모두 East Asian Width 가 Ambiguous 다.
  - README, 안내서 2종, 데모 출력, 어휘 파일의 고유 코드포인트는 590개, 한글 음절은 501자다.
  - 검사기 출력은 `시나리오 :`, `현재 진술:`, `변이     :` 처럼 한글과 공백으로 열을 맞춘다. 한글 1자 = 2칸이 깨지면 어긋난다.

## 1. 본문용 한글 명조 후보

| 글꼴 | 라이선스 (웹 임베딩·수정) | 굵기·가변 | 파일 크기 | 배포 방식 | 책 본문 인상 (조사자 판단) |
|---|---|---|---|---|---|
| 본명조 (Noto Serif KR / Source Han Serif K) | OFL 1.1. 임베딩·수정·서브셋 가능. Noto 는 RFN 없음, Source Han 은 RFN "Source" | 가변 wght 200–900 (정적 8종) | GF 124조각. 조각 합계는 정적 1굵기 3.2MB, 가변 6.1MB. 저장소 문서에 필요한 24조각은 400 정적 504KB, 가변 946KB. 원본 가변 TTF 23.2MB | GF unicode-range 분할 ○. Fontsource 가 같은 분할로 자체 호스팅 제공 | 획 대비가 뚜렷한 현대 명조. 인쇄·화면 겸용. 굵기 폭이 가장 넓음 |
| 나눔명조 | OFL | 400/700/800, 가변 ✗ | GF 92조각 합계 1.2MB/굵기. 문서 24조각 300KB. 통짜 woff2 717KB | GF 분할 ○, Fontsource ○ | 가늘고 단정. 저해상도에서 가로획이 약함 |
| 고운바탕 | OFL | 400/700 | GF 95조각 합계 1.55MB/굵기. 문서 24조각 385KB. TTF 8.2MB | GF 분할 ○, Fontsource ○ | 손맛이 있는 바탕. 문학서 느낌 |
| 함렛 (Hahmlet) | OFL | 가변 100–900 | GF 92조각 합계 1.8MB. 문서 24조각 880KB | GF 분할 ○ | 현대적 재해석. 제목용에 더 가까움 |
| 마루 부리 | OFL 1.1 (네이버 나눔 규정) | ExtraLight/Light/Regular/SemiBold/Bold. 가변 판 미확인 | woff2 783–871KB/굵기, TTF 7.6–8.1MB | GF ✗ (API 400 응답). jsDelivr `@kfonts/maruburi` 통짜. 분할은 직접 | "디지털 화면에 최적화된 화면용 본문 글꼴". 부드럽고 활자 느낌은 덜함 |
| 리디바탕 | OFL 1.1 (산돌구름 기재. 리디 공식 페이지는 403 으로 미확인) | 1종 | woff 708KB (`@noonnu/ridi-batang`) | GF ✗. 통짜 자체 호스팅 | 전자책 본문용(산돌 제작, 2019). 굵기가 하나라 강조는 다른 수단 필요 |
| KoPub 바탕 (KoPubWorld) | 자체 약관. 상업 사용 가. 수정·변형은 사전 승인 필요. 서버 탑재 임베딩은 별도 승인 필요 | 3종 (Light/Medium/Bold 는 제3자 패키지 파일명 기준) | woff2 2.9–3.1MB/굵기 | GF ✗ | 출판 본문용. 전통 활자에 가까움. 승인 없이는 웹폰트 부적합 |
| 을유1945 | 자체 약관. 웹페이지 사용 가. 다만 "임베이딩, 서버 및 디바이스 등을 이용한 수정, 변형, 복사 … 배포는 불가" | Regular/SemiBold | 미확인 | 공식 OTF 만 | 본문용(윤민구 디자인, 류양희 감수). 책 활자 인상이 강함. 허가 없이는 제외 |
| 부크크 명조 | 자체 약관. 무료·상업 가, 임베딩 가(산돌구름 표). 수정·편집 불가, 배포 형태 그대로 | Light/Bold | 미확인 | TTF | POD 책 본문용. 서브셋·woff2 변환이 "수정"에 걸릴 위험 |
| 조선일보명조 | 조선일보 전용서체 약관(무료, 배포 형태 그대로 사용). 개별 페이지의 조건표는 비어 있어 미확인 | 1종 (2020) | 미확인 | 미확인 | 획을 단순화한 신문 본문 명조 |

- 송명(Song Myung)은 OFL, 1종, GF 89조각임을 확인했다. 순바탕, 아리따 부리, 함초롬바탕, 제주명조는 미확인이다.
- OFL-FAQ 2.6 은 서브셋을 "수정"으로 본다. RFN 이 선언된 글꼴(D2Coding, Monoplex, Source 계열)은 원칙상 서브셋본에 원래 이름을 쓸 수 없다. Noto 는 RFN 이 없어 가장 깨끗하다.
- GF CSS 자체도 무겁다. 본명조 가변 요청은 원문 96KB(전송 23KB)이고, 정적 400+700 은 191KB(전송 46KB)다. 굵기를 둘 이상 쓰면 가변 요청이 CSS 규칙 수에서 유리하다.

**영문·숫자와의 짝** (x높이/대문자 높이는 `@capsizecss/metrics` 4.5.0)

| 글꼴 | x높이 | 대문자 높이 |
|---|---|---|
| Noto Serif KR 내장 라틴 | 0.514 | 0.729 |
| Source Serif 4 | 0.475 | 0.670 |
| EB Garamond | 0.400 | 0.650 |
| Literata | 0.507 | 0.701 |
| Crimson Pro | 0.420 | 0.573 |
| 나눔명조 내장 라틴 | 0.469 | 0.737 |
| 고운바탕 내장 라틴 | 0.540 | 0.775 |

- 본명조의 내장 라틴은 Source Serif 4 보다 약 8% 크다.
- **방식 A, 내장 라틴 그대로.** 추가 바이트가 없다. 진짜 이탤릭은 없다. 작은 대문자(smcp)와 옛 숫자(onum) 유무는 미확인이다.
- **방식 B, 라틴 글꼴을 앞에 둔다.** `"Source Serif 4", "Noto Serif KR", serif` 로 쓰고 `@font-face` 의 `size-adjust` 를 108% 안팎으로 준다(Chrome 92, Firefox 92, Safari 17).
  - EB Garamond 는 x높이 기준 128%, 대문자 기준 112% 가 필요해 115–120% 로 절충해야 하고 질감이 달라진다.
  - `unicode-range` 를 영문자·숫자로 좁히면 공백과 문장부호는 한글 글꼴 것이 쓰인다. GF CSS 로는 범위를 바꿀 수 없어 `@font-face` 를 직접 써야 한다.
  - 라틴 조각 크기는 Source Serif 4 정적 400 이 47.6KB, 가변 정체 119KB + 이탤릭 127KB 다. EB Garamond 가변은 43KB + 47KB 다.
- 한글에는 이탤릭이 없다. `font-synthesis: none`(Chrome 97, Firefox 34, Safari 9)으로 가짜 기울임과 가짜 굵기를 막으면 라틴만 진짜 이탤릭이 된다.

출처:
- https://fonts.google.com/metadata/fonts/Noto%20Serif%20KR
- https://github.com/google/fonts/tree/main/ofl/notoserifkr
- https://github.com/adobe-fonts/source-han-serif
- https://www.jsdelivr.com/package/npm/@kfonts/maruburi
- https://www.sandollcloud.com/free-font/16193/Maru-Buri
- https://v.daum.net/v/20211008060138391
- https://www.sandollcloud.com/free-font/857/RIDIBatang
- https://www.jsdelivr.com/package/npm/@noonnu/ridi-batang
- https://www.kopus.org/biz-electronic-font2/
- https://www.jsdelivr.com/package/npm/font-kopubworld
- http://www.eulyoo.co.kr/member/font.html
- https://www.sandollcloud.com/free-font/18130/Bookk-Myungjo
- https://www.sandollcloud.com/free-font/16248/ChosunilboNM
- https://openfontlicense.org/ofl-faq/
- https://www.npmjs.com/package/@capsizecss/metrics

## 2. 고정폭 글꼴 (한글 1자 = 영문 2자)

| 글꼴 | 폭 (1000 UPM) | 라이선스 | 굵기 | 웹용 크기 | 명조 본문과의 어울림 |
|---|---|---|---|---|---|
| D2Coding 1.4.0 (2026-10-03) | 라틴 500 / 한글 1000. README 가 "exactly twice" 로 명시 | OFL-1.1, RFN D2Coding | Regular, Bold (+리가처 빌드) | 공식은 TTF 만(zip 20.3MB). 제3자 npm `d2coding@1.3.2` 는 전체 woff2 1,447KB, 서브셋(한글 2,574자) 349KB | 나눔바른고딕 기반 고딕. 8–18pt 힌팅. 본문과 대비되는 "코드의 목소리" |
| 나눔고딕코딩 | 라틴 0.5em (capsize). 한글 2배는 관례이고 직접 측정은 미확인 | OFL | 400/700 | GF 93조각 합계 1.0MB/굵기. 문서 24조각 237KB | 가장 가볍고 GF 로 바로 쓸 수 있음. 가는 편 |
| Monoplex KR 1.3.0 (2026-11-11) | 반각 528 / 전각 1056 (RECIPE.md) | OFL-1.1, RFN Monoplex | Thin–Bold 8굵기 + 이탤릭 | TTF zip 15.0MB(전 굵기). woff2 없음. 직접 변환·서브셋 | 라틴이 IBM Plex Mono(타자기풍 슬래브)라 명조 본문과 가장 잘 맞음. 한글은 Plex Sans KR |
| Sarasa Mono K / Fixed K / Slab 1.0.43 (2026-10-25) | Iosevka 500 / CJK 1000 | OFL-1.1 | 다수 | SarasaFixedK-TTF 7z 62.5MB, Slab 62.8MB. 서브셋 필수 | Slab 변형이 타자기풍. 파이프라인 부담이 큼 |
| Noto Sans Mono CJK KR | ASCII 반각(README). 한글은 Source Han Sans 에서 920 이라 2:1 이 깨질 수 있음. KR 판 직접 측정은 미확인 | OFL | Regular, Bold | GF 미제공 | 비권장 |
| Source Han Mono | 667 / 1000 = 3:2 | OFL | | | 2:1 이 아니어서 부적합 |
| JetBrains Mono, IBM Plex Mono, Courier Prime + 한글 폴백 | 라틴 0.600em (capsize). 한글 폴백 0.92–1.0em | OFL | | 라틴 조각 약 10KB | 그대로는 표가 어긋남 |

- **JetBrains Mono + 폴백을 굳이 쓰려면** `size-adjust` 로 라틴을 83.33%(0.5em)로 줄이거나 한글 face 를 120% 로 키워야 한다. 앞쪽은 사실상 D2Coding 을 다시 만드는 일이고, 뒤쪽은 한글이 과하게 커진다.
- **고정폭 명조는 찾지 못했다.** 웹 임베딩 가능한 한글 명조 고정폭 글꼴은 없거나 미확인이다. Windows 의 바탕체·궁서체는 시스템 전용이다. 대안은 셋이다.
  1. Monoplex KR 또는 Sarasa Mono Slab K. 라틴만 타자기풍이다.
  2. CSS 합성. 타자기 라틴(0.6em)을 `size-adjust: 80.5%` 로 줄여 본명조 한글의 절반에 맞춘다. 본명조 한글 폭 966/1000 은 Adobe 블로그의 댓글 답변이 근거이고 직접 측정은 미확인이라 실험이 필요하다.
  3. 편집 영역은 고딕 고정폭으로 두고 책다움은 틀(괘선, 행 번호, 면주)로 낸다.
- **모호폭 기호.** D2Coding 은 `★ ◆ → “ ” …` 를 반각으로 유지한다(CHANGELOG 1.3.4). `═`(U+2550)는 GF 의 본명조·나눔고딕코딩 조각과 `d2coding` 서브셋에 없어 시스템 글꼴로 떨어진다. `→ ⇒ ×` 는 들어 있다.
- **고정폭 영역 CSS 주의.**
  - `font-variant-ligatures: none; font-kerning: none; letter-spacing: 0` 을 준다.
  - `text-autospace: no-autospace; text-spacing-trim: space-all` 을 명시한다. CSS Text 4 부록 C 의 UA 스타일 예시가 `pre, code { text-spacing: none }` 을 제안한다.
  - 글자 크기를 짝수 px(14, 16)로 두면 반각 칸이 정수 px 가 된다.

출처:
- https://github.com/naver/d2-coding-font (README, CHANGELOG, OFL.txt)
- https://www.jsdelivr.com/package/npm/d2coding
- https://github.com/y-kim/monoplex (README, RECIPE.md, LICENSE.md)
- https://github.com/be5invis/Sarasa-Gothic
- https://github.com/notofonts/noto-cjk/blob/main/Sans/README.md
- https://lkml.iu.edu/hypermail/linux/kernel/2106.3/01453.html
- https://ccjktype.fonts.adobe.com/2019/05/source-han-mono-v1000.html
- https://ccjktype.fonts.adobe.com/2017/05/shsans-vs-shserif.html

## 3. 한글 본문 조판 규칙의 CSS 대응

**지원 표** (처음 지원한 버전, BCD 기준. ✗ 는 미지원)

| 기능 | Chrome | Firefox | Safari | 한글 본문에서의 뜻 |
|---|---|---|---|---|
| `word-break: keep-all` | 44 | 15 | 9 | 어절 단위 줄바꿈 |
| `word-break: auto-phrase` | 119 | ✗ | 미리보기 | 실험적. BCD 는 Chrome 이 ko 에도 적용한다고 적음 |
| `line-break: strict` | 58 | 69 | 11 | 줄 머리·줄 끝 금칙 |
| `text-wrap: balance` | 114 (`text-wrap-style` 130) | 121 | 17.5 | 제목 줄 균형. caniuse 전 세계 93.9% |
| `text-wrap: pretty` | 117 | ✗ | 26 | 짧은 끝줄 방지. Chrome 은 마지막 4줄만, Safari 는 문단 전체 |
| `hanging-punctuation` | ✗ | ✗ | 10 (부분), 26.5 | klreq 는 한국어에서 쓰는지를 미결 쟁점으로 둠 |
| `text-spacing-trim` | 123 | ✗ | ✗ | 전각 괄호(『』「」〈〉)가 이어질 때 여백 정리 |
| `text-autospace` | 140 | 145 | 18.4 | 한글에는 효과 없음 |
| `text-justify` | 145 | 55 | ✗ | 양끝맞춤 방식 지정 |
| `text-indent: hanging / each-line` | 146 | 121 | 15 | 내어짜기 |
| `hyphens: auto` | 55 (macOS), 88 (전체) | 43 | 17 (접두사 5.1) | 라틴 전용. `lang="en"` 필요 |
| `hyphenate-limit-chars` | 109 | 137 | 27.3 (베타) | |
| `font-variant-numeric`, `font-variant-caps` | 52 | 34 | 9.1 | 옛 숫자, 작은 대문자. 글꼴에 기능이 있어야 함 |
| `font-variant-east-asian` | 63 | 34 | 9.1 | 비례폭 구두점 |
| `font-feature-settings` | 48 | 34 | 9.1 | |
| `font-synthesis` | 97 | 34 | 9 | 가짜 굵기·기울임 차단 |
| `text-emphasis` | 99 | 46 | 7 | 드러냄표(방점) |
| `initial-letter` | 110 | ✗ | 9 (`-webkit-`) | 드롭 캡 |
| `lh` 단위 | 109 | 120 | 16.4 | 행 단위 세로 리듬 |
| `ic` 단위 | 106 | 97 | 15.4 | 전각 글자 수로 판면 폭 지정 |
| `@font-face size-adjust` | 92 | 92 | 17 | 라틴과 한글의 크기 맞춤 |
| `ascent-override` | 87 | 89 | ✗ (미리보기) | |
| `text-box-trim` | 133 | 154 | 18.2 | 제목 위아래 여백 정리 |
| `orphans` / `widows` | 25 | ✗ | 1.3 | 단·쪽 나눔에서만 |

**규칙별 정리**

- **줄바꿈.** klreq 7.1.1 은 줄 나눔 기준을 글자 또는 어절로 두고 작성자가 고르게 한다. CSS Text 는 `normal` 에서 한글 음절 사이 어디서나 끊고 `keep-all` 에서 공백에서만 끊는다. 인쇄 책과 신문은 글자 단위가, 웹은 `keep-all` 이 관례다.
- **양끝맞춤.** klreq 7.2.1 은 "한글 조판에서는 양끝 정렬을 기본으로 한다" 고 적는다.
  - `word-break: normal` + `justify` 는 한 줄의 남는 폭이 한 글자 미만이라 공백이 조금만 늘어난다. 인쇄 책과 같은 결과다.
  - `keep-all` + `justify` 는 줄마다 어절 하나만큼 남아 공백이 크게 벌어진다. 좁은 화면에서 특히 나쁘다.
  - W3C 는 한국어가 글자 사이보다 낱말 사이를 늘리는 쪽을 선호한다고 적는다. `text-justify` 는 `auto` 로 둔다.
  - WCAG 1.4.8(AAA)은 양끝맞춤을 쓰지 않을 수단을 요구한다. 끄는 설정을 함께 두어야 한다.
  - 인라인 코드가 많은 문단은 코드 안 공백까지 늘어난다. `code { text-justify: none }` 은 Safari 에서 듣지 않는다.
- **한글–라틴 간격.** `text-autospace` 의 "ideographs" 정의는 가나, CJK 획, Han 뿐이다. 한글이 빠져 있어 한글–영문 경계에 간격을 넣지 않는다. klreq 5.2 도 라틴 뒤 조사는 붙여 쓴다고 적는다.
- **구두점.** klreq 6.1.2 는 가로쓰기에서 마침표·쉼표를 반각으로 둔다. 본명조의 `palt`/`halt` 유무는 미확인이다.
- **문단 구분.** klreq 7.2.3.1 은 들여짜기 단위를 그 문단의 글자 폭(1자)으로 하고, 제목 뒤 첫 문단은 들이지 않는 방식을 든다. 책은 들여쓰기에 문단 사이 0 이다. WCAG 1.4.8 은 문단 간격을 행간의 1.5배 이상으로 하는 수단을 요구하므로 "문단 띄우기" 전환을 두면 양립한다.
- **한 줄 글자 수.**
  - WCAG 1.4.8 은 CJK 40자 이하를 요구한다.
  - 신국판 판면 110mm 에 10pt 를 넣으면 약 31자다. 판면 값은 법령 별표의 검색 요약으로만 확인했고 원문은 미확인이다. 나눗셈은 조사자 계산이다.
  - 조판 실무 글 하나는 25자 안팎(8–10어절)을 든다.
  - 권장 범위는 30–36자다.
- **행간.** 실무 글은 글자 크기의 1.4–2.0배, 예로 10pt/18pt 를 든다. 김준영의 글(2026-04)은 145–175% 를 제안한다. WCAG 1.4.8 은 1.5 이상, 1.4.12(AA)는 1.5 로 바꿔도 깨지지 않을 것을 요구한다. 권장은 1.7–1.85 다.
- **옛 숫자와 작은 대문자.** 한글은 네모꼴이라 본문 숫자는 라이닝이 고르다. 옛 숫자는 쪽 번호, 장 번호, 판권면처럼 라틴 맥락에만 쓴다. 표와 단계 번호는 `tabular-nums` 로 한다. 작은 대문자는 라틴 글꼴에 smcp 가 있을 때만 쓴다.
- **하이픈.** 사전은 내용 언어로 고른다. `lang="ko"` 안의 영어는 `lang="en"` 을 줘야 나뉜다. 식별자와 코드는 `hyphens: none` 으로 하고 긴 CamelCase 에는 `<wbr>` 를 넣는다.

출처:
- https://www.w3.org/TR/klreq/ (Group Note Draft, 2026-03-21)
- https://www.w3.org/TR/css-text-4/ (WD, 2026-08-14)
- https://www.w3.org/International/articles/typography/justification
- https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html
- https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html
- https://developer.chrome.com/release-notes/145
- https://webkit.org/blog/16547/better-typography-with-text-wrap-pretty/
- https://caniuse.com/css-text-wrap-balance
- https://cyanindesign.blogspot.com/2021/06/indesign-typeset.html
- https://brunch.co.kr/@typo-devil/16

## 4. 책의 지면 요소를 웹에서

| 요소 | 구현 | 지원·주의 |
|---|---|---|
| 면주 | 장(`section`)마다 `position: sticky` 머리. 스크립트 없이 "현재 장"이 바뀜 | sticky 는 Chrome 56, Firefox 32, Safari 13 |
| 쪽 번호 | 스크롤 문서에는 쪽이 없다. "3 / 12" 같은 단계 번호를 쪽 번호 자리에 둔다 | 스크롤 연동(`animation-timeline`)은 Chrome 115, Firefox 159, Safari 26 |
| 장 번호·장 제목 | "제3장"을 작게, 제목을 크게, 위쪽에 넉넉한 공백. 제목은 `keep-all` + `text-wrap: balance` | 번호는 CSS 카운터보다 HTML 본문에 쓰는 편이 검색·낭독에 안전 |
| 각주·방주 | Tufte CSS 식. 본문 55% 폭에 방주를 `float: right; margin-right: -60%` 로 내고, 760px 이하에서는 숨겼다가 누르면 편다 | 앵커 포지셔닝은 Chrome 125, Firefox 147, Safari 26 이라 float 방식이 더 안전 |
| 드롭 캡 | `initial-letter: 2` | Firefox 미지원이라 float 폴백. 한글 책에서는 드물어 장 첫머리에만 |
| 괘선 표 | 위·아래 굵은 선, 머리행 아래 가는 선, 세로선과 줄무늬 없음. 캡션은 표 위 | 숫자 `tabular-nums` |
| 인용 | 좌우 들여짜기와 작은 글자. 왼쪽 세로 막대는 웹 관용이라 쓰지 않음 | |
| 차례 | `nav` 에 점선 리더 | `leader()`, `target-counter()` 는 브라우저 미지원. flex + 점선 테두리로 흉내 |
| 판권면 | 문서 끝에 판, 날짜, 검사기 버전, 글꼴 표기 | OFL 고지를 넣을 자연스러운 자리 |

**스크롤 대 쪽 단위**

- **스크롤 문서.** 편집 영역과 검사 결과의 높이가 계속 바뀌어도 안전하다. 찾기, 앵커, 화면 읽기가 그대로 된다. 쪽이 없다는 점이 약점이다.
- **CSS 다단 + scroll-snap.** 쪽을 넘기는 느낌은 난다. 문제가 셋이다.
  - `textarea`, 표, 버튼 묶음은 쪽 사이에서 쪼갤 수 없다.
  - 입력할 때마다 쪽이 다시 흐른다.
  - 가로로 쪽을 넘기면 165칸 표의 가로 스크롤과 손짓이 충돌한다.
- **새 기능.** `::column`, `::scroll-marker` 는 Chrome 135, `column-wrap`/`column-height` 는 Chrome 145 뿐이고 Firefox 와 Safari 에는 없다.
- **Paged.js.** MIT, npm 0.5.0-beta.2. HTML 을 인쇄용 PDF 로 만드는 도구다. DOM 을 다시 쪼개므로 대화형 페이지에는 맞지 않는다.
- **인쇄.** `@page` 여백 상자는 Chrome 131 뿐이다.
- **결론.** 스크롤 문서로 두고 레슨 한 단계를 한 장으로 삼아 의미 단위로 넘긴다.

**좁은 화면**

- 방주는 접이식 각주로 바꾼다.
- 넓은 표와 코드는 그 블록 안에서만 가로 스크롤한다.
- 375px 에서 17px 글자면 한 줄이 약 20자다. `keep-all` + 양끝맞춤은 피한다.
- iOS 에서는 `-webkit-text-size-adjust: 100%` 를 준다.

출처:
- https://edwardtufte.github.io/tufte-css/
- https://github.com/edwardtufte/tufte-css/blob/gh-pages/tufte.css
- https://developer.chrome.com/blog/carousels-with-css
- https://pagedjs.org/
- https://github.com/pagedjs/pagedjs

## 5. 종이 질감과 색

대비는 WCAG 2.x 식으로 직접 계산했다. 기준은 본문 4.5:1(AA), 7:1(AAA), 비텍스트 3:1 이다.

| 용도 | 값 | 대비 |
|---|---|---|
| Tufte CSS 밝은 테마 | `#111` on `#fffff8` | 18.8:1 |
| Tufte CSS 어두운 테마 | `#ddd` on `#151515` | 13.4:1 |
| Solarized | base00 on base3 | 4.13:1 (AA 미달) |
| 제안, 밝은 지면 (미색) | 먹 `#1f1b16` on `#faf7f0` | 16.0:1 |
| 제안, 보조 글자 | `#5b544a` | 6.98:1 |
| 제안, 흐린 글자 | `#6f675c` | 5.21:1 (`#7a7266` 은 4.43:1 로 미달) |
| 제안, 괘선 | `#8a8378` | 3.51:1 |
| 제안, 별색 주홍 | `#a32e1b` | 6.62:1 |
| 제안, 어두운 지면 | `#e6e0d4` on `#1b1a17` | 13.2:1 |
| 제안, 어두운 보조 | `#a8a092` | 6.72:1 |
| 제안, 어두운 별색 | `#e8846f` | 6.60:1 |

- Firefox 읽기 모드의 세피아 배경은 `#f4ecd8` 이다. 글자색 `#5b4636`(대비 7.5:1)은 미확인이다. Kindle 과 Apple Books 의 값도 미확인이다.
- Tufte CSS 는 순백과 순흑을 피해 대비를 누그러뜨리고 색은 그림에만 쓴다.
- **어두운 테마.** 지면만 뒤집고 판면, 괘선, 위계는 그대로 둔다. 순흑과 순백을 피한다. 밝은 글자는 굵어 보이므로 가변 글꼴로 굵기를 조금 낮춘다(400 → 350 안팎). `color-scheme` 과 `light-dark()`(Chrome 123, Firefox 120, Safari 17.5)를 쓴다.
- **고대비.** `prefers-contrast: more`(Chrome 96, Firefox 101, Safari 14.1)에서는 `#000`/`#fff` 와 굵은 괘선으로 바꾼다. `forced-colors`(Chrome 89, Firefox 89)에서는 배경색만으로 뜻을 전하지 않는다.
- **스큐어모피즘의 선.** 책다움은 판면 폭, 행간, 여백, 괘선, 숫자에서 낸다. 종이 사진, 책장 말림, 제본 그림자, 가름끈은 넣지 않는다. 질감은 단색이면 충분하고, 넣더라도 불투명도 3–4% 이하의 잡음까지만 쓴다.
- **2도 인쇄 관례.** 먹 한 색에 별색 하나만 쓴다. 오류는 별색으로, 통과는 먹으로 적는다. 검사기 출력에 이미 "오류", "통과", "참고" 라벨이 있어 색에만 기대지 않는다.

출처:
- https://github.com/edwardtufte/tufte-css/blob/gh-pages/tufte.css
- https://sources.debian.org/src/firefox/149.0-1/toolkit/themes/shared/aboutReader.css

## 6. 웹 글꼴 성능

- **용량 문제.** 한글 11,172자 통짜 woff2 는 굵기당 0.7–3MB 다(마루 부리 0.8MB, D2Coding 1.45MB, KoPubWorld 3MB).
- **unicode-range 분할.** GF 는 한국어 웹 텍스트의 동시 출현 패턴으로 글꼴을 약 100–124 조각으로 나눈다. 이 저장소 문서는 본명조 124조각 중 24조각만 쓴다. 400 정적으로 504KB, 가변으로 946KB 다. Fontsource 가 같은 조각을 npm 으로 제공해 자체 호스팅해도 분할을 유지할 수 있다.
- **편집 영역의 함정.** 분할 글꼴은 처음 보는 음절이 입력될 때 조각을 받는다. 고정폭 편집기에서는 그 사이 폴백 글리프가 열 정렬을 흔든다. 고정폭은 통짜 서브셋 한 파일(약 350KB)을 한 번에 받는 편이 안전하다.
- **`font-display`.** 본문은 `swap`(차단 0ms)으로 한다. iOS 에는 AppleMyungjo 가 기본 탑재가 아니라(Apple 글꼴 목록에 "downloadable") 폴백이 고딕이 되고 교체가 눈에 띈다. 폴백 스택은 `"Noto Serif CJK KR", AppleMyungjo, Batang, serif` 로 둔다. Android 9 이후 CJK serif 기본은 Noto Serif CJK 라고 Mozilla 버그가 적는다(2차 출처). 비한국어 Windows 의 바탕 유무는 미확인이다.
- **preload.** preload 는 unicode-range 를 무시한다. 조각 글꼴 전체를 preload 하면 손해다. 글꼴 출처에 `preconnect` 를 주고 `@font-face` 를 인라인하는 쪽이 낫다. 자체 호스팅이면 가장 흔한 조각 한두 개만 preload 한다.
- **Pyodide 와의 우선순위.** Pyodide 314.0.8 은 jsDelivr brotli 전송 기준 `pyodide.asm.wasm` 3.44MB(원본 9.15MB), `python_stdlib.zip` 2.5MB, `pyodide.asm.mjs` 원본 1.19MB 로 약 6MB 다. 글꼴은 다 합쳐 1–1.5MB 이고 첫 화면을 결정한다. 순서는 이렇게 권한다.
  1. HTML 과 인라인 CSS.
  2. 본문 명조 조각.
  3. 고정폭.
  4. Pyodide 는 첫 그리기 뒤 유휴 시간이나 첫 "검사" 조작 때 받는다.
- **가변 대 정적.** 가변 조각은 정적 400 의 약 1.9배다. 두 굵기 이상 쓰거나 어두운 테마에서 굵기를 미세 조정하려면 가변이 이득이다. 한 굵기만 쓰면 정적이 낫다.

출처:
- https://web.dev/articles/font-best-practices
- https://developers.googleblog.com/en/google-fonts-launches-korean-support/
- https://developers.google.com/fonts/docs/css2
- https://www.jsdelivr.com/package/npm/pyodide
- https://developer.apple.com/fonts/system-fonts/
- https://bugzilla.mozilla.org/show_bug.cgi?id=1481031

## 7. 접근성

- **표.** 상태×사건 격자는 실제 `<table>` 로 만들고 `<caption>` 과 `<th scope>` 를 단다. 칸의 네 결말(전이, ignored, impossible, handled by)은 색이 아니라 글자와 기호로 구분하고 범례를 둔다.
- **파이프 표 원문.** 화면 읽기에서는 "세로선"의 나열이 된다. 같은 내용을 HTML 표로 렌더한 읽기 보기를 함께 둔다.
- **각주.** DPUB-ARIA 1.1(W3C 권고, 2025-06-12)의 `doc-noteref`, `doc-footnote`, `doc-backlink`, `doc-endnotes` 를 쓴다. `doc-endnote` 는 폐기되어 `list`/`listitem` 으로 대신한다. 차례는 `doc-toc`, 판권면은 `doc-colophon` 이다.
- **코드 영역.**
  - 실제 `<textarea>` 에 `<label>` 을 달고 `spellcheck="false"`, `autocapitalize="off"`, `translate="no"` 를 준다.
  - Tab 키를 가로채면 Esc 로 빠져나갈 길을 둔다(WCAG 2.1.2).
  - 한글 IME 조합 중(`compositionstart` 와 `compositionend` 사이)에는 값을 다시 쓰지 않는다.
  - 구문 강조에는 `contenteditable="plaintext-only"`(Chrome 51, Firefox 136, Safari 5)와 CSS Custom Highlight(Chrome 105, Firefox 149, Safari 17.2)를 쓸 수 있다.
  - 자동 높이는 `field-sizing: content`(Chrome 123, Firefox 152, Safari 26.2)로 한다.
- **검사 결과.** `role="status"` 또는 `aria-live="polite"` 영역에 요약("오류 2건")만 알린다. 오류 항목은 해당 줄로 가는 링크로 만든다.
- **답 버튼과 진행 표시.** 답은 실제 `<button>` 을 `fieldset`/`legend` 로 묶는다. 진행 표시는 `<ol>` 에 `aria-current="step"` 을 준다.
- **언어 표시.** 문서는 `lang="ko"` 로 두고 영어 구절과 Goethe 키워드에 `lang="en"` 을 준다. 음성 전환과 하이픈 사전이 여기에 달려 있다.
- **글자 크기.** 루트는 `100%` 로 두고 rem 과 em 으로 잡는다. 200% 확대(WCAG 1.4.4)와 320px 리플로(1.4.10)를 확인한다. 넓은 표와 코드는 블록 안 가로 스크롤로 예외를 둔다.
- **읽기 설정.** 양끝맞춤 끄기, 문단 띄우기, 행간, 테마를 고르는 패널 하나로 WCAG 1.4.8 의 "수단 제공"을 채운다.
- **움직임.** 쪽 넘김 효과를 넣는다면 `prefers-reduced-motion` 에서 끈다.

출처:
- https://www.w3.org/TR/dpub-aria-1.1/
- https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html
- https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html

## 8. 함의: 글꼴 조합과 기본 수치

**글꼴 조합**

| 안 | 본문 | 라틴 | 고정폭 | 근거와 대가 |
|---|---|---|---|---|
| 1안 (권장) | Noto Serif KR 가변 | Source Serif 4 를 앞에 두고 `size-adjust` 약 108%. 줄이려면 내장 라틴 | D2Coding 통짜 서브셋. 타자기 맛을 원하면 Monoplex KR 을 직접 woff2·서브셋 | 전부 OFL. 본문은 RFN 없이 분할 자체 호스팅 가능. 굵기 조정으로 어두운 테마까지 대응. 초기 글꼴 약 1.0–1.5MB |
| 2안 (화면 본문 맛) | 마루 부리 Regular + SemiBold, 또는 리디바탕 | EB Garamond (115–120%) 또는 Source Serif 4 | Monoplex KR | OFL. 화면에서 편한 본문. GF 분할이 없어 조각을 직접 내야 함(통짜 0.7–0.9MB/굵기). 리디바탕은 굵기 1종 |
| 3안 (가벼움) | 고운바탕 또는 나눔명조 | 내장 라틴 | 나눔고딕코딩 | 전부 GF 분할. 문서 기준 본문 300–385KB, 고정폭 237KB. 굵기와 이탤릭 선택 폭이 좁음 |

KoPub 바탕, 을유1945, 부크크 명조, 조선일보명조는 책 활자 인상이 가장 강하다. 그러나 임베딩 승인, 수정 금지, 조건 불명 때문에 저작권자 확인 전에는 후보에서 뺀다.

**기본 CSS 수치** (1안 기준)

```css
:root { font-size: 100%; color-scheme: light dark; }
body  { font: 400 1.125rem/1.8 "Source Serif 4", "Noto Serif KR", "Noto Serif CJK KR", AppleMyungjo, Batang, serif;
        color: #1f1b16; background: #faf7f0; font-synthesis: none;
        font-variant-numeric: lining-nums proportional-nums; }
.page { max-inline-size: 34em; margin-inline: auto; padding-inline: 1.25rem; }
p     { margin: 0; text-align: justify; word-break: normal; line-break: strict; text-wrap: pretty; }
p + p { text-indent: 1em; }
h1, h2, h3, figcaption, .note, td, th { text-align: start; word-break: keep-all; text-wrap: balance; }
pre, code, textarea { font: 400 0.875rem/1.5 "D2Coding", "Nanum Gothic Coding", monospace;
        font-variant-ligatures: none; font-kerning: none; tab-size: 2;
        text-autospace: no-autospace; text-spacing-trim: space-all; hyphens: none; }
@media (max-width: 40em) { body { font-size: 1.0625rem; line-height: 1.7; } p { text-align: start; word-break: keep-all; } }
@media (prefers-color-scheme: dark) { body { color: #e6e0d4; background: #1b1a17; font-weight: 350; } }
```

- **글자 크기 18px(모바일 17px).** 인쇄 10pt 를 화면 읽기 거리로 옮긴 값이다.
- **행간 1.8.** 10pt/18pt 관례와 145–175% 제안의 위쪽이고 WCAG 의 1.5 이상을 채운다.
- **판면 34em.** 본명조 한글 0.966em 기준 약 35자다. WCAG 의 CJK 40자 이하와 신국판의 약 31자 사이에 든다.
- **들여쓰기 1em, 문단 사이 0.** klreq 7.2.3.1 을 따른다.
- **고정폭 0.875rem.** 18px 본문에서 15.75px 이다. 저해상도에서 정수 칸이 필요하면 14px 이나 16px 로 고정한다.

**설계에 주는 함의**

- **넓은 블록.** 165칸 표는 14px 에서 1,155px 이다. 34em(612px) 판면에 들어가지 않는다. 판면 밖으로 내어 짜고 그 블록 안에서만 가로 스크롤하게 한다.
- **검사기 출력.** 공백 정렬 텍스트로 싣지 말고 HTML 구조로 다시 짠다. `═` 구분선은 CSS 괘선으로 바꾼다.
- **쪽 넘김.** 레슨 단계 단위로 한다.
- **양끝맞춤.** 산문 문단에만 쓰고 끄는 설정을 둔다.
- **글꼴 고지.** 판권면에 적는다.

**미확인으로 남은 것**

- 글꼴 내부 값: 본명조·나눔고딕코딩·마루 부리·리디바탕의 한글 폭 직접 측정, 본명조의 smcp/onum/palt, 마루 부리 가변 판.
- 파일과 조건: 을유1945·부크크·조선일보명조의 파일 크기와 임베딩 조건 원문, 리디 공식 라이선스 페이지.
- 플랫폼: 비한국어 Windows 의 바탕 탑재, Kindle 과 Apple Books 의 지면색.
- 근거 원문: 법령 별표의 조판 규격표, Chrome 의 `text-justify: auto` 가 한글에 하는 일.
- Safari 27.3 은 베타다.