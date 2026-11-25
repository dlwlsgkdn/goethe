작업: P-06
제목: 예시 어휘 commerce.goethe 를 장바구니, 주문서, 주문까지 넓힘(P-06의 첫 부분)
약화: 없음
상태: P-06 진행

## 모듈: goethe-lang (끝자리)

P-06의 첫 부분입니다. 소유자가 2026-11-24에 이커머스 어휘의 우선 영역(장바구니, 주문서, 주문)을 새 어휘 파일이 아니라 기존 예시 어휘를 넓혀 담기로 정하고 넓힌 판의 문안을 확정했고, 2026-11-25에 금액 `total`을 뺐습니다(`docs/decisions.md`의 결정 54). 프로젝트 세션이 넘긴 문안을 그대로 옮겼습니다.

- **예시 어휘 `prototype/commerce.goethe`.** 머리줄, `type` 두 줄, 맨 아래의 주석과 사건 둘은 그대로이고, 그 사이를 넓힌 판으로 바꿨습니다. 엔티티는 재고 `Stock`(줄마다의 수량 한도 `max_per_line`을 더함), 장바구니·주문서·주문이 함께 쓰는 줄 `Line`(옛 `OrderLine`), 장바구니 `Cart`, 주문서 `Checkout`, 주문 `Order`(`checkout`을 더함)입니다. 정의는 `available`, `line_fits`, `line_within_limit`, `all_lines_fit(holder)`, `all_lines_within_limit`, `submittable`, `orders_of`의 일곱입니다.
- **예시 범위 `prototype/small.world`.** 재고 2종, 장바구니 2개, 주문서 3장, 주문 3건입니다. 장바구니 `c1`에 주문서가 둘(`k1`, `k2`)입니다. 주문의 줄은 넓히기 전과 같습니다.
- **기존 기능.** `place_order.goethe`, `place_order_v2.goethe`, `place_order_missing_row.goethe`는 한 글자도 바뀌지 않았습니다. `place_order`의 `check`는 예전과 같은 결과(상태 1232개, 전이 11022개, 불변식 5개, 예시 2개, 행별 시나리오)이고, `test`, `diff`, `monitor`의 출력과 종료 코드도 그대로입니다. 구현(`order_service.py`)은 고치지 않았습니다.
- **시험.** 새 단위 시험 `tests/test_p06_vocabulary.py`(13개)가 넓힌 어휘와 범위가 읽히는 것과, 기존 기능의 `check`, `test`, `diff`가 C-01의 시연 사례와 글자까지 같은 것을 지킵니다. 새 적합성 사례 넷(`p06-world-no-limit`, `p06-world-no-checkout`, `p06-world-unknown-checkout`, `p06-world-cart-state`)이 범위 파일의 새 필드를 지킵니다.
- **시험 자료.** 예시 어휘에서 한 군데만 바꾼 사본 어휘 16개(`c03_a_vocab_*` 2, `c20_f13/commerce_*` 8, `fix_vocab/commerce_*` 4, `fix_diff/commerce_onhand.goethe`, 엔티티 이름만 바꾼 `ticket/commerce.goethe`)를 새 어휘 위에서 같은 한 군데만 바꾼 꼴로 다시 만들었습니다. `small.world`와 견주는 범위 7개(`roomy`, `c20_f13/roomy_b`, `c20_f13/renamed`, `c20_f13/one_order`, `fix_diff/onhand_one_order`, `fix_diff/onhand_three_orders`, `ticket/small.world`)는 새 `small.world`의 사본에 원래의 한 군데만 다르게 두었고, 나머지 범위 4개(`tight`, `c03_unknown_stock`, `c03_world_syntax`, `c06_world_field`)는 가장 작은 꼴(재고마다 `max_per_line`, 장바구니 한 줄, 주문서 한 줄, 주문마다 `checkout`)로 채웠습니다. `c06_world_field`의 일부러 깨뜨린 재고 두 줄은 그대로 두었습니다. 손으로 쓴 장부 둘과 승인 기록 셋의 해시를 새 해시로 바꿨습니다. 단위 시험의 옛 글, 줄 번호, 변이 수(34에서 35)를 새 어휘에 맞췄고, `OrderLine`을 지우던 시험은 `Line`을 지우게 했습니다(단언하던 결과는 같고 오류 글의 엔티티 이름만 `Line`입니다). `test_fix_diff.py`의 `test_unreadable_old_world_after_subject_change_does_not_abort`는 더하는 엔티티의 이름을 `Cart`에서 `Basket`으로 바꿨습니다(예시 어휘에 `Cart`가 생겼으므로). 같은 파일의 `test_subject_written_or_not_is_the_same`은 `Order`를 맨 앞에 옮긴 사본 어휘(`fix_diff/commerce_order_first.goethe`)로 돌립니다. `lifecycle` 머리줄이 대상을 적지 않으면 어휘에서 첫 `one of` 필드를 가진 엔티티가 대상인데, 넓힌 예시 어휘에서는 그 엔티티가 `Cart`여서 예시 어휘 그대로는 이 시험이 건너뛰어지기 때문입니다.
- **바뀐 기대 출력.** 적합성 사례 50개입니다. 해시만 20, 줄 번호 22, `questions` 내용 4, 예시 `small.world`의 줄을 인용하는 글 4입니다. 종료 코드와 판정이 바뀐 사례는 없습니다. `questions`에서는 변이가 34개에서 35개가 되고, 기능이 쓰지 않는 새 정의 `line_within_limit`의 변이 하나가 "이 범위에서 원본과 구별되지 않는 변이"로 나오며, 이미 답한 변이의 이름이 `all_lines_fit`에서 `line_fits`가 됩니다. 질문 수(8개, 9개)는 그대로입니다.
- **문서.** `prototype/demo_output.txt`(5번 `questions`와 9번 `audit`의 해시), `README.md`(변이의 수와 파일 표), `docs/guide-human.md` §10의 범위 인용, `tests/README.md`를 새 어휘에 맞췄습니다. `docs/decisions.md`에 결정 54을 더했습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 예시 어휘를 넓힌 것(P-06)에 맞춰 playground의 글을 맞추고 `site/`를 다시 찍었습니다. 프로젝트 세션이 고칠 곳을 정했습니다.

- **카드** `frames/order/card.json`: "쓸 수 없는 것"의 고침 세 곳(`order-total`, `five-orders`, `plenty-stock`)의 찾을 글과 새 글을 새 어휘와 범위에 맞췄고, `can` 문장의 예시 줄에 `checkout k1`을 넣었습니다. 문장의 뜻은 그대로입니다.
- **질문 뽑기의 감시** `press/build.py`의 `QUESTION_WATCH`: 주문을 하나 더하는 고침의 글을 새 범위에 맞췄고, `idlePerCheck`를 4에서 10으로 올렸습니다. 기능이 쓰지 않는 정의의 변이가 상태 공간을 끝까지 탐색해, 진행 알림 사이의 가장 긴 간격이 커졌기 때문입니다.
- **자체 검사와 시험의 글**: `static/selftest.js`의 세 곳, `press/test_press.py`의 범위 오류 시험(찾을 글과 줄 번호 5에서 10), `research/bad-inputs-97/robust.py`의 여섯 사례(V05, V06, O06, O07, O08, O09)를 새 어휘와 범위에 맞췄습니다. 사례마다 예전과 같은 오류와 종료 코드가 나는 것을 확인했습니다.
- **다시 찍은 `site/`**: 견본의 어휘와 범위(`engine/examples.json`, `engine/frames.json`, `engine/selftest.json`), 카드 결과의 글, `lab/expected.json`(`questions`의 출력과 `audit`의 해시), `static/selftest.js`의 사본, `manifest.json`의 해시입니다.

## 문서: goethe-lang/docs/work/project-session.md

P-06: 첫 부분의 결과를 본문에 적었다. 이커머스 어휘의 우선 영역을 예시 어휘 `commerce.goethe`를 넓혀 담은 것(결정 54)과 남은 일(환불·도서 대출의 요청·어휘·범위, 장바구니와 주문서의 기능)이다.
