# 조사 보고: 검사기의 도메인 고정 범위와 코드 수정 없는 프로토타이핑 한계

## 0. 조사 방법과 경로

- 대상: `/Users/dlwlsgkdn/goethe/goethe-lang/prototype/goethe.py` (1,602줄) 전체와 예시 파일을 읽었다. 저장소는 수정하지 않았다 (`git status --short` 0줄).
- 실험 사본: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/domain-envelope` (아래에서 `<사본>`). 사본의 `goethe.py`는 저장소와 동일하다 (`diff -q` 일치).
- 실험 하나마다 `<사본>/exp/<실험 id>/`에 `commerce.goethe`, `small.world`, `place_order.goethe` 등을 복사해 한 군데만 고친 뒤, 그 폴더에서 `python3 <사본>/goethe.py check place_order.goethe`를 실행했다. 다른 명령을 쓴 경우는 표에 적었다.
- 기준선: 고치지 않은 사본에서 `check`는 "도달 가능한 상태 1232개, 전이 11022개", `python3 test_goethe.py`는 "Ran 15 tests … OK", `sh run_demo.sh` 출력은 `demo_output.txt`와 `diff`가 0줄(213줄 동일)이다. 뒤의 두 가지를 3절의 회귀 기준으로 썼다.
- 종료 코드: 0 통과, 1 검사 실패, 2 `GoetheError`("오류: …"). 파이썬 트레이스백도 종료 코드 1이라 검사 실패와 코드로는 구별되지 않는다 (`goethe.py:1593-1598`은 `GoetheError`만 잡는다).

## 1. 도메인이 코드에 박힌 지점 (`goethe.py` 줄 번호)

| 위치 | 고정된 내용 |
| --- | --- |
| `36` `TOK` | 식의 이름은 ASCII(`[A-Za-z_][A-Za-z0-9_]*`)만 토큰이 된다. 한글 상태 이름은 식 안에서 쓸 수 없다 (실험 k1). |
| `162-163` `Parser.term` | `stock of <경로>`만 엔티티 참조로 받는다. 결과 노드는 `("stockof", …)`. |
| `184-198` `Parser.coll` | 모음은 키워드 `orders`(185), `orders in <상태,…>`(187-192), `stocks`(194-195), `lines of <모음>`(196-197)뿐이다. 그 밖은 경로로 본다. |
| `235-238` `ev`의 `var` | 이름이 `world.orders`에 있으면 `("order", n)`, `enums`나 `world.stocks`에 있으면 맨 문자열. |
| `266` `ev`의 `count` | `count of E(x)`는 `(사건, 주문 id)`로만 센다. 인자는 주문이어야 한다. |
| `274-275` | `stockof` → `("stock", …)` 고정. |
| `314-316` `World` | 속성이 `stocks`, `orders` 둘뿐. |
| `319-335` `parse_world` | `stock <id>: on_hand <n>`(327-329), `order <id>: <sku> x <n>, …`(330-332)만 받는다. 그 밖의 줄은 오류(334). |
| `353-384` `parse_vocab` 분기 | `vocabulary`/`entity`/`define`/`event` 블록만 읽는다. `type` 줄은 어느 분기에도 없어 무시된다. |
| `360-364` | 엔티티 필드는 `one of`만 읽는다. 모든 엔티티의 열거값을 한 집합에 모으고(362), **`ent == "Order" and nm.strip() == "state"`일 때만 상태 목록이 된다(363-364).** |
| `379`, `381-383`, `394` | 사건의 매개변수 `(order, line)`은 읽지 않는다(379). `effect:`는 마지막 한 줄만 남는다(381-383). 효과는 정규식 `stock of ([\w.]+) reserved (increases\|decreases) by (.+)$` 하나뿐이다(394). |
| `407`, `416` | 문장 번호는 대문자 1개+숫자. 부속 절은 `if broken/requires/given/expect/since`. |
| `428-436` `parse_constraint` | 가정과 타이머의 꼴은 `<사건들>: only after <사건>, at most <n> in total` 하나. |
| `476`, `489-490` | `observes`의 `state :` 줄은 `f.observed_state`에 저장만 되고 어디서도 쓰이지 않는다 (grep 결과 이 두 줄뿐). |
| `493-494` | `lifecycle` 머리줄에서 `resting:`만 읽는다. `Order.state`라는 글자는 읽지 않는다. |
| `502-535`, `520-521` | 행은 6칸 또는 4칸. `emits`의 반복은 ` per line` 접미사 하나뿐. |
| `551` | `within (\d+) seconds of (\w+)\((\w+)\):` — 초 단위, 인자 1개. |
| `561-563` | `policy`는 `none`만. |
| `575` | 예시의 trace는 `(\w+)\((\w+)\)` — 사건 하나에 엔티티 하나. |
| `624` | `CAP = 3`: 사건 횟수를 3에서 포화시킨다. |
| `628-630`, `642-643` | 모델의 개체는 `order_ids`와 `skus`. 횟수는 `(사건, 주문)`별. |
| `651-653` `initial` | 상태는 정확히 세 튜플: (주문별 상태, 재고별 reserved, 횟수). 모든 주문이 `vocab.states[0]`에서 시작하고 reserved는 0. |
| `655-669` | `ostate`, `reserved`, `observe()` → (주문 상태 사전, 예약 사전). |
| `671-691` `Model.field` | 쓸 수 있는 필드가 닫힌 집합: 주문 `state`,`lines` / 줄 `sku`,`quantity` / 재고 `sku`,`on_hand`,`reserved`. |
| `693-700` `Model.coll` | `orders`/`stocks`/`linesof` 처리. |
| `702-707` `entities_for` | 정의의 첫 매개변수 **이름**이 `stock`이나 `order`일 때만 뺄셈 검사 대상을 만든다. 그 밖은 빈 목록. |
| `709-713` | 제약은 주문별. `step(st, evn, o)`: 모든 사건은 주문 하나를 가리킨다. |
| `738` | 조건 칸의 변수 이름이 `order`로 고정. |
| `746-762` | `per line`은 주문의 줄을 돌며 `(이름, 주문, sku, quantity)`를 내보낸다. 효과는 reserved 벡터에만 적용. 오류 문구 `Stock({sku}).reserved`(762). |
| `836-846` `closure` | 한 칸에 전이 행이 여럿이면 **정확히 2개이고 구문상 `X` / `not X`**여야 한다. |
| `862-865` | 머물 수 없는 상태가 있으면 타이머와 within이 반드시 있어야 한다. |
| `889`, `923`, `929-964` `explore` | 기한과 타이머 검사가 주문별. 메시지 "(주문 {o})"(942). 탐색은 `order_ids × received`(963-964). |
| `1073-1074` `cmd_check` | 머리말 "주문 N개, 재고 M종". |
| `1134-1153` `cmd_test` | 구현은 `Service` 클래스(1140), `world_dict`는 `{"stocks": {sku: on_hand}, "orders": {id: [(sku, qty)]}}`(1143-1144), `compare`는 `obs["order_state"]`, `obs["reserved"]`와 문구 "주문 …, 예약 …"(1147-1153). |
| `1208` | "위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다"가 기능과 무관하게 항상 출력된다. |
| `1254-1261` `distinguish` | `m1.order_ids × m1.f.received`, 비교는 `observe()`. |
| `1313-1315` `cmd_questions` | "[{o} 의 주문 내용: sku x qty]". |
| `1434`, `1447-1452`, `1470` `cmd_monitor` | 로그 필드 `t`, `dir`, `event`, `order`, 줄 단위 사건은 `sku`, `qty`. |

저장소 문서도 같은 한계를 적고 있다: `README.md:210`, `docs/guide-human.md:257`, `docs/guide-ai.md:263`, `docs/decisions.md:91`. 예시 쪽 접점은 `order_service.py:3-7, 10-27`, `test_goethe.py:18-20, 51, 134-139`(로그 레코드의 `order`/`sku`/`qty` 키를 테스트 안에서 직접 쓴다).

## 2. 코드 수정 없이 바꿀 수 있는 것 (실험)

### a. 상태 이름 바꾸기, 상태 추가

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| a1 | `Paid`→`Settled` (어휘+기능) | 통과 | "도달 가능한 상태 1232개" |
| a1 | 위 상태에서 `test … --impl order_service.py` | 실패(1) | "사건은 같지만 상태가 다릅니다: 주문 {'o1': 'Paid', …}" — 구현도 같이 고쳐야 한다 |
| a1 | 위 상태에서 `questions`, `monitor … log_ok.jsonl` | 동작 | 변이 7개 / "결과: 통과" |
| a1b | 어휘에서만 이름 변경 | 오류(2) | "식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): '…orders in AwaitingPayment, Paid where…', 토큰 23" — 없는 상태라고 말해 주지 않는다 |
| a2 | 첫 상태 `Draft`→`New` | 통과 | 1232개 |
| a3 | 어휘의 상태 순서만 변경 (`AwaitingPayment` 먼저) | 실패(1) | "도달 가능한 상태 1개", 공허함 8건 — 시작 상태는 "목록의 첫 번째"로 암묵 결정된다 |
| a4 | 어휘에만 `Shipped` 추가 | 실패(1) | "빈칸: 상태 Shipped 에서 사건 Submit 에 대한 행이 없습니다" 외 4건 |
| a5 | 기능에만 `Shipped` 행 추가 | 실패(1) | "lifecycle #13: 어휘에 없는 상태 Shipped" |
| a5b | `next` 칸 오타 `Payed` | 실패(1) | 닫힘 검사는 통과. 탐색에서 "빈칸에 도달: 상태 Payed 에서 사건 Submit" 등 증상으로만 드러난다 (`next`는 정적으로 검사하지 않음: `closure` 816-829는 `in`만 본다) |

### b. 수신 사건, 송신 사건 추가

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| b1 | 상태 `Shipped` + 수신 `Ship` + 송신 `OrderShipped` + 행 4개 | 실패(1) | 닫힘은 "상태 5 × 수신 사건 6 = 30칸" 통과. 탐색이 "[L1] … (o1 의 상태 Shipped)", "[I2] 불변식이 깨집니다 / Submit(o1) → PaymentApproved(o1) → Ship(o1)"를 찾는다 |
| b1 | 이어서 L1, I2에 `Shipped` 추가 | 통과 | "도달 가능한 상태 1872개, 전이 21982개" |
| b1 | `questions` | 동작 | 질문 3개, 새 행 "#13 의 emits OrderShipped" 포함 |
| b1 | `test`(고치지 않은 구현) | 트레이스백(1) | `AttributeError: 'Service' object has no attribute '_on_Ship'` |
| b1 | `diff 원본 → 변경본` | 동작, 단 누락 | "동작의 차이 없음" — 이전 진술의 수신 사건만 돌기 때문(`1255`). 보증의 변화로 I2, L1만 나온다 |
| b2 | 송신 사건을 선언만 함 | 실패(1) | "observes 의 송신 사건 CustomerNotified 을(를) 내보내는 행이 없습니다" |
| b3 | 선언 없이 행에서 내보냄 | 실패(1) | "lifecycle #5: observes 에 없는 송신 사건 CustomerNotified" |
| b4 | 새 송신 사건 2개 (일반, `per line`), 어휘에 event 블록 없음 | 통과 | "#5 … emits CustomerNotified(o1), LinePicked(o1, A, 2), LinePicked(o1, B, 1), OrderConfirmed(o1)". 그 횟수에 대한 불변식 2개도 통과 |
| b5 | 어휘에 새 event + `reserved decreases` 효과 | 동작 | 효과가 적용되어 I2가 깨진다 (정당한 검출) |
| b5b | 효과를 `on_hand decreases`로 | 오류(2) | "효과를 해석하지 못했습니다: stock of line.sku on_hand decreases by line.quantity" |
| b5c | `effect:` 두 줄 | 조용히 마지막 줄만 적용 | I1 위반으로 드러남 |

### c. 새 불변식, 새 예시

| id | 추가한 문장 | 결과 |
| --- | --- | --- |
| c1 | `for every order in orders in Paid: count of OrderConfirmed(order) equals 1` | 통과 |
| c2 | `sum of line.quantity for line in lines of orders in AwaitingPayment, Paid at most sum of stock.on_hand for stock in stocks` | 통과 |
| c3 | `… count of Submit(order) at most 1` | 실패, 반례 "Submit(o1) → Submit(o1)" |
| c4 | `for some order in orders: order.state equals Draft` | 실패, 반례 "Submit(o1) → Submit(o2) → Cancel(o3)" |
| c5 | `for every order in orders: for every line in order.lines: line.quantity at least 1` | 통과 |
| c8, c9, c10, c11, c12, c14 | `not (… and …)`, `sum of 1 for …`, 변수 두 개의 이중 한정, 주문 이름 `o1` 직접 사용, 정의 호출, `is one of` | 모두 통과 |
| c13 | `for every order in orders in Paid: all_lines_fit(order)` | 실패, 반례 제시 (정당) |
| c6a / c6b / c6c | `count of Submit(order) at most 2` / `at most 3` / `less than 4` | 실패 / **통과** / **통과** — 실제로는 Submit이 무한히 올 수 있으므로 c6b, c6c는 거짓 통과다 (`CAP=3`, `624`, `719`) |
| c7a / c7b / c7c | `or` / `*` / `whenever` | 오류(2) "해석되지 않은 부분이 남음" (토큰 11 / 16 / 1) |
| c15 | `count of Bogus(order) equals 0` (없는 사건) | **통과** — 사건 이름을 검증하지 않는다 |
| c16 / c17 | `order.total` / `for every order in customers` | 오류(2) "알 수 없는 필드: total" / "알 수 없는 이름: customers" |

| id | 추가한 예시 | 결과 |
| --- | --- | --- |
| ce1b, ce5, ce8, ce9 | 올바른 trace와 expect (`count of`, `sum of`, `available(stock of A) equals 1` 포함) | 통과 |
| ce2 | 틀린 expect | "충돌 E3 …", 실패(1) |
| ce3 | 없는 주문 `Submit(o9)` | 트레이스백 `KeyError: 'o9'` |
| ce4 | 사건 오타 `Sumbit(o1)`, expect `o1.state equals Draft` | **통과** — 없는 사건은 조용히 건너뛴다 (`run_example` 1003-1004) |
| ce6 | `handled by` 행을 지나는 trace | 통과 (그 걸음은 조용히 무시) |
| ce1 | `stock of A.reserved equals 0` | "충돌" — 실제로는 식 오류인데 충돌로 표시된다 (`1007-1008`이 `GoetheError`를 삼킨다) |
| r2 | 인자 2개인 사건 `Merge(o1, o2)`가 섞인 trace | 통과 — 그 사건이 trace에서 통째로 사라진다 (`575`) |

### d. 새 가정, 두 번째 타이머

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| d1 | `A3 opaque: …` + if broken + requires assumed | 통과 | |
| d2 | `A3 Cancel: only after Submit, at most 1 in total` | 통과 | |
| d3, d3b | `A3 Cancel: at most 1 in total`, `A3 Submit: never after Cancel` | 오류(2) | "A3: 가정의 형식을 해석하지 못했습니다" |
| d4 | if broken 없는 가정 | 실패(1) | "가정 A3: 깨졌을 때의 동작(if broken)이 없습니다" |
| d5 | 같은 사건에 가정 두 개 (A1과 A3가 모두 PaymentApproved를 제약) | 실패(1) | "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다" — 나중 가정이 앞의 것을 조용히 덮어쓴다 (`644`) |
| d7 | `at most 5` | 실패(1) | CAP=3이라 5에 도달하지 못해 사실상 무제한이 된다 |
| dt1 | 타이머 T2 `ReminderDue` + 수신/송신 사건 + 행 3개 | 통과 | "상태 4 × 수신 사건 6 = 24칸", `questions`에 "#13 의 emits ReminderSent" 질문 |
| dt2 | 타이머의 if broken 삭제 | 실패(1) | "타이머 T1: 깨졌을 때의 동작(if broken)이 없습니다" |
| dt3 | 타이머 삭제 | 실패(1) | "머물 수 있다고 선언하지 않은 상태 AwaitingPayment 에 타이머와 within 문장이 없습니다" 외 |
| dt4 | 두 번째 기한 L2 | 통과 | "기한 2개의 조건" |
| dt5, dt6 | `within 3 days of`, 타이머를 `30 seconds after …` 꼴로 | 오류(2) | "L1: within 문장을 해석하지 못했습니다" / "T1: 가정의 형식을 해석하지 못했습니다" |

### e. 어휘의 define 추가, 변경

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| e1 | `define is_open(order)` 추가 후 불변식에서 사용 | 통과 | 불변식 6개 |
| e2 | 매개변수 2개인 `fits(stock, line)`으로 `all_lines_fit` 재작성 | 통과 | `questions`가 "정의 fits 의 'at least' → more than ⇒ E1, E2"를 만든다 |
| e3 | `at least`→`more than` (안내서 연습 3) | 실패(1) | "충돌 E1", "충돌 E2" |
| e4 | `available`을 `stock.on_hand`로 | 실패(1) | "[I1] 불변식이 깨집니다 / Submit(o1) → Submit(o3)", "#2 공허함" |
| e5 | 뺄셈이 있는 정의, since 없음 | 실패(1) | "정의 headroom: 뺄셈에 since 근거가 없습니다", "[define headroom] 뺄셈 결과가 음수입니다 (0 - 1)" |
| e6 | 매개변수 이름이 `line`인 뺄셈 정의 (`line.quantity - 5`) | **통과** | 뺄셈 검사가 조용히 생략된다 (`702-707`) |
| e7 | 매개변수 없는 정의 `total_reserved()` | 통과 | |
| e8 | 자기 자신을 부르는 정의 | 트레이스백 | `RecursionError` |
| e9, e9b | 없는 정의, 인자 수 틀림 | 오류(2) | "어휘에 없는 정의: nosuch" / "알 수 없는 이름: stock" |

### f. 범위 파일

이 기기의 CPython 3.9.6, `/usr/bin/time -p`의 real 값이다. 브라우저 안 실행 속도는 미확인이다.

| 주문 수 | 상태 | 전이 | check | questions | diff | test --walks 0 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 11 | 33 | 0.06s (실패: "#2 공허함") | | | |
| 2 | 112 | 666 | 0.07s 통과 | | | |
| 3 (기준) | 1,232 | 11,022 | 0.20s | 0.50s | 0.27s | 0.42s (기본 walks 2000이면 0.91s, "tested 77109 cases") |
| 4 | 12,760 | 151,965 | 1.80s | 5.63s | 2.79s | 5.54s |
| 5 | 136,256 | 2,027,760 | 24.41s 통과 | 77.90s | 미측정 | 미측정 |

기본 상한은 200,000 상태다 (`879`). 조건 칸에서 횟수 하나를 더 추적하면 3주문에서도 1,232 → 33,759 상태가 된다 (실험 i6b).

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| f2_1stock, f2_4stocks, f4_3lines | 재고 1종 / 4종 / 줄 3개인 주문 | 통과 | 1232 / 1160 / 1232 상태 |
| f3_plenty | on_hand를 모두 99로 | 실패(1) | "[lifecycle #2] 공허함: 이 행에 도달하는 시나리오가 없습니다" — 범위는 모든 행이 쓰이도록 골라야 한다 |
| f3_zero | on_hand를 모두 0으로 | 실패(1) | 공허함 6건, E1·E2 충돌 |
| f4_dupsku | 한 주문에 같은 sku 두 줄 | 실패(1) | "[I1] 불변식이 깨집니다" — 어휘의 `unique by sku`는 검사하지 않는다 |
| f4_nolines | `order o1:` (줄 없음) | 트레이스백 | `AttributeError: 'NoneType' object has no attribute 'group'` |
| f4_nolines_dash | `order o1: -` | 통과 | 줄 0개인 주문이 된다 |
| f4_unknownsku | 재고에 없는 sku | 트레이스백 | `KeyError: 'Z'` |
| f5_extra_attr | `order o1: A x 2, B x 1 total 30000 customer c1` | 통과 | 덧붙인 속성은 조용히 버려진다 |
| f5_stock_extra | `stock A: on_hand 3 reserved 1` | 트레이스백 | `AttributeError` |
| f5_other_entity | `customer c1: vip` | 오류(2) | "세계 파일을 해석하지 못했습니다: customer c1: vip" |
| f6_noorders | 주문 0개 | 트레이스백 | 공허함 9건 뒤 `KeyError: 'o1'` |
| g7 | 주문 이름 `o1..o3`→`t1..t3` (예시도 함께) | 통과 | 개체 이름은 자유 |

범위의 이름(`world tiny` 등), 재고 이름, 어휘·기능·정의·사건의 이름, 어휘 파일의 이름은 자유다 (`find_vocab` 580-588은 첫 줄의 `vocabulary <이름>`으로 찾는다).

### g. 엔티티 이름을 Order가 아닌 것으로

| id | 바꾼 것 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| g1 | 어휘의 `entity Order`→`entity Ticket` | 트레이스백 | "lifecycle #1: 어휘에 없는 상태 Draft" 12건 뒤 `IndexError: list index out of range` (`652`) |
| g2 | 머리줄만 `lifecycle Ticket.state`, observes의 state를 `Ticket.state, Banana.peel`로 | **통과** | 두 글자열 모두 장식이다 |
| g3 | 조건 칸에서 `order` 대신 `ticket` | 오류(2) | "알 수 없는 이름: ticket" |
| g4 | 한정 변수, within의 변수, 정의의 매개변수 이름을 `ticket`으로 | 통과 | 이 세 곳의 변수 이름은 자유 |
| g5 | `for every order in tickets` | 오류(2) | "알 수 없는 이름: tickets" |
| g6 | 범위 파일의 `order`→`ticket` | 오류(2) | "세계 파일을 해석하지 못했습니다: ticket o1: A x 2, B x 1" |
| g8 | 둘째 엔티티 `Shipment`의 열거값 `Packed`로 `orders in Packed` | **통과** | 열거값이 한 집합에 섞여 공허하게 참이 된다 (`362`) |
| v1 | 어휘에서 `type` 두 줄, `entity OrderLine`, `entity Stock`, `lines :` 줄 삭제 | 통과 | 1232 상태 그대로 — 이 선언들은 검사에 쓰이지 않는다 |
| r1 | 한 기능에 둘째 `lifecycle Shipment.state` 표 | 실패(1) | 행이 한 표로 합쳐지고 둘째 머리줄의 `resting`이 첫째를 덮어쓴다. 기능 하나에 생애 주기는 하나다 |

결론: 엔티티 이름은 못 바꾼다. 바꿀 수 없는 글자는 `entity Order`, `orders`, 조건 칸의 `order`, 범위 파일의 `order`/`stock`, `stocks`, `stock of`, `lines`, `sku`, `quantity`, `on_hand`, `reserved`, `per line`이다.

### h. 재고와 무관한 순수 상태 기계

| id | 내용 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| h1 | 문서 승인: 어휘는 `entity Order / state : one of Draft, InReview, Approved, Rejected` 한 블록, 범위는 `order d1: -`, `order d2: -` (재고 0종), 타이머 `ReviewTimeout`으로 자동 반려, 불변식 4개, 기한 1개 | 통과 | "범위 docs: 주문 2개, 재고 0종", "도달 가능한 상태 64개, 전이 240개" |
| h1 | `questions` / `audit` | 동작 | 변이 3개, 질문 0개 / 미달 4건으로 실패(정상) |
| h1 | `test --impl doc_service.py` (직접 쓴 40줄 구현, `observe()`가 `{"order_state": …, "reserved": {}}`를 돌려줌) | 통과 | "tested 6512 cases". "위임 D1(예약 사건의 순서)…" 문구가 그대로 나온다 |
| h1 | `monitor` (로그 키 `order`) | 동작 | "기한 L1 위반: d2 가 200s 의 ReviewRequested 이후 259200초 안에…" |
| h1 | 로그 키를 `doc`으로 | 트레이스백 | `KeyError: 'order'` |
| h2 | 반려 뒤 재제출 (`Rejected × Submit → InReview`) | 실패(1) | "[L1] 상태 InReview 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 / Submit(d1) → ReviewTimeout(d1) → Submit(d1)" — 제약이 "in total"뿐이라 순환 뒤에는 타이머가 없다 |
| h2b | 위에서 한도를 `at most 3`으로 | 실패(1) | 49,729 상태, 같은 오류가 세 바퀴 뒤에 다시 나온다 |
| h3 | 할 일 목록: `Open ↔ Done → Archived`, 모든 상태가 resting, 가정·타이머·기한 없음(`none`) | 통과 | "도달 가능한 상태 100개" — 타이머가 필요 없는 순환은 된다 |
| h3b | 위에 참인 불변식 `orders in Done: count of TaskCompleted equals count of TaskReopened + 1` | **실패(1)** | 7걸음 반례. 횟수가 3에서 포화해 생긴 거짓 경보다 |
| h4 | 좌석 예약: 재고를 "회차별 좌석 수", 주문을 "예약"으로 재해석. 상태·사건·정의 이름은 모두 새로 지음 | 통과 | "도달 가능한 상태 1120개, 전이 11484개" |

파일: `<사본>/exp/h1/approve_doc.goethe`, `<사본>/exp/h3/todo_list.goethe`, `<사본>/exp/h4/book_seats.goethe`.

### i. 주문의 다른 속성(금액, 고객)을 조건에 쓰기

| id | 시도 | 결과 | 핵심 출력 |
| --- | --- | --- | --- |
| i1 | 어휘에 `total : Money`, 범위에 `total 30000`, 조건에 `order.total at least 10000` | 오류(2) | "알 수 없는 필드: total" |
| i2 | `order.customer` | 오류(2) | "알 수 없는 필드: customer" |
| i4 | 우회: 가짜 재고 `stock amount: on_hand 999`와 가짜 줄 `amount x 150`으로 금액을 표현, `sum of line.quantity for line in order.lines where line.sku equals amount` | 통과하지만 왜곡 | "emits … StockReserved(o1, amount, 150)" — 금액이 예약 사건으로 새어 나간다 |
| i3c | 한 칸에 조건 3개 (맞고 소액 / 안 맞음 / 맞고 고액) | 실패(1) | "조건 확인 필요: Draft × Submit 의 조건들이 서로 배타적이고 전체를 덮는지 구문만으로는 알 수 없습니다" |
| i5 | 뜻은 서로 반대지만 `X`/`not X` 꼴이 아닌 두 조건 | 실패(1) | 같은 메시지 |
| i6 | 조건 칸에 `count of Submit(order) less than 2` | 오류(2) | "횟수를 추적하지 않는 사건: Submit" — 횟수는 불변식·기한·예시·제약에 나온 사건만 추적한다 (`636-640`) |
| i6b | 같은 사건을 불변식에서도 언급 | 통과 | 33,759 상태. 사건 횟수를 재시도 한도 같은 "주문별 계수기"로 쓸 수 있다 (3까지) |
| i7 | 어휘의 정의 안에서 `count of` | 오류(2) | "횟수를 추적하지 않는 사건: OrderRejected" |

> **덧붙임 (2026-12-25, PG-21).** 위 표는 2026-11-22의 검사기에서 잰 기록이고 그대로 둔다. goethe 2의 2단계까지 끝난 지금의 검사기로 같은 뜻의 진술을 다시 돌리면 여섯이 다르다. i1과 i2는 금액과 고객을 어휘의 필드로 선언하고 범위에 값을 적으면 통과한다(`goethe-lang/docs/decisions.md`의 결정 42). 그래서 아래 결론의 금액, 고객, 다른 엔티티 참조도 지금은 쓸 수 있다. i3c와 i5는 통과한다(한 칸의 갈래는 몇 개든 되고, 탐색이 도달한 값마다 정확히 하나만 성립하면 된다. 결정 259). i6도 통과한다(조건 칸의 `count of`가 적은 사건도 센다. 횟수는 3에서 멈춰 세므로 그 너머는 `주의` 줄이 알린다). i7은 여전히 종료 2이지만 까닭이 다르다("정의는 인자로 받은 개체의 필드만 읽습니다(결정 103)").

결론: 주문의 정적 속성은 줄(`sku x 수량`)뿐이다. 금액, 고객, 문자열, 다른 엔티티 참조는 쓸 수 없다.

### 덧붙임: 조용히 통과하는 것과 트레이스백

- 조용한 통과 또는 무시: ce4(사건 오타), r2(인자 2개 사건), c15(없는 사건의 횟수), c6b·c6c(CAP 거짓 통과), g2(머리줄과 observes state), g8(열거값 섞임), d5(겹친 가정), b5c(효과 여러 줄), e6(뺄셈 검사 생략), f5_extra_attr(범위의 덧붙인 속성), v1(type과 다른 엔티티 선언), b1의 diff(새 수신 사건).
- 트레이스백(종료 코드 1): ce3, f6_noorders(`KeyError`), e8(`RecursionError`), f4_nolines, f5_stock_extra(`AttributeError`), f4_unknownsku(`KeyError`), g1(`IndexError`), test에서 처리기 없는 사건(`AttributeError`), monitor에서 `order` 키 없는 로그(`KeyError`).
- 한글: 상태 이름을 한글로 바꾸면 오류(2) (k1). 식에 나오지 않는 사건 이름은 한글이어도 통과한다 (k2, k3).
- 오류 메시지에는 파일의 줄 번호가 없다. 식 오류는 식 원문과 토큰 번호만 준다 (`94`).

## 3. 완전히 다른 도메인: 회의실 예약

### 쓰고 싶은 진술과 지금 막히는 곳

엔티티 `Room(capacity)`, `Reservation(room, slot, party, state: Requested, Held, Confirmed, Cancelled, Expired)`, 조건 "같은 방 같은 시간에 Held나 Confirmed인 다른 예약이 없고 정원에 맞음", 불변식 "겹치는 예약이 둘 이상 없음", 타이머 `HoldTimeout`. 이 파일을 고치지 않은 검사기에 주면 첫 식에서 멈춘다:

```
오류: 식을 해석하지 못했습니다 (':' 가 필요함): 'for every other in reservations in Held, Confirmed: not clash(other, reservation)', 토큰 5
```

### 일반화해야 하는 것과 실측

"엔티티와 필드를 어휘에서 읽는다"를 두 단계로 나눠 봐야 한다.

**단계 A: 이름과 정적 필드를 어휘·범위에서 읽기.** 사본에서 실제로 패치해 보았다.

- 패치: `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/domain-envelope/spike/patch_spike.py`, 결과 `…/spike/goethe.py`, 원본 `…/spike/goethe_orig.py`.
- 크기: `diff` 기준 **67줄 추가, 38줄 삭제**.
- 바꾼 곳 (원본 줄 번호): `Parser.term`(162-163, `<종류> of`), `Parser.coll`(184-198, `<이름> in <상태들>`), `ev`(237, 275), `Vocab`·`World`(304-316), `parse_world`(319-335, `<종류> <id>: <필드> <값>, …`로 일반화하되 `A x 2` 줄 표기는 유지), `parse_vocab`의 entity 분기(355-364, 모든 엔티티의 필드와 상태 필드 기록), `parse_feature`(494 뒤, 머리줄에서 대상 엔티티 읽기), `load`(594-598), `Model.__init__`(628), `Model.field`(673-691), `Model.coll`(693-700), `Model.entities_for`(702-707), `Model.step`의 변수 이름(738), `world_dict`(1143-1144, `entities` 키 추가).
- 방법: 내부 표현의 꼬리표 `"order"`를 "생애 주기의 대상"이라는 뜻으로 그대로 두고, 겉의 이름(모음 이름, 조건 칸의 변수, 범위 파일의 키워드, 정적 필드)만 어휘에서 읽게 했다. `Stock.reserved`와 효과 처리는 건드리지 않았다.

회귀 결과:

```
$ python3 -m unittest test_goethe      →  Ran 15 tests in 5.225s / OK
$ sh run_demo.sh > out.txt; diff out.txt demo_output.txt   →  차이 없음 (213줄 동일)
```

새 도메인 결과 (`…/spike/booking/`의 `booking.goethe`, `small.world`, `reserve_room.goethe`):

| 명령 | 결과 |
| --- | --- |
| `check reserve_room.goethe` | "상태 5 × 수신 사건 4 = 20칸", "도달 가능한 상태 4352개, 전이 32608개", "결과: 통과" |
| 정의에서 겹침 조건을 뺀 변경본 `check` | "[I1] 불변식이 깨집니다 / Request(r1) → Request(r2)", "충돌 E1" |
| `questions` | 변이 6개, 질문 3개 |
| `diff` (타임아웃 뒤 상태 변경본) | "이전: r1: Held → Expired … / 이후: r1: Held → Cancelled …" |
| `test --impl room_service.py` | "tested 57073 cases" 통과. 단 구현이 `order_state`, `reserved`라는 주문 도메인의 키 이름을 써야 했다 |
| `monitor` | "기한 L1 위반: r1 가 0s 의 HoldPlaced 이후 600초 안에…" 검출. 단 로그 키는 `order` |
| 엔티티를 실제로 `Ticket`으로 바꾼 주문 접수 (`…/spike/ticket/`) | 통과, 1232 상태 |

패치 뒤에도 남은 도메인 흔적: "범위 small: 주문 3개, 재고 0종", "[r1 의 주문 내용: ]", "위임 D1(예약 사건의 순서)…".

> **덧붙임 (2026-12-25, PG-21).** 지금의 검사기는 첫 줄에 "범위 small: 대상의 인스턴스 3개"라고 적고, 위임의 그 문구는 없어졌다. 셋 가운데 남은 것은 `questions`의 "주문 내용" 하나다(대상에 목록 필드가 있거나 적을 필드가 없을 때). 이 목록에 없던 것으로는 예시나 로그가 범위에 없는 개체를 가리킬 때의 "범위 … 에 없는 주문"이 남아 있다.

패치로 달라진 동작 (저장소 예시는 해당 없음): 머리줄의 엔티티가 어휘에 없으면 오류가 된다 (g2가 통과에서 "lifecycle 의 대상 Ticket.state 이(가) 어휘에 없습니다"로). 범위 파일의 `order d1: -`와 덧붙인 속성은 오류가 되고, `order d1:`는 받는다.

이 패치는 실험용이다. 위 15개 테스트, 데모 출력, 직접 쓴 두 도메인(예약, Ticket) 밖에서는 검증하지 않았다. 복수형은 "이름+s"로만 만들고 타입 검사는 없다.

**단계 B: 일반 상태와 접점.** 패치하지 않았다. 아래 줄 수는 코드를 읽고 어림한 추정이며 미확인이다.

| 작업 | 바꿀 곳 | 추정 | 위험 |
| --- | --- | --- | --- |
| 임의 엔티티의 변하는 필드와 일반 효과 (예: 잔액, 사용 횟수) | 상태 튜플의 둘째 성분(`651-653`), `reserved`/`observe`(658-669), 효과 정규식(394), `step`의 효과 적용(756-762), 초깃값을 범위에서 읽기 | 40~60줄 | `observe()`의 모양이 `compare`(1147-1153)와 `distinguish`(1261)에 묶여 있다 |
| 구현 접점과 로그 형식 | `world_dict`, `compare`, `cmd_monitor`(1452, 1470) | 30~50줄 + `order_service.py`(95줄)와 로그 2개 | **기존을 깨는 유일한 지점.** `test_goethe.py:134-139`가 `order`/`sku`/`qty` 키를 직접 쓰고, 15개 중 `test`·`monitor`를 거치는 테스트가 이 접점에 걸린다. 옛 키를 계속 받으면 안 깨진다 |
| `per line`의 일반화 | 520-521, 746-755, 1470 | 20~30줄 | 송신 사건 튜플의 모양이 구현 접점의 일부다 |
| 출력 문구 | 942, 1073-1074, 1152, 1208, 1313-1315, 762 | 10~15줄 | `test_goethe.py`가 확인하는 문자열은 모두 도메인과 무관해서("상태 상한 100개에 걸려", "판정: 동치", "가정 A1 위반으로 처리" 등) 테스트는 안 깨진다. `demo_output.txt`와 README·안내서의 인용은 다시 만들어야 한다 |
| 정적 검증 (없는 사건·상태·필드, 열거값의 소속, 줄 번호) | `closure`, 파서 | 60~100줄 | 지금 조용히 통과하던 진술이 오류가 된다 |

**단계 C: 언어 차원의 빈 곳.** "필드를 어휘에서 읽기"로는 풀리지 않는다. 설계 결정이 먼저 필요하다.

- 순환하는 생애 주기의 타이머와 가정: 꼴이 "in total"뿐이다 (428-436, 709-711). 구독 결제의 매달 갱신, 재제출이 여기에 걸린다 (실험 h2).
- 한 칸의 조건이 2개, `X`/`not X` 꼴로 제한 (836-846). `or`와 곱셈 없음. 탐색 중 "정확히 하나만 성립"을 보는 검사는 이미 있다 (740-741, 982-985).
- 사건이 엔티티 하나만 가리킨다 (713, 575, 551, 963-964, 1179-1180, 1254-1255, 1452). 이체, 병합, 금액이 딸린 사건은 탐색 루프 전체를 바꿔야 한다.
- 기능 하나에 생애 주기 하나 (실험 r1). 상태를 가진 엔티티가 둘이면 안 된다.
- 개체는 범위 파일에 고정이고 모두 첫 상태에서 시작한다 (628, 652). 실행 중 생성은 없다.
- 횟수 포화 `CAP=3`이 거짓 통과(c6b)와 거짓 경보(h3b)를 모두 만든다.

### 판단

- "이름과 정적 필드를 어휘에서 읽는" 수준은 기존 예시와 `test_goethe.py`를 깨지 않고 가능하다. 근거는 위 실측이다 (+67/−38줄, 15개 테스트 통과, 데모 출력 동일, 회의실 예약이 다섯 명령에서 동작).
- "일반 상태"까지 가면 깨질 수 있는 곳은 구현 접점과 로그 키 하나로 좁혀진다. 옛 이름을 함께 받으면 피할 수 있다는 것은 코드 구조상의 판단이며 실험하지 않았다.
- 회귀 테스트 15개는 모두 주문 접수 하나를 대상으로 한다. 새 도메인에서 일반화가 옳은지 알려 주는 기준은 저장소에 없다.

## 4. 결론

**(가) 검사기를 고치지 않은 v1이 열어 줄 수 있는 범위.** 사용자는 "주문·재고의 뼈대" 안에서는 거의 모든 것을 바꿀 수 있다. 상태·사건·정의·개체의 이름, 상태와 수신·송신 사건의 추가, 표의 행, `for every`/`for some`/`sum of`/`count of`/`and`/`not`/비교로 짠 불변식, 예시, 고정된 꼴의 가정, 두 번째 타이머와 기한, 어휘의 정의, 범위의 주문 수(1~4개는 2초 안, 5개는 check 24초·questions 78초)와 재고·줄 구성이 실험에서 모두 동작했고, 틀린 변경에는 반례가 나왔다. 뼈대를 재해석하면 두 부류가 더 열린다: 재고를 쓰지 않는 순수 상태 기계(문서 승인 h1, 할 일 목록 h3)와 수량을 한도에서 빌려 쓰는 예약(좌석 h4). 열리지 않는 것은 엔티티 이름 바꾸기, 주문의 속성(금액·고객), 타이머가 걸린 순환, 한 칸의 3갈래 조건, `or`·곱셈, 한글 상태 이름, 둘째 생애 주기다. 또 사용자는 `entity Order`, `orders`, `order`, `stock of`, `lines`, `per line` 같은 고정 낱말을 그대로 써야 하고 출력에는 "주문 2개, 재고 0종" 같은 문구가 나온다. `check`·`questions`·`diff`·`audit`는 글만으로 돌지만 `test`는 사용자가 쓴 파이썬 구현이, `monitor`는 `order` 키를 쓴 로그가 있어야 한다.

**(나) "아무 도메인이나"를 약속하려면 선행되어야 하는 작업.** 순서대로 ① 대상 엔티티·모음·변수·범위 레코드·정적 필드를 어휘에서 읽기(실측 약 100줄, 기존 테스트와 데모 출력 유지 확인), ② 임의 엔티티의 변하는 필드와 일반 효과, ③ 구현 접점과 로그 형식의 이름 정리(기존 예시와 테스트 일부에 닿는 유일한 변경), ④ 출력 문구의 도메인 낱말 제거와 문서·데모 출력 갱신, ⑤ 없는 사건·상태·필드를 잡는 정적 검증과 트레이스백 제거다. 여기까지는 검사기 작업이다. 그 위에 언어 결정이 필요한 것이 남는다: 순환에서 다시 걸리는 타이머와 가정의 꼴, 여러 갈래 조건과 `or`, 엔티티 둘 이상을 가리키거나 값을 싣는 사건, 한 기능의 여러 생애 주기, 횟수 포화의 처리. 구독 결제는 순환 타이머 없이는, 이체류는 다인자 사건 없이는 쓸 수 없으므로, ①~⑤만으로는 "상태를 가진 엔티티 하나 + 읽기 전용 참조 엔티티"인 도메인까지만 약속할 수 있다.

## 5. 설계에 주는 함의 (결정이 아님)

- v1의 범위를 "주문 접수 변형 + 순수 상태 기계 + 수량 예약"의 세 틀로 내세우면 실험으로 확인된 범위와 일치한다. 자유 도메인으로 내세우면 엔티티 이름과 속성에서 바로 막힌다.
- 고정 낱말과 필드가 닫힌 집합(엔티티 3종, 필드 7개, 모음 3개)이라 편집기의 고르기 목록이나 자동 완성으로 그대로 옮길 수 있다.
- 조용히 통과하는 12가지와 트레이스백 9가지는 학습 도구에서 잘못된 확신이나 막다른 화면이 된다. 페이지 쪽 사전 검사로 막을지 검사기를 고칠지 정해야 하고, 종료 코드 1이 실패와 비정상 종료를 겸한다는 점도 감안해야 한다.
- 범위 크기와 횟수 추적이 상태 수를 10배씩 키운다. 주문 수의 상한과 시간 초과 처리가 필요하다. 브라우저 안 속도는 이 조사에서 재지 않았다.
- 범위 파일은 "모든 행이 쓰이도록" 골라야 통과한다(f3_plenty, f1_1order). 범위 편집 화면에서 이 규칙을 설명하지 않으면 재고를 늘린 것만으로 실패가 난다.
- 일반화를 뒤에 할 계획이라면 화면의 낱말("주문", "재고")과 구현 접점의 키 이름을 v1에서 굳히기 전에 ③의 방향을 정하는 편이 재작업을 줄인다.