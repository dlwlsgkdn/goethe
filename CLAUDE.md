# Claude를 위한 작업 지침

이 저장소에서 작업하기 전에 [`CONVENTIONS.md`](CONVENTIONS.md)를 읽고 따른다. 요점은 다음과 같다.

- 모든 작업은 언어의 원칙([`goethe-lang/docs/principles.md`](goethe-lang/docs/principles.md))을 지킨다. 대원칙은 "진술은 읽히는 만큼 말하고, 말하는 만큼 읽혀야 한다"이다. 글, 도구, 판정을 바꾸면 그 문서 5절대로 확인하고, 닿는 원칙과 결과를 PR 본문의 "원칙" 칸에 적는다. 고를 것이 둘이면 그 문서 3절의 차례로 고른다. 원칙은 문법이나 의미를 바꿀 허락이 아니다(`goethe-lang/docs/decisions.md`의 결정 368).
- `main`에 직접 올리지 않는다. 브랜치에서 작업하고 PR로 올린다. 병합은 사람이 한다. Claude Code 세션은 사용자가 그 PR의 병합을 승인한 뒤에만 병합한다. 다만 프로젝트 세션이 PR을 검토해 세 조건(아래의 로컬 검사 통과와 로컬 `pr-check` 통과가 본문의 확인 칸에 있음, 그 커밋이 PR의 머리 커밋과 맞음, 본문에 남은 설계 질문이 없음)을 모두 채우면 사용자를 대신해 병합을 승인할 수 있다(`goethe-lang/docs/decisions.md`의 결정 47, 390). 조건을 채우지 못한 PR과, 되돌릴 수 없고 어느 쪽으로도 갈 수 있는 결정이 걸린 PR은 종전대로 사용자가 승인한다. 버전 묶음 PR이 병합되면 그 병합 커밋에 모듈마다 가벼운 태그 `<모듈>/v<버전>`을 다는 일은 Claude Code 세션이 맡는다. 사용자가 그때마다 맡기지 않아도 된다(결정 73).
- PR을 올리기 전에 작업자가 `scripts/check.sh --changed`와 고친 곳을 보는 시험을 돌리고, 결과와 돌리지 않은 것을 PR 본문의 확인 칸에 적는다. `--changed`는 무엇을 고쳐도 단위 시험, playground 빌드의 시험, 브라우저 selftest를 돌리지 않으므로, 더하거나 고친 시험 파일과 고친 코드를 바로 보는 시험 파일을 따로 돌린다. playground의 화면 코드를 바꿨으면 브라우저 selftest도 돌린다. 전체 검사(`--full`)는 PR마다 돌리지 않는다(결정 390). 맥북에서는 `nice`로 우선순위를 낮추고 `-j`에 코어 수의 절반을 준다. Claude Code 세션도 이 규칙을 따른다. Actions에서 PR마다 저절로 도는 것은 변경 조각의 PR 규칙 검사(`changes.yml`)뿐이다(`CONVENTIONS.md`의 "검사"). `changes.yml`이 러너를 받지 못하는 동안에는 PR 규칙 검사의 완료 기준을 로컬의 `pr-check` 통과로 대신한다. `sh scripts/check.sh --changed --pr-body <본문 파일>`의 요약에서 `repo: PR의 규칙(pr-check)`이 통과인 것을 확인 칸에 붙이고, Actions의 실패가 러너를 받지 못한 것이라고 적는다.
- 평가를 맡았으면 시작하기 직전에 `main`을 다시 가져오고, 평가 대상의 버전과 커밋을 보고서 머리에 적는다. 평가하는 동안에는 저장소를 고치지 않고 사본에서 실험한다.
- 평가의 발견 가운데 무엇을 반영할지는 사람이 정한다. 선별되지 않은 발견을 먼저 고치지 않는다.
- 작업 PR은 모듈의 `VERSION`과 `CHANGELOG.md`, 작업 문서의 문서 버전 줄과 변경 기록, 상태 표의 상태 칸을 고치지 않는다. 그 대신 `changes/`에 변경 조각 하나를 더한다(`changes/README.md`). 버전 번호는 병합 뒤의 묶음 PR이 `tools/changes.py bundle`로 매기고, 여러 작업 PR이 한 버전에 묶인다. 묶음은 프로젝트 세션이 정해 지시하고, 병합은 소유자가 승인한다(위의 세 조건을 채운 묶음 PR은 결정 47대로 프로젝트 세션이 승인할 수 있다).
- 반영할 때는 이전 평가의 실험을 다시 돌려 닫힌 발견과 열린 발견을 조각에 적는다.
- 보증이 약해지는 변경은 조각의 `약화:`에 적어 변경 기록에 "약화"로 따로 남긴다.
- Goethe 진술과 구현을 쓸 때는 [`goethe-lang/docs/guide-ai.md`](goethe-lang/docs/guide-ai.md)를 따른다.

2026-11-23부터 이 저장소를 바꾸는 일(코드, 테스트, CI, 문서, 커밋, PR)은 모두 Claude Code 세션이 맡는다. claude.ai 프로젝트 goethe의 세션은 진행 관리, Claude Code 세션의 모니터링, 작업 분배를 맡고 저장소는 읽기만 한다.

Claude Code 세션으로 goethe-lang의 작업(C-xx)이나 goethe-playground의 작업(PG-xx)을 맡았거나, 프로젝트 세션이 넘긴 P 작업의 결과를 저장소에 넣게 되었으면 [`goethe-lang/docs/work/claude-code.md`](goethe-lang/docs/work/claude-code.md)를 읽고, 그 문서 §0의 세션 절차(시작, 작업, 끝, 멈추고 묻는 경우)를 따른다.
