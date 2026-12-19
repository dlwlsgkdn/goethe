# 변경 기록: goethe-playground

버전 규칙과 작업 주기는 저장소 최상위의 [`CONVENTIONS.md`](../CONVENTIONS.md)에 있습니다. 최신 버전이 위에 옵니다.

## 0.1.47 (2026-12-19)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-55: 평가 반복 11바퀴의 반영(오류 셋, 11-1, 11-2, 11-3, PR #191의 남은 질문 4, 예제 넷) (PR #194)

goethe-lang의 C-55에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`와 `manuscript/`의 글은 그대로입니다. 판정과 종료 코드가 바뀐 것은 없습니다.

- 검사기 패키지의 모듈 여섯(`closure.py`, `explore.py`, `monitor.py`, `registry.py`, `syntax.py`, `table.py`)이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(세 자리의 문장과 §8의 생성 구간), 언어 안내서(5장, 9장)와 치트북(`cheatsheet.md`)의 바뀐 글이 그 쪽(`guide-ai.html`, `language/05-lifecycle.html`, `language/09-assumptions.html`, `cheatsheet.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔습니다. 줄 수와 칸의 수는 그대로입니다.
- 오류 4의 글이 놀이터의 기대 출력에 들어갔습니다. `engine/selftest.json`의 11장 도판 11-9의 견본 "at most 1 each"와 "산문으로 쓴 가정"의 `check`, `engine/proofs.json`의 연습 `ex09-loosened-assumption`의 같은 두 견본(9-1)의 표준 출력입니다. 종료 코드 2는 그대로입니다.
- 결정 267의 주의가 놀이터의 기대 출력 둘에 붙었습니다. `engine/selftest.json`의 11장 도판 11-7의 견본 "재고 A 1개"와 도판 11-9의 견본 "at most 0"의 교정지에 8행(`Paid`의 `Cancel`을 넘김)의 주의 한 줄입니다(둘 다 독자가 자리를 바꾼 뒤의 교정지이고 원고의 글은 그 줄을 말하지 않음).

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.46 (2026-12-18)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-50: 평가 반복 9바퀴의 반영 (PR #188)

goethe-lang의 C-50에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드, 승인된 글과 승인 기록은 그대로입니다.

- 검사기 패키지의 모듈 열둘이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(§8의 생성 구간과 10절)와 `guide-human.md`(8절과 12절)의 바뀐 글이 그 쪽(`guide-ai.html`, `ch08.html`, `ch12.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔고, `guide-human.md`를 싣는 쪽마다 원고의 해시 줄이 바뀌었습니다. 줄 수와 칸의 수는 그대로입니다.
- 틀의 견본 `engine/frames.json`의 `questions` 출력 둘에서 필드 없는 인스턴스의 빈 괄호(`[d1 의 주문 내용: ]`, `[t1 의 주문 내용: ]`)가 빠졌습니다(goethe-lang의 오류 6).

### C-51: 평가 반복 9바퀴의 소유자의 답(9-1, 9-2, 장부의 음수, 예제 셋) (PR #189)

goethe-lang의 C-51에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`의 글은 그대로입니다.

- 검사기 패키지의 모듈 여섯(`impl.py`, `ledger.py`, `monitor.py`, `registry.py`, `syntax.py`, `table.py`)이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(§8의 생성 구간과 10절), `guide-human.md`(12절), 치트북, 언어 안내서(5장, 6장, 부록 가, 부록 라)의 바뀐 글이 그 쪽(`guide-ai.html`, `ch12.html`, `cheatsheet.html`, `language/05-lifecycle.html`, `language/06-conditions.html`, `language/appendix-a-grammar.html`, `language/appendix-d-limits.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔고, `guide-human.md`를 싣는 쪽마다 원고의 해시 줄이 바뀌었습니다. 줄 수와 칸의 수는 그대로입니다.
- `engine/frames.json`에서 함께 쓰는 함정 `count-unknown-event`("없는 사건의 횟수")를 견본에 넣어 돌린 결과가 통과(종료 코드 0)에서 `count-undeclared`의 오류(종료 코드 2)로 바뀌었습니다(goethe-lang의 9-2). 함정의 글("… 알리지 않습니다. 철자가 틀린 불변식이 그대로 통과합니다")은 `frames/common.json`의 글이라 고치지 않았습니다. 같은 사정의 함정 `example-unknown-event`와 `duplicate-number`처럼 PG 작업이 고칠 몫입니다(PR의 남은 질문).

### C-52: 평가 반복 10바퀴의 반영(오류 일곱, 10-1, 10-2, PR #189의 남은 질문 5, 예제 넷) (PR #191)

goethe-lang의 C-52에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`와 `manuscript/`의 글은 그대로입니다.

- 검사기 패키지의 모듈 열넷(`check.py`, `closure.py`, `diff.py`, `evidence.py`, `explore.py`, `impl.py`, `lint.py`, `model.py`, `monitor.py`, `questions.py`, `registry.py`, `result.py`, `syntax.py`, `table.py`)이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(§6의 한 문장과 §8의 생성 구간), `guide-human.md`(`handled by`의 행), 언어 안내서(3장, 5장, 부록 라)와 치트북(`cheatsheet.md`)의 바뀐 글이 그 쪽(`guide-ai.html`, `language/03-world.html`, `language/05-lifecycle.html`, `language/appendix-d-limits.html`, `cheatsheet.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔고, `guide-human.md`를 싣는 쪽마다 원고의 해시 줄이 바뀌었습니다. 줄 수와 칸의 수는 그대로입니다.
- 결정 254의 주의가 놀이터의 기대 출력 셋에 붙었습니다. 판정과 종료 코드는 그대로입니다. `engine/frames.json`의 틀 `booking`의 견본(`goethe-lang/tests/fixtures/booking`을 옮긴 것)의 `check`에 13행의 주의 한 줄, `engine/selftest.json`의 11장 도판 11-7의 견본 "재고 A 1개"에 12행의 주의, 도판 11-9의 견본 "at most 0"에 6행과 12행의 주의입니다(둘 다 독자가 자리를 바꾼 뒤의 교정지이고 원고의 글은 그 줄을 말하지 않음).

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- C-52: 범위의 목록 항목에서 이 기능이 평가하는 어느 식도 `<엔티티> of <경로>`로 찾지 않는 이름 필드(`sku` 따위. 기능이 부르지 않는 정의만 찾는 것도)는 그 이름이 범위에 없어도 더는 거절하지 않는다(예전에는 필드 이름이 `sku`이면 늘 `Stock`에서 찾아 거절. 저장소의 진술에서 판정이 바뀐 것은 없음)

## 0.1.45 (2026-12-16)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-18: 어댑터 프로토콜 (PR #185)

goethe-lang의 C-18에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드는 그대로입니다.

- 검사기 패키지에 `adapter.py`가 더해지고 `__init__.py`, `impl.py`, `registry.py`가 바뀌어, 엔진 사본 넷(`engine/goethe_lang/*.py.txt`. 셋은 해시 이름이 바뀌고 하나는 새로)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다. 책의 워커는 프로세스를 띄우지 못하므로 어댑터를 쓰지 않고, `impl.py`가 그 모듈을 불러올 뿐입니다.
- 원고 `guide-ai.md`의 §7 첫 단락과 §10의 한 항목이 바뀌어 `guide-ai.html`과 청탁서에 싣는 전문 `engine/brief.json`이 바뀌었습니다. 줄 수는 그대로입니다.
- 언어 안내서 부록 라(`appendix-d-limits.md`) 1절 표의 어댑터 두 행의 글이 바뀌어 `language/appendix-d-limits.html`이 바뀌었습니다(행과 칸의 수는 그대로).

### C-49: 평가 반복 8바퀴의 반영 (PR #186)

goethe-lang의 C-49에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드, 승인된 글과 승인 기록은 그대로입니다.

- 검사기 패키지의 모듈 열셋이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`, `guide-human.md`, `cheatsheet.md`와 언어 안내서(01, 03, 06, 08, 11, 12장과 부록 라)의 바뀐 글이 그 쪽과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔습니다. 줄 수와 칸의 수는 그대로입니다.
- 책과 작업실에 찍힌 검사기의 출력(책의 장과 부록 나, 풀이, 표지, 도판 `engine/plates.json`, 교정지 `engine/proofs.json`, 틀의 견본 `engine/frames.json`, 작업실의 기대 `lab/expected.json`, 자체 검사 `engine/selftest.json`)이 goethe-lang의 오류 7과 8대로 바뀌었습니다. `check`의 머리줄은 "대상의 인스턴스 N개", `audit`의 짝 없는 조건 행의 칸은 "탐색으로(도달한 값에서 조건이 늘 성립)", `test`의 "사건의 차례" 줄, 타이머 탈출의 "(인스턴스 b1)"입니다. 도판 6-3의 감사 출력에서 6행의 칸이 바뀐 줄로 표시됩니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.44 (2026-12-14)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-48: 평가 반복 7바퀴의 반영 (PR #183)

goethe-lang의 C-48에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드는 그대로입니다.

- 검사기 패키지가 바뀌어 엔진 사본 아홉(`engine/goethe_lang/*.py.txt`)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`가 바뀌어 `guide-ai.html`과 청탁서에 싣는 전문 `engine/brief.json`이 바뀌었습니다(8절 진단 표의 포화, 파일, 장부의 행과 10절의 사건의 횟수).
- 원고 `guide-human.md`의 12절이 바뀌어 12장의 글(`ch12.html`)이 바뀌었고, 원고의 해시를 적는 `index.html`, `ch01.html`~`ch11.html`, `answers.html`도 바뀌었습니다.
- `docs/cheatsheet.md`(`count of`와 `test`의 행)와 `docs/language/06-conditions.md`가 바뀌어 `cheatsheet.html`과 `language/06-conditions.html`이 바뀌었습니다.
- 넓힌 `count-over-cap` 주의가 연습 9의 견본 둘('opaque 가정으로 바꿈', 'at most 3')에 붙어 `engine/proofs.json`과 `engine/selftest.json`이 바뀌었습니다. 두 견본은 A1이 `PaymentApproved`를 3 아래로 묶지 않아 I5의 횟수끼리의 비교가 포화될 수 있는 것이고, 모범 답안과 시작 상태(`at most 2`)에는 붙지 않습니다.
- 틀의 함정 `count-saturation`의 기대 출력에 포화의 알림("포화된 횟수 TaskCompleted(t1) 을(를) 읽은 판정이라 …")이 붙어 `engine/frames.json`이 바뀌었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.43 (2026-12-14)

변경 조각 13개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-37 가: goethe 2 1단계의 가: 핵심 꼴 (PR #166)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 가. 검사기 패키지에 `core.py`가 더해지고 `model.py`, `closure.py`, `explore.py`, `__init__.py`가 바뀌어 엔진 사본이 바뀜). 출력은 바뀌지 않았습니다.

### C-37 나: goethe 2 1단계의 나: 식, 단위, 한계 (PR #167)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 나. 검사기 패키지에 `numeric.py`가 더해지고 여러 모듈과 `docs/guide-ai.md`의 §8 표가 바뀌어 엔진 사본, `engine/brief.json`, `guide-ai.html`이 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.

### C-40: 평가 반복 1바퀴의 반영 (PR #168)

`site/`를 다시 찍었습니다(goethe-lang의 C-40. 검사기 패키지의 `syntax.py`, `registry.py`, `expr.py`가 바뀌어 엔진 사본이 바뀌고, `guide-human.md` §4의 머리 문장과 `guide-ai.md` §8의 진단표가 바뀜).

### C-41: 평가 반복 2바퀴의 반영 가운데 문서 (PR #170)

`site/cheatsheet.html`을 다시 찍었습니다(goethe-lang의 C-41. 원고 `docs/cheatsheet.md` 11절의 두 행이 바뀜).

### C-37 다: goethe 2 1단계의 다: 어휘와 범위의 새 꼴 (PR #169)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 다. 검사기 패키지의 열 모듈과 `docs/guide-ai.md`의 §8 표가 바뀌어 엔진 사본, `engine/manifest.json`, `engine/brief.json`, `guide-ai.html`, 판권의 검사기 패키지 해시가 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.

### C-42: 평가 반복 2바퀴의 반영 가운데 검사기 (PR #171)

goethe-lang의 C-42에 맞춰 시험 둘과 자체 검사 하나를 고치고 `site/`를 다시 찍었습니다.

- `press/test_press.py`의 `test_a_checker_crash_is_a_build_error`: 본보기였던 머리만 있는 `event` 줄이 오류 한 줄(`event-form`)이 되어, 파서가 메시지 없이 멈춘 것을 흉내 내고(`mock`) 그 줄은 읽을 때의 오류로 보는지를 따로 봅니다. `test_crash_is_caught_without_traceback`은 매개변수 없는 정의의 IndexError를 본보기로 씁니다.
- `press/test_press.py`의 `test_the_page_follows_the_vocabulary_file`: 타입이 빈 필드(`memo :`)가 읽을 때의 오류가 되어, 그 필드를 뺀 어휘로 쪽을 보고 `memo :`는 빌드 오류가 되는지를 따로 봅니다.
- `static/selftest.js`: 검사기가 멈추는 원고의 사례 가운데 "불변식이 이름을 수와 비교함"이 오류 한 줄(`value-kind`)이 되어 뺐습니다.
- `site/`를 다시 찍었습니다(검사기 패키지의 `syntax.py`, `model.py`, `numeric.py`, `registry.py`, `impl.py`, `evidence.py`가 바뀌어 엔진 사본이 바뀌고, `guide-ai.md` §8의 진단표와 치트북 11절의 한 행이 바뀜).

### C-37 라: goethe 2 1단계의 라: 표의 새 꼴 (PR #172)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 라. 검사기 패키지의 열여섯 모듈이 바뀌고 `table.py`가 더해졌으며 `docs/guide-ai.md`의 §8 표와 두 줄이 바뀌어 엔진 사본, `engine/manifest.json`, `engine/brief.json`, `guide-ai.html`, 판권의 검사기 패키지 해시가 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.

### C-43: 평가 반복 3바퀴의 반영 (PR #173)

goethe-lang의 C-43에 맞춰 `site/`를 다시 찍었습니다(검사기 패키지의 `numeric.py`, `closure.py`, `syntax.py`, `expr.py`, `model.py`, `explore.py`, `check.py`, `diff.py`, `impl.py`, `registry.py`가 바뀌어 엔진 사본이 바뀌고, `guide-ai.md`의 4절 한 줄과 §8의 진단표, 치트북의 `observes` 행이 바뀜).

### C-37 마: goethe 2 1단계의 마: 기록 형식 2판과 구현 접점 (PR #174)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 마. 검사기 패키지의 일곱 모듈 `evidence.py`, `impl.py`, `implhost.py`, `model.py`, `monitor.py`, `registry.py`, `table.py`가 바뀌고 `docs/guide-ai.md`의 §7과 §8 표가 바뀌어 엔진 사본, `engine/manifest.json`, `engine/brief.json`, `guide-ai.html`, 판권의 검사기 패키지 해시가 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.

### C-44: 평가 반복 4바퀴의 반영 (PR #175)

goethe-lang의 C-44에 맞춰 `site/`를 다시 찍었습니다(검사기 패키지의 `numeric.py`, `closure.py`, `evidence.py`, `syntax.py`, `model.py`, `questions.py`, `registry.py`가 바뀌어 엔진 사본이 바뀌고, 치트북의 머리말이 바뀜).

- 연습 4(범위가 질문을 바꿉니다)의 힌트 4-2: goethe-lang의 오류 3을 고쳐 `questions`가 원본 진술에서 어긋나는 예시를 충돌로 끝내게 되자, 재고 B가 0개인 조합에서 그 힌트가 가리키던 출력("사람이 답해야 하는 질문 0개", "이미 답한 변이 10개")이 없어져 빌드의 증명이 그 조합의 판정을 잃었습니다. 힌트의 조건을 충돌 진단(`example-conflict`)으로 바꾸고, 글을 새 출력에 맞게 고쳤습니다. 끝의 두 문장은 승인된 글 그대로입니다. 고친 글은 이 작업의 초안이었고, 소유자가 2026-12-09에 그 초안대로 승인했습니다(goethe-lang의 결정 203. 이 작업의 PR의 남은 질문 1의 (가)). `press/test_press.py`의 승인본 해시 `APPROVED_LESSON_SHA`를 그 글에 맞춰 `72107bca0595`에서 `d923bc329b67`로 고치고, 그 주석에 이 승인을 적었습니다. 합격 조건과 다른 힌트, 견본, 전 조합의 기대는 그대로입니다.
- 도판의 판정 줄(`press/typeset.py`의 `verdict_line`): `questions`가 원본에서 어긋나는 예시로 변이를 만들지 않고 끝나 결과에 `open`이 없으면 "질문 N"을 적지 않습니다. 예전에는 그때도 "질문 0"을 적어, 검사기가 더는 내지 않는 수를 책이 보이고 작업장(판정 줄은 "사람이 답해야 하는 질문 N개" 줄이 있을 때만 그 수를 적음)과 어긋났습니다. 연습 4의 재고 B 0개와 같은 꼴의 견본(도판 11-4, 11-7, 11-8의 다섯)의 판정 줄에서 "질문 0"이 빠집니다(예: "결과: 실패 · 충돌 2"). `press/test_press.py`에 그 시험(`test_a_questions_conflict_has_no_question_count`)을 더했습니다. 같은 까닭으로 `WritingLessonTest.test_two_command_plates_show_each_proof`가 연습 7의 견본 "재고 A 1개"(힌트 7-2)에서 `questions`의 교정지에 "충돌"이 없다고 보던 것을, 그 교정지에 충돌과 "변이를 만들지 않았습니다"가 있다고 보게 고쳤습니다. 앞서 돈 `check`의 교정지(PG-18)를 보는 나머지는 그대로입니다.

### C-46: 평가 반복 5바퀴의 반영 가운데 검사기와 예제 (PR #178)

goethe-lang의 C-46에 맞춰 `site/`를 다시 찍었습니다(검사기 패키지의 `ledger.py`, `evidence.py`, `registry.py`가 바뀌어 엔진 사본과 `engine/manifest.json`, 판권의 검사기 패키지 해시가 바뀜). 책의 글과 연습은 그대로입니다.

### C-47: 평가 반복 6바퀴의 반영 (PR #179)

goethe-lang의 C-47에 맞춰 `site/`를 다시 찍었습니다(검사기 패키지의 `ledger.py`와 `registry.py`, 원고 `guide-ai.md`가 바뀌어 엔진 사본과 `engine/manifest.json`, 판권의 검사기 패키지 해시, `guide-ai.html`, 청탁서에 싣는 `guide-ai` 전문 `engine/brief.json`이 바뀜). 책의 글과 연습은 그대로입니다.

### C-37 사: goethe 2 1단계의 사: 전환 (PR #180)

goethe 2 1단계의 사(goethe-lang의 C-37 사)에서 검사기가 옛 꼴을 오류(`grammar-form`)로 보게 되어, 놀이터의 빌드와 작업실이 검사기에 넘기는 Goethe 글을 새 꼴(`grammar: 2`)로 옮겼습니다. 결정 139와 209, 소유자가 S-5로 허락한 파일만 고쳤고, 가르치는 글과 설명 글은 고치지 않았습니다(결정 144).

- 틀(`frames/`)의 진술과 어휘를 이전 도구 `tools/migrate_stage1.py`로 옮기고, 도구가 넘긴 곳을 손으로 채웠습니다. 좌석 틀의 수 타입의 한계(`between 0 and 4 inclusive`), 정의 `line_held`, `seats_held`, 불변식 I4, I5가 그것이고, 새 값은 소유자가 2026-12-12에 확정했습니다(결정 216).
- 틀의 카드와 함정의 JSON(`frames/{booking,machine,newvocab,order}/card.json`, `frames/common.json`)에서 Goethe 글만 옮겼습니다. 고침의 옛 글과 새 글, 견본 어휘, 뼈대의 진단이 그것입니다. 새 어휘 틀의 뼈대는 대상 없는 `lifecycle` 머리줄을 지우고, 기대한 진단에 `missing-section`을 더했습니다. 지금 검사기가 잡는 misses 셋(`unknown-block`, `undeclared-type`, `duplicate-instance`)은 catches로 옮겼습니다.
- 연구(`research/`)의 진술과 어휘를 새 꼴로 옮겼습니다. `research/bad-inputs-97/robust.py`의 바꿔 넣는 사례는 찾는 글을 같은 뜻의 새 꼴로 고쳤습니다.
- 조판기(`press/typeset.py`)가 새 꼴 표의 `does` 칸과 `emits` 칸을 짓습니다. 빌드(`press/build.py`)의 짓기 견본과 채점기(`press/grade.py`)를 새 꼴에 맞췄고, 빌드의 시험(`press/test_press.py`)은 옛 꼴의 글이나 출력 대신 새 꼴의 것을 봅니다. 주문 접수의 표는 `does` 칸이 생겨 넓은 표가 됩니다.
- 수업(`lessons/ex03-move-the-bound`, `ex08-record-the-answer`)과 원고(`manuscript/qa.json`, `imposition.json`, `cheatsheet.json`)에서 견본을 가리키는 글을 견본의 새 꼴에 맞췄습니다. 행 2의 `not all_lines_fit(order: order)`, 불변식 번호, 괄호를 친 `count of` 따위입니다. 연습 8의 견본 셋은 이제 읽을 때의 오류라 힌트 8-1을 받습니다. 빈 장부의 감사 미달은 13건부터 셉니다.
- 어휘 정리 쪽(`press/lexicon.py`)이 새 꼴의 정의 머리줄을 검사기가 읽은 대로 다시 짓습니다. 타입을 적은 매개변수(`define clash(a: Reservation, b: Reservation)`)와 괄호 없는 정의(`define three : Count`)에서 빌드가 "머리줄에 검사기가 읽지 않은 글이 있습니다"로 멈추던 것이 풀렸고, 다시 지은 글이 원문과 같아야 하는 대조는 그대로입니다. 이 파일은 S-5 밖이고, 세션이 허락 없이 넣었으며 소유자가 2026-12-12에 그대로 받기로 정했습니다(결정 219). 낡은 주석 한 줄도 고쳤습니다(PR #171이 넘긴 것).
- 작업실 자체 검사가 질문 뽑기를 끊는 정한 시간의 배수(`press/build.py`의 `QUESTION_WATCH`)를 8.75에서 6.25로 내리고, 잰 비의 표를 다시 쟀습니다. 주문 접수 견본을 새 꼴로 옮기자 check가 무거워져 비가 옮겼고, 빌드 시험의 감시 여유가 1.5배 아래로 내려갔습니다. 시험의 문턱과 재는 법은 그대로이고, 새 배수와 표는 소유자가 2026-12-12에 확정했습니다(결정 218).
- 소유자가 이 PR의 남은 질문에 답한 것(goethe-lang 결정 220~228) 가운데 겹친 행 번호가 읽을 때의 오류가 된 것(결정 225)으로, 빌드의 자리 견본 `compose-twice`(11행을 하나 더 지은 판)는 해석 오류 견본이 되어 종료 2와 `duplicate-row-id`를 기대합니다. 틀의 함정 `duplicate-number`의 결과도 종료 2가 되었고, 그 함정의 설명 글은 틀의 JSON이라 그대로입니다.
- 작업실 자체 검사(`static/selftest.js`)를 브라우저 자체 검사가 통과하는 데 꼭 필요한 만큼 새 꼴에 맞췄습니다(goethe-lang 결정 229). 일곱 곳입니다. "멈춤" 사례의 본보기를 정의 본문의 괄호 200겹으로 바꾸고(옛 본보기는 이제 멈추지 않음), 틀린 줄과 보증만 약해진 diff와 한 행 짓기가 찾는 글을 새 꼴의 괄호·`any`·`RefundRequested()`로, 뼈대의 첫 줄에 `  grammar: 2`를, 새 어휘 틀의 misses를 가리키던 두 곳을 남은 misses로 고쳤습니다. 작업실(`static/workshop.js`)은 새 어휘 틀에서 "알려진 한계"의 주를 내는 조건 한 줄만 고쳐 새 꼴의 뺄셈 근거 코드 `no-basis`도 보게 했습니다(결정 235). 그 파일의 다른 곳은 그대로입니다.
- 빌드 시험의 `RunnerTest.test_crash_is_caught_without_traceback`은 자체 검사와 같은 "멈춤" 본보기(주문 접수 어휘의 정의 본문을 괄호 200겹으로 쌈, `RecursionError`)를 씁니다. 멈추는 함수는 Python 판과 스택 깊이마다 달라 이름이 비어 있지 않은 것만 봅니다(결정 231). `TypesetTest.test_column_widths_come_from_counted_characters`의 판면 단언은 주문 접수의 넓은 표의 지금 폭(937px)으로 임시로 맞췄고, 판면은 사 뒤의 PG 작업에서 정합니다(결정 230).
- `site/`를 다시 찍었습니다. 승인 기록 셋을 다시 쓴 뒤의 감사 출력(부록 나의 9단, 6장의 도판)과 언어 안내서 13장도 다시 찍은 것에 듭니다.
- 연습 8 본문의 질문 블록의 바뀐 한 줄(`현재 진술:`에 `A.reserved 2 → 0, B.reserved 1 → 0,`이 붙음)을 소유자가 2026-12-14에 승인해(goethe-lang 결정 243), 연습 7~9의 승인된 글을 묶는 해시(`press/test_press.py`의 `APPROVED_WRITING_SHA`)를 `08ba7addbeab`에서 `9e90f6290bfa`로 고치고 주석을 맞췄습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- C-42: 새 꼴의 범위에 bound 가 있으면 test --impl 의 무작위 실행이 그 bound 를 넘은 걸음에서 끊겨, bound 밖의 상태에서는 구현을 모델과 견주지 않는다(결정 163. 끊은 수는 test 와 audit 에 적힌다)
- C-44: 새 꼴의 열거끼리의 비교(equals, is not)는 이제 값이 하나도 겹치지 않을 때만 읽을 때 막고, 예전에 막던 값의 모임이 다른 열거끼리의 비교(한쪽이 다른 쪽에 들거나 일부만 겹치는 것)를 받는다(결정 200, 204)
- C-37 사: goethe-playground의 조판 시험이 주문 접수 표의 칸 폭 합을 판면 612px가 아니라 지금 폭 937px까지 받습니다. 판면은 사 뒤의 PG 작업에서 정하기로 한 임시 꼴입니다(goethe-lang 결정 230)

## 0.1.42 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-32: 주문 접수의 승인 기록 `place_order.approval` (PR #156)

`site/`를 다시 찍었습니다(goethe-lang의 C-32. 주문 접수의 승인 기록 `place_order.approval`). 빌드가 PG-19 뒤로 승인 기록도 예시 파일로 실어, 감사의 출력에서 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"라는 주의 한 줄이 빠졌습니다.

- 바뀐 파일: `ch06.html`(도판 6-2, 6-3의 교정지와 판정 줄에서 주의 1이 빠짐), `appendix-b.html`(데모의 9단계와 기대 출력의 해시), `engine/examples.json`과 `engine/manifest.json`(예시 파일에 `place_order.approval`이 들고 해시가 바뀜), `engine/plates.json`, `engine/selftest.json`, `lab/expected.json`(같은 주의가 빠진 출력과 해시). 빌드와 시험의 코드는 고치지 않았습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.41 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-19: 승인 기록을 playground 빌드에 싣기(`example_names()`의 `.approval`) (PR #154)

`press/build.py`의 `example_names()`가 `goethe-lang/prototype/`의 승인 기록(`<진술>.approval`)도 예시 파일로 싣습니다(`goethe-lang/docs/work/claude-code.md`의 PG-19 절. 프로젝트 세션이 2026-12-01에 PR #152의 남은 질문 3을 권고안대로 정함). `audit`은 진술 옆의 승인 기록을 읽는데, 지금까지는 `.goethe`, `.world`, `.jsonl`, `.py`만 실어 빌드의 임시 폴더(`cli_run`, `figure_runs`)와 브라우저의 작업 폴더(`engine/examples.json`. 실험 페이지와 자체 검사)에 승인 기록이 들어가지 않았습니다. 그래서 C-32가 `prototype/place_order.approval`을 더하고 `demo_output.txt`를 다시 만들면 빌드 안의 `audit`만 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"를 내어 `demo_expected()`가 멈췄을 것입니다.

- 지금 `prototype/`에는 승인 기록이 없어 빌드의 결과는 그대로입니다. `site/`를 다시 찍어도 바뀐 파일이 없습니다.
- 저장소 밖 사본에 `place_order.approval`(지금의 승인 해시 `cb39515861ed`)을 임시로 두고 `demo_output.txt`를 다시 만들면, 고친 빌드는 멈추지 않고 고치기 전의 거르개로는 `demo_expected()`가 멈추는 것을 확인했습니다. 그 파일은 C-32가 만듭니다.
- 시험(`press/test_press.py`의 `ExampleNamesTest`): 거르개가 `.approval`을 싣고 폴더와 다른 파일은 그대로 거르는지, 예시 폴더의 사본에 지금의 승인 해시로 `place_order.approval`을 두면 빌드가 예시 파일을 실어 돌린 `audit`의 출력에서 그 주의 한 줄만 빠지는지 봅니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.40 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 기한의 단위에 맞춘 안내서와 설계 문서의 글, 결정 90~94(P-06을 닫음, PG-08d의 선행, 주문 접수의 재승인, PR #150의 남은 질문) (PR #152)

goethe-lang의 `docs/guide-ai.md`와 원고 `docs/guide-human.md`가 바뀌어 `python3 goethe-playground/press/build.py`로 `site/`를 다시 찍었습니다. playground의 다른 파일은 고치지 않았습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.39 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-31: `within`의 시간 단위(문법 제안 2, 결정 88) (PR #150)

- **틀 견본과 연구 자료.** 결정 88의 6에 따라 `frames/seats/seats/book_seats.goethe`(`within 5 minutes`)와 `research/` 아래의 `.goethe` 열(`within 3 days`, `10 minutes`, `5 minutes`, `2 days`, `7 minutes`, `1 days`)을 표준형으로 다시 썼습니다. 기록인 글(`research/roundtrip/*/request.md`의 그때의 청탁서)은 다시 쓰지 않았습니다.
- **`site/`.** goethe-lang의 검사기, 레지스트리, `guide-ai.md`, 치트북, 언어 안내서, 예시가 바뀌어 다시 찍었습니다. 조판기(`press/`)의 코드는 고치지 않았습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- C-31: `diff`가 `within`의 기한을 초로 견주어, 초가 같고 단위만 바뀐 변경(`within 172800 seconds` → `within 2 days`)에는 사람의 재승인을 요구하지 않는다. 그 전에는 문장이 바뀌었다는 '변경'으로 재승인을 요구했다(결정 88의 6). 승인 기록(`.approval`)의 해시는 글에 묶이므로 감사는 그대로 맞지 않음을 잡는다

## 0.1.38 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07g): 세 브라우저와 휴대 기기(빠진 도판의 자체 검사, 세 브라우저의 키보드 확인, 결과의 기록) (PR #144)

5단계의 마지막 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것"의 PG-07g 행). 클라우드 세션이 할 수 있는 몫(Chromium)을 하고, 할 수 없는 몫(Firefox와 WebKit, 실제 한글 입력기, 전화기)은 소유자가 돌릴 명령과 손으로 할 확인, 결과를 적을 자리를 `docs/measurements/2026-11-30-stage5-browsers.md`에 두었습니다. 책의 글, 화면 문구, 도판, 엔진, 워커, `static/book.js`와 `static/book.css`는 고치지 않았습니다. Chromium에서 고칠 어긋남이 나오지 않았기 때문입니다. 다시 찍은 `site/`에서 바뀐 것은 `static/selftest.js`뿐입니다.

- **빠진 도판의 자체 검사(조건 5).** 책의 도판 26개 가운데 앞 단위들의 selftest가 보지 않던 도판을 채웠습니다. 인쇄 상태만 있는 도판(6-1, 6-2, 8-1)과 연습 5(11-5)의 명령을 작업실의 워커로 다시 돌려 교정지가 쪽에 찍힌 빌드의 글과 글자까지 같은지 봅니다(8-1, 11-5는 같음. 6-1, 6-2는 워커가 `test --impl`을 돌리지 못해 건너뜀으로 적힘). 원문 얼굴이 있는 도판 16개는 줄마다 워커가 받는 원문과 같은지 봅니다(교정지가 없는 도판 3-1은 이것이 시작 상태의 견줌). 끝에 책의 도판이 모두 어느 확인에 들었는지 보는 항목을 두어, 앞으로 selftest에 넣지 않은 도판을 실패로 알립니다. 클라우드 세션의 Chromium 158에서 긴 판 274개가 실패 없이 끝났습니다(통과 271, 건너뜀 2는 6-1과 6-2, 기준 넘음 1은 전부터 있던 워커를 새로 띄우는 시간).
- **세 브라우저의 키보드 확인(조건 6).** `tools/selftest_browser.py`의 키보드 확인(자리의 견본, 연습 2를 키보드만으로)이 macOS에서 그 플랫폼의 키로 칩니다. WebKit은 ⌥+Tab, Firefox는 `accessibility.tabfocus` 7, 글 칸의 줄 끝과 글 끝은 ⌘+→와 ⌘+↓, 여러 줄 칸의 찍기는 ⌘+Enter, 닫힌 고르기 칸은 ↑↓ 대신 후보의 첫 글자입니다. Linux와 Windows에서는 전과 같은 키입니다. macOS의 갈래는 클라우드 세션에서 돌려 보지 못했습니다. Firefox와 WebKit에서 건너뛰는 조합 확인(CDP)의 글은 합성한 사건을 `selftest.html`이 그 브라우저에서도 본다고 밝힙니다. 머리 주석에 세 브라우저로 돌리는 법을 적었습니다.
- **결과의 기록.** `docs/measurements/2026-11-30-stage5-browsers.md`에 Chromium의 결과, 빠졌던 도판, 정적 점검, macOS의 키, 소유자가 적을 칸(Firefox와 WebKit의 selftest, 세 브라우저의 키보드와 한글 입력기, 전화기)을 두었습니다. 5단계(PG-07)는 소유자가 확인한 조건 6과 8의 결과와 조건 7의 기록을 기다립니다.
- **설계 문서.** `docs/design.md`에서 결정 76(어휘와 범위의 초안은 AI가 내고 사람이 문장마다 확정)과 어긋나던 글을 고쳤습니다(`goethe-lang/docs/decisions.md`의 결정 82의 2가 다음 PG 작업에 둔 자리). 1절의 책, 2절의 저장소 소유자와 대상이 아닌 사람, 3.3절의 어휘와 범위, 6.4절의 쓰기 연습의 순서이고, 낡은 `guide-human.md`의 줄 번호도 맞췄습니다. 7.5절의 "AI가 어휘와 범위의 초안을 내는가"와 13절 5번의 이유에는 뜻을 바꾸지 않고 결정 76을 가리키는 구절을 붙였고, 5.1절의 표의 G2 행(지난 일을 적은 표)은 그대로 두었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.37 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 결정 76에 맞춘 사람용 글과 화면 문구 셋, 결정 86의 기록 (PR #142)

결정 86에 따라 화면 문구 셋을 고쳤습니다. 문장의 나머지는 글자 그대로입니다. 이 셋에 글자로 묶인 시험과 기대값은 없었습니다(`static/selftest.js`의 새 어휘 확인은 `frame-off` 문단에서 "질문 뽑기", "직전 판과 견주기", "청탁서 복사", "뼈대"만 찾습니다).

- **`frames/newvocab/card.json`.** `owner-robot` 항목의 까닭 "어휘는 사람이 쓰고 확정합니다."를 "어휘는 사람이 문장마다 확정합니다."로 바꿨습니다.
- **`static/workshop.js`.** `FRAME_OFF.brief`의 "어휘는 사람이 쓰고 확정하므로 이 틀에서는 싣지 않습니다."를 "어휘는 사람이 문장마다 확정하므로 이 틀에서는 싣지 않습니다."로 바꿨습니다.
- **`static/workshop.html`.** `frame-off` 문단의 "어휘는 사람이 쓰고 확정하기 때문입니다."를 "어휘는 사람이 문장마다 확정하기 때문입니다."로 바꿨습니다.
- **`site/`.** 위의 셋과 goethe-lang의 원고(`guide-human.md`), 치트북, 언어 안내서가 바뀌어 `python3 goethe-playground/press/build.py`로 다시 찍었습니다. 책의 쪽들(`index.html`, `ch01.html`~`ch12.html`, `answers.html`, `colophon.html`)은 원고의 해시가, `ch02.html`은 그에 더해 표 2-1의 두 칸이 바뀝니다. `cheatsheet.html`과 `language/`의 다섯 쪽은 고친 글과 원고의 해시가, `engine/frames.json`, `static/workshop.js`, `workshop.html`은 고친 글만큼, `engine/manifest.json`은 `frames.json`의 해시가 바뀝니다. `goethe-playground/docs/design.md`에 남은 같은 뜻의 글은 고치지 않았습니다(결정 82의 2가 다음 PG 작업에 둠).

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.36 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-18: PG-07e가 남긴 도판의 넷(명령마다의 교정지, 진전으로 재는 감시 장치와 남는 원문, 워커의 요청에 싣는 문항의 답, selftest의 제한 시간) (PR #140)

PR #131(PG-07e)의 남은 질문 2~5를 고쳤습니다(`goethe-lang/docs/decisions.md`의 결정 85, `goethe-lang/docs/work/claude-code.md`의 PG-18 절). 승인된 글(연습의 본문, 힌트, 문항, 견본, 이미 승인된 화면 문구)과 레슨 데이터(`lessons/*/lesson.json`)는 고치지 않았고 승인본의 해시를 묶은 시험은 그대로 통과합니다. 엔진, 검사기, `press/runner.py`, 작업실은 고치지 않았습니다.

- **명령마다의 교정지(질문 2).** 명령이 둘인 연습의 도판(연습 7, 8의 check와 questions, 연습 9의 check와 diff)은 도판의 교정지(마지막 명령) 뒤에 앞서 돈 check의 교정지(`div.prior`)를 같은 꼴의 머리("교정지 · `python3 goethe.py check …` · 범례". 교정지 머리마다 범례의 고리 하나, 설계 3.4절 4)와 함께 싣습니다. 그래서 check의 출력에만 있는 힌트 7-2, 8-2의 "충돌", 7-3의 "공허함: …", 8-4의 "통과"가 독자에게 보입니다. 인쇄 상태와 워커가 다시 지은 판은 같은 함수(`press/typeset.py`의 `prior_sheets`, `press/slots.py`의 `plate_parts`)에서 나오고 빌드가 바이트까지 견줍니다. 고친 판에서는 인쇄 상태와 달라진 줄에 먹색 세로줄이 붙습니다(도판의 정의의 `prior`와 `printed_prior`). 명령이 다섯인 연습 6과 다른 장의 명령 여럿인 도판(6장 따위)은 그대로입니다.
- **진전으로 재는 감시 장치와 남는 원문(질문 3).** 책의 감시 장치는 작업 전체에 30초를 걸던 것을 설계 4절의 "진행과 벽시계"대로 명령 하나와 질문 뽑기의 변이 하나마다 30초를 거는 것으로 바꿨습니다. 워커는 명령 하나가 끝날 때마다, questions는 변이 하나가 끝날 때마다 진행을 알리고(`static/worker.js`, `slots.plate_job`의 `progress`), 책은 마지막 진전 뒤로 30초가 지나면 끊습니다(`static/book.js`). 끊기거나 그만두거나 검사기가 멈추면 결과는 인쇄 상태로 되돌리되 독자가 원문 칸에 쓴 글은 칸에 그대로 둡니다(엔진이 뜨지 않은 때는 설계 3.6절대로 조작을 모두 되돌립니다). 끊겼을 때의 알림은 `static/book.js`의 `CUT_NOTE` 한 곳에 있고, 문구는 소유자가 2026-11-30(KST)에 PR의 남은 질문의 후보에서 고른 후보 A("검사가 30초 동안 진전이 없어 끊었습니다. 인쇄된 결과로 되돌렸습니다. [쓰신 원문은 칸에 그대로 두었습니다.] 범위가 크면 탐색이 오래 걸립니다." 대괄호 안은 칸에 원문과 다른 글이 남았을 때만)입니다. 제한을 늘리는 길은 택하지 않았습니다(이유는 PR 본문).
- **워커의 요청에 싣는 문항의 답(질문 4).** 연습 7, 9의 도판은 도판 아래의 문항 도판에서 마지막으로 [답 내기]를 한 답을 워커의 요청(`quiz`)에 싣고, [답 내기]를 누르면 고친 도판을 그 답으로 다시 채점합니다. 워커는 같은 원문과 명령이면 명령을 다시 돌리지 않습니다(`slots.plate_request`의 한 칸짜리 재사용). 그래서 모범 답안을 쓰고 문항에 정답을 내면 위의 도판에 합격이 뜨고 차례의 ✓가 남습니다. 문항 도판 자신은 전처럼 풀이만 폅니다. 자체 검사의 견본(`selftest.json`)은 문항의 답을 싣고 그 답으로 채점한 판정을 기대하며, "모범 답안, 문항에 답하기 전" 견본이 하나 더해졌습니다.
- **`ci.yml`의 selftest.** 주 1회 도는 `goethe-playground-selftest`의 작업 제한을 10분에서 20분으로 늘리고(PR #131의 남은 질문 5), 그 위의 낡은 주석(3분 안팎)을 이 작업이 잰 시간(445~475초)으로 고쳤습니다.
- **자체 검사.** `static/selftest.js`의 `writingChecks`가 앞선 교정지가 있는지, 연습 7, 9에서 문항에 답하기 전(7-6, 9-7)과 정답을 낸 뒤(합격, ✓), 연습 8의 합격과 ✓, 감시 장치가 끊었을 때 원문 칸의 글이 남고 알림이 뜨는지(한도를 잠깐 줄여 끊음)를 봅니다. PG-07e에서 30초에 끊기던 연습 9의 견본은 끊기지 않고 판정이 빌드와 같아야 하며, 그래도 끊기면 "기준 넘음"입니다. `lessonChecks`는 앞선 교정지(`prior`)도 견줍니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.35 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-30: 결정 76에 맞춘 `vocabulary-owner`의 문안과 결정 83, 84의 기록 (PR #138)

- **`site/`.** goethe-lang의 레지스트리와 `syntax.py`(엔진 사본), `guide-ai.md`, 언어 안내서가 바뀌어 다시 찍었습니다. playground 쪽의 같은 뜻의 글은 고치지 않았습니다. `frames/newvocab/card.json`의 문구는 결정 82의 2가 다음 PG 작업에 두었고, `static/workshop.js`의 363행과 `static/workshop.html`의 99행은 PR #133의 목록에 없던 줄(PR #135의 남은 질문)로 C-30의 완료 조건이 이 작업에서 고치지 않는다고 적은 것입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.34 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-28: 결정 76에 따른 글의 고침과 결정 80, 81의 기록 (PR #133)

- **`docs/design.md` 13절.** 머리의 메모에 소유자가 2026-11-29에 결정 #9를 부분 번복한 것(결정 76)과, 그래서 5번은 권하는 기본값 (나) 그대로이고 8번은 따로 정하지 않았으며 결정 76이 8번의 기본값과 방향이 같다는 것을 덧붙였습니다. 8번의 이유를 결정 76에 맞췄습니다. 8번의 권하는 기본값과 5번은 고치지 않았습니다.
- **`site/`.** goethe-lang의 원고(`guide-human.md`), `guide-ai.md`, 레지스트리가 바뀌어 다시 찍었습니다. 바뀐 것은 책의 각 장의 원고 해시와 1장, 10장의 글, 차례와 앞뒤 쪽의 고리에 실린 10장의 이름, `guide-ai.html`, 엔진의 `registry` 사본과 목록, 청탁서(`engine/brief.json`)입니다. `press/test_press.py`의 원고 행 고정은 고치지 않았습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- C-28: guide-ai.md와 진단 레지스트리의 금지되는 수리 `edit-human-files`를 결정 76대로 좁혔다. 전에는 AI가 어휘 파일과 범위 파일을 고치는 일 전부를 막았고, 이제는 사람이 문장마다 확정하지 않은 글로 고치는 것을 막는다(확정된 문장은 AI가 파일에 옮겨 적는다)

## 0.1.33 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07e): 쓰기 연습 셋, 연습 7~9 (PR #131)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 다섯째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 조건 1의 나머지(연습 7~9. 이것으로 연습 9개가 빌드의 증명을 통과합니다)와 조건 2 가운데 연습 7, 8, 9의 원문 입력을 닫습니다. 이 단위가 기다리던 새 글 (다)는 소유자가 2026-11-29에 프로젝트 세션에서 초안대로 승인했고(결정 78의 1), 그 글을 글자 그대로 실었습니다(승인본의 해시 시험). 검사기, 워커(`static/worker.js`), 자리 적용(`press/slots.py`), 조판(`press/typeset.py`), 책의 스크립트(`static/book.js`)는 고치지 않았습니다.

- **연습 7. 나쁜 범위 고치기**(`lessons/ex07-fix-a-bad-world/lesson.json`). 시작 상태는 `small.world`에 치환 셋(재고 B 2개, k2와 o2의 A x 2)을 건 범위이고, 본문의 `sed` 명령이 만드는 파일과 바이트까지 같습니다. 자리는 `world small` 아래 열 줄의 여러 줄 원문 입력 하나, 명령은 `check`, `questions`, 합격은 check 통과와 `line_fits`의 'at least' 변이가 "구별되지 않는 변이"에서 빠지는 것과 문항 ①입니다. 견본 13벌(시작 상태, 모범 답안, 다른 합격 답 셋, 틀린 견본 여섯, 문항만 틀린 것 둘). 받침 힌트 7-4 는 보이는 견본이 없습니다.
- **연습 8. 답을 예시로 남기기**(`lessons/ex08-record-the-answer/lesson.json`). 시작 상태는 원본 그대로의 사본 `ex8.goethe`이고, 자리는 `examples` 절 끝(E2 아래)에 줄을 더하는 여러 줄 원문 입력입니다. 명령은 `check`, `questions`, 합격은 check 통과와 `questions`의 "이미 답한 변이"에 질문 6 / 8의 대상(lifecycle #6 의 칸 AwaitingPayment, PaymentDeclined)이 E3와 함께 나오는 것입니다. 견본 14벌.
- **연습 9. 느슨해진 가정**(`lessons/ex09-loosened-assumption/lesson.json`). 시작 상태는 A1의 `at most 1 in total`을 `at most 2 in total`로 바꾼 사본 `ex9.goethe`(본문의 `sed`가 만드는 파일과 바이트까지 같음)이고, 자리는 A1의 첫 줄 한 줄의 원문 입력입니다. 명령은 `check ex9.goethe`, `diff place_order.goethe ex9.goethe`, 합격은 check 통과와 diff의 판정 동치(`changed`가 거짓)와 문항 둘의 ①입니다. 견본 12벌. 문항 2의 풀이가 인용한 "약화"는 레슨 데이터의 `evidence`(10행의 끝을 `ignored`로 바꾼 사본)가 돌려 확인합니다.
- **도판과 문항.** 세 연습 모두 11장에 살아 있는 도판(도판 11-7, 11-8, 11-9)으로 섭니다. 표는 그 진술의 생애 주기이고 자리 줄에 원문 칸 하나가 있습니다(별지는 쓰지 않습니다). 연습 7과 9의 정답 대조 문항은 도판 바로 아래의 문항 도판(`fig-11-7-q`, `fig-11-9-q`. 캡션 없음)입니다. 워커의 요청에는 문항의 답이 없어 도판의 판정은 문항을 답하지 않은 것으로 보고(모범 답안의 범위와 가정에서 힌트 7-6, 9-7이 보임), 문항 도판은 [답 내기]로 풀이만 펴고 판정하지 않습니다(판정표의 값이 모두 null). 합격의 판정(자리의 결과와 문항의 답을 함께 봄)은 빌드의 증명이 네이티브로 합니다.
- **빌드**(`press/build.py`). 레슨의 자리에 원문 입력(`text`: `find`와 `count`로 있는 줄을 고쳐 쓰거나, `after`로 파일 끝에 줄을 더함)을 더하고, 견본의 원문은 `{"text": …}`나 시작 상태의 글에 거는 치환 `{"edit": [[옛 글, 새 글], …]}`으로 적습니다. 원문 입력은 끝이 없어 전 조합에는 시작 상태와 모범 답안의 글만 넣고(`expect`는 `"start"`, `"reference"`로 가리킴), 읽지 못하는 글(종료 코드 2)도 견본으로 증명합니다. 자리와 문항이 함께 있는 연습은 명령의 결과에 문항의 답을 더해 채점하고, 견본의 문항의 답은 그 연습의 문항과 보기여야 합니다. 문항의 풀이가 인용한 문구는 증명에서 돈 출력이나 `evidence`의 출력 가운데 하나에 있어야 합니다. 셸 명령의 대조에 `from_original`(원본에서 시작 파일을 짓는 명령)을 더했습니다. 브라우저에서 작업 제한(30초)에 걸리는 견본(`"browser": "cut"`. 연습 9의 "기점 사건을 Submit 으로 바꿈", 네이티브에서 약 22초)은 증명에 두고 워커로 다시 돌려 견주는 견본에서 빼서 `site/engine/selftest.json`의 `cut`에 싣습니다.
- **원고 인용 대조.** 조판 지시서의 11장에 연습 7~9의 도판 셋과 새 코드 블록 셋을 더했습니다. 연습 8의 질문 블록은 명령 없이 출력을 발췌한 것이어서 새 종류 `output`(`run`의 실제 출력에 같은 차례로 있어야 함. 보고의 이름 "발췌한 출력")으로 견줍니다. 원고의 코드 블록 14개가 모두 같습니다.
- **변환기**(`press/markdown.py`). 책의 원고(`book`)와 연습의 글(힌트, 문항, 풀이)에서만 링크가 될 수 없는 대괄호 한 쌍(`[현재 진술]`, `[변이]` 꼴)을 글자 그대로 읽습니다(새 인자 `brackets`). 연습 8의 본문과 힌트 8-2가 검사기의 단추 이름을 옮기기 때문입니다. CommonMark와 GitHub도 링크의 정의가 없으면 글자 그대로 찍습니다(cmark-gfm으로 대조, 각주를 켠 것까지). 대괄호 안의 글은 밖의 글과 같이 보고(안의 `_`, `~`, `&`, `<` 따위는 여전히 멈춤), 링크, 그림, 정의, 할 일 목록(`[ ]`, `[x]`), 각주(`[^`)의 꼴도 여전히 멈춥니다. 다른 문서(언어 안내서, AI용 작성법, 치트북)는 전처럼 `[`에서 멈춥니다.
- **글꼴.** 힌트 8-4의 "내밉니다"의 '밉'이 커밋된 본명조 조각에 없어 `tools/fetch_fonts.py`로 조각 하나(42번, 51,696바이트)를 더했습니다(`static/fonts/`, `static/book.css`의 본명조 구간).
- **자체 검사.** `static/selftest.js`에 `writingChecks`를 더했습니다. 도판 셋의 인쇄 상태가 빌드의 시작 상태와 같은지(설계 8.4절 selftest의 (가)), 원문 칸에 모범 답안을 실제로 써서 찍으면(여러 줄은 Ctrl+Enter, 한 줄은 Enter) 워커의 판정이 보이는지(조건 2), 되돌리면 인쇄 상태인지, 문항 도판이 판정하지 않는지, `cut`의 견본이 끊기는지(끊기면 "기준 넘음")를 봅니다. 견본마다 워커 경로로 다시 돌려 견주는 것은 PG-07b의 `lessonChecks`가 그대로 합니다. 그 견본이 서른넷 늘어 `selftest.html`의 실행이 7분 반쯤 걸리므로 `tools/selftest_browser.py`의 기다림을 8분에서 15분으로 늘렸습니다.
- **시험.** `press/test_press.py`에 `WritingLessonTest`(승인본의 해시, 쪽에 글자 그대로, 견본의 판정, 원문 입력의 자리, 도판 아래의 문항, 워커의 판정, 원본에서 짓는 셸 명령과 어긋난 데이터에서 빌드가 멈춤, 원고의 본문과 블록의 자리, 질문 블록이 검사기의 출력과 같음)를 더하고, 변환기의 대괄호, 원고 인용 대조(14개, 발췌한 출력), 코드 블록의 수(14), 연습 아홉, 교정지 머리의 수(29 → 32), 차례의 연습 목록, 글꼴의 조각 수를 맞췄습니다.
- **검사의 시간.** 연습 7~9의 증명이 questions를 서른 번 남짓 돌려, 빌드의 테스트(Python 3.9)가 전체 검사 안에서 검사마다의 시간 제한 20분을 넘었습니다(그 전에도 1172초로 가까웠습니다). `scripts/check.py`의 playground 검사 `pg-press`에만 시간 제한의 아래 끝 40분(`min_timeout`)을 두었습니다(`scripts/test_check.py`의 시험 하나). 다른 검사와 `--timeout`의 기본값 20분은 그대로입니다.
- **잰 것.** `docs/measurements/2026-11-29-stage5-writing.md`(초안의 수를 지금 검사기로 다시 확인, 브라우저의 시간, 30초 제한에 걸리는 셋, 도판에 보이는 교정지).

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.32 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-17: 흔들리는 시험 QuestionWatchTest 의 수리(잰 비의 표로 셈하는 시험과 CPU 시간으로 재는 시험) (PR #129)

전체 검사에서 흔들리던 `press/test_press.py`의 `QuestionWatchTest.test_idle_limit_leaves_room_on_both_sides`를 고쳤습니다(`goethe-lang/docs/decisions.md`의 결정 79의 2, `goethe-lang/docs/work/claude-code.md`의 PG-17 절). 이 시험은 자체 검사의 "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다" 항목이 가를 수 있도록, 정한 시간(check 의 시간 × `idlePerCheck`)의 양쪽에 1.5배의 여유가 남는지 봅니다. 벽시계로 재던 때는 `scripts/check.sh --full`의 부하 아래에서 진행 알림 사이의 가장 긴 간격 하나가 부풀어 이 시험 하나만 실패했습니다(묶음 PR #118, PR #120, 묶음 PR #121). 엔진, 워커, `press/runner.py`, 검사기, 자체 검사(`static/selftest.js`), `QUESTION_WATCH`의 값은 고치지 않았고, `site/`는 바뀌지 않습니다(`build.py --check` 통과).

- **셈하는 시험(시간을 재지 않음).** `press/build.py`의 `QUESTION_WATCH` 주석에 있던 잰 비의 표(2026-11-25, 네이티브 3.9·3.13·3.14와 브라우저 Pyodide 314.0.8의 "가장 긴 간격 / check"와 "질문 뽑기 / check"의 범위)를 데이터 `QUESTION_WATCH_MEASURED`로 옮겼습니다. `selftest.json`에는 싣지 않습니다. 새 시험 `test_recorded_ratios_leave_room_on_both_sides`가 이 표와 배수만으로, 네이티브 판마다 양쪽에 1.5배, 브라우저에 양쪽에 1배 넘는 여유가 남는지 셈합니다. 브라우저의 쪽은 새로 보는 것입니다(모두에 1.5배를 남기는 배수는 없다고 주석이 적은 그대로, 가를 수만 있는지 봄). `test_idle_limit_is_proportional_to_check`는 정한 시간이 주어진 check 의 시간에 배수를 곱해 반올림한 것이고 `selftest.json`에 실리는 것이 `QUESTION_WATCH` 그대로인지, `test_room_check_rejects_a_misplaced_limit`는 배수를 3.13 의 간격 쪽이나 3.9 의 질문 뽑기 쪽으로 어긋나게 두면 셈이 문턱 아래로 내려가는지 봅니다.
- **재는 시험(CPU 시간).** `test_idle_limit_leaves_room_on_both_sides`는 같은 입력을 격리 실행 층으로 돌려 자기를 돌린 판의 두 비를 다시 재되, 벽시계(`time.perf_counter`, `runner.run`의 `ms`) 대신 이 스레드의 CPU 시간(`time.thread_time`)으로 잽니다. 다른 시험이 함께 돌아 CPU 를 기다리는 동안은 들지 않습니다. 변이 연산자나 견본이 바뀌어 비가 달라지면(P-06 처럼) 이 시험이 먼저 실패합니다. 문턱(1.5배), check 를 질문 뽑기 앞뒤로 3·2번 잰 중앙값은 그대로입니다. 셈에서 서로 지워지던 "s배 느린 판(s = 1, 2, 4)"의 되풀이는 뺐습니다(정한 시간, 간격, 질문 뽑기가 모두 s배여서 반올림 말고는 같은 비교였음). 실패 문구는 판, 잰 값, 두 비, 양쪽의 여유를 적습니다.
- **잰 것.** 네이티브 3.9 에서 혼자, 4코어에 여섯을 함께, 들쭉날쭉한 부하(바쁜 프로세스 3~5개를 2~8초씩 켰다 껐다) 아래에서 13번 잰 CPU 시간의 비는 3.84~4.40 / 14.31~16.05 로 표의 3.9 행 안이었고, 같은 실행의 벽시계 비는 3.84~4.95 / 14.43~18.13 이었습니다. 함수 호출 수나 상태 전이(`Model.step`) 수 같은 결정적인 셈은 시간의 비와 맞지 않아(3.13 에서 호출 수의 비 2.78 / 11.30, 시간의 비 5.39 / 18.38) 쓰지 않았습니다. 이 수는 `press/build.py`의 `QUESTION_WATCH` 주석에 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.31 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07f): 서장 도판과 12장 끝의 다리, 진행 표시와 적재 표시, 독해 기록 (PR #127)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 여섯째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 번호 붙은 조건은 닫지 않고, 조건 7의 기록(두 얼굴 각각에서 찾은 수)의 재료를 둡니다. 이 단위가 기다리던 새 글 (라)는 소유자가 2026-11-29에 프로젝트 세션에서 초안대로 승인했고(결정 77의 2), 그 글을 글자 그대로 실었습니다(승인본의 해시 시험과, 결정 77의 2의 따옴표 안 글과의 대조 시험). 검사기, 원고, 워커(`static/worker.js`), 자리 적용(`press/slots.py`), 조판(`press/typeset.py`)은 고치지 않았습니다.

- **서장 "한 바퀴".** 앞붙이에 새 쪽 `round.html`(쪽 이름 "서장")을 두었습니다. 차례에서 이 책을 읽는 법 다음, 1장 앞입니다. 글은 `manuscript/frontmatter.md`이고, 머리, 단계 일곱("하나."~"일곱."은 굵게), 맺음의 아홉 문단이 승인된 글 그대로입니다. 단계 문단마다 그 바로 뒤에 인쇄 상태의 도판(도판 0-1~0-7)이 있고, 살아 있는 도판은 없습니다.
  - 0-1 의뢰서 9번(의뢰서 쪽의 그 문장으로 잇고, 번호 그대로 싣는 한 항목), 0-2 첫 초안 `place_order_missing_row.goethe`의 생애 주기 표에서 in 칸이 Cancelled인 묶음(12행 하나, 검사 전이라 빈칸과 방주 없음), 0-3 그 초안의 check 교정지에서 빈칸 오류 두 줄과 시나리오 줄과 결과 줄, 0-4 `place_order.goethe`의 같은 묶음(11행, 12행. check의 결과를 실음)과 check의 결과 줄, 0-5 questions의 질문 1 / 8(머리줄부터 "어느 쪽이 의도입니까?" 줄까지), 0-6 예시 E3의 두 줄, 0-7 E3를 넣은 판의 check에서 E3의 줄과 결과 줄, questions의 "이미 답한 변이 3개", "사람이 답해야 하는 질문 6개" 줄.
  - 교정지의 발췌는 검사기의 글 그대로이고(줄마다의 꼴은 전문의 교정지와 같고 줄의 id는 전문의 줄 번호), 건너뛴 줄 뒤에 점선의 틈을 둡니다. 교정지 머리에는 "발췌"와 범례 링크가 붙습니다. E3의 두 줄은 7장 문답 도판의 데이터(`manuscript/qa.json`의 문항 q1의 [현재 진술])에서 읽고, 같은 함수(`qa_example`)로 `examples` 절 끝에 놓은 사본을 돌립니다.
  - 빌드(`press/build.py`의 `round_plate`): 조판 지시서의 `front`의 새 글에 새 열쇠 `plates`를 읽습니다. 도판마다 번호(0-n), 붙일 문단, 진술 파일, 예시를 넣은 판, 조각(`brief`, `table`, `proof`, `example`)입니다. 명령은 도판마다 한 폴더에서 격리 실행 층과 별도 프로세스의 CLI가 글자까지 같아야 합니다. 번호가 차례대로가 아니거나, 붙일 문단이나 의뢰서의 문장이 없거나, 적은 파일이 예시가 아니거나, 결과를 실은 묶음의 방주나 행 아래의 결과가 도판에 없는 교정지의 줄로 이어지거나 표 머리의 결과가 잘려 나가거나, 고를 줄이 교정지에 정확히 하나가 아니거나 차례가 어긋나거나, 묶음의 칸이 원문의 칸과 다르거나, 예시가 check를 통과하는 답의 것이 아니거나, 장 앞의 새 글에 도판을 붙이면 빌드가 멈춥니다.
- **12장 끝의 다리.** 원고 12절의 목록 뒤에 다리 한 문단(`manuscript/workshop.md`, 승인된 글 그대로)을 붙이고, 첫 "작업실"을 `workshop.html`로 잇습니다. 글에 마크다운의 표지가 없어 변환기로 읽지 않고 한 줄 그대로 싣습니다(변환기는 산문의 `[`를 받지 않습니다). 장의 새 열쇠 `bridge`(`source`, `after`, `link`)가 적고, 붙일 자리를 찾는 꼴에 `list_starts_with`(목록의 첫 항목의 글)를 더했습니다(조판자 주를 목록에 붙이면 빌드가 멈춥니다). 다리의 [찍기]는 작업실 0의 단추 이름("찍기"와 단축키 표시)과 같습니다(시험이 봄).
- **진행 표시.** 차례의 11장 아래에 연습 1~6의 목록을 두고(`연습 N. 제목`, 그 도판으로 가는 고리. 잠금 없음), 11장의 연습 도판에 `data-exercise`를 답니다. 앞 장의 도판 4-1에는 달지 않습니다(설계 6.4절). 책(`static/book.js`)은 연습에 합격하면(워커의 채점이나 문항의 판정표의 pass) 그 번호를 `localStorage`(`goethe-book:done`)에 남기고, 차례에서 마친 연습 옆에 표시를 그립니다. 표시는 선으로 그립니다(본명조와 Goethe Mono에 ✓ 글자가 없어 글꼴의 예외를 늘리지 않으려는 것).
- **적재 표시.** 엔진을 처음 받는 동안 면주에 "조판기를 받는 중입니다 (약 6MB, 처음 한 번)"를 띄우고(`role="status"`), 다 받거나 실패하면 지웁니다. 첫 그리기 뒤에 저절로 받기 시작한 때에도 무엇을 받는지 보이게 하려는 것입니다. 640px 미만에서는 띄우지 않습니다(그 폭에서는 첫 누름에서 받고 도판이 제 알림을 띄움).
- **독해 기록.** 연습 1과 5에 답을 낼 때마다 한 줄을 `localStorage`(`goethe-book:reading-log`)에 남깁니다. 그때 보이던 얼굴, 본 얼굴의 차례, 문항마다 고른 답과 맞았는지와 고를 때 보이던 얼굴, 얼굴마다 답한 수와 맞힌 수, 판정입니다. 정답은 빌드가 `site/engine/proofs.json`의 문항만 있는 연습에 새로 싣는 `key`(lesson.json의 정답)에서 읽습니다. 차례 쪽에 그 기록을 `goethe-reading-log.json`으로 내려받는 단추와 지우는 단추를 붙입니다(지우기는 한 번 더 묻고, 지운 뒤 초점을 상자의 머리로 옮깁니다). 서버로 보내지 않고, 스크립트가 없으면 아무것도 붙지 않습니다. 자체 검사(`?selftest=1`)는 따로 된 열쇠(`goethe-book:selftest:…`)를 써서 독자의 기록을 건드리지 않습니다. 시험 입구 `answer`는 이제 `pick`(실제 change 사건을 냄)과 `submit`으로 나뉩니다.
- **자체 검사.** `static/selftest.js`가 진행 표시와 독해 기록(연습 1의 두 번의 답, 문항마다 고를 때의 얼굴, 4-1에는 채점이 없음, 11-3의 합격이 연습 3을 남김, 차례의 표시, 한 번 더 묻는 지우기, 독자의 열쇠를 건드리지 않음)을 보고, 서장 도판마다(설계 8.4절 selftest의 (가)) 그 진술의 원문(초안, 원본, E3를 넣은 판)을 작업실의 워커로 다시 돌려 교정지가 빌드의 것과 같은지, 찍힌 쪽의 도판이 빌드의 HTML과 같고 고른 줄이 워커의 교정지의 그 줄들과 같은지 봅니다. 견본은 `site/engine/selftest.json`의 `round`입니다.
- **시험.** `press/test_press.py`에 `RoundTest`(승인본의 해시, 결정 77의 2와 글자까지 같음, 쪽의 자리, 단계마다 바로 뒤의 도판, 도판 일곱의 글이 네이티브 CLI의 글과 같음, 다리의 자리와 고리와 [찍기], 차례의 연습 목록과 11장만의 `data-exercise`, `proofs.json`의 `key`, `selftest.json`의 `round`, 어긋난 지시서에서 빌드가 멈춤)를 더하고, 책의 쪽 목록에 서장을, 교정지 머리의 수를 24 → 29로 고쳤습니다.
- **잰 것.** `docs/measurements/2026-11-29-stage5-round.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.30 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07d): 7장의 문답 도판 (PR #123)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 넷째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 닫는 조건은 조건 4(7장의 문답 도판에서 첫 문항에 [현재 진술]을 누르면 이미 답한 변이와 남은 질문의 수가 바뀌고, 둘째 문항에 [둘 다 아님]을 누르면 의뢰서의 문장 번호가 보인다)입니다. 이 단위가 기다리던 새 글 (나)는 소유자가 2026-11-29에 프로젝트 세션에서 초안대로 승인했고, 그 글을 글자 그대로 실었습니다(승인본의 해시 시험). 검사기, 원고, 워커(`static/worker.js`), 자리 적용(`press/slots.py`)은 고치지 않았습니다.

- **도판 7-1을 문답 도판으로.** 원고 7절의 questions 출력 뒤의 도판 7-1이 문항 둘이 되었습니다. 문항마다 검사기의 질문 하나를 검사기의 글 그대로 싣고(지문, 현재 진술, 변이), 그 질문의 지문 바로 뒤에 스크립트가 `fieldset`과 `legend`로 묶은 실제 `<button>` 셋을 붙입니다. 단추의 이름과 물음은 빌드가 교정지의 그 질문의 끝줄(`어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]`)에서 읽어 둔 것이고, 셋은 같은 꼴(무게가 같다)이며 정답 표시는 없습니다. 답을 누르면 그 답의 글만 보이고, 다른 답을 누르면 바뀝니다. 답한 뒤의 글은 모두 "의뢰서 3번과 견주어 보십시오."로 시작하고, 그 문장이 의뢰서의 문장(`brief.html#brief-3`)으로 가는 고리입니다.
  - 문항 1: 원본 `place_order.goethe`의 questions가 내는 질문 1 / 8(대상 lifecycle #2의 emits OrderRejected, 시나리오 Submit(o1) → Submit(o3))입니다. 인쇄 상태는 지금까지의 도판 7-1(질문 여덟, 끝의 작은 글씨, 판정 줄, 교정지) 그대로입니다. [현재 진술] 뒤에는 예시 E3의 두 줄(`E3  trace: Submit(o1), Submit(o3)`, `expect: o3.state equals Draft and count of OrderRejected(o3) equals 1`)과, 그 두 줄을 `examples` 절의 끝에 놓은 사본에서 check와 questions를 다시 돌린 판정 줄, 검사기의 두 줄 "이미 답한 변이 3개  (examples 가 배제합니다)"(그 셋과 함께)와 "사람이 답해야 하는 질문 6개", 승인된 결과의 글, 다시 돌린 교정지(인쇄 상태의 교정지와 달라진 줄에 세로줄)가 보입니다. [변이] 뒤에는 변이의 결과를 적은 예시(`… count of OrderRejected(o3) equals 0`)와 그 사본의 check(판정 줄, 예시의 통과와 충돌, 교정지. 충돌 E3, 종료 1)가 보입니다. [둘 다 아님] 뒤에는 글만 있습니다.
  - 문항 2: 원본의 21행(표의 2행)에서 next 칸의 Draft를 Cancelled로 바꾼 변형 진술의 questions가 내는 질문 1 / 8입니다(변형 진술도 check를 통과, 종료 0). 문항 앞에 승인된 도입 글을 두고, 어디가 고쳐졌는지는 보이지 않습니다. 어느 답 뒤에도 예시를 제안하지 않습니다.
  - 빌드(`press/build.py`의 `qa_html`): 조판 지시서의 장마다 새 열쇠 `qa`(`id`, `after`, `data`)를 읽습니다. 문항의 데이터는 `manuscript/qa.json` 하나입니다(승인된 글, 고를 질문의 차례와 대상과 시나리오, 답마다 가리킬 의뢰서의 문장 번호, 답의 예시 두 줄과 그 결과의 수, 둘째 문항의 변형 진술을 거는 치환). 변형 진술과 예시를 놓은 사본은 `press/slots.py`의 `apply`(자리를 원문에 적용하는 한 곳)로 짓고, 사본마다 격리 실행 층과 별도 프로세스의 CLI가 글자까지 같아야 합니다. 고른 질문이 검사기의 결과와 다르거나, 답 단추의 이름이 데이터와 다르거나, 다시 뽑은 질문의 수가 데이터(이미 답한 변이 3개, 질문 6개)와 다르거나 답한 질문이 E3로 옮겨 가지 않거나, 변이의 예시가 충돌 E3가 아니거나, 변형 진술이 check를 통과하지 않거나 그 문항에 예시가 있거나, 답의 글이 의뢰서의 그 문장으로 시작하지 않거나 의뢰서에 그 문장이 없으면 빌드가 멈춥니다.
  - 답한 뒤에 보일 것은 빌드가 모두 찍어 문항마다 `<template>`에 둡니다(힌트와 같은 꼴. 찍힌 쪽에 단추와 감춘 글이 없음). 책(`static/book.js`의 `Dialogue`)은 엔진과 워커를 쓰지 않고, 스크립트가 없으면 단추도 답도 없는 인쇄 상태입니다. 조판(`press/typeset.py`의 `question_section`, `answered_html`)과 양식(`static/book.css`의 문답 도판).
- **자체 검사.** `static/selftest.js`가 문항마다 인쇄 상태(판정 줄, 교정지 머리, 교정지)가 빌드의 글과 같은지(설계 8.4절 selftest의 (가)), 단추 셋이 `fieldset`과 `legend`로 묶이고 이름이 교정지 그대로이며 꼴이 같은지, 답마다 그 답의 것만 보이고 그 HTML이 빌드가 찍은 것(`site/engine/selftest.json`의 `dialogues`)과 같은지, 첫 문항의 [현재 진술] 뒤에 이미 답한 변이 3개와 질문 6개가, 모든 답 뒤에 의뢰서 3번의 고리가 보이는지, 엔진을 받지 않는지 봅니다.
- **시험.** `press/test_press.py`에 `QaPlateTest`(승인본의 해시, 글자 그대로 실림, 원고의 questions 출력 바로 뒤의 자리, 문항 1이 검사기의 질문 1 / 8, 조건 4의 이미 답한 변이 3개와 질문 6개, [변이]의 충돌 E3, 모든 답의 의뢰서 3번 고리, 둘째 문항의 변형 진술(21행 하나만 다름)과 예시 없음, 찍힌 쪽에 단추와 감춘 답과 정답 표시가 없음, 데이터가 어긋나면 빌드가 멈춤 열 가지)를 더하고, 교정지 머리의 수(21 → 24)와 6~8장 도판의 인쇄 상태 시험이 도판 7-1의 새 꼴을 찾게 했습니다.
- **설계 문서의 수.** 설계 문서 2절 장면 4와 10절 5단계의 완료 판정 조건 4가 적은 수(이미 답한 변이 2개, 질문 1개)를 지금 검사기의 수(3개, 6개)로 고쳤습니다(소유자가 2026-11-29에 정함). 처음 적은 수는 덧붙여 남겼습니다.
- **잰 것.** `docs/measurements/2026-11-29-stage5-qa-plate.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.29 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-16 (PG-16b): Goethe 언어 안내서를 playground에 찍음 (PR #120)

PG-16a(PR #111)가 쓴 Goethe 언어 안내서의 원고 `goethe-lang/docs/language/`를 고치지 않고 파일마다 한 쪽으로 `site/language/`에 찍고, 표지 `site/index.html`의 "가제본의 다른 쪽" 맨 앞에서 링크했습니다(PG-16b, 결정 74. 할 일과 완료 조건은 작업 문서 §4 PG-16 절의 권고이고, 프로젝트 세션이 소유자의 위임(2026-11-25)으로 권고안대로 채택했습니다). 원고가 바뀌면 다음 빌드의 쪽도 따라 바뀌고, 커밋된 쪽이 낡으면 `build.py --check`가 실패합니다. 원고, 그 시험(`goethe-lang/tests/language_guide.py`), 검사기는 고치지 않았습니다.

- **쪽.** 원고 파일 하나가 쪽 하나이고, 쪽의 이름은 원고 파일의 이름에서 `.md`를 `.html`로 바꾼 것입니다(`01-getting-started.html` 따위, 21쪽). 폴더의 첫 쪽 `index.html`은 원고의 `README.md`입니다. 치트북과 AI용 작성법과 같은 판면(`.sheet`, `.guide`)이고, 쪽 머리 뒤에 그 쪽의 절 차례, 끝에 앞뒤 쪽의 고리(책과 같은 "앞 쪽", "다음 쪽")와 판(원고 파일의 줄 수와 sha256)을 둡니다. 면주는 책처럼 "Goethe 언어 안내서 · <쪽 머리>"이고, 장의 "차례"는 안내서의 첫 쪽을, 첫 쪽의 "차례"는 가제본의 차례(표지)를 가리킵니다. 살아 있는 도판은 없고 `book.js`도 싣지 않습니다.
- **차례.** 손으로 적지 않았습니다. 원고 `README.md`의 차례 표(머리에 `파일` 칸이 있는 표 하나)가 쪽의 차례이고, 빌드는 그 표의 첫 칸(장의 이름)을 그 쪽으로 가는 고리로 찍습니다. 낱말은 그대로입니다. 표의 파일과 폴더의 원고가 하나씩 맞지 않거나(빠진 원고, 두 번 적힌 파일, 없는 파일, 인라인 코드가 아닌 파일 칸), 원고의 쪽 머리가 그 행의 장 이름으로 시작하지 않으면 빌드가 멈춥니다. 앞뒤 쪽의 고리도 이 표의 차례를 따릅니다.
- **변환기.** 원고 전부가 이미 넓힌 구문(`markdown.document(text, extended=True)`) 안이어서 `press/markdown.py`는 고치지 않았습니다. 모르는 구문에서는 그 원고 파일과 줄을 알리고 멈춥니다. 상자 바로 뒤의 `검사:` 문단은 치트북처럼 판정 줄의 꼴(`p.verdict`)로 찍습니다(156곳. 낱말은 원고 그대로). 상자를 검사기로 돌려 `검사:` 줄과 견주는 일은 goethe-lang의 시험이 하고, 빌드는 다시 돌리지 않습니다.
- **빌드.** `press/build.py`의 `build_language`가 쪽들을 찍습니다. 문서 쪽의 틀 `document_page`가 폴더 안의 쪽(양식과 글꼴의 머리 `../`), 면주의 문서 이름, 차례의 자리, 앞뒤 쪽의 고리를 받게 했습니다(치트북, AI용 작성법, 어휘 정리의 바이트는 그대로입니다). `site/language/`는 빌드가 통째로 맡는 폴더(`OWNED_DIRS`)에 들어, 원고가 없어진 쪽이 남으면 `--check`가 "남음"으로 잡습니다.
- **글꼴.** 안내서의 본문 글자 가운데 셋(뗀, 뜁, 뭅)이 커밋된 본명조 조각에 없어, PG-13~PG-15와 PG-06e처럼 `tools/fetch_fonts.py`가 안내서의 쪽도 고르게 한 줄을 더하고 다시 돌렸습니다. 조각 셋(43, 49, 51)이 더해져 27개 1,115,704바이트에서 30개 1,265,064바이트가 되었고, `static/fonts/noto-serif-kr.json`과 `book.css`의 본명조 구간이 새로 쓰였습니다(고른 글자 642 → 739자, 찍힌 본문 글자 630 → 728자). 조각은 unicode-range로 그 글자가 있는 쪽(안내서 5장과 부록 가)에서만 받으므로 책의 쪽이 받는 양은 그대로입니다. 고정폭의 `⏎`(부록 가의 문법 요약이 줄바꿈을 적는 표시)는 Goethe Mono에도 본명조에도 없고 원고의 낱말은 바꾸지 않으므로, 글자 포함 검사의 알고 둔 예외(`KNOWN_FALLBACK`)에 까닭과 함께 더했습니다(약화).
- **판면.** `static/book.css`에 이 쪽들의 양식(`.language`) 한 줄을 더했습니다. 차례 표의 장 이름 칸("부록 가" 따위)이 꺾이지 않게만 합니다. 390px과 1024px에서 Chromium으로 쪽을 보았습니다.
- **시험.** `press/test_press.py`의 `LanguageTest`가 원고 파일마다 쪽이 하나이고 커밋된 `site/`와 바이트까지 같은지(두 번 찍어 같음, 폴더에 빌드가 찍지 않은 쪽이 없음), 같은 출처만 부르는지, 원문의 문단, 목록의 항목, 표의 칸, 코드 블록이 쪽마다 낱말까지 같게 원고의 차례로 있고 더한 글이 없는지(잣대는 변환기가 아닌 원고의 줄. 상자 203개, 표의 칸 968개), 차례 표의 고리와 앞뒤 쪽의 고리의 차례, `검사:` 줄의 꼴, 모르는 구문과 맞지 않는 차례에서 빌드가 멈추는지, 원고가 바뀌면 그 쪽만 바뀌는지, 원고가 없어진 쪽이 "남음"으로 잡히는지, 글자 포함과 알고 둔 예외, 표지의 링크를 봅니다.
- **글꼴의 한도.** 조각 셋이 더해져 커밋된 글꼴 전부(본명조 30조각 1,265,064바이트와 Goethe Mono 두 벌 272,748바이트)가 1,537,812바이트로, `FontTest.test_record_matches_the_tool`이 보던 3단계 조건 6의 한도(1.5MB)를 넘었습니다. 그 시험의 주석("조각이 늘어 이 줄이 걸리면 쪽마다 잰 값으로 판단한다")대로, 커밋된 `site/`의 쪽마다 unicode-range가 그 쪽의 본문 글자에 걸리는 조각과 고정폭 두 벌을 세어(책의 쪽은 `book.js`의 글과 살아 있는 도판의 견본 글자도 더해) 가장 많은 쪽이 한도 안인지 보게 바꿨습니다. 가장 많은 쪽은 `guide-ai.html`(1,224,812바이트)이고, 안내서는 5장(1,161,364바이트), 책의 5장은 864,180바이트입니다(약화). `FontTest.test_build_ships_fonts_only_after_the_glyph_check`는 `build()`처럼 안내서의 쪽도 `book_fonts`에 넘기고, 안내서가 빠지면 ⏎의 예외가 낡았다고 멈추는 것을 봅니다.
- `README.md`의 `site/` 행에 새 폴더를 적었습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- PG-16 (PG-16b): 둘입니다. (1) 글자 포함 검사의 알고 둔 예외(`KNOWN_FALLBACK`)에 고정폭 `⏎`(U+23CE, 언어 안내서 부록 가의 줄바꿈 표시) 하나를 더해, 이 글자는 커밋된 글꼴에 없이 기기의 기호 글꼴로 찍힙니다. (2) `test_press`의 글꼴 한도 시험(3단계 조건 6의 1.5MB)이 커밋된 글꼴 전부(이제 1,537,812바이트로 한도를 넘음) 대신 쪽마다 받는 조각을 셉니다(가장 많이 받는 쪽은 `guide-ai.html`의 1,224,812바이트)

## 0.1.28 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 소유자 결정): PG-07a~c의 화면 문구 승인과 풀이 1-Q1의 한 문장(결정 75) (PR #117)

소유자가 2026-11-29에 정한 대로(`goethe-lang/docs/decisions.md`의 결정 75의 2) 연습 1의 풀이 1-Q1에서 한 문장을 바꿨습니다.

- `lessons/ex01-read-the-table/lesson.json`: "11행의 쓰임 보기를 펴면 같은 시나리오가 나옵니다."를 "5장 도판 5-1의 교정지에서 행별 시나리오의 #11을 보면 같은 시나리오가 나옵니다."로 바꿨습니다. 그 문장 밖의 글자는 그대로입니다.
- `press/test_press.py`: 승인본의 해시 `APPROVED_LESSON_SHA`를 `a91f8959e75e`에서 `72107bca0595`로 맞췄습니다(글 56토막 그대로). 주석에 결정 75의 2를 적었습니다.
- `site/`: 다시 찍었습니다. 바뀐 것은 `site/ch11.html`(풀이의 문장과 레슨 데이터의 sha256) 하나이고, 빌드의 증명(연습 1의 판정표 포함)은 그대로 섭니다.
- 찍힌 도판 5-1의 교정지에 "[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)" 아래 "#11 Submit(o1) → Cancel(o1) → PaymentApproved(o1)"이 그 이름으로 있음을 확인했습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.27 (2026-11-28)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07c): 6장의 감사 열, 살아 있는 별지, 연습 5의 원본 | v2 전환 도판 (PR #115)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 셋째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 닫는 조건은 조건 3 가운데 감사 도판의 미달 8 → 5 → 2 → 0(cur 3절 레슨 11)이고, 이것으로 연습 5를 화면에서 끝낼 수 있습니다. 소유자의 승인을 기다리는 새 글은 없고, 연습 5의 물음·항목·풀이·힌트(PG-07b의 승인본)는 글자 그대로 두었습니다(승인본의 해시 시험 그대로 통과). 화면의 짧은 문구가 새로 생겼습니다(감사 열의 첫 열 머리 "빈 장부", 끝 행의 "미달"과 "n건", 방주의 안내 "▸ 열 머리를 차례로 눌러 빈 장부에서 증거를 한 명령씩 쌓아 볼 수 있습니다.", 전환 도판의 판 머리 "원본 · <파일> 1–n행"). PR의 남은 질문에 적어 승인을 청했습니다. PR #113의 남은 질문 2, 5, 6에서 프로젝트 세션이 권고안대로 정한 것을 따랐습니다. 검사기, 원고, 워커(`static/worker.js`), 자리 적용(`press/slots.py`)은 고치지 않았습니다.

- **6장의 감사 열(도판 6-3).** 도판 6-2 바로 뒤에, 빈 장부에서 `check`, `test --impl order_service.py`, `monitor log_ok.jsonl`을 하나씩 더해 가며 `audit`을 다시 돌린 감사를 열 넷(빈 장부, `check`, `test`, `monitor`)으로 놓은 표를 붙였습니다. 행은 문장(lifecycle, A1, A2, I1~I5, L1)이고 칸은 그 감사의 상태 낱말(충족, 신뢰, 미달. 미달은 별색), 끝 행은 열마다의 미달 건수(8건, 5건, 2건, 0건)입니다. 캡션은 감사 보고의 첫 줄 그대로입니다. 인쇄 상태는 모든 열과 마지막 감사의 판정 줄과 교정지입니다.
  - 빌드(`press/build.py`의 `column_html`): 조판 지시서의 장마다 새 열쇠 `columns`(`id`, `after`, `show`, `steps`, `audit`, `expect`)를 읽고, 열마다 한 폴더(빈 장부)에서 명령들을 돌립니다(격리 실행 층과 별도 프로세스의 CLI가 명령마다 글자까지 같아야 함). 쌓는 명령이 증거를 기록하지 않거나(종료 0이 아님) 열마다의 미달 건수가 `expect`(8, 5, 2, 0)와 다르면 빌드가 멈춥니다.
  - 워커는 이 열을 돌리지 못합니다. `test --impl`은 구현을 별도 프로세스로 돌리고, 감사도 장부의 `test`를 별도 프로세스로 다시 돌려 확인하는데(`goethe_lang/evidence.py`의 `_test_apart`) Pyodide에는 프로세스가 없습니다. 그래서 연습 6과 같은 꼴로(PR #113의 남은 질문 2) 빌드가 열마다의 결과(판정 줄, 교정지 머리, 교정지)를 `site/engine/plates.json`의 그 도판(`column: true`, `stages`)에 싣고, 책은 워커에 묻지 않고(엔진을 받지 않고) 고른 열의 결과를 놓습니다. 열 k(k ≥ 1)의 교정지는 앞 열의 교정지와 달라진 줄에 먹색 세로줄이 있습니다(설계 3.4절 4의 "직전 판").
  - 책(`static/book.js`의 `Column`): 열 머리를 단추로 바꿉니다. 열 k를 누르면 그 열까지만 보이고(뒤의 칸은 자리를 남긴 채 비움) 판정 줄과 교정지가 그 열의 감사로 바뀝니다. 한 명령씩 쌓도록 지금 열의 다음 열까지만 누를 수 있고, 앞의 열로는 언제든 돌아갑니다. 방주에 안내 한 줄을 붙입니다. 결과를 받지 못하면 인쇄 상태로 되돌린 뒤 "이 기기에서는 예제를 고쳐 볼 수 없습니다. 인쇄된 결과는 정확합니다."를 띄웁니다.
  - 조판(`press/typeset.py`의 `audit_column_html`)과 양식(`static/book.css`의 감사 열, 인쇄용의 글 크기).
- **살아 있는 별지와 연습 5의 전환 도판(도판 11-5).** 파일 전체를 다루는 연습을 별지(4단계의 도판 3-1과 같은 단 구성: 창 폭까지, 최대 1400px, 1248px부터 방주 단)에 싣는 길을 두고, 연습 5에 썼습니다. 레슨 데이터의 `show`가 `{"face": "versions", "sources": [원본, v2], "labels": ["원본", "v2"]}`이면 두 기능 파일을 같은 자리에서 바꿔 보는 별지(`div.leaf`)이고, 판마다 기능 파일 전체의 조판과 원문의 두 얼굴(조판이 먼저)을 두며, 빌드가 판마다 다른 판과 달라진 줄의 번호(원본 30, 31, 48행 · v2 30, 47행)를 적습니다. PG-07b가 그 자리에 두었던 접은 원문 블록 둘을 대신합니다(PR #113의 남은 질문 5. 글은 그대로).
  - 책(`static/book.js`의 `Versions`): `[원본 | v2]`와 `[조판 | 원문]` 전환을 붙입니다. 전환은 별지를 읽는 동안 면주 바로 아래에 붙어 있어 견주는 그 자리에서 바꿉니다. 판이나 얼굴을 바꿔도 창의 스크롤 위치와 원문 블록의 가로 스크롤은 그대로이고, 얼굴은 두 판이 같이 씁니다. 고른 판과 얼굴은 `data-version`, `data-face`에 남습니다(PG-07f의 독해 기록이 읽음). 달라진 줄의 세로줄은 [답 내기] 뒤에만 긋습니다. 스크립트가 없으면 원본의 조판이 보이고 원문과 v2는 접혀 있습니다.
  - 양식(`static/book.css`): 별지의 단 규칙을 `.leaf` 안의 조판에도 걸고, 판의 머리, 전환, 세로줄, 인쇄용의 글 크기를 더했습니다.
- **자체 검사.** `static/selftest.js`가 감사 열의 인쇄 상태(모든 열, 마지막 감사)가 빌드의 글과 같은지(설계 8.4절 selftest의 (가)), 열 머리를 차례로 누르면 열마다 판정 줄·교정지 머리·교정지가 빌드의 견본과 같고 미달이 8 → 5 → 2 → 0으로 주는지, 다음 열 너머는 누를 수 없고 엔진을 받지 않는지 봅니다. 전환 도판은 원본의 조판에서 시작하고, 판을 바꿔도 스크롤 위치가 그대로이고, 답을 낸 뒤에야 빌드가 적은 줄에 세로줄이 그어지는지 봅니다. `tools/selftest_browser.py`의 별지 측정(1024px의 진술 단, 1440px·1024px의 문장 라벨)에 11장을 더했습니다.
- **글꼴 기록.** `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`를 새로 썼습니다(고른 글자 632 → 642자, 찍힌 본문 글자 620 → 630자. PG-07b의 승인본 글자 ①~⑧, 밀, 펴. 조각 woff2와 `book.css`의 본명조 구간은 그대로). PR #113의 남은 질문 6.
- **시험.** `press/test_press.py`에 `AuditColumnTest`(미달 8 → 5 → 2 → 0과 명령별 종료 코드, 도판 6-2 바로 뒤의 자리, 인쇄 상태의 열·상태·끝 행·교정지, 열마다의 세로줄, 감사 열이 어긋나면 빌드가 멈춤 다섯 가지)와 `VersionsLeafTest`(달라진 줄의 번호, 두 판과 두 얼굴, 찍힌 쪽에 세로줄이 없음, 문항과 결과는 그대로, 전환 도판이 어긋나면 빌드가 멈춤 세 가지)를 더하고, 교정지 머리의 수(20 → 21)와 `plates.json`의 도판 목록에 6-3을 넣었습니다.
- **시험 시간.** 묶음 PR #114의 `--full`에서 `goethe-playground: 빌드의 테스트`(3.9)가 1172초로 검사마다의 제한 1200초에 가까웠습니다. `test_press`가 빌드 전체를 같은 프로세스와 별도 프로세스에서 한 번씩 더 돌린 것이 3.9 단독 506초 가운데 212초였습니다. `BuildTest`가 같은 프로세스에서 빌드를 한 번만 돌리고 그 산출물로 `--check`의 길(일치, 다른 바이트, 빌드가 찍지 않은 파일)을 보게 바꿨습니다. 별도 프로세스의 `build.py --check`는 `scripts/check.py`의 검사 `pg-site`가 두 판(3.9, 3.14)에서 그대로 돌리므로 여기서는 돌리지 않습니다. 남은 파일은 진짜 `site/`에 파일을 만들지 않고 산출물에서 한 파일을 빼서 보므로, 같은 때에 다른 판의 `build.py --check`가 돌아도 거짓으로 실패하지 않습니다. 3.9 단독으로 506초(시험 267개) → 365초(시험 277개)입니다. `check.sh`의 제한(20분)은 그대로입니다.
- **잰 것.** `docs/measurements/2026-11-28-stage5-audit-column.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.26 (2026-11-28)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 소유자 결정의 기록): 묶음 PR의 병합 커밋에 태그를 다는 일을 Claude Code 세션에 맡김(결정 73) (PR #110)

`docs/design.md` 8.4절이 최상위 `CONVENTIONS.md`에서 옮긴 "병합과 태그는 사람이 한다"를, 결정 73(`goethe-lang/docs/decisions.md`)에 맞춰 고친 그 문장 "병합은 사람이 한다"로 바꿨습니다. CI가 `main`을 자동으로 옮기지 않는다는 그 절의 논지는 병합에 관한 것이어서 그대로입니다. 코드, 틀, `static/`, `site/`는 바꾸지 않았습니다.

### 없음(프로젝트 세션이 분배한 문서 작업): 언어 안내서(PG-16)의 등록: 소유자의 말과 새 작업, 치트북은 빠른 참조로(결정 74) (PR #112)

소유자가 2026-11-28에 문법 치트북을 읽고 한 말과 새 작업 PG-16(`goethe-lang/docs/decisions.md`의 결정 74)을 설계 문서와 README에 덧붙였습니다. 코드, 틀, `static/`, `site/`는 바꾸지 않았습니다.

- **설계 문서 10절.** 2026-11-26의 덧붙임 뒤에 2026-11-28의 덧붙임을 달았습니다. 단계 표에는 PG-16의 행을 넣지 않았고, PG-16b의 권고 공수 2일을 6단계 앞에 넣으면 작업실 본판이 92.5일째가 된다는 셈을 Claude의 것으로 적었습니다.
- **설계 문서 13절.** 머리의 2026-11-26 덧붙임 뒤에 2026-11-28의 덧붙임을 달았습니다. 2번의 차례는 바꾸지 않았습니다.
- **README.** "다음 단계"의 남은 작업을 상태 표에 맞춰 PG-05, PG-07~PG-10, PG-16으로 고치고(끝난 PG-06, PG-13~PG-15를 뺐습니다), 5번(문서 셋)에 덧붙임을 가리키는 한 문장과 6번(언어 안내서)을 더했습니다.

### PG-07 (PG-07b): 채점기와 빌드의 증명, 연습 1~6, 도판 4-1과 조판자 주 (PR #113)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 둘째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 닫는 조건은 조건 1 가운데 연습 1~6, 조건 2 가운데 연습 2, 3, 4, 6, 조건 3 가운데 연습 6의 미달 6건, 조건 6 가운데 키보드만으로 연습 2를 끝내는 것(Chromium), 조건 5의 그 몫입니다. 새 글 (가)(연습 1~6의 힌트, 연습 1과 5의 정답 대조 문항의 보기·풀이·물음, 조판자 주 주-1)는 소유자가 2026-11-28에 초안대로 승인한 글을 글자 그대로 넣고, 승인본의 해시를 시험에 묶었습니다(결정 72의 3). 검사기와 원고는 고치지 않았습니다. 연습 5의 `원본 | v2` 전환 도판은 PG-07c의 몫이라 하지 않았습니다.

- **레슨 데이터 `lessons/ex01-…`~`ex06-…/lesson.json`.** 연습마다 시작 파일(원본의 치환. 사본을 두지 않음), 보일 진술, 한 작업에서 돌릴 명령들, 자리, 합격 조건과 힌트(위에서부터 처음 맞는 것 하나), 정답 대조 문항, 모범 답안과 그 출력에 있어야 할 줄, 틀린 답의 견본(`fires`), 전 조합의 기대(`expect`), 원고의 셸 명령을 적습니다(설계 6.1절, 6.4절).
  - 연습 1 표에서 답 찾기: 자리가 없고 원문 얼굴에서 시작합니다(`조판 | 원문` 전환). 원고 11절의 물음 다섯에 보기 넷씩. 판정은 1024조합.
  - 연습 2 빈칸 만들기: 7행 지우기(check). 원고의 `grep -v`와 바이트까지 같습니다.
  - 연습 3 경계 바꾸기: `commerce.goethe`의 `at least` → `more than`(check). E1, E2가 충돌이면 합격.
  - 연습 4 범위가 질문을 바꿉니다: `stock B: on_hand`의 수 0~3(questions). 열린 질문 9개가 합격(원고 331행의 8개 → 9개). 원고의 `sed`와 바이트까지 같습니다.
  - 연습 5 변경 검토: 자리가 없고, 달라진 곳 여덟 항목을 고릅니다(항목마다 두 값의 문항 c1~c8, 256조합). 답을 한 번 내면 `diff`의 결과가 보이고 힌트가 그 diff의 어느 절을 읽을지 가리킵니다(소유자가 정함).
  - 연습 6 요구 증거 올리기: 사본 `ex6.goethe`의 I1 `requires checked` → `proved`. 명령은 설계 6.4절대로 다섯(check 원본, test 원본, monitor 원본, check 사본, audit 사본)이고, 모범 답안의 감사는 미달 6건입니다.
- **채점기 `press/grade.py`의 나머지.** `verdict`(합격이면 힌트 없음, 아니면 위에서부터 처음 맞는 힌트 하나), `first_is`(보일 힌트가 k라는 것을 조건 언어 하나로 지음. 자체 검사가 워커의 채점을 견줌), `source_view`(파서가 읽은 진술을 `{source: …}` 조건이 읽는 사전으로 옮김), `check_grading`.
- **자리 적용 `press/slots.py`(PG-07a의 파일).** 연습 6의 다섯 명령을 워커에서 한 작업으로 돌리려고 `plate_job`이 도판의 `runs`(명령들)를 받고, 도판에 `grading`이 있으면 판정(`lesson`)을 돌려주게 했습니다. 이 둘이 없는 도판(5-1, 자리의 견본)은 그대로입니다. 워커(`static/worker.js`)는 고치지 않았습니다.
- **빌드 `press/build.py`.** 레슨을 읽어 시작 파일을 짓고, 원고의 셸 명령을 임시 폴더에서 돌려 자리가 지은 파일과 바이트까지 견주고, `{{CAP}}` 같은 상수를 검사기에서 채우고, 빌드의 증명(시작 상태는 불합격, 모범 답안은 합격, 견본마다 그 힌트, 자리와 문항의 전 조합마다 `expect`대로)을 돌리고, 힌트와 풀이가 따옴표로 인용한 글이 그 힌트가 보이는 모든 조합의 실제 출력에 글자 그대로 있는지, 연습의 제목과 원고에서 온 물음이 원고 11절과 같은지 봅니다. 어긋나면 멈춥니다. 증명은 `site/engine/proofs.json`(견본마다의 종료 코드와 판정, 문항의 판정표)에 싣습니다. 자리가 있는 연습은 살아 있는 도판이 되어 `plates.json`과 `selftest.json`에 실립니다.
- **조판 지시서 `manuscript/imposition.json`.** 11장의 연습 도판 여섯(11-1~11-6)과 4장의 도판 4-1(연습 3의 자리를 쓰고 힌트는 싣지 않음. 설계 6.4절), 조판자 주 주-1을 원고의 CLI 전용 문장 두 곳(3행의 문단, 11장 첫 문단)에 붙이는 `notes`를 더했습니다. 조판자 주를 붙일 문단에 원고의 그 문장이 없으면 빌드가 멈춥니다.
- **조판 `press/typeset.py`, `static/book.js`, `static/book.css`.** 힌트의 자리(판정 줄 아래, 하나만 보임. 인쇄 상태는 시작 상태의 판정), 정답 대조 문항(찍힌 쪽은 목록과 접은 풀이이고 고르는 칸과 [답 내기]는 스크립트가 붙임), 두 얼굴(`조판 | 원문`, 원문이 먼저). 연습의 살아 있는 도판은 워커의 판정대로 힌트를 바꾸고, 문항만 있는 연습은 엔진을 받지 않고 빌드의 판정표에서 판정을 읽습니다. 답을 낸 뒤에 풀이와 연습 5의 diff가 보입니다. 자리 옆 방주의 안내는 낱말과 수의 자리만 있는 도판에서 "▸ 아래 자리 줄에서 낱말을(수를) 바꿔 볼 수 있습니다."로 줄였습니다(PG-07a의 문장은 행 짓기와 원문 칸을 말해, 그 조작이 없는 도판에 맞지 않았습니다. 자리의 견본과 5-1의 안내는 그대로).
- **자체 검사.** `static/selftest.js`가 연습의 견본을 워커 경로로 다시 돌려 명령별 종료 코드, 교정지, 도판의 조각, 채점과 판정을 빌드와 견주고(설계 8.4절 selftest의 (나)), 연습 1, 5의 [답 내기] 판정, 연습 1의 두 얼굴, 연습 2를 누르기만으로 끝내는 것을 봅니다. `tools/selftest_browser.py`는 11장을 Tab으로 지나 연습 2의 7행 번호에서 Enter로 합격에 닿는지 봅니다(조건 6의 첫째, Chromium).
- **시험.** `press/test_press.py`에 `LessonGradeTest`, `LessonTest`(승인본의 해시와 쪽의 글, 증명의 조합 수와 견본, 연습 6의 미달 6건과 명령 다섯, 판정표, 증명이 어긋나면 빌드가 멈춤 여덟 가지, 상수, 11장과 4장의 도판, 조판자 주, 워커 경로의 판정)를 더하고, 도판 5-1만 있다고 보던 시험을 연습의 도판에 맞췄습니다.
- **잰 것.** `docs/measurements/2026-11-28-stage5-lessons.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.25 (2026-11-28)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07a): 자리 넷과 원문 입력: 낱말 바꾸기, 행 지우기, 수 바꾸기, 서식으로 한 행 짓기와 원문 칸 (PR #108)

설계 문서 10절 5단계(살아 있는 도판과 연습 1~9)의 첫 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-07을 연 것", `goethe-lang/docs/decisions.md`의 결정 72). 산출물 "자리 4종"을 짓고, 조건 2와 6의 바탕(누르기와 원문 입력, 조합 중의 Enter)을 Chromium에서 시험합니다. 번호 붙은 완료 조건은 닫지 않습니다. 연습의 레슨 데이터와 채점의 나머지(PG-07b)는 하지 않았습니다. 검사기, 원고, 조판 지시서, 조판기(`press/typeset.py`), 워커(`static/worker.js`)는 고치지 않았습니다. 워커에 보내는 요청의 꼴(`{plate, slots, expect}`)은 그대로이고 자리의 값만 종류마다 다릅니다.

- **자리 적용 `press/slots.py`.** 3단계의 행 지우기 하나에 셋을 더하고 원문 입력을 두었습니다(설계 3.5절). 자리의 정의는 빌드가 짓고, 이 파일은 적힌 줄이 적힌 글과 글자까지 같을 때만 고칩니다(원문을 읽는 규칙은 여전히 없습니다).
  - `row` 행 지우기: 3단계 그대로입니다(`{"deleted": 참/거짓}`).
  - `word` 낱말을 주어진 후보로 바꾸기: 줄과 자리(`at`), 원래 낱말(`old`), 후보(`choices`). 값은 `{"choice": 후보}`입니다.
  - `number` 수 바꾸기: 줄과 자리, 숫자열, `min`~`max`. 값은 `{"value": 정수}`이고 참/거짓과 글은 받지 않습니다.
  - `compose` 서식으로 한 행 짓기: 진술의 한 행 뒤에 서식(`{칸}`마다 후보 하나)으로 한 줄을 짓습니다. 정의가 허락하면 원문 한 줄(`{"raw": 글}`)로도 짓습니다(설계 6.2절의 `raw_allowed`). 칸을 덜 고르거나 빈 원문이면 짓지 않은 것입니다.
  - `text` 원문 입력: 한 줄이나 몇 줄을 독자가 쓴 글로 바꿉니다. 한 줄 칸은 줄바꿈을 받지 않습니다.
  - 고른 값이 원문 그대로인 자리는 고친 것이 아닙니다. 같은 줄의 낱말과 수는 뒤에서부터 바꾸고(겹치면 정의를 거절), 원문 입력의 줄에는 다른 자리가 걸릴 수 없으며, 지운 행의 줄에 걸린 낱말과 수는 그 줄과 함께 빠집니다. 줄 번호는 모두 원문의 것입니다.
  - 진술을 읽지 못한 판(해석 오류)에서는 표 대신 해석 오류의 자리(`typeset.parse_error_html`. 그 파일의 원문, 그 줄의 별색 괘선, 줄 아래의 문장)를 짓습니다. 도판의 살아 있는 조각은 다섯(`table`, `verdict`, `outside`, `perror`, `proof`)이 되었습니다. 교정지를 인쇄 상태와 견주는 것은 행을 지운 판만이 아니라 자리를 하나라도 고친 판입니다.
- **빌드 `press/build.py`.** 살아 있는 도판의 자리를 `LIVE`에 사람이 읽는 꼴로 적고(행 번호, 또는 파일과 그 파일에서 한 줄에만 있는 글 `find`), 빌드가 원문의 줄과 그 글을 찾아 `slots.py`의 정의로 바꿉니다. `find`가 여러 줄에 있거나 없으면, `old`가 `find`에 한 번이 아니면, 정의가 겹치면 멈춥니다. 도판 5-1의 자리(11행과 7행)는 이 위로 옮겼고, `site/ch05.html`과 `site/engine/plates.json`은 바이트까지 그대로이며, 견본 넷의 교정지와 도판의 조각도 그대로입니다(빈 `perror`만 더해짐). 해석 오류의 견본(`unread`)은 종료 2이고 표가 없고 해석 오류의 자리가 있어야 합니다.
- **자리의 견본.** 네 종류와 원문 입력을 한 도판(`fig-s-1`)에 모은 견본을 빌드가 짓고 증명해 `site/engine/selftest.json`의 `specimens`에 싣습니다(PG-06b의 방주 견본처럼 책에 싣지 않습니다). 자리는 원고의 연습을 본떴습니다: 7행 지우기(연습 2), `commerce.goethe`의 `at least` → `more than`(연습 3), `small.world`의 재고 B의 `on_hand`(연습 4), 11행 짓기(설계 6.2절의 연습 12), 범위 한 줄과 예시 E2 두 줄의 원문(연습 7, 8). 견본은 열입니다(자리 없음, 7행, 낱말, 수 2와 0, 11행을 하나 더 지음, 11행을 지우고 다시 지음, 원문 한 줄로 지은 해석 오류, 범위 한 줄의 해석 오류, E2의 기대를 바꿈).
- **`static/book.js`.** 행 지우기는 3단계 그대로 표의 행 번호의 단추입니다. 다른 자리는 도판의 판정 줄 바로 위 "자리 줄"(`div.slots`)에 원문의 그 줄을 고정폭으로 놓고 자리에 조작을 끼웁니다: 낱말은 `<select>`, 수는 [-] 값 [+](범위 끝에서 닫힘), 한 행 짓기는 칸마다 `<select>`와 허락되면 원문 한 줄 칸, 원문 입력은 `<textarea>`. 자리 줄은 워커가 지어 준 조각을 갈아 끼워도 그대로 남아, 쓰던 칸과 초점과 조합 중의 글을 잃지 않습니다. 원문 칸은 `spellcheck="false"`이고 옆에 늘 [찍기]가 있으며, 한 줄은 Enter, 여러 줄은 Ctrl+Enter(⌘+Enter)로 찍습니다. `isComposing`이 참이거나 `keyCode`가 229인 keydown은 확정으로 보지 않고, 조합 중에는 칸의 값을 건드리지 않습니다(되돌릴 값은 조합이 끝난 뒤에 넣음). 검사는 찍었을 때만 돕니다. 모든 자리가 원문 그대로이면 워커에 묻지 않고 인쇄 상태로 돌아가고, 받지 못하거나 그만두면 자리 줄의 조작도 원문으로 되돌린 뒤 엔진이 뜨지 않은 경우 닫습니다. 해석 오류의 판에서는 표를 마지막으로 읽은 판 그대로 흐리게 남기고, 해석 오류의 자리를 교정지 앞에 둡니다(설계 3.4절 표의 1). 지운 행과 같은 번호의 행을 새로 지으면 삭제선 친 원래 행에 지우기 단추가 남고 새 행이 그 번호의 고리를 받습니다. 자리 줄이 있는 도판의 방주에는 안내 한 문장을 더합니다(5-1의 안내는 그대로). 새 글자는 없어 본명조 조각과 그 기록은 그대로입니다(`tools/fetch_fonts.py --check` 통과). 시험 입구 `book.adopt`가 자체 검사가 넣은 견본을 살립니다(`?selftest=1`일 때만).
- **`static/book.css`.** 자리 줄의 양식(먹의 괘선, 누르는 범위 24px 이상, 원문 칸은 블록 안에서만 가로로 밂), 읽지 못한 판의 흐린 표, 인쇄용 CSS에서 자리 줄을 감춤을 더했습니다. 별색은 쓰지 않습니다.
- **자체 검사.** `static/selftest.js`가 견본을 5장에 넣고 살려 견본 열을 워커 경로로 다시 돌려 교정지 글, 도판의 조각 다섯, 지운 행, 채점을 빌드와 견주고, 화면의 조작으로 낱말, 수(범위 끝에서 닫힘), 한 행 짓기(칸을 덜 고르면 인쇄 상태, 지운 행 자리에 지은 행, 원문 한 줄의 해석 오류), 한 줄 원문 칸(합성한 조합 사건: `isComposing` 참과 `keyCode` 229의 Enter는 찍지 않음), 여러 줄 원문 칸(Enter는 줄바꿈, Ctrl+Enter와 [찍기]가 찍음), 막힌 엔진에서 조작이 원문으로 돌아가 닫힘을 봅니다. `tools/selftest_browser.py`는 같은 견본을 실제 키 입력만으로 다 써 보고(Tab, Enter, Space, 화살표, 타자, Ctrl+Enter), Chromium에서는 CDP의 `Input.imeSetComposition`으로 조합을 연 채 친 Enter가 찍히지 않는지 봅니다.
- **시험.** `press/test_press.py`에 `SlotKindsTest`(종류마다의 적용, 수 자리가 연습 4의 `sed`와 바이트까지 같고 행 자리가 연습 2의 `grep -v`와 같음, 같은 줄의 두 자리, 틀린 정의와 값의 거절, 바뀐 원문의 거절, 해석 오류의 자리)와 `SlotSpecimenTest`(견본이 증명되고 책에 없음, 자리 줄이 쓰는 표지, 풀리지 않는 정의가 빌드를 멈춤, `book.js`의 조합과 찍기 키)를 더하고, 5-1의 견본에 빈 `perror`만 더해졌음을 봅니다. 3단계의 시험 둘(빌드가 멈추는 경우의 행 정의, `slots.py`가 부르는 모듈)은 새 꼴에 맞췄습니다.
- **잰 것.** `docs/measurements/2026-11-28-stage5-slots.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.24 (2026-11-28)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-06 (PG-06e): 새 글: 이 책을 읽는 법, 의뢰서, 도판 3-1과 교정지 머리의 범례 링크 (PR #103)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 다섯째이자 마지막 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 산출물 "이 책을 읽는 법", 의뢰서, 도판 3-1(설계 6.5절)을 찍고, 4단계의 완료 판정 조건 7(새 글을 사용자가 승인함)을 닫습니다. 새 글 둘은 프로젝트 세션이 초안을 쓰고 소유자가 2026-11-28에 문장을 승인한 확정본을 글자 그대로 넣었습니다. 검사기, 원고(`guide-human.md`), `press/typeset.py`, `press/markdown.py`, `press/slots.py`, `static/book.js`는 고치지 않았습니다.

- **새 글 `manuscript/reading.md`, `manuscript/brief.md`.** "이 책을 읽는 법"은 범례 여섯 항목(도판, 판정 줄, 교정지, 방주의 라벨, 점선 밑줄, 점선 빈 행), check의 네 단계, 장부를 풀이하는 앞붙이 한 쪽(`site/reading.html`)이고 차례 다음, 1장 앞에 놓입니다. 의뢰서는 PlaceOrder의 요구를 번호 붙은 문장 열다섯으로 적은 한 쪽(`site/brief.html`)이고 4장과 5장 사이, 5장 앞에 놓입니다. 문장의 번호는 항목의 id(`brief-1`~`brief-15`)로 잡혀 5단계의 문답 도판과 연습이 가리킬 수 있습니다. 변환기가 대괄호를 링크 구문으로 보고 멈추므로 읽는 법의 `[1/4]`~`[4/4]`만 인라인 코드로 감쌌습니다(글자는 그대로입니다).
- **조판 지시서 `manuscript/imposition.json`.** 앞붙이의 새 글(`front`), 장 앞의 새 글(장의 `before`. 5장), 명령을 돌리지 않는 기능 전문의 별지(장의 `sheets`. 3장의 도판 3-1)를 적습니다. 새 글의 `lists`는 글의 목록마다 붙일 id와 항목 id의 머리이고, id가 `legend`인 목록이 범례 링크의 과녁입니다.
- **빌드 `press/build.py`.** 새 글을 변환기의 문서 한 벌(넓힌 구문)로 읽어 찍습니다. 쪽 머리 뒤에 문단과 한 줄짜리 항목의 목록만 받고, 그 밖의 구문이나 `manuscript/` 밖의 파일이면 멈춥니다. 도판 3-1은 3장의 "`place_order.goethe`를 열어 놓고 따라 읽습니다" 문단 바로 뒤에 놓는 별지로, 부록 가와 같은 기능 파일 전체의 조판(결과 없이)과 원문 보기이고, 원고 3장의 표에서 절마다의 "읽으면서 물을 것"을 그 절 표제 바로 아래(lifecycle은 표의 머리줄 아래 행)에 싣습니다. 원고의 표와 진술의 절이 하나씩 맞지 않으면 멈춥니다. 교정지 머리(도판 5-1, 6-1, 6-2, 7-1, 8-1, 부록 나의 아홉 단계)마다 읽는 법의 범례로 가는 링크 "범례"를 둡니다(설계 3.4절 4). 부록 가의 원문 블록을 짓는 부분을 도판 3-1과 함께 쓰는 함수로 옮겼습니다(부록 가의 쪽은 바이트까지 그대로입니다).
- **양식 `static/book.css`.** 부록 가의 별지 규칙을 도판 3-1(`figure.plate.sheet`)에도 겁니다. 별지인 도판은 1000px부터도 크기 컨테이너로 두지 않습니다(별지의 폭은 `main`의 폭으로 셈합니다). "읽으면서 물을 것"의 줄은 판면 폭의 본문 글꼴이고 라벨은 보조색입니다.
- **글꼴.** 의뢰서의 '풉'이 커밋된 본명조 조각에 없어 `tools/fetch_fonts.py`를 다시 돌렸습니다. 조각 하나(`noto-serif-kr-6`)가 더해지고 `static/fonts/noto-serif-kr.json`과 `book.css`의 본명조 구간이 새로 쓰였습니다.
- **시험 `press/test_press.py`.** `NewWritingTest`(9개)를 더했습니다: 승인된 글의 해시가 그대로임, 글의 줄이 쪽에 차례대로 있음, 쪽의 자리(차례 다음, 4장과 5장 사이)와 차례, 의뢰서와 범례의 id, 읽는 법의 네 단계 머리가 검사기가 찍는 머리와 같음, 교정지 머리마다 범례 링크 하나, 도판 3-1의 자리와 구조와 절마다의 물을 것(부록 가의 조판과 같음), 조판 지시서와 새 글이 틀렸을 때 멈춤. 책의 쪽 차례(`BOOK_PAGES`), 차례의 첫 항목, 5장의 고리, 별지의 양식 규칙을 견주는 시험을 새 쪽과 선택자에 맞췄습니다.
- **브라우저 selftest `tools/selftest_browser.py`.** 책의 쪽 목록에 새 글 둘을 넣고(320px과 640px의 넘침, 대비, 인쇄, 스크립트 없이 읽기), 1024px의 별지 측정과 별지의 문장 라벨 측정과 방주 측정에 3장(도판 3-1)을 더했습니다(4단계 조건 5의 별지를 도판 3-1에서도 봄).
- **설계 문서.** 8.1절 폴더 트리의 `site/`에 `reading.html`, `brief.html`을 적었습니다.
- **잰 것.** `docs/measurements/2026-11-28-stage4-new-writings.md`.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.23 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-06: 환불 진술이 남긴 넷(전액 환불의 자리, 금액 없음, 취소와 경보의 선언, 깨진 가정의 경보) (PR #78)

goethe-lang의 어휘, 진술, 구현, 안내서가 바뀌어 `site/`를 다시 찍었다(`python3 goethe-playground/press/build.py`). 바뀐 것은 `site/ch05.html`(원고와 도판의 해시), `site/engine/brief.json`, `examples.json`, `frames.json`, `manifest.json`, `plates.json`, `selftest.json`, `site/lab/expected.json`이다. PG-14(PR #87)가 찍는 `site/guide-ai.html`도 `guide-ai.md` §7을 따라 바뀌었고(본문의 `AssumptionAlert`와 판의 원고 해시), PG-13(PR #85)의 `site/cheatsheet.html`은 판의 진술 해시가 바뀌었다. PG-15(PR #88)의 `site/vocabulary.html`은 어휘에 더한 사건 넷이 Commerce의 사건 표에 실리고 판의 줄 수와 해시가 바뀌었다. 틀의 원본(`frames/`)에는 `Alert`나 `Cancel`을 적은 곳이 없어 고치지 않았다. PG-06a(PR #91)와 PG-06b(PR #93)가 찍는 책의 쪽도 다시 찍었다. 모든 장과 답, 부록, 차례, 판권은 판에 적힌 `guide-human.md`의 해시가 바뀌었고, 답과 부록 가는 원고의 `AssumptionAlert`와 어휘에 더한 줄(76행에서 93행)을, 도판 6-1·6-2·7-1·8-1은 판에 적힌 진술의 해시가, 도판 6-2와 부록 나는 시험과 감사의 결과에 찍힌 `order_service.py`의 해시가(부록 나는 판에 적힌 `demo_output.txt`의 해시도) 바뀌었다. 조판 지시서와 그 시험은 고칠 것이 없었다. PG-06c(PR #95)가 조판하는 부록 가의 기능 파일(`place_order.goethe`, `place_order_v2.goethe`)은 `AssumptionAlert`로, 6장의 도판은 진술·승인·구현의 해시로 다시 찍혔고, PG-06c의 시험도 고칠 것이 없었다.

- **치트북의 조판 지시서.** `manuscript/cheatsheet.json`의 상자 5가 `place_order.goethe`에서 바꿀 자리로 A1의 `if broken: drop, emit Alert`를 인용하고 있어, 진술이 바뀐 뒤 빌드가 "replace 의 글이 place_order.goethe 에 0번 나옵니다"로 멈췄다. 그 인용을 `emit AssumptionAlert`로 고쳤다(한 줄). 원고 `cheatsheet.md`와 상자의 글, 상자의 '검사:' 줄은 그대로다.
- **어휘 쪽의 시험.** `press/test_press.py`의 `test_every_declaration_is_on_the_page_one_for_one`이 어휘마다의 수를 고정하고 있어, 사건 넷을 더한 어휘 위에서 Commerce의 사건 수가 맞지 않았다. 그 수 하나를 7에서 11로 고쳤다(프로젝트 세션이 정함). 시험의 다른 곳은 그대로이고, 이 둘 말고 손으로 고친 playground 파일은 없다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.22 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: playground README의 책과 selftest 절을 PG-06b~d에 맞추고, L5와 4단계 조건 4의 교정 뒤 확인을 끝난 것으로 적음 (PR #99)

프로젝트 세션이 R-1에서 C-22에 분배한 셋 가운데 둘(PR #93, #95, #97이 넘긴 것)을 README 둘에 넣었습니다. 코드, `site/`, 원고, 스크립트는 바꾸지 않았습니다.

- **`README.md`의 "아직 되지 않는 것" → "책".** PG-06a까지만 적던 글을 PR #97의 "프로젝트 세션에 넘길 것" 1이 권한 글로 바꿨습니다. 6~8장의 도판과 부록 나의 여덟 종류 결과의 자리와 방주(PG-06b), 부록 가의 기능 파일 전체의 조판과 별지(PG-06c), 폭별 배치, 어두운 지면, 읽기 설정, 인쇄용 CSS, 접근성의 표지(PG-06d)를 적고, 새 글(이 책을 읽는 법, 의뢰서, 도판 3-1)을 4단계의 남은 단위로 남겼습니다. 살아 있는 도판이 5-1 하나라는 것과 연습은 5단계와 증보가 세운다는 문장은 지금의 사실과 맞아 그대로 두었습니다.
- **`tools/README.md`의 `selftest_browser.py` 절.** 하는 일을 둘만 적던 목록을 스크립트 머리의 docstring이 적은 여덟(서버 띄우기, 작업실 selftest, 작업실의 폭별 배치, 5장의 살아 있는 도판, 방주 상자, 책의 글꼴 요청, 책의 폭별 배치와 별지와 대비, 스크립트 없이 읽는 책)에 맞췄습니다. 스크립트는 고치지 않았습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.21 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-06 (PG-06d): 판면과 접근성: 폭별 배치와 별지, 어두운 지면, 읽기 설정, 인쇄용 CSS, 접근성 (PR #97)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 넷째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 4단계의 완료 판정 조건 5(320px에서 쪽 전체의 가로 스크롤이 없음, 1024px에서 별지의 진술 단이 판면 이상이고 가로 넘침이 없음, 본문 대비 4.5:1 이상)와 6(스크립트를 끈 브라우저에서 책 전체가 읽힘)을 닫습니다. 새 글(PG-06e)은 하지 않았습니다. 검사기, 원고, 조판 지시서, `press/typeset.py`, `press/slots.py`는 고치지 않았습니다.

- **양식 `static/book.css`.**
  - 별지(설계 3.1절 (나), 3.7절): 부록 가의 기능 파일 전체의 조판과 그 원문 보기가 본문 단을 깨고 창 폭까지 넓어집니다(최대 1400px, 좌우 24px. 640px 미만은 16px). 단은 별지의 폭으로 나눕니다. 768px부터 번호 단 88px(번호 64px + 사이 24px) + 진술(그보다 좁으면 번호 단 40px), 1248px부터 방주 288px을 더한 세 단이고, 그보다 좁으면 방주 단이 없고 라벨은 그 행이나 문장 아래로 접힙니다. 1024px에서 진술 단은 888px입니다. 문장 번호와 표의 # 칸은 번호 단에 내어 걸고 오른쪽 끝을 맞추며, 문장과 표의 글은 같은 칸에서 시작합니다. 별지의 규칙은 별지에만 걸려 판면 안의 기능 파일 조판은 PG-06c 그대로입니다.
  - 휴대 전화 폭(640px 미만)의 lifecycle 표: 행마다 on / when / next / emits를 쌓은 블록이고 행 번호는 블록의 머리줄(`#7`)로 옮깁니다. 칸 앞에는 머리행의 낱말이 붙습니다. 캡션은 위 굵은 선 위에 있고, 빈칸은 점선 한 쌍이며, 이름 풀이는 과녁일 때만 펴집니다. 살아 있는 도판 5-1의 지우기는 머리줄의 낱말 단추(`7 · 지우기`, 되살릴 때 `되살리기`)입니다. 표를 가로로 밀지 않습니다.
  - 어두운 지면: 기기의 설정을 따르고, 읽기 설정에서 고른 지면(`html[data-theme]`)이 그것을 덮습니다. 색은 설계 3.2절의 값 그대로입니다.
  - 읽기 설정의 양식과 그 효과: 양끝맞춤(720px 이상에서만. 설계 3.2절 "맞춤"의 후보 가의 규칙)과 문단 띄우기(들여쓰기를 거둠)는 원고의 산문 문단에만 겁니다.
  - 인쇄용 CSS: 밝은 지면의 먹과 별색 2도로 흰 종이에 찍고(어두운 지면을 따르지 않음), 머리가 아닌 글(표, 결과, 캡션, 요약 줄, 판권의 문단)을 종이의 본문보다 크지 않게 줄이고, 면주, 읽기 설정, 앞뒤 쪽의 고리, 살아 있는 도판의 안내, 교정지의 전환은 찍지 않습니다. 블록 안에서 가로로 밀던 원문과 교정지는 접어 잘리지 않게 하고, 표의 행과 문장과 머리는 쪽 사이에서 끊지 않습니다.
  - 표의 캡션 양식(표 위, 보조색).
- **스크립트 `static/book.js`.** 읽기 설정을 붙입니다. 면주의 "차례 · 판" 사이에 `<details>` 하나(표지는 낱말 "읽기 설정")를 두고, 지면(기기를 따름, 밝은 지면, 어두운 지면), 맞춤(왼쪽 맞춤, 양끝맞춤), 문단(들여쓰기, 문단 띄우기)을 라디오 단추로 고릅니다. 고른 것은 이 브라우저의 `localStorage`에 남아 책의 모든 쪽이 같이 쓰고, 다른 탭에서 고친 것과 뒤로 가기로 돌아온 쪽도 지금의 값에 맞춥니다. 저장이 막혀도 그 쪽에는 들고 다른 설정을 건드리지 않습니다. 판은 Esc, 바깥 누름, 판 밖으로 나가는 초점에서 닫힙니다. 스크립트가 없으면 이 `<details>`는 쪽에 없습니다. 살아 있는 도판의 부분은 그대로입니다.
- **빌드 `press/build.py`.** 책의 쪽마다 `static/book.js`를 싣습니다(전에는 살아 있는 도판이 있는 5장만). 쪽 머리에는 고른 값을 첫 그림 전에 다는 짧은 스크립트(`READING_BOOT`)를 둡니다(모듈을 기다리면 고른 지면이 첫 그림 뒤에 듭니다). 면주의 오른쪽은 `<div>`입니다(읽기 설정의 `<details>`가 듭니다). 판권면의 문단과 표의 간격은 `<section>`으로 싸기 전과 같습니다. 접근성의 표지(설계 3.8절)를 찍습니다: 원고의 표에 `<caption>`(장마다 `표 <장>-<번호>`), 판권의 표에 `<caption>`, 차례에 `role="doc-toc"`, 판권면에 `role="doc-colophon"`의 `<section>`. 표의 `<th scope>`, 판정 줄의 `role="status"`, Goethe 낱말의 `lang="en"`은 이미 있었습니다.
- **시험 `press/test_press.py`.** `PageStyleTest`(4개)를 더했습니다: 글자에 쓰는 색(먹, 보조, 별색)의 대비가 밝은 지면, 어두운 지면, 인쇄에서 4.5:1 이상(괘선은 3:1 이상), 읽기 설정의 값마다 양식의 규칙이 있음, 인쇄용 양식, 별지와 휴대 전화 폭의 표. `BookTest`에 셋을 더하고 하나를 바꿨습니다: 쪽마다 스크립트를 하나 싣고 찍힌 쪽에는 단추와 입력과 감춘 글이 없음, 표마다 캡션과 `scope`, 차례와 판권면의 역할, 부록 가의 별지 구조. `LivePlateTest`의 "book.js 는 결과를 읽지 않는다" 시험은 결과의 `summary`를 필드로 읽는 꼴만 보게 좁혔습니다(읽기 설정이 `<summary>` 요소를 만듭니다).
- **브라우저 selftest `tools/selftest_browser.py`.** 조건 5와 6을 재는 항목을 더했습니다. 책의 쪽 모두를 320px과 640px(200% 확대)에서 열어 쪽 전체의 가로 스크롤이 없는지(읽기 설정을 편 채로도), 부록 가를 1024px에서 열어 별지의 진술 단이 612px 이상이고 넘침이 없는지, 쪽마다 글의 대비가 모두 4.5:1 이상인지(밝은 지면, 어두운 지면, 읽기 설정으로 고른 지면) 잽니다. 고른 지면이 실제로 드는지, `book.js`를 막아도 쪽 머리의 스크립트만으로 드는지, 좁은 폭에서 접어 둔 이름 풀이가 펴지지 않았는지, 별지의 문장 라벨이 1440px에서는 방주 단에, 1024px에서는 문장 아래에 서는지, 인쇄할 때 머리가 아닌 글이 본문보다 크지 않고 흰 종이인지도 봅니다. 스크립트를 끈 브라우저로 쪽 모두를 390px과 1024px에서 열어 글이 모두 그려지고 단추와 읽기 설정이 없고 쪽 안팎의 고리가 모두 과녁을 가리키는지 봅니다. 방주 측정의 쪽에 부록 가를 더했습니다(PR #95가 넘긴 것).
- **글꼴 기록.** 본명조의 조각은 그대로이고 `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`만 새로 썼습니다(쪽의 본문 글자 610 → 611).
- **잰 것.** `docs/measurements/2026-11-27-stage4-page-and-access.md`. 조건 5와 6의 측정, 측정이 잡는 것을 본 변이, 폭별 배치, 인쇄, 접근성 표지, 독립 검토 두 차례가 찾아 고친 것입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.20 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-06 (PG-06c): 기능 파일 전체의 조판: 문장, 내어 건 번호, 증거 표시, 격자, 이름 풀이 (PR #95)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 셋째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 산출물 "기능 파일 전체의 조판(문장, 내어 건 번호, 증거 표시, 격자, 이름 풀이)"을 짓고, 부록 가의 기능 파일을 이 조판으로 찍습니다. 6단계(작업실 본판)의 조판 화면이 이것을 다시 씁니다. 판면과 접근성(PG-06d), 새 글(PG-06e)은 하지 않았습니다. 검사기, 원고, 조판 지시서, `press/slots.py`, `static/book.js`는 고치지 않았습니다.

- **조판기 `press/typeset.py`.**
  - 문장: PG-06b가 둔 문장의 자리(`div.st`의 id와 `data-statement`, 그 아래의 결과, 방주의 라벨) 안에서 문장을 조판합니다. 문장 번호(A1, I1, L1)는 왼쪽 여백에 내어 걸고, 문장의 글은 원문의 줄마다 한 블록으로 판면 안에서 접습니다. 주석은 싣지 않습니다. 절 안의 문장이 아닌 줄(observes의 `received` 따위, 문장 사이의 `none`)도 원문의 차례 그 자리에 둡니다. 문장의 범위는 파서가 묶는 규칙을 따릅니다(타이머는 한 줄, 맨 앞 칸의 줄에서 끝남).
  - 증거 표시: 감사 결과가 없는 도판에서는 `requires` 줄이 방주의 라벨 상자 안 다음 줄에 원문 그대로 옵니다. 결과의 라벨이 있으면 라벨이 먼저이고 증거 표시는 `+n`에 세지 않습니다. 감사 결과가 있는 도판은 PG-06b의 감사 표시가 그 자리에 섭니다. lifecycle의 표가 아닌 줄(`requires` 줄)은 표 바로 아래에 원문 그대로 둡니다. `requires:`(쌍점) 꼴도 같습니다.
  - 격자: 상태 × 받는 사건의 칸마다 그 칸을 덮는 행의 번호와 결말, 빈칸은 빈 상자이고 접어 둡니다.
  - 이름 풀이: 파서가 읽은 식에서 정의를 부르는 이름을 찾아 고리로 감싸고, 그 행이나 문장 바로 아래에 어휘의 원문 정의(그 정의가 부르는 정의까지)를 둡니다. 고리의 과녁일 때만 보이며 스크립트 없이 펴집니다.
  - 기능 파일 전체(`feature_html`): 머리줄, 절마다의 표제와 조판된 문장, lifecycle의 표와 `requires` 줄과 격자를 원문의 차례로 둡니다.
- **빌드 `press/build.py`.** 부록 가의 기능 파일(`place_order.goethe`, `place_order_v2.goethe`)을 조판 화면으로 먼저 싣고 원문을 `<details>`로 접어 둡니다. 어휘와 범위는 원문 그대로입니다. 살아 있지 않은 도판에 이름 풀이(6-1의 1, 2행. 6-2의 문장은 정의를 부르지 않습니다)와 lifecycle 도판(6-1)의 격자를 더했습니다. 문장 도판(6-2)에도 lifecycle 도판처럼 원문 보기(`<details>`)를 두고, 주석이 있으면 조판자 주를 적습니다. 조판에 쓰는 진술은 같은 폴더의 범위 파일 가운데 검사기가 읽는 것과 함께 읽습니다(`lend_book.goethe`는 `library.world`). 살아 있는 도판 5-1은 워커가 표를 다시 짓기 때문에 그대로입니다. 조판된 줄의 낱말이 원문의 그 줄과 같은지, 부록 가의 기능 파일에서 원문의 줄이 빠지지 않았는지 보고 다르면 멈춥니다(조판 원칙 1). 이름 풀이의 정의는 `press/lexicon.py`로 뽑습니다.
- **양식 `static/book.css`.** 내어 건 번호와 문장의 줄, 증거 표시, 이름 풀이, 격자, 기능 파일 전체의 양식입니다. 별지의 폭별 배치는 PG-06d의 몫입니다.
- **시험 `press/test_press.py`.** `FeatureTypesetTest`(14개)를 더했습니다. 독립 검토가 찾은 경우(타이머 뒤의 줄, 문장 안의 `none`, `requires:`, lifecycle의 requires 줄 둘, 캡션의 띄어쓰기, 다른 범위 파일, 결과가 있는 조판, 문장 도판의 원문 보기)를 시험으로 남겼습니다. 감시의 발견을 보던 PG-06b의 시험 하나는 방주 상자에 증거 표시가 더해진 것에 맞췄습니다.
- **글꼴 기록.** 본명조의 조각은 그대로이고 `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`만 새로 썼습니다.
- **잰 것.** `docs/measurements/2026-11-27-stage4-feature-typeset.md`. 지은 것과 놓은 곳, 낱말 대조, 시험, 방주 상자의 측정(부록 가와 6장, 1024px와 1440px에서 겹침 0, 넘침 0), 글꼴입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.19 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-06 (PG-06b): 여덟 종류 결과의 자리와 방주의 라벨: 6장 test·audit, 7장 questions, 8장 diff 도판과 부록 나의 자리별 결과 (PR #93)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 둘째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 4단계의 완료 판정 조건 3(행 아래의 결과와 방주의 라벨이 놓인 자리가 구조화된 결과의 `ref`와 같고, 방주 상자가 겹치지 않는다)을 닫습니다. 기능 파일 전체의 조판(PG-06c), 판면과 접근성(PG-06d), 새 글(PG-06e)은 하지 않았습니다. 검사기, 원고, `press/slots.py`, `static/book.js`는 고치지 않았습니다.

- **조판기 `press/typeset.py`.** 설계 3.4절 표의 여덟 종류를 인쇄 상태로 놓는 함수를 더했습니다. 자리는 진단의 ref(`location`의 절, 행, 문장. 구현 대조의 불일치는 진술이 요구한 행 `params.row`)가 정합니다.
  - 방주의 라벨(`a.mn`): 행과 문장마다 하나이고, 표시가 둘 이상이면 첫 표시와 `+n`만 적습니다. 첫 표시는 무게가 가장 큰 것(오류, 주의, 참고) 가운데 결과의 차례로 앞선 것입니다. 짝 행의 문제(겹침, 조건 확인)는 두 행의 방주에 서로의 번호를 적습니다. 라벨은 그 행이나 문장으로 가는 고리이고, lifecycle 표에서는 행의 마지막 칸 끝에 둡니다(행 번호 칸은 살아 있는 도판의 지우기 단추 자리). 판면보다 넓은 표는 라벨을 행 아래로 내립니다. 빈칸의 점선 빈 행에도 라벨과 id가 붙었습니다.
  - 문장의 자리(`statements_html`): 표 밖의 절의 문장을 원문의 줄 그대로 싣고, 그 아래에 결과, 옆에 방주의 라벨을 둡니다. 감사 결과를 주면 문장마다 `requires` 낱말과 충족/미달/신뢰를 방주에 둡니다. 절 누락은 점선 절 머리, 상태 상한은 머리의 조판자 주입니다.
  - 명령마다의 결과: 행별 시나리오의 용례 목록과 예시의 통과·충돌(check), 구현 대조의 세 줄(test. 진술이 요구한 행 아래), 판별 질문의 지문·현재 진술·변이와 끝의 작은 글씨(questions. 답 단추는 싣지 않음), 의미 diff의 네 무리와 판정(diff. 약화는 별색), 감사의 전체 표와 본문 크기의 신뢰 목록(audit), 로그의 발견(monitor. 그 문장 아래). 무리의 머리와 신뢰 목록은 교정지의 그 줄을 글자 그대로 씁니다.
  - 진술을 싣지 않는 쪽의 자리별 결과(`places_html`)와 해석 오류의 자리(`parse_error_html`: 조판하지 않은 원문, 그 줄의 별색 괘선, 줄 아래의 문장).
  - 판정 줄은 check 밖의 명령에서 결과에 나온 라벨(불일치, 약화, 발견, 미달, 위반, 주의)을 세고 질문의 수를 더합니다. check의 판정 줄은 그대로입니다. 별색은 별색의 라벨 낱말이나 오류의 무게(severity: error)인 진단에 줍니다. 이 도판 밖의 이름도 ref에서 짓습니다. 교정지의 줄을 찾는 꼴에 diff의 자체 검사와 감사 표의 미달 줄을 더했습니다.
- **빌드 `press/build.py`.** 조판 지시서의 도판이 `run`(도판의 명령들. 한 폴더에서 차례로 돌고 마지막 명령의 결과를 싣는다)과, `show.part`로 lifecycle 절 하나, 표 밖의 절 하나나 원문에서 이어진 여럿, 또는 없음(명령의 결과만)을 적을 수 있게 했습니다. 명령은 격리 실행 층과 CLI로 돌려 출력이 글자까지 같아야 합니다. 부록 나는 단계마다 결과의 자리와 판정 줄을 더했습니다(같은 아홉 명령의 구조화된 결과에서. 교정지는 그대로). 방주의 견본(`margin_specimen`: 2행의 조건을 틀리게 고쳐 한 행에 결과 넷이 몰리는 판)을 짓는 함수를 두었습니다. 책에는 싣지 않고 시험과 브라우저 selftest가 씁니다. 살아 있는 도판 5-1은 표의 방주 라벨만 늘었고, 워커가 다시 짓는 조각과 바이트까지 같습니다.
- **조판 지시서 `manuscript/imposition.json`.** 도판 넷을 더했습니다. 6-1(lifecycle 절, `test --impl order_service_buggy.py`), 6-2(always 절, `check`·`test --impl order_service.py`·`audit`), 7-1(`questions`), 8-1(`diff place_order.goethe place_order_v2.goethe`)입니다.
- **양식 `static/book.css`.** 방주의 라벨(1000px부터 방주 단, 그 아래와 넓은 표에서는 그 줄 아래), 문장의 자리, 자리별 결과, 용례 목록과 예시, 판별 질문, 의미 diff, 감사 표와 신뢰 목록, 해석 오류의 양식입니다. 폭별 배치의 나머지는 PG-06d의 몫입니다.
- **브라우저 selftest `tools/selftest_browser.py`.** 방주의 라벨이 있는 쪽(5장, 6장, 부록 나)을 1024, 1440px로 열어 블록마다 방주 상자가 겹치지 않고 창을 넘지 않는지 잽니다. 5장에는 방주의 견본을 넣고, 도판 5-1은 11행과 7행을 지운 교정 상태에서도 잽니다.
- **시험 `press/test_press.py`.** `ResultPlacesTest`(18개: 자리의 스냅숏, 행과 문장과 부록 나의 자리가 ref와 같음, 방주의 첫 표시와 `+n`과 짝 번호, 불일치와 발견과 감사의 자리, 머리 낱말이 교정지와 같음, 용례와 예시, 해석 오류, 도판의 조판 지시)를 더했습니다. 표의 마크업을 글자로 고정하던 시험 넷(빈칸의 점선 행, 열 폭, 네 칸짜리 행, 표의 언어)과 부록 나의 교정지 머리를 보던 시험, 11행을 지운 판의 빈칸 행을 보던 시험을 새 마크업(방주의 라벨, 빈칸의 id, `--tw`)에 맞췄습니다.
- **글꼴 기록.** 본명조의 조각은 그대로이고 `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`만 새로 썼습니다.
- **잰 것.** `docs/measurements/2026-11-27-stage4-result-places.md`. 결과를 놓은 곳, 조건 3의 스냅숏 시험, 방주 상자의 측정(1024, 1440px에서 겹침 0, 넘침 0), 시간입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.18 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-06 (PG-06a): 원고 전체와 조판 지시서: 장 열둘, 답, 부록 가·나, 차례, 판권과 원고 인용 대조 보고 (PR #91)

설계 문서 10절 4단계(책 전체의 인쇄 상태)의 첫 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-06을 연 것"). 4단계의 완료 판정 조건 1(원고의 코드 블록이 모두 조판 지시서에 있다), 2(데모 9블록의 교정지가 `demo_output.txt`의 토막과 같다)와, 조건 4 가운데 교정 전의 보고를 닫습니다. 결과의 자리(PG-06b), 기능 파일 전체의 조판(PG-06c), 판면과 접근성(PG-06d), 새 글(PG-06e)은 하지 않았습니다. 검사기와 원고는 고치지 않았습니다.

- **변환기 `press/markdown.py`.** 원고 `goethe-lang/docs/guide-human.md` 전체를 읽는 `book`을 더했습니다. 쪽 머리(`# `), 첫 장 앞의 앞붙이, `## <번호>. ` 장(1부터 하나씩), 장 뒤의 번호 없는 `## ` 뒷붙이(연습 1의 답)로 나누고, 장마다 PG-14의 넓힌 구문으로 읽습니다. 구문은 하나 더했습니다. 항목 바로 다음 줄에 빈 줄 없이 들인 목록(8장의 번호 목록 2)을 그 항목에 딸린 목록으로 읽고, CommonMark처럼 바깥 목록을 느슨하게 만들지 않습니다. 그 목록 뒤에 빈 줄을 두고 다시 들인 블록이나 이어 쓴 글은 모르는 구문으로 멈춥니다. 원고의 토막 14개(앞붙이, 장 열둘, 답)를 cmark-gfm으로 찍은 것과 태그와 글의 흐름이 같습니다. 3단계의 장 읽기(`chapter`, `parse`)와 치트북의 문서 읽기는 바꾸지 않았고, 5장은 두 읽기가 같은 블록을 냅니다.
- **조판 지시서 `manuscript/imposition.json`.** 원고의 장 열둘과 뒷붙이마다 찍을 파일을 적고, 원고의 코드 블록 11개마다 첫머리(`fence_starts_with`)와 그 블록이 인용하는 것(`cites`: 명령과 출력 `session`, 파일의 토막 `excerpt`와 그 파일 `of`, 따라 칠 명령 `commands`)을 적습니다. 차례에 실을 것(`contents`. 손으로 썼던 표지의 가제본 안내와 다른 쪽 일곱의 설명을 옮겼습니다), 부록 가의 예시 파일 넷과 부록 나의 데모, 판권도 여기에 있습니다. 원고의 코드 블록이 항목에 정확히 하나씩 맞지 않거나, 목록 항목에 딸린 코드 블록이 있거나(조판 지시서가 찾지 못함), 장이 빠졌거나, 모르는 열쇠가 있으면 빌드가 멈춥니다.
- **빌드 `press/build.py`.** `build_chapters`가 쪽 17개를 찍습니다. 차례 `index.html`(원고의 쪽 머리와 앞붙이, 책의 쪽 목록, 가제본의 다른 쪽. 손으로 쓴 표지를 대신합니다), `ch01.html`~`ch12.html`, `answers.html`, `appendix-a.html`(부록 가. `commerce.goethe`, `small.world`, `place_order.goethe`, `place_order_v2.goethe`를 줄 번호와 함께 글자 그대로), `appendix-b.html`(부록 나. `run_demo.sh`의 아홉 단계를 네이티브 CLI로 돌린 교정지. 0단계의 기대 출력과 같은 실행을 한 번만 씁니다), `colophon.html`(판권: 원고, 조판 지시서, `goethe.py`, 검사기 패키지, 엔진에 싣는 조판기 모듈 넷의 해시, `versions.json`의 Pyodide와 Python 판, 두 글꼴과 OFL 고지. 빌드 시각은 찍지 않습니다)입니다. 쪽마다 면주, 앞뒤 쪽의 고리, 끝의 판이 있고, 살아 있는 도판이 있는 쪽(`ch05.html`)만 `book.js`를 싣습니다. `ch05.html`은 앞뒤 쪽의 고리 한 줄만 늘었습니다. 글자 포함 검사는 새 쪽 모두를 봅니다.
- **원고 인용 대조 보고.** `citation_report`가 조판 지시서의 `cites`대로 코드 블록을 실제와 견줍니다. 명령과 출력은 `prototype/`의 사본 폴더에서 `$ ` 줄을 돌려 그 아래 줄이 실제 출력에 같은 차례로 있는지(생략은 받고 줄의 일부만 옮긴 것은 다름), 파일의 토막은 그 파일에 이어진 줄로 있는지(주석, 줄 안의 빈칸 차이, 토막 전체의 들여쓰기는 보지 않음), 따라 칠 명령은 종료 코드가 0이나 1인지 봅니다. 끝나지 않거나(600초) 돌리지 못한 명령도 그 블록의 다른 곳으로 보고하고 빌드를 멈추지 않습니다. 명령에 대는 `python3`는 빌드를 돌리는 인터프리터이고, 찍을 때와 `--check`에서 한 줄로, 새 선택지 `build.py --report`(`--check`와 함께 주지 않음)에서 블록마다 보입니다. 지금의 원고는 11개 모두 같습니다. 원고를 교정하기 전의 커밋(`90c2eee`, C-22의 `48f267e` 바로 앞)에서는 cur 2.3절의 두 곳(7장의 `변이` 줄, 8장의 diff 발췌)과, 그 뒤 검사기가 바뀌어 생긴 두 줄(7장의 질문 수, 6장의 test 대조 수)을 잡았습니다.
- **양식 `static/book.css`.** 장의 목록과 강조, 앞뒤 쪽의 고리, 차례, 부록 가·나, 판권의 양식을 더했습니다. 폭별 배치와 어두운 지면의 손질, 인쇄용 CSS, 읽기 설정은 PG-06d의 몫으로 두었습니다. 스크립트를 끈 Chromium에서 320, 390, 1024, 1440px 폭에 쪽 전체의 가로 스크롤이 없고 바깥 요청이 없습니다.
- **시험 `press/test_press.py`.** `BookMarkdownTest`(원고의 꼴, 5장이 두 읽기에서 같음, 8장의 바로 이어 들인 목록, 꼴이 틀린 원고 11가지가 그 줄에서 멈춤), `BookTest`(쪽의 차례와 커밋된 `site/`, 원고의 모든 글이 차례대로 쪽에 있음, 조건 1, 조판 지시서와 원고의 잘못 17가지, 목록에 딸린 코드 블록, 끝 줄바꿈이 없는 예시 파일, 조건 2, 부록 가의 글자, 차례, 앞뒤 쪽의 고리, `book.js`를 싣는 쪽, 면주, 판권, 글꼴), `CitationReportTest`(지금의 원고는 다른 곳 0, 교정 전과 같은 꼴의 어긋남 넷을 그 줄에서 잡음, 토막의 규칙, 끝나지 않거나 돌리지 못한 명령, 셸 글자가 든 인터프리터 경로, `--report`와 `--check`의 배타)를 더했습니다. 조판 지시서의 `chapters`가 장 열둘을 적게 되어 5장의 항목을 첫 항목으로 찾던 시험 다섯(`ChapterTest`, `PlateTest`, `LivePlateTest`)은 장 번호로 찾게 했고, 5장만 찍는다고 보던 시험 셋(`ChapterTest`의 찍는 쪽과 같은 출처, `FontTest`의 쪽 목록)과 5장의 모르는 구문 예(목록이 이제 읽히므로 인용으로)를 고쳤습니다.
- **글꼴 기록.** 본명조의 조각은 그대로입니다(원고 전체로 골랐으므로). `tools/fetch_fonts.py`를 다시 돌려 `static/fonts/noto-serif-kr.json`의 `basis`(고른 쪽의 목록과 글자 수)만 새로 썼습니다.
- **설계 문서와 README의 사실.** 원고의 코드 블록 수를 9에서 지금의 11로 고쳤습니다(1절, 8.2절의 덧붙임, 10절 4단계 조건 1). README의 "아직 되지 않는 것"의 책과, `manuscript/`·`site/`의 행, `--report`를 맞췄습니다.
- **잰 것.** `docs/measurements/2026-11-27-stage4-manuscript.md`. 찍은 쪽, 조건 1과 2, 교정 전의 커밋에서 돌린 보고 전문과 교정 뒤의 0건, cmark-gfm 대조, 폭별 넘침, 시간입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.17 (2026-11-26)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-14: AI용 작성법 (PR #87)

AI 작업 지침 `goethe-lang/docs/guide-ai.md`를 고치지 않고 그대로 조판해 `site/guide-ai.html` 한 쪽으로 찍고, 표지 `site/index.html`에서 링크했습니다(PG-14, 2026-11-26 소유자 결정). 작업실의 청탁서가 싣는 전문과 같은 파일입니다. `guide-ai.md`가 바뀌면 다음 빌드의 쪽도 따라 바뀌고, 커밋된 쪽이 낡으면 `build.py --check`가 실패합니다.

- **변환기.** `press/markdown.py`의 `document`에 넓힌 구문(`extended=True`)을 더했습니다. 한 줄짜리 항목의 목록(`- `)과 번호 목록(1부터 하나씩 오르는 번호), 항목 바로 뒤의 빈 줄 다음에 항목의 표지 너비(`- `는 두 칸, `1. `은 세 칸)만큼 들여 쓴 딸린 블록(표, 목록), 강조(`**`. 인라인 코드를 안에 둘 수 있고 CommonMark의 flanking 규칙을 따릅니다), 언어 표시가 붙은 코드 블록(표시는 찍지 않습니다), 문서 출력 검사와 생성 구간의 표지 주석(`<!-- goethe-output -->`, `<!-- generated: … -->`, `<!-- /generated -->`)입니다. 딸린 블록이 있는 목록은 CommonMark의 느슨한 목록이므로 GitHub처럼 항목마다 글을 문단으로 찍습니다(5절 끝의 목록). 표지 주석은 낱말이 아니라 검사의 표지이므로 지면에 찍지 않고, 생성 구간의 짝이 맞지 않거나 `goethe-output` 다음 줄이 코드 블록이 아니면 멈춥니다. 그 밖의 구문에서는 줄 번호와 함께 멈춥니다. 다른 깊이의 제목, `*`나 `+`의 목록, 여러 줄 항목, 항목 사이의 빈 줄(몇 줄이든), 다른 블록의 꼴로 시작하는 항목의 글(`- # …`, `- - …`, `- ---` 따위), 표지 너비보다 덜 들인 딸린 줄, 코드 블록 안에서 CommonMark가 닫는 줄로 읽는 줄(세 칸까지 들인 ```` ``` ````, 더 긴 백틱), `*` 하나, 닫지 않은 강조, 바로 옆에 ASCII 밖의 구두점이나 기호(`→`, `「` 따위)가 있어 CommonMark 0.31과 GitHub의 GFM 0.29와 유니코드 표의 판이 서로 다르게 가르는 `**`, 제목 끝의 `#`, 줄이 하나도 없는 코드 블록, 인라인 코드 밖의 자동 링크(`http://`, `www.`, 전자 우편 주소 따위), 링크, HTML 따위입니다. 또 글자 관문을 두어 탭, 줄바꿈 밖의 제어 문자(CR, NUL 따위), 띄어쓰기 밖의 공백 문자(NBSP, U+3000 따위), 공백만 있는 줄은 코드 블록 안까지 어디서든 받지 않습니다. 모두 CommonMark가 이 변환기와 다르게 읽는 글자입니다. 표의 칸 머리(`data-label`)는 머리줄이 찍힌 글 그대로입니다(인라인 코드 안의 `**`를 지우지 않습니다). 넓힌 구문은 이 쪽만 씁니다. 5장과 코어 문법 치트북은 전처럼 읽고, 두 쪽의 바이트도 그대로입니다. 코드 블록은 글이 ASCII일 때만 `lang="en"`을 답니다(한글 주석과 한글 꼴이 든 상자는 쪽의 언어 그대로). 지금까지 찍은 상자는 모두 ASCII라 바뀐 쪽이 없습니다.
- **빌드.** `press/build.py`의 `build_guides`가 원고 전부(1행부터 끝까지)를 넓힌 구문으로 읽어 치트북과 같은 판면의 쪽으로 찍습니다. 쪽 머리 뒤에 절의 차례를 두고, 판에는 원고의 해시와 찍지 않은 표지 주석의 줄 수를 적습니다. 치트북의 쪽 틀은 두 쪽이 함께 쓰는 `document_page`로 옮겼습니다(치트북의 바이트는 그대로입니다).
- **판면.** `static/book.css`에 이 쪽의 양식(`.guide`)을 더했습니다. 치트북의 양식(`.sheet`) 위에 목록, 번호 목록, 항목에 딸린 표와 목록, 강조만 더합니다. 강조 안의 인라인 코드는 GitHub처럼 굵게(Goethe Mono Bold) 찍습니다. 640px 미만에서는 치트북처럼 표의 행을 칸마다 쌓습니다. 390px과 1440px에서 쪽이 가로로 넘치지 않는 것을 Chromium으로 확인했습니다.
- **글꼴.** 원고의 본문 글자 가운데 커밋된 본명조 조각에 없던 두 글자(눗, 셌)를 위해 원고의 낱말을 바꾸지 않고 `tools/fetch_fonts.py`로 조각을 더했습니다. 이 도구가 새 쪽의 글자도 고르게 했고, 다시 돌린 결과 조각 둘(34, 56)이 더해져 24개 975,972바이트에서 26개 1,065,384바이트가 되었습니다. 고정폭(Goethe Mono)은 모두 있었습니다.
- **GitHub와 같은지.** 저장소 밖에서 cmark-gfm(GitHub의 렌더러)으로 `guide-ai.md`를 찍어, 이 쪽의 본문과 태그와 글의 흐름(3,488토큰)이 같은 것을 확인했습니다. 또 독립 검토 세 차례(검토자와 반박하는 검증자)와, 작은 문서를 무작위로 지어 변환기가 받아들인 것마다 cmark-gfm의 결과(링크 포함)와 견주는 차분 시험을 돌려, 어긋남이 0이 될 때까지 위의 멈춤을 더했습니다. 이 확인은 저장소에 들이지 않았습니다(새 의존성을 들이지 않습니다).
- **시험.** `press/test_press.py`의 `ExtendedMarkdownTest`가 넓힌 구문과 그 실패(줄 번호와 까닭), 넓히지 않은 `document`와 장(`parse`)이 넓힌 구문에서 전처럼 멈추는지를 봅니다. `GuideTest`가 커밋된 쪽과의 일치, 같은 출처만 부르는 것, 원고 전부를 읽는지, 원문의 문단과 목록의 항목과 표의 칸과 코드 블록이 낱말까지 같게 원고의 차례로 있고 더한 글이나 두 번 찍힌 글이 없는지(변환기가 아니라 원고의 줄에서 지은 잣대로 봅니다), 굵게 찍힌 글이 원고의 `**` 사이의 글과 하나씩 같은지, 항목에 딸린 블록의 자리, 표지 주석을 찍지 않는 것, 모르는 구문을 넣은 원고에서 빌드가 그 줄을 알리고 멈추는지, 원고가 바뀌면 쪽도 바뀌는지, 글자 포함, 표지의 링크를 봅니다.
- `README.md`의 `site/` 행에 새 쪽을 적었습니다.

### PG-15: 도메인별 어휘 정리 (PR #88)

예시 어휘 전부의 엔티티와 필드, 사건, 낱말의 정의를 어휘 파일에서 뽑아 `site/vocabulary.html` 한 쪽으로 찍고, 표지 `site/index.html`에서 링크했습니다(PG-15, 2026-11-26 소유자 결정. 결정 66). 손으로 쓴 설명은 싣지 않습니다. 어휘 파일이 바뀌면 다음 빌드의 쪽도 따라 바뀌고, 커밋된 쪽이 낡으면 `build.py --check`가 실패합니다. 검사기와 어휘 파일은 고치지 않았습니다.

- **범위.** 예시 어휘는 `goethe-lang/prototype`의 어휘(첫 줄이 `vocabulary`인 `.goethe`: `commerce.goethe`, `library.goethe`)와 작업실 틀의 견본이 쓰는 어휘(`approval.goethe`, `todo.goethe`, `seats.goethe`, `booking.goethe`)이고, 빌드가 그 자리에서 찾습니다(`example_vocabularies`). 그래서 예시 어휘가 더해지거나 틀의 견본이 바뀌면 쪽도 따라갑니다. 새 어휘 틀은 견본이 없고, 그 카드의 `base`(카드의 표를 채우는 데 쓰는 택배 보관함 어휘)는 예시 어휘가 아니므로 넣지 않았습니다(Claude의 권고로 진행).
- **읽는 법.** 새 모듈 `press/lexicon.py`가 어휘 하나를 검사기의 파서(`goethe_lang/syntax.py`의 `parse_vocab`)로 읽습니다(결정 66의 바). 무엇이 엔티티, 필드, 사건, 정의인지는 파서가 정하고, 이 모듈은 파서가 읽은 것을 파서가 읽은 원문의 줄(`syntax.read_lines`. 주석과 줄 끝 공백을 지운 줄)에서 찾아 보일 글만 가져옵니다. 필드의 타입은 파서가 종류로만 남기므로 그 필드의 줄에서 첫 `:` 뒤의 글을 그대로 가져오고(`Count`, `list of Line, unique by sku` 따위), 낱말의 정의는 파서가 읽은 식을 다시 찍지 않고 머리줄부터 그 선언 묶음의 끝까지의 원문 그대로 보입니다(여러 줄의 정의도 줄을 그대로 둡니다). 사건의 이름, 인자, 효과의 글은 파서가 읽은 글입니다. 찾은 글이 파서가 읽은 것과 다르면 빌드가 멈춥니다. 필드의 이름과 차례가 다를 때, 정의의 묶음에 파서가 버린 글(머리줄의 `)` 뒤에서 `:`로 시작하지 않는 글, `is` 앞의 줄, `since` 뒤에 이어 쓴 줄, 둘째 `since`)이 있을 때(쪽이 검사기가 읽은 것과 다른 식을 보이게 되므로. 파서가 읽은 조각으로 지은 글과 묶음의 글을 띄어쓰기만 빼고 견줍니다), 같은 이름의 엔티티, 정의, 사건 선언이 둘일 때(파서는 `entity`, `define`, `event`로 시작하는 머리줄을 모두 선언으로 읽고 뒤의 것으로 앞의 것을 덮습니다)입니다. 모두 검사기는 말없이 받는 꼴이고, 지금의 예시 어휘에는 없습니다. 파서가 읽지 못하는 어휘에서는 그 파일과 줄을 알리고, 파서가 메시지 없이 멈춘 어휘(머리만 있는 `event` 줄 따위)와 이름을 읽지 못한 어휘(BOM으로 시작하는 파일 따위)에서는 그 파일을 알리고 멈춥니다. 주석(`--` 뒤)은 검사기가 읽지 않으므로 싣지 않습니다.
- **빌드.** `press/build.py`의 `build_vocabularies`가 어휘마다 절 하나(어휘의 이름과 파일의 자리, 엔티티와 필드의 표, 사건의 표, 낱말의 정의)를 치트북과 같은 판면으로 찍습니다. 쪽 머리 뒤에 어휘의 차례를 두고, 판에는 어휘 파일마다의 줄 수와 해시를 적습니다. 문서 쪽의 틀 `document_page`가 여러 원본의 자리(`data-src`)를 받게 했습니다(치트북과 AI용 작성법의 바이트는 그대로입니다).
- **판면.** `static/book.css`에 이 쪽의 양식(`.vocab`)을 더했습니다. 치트북의 양식(`.sheet`) 위에 어휘마다의 작은 머리, 파일의 자리, 엔티티마다 묶은 필드의 표만 더합니다. 엔티티의 이름은 Goethe Mono의 Bold로 찍습니다. 640px 미만에서는 치트북처럼 표의 행을 칸마다 쌓습니다. 390px과 1440px에서 쪽이 가로로 넘치지 않는 것을 Chromium으로 확인했습니다.
- **글꼴.** `tools/fetch_fonts.py`가 이 쪽의 글자도 고르게 한 줄을 더하고 다시 돌렸습니다. 새 쪽의 글자는 모두 커밋된 본명조 조각과 Goethe Mono에 있어 조각은 그대로이고, 글꼴 기록(`static/fonts/noto-serif-kr.json`)의 `basis`만 바뀌었습니다(쪽 넷, 글자 601, 찍히는 글자 524). `fetch_fonts.py --check`가 산출물 29개가 바이트까지 같다고 합니다.
- **시험.** `press/test_press.py`의 `VocabularyPageTest`가 커밋된 쪽과의 일치, 같은 출처만 부르는 것, 범위가 예시 어휘 여섯이고 `base`가 없는 것, 어휘 파일의 선언(엔티티와 필드, 사건, 정의)과 쪽의 항목이 하나씩 같은 차례로 맞는지(잣대는 빌드도 파서도 아닌 원문의 줄에서 짓고, 절 전체의 행 머리, 필드, 상자, 작은 머리, 표의 수와 엔티티 표의 행 꼴도 봅니다), 쪽 머리 뒤의 차례와 절의 자리(id), 표의 머리와 칸의 차례,, 쪽의 글이 머리말과 표의 머리 말고는 모두 그 절의 어휘 파일(주석을 지운 글)에서 오는지, 파서가 읽지 못하는 어휘, 파서와 어긋나는 글(같은 이름의 선언, 파서가 버린 정의의 머리줄 끝과 줄), 이름 없는 어휘, 검사기의 예외에서 빌드가 멈추고 `since`를 `is` 앞에 쓴 정의는 그대로 싣는지, 어휘 파일이 바뀌면 쪽도 바뀌는지(필드가 없는 엔티티, 타입이 빈 필드, 인자가 없는 사건 포함), 판의 해시, 글자 포함, 표지의 링크를 봅니다.
- `README.md`의 `site/` 행에 새 쪽을 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.16 (2026-11-26)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 안내서를 C-05(세 구문)와 C-07(환불, 도서 대출)에 맞춤 (PR #82)

goethe-lang의 C-22가 `docs/guide-ai.md`와 `docs/guide-human.md`를 고쳐, 빌드가 읽는 두 원본이 바뀌었으므로 `press/build.py`로 `site/`를 다시 찍었습니다. 바뀐 생성물은 청탁서 `engine/brief.json`(`guide-ai.md` 전문), `engine/manifest.json`(그 해시), `ch05.html`(맺음말의 원고 해시)입니다. 5장의 행(72–91)과 본문, 원고의 글자는 그대로라 글꼴 조각과 글자 포함 검사는 바뀌지 않습니다. 빌드, 조판기, `static/`은 고치지 않았습니다.

### 없음(프로젝트 세션이 분배한 문서 작업): 안내서 넷과 책의 차례: 새 작업 PG-13~PG-15와 책을 작업실 본판 앞으로(결정 66) (PR #84)

소유자가 2026-11-26에 정한 차례(`goethe-lang/docs/decisions.md`의 결정 66)를 설계 문서와 README에 넣었습니다. 코드, 틀, `static/`, `site/`는 바꾸지 않았습니다.

- **10절.** 단계 표를 0, 1, 2, 새 어휘, 3, 문서 셋, 4, 5, 6, 증보, 공개의 차례로 놓고 "문서" 행(PG-13~PG-15, 권고 공수 5.5일)을 더했습니다. 누적 일수는 단계마다의 공수를 바꾸지 않고 다시 더한 추정이고(3단계 36일째, 책 77.5일째, 작업실 본판 90.5일째), 덧붙임에 셈에 넣지 않은 것(PG-12, 변환기의 겹침)과 증보의 자리가 Claude의 읽기였고 프로젝트 세션이 결정 47의 나에 따라 권장안대로 정했다는 것(결정 66의 가·나·아)을 적었습니다. "v1을 어디서 끊는가"와 "다시 판단하는 지점"에도 2026-11-26의 덧붙임을 달았습니다. 4단계가 다시 6단계보다 먼저 오므로 "6단계 앞"의 물음이 이 꼴로는 생기지 않는다는 것과, 4·5단계의 산출물 가운데 6단계가 먼저 있어야 하는 것을 찾지 못했다는 것입니다.
- **13절.** 머리에 2026-11-26의 덧붙임을, 2번 끝에 "정한 것 (2026-11-26)"을 적었습니다.
- **README.** "다음 단계"의 차례를 고치고 문서 셋의 항목을 더했습니다.

### PG-13: 코어 문법 치트북 (PR #85)

코어 문법 치트북(PG-13)을 `site/cheatsheet.html` 한 쪽으로 찍고 표지 `site/index.html`에서 링크했습니다. 원고는 goethe-lang의 `docs/cheatsheet.md`입니다.

- **변환기.** `press/markdown.py`에 문서 한 벌을 읽는 `document`를 더했습니다. 첫 줄의 쪽 머리(`# <제목>`)와 차례로 오르는 절 머리(`## <번호>. <제목>`)를 더 읽고, 그 밖에는 5장과 같은 구문만 읽어 모르는 구문에서 멈춥니다. 표는 몸의 칸마다 머리줄의 글을 `data-label`로 달 수 있습니다. 장(5장)을 읽고 찍는 동작은 그대로입니다.
- **빌드.** `press/build.py`의 `build_sheets`가 조판 지시서 `manuscript/cheatsheet.json`을 읽어 쪽을 찍습니다. 원고의 상자마다 바로 뒤의 `검사:` 줄과 조판 지시서의 항목(넣을 파일과 자리: 끝에 더함, 바꿈, 앞에 넣음)이 하나씩 짝이어야 하고, 빌드가 상자를 주문 접수 예시(`goethe-lang/prototype/`의 `commerce.goethe`, `small.world`, `place_order.goethe`)에 넣어 격리 실행 층으로 `check`를 돌린 종료 코드와 인용한 오류가 원고의 말과 다르면 멈춥니다. 쪽에는 절의 차례와 판(원고와 상자를 넣은 진술의 해시)이 붙고, `book.js`는 싣지 않습니다.
- **판면.** `static/book.css`에 이 쪽의 양식(`.sheet`)을 더했습니다. 책과 같은 판면이고 진술과 상자는 고정폭입니다. 640px 미만에서는 표의 행을 칸마다 한 줄로 쌓고 칸 앞에 머리줄의 글을 붙여, 휴대 전화 폭에서도 가로로 밀지 않고 읽힙니다. 5장의 양식은 바뀌지 않습니다.
- **글꼴.** 새 쪽의 본문 글자도 글자 포함 검사에 듭니다. `tools/fetch_fonts.py`가 이 쪽의 글자도 고르게 했고, 다시 돌린 결과 조각은 그대로이며 `static/fonts/noto-serif-kr.json`의 고른 근거(찍는 쪽 목록과 글자 수)만 바뀌었습니다.
- **시험.** `press/test_press.py`의 `SheetTest`가 커밋된 쪽과의 일치, 같은 출처만 부르는 것, 상자마다 `check`를 돌렸는지, 틀린 `검사:` 줄(판정, 종료 코드, 인용한 오류, 꼴)과 짝이 없는 상자나 항목에서 빌드가 멈추는지, 좁은 화면의 `data-label`, 글자 포함, 표지의 링크를 봅니다.
- `README.md`의 문서 표에 `manuscript/`와 새 쪽을 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.15 (2026-11-26)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-05 (PG-05d): 본명조 조각의 자체 호스팅과 빌드의 글자 포함 검사 (PR #81)

설계 문서 10절 3단계(조판기와 5장 한 장)의 넷째이자 마지막 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-05를 연 것"). 3단계의 완료 판정 조건 6의 나머지(글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB 이하)를 닫고, 조건 4를 새 글꼴로 다시 보았습니다. 3단계에서 남은 것은 소유자가 직접 하는 조건 8(처음 보는 사람 한 명에게 5장을 5분 보이고 막히는 곳을 기록)입니다. 검사기, 원고, 조판기, 조판 지시서, `static/book.js`는 고치지 않았습니다.

- **`tools/fetch_fonts.py`.** 본문 글꼴 본명조(Noto Serif KR 가변, wght 200–900)의 unicode-range 조각을 받은 그대로 `static/fonts/`에 둡니다(서브셋 없음, 설계 8.2절). 출처는 판 번호가 있는 npm 꾸러미 `@fontsource-variable/noto-serif-kr@5.3.1`이고, 크기와 SHA-256과 npm의 integrity(SHA-512)를 스크립트에 고정해 대조합니다. 고지는 Google Fonts 저장소의 `ofl/notoserifkr/OFL.txt`를 그대로 `OFL-NotoSerifKR.txt`로 둡니다(예약 글꼴 이름이 없음을 확인). 124조각 가운데 원고 `guide-human.md` 전부와, 빌드의 함수로 지금의 원본에서 찍은 장·살아 있는 도판의 견본·`book.js`에서 본문으로 찍히는 글자를 담은 조각 24개(975,972바이트)만 두고(커밋된 `site/`를 읽지 않으므로 빌드가 글자에서 멈춘 뒤에도 도구가 그 조각을 더합니다), 조각마다의 unicode-range와 실제 cmap과 해시를 `static/fonts/noto-serif-kr.json`에 적고, `static/book.css`의 본명조 구간을 씁니다. fontTools와 brotli는 cmap을 읽을 때만 쓰고, 기록에는 그 판을 적지 않습니다(`subset_fonts.py`와 같은 `requirements-fonts.txt`). 받은 파일은 해시가 맞을 때만 `--tgz`/`--ofl`의 자리에 둡니다. `--tgz`, `--ofl`로 받아 둔 파일을 쓰고, `--check`는 쓰지 않고 커밋된 산출물과 바이트까지 견줍니다.
- **`static/book.css`의 글꼴 선언.** 조각마다 `@font-face`(`font-family: "Noto Serif KR"`, `font-weight: 200 900`, `font-display: swap`, `unicode-range`)를 둡니다. `local()`은 쓰지 않으므로 기기에 깔린 같은 이름의 글꼴 대신 늘 같은 조각으로 찍힙니다. 고정폭(Goethe Mono, `block`)은 그대로입니다.
- **빌드(`press/build.py`).** 싣는 글꼴 파일을 두 글꼴 기록(`goethe-mono.json`, `noto-serif-kr.json`)에서 정하고, 해시나 크기가 다르거나 `book.css`의 본명조 구간이 기록에서 지은 글과 다르면 멈춥니다. 판에 찍히는 모든 글자가 커밋된 글꼴에 있는지 본 뒤에 글꼴을 싣습니다(`book_fonts`, 설계 8.2절, 8.4절 press): 찍은 장의 쪽, 살아 있는 도판의 견본마다 조판기가 지은 표와 교정지, `book.js`의 글을 `book.css`의 갈래(고정폭: `code`, `pre`, `table.lc`와 `tr.res` 안의 `.trace`·`code`)로 나눠, 본문 글자는 그 글자를 unicode-range에 담은 조각의 cmap에(브라우저처럼 뒤의 조각부터), 고정폭 글자는 Goethe Mono의 글자 목록에 있어야 합니다. 없으면 그 글자와 자리를 알리고 멈춥니다. `book.js`는 주석, 정규식 글자, 템플릿의 `${…}`를 가려 읽고 이스케이프와 HTML 글자 참조를 풀어 보며, 끝까지 읽지 못하면 멈춥니다. 알고 둔 예외는 `KNOWN_FALLBACK`에 까닭과 함께 적고, 지금은 `book.js`가 방주의 안내에 붙이는 `▸` 하나입니다(본명조에도 Goethe Mono에도 없어 기기의 기호 글꼴로 찍힘). 예외의 글자가 더는 찍히지 않거나 글꼴에 들어오면 예외를 지우라고 멈춥니다. `site/fonts/`에 조각 24개와 `OFL-NotoSerifKR.txt`가 더해졌습니다(산출물 45개 → 70개).
- **자체 검사.** `tools/selftest_browser.py`가 5장을 390·1024·1440px로 열어 글꼴 요청의 출처와 전송 합계(한도 1,500,000바이트), 본명조 조각을 실제로 받았는지, 받지 못한 글꼴이 없는지 봅니다. 책 폭의 배치 항목(조건 4)은 이제 글꼴을 받은 뒤에 잽니다.
- **시험.** `press/test_press.py`에 `FontTest`(범위 꼴의 왕복, 기록과 도구의 고정값, 해시와 `book.css` 구간의 대조, 갈래의 규칙, 스크립트 문자열의 추출과 놓치기 쉬운 꼴, 뒤의 조각부터 보는 대조, 없는 글자에서 멈춤, 빌드가 검사를 거쳐야 글꼴을 싣고 낡은 예외에서 멈춤, 5장의 글자가 모두 글꼴에 있음)를 더하고, 같은 출처 시험이 본명조 조각의 `url()`까지 보게 고쳤습니다.
- **잰 것.** `docs/measurements/2026-11-26-stage3-fonts.md`. 헤드리스 Chromium 158에서 세 폭 모두 글꼴 요청 16개(본명조 조각 14개와 Goethe Mono 둘)가 같은 출처이고 전송 822,138바이트였습니다. 첫 그리기(68ms)는 엔진을 받기 시작한 때(141ms)보다 먼저였고, 11행을 지운 뒤의 판정 줄은 세 폭 모두 스크롤 없이 보였습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.14 (2026-11-26)

변경 조각 7개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-05 (PG-05a): 변환기와 빌드 확장: 원고의 5장을 site/ch05.html 로 찍음 (PR #72)

설계 문서 10절 3단계(조판기와 5장 한 장)의 첫 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-05를 연 것"). 3단계의 완료 판정 조건 1(깨끗한 체크아웃에서 `build.py`가 `site/`를 만들고 `--check`가 3.9와 3.14에서 0으로 끝난다)을 닫습니다. 조판된 표와 교정지(PG-05b), 살아 있는 도판(PG-05c), 본명조의 자체 호스팅(PG-05d)은 하지 않았습니다. 검사기와 원고는 고치지 않았습니다.

- **변환기 `press/markdown.py`.** 원고의 장 하나를 읽는 엄격한 변환기입니다. 5장이 쓰는 구문(장 머리, 한 줄 문단, 언어 표시 없는 코드 블록, 맞춤 표시 없는 파이프 표, 인라인 코드)만 읽고, 목록, 인용, 강조, 링크, HTML, 여러 줄 문단 같은 모르는 구문을 만나면 원고의 줄 번호와 함께 멈춥니다(설계 8.2절). 낱말과 따옴표는 바꾸지 않고 HTML의 꼴만 바꿉니다(3.2절의 조판 원칙 1).
- **조판 지시서 `manuscript/imposition.json`.** 원고를 건드리지 않고 도판을 붙일 자리를 적습니다. 붙일 자리는 블록의 첫 글(`paragraph_starts_with`, 또는 8.2절의 예와 같은 `fence_starts_with`)로 찾고, 원고에서 정확히 하나여야 합니다. 원고가 바뀌어 찾지 못하거나 둘 이상이면, 또는 모르는 열쇠가 있으면 빌드가 멈춥니다. 도판 5-1은 5장의 마지막 문단 뒤에 붙고, 이 단위에서는 `place_order.goethe`의 lifecycle 절 원문(18–32행)만 싣습니다. 절의 범위는 검사기의 파서가 읽은 절 머리의 줄에서 얻습니다. 줄 번호는 CSS가 그려 도판의 `textContent`는 원문 그대로입니다.
- **빌드.** `press/build.py`가 `site/ch05.html`을 찍고 `static/book.css`를 `site/static/`에 복사합니다. 면주(책 이름 · 장 제목 / 차례 · 판)와, 장 끝에 원고와 도판의 진술 파일의 해시를 적은 판 줄을 둡니다. 빌드 시각은 찍지 않습니다.
- **양식 `static/book.css`.** 판면과 면주입니다. 값은 0단계 견본의 것이고, 소유자가 2026-11-25에 정한 활자와 맞춤(산문은 왼쪽 맞춤 + `keep-all`, 진술은 Goethe Mono)을 따릅니다. 판면 34em, 왼쪽 여백 4em, 방주 15em의 단 구성과 720px, 1000px의 갈림, 640px 미만의 17px/1.7, 괘선 표, 도판의 위아래 괘선을 둡니다. 바깥 출처의 글꼴은 부르지 않습니다. 본문은 본명조를 싣기 전까지 기기의 명조로 찍힙니다.
- **시험.** `press/test_press.py`에 `MarkdownTest`(5장의 범위와 블록, 낱말을 바꾸지 않음, 모르는 구문 26가지가 그 줄에서 멈춤)와 `ChapterTest`(커밋된 `site/ch05.html`과 같음, 두 번 찍어 같은 바이트, 태그의 짝, 면주, 원고의 문단이 모두 지면에 있음, 도판의 자리와 원문, 붙일 자리가 정확히 하나여야 함, 모르는 열쇠, 같은 출처의 요청만)를 더했습니다.
- **잰 것.** `docs/measurements/2026-11-26-stage3-press.md`. 깨끗한 체크아웃(`git archive`)에서 산출물을 지우고 3.9와 3.14로 찍어 `--check`가 0이고 저장소의 `site/`와 바이트까지 같은 것, 390·1024·1440px에서 가로 스크롤과 바깥 요청이 없는 것을 적었습니다.

### C-07: 환불(RefundOrder)의 진술 (PR #73)

goethe-lang의 C-07(환불의 진술)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `refund_order.goethe`가 들어갔습니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(12개에서 13개)과 해시가 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 예시 묶음의 해시만 바뀌었습니다. 시연의 출력은 그대로입니다.

### PG-05 (PG-05b): 표 조판과 인쇄 상태: 도판 5-1 을 상태별 표와 교정지로 찍음 (PR #75)

설계 문서 10절 3단계(조판기와 5장 한 장)의 둘째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-05를 연 것"). 3단계의 완료 판정 조건 2(스크립트를 끈 브라우저에서 12행이 상태별 표로 보이고, 교정지의 `textContent`가 `demo_output.txt:6-40`과 같다)를 닫습니다. 살아 있는 도판(PG-05c)과 본명조의 자체 호스팅(PG-05d)은 하지 않았습니다. 검사기와 원고는 고치지 않았습니다.

- **조판기 `press/typeset.py`.** 검사기의 파서가 읽은 진술(`goethe.load()`)과 check의 구조화된 결과에서 도판의 HTML 조각을 짓습니다(설계 3.3절, 3.4절). 빌드와, 살아 있는 도판을 맡을 워커가 같이 쓰도록 표준 라이브러리만 쓰고 파일을 읽지 않습니다. 검사기에서는 시나리오의 글(`fmt_trace`)만 빌려 씁니다.
  - lifecycle 표: `in` 칸을 묶음 머리(`<tbody>` + `<th scope="rowgroup">`)로 올리고, 원문에서 `in`이 바뀌는 자리마다 묶음을 나눌 뿐 행을 다시 정렬하지 않습니다. `#`은 왼쪽 여백에 내어 걸고, `on`과 `emits`는 쉼표 뒤에서 줄을 바꾸며 쉼표는 남깁니다. 네 칸짜리 행(`ignored`, `impossible since …`, `handled by …`)은 when~emits를 합친 한 칸에 끝말을 적습니다. 열 폭은 센 글자 수로 px를 고정합니다(`table-layout: fixed`).
  - 행 아래의 결과: 진단의 `location`이 가리키는 행 바로 아래에 라벨 낱말과 검사기의 문장을 판면 폭으로 펴고, 탐색의 문제에는 시나리오를 붙입니다. 빈칸(`empty-cell`)은 그 상태 묶음 끝의 점선 빈 행이고, 행이 하나도 없는 상태의 빈칸들은 표 끝의 그 상태 묶음 하나에 모입니다. 라벨은 교정지의 그 줄로 잇습니다. 줄은 진단의 차례대로, 검사기가 찍는 꼴과 글자까지 맞춰 찾으므로 같은 문장의 진단이 둘이어도 제 줄로 잇습니다.
  - 표에는 `lang="en"`을, 행 아래의 검사기 문장에는 `lang="ko"`를 줍니다(설계 3.8절). 캡션은 절의 머리줄의 낱말 그대로입니다.
  - 판정 줄("결과: 통과 · 오류 0 · 충돌 0")과 "이 도판 밖"(도판이 보이지 않는 절에 걸린 결과의 절 이름과 문장 번호). 개수와 절 이름은 교정지의 첫 그 줄로 잇습니다.
  - 교정지: 검사기의 출력을 줄마다 블록으로 싸서 `pre-wrap`으로 접고, 이어진 줄은 그 줄의 글이 시작하는 칸(라벨 낱말이나 `⇒` 뒤)으로 내어씁니다. `textContent`는 출력과 같습니다. 꾸밈은 줄 머리의 라벨 낱말(`오류`, `충돌`, `발견`, `약화`, `미달`)에 별색을 주는 것뿐입니다. 견줄 글(인쇄 상태)을 주면 줄 단위로 견줘 달라진 줄에 먹색 세로줄을 긋습니다. 인쇄 상태에는 견줄 글이 없습니다.
- **빌드.** `press/build.py`가 도판의 진술을 작업실과 같은 격리 실행 층(`press/runner.py`)으로 check하고, 같은 파일을 별도 프로세스의 CLI로도 돌려 교정지의 글이 글자까지 같은지 봅니다. 해석되지 않는 진술(종료 2, 3)이면 멈춥니다. 조판기가 찍은 표의 HTML에서 행마다 번호, 묶음 머리, 칸을 차례대로 읽어 원문의 칸과 낱말까지 같은지 보고, 다르거나 행이 빠졌으면 멈춥니다(설계 3.2절 조판 원칙 1). 3단계의 조판기는 lifecycle 절만 조판합니다. 도판은 조판된 표, 원문 보기, 판정 줄, 이 도판 밖, 교정지의 차례이고(3.1절), 원문 보기는 스크립트 없이 열리는 `<details>`입니다. 그 절에 주석이 있으면 조판 머리에 "주석 n줄은 원문 보기에 있습니다"를 조판자 주로 적습니다.
- **양식 `static/book.css`.** 조판된 표, 묶음 머리, 점선 빈 행, 행 아래의 결과, 원문 보기, 판정 줄, 이 도판 밖, 교정지의 양식을 더했습니다. 별색은 검사기가 고치라고 한 곳의 라벨에만 쓰고, 통과와 참고는 먹입니다.
- **시험.** `press/test_press.py`에 `TypesetTest`(묶음과 행의 차례, 쉼표 뒤 줄바꿈, 네 칸짜리 행, 읽히는 진술 모두에서 원문과 같은 낱말, 칸 폭, 행 아래의 결과와 제 줄로 가는 고리, 11행을 지운 진술의 점선 빈 행과 판정 줄과 이 도판 밖, 행 없는 상태의 묶음, 표의 언어와 캡션, 교정지의 글과 별색과 내어쓰기와 줄 대조, 조판기가 파일을 읽지 않음)와 `PlateTest`(커밋된 `site/ch05.html`의 교정지가 `demo_output.txt:6-40`, 12행이 상태 넷의 묶음, 찍힌 칸이 원문의 칸, 스크립트 없음, 도판의 차례, 낱말이나 열의 차례가 바뀌거나 행이 빠지거나 check가 읽지 못하거나 CLI와 다르면 빌드가 멈춤, 주석의 조판자 주)를 더했습니다. PG-05a의 도판 시험은 원문 보기를 읽도록 고쳤습니다.
- **잰 것.** `docs/measurements/2026-11-26-stage3-typeset.md`. 스크립트를 끈 헤드리스 Chromium에서 390·1024·1440px로 열어 12행이 상태 넷으로 묶여 보이고 교정지의 `textContent`가 `demo_output.txt:6-40`과 같은 것, 쪽의 가로 스크롤과 바깥 요청이 없는 것, 깨끗한 체크아웃에서 3.9와 3.14의 `--check`가 0인 것을 적었습니다.

### C-07: 환불(RefundOrder)의 구현과 결함 구현 둘 (PR #76)

`goethe-lang/prototype/`에 환불의 구현 셋이 더해져 `site/`를 다시 찍었다(`site/engine/examples.json`, `manifest.json`, `lab/expected.json`). 손으로 고친 파일은 없다.

### C-07 도서 대출 진술: 도서 대출(LendBook)의 진술을 unapproved로 씀 (PR #74)

goethe-lang의 C-07(도서 대출의 진술)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `lend_book.goethe`가 들어갔습니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(13개에서 14개)과 해시가 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 예시 묶음의 해시만 바뀌었습니다. 시연(`demo_output.txt`)의 출력은 그대로입니다.

### C-07: 도서 대출(LendBook)의 구현과 결함 구현 셋 (PR #77)

`goethe-lang/prototype/`에 도서 대출의 구현 넷이 더해져 `site/`를 다시 찍었다(`site/engine/examples.json`, `manifest.json`, `lab/expected.json`). 손으로 고친 파일은 없다.

### PG-05 (PG-05c): 살아 있는 도판: 도판 5-1 의 11행과 7행을 지워 보고 워커가 다시 짓는 교정 (PR #79)

설계 문서 10절 3단계(조판기와 5장 한 장)의 셋째 단위입니다(`goethe-lang/docs/work/claude-code.md`의 "PG-05를 연 것"). 3단계의 완료 판정 조건 3(11행을 지우면 교정지가 `demo_output.txt:47-81`이고 데워진 뒤 1초 안, 점선 빈 행이 빈칸의 자리), 4(390·1024·1440px에서 자리를 누른 뒤 스크롤 없이 달라진 판정), 5(받는 중의 "고치기 전의 결과" 띠, 막힌 엔진에서 삭제선을 되돌림), 7(selftest가 5장의 도판과 견본을 포함해 통과)과 조건 6의 앞부분(첫 그리기가 Pyodide 요청보다 먼저)을 닫습니다. 본명조의 자체 호스팅(PG-05d)은 하지 않았습니다. 검사기, 원고, 조판기(`press/typeset.py`), 조판 지시서는 고치지 않았습니다.

- **자리 적용 `press/slots.py`.** 행 지우기 자리를 원문에 적용하는 코드가 여기 한 곳에 있고, 빌드와 책의 워커가 같은 파일을 씁니다(설계 3.5절). 자리의 정의(파일, 행 번호, 줄, 그 줄의 원문)는 빌드가 검사기의 파서가 읽은 행에서 짓고, 이 파일은 적힌 줄이 적힌 글과 글자까지 같을 때만 그 줄을 뺍니다. 원문을 읽는 규칙은 없습니다. `plate_job`은 자리를 적용한 원문으로 작업 하나를 열어 check를 돌리고, 같은 폴더에서 파서로 읽은 진술로 조판기를 불러 도판의 살아 있는 부분(표, 판정 줄, 이 도판 밖, 교정지. 교정지는 인쇄 상태와 견줘 달라진 줄에 표시)을 짓습니다.
- **채점기의 골격 `press/grade.py`.** 설계 6.3절의 조건 언어(`all`/`any`/`not`, `run`의 `eq`·`ne`·`in`·`gte`·`lte`·`some`·`none`·`count`, `source`, `quiz`)를 평가합니다. 길이 닿지 않는 값과 조건의 꼴이 틀린 경우를 정해 두었습니다. 3단계에서는 살아 있는 도판의 견본마다의 기대(종료 코드, 빈칸의 진단)를 빌드와 워커가 같은 조건으로 평가합니다. 힌트와 연습의 증명은 5단계입니다.
- **워커가 press 모듈을 싣는 길.** 빌드가 `press/`의 `runner.py`, `slots.py`, `typeset.py`, `grade.py`를 `site/engine/press/<모듈>.py.txt`로 싣고 `manifest.json`의 `press`에 해시와 함께 적습니다. 살아 있는 도판의 정의(진술과 함께 읽는 파일, 자리, 인쇄 상태의 교정지 글)는 `site/engine/plates.json`입니다. `static/worker.js`는 `init`에서 `pressFiles`를 받으면 해시를 확인해 `/engine`에 쓰고, 새 요청 `plate`를 `slots.plate_request`에 넘깁니다. 작업실은 그대로 돕니다(`pressFiles`를 주지 않음).
- **빌드의 확인.** 워커가 쓰는 함수로 자리 없이 다시 지은 도판이 쪽에 찍힌 인쇄 상태와 바이트까지 같지 않으면 멈춥니다(인쇄와 교정이 한 코드에서 나옴. 설계 4절). 견본 넷(자리 없음, 11행, 7행, 둘 다)마다 채점기의 조건이 참이어야 하고, 11행을 지운 교정지는 `place_order_missing_row.goethe`를 별도 프로세스의 CLI로 돌린 출력과 같아야 합니다. 견본의 교정지 글과 도판의 HTML은 `site/engine/selftest.json`의 `plates`에 실립니다. 도판에는 `data-plate`와 `data-slots`(지울 수 있는 행)만 달고, 장의 쪽에 `static/book.js`를 싣습니다.
- **`static/book.js`.** 행 번호에 지우기 단추(점선 밑줄, 누르는 범위 24px 이상)와 방주의 안내("▸ 7행과 11행의 번호를 눌러 그 행을 지워 볼 수 있습니다.")를 붙입니다. 모두 스크립트가 붙이므로 스크립트가 꺼진 화면에는 죽은 단추가 없습니다. 누르면 즉시 삭제선을 긋고 워커에 `{plate, slots}`를 보내며, 결과를 해석하지 않고 워커가 지은 조각을 갈아 끼운 뒤 지운 행을 인쇄 상태의 행으로 삭제선과 함께 제자리에 다시 놓습니다. 도판의 네 상태(인쇄, 받는 중, 검사 중, 교정)를 설계 3.6절대로 그립니다: 받는 중과 검사 중에는 교정지에 `aria-busy`와 "아래는 고치기 전의 결과입니다" 띠, 방주에 "조판기를 받는 중입니다 (약 6MB, 처음 한 번)"이나 "아직 탐색하고 있습니다"와 3초 뒤 [그만두기]. 받지 못하거나 그만두면 자리를 모두 되돌린 뒤 "이 기기에서는 예제를 고쳐 볼 수 없습니다. 인쇄된 결과는 정확합니다"를 띄우고 그 쪽의 자리를 닫습니다. 표를 갈아 끼워도 키보드로 누른 자리 단추의 초점은 새 표의 같은 단추로 옮겨 갑니다. 자리를 모두 되살리면 워커에 묻지 않고 인쇄 상태로 돌아갑니다. 독자가 고친 뒤에는 판정 줄이 도판 안에서 화면 아래에 붙고, 교정지에 [달라진 줄만 | 전문] 전환이 생깁니다(전문은 DOM에 그대로).
- **엔진.** 쪽마다 모듈 워커 하나입니다. 첫 살아 있는 도판이 화면에 들어오고 쪽의 첫 그리기가 끝난 뒤에 받기 시작하고, 640px 미만·터치 기기·데이터 절약 설정에서는 처음 누를 때 받습니다. 받기 전의 `sessionStorage` 표시가 남아 있으면(탭이 죽어 다시 열림) 저절로 받지 않습니다. 받는 동안 90초, 작업은 탭이 보이는 시간으로 30초에 끊고 워커를 다시 만듭니다. 도판마다 가장 최근 작업 하나만 남깁니다.
- **양식 `static/book.css`.** 살아 있는 도판의 절(단추, 삭제선, 방주 단의 안내와 알림, 띠, 붙는 판정 줄, 전환)을 더했습니다. 별색은 쓰지 않습니다.
- **자체 검사.** `static/selftest.js`가 5장을 iframe으로 열어 견본 넷을 워커 경로로 다시 돌려 교정지 글, 도판의 HTML 조각 넷, 지운 행, 채점을 빌드의 것과 견주고, 받는 중의 띠, 11행을 지운 교정과 점선 빈 행의 자리, 7행과 11행을 쪽의 길로 지운 삭제선 친 행과 빈 행의 자리, 키보드 초점, 되살린 인쇄 상태, 막힌 엔진의 되돌림(시험 인자 `?block=1`), 첫 그리기와 엔진의 차례, 데워진 뒤의 시간(측정)을 봅니다. `tools/selftest_browser.py`는 5장을 세 폭으로 열어 11행을 누른 뒤 판정 줄이 스크롤 없이 보이는지와, 맨 위 쪽의 첫 그리기가 엔진을 받기 시작한 때보다 먼저인지를 봅니다.
- **시험.** `press/test_press.py`에 `GradeTest`, `SlotsTest`(자리의 줄이 파서의 행, 11행을 지운 원문이 `place_order_missing_row.goethe`, 바뀐 원문과 틀린 자리를 거절, 자리 없이 다시 지은 도판이 인쇄 상태, 11행을 지운 교정지가 `demo_output.txt:47-81`이고 점선 빈 행이 Cancelled 묶음, press 모듈이 파일을 열지 않음), `LivePlateTest`(도판의 자리 표지, 워커가 싣는 모듈의 사본, `plates.json`, 네이티브에서 증명한 견본, 자리나 증명이 틀리면 빌드가 멈춤, `book.js`가 결과의 필드를 읽지 않음)를 더했습니다. PG-05a와 PG-05b의 쪽 시험 둘은 `book.js`의 `<script>` 한 줄을 받아들이도록 고쳤습니다(쪽에 단추와 이벤트 속성이 없는 것은 그대로 봅니다).
- **잰 것.** `docs/measurements/2026-11-26-stage3-live-plate.md`. 헤드리스 Chromium 158과 Pyodide 314.0.8에서 견본 넷의 교정지와 도판의 HTML이 네이티브와 바이트까지 같은 것, 데워진 뒤 11행을 지우는 데 130ms(워커 120ms), 세 폭의 판정 줄, 받는 중의 띠와 막힌 엔진, 첫 그리기(56ms)가 엔진을 받기 시작한 때(89ms)보다 먼저인 것을 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.13 (2026-11-26)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-05: 설계에 있는 구문(whenever, exactly when, between … inclusive)의 구현 (PR #67)

goethe-lang의 C-05(세 구문과 그 변이 연산자)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `expr.py`, `ir.py`, `lint.py`, `model.py`, `questions.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 5절(문법과 세 구문의 표), 8절(새 행 `construct-place`), 10절("문장을 바꾼 변이")이 바뀌었습니다.
- 틀의 견본과 자체 검사가 견주는 데모의 출력은 바뀌지 않았습니다. 견본에 세 구문이 없어 변이의 수(`mutants()`)도 그대로입니다.

### P-06: 환불과 도서 대출의 요청문, 어휘, 범위의 확정본을 예시 자리에 넣음 (PR #70)

goethe-lang의 P-06(환불과 도서 대출의 확정본을 예시 자리에 넣음)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `library.goethe`, `library.world`, `refund.world`가 들어갔고, `commerce.goethe`의 글이 끝에 환불의 줄을 더한 것으로 바뀌었습니다. 요청문(`*.request.md`)은 예시 파일로 싣지 않습니다.
- **틀의 견본과 자체 검사**(`site/engine/frames.json`, `site/engine/selftest.json`): 견본과 사례가 싣는 `commerce.goethe`의 글만 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 9번 `audit`의 해시 두 줄과 예시 묶음의 해시가 바뀌었습니다. 시연(`demo_output.txt`)과 같은 변화입니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(9개에서 12개)과 해시가 바뀌었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.12 (2026-11-25)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(소유자가 정한 위임의 기록): 병합 승인과 권장안이 있는 결정을 프로젝트 세션에 위임함 (결정 47) (PR #57)

`README.md`의 "다음 단계"에서 PG-11과 PG-12를 앞으로의 일처럼 적은 문장을 병합된 사실에 맞췄습니다. PR #56이 넘긴 것입니다.

- 머리 문장: PG-11과 PG-12가 병합되었고 남은 작업이 PG-05~PG-10이라고 적었습니다.
- 2의 차례: PG-11과 PG-12는 끝났고 차례는 PG-05, PG-08, PG-06, PG-07, PG-09라고 적었습니다.
- 3: PG-11이 PR #51로 병합되어 0.1.10에 들었고 완료 조건 8이 남았다고 적었습니다.
- 4: PG-12가 PR #53으로 병합되어 0.1.11에 들었고, 설계 문서 8.1절 폴더 트리의 "CI 의 selftest 구동기"가 범위 밖이어서 남았다고 적었습니다.

### P-06: 예시 어휘 commerce.goethe 를 장바구니, 주문서, 주문까지 넓힘(P-06의 첫 부분) (PR #59)

goethe-lang의 예시 어휘를 넓힌 것(P-06)에 맞춰 playground의 글을 맞추고 `site/`를 다시 찍었습니다. 프로젝트 세션이 고칠 곳을 정했습니다.

- **카드** `frames/order/card.json`: "쓸 수 없는 것"의 고침 세 곳(`order-total`, `five-orders`, `plenty-stock`)의 찾을 글과 새 글을 새 어휘와 범위에 맞췄고, `can` 문장의 예시 줄에 `checkout k1`을 넣었습니다. 문장의 뜻은 그대로입니다.
- **질문 뽑기의 감시** `press/build.py`의 `QUESTION_WATCH`: 주문을 하나 더하는 고침의 글을 새 범위에 맞췄고, `idlePerCheck`를 4에서 10으로 올렸습니다. 기능이 쓰지 않는 정의의 변이가 상태 공간을 끝까지 탐색해, 진행 알림 사이의 가장 긴 간격이 커졌기 때문입니다.
- **자체 검사와 시험의 글**: `static/selftest.js`의 세 곳, `press/test_press.py`의 범위 오류 시험(찾을 글과 줄 번호 5에서 10), `research/bad-inputs-97/robust.py`의 여섯 사례(V05, V06, O06, O07, O08, O09)를 새 어휘와 범위에 맞췄습니다. 사례마다 예전과 같은 오류와 종료 코드가 나는 것을 확인했습니다.
- **다시 찍은 `site/`**: 견본의 어휘와 범위(`engine/examples.json`, `engine/frames.json`, `engine/selftest.json`), 카드 결과의 글, `lab/expected.json`(`questions`의 출력과 `audit`의 해시), `static/selftest.js`의 사본, `manifest.json`의 해시입니다.

### 없음(press 시간 시험 수리): 질문 뽑기 감시의 시간 시험이 check 를 다섯 번 재고, 배수를 잰 비에 맞춰 8.75 로 내림 (PR #61)

`press/test_press.py`의 `QuestionWatchTest.test_idle_limit_leaves_room_on_both_sides`가 `main`(P-06 뒤)에서 때때로 실패해 `scripts/check.sh --full`이 통과하지 못했습니다. 실패한 것은 위쪽 조건(정한 시간 × 1.5 ≤ 질문 뽑기 전체)입니다. 프로젝트 세션이 분배한 평가 주기 밖의 수리입니다. 시험이 지키는 것(정한 시간의 양쪽에 1.5배의 여유)과 `FLOOR`는 그대로입니다.

- **원인 둘(2026-11-25에 사본에서 잼).** 시험이 재는 방식으로 check(C), 진행 알림 사이의 가장 긴 간격(G), 질문 뽑기 전체(T)를 쟀습니다. 네이티브는 Python 3.9·3.13·3.14에서 판마다 20번(혼자 6번, `--full`처럼 넷을 함께 4코어에서 8번, `ci.yml`의 러너처럼 둘을 함께 2코어에서 6번)이고, 브라우저(Pyodide 314.0.8)에서 8번입니다.
  - 한 번만 잰 C가 흔들립니다. 같은 작업 폴더에서 다섯 번 잰 check 가운데 가장 긴 것이 가장 짧은 것의 1.32배(혼자)에서 1.59배(넷을 함께)까지 났고, 부풀린 C 하나가 T/C를 11.4까지 끌어내렸습니다.
  - 배수 10 자체가 맞지 않습니다. 배수를 정할 때 쓴 "질문 뽑기 전체는 check의 19~20배"는 3.13의 비(16~19배)에 가깝고, 3.9에서는 14~17배여서 문턱(15배) 언저리였습니다. 브라우저에서는 12~15배여서 위쪽 여유가 1.21~1.53배였습니다.
- **시험.** C를 질문 뽑기 앞에서 셋, 뒤에서 둘 재어 그 중앙값을 씁니다. G와 T는 예전처럼 한 번의 질문 뽑기에서 잰 그대로입니다. 실패 글에 잰 check 다섯 개를 함께 적습니다.
- **배수** `press/build.py`의 `QUESTION_WATCH`: `idlePerCheck`를 10에서 8.75로 내렸습니다. 이 시험은 `--full`의 판 행렬(3.9·3.14)에서도, `ci.yml`과 `bundle.yml`이 판마다 `--python`으로 돌리는 3.9·3.13·3.14에서도 돕니다. 세 판 모두에 양쪽 1.5배가 남는 배수는 8.38~9.36이고, 8.75는 그 기하 가운데(약 8.86) 가까이입니다. 잰 값에서의 여유는 아래쪽이 3.13에서 1.56배, 3.9·3.14에서 1.81배 이상이고, 위쪽이 3.9에서 1.60배, 3.13·3.14에서 1.74배 이상입니다. 브라우저에서는 아래쪽 2.16배 이상, 위쪽 1.38배 이상입니다. 브라우저와 세 네이티브 판 모두에 1.5배를 남기는 배수는 없습니다(브라우저의 범위는 6.06~8.05). 주석을 잰 값에 맞춰 고쳤습니다.
- **다시 찍은 `site/`**: `engine/selftest.json`의 `questionWatch.idlePerCheck`만 바뀌었습니다. `static/selftest.js`는 그 값을 읽으므로 고치지 않았습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- 없음(소유자가 정한 위임의 기록): 세 조건을 채운 PR은 소유자의 승인 없이 프로젝트 세션의 승인으로 병합되고, 작업 문서에 권장안이 적힌 소유자 결정은 프로젝트 세션이 정한다(결정 47)

## 0.1.11 (2026-11-25)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-12: 작업실 0의 낡은 글과 diff의 틀린 자리 (PR #53)

PR #44가 넘긴 작업실의 셋 가운데 작업실 본판(PG-08)과 겹치지 않는 부분입니다(`goethe-lang/docs/work/claude-code.md`의 PG-12). 검사기는 고치지 않았습니다.

- **작업실의 글**(`static/workshop.js`): [직전 판과 견주기]가 꺼질 때의 까닭과 diff의 조판자 주가 PR #36 전의 goethe-lang `diff`(새 진술의 어휘와 범위를 버리고 옛것으로 양쪽을 돌림)를 설명하고 있었습니다. 지금의 까닭으로 고쳤습니다. 작업실이 직전 판의 기능 파일만 지금의 어휘와 범위 옆에 놓고 돌리기 때문입니다. PG-11이 "새 어휘" 틀의 꺼진 단추에 적은 까닭("의미 diff 는 어휘와 범위의 차이를 보지 않습니다")도 같은 갈래의 낡은 말이어서 함께 고쳤습니다. `README.md`의 "아직 되지 않는 것"이 인용한 글도 맞췄습니다.
- **diff의 틀린 자리**: [직전 판과 견주기]가 읽지 못한 판(종료 코드 2)에서만 틀린 자리를 고르던 것을, 자체 검사가 실패한 판(종료 코드 1이고 자리가 있는 오류)에서도 고르게 했습니다. 고르는 차례는 [찍기]와 같습니다. 지금 원고의 세 칸에 놓인, 심각도가 오류인 첫 진단입니다. 보증만 약해진 판처럼 고를 오류가 없거나 오류가 칸에 없는 직전 판에만 놓였으면 앞서 적은 자리를 그대로 둡니다.
- **"CI" 문장**: `tools/README.md`, `tools/selftest_browser.py`의 머리말, `static/selftest.html`의 주석, 설계 문서 8.4절과 9절에서 PR마다 CI가 돈다고 적은 문장을 지금의 검사(최상위 `CONVENTIONS.md`의 "검사")에 맞췄습니다. 설계 문서 8.4절에는 계획이 세워진 뒤 검사의 자리가 바뀌었다는 덧붙임을 두었습니다. 계획과 측정의 기록(설계 문서의 단계별 계획, `docs/measurements/`, `CHANGELOG.md`)과 코드 주석의 지난 측정("CI 의 브라우저에서 … 끊겼다")은 그때의 사실이어서 고치지 않았습니다.
- **설계 문서 7.3절과 7.4절의 낡은 사실**: 7.4절의 "diff가 못 잡는 둘(`resting` 확대, 예시의 삭제와 변경)"과 "diff는 새 진술의 어휘와 범위를 버리고 옛것으로 양쪽을 돌린다"는 PR #36과 PR #50 뒤로 맞지 않습니다. 사본에서 다시 돌려 확인한 지금의 사실을 덧붙임으로 적었습니다(`resting` 확대는 "변경", 예시 삭제는 "약화", 예시의 `expect` 변경은 "변경"). 7.3절의 조판자 주 목록에 있던 "어휘와 범위의 차이는 의미 diff가 보지 못한다"도 작업실이 지금 적는 글로 고쳤습니다. 소유자가 2026-11-25에 넣기로 정한 할 일 4입니다. 조판자 주를 무엇으로 둘지, 어휘나 범위가 바뀐 쇄 사이에서 무엇을 낼지라는 판단은 고치지 않고 작업실 본판(PG-08)에 남겼습니다.
- **자체 검사**(`static/selftest.js`): 항목 셋을 더했습니다. diff의 자체 검사가 실패한 판에서 틀린 자리가 원문 칸에서 선택됨, 보증만 약해진 diff에서는 고르지 않음, 꺼진 까닭과 조판자 주가 지금의 diff를 말함입니다.
- `site/`를 다시 찍었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.10 (2026-11-25)

변경 조각 7개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 지시한 playground 문서 작업): playground README를 2단계 뒤의 상태에 맞춤 (PR #44)

`README.md`의 "상태" 줄과 "다음 단계"가 1단계(작업실 0)를 마친 때의 글 그대로여서, PG-03과 PG-04가 병합되어 2단계의 작업이 끝난 지금의 상태에 맞췄습니다. 내용은 이 모듈의 `CHANGELOG.md`(0.1.8, 0.1.9), 코드(`static/workshop.js`, `press/build.py`, `goethe-lang/prototype/goethe_lang/`의 `diff.py`와 `result.py`), 두 작업 문서(`claude-code.md` §5.2와 PG 절, `project-session.md`의 P-19·P-20), `CONVENTIONS.md`의 "검사", PR #36의 본문에서 확인한 것만 적었습니다. `static/`, `frames/`, `press/`는 고치지 않았고, 빌드는 `README.md`를 읽지 않으므로 `site/`도 그대로입니다.

- **상태**: "검사기 `goethe.py`는 고치지 않았습니다"를 지우고, 2단계의 작업이 모두 병합되었다는 것(작업실이 `goethe.run`과 `goethe.render`로 돎, 틀 넷의 견본이 제 엔티티 이름으로 씀, 검사기 쪽은 goethe-lang의 C-03·C-06·C-21)과, 0·1단계의 사람 몫 조건과 2단계 동작 변경의 결정이 남아 3단계부터 그 판단을 기다린다는 것을 적었습니다.
- **무엇을 만드나요**: 브라우저에서 도는 검사기를 `goethe.py`와 패키지 `goethe_lang/`의 원본으로 고쳐 적었습니다.
- **작업실 0에서 할 수 있는 것**: PG-03이 더한 틀린 자리의 선택과 [그 줄로](찍은 판에서), 질문 뽑기의 "변이 n / N" 진행, `오류:` 줄의 자리 머리(C-20 발견 13), 메시지 없는 예외의 종료 코드 3과 조판자 주를 더했습니다. 시간을 탭이 보이는 동안만 센다는 것, 질문 뽑기가 30초 상한이 아니라 진전 없는 30초에 끊긴다는 것, 엔진을 받는 동안의 90초를 적었습니다.
- **아직 되지 않는 것**(새 절): 책, 작업실 본판(조판된 진술, 질문에 답해 예시로 남기기, 쇄 사이의 약화), check·questions·diff 밖의 명령, 어휘나 범위를 바꾼 원고의 diff(작업실은 두 판을 지금의 어휘와 범위로 돌리고 어휘나 범위가 바뀌면 단추를 끔. 꺼진 단추의 까닭 글은 PR #36 전의 diff를 설명함), 정한 활자, 공개입니다.
- **다음 단계**: "2단계는 C-03·C-06·C-21 뒤에 열립니다"를 지우고, 3단계부터의 PG-05~PG-09가 소유자의 P-19(할 일 넷)와 단계마다의 P-20을, 공개 준비 PG-10이 P-04·P-13·P-20을 기다린다고 적었습니다.
- **문서 표, 로컬 명령, 배포**: `docs/measurements/`에 2단계의 두 기록을 더했습니다. `tools/`의 selftest가 Actions의 주 1회 예약과 손으로 시작할 때, 로컬에서는 Playwright가 있을 때 `scripts/check.sh --full`에서 돈다고 적었습니다. `site/lab/expected.json`은 빌드가 찍는다고 적었습니다. `site/`를 다시 찍는 때에 패키지, `guide-ai.md`, `goethe-lang/tests/fixtures/`의 견본을 더했습니다. `build.py --check`의 주석을 "CI 가 돌리는 것"에서 "scripts/check.sh 가 돌리는 것"으로 고쳤고, 배포 절에 그 검사가 PR과 `main` 푸시에서 저절로 돌지 않는다는 것을 적었습니다(0.1.8의 "CI 축소"가 미룬 문장 가운데 이 파일의 것).

### C-22: 안내서를 0.2.0의 검사기에 맞춤(의미 diff의 "동치", 기능 사이의 참조, 출력 예) (PR #45)

goethe-lang의 C-22(안내서 갱신)에 맞춰 `site/`를 다시 찍었습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 2절(승인 기록, 증거 장부, 운영 로그의 행), 6절(기능의 경계), 9절(보고 양식의 포화와 비활성 줄)이 바뀌었고, `manifest.json`의 해시가 따라 바뀌었습니다.
- 엔진, 틀 견본과 실험 페이지의 기대 출력(`frames.json`, `lab/expected.json`)은 그대로입니다.

### 없음(프로젝트 세션이 분배한 검사기 수리): 어휘의 숨은 기본값과 읽히지 않던 글의 수리(P-06 전, 문법 동결 안의 버그 수정) (PR #46)

goethe-lang의 이 수리(어휘의 숨은 기본값과 읽히지 않던 글)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `expr.py`, `impl.py`, `ir.py`, `model.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 5절(선언한 것만 있음, 사건마다 효과 하나, 결과 타입, `owner`)과 8절(어휘 파일 행의 새 코드 셋)이 바뀌었습니다.
- `research/`의 좌석 어휘 셋(`research/frames/h4-seats/seats.goethe`, `research/roundtrip/quota-1/seats.goethe`, `quota-2/seats.goethe`)은 `entity Order`만 선언하고 없앤 `Stock`, `OrderLine`, `lines`에 기대므로, 이제 `check`가 종료 코드 2로 멈춥니다. `research/frames/run_frames.py`의 h4-seats 결과와 `research/README.md`의 "통과" 기록은 예전 검사기의 것입니다. 연구 기록이고 `scripts/check.sh`의 검사가 아니어서, C 작업의 몫(§5.3)대로 고치지 않았습니다.
- 틀의 견본(`frames.json`)과 실험 페이지의 기대 출력(`lab/expected.json`)은 그대로입니다. 할 일 틀의 어휘는 목록 필드가 없지만 끼어든 `lines`를 쓰지 않았고, 좌석 틀의 어휘는 목록 필드를 스스로 선언합니다.

### P-19: P-19의 소유자 결정과 2026-11-25의 그 밖의 소유자 결정, 새 작업 PG-11·PG-12·C-25~C-27 (PR #48)

P-19의 소유자 결정(2026-11-25)을 설계 문서와 README에 넣고, 새 작업 PG-11(새 어휘 틀)의 권고를 설계 문서 10절에 적었습니다. 코드, 틀, `static/`은 바꾸지 않았습니다. 빌드가 싣는 `goethe-lang/docs/guide-ai.md`가 바뀌어 `site/`를 다시 찍었습니다(`engine/brief.json`, `engine/manifest.json`).

- **13절.** 2번에 대안 나, 3번에 활자와 맞춤, 4번에 단계 A의 동작 변경 수용을 "정한 것"으로 적고, 10번 "빈 도메인에서 시작하는 새 어휘 틀"을 더했습니다.
- **5.1절.** "달라지는 동작"의 예측과 실제의 대조를 덧붙였습니다. `order d1: -`는 오류가 되지 않고 계속 받으며(PR #17), G9 일곱째는 `world-field` 오류가 되었습니다.
- **10절.** 단계 표를 0, 1, 2, 새 어휘 틀, 3, 6, 4, 5, 증보, 공개의 차례로 놓고, 누적 일수를 13절 2번이 대안 나에 적은 수(작업실 본판 45일째, 책 81일째)에 새 어휘 틀의 4일을 더한 수(작업실 본판 49일째, 책과 v1 85일째)로 바꿨습니다. 그 바로 뒤의 유지 작업 PG-12(권고 1일)는 단계가 아니어서 표에 넣지 않았습니다. "다시 판단하는 지점"에 정해진 것을 적고, "6단계 앞"(6단계의 조판 화면이 4단계의 기능 파일 조판에 기대는 문제)과 "어휘 문법 제안의 구문이 채택될 때"를 더했습니다. 6단계에 PR #44가 넘긴 `compare()`의 일을 덧붙였습니다.
- **10절 "새 어휘 틀".** 지금의 검사기와 작업실 0이 어휘만으로 하는 것을 커밋 `3b7cc58`의 검사기 사본에서 재실행해 적었습니다. 여섯 명령 모두 기능 파일에서 시작하고 빈 기능 파일은 첫 줄 오류입니다. 머리줄과 `none`과 대상 없는 `lifecycle` 머리로 된 뼈대를 대면 어휘와 범위의 해석 오류가 파일과 줄로 오지만, 알 수 없는 줄 묶음, 선언되지 않은 타입, 쓰이지 않는 타입, 쓰이지 않는 정의의 없는 필드, 겹친 인스턴스 이름, 빈 범위 파일은 조용히 받아들여집니다. 대상과 `resting:`을 적은 뼈대는 공허하게 통과해 증거를 남깁니다. 그 위에 꼴, 산출물, 완료 조건 여덟, 공수 4일, 선행, 자리를 적었습니다. 꼴(검사기를 고치지 않고 읽기 전용 뼈대와 함께 check를 돌림)과 자리(2단계 뒤, 3단계 앞, P-20을 거치지 않음)는 2026-11-25에 소유자가 권고대로 정했고, 나머지는 권고입니다.
- **그 밖.** 머리말, 3.2절의 맞춤 행, 12절 20번과 양끝맞춤 항목, 0단계의 완료 조건 1, 7.1절의 덧붙임, 14절에 정해진 사실을 적었습니다.
- **README.** 상태 문단, "아직 되지 않는 것"의 정한 활자와 빈 도메인, "다음 단계"를 P-19의 정한 것과 남은 것, PG-11, PG-12에 맞췄습니다.

### C-26: 한 사건을 제약하는 가정과 타이머를 모두 함께 적용(PR #45의 "검사기에서 찾은 것" 4번, 문법 동결 안의 버그 수정) (PR #49)

goethe-lang의 이 수리(한 사건을 제약하는 가정과 타이머를 모두 함께 적용)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았고, 틀의 견본 결과는 그대로입니다.

- **엔진**(`site/engine/goethe_lang/`): `explore.py`, `model.py`, `monitor.py`, `registry.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 4절(한 사건을 여럿이 제약할 때), 7절(함께 깨졌을 때 구현이 돌려줄 것), 8절(`broken-conflict` 행)이 바뀌었습니다.

### C-25: 의미 diff의 "동치"가 보지 못하던 구멍 셋의 수리(문법 동결 안의 버그 수정) (PR #50)

goethe-lang의 이 수리(의미 diff의 구멍 셋)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `diff.py`, `registry.py`, `result.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 8절(약화 행의 금지 목록과 새 코드, 새 행 `unexplored`와 `approval-reset`, 변경 행의 새 코드)과 10절("의미 diff")이 바뀌었습니다.
- 작업실의 [직전 판과 견주기]는 판정 줄을 그대로 싣고 종료 코드가 0이 아니면 붉게 칠하므로, 붉은 "판정: 동치"는 더 나오지 않습니다. 자체 검사(`static/selftest.js`)가 견주는 데모의 `diff` 출력(`place_order.goethe` → `place_order_v2.goethe`)은 바뀌지 않았습니다.

### PG-11: 새 어휘 틀 (견본 없이 어휘와 범위만 쓰는 다섯째 틀) (PR #51)

작업실 0의 틀 고르기에 다섯째 틀 "새 어휘"를 더했습니다(설계 문서 10절 "새 어휘 틀", `goethe-lang/docs/decisions.md`의 결정 41). 이커머스 밖의 새 도메인 어휘를 빈 자리에서 써 보는 얇은 도구입니다. 검사기는 고치지 않았습니다. 검사기는 기능 파일 하나에서 시작해 어휘와 범위를 찾으므로, 작업실이 읽기 전용 뼈대 기능 파일을 대고 그것과 함께 check를 돌립니다. AI의 제안 블록, 어휘의 요약, 이 어휘로 기능을 써 보는 길은 넣지 않았습니다.

- **틀과 뼈대**(`frames/newvocab/`): 카드의 `kind`가 `vocabulary`인 견본 없는 틀입니다. 어휘 칸과 범위 칸은 머리줄 한 줄씩(`vocabulary Sketch  owner: human`, `world small`)에서 시작합니다. 뼈대(`skeleton.goethe`)는 머리줄, 절마다 `none`, 대상도 행도 없는 `lifecycle` 머리 한 줄이고, `uses`에는 어휘 칸 첫 줄의 이름이 들어갑니다. 이름은 검사기가 어휘를 찾는 규칙 하나(첫 줄을 공백에서 나눈 첫 두 낱말이 `vocabulary`와 그 이름)로만 읽습니다. 대상과 `resting:`을 적은 뼈대는 0칸의 표로 공허하게 통과하므로 쓰지 않았습니다.
- **판정 줄**(`static/workshop.js`): 검사기가 결과에 실은 종료 코드, 자리의 `role`, 종류 코드로 넷을 가릅니다.
  - 종료 코드 2는 다른 틀처럼 오류 줄과 "틀린 자리"로 보입니다.
  - 종료 코드 1이고 남은 오류가 모두 뼈대의 것(자리가 기능 파일이고 코드가 `no-exit`나 `timer-exit`)이면 "검사기가 어휘와 범위를 읽었습니다. 기능은 보지 않았습니다"라고 적습니다. 통과라고 하지 않고, 뼈대의 진단을 오류로 세지 않고, 틀린 자리로 고르지 않습니다.
  - 종료 코드 1인데 어휘나 범위에 놓인 오류가 남으면 "결과: 어휘나 범위에 오류가 있습니다 · 오류 N"이라고 적고 그 줄을 고릅니다. 설계 문서의 세 갈래에 없던 경우입니다. 뺄셈이 있는 정의의 `since` 근거는 기능의 문장을 가리켜야 해서 뼈대로는 `sub-no-since`나 `sub-unknown-basis`가 늘 남습니다.
  - 그 밖은 "결과: 뼈대가 예상과 다르게 돌았습니다"와 조판자 주입니다.
- **교정지와 면주**: 교정지는 검사기의 출력 그대로이고, 작업실이 댄 뼈대로 돌린 것이라는 조판자 주와 줄 아래의 주가 붙습니다. 면주는 이 틀에서 `checked up to — (이 틀은 기능을 검사하지 않습니다)`입니다.
- **카드**(`frames/newvocab/card.json`): "검사기가 잡는 것" 여덟(종료 코드 2), "잡지 못하는 것" 여섯(종료 코드 1에 뼈대의 진단만), "알려진 한계" 하나(뺄셈이 있는 정의)입니다. 항목은 원고 칸에 넣을 글만 갖고, 빌드가 뼈대와 함께 실제로 돌려 글과 결과를 채웁니다. [넣어 보기]로 원고 칸에 넣을 수 있습니다.
- **꺼진 것**: 이 틀에서는 [질문 뽑기], [직전 판과 견주기], [청탁서 복사] 둘이 꺼져 있고 까닭이 단추와 그 아래의 글에 적혀 있습니다. [원고 내려받기]는 어휘와 범위 둘만 내고, [파일 들이기]는 기능 파일을 받지 않습니다.
- **빌드**(`press/build.py`): 견본 없는 틀을 읽습니다. 빈 자리의 원고를 CLI와 격리 실행 층으로 돌려 견주고, 읽히는 어휘와 범위에서 뼈대의 진단 둘이 모두, 그리고 그것만 남는지 확인합니다. 카드의 "잡는 것"이 종료 코드 2가 아니거나, "잡지 못하는 것"에 뼈대 밖의 오류가 생기거나, 검사기가 카드가 표시한 줄을 짚지 않으면 멈춥니다. 검사 논리는 두지 않았습니다.
- **시험**: `press/test_press.py`의 `NewVocabularyFrameTest` 아홉 개(대상 없는 `lifecycle` 머리가 첫 `one of` 필드를 대상으로 삼음, 읽힌 원고에서 뼈대의 진단이 `no-exit`와 `timer-exit`뿐임, 카드의 글이 지금 검사기의 출력임, 해석 오류 다섯의 줄, 카드가 틀리면 빌드가 멈춤)와 `FramesTest`의 다섯 틀. 자체 검사(`static/selftest.js`)에 "새 어휘" 항목 열둘을 더했습니다.
- **문서**: `README.md`의 "작업실 0에서 할 수 있는 것"과 그에 맞지 않게 된 문장, `frames/README.md`, 설계 문서 8.1절의 폴더 트리와 10절 "새 어휘 틀"의 "만든 것". `site/`를 다시 찍었습니다.

완료 판정 조건 1~7은 시험과 자체 검사가 봅니다. 조건 8(소유자가 빈 자리에서 이커머스 밖의 어휘 하나를 써 보고 걸린 것을 `docs/measurements/`에 남김)은 남았습니다.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- P-19: Actions의 changes.yml이 러너를 받지 못하는 동안 PR 규칙 검사의 완료 기준을 작업자의 로컬 pr-check 통과와 자기 보고로 대신한다(CONVENTIONS.md의 "검사")

## 0.1.9 (2026-11-24)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-20 발견 4: 감사가 위반을 본 monitor의 로그와 걷지 않은 test를 증거로 치지 않음(발견 4의 열린 두 부분) (PR #34)

goethe-lang의 발견 4 수리(감사가 위반을 본 로그와 걷지 않은 `test`를 증거로 치지 않음)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `evidence.py`, `monitor.py`, `registry.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 3절(감사가 위반을 본 로그를 다시 대조하고 걷지 않은 `test`를 치지 않음)과 8절(새 결과 행 `violated-run`, 금지되는 수리 `edit-log`)이 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 9절의 감사가 `log_late.jsonl`의 위반을 짚고 A1과 L1을 미달로 보이며 종료 코드 1로 끝납니다. 8절까지는 그대로입니다.

### C-20 발견 5: 이 기능 안에서 판정할 수 있는 기능 사이의 참조 셋을 오류로 닫음(발견 5의 남은 부분 가운데 찾는 범위와 무관한 것) (PR #35)

goethe-lang의 C-20 발견 5(이 기능 안에서 판정할 수 있는 기능 사이의 참조 셋을 오류로 닫음)에 맞춰 `site/`를 다시 찍었습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `check.py`, `closure.py`, `registry.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 8절(결과 표의 코드 셋)과 10절(기능 사이의 검사)이 바뀌었습니다.
- 틀 견본과 실험 페이지의 기대 출력(`frames.json`, `lab/expected.json`)은 그대로입니다.

### C-20 발견 13: 오류 줄에 파일과 줄 번호를 붙이고, diff 가 새 쪽의 어휘·범위·resting 을 봄 (0.2.0 전의 수리) (PR #36)

goethe-lang의 이 수리에 맞춰 `site/`를 다시 찍고, 자체 검사 한 항목의 비교를 새 출력에 맞췄습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본 가운데 고친 것은 `static/selftest.js`의 그 항목뿐이고 `press/`, `frames/`, 작업실은 그대로입니다.

- **자체 검사(`static/selftest.js`)의 "직전 판과 견주기".** 소유자가 맥에서 돌린 브라우저 selftest가 이 PR의 머리(`a2f9b6a`)에서 50개 가운데 이 항목 하나로 실패했습니다. 작업실은 바꾼 원고를 칸의 이름(`place_order.goethe`)으로, 직전 판을 `place_order.직전.goethe`로 돌리는데, `diff`의 자체 검사 줄에 `<파일>:<줄>:`이 붙으면서 데모(`place_order_v2.goethe:12:`)와 파일 이름만 달라졌습니다. 예전 비교는 첫 줄("의미 diff: A → B")만 떼고 견주었습니다. 이제 첫 줄과, 줄마다의 자리 머리 `<파일>:<줄>:`에서 파일 이름만 떼고 견줍니다. 줄 번호와 나머지 글자, 종료 코드는 그대로 견주고, 항목 이름도 "데모의 diff 와 같다 (첫 줄과 자리 머리의 파일 이름만 빼고, 줄 번호는 견줌)"로 사실에 맞췄습니다. 작업실과 같은 이름으로 네이티브 CLI에서 다시 돌려 보니 옛 비교는 다르다고, 새 비교는 같다고 나왔습니다. 같은 꼴의 비교는 다른 항목에 없습니다. 교정지(`frames.json`)와 들인 원고(`selftest.json`)는 작업실이 빌드와 같은 이름으로 돌리고, 실험 페이지(`lab/`)는 데모의 명령과 이름 그대로 돌립니다.

- **엔진**(`site/engine/goethe_lang/`): `diff.py`, `model.py`, `registry.py`, `result.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md` §8의 "변경" 행에 새 코드 셋이 들어갔습니다.
- **틀의 견본**(`site/engine/frames.json`)과 **자체 검사의 기대 출력**(`site/engine/selftest.json`): "쓸 수 없는 것"과 공통 함정의 `오류:` 결과 줄에 `<파일>:<줄>:`이 붙었습니다. 작업실의 판정 줄은 `오류:`로 시작하는 줄을 그대로 보이므로 그 줄에도 자리가 보입니다(판정 줄 아래의 "틀린 자리"는 그대로입니다).
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 6절의 자체 검사 절 이름과 줄의 자리가 바뀌었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.1.8 (2026-11-23)

변경 조각 7개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-21: playground 접점의 마무리 (PR #19)

goethe-lang의 검사기가 같은 인터프리터의 입구(`goethe.run`, `render`, `main(argv)`)와 진행 알림을 얻고, 기능 파일의 첫 줄을 오류 한 줄로 바꾼 데(goethe-lang의 같은 작업, `docs/work/claude-code.md`의 C-21) 맞춘 변경입니다. C 작업이 이 모듈의 원본을 고친 것은 PR #13, #17의 선례를 따른 것이고 별도 커밋입니다. 소유자가 빼라고 하면 그 커밋만 되돌립니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절). 작업실을 새 입구로 옮기는 일(2단계의 조건 8)은 PG-03이 합니다.

- 빌드의 테스트 `press/test_press.py`의 `test_crash_is_caught_without_traceback`: 견본을 빈 기능 파일에서, 불변식이 이름(`sku`)을 수와 비교하는 원고(잘못된 입력 97종의 E05)로 바꿨습니다. 기대하는 예외는 `TypeError`, 함수는 `ev`입니다.
- 자체 검사 `static/selftest.js`의 "멈춤" 시험: 기능 파일의 첫 줄에 기대던 입력 셋을, 아직 Traceback인 평가 중의 예외 둘로 바꿨습니다. 불변식이 이름을 수와 비교하는 원고(E05)와, 뺄셈이 있는 정의에 매개변수가 없는 어휘(V08)입니다. 판정(조판자 주가 뜨고 Traceback 글자가 없음)은 그대로입니다. 이 길도 고쳐지면 검사기 안의 예외를 일부러 일으키는 방식으로 바꿔야 합니다.
- `site/`를 다시 찍었습니다. 엔진 패키지의 사본(`goethe.py`, `__init__`, `cli`, `questions`, `registry`, `result`, `syntax`), `brief.json`(`guide-ai.md`), `frames.json`과 `lab/expected.json`의 엔진 해시, `static/selftest.js`가 바뀌었습니다. 틀 견본의 출력과 카드의 결과 줄은 그대로입니다.
- 격리 실행 층 `press/runner.py`는 고치지 않았습니다. 검사기가 `goethe.main()`(인자 없이 부르면 `sys.argv`를 읽습니다), `goethe.load`, `goethe.mutants`를 그대로 남깁니다.

### C-20 증거: 감사의 거짓 통과를 막음: 빈 requires와 assumed, 장부의 재확인, 승인 기록의 결속 (PR #20)

goethe-lang의 C-20 증거 단위(감사의 거짓 통과를 막음)에 맞춰 `site/`를 다시 찍었습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다. 소유자가 PR #20에서 이 변경을 playground의 변경으로도 다루기로 정했습니다.

- **엔진**(`site/engine/goethe_lang/`): 새 모듈 `ledger.py`의 사본이 더해지고, `evidence.py`, `registry.py`, `check.py`, `impl.py`, `monitor.py`, `result.py`, `__init__.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 3절(감사의 재확인과 승인 기록), 4절(빈 `requires`, "신뢰", `opaque` 밖의 `assumed`), 8절(새 결과 행 셋과 금지되는 수리 `write-approval`)이 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 9절의 감사가 A2를 "신뢰  [증거 없음]"으로 보이고, 승인 기록이 없다는 주의 한 줄이 더해지고, 결과 줄이 "문장 9개 가운데 8개가 요구한 증거를 갖췄고, 1개(A2)는 증거 없이 신뢰합니다."가 되었습니다.
- **결과 꼴의 판**: 엔진이 내는 JSON 결과의 `format`이 2가 되었습니다. playground의 빌드(`press/runner.py`)와 작업실은 결과 사전이 아니라 명령줄 출력을 읽으므로, 판을 읽거나 견주는 소비자는 없었습니다.
- **브라우저에서의 감사**: 감사는 `test`를 별도 프로세스로 다시 돌립니다. 별도 프로세스를 띄우지 못하면(브라우저의 Pyodide가 그렇다고 알려져 있습니다. 이 변경에서 Pyodide로 돌려 보지는 않았습니다) 감사는 그 `tested` 증거를 무효로 봅니다. 지금의 작업실은 `audit`를 부르지 않으므로 드러나지 않습니다. 작업실이 `audit`를 쓰게 되면(PG 작업) 이 점을 다뤄야 합니다.

### PG-03: 작업실 0을 구조화된 결과로 옮김 (PR #25)

작업실 0이 검사기를 goethe-lang C-21의 같은 인터프리터 입구로 부르도록 옮긴 변경입니다(`goethe-lang/docs/work/claude-code.md`의 PG-03, 설계 10절 2단계의 산출물 가운데 playground 쪽 둘). 2단계의 조건 8(작업실 0이 `run`과 `render`로 돌고 자체 검사가 그대로다)과, 조건 6·7이 화면에서 보이는 것을 채웁니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절). 화면이 결과에서 읽는 것은 진단의 자리(파일과 줄), 종류 코드, questions의 진행 알림 셋뿐입니다.

- **격리 실행 층** `press/runner.py`: `sys.argv`를 바꿔 끼우고 `goethe.main()`을 부르던 1단계 방식을 버리고 `goethe.run(argv, progress=…)`를 부릅니다. 명령마다 `{argv, exit, stdout, stderr, result, crash, ms}`를 돌려줍니다. `stdout`은 `goethe.render(결과)`의 글(CLI가 표준 출력에 찍는 것과 같은 글), `stderr`는 인자 오류일 때 결과의 `usage`, `result`는 `run()`의 결과 그대로, `crash`는 `internal-error`의 예외 이름과 함수입니다. `progress`를 주면 questions의 진행 알림을 JSON 글로 넘깁니다. 빌드가 이 파일을 쓰는 방식(`run_job`, 견본의 CLI 대조, 카드의 결과 줄)은 그대로이고, 틀 견본의 출력과 카드의 결과 줄도 그대로입니다.
- **워커** `static/worker.js`: 파이썬이 도는 동안 변이 하나가 끝날 때마다 `{id, progress: {i, mutant}}`를 쪽에 보냅니다. 설계 14절이 확인하지 못한 것으로 적은 "파이썬이 도는 중에 자바스크립트 콜백으로 진행을 내보내는 것"이 브라우저에서 됩니다(`docs/measurements/2026-11-23-stage2-workshop.md`).
- **틀린 줄의 선택(조건 6)** `static/workshop.js`, `workshop.html`, `workshop.css`: 찍은 판의 결과에서 멈추게 한 오류를, 없으면 심각도가 error인 첫 진단을 골라, 그 자리의 파일이 세 칸 가운데 하나면 그 칸에 초점을 주고 그 줄을 선택합니다. 칸 안에서만 굴리고 쪽은 굴리지 않아 판정 줄이 화면에 남습니다. 맡긴 뒤에 원고를 고쳤으면 고르지 않습니다. 판정 줄 아래에 "틀린 자리: 범위 파일 small.world의 5번째 줄"과 [그 줄로] 단추를 둡니다. 줄이 없는 진단은 "문장 … 어딘가"나 "… 파일 어딘가"라고 적습니다(설계 4절).
- **진행 표시(조건 7)**: 질문 뽑기의 진행 줄에 "변이 5 / 19" 꼴의 진행이 변이마다 보입니다.
- **질문 뽑기의 감시**: 끝나는 시각(1단계의 "예상의 2배, 30~120초") 대신 진행 알림 사이를 감시해, 진전 없이 30초가 지나면 끊습니다(설계 4절 "진행과 벽시계"의 2단계 뒤 방식). 조판자 주에 끊기 전까지 끝낸 변이의 수를 적습니다. check와 diff의 30초는 그대로입니다.
- **조판자 주**: 상태 상한, 공허함, 인자 오류의 주를 출력의 글자 대신 진단의 종류 코드(`truncated`, `vacuous`, `bad-arguments`)로 고릅니다. 판정 줄은 1단계처럼 교정지의 라벨 낱말을 셉니다.
- **시험**: `press/test_press.py`에 시험 다섯을 더하고 하나를 고쳤으며(먼저 커밋했고 그때 여섯이 실패했습니다), 자체 검사 `static/selftest.js`에 항목 여덟을 더했습니다(틀린 줄 셋, 찍는 동안 고친 원고, diff가 직전 판에서 멈춘 경우, 진행, 감시 둘). 이 PR 전의 자체 검사 39개는 그대로 통과합니다.
- `site/`를 다시 찍었습니다(`engine/press/runner.py.txt`, `manifest.json`, `static/`의 작업실·워커·자체 검사·양식, `workshop.html`). 엔진의 사본은 그대로입니다.
- 잰 것은 `docs/measurements/2026-11-23-stage2-workshop.md`에 있습니다.

달라지는 동작은 다음과 같습니다.

- 검사기가 메시지를 달지 못한 예외의 교정지는 종료 코드 3과 빈 글입니다. 1단계에서는 종료 코드 1이었고, 멈추기 전까지 나온 부분 출력이 남았습니다. 조판자 주가 이것을 적습니다.
- 찍은 판에 자리가 있는 오류가 있으면 원문 칸의 초점이 그 줄로 옮겨 갑니다.
- 질문 뽑기는 오래 걸려도 변이마다 진전이 있으면 끊기지 않습니다. 1단계에서는 최대 120초였습니다.
- 공허함의 조판자 주는 행의 공허함에만 붙고 기한의 공허함에는 붙지 않습니다.

보증의 약화는 없습니다.

### PG-04: 틀을 제 이름으로 다시 쓰기와 넷째 틀 (PR #26)

설계 문서 10절 2단계의 산출물 가운데 "제 이름으로 다시 쓴 상태 기계 틀과 넷째 틀"입니다(`goethe-lang/docs/work/claude-code.md`의 PG-04, 틀은 설계 7.1절). goethe-lang C-06(엔티티와 식 문법의 일반화)이 병합되어 검사기가 엔티티, 필드, 모음, 사건의 효과를 어휘에서 읽게 되었으므로, 2단계 전에 그 벽을 설명하려고 둔 위장 견본, 고정 낱말, 청탁서의 틀별 문단을 걷어 냈습니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절). 검사기(`goethe-lang/`)는 고치지 않았습니다.

- **상태 기계 틀**(`frames/machine/`): 문서 승인의 견본을 위장 판(`entity Order`)에서 goethe-lang C-06의 시험 자료 `goethe-lang/tests/fixtures/approval`(`entity Document`)로 바꿔, 그 자리에서 그대로 읽습니다. 위장 판 `frames/machine/approval/`은 지웠습니다. 할 일 목록은 goethe-lang에 짝이 없어 `frames/machine/todo/`에 두고 `entity Task`로 다시 썼습니다. "쓸 수 없는 것"의 "엔티티 이름 바꾸기"와 "그대로 써야 하는 것"의 `entity Order`를 걷어 냈고, 남은 "되돌아가는 생애 주기에 타이머 다시 걸기"의 고침을 새 견본에 맞췄습니다.
- **수량 예약 틀**(`frames/seats/`): 좌석 예약을 제 이름(예약 `Booking`, 좌석 줄 `SeatLine`의 `show`·`count`, 공연 `Show`의 `capacity`·`held`)으로 다시 썼습니다. 위장 판이 검사기의 기본 꼴에 기대던 세 엔티티와 타입 `Count`를 어휘에 선언했고, 표와 불변식과 예시의 뜻은 그대로입니다. 설계 문서 7.1절은 이 틀의 고정 낱말이 남는다고 적었지만(효과가 `Stock.reserved` 하나뿐이라는 까닭, 5.3절의 L10), C-06이 사건의 효과를 어휘에 선언된 수 필드로 일반화해 그 까닭이 없어졌습니다. 상태 수는 위장 판과 같은 1,120개입니다. 기능 파일 이름 `book_seats.goethe`는 자체 검사가 집으므로 그대로입니다. "재고 쪽 낱말 바꾸기"를 걷어 내고 "좌석 줄에 등급 붙이기"(범위 파일의 목록 항목은 `<이름> x <수>` 꼴뿐)를 두었습니다.
- **넷째 틀 "속성으로 가르는 예약"**(`frames/booking/card.json`, 새로): 견본은 C-06의 시험 자료 `goethe-lang/tests/fixtures/booking`의 회의실 예약을 그대로 읽습니다(상태 4,352개, 변이 6개, 질문 3개. 설계 10절 2b의 조건 9와 같습니다). "쓸 수 없는 것"은 "거절의 까닭을 나눠 한 칸을 세 갈래로 쓰기"(설계 7.2절의 dom i3c)입니다. `press/build.py`의 `FRAME_ORDER` 끝에 `booking`을 더했고, 머리 주석과 `frames.json`의 `_about`에 남은 "틀 셋"을 "틀 넷"으로 고쳤습니다.
- **주문 접수 변형 틀**(`frames/order/card.json`): 주문의 정적 속성(금액)과 엔티티 이름을 "쓸 수 있는 것"으로 옮겼습니다. 옛 "주문의 금액을 조건에 쓰기"는 범위 파일의 모든 주문에 쉼표 꼴(`, total 30000`)로 값을 적으면 이제 통과합니다. 옛 고침은 `o1`에 쉼표가 없고 `o2`, `o3`에 값이 없어 범위 파일의 해석 오류로 실패하고 있었습니다. 항목 이름 `order-total`은 자체 검사가 "check 가 실패한 원고"로 집으므로 남기고, 아직 막힌 "주문 금액을 곱셈으로 셈하기"로 바꿨습니다. "다른 개체를 범위에 두기"는 까닭("범위 파일은 stock 과 order 줄만 읽습니다")이 맞지 않게 되어 "주문 줄에 단가 붙이기"로 바꿨습니다.
- **공통**(`frames/common.json`): 고정 낱말 열두 개를 비우고 그 설명을 고쳤습니다. 출력에 남는 주문 낱말은 guide-ai.md 10절을 가리킵니다. 상태 기계와 수량 예약의 청탁서 틀별 문단(위장 설명)을 비웠습니다. 공통 함정(G9) 일곱 가지는 고치지 않았습니다. 사례가 있는 다섯 가운데 문장 안의 `--`만 지금도 알림 없이 통과합니다. 예시의 없는 사건, 없는 사건의 횟수, 번호의 중복은 `주의` 한 줄과 함께 통과하고, 범위 파일의 없는 필드는 오류입니다. 카드의 결과 칸은 빌드가 `주의` 줄을 고르지 않아 "결과: 통과"만 보입니다. 상태 기계의 함정(완료와 재개를 세는 불변식)에는 검사기가 포화를 `주의`로 함께 알린다는 한 문장을 더했습니다.
- **시험**(`press/test_press.py`의 `FramesTest`): 다섯을 먼저 커밋했고 그때 셋이 실패했습니다. 검토 뒤에 자체 검사가 집는 틀 이름과 공통 함정을 지킴이에 더했습니다. 틀이 넷인지, 문서 승인과 회의실 예약을 C-06의 시험 자료에서 읽고 상태 수가 64개와 4,352개인지, 주문 접수 틀 밖의 견본에 `entity Order`·`Stock`·`OrderLine`의 위장이 없고 고정 낱말과 틀별 문단이 비었는지를 봅니다. 지금도 통과하던 둘은 지킴이입니다. 자체 검사가 이름으로 집는 틀·견본·카드 항목이 남았는지, 커밋된 카드의 글이 지금의 검사기로 다시 돌린 출력과 같은지를 봅니다(완료 조건 "틀 카드의 메시지가 실제 출력에서 온다").
- **문서**: `frames/README.md`를 틀 넷과 견본의 자리에 맞춰 고쳤습니다. `README.md`의 "틀 셋"과 `frames/` 행, 설계 문서의 사실 셋(7.1절의 틀 파일의 자리, 8.1절 폴더 트리의 `examples/`와 `frames/` 줄)을 고쳤습니다. 설계의 판단(7.1절 끝 줄과 7.3절 2번의 수량 예약 고정 낱말, 5.3절의 L10)은 고치지 않았습니다. 잰 것은 `docs/measurements/2026-11-23-frames-rewrite.md`에 있습니다.
- **`site/`**: `press/build.py`로 다시 찍었습니다. 바뀐 것은 `engine/frames.json`과 `engine/manifest.json`(그 해시)뿐입니다. 엔진과 `static/`은 그대로입니다.

달라지는 동작은 다음과 같습니다.

- 작업실의 틀 목록에 넷째 틀 "속성으로 가르는 예약"이 생깁니다.
- 상태 기계의 문서 승인, 할 일 목록, 수량 예약의 견본이 제 이름의 판으로 열립니다. 이 브라우저에 저장된 옛 원고는 틀과 견본의 이름(`machine/approval`, `machine/todo`, `seats/seats`)이 같으므로 그대로 되살아납니다.
- 틀 카드의 "고정 낱말"은 빈 목록과 새 설명으로, 청탁서의 "고정 낱말:" 줄은 빈 채로 나갑니다(`static/workshop.js`는 고치지 않았습니다).

보증의 약화는 하나입니다. 자체 검사의 "청탁서: 대화창용에 지침 전문과 틀 문단이 실린다" 줄은 `chat.includes(seats.brief)`로 틀 문단을 보는데, 수량 예약의 틀별 문단이 비어 그 부분이 늘 참이 됩니다. 지침 전문과 견본 파일 이름을 보는 부분은 그대로입니다. `static/selftest.js`는 PG-03이 맡은 파일이라 고치지 않았습니다.

### C-20 비교: 판별 질문의 연산자와 비활성 문장, "약화"의 종료 코드, 구현의 프로세스 분리, drop 의 해석 (PR #27)

goethe-lang의 C-20 비교 단위에 맞춰 `site/`를 다시 찍었습니다(`goethe-lang/docs/work/claude-code.md` §5.3). PR #25(PG-03), #26(PG-04)이 병합된 `main` 위로 다시 쌓은 뒤 찍었습니다. playground의 원본(`static/`, `frames/`, `press/`의 빌드)은 고치지 않았고, 시험 하나만 고쳤습니다(아래).

- **빌드의 시험**(`press/test_press.py`): PG-03 이 더한 `test_progress_reports_each_mutant`가 예시의 변이 수를 7로 박아 두어 변이가 34개가 된 이 변경에서 실패했습니다. 숫자를 박지 않고 결과의 변이 수(`r["result"]["mutants"]`)를 읽어 진행 알림의 수, `done`의 차례, `total`과 견주게 고쳤습니다. 검사기의 변이 연산자가 바뀌어도 다시 깨지지 않습니다. C 작업이 고치는 파일(작업 문서 §5.3) 밖이지만 소유자가 PR #27 에서 이 파일 하나만 예외로 허락했습니다.

- **엔진**(`site/engine/goethe_lang/`): 새 스크립트 `implhost.py`의 사본이 더해지고, `__init__.py`, `cli.py`, `diff.py`, `explore.py`, `fmt.py`, `impl.py`, `model.py`, `questions.py`, `registry.py`, `result.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 4절(`if broken`의 `drop`), 7절(구현의 계약), 8절(새 결과 행 둘과 `weakened`의 뜻), 10절이 바뀌었습니다.
- **틀의 견본**(`site/engine/frames.json`): 다섯 견본의 `questions` 출력과 변이의 수가 바뀌었습니다. 주문 접수는 변이 7개·질문 2개에서 34개·8개, 문서 승인은 3개·0개에서 16개·1개, 할 일 목록은 2개·1개에서 11개·4개, 좌석 예약은 4개·0개에서 25개·3개, PG-04 가 더한 회의실 예약(속성으로 가르는 예약)은 6개·3개에서 37개·10개입니다. `check`는 모두 그대로 통과합니다. 작업실이 "질문 뽑기" 단추에 적는 예상 시간(변이 수 × `check`의 시간)도 그만큼 늘어납니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 3절과 9절의 대조 건수, 5절의 질문, 6절의 판정 줄이 바뀌었습니다.
- **결과 꼴의 판**: 엔진이 내는 JSON 결과의 `format`이 3이 되었습니다. playground의 빌드와 작업실은 결과 사전이 아니라 명령줄 출력을 읽으므로 판을 읽는 소비자는 없습니다.
- **브라우저에서의 `test`**: `test`는 구현을 별도 프로세스로 돌리므로, 별도 프로세스를 띄우지 못하는 브라우저의 Pyodide에서는 `impl-process` 오류로 끝날 것입니다(Pyodide로 돌려 보지는 않았습니다). 지금의 작업실은 `test`를 부르지 않습니다.

### 없음(CI 축소): GitHub Actions 에 PR 규칙 검사와 주 1회 selftest 만 남기고 나머지 검사를 로컬 scripts/check.sh 로 옮김 (PR #30)

GitHub Actions 의 검사를 줄이고 로컬 검사 `scripts/check.sh`로 옮긴 변경(goethe-lang 의 같은 항목)이 이 모듈의 검사도 옮깁니다. 이 모듈의 파일은 고치지 않았습니다.

- **약화.** PR마다 돌던 press 검사(빌드의 시험, 커밋된 `site/`와 원본의 일치, Python 3.9·3.14)가 PR에서 저절로 돌지 않고, 병합 전 작업자의 `scripts/check.sh --full`에 기댑니다. `main`이 곧 배포되는 판이라(설계 9절) `build.py --check`를 통과한 커밋만 배포된다는 것도 그렇습니다. PR마다 막던 Chromium selftest 는 주 1회 예약(Firefox, WebKit 과 함께)과 손으로 시작할 때로 줄었습니다.
- **로컬에서.** 빠른 검사가 `site/`의 일치와 `VERSION`의 일치를, 전체 검사가 빌드의 시험(3.9·3.14)과 selftest 를 돌립니다. selftest 는 Playwright 가 깔린 Python 이 있을 때만 돌고(`--selftest-python`), 없으면 요약에 "건너뜀"으로 남습니다. Chromium 밖의 브라우저(`--browser firefox`)는 실패해도 경고로만 셉니다.
- **미룬 것.** 이 모듈의 문서(`README.md`, `tools/README.md`, `docs/design.md` 8.4절·9절, `tools/selftest_browser.py`의 머리글, `static/selftest.html`의 주석)에 남은 "CI 가 PR마다 press 와 selftest 를 돌린다"는 문장은, selftest 를 고치는 다른 작업과 부딪히지 않게 다음 PG 작업에서 맞춥니다.

### 없음(selftest 질문 뽑기 감시 항목의 수리): 질문 뽑기 감시 항목의 정한 시간을 같은 판의 check 시간에 비례하게 함 (PR #29)

자체 검사의 한 항목 "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다"(PG-03이 넣음)가 CI 의 브라우저에서 되풀이해 떨어지던 것을 고친 변경입니다. 평가 주기 밖의 수리이고, 작업실의 감시 장치와 검사기는 바꾸지 않았습니다. 시험의 결함이었습니다.

- **원인.** 이 항목은 주문 4개 범위에서 진행 알림 사이의 간격을 고정한 3500ms 로 감시했습니다. 그 값은 PG-03 이 네이티브에서 잰 간격(길어야 약 1.6초)에서 잡은 것입니다. 그런데 가장 긴 간격은 늘 변이 4번(`lifecycle #2 의 emits OrderRejected` 을 내보내지 않음)에서 납니다. 문제가 바로 드러나지 않아 상태 공간 전체(13120개)를 탐색하는 첫 변이여서 변이들이 나눠 쓰는 식의 메모가 아직 비어 있기 때문입니다. 같은 13120개를 탐색하는 변이 5번은 그 탐색이 3분의 1쯤 걸립니다. 이 간격은 판의 빠르기에 비례합니다. CI 의 브라우저는 네이티브보다 3배 가까이 느려서(이 PR 의 CI 에서 같은 입력의 check 가 3676ms, 이 기계의 네이티브는 약 1.3초) 간격이 3500ms 를 넘었고, 감시 장치는 진전 없는 시간을 바르게 재고 끊었습니다. PR #26 과 #28, 그리고 `main` 의 검사 실행 #123(커밋 `df29d05`)의 실패는 모두 이것입니다. 셋 다 `끊김 idle`이고, 끊긴 때 남은 보이는 시간은 4400ms 였습니다. 이 값은 간격이 아니라 작업 시작부터 센 시간(마지막 진행 알림 약 0.8초 + 정한 시간 3500ms + 감시의 200ms 틱 하나)이어서, 로그가 보이는 것은 간격이 3500ms 를 넘었다는 것까지입니다. #123 의 로그에서 이 항목 아래가 아니라 "주문 6개 범위: 검사기의 상한 메시지로 끝난다"(통과) 아래에 찍힌 "탐색이 상태 상한 20000개에 걸려 끝나지 않았습니다" 줄은 그 항목이 일부러 내는 출력이며, 이 실패와는 상관없습니다. 같은 입력을 네이티브에서 여러 번 돌려도 상한 오류는 나지 않았습니다(변이 34개 모두 종료 0). 무작위성은 없고 변이의 순서도 고정입니다.
- **PR #27(C-20 비교 단위)의 몫.** 변이가 7개에서 34개로 늘어 이 입력의 질문 뽑기 전체가 네이티브에서 약 5초에서 약 16초로 길어졌고, 변이 4번의 간격도 약 1.7초에서 1.8~2.4초로 조금 늘었습니다. 다만 #26 의 실패는 #27 이 병합되기 전이므로 #27 이 원인은 아닙니다. 여유를 더 줄였을 뿐입니다.
- **고침.** 정한 시간을 고정한 ms 가 아니라 같은 판에서 같은 입력으로 돌린 check 의 시간(`run.ms`)의 4배로 둡니다. check 의 탐색이 변이 4번이 하는 탐색과 같은 크기여서 판이 느려지면 함께 늘어납니다. 2026-11-23 에 잰 비는 가장 긴 간격이 check 의 1.3~1.8배, 질문 뽑기 전체가 11~12배(네이티브와 Pyodide 314.0.8)이고, 배수 4 는 그 기하 가운데입니다. Pyodide 314.0.8 에서 사이트의 엔진과 `runner.py` 로 같은 단계를 세 번 돌렸을 때 여유는 간격 쪽 3.1~3.6배, 전체 쪽 2.1~2.5배였습니다(옛 3500ms 는 같은 판에서 1.2배).
- **한 곳에 둠.** 입력(견본과 고침)과 배수는 `press/build.py` 의 `QUESTION_WATCH` 하나에 두고, 빌드가 `site/engine/selftest.json` 의 `questionWatch` 로 싣습니다. `static/selftest.js` 는 그것을 읽어 셈합니다. 빌드는 고침이 견본에 정확히 한 번 들어맞는지 봅니다. 끊겼을 때의 상세에는 끝낸 변이의 수, 보이는 시간, 정한 시간과 그 셈을 남깁니다.
- **시험.** `press/test_press.py` 의 `QuestionWatchTest` 가 같은 입력을 `runner.py` 로 네이티브에서 돌려 가장 긴 간격, 질문 뽑기 전체, check 의 시간을 재고, 이 기계보다 1, 2, 4배 느린 판에서 양쪽에 1.5배 넘는 여유가 남는지 봅니다. 질문 뽑기가 상태 상한 안에서 종료 0 으로 끝나는 것도 봅니다. 옛 3500ms 로는 2배 느린 판에서 실패하고(변이 4번 3717ms), 고친 뒤에는 Python 3.9 와 3.13 에서 두 번씩 통과했습니다. 이 시험은 약 17초 걸립니다. 고친 뒤 이 PR 의 CI 브라우저에서는 check 3676ms, 정한 시간 14704ms, 질문 뽑기 33089ms 로 통과했습니다. 변이 연산자나 견본이 바뀌어 비가 달라지면 이 시험이 브라우저보다 먼저 실패합니다.
- **약화가 아닌 까닭.** 이 항목이 가르는 성질(진행 알림이 이어지면 전체가 정한 시간을 넘어도 끊지 않는다)과, 전체가 정한 시간보다 짧으면 건너뛴 것으로 적는 규칙은 그대로입니다. 정한 시간이 판의 빠르기를 따라가므로, 빠른 기계에서 건너뛸 일은 오히려 줄어듭니다. 진전이 없으면 끊는 항목(정한 시간 1ms)은 그대로입니다.
- 다시 찍은 `site/`: `engine/selftest.json`, `static/selftest.js`.

### 묶음 전체

**약화.** 보증이 약해지는 변경입니다.

- PG-04: 자체 검사의 "청탁서: 대화창용에 지침 전문과 틀 문단이 실린다" 줄이 수량 예약의 틀별 문단이 비어 틀 문단 쪽은 늘 참이 됨(static/selftest.js 는 PG-03 의 파일이라 고치지 않음)
- 없음(CI 축소): PR마다 깨끗한 러너에서 돌던 검사(회귀 테스트, 시연, 적합성 묶음, 단위 시험, press, 판 행렬)와 main 병합 뒤의 재검사를 껐습니다. 이제 작업자가 로컬에서 scripts/check.sh --full 을 돌리고 요약을 PR 본문에 붙이는 자기 보고에 기대며, 판이 빠지거나 요약이 낡아도 기계가 막지 않습니다. PR마다 막던 Chromium selftest 는 주 1회 예약으로 줄었습니다

## 0.1.7 (2026-11-22)

README의 "배포" 절에 배포 주소의 표를 넣은 변경입니다. 소유자의 요청입니다. 평가 주기 밖의 문서 변경이며, 코드와 `site/`는 바꾸지 않았습니다.

- 표에는 프로덕션(`main`), 작업실, 견본, 자체 검사, 같은 배포의 팀 주소, 대시보드를 적었습니다. 프로덕션과 팀 주소와 대시보드는 설계 문서 9절에 0단계의 기록으로 있는 것과 같습니다. 작업실, 견본, 자체 검사의 경로는 `site/`의 `workshop.html`, `specimen/`, `selftest.html`입니다.
- 표 아래에 어느 주소든 Vercel 로그인이 필요하다는 것과, PR의 미리보기 주소는 그 PR의 Vercel 댓글에 있다는 것을 적었습니다.

## 0.1.6 (2026-11-22)

goethe-lang의 검사기가 엔티티와 식 문법을 일반화한 데(goethe-lang 0.1.12, `docs/work/claude-code.md`의 C-06) 맞춘 변경입니다. 이 모듈의 원본을 C 작업이 고친 것은 소유자가 goethe-lang PR #17에서 허락했습니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절).

- 자체 검사 `static/selftest.js`: "멈춤" 시험(검사기가 Traceback으로 죽는 원고에서 조판자 주가 뜨는지)의 입력 셋 가운데 둘을 바꿨습니다. 상태 기계 틀의 "쓸 수 없는 것" `entity-name`과 공통 함정 `world-unknown-field`는 이제 검사기가 `오류:` 한 줄로 답합니다. 그래서 기능 파일의 첫 줄을 지운 원고와 첫 줄의 `uses`를 지운 원고로 바꿨습니다. 카드나 함정에 기대지 않고 원고를 직접 고칩니다. goethe-lang C-03과 C-06 뒤에 Traceback으로 남은 길은 기능 파일의 첫 줄 하나뿐이어서, 원래 있던 "빈 기능 파일"까지 셋이 모두 그 길입니다. 그 길도 고쳐지면 이 시험은 검사기 안의 예외를 일부러 일으키는 방식으로 바꿔야 합니다.
- `site/`를 다시 찍었습니다. 엔진 패키지의 사본, `brief.json`(`guide-ai.md`), `frames.json`의 결과 줄 넷("쓸 수 없는 것" `order-total`, `entity-name`, `rename-on-hand`와 공통 함정 `world-unknown-field`)이 바뀌었습니다. 틀 견본의 출력은 그대로입니다.
- 카드의 문구 가운데 낡은 것(`entity-name`, `order-total`의 "2단계에서 열립니다", `rename-on-hand`의 "on_hand 만 읽습니다", `world-unknown-field`의 "조용히 받아들여질 수 있는 자리")은 고치지 않았습니다. PG-04가 틀을 다시 쓸 때 고칩니다.

## 0.1.5 (2026-11-22)

이 모듈의 작업을 저장소의 작업 문서에 넣은 변경입니다. 소유자의 요청이고, 나누는 방식은 Claude 제안입니다. 평가 주기 밖의 문서 변경이며, 코드와 `site/`는 바꾸지 않았습니다.

- 작업의 순서와 분배는 이제 `goethe-lang/docs/work/`의 작업 문서가 정합니다. Claude Code 작업은 `claude-code.md`의 PG-00~PG-10이고, 소유자 몫의 일은 `project-session.md`의 P-19와 P-20입니다. 단계의 산출물과 완료 조건은 설계 문서 10절에 그대로 있습니다.
- 설계 문서 10절 머리에 위 내용을 덧붙임으로 적었습니다. README의 "다음 단계"가 작업 문서를 가리키게 했습니다.

## 0.1.4 (2026-11-22)

goethe-lang의 검사기가 `goethe.py`와 패키지 `goethe_lang/`으로 나뉜 데(goethe-lang 0.1.9, `docs/work/claude-code.md`의 C-02) 맞춘 변경입니다. 엔진을 싣는 방식은 소유자가 goethe-lang PR #13에서 Claude의 권장안대로 정했습니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절).

- 빌드 `press/build.py`: 엔진 한 벌(`goethe.py`와 `goethe_lang/`의 `.py` 파일)을 읽어, 패키지의 모듈마다 `site/engine/goethe_lang/<모듈>.<sha256 앞 12자리>.py.txt`로 바이트까지 같은 사본을 싣습니다. `manifest.json`의 `engine.package`에 모듈의 이름, 파일, 해시, 크기를 적습니다. 네이티브 CLI로 돌리는 임시 폴더에도 엔진 한 벌을 둡니다. `engine.sha256`과 `frames.json`, `lab/expected.json`의 `engineSha256`은 전처럼 `goethe.py`의 해시입니다.
- 작업실의 워커 `static/worker.js`와 `static/workshop.js`: `manifest.json`의 패키지 파일을 받아 해시를 확인하고 MEMFS의 `/engine/goethe_lang/`에 씁니다. 격리 실행 층 `press/runner.py`는 고치지 않았습니다. 검사기가 `goethe.main`, `goethe.load`, `goethe.mutants`를 그대로 남깁니다.
- 0단계 실험 페이지 `site/lab/worker.js`, `index.html`, `measure.html`: 같은 방식으로 패키지 파일을 받습니다. `measure.html`은 `measure-inputs.json`이 옛 엔진의 해시를 적고 있어 전처럼 엔진이 바뀌면 멈춥니다. 기록이라 그 파일은 고치지 않았습니다.
- 테스트 `press/test_press.py`(14개): 패키지의 모듈마다 사본이 바이트까지 같고 `manifest.json`이 모두 적는지 보는 테스트를 더했고, CLI와 격리 실행 층을 견주는 테스트가 엔진 한 벌을 씁니다.
- `site/`를 다시 찍었습니다. 엔진 파일 이름이 `goethe.c9b6787ddb92.py.txt`로 바뀌고 패키지 사본 열여섯 개(`__init__.py`를 포함)가 생겼습니다. 틀 견본의 출력과 시연의 기대 출력은 엔진 해시 말고는 그대로입니다.
- 설계 문서 4절의 "싣는 법", 8.1절의 폴더 트리, 8.3절을 패키지에 맞췄습니다.

## 0.1.3 (2026-11-22)

설계 문서 10절의 1단계(작업실 0)입니다. 평가 주기 밖의 변경이라 근거가 된 평가 보고서는 없습니다. 검사기 `goethe-lang/prototype/goethe.py`는 고치지 않았고(설계 5절 "1단계까지는 변경이 없다"), playground 쪽에는 검사 논리를 두지 않았습니다(설계 8.3절).

- 작업실 `static/workshop.html`, `workshop.js`, `workshop.css`(빌드가 `site/workshop.html`과 `site/static/`으로 복사): 틀 셋과 카드, 의뢰 칸, 원문 입력 셋, [파일 들이기]와 끌어다 놓기, [찍기](⌘↵), [질문 뽑기](변이 수와 예상 시간), [직전 판과 견주기](의미 diff), 판정 줄, 교정지와 달라진 줄 표시, [청탁서 복사](대화창용과 에이전트용), [교정지 복사], [원고 내려받기](zip 한 벌). 판정 줄은 교정지의 라벨 낱말을 세어 만듭니다(설계 3.4절의 1단계 방식). 면주에는 `checked up to <범위>`와 상태 상한이 늘 보입니다. 원고는 틀과 견본마다 한 벌을 `localStorage`에 두고, 원고를 통째로 바꿀 때(넣어 본 입력을 고치기 시작함, 파일 들이기, 되살리기, 다른 탭의 저장) 그 전의 원고를 "지난 원고"에 최근 12벌까지 남깁니다. 사람이 쓴 글만 저장하므로 [넣어 보기]와 [견본으로 되돌리기]는 고치기 전까지 아무것도 바꾸지 않습니다. 파일 들이기는 UTF-8만 받고 맨 앞의 BOM은 남기며(검사기와 같은 바이트를 보게), 검사기와 같은 규칙(소문자 확장자, 첫 줄의 `vocabulary`/`feature`)으로 가리고, 하나라도 받지 못하면 아무것도 들이지 않습니다.
- 엔진 `static/worker.js`: 모듈 워커 하나가 Pyodide 314.0.8에서 검사기 원본과 격리 실행 층을 돌립니다. 감시 장치는 설계 4절대로입니다. 탐색의 시계는 워커가 작업 시작을 알린 때부터 탭이 보이는 동안만 세고, 3초 뒤 [그만두기], check와 diff는 30초, questions는 예상의 2배(30~120초)에 워커를 끝내고 곧바로 다시 띄웁니다. 엔진을 받는 동안은 3초 뒤 [그만두기], 90초에 끊습니다. 대기열은 가장 최근 작업 하나만 남깁니다. 좁은 화면, 터치 기기, 데이터 절약 설정에서는 처음 [찍기]를 누를 때 엔진을 받습니다(설계 3.7절). 지금 도는 작업과 똑같은 작업(두 번 누름)은 따로 돌리지 않고 결과를 함께 받고, [그만두기]는 기다리던 작업도 뺍니다. 원고를 통째로 바꾸면 옛 원고의 작업은 결과를 버리고, 1초 넘게 돌았으면 끊습니다. 끊기거나 실패해도 판정 줄은 마지막으로 찍은 판의 것으로 둡니다.
- 격리 실행 층 `press/runner.py`: 0단계의 `site/lab/runner.py.txt`에서 왔고, 빌드(네이티브)와 브라우저가 같은 파일을 씁니다(`site/engine/press/runner.py.txt`). 검사기 안의 예외는 Traceback 대신 예외와 함수의 이름으로 남기고, 작업실은 그것을 조판자 주로 보입니다. questions의 예상 시간을 내려고 검사기의 `load`와 `mutants`를 불러 변이 수를 셉니다.
- 빌드 `press/build.py`: 0단계의 `tools/stage_engine.py`를 넘겨받았습니다(그 파일은 지웠습니다). 엔진 사본, 예시, 0단계 실험 페이지의 기대 출력에 더해 `frames.json`(틀의 카드와 견본, 견본의 네이티브 check와 questions 출력, 카드의 메시지), `brief.json`(`guide-ai.md` 전문), `static/`의 지면과 글꼴의 사본을 찍습니다. 견본이 상태 상한 2만에서 통과하는지, 격리 실행 층의 출력이 CLI와 같은지, "쓸 수 없는 것"이 실제로 실패하는지를 빌드 안에서 확인하고 어긋나면 멈춥니다. `--check`는 커밋된 `site/`와 바이트까지 견줍니다.
- 틀 `frames/`: 주문 접수 변형(견본은 `goethe-lang/prototype`의 원본), 상태 기계(문서 승인, 할 일 목록), 수량 예약(좌석 예약)의 카드와 위장 견본, 세 틀이 함께 쓰는 `common.json`(상태 상한, 고정 낱말 열두 개, 함정 일곱 가지, 청탁서의 공통 문단). 카드에는 메시지를 적지 않고 견본에 가할 고침만 적어, 빌드가 검사기를 돌려 실제 글을 채웁니다(설계 7.3절). 견본은 `research/frames/`의 원형을 글자 그대로 옮겼습니다.
- 자체 검사 `static/selftest.html`, `selftest.js`와 구동기 `tools/selftest_browser.py`: 작업실을 iframe으로 열어 틀 셋의 견본에서 교정지의 `textContent`가 네이티브 CLI의 출력과 같은지, 들이기와 내려받기가 바이트까지 같은지, 멈추는 입력에서 조판자 주가 뜨는지, 감시 장치가 30초에 끊고 다음 작업을 1.5초 안에 받는지, 390, 1024, 1440px에서 판정 줄이 스크롤 없이 보이는지 봅니다. 원고의 저장(새로 고침 포함), 끌어다 놓기와 zip의 CRC, CRLF와 BOM이 든 파일의 CLI 대조(`site/engine/selftest.json`), 들이기의 원자성, 옛 작업 끊기도 봅니다. 기계의 빠르기에 달린 "끊긴 뒤 1.5초 안"은 실패가 아니라 측정으로 적습니다.
- 테스트 `press/test_press.py`(13개): 격리 실행 층과 CLI의 같음(데모 아홉 명령), 멈춤 처리, 작업 사이의 격리, 장부의 수명, 틀과 카드, 빌드의 `--check`, 빌드가 맡는 폴더에 남은 파일.
- CI(`.github/workflows/ci.yml`): job `goethe-playground`를 Python 3.9와 3.14의 행렬로 바꿔 `test_press`와 `build.py --check`를 돌립니다(설계 8.4절 `press`). job `goethe-playground-selftest`를 더했습니다. Playwright 1.59.0의 Chromium으로 `selftest_browser.py`를 돌리고, 주 1회(월요일 06:00 KST)는 Firefox와 WebKit으로도 돌려 기록만 합니다.
- 표지 `site/index.html`에 작업실과 자체 검사로 가는 길을 더했습니다.
- 측정 [`docs/measurements/2026-11-22-stage1.md`](docs/measurements/2026-11-22-stage1.md): 완료 조건 1~6의 확인. 헤드리스 Google Chrome 157에서 자체 검사 40개가 모두 통과했습니다. 오래 도는 작업은 보이는 시간과 벽시계 모두 30.0초에 끊겼고, 끊긴 뒤 기다리던 작업은 1.0~1.3초에 받아졌습니다.
- 설계 문서: 8.1절의 폴더 트리를 실제 파일에 맞췄습니다(워커의 확장자, 지면의 원본 자리, `frames/`와 `tools/selftest_browser.py`).
- `.gitignore`에 `.DS_Store`를 더했습니다. 빌드의 `--check`는 빌드가 맡는 폴더(`site/engine`, `site/static`, `site/fonts`)에 남은 파일과, 이름의 대소문자만 다른 파일도 잡습니다.

이 PR 안에서 별도의 리뷰 에이전트가 한 번, 반증을 시도하는 검증 에이전트가 세 차례 이 코드를 봤습니다. 가장 무거운 것은 [넣어 보기]와 [견본으로 되돌리기]가 사람이 쓴 원고를 덮어쓰는 결함이었고, 그 밖에 들인 파일의 BOM을 지우고 검사하면서 원래 바이트를 내려주던 것, 대기열이 있을 때 [그만두기]가 사라지던 것, 틀을 바꾼 뒤 옛 작업의 결과가 실리던 것, macOS `unzip`이 한글 이름의 zip을 풀지 못하던 것 등을 고쳤습니다. 원고의 저장은 두 번 다시 짰습니다(한 벌만 남기던 방식은 두 번 고치면 원래 원고를 잃었습니다). 남은 한계는 지난 원고가 자리마다 12벌이라는 것과, 탭 둘이 정확히 같은 순간에 저장하면 한쪽의 마지막 입력이 사라질 수 있다는 것입니다(측정 기록 8절).

1단계에서 아직 끝나지 않은 것은 완료 조건 7(소유자가 자기 의뢰문으로 에이전트와 파일을 한 번 주고받고 걸린 것을 적음)입니다. 설계 7.3절 6번(서브셋 밖의 글자가 입력되면 전체본 글꼴을 받는다)은 하지 않았습니다. 전체본 글꼴 파일이 아직 없습니다.

정한 것과 누가 정했는지입니다. 모두 Claude 제안입니다. 사용자가 1단계 작업을 통째로 맡겼고, 항목별로 검토하지는 않았습니다.

| 결정 | 누가 | 근거 |
| --- | --- | --- |
| 워커를 설계 8.1절의 `worker.mjs`가 아니라 `worker.js`로 둔다 | Claude 제안 | `python3 -m http.server`가 판과 기계에 따라 `.mjs`에 자바스크립트 MIME을 주지 않을 수 있습니다(0단계의 기록). CI의 selftest가 이 서버를 씁니다. 모듈 워커인 것은 같습니다 |
| 작업실과 자체 검사의 지면 원본을 `static/`에 두고 빌드가 그대로 복사한다. 표지, 견본, 실험 페이지는 `site/`의 손으로 쓴 파일로 둔다 | Claude 제안 | 빌드가 찍는 파일만 `--check`가 지킵니다. 0단계의 세 쪽은 기록이라 빌드에 넣지 않았습니다 |
| 작업실 0에 의뢰 칸을 둔다 | Claude 제안 | 설계 3.1절 (다)의 와이어프레임에는 없지만, 대화창용 청탁서가 의뢰 칸의 글을 싣습니다(7.5절). 검사에는 쓰이지 않습니다 |
| "직전 판"은 기능 파일이 마지막으로 찍은 판과 다르면 그 판, 같으면 그 앞의 판이다. 어휘나 범위가 다르면 diff를 내지 않는다 | Claude 제안 | 작업실 0은 쇄 없이 "직전에 찍은 판" 하나만 기억합니다(7.4절). 찍은 직후에도 단추가 뜻을 갖게 하려는 것입니다 |
| [원고 내려받기]는 세 파일을 압축하지 않은 zip 한 벌로 내려준다 | Claude 제안 | 브라우저는 여러 파일을 잇달아 내려받으면 허락을 묻습니다. 압축하지 않으므로 풀면 바이트가 그대로입니다 |
| 들인 파일은 UTF-8만 받고 맨 앞의 BOM은 지우지 않는다. 고치지 않았으면 들인 바이트를 그대로 내려준다 | Claude 제안 | 완료 조건 2(바이트까지 같다). 검사기(`goethe.py`)는 `encoding="utf-8"`로 열어 BOM을 글자로 읽으므로, BOM을 지우고 검사하면 작업실은 통과하고 CLI는 실패할 수 있습니다 |
| 카드의 "쓸 수 없는 것"과 함정은 견본에 가할 고침으로 적고, 작업실에 [넣어 보기]를 둔다 | Claude 제안 | 설계 7.3절의 "카드는 메시지가 아니라 그 메시지를 내는 입력만 갖는다". 고침으로 적으면 견본이 바뀌어도 빌드가 들어맞는지 확인합니다 |
| 함정 일곱 가지 가운데 넷(예시의 없는 사건, 없는 사건의 횟수, 번호의 중복, 문장 안의 `--`)은 빌드가 실제로 돌려 "통과"가 나오는 것을 보인다 | Claude 제안 | 1단계에는 검사기의 경고가 없으므로 글로만 적게 되어 있으나(7.3절), 통과한다는 사실을 실제 출력으로 보이는 편이 덜 오해됩니다 |
| 이어진 줄의 내어쓰기 폭을 캔버스로 잰 글자 폭으로 정한다 | Claude 제안 | 견본은 `ch` 단위였으나 화살표 같은 기호의 폭을 미리 알 수 없습니다. 교정지의 `textContent`에는 영향이 없습니다 |
| 원고는 틀과 견본마다 `localStorage`에 남기고, 통째로 바꿀 때는 그 전의 원고를 "지난 원고"에 최근 12벌까지 남긴다. 사람이 쓴 글만 저장한다 | Claude 제안 | 다시 열었을 때 쓰던 원고가 남게 하려는 편의입니다. 한 벌만 남기는 방식은 두 번 고치면 원래 원고를 잃었습니다. 저장이 막히면 메모리에 두고 화면에 알립니다. 자체 검사는 다른 열쇠를 씁니다 |
| 들이기는 한 덩어리로 한다(하나라도 받지 못하면 아무것도 들이지 않는다). 확장자와 첫 줄은 검사기와 같은 규칙으로 본다 | Claude 제안 | 받지 못한 파일 대신 그 자리의 옛 파일이 남아 섞인 원고를 검사하는 일을 막습니다 |
| 지금 도는 작업과 똑같은 작업은 합치고, [그만두기]는 기다리던 작업도 뺀다 | Claude 제안 | 두 번 누르면 기다림이 두 배가 되고, [그만두기] 뒤에 같은 작업이 다시 돌았습니다 |
| 30초 감시 장치의 시험은 설계의 상한 20만 대신 200만으로 한다. "끊긴 뒤 1.5초 안"은 측정으로 적는다 | Claude 제안 | 이 기기(M1)에서 20만 상태는 39.7초에 스스로 끝나 더 빠른 기계에서는 끊기지 않을 수 있습니다. 1.5초는 워커를 새로 띄우는 시간이라 CI 러너의 빠르기에 달렸습니다 |
| CI의 selftest는 ubuntu-24.04, Python 3.13, Playwright 1.59.0(판 고정)의 Chromium으로 돌린다 | Claude 제안 | 설계 8.4절이 "해 보지 않았다"고 남긴 것. 로컬에서는 같은 구동기로 Google Chrome 157에서 28개가 모두 통과했습니다 |

개발 단계의 버전 규칙이 아직 정해지지 않아 끝자리를 올렸습니다.

## 0.1.2 (2026-11-22)

설계 문서 10절의 0단계(견본과 배포 경로)입니다. 평가 주기 밖의 변경이라 근거가 된 평가 보고서는 없습니다. 검사기 `goethe-lang/prototype/goethe.py`는 고치지 않았고, playground 쪽에는 검사 논리를 두지 않았습니다(설계 8.3절).

- 표지 `site/index.html`: 준비 단계의 자리표시를 가제본의 표지로 바꿨습니다. 견본과 실험 페이지로 가는 길이 있습니다.
- 견본 `site/specimen/`: 5장의 한 쪽을 손으로 짠 정적 지면입니다. 판면, 방주, 조판된 lifecycle 표, 행 아래에 편 결과, 판정 줄, 교정지 한 토막을 넣었고, 진술의 글꼴(고정폭과 명조)과 산문 맞춤(양끝맞춤과 왼쪽 맞춤)을 바꿔 가며 견줄 수 있습니다. 본문 글꼴 Noto Serif KR은 이 견본에서만 Google Fonts에서 임시로 받습니다.
- 실험 페이지 `site/lab/`: 검사기 원본을 브라우저의 Pyodide 314.0.8(Python 3.14.2)에서 돌려, 데모 아홉 명령의 표준 출력, 표준 오류, 종료 코드를 네이티브 기대 출력(`expected.json`)과 바이트까지 견줍니다. 모듈 워커 `worker.js`와 격리 실행 층 `runner.py.txt`를 씁니다. 같은 폴더에 측정 페이지 `measure.html`과 그 입력 `measure-inputs.json`이 있습니다.
- 고정폭 글꼴 Goethe Mono: `tools/subset_fonts.py`가 D2Coding 1.4.0 공식 릴리스에서 2,594자만 남기고, 힌팅을 지우고, 이름을 바꿔 woff2 두 벌(Regular 131,176바이트, Bold 141,572바이트)을 만듭니다. 산출물은 `static/fonts/`에, 배포용 사본은 `site/fonts/`에 있습니다. 원 저작권 고지와 예약 글꼴 이름 선언이 든 `OFL.txt`, 출처와 SHA-256과 담은 글자를 적은 `goethe-mono.json`이 함께 있습니다. fontTools와 brotli의 판은 `tools/requirements-fonts.txt`에 고정했습니다. 자세한 것은 [`tools/README.md`](tools/README.md)에 있습니다.
- 엔진 사본 `tools/stage_engine.py`: 검사기 원본을 해시 이름(`site/engine/goethe.8130dc372929.py.txt`)으로 옮기고, 예시 파일(`site/engine/examples.json`), 이름과 해시와 Pyodide의 판(`site/engine/manifest.json`), 데모의 네이티브 기대 출력(`site/lab/expected.json`)을 찍습니다. `--check`는 이 산출물이 지금의 원본에서 만든 것과 같은지만 봅니다. Pyodide의 판 번호는 `press/versions.json` 한 곳에만 적습니다. 1단계에서 `press/build.py`가 이 도구의 일을 넘겨받습니다.
- CI(`.github/workflows/ci.yml`): job `goethe-lang`을 Python 3.9, 3.13, 3.14의 행렬로 돌립니다. 설계 8.4절의 `core`를 이것으로 대신합니다. 두 job의 `runs-on`을 `ubuntu-24.04`로 고정했습니다. `ubuntu-latest`는 이미 ubuntu-26.04로 돌고, 그 이미지용 Python 3.9가 없어 setup-python이 3.9를 찾지 못하기 때문입니다. job `goethe-playground`는 Python 3.9에서 `stage_engine.py --check`를 더 돌립니다.
- 측정 [`docs/measurements/2026-11-22-stage0.md`](docs/measurements/2026-11-22-stage0.md): 0단계 완료 조건 4를 잰 기록입니다. 로컬 서버에서 실험 페이지가 8회 모두 9/9였고, 주문 4개 범위의 check는 Pyodide에서 1.52초, 변이 19개의 questions는 약 24초였습니다. 조판된 lifecycle 표는 글자 폭 582px로 612px 판면에 들고, Goethe Mono의 한글 폭은 반각의 정확히 2배입니다. PR #5의 Vercel 미리보기에서는 Google Chrome 151로 실험 페이지가 워커 2개 모두 9/9였고, 로그인 없는 요청은 `engine/` 아래까지 모두 302였습니다(7절). Firefox, Safari, 휴대 기기, 보이는 탭에서의 빈 캐시 적재는 이 환경에서 재지 못했습니다.

- 설계 문서: CI가 `main`을 `release` 브랜치로 자동으로 옮기는 안을 버리고, 사람이 병합한 `main`을 프로덕션으로 둡니다(8.4절, 9절). 컨벤션의 "병합과 태그는 사람이 한다"와 맞추려는 것입니다. 9절에 실제로 만든 Vercel 설정(Root Directory `goethe-playground`, Output Directory `site`, 보호 범위 All Deployments)과 로그인 없는 요청이 302로 막히는 확인을 적었습니다.

완료 조건 3(로그인하지 않은 요청이 `engine/` 아래 파일에 200을 받지 못함)과 5(CI가 3.9와 3.14에서 통과)는 PR #5에서 확인했고, 조건 2의 Chrome 부분도 확인했습니다. 아직 끝나지 않은 것은 조건 1(사용자가 견본을 보고 13절 3번을 정함)과 조건 2의 Firefox와 Safari 기록입니다.

정한 것과 누가 정했는지입니다. 여섯 가지 모두 Claude 제안입니다. 사용자가 0단계 작업을 통째로 맡겼고, 항목별로 검토하지는 않았습니다.

| 결정 | 누가 | 근거 |
| --- | --- | --- |
| 고정폭 서브셋의 새 글꼴 이름은 `Goethe Mono`(PostScript 이름 `GoetheMono-Regular`, `GoetheMono-Bold`) | Claude 제안 | D2Coding의 예약 글꼴 이름을 서브셋에 쓸 수 없습니다(설계 9절, `tools/README.md`) |
| 서브셋에서 TrueType 힌팅을 지운다 | Claude 제안 | woff2가 절반 아래로 줄고, 이득을 보는 곳은 저해상도 Windows뿐입니다(`tools/README.md`) |
| 담는 글자에 설계 8.2절의 범위 밖인 KS X 1001 1행과 한글 호환 자모를 더한다 | Claude 제안 | 주석의 문장 부호와, 입력 칸에서 한글을 조합하는 동안의 자모입니다(`tools/README.md`) |
| CI의 `runs-on`을 `ubuntu-24.04`로 고정하고, 3.13을 행렬에 남긴다 | Claude 제안 | 위 CI 항목. 3.13은 goethe-lang의 README가 실행을 확인했다고 적은 판입니다 |
| 견본의 본문 글꼴은 Google Fonts에서 임시로 받는다 | Claude 제안 | 10절 0단계의 산출물에는 고정폭 서브셋만 있고, 본문 글꼴을 받아 두는 `tools/fetch_fonts.py`(설계 8.2절)는 아직 없습니다. 견본의 주석은 자체 호스팅을 3단계로 적습니다 |
| `release` 브랜치를 두지 않고 `main`을 프로덕션으로 둔다 | Claude 제안 | 설계 8.4절이 "0단계에서 정한다"고 남긴 것. CI가 브랜치를 자동으로 옮기면 컨벤션의 "병합은 사람이 한다"와 부딪힙니다 |

## 0.1.1 (2026-11-22)

설계 문서 10절의 준비 단계입니다. 평가 주기 밖에서 근거 자료를 보존하고 첫 측정을 더한 변경입니다. 코드는 아직 없습니다.

- 설계의 근거가 된 조사 보고서 8편, 독립 설계안 3편, 합친 초안을 [`docs/research/`](docs/research/)로 옮겼습니다.
- 다시 쓸 만한 실험 자료(격리 실행 층, 브라우저 실험 페이지, 틀의 원형, 잘못된 입력 97종의 생성기 등)를 [`research/`](research/)로 옮겼습니다. 작업 당시의 기록이며 유지하는 코드가 아닙니다.
- 합친 시제품의 `goethe.py`(원본 대비 +693/−338)를 병합하지 않는 보존 브랜치 `prototype/goethe-run-json`에 커밋했습니다. 그 커밋에서 테스트 15개가 통과하고 시연 출력 차이가 0줄입니다.
- AI 왕복의 첫 측정을 [`docs/measurements/2026-11-22-ai-roundtrip.md`](docs/measurements/2026-11-22-ai-roundtrip.md)에 적었습니다. 의뢰문 6개 가운데 check 종료 0은 5개, 지침이 금지한 약화 없이 통과한 것은 4개, 웹의 상태 상한 2만에서는 3개입니다. 주문 접수 변형은 2개 모두 통과해 설계 10절의 "다시 짜는" 기준에는 걸리지 않습니다. 막은 것은 되풀이되는 수신 사건의 횟수를 세는 불변식이 상태를 불리는 문제였고, 보고서 6절의 권고 5개는 선별을 기다립니다.
- 설계 문서: 근거 표기가 가리키던 임시 폴더 경로를 저장소의 새 자리로 바꿨습니다. "세 견본 모두 열린 질문 0개"를 고쳤습니다. 할 일 목록 견본에는 질문이 1개 남습니다.
- Vercel 프로젝트(팀 `another-lang`)가 출력 폴더를 찾을 수 있도록 `site/index.html` 자리표시 한 장을 두었습니다. 0단계에서 실제 표지로 바뀝니다.

## 0.1.0 (2026-11-22)

최초 초안입니다. 모듈을 열고 구현 설계 [`docs/design.md`](docs/design.md)를 더했습니다. 코드는 없습니다. 평가 주기 밖에서 새 모듈을 연 변경이라 근거가 된 평가 보고서는 없습니다.

설계는 조사 여덟 갈래, 브라우저 실측, 서로 다른 관점의 설계안 셋, 그 설계안을 합친 초안에 대한 반박 32건의 검증을 거쳐 썼습니다. 설계가 근거로 든 조사 보고서와 시제품은 아직 저장소에 없고, 준비 단계에서 옮깁니다.

정한 것과 누가 정했는지입니다. "누가"의 표기는 `goethe-lang/docs/decisions.md`의 규약을 따릅니다.

| 결정 | 누가 |
| --- | --- |
| 앱과 모듈의 이름은 `goethe-playground` | 사용자 |
| 화면은 인쇄된 책의 조판처럼 짠다 | 사용자("책 활자 작성 스타일로"). "조판처럼 보인다"는 해석은 Claude 제안이고, 사용자가 기본값으로 받아들임 |
| 설계 문서 13절의 아홉 가지(공개 범위, 순서, 활자, goethe-lang 변경의 범위, "작성법"의 뜻, 연습 글의 자리, AI를 잇는 길, AI의 어휘·범위 초안, 조판 화면의 지위) | Claude 제안. 사용자가 권한 기본값을 일괄로 받아들임(항목별 검토가 아니라 방향에 대한 동의) |
| 배포는 Vercel, 팀은 `another-lang` | Vercel은 Claude 제안, 팀은 사용자 |

설계는 goethe-lang의 평가 보고서(`goethe-lang/docs/reviews/2026-11-22-v0.1.0.md`)를 보지 않고 썼습니다. 보고서와 겹치는 곳은 설계 문서 5절 머리와 13절 머리에 적었습니다. 설계 문서 13절의 5번("작성법"의 뜻)과 8번(AI가 어휘와 범위의 초안을 내도 되는가)은 그 보고서의 결정 #9 번복 권고를 선별한 결과에 따라 다시 정할 수 있습니다.
