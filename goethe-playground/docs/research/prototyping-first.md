# goethe-playground 구현 설계안 (관점: 프로토타이핑 우선)

근거 표기: 보고서는 `파일이름 절`, 코드는 `파일:줄`, 과제문에 실린 브라우저 실측은 "실측(과제)". 이 안을 쓰면서 사본에서 다시 돌려 본 것은 "재실행"이라고 적었고 파일은 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/design-proto/` 에 있다(저장소는 읽기만 했다, `git status --short` 0줄). Claude API 에 관한 사실은 오늘 공식 문서를 열어 확인했다(`platform.claude.com/docs/en/manage-claude/authentication` 의 Browser-based applications 절, `…/cli-sdks-libraries/sdks/typescript` 의 Browser usage, `…/api/errors`). 근거가 없는 것은 "가정"이라고 적었다.

---

## 1. 요약

만드는 것은 **교정쇄 한 장**이다. 사람이 자연어로 의도를 적고 틀(주문 접수 변형 / 상태 기계 / 수량 예약)을 고르면, AI 가 `guide-ai.md` 를 지침으로 기능 진술의 초안을 쓰고(브라우저 안의 검사기를 도구로 불러 스스로 `check` 를 통과시킨 뒤), 화면이 그 진술을 책의 한 면처럼 조판해 검사 결과를 방주에 달고, 사람은 판별 질문에 단추로 답하며, 답은 `examples` 에 기록되고, 질문이 0개가 되면 사람이 "교료"를 눌러 `approved:` 줄이 바뀐다. 이것은 문서가 말하는 Goethe 의 본래 작업 흐름(의도 → AI 초안 → 검사 → 질문에 답함: curriculum.md 4.4절, design.md:7-9, guide-ai.md:30-42)을 화면으로 옮긴 것이다. 이 약속은 지금 검사기로는 지킬 수 없으므로(엔티티 이름을 `Ticket` 으로만 바꿔도 `IndexError`: domain-envelope.md 2절 g1) **첫 일정에 goethe-lang 변경을 넣는다**: 구조화된 결과 입구(+407/−229), 줄과 자리 정보(+153/−61), 엔티티·정적 필드를 어휘에서 읽는 일반화 단계 A(+67/−38), 예외 포장. 엔진은 Pyodide 314.0.8 의 웹 워커 하나이고 정적 호스팅이다. 레슨은 같은 교정쇄 위에 데이터로 얹는다(서장 1 + 16 + 종장 1). **만들지 않는 것**: 사용자 코드를 실행하는 서버, 저장소 주인의 키로 도는 AI 서버 함수, 계정과 DB, 작업실에서의 사용자 파이썬 실행(`test --impl` 은 레슨의 내장 구현으로만), 세 틀 밖의 "아무 도메인", 언어 차원의 빈 곳(순환 타이머, 세 갈래 조건, `or`, 다인자 사건: domain-envelope.md 3절 단계 C), 쪽 넘김 흉내, IDE 식 다중 패널.

## 2. 사용자와 장면

**누가 쓰는가.** (1) 저장소 주인. 한동안 유일한 사용자다(저장소가 비공개이고 라이선스가 미정: hosting.md 1.2절). 자기 기능 아이디어를 Goethe 로 적었을 때 무엇이 빠져 있는지 5분 안에 보고 싶다. (2) 나중의 방문자: 아이디어는 있고 문법은 모르는 개발자·기획자. (3) 레슨을 따라가는 학습자. 셋 다 기능 파일을 직접 쓰는 사람이 아니다(guide-human.md:9).

**장면 1 (0:00~1:30) 서장 "한 바퀴": 빈칸이 방주에 뜬다.** 첫 화면은 키 없이 도는 녹화된 초안이다. 면 머리에 의뢰문이 본문 활자로 있다: "주문을 제출하면 재고를 잡고 결제를 요청합니다. 승인되면 확정하고, 거절되거나 35초 안에 답이 없으면 취소하고 재고를 풉니다." 그 아래 "AI 의 첫 초안(검사 전)"으로 `place_order_missing_row.goethe` 가 조판되어 있다. 빌드 때 계산해 둔 결과로 먼저 그리고, 엔진이 뜨면(첫 초기화 2.1초, 첫 check 610ms: 실측(과제)) 같은 결과를 실제로 다시 낸다. 표의 `Cancelled` 묶음에 점선 빈 행이 있고 방주에 검사기의 문장이 그대로 있다.

```
오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다
        시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)
충돌  E2  Submit(o1) → PaymentTimeout(o1) → PaymentApproved(o1)  ⇒  count of RefundRequested(o1) equals 1
```
(demo_output.txt:50, 56, 79.) 방주 아래에 문답 하나: "취소된 주문에 결제 승인이 늦게 도착하면 어떻게 되어야 합니까?" `[환불을 요청합니다]` 를 누르면 다음 판이 온다. 실제 줄은 `| 11 | Cancelled | PaymentApproved | always | Cancelled | RefundRequested |` (place_order.goethe:30)이고, 면주가 "도달 가능한 상태 1232개 · 통과"로 바뀐다(demo_output.txt:12, 40). 면주 밑 "교정 내역"에는 두 판 사이의 `diff` 가 붙는다.

**장면 2 (1:30~3:00) 문답: 답이 예시가 된다.** 문답 절에 "문 1 / 2"가 있다(demo_output.txt:128-132).

```
대상: lifecycle #2 의 emits OrderRejected
시나리오 : Submit(o1) → Submit(o3)      [o3 의 주문 내용: A x 2]
현재 진술: o3: Draft → Draft, emits OrderRejected(o3)
변이     : o3: Draft → Draft, emits nothing
```
`[현재 진술]` 을 누르면 `examples` 에 두 줄이 생기고 check(120ms)와 questions(410ms)가 다시 돈다.

```
  E3  trace: Submit(o1), Submit(o3)
      expect: o3.state equals Draft and count of OrderRejected(o3) equals 1
```
재실행 결과 `통과  E3 …`, `이미 답한 변이 2개`, `사람이 답해야 하는 질문 1개` 가 되고, 둘째 질문에 같은 방식으로 E4 를 적으면 `질문 0개` 가 된다(design-proto/order 에서 원본 검사기로 확인). 그때 `[교료]` 단추가 켜진다. `[둘 다 아님]` 은 다른 두 단추와 같은 크기이고, 누르면 승인이 멈추고 "그러면 무엇이 의도입니까?"라는 한 줄 입력이 다음 교정 지시가 된다(guide-human.md:135).

**장면 3 (3:00~5:00) 내 생각으로.** `[새 교정쇄]` → 틀 "상태 기계" → 의뢰문: "회의실을 예약합니다. 같은 방 같은 시간에는 한 건만 잡힙니다. 잡아 둔 예약은 10분 안에 확정하지 않으면 풀립니다." 키를 넣었으면 `[초안 받기]`, 없으면 `[지침과 함께 복사]`. 돌아온 판의 면주는 "ReserveRoom · 초교 · unapproved · 상태 5 × 사건 4 = 20칸 · 도달 가능한 상태 4352개 · 질문 3"이고(단계 A 시제품의 실제 출력: domain-envelope.md 3절, design-proto/booking 재실행), 문답의 첫 질문은 `lifecycle #5 의 emits ReservationConfirmed`, 시나리오 `Request(r1) → Confirm(r1)` 이다. 문답 끝의 작은 글자에는 검사기의 이 줄이 주의로 올라온다: `정의 fits 의 'at least': at least → more than  ⇒  이 범위에서는 원본과 구별되지 않음`. 방주가 "범위에 정원과 인원이 같은 예약이 없습니다. 부록 나(범위)에 한 줄을 더하시겠습니까?"라고 묻고, 사람은 8줄짜리 범위를 그 자리에서 고친다. **이 장면의 진술은 조사자가 손으로 쓴 것이다. AI 가 `guide-ai.md` 만 받고 이 수준의 초안을 내는지는 측정된 적이 없다(curriculum.md 0절 미확인).** 그래서 1단계의 완료 조건이 그 측정이다(10절).

## 3. 화면 구성

**지면은 한 종류다: 세로로 흐르는 교정쇄 한 장.** 왼쪽 본문·오른쪽 작업대의 펼침면(book-like-interactive-precedents.md 6절 안 1)은 쓰지 않는다. 조판된 진술과 방주만으로 1,200px 가 필요해 본문 단을 옆에 둘 자리가 없고, 내 관점에서는 진술이 곧 본문이기 때문이다. 레슨의 산문은 같은 면 위에 34em 단으로 끼어든다(같은 보고서 안 2 "한 단 + 방주 + 별지"의 배치).

```
[면주: 고정]  교정쇄 · ReserveRoom · 틀: 상태 기계      재교(2판) · unapproved      checked up to small · 상태 4,352 · 문 1 / 3
──────────────────────────────────────────────────────────────────────────────────────────────
 의뢰            (산문 단 612px)  "회의실을 예약합니다. …"                      | 방주: 초안 작성자·모델·이번 판 비용
 교정 내역       초교 → 재교: 동작의 차이 없음 / 약화 I3 이(가) 삭제되었습니다(별색)
 앞붙이          어휘 Booking: 엔티티 2, 정의 4 ▸   범위 small: 예약 3, 방 2 ▸   (펼치면 그 자리에서 편집)
 번호 64px | 진술 단 800px                                         | 방주 288px
 A1        | Confirm: only after HoldPlaced, at most 1 in total     | monitored 요구 · [가정 확정]
 lifecycle | (상태별로 묶은 괘선 표)                                 | ▸ 예문 #6    오류 …
 I1 …      | for every a in reservations in Held, Confirmed: …      | checked 충족
 그림 1      상태 × 사건 격자 (5 × 4 = 20칸)
 문답        문 1 / 3 …  [현재 진술] [변이] [둘 다 아님]
 후기        신뢰 목록 (가정, 위임, 관할 밖, 넘긴 칸, 기댄 문장)
 부록 가·나·다   어휘 / 범위 / 증거 장부
 판권        goethe.py@해시 · Pyodide 314.0.8 · 글꼴과 OFL 고지 · 초안을 쓴 모델
```

- **폭.** 1280px 이상: 번호 64 + 진술 800 + 방주 288 + 사이 24×2 + 바깥 24×2 = 1,248px. 진술 단 800px 는 "조판된 표는 on·emits 칸을 쉼표에서 줄바꿈하면 대략 720~800px"라는 **추정치**(book-like-interactive-precedents.md 0절, 실측 아님)에 기댄다. 3단계의 첫 완료 조건이 이 실측이고, 넘치면 표 글자만 16px 로 내린다. 960~1279px: 방주 240px, 진술 단은 남는 폭. 960px 미만: 방주를 해당 줄 바로 아래로 접는다(Crafting Interpreters 의 960px 기준: 같은 보고서 1절 표, 5절 4번).
- **고정과 흐름.** 고정은 면주 한 줄뿐이다(`position: sticky`: korean-web-typesetting.md 4절). 쪽 번호 자리에는 문답 진행("문 1 / 3")이나 레슨 단계("3 / 7")가 온다. 나머지는 한 방향 스크롤이다. 쪽 넘김, 다단, scroll-snap 은 쓰지 않는다(korean-web-typesetting.md 4절 결론).
- **조판 화면이 기본이고 원문은 전환이다.** 기능 파일은 조판해 보여 주고 `[원문]` 단추로 고정폭 편집기로 바꾼다. 어휘(33줄, 86칸)와 범위(8줄, 67칸)는 짧고 표가 없으므로 고정폭 원문을 그 자리에서 고친다(book-like-interactive-precedents.md 3절 판단). **조판은 원문의 글자를 하나도 바꾸지 않는다.** 글꼴, 줄바꿈, 배치만 바꾼다. 표준형 포매터가 프로토타입에 없기 때문에(curriculum.md 1절 끝) 화면이 글자를 고치기 시작하면 원문과 조판이 갈라진다.
- **165칸 lifecycle 표.** 조판 화면에서는 가로 괘선만 쓰는 책의 표로 바꾼다. `in` 열을 없애고 상태별 묶음 머리("Cancelled — 머물 수 있음")로 올린다(guide-human.md:91 "상태별로 묶어 읽습니다"). 열은 `#`, on, when, next, emits 다섯이다. 네 가지 끝은 활자로 구분한다: 전이는 정체, `ignored` 는 기울임, `impossible since A1, T1, I4` 는 근거 번호를 해당 문장으로 가는 위첨자 링크로, `handled by RefundOrder` 는 화살표와 기능 이름, 빈칸은 점선 빈 행과 삽입표. 원문 보기에서는 판면을 깨고 화면 폭(최대 1400px)까지 넓힌 블록 안에서만 가로로 민다(14px 고정폭에서 165칸 = 1,155px: korean-web-typesetting.md 8절).
- **살아 있는 곳의 신호는 하나.** 방주와 번호 옆의 `▸`. 편집 가능한 블록은 상자 없이 위아래 1px 괘선과 여백의 줄 번호(Eloquent JavaScript 방식: book-like-interactive-precedents.md 1절).
- **이름 풀이.** 진술 속 정의 이름(`bookable`)에 올리면 어휘의 정의가 방주에 낱말 풀이로 뜬다(guide-human.md:27 "모르는 이름이 나오면 어휘 파일에서 찾습니다").

**조판 규칙** (korean-web-typesetting.md 8절 1안).

| 항목 | 값 | 근거·주의 |
| --- | --- | --- |
| 한글 본문 | Noto Serif KR 가변, Fontsource 조각 자체 호스팅 | OFL, RFN 없음. 저장소 문서에 필요한 24조각 946KB (1절 표). 어두운 지면에서 굵기 350 으로 낮추려고 가변 |
| 라틴 | Source Serif 4 를 앞에, `size-adjust` 약 108% | 정적 400 이 47.6KB. 식별자용 이탤릭 한 벌을 더한다(크기 가정: 50KB 안팎) |
| 진술의 활자 | 고정 낱말(`for every`, `at most`)은 정체, 이름(상태·사건·정의·필드)은 이탤릭 | `font-synthesis: none` 으로 한글에 가짜 기울임이 생기지 않게 한다 |
| 고정폭 | D2Coding 서브셋 한 파일 약 349KB, 14px | 한글 1 = 영문 2 가 README 에 명시된 유일한 후보(2절 표). RFN 이 있어 직접 만든 서브셋은 다른 이름으로 실어야 한다(1절). 채택 전에 라이선스 원문 확인 |
| 크기와 행간 | 본문 18px/1.8, 표 16px/1.5, 고정폭 14px/1.5 | 8절 |
| 산문 단 | 34em(약 35자), 들여쓰기 1em, 문단 사이 0 | WCAG 의 CJK 40자 이하 |
| 정렬 | 레슨 산문만 양끝맞춤(`word-break: normal`). 진술·표·방주·의뢰문은 왼쪽 맞춤 + `keep-all` | 두 보고서가 갈린다(korean-web-typesetting.md 3절은 양끝, book-like-interactive-precedents.md 5절 3번은 왼쪽). 읽기 설정에 끄는 스위치를 둔다(WCAG 1.4.8). 40em 이하에서는 끈다 |
| 색 | 먹 `#1f1b16` / 미색 `#faf7f0`(16.0:1), 별색 주홍 `#a32e1b`(6.62:1) 하나, 괘선 `#8a8378` | 5절. 오류·약화·충돌·빈칸만 별색. "오류", "통과", "참고", "충돌", "약화" 낱말을 항상 같이 적어 색에만 기대지 않는다 |
| 어두운 지면 | `#e6e0d4` / `#1b1a17`, 별색 `#e8846f` | 5절 |
| 쓰지 않는 것 | 종이 질감, 책장 그림자, 드롭 캡, 줄무늬 표, 세로 괘선 | book-like-interactive-precedents.md 5절 5번, 4절 |

글꼴 합계 약 1.4MB 를 먼저 받고 Pyodide 6.2MB 는 첫 그리기 뒤에 받는다(korean-web-typesetting.md 6절 순서).

**여덟 종류의 검사 결과가 놓이는 자리.**

| # | 결과 | 명령 | 자리와 모양 |
| --- | --- | --- | --- |
| 1 | 해석 오류 (`오류: …`, 종료 2) | 전부 | 원문 보기로 바꾸고 그 줄 여백에 별색 표와 방주 한 문장. 조판 화면은 마지막으로 해석된 판을 흐리게 남긴다 |
| 2 | 닫힘 문제 (빈칸, 겹침, 조건의 짝, 절 누락, `if broken` 누락) | check [1/4] | 표의 해당 상태 묶음 안. 빈칸은 점선 빈 행 + 삽입표, 방주에 메시지 원문. 그림 1 의 격자에서 그 칸이 빈 상자 |
| 3 | 탐색 문제와 반례 (불변식 깨짐, impossible 도달, 타이머, 공허함) | check [2/4] | 해당 문장·행의 방주에 메시지, 바로 아래에 괘선을 붙여 들여쓴 "반례" 예문. 상태 상한은 면주에 |
| 4 | 행별 시나리오 | check [3/4] | 각 행 방주의 `▸ 예문`. 펼치면 행 아래 번호 예문(번호 = 행 번호). 최장 204칸짜리 줄은 `→` 와 쉼표에서 줄바꿈 |
| 5 | 예시의 통과·충돌 | check [4/4] | `examples` 절을 "문답 기록"으로 조판하고 왼쪽에 `통과`/`충돌` |
| 6 | 판별 질문 | questions | 진술 뒤 "문답" 절. 지문(시나리오와 개체 내용), 현재 진술과 변이의 결과를 나란히, 같은 크기의 단추 셋. 배제된 변이와 이미 답한 변이는 끝의 작은 글자 목록 |
| 7 | 의미 diff | diff (판 사이에 자동) | 면주 바로 아래 "교정 내역". 동작의 차이, 보증의 변화(`약화` 는 별색), 예시와의 충돌, 판정 |
| 8 | 증거와 신뢰 목록 | audit | 신뢰 목록은 문답 뒤 "후기"에 본문 크기로(guide-human.md:115 가 반드시 읽으라고 한 목록이라 부록으로 밀지 않는다). 증거 장부는 부록 다의 괘선 표. 문장 옆 방주에는 `requires` 낱말과 충족/미달만 |

레슨에서만 나오는 둘: `test` 의 불일치는 "대조 기록" 세 줄(시나리오 / 진술이 요구하는 것 / 구현이 한 것), `monitor` 의 발견은 로그 줄에 붙는 방주.

**좁은 화면(640px 미만).** 한 단. 방주는 `▸ 주 2` 로 접혔다가 그 줄 아래에서 펴진다. 표는 블록 안에서만 가로로 민다. 고리는 글 입력과 단추만 쓰므로 전화기에서도 돈다. 원문 편집은 "좁은 화면에서는 권하지 않습니다"라는 안내와 함께 열어 둔다. 모바일에서의 Pyodide 동작과 메모리는 미확인이다(tech-research.md 끝). 엔진이 뜨지 않으면 빌드 때 계산한 결과만 보이는 읽기 전용이 된다.

## 4. 엔진

- **어디서.** 모듈 웹 워커 하나가 `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs` 를 읽는다(tech-research.md 1c, 1f절). 교차 출처 격리 헤더는 쓰지 않는다(실측(과제): `crossOriginIsolated=false` 에서 동작). 워커 초기화 때 `sys.dont_write_bytecode = True` 를 건다(바이트코드 캐시가 옛 코드를 쓰게 하는 경우: api-surface.md 6절. Pyodide 의 기본값은 미확인).
- **싣기.** 빌드가 `goethe-lang/prototype/goethe.py` 를 해시가 붙은 정적 자산으로 복사한다(8절). 워커가 그것을 받아 `/engine/goethe.py` 에 쓰고 `pyodide.pyimport("goethe")` 한다(import 0.3초: 실측(과제)).
- **부르기.** 2단계 뒤에는 `goethe.run(argv) -> dict` 를 부른다(api-surface.md 3.2절의 입구). 워커 요청은 `{id, dir, files: {이름: 글}, argv, maxStates, timeoutMs}`, 응답은 `{id, ms, result, text}` 다. `text` 는 같은 결과를 `print_X(res)` 로 찍은 CLI 와 글자까지 같은 출력이고, "터미널 출력 보기"와 AI 에게 돌려주는 도구 결과에 쓴다. 1단계(검사기 무수정)에서는 `sys.argv` 를 바꿔 `goethe.main()` 을 `redirect_stdout` 안에서 부르고 `SystemExit` 와 모든 예외를 잡는다(아홉 명령의 출력이 바이트까지 같고, 예외 뒤에도 인스턴스가 산다: 실측(과제)).
- **결과 형식.** api-surface.md 3.1절의 `check/test/questions/diff/monitor/audit` 형태에 셋을 더한다: `parsed`(행과 문장의 구조), `warnings`, 질문마다 `answer_example`(5절 N1~N3). TypeScript 타입은 `src/engine/types.ts` 한 곳에 둔다.
- **오류와 줄.** 해석 오류는 `error.line`, 문제는 `Problem.ref` 와 `line` 으로 온다(시제품에서 S01 → 4, T01 → 22, 빈칸 → lifecycle 머리 줄 18: api-surface.md 4절). 조판 화면은 줄이 아니라 `ref`(행 번호, 문장 번호, 칸)에 방주를 묶고, 원문 보기는 줄에 묶는다. 이어 쓴 줄의 정확한 귀속과 어휘·범위 파일의 줄은 없다(같은 절 "더 필요한 것" 1~3). 그 경우 방주는 문장 시작 줄에 붙고 "이 문장 어딘가"라고 적는다. `GoetheError` 가 아닌 예외는 입구에서 `{exit: 3, error: {kind: "internal", …}}` 로 바꾼다.
- **실행 순서.** check 는 편집이 400ms 멈추면 돈다. questions 는 check 가 종료 0 일 때만 돈다(통과하지 못한 진술에 `질문 0개` 라고 답하기 때문: curriculum.md 5.3절). diff 의 동치 여부는 종료 코드가 아니라 `changed` 로 본다(같은 보고서 2.1절).
- **취소와 상한.** 탐색에 취소 지점이 없으므로(api-surface.md 5절) 바깥에서 끊는다. 요청은 "가장 최근 것만 대기"(Gleam Tour 방식: tech-research.md 4절 2번)이고, 시간을 넘기면 `worker.terminate()` 뒤 새 워커를 띄워 파일을 다시 쓴다(약 1.0초: tech-research.md 1d절).

| 명령 | 예시 크기 실측(과제) | 웹 기본 `--max-states` | 시간 초과 |
| --- | --- | --- | --- |
| check | 120ms (첫 회 610ms) | 20,000 | 8초 |
| questions | 410ms | 20,000 | 20초 |
| diff | 220ms | 20,000 | 12초 |
| test (레슨 전용) | 970ms | 20,000 | 15초 |
| monitor, audit | 3~4ms | 해당 없음 | 3초 |

  20,000 의 근거: 상태 12,760개에 check 1.8초·questions 5.6초(실측(과제))이니 20,000개는 약 2.8초·8.8초다(가정: 선형). 수신 사건의 횟수를 세는 불변식 하나가 만드는 87,200 상태(check 10초)는 약 2초 만에 상한에서 끊긴다. `goethe.py` 의 기본값 200,000(goethe.py:879)은 바꾸지 않고 인자로만 넘긴다. 상한에 걸리면 검사기는 `탐색이 상태 상한 N개에 걸려 끝나지 않았습니다. 범위를 줄이거나 --max-states 를 늘려야 합니다`(goethe.py:882-884)라고 실패 처리한다. 방주가 이 CLI 낱말을 화면의 선택지로 바꿔 준다: "범위의 개체를 줄이시거나 [상한을 200,000으로 올려 다시 검사](1분쯤 걸릴 수 있습니다)". 200,000 은 네이티브에서도 58초·134MB 였다(api-surface.md 5절).
- **폴더와 장부의 수명.** 교정쇄마다 `/w/<교정쇄 id>/` 하나. 어휘를 폴더의 모든 `.goethe` 첫 줄에서 찾고(goethe.py:580-588) 장부가 폴더당 하나에 기능 이름으로 묶이기 때문이다(goethe.py:1035-1036, api-surface.md 6절 P6). 장부 `.goethe-evidence.json` 은 MEMFS 에만 두고 저장하지 않는다. 워커가 다시 뜨면 check 한 번(120ms)으로 `checked` 증거가 다시 생기고, 증거는 어차피 진술 해시에 묶여 있다(goethe.py:1052-1062). 레슨은 `/w/lesson-<번호>/` 를 쓰고 시작할 때 장부를 지운다(레슨 11 은 미달 8 → 5 → 2 → 0 을 보여야 한다: curriculum.md 3절). 새 초안은 항상 `unapproved` 라 `audit` 가 종료 1 이고, `tested`·`monitored` 는 브라우저에서 채울 수 없다. 부록 다는 이것을 실패로 그리지 않고 "여기서 채울 수 없는 증거: tested(구현 필요), monitored(운영 로그 필요)"로 나눠 적는다.
- **판 사이의 diff.** 직전 판을 같은 폴더에 `_prev.goethe` 로 써 두고 `diff _prev.goethe <기능>` 을 부른다(첫 줄이 `feature` 라 어휘 찾기에 걸리지 않고, diff 는 장부를 쓰지 않는다). diff 는 새 진술의 어휘와 범위를 버리고 옛것으로 양쪽을 돌리므로(goethe.py:1345) **어휘나 범위가 바뀐 판 사이에는 diff 를 내지 않고** "어휘 또는 범위가 바뀌어 이전 판과 동작을 비교할 수 없습니다. 증거는 모두 무효입니다"라고 적는다.
- **구현 적재의 격리.** 작업실은 사용자 파이썬을 실행하지 않는다. 레슨 10·11 의 `test` 는 내장 `order_service.py`·`order_service_buggy.py` 만 쓴다. `--impl` 로 직접 준 파일은 호출마다 새로 읽히지만(실측(과제)) buggy 가 import 하는 `order_service` 는 `sys.modules` 에 남는다(api-surface.md 6절 P3). 그래서 호출이 끝날 때마다 `__file__` 이 `/w/` 아래인 모듈을 `sys.modules` 에서 지우고 `sys.path` 를 처음 값으로 되돌린다(같은 절 6번 실험: 지운 뒤 "새 프로세스와 같음").
- **AI 의 도구로서.** AI 초안 고리의 `check`·`questions` 도구 호출도 같은 워커가 받는다. 돌려주는 것은 `text`(4KB 이하일 때)와 문제 목록의 요약이다.

## 5. goethe-lang 에 요구하는 변경

| # | 변경 | 구분 | 크기 근거 | 하지 않고 버티는 방법과 그 대가 |
| --- | --- | --- | --- | --- |
| M1 | 계산과 출력의 분리, `run(argv) -> dict`, `--json` | 필수 (2단계) | +407/−229 실측. demo 출력 동일, 테스트 15개 통과 (api-surface.md 3.2절) | stdout 을 JS 정규식으로 읽는다. 존댓말 개정 커밋 하나가 goethe.py 114줄과 demo_output 58줄을 바꾼 전례(curriculum.md 6절)대로 메시지가 바뀔 때마다 화면이 깨진다 |
| M2 | 줄 번호와 `ref` | 필수 (2단계) | +153/−61 실측 (같은 절) | 메시지 안의 `lifecycle #3`, `[I5]` 를 정규식으로 뽑는다. 조판 화면의 방주는 되지만 해석 오류에 자리가 없어 원문 보기가 "어딘가 틀렸습니다"가 된다 |
| M3 | 단계 A: 대상 엔티티, 모음, 조건 칸의 변수, 범위 레코드, 정적 필드를 어휘에서 읽기 | 필수 (2단계) | +67/−38 실측. 테스트 15개 통과, demo 213줄 동일, 회의실 예약이 다섯 명령에서 동작 (domain-envelope.md 3절) | 모든 틀이 `entity Order` 를 쓰게 하고 화면에서만 이름을 바꿔 보여 준다. 원문과 내려받은 파일에 `Order` 가 남고, AI 프롬프트가 "문서를 Order 라고 적어라"는 왜곡을 지시하게 된다 |
| M4 | 입구에서 모든 예외를 구조화된 오류로 + 흔한 자리의 메시지 (첫 줄 594, 없는 개체 이름 727·688, 범위 줄 326·329) | 필수 (2단계) | 97종 중 36종이 Traceback, 빈 편집기가 곧 `AttributeError` (api-surface.md 5절). 줄 수는 재지 않았다. 가정: 입구 10줄 + 자리마다 2~4줄 × 10곳 | 워커의 파이썬 껍데기에서 잡는다(예외 뒤 인스턴스가 사는 것은 실측). 메시지가 페이지에만 살아 CLI 는 여전히 Traceback 이고 결정 #16(검사기 출력은 존댓말)의 관리 밖에 놓인다 |
| M5 | 일반화 뒤 남는 주문 낱말: "주문 N개, 재고 M종"(1073-1074), "[r1 의 주문 내용: ]"(1313-1315), "(주문 …)"(942), 고정된 D1 문구(1208) | 필수 (2단계) | 10~15줄 **추정** (domain-envelope.md 3절 단계 B 표). 조건: 엔티티가 Order/Stock 이면 지금 문구 그대로 두어 `demo_output.txt` 를 바꾸지 않는다(가정: 분기로 가능, 미실측) | 화면은 JSON 의 수만 쓰고 문구를 스스로 만든다. "터미널 출력 보기"와 AI 가 받는 텍스트에는 "주문 3개, 재고 0종"이 남는다(재실행에서 그대로 나왔다) |
| M6 | 새 도메인의 회귀 기준: 회의실 예약, 문서 승인, 좌석 예약 예시와 테스트 | 필수 (2단계) | "새 도메인에서 일반화가 옳은지 알려 주는 기준은 저장소에 없다" (domain-envelope.md 3절 판단). 가정: 예시 3벌 + 테스트 6~9개 | 없음. 이것 없이 M3 을 넣으면 틀의 견본이 조용히 깨져도 모른다 |
| M7 | 문서 갱신: guide-ai.md:263 과 5절 문법 표, guide-human.md:257, goethe-lang/README.md:210, decisions.md:91 의 "주문과 재고뿐" | 필수 (2단계) | 네 군데 + 문법 표 | guide-ai 를 프롬프트로 쓰므로 고치지 않으면 AI 가 새 엔티티를 거부하거나 알린다(guide-ai.md:263 의 지시) |
| N1 | `parsed`: 행(번호, in, on, when, next, emits, 끝의 종류, 줄)과 문장(번호, 본문, 딸린 절, 줄) 내보내기 | 필요 (3단계) | 시제품에 없음 (api-surface.md 3.1절). 가정 30~50줄 | JS 가 원문을 줄 단위로 다시 쪼갠다(`strip("|").split("|")`: goethe.py:502 만 흉내). 표시 전용이라 위험은 낮으나 해석 규칙이 두 곳에 산다 |
| N2 | questions 의 열린 질문마다 답을 기록할 예시 문안 `answer_example` | 필요 (4단계) | 가정 20~30줄. "답을 기록하는 대화형 절차가 없습니다"(guide-human.md:145)의 검사기 쪽 절반 | 페이지가 `current` 결과에서 `<개체>.state equals <상태> and count of <사건>(<개체>) equals <n>` 을 조립하고 check 로 확인한다(이 꼴이 변이를 배제하는 것은 두 도메인에서 재실행으로 확인) |
| N3 | 조용히 통과하는 것의 `주의`: 없는 사건의 `count of`(c15), 예시의 사건 오타와 인자 둘(ce4, r2), 번호 중복(T06, N01), 문장 안의 `--`(W09), 횟수 3 이상과의 비교(c6b, h3b), `next` 칸의 없는 상태(a5b) | 필요 (4단계) | 60~100줄 **추정** (domain-envelope.md 3절 단계 B 표의 정적 검증) | 페이지 쪽 사전 검사로 같은 것을 다시 구현한다. AI 초안이 주 입력인 화면에서 "조용한 통과"는 가장 위험하다 |
| L1 | 변하는 필드와 일반 효과, 구현 접점과 로그 키, `per line` 일반화 | 나중 | 40~60 + 30~50 + 20~30줄 **추정**, 기존 테스트를 깰 수 있는 유일한 지점 (같은 표) | 틀 3 이 `Stock`, `on_hand`, `reserved`, `lines`, `per line` 을 고정 낱말로 쓴다 |
| L2 | 열 위치, 이어 쓴 줄의 귀속, 어휘·범위 파일의 줄, 종류 코드, 여러 오류 한꺼번에, 탐색의 진행률과 취소 지점 | 나중 | api-surface.md 7절 "나중에 해도 되는 변경" | 방주가 문장 시작 줄에 붙고 힌트가 메시지 조각에 묶인다 |
| L3 | 순환 타이머, 세 갈래 조건, `or`, 다인자 사건, 둘째 생애 주기, 횟수 포화 | 일정 밖 | 언어 결정이 먼저 (domain-envelope.md 3절 단계 C) | 틀의 "쓸 수 없는 것" 목록으로 알린다 |

> **덧붙임 (2026-12-25, PG-21).** 위 표는 2026-11-22의 기록이고 그대로 둔다. M5가 든 넷 가운데 지금의 검사기에 남은 것은 `questions`의 "주문 내용" 하나다. 첫 줄은 "대상의 인스턴스 N개"로 적고, 나머지 둘의 문구는 없어졌다. N3에서 없는 사건, 번호 중복, `next` 칸의 없는 상태는 읽을 때의 오류가 되었고 횟수 비교에는 `주의`가 붙는다. L3에서 세 갈래 조건과 `either … or …`는 지금 받는다.

주의 둘. (가) M1+M2 와 M3 의 시제품은 **서로 독립으로, 스크래치패드에서** 만들어졌다. `parse_feature` 에서 겹치고(M2 는 439-577 전체, M3 은 494 뒤), 스크래치패드는 재부팅으로 지워질 수 있다(api-surface.md 머리말). 2단계 공수에 병합과 재작성 가능성을 넣었다. (나) M1 로 Traceback 12건의 부분 출력이 사라지고(api-surface.md 3.2절), M3 으로 범위 파일의 `order d1: -` 가 오류가 된다(domain-envelope.md 3절). 둘 다 `decisions.md` 에 적을 동작 변경이다.

## 6. 레슨

**형식.** 레슨 하나는 폴더 하나, 파일 둘이다(Gleam Tour 의 `lessonNN_이름/{code.gleam, en.html}` 구조: tech-research.md 4절 3번).

- 데이터인 것: `lesson.yaml`(시작 파일과 치환, 단계, 실행할 명령, 판정 규칙, 실수별 힌트, 정답 대조 문항, 해답, 자기 검사)과 `ko.md`(존댓말 본문). 시작 파일은 모두 `goethe-lang/prototype` 의 원본에 치환 1~3곳이다(16개 초안이 그렇게 만들어졌다: curriculum.md 6절). 서장과 종장은 녹화된 초안을 데이터로 가진다.
- 코드인 것: 실행기(파일을 폴더에 쓰고 명령을 워커에 보낸다), 판정 규칙 해석기, 조판기. 레슨마다의 코드는 없다.
- 판정은 출력 문자열이 아니라 **결과 JSON** 에 건다. 종류 코드가 아직 없어(api-surface.md 3.1절) 힌트의 조건은 `message_has` 로 메시지 조각에 묶인다. 이 약점은 `conformance` 가 CI 에서 잡는다.
- 본문에 싣는 도구 출력은 손으로 적지 않는다. `{{출력 check place_order.goethe}}` 자리를 빌드가 실제 실행 결과로 채운다(결정 #16. README 와 안내서의 인용이 실제 출력과 달라진 전례: curriculum.md 2.3절).

**스키마 예시: 레슨 4 전체.**

```yaml
# lessons/04-closure/lesson.yaml
id: 04-closure
number: 4
title: "닫힘: 빈칸 채우기"
kind: fix                      # read | fix | write
concepts: [10, 11]             # curriculum.md 1절의 개념 번호
frame: order-intake
budget: {max_states: 20000, timeout_ms: 8000}

files:                          # from 은 goethe-lang/prototype 의 파일 이름
  commerce.goethe:    {from: commerce.goethe,                 role: vocabulary, editable: false}
  small.world:        {from: small.world,                     role: world,      editable: false}
  place_order.goethe: {from: place_order_missing_row.goethe,  role: feature,    editable: true}
  _answer.goethe:     {from: place_order.goethe,              role: reference,  hidden: true}

steps:
  - id: read
    prose: "#읽기"              # ko.md 의 절
    run: [[check, place_order.goethe]]
    quiz:
      - id: q1
        ask: "검사기가 내민 시나리오의 마지막 사건이 도착하는 순간, 주문 o1 은 어느 상태에 있습니까?"
        options: [Draft, AwaitingPayment, Paid, Cancelled]
        answer: Cancelled
        explain: "Submit(o1) 뒤에 Cancel(o1) 이 왔으므로 6행에 따라 Cancelled 입니다."
      - id: q2
        ask: "이 칸을 ignored 로 채우면 어느 불변식이 깨집니까?"
        options: [I1, I2, I3, I4, I5]
        answer: I5
        explain: "I5 는 취소된 주문의 환불 요청 횟수가 승인 횟수와 같아야 한다고 말합니다."
    pass: {quiz: all}

  - id: fill
    prose: "#채우기"
    run:
      - [check, place_order.goethe]
      - [diff, _answer.goethe, place_order.goethe]
    pass:
      all:
        - {of: check, path: exit,    equals: 0}
        - {of: diff,  path: changed, equals: false}      # 출력의 "판정: 동치"
    hints:                       # 위에서부터 처음 맞는 것 하나만 방주에 보여 줍니다
      - id: cells
        when: {of: check, path: exit, equals: 2, message_has: "칸 수가 맞지 않습니다"}
        say: "전이를 적는 행은 여섯 칸입니다. ignored, impossible since, handled by 로 끝나는 행만 네 칸입니다."
      - id: overlap
        when: {of: check, problem: {in: closure, message_has: "겹침"}}
        say: "한 칸에는 끝이 하나만 올 수 있습니다. 12행의 사건 목록에도 PaymentApproved 를 넣으셨는지 보십시오."
      - id: impossible
        when: {of: check, problem: {in: exploration, message_has: "impossible 이라고 했지만 도달할 수 있습니다"}}
        say: "검사기가 이 칸에 도달하는 시나리오를 찾았습니다. 방주의 반례를 읽고 실제로 일어날 일을 행으로 적으십시오."
      - id: ignored
        when:
          all:
            - {of: check, problem: {in: closure, message_has: "RefundRequested"}}
            - {of: check, example: {id: E2, ok: false}}
        say: "ignored 로 채우면 환불 요청을 내보내는 행이 없어집니다. 사람이 이전에 답한 예시 E2 와도 충돌합니다."
      - id: next-typo
        when:
          all:
            - {of: check, problem: {in: exploration, message_has: "빈칸에 도달"}}
            - {of: check, no_problem: {in: closure, message_has: "빈칸:"}}
        say: "닫힘 검사는 next 칸의 상태 이름을 보지 않습니다. 다음 상태의 철자를 어휘와 맞춰 보십시오."
      - id: not-equivalent
        when: {all: [{of: check, path: exit, equals: 0}, {of: diff, path: changed, equals: true}]}
        say: "검사는 통과했지만 기준 진술과 동작이 다릅니다. 교정 내역의 '동작의 차이'에 나온 시나리오를 읽어 보십시오."
    reveal:                      # 해답 보기
      insert_after_line_matching: '^  \| 10 '
      text: "  | 11 | Cancelled       | PaymentApproved                                  | always                   | Cancelled       | RefundRequested                          |"

conformance:                     # CI 가 Node 위의 Pyodide 로 돌립니다
  - {name: 시작 상태, step: fill, expect: fail}
  - {name: 해답, step: fill, apply: reveal, expect: pass}
  - name: ignored 로 채움
    step: fill
    insert_after_line_matching: '^  \| 10 '
    text: "  | 11 | Cancelled       | PaymentApproved                                  | ignored |"
    expect: {hint: ignored}
  - name: impossible 로 채움
    step: fill
    insert_after_line_matching: '^  \| 10 '
    text: "  | 11 | Cancelled       | PaymentApproved                                  | impossible since A1 |"
    expect: {hint: impossible}
```
힌트가 겨누는 실수와 메시지는 모두 사본에서 재현된 것이다(curriculum.md 3절 레슨 4 행: M1~M4, E, F). `ko.md` 는 `## 읽기`, `## 채우기` 두 절이고 각 절의 첫 문단이 면주의 "할 일" 한 문장이 된다.

**목차.**

| | 번호와 제목 | 유형 |
| --- | --- | --- |
| 서장 | 0. 한 바퀴: 의뢰에서 교료까지 | 고리 (녹화된 초안) |
| 1부 읽기 | 1. 파일 세 종류와 절 / 2. 단어의 정확한 뜻 / 3. 생애 주기 표 읽기 / 4. 닫힘: 빈칸 채우기 / 5. 네 가지 끝과 impossible / 6. 조건의 짝 | 읽기, 고쳐 쓰기 |
| 2부 지키기 | 7. 불변식 / 8. 가정과 if broken / 9. 타이머, resting, within | 읽기, 쓰기 |
| 3부 증거 | 10. 구현 대조와 로그 감시 / 11. 증거와 감사 | 읽기, 조작 |
| 4부 승인과 변경 | 12. 판별 질문과 examples / 13. 의미 diff / 14. 위임, 관할 밖, 기능의 경계 | 읽기, 쓰기 |
| 5부 사람이 쓰는 것 | 15. 범위의 영향 / 16. 어휘를 바꾸면 기능이 따라 바뀜 | 쓰기 |
| 종장 | 17. 내 생각으로 한 바퀴: 틀을 고르고 의뢰문 쓰기 | 고리 (채점 없음, 작업실로 이어짐) |

1~16 은 curriculum.md 3절의 16개 초안 그대로이며 성공 조건을 레슨마다 하나 이상 실행해 확인한 것들이다.

**채점.** 판정 규칙은 일곱 가지다: 종료 코드, 문제의 있음과 없음(단계와 메시지 조각), 예시의 통과 여부, 열린 질문의 수(`questions.open` 의 길이), 미달 건수(`audit.unmet`), 기준 해답과의 동치(`diff.changed == false`), 정답 대조. 도구가 판정하지 못하는 일곱 가지(절의 순서, `handled by` 의 뜻, impossible 근거의 관련성, `resting` 의 확대, examples 의 삭제, 위임과 관할 밖의 분류, 여러 줄 주문: curriculum.md 3절 끝)는 정답 대조 문항으로만 다룬다. 잠금은 없고 건너뛸 수 있다(book-like-interactive-precedents.md 5절 7번). 레슨 7 의 함정(수신 사건의 횟수를 세는 불변식: 87,200 상태, check 10초)은 웹 상한 20,000 에서 약 2초 만에 끊기고 그 실패가 힌트가 된다.

## 7. 프로토타이핑

**v1 이 여는 범위: 세 틀.** 틀 하나는 견본 어휘, 견본 범위, 견본 기능, "쓸 수 있는 것과 없는 것" 카드로 이루어진다. 견본은 `goethe-lang/prototype/examples/` 에 두고 회귀 테스트가 지킨다(M6).

| 틀 | 견본 | 바꿀 수 있는 것 | 고정 낱말과 알려진 함정 |
| --- | --- | --- | --- |
| 주문 접수 변형 | `commerce.goethe` + `small.world` + `place_order.goethe` | 상태·사건·정의의 이름과 추가, 행, 불변식, 예시, 둘째 타이머와 기한 (domain-envelope.md 2절 a~e) | 재고를 넉넉히 잡으면 `[lifecycle #2] 공허함`(f3_plenty). 범위는 모든 행이 쓰이도록 골라야 한다 |
| 상태 기계 | 문서 승인(h1: 64 상태), 회의실 예약(4352 상태) | 대상 엔티티의 이름과 정적 필드, 읽기 전용 참조 엔티티 (단계 A) | 되돌아가는 생애 주기에는 타이머를 다시 걸 수 없다(h2: `타이머가 걸려 있지 않습니다`). 횟수는 3에서 포화해 거짓 통과(c6b)와 거짓 경보(h3b)를 만든다 |
| 수량 예약 | 좌석 예약(h4: 1120 상태) | 대상 엔티티의 이름, 상태, 사건 | `Stock`, `on_hand`, `reserved`, `lines`, `sku`, `quantity`, `per line` 은 그대로 써야 한다(단계 A 는 `Stock.reserved` 와 효과를 건드리지 않았다: domain-envelope.md 3절) |

**막는 범위.** 엔티티 둘의 생애 주기(r1), 타이머가 걸린 순환(h2), 한 칸의 세 갈래 조건(i3c), `or`·곱셈·`whenever`(c7), 식 안의 한글 이름(k1), 엔티티 둘을 가리키는 사건(r2), `Stock.reserved` 밖의 변하는 수(잔액, 사용 횟수), 실행 중 생기는 개체, `policy`, `proved`. 사용자 구현의 `test` 와 사용자 로그의 `monitor` 는 v1 작업실에 없다.

**한계를 알리는 다섯 자리.**
1. 틀 카드: 위 표의 "쓸 수 없는 것"을 틀을 고르는 자리에서 먼저 보인다.
2. AI 의 보고: 지침대로 한계에 걸린 요구를 억지로 맞추지 않고 알리게 하고(guide-ai.md:263), 그 목록을 의뢰문 바로 아래 "이 의뢰 가운데 지금 적을 수 없는 것"으로 싣는다.
3. 검사기의 `주의`(N3)를 방주에. 횟수 비교에는 "검사기는 횟수를 3까지만 셉니다. 이 문장의 통과는 믿을 수 없습니다".
4. 알려진 증상의 풀이: `타이머가 걸려 있지 않습니다` 와 같은 상태로 되돌아오는 시나리오가 함께 나오면 "되돌아가는 생애 주기는 지금 검사기가 다루지 못합니다(타이머가 개체마다 합쳐 한 번)".
5. 면주에 항상 `checked up to <범위>`. 범위 밖은 모른다는 것이 화면에서 사라지지 않게 한다(guide-human.md:99).

**AI 초안은 넣는다. 화면의 중심이다.** 실행 자리 셋의 비교:

| 자리 | 필요한 것 | 비용과 위험 | 판단 |
| --- | --- | --- | --- |
| 서버 함수 (주인의 키) | Vercel Function, 비밀 값, 속도 제한, 접근 통제 | 방문자가 쓰는 만큼 주인이 낸다. 사이트가 정적이 아니게 되고 의뢰문이 주인의 서버를 지난다. Hobby 는 비상업 한정(hosting.md 2.1절). 공식 문서가 기본으로 권하는 구조이긴 하다 | 만들지 않는다 |
| **사용자의 키, 브라우저에서 직접** | 키 입력란, 공식 TypeScript SDK 의 `dangerouslyAllowBrowser: true`(SDK 가 `anthropic-dangerous-direct-browser-access: true` 헤더를 보낸다), CSP | 비용은 키 주인이 낸다. 키가 페이지 안에 있다. 문서는 백엔드 경유를 기본으로 권하고, 브라우저 노출이 괜찮은 경우로 "신뢰하는 사용자의 내부 도구"와 "수명이 짧고 운영에 쓰지 않는 키로 하는 개발"을 든다. ZDR 이나 Compliance API 가 켜진 조직은 401 `CORS requests are not allowed for this Organization` 으로 막힌다 | **기본** |
| 없이 손으로 (붙여넣기 왕복) | 지침·틀·의뢰문을 묶어 복사하는 단추, 돌아온 진술을 붙이는 칸, 검사 결과를 다시 복사하는 단추 | 비용 0, 키 0. 왕복마다 사람 손이 가고 AI 가 검사기를 직접 부르지 못한다 | **항상 있는 대안** |

근거: 주인 혼자 쓰는 비공개 운영 단계(9절)는 문서가 든 "내부 도구" 경우에 정확히 든다. 공개 뒤에도 주인이 방문자의 비용을 대지 않으려면 사용자 키 방식이 어차피 필요하므로 장치를 하나만 만든다. 공개 단계의 사용자 키 방식은 문서가 든 두 경우에 딱 맞지는 않는다. 공개로 바꿀 때 다시 판단하고(13절 4번) 그때의 기본은 붙여넣기로 둔다.

**초안 고리의 구성.**
- 모델: 기본 `claude-opus-5-5`(100만 토큰당 입력 $4, 출력 $20, 캐시 읽기 $0.20). 설정에서 `claude-sonnet-5-5`($2/$10)나 `claude-haiku-5-5`($0.10/$0.50)로 바꿀 수 있다. 값은 claude-api 지침의 2026-11-03 표다. 비용 때문에 낮출지는 사용자가 정한다(13절 1번).
- 지침(정적, 캐시 표지를 끝에): `guide-ai.md` 개정본에서 구현과 test 단계(3절의 5~6번, 7절)를 뺀 것, 틀 카드, 기준 예시 세 파일의 전문. 지침은 참고 파일을 경로로만 가리키고 내용이 없기 때문이다(curriculum.md 5.1절).
- 사용자 메시지: 의뢰문, 지금의 어휘와 범위, (고칠 때) 지금 판과 사람의 답·교정 지시.
- 도구 셋(클라이언트 도구, `strict: true`, `tool_choice` 는 auto): `check(feature)`, `questions(feature)`, `submit(feature, report)`. 워커가 실행한다. `report` 는 guide-ai 9절의 구조다: AI 가 정한 칸, 확인받을 가정, 틀 밖의 요구, 어휘와 범위에 대한 제안.
- 한 번의 초안에 도구 호출 8회까지, 스트리밍. **화면에 싣는 진술은 마지막으로 check 가 종료 0 을 낸 글 그대로다.** `submit` 의 글이 검사한 것과 다르면 페이지가 다시 check 한다. 8회 안에 통과하지 못하면 마지막 시도를 "미통과 초안"으로 오류와 함께 싣는다.
- 페이지가 지키는 역할의 한계(guide-ai.md:19-28). AI 는 `examples` 를 쓰지 못한다: 이전 판과 글자가 다르면 그 판을 받지 않는다. `approved:` 는 항상 `unapproved` 로 되돌린다. 어휘와 범위는 도구 입력에 없고 제안으로만 온다. 가정은 방주의 `[가정 확정]` 을 사람이 눌러야 교료 조건이 된다(결정 #9).
- **모든 판 사이에 diff 를 자동으로 돌린다.** AI 가 검사를 통과하려고 진술을 약하게 고치는 것을 "교정 내역"에서 별색으로 보이기 위해서다. 불변식 삭제(`약화  I3 이(가) 삭제되었습니다`: 재실행), `requires` 낮춤, 기한을 `outside` 로 옮김은 diff 가 잡는다. diff 가 못 잡는 둘(`resting` 확대, examples 삭제: curriculum.md 5.3절)은 페이지가 두 판의 `resting:` 줄과 예시 번호를 직접 비교한다. 재실행에서 `resting` 에 Held 를 넣은 변경은 diff 에 나오지 않았다.
- 비용 어림(전부 가정, 1단계에서 `usage` 와 `count_tokens` 로 잰다): 정적 지침 약 27KB 를 1.2만 토큰, 한 번의 응답을 생각 포함 5천 토큰, 초안 하나에 모델 호출 4회로 두면 Opus 5.5 에서 캐시 쓰기 $0.06 + 캐시 읽기 $0.01 + 그 밖의 입력 $0.05 + 출력 $0.40 ≈ **$0.5**, Sonnet 5.5 약 $0.26, Haiku 5.5 약 $0.01. 방주에 판마다 실제 사용량을 적는다.
- 키: 기본은 메모리에만, 고르면 `sessionStorage`. 워커로 보내지 않고 `localStorage`·IndexedDB 에 쓰지 않는다. 화면이 권하는 것: 이 용도만의 워크스페이스 키, 만료 30일 이하, 워크스페이스 지출 한도. "의뢰문과 진술이 Anthropic API 로 전송됩니다"를 키 입력란 옆에 적는다.
- 내보내기: 세 파일을 내려받아 저장소에서 `python3 goethe.py check …` 로 잇는다. guide-ai 가 전제하는 셸 환경(curriculum.md 5.1절)으로 넘어가는 길이다.

## 8. 모듈 구조와 도구

```
goethe/
├── goethe-lang/prototype/
│   ├── goethe.py                       # 단일 원본
│   └── examples/{booking,approval,seats}/   # 틀의 견본. test_goethe.py 가 지킨다 (M6)
└── goethe-playground/
    ├── README.md                       # 존댓말 (결정 #16)
    ├── package.json  tsconfig.json  vite.config.ts  vercel.json  index.html
    ├── scripts/
    │   ├── sync-engine.mjs             # ../goethe-lang/prototype → src/generated/ (gitignore), sha256 기록
    │   ├── build-lessons.mjs           # lesson.yaml + ko.md → lessons.json, {{출력 …}} 채우기
    │   └── golden.mjs                  # Node 위 Pyodide 로 demo 9단계와 레슨 conformance
    ├── src/
    │   ├── engine/   worker.ts  client.ts  shim.py  types.ts
    │   ├── sheet/    model.ts  store.ts(localStorage)  revise.ts(판, 자동 diff, 약화 감시)
    │   ├── typeset/  feature.tsx  lifecycle-table.tsx  statement.tsx  margin.tsx  grid.tsx  qa.tsx  ledger.tsx  colophon.tsx
    │   ├── drafter/  index.ts  byok.ts  paste.ts  recorded.ts  prompt.ts  tools.ts
    │   ├── frames/   order-intake.yaml  state-machine.yaml  quantity-hold.yaml
    │   ├── lessons/  runner.ts  predicates.ts
    │   ├── editor/   raw.ts(CodeMirror 6, 지연 적재)  goethe-stream.ts  inplace.ts
    │   └── styles/   book.css  sheet.css  fonts.css
    ├── lessons/      00-one-loop/ … 17-your-own/   (lesson.yaml, ko.md)
    ├── public/fonts/
    └── tests/        golden/  conformance.test.ts  typeset.test.ts  e2e/loop.spec.ts
```

- **빌드 도구: Vite 8.3.8 + TypeScript 7.0.2 + Preact.** 이 앱에만 해당하는 이유 넷. (1) CodeMirror 6 은 여러 패키지라 묶어야 한다(tech-research.md 2b절). (2) 워커를 `new Worker(new URL("./worker.ts", import.meta.url), {type: "module"})` 로 묶는다(hosting.md 3.3절). (3) 결과 JSON 의 타입이 검사기와 화면 사이의 계약이다. Vite 는 타입 검사를 하지 않으므로 CI 에서 `tsc --noEmit` 을 따로 돌린다(같은 절). (4) goethe.py 사본에 해시 이름을 붙여 낡은 캐시를 피한다(hosting.md 4.2절 D②). Preact 는 판·방주·문답처럼 파생 상태가 많은 화면이라 고른 것이고 버전은 조사되지 않았다(가정, 채택 때 확인). 편집기의 언어 모드는 빌드 도구가 필요 없는 StreamLanguage 다(tech-research.md 2a절). Astro 나 Starlight 는 쓰지 않는다. 산문은 18편뿐이고 앱은 상태가 있는 한 면이다.
- **Node.** 이 기기의 Node 23.1.0 은 EOL 이고 vitest 5.1.1 의 engines 를 벗어난다(hosting.md 3.1절). Node 24 LTS 로 바꾸는 일이 1단계의 첫 작업이다.
- **goethe.py 의 단일 원본.** `sync-engine.mjs` 가 `predev`·`prebuild` 에서 원본과 예시를 `src/generated/` 로 복사하고, Vite 가 `?url` 로 가져와 해시 이름을 붙인다. 사본은 `.gitignore` 에 넣는다. 루트 밖 파일의 `?raw` import 는 실험되지 않아(hosting.md 4.2절 C②) 쓰지 않는다. Vercel 의 "Include files outside the root directory"는 켜진 기본값을 유지해야 한다(hosting.md 2.1절).
- **테스트와 CI** (GitHub Actions 워크플로 하나).
  1. `core`: Python 3.9, 3.13, 3.14 에서 `python -m unittest test_goethe`(기존 15 + 새 도메인)와 `sh run_demo.sh | diff - demo_output.txt`.
  2. `web`: Node 24. sync → `tsc --noEmit` → vitest. npm 의 `pyodide@314.0.8` 로 Node 에서 엔진을 띄워(hosting.md 4.3절) demo 아홉 명령의 `text` 를 `demo_output.txt` 의 블록과 대조하고, 모든 레슨의 `conformance` 를 돌리고, 조판 스냅숏을 비교한다. 초안 작성자는 녹화된 응답으로만 시험한다(CI 에 키 없음).
  3. `e2e`: Playwright 1.65.1 로 빌드 결과에서 서장을 끝까지.
  비공개 저장소의 무료 한도 $12(리눅스 2코어 2,000분 상당)로 충분하다(hosting.md 4.4절).

## 9. 배포와 공개 범위

- **호스트: Vercel Hobby**, GitHub 연동, Root Directory = `goethe-playground`. 비공개 저장소를 무료로 연동 배포한다고 문서가 명시한 곳이 이것뿐이다(hosting.md 6절 1번). 전제는 저장소가 개인 계정 소유라는 것인데 미확인이다(hosting.md 1.1절). 조직 소유면 Hobby 로는 안 되고 Cloudflare Pages(비공개 저장소 명시 미확인)로 간다. Pyodide 는 jsDelivr 에서 받아 Vercel 의 100GB 에 잡히지 않게 한다(hosting.md 3.3절). `goethe-lang/` 만 바뀐 커밋이 재배포를 일으키는지는 미확인이므로(hosting.md 2.1절) CI 의 `web` 이 사본과 원본의 해시를 대조한다.
- **두 단계로 연다.** 1~6단계는 Vercel Authentication(Hobby 에 포함: hosting.md 2.1절)을 켠 주인 전용이다. 검사기 소스가 밖으로 나가지 않으므로 라이선스 문제가 뒤로 밀리고, 브라우저의 키도 문서가 말한 내부 도구의 경우가 된다. 7단계에서 공개 여부를 정한다.
- **비공개 저장소와 공개 사이트의 긴장.** 사이트를 여는 순간 goethe.py 와 예시와 레슨이 방문자에게 나간다(hosting.md 4.2절 공통). 라이선스는 미정이고(README.md:22-24), 비공개는 사용자의 요구가 아니라 기본값이었다(decisions.md:53). 공개의 선행 조건: 라이선스 결정, 판권면의 글꼴 고지(OFL), Hobby 의 비상업 조건 확인, 사용자 키 방식의 재판단.
- **응답 헤더** (`vercel.json`): CSP 의 `connect-src` 를 자기 출처, `cdn.jsdelivr.net`, `api.anthropic.com` 으로 좁힌다. Pyodide 가 이 CSP(`wasm-unsafe-eval` 포함) 아래에서 도는지는 확인된 적이 없다. 1단계에서 확인하고, 안 되면 `script-src` 를 넓힌다.
- **공유 링크는 v1 에 없다.** 7단계에서 URL 해시 + `CompressionStream("deflate-raw")` + base64url 로 넣되, 세 파일 묶음이 2,242자로 2,000자 선(Discord, Firefox 방문 기록)을 넘으므로(hosting.md 5.1~5.2절) "틀 id + 바뀐 파일만"(약 1,451자)으로 싣는다. 링크로 열린 교정쇄는 AI 호출도 코드 실행도 자동으로 하지 않는다.

## 10. 단계별 계획

합계 53일(1인). 1~3단계가 26일이고, 책처럼 보이는 화면은 3단계에서 처음 나온다.

| 단계 | 산출물 | 완료 조건 | 공수와 근거 |
| --- | --- | --- | --- |
| **1. 관통 조각** | `goethe-playground/` 골격, 최상위 README 의 모듈 표에 행 하나(README.md:7-9). **무수정** goethe.py 를 워커에서 실행. 의뢰문 칸, 초안 작성자(사용자 키 + 붙여넣기), `check` 도구 고리, 텍스트 출력을 그대로 보여 주는 임시 화면, 질문 블록의 단추 셋과 예시 덧붙이기. 틀은 주문 접수와 `entity Order` 를 쓰는 상태 기계(h1 방식). 비공개 배포 | (a) 배포된 화면에서 demo 아홉 명령의 텍스트가 `demo_output.txt` 의 블록과 같다. (b) **미리 적어 둔 의뢰문 6개**(틀마다 2개)에 대해 초안이 고침 3회 안에 check 종료 0 에 닿는 비율, 토큰, 비용, 걸린 시간을 기록한다. 문턱 4/6. 못 넘으면 3단계 전에 "틀의 견본을 AI 가 고쳐 쓰는" 방식으로 바꾼다. (c) 질문 하나에 답하면 다시 돌린 questions 의 `이미 답한 변이` 가 1 늘어난다. (d) CSP 아래에서 Pyodide 와 브라우저 직접 호출이 된다. 안 되면 원인을 기록한다 | 6일. 골격·Node 24·Vercel 1, 워커와 가상 파일·시간 초과 1.5(워커는 처음), SDK·도구 고리·지침 조립 2, 질문 단추 0.5, 의뢰문 6개 실험과 기록 1 |
| **2. 검사기** | goethe-lang 브랜치: M1~M7 | 기존 15개 + 새 도메인 6개 이상이 3.9 와 3.14 에서 통과. `sh run_demo.sh \| diff - demo_output.txt` 가 빈 출력. 잘못된 입력 97종 가운데 `run()` 밖으로 새는 예외 0건. `check reserve_room.goethe --json` 의 상태 수 4352. Node 위 Pyodide 에서 아홉 명령의 `text` 동일 | 8일. 1,602줄짜리 파일의 약 +630/−330 을 건드린다. JSON·줄 번호 다시 얹기 2, 단계 A 얹고 `parse_feature` 충돌 풀기 1.5, 예외와 메시지 1, 문구 분기 0.5, 예시 3벌과 테스트 1.5, 문서 1, 동작 변경 검토 0.5. 시제품이 지워졌으면 2일을 더한다 |
| **3. 교정쇄** | 조판된 진술(상태별 표, 문장, `ref` 에 묶인 방주), 격자 그림, 문답과 답의 기록, 판 목록·자동 diff·약화 감시, 어휘와 범위의 그 자리 편집, 원문 전환(CodeMirror + StreamLanguage), 글꼴, 색과 어두운 지면, 읽기 설정, 좁은 화면, N1, 서장(레슨 0) | (a) 1280px 에서 `place_order.goethe` 의 조판 화면에 가로 스크롤이 없다. 표의 실제 폭을 기록한다. (b) demo 의 1·2·5·6·9단계 결과가 3절 표의 자리에 놓인 스냅숏. (c) 11행이 빠진 진술에서 방주의 오류를 누르면 점선 빈 행으로 간다. (d) I5 를 지운 판에 `약화  I5 이(가) 삭제되었습니다` 가 별색으로, `resting` 확대가 페이지의 주의로 뜬다. (e) 키보드만으로 질문에 답할 수 있다. (f) 첫 방문의 글꼴 전송이 1.5MB 이하이고 첫 그리기가 Pyodide 보다 먼저다 | 12일. 조판 부품 4, 방주 배치와 접기 2(처음), 문답과 판 2, 편집기와 언어 모드 2(처음), 글꼴 서브셋·자체 호스팅·라이선스 확인 1.5(처음), 접근성과 설정 0.5 |
| **4. 틀과 한계** | 세 틀의 카드와 견본, N2·N3, 틀별 지침, "지금 적을 수 없는 것" 표시, 내보내기, 상한 올리기 | 세 견본이 화면에서 check 와 questions 를 통과한다. 막는 범위의 항목마다 시험 입력이 있고 화면이 그 항목의 풀이를 보여 준다(Traceback 이나 뭉뚱그린 오류가 아니다). `count of Submit(order) at most 3` 에 횟수 주의가 뜬다. 1단계의 의뢰문 6개를 다시 돌려 통과율이 1단계 이상이다 | 6일. 검사기의 주의 2, 답 문안 1, 틀 3벌과 카드 1.5, 지침과 보고 연결 1, 내보내기 0.5 |
| **5. 레슨 1~6** | 레슨 형식, 실행기, 판정 해석기, `{{출력}}` 빌드, 1부 여섯 편 | 여섯 편의 `conformance` 가 CI 에서 통과. 본문의 도구 출력이 빌드 때 생성된 것과 글자까지 같다 | 8일. 형식과 실행기 3, 편당 0.75 × 6 = 4.5, 여유 0.5 |
| **6. 레슨 7~17** | 열한 편(10·11 은 test·monitor·audit 과 구현 적재의 격리 포함) | 전편 `conformance` 통과. 레슨 11 의 미달이 8 → 5 → 2 → 0 | 8일. 편당 0.7 × 11 = 7.7 |
| **7. 공개 준비** | 라이선스 반영, 판권면, 공유 링크, 공개용 키 안내, README, 전화기 확인, e2e | 서장이 e2e 에서 통과. 공유 링크가 2,000자 이하(틀 기반). 전화기 한 대에서 서장이 끝까지 돈다. 안 되면 읽기 전용 대체가 뜬다 | 5일 |

## 11. 위험 상위 5개와 대응

1. **AI 가 통과하는 초안을 내는 비율을 아무도 재지 않았다**(curriculum.md 0절). 화면의 중심이 여기에 걸려 있다. 대응: 1단계의 완료 조건으로 6개 의뢰문을 잰다. 문턱에 못 미치면 틀의 견본을 AI 가 고쳐 쓰는 방식으로 바꾼다. 어느 쪽이든 3단계의 조판 부품은 그대로 쓴다.
2. **일반화가 잘못된 확신을 만든다.** 단계 A 는 두 도메인에서만 검증되었고(domain-envelope.md 3절), 조용히 통과하는 것이 12가지이며 횟수 포화는 거짓 통과와 거짓 경보를 둘 다 낸다. AI 초안이 그 구멍으로 들어오면 사람은 "통과"만 본다. 대응: 새 도메인 회귀 테스트(M6), 검사기의 주의(N3), 틀 카드, 면주의 `checked up to`, 판 사이의 자동 diff.
3. **goethe-lang 선행 작업이 일정을 삼킨다.** 두 시제품은 스크래치패드에 있고 서로를 모르며, `demo_output.txt` 의 바이트 동일성과 테스트 15개를 유지해야 한다. 대응: 2단계의 첫 일은 두 시제품을 브랜치로 옮기는 것이다. 완료 조건을 기계로 판정한다(diff 0줄, 테스트, 97종). M5 가 demo 출력을 건드리게 되면 문구 변경을 버리고 페이지가 문구를 만든다.
4. **상태 폭발과 끊을 수 없는 탐색.** AI 가 쓴 불변식 하나가 1,232 상태를 87,200 으로 만든다(실측(과제)). 대응: 웹 상한 20,000, 워커 종료 뒤 재생성(1초), 지침에 "수신 사건의 횟수를 세는 문장은 필요할 때만"을 넣는다. 상한 올리기는 사람이 누를 때만 한다.
5. **브라우저의 키와 공개 전환.** 문서의 기본 권고는 백엔드 경유다. 페이지에 XSS 가 생기면 키가 나간다. 공개하면 검사기 소스도 나간다. 대응: 키는 메모리 기본, CSP 로 나갈 곳을 셋으로 제한, 제3자 스크립트는 버전을 고정한 Pyodide 하나, 작업실에서 사용자 파이썬을 실행하지 않음, 라이선스를 정할 때까지 Vercel Authentication, 공개 때의 기본은 붙여넣기.

## 12. 이 관점의 약점

1. **선행 조건이 무겁다.** 책처럼 보이는 화면은 누적 26일 뒤에야 나오고, 2단계 8일 동안은 화면이 변하지 않는다. 사용자가 요청한 "웹페이지"보다 검사기를 먼저 고치는 안이다.
2. **배우는 순서가 거꾸로다.** 읽는 법을 모르는 사람에게 먼저 고리를 돌리게 한다. 판정의 질이 낮은 사람의 "교료"는 거짓 안심이 된다. 도구가 잡지 못하는 판단(근거의 관련성, `resting`, `handled by`)은 레슨 5·9·14 에서야 다루는데, 내 일정에서 그 레슨들은 5~6단계다.
3. **AI 에 기댄다.** 성공률을 모르고, 결과가 실행마다 다르며, CI 로 끝까지 검증할 수 없다. 키가 없는 방문자에게 화면의 중심은 붙여넣기 칸으로 줄어든다. AI 가 어휘와 범위의 초안까지 내게 한 것은 "어휘와 범위는 사람이 쓴다"(결정 #9)와 긴장한다.

**빌려오고 싶은 것.** 과제문에는 내 관점만 실려 있어 나머지 둘의 이름을 모른다. "레슨(학습) 우선"과 "조판·읽기 우선(검사기를 고치지 않는 최소안)"이라고 가정하고 적는다.
- 레슨 우선에서: 레슨 데이터 형식과 `conformance` 를 1단계부터 쓰는 것(내 관통 조각을 레슨 0 으로 만들면 임시 화면을 버리지 않아도 된다), 정답 대조 문항, 그리고 서장 뒤에 작업실을 곧장 열지 않고 1부(읽기) 여섯 편을 먼저 권하는 경로.
- 조판·읽기 우선에서: 검사기를 고치지 않고 1주 안에 내놓을 수 있는 "읽는 책"(정적 조판 + 빌드 때 계산한 결과). 내 1단계의 임시 화면보다 낫고 2단계의 빈 8일을 메운다. 글꼴과 판면 수치를 먼저 실측하는 순서, 빌드 사슬을 얇게 유지하는 근거(hosting.md 3.2절)도 가져오고 싶다.

## 13. 사용자에게 물어야 할 결정

1. **AI 초안을 어디서 돌리고 어떤 모델을 기본으로 할 것인가.** 권하는 기본값: 사용자의 키로 브라우저에서 직접 + 붙여넣기 대안, 서버 함수 없음, 기본 모델 `claude-opus-5-5`. 이유: 정적 호스팅을 지키고 주인이 남의 비용을 대지 않으며 비공개 운영 단계에서는 문서가 허용하는 경우에 든다. 초안 하나에 약 $0.5 라는 어림(가정)이 부담이면 Sonnet 5.5 나 Haiku 5.5 로 낮출 수 있지만 그 선택은 1단계의 통과율을 본 뒤에 하는 것이 맞다.
2. **goethe-lang 변경 M1~M7 을 playground 의 첫 일정(8일)에 넣어도 되는가.** 권하는 기본값: 넣는다. 조건은 `demo_output.txt` 바이트 동일과 기존 테스트 15개 통과. 이유: 넣지 않으면 "아무 엔티티 이름"조차 못 받는다. 화면이 문자열 파싱 위에 서면 메시지 한 번 고칠 때마다 깨진다.
3. **사람의 몫을 화면이 어디까지 대신 적는가.** (가) AI 가 어휘와 범위의 초안도 내는가. (나) 문답의 답을 화면이 `examples` 에 적고 "교료"가 `approved:` 줄을 바꾸는가. 권하는 기본값: 둘 다 한다. 어휘와 범위는 "확정 전" 표시로 싣고 사람이 확정해야 교료할 수 있게 한다. 예시와 승인 줄은 사람의 단추로만 바뀐다. 이유: 새 도메인에는 어휘가 없어 사람이 어휘부터 써야 하면 "빨리 써 본다"가 성립하지 않는다. 답을 기록하는 절차는 문서가 스스로 빠져 있다고 적은 부분이다(guide-human.md:145, decisions.md:92). 이 결정은 결정 #9 의 해석을 바꾸므로 `decisions.md` 에 남겨야 한다.
4. **공개 범위와 라이선스.** 권하는 기본값: 라이선스를 정할 때까지 Vercel Authentication 뒤의 주인 전용으로 둔다. 공개는 7단계에서 따로 정한다. 이유: 공개하는 순간 검사기 소스가 나가고 브라우저 키 방식이 문서가 든 경우를 벗어난다. 비공개는 원래 기본값이었으므로 뒤집는 데 걸림돌은 라이선스 하나다.
5. **v1 이 약속하는 범위.** 권하는 기본값: 세 틀, 작업실에서 사용자 파이썬(`test --impl`)은 열지 않음, 변하는 필드와 일반 효과(L1)는 보류. 이유: L1 은 구현 접점과 로그 키를 건드려 기존 테스트를 깰 수 있는 유일한 변경이다(domain-envelope.md 3절 단계 B 표). 사용자 파이썬은 키가 있는 페이지에서 실행하기에 격리 설계가 따로 필요하다. 1단계 실험에서 틀 밖의 의뢰가 얼마나 나오는지 본 뒤 L1 의 순서를 정하는 편이 추정에 덜 기댄다.

---

관련 경로
- 조사 보고서: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/research/` 의 일곱 파일
- 시제품(스크래치패드, 지워질 수 있음): `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/api-surface/_exp/refactor/goethe.py` (M1+M2), `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/domain-envelope/spike/goethe.py` 와 `patch_spike.py` (M3)
- 이 설계안의 재실행: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/design-proto/booking/` (`rr_e3.goethe` 답 기록, `rr_weak.goethe` 약화와 resting 확대), `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/design-proto/order/place_order.goethe` (E3·E4 기록 뒤 질문 0개)
- 저장소 원본: `/Users/dlwlsgkdn/goethe/goethe-lang/prototype/goethe.py`, `/Users/dlwlsgkdn/goethe/goethe-lang/docs/guide-ai.md`, `/Users/dlwlsgkdn/goethe/goethe-lang/docs/decisions.md`