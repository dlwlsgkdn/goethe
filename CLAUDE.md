# Claude를 위한 작업 지침

이 저장소에서 작업하기 전에 [`CONVENTIONS.md`](CONVENTIONS.md)를 읽고 따른다. 요점은 다음과 같다.

- `main`에 직접 올리지 않는다. 브랜치에서 작업하고 PR로 올린다. 병합과 태그는 사람이 한다. Claude Code 세션은 사용자가 그 PR의 병합을 승인한 뒤에만 병합한다.
- 평가를 맡았으면 시작하기 직전에 `main`을 다시 가져오고, 평가 대상의 버전과 커밋을 보고서 머리에 적는다. 평가하는 동안에는 저장소를 고치지 않고 사본에서 실험한다.
- 평가의 발견 가운데 무엇을 반영할지는 사람이 정한다. 선별되지 않은 발견을 먼저 고치지 않는다.
- 반영할 때는 모듈의 `VERSION`과 `CHANGELOG.md`를 함께 고친다. 이전 평가의 실험을 다시 돌려 닫힌 발견과 열린 발견을 변경 기록에 적는다.
- 보증이 약해지는 변경은 변경 기록에 "약화"로 따로 적는다.
- Goethe 진술과 구현을 쓸 때는 [`goethe-lang/docs/guide-ai.md`](goethe-lang/docs/guide-ai.md)를 따른다.

2026-11-23부터 이 저장소를 바꾸는 일(코드, 테스트, CI, 문서, 커밋, PR)은 모두 Claude Code 세션이 맡는다. claude.ai 프로젝트 goethe의 세션은 진행 관리, Claude Code 세션의 모니터링, 작업 분배를 맡고 저장소는 읽기만 한다.

Claude Code 세션으로 goethe-lang의 작업(C-xx)이나 goethe-playground의 작업(PG-xx)을 맡았거나, 프로젝트 세션이 넘긴 P 작업의 결과를 저장소에 넣게 되었으면 [`goethe-lang/docs/work/claude-code.md`](goethe-lang/docs/work/claude-code.md)를 읽고, 그 문서 §0의 세션 절차(시작, 작업, 끝, 멈추고 묻는 경우)를 따른다.
