# 4단계 PG-06a: 원고 전체와 조판 지시서 (2026-11-27)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 첫 단위 PG-06a에서 잰 것이다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 닫는 조건은 4단계 완료 판정 조건 1, 2와, 조건 4 가운데 교정 전의 보고다. 기준 커밋은 `main`의 `ef579bb`(PR #90의 병합)이고, 클라우드 세션의 Linux에서 Python 3.13(빌드와 시험은 3.9, 3.14도)과 미리 깔린 Chromium으로 쟀다.

## 찍은 쪽

빌드가 원고 `goethe-lang/docs/guide-human.md`(355행) 전체를 `press/markdown.py`의 `book`으로 읽어 쪽 17개를 찍는다. 차례 `index.html`(원고의 쪽 머리와 앞붙이 1–5행, 책의 쪽 목록, 가제본의 다른 쪽), 장 `ch01.html`~`ch12.html`, 뒷붙이 `answers.html`(연습 1의 답), `appendix-a.html`(부록 가. 예시 전문: `commerce.goethe`, `small.world`, `place_order.goethe`, `place_order_v2.goethe`를 글자 그대로), `appendix-b.html`(부록 나. 데모 9단계의 교정지), `colophon.html`(판권)이다. 합계 142,721바이트다. `ch05.html`은 앞뒤 쪽의 고리 한 줄만 늘었다.

- 원고의 블록: 쪽 머리 1, 앞붙이 문단 2, 장 머리 12, 뒷붙이 머리 1, 문단 46, 목록 9(8장의 번호 목록 2에 빈 줄 없이 이어 들인 목록 하나 포함), 표 6, 코드 블록 11, 문서 출력 검사의 표지 주석 5줄(찍지 않는다). 인라인 코드 229곳, 링크 0.
- 변환기에 더한 구문은 둘이다. 원고 전체의 꼴(쪽 머리, 앞붙이, `## <번호>. ` 장, 번호 없는 `## ` 뒷붙이)과, 항목 바로 다음 줄에 빈 줄 없이 들인 목록(CommonMark의 딸린 목록. 바깥 목록을 느슨하게 만들지 않는다)이다. 나머지는 PG-14의 넓힌 구문 그대로다.
- **cmark-gfm 대조.** 스크래치 가상환경의 `cmarkgfm`(GitHub의 cmark-gfm)으로 원고의 토막 14개(앞붙이, 장 열둘, 답)를 찍어 이 변환기의 HTML과 태그(문단, 목록, 항목, 강조, 코드, 표의 칸, 제목)와 글의 흐름을 견주었다. 14개 모두 같다. 바로 이어 들인 목록을 손으로 만든 예 11개와 무작위 작은 문서 3,000개로도 견주었고, 변환기가 받아들인 324개가 모두 같았다(나머지는 변환기가 모르는 구문으로 멈췄다). 이 대조는 저장소에 들이지 않았다(새 의존성).

## 조건 1: 원고의 코드 블록이 모두 조판 지시서에 있다

지금의 원고에는 코드 블록이 11개다. 설계 문서가 적었던 9개는 PR #45(C-22의 `48f267e`)와 PR #50(C-25의 `0fb1d6e`)이 하나씩 더하기 전의 수이고, 이 PR에서 설계 문서의 그 수를 고쳤다. 조판 지시서 `manuscript/imposition.json`은 장마다 `fences`에 코드 블록의 첫머리와 그 블록이 인용하는 것(`cites`)을 적는다. 명령과 출력(`session`) 5개(6장 1, 7장 1, 8장 3), 파일의 토막(`excerpt`) 4개(5장의 행, 7장의 `examples`, 10장의 어휘와 범위), 따라 칠 명령(`commands`) 2개(연습 2, 4)다. 빌드는 원고의 코드 블록이 정확히 한 항목에 맞고 항목이 정확히 한 블록에 맞지 않으면 멈춘다(`test_press.py`의 `BookTest`).

## 조건 2: 데모 9블록의 교정지

`appendix-b.html`의 교정지 아홉(`b-1-proof`~`b-9-proof`)의 `textContent`가 `goethe-lang/prototype/demo_output.txt`의 단계마다의 토막(머리의 괘선 뒤부터 `(종료 코드 N)` 줄 앞까지)과 같다. 빌드는 그 토막을 네이티브 CLI로 다시 돌려 `demo_output.txt`에서 찾고(0단계부터의 `demo_expected`), 시험(`BookTest.test_demo_proofs_are_the_blocks_of_demo_output`)은 빌드와 따로 `demo_output.txt`를 괘선으로 나눠 견준다.

## 조건 4 가운데 교정 전의 보고: 원고 인용 대조

`press/build.py`의 `citation_report`가 조판 지시서의 `cites`대로 코드 블록을 실제와 견준다. 명령과 출력은 `prototype/`의 사본 폴더에서 `$ ` 줄을 차례로 돌려 그 아래 줄들이 실제 출력에 같은 차례로 있는지 보고(줄 사이의 생략은 받고 줄의 일부만 옮긴 것은 다르다. goethe-lang의 문서 출력 검사와 같은 규칙이고 표지 없는 블록도 본다), 파일의 토막은 그 파일에 이어진 줄로 있는지 보고(주석, 줄 안의 빈칸 차이, 토막 전체의 들여쓰기는 보지 않는다), 따라 칠 명령은 줄마다 돌려 종료 코드가 0이나 1인지 본다. 빌드는 멈추지 않고 찍을 때와 `--check`에서 한 줄로, `--report`에서 블록마다 보인다.

**교정 전의 커밋.** cur 2.3절이 찾은 어긋남을 C-22가 고친 커밋은 `48f267e`("C-22: 안내서를 0.2.0의 검사기에 맞춤", PR #45)다. 그 부모 `90c2eee`(2026-11-24 15:08:08 +0900)의 사본에서, 그 커밋의 원고와 그 커밋의 `prototype/`으로 지금의 `citation_report`를 돌렸다. 조판 지시서는 그 원고의 코드 블록 9개에 맞춰 스크래치에 따로 두었다(명령이 없는 6장의 감사 줄은 `demo_output.txt`의 토막으로 적었다). 보고는 이렇다.

```
같음  goethe-lang/docs/guide-human.md:76  5장  파일의 토막 (goethe-lang/prototype/place_order.goethe)
다름  goethe-lang/docs/guide-human.md:109  6장  파일의 토막 (goethe-lang/prototype/demo_output.txt)
      goethe-lang/docs/guide-human.md:110: goethe-lang/prototype/demo_output.txt 에 이 토막이 이어진 줄로 없습니다: '  I5        checked, tested     충족  [checked up to small; tested 77109 cases, order_service.py@c40fa197db20]'
다름  goethe-lang/docs/guide-human.md:121  7장  명령과 출력
      goethe-lang/docs/guide-human.md:124: '$ python3 goethe.py questions place_order.goethe' 의 실제 출력에 이 줄이 앞 줄들 다음 차례로 없습니다: '  질문 1 / 2     대상: lifecycle #2 의 emits OrderRejected'
      goethe-lang/docs/guide-human.md:127: '$ python3 goethe.py questions place_order.goethe' 의 실제 출력에 이 줄이 앞 줄들 다음 차례로 없습니다: '    변이     : o3: Draft → Draft, emits nothing  (lifecycle #2)'
같음  goethe-lang/docs/guide-human.md:139  7장  파일의 토막 (goethe-lang/prototype/place_order.goethe)
다름  goethe-lang/docs/guide-human.md:153  8장  명령과 출력
      goethe-lang/docs/guide-human.md:165: '$ python3 goethe.py diff place_order.goethe place_order_v2.goethe' 의 실제 출력에 이 줄이 앞 줄들 다음 차례로 없습니다: '  충돌  E2  ...'
같음  goethe-lang/docs/guide-human.md:197  10장  파일의 토막 (goethe-lang/prototype/commerce.goethe)
같음  goethe-lang/docs/guide-human.md:205  10장  파일의 토막 (goethe-lang/prototype/small.world)
같음  goethe-lang/docs/guide-human.md:230  11장  따라 칠 명령
같음  goethe-lang/docs/guide-human.md:241  11장  따라 칠 명령
원고 인용 대조: goethe-lang/docs/guide-human.md 의 코드 블록 9개(명령과 출력 2, 파일의 토막 5, 따라 칠 명령 2)를 견주었습니다. 다른 곳 3곳: 109행(6장), 121행(7장), 153행(8장).
```

- cur 2.3절의 두 곳을 잡았다. 7장의 `변이` 줄(127행. 실제 출력은 그 뒤에 `(OrderRejected 을(를) 내보내지 않음)`이 붙는다)과 8장의 diff 발췌(153행의 블록. `충돌  E2  ...`처럼 줄의 일부만 옮긴 줄)다.
- 그 밖에 둘이 더 나왔다. 7장의 `질문 1 / 2`(124행)와 6장의 감사 줄의 `tested 77109 cases`(110행)다. cur 2.3절을 조사한 뒤 그 커밋까지 검사기가 바뀌어(변이가 늘어 질문이 8개가 되었고, test의 대조 수가 135835가 되었다) 생긴 어긋남이다. 그 커밋의 `demo_output.txt`의 감사 줄은 `tested 135835 cases`이고, 질문은 8개다.
- 8장의 diff 발췌에 머리줄, 자체 검사 절, 판정 줄이 빠진 것(cur 2.3절의 "발췌")은 이 규칙에서 생략으로 받는다. 이 블록이 잡힌 것은 `...`로 줄인 줄 때문이다.

**교정 뒤.** 지금의 원고(`ef579bb`)에서는 코드 블록 11개가 모두 같다. `원고 인용 대조: goethe-lang/docs/guide-human.md 의 코드 블록 11개(명령과 출력 5, 파일의 토막 4, 따라 칠 명령 2)를 견주었습니다. 다른 곳 0곳.` 설계 문서 5.3절의 L5 가운데 두 곳의 교정은 C-22가 PR #45에서 이미 했고, 그 PR이 원고의 출력 블록에 문서 출력 검사의 표지를 달았다. 조건 4의 "교정 뒤 0건"을 L5의 병합 뒤 다시 확인하기로 한 계획(작업 문서의 "PG-06을 연 것")과 이 기록의 관계는 PR의 "남은 질문"에 적었다.

## 판면

빌드가 찍은 쪽 14개(차례, 장 가운데 1, 4~8, 10~12, 답, 부록 둘, 판권)를 스크립트를 끈 Chromium에서 320, 390, 1024, 1440px 폭으로 열었다. 쪽 전체의 가로 스크롤(`scrollWidth > clientWidth`)은 어디에도 없었고, 바깥 출처로 가는 요청은 0건이었다. 폭별 배치와 접근성(조건 5, 6)의 판정은 PG-06d의 몫이라 여기서는 넘침만 보았다.

## 시간

- `press/build.py`(쓰기) 59초. 원고 인용 대조 보고 약 10초가 더해졌다(5개의 명령과 출력 블록을 돌린다). 부록 나의 데모 실행은 0단계의 기대 출력과 같은 실행을 한 번만 쓴다.
- 글자 포함 검사는 새 쪽에서도 통과했다. 본명조의 조각은 그대로이고(원고 전체로 골랐으므로), `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`(고른 쪽의 목록과 글자 수)만 새로 썼다.
