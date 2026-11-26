작업: C-07
제목: 도서 대출(LendBook)의 구현과 결함 구현 셋
약화: 없음
상태: C-07 완료

## 모듈: goethe-lang (끝자리)

C-07의 구현 세션 가운데 도서 대출의 몫이다. 진술 `prototype/lend_book.goethe`(unapproved), 어휘 `library.goethe`, 범위 `library.world`만 보고 구현과 결함 구현을 `prototype/`에 더했다. 진술, 요청문, 어휘, 범위는 고치지 않았고 승인도 하지 않았다(P-10의 몫).

- `lend_service.py`: 구현. `Service(world)`, `handle(event, loan_id)`, `observe()`(`Loan.state`, `Member.on_loan`)의 접점을 따르고 검사기를 참조하지 않는다. 위임 D1(대출, 예약, 회원 수의 저장 꼴)은 대출 자리마다 사전 하나에 상태와 가정·타이머의 셈을 두고, 회원이 빌린 수를 회원마다 정수 하나로 늘리고 줄이는 것으로 골랐고, 코드에 주석으로 적었다. `test lend_book.goethe --world library.world --impl lend_service.py`가 전수 대조 300288건과 무작위 120000건을 통과한다.
- `lend_service_buggy.py`: 결함 구현. 예약 도착 알림(HoldReady)을 믿고 책이 비었는지(`copy_free`) 다시 보지 않는다. 반례 `Borrow(l1) → Reserve(l2) → HoldReady(l2)`(lifecycle #8)로 잡힌다.
- `lend_service_buggy_overdue.py`: 결함 구현. 회원이 더 빌릴 수 있는지 볼 때 권수만 세고 연체는 보지 않는다. 반례 `Borrow(l2) → DueReached(l2) → Borrow(l4)`(lifecycle #2)로 잡힌다.
- `lend_service_buggy_limit.py`: 결함 구현. 한도를 하나 넘겨 내준다(`<` 대신 `<=`). 반례 `Borrow(l1) → Borrow(l3)`(lifecycle #2)로 잡힌다.

## 모듈: goethe-playground (끝자리)

`goethe-lang/prototype/`에 도서 대출의 구현 넷이 더해져 `site/`를 다시 찍었다(`site/engine/examples.json`, `manifest.json`, `lab/expected.json`). 손으로 고친 파일은 없다.
