# 평가 반복 9바퀴의 발견과 처리

> **평가 대상.** `main`의 커밋 `ae525e7`입니다. 소유자가 2026-12-06에 정한 평가 반복의 아홉째 바퀴이고, 평가는 프로젝트 세션이 했습니다. 보고서는 저장소 밖에 있어, 발견은 반영을 지시한 메시지에 적힌 것만 다룹니다. 반영(C-50)은 버전 묶음 PR #187(goethe-lang 0.3.2)이 병합된 `main`의 `ed15429` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음).
>
> **이 기록의 자리.** 발견마다 번호, 한 줄 요약, 갈래, 처리를 적는 짧은 기록입니다(8바퀴의 `2026-12-15-review-loop-8.md`와 같은 꼴). 이 바퀴는 검사기와 문서를 한 PR(C-50)이 함께 반영했습니다. 문법과 의미를 다르게 정하지 않았고, 판정(통과와 실패, 종료 코드)은 바뀐 것이 없습니다. 새 예제는 값이 소유자의 확인을 기다려 넣지 않았습니다.

> **덧붙임(C-51, 2026-12-16).** 1절의 9-1, 9-2, 장부, 예제의 네 행은 소유자가 2026-12-16에 답했고, C-51이 C-50(PR #188)이 병합된 `main`의 `5d0646d` 위에서 넣었습니다(결정 250~253). 위의 "판정(통과와 실패, 종료 코드)은 바뀐 것이 없습니다"와 1절, 2절은 C-50까지의 말입니다. C-51이 바꾼 판정, 지운 알림, 새 예제는 4절에 있습니다.

## 1. 발견과 처리

갈래는 1바퀴와 같은 다섯입니다. "죽음"은 검사기가 오류 대신 Traceback(내부 오류)을 내는 것, "오독"은 검사기가 진술을 다르게 읽는 것, "안내"는 받지 않는 것은 맞지만 안내가 엉뚱한 것, "문서"는 문서끼리나 문서와 예가 어긋나는 것, "설계"는 문법이나 의미를 골라야 닫히는 것입니다. 이 바퀴에는 시험이 저장소의 쓰임과 어긋난 것(오류 7)이 있어 "시험"을 더했습니다.

| # | 요약 | 갈래 | 처리 |
| --- | --- | --- | --- |
| 1 | 표의 `when`, `does`, `emits` 칸이 읽는 `count of`는 3에서 멈춘 수(`model.py`의 `CAP`)라서 필드 값, 내보낸 값, 행의 선택이 실제와 달라지는데, 그 판정(거짓 통과, `공허함`, `test`의 불일치, `monitor`의 위반)에 포화의 알림이 없다 | 오독 | 알림을 더함(판정은 그대로). lint의 `count-over-cap`이 `does`와 `emits` 칸의 횟수(꼴 `cell`)와 필드와 견준 횟수(꼴 `field`)에도 나고, `공허함`, `조건이 정확히 하나만`, `test`의 불일치, `monitor`의 `발견`에 "포화된 횟수 … 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"가 붙으며, 담는 자리의 한계 확인의 거짓 통과에 주의(`saturated`의 꼴 `limit`)가 실제 횟수로 넘는 시나리오와 함께 납니다. 모두 상한 없이 다시 걸어 실제 횟수로 판정이 달라질 때만입니다. `test`의 무작위 실행과 `monitor`를 상한 없이 걷게 하는 것은 하지 않았습니다(9-1) |
| 2 | `within`의 조건이 포화된 횟수를 읽어 난 거짓 위반에 알림이 없고, 글이 "성립시킬 타이머가 걸려 있지 않습니다"라고 타이머를 짚는다 | 오독 | 알림을 더함(판정은 그대로). 같은 식을 `always`에 두면 붙는 "포화된 횟수 … 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다"를 기한의 줄에도 붙입니다. `guide-human.md` 12절의 "기한에는 붙지 않습니다"와 `guide-ai.md` 8절의 그 행의 할 일, 10절과 제안 문서 11절을 맞췄습니다 |
| 3 | 예시의 걸음이 타입의 한계를 넘으면 그 걸음을 말없이 건너뛰고 `expect`를 판정한다(`model.py`의 `safe_step`, `explore.py`의 `run_example`) | 안내 | 주의를 더함(예시의 판정은 그대로. 오류로 올리는 것은 고르지 않음). 새 주의 `example-step-skipped`가 그 예시 아래에 걸음 번호와 사건과 값을 적습니다 |
| 4 | `monitor`가 `impossible` 행에 닿은 걸음을 말없이 지난다 | 안내 | 주의를 더함(판정은 그대로). 새 주의 `log-impossible-row`("로그 3번째 줄의 수신 사건 Empty(t1) 이(가) lifecycle #7 의 impossible 행에 닿아 아무 일도 일으키지 않았습니다. 진술은 이 걸음이 일어나지 않는다고 적었습니다. 판정에 넣지 않았습니다") |
| 5 | on 칸 끝의 쉼표와 쉼표 없이 빈 in 칸이 빈 이름을 찍는다(`observes 에 없는 수신 사건 `, `on 칸의 사건 가운데  이(가) …`, `in 칸의  은(는) …`) | 안내 | 고침(글만, 종료 코드는 그대로). 빈 항목이나 빈 칸이라고 말합니다. lifecycle 머리줄의 `resting`의 꼴과 `resting:`의 빈 항목과 빈 목록은 하지 않았습니다(9-2) |
| 6 | 글 넷: 필드 없는 인스턴스의 시나리오 옆의 `[k1 의 주문 내용: ]`, 적지 않은 필드에 검사기가 둔 0을 말하지 않는 한계 밖의 글, `!=`의 `not (A equals B)` 권고(`A is not B`가 수에서도 됨), 어댑터의 관찰 불일치 글의 Python 표기(`{'c1': 1.0}`, `True`, `None`) | 안내 | 고침(글만). 빈 괄호를 붙이지 않고, "필드 level 을(를) 적지 않아 검사기가 값 0 을 두었는데, …", `A is not B`, JSON의 표기입니다. 장부에 적힌 음수의 `walks`와 `length`를 읽는 법은 하지 않았습니다 |
| 7 | `docs/proposals/goethe-2-examples/README.md`의 명령대로 예시 폴더에서 `check`를 돌리면 장부(`.goethe-evidence.json`)가 생겨 `tests/test_c49_review_fixes.py`의 `FiveExamplesTest`가 실패한다(C-48의 `EightExamplesTest`도 같음) | 시험 | 고침. 두 시험이 점으로 시작하는 파일을 빼고 견줍니다 |
| 8 | `guide-human.md` 8절이 예시 번호가 겹치면 "`check`는 주의만 냅니다"라고 적는데 검사기는 읽을 때의 오류(`duplicate-statement-id`, 종료 코드 2)로 멈춘다 | 문서 | 고침. `check`와 `diff`가 거기서 멈춘다고 적었습니다 |
| 9 | 결정 248의 9의 글("요청을 묶어 보내지 않는다. 걸음마다 `handle`과 `observe`를 한 줄씩 주고받는다")이 `adapter-protocol.md`와 구현(`observe`를 `handle`의 답을 기다리지 않고 함께 보냄)과 다르게 읽힌다 | 문서 | 고침(뜻은 그대로). "한 요청에 여러 걸음을 싣지 않는다. `handle`과 `observe`의 두 줄은 함께 보낼 수 있다"로 고치고 버린 대안의 글도 맞췄습니다. `adapter-protocol.md` 2절에 `\r\n`으로 끝난 답도 받는다고 적었습니다(지금 동작 그대로) |
| 10 | Python으로 쓴 어댑터 프로그램의 이름이 `.py`로 끝나면 Python 클래스로 불러오다 600초 뒤 까닭 없는 `impl-timeout`으로 끝난다 | 안내 | 고침(글만, 가르는 법과 종료 코드는 그대로). 불러오는 동안 걸렸으면 `impl-timeout`의 꼴 `loading`이 "… 을(를) Python 클래스로 불러오는 중이었습니다"와 다른 이름으로 두라는 안내를 붙입니다 |
| 11 | Python 클래스의 길의 결함 둘(PR #185가 넘김): `handle`이 자식 프로세스를 띄우고 멈추면 `impl-timeout` 뒤에도 자식이 남고, 모듈의 전역 변수로 부름을 세어 37번째에 끝나는 구현은 혼자서는 나지 않는 "가장 짧은 반례"를 낸다 | 죽음 | 고침(판정은 그대로). Python 클래스도 어댑터처럼 새 프로세스 그룹으로 띄워 끝낼 때 그룹을 끝냅니다(`impl.py`의 `ImplProcess`가 `adapter.Channel`을 씀). 프로세스가 끝난 불일치는 적은 반례를 새 프로세스에서 한 번 다시 넣어 보고, 끝나지 않으면 "대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다"를 붙입니다 |
| 9-1 | `test`의 무작위 실행과 `monitor`를 상한 없이 걸을지 | 설계 | 소유자에게 묻는 중이라 하지 않았습니다 |
| 9-2 | `resting:`의 빈 항목과 빈 목록과 머리줄의 꼴(콜론 없이 쓰거나 뺀 것), `observes`의 `state` 줄의 모르는 이름, 어휘에 없는 사건의 `count of`를 읽을 때의 오류로 올릴지 | 설계 | 소유자에게 묻는 중이라 하지 않았습니다 |
| 장부 | 장부에 적힌 음수의 `walks`와 `length`를 어떻게 읽을지 | 설계 | 소유자에게 묻는 중이라 하지 않았습니다(8바퀴의 반영 PR #186의 남은 질문) |
| 예제 | 새 예제 | 예제 | 넣지 않았습니다. 값이 소유자의 확인을 기다립니다 |

## 2. 반영(C-50)

**다시 낸 것.** `ed15429`의 사본에서 지시의 재현을 돌렸습니다. 오류 1~11은 모두 그대로 났습니다(이미 고쳐져 나지 않는 것은 없었음). 오류 10은 시간 제한을 5초로 줄인 실행으로, 오류 11은 `/proc`에서 남은 자식을 찾아 보았습니다.

| 오류 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| 1 a. counter의 1행이 `count of Incremented`로 값을 정함, 예시 E1 | 통과, lint의 주의 없음(실제 횟수로는 아홉 걸음에 값 6) | 같은 통과에 lint의 `does` 칸의 `count-over-cap`과 [2/4]의 "lifecycle #1: 담는 자리의 한계 확인이 포화된 횟수 Incremented(c1) 을(를) 읽었습니다. 실제 횟수로는 다음 시나리오에서 Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다"와 그 아홉 걸음 |
| 1 b. 번호표(Desk)의 반응 표 | "[reactions #2] 공허함", lint의 주의 없음, 종료 코드 1 | 같은 판정에 "… 포화된 횟수 Issued(d1) 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"와 lint의 필드와 견준 횟수 둘, `emits` 칸 하나 |
| 1 c. 표를 옮긴 구현의 `test --impl` | 불일치(사건 11개의 반례), 종료 코드 1 | 같은 불일치에 같은 알림 |
| 1 c. 바른 로그의 `monitor` | `발견` 넷, 종료 코드 1 | 같은 넷에 같은 알림 |
| 2. 로그인의 L1 | "[L1] … 성립시킬 타이머가 걸려 있지 않습니다 (s1 의 상태 In)", 종료 코드 1 | 같은 판정에 "… 포화된 횟수 Login(s1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다" |
| 3. 예시 E2의 9번째 걸음 | 말없이 통과 | 같은 통과에 그 예시 아래 주의 `example-step-skipped` |
| 4. 회전문 7행의 `impossible since I2`와 `Empty`의 로그 | "위반 없음" | 같은 판정에 주의 `log-impossible-row` |
| 5. `Increment,`, `Save,`, 빈 in 칸 | 빈 이름의 글, 종료 코드 1, 2, 2 | "on 칸의 쉼표 앞이나 뒤에 사건이 없습니다…", "in 칸이 비었습니다…", 종료 코드 그대로 |
| 6. 네 글 | 1절의 고치기 전 | 1절의 고친 뒤, 종료 코드 그대로 |
| 7. README의 명령 뒤의 폴더 시험 | `FiveExamplesTest`, `EightExamplesTest`의 실패 | 통과 |
| 10. `cart_adapter.py` | 600초 뒤 "구현이 시간 제한 600초 안에 대조를 끝내지 못했습니다" | 같은 판정(종료 코드 2)에 "… Python 클래스로 불러오는 중이었습니다. … 어댑터 프로그램이면 다른 이름(예: 확장자 없음)으로 둡니다(docs/adapter-protocol.md 1절)" |
| 11. 자식을 띄우고 멈추는 구현 | `impl-timeout` 뒤에 자식이 남음 | 남지 않음 |
| 11. 37번째 부름에 끝나는 구현 | "구현의 프로세스가 끝났습니다 (종료 코드 9)" | 같은 불일치에 "이 반례만 새 프로세스에 넣었을 때는 끝나지 않았습니다. 대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다" |

**판정이 바뀐 것.** 없습니다. 알림과 주의와 글만 더하거나 고쳤습니다.

**기대 출력이 바뀐 기존 사례.** 서른두 개입니다. 서른하나는 JSON의 진단에 실리는 `repairs.allowed`에 `guide-ai.md` §8의 할 일의 새 문장이 더해진 것입니다. 포화된 판정이면 고치지 말고 보고하라는 문장이 열여덟(`c03-json-closure`, `c03-json-demo-4-test-buggy`, `c03-json-demo-8-monitor-late`, `c03-json-guard-gap`, `c03-json-monitor-findings`, `c03-json-negative-reached`, `c03-json-no-timer`, `c03-json-vacuous-row`, `c06-json-per-line-list`, `c18-test-adapter-protocol-json`, `c20-compare-json-test-dies`, `c20-f13-json-diff-resting`, `c20-f13-json-diff-vocab`, `c20-f13-json-diff-world`, `c31-json-monitor-hours`, `c37-log-json-item`, `c37-log-json-violation`, `c37-test-impl-json-coin`)에, 칸의 빈 항목이나 빈 칸이면 쉼표를 지우거나 칸을 채우라는 문장(독립 검토의 T-10)이 이름의 오류(`references`의 행) 열다섯(`c03-json-closure`, `c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c03-json-invariant-broken`, `c03-json-negative-subtraction`, `c03-json-no-timer`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c20-json-given-circular`, `c20-json-handled-form`, `c20-json-handled-self`, `c20-json-references`, `c37-answers-in-unknown`, `c37-switch-json-next-unknown`, `c49-json-resting-unknown`)에 더해졌습니다(둘은 겹침). `c06-approval-questions`는 오류 6의 빈 괄호가 빠졌습니다. 바뀐 글을 박아 두던 기존 시험은 `tests/test_c18_adapter.py`의 관찰 값 둘(오류 6의 JSON 표기), `tests/test_c49_review_fixes.py`의 기호 비교(오류 6)와 빈 in 칸(오류 5. 이름도 `test_a_blank_in_cell_says_it_is_blank`로), `tests/test_c37_answers.py`의 적지 않은 필드(오류 6)입니다.

**고치지 않은 것.**

- 9-1: `test`의 무작위 실행과 `monitor`를 상한 없이 걷게 하는 것. 지금은 상한 3으로 걷고 판정 뒤에 상한 없이 다시 걸어 알림만 붙입니다.
- 9-2: `resting:`의 빈 항목과 빈 목록, lifecycle 머리줄의 `resting`을 콜론 없이 쓰거나 뺀 것, `observes`의 `state` 줄의 모르는 이름, 어휘에 없는 사건의 `count of`. 지금 동작 그대로입니다.
- 장부에 적힌 음수의 `walks`와 `length`를 읽는 법. 지금 동작 그대로입니다.
- 오류 3을 오류로 올리는 것. 지시대로 주의만 냈습니다. (덧붙임, 2027-01-01: C-106이 그 예시를 충돌로 올리고 주의 `example-step-skipped`를 없앴습니다. 결정 486)
- 어댑터의 길에서 끝난 불일치를 새 프로세스로 다시 확인하는 것. 지시는 Python 클래스의 길의 결함만 짚었고, 어댑터는 `adapter-protocol.md` 6절대로 `reset` 사이에 상태를 남기지 않을 의무를 집니다(PR의 남은 질문).
- (나)의 새 예제. 값이 소유자의 확인을 기다립니다.

**시험.** `tests/test_c50_review_fixes.py`(시험 쉰여섯)와 적합성 사례 `c50-*` 열일곱(고정 자료 `tests/fixtures/c50/`)입니다. 사례 열일곱은 모두 `ed15429`의 사본에서 실패합니다. 시험 가운데 `ed15429`에서도 통과하는 것은 열여섯입니다. 그대로인 동작을 지키는 열셋(`\r\n`으로 답하는 어댑터, 모르는 사건 이름, `ignored` 행, 점으로 시작하지 않는 남는 파일, `handle`에서 멈춘 구현의 시간 제한 글, 그 반례로 다시 끝나는 구현, 실제로 틀린 구현, 실제 횟수로도 닿지 않는 행의 공허함, 실제로 틀린 로그, 적은 필드의 값, `is not`이 수에서 통과함, 실제로 어긋난 기한, 같은 식을 `always`에 둔 것)과, 이 반영이 들였다가 독립 검토가 찾아 고친 회귀를 막는 셋(쉼표 없이 빈 on 칸, 쉼표 곁의 오타, 다시 띄운 프로세스의 시간 제한 글)입니다. 나머지 마흔은 고친 동작을 지키며 `ed15429`의 사본에서 실패하는 것을 보았습니다. 독립 검토가 찾은 것을 지키는 시험과 사례는 그것을 고치기 전의 반영(초안)에서도 실패하는 것을 보았습니다. 초안이 이미 바르게 하던 것을 지키는 둘(가정이 묶은 횟수, 바르게 끝난 뒤의 자식)은 초안에서 통과하고 `ed15429`에서 실패합니다(`tests/README.md`의 그 절).

## 3. 독립 검토

PR을 열기 전에 반영을 에이전트 여덟(과정, 의미, 글, 기록을 넷이 찾고 넷이 다시 냄)이 따로 검토했습니다. 발견 스물여덟이 모두 다시 났고, 이 반영이 낳았거나 덜 닫은 것은 고쳤습니다. 예전부터 있던 것과 지시 밖의 것(D1-3, D1-4, S-6의 `check` 쪽, T-9의 모르는 이름)은 고치지 않고 프로젝트 세션에 넘깁니다(PR 본문).

| 발견 | 요약 | 처리 |
| --- | --- | --- |
| D1-1 | 반례를 새 프로세스에서 확인하는 동안 시간 제한에 걸리면 찾은 불일치(종료 코드 1)가 `impl-timeout`(종료 코드 2)이 된다 | 고침. 확인하지 못한 것으로 보고 불일치와 그 글을 그대로 둠 |
| D1-2 | `impl-timeout`의 꼴 `loading`이 프로세스가 끝나 다시 띄울 때도 붙는다 | 고침. 처음 불러올 때만 |
| D1-3 | `audit`가 `test`를 다시 돌릴 때 바깥 시간 제한이 안쪽 검사기를 SIGKILL 해 `implhost`가 남는다 | 예전부터. 넘김 |
| D1-4 | 구현이 fork 한 자식이 답의 관을 쥐면 끝남을 못 보고, setsid 한 자식이면 `close`가 기다린다 | 예전부터. `ImplProcess`의 글을 바로잡고 넘김 |
| D1-5 | 대조가 제대로 끝날 때 자식을 끝내는 것과 다시 띄울 때의 글을 지키는 시험이 없다 | 시험을 더함 |
| S-1 | 포화된 횟수로 정한 값을 지나야 닿는 행의 공허함과 `monitor`의 뒤 걸음에 알림이 없다 | 고침. 상한 있는 걸음과 없는 걸음이 처음 갈린 걸음의 횟수를 적음 |
| S-2 | 포화로 난 것이 같은 자리(조건, 기한)의 실제로 나는 것을 가린다 | 고침. 실제로 나는 것을 찾아 보임 |
| S-3 | `monitor`의 기한 위반에 알림이 없다 | 고침 |
| S-4 | 공허함의 다시 걷기가 사건열을 베껴 `questions`가 0.1초에서 3.5초로 느려졌다 | 고침. 부모를 가리키는 마디로 걷고 판정만 쓰는 곳(`questions`, `test`의 앞 검사)은 알림을 셈하지 않음. 예전과 같은 시간 |
| S-5 | `between … and <필드>`에 꼴 `field`가 없다 | 고침 |
| S-6 | 조건이 포화된 횟수를 읽어 멈춘 `monitor`의 줄과 `check`의 `값이 정해지지 않음`에 알림이 없다 | `monitor` 쪽은 고침. `check` 쪽은 지시 밖이라 넘김 |
| T-1, R-2 | 쉼표 없이 빈 on 칸과 쉼표 곁의 오타에 쉼표의 글이 붙는다(이 반영이 들인 회귀) | 고침. 예전 글 |
| T-2 | 빈 항목의 글과 lint의 `location.section`이 reactions 표를 `lifecycle`로 적는다 | 고침 |
| T-3 | `log-impossible-row`의 "(check 의 impossible-reached)"가 맞지 않는 때가 있다 | 고침. 진술이 적은 것을 말함 |
| T-4, R-3 | 제안 문서 11절의 아직 주의가 없는 자리가 거꾸로 적혔다 | 고침. 조건(불변식, 기한, `when` 칸) |
| T-5 | `between`의 꼴 `field`(S-5와 같음) | 고침 |
| T-6 | 꼴 `cell`의 글이 횟수의 한계처럼 읽힌다 | 고침. "칸이 횟수 … 을(를) 읽어 정한 값과 그 값의 한계 확인" |
| T-7 | 꼴 `loading`의 "두세요"가 진단의 말투와 다르다 | 고침. "둡니다" |
| T-8 | 빈 on 칸, 이름 없는 reactions 행, 이름 곁의 빈 칸의 시험이 없다 | 시험을 더함 |
| T-9 | 빈 항목의 같은 줄이 여러 번 난다 | 새 글은 한 행에 한 번. 모르는 이름의 겹침은 예전부터라 넘김 |
| T-10 | `guide-ai.md` §8의 `saturated`, `references` 행이 새 꼴을 말하지 않는다 | 고침 |
| R-1 | 가정이 묶은 횟수의 시험이 가정을 읽지 못해 아무것도 보지 않았다 | 고침. 가정이 있을 때와 없을 때를 견줌 |
| R-4 | 이 기록의 그대로인 동작의 시험 목록이 틀렸다 | 고침(2절의 "시험") |
| R-5 | 시간 제한의 시험이 고치기 전의 코드에서 600초짜리 자식을 남긴다 | 고침. 시험마다 새 표시와 정리 |
| R-6 | 변경 조각의 "상태 2만 개"는 걸음의 수다 | 고침 |
| R-7 | 이름과 다른 것을 보는 C-49의 시험, 쓰지 않는 import | 고침 |

## 4. 소유자의 답의 반영(C-51)

소유자는 2026-12-16에 1절의 설계 행 셋(9-1, 9-2, 장부)과 예제 행에 답했습니다. 보고서와 소유자의 답은 저장소 밖에 있어, 답은 반영을 지시한 메시지에 적힌 것만 다룹니다. C-51은 C-50이 병합된 `main`의 `5d0646d` 위에서 넣었고, 답마다 `docs/decisions.md`의 결정 250~253으로 적었습니다. 판정이나 종료 코드가 바뀌는 답마다 시험(`tests/test_c51_review_answers.py`)이나 적합성 사례(`c51-`)를 더했습니다. 사례와 고치기 전의 출력은 `tests/README.md`의 "평가 반복 9바퀴의 소유자의 답 (C-51)"에 있습니다.

| 1절의 행 | 소유자의 답 | C-51의 처리 |
| --- | --- | --- |
| 9-1 | (가) `test`의 무작위 실행과 `monitor`는 상한 없이 실제 횟수로 센다. `test`의 전수 대조는 그대로 | 결정 250. 둘 다 결정 247의 `Model.uncapped()`(상한 없이, 탐색과 기억을 나누지 않고)로 걷습니다. 그래서 C-50이 `monitor`와 `test`의 무작위 실행에 붙인 알림(1의 c, S-3, S-6의 `monitor` 쪽. `missing-output`, `unexpected-output`, `deadline-missed`의 꼴 `saturated`, `log-syntax`의 조각 `guard-count-saturated`, 안내 `observed`의 포화의 문장)과 `monitor`의 lint의 `count-over-cap`을 지웠습니다. 포화된 횟수를 아직 읽는 자리(탐색과 그 판정, `test`의 전수 대조, `check`의 lint)의 알림은 그대로이고, `test`의 불일치는 전수 대조에서 났을 때만 "… 실제 횟수로는 다를 수 있습니다"가 붙습니다. 상한 없이 걸어 탐색이 닿지 않은 상태에서 진술이 다음 상태를 정하지 못하는 걸음에 닿으면, `test`는 그 걸음을 예전처럼 건너뛰되 그 수와 처음 시나리오를 `saturated`의 꼴 `walk`의 주의로 알립니다(C-51의 독립 검토가 찾음. 판정은 그대로, PR의 남은 질문) |
| 9-2 | (가) 모두 읽을 때의 오류(종료 코드 2)로 올리고, 글은 in 칸의 오류에 맞춘다. 어휘에 있고 `observes`에 없는 사건은 주의 그대로 | 결정 251. `resting:`의 빈 항목은 `unknown-state`의 꼴 `resting-empty`, 빈 목록은 꼴 `resting-blank`, 콜론 없는 `resting Active`는 `row-form`의 조각 `resting-colon`입니다. `observes`의 `state` 줄의 모르는 이름은 새 오류 `state-undeclared`, 어휘에 없는 사건의 `count of`는 새 오류 `count-undeclared`입니다. 답이 다루지 않은 둘(머리줄에 `resting`이 아예 없는 것, 머무는 상태가 없는 표)은 가장 좁게 두었습니다. 앞의 것은 `row-form`의 조각 `resting-missing`(종료 코드 2)이고, 머무는 상태가 없는 표를 적는 꼴은 들이지 않았습니다(PR의 남은 질문). 8바퀴의 반영 PR #186의 남은 질문 2(`resting:`의 빈 항목과 빈 목록)도 이것으로 닫힙니다 |
| 장부 | (가) 장부의 음수의 `walks`와 `length`는 `ledger-syntax`(종료 코드 2). 위 한계 2001과 같은 길 | 결정 252. `ledger-syntax`의 조각 `tested_min`("기능 PlaceOrder 의 tested_impl 의 walks -5 이(가) 0 보다 작습니다(test 의 --walks 는 음수를 받지 않습니다)")입니다. C-50이 남긴 감사의 글 "(--walks -5 --length …)"(지시가 적은 재현에서는 `--length 10`, 저장소의 장부 고정 자료로는 `--length 3`)은 장부를 읽을 때 멈추어 이제 나지 않습니다. 0은 예전처럼 받고 감사가 `tested`로 치지 않습니다 |
| 예제 | (가) 예제 43(구독 요금제), 44(물탱크와 펌프), 46(별점 평균)을 원고 그대로 넣는다. 42와 45는 넣지 않는다 | 결정 253. `docs/proposals/goethe-2-examples/`의 `billing/`, `water/`, `review/`입니다. 줄 맞춤과 머리 주석만 다듬었고, `check`가 지시의 수(상태·전이 7/42, 20/160, 28/140)로 통과합니다. 적합성 사례 `c51-example-billing`, `c51-example-water`, `c51-example-review`가 지킵니다 |

**판정이 바뀐 것.** `5d0646d`의 검사기와 견주었습니다. 기존 적합성 사례에서 종료 코드가 바뀐 것은 9-1의 넷입니다. 그 밖에 C-50의 시험만 쓰는 고정 자료 `count-five`와 언어 안내서의 상자 둘이 바뀌었고, 나머지는 C-51이 새로 더한 고정 자료입니다.

| 입력 | `5d0646d` | C-51 |
| --- | --- | --- |
| `c50-test-saturated`(counter의 표를 옮긴 구현의 `test --impl`) | 무작위 실행의 불일치, 종료 코드 1 | 통과, 0. 실제 횟수로는 값 6이 한계 밖인 걸음을 건너뛴 수의 주의(`saturated`의 꼴 `walk`) |
| `c50-monitor-saturated`(번호표의 바른 로그) | `발견` 넷, 1 | 위반 없음, 0 |
| `c50-monitor-deadline-saturated`(로그인의 L1) | 기한 위반, 1 | 위반 없음, 0 |
| `c50-monitor-guard-saturated`(가드가 포화된 횟수를 읽음) | `log-syntax`(조각 `guard-count-saturated`), 2 | 위반 없음, 0 |
| `tests/fixtures/c50/count-five/`(포화된 횟수로 값을 정한 뒤의 걸음의 로그. 시험만 씀) | `발견` 둘, 1 | 위반 없음, 0 |
| `c51-monitor-undefined`(C-50 `counter-impl`의 진술에 실제 횟수로는 값 6이 되는 로그) | 포화의 알림이 붙은 `발견` 둘, 1 | 29번째 줄의 `log-syntax`(`undefined`, 진술이 다음 상태를 정하지 못함), 2 |
| `c51-monitor-at-most`(`at most`의 가정이 실제로 깨지는 로그) | "진술이 요구한 출력이 없습니다: Decremented(c1)", 1 | "가정 A1 이(가) 깨진 것이 관측되었습니다", 1 |
| `c51-test-exhaustive-saturated`(전수 대조에서 나는 불일치) | 불일치에 포화의 알림, 1 | 같음 |
| `c51-test-walk-undefined`(실제 횟수로는 일곱 번째 `Report`부터 `Reported`의 n이 한계 밖) | 무작위 실행의 불일치에 포화의 알림(사건 6개), 1 | 통과, 0. 건너뛴 걸음의 수와 처음 시나리오의 주의(`saturated`의 꼴 `walk`) |
| `resting: Active,`, `resting: , Active`, `resting: Active,, Active` | 통과 0(마지막은 두 번 적은 주의) | `unknown-state`(꼴 `resting-empty`), 2 |
| `resting:` | 머무는 상태가 없는 표로 읽어 닫힘 검사와 탐색의 오류(타이머가 없는 상태), 1 | `unknown-state`(꼴 `resting-blank`), 2 |
| `resting Active`, `resting`이 없는 머리줄 | 같은 오류, 1 | `row-form`, 2 |
| `observes`의 `state : Turnstile.state, held`와 모르는 엔티티나 필드 | 통과 0 | `state-undeclared`, 2 |
| 어휘에 없는 사건의 `count of` | 주의 `count-unknown-event`, 0 | `count-undeclared`, 2 |
| 어휘에 있고 `observes`에 없는 사건의 `count of` | 주의 `count-unknown-event`, 0 | 같음 |
| 장부의 음수 `walks`(-5, -2001)와 `length`(-1) | 장부를 읽고 감사가 "tested 증거를 무효로 처리했습니다 … (--walks -5 --length 3)", 1 | `ledger-syntax`, 2 |
| `tests/fixtures/c03_lint.goethe`의 I4(`count of PaymentRequest`의 오타) | 주의, 0 | `count-undeclared`, 2. 오타를 `PaymentRequested`로 고쳐 `c03-lint`는 주의 넷이 셋이 됨(0 그대로) |
| 언어 안내서 6장 10절의 상자(`count of Thanks`)와 부록 라 4절의 상자(`state : Basket.colour, Room.size`) | 통과 0 | `count-undeclared`와 `state-undeclared`, 2. 상자와 글을 새 판정에 맞춤(6장은 종료 코드 2의 상자로, 부록 라는 아직 말없이 버리는 `state` 줄의 빈 항목으로. 상자와 표의 칸의 수는 그대로) |

저장소의 모든 기능을 범위, 구현, 로그와 짝지은 2183가지를 두 검사기로 돌려 보았습니다. 종료 코드가 바뀐 것은 위의 `c50` 고정 자료 셋의 `monitor`와, `c03_lint.goethe`를 같은 이름의 다른 시험용 어휘(`c03_a_vocab_errors`, `c03_a_vocab_no_since`)와 짝지은 조합(`count-undeclared`)뿐입니다. 예제 폴더와 goethe-playground의 진술 파일은 판정이 바뀐 것이 없습니다. goethe-playground가 견본에 오타(`count of PaymentRequestd`)를 넣어 돌려 보이는 함께 쓰는 함정 `count-unknown-event`는 통과에서 `count-undeclared`(종료 코드 2)로 바뀌었습니다. 함정의 글("… 철자가 틀린 불변식이 그대로 통과합니다")은 `frames/common.json`의 글이라 C-51이 고치지 않았습니다(PR의 남은 질문). 이미 종료 코드 2인 조합 일흔여덟에는 오류 줄(`state-undeclared`, `count-undeclared`)이 더해졌습니다(읽을 때 먼저 멈춰 뒤의 오류가 빠진 것 포함). `c20-f13-diff-subject`와 그 JSON 사례는 `Order.state`라는 없는 필드를 적은 `observes`의 줄이 오류 한 줄을 더합니다(종료 코드 2 그대로). 이 대조는 같은 폴더의 어휘와 범위만 짝지었으므로, 어휘가 다른 폴더에 있는 `counter-impl`과 `count-five`(위 표)는 드러나지 않았습니다. 언어 안내서의 상자는 그 하네스(`python3 -m tests.language_guide`)가 따로 봅니다(위 표).

**기대 출력이 바뀐 기존 사례.** 열다섯입니다. 위 표의 `c50` 넷(종료 코드와 `cmd`의 주석. `c50-test-saturated`는 건너뛴 걸음의 주의도), `count-over-cap`이 빠진 `c50-monitor-impossible`과 그 JSON 사례, 안내 `observed`의 포화의 문장이 `repairs.allowed`에서 빠진 다섯(`c03-json-demo-8-monitor-late`, `c03-json-monitor-findings`, `c31-json-monitor-hours`, `c37-log-json-item`, `c37-log-json-violation`), 고정 자료의 오타를 고친 `c03-lint`와 `c03-json-lint`, 오류 한 줄이 더해진 `c20-f13-diff-subject`와 `c20-f13-json-diff-subject`입니다. 바뀐 판정을 박아 두던 기존 시험은 `tests/test_c50_review_fixes.py`의 여섯(9-1의 다섯과 `guide-human.md`의 문장), `tests/test_c47_review_fixes.py`와 `tests/test_c49_review_fixes.py`의 장부와 `resting`입니다.

**C-50의 실험을 다시 돌린 것.** 적합성 사례 `c50-*` 열일곱과 `tests/test_c50_review_fixes.py`를 C-51 위에서 다시 돌렸습니다. 닫힌 것은 1의 c(표를 옮긴 구현의 `test`와 바른 로그의 `monitor`)와 S-1(`count-five`의 `monitor`), S-3, S-6의 `monitor` 쪽입니다. 거짓 불일치와 거짓 위반이 나지 않게 되어 알림이 필요 없습니다. 1의 a, b, 2(탐색의 판정)는 탐색이 아직 상한 3으로 걸으므로 알림 그대로 열려 있습니다. 3~11은 C-51이 건드리지 않았고 그대로입니다. 1절의 9-1, 9-2, 장부, 예제는 닫혔습니다.

**열린 것.** 오류 3을 오류로 올리는 것, 어댑터의 길의 끝난 불일치를 새 프로세스로 다시 확인하는 것(C-50의 PR의 남은 질문), 3절에서 넘긴 D1-3, D1-4, S-6의 `check` 쪽, T-9의 모르는 이름의 겹침은 C-51의 지시 밖이라 그대로입니다. 답이 새로 낳은 선택(머리줄에 `resting`이 없는 것, 머무는 상태가 없는 표, `state : none`, `observes`의 `emitted`에만 적은 사건의 `count of`, `monitor`의 lint, `observes`의 `received`, `emitted`, `state` 줄의 빈 항목, `test`의 무작위 실행이 진술이 정하지 못하는 걸음을 주의로만 알리는 것과 `monitor`가 그 줄에서 멈추는 것)은 가장 좁게 두고 C-51의 PR 본문의 남은 질문에 권고와 함께 적었습니다.
