작업: PG-16 (PG-16a)
제목: Goethe 언어 안내서의 원고와 그 시험
약화: 없음

## 모듈: goethe-lang (끝자리)

처음 보는 사람이 첫 장부터 읽어 Goethe 코어를 쓰고 읽게 되는 언어 안내서의 원고를 새로 썼다. 사람이 읽는 글이라 존댓말이고, 장마다 산문으로 개념을 설명한 뒤 예를 보이고 정확한 규칙을 적는다.

- `docs/language/`: 차례(`README.md`), 머리말, 1~14장(시작하기, 어휘, 범위, 기능 파일의 구조, 생애 주기 표, 조건식, 불변식, 기한과 타이머, 가정, 위임과 관할 밖과 policy, 예시와 판별 질문, 증거와 장부, 진술을 고칠 때, 흔한 실수와 오류 메시지 읽는 법), 부록 다섯(문법 요약, 예약된 낱말, 명령과 선택과 종료 코드, 지금 없는 것과 검사기가 보지 않는 것, 해 볼 것의 답).
- 관통하는 예는 동네 나눔 창고의 꾸러미 신청(`Pantry` 어휘, `ShareBasket` 기능)이다. 장마다 그 장까지 지은 어휘, 범위, 기능 파일과 12장의 구현과 운영 기록이 `docs/language/examples/ch01/`~`ch13/`에 있다. `prototype/`의 예시 파일은 고치지 않았다.
- 새 시험 `tests/language_guide.py`(`python3 -m tests.language_guide`): 원고의 상자 202개마다 `docs/language/examples/manifest.json`의 항목이 짝을 이루고, 완결된 파일은 예시 파일과 글자까지 같은지, 토막은 예시 파일에 넣어 `check`를 돌린 결과가 상자 뒤의 `검사:` 문단(종료 코드와 인용한 메시지)과 같은지, 셸 세션은 명령의 출력과 종료 코드가 원고와 같은지 본다. 예시 폴더마다의 `check`, 부록 나·다가 검사기의 목록(절 이름, 증거의 낱말, 명령과 선택)을 싣는지, 채택되지 않은 문법 제안의 구문이 읽지 못한다는 예로만 나오는지, goethe-playground의 조판기(`press/markdown.py`)가 장마다 읽는지도 본다. 그 시험의 시험은 `tests/test_language_guide.py`다.
- 저장소 최상위의 `scripts/check.py`에 빠른 검사 `lang-guide`를 더했다. `CONVENTIONS.md`의 빠른 검사 목록과 `README.md`의 모듈 구성, `tests/README.md`에 한 줄씩 적었다.
- 문법 치트북(`docs/cheatsheet.md`)은 고치지 않았고 안내서가 빠른 참조로 가리킨다. `guide-human.md`와 `guide-ai.md`의 내용은 되풀이하지 않고 가리킨다.
