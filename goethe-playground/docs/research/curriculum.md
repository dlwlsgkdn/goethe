# 조사 보고: 웹페이지의 학습 과정(레슨)을 무엇으로 구성할 수 있는가

## 0. 조사 범위와 기준선

- 읽은 것: `/Users/dlwlsgkdn/goethe/goethe-lang/README.md`, `docs/guide-human.md`, `docs/guide-ai.md`, `docs/design.md`, `docs/decisions.md` 전부, `docs/research.md` 103~117, 127~131, 143~147행, `prototype/`의 모든 파일(`goethe.py` 1,602줄 전부 포함).
- 실험 사본: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/curriculum` (Python 3.9.6). 저장소에는 읽기 전용 git 명령(`git log`, `git show`)만 썼다.
- 기준선 1: 사본에서 `sh run_demo.sh > demo_now.txt; diff demo_output.txt demo_now.txt` → 차이 0줄. `demo_output.txt`는 지금 검사기의 출력과 글자까지 같다. 실행 시간은 `2.79s user, 2.985 total`.
- 기준선 2: `python3 -m unittest test_goethe` → `Ran 15 tests in 7.073s  OK`.
- 실험 스크립트: 같은 폴더의 `lab.py`, `t1.py`~`t12.py`, 결과 폴더 `w/<이름>/`. 아래의 (A), (M1) 같은 기호는 이 스크립트 안의 실험 이름이다.
- 미확인: Python 3.13에서의 동작(README:56의 주장), 안내서의 "한 시간쯤"(guide-human:3), 상세 설계안 아티팩트(design.md:3의 링크, 열지 않음), AI가 guide-ai만 받고 올바른 초안을 쓰는 성공률(LLM 호출 실험을 하지 않음), guide-ai의 토큰 수(파일 크기 16,755바이트만 확인).

## 1. 익혀야 하는 개념 (의존 순서)

| # | 개념 | 문서 출처 | 예시 파일, 검사기 근거 | 앞선 개념 |
| --- | --- | --- | --- | --- |
| 1 | 역할 분담: 사람은 읽고 판정, AI가 씀. 사람이 하는 일 다섯 가지 | guide-human:7-17, README:9-13, design:7-9, 28-31 | | |
| 2 | 파일 세 종류(어휘, 범위, 기능)와 누가 쓰는가 | guide-human:19-27, README:136-142, design:56-60 | commerce.goethe:1, small.world:2, place_order.goethe:1-2 | 1 |
| 3 | 기능 파일의 절 순서(8절 + examples), 빈 절은 `none` | guide-human:29-45, README:144-156, design:62-74, guide-ai:99-101 | goethe.py:287-289, 810-812 | 2 |
| 4 | 문장 번호(A, T, I, L, D, O, E)와 참조(`since`, `given`) | design:101, guide-ai:102-103 | goethe.py:404-421 | 3 |
| 5 | 읽기 규칙의 단어들: `at least`, `more than`, `at most`, `equals`, `for every`, `orders in`, `count of`, `only after … at most n in total`, `per line`, `opaque` | guide-human:47-70, design:92-102, README:168. 문법은 guide-ai:121-153 | goethe.py:37-39, 100-198 | 2 |
| 6 | 어휘 읽기: 엔티티, 상태 목록(첫 번째가 시작 상태), `define`과 `since`, `event`의 `effect` | guide-human:195-201, design:39, 84 | commerce.goethe:6-32, goethe.py:338-401 | 5 |
| 7 | 범위 읽기: `world`, `stock`, `order` | guide-human:203-212 | small.world:1-7, goethe.py:319-335 | 2 |
| 8 | `observes`: 관찰 경계. 여기 없는 사건은 표에 나올 수 없고 도구가 찾아 주지 못함 | guide-human:36, 45, design:40, 136 | place_order.goethe:12-16, goethe.py:820-826 | 3 |
| 9 | lifecycle 표의 한 행(in, on, when, next, emits) | guide-human:72-80, guide-ai:104-105 | place_order.goethe:18-32 | 5, 6, 8 |
| 10 | 한 칸의 네 가지 끝: 전이, `ignored`, `impossible since`, `handled by` | guide-human:82-89, design:76 | place_order.goethe:23, 26, 27, goethe.py:509-535 | 9 |
| 11 | 닫힘: 모든 상태 × 사건, 조건은 `G`와 `not G`의 짝, 빈칸은 오류 | README:18, design:126-136, guide-ai:157-161 | goethe.py:830-846 | 10 |
| 12 | 상태별로 묶어 읽기, 행별 시나리오 | guide-human:91, design:150 | check의 [3/4], demo_output.txt:16-34 | 11 |
| 13 | 불변식 `always`: 막으려는 사고, 표를 다시 적지 않기 | guide-human:38, 57, guide-ai:163-165 | place_order.goethe:34-48 | 5, 9 |
| 14 | 가정 `assumes`, `if broken`, `opaque` | guide-human:35, 68, 214, design:20, 50, 85-88, guide-ai:107, 169 | place_order.goethe:4-10, goethe.py:428-436 | 8 |
| 15 | 타이머와 `resting` | design:87, 130, guide-ai:167, guide-human:188 | place_order.goethe:16, 18, goethe.py:929-942 | 14 |
| 16 | `impossible`을 떠받치는 근거(가정, 타이머, 불변식) | guide-human:65, 88, 183, guide-ai:159 | place_order.goethe:23, 29 | 10, 13, 14, 15 |
| 17 | 기한 `within`: 초 단위는 로그에서만, 탐색은 조건과 타이머만 봄 | guide-human:39, 59, design:46-47, README:207, guide-ai:167, 266 | place_order.goethe:50-52, goethe.py:943-962 | 15 |
| 18 | 증거 다섯 가지와 `requires`, `checked`와 `tested`는 서로를 대신하지 않음 | guide-human:93-105, README:158-166, design:104-118, guide-ai:109-119 | | 13, 17 |
| 19 | 장부, 해시 결속, 감사 보고, 신뢰 목록 | guide-human:107-115, README:132, design:118-124 | goethe.py:1035-1062, 1506-1563 | 18 |
| 20 | 구현 대조(`test`)와 반례 읽기 | README:76-88, 170-180, design:159-165, guide-ai:175-200 | order_service.py, order_service_buggy.py | 12, 18 |
| 21 | 운영 로그 감시(`monitor`) | README:127, 132, design:115 | log_ok.jsonl, log_late.jsonl, demo_output.txt:166-186 | 14, 17, 18 |
| 22 | 판별 질문: 현재 진술, 변이, 둘 다 아님 | guide-human:117-147, design:144-157, README:90-101 | goethe.py:1221-1319 | 12, 13 |
| 23 | `examples`: 답의 기록, 회귀 검사 | guide-human:137-145, guide-ai:23 | place_order.goethe:64-68 | 22 |
| 24 | 의미 diff: 동작의 차이, 보증의 변화, 예시와의 충돌 | guide-human:149-174, README:103-117, design:123, 153 | goethe.py:1324-1411 | 18, 23 |
| 25 | `delegated`와 `outside`: 판정 가능성의 경계 | README:21, design:52, 138-142, guide-ai:171, guide-human:41-42, 185-186 | place_order.goethe:57-62 | 3 |
| 26 | `handled by`와 `given`: 기능의 경계, 도구가 확인하지 않음 | guide-human:66, 187, guide-ai:173, design:184 | place_order.goethe:27, 36 | 10, 13 |
| 27 | 범위의 영향: 예시와 검사 결과는 범위에 묶임 | guide-human:190, 239-246, README:206 | | 7, 22 |
| 28 | 의심해야 할 곳 열 가지(종합) | guide-human:176-191 | | 10~27 |
| 29 | 사람이 직접 쓰는 것: 어휘, 범위, 가정의 확정 | guide-human:193-214, design:31, decisions.md:47 | | 6, 7, 14 |
| 30 | 도구의 한계 | guide-human:252-259, README:204-211, guide-ai:261-268 | | 전부 |

설계에만 있고 프로토타입에 없어서 실행으로 가르칠 수 없는 개념: `whenever`와 `exactly when`(guide-human:70, design:95), `between`(design:96), `policy` 결정표(guide-human:40, 256, goethe.py:561-563), `proved`(guide-human:103), 표준형 포매터(design:100), 놀라운 귀결과 역번역(design:152, 155), 승인 절차(guide-human:145, README:209).

## 2. 문서에 있는 연습 문제와 실행 예시, 자동 채점 가능성, 재현 결과

### 2.1 명령별 종료 코드 (채점 조건의 기초)

| 명령 | 0 | 1 | 2 | 근거 |
| --- | --- | --- | --- | --- |
| `check` | 통과, 장부에 checked 기록 | 오류 또는 예시 충돌 | 파싱 오류(`오류: …` 한 줄) | goethe.py:1122-1129, 1596-1598 |
| `test` | 통과 | 불일치, 또는 진술이 check를 통과 못 함 | 파싱 오류 | goethe.py:1160-1162, 1173-1174 |
| `questions` | 항상 0 | 없음 | 파싱 오류, 상한 초과 | goethe.py:1319 |
| `diff` | 새 진술의 자체 검사 오류와 예시 충돌이 없을 때. 판정이 "달라졌습니다"여도 0 | 자체 검사 오류 또는 충돌 | 파싱 오류 | goethe.py:1411 |
| `monitor` | 위반 없음("증거도 없습니다" 포함) | 위반 관측 | | goethe.py:1482-1501 |
| `audit` | 미달 0건이고 approved | 미달이 있거나 unapproved | | goethe.py:1556-1563 |

- 실행 확인: `diff place_order.goethe <I5를 지운 사본>` → `약화  I5 이(가) 삭제되었습니다…`, `판정: 동작 또는 보증이 달라졌습니다`, 종료 코드 0 (D1). 동치 여부는 종료 코드가 아니라 `판정: 동치` 문자열로만 알 수 있다.
- 실행 확인: 검사기가 잡지 못한 예외는 Python traceback과 종료 코드 1로 끝난다. "검사 실패"와 종료 코드가 같다. 예: 첫 줄에서 `uses`를 빼면 `AttributeError: 'NoneType' object has no attribute 'group'`, 종료 코드 1 (D).
- 구조화된 출력은 없다. 모든 명령이 `print`만 하고 `--json` 같은 옵션이 없다(goethe.py:1566-1591).

### 2.2 연습 문제 1~6

| 연습 | 출처 | 하는 일 | 자동 채점 방법 | 사본에서의 결과 |
| --- | --- | --- | --- | --- |
| 1. 표에서 답 찾기(5문항) | guide-human:220-226, 답 261-267 | 도구 없이 표를 읽고 답함 | (가) 정답 대조. (나) 학습자의 예측을 `examples`의 `expect`로 적게 하고 `check`의 [4/4]에서 `통과`/`충돌`을 봄. 단일 사건열을 실행해 보여주는 명령은 없다(내부에 `Model.step`과 `describe`가 있음, goethe.py:713-796) | 문항 1~4를 E3~E6, E8로 옮겨 `check` → 모두 `통과`. 틀린 예측 E9(`count of RefundRequested(o1) equals 0`) → `충돌  E9 …`, 종료 코드 1. 문항 3은 `expect: o1.state equals Draft and count of Alert(o1) equals 1`이 통과. 문항 5(`handled by`)는 상태가 Paid로 남는 것만 확인되고 "이 기능은 말하지 않는다"는 답은 도구로 채점되지 않음 |
| 2. 빈칸 만들기 | guide-human:228-235 | 7행을 지우고 `check` | 종료 코드 1, 출력에 `빈칸: 상태 AwaitingPayment 에서 사건 Submit`과 `시나리오: Submit(o1) → Submit(o1)` | 문서와 같음. 실제 문구는 `오류  빈칸: 상태 AwaitingPayment 에서 사건 Submit 에 대한 행이 없습니다`와 `오류  [lifecycle] 빈칸에 도달: 상태 AwaitingPayment 에서 사건 Submit` |
| 3. 경계 바꾸기 | guide-human:237 | 어휘의 `at least`를 `more than`으로 | `check` 종료 코드 1, `충돌  E1`과 `충돌  E2` | 문서와 같음. 도달 가능한 상태는 1232개에서 224개로 줄어듦 |
| 4. 범위가 질문을 바꿈 | guide-human:239-246 | B 재고를 2로 한 범위로 `questions --world` | `사람이 답해야 하는 질문 3개`, 새 질문의 대상 `정의 all_lines_fit 의 'at least'`, 시나리오 `Submit(o1) → Submit(o2)` | 문서와 같음. `이미 답한 변이 0개`도 문서의 설명과 맞음. `sed`가 `world small` 줄은 바꾸지 않아서 이 범위로 `check`하면 장부에는 여전히 `checked up to small`로 적힘 |
| 5. 변경 검토 | guide-human:248 | v2를 눈으로 비교한 뒤 `diff` | 정답 대조(세 가지) + `diff` 출력 | 텍스트 차이는 세 가지: 11행 삭제, 12행에 PaymentApproved 추가, I5의 `requires`에서 `checked` 삭제. `diff` 출력은 demo_output.txt:145-163과 같고 종료 코드 1 |
| 6. 요구 증거 올리기 | guide-human:250 | I1을 `requires proved`로 바꾸고 `check`, `audit` | `audit` 종료 코드 1, `I1  proved  미달` | 문서와 같음. `check`는 통과(종료 코드 0), `audit`는 `결과: 실패. 요구 증거 미달 6건.` |

재현하면서 드러난, 문서에 적혀 있지 않은 사실:

- **장부는 폴더당 하나이고 기능 이름으로 묶인다**(goethe.py:1035-1036, 1052-1060). 연습 6을 같은 폴더의 사본 `ex6.goethe`로 하면 원본의 증거가 지워진다. 실행 확인: 원본에 증거를 모두 쌓아 `audit` 통과 → `ex6.goethe`를 `check` → 원본 `audit`가 `주의  장부의 증거는 다른 판의 진술에 대한 것이어서 모두 무효로 처리했습니다.`, `요구 증거 미달 8건`. guide-human:218은 "사본을 만들어서 하고, 끝나면 지웁니다"라고만 한다.
- 연습 3은 사본이 아니라 `commerce.goethe` 자체를 고치고 되돌리라고 한다(guide-human:237).

### 2.3 문서의 실행 예시와 실제 출력의 차이

| 예시 | 출처 | 지금 검사기와의 차이 |
| --- | --- | --- |
| 전체 시연 9단계 | README:58-63, run_demo.sh:16-24, demo_output.txt | 없음(차이 0줄) |
| 빈칸 찾기 | README:69-74 | 발췌. 실제로는 두 줄 사이에 `오류  observes 의 송신 사건 RefundRequested 을(를) 내보내는 행이 없습니다`가 있고 `충돌  E2`도 나옴(demo_output.txt:50-51, 79). 생략 표시는 없음 |
| 버그 반례 | README:80-86 | 없음(demo_output.txt:103-106) |
| 판별 질문 | README:94-101, guide-human:121-129 | `변이` 줄이 다름. 문서는 `변이     : o3: Draft → Draft, emits nothing  (lifecycle #2)`, 실제는 그 뒤에 `      (OrderRejected 을(를) 내보내지 않음)`이 붙음(demo_output.txt:131). 초기 커밋 08f2c08에서도 같은 차이가 있었음(`git show 08f2c08:…/demo_output.txt`의 131행과 README의 99행) |
| 의미 diff | README:107-117, guide-human:153-166 | 발췌. 실제 출력에는 머리줄 `의미 diff: …`, `새 진술의 자체 검사` 절(오류 2줄), `판정:` 줄이 더 있음(demo_output.txt:145-162). guide-human:168-172의 읽는 순서 3단계는 `새 진술의 자체 검사` 절을 다루지 않음 |
| 감사 보고 한 줄 | guide-human:109-111 | 없음(demo_output.txt:202와 같음, 해시 `c40fa197db20`도 같음) |
| examples, 어휘, 범위 스니펫 | guide-human:139-143, 197-201, 205-212 | 실제 파일과 같음(place_order.goethe:65-66, commerce.goethe:19-21, small.world:2-7) |
| "어떻게 생겼나요" 발췌 | README:28-50 | 행 6개와 문장 4개만 뽑은 것. `feature` 줄과 절 대부분이 없어 그대로는 검사기에 넣을 수 없는 형태(실행은 하지 않음) |
| 작업 순서의 명령 | guide-ai:35-39 | 새 어휘와 새 기능으로 4개 명령을 실제로 돌려 동작 확인(5절) |
| 오류 대응 표의 11개 메시지 | guide-ai:204-216 | 11개 모두 변형으로 재현함(3절의 표) |
| 회귀 테스트 15개 | README:202, test_goethe.py | 15개 통과. `variant(name, old, new)`(test_goethe.py:38-44)가 "기준 파일 + 한 군데 치환 + 출력과 장부 조건"의 형태 |
| `monitor` | README:127의 명령 표, run_demo.sh:22-23 | README와 guide-human 본문에 `monitor` 실행 예시와 연습이 없음. 출력은 demo_output.txt:166-186에만 있음 |

문서의 서술이 지금 검사기와 어긋나는 곳:

- guide-human:31 "절은 항상 같은 순서로 나옵니다". 검사기는 순서를 강제하지 않는다. `always`를 `lifecycle` 앞으로 옮긴 파일이 `check` 종료 코드 0 (B). 절의 유무만 본다(goethe.py:810-812).
- guide-human:174 "판정이 '동치'이면 동작도 보증도 그대로입니다". 아래 세 변경은 `판정: 동치`가 나온다. `stmt_index`(goethe.py:1324-1340)에 `resting`, `examples`, 승인 줄이 없기 때문이다.
  - `resting`에 AwaitingPayment 추가 (W2, `check`도 통과)
  - `examples` 절 전체 삭제 (DF5)
  - `approved: human, 3 questions`를 `unapproved`로 (DF7)
- guide-ai:97 "어기면 검사기가 파일을 읽지 못한다". 일부만 그렇다. 불변식 번호를 `X3`으로 해도 통과, 행 번호 `#7` 중복도 통과, 문장 안의 `--`는 조용히 잘림(t11.py).
- decisions.md:66이 가리키는 `docs/README.md`는 없다(`ls` → No such file).
- 커밋 2403afa가 고친 여섯 가지(within 조건 평가, 상한 실패, monitor의 문장별 증거, audit의 구현 해시, diff의 if broken, given, 타이머)는 README와 guide-ai에는 반영되었고 guide-human은 그 커밋에서 바뀌지 않았다(`git log --stat`). guide-human에 이 여섯 동작을 다루는 연습은 없다. 여섯 동작 모두 사본에서 재현했다.
  - `[L1] PaymentRequested(o1) 뒤에 기한의 조건이 성립하지 않는데…` (W1)
  - `오류  [탐색] 탐색이 상태 상한 100개에 걸려 끝나지 않았습니다…` (WO9)
  - `결과: 통과. 'monitored' 증거를 L1 에만 기록했습니다.` (MP)
  - `주의  tested 증거를 무효로 처리했습니다: 구현 order_service.py 이(가) 테스트한 뒤에 바뀌었습니다 (기록 c40fa197db20, 현재 ebccdb1b6395).` (AU1)
  - `변경  A1: if broken 이(가) 바뀌었습니다: drop, emit Alert → drop` (DF1), T1도 같음 (DF2)
  - `변경  I1: given 이(가) 바뀌었습니다: Inventory.I2 → (없음)` (DF3)

## 3. 단계형 레슨 초안 (16개)

유형은 읽기(읽고 판정), 고쳐 쓰기(주어진 결함을 고침), 쓰기(새로 씀)로 나눴다. "확인" 열의 기호는 사본에서 실제로 실행한 실험 이름이다. 시작 파일의 변형은 모두 원본 예시에서 문자열 1~3곳을 치환해 만들었다.

| # | 제목 | 유형 | 익히는 개념 | 시작 파일 상태 | 학습자의 행동 | 성공 판정 | 흔한 실수와 실제 메시지 | 확인 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 파일 세 종류와 절 | 읽기 + 고쳐 쓰기(소) | 1절의 1~4 | `place_order.goethe`에서 `policy`와 `none` 두 줄을 지운 변형, 원본 어휘와 범위 | 이름이 어느 파일에 정의됐는지 답하고, 빠진 절을 찾아 채움 | 문항은 정답 대조. 수정은 `check` 종료 코드 0. 첫 줄 `기능 PlaceOrder  (어휘 Commerce, 범위 small: 주문 3개, 재고 2종)` | 절 누락: `오류  절 'policy' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.` / 절 이름 오타: `오류: 알 수 없는 절: alway`(종료 2) / 들여쓰기 없음: `오류: 알 수 없는 절: I3  for every…`(종료 2) / `uses` 누락: traceback(종료 1) / 절 순서는 검사되지 않으므로 순서 문항은 정답 대조만 가능 | A, B, C, D, J |
| 2 | 단어의 정확한 뜻 | 읽기 | 5 | 원본 | 경계 상황의 결과를 예측해 `expect`로 적음. 이어서 연습 3 | `check`의 [4/4]에서 학습자의 예시가 `통과`. 연습 3은 `충돌  E1`, `충돌  E2` | 틀린 예측: `충돌  E9  …`(종료 1) / `<=` 사용: `오류: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): '…', 토큰 9`(종료 2) / `==`와 `or`도 같은 오류 / 없는 상태 이름은 `충돌`로만 나옴 | ex1, ex3, H, I, num8, num9 |
| 3 | 생애 주기 표 읽기 | 읽기 | 9, 12 | 원본 | 연습 1의 다섯 문항 | 정답 대조. 문항 1~4는 `expect`를 `check`로 채점할 수 있음. 문항 5는 정답 대조만 | 범위에 없는 주문을 trace에 씀: `KeyError: 'o9'` traceback / observes에 없는 사건을 trace에 씀: 오류 없이 `통과`로 나옴 | ex1, num6, num7 |
| 4 | 닫힘: 빈칸 채우기 | 고쳐 쓰기 | 10, 11 | `place_order_missing_row.goethe` | `check`가 내민 빈칸과 시나리오를 읽고 11행을 씀 | `check` 종료 코드 0, 그리고 `diff place_order.goethe <학습자 파일>`이 `판정: 동치` | `ignored`로 채움: `오류  observes 의 송신 사건 RefundRequested 을(를) 내보내는 행이 없습니다`, `오류  [I5] 불변식이 깨집니다`, `충돌  E2` / `impossible since A1`로 채움: `lifecycle #11 은 impossible 이라고 했지만 도달할 수 있습니다` + 시나리오 / 12행에도 넣음: `오류  겹침: Cancelled × PaymentApproved 에 행이 여럿입니다 (#11, #12)` / 칸 수: `오류: lifecycle #3: 칸 수가 맞지 않습니다 (5)`(종료 2) / next 칸의 상태 오타(`Canceled`)는 "어휘에 없는 상태"가 아니라 `빈칸에 도달: 상태 Canceled 에서 사건 Submit`으로 나옴 | M1~M4, E, F, ex2 |
| 5 | 네 가지 끝과 impossible | 읽기 + 고쳐 쓰기 | 10, 16 | 7행을 `impossible since A1`로 바꾼 변형 | 반례 시나리오를 읽고 옳은 끝을 고름 | `check` 종료 코드 0, 원본과 `diff`가 `판정: 동치` | 틀린 주장: `lifecycle #7 은 impossible 이라고 했지만 도달할 수 있습니다`, `시나리오: Submit(o1) → Submit(o1)` / 없는 근거: `오류  lifecycle #10: 근거 A9 이(가) 이 기능에 없습니다` / 무관한 근거(`impossible since I3`)는 통과함. "근거가 주장을 뒷받침하는가"(guide-human:88)는 도구로 채점되지 않음 | N1, N2, N3 |
| 6 | 조건의 짝 | 고쳐 쓰기 | 11 | 2행의 조건을 `all_lines_fit(order)`로 바꾼 변형 | 조건을 `G`와 `not G`로 고침 | `check` 종료 코드 0 | `오류  조건 확인 필요: Draft × Submit 의 조건들이 서로 배타적이고 전체를 덮는지 구문만으로는 알 수 없습니다`, `조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다`. 이 실수 하나에 `공허함` 7줄과 `충돌` 2줄이 함께 나옴 / 2행을 지우면 `…0개가 성립합니다`, 시나리오 `Submit(o1) → Submit(o3)` / 뜻이 같은 새 정의로 바꿔도 `조건 확인 필요`(구문만 봄) | P1, P2, V5 |
| 7 | 불변식 | 읽기 + 쓰기 | 13, 22 | 원본 | 각 불변식이 막는 사고를 답함. 이어서 질문 2(OrderConfirmed)를 없애는 불변식 I6을 씀 | `check` 종료 코드 0, `questions` 출력에 `사람이 답해야 하는 질문 1개`와 `…OrderConfirmed 을(를) 내보내지 않음  ⇒  I6 위반` | 틀린 불변식: `오류  [I6] 불변식이 깨집니다` + 시나리오 / 표를 다시 적는 불변식: `check`는 통과하지만 질문이 2개 그대로 / 수신 사건의 횟수(`count of Submit(order)`)를 쓰면 상태가 1232개에서 87200개로 늘고 `check` 10.0초, `questions` 30.3초(I6만 쓰면 0.2초, 0.5초) / 불변식을 지워도 `check`는 통과(E2가 대신 잡음) | Q1, Q2, Q4, Q5, Q7, tq1, tq7 |
| 8 | 가정과 if broken | 읽기 + 고쳐 쓰기 | 14, 16 | A1을 `at most 2 in total`로 완화한 변형 | 반례를 읽고 10행이 왜 무너졌는지 답함. 가정을 되돌리거나 10행을 실제 동작으로 씀 | `check` 종료 코드 0. 되돌렸다면 `diff`가 `판정: 동치` | `lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다`, `시나리오: Submit(o1) → PaymentApproved(o1) → PaymentApproved(o1)` / if broken 삭제: `오류  가정 A1: 깨졌을 때의 동작(if broken)이 없습니다` / 고정된 꼴이 아님: `오류: A1: 가정의 형식을 해석하지 못했습니다: '…'`(종료 2) / `opaque`로 바꿈: 4행과 10행의 impossible이 도달 가능으로 나옴 | as1~as5 |
| 9 | 타이머, resting, within | 읽기 + 고쳐 쓰기 | 15, 17 | L1의 조건을 `order.state is one of Paid`로 좁힌 변형 | 오류를 읽고 조건을 고침 | `check` 종료 코드 0 | `오류  [L1] PaymentRequested(o1) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 (o1 의 상태 AwaitingPayment)` / 타이머 줄 삭제: 오류 4종(`근거 T1 이(가) 이 기능에 없습니다` 등) / 타임아웃을 `ignored`로: `상태 AwaitingPayment 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다` / `resting`에 AwaitingPayment를 넣는 지름길은 `check` 통과에 `diff`도 `판정: 동치`라서 도구로 잡히지 않음 / 35초를 3600초로 바꿔도 `check` 통과, `diff`는 `변경  L1: 문장이 바뀌었습니다` | w1~w4, tm1, tm2 |
| 10 | 구현 대조와 로그 감시 | 읽기 | 20, 21 | 원본, `order_service_buggy.py`, `log_late.jsonl` | `test`의 반례가 몇 행인지, `monitor`의 발견 2건이 각각 어느 문장인지 답함. 이어서 로그를 고쳐 봄 | 정답 대조(#11, L1, A1). 로그 수정은 `monitor` 종료 코드 0과 장부의 `L1.monitored` | `발견  기한 L1 위반: o1 가 0s 의 PaymentRequested 이후 35초 안에…` / `발견  t=55s PaymentApproved(o3): 가정 A1 이(가) 깨진 것이 관측되었습니다` / 타임아웃 시각만 30으로 고치면 A1 위반이 남음 / 마지막 두 줄도 지우면 종료 0이지만 `결과: 위반은 없지만 증거도 없습니다.`(로그가 기한 35초 전에 끝나서 `참고  로그가 끝나서 판정하지 못한 기한 1건`) / 출력 누락: `진술이 요구한 출력이 없습니다: RefundRequested(o2)` / 범위에 없는 주문: `KeyError: 'o9'` traceback | mo1~mo5, au1 |
| 11 | 증거와 감사 | 읽기 + 조작 | 18, 19 | 원본, 빈 장부 | `audit` → `check` → `test` → `monitor` → `audit` 순으로 실행하며 미달이 줄어드는 것을 봄. 이어서 연습 6 | 미달 건수가 8 → 5 → 2 → 0, 마지막 `audit` 종료 코드 0과 `결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.` | 버그 구현으로 `test`: `결과: 실패. 증거를 기록하지 않았습니다.`, 미달 5건 그대로 / 구현에 주석 한 줄 추가: `tested 증거를 무효로 처리했습니다`, 미달 3건 / `requires verified` 같은 없는 증거는 `check`가 통과시키고 `audit`에서만 미달 / lifecycle에 `monitored`를 요구하면 영원히 미달 | au1, au3, au4, ex6 |
| 12 | 판별 질문과 examples | 읽기 + 쓰기 | 22, 23 | 원본 | 질문 2개에 답하고, 질문 1의 답을 E3으로 기록 | `check` 종료 코드 0, `questions`에 `이미 답한 변이 2개`와 `사람이 답해야 하는 질문 1개` | expect 없음: `오류: E3: 예시에는 trace 와 expect 가 필요합니다`(종료 2) / 틀린 expect: `충돌  E3 …` / "둘 다 아님"이라는 답은 기록할 형식이 없음(guide-human:135, 145) | Q3, num5 |
| 13 | 의미 diff | 읽기 + 쓰기(소) | 24 | `place_order.goethe`와 `place_order_v2.goethe` | 눈으로 세 가지를 찾고 `diff`로 확인. 이어서 동치인 리팩터링(12행을 둘로 나누기)을 만듦 | 세 가지는 정답 대조. 리팩터링은 `diff` 출력의 `판정: 동치` | 불변식 삭제: `약화  I5 이(가) 삭제되었습니다: …`(종료 0) / requires 올림: `강화  I1: 요구 증거에 tested 이(가) 추가되었습니다` / `diff`의 종료 코드로는 동치를 판정할 수 없음 | D1, D2, D5, DF1~DF7 |
| 14 | 위임, 관할 밖, 기능의 경계 | 읽기 | 25, 26 | 원본과, L1을 `outside`로 옮긴 변형 | 요구 문장들을 진술, delegated, outside로 분류. 변형의 `diff`와 `audit`의 신뢰 목록을 읽음 | 분류는 정답 대조. 변형은 `약화  L1 이(가) 삭제되었습니다`, `추가  O2: …`, `오류  머물 수 있다고 선언하지 않은 상태 AwaitingPayment 에 타이머와 within 문장이 없습니다` | 위임 문장 수정: `변경  D1: 문장이 바뀌었습니다` / 관할 밖 삭제: `약화  O1 이(가) 삭제되었습니다` / `handled by`와 `given`의 대상이 실제로 있는지는 도구가 확인하지 않음(audit의 `(확인하지 않음)`) | D3, D4 |
| 15 | 범위의 영향 | 쓰기(범위) | 7, 27 | `small.world`와, 경계가 드러나지 않는 범위 두 개 | 연습 4를 하고 새 질문에 E3으로 답함. 이어서 나쁜 범위를 고침 | 연습 4: `질문 3개` → E3 추가 뒤 `이미 답한 변이 1개 … ⇒  E3`, `질문 2개`. 범위 수정: `check --world` 종료 코드 0이고 `questions` 출력에 `이 범위에서는 원본과 구별되지 않음`이 없음 | 재고가 넉넉함: `오류  [lifecycle #2] 공허함: 이 행에 도달하는 시나리오가 없습니다` / 경계 없음: `정의 all_lines_fit 의 'at least': at least → more than  ⇒  이 범위에서는 원본과 구별되지 않음 위반` / 알 수 없는 줄: `오류: 세계 파일을 해석하지 못했습니다: customer c1`(종료 2) / `on_hand` 누락, 재고에 없는 sku: traceback / 주문 4개는 상태 12760개에 1.8초, 5개는 118976개에 22.4초 / 줄이 하나뿐인 주문만 있어도 통과함(guide-human:203의 "줄이 둘인 주문" 조건은 검사되지 않음) / `check`가 실패하는 범위에서는 `questions`가 `질문 0개`라고 답함 | ex4, b1, b2, wo1~wo9 |
| 16 | 어휘를 바꾸면 기능이 따라 바뀜 | 쓰기(어휘 → 기능) | 6, 11, 15, 17, 29 | 원본 | 어휘에 상태 `Expired`를 추가하고 시간 초과가 그 상태로 가게 표, resting, L1, I5를 고침 | `check` 종료 코드 0. `diff` 출력에 `시나리오: Submit(o1) → PaymentTimeout(o1)`과 `이후: o1: AwaitingPayment → Expired…`. 옛 구현으로 `test`하면 `불일치 발견 … 사건은 같지만 상태가 다릅니다` | 어휘만 바꾼 직후: `빈칸: 상태 Expired 에서 사건 …` 5줄 / L1을 안 고침: `[L1] … 기한의 조건이 성립하지 않는데…` / resting 누락: `상태 Expired 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다` / `since` 삭제: `오류  정의 available: 뺄셈에 since 근거가 없습니다` / 효과 문법: `오류: 효과를 해석하지 못했습니다: order.total increases by 1`(종료 2) / I5를 안 고쳐도 통과함 / Expired × PaymentTimeout을 여러 사건이 든 `ignored` 행에 넣어도 통과함(공허함은 칸이 아니라 행 단위로 봄, goethe.py:1026-1029) | c1, v1, v3, v6 |

채점 조건으로 실제 동작을 확인한 것은 위 표의 "확인" 열 전부이며, 레슨 16개 모두에서 성공 조건을 최소 하나씩 실행했다.

도구로 채점되지 않아 정답 대조가 필요한 판단: 절의 순서, `handled by`의 뜻, impossible 근거의 관련성, `resting`의 확대, examples의 삭제, 위임과 관할 밖의 분류, 범위에 여러 줄 주문이 있는지.

## 4. "기능은 AI가 쓰고 사람은 읽고 승인한다"는 입장과 "작성법 익히기"

### 4.1 문서의 입장

- "Goethe에서 사람은 기능을 쓰지 않습니다. 기능은 AI가 씁니다."(guide-human:9)
- "사람이 쓰기 편한 언어를 목표로 하지 않는다."(design:28)
- 사람이 소유하는 것은 어휘, 가정, 범위이고 가정은 AI가 초안을 내도 사람이 문장 단위로 확정한다(design:31, decisions.md:47).
- 근거로 든 조사: 쓰기 오답률이 읽기의 약 두 배(research.md:105), 판별 테스트를 물었을 때 올바른 판정이 40%에서 84%로 오름(research.md:129, 참가자 15명), 수동적 검토에서는 학습이 손상되고 인지적으로 관여하는 방식에서만 보존됨(research.md:115).
- 사람이 진술을 얼마나 정확히 판정하는지, 이 안내서가 도움이 되는지는 측정된 적이 없다(guide-human:259, README:211).

### 4.2 사람에게 요구되는 기술

| 기술 | 근거 |
| --- | --- |
| 절 순서대로 읽으며 절마다 정해진 질문을 던짐 | guide-human:33-43 |
| 단어를 일상어 느낌이 아니라 정의대로 읽음 | guide-human:49-68 |
| 표를 상태별로 묶어 읽고, 네 가지 끝마다 확인할 것을 확인 | guide-human:84-91 |
| 증거의 종류별로 보장하지 않는 것을 앎, 신뢰 목록을 읽음 | guide-human:97-115 |
| 판별 질문에 답함. "둘 다 아님"이 가장 중요 | guide-human:131-135 |
| 의미 diff를 세 단계로 읽음 | guide-human:168-172 |
| 조용히 약해지는 자리 열 곳을 의심함 | guide-human:180-191 |
| 어휘를 씀(상태 목록, define과 since, 사건의 효과) | guide-human:195-201 |
| 범위를 씀(경계가 드러나는 작은 세계) | guide-human:203-212 |
| 가정을 확정함, 가정을 줄임 | guide-human:214 |
| `examples`와 `approved:` 줄을 손으로 고침(대화형 절차가 없어서) | guide-human:145 |
| observes에 빠진 사건을 떠올림(도구가 찾지 못함) | guide-human:45 |

### 4.3 AI에게 요구되는 기술 (guide-ai)

- 형식: 8절, 번호, 표의 칸 수, emits 표기(guide-ai:46-107).
- 조건식 문법과 필드(guide-ai:121-153).
- 좋은 진술 아홉 가지: 모든 칸을 정직하게, impossible은 근거가 있을 때만, 조건은 짝으로, 내보내는 사건마다 불변식, 불변식은 표를 다시 적지 않음, resting, 가정 줄이기, delegated와 outside 구분, 기능의 경계(guide-ai:157-173).
- 구현 계약(guide-ai:175-200), 검사 결과 대응(guide-ai:202-216), 금지된 지름길(guide-ai:218-227), 보고 형식(guide-ai:229-259).

### 4.4 학습 대상 세 부류의 평가

| 부류 | 문서의 입장 | 문서에 있는 재료 | 자동 채점 | 비고 |
| --- | --- | --- | --- | --- |
| 읽기와 판정 | 사람의 핵심 업무 | guide-human 전체, 연습 1~6 전부 | 높음. 예측을 `expect`로 적어 `check`로 채점, 정답 대조, 명령 출력 조건 | "의도와 맞는가"라는 판정 자체는 정답이 없다. 레슨이 가상의 의도를 글로 주어야 채점된다. 도구가 못 잡는 판단은 3절 끝에 적음 |
| 어휘와 범위 작성 | 사람이 직접 씀 | guide-human §10 약 20줄, 연습 4(범위)와 연습 3(어휘의 단어 하나 교체) | 가능. 레슨 15, 16에서 `check`, `questions`, `diff` 조건을 확인함 | 어휘 문법을 설명한 문서가 없다(예시 파일과 guide-human:195-201뿐). 검사기가 해석하는 어휘 구성은 `Order.state`의 상태 목록, `define`, `event`의 `effect`뿐이고 `type` 줄과 다른 필드 선언은 읽지 않는다(goethe.py:351-384). 범위 파일의 형식 오류는 traceback으로 끝난다 |
| 기능 파일 작성 | AI의 일. 사람에게는 비목표 | guide-ai 전체(반말, AI 대상). 사람용 작성 교재는 없음 | 가능. 검사기가 작성 실수에 바로 반응함(레슨 4~9에서 확인) | 문서의 읽기 연습 자체가 사본을 고쳐 보는 방식이다(연습 2, 3, 6). 사람도 `examples`, `approved:`, 가정 문장은 손으로 쓴다. 조사 근거는 쓰기가 읽기보다 두 배 틀린다는 것이고, 관여하는 학습만 보존된다는 것이다 |

"프로토타이핑"에 해당하는 문서상의 흐름은 자연어 의도 → AI가 진술 초안 → 검사 → 사람이 질문에 답함이다(design:7-9, guide-ai:30-42).

## 5. guide-ai.md를 "자연어 의도 → 진술 초안"의 지침으로 쓰는 일

### 5.1 그대로 쓸 수 있는가

- 문서 스스로 그 용도라고 적는다. "AI에게 그대로 주는 작업 지침이다"(guide-ai:3), "AI에게 진술이나 구현을 쓰게 할 때 지침으로 준다"(decisions.md:18).
- 지침은 셸에서 `python3 goethe.py …`를 실행할 수 있고(guide-ai:35-39), 어휘와 범위 파일을 읽을 수 있으며(guide-ai:32), 참고 파일 다섯 개(guide-ai:270-278)를 경로로 볼 수 있다고 전제한다. 지침 안에 그 파일들의 내용은 없다.
- 지침의 범위는 진술 초안보다 넓다. 구현 코드 작성과 `test`까지 포함한다(guide-ai:36-37, 175-200).
- 분량은 278줄, 16,755바이트.

### 5.2 지침의 요약

작업 순서(guide-ai:32-42):

1. 요청, 어휘, 범위를 읽고 받는 사건과 내보내는 사건을 나열
2. 상태 × 사건 표를 펼쳐 요청이 말하지 않은 경우를 찾고, 추측할 수 없는 칸은 질문으로 남김
3. 기능 파일 작성
4. `check`를 통과할 때까지 고침
5. 구현 작성
6. `test`, 실패하면 구현을 고침
7. `questions`
8. `audit`
9. 보고

진술을 고치면 4번부터 다시 하고 `approved:`를 `unapproved`로 되돌린다(guide-ai:28, 42).

역할의 한계(guide-ai:19-26): `assumes`는 초안만, `examples`는 사람이 답한 것만 옮김, `approved:`는 건드리지 않음, 어휘와 범위는 고치지 않고 제안만 함.

금지된 지름길(guide-ai:220-225):

- 깨지는 불변식을 지우거나 느슨하게 고침
- `requires`를 낮춤
- 답을 모르는 칸을 `ignored`나 `impossible`로 채움
- 고정된 꼴로 쓸 수 있는 가정을 `opaque`로 씀
- 판정할 수 있는 요구를 `delegated`나 `outside`로 옮김
- 사람이 답한 예시를 고치거나 지움

보고 형식(guide-ai:233-257): 답해 주셔야 할 것 → 확인해 주셔야 할 가정 → 검사가 닿지 않는 곳 → 검사 결과 → 어휘와 범위에 대한 제안. 실패한 검사를 통과한 것처럼 쓰지 않는다(guide-ai:259).

### 5.3 자동 검증 고리에 필요한 것

| 순서 | 명령 | 보는 것 | 주의 |
| --- | --- | --- | --- |
| 0 | 파일 배치 | 기능 파일, 같은 폴더에 첫 줄이 `vocabulary <이름>`인 어휘 파일, 범위(`--world` 또는 같은 폴더의 `small.world`) | goethe.py:580-600. 장부 `.goethe-evidence.json`이 그 폴더에 쓰임 |
| 1 | `check <기능> [--world]` | 종료 코드 0, 1, 2와 `오류` 줄, 시나리오 | 종료 2는 파싱 오류 한 줄. 종료 1에는 traceback도 섞임 |
| 2 | `test <기능> --impl <구현>` | `불일치 발견`과 반례 | 구현을 쓰는 경우에만. 구현이 없으면 `tested` 증거는 얻을 수 없음 |
| 3 | `questions <기능>` | `사람이 답해야 하는 질문 N개`와 질문 블록 | 종료 코드는 항상 0. `check` 통과를 먼저 확인해야 함(통과 못 하는 진술에 `질문 0개`가 나옴, WO8) |
| 4 | `audit <기능>` | `요구 증거 미달 N건`과 신뢰 목록 | `unapproved`면 미달 0건이어도 종료 코드 1(AU2). 새 초안은 항상 unapproved(guide-ai:24) |
| 5 | `diff <이전> <이후>` | `약화`, `변경`, `추가`, `충돌`, `판정:` | 수정본이 있을 때. 종료 코드로는 동치를 알 수 없음 |
| 6 | 사람의 답을 `examples`에 옮기고 1번부터 다시 | | guide-ai:23, guide-human:137-145 |

실제로 돌려 본 것: 조사자가 지침의 형식대로 새 어휘 `Booking`과 새 기능 `HoldSeats`(49줄), 구현 `booking_service.py`를 손으로 써서 네 명령을 실행했다(`w/newdom/`).

- `check` → `상태 4 × 수신 사건 4 = 16칸`, `도달 가능한 상태 40개`, 통과, 0.07초
- `test` → `tested 58667 cases`, 통과, 0.51초
- `questions` → 변이 5개, 질문 3개, 0.07초
- `audit` → `L1  checked, monitored  미달`, `주의  승인되지 않은 진술입니다.`, 종료 코드 1

금지된 지름길 가운데 `diff`가 잡는 것과 못 잡는 것(실행 확인):

| 지름길 | diff의 표시 |
| --- | --- |
| 불변식 삭제 | `약화  I5 이(가) 삭제되었습니다` |
| 조건을 느슨하게 고침 | `변경  <번호>: 문장이 바뀌었습니다` |
| `requires` 낮춤 | `약화  I5: 요구 증거에서 checked 이(가) 빠졌습니다` |
| 기한을 `outside`로 옮김 | `약화  L1 이(가) 삭제되었습니다`, `추가  O2` |
| 예시와 어긋나는 동작 변경 | `충돌  E2 …` |
| `resting` 확대 | 잡지 못함(`판정: 동치`) |
| examples 절 삭제 | 잡지 못함(`판정: 동치`) |
| 처음부터 `ignored`로 쓴 칸 | 비교할 이전 판이 없음 |
| `opaque` 가정 | diff는 문장 변경으로만 표시. audit의 신뢰 목록에 `그중 기계가 확인할 수 없는 것: A2`로 나옴 |

### 5.4 도메인 제약에서 오는 한계

- 문서: 엔티티는 주문, 주문의 줄, 재고뿐이고 생애 주기는 `Order.state`에만, 사건의 효과는 `Stock.reserved` 증감만(guide-ai:263, guide-human:257, README:210).
- 코드:
  - 상태 목록은 `entity Order`의 `state`에서만 읽음(goethe.py:363-364)
  - 효과는 `stock of … reserved increases|decreases by …` 한 가지(goethe.py:394-396)
  - 필드는 `state`, `lines`, `sku`, `quantity`, `on_hand`, `reserved`로 고정(goethe.py:671-691)
  - 모음은 `orders`, `stocks`, `lines of`(goethe.py:184-198)
  - 범위는 `stock`과 `order` 줄만(goethe.py:319-335)
  - 가정과 타이머의 꼴은 `only after E, at most n in total` 하나(goethe.py:428-436)
  - 구현의 관찰 상태는 `order_state`와 `reserved`(goethe.py:1151)
  - 횟수는 3에서 포화(goethe.py:624)
  - `test`의 `위임 D1(예약 사건의 순서)은…` 문구는 고정(goethe.py:1208)
- 실험으로 본 경계:
  - 상태와 사건의 이름은 자유다. 좌석 예약(`HoldSeats`)처럼 "줄이 있는 주문 + 수량이 있는 재고" 모양이면 통과한다.
  - 재고와 무관한 기능도 엔티티 이름을 `Order`로 두면 통과한다. 문서 검토 기능 `ReviewDoc`(40줄)이 재고 줄이 없는 범위에서 `도달 가능한 상태 6개`, 통과(`w/newdom/n4/`).
  - 엔티티 이름을 `Booking`으로 바꾸면 `IndexError: list index out of range` traceback이 난다(N1).
  - 되돌아가는 생애 주기는 기한과 함께 쓸 수 없다. InReview → Draft → InReview로 돌아가는 표는 `상태 InReview 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다`, 시나리오 `Send(d1) → ReviewTimeout(d1) → Send(d1)`로 실패한다. 타이머가 주문마다 "합쳐 한 번"이기 때문이다.
  - `lifecycle Payment.state`라고 머리를 바꿔도 오류 없이 `Order.state`로 처리된다(V7).
- 그 밖의 한계: `policy`는 `none`만(goethe.py:561-563), `or`, 곱셈, `whenever`가 없음(guide-ai:153), 같은 칸의 조건 행은 둘까지(guide-ai:161, goethe.py:840-846), 기능 사이의 검사가 없음(guide-ai:268).
- 지침은 AI가 어휘와 범위를 고치지 못하게 한다(guide-ai:25). 기존 어휘에 없는 도메인의 의도를 받으면 지침상 AI가 할 수 있는 일은 "제안"과 "사람에게 알림"이다(guide-ai:263).
- 탐색 비용이 진술의 내용에 따라 크게 달라진다. 원본은 `check` 0.2초, `questions` 0.5초, `test` 0.9초. 수신 사건의 횟수를 세는 불변식 하나로 `check` 10.0초, `questions` 30.3초. 주문 5개 범위는 `check` 22.4초. 상한은 상태 20만 개이고 넘으면 실패 처리된다(README:130).

## 6. 함의: 레슨 콘텐츠의 형식

조사한 사실에서 따라 나오는 것만 적는다. 설계 결정은 아니다.

- **레슨은 대부분 데이터로 적을 수 있다.** 16개 레슨의 시작 상태가 모두 "원본 예시 + 문자열 치환 1~3곳"으로 만들어졌고, 성공 조건이 모두 "명령, 종료 코드, 출력에 있거나 없는 문자열, 장부의 항목"으로 적혔다. `test_goethe.py`의 `variant()`와 단언문이 이미 같은 모양이다. 레슨 하나는 지시문, 시작 파일의 치환 목록, 실행할 명령, 판정 규칙, 실수별 힌트(메시지 조각 → 설명), 정답 대조 문항으로 이루어진다.
- **코드로 남는 것은 세 가지다.** 검사기를 격리된 폴더에서 돌리는 실행기, 판정 규칙의 해석기, 출력 표시다. 폴더 격리가 필요한 이유는 장부가 폴더당 하나에 기능 이름으로 묶이고, 어휘를 폴더에서 이름으로 찾고, 기본 범위가 그 폴더의 `small.world`이기 때문이다.
- **판정에 쓸 기본 조건은 여섯 가지로 충분했다.** 종료 코드, 출력 포함과 불포함, `사람이 답해야 하는 질문 (\d+)개`, `요구 증거 미달 (\d+)건`, 장부 JSON의 항목, 기준 해답과의 `diff`가 `판정: 동치`. 마지막 조건은 "학습자의 수정이 기준과 같은 동작인가"를 문구와 무관하게 판정하지만, `resting`, examples, 승인 줄의 차이는 보지 못한다.
- **출력 문자열은 안정된 접점이 아니다.** 존댓말 개정 커밋 9808b0b 하나가 `goethe.py` 114줄과 `demo_output.txt` 58줄을 바꿨다. 문자열에 묶인 판정 규칙과 힌트는 메시지가 바뀔 때마다 깨진다. 구조화된 출력은 지금 없다.
- **종료 코드만으로는 부족하다.** 검사 실패와 검사기 충돌이 둘 다 1이고, `diff`의 0은 동치가 아니며, `questions`는 항상 0이고, `audit`는 미승인 초안에 항상 1이다. 학습자의 흔한 입력 실수 여러 가지가 traceback으로 끝난다.
- **기대 출력은 문서에서 베끼지 말고 검사기를 실행해 얻어야 한다.** README와 guide-human의 인용은 실제 출력과 다르게 줄여져 있다. `demo_output.txt`만 실제와 같다.
- **정답 대조 문항이 꼭 필요한 주제가 있다.** 절의 순서, `handled by`, 근거의 관련성, `resting`, 위임과 관할 밖의 분류, 범위의 여러 줄 주문은 도구가 판정하지 못한다.
- **쓰기 레슨에는 시간 상한이 필요하다.** 학습자가 쓴 불변식 하나나 주문 하나가 실행 시간을 0.2초에서 10~30초로 올렸다.
- **guide-ai는 프롬프트 데이터로 쓸 수 있지만 혼자서는 모자란다.** 참고 파일의 내용을 함께 주어야 하고, 진술 초안만 원하면 구현 단계를 빼야 하며, 사람용 "작성법" 본문으로 돌려 쓰려면 반말의 AI 대상 문장을 고쳐 써야 한다(decisions.md:54).
- **가르칠 수 있는 범위는 지금 프로토타입이 받는 것까지다.** `policy`, `proved`, `whenever`, 포매터, 승인 절차는 읽을거리로만 다룰 수 있다. 자유 주제의 프로토타이핑은 "주문 모양"의 도메인, 되돌아가지 않는 생애 주기로 좁혀진다.

## 관련 경로

- 실험 사본: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/curriculum`
- 실험 도우미와 스크립트: 같은 폴더의 `lab.py`, `t1.py`~`t12.py`, `fresh.sh`
- 새 어휘와 기능의 실험: 같은 폴더의 `w/newdom/` (`booking.goethe`, `hold_seats.goethe`, `hall.world`, `booking_service.py`, `n4/review.goethe`)
- 캡스톤 레슨의 해답 예: 같은 폴더의 `w/c1/v.goethe`