작업: 없음(프로젝트 세션이 지시한 playground 문서 작업)
제목: playground README를 2단계 뒤의 상태에 맞춤
약화: 없음

## 모듈: goethe-playground (끝자리)

`README.md`의 "상태" 줄과 "다음 단계"가 1단계(작업실 0)를 마친 때의 글 그대로여서, PG-03과 PG-04가 병합되어 2단계의 작업이 끝난 지금의 상태에 맞췄습니다. 내용은 이 모듈의 `CHANGELOG.md`(0.1.8, 0.1.9), 코드(`static/workshop.js`, `press/build.py`, `goethe-lang/prototype/goethe_lang/`의 `diff.py`와 `result.py`), 두 작업 문서(`claude-code.md` §5.2와 PG 절, `project-session.md`의 P-19·P-20), `CONVENTIONS.md`의 "검사", PR #36의 본문에서 확인한 것만 적었습니다. `static/`, `frames/`, `press/`는 고치지 않았고, 빌드는 `README.md`를 읽지 않으므로 `site/`도 그대로입니다.

- **상태**: "검사기 `goethe.py`는 고치지 않았습니다"를 지우고, 2단계의 작업이 모두 병합되었다는 것(작업실이 `goethe.run`과 `goethe.render`로 돎, 틀 넷의 견본이 제 엔티티 이름으로 씀, 검사기 쪽은 goethe-lang의 C-03·C-06·C-21)과, 0·1단계의 사람 몫 조건과 2단계 동작 변경의 결정이 남아 3단계부터 그 판단을 기다린다는 것을 적었습니다.
- **무엇을 만드나요**: 브라우저에서 도는 검사기를 `goethe.py`와 패키지 `goethe_lang/`의 원본으로 고쳐 적었습니다.
- **작업실 0에서 할 수 있는 것**: PG-03이 더한 틀린 자리의 선택과 [그 줄로](찍은 판에서), 질문 뽑기의 "변이 n / N" 진행, `오류:` 줄의 자리 머리(C-20 발견 13), 메시지 없는 예외의 종료 코드 3과 조판자 주를 더했습니다. 시간을 탭이 보이는 동안만 센다는 것, 질문 뽑기가 30초 상한이 아니라 진전 없는 30초에 끊긴다는 것, 엔진을 받는 동안의 90초를 적었습니다.
- **아직 되지 않는 것**(새 절): 책, 작업실 본판(조판된 진술, 질문에 답해 예시로 남기기, 쇄 사이의 약화), check·questions·diff 밖의 명령, 어휘나 범위를 바꾼 원고의 diff(작업실은 두 판을 지금의 어휘와 범위로 돌리고 어휘나 범위가 바뀌면 단추를 끔. 꺼진 단추의 까닭 글은 PR #36 전의 diff를 설명함), 정한 활자, 공개입니다.
- **다음 단계**: "2단계는 C-03·C-06·C-21 뒤에 열립니다"를 지우고, 3단계부터의 PG-05~PG-09가 소유자의 P-19(할 일 넷)와 단계마다의 P-20을, 공개 준비 PG-10이 P-04·P-13·P-20을 기다린다고 적었습니다.
- **문서 표, 로컬 명령, 배포**: `docs/measurements/`에 2단계의 두 기록을 더했습니다. `tools/`의 selftest가 Actions의 주 1회 예약과 손으로 시작할 때, 로컬에서는 Playwright가 있을 때 `scripts/check.sh --full`에서 돈다고 적었습니다. `site/lab/expected.json`은 빌드가 찍는다고 적었습니다. `site/`를 다시 찍는 때에 패키지, `guide-ai.md`, `goethe-lang/tests/fixtures/`의 견본을 더했습니다. `build.py --check`의 주석을 "CI 가 돌리는 것"에서 "scripts/check.sh 가 돌리는 것"으로 고쳤고, 배포 절에 그 검사가 PR과 `main` 푸시에서 저절로 돌지 않는다는 것을 적었습니다(0.1.8의 "CI 축소"가 미룬 문장 가운데 이 파일의 것).
