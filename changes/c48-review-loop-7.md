작업: C-48
제목: 평가 반복 7바퀴의 반영
약화: 없음
상태: C-48 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-06에 정한 평가 반복의 일곱째 바퀴(`main`의 `a55524d`. 평가는 프로젝트 세션. 2026-12-14에 PR #180 뒤의 `cd2cdc4`에서 다시 확인)의 반영입니다. 검사기와 문서와 예제를 한 PR로 반영했고, 오류는 `cd2cdc4`의 사본에서 먼저 다시 냈습니다. 문법과 의미는 다르게 정하지 않았고 판정(통과와 실패, 종료 코드)도 소유자가 정한 W-1(결정 245)을 빼고는 바꾸지 않았습니다. 기록은 `docs/reviews/2026-12-14-review-loop-7.md`입니다.

- 오류 1: 횟수끼리 더하거나 견주는 참인 문장이 횟수의 포화(3에서 멈춤) 때문에 거짓 위반이 났습니다(회전문의 `(Opened + Returned) equals Coin`을 `Coin` 네 번에서 깨진다고 봄). 판정은 그대로 두고 좁게 고쳤습니다. 위반을 낸 상태에서 그 문장이 읽은 횟수가 상한을 넘었고 그 시나리오를 실제 횟수로 다시 세면 문장이 성립하면 오류 줄이 "불변식이 깨집니다. 포화된 횟수 Coin(t1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다"이고(`explore.py`의 `saturated_reads`. 실제 횟수는 시나리오를 상한 없이 다시 걸어 셈. 실제 횟수로도 거짓이면 진짜 위반이라 붙이지 않고, 다시 걷다 평가가 멈추면 붙이지 않을 뿐 판정은 그대로), 진단의 할 일 칸에 "참인 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다"를 더했습니다. `lint.py`의 `count-over-cap` 주의를 횟수끼리의 비교와 횟수의 합으로 넓혔습니다. 가정이나 타이머가 3 아래로 묶은 받는 사건의 횟수만 쓰는 비교처럼 답이 갈리지 않는 것은 빼서 `prototype/place_order.goethe`의 I5 같은 비교는 그대로이고(예시의 기대와 행의 조건에서는 깨면 사건을 버리는 `drop`의 가정만 묶음으로 봄), 기존 예시 셋(회전문, 승강기, 온도 조절)의 횟수끼리 견주는 불변식에는 주의 한 줄이 더해졌습니다(판정은 그대로). 제안 문서, `guide-ai.md`, `guide-human.md`, `docs/language/06-conditions.md`에 "포화 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가한다. 그래서 횟수끼리 더하거나 견주는 문장은 거짓 위반이 날 수 있다"를 적었습니다. 포화를 없애는 것과 `audit`에 포화를 올리는 것은 3단계입니다.
- 오류 2~5: 파일을 열다 난 `OSError`가 Traceback이었습니다(`--json`은 `internal-error`, 종료 코드 3). 폴더이거나 읽을 수 없는 승인 기록은 `approval-syntax` 한 줄(종료 코드 2), 감사 때 읽을 수 없는 구현은 `tested`를 무효로 처리하는 주의(종료 코드 1), 쓸 수 없는 증거 장부는 새 코드 `ledger-write` 한 줄(종료 코드 2. 장부는 그대로이고 증거를 기록하지 않음), 읽을 수 없는 기능·어휘·범위·로그는 새 코드 `file-unreadable` 한 줄(종료 코드 2)입니다. 폴더인 어휘 파일은 어휘 파일이 아니므로 `vocabulary-not-found`입니다. 어휘를 찾을 때 열지 못한 `.goethe` 파일이 있으면 같은 이름의 어휘일 수 있으므로 어휘를 찾았어도 그 파일의 `file-unreadable`이고(결정 162), `audit`이 승인이 묶이는 기능 옆의 `small.world`를 읽지 못해도 그 파일의 `file-unreadable`입니다. 장부에 쓰지 못한 `check`와 `monitor`는 판정 줄(`결과: …`)을 찍지 않습니다.
- 오류 6: 제안 문서 8절의 "이름은 정해진 규칙으로만 묶입니다" 표와 부록의 `collection`에 모음 이름의 규칙(엔티티 이름의 소문자 뒤에 `s`만. `Copy`의 모음은 `copys`)을 적었습니다. 모음의 자리에 쓴 모르는 이름은 `unknown-name`의 오류 줄에 그 규칙이 붙습니다. 문법은 그대로입니다.
- 진단의 할 일(`guide-ai.md` 8절의 생성 구간, `--json`의 `repairs`와 `ask_human`): 넓힌 `count-over-cap`은 참인 문장에도 붙으므로 "주의가 가리키는 줄을 고친다"의 행에서 포화의 행으로 옮겼고, 그 행의 할 일에 "지우거나 약하게 고치지 말고"를 더했습니다(`weaken-invariant` 금지). 찾지 못한 파일과 읽을 수 없는 파일의 묻기는 `conditional`이고, 로그와 장부의 행에 장부에 쓰지 못한 경우("쓸 권한도 바꾸지 않는다")를 적었습니다. 치트북의 `count of` 행에 넓힌 주의를 적었습니다.
- W-1(결정 245, 소유자가 2026-12-11에 직접 정함): `test`의 `--walks`와 `--length`의 위 한계는 2000과 60(지금의 기본값)입니다. 넘으면 `test`가 `bad-arguments`(종료 코드 2)이고, 증거 장부의 `tested_impl`에 적힌 그런 값은 `ledger-syntax`입니다. 0과 음수는 지금 동작 그대로입니다. 치트북(`docs/cheatsheet.md`)의 `test` 행에 위 한계를 적었습니다.
- 예제 여덟: 소유자가 2026-12-11에 값을 원고 그대로 확인한 1단계 꼴의 예시 여덟(자판기, 좋아요 토글, 전등 밝기, 카드 한도, 도어벨 음소거, 포인트, 세탁기, 신호 대기 버튼)을 `docs/proposals/goethe-2-examples/`에 넣었습니다(결정 128). 여덟 모두 원고 그대로 `check`를 통과합니다.
- 시험 `tests/test_c48_review_fixes.py`와 적합성 사례 `c48-*`(고정 자료 `tests/fixtures/c48/`)를 더했고, 고친 동작을 지키는 것은 `cd2cdc4`의 사본에서 실패하는 것을 먼저 보았습니다. 판정과 종료 코드는 그대로이고 출력의 한 줄이나 `repairs`의 한 문장, `ask_human`이 바뀐 기존 적합성 사례 열여덟의 기대 출력을 다시 찍었습니다. `tests/test_c47_review_fixes.py`는 쓰다가 멈춘 장부를 이제 `ledger-write`로 보고, 아주 큰 실행 인자는 `seed`와 `max_states`만 봅니다. `tests/test_c21_contract.py`의 멈춤의 본보기(폴더인 승인 기록)는 오류 2로 사라져, 괄호를 3000겹 겹친 식을 읽는 파서의 `RecursionError`(고치지 않은 멈춤)로 바꿨습니다. 그 시험은 멈춘 함수의 이름과 함께 예외의 글도 빼고 봅니다(Python 3.9에서는 스택의 깊이에 따라 글도 다름).

이번 바퀴의 발견 가운데 이 PR로 닫힌 것은 오류 1~6과 W-1이고, 예제 여덟을 넣었습니다(예제 32는 넣지 않음). 설계 변경 7-1은 C-37 사(PR #180, 결정 215)가 넣었습니다. 6바퀴의 기록이 넘긴 셋(승인 기록과 구현 파일의 멈춤, 장부를 쓰다가 난 `OSError`)이 오류 2~4로 닫혔습니다. 반영 중에 본 파서의 `RecursionError`와 독립 검토가 본 고치기 전부터의 멈춤 둘(UTF-8이 아닌 로그의 `monitor`, 목록을 읽을 수 없는 폴더의 `check`)은 선별되지 않은 발견이라 고치지 않았습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-48에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드는 그대로입니다.

- 검사기 패키지가 바뀌어 엔진 사본 아홉(`engine/goethe_lang/*.py.txt`)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`가 바뀌어 `guide-ai.html`과 청탁서에 싣는 전문 `engine/brief.json`이 바뀌었습니다(8절 진단 표의 포화, 파일, 장부의 행과 10절의 사건의 횟수).
- 원고 `guide-human.md`의 12절이 바뀌어 12장의 글(`ch12.html`)이 바뀌었고, 원고의 해시를 적는 `index.html`, `ch01.html`~`ch11.html`, `answers.html`도 바뀌었습니다.
- `docs/cheatsheet.md`(`count of`와 `test`의 행)와 `docs/language/06-conditions.md`가 바뀌어 `cheatsheet.html`과 `language/06-conditions.html`이 바뀌었습니다.
- 넓힌 `count-over-cap` 주의가 연습 9의 견본 둘('opaque 가정으로 바꿈', 'at most 3')에 붙어 `engine/proofs.json`과 `engine/selftest.json`이 바뀌었습니다. 두 견본은 A1이 `PaymentApproved`를 3 아래로 묶지 않아 I5의 횟수끼리의 비교가 포화될 수 있는 것이고, 모범 답안과 시작 상태(`at most 2`)에는 붙지 않습니다.
- 틀의 함정 `count-saturation`의 기대 출력에 포화의 알림("포화된 횟수 TaskCompleted(t1) 을(를) 읽은 판정이라 …")이 붙어 `engine/frames.json`이 바뀌었습니다.

## 문서: goethe-lang/docs/work/claude-code.md

상태 표에 C-48(평가 반복 7바퀴의 반영)의 행을 두고 §4에 그 절을 더했다. §5.3에 C-48의 행을 두고 §5.5의 단계 0을 C-25~C-48로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표에서 단계 0의 작업 열을 C-25~C-48로 고쳤다.
