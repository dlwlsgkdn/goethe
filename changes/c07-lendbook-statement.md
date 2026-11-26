작업: C-07 도서 대출 진술
제목: 도서 대출(LendBook)의 진술을 unapproved로 씀
약화: 없음

## 모듈: goethe-lang (끝자리)

C-07의 할 일 1(진술 세션)을 도서 대출 하나에 대해 했습니다. 확정된 요청문 `prototype/lend_book.request.md`, 어휘 `prototype/library.goethe`, 범위 `prototype/library.world`만 보고 `guide-ai.md` §3의 순서대로 기능 파일 `prototype/lend_book.goethe`를 새로 썼고, `unapproved`로 두었습니다. 요청문, 어휘, 범위는 고치지 않았습니다. 구현과 결함 구현은 이 PR이 병합된 뒤 다른 세션(구현 세션)이 씁니다. 환불(RefundOrder)의 진술은 다른 세션이 따로 씁니다. 그래서 C-07은 아직 끝나지 않았고 이 조각에는 상태 줄을 두지 않았습니다.

- **진술**(99줄): 가정 셋(고정된 꼴 A1: `Return`은 `LoanStarted` 뒤에 한 번까지. `opaque` A2: 예약이 기다리는 책이 반납되면 `HoldReady`가 온다. `opaque` A3: 두 타이머는 14일과 3일보다 일찍 오지 않는다), 타이머 둘(T1 반납 기한 `DueReached`, T2 보관 기한 `HoldExpired`), 생애 주기 `Loan.state`의 35행(42칸), 불변식 아홉(I1~I9), 기한 둘(L1 14일, L2 3일), 위임 하나, 관할 밖 셋입니다. `examples`는 사람이 답한 판별 질문이 없어 두지 않았습니다.
- **check**: 통과(범위 `library_small`, 상태 12512개, 전이 182820개). 통과하기까지 두 번 고쳤습니다. 모음 `copies`를 어휘의 규칙대로 `copys`로 고쳤고, 받는 사건 `Borrow`·`Reserve`의 횟수를 쓴 불변식 둘을 뺐습니다(횟수의 포화로 거짓 위반이 나고 탐색이 상태 상한 200000개에 걸렸습니다). 통과한 뒤 두 번 더 고쳤습니다. 질문을 40개에서 29개로 줄이려고 `Return`의 횟수(A1이 이미 센다)로 반납을 지키는 불변식 둘(I8, I9)을 더했습니다. 또 진술을 따로 읽은 검토에서 드러난 숨은 의존 둘을 `opaque` 가정 A2, A3으로 적었습니다(LQ7의 따로 두기가 `HoldReady`에 기대는 것, 14일과 3일이 위쪽 한계로만 적혀 있던 것). 둘 다 다시 `check`를 통과했고 질문은 그대로입니다.
- **questions**: 질문 29개. 변이 187개 가운데 157개는 검토되지 않은 문장이 기각했고, 1개(`has_room`의 교직원 쪽 `at least → more than`)는 이 범위에서 구별되지 않습니다. I3(교직원 2권)은 이 범위에서 비활성입니다. 책이 2권뿐이라 교직원이 2권을 넘을 수 없습니다. 책마다 회원이 둘뿐이어서 한 권에 예약 한 사람(LQ6), 기다리는 예약이 있으면 빌려 주지 않음(LQ3), 따로 둔 책은 예약자만(LQ9)도 이 범위에서는 시험되지 않습니다.
- **audit**: 실패. 미달 13건(`tested`는 구현이 없어서, `monitored`는 운영 로그가 없어서)이고 승인되지 않은 진술입니다. A2, A3은 기계가 확인할 수 없는 가정으로 "신뢰"에 나옵니다. 구현 세션의 `test --impl`과 그 뒤의 승인(P-10)이 채울 몫입니다.
- 요청이 정하지 않아 질문으로 올린 칸과 §9 형식의 보고서는 PR 본문에 있습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-07(도서 대출의 진술)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `lend_book.goethe`가 들어갔습니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(12개에서 13개)과 해시가 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 예시 묶음의 해시만 바뀌었습니다. 시연(`demo_output.txt`)의 출력은 그대로입니다.
