작업: C-18
제목: 어댑터 프로토콜
약화: 없음
상태: C-18 완료

## 모듈: goethe-lang (끝자리)

Python이 아닌 구현을 대조하는 어댑터 프로토콜 `jsonl 2`를 넣었습니다. 소유자가 2026-12-04에 정한 대로 goethe 2의 기록 형식 2판 위에 지었습니다(결정 105). 문법과 의미는 그대로이고, `.py` 구현의 대조와 기존 적합성 사례의 기대 출력도 그대로입니다. 프로토콜의 꼴에서 사람이 골라야 하는 것(요청과 답의 이름과 필드, 2판과 발견 9가 정하지 않은 시간과 방향의 쓰임, 예시 구현의 언어)은 가장 좁은 꼴로 두었고, 그 PR의 남은 질문에 권고안과 함께 적었습니다.

- 프로토콜(`docs/adapter-protocol.md`, `docs/design.md` §11): `test --impl`에 준 파일이 Python이 불러올 확장자(`.py`, `.pyc` 따위)로 끝나지 않으면 검사기가 그 파일을 프로그램으로 띄웁니다(실행 권한과 첫 줄의 `#!`, 인자 없음, 새 임시 폴더에서). 표준 입력으로 요청 한 줄을 보내고 표준 출력에서 답 한 줄을 받습니다. 요청은 `{"v": 2, "op": "reset", "world": {…}}`, `{"v": 2, "op": "handle", "record": <받은 사건의 줄>}`, `{"v": 2, "op": "observe"}`이고, 답은 `{"v": 2, "op": "reset"}`, `{"v": 2, "op": "handle", "records": [<내보낸 사건의 줄>, …]}`, `{"v": 2, "op": "observe", "state": {"<엔티티>.<필드>": {"<인스턴스>": <값>}}}`입니다. 사건의 줄은 기록 형식 2판의 줄입니다(결정 125, 136, 191, 193, 208). 받은 줄은 선언된 값을 모두 싣고, 내보낸 줄의 `seq`는 받은 줄의 `seq`에 잇고 `t`는 받은 줄의 `t`와 같습니다. 그래서 한 세션이 주고받은 줄을 모으면 그대로 `monitor`가 읽는 로그입니다. 어댑터의 표준 오류는 검사기의 표준 오류로 그대로 나갑니다.
- 검사기 쪽 클라이언트(`prototype/goethe_lang/adapter.py`): 판정은 Python 클래스와 같습니다(전수 대조와 무작위 실행, 가장 짧은 반례, 증거를 어댑터 파일의 해시에 묶음, `audit`이 다시 돌림, 시간 제한). 내보낸 줄은 `monitor`가 로그를 읽는 법으로 읽고, 관찰한 값은 꼴까지 견줍니다(수 필드의 `1.0`은 `1`이 아님). 프로토콜을 어긴 답은 그 걸음의 불일치(`test-mismatch`의 새 조각 `protocol`)이고, 띄우지 못하거나 첫 `reset`에 프로토콜대로 답하지 못하면 `impl-load`(새 조각 `exec`), 답하지 않으면 `impl-timeout`입니다. 검사기가 담지 못하는 답(너무 깊게 중첩된 JSON, 짝 없는 서로게이트)도 프로토콜 어김이고, 시나리오의 첫 사건을 넣기 전의 `reset`에서 끝난 어댑터는 그렇게 적습니다(새 조각 `exited-reset`). 검사기는 그 프로세스를 다 쓰면 표준 입력을 닫고 1초까지 기다린 뒤 끝내고, 끝낼 때는 어댑터가 띄운 프로세스도 함께 끝냅니다(POSIX에서는 새 프로세스 그룹으로 띄움). 새 진단 코드는 없어 `guide-ai.md` §8의 표는 그대로입니다.
- 어댑터 적합성 키트(`tools/adapter_kit.py <기능> <어댑터> [--world <범위>]`): 진술과 같은 일을 하는지가 아니라 프로토콜을 지키는지를 여섯 항목(띄우기와 `reset`, `observe`의 꼴, `handle`의 꼴, `seq`의 이음, `reset` 뒤 같은 답, 끝내기)으로 봅니다. 관찰의 꼴은 처음 관찰과 걸음마다의 관찰에서 모두 봅니다. `goethe.py test`가 Python 클래스로 불러올 파일(`.py`, `.pyc` 따위)은 어댑터로 보지 않고 종료 코드 2로 알립니다. 진술과 같은 일을 하는지는 `goethe.py test`가 봅니다.
- Python이 아닌 예시 구현: `adapters/cart_quantity.js`(Node.js, 표준 라이브러리만. 범위 파일에 적지 않은 수량은 0으로 둠). 장바구니 수량(`docs/proposals/goethe-2-examples/basket/`)을 구현하고, `tests/fixtures/c44/impl/cart_impl.py`와 같은 120030건의 대조와 키트를 통과합니다.
- 시험: `tests/test_c18_adapter.py`(34개. Node.js가 없으면 둘은 건너뜀)와 적합성 사례 `c18-*` 여섯(고정 자료 `tests/fixtures/c18/`). 기존 사례의 기대 출력은 다시 찍지 않았습니다.
- 문서: `docs/guide-ai.md` §7의 첫 단락과 §10의 "다른 언어의 구현"(줄 수는 그대로), `docs/design.md` §11의 마지막 항목, `README.md`의 구현 접점 단락, 최상위 `README.md`의 "지금 되는 것과 되지 않는 것", 제안 문서의 5절·17.2의 할 일 9·17.6의 C-18 항목, 언어 안내서 부록 라(`docs/language/appendix-d-limits.md`) 1절 표의 어댑터 두 행(이제 있는 프로토콜의 행을 빼고 "다른 언어의 구현"에 합침), `tests/README.md`의 그 절.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-18에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 견본의 종료 코드는 그대로입니다.

- 검사기 패키지에 `adapter.py`가 더해지고 `__init__.py`, `impl.py`, `registry.py`가 바뀌어, 엔진 사본 넷(`engine/goethe_lang/*.py.txt`. 셋은 해시 이름이 바뀌고 하나는 새로)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다. 책의 워커는 프로세스를 띄우지 못하므로 어댑터를 쓰지 않고, `impl.py`가 그 모듈을 불러올 뿐입니다.
- 원고 `guide-ai.md`의 §7 첫 단락과 §10의 한 항목이 바뀌어 `guide-ai.html`과 청탁서에 싣는 전문 `engine/brief.json`이 바뀌었습니다. 줄 수는 그대로입니다.
- 언어 안내서 부록 라(`appendix-d-limits.md`) 1절 표의 어댑터 두 행이 한 행이 되어 `language/appendix-d-limits.html`이 바뀌었습니다.

## 문서: goethe-lang/docs/work/claude-code.md

§5.3에 C-18의 맡는 파일의 행을 더했다.
