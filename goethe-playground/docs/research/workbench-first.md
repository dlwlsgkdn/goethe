# goethe-playground 구현 설계안: 작업대 우선

근거 표기: 보고서는 `파일이름 절`, 코드는 `파일:줄`, 과제문에 실린 Pyodide 실측은 "과제문 실측", 근거가 없는 것은 "가정". 내가 직접 돌려 본 것은 api-surface.md 의 리팩터링 시제품 사본에서 한 것이고 스크립트는 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/design-b/l4/run.py` 와 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/design-b/q/run.py` 다("사본 실행"으로 표기). 저장소는 건드리지 않았다.

## 1. 요약

만드는 것은 서버 없는 정적 사이트 하나다. 화면의 단위는 펼침면이다. 왼쪽 쪽에는 레슨 본문이 흐르고, 오른쪽 쪽에는 화면에 고정된 작업대가 있다. 작업대는 기능·어휘·범위 세 파일을 들고 있고, 기능 파일은 책의 표와 번호 붙은 문장으로 조판해 보여 주며(원문은 전환), 검사 결과는 텍스트가 아니라 책의 부품(점선 빈 행, 번호 예문, 각주, 문답, 대조표, 부록)으로 다시 짜서 그 결과가 가리키는 행 옆에 놓는다. 검사기는 Pyodide 워커 안에서 돌고, `goethe.py` 를 "출력하는 프로그램"에서 "구조화된 결과를 돌려주는 엔진"으로 고쳐 쓴다(api-surface.md 3절의 시제품). 레슨은 데이터이고 채점은 그 구조화된 결과에 대한 조건이다. 프로토타이핑은 같은 작업대를 창 전체로 넓힌 "작업실"이다. 만들지 않는 것: 서버·계정·DB, 페이지 안의 AI 호출, 아무 도메인이나 된다는 약속, 파일 트리·터미널·콘솔 패널 같은 IDE 모양, 쪽 넘김 효과와 종이 질감, 검사기 출력 텍스트를 정규식으로 긁는 채점, goethe.py 의 사본이나 포크.

## 2. 사용자와 장면

사용자는 둘이다. (가) Goethe 진술을 검토·승인하게 될 사람. 문서의 입장대로 기능을 쓰는 사람이 아니라 읽고 판정하는 사람이다(guide-human.md:9, curriculum.md 4.1). (나) 저장소 소유자 자신. 새 진술을 빨리 세워 보고 남에게 보여 주려는 사람이다. 작업대의 기본이 "조판된 읽기 화면"인 것은 (가)에 맞춘 것이고, 조각 편집과 작업실은 (나)와 안내서의 "사본을 고쳐 보는" 연습(guide-human.md:228-250)에 맞춘 것이다.

**장면 1 (0:00~1:30) 책이 먼저 뜨고, 이름을 눌러 정의를 찾는다.** 제1과를 열면 왼쪽에 본문, 오른쪽에 조판된 `PlaceOrder` 가 바로 보인다. Pyodide(약 6.1MB, 첫 초기화 2.1초: 과제문 실측)를 기다리지 않는다. 조판은 JS 스캐너가 원문에서 만들고, 시작 상태의 검사 결과는 빌드 때 구워 둔 JSON 이다(4절). 본문이 묻는다: "1행의 when 칸에 나오는 `all_lines_fit` 은 어느 파일에 정의되어 있습니까?" 학습자가 표 1행(`place_order.goethe:20`, `| 1 | Draft | Submit | all_lines_fit(order) | AwaitingPayment | StockReserved per line, PaymentRequested |`)의 `all_lines_fit` 을 누르면 작업대가 어휘 파일로 넘어가 `commerce.goethe:23-25` (`define all_lines_fit(order) : yes or no` 이하 세 줄)를 밝힌다. "모르는 이름이 나오면 어휘 파일에서 찾습니다"(guide-human.md:27)를 화면 동작으로 옮긴 것이다.

**장면 2 (1:30~3:30) 빠진 절이 점선으로 보이고, 채우면 판정이 바뀐다.** 제1과의 시작 파일은 `place_order.goethe:54-55` 의 `policy` / `none` 두 줄을 지운 변형이다(curriculum.md 3절 레슨 1). 조판된 진술의 `within` 과 `delegated` 사이에 점선 절 머리 "policy"가 주홍 별색으로 놓이고, 쪽 아래 각주 단에 검사기의 문장이 그대로 실린다: `절 'policy' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.` (goethe.py:812). 각주 번호 ①에 올려놓으면 점선 절 머리가 밝아지고, 반대도 같다. 점선 절 머리를 누르면 그 자리에 두 줄짜리 고정폭 조각 편집기가 열린다. `policy` / `  none` 을 확정하면 입력이 멈춘 뒤 400ms 에 검사가 돌고(데워진 check 120ms: 과제문 실측) 각주 단의 판정 줄이 검사기의 결과 줄 그대로 `결과: 통과. 'checked up to small' 증거를 장부에 기록했습니다.` (demo_output.txt:40)로 바뀐다. 면주에는 `기능 PlaceOrder  (어휘 Commerce, 범위 small: 주문 3개, 재고 2종)` (demo_output.txt:6)의 내용이 실린다.

**장면 3 (소유자의 첫 5분) 작업실에서 문답에 답하면 예시 한 줄이 늘어난다.** 작업실에서 "주문 접수" 틀(= `place_order.goethe`, `commerce.goethe`, `small.world`)을 열고 "문답" 장을 편다. questions(데워진 뒤 410ms: 과제문 실측)가 돌아 문항 둘이 조판된다. 첫 문항의 지문은 `Submit(o1) → Submit(o3)`, 곁들인 사실은 `o3 의 주문 내용: A x 2`, 보기는 `현재 진술: o3: Draft → Draft, emits OrderRejected(o3)  (lifecycle #2)` / `변이: o3: Draft → Draft, emits nothing  (lifecycle #2)` / 둘 다 아님이다(demo_output.txt:128-132). 문항에 올려놓으면 표의 2행이 밝아진다(`site.row`, api-surface.md 3.1). [현재 진술]을 누르면 작업대가 `examples` 절 끝에 `E3  trace: Submit(o1), Submit(o3)` / `expect: count of OrderRejected(o3) equals 1` 을 제안하고, 확정하면 check 가 E3 를 통과시키고 questions 가 `이미 답한 변이 2개`, `사람이 답해야 하는 질문 1개` 로 바뀐다(사본 실행으로 확인. curriculum.md 3절 레슨 12 의 판정과 같다). [둘 다 아님]은 기록할 형식이 없으므로(guide-human.md:135, 145) 파일에 쓰지 않고 작업대의 보류 표시로만 남기며 "승인을 멈추십시오"를 띄운다.

## 3. 화면 구성

### 3.1 와이어프레임 (폭 1,280px 이상)

```
┌──── 왼쪽 쪽(본문) 562px, 문서와 함께 흐름 ────┬──── 오른쪽 쪽(작업대) 나머지 폭 ≥ 718px, 화면에 고정 ────┐
│ Goethe 읽는 법   제4과 닫힘          2 / 2   │ PlaceOrder   기능 · 어휘 · 범위    조판 | 원문    문답 대조 부록  ⤢ │ ← 면주(sticky)
├───────────────────────────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 제4과                                         │ assumes                                                      │
│ 닫힘: 빈칸 채우기                             │ A1  PaymentApproved, PaymentDeclined: only after …           │
│                                               │     if broken: drop, emit Alert            ○ monitored       │ ← 증거 표시
│ 본문 30em, 17px/1.8, 왼쪽 맞춤, 들여쓰기 1em  │ lifecycle Order.state        resting: Draft, Paid, Cancelled │
│ … [Cancelled 묶음] 같은 참조에 올려놓으면     │ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│ 작업대의 그 자리가 밝아진다 …                 │  #  on                 when     next        emits            │
│                                               │ ──────────────────────────────────────────────────────────── │
│ ▸ 할 일: 점선으로 표시된 칸에 행을 써넣으     │ in Cancelled                                                 │
│   십시오.                                     │ ┄┄  PaymentApproved   ┄┄┄ 빠진 칸 ①③ ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄ │ ← 점선 행(별색)
│                                               │ 12  Submit, Cancel, PaymentDeclined, PaymentTimeout  ignored │
│                                               │ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│ ← 제3과                              제5과 →  ├──────────────────────────────────────────────────────────────┤
│                                               │ 결과: 실패. 위 오류를 해결해야 합니다.   상태 648개  [출력] │ ← 각주 단
│                                               │ ① 빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 …  │   (쪽 아래 고정,
│                                               │ ③ 빈칸에 도달 — (3) Submit(o1) → Cancel(o1) → PaymentAppr… │    최대 34vh)
└───────────────────────────────────────────────┴──────────────────────────────────────────────────────────────┘
```

- 지면 유형은 book-like-interactive-precedents.md 2절의 (나) 펼침면이다. 이 유형의 약점으로 지적된 "설명과 결과의 단절"(같은 보고서 5절 8)은 결과마다 가리키는 행을 갖게 해서 푼다(3.4).
- 왼쪽 쪽: 판면 30em × 17px = 510px, 좌우 여백 합 52px. 30자는 korean-web-typesetting.md 3절의 권장 30~36자 아래 끝이다. 작업대에 폭을 주려고 일부러 좁혔다.
- 오른쪽 쪽: `position: sticky; top: 0; height: 100dvh`. 안에서 면주 / 몸(스크롤) / 각주 단 세 층. 몸에는 진술 하나가 통째로 들어가고 그 안에서만 스크롤한다.
- ⤢(지면 넓히기)를 누르면 왼쪽 쪽이 접히고 작업대가 창 전체를 쓴다(SICP JS 식: book-like-interactive-precedents.md 1절). 이 상태가 곧 작업실이다(7절).
- 표지와 차례는 한 단 지면이다(점선 리더는 flex + 점선 테두리: korean-web-typesetting.md 4절). 맨 끝에 판권면이 있다.

### 3.2 조판 규칙

| 항목 | 값 | 근거 |
|---|---|---|
| 본문 한글 | Noto Serif KR 가변, 분할 조각 자체 호스팅 | korean-web-typesetting.md 1절·8절 1안. OFL, RFN 없음 |
| 라틴 | Source Serif 4 정체 + 이탤릭, `size-adjust` 약 108%. 조판된 진술에서 키워드(`for every`, `at most`, `only after` …)는 이탤릭, 이름은 정체 | 같은 보고서 1절 방식 B. 키워드 이탤릭은 내 판단(가정) |
| 고정폭 | D2Coding 통짜 서브셋 한 파일(약 349KB), 14px(반각 7px). 원문 보기, 조각 편집기, "출력 그대로"에만 | 같은 보고서 2절, 6절(분할 글꼴은 편집 중 열 정렬을 흔든다). RFN 조항은 채택 전 원문 확인 필요(같은 보고서 0절) |
| 본문 판면·행간 | 왼쪽 쪽 30em, 17px/1.8. 작업대 조판 15px/1.6, 각주 단 14px/1.5 | 같은 보고서 8절. 작업대 수치는 가정 |
| 문단 | 들여쓰기 1em, 문단 사이 0, 제목 뒤 첫 문단은 들이지 않음 | klreq 7.2.3.1 (같은 보고서 3절) |
| 맞춤 | 왼쪽 맞춤 + `word-break: keep-all`. 양끝맞춤을 쓰지 않는다 | 레슨 본문은 `AwaitingPayment`, `PaymentApproved` 같은 긴 라틴 식별자가 문장마다 나오고 판면이 30자라 양끝맞춤이면 어절 사이가 벌어진다(같은 보고서 3절, precedents 5절 3) |
| 색 | 먹 `#1f1b16` / 미색 `#faf7f0`(16.0:1), 보조 `#5b544a`, 괘선 `#8a8378`, 별색 주홍 `#a32e1b`(6.62:1). 어두운 지면 `#e6e0d4` / `#1b1a17`, 굵기 350 | 같은 보고서 5절 |
| 별색의 뜻 | "검사기가 지적한 자리" 하나뿐. 통과는 먹. 색에만 기대지 않고 `오류`·`충돌`·`약화` 낱말을 함께 적는다 | 같은 보고서 5절(2도 인쇄 관례) |
| 살아 있는 자리 | 여백의 ▸ 와 점선 밑줄(먹). 별색과 섞지 않는다 | precedents 5절 6 |
| 괘선 표 | 위·아래 1.5px, 머리행 아래 0.5px, 세로선·줄무늬 없음, 캡션은 표 위. 실제 `<table>`, `<caption>`, `<th scope>` | korean-web-typesetting.md 4절·7절, precedents 4절 |
| 면주 | 두 쪽 각각 sticky. 왼쪽 "책 이름 · 과 제목 · 단계 2 / 2", 오른쪽 "기능 이름 · 파일 · 보기 · 장" | 같은 보고서 4절 |
| 방주 | 작업대 안쪽 폭 920px 이상에서만 오른쪽 여백 14em. 그 아래에서는 해당 줄 바로 밑으로 접는다 | precedents 5절 4 |
| 하지 않는 것 | 쪽 넘김 효과, 종이 질감, 드롭 캡, 다단 본문 | precedents 5절 1·5·10 |

조판의 원칙 세 가지를 못 박는다. (1) **낱말을 바꾸지 않는다.** `at most` 를 ≤ 로 바꾸는 일은 없다("한계는 단어로": design.md:96). 바꾸는 것은 글꼴, 줄바꿈, 배치뿐이다. (2) **행의 순서를 바꾸지 않는다.** 표의 `in` 칸은 열에서 빼서 묶음 제목("in Cancelled")으로 올리되, 원문에서 `in` 이 바뀌는 자리마다 제목을 넣을 뿐 행을 다시 정렬하지 않는다(행 하나가 여러 상태를 가질 수 있다: goethe.py:505). (3) **조판은 원문의 함수다.** 조판 화면에는 원문에 없는 상태가 없다.

### 3.3 165칸 표를 놓는 법

- 조판 화면: 원문 한 줄 165칸(book-like-interactive-precedents.md 0절)은 `in` 을 묶음 제목으로 올리고 `on`·`emits` 를 쉼표에서 줄바꿈하면 # / on / when / next / emits 다섯 열이 된다. 열별 최대 길이(#=2, on 의 한 사건 15자, when 24자, next 15자, emits 의 한 항목 22자)로 셈하면 15px 명조에서 약 660px 다. 이것은 평균 글자 폭 0.5em 을 가정한 **추정**이고(같은 보고서의 추정은 720~800px), 내장 브라우저로 재려 했으나 스크래치 파일이 정적 스냅숏으로만 열려 재지 못했다(미확인). 1,280px 에서 작업대 안쪽 폭은 약 678px 라 빠듯하다. 틀렸을 때의 대안: 안쪽 폭 760px 미만에서는 next 와 emits 를 한 열("→ Cancelled · StockReleased per line")로 합친 네 열 표로 바꾼다. 표는 방주 열까지 차지하는 전폭 블록이고, 행에 붙는 주는 행 아래 사이주로 접는다.
- 원문 화면: CodeMirror 안에서만 가로 스크롤한다. ⤢ 로 창 전체를 쓰면 1,280px 창에서도 165칸 × 7px = 1,155px 가 들어간다(korean-web-typesetting.md 8절의 계산). 칸을 고칠 때마다 파이프를 다시 맞춘다(3.5).
- 격자 도판: lifecycle 표 위에 "도판 1. 상태 4 × 사건 5 = 20칸"을 접어 둔다. 칸마다 행 번호와 결말을 활자로 구분한다(전이는 다음 상태 정체, ignored 이탤릭, impossible 은 근거 번호 위첨자, handled by 는 → 기능 이름, 빈칸은 빈 상자: precedents 4절). 재료는 JS 스캐너의 행 목록이라 엔진이 필요 없다. 칸을 누르면 그 행으로 간다. "상태별로 묶어 읽습니다"(guide-human.md:91)를 행 순서를 건드리지 않고 받는 장치다.

### 3.4 여덟 종류의 검사 결과를 놓는 자리

여덟으로 세는 방식은 이 안의 분류다. 모든 결과는 `ref`(행·문장·칸·절: api-surface.md 3.1)를 갖고, 아래의 "붙는 자리"는 그 ref 로 정해진다.

| # | 결과 (JSON 의 자리) | 책의 부품 | 붙는 자리 |
|---|---|---|---|
| 1 | 해석 오류 `error` (첫 오류 하나만: api-surface.md 5절) | 교정 표시: 그 블록만 고정폭 원문으로 보이고 왼쪽에 별색 세로 괘선 | 그 줄. 각주 단 맨 위에 검사기 문장 그대로 |
| 2 | 닫힘 문제 `closure.problems` | 빈칸은 점선 빈 행, 절 누락은 점선 절 머리, 겹침은 두 행을 묶는 괄호 괘선, observes 불일치는 낱말 밑줄 | 표·절의 그 자리 + 각주 번호 |
| 3 | 탐색 반례 `exploration.problems[].trace` | 번호 예문: 첫 줄 사건열, 둘째 줄은 세로 괘선을 붙인 결과(Lean Verso 식: precedents 1절) | 각주 단. 깨진 문장·행의 여백에 "▸ (3)" |
| 4 | 행별 시나리오 `rows`, 예시 `examples` | 행 아래 펼치는 예문("이 행이 쓰이는 가장 짧은 경우"). examples 절은 E 번호 예문에 `통과`/`충돌` | 그 행, 그 예시 |
| 5 | 구현 불일치 `test.mismatch` | 두 줄 대조: "진술이 요구하는 것 / 구현이 한 것" | "대조" 장 + `expected.row` 행의 여백 |
| 6 | 판별 질문 `questions.open/excluded/answered` | 문답: 지문(시나리오), 보기 셋, 아래에 작은 글씨로 "묻지 않은 변이" | "문답" 장. 문항마다 `site` 의 행·정의와 연결 |
| 7 | 의미 diff `diff` | 대조표(이전/이후 두 단), 보증의 변화 목록(`약화` 는 별색), 충돌 | "대조" 장 |
| 8 | 로그 발견 `monitor.findings`, 감사 `audit.rows/trust` | 부록 가(증거 장부 표), 부록 나(로그 발견). 문장마다 여백에 요구 증거 낱말과 충족 표시(●/○) | "부록" 장 + 각 문장의 여백 |

- 신뢰 목록은 부록으로 밀지 않는다(guide-human.md:115 가 반드시 읽으라고 한 목록: precedents 4절). 진술 끝의 "후기"로 항상 조판하고 각주 단 머리에 한 줄 요약("믿고 있는 것: 가정 2 · 위임 2 · 관할 밖 1 · 넘긴 칸 1 · 바깥 문장 1")을 둔다. 재료는 스캐너가 읽는 `assumes`, `delegated`, `outside`, `handled by`, `given` 이라 엔진 없이 나온다.
- 문답은 연습 문항과 다르게 짠다. 연습 문항(정답 있음)은 왼쪽 쪽에, 판별 질문(정답 없음, 답이 기준이 됨)은 작업대의 "문답" 장에만 둔다(precedents 4절의 주의).
- 모든 결과 부품에는 **[출력]** 전환이 있다. 누르면 검사기가 CLI 에서 찍는 글자 그대로를 고정폭으로 보여 준다(4절의 `text`). 진술이 조판↔원문 두 얼굴을 갖듯 결과도 조판↔출력 두 얼굴을 갖는다. 결정 #16(decisions.md:54)의 "도구 출력은 글자까지 같게"는 이 보기와 CI 대조로 지킨다.
- 작업대가 스스로 덧붙이는 말(상한 안내, 사전 검사)은 "작업대 주"라는 딱지를 붙여 검사기의 말과 섞이지 않게 한다.

### 3.5 조판된 읽기 화면과 원문 편집의 관계

- **원본은 원문 글자열 하나다.** 파일마다 CodeMirror 6 의 `EditorState` 하나가 문서 모델이고, 조판 화면과 원문 화면은 같은 상태의 두 보기다. 실행 취소 기록도 하나다. (보기 없이 상태만 두고 명령을 적용하는 방식은 CodeMirror 의 구조에 기댄 것으로 보고서에 없는 내용이다: 가정. 틀리면 숨긴 편집기 보기를 하나 유지한다.)
- **조판은 JS 의 판짜기 스캐너가 만든다.** 스캐너는 식의 문법을 모르고 줄의 꼴만 본다: 절 머리(goethe.py:447-459 와 같은 규칙), 문장 번호와 딸린 절(goethe.py:407, 416), 표의 칸(goethe.py:502). 어떤 입력에도 실패하지 않고, 모르는 줄은 "원문 그대로" 블록이 된다. 엔진에 조판용 구조를 요구하지 않는 이유는 둘이다. 해석 오류에서 엔진은 첫 오류로 멈춰 아무 구조도 주지 않고(api-surface.md 5절), 스캐너가 있으면 Pyodide 6.1MB 가 오기 전에 책이 뜬다. 파서가 둘이 되는 위험은 CI 가 막는다: 스캐너의 절·행·문장 줄 번호가 엔진의 `source` 표(api-surface.md 4절의 `source_map`)와 모든 예시·레슨 파일에서 같아야 한다.
- **편집의 단위는 조각이다.** 조판 화면에서 블록(문장 하나와 딸린 절, observes 의 한 줄, lifecycle 머리)을 활성화하면 그 블록의 원문 줄만 가는 괘선 두 줄 사이의 고정폭 편집기로 바뀐다(Eloquent JavaScript 식: precedents 1절). 왼쪽 여백의 줄 번호는 파일의 실제 줄 번호다. Enter 로 확정, Esc 로 취소. 커서가 가까이 가면 저절로 원문이 드러나는 방식(Obsidian)은 줄이 밀리고 커서가 튄다는 보고가 있어 쓰지 않는다(precedents 3절).
- **표는 칸 단위로 고친다.** 칸을 누르면 그 칸만 한 줄 편집기가 되고 Tab 으로 옆 칸에 간다. 자동 완성은 닫힌 집합에서 낸다(어휘의 상태, observes 의 사건, 어휘의 정의, 고정 낱말: domain-envelope.md 5절). 행 넣기와 지우기는 행 왼쪽 ▸ 에서 하고, 넣을 때 결말(전이 6칸 / ignored / impossible since / handled by 4칸)을 고른다. 점선 빈 행을 누르면 `in` 과 `on` 이 채워진 새 행이 열린다.
- **확정은 원문의 치환이다.** 조각·칸 편집은 그 블록의 줄 범위를 바꾸는 트랜잭션 하나가 된다. 표를 고치면 그 표의 파이프만 다시 맞춘다. 칸 안의 공백은 뜻이 없고(goethe.py:502) 진술 해시도 공백을 정규화하므로(goethe.py:603-610) 재정렬은 증거를 무효로 만들지 않는다. 언어의 표준형 포매터는 아직 없으므로(README.md:208) 작업대의 재정렬은 `place_order.goethe` 의 모양(열 폭 맞춤, 4칸 행의 끝 칸은 채우지 않음: place_order.goethe:23)만 흉내 내고, CI 에서 "재정렬(place_order.goethe) = 원본"을 바이트로 확인한다.
- **어휘와 범위는 처음부터 원문이다.** 33줄·8줄이고 표가 없으며 최장 86칸이다(precedents 0절). 사람이 직접 쓰는 파일이기도 하다(guide-human.md:193-212).
- **전환은 자리를 지킨다.** 조판 | 원문을 바꿀 때 화면 맨 위에 걸린 블록의 ref 를 줄 번호로(또는 반대로) 옮겨 같은 자리에 둔다(Quarto 시각 편집기: precedents 3절).

### 3.6 결과와 원문의 행 사이의 연결

- 연결표 하나가 `ref → 조판 화면의 요소 → 원문의 줄 범위`를 잇는다. ref 의 종류는 엔진이 주는 여덟 가지(`row`, `statement`, `cell`, `observes`, `missing-section`, `lifecycle`, `define`, `world`: api-surface.md 3.1)다. 엔진이 줄을 주지 못하는 것(빈칸은 lifecycle 머리 줄 18, 절 누락은 `null`: api-surface.md 4절, 사본 실행)은 스캐너가 ident 로 자리를 정한다. 빈칸은 그 상태를 가진 마지막 행 뒤, 절 누락은 정해진 절 순서의 제자리.
- 각주 단이 두 보기에 걸쳐 변하지 않는 축이다. 결과마다 번호(①②…)가 붙고, 같은 번호가 조판 화면에서는 행·문장 옆에, 원문 화면에서는 줄 번호 여백에 찍힌다. 올려놓거나 초점을 주면 양쪽이 함께 밝아지고, 누르면 반대쪽이 그 자리로 스크롤된다. 원문 화면에서는 CodeMirror 의 `setDiagnostics` 로 줄 전체에 밑줄을 긋는다(tech-research.md 2a. 열 위치는 엔진에 없다: api-surface.md 4절).
- 시나리오의 걸음과 행을 잇는 것은 지금 마지막 걸음만 된다(`outcome.row`). 걸음마다 행 번호를 붙이려면 엔진에 추가가 필요하다(5절 L1, design.md:154 의 "근거 표시").
- 왼쪽 쪽의 본문도 같은 연결표를 쓴다. 본문의 "[11행](ref:row:11)"에 올려놓으면 작업대의 11행이 밝아진다. 글과 대상을 서로 강조해 잇는 근거는 precedents 2절의 실험이다(초록 수준 확인).
- 낡은 결과는 낡았다고 보인다. 결과는 계산에 쓴 파일들의 해시를 달고 있고, 편집 뒤 새 결과가 오기 전까지 표시를 흐리게 하고 각주 단 머리에 "검사 중입니다"를 적는다.

### 3.7 좁은 화면

- 1,280px 미만: 펼침면을 접어 한 쪽씩 보인다. 아래에 고정된 띠에 [본문] [작업대]와 판정 요약("오류 3건")을 둔다(Svelte 튜토리얼의 전환: precedents 1절).
- 720px 미만: 조판된 표의 행은 항목 목록(on / when / next / emits)으로 쌓고, 방주는 줄 아래로 접고, 원문은 블록 안 가로 스크롤이다. 17px 에서 한 줄 약 20자다(korean-web-typesetting.md 4절). 휴대 기기에서의 Pyodide 동작과 메모리는 미확인이다(tech-research.md 함의). 엔진이 뜨지 않으면 구워 둔 결과로 읽기와 문항 풀이까지만 약속하고 "고쳐 보기는 넓은 화면에서 됩니다"라고 적는다.
- 읽기 설정(글자 크기, 행간, 문단 띄우기, 어두운 지면) 패널 하나로 WCAG 1.4.8 의 수단 제공을 채운다(korean-web-typesetting.md 7절).

## 4. 엔진

- **어디서.** 모듈형 Web Worker 안의 Pyodide 314.0.8, jsDelivr CDN 에서 받는다(tech-research.md 1c·1f). 교차 출처 격리 헤더는 쓰지 않는다(없이 동작: 과제문 실측). 적재는 첫 그리기 뒤 유휴 시간에 시작한다(korean-web-typesetting.md 6절의 순서: HTML·CSS → 명조 → 고정폭 → Pyodide).
- **싣는 법.** `goethe.py` 는 Vite 의 `?raw` 로 `../goethe-lang/prototype/goethe.py` 를 글자열로 가져와 워커가 MEMFS 의 `/engine/goethe.py` 에 쓰고 `pyimport("goethe")` 한다(tech-research.md 1c). 루트 밖 `?raw` 는 미확인이다(hosting.md 4.2 C). 안 되면 빌드 앞 단계에서 `src/generated/` 로 복사하고(.gitignore) CI 에서 원본과 해시를 대조한다(hosting.md 4.2 A).
- **부르는 법: 호출 한 번 = 폴더 하나.** 워커는 상태를 갖지 않는다. 요청은 `{id, cmd, args, files: {이름: 내용}, ledger}` 이고, 워커는 새 폴더 `/w/<n>/` 에 파일을 전부 쓰고(장부가 있으면 `.goethe-evidence.json` 도) `goethe.run(argv)` 를 부른 뒤 폴더를 지운다. 응답은 `{id, result, text, ledger, ms}` 다. 이 규약 하나로 세 가지가 풀린다. 어휘 찾기가 폴더의 다른 `.goethe` 에 영향받는 문제(goethe.py:580-588, api-surface.md V10), 이름이 같은 기능끼리 장부를 덮는 문제(api-surface.md 6절 P6), 워커를 죽였다 살릴 때 파일을 다시 써야 하는 문제(tech-research.md 1d).
- **결과의 형식.** `result` 는 api-surface.md 3.1 의 JSON 그대로에 종류 코드 `code` 를 더한 것(5절 M3). `text` 는 같은 결과를 `print_X(result)` 로 찍은 글이고 CLI 출력과 글자까지 같다(시제품에서 데모 출력 동일: api-surface.md 3.2).
- **오류와 줄 번호.** 해석 오류는 `error.line` 으로 온다(시제품: 절 이름 오타 → 4, 칸 수 → 22 등: api-surface.md 4절). 97종 중 36종인 Traceback(api-surface.md 5절)은 두 겹으로 막는다. `run()` 이 모든 예외를 `error.kind = "internal"` 로 싸고(M4), 워커는 그래도 새는 예외와 워커 자체의 죽음을 `crash` 응답으로 바꾼다. 화면에는 Traceback 글자가 나오지 않고 "작업대 주: 검사기가 이 입력에서 멈췄습니다"와 마지막으로 고친 블록이 표시된다. 시제품의 `run()` 은 아직 빈 파일에서 `AttributeError` 를 던진다(사본 실행). 예외 뒤에도 인스턴스는 산다(과제문 실측). 자기 자신을 부르는 정의(V11)가 Pyodide 인스턴스를 죽이는지는 미확인이고, 죽으면 워커를 다시 만든다.
- **취소와 상한.** 탐색에 취소 지점이 없으므로(api-surface.md 5절) 세 겹을 둔다. (1) `--max-states` 의 웹 기본값 20,000. 주문 4개 범위(12,760 상태, check 1.8초)는 지나가고 주문 5개(136,256 상태, 24초)와 "수신 사건 횟수를 세는 불변식"(87,200 상태, 10초)은 약 3~4초에 잘린다(과제문의 성능 한계에서 상태당 0.14~0.18ms 로 셈한 추정). 잘리면 검사기가 스스로 실패로 처리한다(goethe.py:882-884, test_goethe.py:60-65). 작업실에서는 "상한을 200,000으로 올려 다시 탐색"을 고를 수 있다. (2) 시간 상한: check 15초, questions·diff 30초, test 20초에 `worker.terminate()` 후 재생성(캐시가 있으면 약 1.0초: tech-research.md 1d). 호출이 상태를 갖지 않아 재생성 뒤 할 일이 없다. (3) 편집 중 자동 검사는 "가장 최근 요청만"(tech-research.md 4절 2). 직전 check 가 1.5초를 넘으면 자동 검사를 끄고 "검사" 단추로 바꾼다.
- **구현 파일 적재의 격리.** `test` 는 사용자 파이썬을 실행하므로 엔진 워커에서 돌리지 않는다. 호출마다 새로 만든 "시험실" 워커에서 돌리고 끝나면 버린다. 그러면 옛 모듈이 남는 문제(api-surface.md 6절 P3·P4), `sys.path` 누적(P2), 구현의 print 가 섞이는 문제(I07), `handle` 무한 루프가 한꺼번에 사라지고 goethe.py 를 고칠 필요가 없다. 대가는 test 한 번에 초기화 1.0초 + import 0.3초가 더 드는 것이다(과제문 실측. test 자체는 970ms). 공유 링크로 들어온 구현 코드는 자동으로 실행하지 않고, 초안 저장은 워커가 읽을 수 없는 localStorage 에 둔다(워커는 IndexedDB 를 읽을 수 있다: 가정).
- **장부의 수명.** 장부는 파일시스템이 아니라 페이지가 가진다. 과(또는 작업실 문서)마다 장부 글자열 하나를 파일들과 함께 들고 있다가 호출 때 넣어 주고, 돌아온 장부를 받아들일지 정한다. 기본은 CLI 와 같이 "통과하면 받아들임"이다(goethe.py:1126). `audit` 가 요구하는 구현 파일의 존재와 해시(api-surface.md 1절 cmd_audit)는 구현이 같은 파일 묶음에 있으므로 맞는다. "처음부터 다시"는 파일과 장부를 함께 버린다. 증거와 감사를 다루는 과(제11과)는 자동 검사를 끄고 학습자가 누른 명령만 장부에 남긴다.
- **구워 둔 결과.** 모든 과의 시작 상태와 기준 해답에 대한 결과를 빌드 때 Node 의 Pyodide 로 계산해 싣는다(`pyodide` npm 은 Node 18 이상에서 돈다: hosting.md 4.3). 파일 해시가 같으면 엔진이 오기 전에 이 결과를 쓴다. 크기는 check 약 5.4KB, questions 3.3KB, audit 2.3KB 수준이다(api-surface.md 3.1).

## 5. goethe-lang 에 요구하는 변경

**반드시 필요한 것**

| # | 변경 | 크기 | 근거와 비고 |
|---|---|---|---|
| M1 | `cmd_X` 를 `run_X(args) → dict` 와 `print_X(res)` 로 나누고 `run(argv)`, `main(argv=None)`, `--json` 추가 | +407 / −229 (1단계에는 check 와 main 만: +124 / −47) | api-surface.md 3.2 소계. 데모 출력 동일, 테스트 15개 통과, 97종 중 96종 출력 동일 |
| M2 | 기능 파일의 줄 번호와 자리(`Line`, `GoetheError.line/.path`, `source_map`, 문제의 `ref` → `line`) | +153 / −61 | api-surface.md 3.2·4절. 결과와 행의 연결이 이 안의 중심이라 첫 판부터 필요하다 |
| M3 | 문제마다 종류 코드 `code` (빈칸, 겹침, 조건 짝, impossible 도달, 불변식 깨짐, 공허함, 타이머 없음, 상한 등) | 가정 +25~35 | 시제품에 없다(api-surface.md 3.1). 닫힘 14곳(api-surface.md 3.2)과 탐색 약 8곳에 인자 하나씩. `ref` 만으로는 "impossible 도달"과 "공허함"이 둘 다 `["row","11"]` 이라 갈리지 않는다(사본 실행) |
| M4 | `run()` 안에서 모든 예외를 구조화된 오류로 싸기 + 가장 흔한 자리의 메시지화(첫 줄 594, 주문·재고 이름 727·688, 세계 줄 326·329) | 가정 +40~50 | api-surface.md 7절 2. 재지 않은 수치다. CLI 에서는 Traceback 이 `오류:` 한 줄로 바뀐다(데모와 테스트에는 영향 없음) |

합계 약 +630~650 / −290 (가정 포함). 기준은 지금과 같다: `test_goethe.py` 15개와 `demo_output.txt` 바이트 일치, 그리고 새로 더하는 JSON 골든 테스트. 시제품과 생성 스크립트는 스크래치패드에 있고 지워질 수 있으므로(api-surface.md 머리말) 착수 첫날 저장소 브랜치로 옮겨야 한다.

**변경 없이 playground 쪽에서 버티는 것 (그 대가)**

| 문제 | 버티는 방법 | 대가 |
|---|---|---|
| 구현 적재의 전역 상태 | test 마다 새 워커 | test 한 번에 +1.3초 |
| 취소 | terminate 후 재생성 | 약 1초, 진행률 표시 없음 |
| 장부의 수명·덮어쓰기, 기록 여부 선택 | 호출마다 새 폴더, 장부는 페이지 소유 | 없음 |
| 경로 대신 글자열 입구 | MEMFS 에 쓰고 경로로 부름 | 없음(과제문 실측으로 동작 확인) |
| 조용히 통과하는 입력 12가지(domain-envelope.md 2절 덧붙임) | JS 사전 검사 다섯 가지를 "작업대 주"로(7절) | 규칙이 두 곳에 생긴다. 나머지 일곱은 남는다 |

M1~M4 를 하지 않고 버티는 길(표준 출력 가로채기 + 정규식)은 택하지 않는다. 존댓말 개정 커밋 하나가 goethe.py 114줄과 데모 출력 58줄을 바꿨고(curriculum.md 6절), 그때마다 조판·채점·연결이 함께 깨진다. M3 만은 임시로 버틸 수 있다: 메시지 → 코드 분류표를 JS 에 두고 CI 에서 모든 레슨을 실행해 깨짐을 잡는다.

**나중에 해도 되는 것**

| # | 변경 | 크기 | 쓰임 |
|---|---|---|---|
| L1 | 시나리오의 걸음마다 행 번호(시나리오를 `Model.step` 으로 다시 밟아 붙임) | 가정 +15 | 예문의 걸음 ↔ 표의 행 연결(design.md:154) |
| L2 | 어휘·범위 파일의 줄 번호, 문제의 `path` | 미측정 | api-surface.md 4절 3. 그때까지 스캐너가 ident 로 자리를 찾는다 |
| L3 | 열 위치, 이어 쓴 줄의 귀속, 평가 중 오류의 문장 귀속 | 미측정 | api-surface.md 4절 1·2 |
| L4 | 정적 검증(없는 사건·상태·next, 번호 중복) | 60~100줄(추정) | domain-envelope.md 3절 단계 B. 들어오면 사전 검사를 걷어 낸다 |
| L5 | 도메인 일반화 단계 A | +67 / −38 | domain-envelope.md 3절. 7절 참조 |
| L6 | 탐색의 진행률과 취소 지점, 여러 오류 한꺼번에 보고 | 미측정 | api-surface.md 7절 |

## 6. 레슨

**형식.** 과 하나가 폴더 하나다(Gleam Tour 식: tech-research.md 4절 3). `lesson.yaml` 이 구조(시작 파일, 실행할 명령, 단계, 완료 조건, 실수별 힌트, 자기 검증)이고 `body.md` 가 왼쪽 쪽의 존댓말 본문이다. 둘 다 데이터다. 코드로 남는 것은 셋뿐이다: 엔진 호출기, 조건 평가기(약 60줄: 가정), 본문 렌더러. 시작 파일은 복사본을 두지 않고 `goethe-lang/prototype/` 의 원본에 치환을 적용해 만든다(16개 과의 시작 상태가 모두 "원본 + 치환 1~3곳"이었다: curriculum.md 6절. `test_goethe.py:38-44` 의 `variant()` 와 같은 꼴). 본문에 싣는 검사기의 말은 손으로 적지 않고 `{{경로}}` 로 적어 빌드 때 엔진 결과에서 채운다(curriculum.md 6절: README 와 안내서의 인용은 실제 출력과 다르게 줄여져 있다).

**스키마 예시: 제4과** (조건의 `ref`, `who`, 상태 수, diff 결과는 사본 실행으로 확인. `code` 값은 M3 가 들어온 뒤의 이름이다)

```yaml
# goethe-playground/lessons/04-closure/lesson.yaml
id: closure
number: 4
title: "닫힘: 빈칸 채우기"
kind: 고쳐 쓰기
concepts: [10, 11]                 # curriculum.md 1절의 개념 번호
files:                             # 시작 상태. from 은 goethe-lang/prototype/ 의 원본
  feature:   {from: place_order_missing_row.goethe, as: place_order.goethe}
  vocab:     {from: commerce.goethe}
  world:     {from: small.world}
  reference: {from: place_order.goethe, as: reference.goethe, hidden: true}
bench:
  show: feature
  view: typeset
  locked: [vocab, world]           # 이 과에서는 읽기만
  max_states: 20000
runs:                              # 편집이 멈출 때마다
  - {id: check, cmd: check, args: [place_order.goethe]}
  - {id: same,  cmd: diff,  args: [reference.goethe, place_order.goethe],
     if: {at: check.exit, eq: 0}}
steps:
  - id: read
    title: 빈칸을 읽습니다
    body: body.md#read
    focus: ["cell:Cancelled/PaymentApproved"]
    ask:
      prompt: "각주의 시나리오에서 마지막 사건이 도착하는 순간, 주문 o1은 어느 상태에 있습니까?"
      choices: [Draft, AwaitingPayment, Paid, Cancelled]
      answer: Cancelled
      explain: "Submit 뒤에 Cancel 이 왔으므로 6행에 따라 Cancelled 입니다. 그 상태에서 PaymentApproved 를 받는 행이 표에 없습니다."
    done: {answered: ask}
  - id: fill
    title: 행을 씁니다
    body: body.md#fill
    task: "점선으로 표시된 칸에 행을 써넣으십시오."
    done:
      all:
        - {at: check.exit, eq: 0}
        - {at: same.changed, eq: false}      # 기준 해답과 동작·보증이 같음 (판정: 동치)
    hints:
      - id: ignored
        when: {at: check.exploration.problems, some: {code: invariant-broken, ref: [statement, I5]}}
        say: "이 칸을 ignored 로 채우면 취소된 주문에 늦게 도착한 승인을 조용히 버리게 됩니다. 각주의 시나리오를 따라가 보십시오. 승인은 한 번 도착했는데 환불 요청은 한 번도 나가지 않습니다. I5 가 막으려는 것이 이 경우입니다."
      - id: impossible
        when: {at: check.exploration.problems, some: {code: impossible-reached, ref: [row, "11"]}}
        say: "impossible since 는 검사기가 확인하는 주장입니다. 검사기가 이 칸에 도달하는 시나리오를 찾았으므로 주장이 틀렸습니다. A1 은 결제 요청 뒤의 응답 한 번을 허용하고, 그 한 번은 취소 뒤에 올 수 있습니다."
      - id: overlap
        when: {at: check.closure.problems, some: {code: overlap}}
        say: "한 칸은 한 가지로만 끝나야 합니다. 같은 상태와 사건을 두 행이 다루고 있습니다."
      - id: unreadable
        when: {at: check.exit, eq: 2}
        say: "검사기가 이 줄을 읽지 못했습니다. 표의 행은 한 줄에 하나이고, 칸은 여섯 개(전이)이거나 네 개(ignored, impossible since, handled by)입니다."
      - id: next-typo
        when: {at: notes, some: {code: unknown-next-state}}     # 작업대 주 (사전 검사)
        say: "next 칸의 상태 이름이 어휘에 없습니다. 검사기는 이 칸을 미리 확인하지 않아서 '빈칸에 도달'이라는 증상으로만 알려 줍니다."
verify:                            # CI 가 실행한다. 학습자에게는 가지 않는다
  start_fails: fill
  solution:
    - {in: feature, after: "| 10 |", insert: "  | 11 | Cancelled | PaymentApproved | always | Cancelled | RefundRequested |"}
  mistakes:
    - {hint: ignored,    in: feature, after: "| 10 |", insert: "  | 11 | Cancelled | PaymentApproved | ignored |"}
    - {hint: impossible, in: feature, after: "| 10 |", insert: "  | 11 | Cancelled | PaymentApproved | impossible since A1 |"}
    - {hint: unreadable, in: feature, after: "| 10 |", insert: "  | 11 | Cancelled | PaymentApproved | always | Cancelled |"}
```

```markdown
<!-- goethe-playground/lessons/04-closure/body.md -->
## read
표는 모든 상태와 모든 사건의 조합을 말해야 합니다. 오른쪽 작업대의 진술에는 한 칸이 비어 있습니다.
검사기는 빈칸을 두 번 알려 줍니다. 한 번은 표만 보고 알려 줍니다.

> {{check.closure.problems[0].message}}

또 한 번은 그 칸에 실제로 도달하는 가장 짧은 사건열을 찾아서 알려 줍니다.
[Cancelled 묶음](ref:cell:Cancelled/PaymentApproved)의 점선 행이 그 자리입니다.

## fill
취소된 주문에 결제 승인이 늦게 도착했습니다. 돈은 이미 빠져나갔습니다.
[I5](ref:statement:I5)를 읽고, 이 칸이 무엇으로 끝나야 하는지 정해서 써넣으십시오.
```

조건 언어는 이것이 전부다: `all` / `any` / `not`, `{at: 경로, eq|ne|gte|lte: 값}`, `{at: 경로, some|none: 부분 일치 패턴}`, `{at: 경로, count: n}`, `{answered: 문항}`. 경로의 첫 마디는 `runs` 의 id 다.

**목차** (curriculum.md 3절의 16개. 부 나눔은 이 안의 것)

| 부 | 과 | 제목 | 유형 |
|---|---|---|---|
| 1부 읽기 | 1 | 파일 세 종류와 절 | 읽기 + 고쳐 쓰기 |
| | 2 | 단어의 정확한 뜻 | 읽기 |
| | 3 | 생애 주기 표 읽기 | 읽기 |
| 2부 표 | 4 | 닫힘: 빈칸 채우기 | 고쳐 쓰기 |
| | 5 | 네 가지 끝과 impossible | 읽기 + 고쳐 쓰기 |
| | 6 | 조건의 짝 | 고쳐 쓰기 |
| 3부 문장 | 7 | 불변식 | 읽기 + 쓰기 |
| | 8 | 가정과 if broken | 읽기 + 고쳐 쓰기 |
| | 9 | 타이머, resting, within | 읽기 + 고쳐 쓰기 |
| 4부 증거 | 10 | 구현 대조와 로그 감시 | 읽기 |
| | 11 | 증거와 감사 | 읽기 + 조작 |
| 5부 승인과 변경 | 12 | 판별 질문과 examples | 읽기 + 쓰기 |
| | 13 | 의미 diff | 읽기 + 쓰기 |
| | 14 | 위임, 관할 밖, 기능의 경계 | 읽기 |
| 6부 사람이 쓰는 것 | 15 | 범위의 영향 | 쓰기(범위) |
| | 16 | 어휘를 바꾸면 기능이 따라 바뀜 | 쓰기(어휘 → 기능) |

**채점.** 세 가지다. (1) 구조화된 결과에 대한 조건. 조사에서 충분했던 여섯 가지 판정(curriculum.md 6절)이 모두 필드가 된다: 종료 코드 → `exit`, 출력의 문자열 → `problems` 의 `code`·`ref`, 질문 수 → `questions.open` 의 길이, 미달 건수 → `audit.unmet`, 장부 항목 → `audit.rows[].evidence`, "판정: 동치" → `diff.changed == false`. 문자열에는 묶지 않는다. (2) 정답 대조 문항 `ask`. 도구가 판정하지 못하는 일곱 가지(절의 순서, `handled by` 의 뜻, impossible 근거의 관련성, `resting` 확대, examples 삭제, 위임과 관할 밖의 분류, 범위의 여러 줄 주문: curriculum.md 3절 끝)는 이것으로만 묻는다. (3) 자기 검증 `verify`. CI 가 과마다 "시작 상태는 완료 조건을 못 채운다, 기준 해답은 채운다, 적어 둔 실수마다 그 힌트가 뜬다"를 실제 엔진으로 실행한다. 잠금은 두지 않는다. 어느 과든 차례에서 바로 열 수 있다(precedents 5절 7).

제7과와 제15과에는 시간이 길어지는 입력이 실제로 있다(수신 사건 횟수를 세는 불변식: 87,200 상태. 주문 5개 범위: curriculum.md 3절). 4절의 상한 20,000이 이를 약 3~4초에 끊고, 힌트가 왜 상태가 늘었는지를 설명한다.

## 7. 프로토타이핑

- **모양.** 작업실은 작업대를 창 전체로 넓힌 것이다. 가운데에 진술(조판 또는 원문), 오른쪽 여백에 방주, 아래에 각주 단, 장으로 문답·대조·부록·보고. 파일은 기능·어휘·범위가 기본이고 구현(`.py`)과 로그(`.jsonl`)는 넣을 때만 생긴다.
- **v1 이 여는 범위.** 검사기를 도메인 면에서 고치지 않은 채 실험으로 확인된 세 틀이다(domain-envelope.md 4절 (가), 5절). ① 주문 접수의 변형: 상태·사건·정의·개체의 이름, 상태와 사건의 추가, 불변식, 예시, 고정된 꼴의 가정, 둘째 타이머와 기한, 범위의 주문 수와 재고 구성. ② 재고를 쓰지 않는 순수 상태 기계(문서 승인 h1: 64 상태). ③ 수량을 한도에서 빌려 쓰는 예약(좌석 h4: 1,120 상태). 틀 파일은 `goethe-playground/templates/` 에 두고 CI 에서 check 통과를 확인한다. ②③의 실험 파일은 스크래치패드에 있어 다시 써야 할 수 있다.
- **v1 이 막는 범위.** 엔티티 이름 바꾸기(`entity Ticket` → IndexError: goethe.py:652), 주문의 속성(금액·고객), 타이머가 걸린 순환, 한 칸의 세 갈래 조건, `or`·곱셈, 식 안의 한글 이름, 둘째 생애 주기(domain-envelope.md 4절 (가)). 범위는 주문 4개까지를 권한다(12,760 상태, check 1.8초: 과제문).
- **한계를 알리는 법.** (1) 틀을 고르는 쪽에 한 문단으로 적는다: "이 판의 검사기는 주문과 재고의 뼈대 위에서만 탐색합니다. 다른 도메인은 이 뼈대에 빗대어 써야 합니다." (2) 바꿀 수 없는 낱말 열두 개(`entity Order`, `orders`, `order`, `stock`, `stocks`, `stock of`, `lines`, `sku`, `quantity`, `on_hand`, `reserved`, `per line`: domain-envelope.md 2절 g 결론)를 편집기와 조판에서 "고정 낱말"로 따로 표시하고 자동 완성에 넣는다. (3) 검사기의 출력에 남는 "주문 2개, 재고 0종", "위임 D1(예약 사건의 순서)…"(goethe.py:1073-1074, 1208)은 고치지 않고 그대로 보이되 작업대 주로 "이 문구는 주문 도메인의 것입니다"를 단다. (4) 막힌 것을 쓰면 Traceback 이 아니라 작업대 주가 뜬다(M4 와 사전 검사). (5) 잘못된 확신을 주는 조용한 통과 가운데 다섯을 사전 검사로 잡는다: 예시 trace 의 없는 사건(ce4), 없는 사건의 횟수(c15), 행·문장 번호 중복(T06, N01), 3을 넘는 횟수 비교(`CAP = 3`: goethe.py:624, c6b·d7), 문장 안의 `--`(W09). 범위가 모든 행을 쓰이게 골라야 한다는 규칙(f3_plenty)은 `공허함` 결과에 붙는 주로 설명한다.
- **AI 초안.** 페이지 안에서 AI 를 부르지 않는다. 정적 사이트에는 키를 둘 곳이 없고, 서버 함수를 두면 정적이 아니게 된다(hosting.md 5.3). 대신 왕복을 돕는 두 단추를 둔다. "AI 에게 줄 묶음 복사"는 guide-ai.md(16,755바이트, 구현 단계는 뺌)와 지금의 어휘·범위, 기준 예시, 사용자가 적은 의도를 한 덩어리로 복사한다(guide-ai 혼자서는 모자라고 참고 파일 내용을 함께 주어야 한다: curriculum.md 5.1, 6절). "초안 붙여넣기"는 받은 기능 파일을 작업대에 올리고 check → questions → audit 를 돌린다. 오류가 나면 "오류 묶음 복사"로 되돌려 보낸다. "보고" 장은 guide-ai.md:233-257 의 보고 형식(답해 주셔야 할 것, 확인해 주셔야 할 가정, 검사가 닿지 않는 곳, 검사 결과)을 구조화된 결과에서 작업대가 직접 짠다. AI 가 guide-ai 만 받고 옳은 초안을 쓰는 비율은 미확인이다(curriculum.md 0절). 낮더라도 이 왕복은 성립한다. 필요한 것은 사용자의 AI 도구뿐이다.
- **공유 링크.** URL 해시에 `CompressionStream('deflate-raw')` + base64url, 앞에 형식 판 번호 한 바이트. 틀이나 과의 id 를 기준으로 바뀐 파일만 싣는다: 한 파일을 고친 경우 약 1,451자, 세 파일 통째는 2,242자로 2,000자 선(Discord, Firefox 방문 기록)을 넘는다(hosting.md 5.1, 5.2).

## 8. 모듈 구조와 도구

```
goethe/
├── README.md                         모듈 표에 goethe-playground 행 추가 (README.md:7-9)
├── .github/workflows/ci.yml
├── goethe-lang/prototype/            goethe.py (M1~M4), test_goethe_json.py 추가
└── goethe-playground/
    ├── README.md  package.json  tsconfig.json  vite.config.ts  vercel.json  .nvmrc
    ├── index.html
    ├── src/
    │   ├── engine/    engine.worker.ts, shim.py, client.ts(최신 요청 우선·시간 상한·시험실 워커), result.ts(결과 타입)
    │   ├── text/      scan.ts(판짜기 스캐너), tokens.ts(키워드·고정 낱말), realign.ts, patch.ts, preflight.ts
    │   ├── bench/     Bench, RunningHead, Apparatus(각주 단), anchors.ts(ref ↔ 요소 ↔ 줄)
    │   │   ├── typeset/   Statement, LifecycleTable, Grid, Sentence, Margin, Trust
    │   │   ├── source/    SourceView(CodeMirror 6), goetheMode.ts(StreamLanguage), FragmentEditor
    │   │   └── parts/     Example, Dialogue, Collation, Appendix, Mismatch, LogFindings, RawOutput
    │   ├── lesson/    LessonPage, grade.ts(조건 평가기), progress.ts
    │   ├── workshop/  Workshop, templates.ts, share.ts, aiBundle.ts, Report
    │   ├── styles/    book.css, fonts.css
    │   └── generated/ (.gitignore) lessons.json, baked/*.json
    ├── lessons/01-…/ … 16-…/         각 {lesson.yaml, body.md}
    ├── templates/                    order/, state-machine/, reservation/
    ├── scripts/                      build-lessons.mjs, verify-lessons.mjs, golden-demo.mjs
    └── tests/                        unit/(scan, realign, grade, share), e2e/(lesson4.spec.ts)
```

- **빌드 도구: Vite + TypeScript, 화면은 Preact.** 이 안에는 워커, CodeMirror 6 의 여러 패키지, `?raw` 가져오기, YAML·Markdown 변환이 모두 있어 빌드 없는 구성(hosting.md 3.3 (가))으로는 손이 더 간다. CodeMirror 공식 문서도 번들을 권한다(tech-research.md 2b). Vite 는 워커를 정적 분석해 묶는다(hosting.md 3.3). Preact 는 "조판은 원문과 결과의 함수"라는 구조에 선언형 렌더링이 맞아서 고른 것이고 보고서의 근거는 없다(가정). Astro·SvelteKit·Next 는 콘텐츠 사이트나 서버 기능의 층이 하나 더 생겨 뺀다(hosting.md 3.2 의 메이저 주기). 먼저 할 일: 이 기기의 Node 23.1.0 은 EOL 이고 vitest 의 engines 를 벗어난다. 22/24/26 LTS 로 바꾼다(hosting.md 3.1).
- **편집기.** CodeMirror 6, 언어 모드는 StreamLanguage(빌드 도구 없이 토큰 함수 하나: tech-research.md 2a). Lezer 문법은 만들지 않는다. 구조는 스캐너가 맡는다. Monaco 는 모바일 미지원이라 뺀다(tech-research.md 2b). Markdown 표 확장들은 구분 행 없는 Goethe 표에 맞는지 미확인이라 쓰지 않고 재정렬을 직접 쓴다(tech-research.md 2c).
- **단일 원본.** `goethe.py` 와 예시 파일은 `goethe-lang/prototype/` 에만 있다. playground 는 빌드 때 `?raw` 로 읽는다. 레슨의 시작 파일도 원본 + 치환이다. `shim.py`(파일 쓰기 → `goethe.run` → `print_X` 가로채기 → 장부 회수, 약 40줄: 가정)만 playground 에 있고 검사 논리는 한 줄도 갖지 않는다.
- **테스트와 CI** (GitHub Actions 한 워크플로: hosting.md 4.3. 비공개 저장소의 무료 한도는 Linux 2코어 약 2,000분: hosting.md 4.4).
  - `core`: Python 3.9 / 3.13 / 3.14 에서 `unittest test_goethe`, `test_goethe_json`, `sh run_demo.sh | diff - demo_output.txt`.
  - `web`: Node 24 → `golden-demo.mjs`(Node 의 Pyodide 에서 데모 아홉 명령의 `text` 가 `demo_output.txt` 의 블록과 같은지) → `verify-lessons.mjs`(과마다 자기 검증, 구운 결과 생성) → vitest(스캐너 줄 번호 = 엔진 `source`, 재정렬 멱등, 조건 평가기, 공유 링크 왕복) → `tsc --noEmit` → `vite build`.
  - `e2e`: Playwright 로 제4과를 끝까지(main 에 올릴 때만).

## 9. 배포와 공개 범위

- **호스트.** Vercel Hobby, GitHub 연동, Root Directory = `goethe-playground`, "루트 밖 파일 포함"은 기본값 그대로 둔다(hosting.md 2.1, 6절). 비공개 저장소를 무료로 연동 배포할 수 있다고 문서가 명시한 곳은 개인 계정 소유일 때의 Vercel 뿐이다. 저장소가 개인 계정 소유인지는 미확인이다(hosting.md 1.1). 조직 소유라면 Hobby 가 안 되므로 저장소를 공개로 바꿔 GitHub Pages(Actions 게시)로 가거나 Cloudflare Pages 를 시험한다. `goethe-lang/` 만 바뀐 커밋이 다시 배포를 일으키는지도 미확인이다(hosting.md 2.1). 이 안은 goethe.py 를 번들에 넣으므로 반드시 다시 배포되어야 하고, 안 되면 건너뛰기 설정을 끈다.
- **Pyodide 는 jsDelivr 에서.** 첫 방문 약 6.1MB 가 Vercel 대역폭에서 빠지고 CORS·CORP 헤더가 붙어 있다(hosting.md 3.3). 판 번호를 고정한다. jsDelivr 가 막힌 망에서는 실행부가 뜨지 않고 구워 둔 결과까지만 보인다. 직접 호스팅으로 바꾸면 Hobby 100GB 가 월 약 16,000회 첫 방문분이다(같은 절).
- **비공개 저장소와 공개 사이트.** 사이트를 열면 `goethe.py` 전체, 예시, 레슨 본문이 방문자에게 나간다(hosting.md 4.2 공통). 라이선스는 미정이다(README.md:22-24, decisions.md:76). 그래서 개발 중에는 Vercel Authentication 으로 사이트를 잠그고(Hobby 에 포함: hosting.md 2.1), 여는 날은 라이선스를 정한 날 이후로 한다. 잠근 동안에는 공유 링크가 남에게 열리지 않는다. 비공개는 사용자의 요구가 아니라 기본값이었다는 점(decisions.md:53)이 결정의 재료다.
- **Hobby 의 조건.** 개인·비상업 한정이고 Vercel 이 통지 없이 내릴 수 있다(hosting.md 2.1). Goethe 가 수익과 이어지면 Pro 나 다른 호스트로 옮긴다. 정적 산출물이라 옮기는 일은 호스트 설정뿐이다.
- **글꼴.** Noto Serif KR 과 Source Serif 4 는 OFL, D2Coding 은 OFL + RFN 이다. 판권면에 고지한다(korean-web-typesetting.md 4절). 서브셋본의 이름 문제(OFL-FAQ 2.6: 같은 보고서 1절)는 채택 전에 원문을 확인하고, 걸리면 나눔고딕코딩으로 바꾼다.

## 10. 단계별 계획

하루는 1인의 온전한 작업일이다. 합계 87일, 처음 하는 일에서 나올 초과를 20%로 보면 약 105일(다섯 달 남짓)이다.

**1단계: 관통 조각 — 제4과 한 과가 배포된 주소에서 끝까지 된다 (17일)**
- 산출물: goethe-lang 의 check 분리·`run()`·줄 번호·종류 코드·예외 포장. playground 의 워커 엔진(호출 = 폴더, 시간 상한, terminate), 스캐너, 읽기 전용 조판(점선 빈 행 포함), 원문 보기(CodeMirror, 줄 진단), 각주 단과 ref 연결, 제4과 데이터와 조건 평가기, 잠근 Vercel 배포.
- 완료 조건: (가) `test_goethe.py` 15개 통과, 데모 출력 diff 0줄. (나) Node 의 Pyodide 에서 `check place_order_missing_row.goethe` 의 `text` 가 demo_output.txt:47-81 과 같고 `closure.problems[0].ref` 가 `["cell", ["Cancelled", "PaymentApproved"]]`. (다) 배포된 주소에서 Playwright 가 제4과를 열어 점선 행을 보고, 원문 보기에서 11행을 넣으면 3초 안에 판정이 통과로 바뀌고 과가 완료된다. (라) 주문 6개 범위를 넣으면 15초 안에 상한 표시가 뜨고 다음 검사가 정상이다. (마) 빈 파일을 넣어도 화면에 Traceback 글자가 없다.
- 공수 근거: goethe-lang 4일(시제품 +124/−47, +153/−61 을 손으로 옮기고 골든 테스트를 쓴다. 시제품은 생성 스크립트 꼴이라 그대로 못 쓴다), 골격과 Node 전환과 `?raw` 확인 1.5일, 워커 엔진 3일(워커와 Pyodide 가 처음), 스캐너와 조판과 연결표 4일, 원문 보기 1.5일, 각주 단 1.5일, 과 데이터와 평가기 1일, 배포 0.5일.

**2단계: 작업대의 편집과 조판 (18일)**
- 산출물: 조각 편집기, 칸 편집, 행 넣기·지우기, 재정렬, 격자 도판, 방주와 후기, 전환 시 자리 유지, 글꼴 자체 호스팅과 서브셋, 어두운 지면, 읽기 설정, 좁은 화면.
- 완료 조건: 재정렬(place_order.goethe) = 원본(바이트). 조판 화면만으로 안내서 연습 2(7행 삭제)와 6(`checked` → `proved`)을 할 수 있다. 조판에서 한 번 고친 뒤 원문의 차이가 그 줄들뿐이다. 스캐너의 줄 번호가 모든 예시에서 엔진 `source` 와 같다. 1,280 / 768 / 375px 에서 쪽 전체의 가로 스크롤이 없다. 조판된 표의 실제 폭을 재서 3.3의 추정을 확정하거나 네 열 표로 바꾼다.
- 공수 근거: 글꼴 3일(서브셋과 `size-adjust` 가 처음), 조각·칸 편집 6일(IME, 키보드, 자동 완성), 재정렬 1.5일, 격자 1.5일, 방주·후기 2일, 좁은 화면 2일, 표와 키보드 접근성 2일.

**3단계: 나머지 명령과 결과 부품 (14일)**
- 산출물: goethe-lang 의 test·questions·diff·monitor·audit 분리(+283 / −182: M1 의 나머지)와 코드. 시험실 워커, 장부 규약, 부품 여섯(문답, 대조, 부록, 구현 대조, 로그 발견, 출력 그대로).
- 완료 조건: 데모 아홉 명령의 `text` 가 Node 의 Pyodide 에서 `demo_output.txt` 와 같다. 작업대에서 audit → check → test → monitor → audit 를 누르면 미달이 8 → 5 → 2 → 0 이다(curriculum.md 3절 레슨 11). `order_service.py` 를 고치고 다시 test 하면 새 코드가 쓰인다(api-surface.md 6절 P3 의 재현). `handle` 이 무한 루프인 구현이 20초에 끊기고 엔진 워커는 그대로다.
- 공수 근거: goethe-lang 4일, 워커와 장부 2일, 부품 8일.

**4단계: 레슨 16개 (22일)**
- 산출물: `build-lessons`, `verify-lessons`, 구운 결과, 과 16개의 본문과 데이터.
- 완료 조건: 16개 과 모두 자기 검증 통과. 본문 속 검사기의 말이 모두 `{{…}}` 로 채워진다(손으로 적은 출력 0건). 처음 보는 사람 한 명이 제1~4과를 도움 없이 마친다(관찰 기록).
- 공수 근거: 파이프라인 4일, 과마다 1일(초안과 조건은 curriculum.md 에 있으나 존댓말 본문과 힌트는 새로 쓴다), 통독과 교정 2일.

**5단계: 작업실 (11일)**
- 산출물: 틀 셋, 사전 검사 다섯, 고정 낱말 표시, 공유 링크, AI 묶음 복사와 붙여넣기, 보고 장.
- 완료 조건: 틀 셋이 CI 에서 check 통과. 한 파일을 고친 공유 링크가 2,000자 이하로 왕복한다. 구현이 든 링크는 누르기 전에는 실행되지 않는다. `entity Ticket` 을 쓰면 작업대 주가 뜬다.

**6단계: 출시 준비 (5일)**
- 산출물: 표지·차례·판권면, 라이선스 반영, 최상위 README 의 모듈 표, e2e 셋, 접근성 점검.
- 완료 조건: 키보드만으로 제4과를 끝낸다. 본문 대비 4.5:1 이상. 판권면에 글꼴 고지와 검사기 판이 있다.

1단계가 끝나면 조각·칸 편집(2단계의 6일)을 계속할지 다시 판단한다. 그 효과는 "근거 없음, 아이디어"로 분류된 것이다(precedents 3절).

## 11. 위험 상위 5개와 대응

1. **조판과 원문의 어긋남.** 스캐너와 파이썬 파서가 같은 파일을 다르게 읽으면 조판이 거짓말을 한다. 대응: 스캐너는 줄의 꼴만 읽는다. CI 에서 엔진 `source` 와 줄 번호를 대조한다. 조판은 저장하는 것이 없는 투영이다. 재정렬은 공백만 바꾼다. 모르는 줄은 원문 그대로 보인다.
2. **goethe-lang 변경의 회귀와 일정 의존.** 이 안은 약 +640 / −290 의 엔진 변경이 먼저 있어야 첫 화면이 나오고, 회귀 기준은 주문 접수 하나에 대한 테스트 15개뿐이다(domain-envelope.md 3절 판단). 대응: 명령 하나씩 나눠 넣고 매번 데모 출력의 바이트 일치를 본다. JSON 골든을 더한다. 1단계에는 check 만 넣는다. Python 3.9 호환을 CI 로 지킨다.
3. **상태 폭발과 취소 불가.** 학습자의 불변식 하나가 1,232 → 87,200 상태를 만들고 탐색에는 취소 지점이 없다(과제문). 대응: 상한 20,000, 시간 상한과 terminate, 느려지면 자동 검사 끄기, 구워 둔 결과. 상한이 3~4초에 끊는다는 것은 네이티브 수치에서 셈한 추정이라 1단계 완료 조건 (라)에서 잰다.
4. **조용한 통과와 Traceback 이 주는 거짓 확신.** 사건 이름 오타가 든 예시가 통과하고(ce4), `at most 3` 이 거짓으로 통과하며(c6b), 처음 만나는 입력의 상당수가 Traceback 이다(api-surface.md 5절). 대응: M4, 사전 검사 다섯 가지, 작업대 주의 딱지. 남는 일곱 가지는 L4 까지 "지금 도구가 하지 못하는 것" 쪽에 적는다.
5. **공수 초과와 폭의 제약.** 105일은 1인에게 길고, 펼침면은 1,280px 아래에서 무너지며, 조판된 표의 폭은 아직 추정이다. 대응: 1단계 뒤의 재판단, 네 열 표, 한 쪽 보기. 과는 1부와 2부(1~6과)를 먼저 낸다.

## 12. 이 관점의 약점

1. **처음 값이 가장 비싸다.** 첫 화면이 나오기까지 엔진 변경, 워커, 스캐너, 조판이 모두 있어야 한다. 검사기 출력을 그대로 싣는 길보다 몇 주 늦고, goethe-lang 의 변경이 막히면 통째로 멈춘다.
2. **넓은 화면의 도구다.** 본문과 대상이 좌우로 떨어져 있어 읽기만 하려는 사람과 휴대 기기 사용자에게는 한 단짜리 책보다 못하다. 연결표가 단절을 줄이지만 없애지는 못한다.
3. **언어가 승인하지 않은 두 번째 얼굴을 만든다.** 조판 화면과 재정렬은 사실상의 표준형이다. 언어의 포매터는 아직 없고(design.md:100, README.md:208), 조판 화면에서 고치는 일의 효과는 근거가 없다(precedents 3절). 사용자가 나중에 CLI 에서 보는 것은 조판이 아니라 텍스트라는 틈도 남는다.

다른 두 관점의 이름은 이 과제문에 주어지지 않았다. 조사 보고서가 내놓은 다른 길 둘을 그 자리에 놓고 적는다(가정).
- **책(본문) 우선, precedents 2절의 (가)와 6절의 안 2.** 빌려오고 싶은 것: 짧은 것(표의 한 행, 문장 하나, 8줄짜리 범위 파일)은 작업대가 아니라 본문 속에서 그 자리에서 고치게 하는 것. 결과를 미리 계산해 조판해 두어 엔진 없이도 책이 읽히게 하는 것(구워 둔 결과로 일부 가져왔다). 1,280px 아래의 기본 지면.
- **검사기 최소 변경, 분리된 작업실, precedents 6절의 안 3.** 빌려오고 싶은 것: 출력 텍스트만으로 먼저 내는 순서. 3.4의 [출력] 보기가 그 조각이다. 아직 조판 부품이 없는 결과는 출력 그대로 보이면 3단계 전에도 여섯 명령을 모두 쓸 수 있고, 이렇게 하면 1단계를 며칠 줄일 수 있다.

## 13. 사용자에게 물어야 할 결정

1. **goethe.py 를 엔진으로 고치는 것을 받아들이는가.** 기본값: 받아들인다(M1~M4, 약 +640 / −290). 이유: CLI 출력과 테스트 15개가 그대로이고(api-surface.md 3.2), 이것이 없으면 조판·채점·연결이 모두 문자열에 묶인다.
2. **사이트를 언제, 어떤 라이선스로 여는가.** 기본값: 개발 중에는 Vercel Authentication 으로 잠그고, 라이선스를 정한 뒤에 연다. 이유: 여는 순간 검사기 소스와 레슨이 공개되는데 라이선스가 미정이다(hosting.md 4.2).
3. **조판 화면에서 진술을 명조로 다시 짜는가(키워드 이탤릭), 고정폭으로 두는가.** 기본값: 명조로 짜되 낱말은 한 글자도 바꾸지 않는다. 이유: "책 활자" 요청에 가장 직접 답하고, 원문과 [출력]이 항상 한 번 누르면 나온다. 고정폭을 고르면 3.3의 폭 문제가 다시 커진다.
4. **v1 프로토타이핑의 도메인 범위.** 기본값: 세 틀(주문 접수 변형, 순수 상태 기계, 수량 예약)로 내고 일반화 단계 A(+67 / −38)는 레슨을 낸 뒤에 한다. 이유: 새 도메인의 회귀 기준이 저장소에 없고(domain-envelope.md 3절), 단계 A 만으로는 "주문 2개, 재고 0종" 같은 문구가 남는다.
5. **AI 초안을 페이지 안에서 부를 것인가.** 기본값: 부르지 않고 "묶음 복사 / 초안 붙여넣기" 왕복으로 한다. 이유: 정적 사이트를 유지하고 키와 비용과 남용 대응이 생기지 않는다. guide-ai 만으로의 성공률이 미확인이라(curriculum.md 0절) 먼저 왕복으로 재 보는 편이 싸다.