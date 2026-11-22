# 조사 보고: 책처럼 조판된 인터랙티브 기술 문서의 선례와, 책 지면 안에 코드 편집·실행 결과를 넣는 방법

## 0. 조사 방법과 먼저 알릴 사실

- 확인 방법은 세 가지다. (1) WebFetch 요약, (2) curl 로 CSS·HTML 원문 직접 확인(아래의 판면 폭·글꼴 수치는 모두 여기서 나왔다), (3) 내장 브라우저로 SPA 를 실제로 열어 클릭(Source Academy, Natural Number Game, jsCoq, Tour of Go, Seeing Theory, Eloquent JavaScript 편집기, Theorem Proving in Lean). 기준일 2026-11-22.
- 저장소는 읽기만 했다. 읽은 파일: /Users/dlwlsgkdn/goethe/goethe-lang/prototype/place_order.goethe, /Users/dlwlsgkdn/goethe/goethe-lang/prototype/commerce.goethe, /Users/dlwlsgkdn/goethe/goethe-lang/prototype/small.world, /Users/dlwlsgkdn/goethe/goethe-lang/prototype/demo_output.txt, /Users/dlwlsgkdn/goethe/goethe-lang/README.md, /Users/dlwlsgkdn/goethe/goethe-lang/docs/guide-human.md, /Users/dlwlsgkdn/goethe/goethe-lang/docs/research.md(목차와 일부 줄).
- 원문을 재어 본 결과(설계에 직접 영향):
  - place_order.goethe 는 68줄. lifecycle 표의 완전한 행은 **165칸**이다(과제 설명의 "약 120자"보다 넓다). 표 밖 최장 줄은 114칸, 80칸을 넘는 줄이 19줄.
  - commerce.goethe 는 33줄·최장 86칸, small.world 는 8줄·최장 67칸. 한글은 `--` 주석(줄 끝 또는 한 줄 전체)에만 나오므로 표의 파이프 정렬을 깨지 않는다.
  - 검사기 출력(demo_output.txt)은 행별 시나리오 줄이 최장 204칸이다.
  - 표의 열별 최대 내용 길이는 #=2, in=15, on=48, when=27, next=15, emits=40 자다.
- 폭 산술(가정: 고정폭 글자 폭 0.5~0.6em). 165칸은 13px 에서 약 1,070~1,290px, 14px 에서 약 1,155~1,390px 가 필요하다. 아래 선례들의 본문 단은 576~770px 이고, 그 안에 들어가는 고정폭 글자는 64~74칸 정도다(EJS 700px÷18px PT Mono, Crafting Interpreters 576px÷13px Source Code Pro). **원문 표는 어떤 책 판면에도 들어가지 않는다.** 반면 조판된 표는 on·emits 칸을 쉼표에서 줄바꿈하면 대략 720~800px 에 들어간다(추정치, 실측 아님).
- 관찰한 페이지의 문장은 인용 제한 때문에 대부분 우리말로 옮겨 적었다. 직접 인용은 5번의 한 문장뿐이다.

## 1. 선례 정리

| 선례 | 지면 구성 | 코드 편집·실행 | 결과의 위치와 모양 | 장 구조·진행 표시 | 연습 문제 |
|---|---|---|---|---|---|
| Eloquent JavaScript 4판 https://eloquentjavascript.net/03_functions.html (CSS: /css/ejs.css) | 한 단 `max-width: 35em`(700px), Georgia 20px/1.45, 제목 Cinzel, 코드 PT Mono 18px. 옆주 없음. 오른쪽 여백에는 ¶ 고정 링크와 편집기 단추만 | 가능. 정적 `<pre>` 를 클릭(또는 포커스 후 Enter)하면 **그 자리에서** CodeMirror 편집기로 바뀐다. 상자 없이 위아래 1px 괘선, 60% 크기의 줄 번호가 왼쪽 여백에, 실행·되돌리기 단추가 오른쪽 여백에 붙는다(직접 클릭해 확인). 조각들은 한 쪽 안에서 실행 환경을 공유 | 편집기 바로 아래 출력 칸(위 괘선, 최대 25em, 넘치면 스크롤). 정적 상태에서는 코드 안 주석 `// → 144` 로 기대값 표시 | 22장 3부. 위아래에 이전·표지·다음 기호만. 진행 표시 없음 | 장 끝. 편집 가능한 빈 블록과 힌트 펼치기(details). 해답은 별도 "코드 샌드박스" 쪽 |
| Crafting Interpreters https://craftinginterpreters.com/scanning.html (CSS: /style.css) | 본문 576px, Crimson 16px/24px. 오른쪽 방주 288px(본문 오른쪽 48px 밖), 전체 912px. 왼쪽 고정 목차 336px. 960px 이하에서 방주가 본문 안으로 접힌다 | 불가(정적). 코드 13px/20px Source Code Pro, `white-space: pre-wrap` | 본문 속 정적 블록. 코드 조각마다 **방주 자리에** 파일 이름과 끼워 넣을 위치를 11px 고정폭으로 표기 | 장 번호(§ 호버), Prev/Next, 목차. 진행 표시 없음 | 장 끝 Challenges 번호 목록(답 없음). 산세리프·옅은 색 상자로 본문과 구분. Design Note 별도 상자 |
| Practical Typography https://practicaltypography.com/typography-in-ten-minutes.html (CSS: /styles.css) | 글꼴 크기가 뷰포트에 비례(2.4vw, 1000px 이상 24px, 520px 이하 18px), 컨테이너 최대 1000px. 본문 글꼴을 독자가 바꿀 수 있다. 상호 참조는 작은 대문자(class xref) | 코드 없음 | 해당 없음 | 홈·위·다음 링크 | 없음 |
| Tufte CSS https://edwardtufte.github.io/tufte-css/ (CSS: /tufte.css) | body 87.5%(최대 1400px), 본문 단 55%(최대 770px), ET Book 21px. 옆주·방주는 오른쪽에 띄움(폭 50%, 오른쪽 바깥 −60%). 760px 이하에서는 숨기고 체크박스 토글로 펼침. `figure.fullwidth` | 불가 | 코드 블록은 폭 52.5% + 가로 스크롤 | 한 쪽 문서 | 없음 |
| Software Foundations https://softwarefoundations.cis.upenn.edu/lf-current/Basics.html | `.v` 원본에서 만든 문학적 문서. 산문과 코드가 교대로 나온다. 식별자마다 정의로 가는 링크 | 정적 판은 불가(자기 IDE 에서 열라고 안내) | 코드 안 주석으로 결과 표기 | 상단에 목차·색인·로드맵 | 별 개수·등급·이름을 적은 머리말, 채워 넣으라는 표시와 `Admitted.`, 끝에 ☐ |
| 같은 책의 jsCoq 판 https://coq.vercel.app/ext/sf/lf/full/Basics.html | 오른쪽 위 단추로 패널을 열면 본문이 왼쪽으로 좁아지고 오른쪽에 Goals / Messages / Packages 고정 패널(직접 확인) | 가능. 본문 속 코드 블록이 문서 전체에 이어지는 줄 번호를 단 편집기 | 오른쪽 고정 패널 | 위와 같음 | 위와 같음 |
| The Rust Book (mdBook) https://doc.rust-lang.org/book/ch03-02-data-types.html | 왼쪽 접이식 목차, 테마 6종, 검색, 좌우 화살표 키로 장 이동 | 실행 단추(이 쪽에 playground 블록 13개). Rust Playground 로 코드를 보내 실행. `editable` 속성으로 편집기 가능(https://rust-lang.github.io/mdBook/format/mdbook.html) | 코드 블록 바로 아래 | 목차 사이드바. 진행 표시 없음 | 없음 |
| Brown 실험판 https://rust-book.cs.brown.edu/ | mdBook 그대로 | 같음 | 같음. Aquascope 도해 추가 | 같음 | 절 끝 퀴즈(HTML 에서 quiz-placeholder 2개 확인). mdbook-quiz: 객관식·단답·실행 추적, 답 설명 칸, 전체 화면 옵션, 답 로컬 저장(https://github.com/cognitive-engineering-lab/mdbook-quiz). 본문 하이라이트·메모 |
| SICP JS (Source Academy) https://sourceacademy.org/sicpjs/1.1.1 | 한 단 산세리프. 상단 바에 목차·본문 검색·색인 검색·이전·다음 | 가능. 어두운 바탕의 조각을 클릭하면 **본문 단보다 넓게 그 자리에서 펼쳐지는** Playground(왼쪽 편집기, 오른쪽 REPL, Run·Share·Close, 확대 단추). 직접 클릭해 확인 | 펼친 Playground 오른쪽 칸. 정적 상태에서는 조각 아래 기대값 | 절 번호, 이전/다음 | 미확인 |
| Natural Number Game https://adam.math.hhu.de/#/g/leanprover-community/nng4 | 책 느낌 아님(게임 UI). 세 단: 설명 / 지도 또는 목표 / 인벤토리 | 한 줄 입력창 + Execute | 가운데 단: Objects 와 Goal | **세계 지도**(세계=큰 원, 레벨=작은 원, 나무 구조). 레벨 화면에 "Level 1 / 8", Previous/Next. 잠긴 전술은 자물쇠 | 레벨 자체가 문제 |
| Learn You a Haskell | 원 도메인 learnyouahaskell.com 은 2026-11-22 DNS 실패. 커뮤니티 사본 https://learnyouahaskell.github.io/starting-out.html : 한 단, 절마다 삽화 | 불가. `ghci>` 세션 정적 | 본문 속 | 위아래에 이전·목차·다음 | 없음 |
| Bret Victor https://worrydream.com/ExplorableExplanations/ , /LadderOfAbstraction/ , /LearnableProgramming/ | 에세이 한 단. 문단 다음에 그림, 조작 지시는 굵게 | 코드가 아니라 **문장 속 숫자**를 끌어서 바꾼다 | 같은 문단의 뒷부분과 그림이 즉시 바뀐다 | 에세이 | 없음 |
| Nicky Case https://ncase.me/trust/ , 설계 글 https://blog.ncase.me/explorable-explanations/ | 표지에 소요 시간 30분 표기, PLAY 단추(표지만 직접 확인) | 놀이형 조작 | 미확인(내부 화면) | 미확인 | 설계 글: 설명 속에 연습을 넣고, 작게 시작해 쌓고, 사람에게 시험해 보라고 권함 |
| Distill https://distill.pub/guide/ | 레이아웃 클래스: 본문 / 중간 / 쪽 / 화면 폭과 각각의 바깥 변형, 오른쪽에 뜨는 절반 폭 `.side`, 방주 자리 `.l-gutter` | 코드 실행 없음(그림이 인터랙티브) | 본문 또는 넓힌 단 | 논문 한 편 | 없음 |
| Observable https://observablehq.com/@observablehq/five-minute-introduction | 셀의 나열 | 셀 편집, Tinker 단추(포크 없이 고쳐 보기) | 셀 결과가 코드 위에 놓이는 구조(화면의 빈자리로 부분 확인, 문서 쪽은 HTTP 429 로 미확인) | 없음 | 없음 |
| Quarto https://quarto.org/docs/authoring/article-layout.html , https://r-wasm.github.io/quarto-live/exercises/exercises.html | 본문 / 본문 바깥 / 쪽 / 화면 폭 클래스, `.column-margin`, 코드 셀 옵션 `column: margin`, 각주를 방주로 보내는 `reference-location: margin` | quarto-live: 문서 속 편집 셀 + Run Code 단추, 밑줄 빈칸 | 셀 아래. 옵션으로 **결과만 방주로** | 책 프로젝트 지원 | 힌트는 하나씩, 해답은 한꺼번에. 탭(Exercise / Hints / Solution)도 가능 |
| Jupyter Book https://jupyter-book.readthedocs.io/v1/interactive/launchbuttons.html , https://mystmd.org/guide/execute-notebooks | 문서 사이트 | v1: Binder·JupyterHub·Colab 로 보내는 Launch 단추(다른 화면으로 이동). 쪽 안 실행(Thebe)은 라벨만 확인, 동작 미확인. v2: 빌드 때 실행 | 셀 아래 | 사이드바 | 없음 |
| A Tour of Go https://go.dev/tour/basics/1 | **왼쪽 본문, 오른쪽 위 편집기, 오른쪽 아래 출력**(직접 확인) | Reset / Format / Run | 오른쪽 아래 | 아래에 "1/17" 과 좌우 화살표 | 일부 단계가 연습 |
| Svelte 튜토리얼 https://svelte.dev/tutorial/svelte/welcome-to-svelte | 왼쪽 본문, 오른쪽 편집기 | 가능 | 오른쪽 | 부·장·단원 경로, 이전/다음 | solve 단추(연습 없는 단원에서는 비활성). 좁은 화면에서는 본문 보기 / 편집기 보기 토글 |
| Seeing Theory https://seeing-theory.brown.edu/basic-probability/index.html | **왼쪽 본문(스크롤), 오른쪽 고정 시각화**. 장 표지와 절 카드(직접 확인, "보관용" 띠 표시) | 단추·끌기 | 오른쪽 고정 | 장 번호 | 없음 |
| Theorem Proving in Lean 4 (Verso) https://lean-lang.org/theorem_proving_in_lean4/Dependent-Type-Theory/ | 왼쪽 목차, 본문 한 단 | 정적(식별자 호버만) | **명령 바로 아래에 세로 괘선이 붙은 들여쓴 줄**로 결과를 조판(직접 확인) | 장 번호, 이전/다음 | 없음 |
| Mathigon https://mathigon.org/course/graph-theory/introduction | 교과서형 | 본문 속 빈칸 | 본문 속 | 위 활동을 마쳐야 다음 내용이 나타남. 건너뛰기·전부 펼치기 제공. 읽는 시간 표시 | 본문에 녹아 있음 |
| Quantum Country https://quantum.country/qcvc | 에세이 한 단 | 없음 | 해당 없음 | 없음 | 절 사이의 복습 카드: 떠올리기 → 답 공개 → 기억 여부 자기 채점 |
| Alectryon https://github.com/cpitclaudel/alectryon | 문학적 증명 문서 | 정적 | 증명 상태를 입력 문장과 교대로. 기본은 접힘, 줄마다 골라 펼침 | 없음 | 없음 |
| 한국어: 위키독스 https://wikidocs.net/11 | 왼쪽 목차, 산세리프 본문, 하위 목차 상자, 댓글·피드백 단추. 문서 사이트 모양이고 책 지면 느낌은 약하다(직접 확인) | 미확인 | 미확인 | 장·절 번호 | 장 끝 되새김 문제 항목이 목차에 있음 |
| 한국어: ko.javascript.info https://ko.javascript.info/variables | 한 단 | 실행 링크와 샌드박스 열기 링크 | 대부분 alert 창 | 이전/다음 주제, 지도 | "과제"와 "해답", 과제마다 중요도 숫자 |
| 한국어: doc.rust-kr.org | mdBook 한국어판. UI 문구는 영어 그대로 | 미확인 | 미확인 | mdBook 과 같음 | 없음 |

표에서 읽히는 것:

1. 책처럼 보이면서 코드가 살아 있는 선례는 드물다. 책 조판이 가장 좋은 쪽(Crafting Interpreters, Practical Typography, Tufte CSS)은 모두 정적이고, 실행이 되는 쪽(Tour of Go, Svelte, NNG, Observable)은 책처럼 보이지 않는다. 둘을 겸한 것은 Eloquent JavaScript 와 Verso 로 만든 Lean 문서 정도다.
2. Eloquent JavaScript 의 방식이 책 조판과 가장 잘 맞는다. 편집기를 상자로 두르지 않고 가는 괘선 두 줄로만 표시하고, 줄 번호와 단추를 여백으로 내보낸다.
3. 넓은 것은 본문 단을 깨고 나간다. SICP JS 의 Playground, Tufte 의 fullwidth, Quarto 의 쪽 폭 클래스, Distill 의 쪽 폭 클래스가 모두 같은 해법이다.
4. 진행 표시는 책 쪽 선례에서는 거의 없다(목차와 이전/다음뿐). 단계형 레슨 쪽은 "1/17" 같은 쪽수형 표기(Tour of Go, NNG)나 지도(NNG)를 쓴다.
5. 한국어로 된 책 조판형 인터랙티브 문서는 찾지 못했다. 전자책 뷰어(리디 등)의 스크롤/쪽 넘김 설정은 확인하지 못했다(미확인). 한글 조판 요건은 W3C 의 klreq(https://www.w3.org/TR/klreq/ , 2026-03-21 Group Note Draft)가 있고, 줄바꿈을 글자 단위나 어절 단위 중에서 고를 수 있다고만 적는다.

## 2. "책 지면 + 살아 있는 코드"의 네 유형과 이 프로젝트에 대한 평가

| 유형 | 선례 | 장점 | 이 프로젝트에서의 문제 |
|---|---|---|---|
| (가) 본문 속 인라인 편집 블록 + 바로 아래 결과 | Eloquent JavaScript, mdBook, Lean(Verso), quarto-live | 설명과 대상이 붙어 있다. 책 지면을 가장 덜 해친다 | 68줄 기능 파일을 통째로 넣으면 본문이 끊긴다. 결과가 여덟 종류라 아래로 길게 쌓이면 고친 줄과 결과가 화면 한 장 이상 떨어진다. 165칸 표는 단에 안 들어간다 |
| (나) 왼쪽 본문 + 오른쪽 고정 작업대(펼침면) | Tour of Go, Svelte, Seeing Theory, jsCoq 판 SF, NNG | 파일 하나가 레슨 내내 살아 있고 단계마다 조금씩 고친다. 안내서의 연습 2·3·4·6 이 바로 이 모양이다(한 행 지우기, 낱말 하나 바꾸기) | 오른쪽 쪽이 680~760px 이면 원문 표(1,070px 이상)는 여전히 안 들어간다. 1,280px 미만 화면에서는 무너진다. Bret Victor 는 "왼쪽 코드, 오른쪽 결과" 구도가 그 사이의 연결을 숨긴다고 비판한다(Learnable Programming) |
| (다) 본문과 별도의 작업실을 오감 | EJS 의 코드 샌드박스 쪽, SICP 의 Playground 메뉴, Rust Playground, Jupyter Book 의 Launch 단추 | 화면 전체를 쓸 수 있어 넓은 표와 여러 결과를 한꺼번에 볼 수 있다. 자유 프로토타이핑에 맞다 | 설명과 떨어진다. 레슨의 문맥과 상태를 넘겨줘야 한다 |
| (라) 방주 자리에 결과 | Crafting Interpreters 의 위치 표기, Tufte 옆주, Quarto 의 `column: margin`, Alectryon | 해당 줄 바로 옆에 붙는다. 책의 어휘 그대로다 | 방주 폭 240~288px 에는 13px 고정폭으로 30~36칸만 들어간다. 한 줄짜리 진단과 증거 표시는 되지만 시나리오(최장 204칸)와 격자는 안 된다. 긴 주가 겹치고 좁은 화면에서 갈 곳이 없다(Gwern, https://gwern.net/sidenote) |

근거가 있는 판단:

- 글과 그림을 한 장면에 나란히 두고 장면 단위로 넘기는 배치가 세로로 길게 잇는 배치보다 이해 과제 성적이 좋았다는 실험이 있다(Zhi, Ottley, Metoyer 2019, 참가자 180명, https://diglib.eg.org/handle/10.1111/cgf13719 — 검색 결과의 초록 수준으로만 확인). 같은 실험에서 글과 그림을 서로 강조해 잇는 연결 기능은 몰입을 높였다. (나)를 고르고 결과와 표의 행을 호버로 서로 강조하게 하는 근거가 된다.
- 설명을 대상 가까이에 통합한 설계의 효과를 모은 메타분석이 있다(Schroeder, Cenkci 2018, 비교 58건·2,426명, g=0.63 — 초록 요약으로만 확인, DOI 10.1007/s10648-018-9435-9). 오류를 아래쪽 콘솔에 모으지 않고 해당 줄 옆에 두는 (라)의 근거가 된다.

결론: 한 유형으로는 안 된다. 종류별로 자리를 나누는 것이 맞다. 짧은 예(표의 한 행, 문장 하나, 8줄짜리 범위 파일)는 (가), 레슨의 주 무대는 (나), 줄에 붙는 진단과 증거 표시는 작업대 안의 (라), 자유 프로토타이핑은 같은 작업대를 화면 전체로 넓힌 (다).

## 3. 책 스타일 안에서 편집기를 어떻게 보이게 할 것인가

"원문 ↔ 조판된 모습"의 선례와 구현 방식:

| 방식 | 선례 | 구현 | 비고 |
|---|---|---|---|
| 원문 그대로, 그 자리에서 편집 | Eloquent JavaScript | 정적 `<pre>` 를 클릭하면 CodeMirror 6 로 교체 | 책 지면을 가장 덜 해친다. 단, 편집 가능하다는 표시가 커서 모양뿐이다 |
| 원문과 조판을 나란히 | Typst 웹 앱(https://typst.app/docs/web-app/export-and-preview/): 기본이 편집기와 미리보기 두 칸이고 치는 대로 갱신되며, 한쪽만 보기도 된다. Overleaf 의 코드 + PDF | 원문이 주, 조판은 파생 | 폭을 두 배로 쓴다. 165칸 표에는 불리하다 |
| 전환 | Overleaf 의 Visual Editor / Code Editor(https://docs.overleaf.com/writing-and-editing/generating-and-inserting-tables): 간단한 표는 시각 편집, 복잡한 표는 코드로 보임. Quarto 시각 편집기(https://quarto.org/docs/visual-editor/): 전환해도 편집 위치와 실행 취소 기록이 유지됨. GitHub 의 Code 단추와 CSV 표 렌더링(https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files): CSV 에 오류가 있으면 원문 위에 안내문 | 같은 문서 모델의 두 보기 | 폭을 아낀다. 두 보기의 위치 대응을 유지해야 한다 |
| 커서 근처만 원문으로 | Obsidian Live Preview(https://docs.obsidian.md/Plugins/Editor/Decorations): 문법 기호를 치환 장식으로 숨기고 커서가 겹치면 드러냄. 표는 우클릭으로 행·열 추가·삭제·정렬(https://obsidian.md/help/Editing+and+formatting/Advanced+formatting+syntax) | CodeMirror 6 의 mark / widget / replace / line 장식(https://codemirror.net/examples/decoration/). 세로 배치를 바꾸는 장식은 직접 제공해야 하고, 커서가 건너뛸 범위는 atomicRanges 로 지정 | 숨김이 풀릴 때 줄이 밀리고 커서가 튀는 문제가 보고된다(Obsidian·CodeMirror 포럼, 검색 결과로 확인) |
| 원문을 유지하되 정렬을 도와줌 | Org 모드 표 편집기(https://orgmode.org/manual/Built_002din-Table-Editor.html): TAB·RET 을 누를 때마다 표를 다시 맞춤. iA Writer(https://ia.net/writer/support/basics/markdown-guide): 세로 막대가 일직선이 되도록 칸을 공백으로 채움 | 편집 명령에 재정렬을 걸어 둠 | 고정폭 원문을 살리는 길. 폭 문제는 그대로 남는다 |
| 코드 보기 ↔ 산문 보기 왕복 | Alectryon: 문학적 Coq 와 reST 사이를 명령으로 오감. Knuth 의 문학적 프로그래밍(https://www-cs-faculty.stanford.edu/~knuth/lp.html) | 변환기 두 개 | 왕복 후 원문이 정규형으로 돌아와야 한다 |

이 프로젝트에 대한 판단:

- 안내서 1절에 따르면 사람은 기능 파일을 쓰지 않고 읽는다. 사람이 쓰는 것은 어휘·범위·가정이고 이 파일들은 짧고(33줄, 8줄) 표가 없으며 최장 86칸이다. 그러므로 **기능 파일은 조판된 읽기 화면이 기본, 원문은 전환**이 맞고, **어휘·범위 파일은 고정폭 원문을 그 자리에서 편집**(EJS 방식)하는 것이 맞다.
- 조판된 읽기 화면의 구성: lifecycle 표는 가로 괘선만 쓰는 책의 표로, 상태별로 행을 묶는다(안내서 5절의 "상태별로 묶어 읽습니다"와 일치). 문장 번호(A1, I1, L1 …)는 왼쪽 방주에 내어 건다. `requires` 줄은 오른쪽 방주의 증거 표시로 옮긴다.
- 레슨의 편집은 모두 작다(연습 2: 7행 삭제, 연습 3: at least → more than, 연습 4: on_hand 1 → 2, 연습 6: checked → proved). 이것은 조판 화면에서 낱말을 눌러 바꾸는 방식으로도 할 수 있다. 선례는 Bret Victor 의 문장 속 조절 값과 Obsidian·Overleaf 의 표 직접 편집이다. Goethe 에 적용했을 때의 효과는 **근거 없음, 아이디어**다.
- 원문 보기에서는 165칸 표를 피할 수 없다. 블록 안에서만 가로 스크롤하게 하거나, SICP JS 처럼 작업대를 화면 폭으로 넓히는 단추를 둔다. 편집할 때마다 파이프를 다시 맞춘다(Org 모드·iA Writer 방식).
- 구현 무게(출처와 함께):
  - CodeMirror 6: 최소 편집기는 정리 후 약 250kB(gzip 75kB), 기본 설정에 언어 모드를 더하면 약 400kB(gzip 135kB). 출처 https://codemirror.net/examples/bundle/
  - Eloquent JavaScript 가 실제로 내려보내는 스크립트(편집기와 샌드박스 포함)는 원본 581,837바이트, gzip 223,750바이트다(2026-11-22 curl 실측, https://eloquentjavascript.net/ejs.js).
  - 가벼운 대안 CodeJar: 약 3kB, 의존성 없음, contenteditable 기반, 강조기는 직접 붙임, MIT. 출처 https://github.com/antonmedv/codejar
  - 브라우저 기본 기능만 쓰는 길: `contenteditable="plaintext-only"` 와 CSS Custom Highlight API(DOM 을 바꾸지 않고 범위에 밑줄). 지원 현황은 부록 A.

## 4. 검사 결과를 책의 어휘로 표현하는 아이디어

| 대상 | 책의 어휘 | 선례 | 읽기 쉽다는 근거 | 판정 |
|---|---|---|---|---|
| 오류 | 본문에는 최소 범위의 밑줄, 같은 줄 방주에 한 문장. 고치는 법은 따로 | rustc 진단의 구조(주 범위와 라벨, 보조 범위, note 와 help 의 분리, 본문은 짧게. https://rustc-dev-guide.rust-lang.org/diagnostics.html). Crafting Interpreters 의 방주 위치 표기. GitHub 의 CSV 오류 안내 | 공간 근접 메타분석(g=0.63, 2번 참조). 오류 메시지는 길이·전문어·문장 구조가 가독성을 좌우한다는 연구(Denny 외 2021, 2차 출처로만 확인) | 배치는 근거 있음 |
| 오류를 교정 부호(삭제 고리, 삽입 꺾쇠 등)로 | 교정쇄 | 찾지 못함. 한국 교정 부호 표준의 존재와 내용은 미확인 | 없음. 부호를 따로 배워야 한다는 위험이 있다 | **근거 없음, 아이디어.** 단 "빈칸" 오류는 없는 행을 끼워 넣으라는 뜻이라 삽입 부호와 뜻이 정확히 겹친다. 표의 해당 자리에 점선 빈 행을 그리고 방주에 "빠진 칸: Cancelled × PaymentApproved"와 거기에 이르는 시나리오를 적는 정도로 한정할 만하다 |
| 시나리오 | 번호 붙은 예문. 첫 줄에 사건열, 다음 줄에 괘선을 붙인 들여쓴 결과. 번호는 표의 행 번호와 같게 | Lean(Verso)의 결과 조판, EJS 의 화살표 주석, SF 의 결과 주석, Goethe 검사기 출력의 ⇒. 언어학 논문의 번호 예문 관례(일반 지식, 출처 미확인) | 저장소 research.md 가 판별 예시를 가장 잘 뒷받침된 수단으로 정리(내부 문서). 번호 예문이라는 조판 형식의 가독성 실험은 찾지 못함 | 내용은 근거 있음, 조판 형식은 **근거 없음, 아이디어** |
| 시나리오를 삽화와 캡션(사건의 시간선 그림)으로 | 도판 | Brown 판의 Aquascope 도해, Seeing Theory | 없음 | **근거 없음, 아이디어** |
| 상태×사건 격자 | 가로 괘선만 쓰는 책의 표. 4상태 × 5사건 = 20칸. 칸의 결말 네 종류를 활자로 구분(다음 상태는 정체, ignored 는 기울임, impossible 은 근거 문장 번호를 위첨자로, handled by 는 화살표와 기능 이름, 빈칸은 빈 상자) | 검사기의 닫힘 검사가 이미 "20칸"으로 센다. Crafting Interpreters 의 표 CSS 는 가로 실선만 쓴다 | 저장소 research.md: SCR 도구의 조건표 검사, 결정표가 트리·규칙보다 정확도와 응답 시간에서 나았다는 연구(Huysmans 외). 줄무늬는 정확도·속도에 일관된 이득이 없었다(Enders 2008, 244명, https://alistapart.com/article/zebrastripingdoesithelp/). 세로 괘선을 쓰지 말라는 booktabs 지침(2차 확인) | 표 형식은 근거 있음. 행 목록 대신 행렬로 보여주는 것의 효과는 **근거 없음, 아이디어**(안내서 5절의 권고와는 일치) |
| 판별 질문 | 문답. 시나리오가 지문, 보기 셋(현재 진술 / 변이 / 둘 다 아님), 답하면 examples 절에 예시가 한 줄 늘어난다 | mdbook-quiz(객관식, 답 뒤의 설명), Quantum Country 의 카드, ko.javascript.info 의 과제와 해답, quarto-live 의 힌트·해답, Mathigon 의 관문 | Brown 연구(62,526명, 1,140,202회 응답): 개념을 묻는 문항이 더 나은 문항이었고, 어려운 문항을 겨냥한 12건의 수정이 그 문항 점수를 평균 20% 올렸다(https://cel.cs.brown.edu/paper/profiling-pl-learning/) | 책 속 문항이라는 형식은 근거 있음 |
| (주의) 연습 문제와 판별 질문의 구분 | 연습 문제는 정답이 있다(안내서의 연습 1 은 문서 끝에 답). 판별 질문은 정답이 없고 사람의 답이 곧 기준이 된다 | 권말 해답, details 펼치기 | 없음 | 두 가지를 같은 모양으로 조판하면 승인을 시험처럼 읽게 된다. 설계 판단이며 **근거 없음**. "둘 다 아님"을 다른 보기와 같은 무게로 두는 것도 안내서 7절에 따른 판단이다 |
| 증거 장부 | 문장 옆 방주에 증거 표시(작은 대문자 낱말이나 각주 기호), 전체는 부록의 표 | SF 의 색인. Lean blueprint 의 상태 색(검색 결과로만 확인. 초록 테두리와 초록 채움이 헷갈린다는 논의가 있었다 → 색만으로 상태를 나르지 말 것) | 장부를 색인·부록으로 두는 것 자체의 근거는 없음. 문장 옆에 두는 것은 공간 근접 원리로 뒷받침 | **근거 없음, 아이디어** |
| 신뢰 목록 | 부록이 아니라 본문 끝의 후기 또는 면주 | 없음 | 없음. 안내서 6절이 반드시 읽으라고 한 목록이므로 부록으로 밀면 안 된다는 판단 | **근거 없음, 아이디어** |

## 5. 책 스타일의 위험과 피하는 법

1. **쪽 넘김 흉내.** Craig Mod 는 인쇄물을 흉내 낸 앱이 의미와 무관한 자리에서 내용을 끊어 독자가 전체에서의 위치를 잃게 한다고 비판한다(https://alistapart.com/article/a-simpler-page/). 반대 방향의 근거도 있다. 복잡한 글은 스크롤 형식에서 이해가 떨어졌고 작업 기억 용량이 낮은 독자에게 특히 그랬다(Sanchez, Wiley 2009, DOI 10.1177/0018720809352788 — 초록과 보도로만 확인). 피하는 법: 쪽은 화면 높이가 아니라 **의미 단위(레슨 한 단계)** 로 나눈다. 넘김 애니메이션과 책등 그림자는 쓰지 않는다. 한 단계 안에서는 그냥 스크롤한다.
2. **좁은 판면에 넓은 코드.** 0번의 산술대로 원문 표는 어느 판면에도 안 들어간다. 선례의 대처는 넷이다. 코드 글자를 줄이고 줄을 접음(Crafting Interpreters), 블록 안 가로 스크롤(Tufte CSS, EJS), 단을 깨고 넓힘(SICP JS, Quarto, Distill, Tufte fullwidth), 조판된 표로 바꿈(3번). 표는 줄을 접으면 뜻이 깨지므로 뒤의 둘만 쓸 수 있다.
3. **양끝 맞춤.** Butterick 은 브라우저의 맞춤 엔진이 초보적이라 웹에서는 늘 왼쪽 맞춤을 쓴다고 하고, 양끝 맞춤에는 하이픈 넣기가 필수라고 한다(https://practicaltypography.com/justified-text.html). 한글은 어절 단위 줄바꿈과 양끝 맞춤을 함께 쓰면 어절 사이가 벌어진다(klreq 는 두 줄바꿈 방식을 모두 인정할 뿐 권고는 없다). 줄 끝을 다듬는 `text-wrap: pretty` 는 Firefox 에 없고, 구두점 내어 걸기는 Safari 뿐이다(부록 A). 피하는 법: 왼쪽 맞춤.
4. **방주.** 긴 주가 서로 겹치고 좁은 화면에서는 자리가 없다(Gwern). Tufte CSS 는 760px 이하에서 숨기고 토글로 펼치며, Crafting Interpreters 는 960px 이하에서 본문 안으로 접는다. 피하는 법: 방주에는 한 줄짜리만 두고, 좁은 화면에서는 해당 줄 바로 아래로 접는다.
5. **장식.** Tufte CSS 스스로 이렇게 적는다: "The web is not print. Webpages are not books." (Tufte CSS 문서). 장식 첫 글자(`initial-letter`)는 Chrome 계열뿐이다(부록 A). 종이 질감, 세피아, 옅은 회색 본문에 대한 실험 근거는 찾지 못했다(미확인). 피하는 법: 책의 느낌은 글꼴·행간·여백·괘선으로만 낸다.
6. **살아 있는 부분이 안 보임.** EJS 는 편집 가능하다는 표시가 커서 모양뿐이다. SICP JS 는 본문에서 어두운 바탕의 조각은 눌러 보라고 직접 설명한다. Bret Victor 는 조작할 수 있는 글자를 파란색으로 표시한다. 피하는 법: 살아 있는 요소에 한 가지 활자 신호(괘선 색 하나, 방주의 ▸ 하나)를 정해 일관되게 쓴다.
7. **모래밭에 던져 놓기와 관문.** Bret Victor 는 독자를 모래밭에 내려놓고 알아서 하라는 위젯을 비판한다. Mathigon 은 위 활동을 마쳐야 다음이 열리지만 건너뛰기와 전부 펼치기를 함께 둔다. 피하는 법: 단계마다 할 일을 한 문장으로 적고, 잠금은 두지 않거나 건너뛸 수 있게 한다.
8. **"왼쪽 코드, 오른쪽 결과"의 단절.** Bret Victor 의 비판(2번). 피하는 법: 결과의 행 번호·문장 번호를 누르거나 올려놓으면 원문의 해당 행이 강조되게 한다.
9. **무게.** 편집기 라이브러리는 gzip 75~224kB 다(3번). 조판 화면이 기본이면 편집기는 원문 보기를 처음 열 때 불러와도 된다.
10. **다단 본문.** 세로 스크롤 화면에서 CSS 다단을 본문에 쓰면 단마다 위아래로 오가야 한다(일반적 지적, 출처 미확인).

## 6. 함의: 이 프로젝트에 맞는 지면 구성안

공통 전제: 기능 파일은 조판 화면이 기본이고 원문은 전환한다. 어휘·범위 파일은 고정폭 원문을 그 자리에서 고친다. 결과는 종류별로 자리가 다르다(오류와 증거는 줄 옆 방주, 시나리오는 번호 예문, 격자는 책의 표, 질문은 문답, 장부는 부록). 진행 표시는 면주와 쪽수형 표기("3 / 12")로 한다.

**안 1. 펼침면 (레슨용, 화면 폭 1,280px 이상)**

```
면주: Goethe 읽는 법 · 5장 생애 주기 표                         3 / 12
+---------------------------+------------------------------------------+
| 왼쪽 쪽: 본문              | 오른쪽 쪽: 작업대 (화면에 고정)           |
| 34~36em (560~600px)       | 나머지 폭, 최소 680px                     |
|                           |  [조판 | 원문]   기능 · 어휘 · 범위       |
| 장 제목                   |  문장 번호 | 조판된 진술 | 방주 14~16em  |
| 본문과 짧은 인라인 예문   |  (왼쪽 내어 걸기)        (오류, 증거)    |
| 연습 문제 (해답 펼치기)   |  ------------------------------------    |
|                           |  검사 결과: 예문 / 격자 / 문답 / 부록    |
| 이전                 다음 |  [지면 넓히기]                            |
+---------------------------+------------------------------------------+
```

선례는 Tour of Go, Svelte, Seeing Theory, jsCoq 판 SF 다. 근거는 2번의 배치 실험이다. 약점은 원문 보기의 165칸 표인데, 블록 안 가로 스크롤과 "지면 넓히기"(SICP JS 식으로 화면 전체로 확대)로 받는다. 본문 쪽 단계가 바뀌어도 작업대의 파일은 유지된다.

**안 2. 한 단 + 방주 + 별지 (읽기 위주, 화면 폭 960px 이상. 안 1 의 좁은 화면 대체안)**

```
+--------------------------------------+------------------+
| 본문 34~36em (약 576~640px)          | 방주 240~288px   |
| 인라인 예: 표의 한 행, 문장 하나,    | 문장 번호, 증거, |
| 범위 파일 8줄 (그 자리에서 편집)     | 한 줄 진단       |
+--------------------------------------+------------------+
| 별지: 본문 단을 깨고 화면 폭까지 (최대 1,400px)          |
| 조판된 기능 전체 (약 760px) | 검사 결과                   |
+---------------------------------------------------------+
```

치수는 Crafting Interpreters 의 576 + 48 + 288 = 912px 를 그대로 빌릴 수 있다. 960px 미만에서는 방주를 해당 줄 아래로 접는다. 선례는 Crafting Interpreters, Tufte CSS, Quarto, SICP JS 다. 약점은 별지가 길어지면 본문과 멀어지는 것이다.

**안 3. 책과 작업실의 분리 (프로토타이핑용)**

- 책: 모든 예가 정적이고 결과는 미리 계산해 조판한다(Lean Verso 식). 예마다 "작업실에서 열기" 링크를 둔다.
- 작업실: 화면 전체를 쓰는 교정쇄 모양의 한 장. 가운데에 조판된 기능(또는 원문), 양쪽 방주에 문장 번호와 진단, 아래에 부록(증거 장부, 신뢰 목록), 문답은 본문과 부록 사이.
- 선례는 EJS 의 코드 샌드박스, SICP 의 Playground, Rust Playground 다. 약점은 설명과 떨어지는 것이라 익히는 용도로는 가장 약하다.

**조합 제안.** 익히기는 안 1(좁으면 안 2), 프로토타이핑은 안 1 의 작업대를 화면 전체로 넓힌 것을 안 3 의 작업실로 쓴다. 세 안이 같은 부품(조판된 진술, 번호 예문, 격자 표, 문답, 방주 진단)을 공유하므로 부품을 먼저 만들면 배치는 나중에 바꿀 수 있다. 먼저 정해야 할 것은 배치가 아니라 "기능 파일의 조판 화면을 기본으로 삼는가"이다. 165칸이라는 실측이 이 결정을 사실상 강제한다.

## 부록 A. 언급한 CSS·HTML 기능의 브라우저 지원 현황

출처는 모두 web-features 데이터셋 3.47.0(https://unpkg.com/web-features@3.47.0/data.json , 2026-11-22 내려받음. 데이터셋이 아는 최신 판은 Chrome 158, Firefox 160, Safari 27.2)이다.

| 기능 | 용도 | Baseline | 최초 지원 판 |
|---|---|---|---|
| Subgrid | 조판된 표와 방주의 열 맞춤 | 널리 지원(2026-03-15부터) | Chrome 117, Firefox 71, Safari 16 |
| 컨테이너 쿼리(크기) | 작업대 폭에 따른 부품 배치 | 널리 지원(2025-08-14부터) | Chrome 105, Firefox 110, Safari 16 |
| `position: sticky` | 고정 작업대 | 널리 지원 | Chrome 56, Firefox 59, Safari 13 |
| `:has()` | 상태에 따른 지면 전환 | 널리 지원(2026-06-19부터) | Chrome 105, Firefox 121, Safari 15.4 |
| `ch`, `lh` 단위 | 고정폭 칸 수·행 단위 치수 | 널리 지원 | lh 는 Chrome 109, Firefox 120, Safari 16.4 |
| `text-wrap: balance` | 제목 줄바꿈 | 널리 지원(2026-11-13부터) | Chrome 114, Firefox 121, Safari 17.5 |
| `text-wrap: pretty` | 본문 줄 끝 다듬기 | 아님 | Chrome 117, Safari 26. Firefox 없음 |
| CSS Custom Highlight API | DOM 을 바꾸지 않는 오류 밑줄 | 새로 지원(2026-03-24) | Chrome 105, Safari 17.2, Firefox 149(`::highlight` 선택자 기준) |
| 맞춤법·문법 밑줄 장식(text-decoration) | 물결 밑줄 | 새로 지원(2025-12-12) | Chrome 121, Firefox 137, Safari 26.2 |
| `contenteditable="plaintext-only"` | 가벼운 원문 편집 | 새로 지원(2025-03-04) | Firefox 136(Chrome 51, Safari 5.1) |
| `field-sizing` | 내용에 맞춰 자라는 입력 칸 | 새로 지원(2026-06-16) | Chrome 123, Firefox 152, Safari 26.2 |
| 앵커 포지셔닝 | 방주를 해당 줄에 붙이기 | 기능 전체는 아님으로 분류. 핵심 키(anchor-name, anchor(), position-area, @position-try)는 세 엔진에 있음 | Chrome 125~129, Firefox 147, Safari 26. 대체 배치가 필요하다 |
| View Transitions(같은 문서) | 조판 ↔ 원문 전환 | 새로 지원(2025-10-14) | Chrome 111, Firefox 144, Safari 18 |
| Popover | 좁은 화면의 방주 대체 | 새로 지원(2025-01-27) | Chrome 116, Firefox 125, Safari 17 |
| `<details name>` | 해답 펼치기를 하나씩만 | 새로 지원(2024-09-03) | Chrome 120, Firefox 130, Safari 17.2 |
| 스크롤 구동 애니메이션 | 진행 표시 | 새로 지원(2026-10-27) | Firefox 159 가 마지막. 아직 이르다 |
| `hanging-punctuation` | 구두점 내어 걸기 | 아님 | Safari 26.5 뿐 |
| `initial-letter` | 장식 첫 글자 | 아님 | Chrome 110 계열뿐 |
| `text-autospace` | 한자·가나와 라틴 문자 사이 간격 | 아님 | 속성은 Chrome 140, Firefox 145, Safari 18.4 가 인식하나 간격을 넣는 값은 Chrome 에 없음. 한글에 적용되는지는 미확인 |
| 다단 레이아웃 | (본문에는 쓰지 말 것) | 널리 지원 | — |

## 부록 B. 실측한 파일 크기와 라이선스

| 대상 | 크기 | 출처 |
|---|---|---|
| EJS 스크립트(편집기 포함) | 581,837바이트, gzip 223,750바이트 | https://eloquentjavascript.net/ejs.js (curl 실측) |
| Crimson 정체 woff(Crafting Interpreters 가 쓰는 파일) | 32,748바이트 | https://craftinginterpreters.com/font/crimson-roman.woff (응답 헤더) |
| PT Mono woff(EJS 가 쓰는 파일) | 36,568바이트 | https://eloquentjavascript.net/font/pt_mono.woff (응답 헤더) |
| ET Book 정체 woff | 44,016바이트 | https://edwardtufte.github.io/tufte-css/et-book/et-book-roman-line-figures/et-book-roman-line-figures.woff (응답 헤더) |

- Tufte CSS 저장소는 MIT(https://github.com/edwardtufte/tufte-css README). ET Book 글꼴 자체의 라이선스는 미확인.
- Eloquent JavaScript 본문은 CC BY-NC, 책 속 코드는 MIT(https://eloquentjavascript.net/ 표지).
- CodeJar 는 MIT(https://github.com/antonmedv/codejar).
- Crimson, PT Mono, Cinzel, Source Code Pro 의 라이선스는 이 조사에서 확인하지 않았다(미확인). 위 글꼴들은 선례가 쓰는 것을 적은 것이며 한글 글꼴 추천이 아니다.

## 부록 C. 확인하지 못한 것

- The Evolution of Trust 의 내부 화면 구성과 진행 표시(표지만 확인).
- Observable 의 결과 위치에 대한 공식 문서(HTTP 429).
- SICP JS 의 연습 문제와 해답 처리 방식.
- Jupyter Book 의 쪽 안 실행(Thebe)의 동작.
- 리디 등 한국 전자책 뷰어의 스크롤/쪽 넘김 설정. 한국 교정 부호 표준.
- Elm 의 오류 메시지 설계 글(가져오기 실패).
- 2번·4번·5번의 학술 연구는 모두 초록·요약·2차 출처 수준으로만 확인했다. 효과 크기를 설계 근거로 인용하기 전에 원문 확인이 필요하다.
- 조판된 lifecycle 표의 폭(720~800px)은 열별 글자 수에서 추정한 값이다.

내려받은 데이터(임시): /private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/dl/webfeatures.json