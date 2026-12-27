# goethe-playground/tools

판을 올릴 때나 검사에서만 돌리는 도구입니다. 사이트를 찍는 빌드는 이 도구들에 기대지 않고, 도구가 남긴 산출물만 읽습니다.

## subset_fonts.py: 고정폭 글꼴 Goethe Mono

교정지, 조판된 진술, 원문, 인라인 코드에 쓰는 고정폭 글꼴을 만듭니다(설계 문서 3.2절, 8.2절, 9절). D2Coding 1.4.0 공식 릴리스의 Regular와 Bold에서 쓰는 글자만 남기고, 힌팅을 지우고, 글꼴 이름을 **Goethe Mono**로 바꿔 woff2로 저장합니다.

| 산출물 | 내용 |
| --- | --- |
| `static/fonts/GoetheMono-Regular.woff2` | 굵기 400, 131,176바이트 |
| `static/fonts/GoetheMono-Bold.woff2` | 굵기 700, 141,572바이트 |
| `static/fonts/OFL.txt` | 릴리스에 든 `OFL.txt` 그대로입니다. 원 저작권 고지와 예약 글꼴 이름 선언이 들어 있습니다 |
| `static/fonts/goethe-mono.json` | 출처와 SHA-256, 도구의 판, 담은 글자의 목록, 측정값. 빌드가 표준 라이브러리만으로 "이 글자가 글꼴에 있는가"를 확인할 때 씁니다 |
| `site/fonts/` | 위의 woff2 둘과 `OFL.txt`의 배포용 사본입니다. 0단계에는 이 도구가 썼고, 1단계부터는 `press/build.py`가 `static/fonts/`에서 같은 바이트로 복사합니다 |

### 돌리는 법

fontTools와 brotli가 필요합니다. 저장소 밖에 가상환경을 만들어 그 안에만 설치하십시오. 판은 `requirements-fonts.txt`에 고정해 두었습니다.

```sh
python3 -m venv ~/.venvs/goethe-fonts
~/.venvs/goethe-fonts/bin/pip install -r goethe-playground/tools/requirements-fonts.txt

# 공식 릴리스를 받아 와서 만듭니다 (zip 약 21MB, 메모리에서만 엽니다)
~/.venvs/goethe-fonts/bin/python goethe-playground/tools/subset_fonts.py

# 받아 둔 zip을 씁니다. 그 경로에 파일이 없으면 받아서 그 자리에 둡니다
~/.venvs/goethe-fonts/bin/python goethe-playground/tools/subset_fonts.py --zip ~/Downloads/D2Coding-Ver1.4.0-20261003.zip

# 압축을 푼 TTF와 OFL.txt를 직접 줍니다
~/.venvs/goethe-fonts/bin/python goethe-playground/tools/subset_fonts.py \
  --regular D2Coding-Ver1.4.0-20261003.ttf --bold D2CodingBold-Ver1.4.0-20261003.ttf --ofl OFL.txt

# 쓰지 않고, 커밋된 산출물 7개와 바이트까지 같은지만 봅니다
~/.venvs/goethe-fonts/bin/python goethe-playground/tools/subset_fonts.py --check
```

fontTools가 없으면 무엇을 설치해야 하는지 알리고 종료 코드 2로 멈춥니다. 어느 길로 주든 zip, 두 TTF, `OFL.txt`의 SHA-256을 스크립트 머리의 기록과 대조하고, 하나라도 다르면 멈춥니다. 다른 판의 D2Coding으로 만들려면 그 기록(`RELEASE_URL`, `RELEASE_SHA256`, `MEMBERS`)을 먼저 고치십시오.

도구가 스스로 확인하는 것은 이렇습니다. 하나라도 어긋나면 아무것도 쓰지 않고 멈춥니다.

1. 릴리스의 `OFL.txt`가 `D2Coding`과 `D2Coding-Bold`를 예약 글꼴 이름으로 선언하는가.
2. 저장소의 모든 글 파일(`git ls-files`에 잡히는 것과 아직 추적하지 않은 것, 무시 목록 제외)에 나오는 한글 음절이 모두 글꼴에 있는가.
3. 고정폭으로 찍히는 글(`goethe-lang/prototype/` 아래 전부와 `goethe-lang/docs/guide-human.md`)에 나오는 비ASCII 글자가 모두 글꼴에 있는가.
4. 새 글꼴의 name 테이블 어디에도 예약 글꼴 이름이 남지 않았는가.
5. cmap이 담기로 한 글자와 정확히 같은가.
6. ASCII는 모두 반각, 한글 음절과 호환 자모는 모두 전각이고, 담은 글자 가운데 반각도 전각도 아닌 것이 없는가.

2나 3에서 걸리면 그 글자와 파일을 알려 줍니다. 스크립트의 `EXTRA`에 그 글자를 더하고 `RECIPE`를 올린 뒤 다시 돌리십시오. 고정폭 밖의 글(설계 문서 따위)에만 나오는 글자는 멈추지 않고 목록만 보입니다. 그 글자들은 본문 글꼴이 맡습니다.

### 새 글꼴 이름: Goethe Mono

**결정.** 가족 이름은 `Goethe Mono`, 스타일은 `Regular`와 `Bold`, PostScript 이름은 `GoetheMono-Regular`와 `GoetheMono-Bold`입니다.

**이유.**

- D2Coding은 SIL OFL 1.1이고 `OFL.txt`에서 `D2Coding`과 `D2Coding-Bold`를 예약 글꼴 이름(Reserved Font Name)으로 선언합니다. OFL 3항은 고친 판(Modified Version)이 예약 글꼴 이름을 쓰지 못하게 하고, OFL-FAQ 2.6은 서브셋도 고친 판으로 봅니다. 그래서 이 파일은 `D2Coding`이 들어간 이름을 쓸 수 없습니다. npm의 `d2coding` 패키지가 서브셋에 원래 이름을 그대로 쓰고 있어 그것을 쓰지 않는 까닭도 이것입니다(설계 8.2절).
- 새 이름에는 원본의 이름도, 원 제작사의 이름도 넣지 않았습니다. 이 저장소에서의 쓰임(Goethe 원문과 검사기 출력)만 가리킵니다.
- 같은 이름의 글꼴이 독자의 기기에 설치되어 있어도 문제가 없습니다. `@font-face`로 정한 이름은 그 문서 안에서 설치된 글꼴을 가립니다. `local()`은 쓰지 않습니다.

**name 테이블.** Windows 영어 항목만 새로 짓습니다.

| ID | 값 |
| --- | --- |
| 0 저작권 | 원본 그대로: `Copyright (c) 2015-2016 NAVER Corporation. All rights reserved. Font designed by FONTRIX Inc.` |
| 1, 2 | `Goethe Mono`, `Regular` 또는 `Bold` |
| 3 | `1.4.0-goethe.1;GoetheMono-Regular` (Bold도 같은 꼴) |
| 4 | `Goethe Mono Regular`, `Goethe Mono Bold` |
| 5 판 | `Version 1.4.0; Build 20261003; goethe-playground subset 1` |
| 6 | `GoetheMono-Regular`, `GoetheMono-Bold` |
| 9 디자이너 | 원본 그대로 |
| 10 설명 | 고친 판이라는 것, 무엇을 남기고 지웠는지, 이름을 바꾼 이유, 고지는 `OFL.txt`에 있다는 것 |
| 13, 14 | 원본 그대로: OFL 1.1 문구와 `https://openfontlicense.org` |

옮기지 않은 것은 다른 언어와 Mac 플랫폼의 이름, 상표 고지(ID 7, "D2Coding is a registered trademark of NAVER Corporation."), 제조사와 그 주소(ID 8, 11, 12), CID 글꼴 이름(ID 20), 지운 기능의 이름(ID 256, 257)입니다. 모두 원래 이름을 싣고 있거나 원 배포자를 가리키기 때문입니다. 저작권 고지와 라이선스는 글꼴 안(ID 0, 13, 14)과 `OFL.txt` 두 곳에 남습니다. 판권면에도 이 고지를 찍습니다(설계 8.2절, 9절).

### 담는 글자 (2,594자)

| 묶음 | 글자 수 | 이유 |
| --- | --- | --- |
| ASCII (U+0020~U+007E) | 95 | 원문과 검사기 출력의 대부분입니다 |
| KS X 1001 한글 음절 | 2,350 | 설계 8.2절의 범위입니다. 표준 라이브러리의 `euc_kr` 코덱으로 KS X 1001 16~40행을 풀어 셉니다 |
| 한글 호환 자모 (U+3131~U+3163) | 51 | 작업실의 입력 칸에서 한글을 조합하는 동안 `ㄱ`, `ㅏ` 같은 자모가 보입니다. 없으면 조합할 때마다 다른 글꼴로 떨어져 열이 흔들립니다 |
| KS X 1001 1행 | 94 | 문장 부호와 흔한 기호(`·` `…` `“` `”` `《` `》` `≤` `≥` `→` `×` 따위)입니다. AI나 사람이 원문의 주석에 흔히 씁니다 |
| 고정폭으로 찍히는 글의 기호 | 5 (`→` `⇒` `×` `═` `─`) | 검사기 출력과 시연 스크립트와 검사기 소스에 나옵니다. `→`와 `×`는 1행에 이미 있고, 새로 더해지는 것은 `⇒` `═` `─` 셋입니다 |
| 측정 견본 | 1 (`힣`) | 아래 측정의 견본입니다. 유니코드 한글 음절의 마지막 글자이고 KS X 1001에는 없어서 따로 담습니다 |

`═`는 검사기가 아니라 `run_demo.sh`가 찍는 구분선이라 책에서는 CSS 괘선으로 그립니다(설계 3.4절). 그래도 원문 보기에서 시연 스크립트를 보일 수 있으므로 담았습니다. D2Coding 1.4.0에는 이 글리프가 있습니다.

이 README를 쓴 때(2026-11-22) 이 작업 트리의 글 파일 48개에 한글 음절 820여 자가 나왔고, 모두 KS X 1001 안에 있거나 위 견본(`힣`)이었습니다. 고정폭으로 찍히는 글의 비ASCII 글자는 `×` `→` `⇒` `─` `═` 다섯이었습니다. 고정폭 밖의 글에만 나오고 담지 않은 글자는 26자였습니다(설계 문서의 와이어프레임 괘선, `⌘` `▸` `✓`, 조사 문서의 그리스 문자와 한자 따위). 이 수는 저장소의 글이 바뀌면 함께 바뀝니다.

담지 않은 글자가 작업실에 입력되면 그 글자는 다른 글꼴로 떨어집니다. 설계 8.2절은 그때 같은 방식으로 이름을 바꾼 전체본을 받는다고 적었습니다. 이 도구는 아직 전체본을 만들지 않습니다. 같은 처리(힌팅을 지우고 이름을 바꿈)로 원본 cmap 전체(19,936자)를 담아 보면 woff2가 Regular 1,303,740바이트, Bold 1,372,280바이트였습니다. 1단계에서 필요해지면 `charset()` 대신 원본 cmap 전체를 넘기는 길을 하나 더하면 됩니다.

### 힌팅을 지운 이유

같은 2,594자를 담았을 때의 woff2 크기입니다.

| | 힌팅을 지움 (채택) | 힌팅을 남김 |
| --- | --- | --- |
| Regular | 131,176바이트 | 285,092바이트 |
| Bold | 141,572바이트 | 319,568바이트 |

D2Coding의 TrueType 힌팅 명령은 woff2에서도 파일의 절반이 넘습니다. 고정폭은 `font-display: block`이라 받는 동안 글자가 비어 보이므로(설계 3.6절) 크기가 곧 빈 화면의 길이입니다. 1.6Mbps에서 Regular는 약 0.66초, 힌팅을 남기면 약 1.43초입니다. macOS, iOS, Android의 브라우저는 TrueType 힌팅 명령을 쓰지 않으므로 이득을 보는 곳은 저해상도 Windows뿐입니다. 힌팅을 지웠으므로 `gasp`는 모든 크기에서 부드럽게만 그리도록(`0xFFFF: 0x000F`) 고쳤습니다. 다시 남기려면 스크립트의 `KEEP_HINTING`을 `True`로 바꾸고 `RECIPE`를 올리십시오.

함께 지운 것은 `GSUB`(원본에는 점 찍은 0을 켜는 `cv01`, `ss01` 두 기능뿐이고, 기본은 빗금 친 0입니다), `FFTM`(FontForge의 시각), `post`의 글리프 이름입니다. 다른 글리프의 부품으로만 쓰이는 글리프(예: `≒`의 부품)는 글리프로 남되 cmap에서는 뺐습니다. 그래서 cmap은 위 2,594자와 정확히 같고, 글리프는 2,600개입니다.

### 측정

`subset_fonts.py`가 만든 woff2를 fontTools로 다시 열어 `hmtx`의 advance width를 읽은 값입니다. UPM은 1000이고, px는 설계 3.2절의 고정폭 크기 14px에서의 값입니다. Regular와 Bold가 같습니다.

| 글자 | 코드 포인트 | advance | em | 14px에서 |
| --- | --- | --- | --- | --- |
| `M` | U+004D | 500 | 0.5 | 7px |
| `0` | U+0030 | 500 | 0.5 | 7px |
| `\|` | U+007C | 500 | 0.5 | 7px |
| `가` | U+AC00 | 1000 | 1.0 | 14px |
| `힣` | U+D7A3 | 1000 | 1.0 | 14px |
| `읽` | U+C77D | 1000 | 1.0 | 14px |
| `→` | U+2192 | 500 | 0.5 | 7px |
| `⇒` | U+21D2 | 500 | 0.5 | 7px |
| `×` | U+00D7 | 500 | 0.5 | 7px |
| `═` | U+2550 | 500 | 0.5 | 7px |

- 한글 음절의 폭은 반각의 **정확히 2배**(1000 = 2 × 500)입니다. 견본만이 아니라 담은 한글 음절 2,351자와 호환 자모 51자가 모두 1000이고, ASCII 95자는 모두 500입니다.
- 담은 2,594자 가운데 반각이 170자, 전각이 2,424자이고 다른 폭은 없습니다. 14px로 두면 칸이 7px과 14px의 정수가 됩니다.
- `→` `⇒` `×` `═`는 반각입니다. 네 글자 모두 유니코드의 East Asian Width가 Ambiguous인데, 대부분의 터미널이 이런 글자를 한 칸으로 그리는 것과 같습니다. 그래서 검사기 출력의 줄 맞춤이 터미널에서와 같게 나옵니다.
- 그 밖에 반각인 비ASCII 글자는 1행의 `§ ¨ ° ± · × ÷ ― ‘ ’ “ ” ‥ … ′ ″ ※ ℃ Å(U+212B) ← ↑ → ↓ ↔` 와 수학 기호, 도형(`○ ● □ ■ △ ▲ ◇ ◆ ★ ☆` 따위)입니다. `、` `。` `〈` `〉` `《` `》` `「` `」` `『` `』` `【` `】` 과 전각 기호(`＼` `￠` `￡` `￥` `￢`), 전각 공백(U+3000)은 전각입니다.
- 세로 치수는 원본 그대로입니다. hhea는 ascender 850, descender −230, lineGap 80이고, OS/2의 typo는 850 / −150 / 160, win은 903 / 257이며 `USE_TYPO_METRICS`는 꺼져 있습니다. 줄 높이는 CSS에서 `14px/1.5`로 정하므로 줄 간격은 플랫폼과 무관하게 21px입니다.

### 출처와 SHA-256

| 파일 | 출처 | SHA-256 |
| --- | --- | --- |
| `D2Coding-Ver1.4.0-20261003.zip` (21,298,887바이트) | https://github.com/naver/d2-coding-font/releases/download/VER1.4.0/D2Coding-Ver1.4.0-20261003.zip (릴리스 쪽: https://github.com/naver/d2-coding-font/releases/tag/VER1.4.0, 2026-10-03) | `17e2da5e2879006eb725b87943f7988736ef8b6c9f8b84bc8e3bdbcb8dd46744` (GitHub가 그 자산에 적어 둔 digest와 같습니다) |
| zip 안의 `D2Coding/D2Coding-Ver1.4.0-20261003.ttf` | 위 zip | `d5f2b6bf5b1826cfbf3734c70582f0cd42ea2e1d6c2636ae681b612bc9c5682f` |
| zip 안의 `D2Coding/D2CodingBold-Ver1.4.0-20261003.ttf` | 위 zip | `14a0cfa4d96fbd976bc4b1a6ef81e51df353a1689d5273ebcd908c857a4f2752` |
| zip 안의 `OFL.txt` | 위 zip | `1807e8dec4d65f474cbf9be39f5e2254ecb81702babc320749e272ea66ffcc69` |

만든 파일입니다.

| 파일 | 바이트 | SHA-256 |
| --- | --- | --- |
| `GoetheMono-Regular.woff2` | 131,176 | `125d7c3e58603b3c532f976a828eae6838e587308ad7349424870bf46ed0d5df` |
| `GoetheMono-Bold.woff2` | 141,572 | `c99cd1d1d981f8237df2094fa844666a47ecbf123723096ecb5085d278a835c2` |
| `OFL.txt` | 4,511 | `1807e8dec4d65f474cbf9be39f5e2254ecb81702babc320749e272ea66ffcc69` (원본과 같습니다) |

### 다시 돌리면 같은 파일이 나옵니다

같은 원본, fontTools 4.60.2, brotli 1.2.1이면 몇 번을 돌려도 바이트까지 같은 파일이 나옵니다. 시각을 새로 찍지 않고(`head.modified`는 원본의 값 그대로), 글자 목록을 정렬해 넘기고, `goethe-mono.json`에도 시각을 적지 않기 때문입니다. 2026-11-22 Python 3.9.6에서 별도 프로세스로 여러 번 돌려 같은 SHA-256을 얻었고, `--check`가 zip, 로컬 TTF, 공식 릴리스를 새로 받는 세 길 모두에서 통과했습니다. fontTools나 brotli의 판이 다르면 경고를 내고, 그때는 바이트가 달라질 수 있습니다.

### CSS에서 쓰는 법

```html
<link rel="preload" href="fonts/GoetheMono-Regular.woff2" as="font" type="font/woff2" crossorigin>
```

```css
@font-face {
  font-family: "Goethe Mono";
  src: url("fonts/GoetheMono-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: "Goethe Mono";
  src: url("fonts/GoetheMono-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: block;
}
pre, code, textarea {
  font: 400 14px/1.5 "Goethe Mono", monospace;
  font-variant-ligatures: none;
  font-kerning: none;
  letter-spacing: 0;
}
```

`preload`는 Regular에만 겁니다. Bold는 쓰이는 쪽에서만 받습니다. `font-synthesis: none`을 주는 지면에서는 Bold의 `@font-face`가 있어야 굵은 고정폭이 나옵니다.

### 확인하지 못한 것

- 브라우저에서의 실제 렌더 폭과, 브라우저의 글꼴 검사기(OTS)가 이 파일을 받아들이는지. 이 도구의 측정은 fontTools로 읽은 글꼴 내부 값입니다. 설계 10절 0단계 완료 조건 4의 "한글 폭이 정확히 반각의 두 배인가"는 글꼴 값으로는 참이고, 화면의 실측은 견본에서 합니다.
- 힌팅을 지운 글꼴이 저해상도 Windows의 14px에서 어떻게 보이는지.
- Python 3.14에서 같은 바이트가 나오는지. 이 글꼴을 만든 때의 기기에는 3.9.6뿐이었습니다.

## fetch_fonts.py: 본문 글꼴 IBM Plex Sans KR과 픽셀 글꼴 Galmuri11

본문 글꼴과 픽셀 글꼴을 만든 이가 npm에 판 번호와 함께 싣는 꾸러미에서 받아 `static/fonts/`에 둡니다(설계 문서 3.2절, 8.2절). 글꼴 파일은 한 바이트도 고치지 않습니다. 꾸러미는 npm으로 설치하지 않고 메모리에서만 열므로 꾸러미의 스크립트는 돌지 않습니다(`@ibm/plex-sans-kr`의 `postinstall`은 원격 측정을 보냅니다).

- **본문.** IBM Plex Sans KR 1.1.0(꾸러미 `@ibm/plex-sans-kr`)의 정적 굵기 셋, 300(Light)·400(Regular)·500(Medium)입니다. 사용자가 goethe Admin 디자인 시스템을 따르라고 하여 Pretendard에서 바꿨습니다(결정 270). IBM이 unicode-range로 나눈 조각(`fonts/split/woff2/hinted/`, 굵기마다 94개)과 굵기마다의 CSS에서 읽은 unicode-range를 그대로 쓰고, 책과 작업실에 찍히는 글자를 담은 조각만 굵기마다 둡니다. 지금은 굵기마다 31개, 모두 93개 886,068바이트입니다. 저작권자의 조각을 고치지 않고 골라 싣는 것이라 고친 판(Modified Version)이 아니므로 예약 글꼴 이름 "Plex"를 그대로 씁니다. 고지는 꾸러미의 `LICENSE.txt`를 그대로(줄 끝의 CRLF도) `OFL-Plex.txt`로 둡니다.
- **픽셀.** Galmuri 2.40.3(꾸러미 `galmuri`)의 `dist/Galmuri11.woff2` 한 파일(504,736바이트)을 통째로 둡니다. 고지는 `OFL-Galmuri.txt`입니다(결정 258, 270).

| 산출물 | 내용 |
| --- | --- |
| `static/fonts/IBMPlexSansKR-<굵기 이름>-<조각>.woff2` | 굵기마다 고른 조각. 꾸러미의 것 그대로입니다 |
| `static/fonts/Galmuri11.woff2` | 픽셀 글꼴. 꾸러미의 것 그대로입니다 |
| `static/fonts/OFL-Plex.txt`, `OFL-Galmuri.txt` | 꾸러미의 고지 그대로입니다 |
| `static/fonts/plex-sans-kr.json`, `galmuri.json` | 출처와 해시, 굵기와 조각마다의 unicode-range와 cmap, 고른 근거. 빌드가 표준 라이브러리만으로 해시와 글자 포함을 대조할 때 씁니다 |
| `static/book.css`, `static/workshop.css`의 글꼴 구간 | 굵기와 조각마다와 픽셀 글꼴의 `@font-face`입니다. 두 파일에 같은 글이 들어가고, 빌드가 기록에서 지은 글과 같은지 봅니다 |

```sh
# subset_fonts.py 와 같은 가상환경을 씁니다
# npm 에서 두 꾸러미(약 17MB 와 13MB)를 받아 옵니다
~/.venvs/goethe-fonts/bin/python -I goethe-playground/tools/fetch_fonts.py

# 받아 둔 꾸러미를 씁니다. 그 경로에 파일이 없으면 받아서 그 자리에 둡니다
~/.venvs/goethe-fonts/bin/python -I goethe-playground/tools/fetch_fonts.py \
  --plex ~/Downloads/plex-sans-kr-1.1.0.tgz --galmuri ~/Downloads/galmuri-2.40.3.tgz

# 쓰지 않고, 커밋된 산출물과 바이트까지 같은지만 봅니다
~/.venvs/goethe-fonts/bin/python -I goethe-playground/tools/fetch_fonts.py --check --plex … --galmuri …
```

꾸러미의 크기와 SHA-256과 npm의 integrity(SHA-512)를 스크립트 머리의 기록(`SANS`, `PIXEL`)과 대조하고, 하나라도 다르면 멈춥니다. 고르는 글자는 빌드의 함수로 지금의 원본에서 찍어 모으므로 몇 분 걸립니다. 빌드가 "판에 찍히는 글자가 커밋된 글꼴에 없습니다"로 멈추면 이 도구를 다시 돌려 조각을 더하고, 쪽이나 글이 늘면 조각이 그대로여도 기록의 고른 근거(`basis`)가 바뀌므로 다시 돌립니다. 고르지 않게 된 조각과 걷어 낸 옛 본문 글꼴(본명조, Pretendard)의 파일은 지웁니다.

## selftest_browser.py: 헤드리스 브라우저로 자체 검사

브라우저 selftest의 구동기입니다(설계 문서 8.4절). 빌드는 이 스크립트에 기대지 않습니다. 로컬에서는 `scripts/check.sh --full`이 Playwright가 있는 Python을 찾으면 이 스크립트를 돌리고(없으면 요약에 "건너뜀"으로 남습니다. `--selftest-python <경로>`로 줄 수 있습니다), GitHub Actions에서는 `ci.yml`의 `goethe-playground-selftest`가 주 1회 예약과 손으로 시작할 때 돌립니다. PR마다는 돌지 않습니다(최상위 `CONVENTIONS.md`의 "검사"). 하는 일은 스크립트 머리의 docstring에 적힌 여덟입니다.

1. `site/`를 `python3 -m http.server`로 띄웁니다(빈 포트, 127.0.0.1).
2. `site/selftest.html?long=1`을 열고 `document.documentElement.dataset.selftest`가 `pass`나 `fail`이 될 때까지 기다립니다. 작업실을 iframe으로 열고, 틀 셋의 견본에서 교정지의 `textContent`가 빌드가 네이티브 CLI로 찍은 출력과 같은지, 들이기와 내려받기가 바이트까지 같은지, 검사기가 멈추는 입력에서 Traceback 대신 조판자 주가 뜨는지, 상한 20만의 작업이 30초에 끊기고 다음 작업이 1.5초 안에 받아지는지 봅니다.
3. 작업실을 390, 1024, 1440px 폭으로 열고 [찍기]를 실제로 눌러 판정 줄이 스크롤 없이 보이는지, 쪽 전체의 가로 스크롤이 없는지 봅니다(설계 문서 10절 1단계 완료 조건 6).
4. 책의 5장을 같은 세 폭으로 열어 도판 5-1의 11행 번호(지우기 자리)를 실제로 누른 뒤, 달라진 판정 줄이 스크롤 없이 보이는지, 쪽 전체의 가로 스크롤이 없는지 봅니다(3단계 완료 조건 4). 1440px에서는 맨 위 쪽의 첫 그리기가 엔진을 받기 시작한 때(워커를 만든 때. Pyodide의 요청은 그 뒤입니다)보다 먼저인지도 봅니다(3단계 조건 6의 앞부분). 본문 글꼴과 픽셀 글꼴은 `swap`이라 받는 사이에 줄이 바뀔 수 있으므로 글꼴을 받은 뒤에 잽니다(PG-05d, PG-20).
4의 둘. 영수증이 나오는 움직임(결정 271): 책의 5장과 작업실을 1440px 폭으로 열어, 쪽을 열 때는 움직임이 없고 새 결과(도판 5-1의 11행 지우기, [찍기]) 뒤에 판정 줄과 교정지가 나오며(판정 줄은 한 번만), 나오는 동안의 `clip-path`가 `inset()`이고 끝나면 `clip-path`와 도는 움직임이 남지 않는지, 동작 줄이기(`prefers-reduced-motion: reduce`)에서는 돌지 않고 손으로 돌려 본 움직임도 양식의 `clip-path: none`이 덮는지 봅니다.
5. 책에서 방주의 라벨이 있는 쪽(5장, 6장, 부록 나)을 1024, 1440px 폭으로 열어 방주 상자(라벨 `a.mn`과 살아 있는 도판의 안내 `.side`)가 서로 겹치지 않고 창을 넘지 않는지 잽니다(4단계 완료 조건 3. PG-06b). 5장에는 방주의 견본(2행의 조건을 틀리게 고쳐 한 행에 결과 넷이 몰리는 판. `press/build.py`의 `margin_specimen`이 그 자리에서 짓습니다)을 넣고, 도판 5-1은 11행과 7행을 지운 교정 상태에서도 잽니다.
6. 책의 5장을 같은 세 폭으로 열어 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB(1,500,000바이트) 이하인지, 본문 글꼴(IBM Plex Sans KR의 굵기 300, 400, 500. 결정 270)의 조각과 영수증과 포인트의 픽셀 글꼴(Galmuri11)이 실제로 받아져 쓰이고 받지 못한 글꼴이 없는지 봅니다(3단계 조건 6의 나머지. PG-05d, PG-20).
7. 책의 쪽 모두를 320px 폭(과 200% 확대에 맞먹는 640px 폭, 판의 틀이 바뀌는 720px 폭, 영수증이 넓게 나가는 768px 폭. 결정 270)으로 열어 쪽 전체의 가로 스크롤이 없는지(표와 코드 블록 안은 예외), 읽기 설정을 펼친 채로도 그런지 봅니다. 부록 가를 1024px 폭으로 열어 별지(기능 파일 전체의 조판)의 진술 단이 판면(612px) 이상이고 별지가 창을 넘지 않는지 잽니다. 읽기 설정으로 고른 지면이 `book.js` 없이 쪽 머리의 짧은 스크립트만으로 드는지 봅니다. 쪽마다 글(제목, 문단, 목록, 표, 원문, 교정지, 캡션)의 글자색과 지면색의 대비가 모두 4.5:1 이상인지 밝은 지면, 어두운 지면(기기의 설정), 읽기 설정으로 고른 지면에서 잽니다(4단계 완료 조건 5. PG-06d). 같은 지면들과 작업실(밝은 지면, 어두운 지면)에서 제목(쪽의 h1과 그 안의 장 번호, 작업실의 틀 카드와 그 머리)이 쪽의 바탕 위에 있고 바탕과 다른 면(배경, 그림자, 테, 윤곽)이 없는지, 영역과 문단의 머리(h2~h6, 표의 머리 칸, 캡션, 범례)가 제 면을 칠하지 않는지 봅니다(결정 271).
8. 스크립트를 끈 브라우저로 책의 쪽 모두를 390, 1024px 폭으로 열어 쪽의 글(제목, 문단, 목록, 표, 원문과 교정지, 도판의 판정 줄)이 모두 그려지고, 스크립트가 붙이는 것(단추, 읽기 설정)이 없고, 쪽 사이의 고리가 모두 있는 쪽을 가리키는지 봅니다(4단계 완료 조건 6. PG-06d).

```sh
python3 -m venv ~/.venvs/goethe-selftest
~/.venvs/goethe-selftest/bin/pip install playwright==1.59.0
~/.venvs/goethe-selftest/bin/python -m playwright install chromium

# 저장소 최상위에서
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py

# 설치된 Google Chrome 으로, 30초 감시 장치는 건너뛰고
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --channel chrome --short
```

하나라도 실패하면 종료 코드 1, 브라우저를 띄우지 못하면 2입니다. `--out 경로`를 주면 결과를 JSON으로 남깁니다. Actions의 주 1회 예약 실행은 Chromium, Firefox, WebKit으로 돌립니다. Firefox와 WebKit의 실패는 기록만 하고 실행을 실패로 만들지 않습니다. 손으로 시작할 때는 브라우저를 고르고, 기본값은 Chromium입니다.

### Firefox와 WebKit으로 돌리기

`--browser`로 브라우저를 고릅니다(`chromium`, `firefox`, `webkit`. 기본값은 `chromium`). Playwright가 그 브라우저를 받아 두어야 하므로, 위의 가상환경에 세 브라우저를 한 번 받습니다. 설계 8.4절대로 Firefox와 WebKit의 결과는 기록만 하고, 완료 조건은 Chromium의 결과로 봅니다. 6단계에서는 단위가 병합될 때마다가 아니라 원문 보기(PG-08e)의 병합 뒤 한 번 돌려 결과 파일을 PR이나 프로젝트 세션에 넘깁니다(`goethe-lang/docs/work/claude-code.md`의 "PG-08을 연 것"). 5단계의 기록은 [`docs/measurements/2026-11-30-stage5-browsers.md`](../docs/measurements/2026-11-30-stage5-browsers.md)에 있습니다.

```bash
~/.venvs/goethe-selftest/bin/python -m playwright install chromium firefox webkit
```

저장소 최상위에서 브라우저마다:

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser chromium --out selftest-chromium.json
```

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser firefox --out selftest-firefox.json
```

```bash
~/.venvs/goethe-selftest/bin/python goethe-playground/tools/selftest_browser.py --browser webkit --out selftest-webkit.json
```

`scripts/check.sh --full`은 Chromium으로만 돌립니다. 클라우드 세션은 `cdn.jsdelivr.net`이 막혀 있어 이 스크립트가 그대로는 돌지 않습니다. 그때 세션이 Pyodide를 npm의 같은 판으로 받아 대 주는 우회로로 돌린 결과는 PR 본문에 따로 적습니다.
