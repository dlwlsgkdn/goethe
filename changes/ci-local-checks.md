작업: 없음(CI 축소)
제목: GitHub Actions 에 PR 규칙 검사와 주 1회 selftest 만 남기고 나머지 검사를 로컬 scripts/check.sh 로 옮김
약화: PR마다 깨끗한 러너에서 돌던 검사(회귀 테스트, 시연, 적합성 묶음, 단위 시험, press, 판 행렬)와 main 병합 뒤의 재검사를 껐습니다. 이제 작업자가 로컬에서 scripts/check.sh --full 을 돌리고 요약을 PR 본문에 붙이는 자기 보고에 기대며, 판이 빠지거나 요약이 낡아도 기계가 막지 않습니다. PR마다 막던 Chromium selftest 는 주 1회 예약으로 줄었습니다

## 모듈: goethe-lang (끝자리)

GitHub Actions 의 검사를 소유자가 정한 둘만 남기고 줄이고, 나머지를 작업자의 로컬에서 한 번에 돌리는 스크립트로 옮긴 변경입니다. 평가 주기 밖의 변경이며 소유자가 2026-11-23에 정했습니다. 이번 달 Actions 사용량이 무료 2,000분 가운데 1,857분이었고 거의 모두 11/22~23 이틀에 썼습니다. 검사 워크플로가 PR 푸시와 `main` 병합마다 4~10분씩 돌았고, `main` 병합 때는 10분 제한에 걸려 취소되기도 했습니다(실행 115, 119). 남길 것 둘은 소유자가 정했고, 스크립트의 꼴과 빠른 검사·전체 검사의 경계, 다시 켤 조건의 목록은 Claude의 제안입니다. 검사기, 예시, 시험 코드, 기대 출력은 바꾸지 않았습니다.

- **Actions 에 남긴 것.** (1) `changes.yml`의 PR 규칙 검사(`tools/changes.py pr-check`와 스크립트의 시험, 조각의 꼴, `pending`)는 그대로 `pull_request`(opened, synchronize, reopened, edited)에서 저절로 돕니다. PR 본문을 읽고 본문을 고칠 때마다 다시 돌아야 해서 로컬로 대신할 수 없고, 코드를 쓴 세션이 아닌 쪽이 규칙을 확인하는 유일한 장치입니다. `main` 푸시의 트리거는 껐고, 같은 PR의 앞 실행을 취소하는 `concurrency`를 두었습니다. (2) `ci.yml`의 브라우저 selftest 는 주 1회 `schedule`(chromium, firefox, webkit)과 `workflow_dispatch`로만 돕니다. 커밋 없이 바뀌는 Pyodide, CDN, 브라우저를 잡는 것이 이것뿐이고(goethe-playground 설계 8.4절), 클라우드의 Claude Code 세션은 `cdn.jsdelivr.net`이 막혀 돌리지 못합니다.
- **약화.** 로컬로 옮긴 검사(회귀 테스트, 시연 재현, 적합성 묶음, 문서 출력 검사, §8 표의 일치, 단위 시험의 조각과 빠짐 검사, `VERSION`과 `CHANGELOG.md`의 일치, 그리고 Python 3.9·3.13·3.14 의 행렬)가 PR에서 저절로 돌지 않습니다. 옛 CI 는 PR을 `main`에 합친 결과를 봤고, `main`에 병합한 뒤에도 다시 돌았습니다. 이제 PR을 올리기 전에 작업자가 `scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙입니다. Claude Code 세션도 따릅니다. 요약을 붙이지 않거나 다른 커밋의 요약을 붙이거나 판이 빠진 채 돌려도 기계가 막지 않습니다. 다시 켤 조건은 최상위 `CONVENTIONS.md`의 "검사"에 있습니다(협업자가 생길 때, 저장소를 공개할 때, Actions 의 분이 넉넉해질 때, 통과라고 보고된 PR이 깨진 채 들어온 것이 발견될 때, 브랜치 보호를 걸 때).
- **로컬 검사.** 최상위 `scripts/check.sh`(표준 셸)가 `scripts/check.py`(Python 3.9 표준 라이브러리)를 부릅니다. 빠른 검사(기본)는 단위 시험을 뺀 goethe-lang 의 검사와 두 모듈의 일치 검사, 변경 조각의 검사를 돌리고, 전체 검사(`--full`)는 단위 시험, playground 빌드의 시험, selftest 와 판 행렬을 더합니다. 처음에 작업 트리를 한 번 떠 두고 검사마다 그 사본을 따로 만들어 동시에 돌립니다(검사기가 진술 옆에 쓰는 `.goethe-evidence.json`이 서로 섞이지 않게). 실패가 있으면 1, 명령줄이나 환경의 문제는 2 로 끝납니다. 요약의 첫 줄에 인자와 커밋, 커밋하지 않은 변경이 있었는지가 찍히고, HEAD 가 `origin/main`을 포함하지 않으면 "주의"가 찍힙니다. `--strict`는 건너뜀, 커밋하지 않은 변경, `origin/main`을 포함하지 않는 HEAD 를 실패로 셉니다. `--changed`는 바뀐 모듈의 검사만 돌립니다. 시험은 `scripts/test_check.py`에 있습니다.
- **단위 시험의 조각.** PR #28 이 CI 의 행렬로 나눈 조각 넷(`c21-bad-inputs`, `c21-cases`, `no-bypass`, `rest`)과 빠짐·겹침의 검사(`.github/scripts/unit_shards.py`)를 `scripts/unit_shards.py`로 옮겨, 로컬에서 조각을 프로세스 여럿으로 동시에 돌리는 데 씁니다. 판마다 조각들이 돌린 시험을 합쳐 그 판의 `discover`가 찾는 시험과 같고 어느 시험도 두 번 돌지 않았는지 봅니다. `ci.yml`의 `goethe-lang-unit` 행렬과 `goethe-lang-unit-coverage` 작업은 걷어 냈습니다. 행렬은 작업 하나마다 준비 시간이 들어 과금 분을 오히려 늘립니다. 시험 코드는 그대로이고, 손으로 돌리는 `python3 -m unittest discover -s tests -t .`도 그대로입니다. 쓰는 법과 잰 시간은 `tests/README.md`의 "단위 시험을 조각으로 나눠 돌림"에 있습니다.
- **워크플로.** `ci.yml`의 `check` 작업이 옛 goethe-lang 과 press 작업을 대신해 같은 `scripts/check.sh --full`을 판마다 돌리고, 손으로 시작할 때와 `bundle.yml`이 묶음 브랜치에서 부를 때만 돕니다. `ci.yml`의 `pull_request`와 `push` 트리거는 껐습니다. 두 워크플로에 `concurrency`(앞 실행 취소)와 짧은 `timeout-minutes`를 두었습니다. `bundle.yml`은 그대로이고, 끝에서 부르는 `ci.yml`과 `changes.yml`이 바뀐 모양에서도 입력 없이 기본값으로 돕니다. CI 에서만 하던 일 가운데 저장소에 쓰는 것은 버전 묶음뿐이고, 묶음은 이미 Claude Code 세션이 `tools/changes.py bundle`을 로컬에서 돌려 여는 것이 기본 경로입니다. 배포는 Vercel 의 GitHub 연동이 `main`을 그대로 내보내므로 Actions 와 상관없습니다.
- **훅.** 선택형 git 훅 `.githooks/pre-push`가 빠른 검사를 PR 규칙만 빼고 돌립니다. `git config core.hooksPath .githooks`로 켭니다(최상위 `README.md`).
- **변경 조각의 스크립트.** `tools/changes.py bundle`이 쓰는 묶음 PR 본문이 "CI 의 `pr-check`" 대신 PR 규칙 검사(`changes.yml`과 `scripts/check.sh`)를 말하게 하고, 요약을 붙일 "확인" 절을 더했습니다.
- **규칙 문서.** 최상위 `CONVENTIONS.md`에 "검사" 절을 더하고, "PR마다 Actions 가 확인한다"는 문장을 위 규칙으로 바꿨습니다. `CLAUDE.md`, `.github/pull_request_template.md`의 확인 칸, `changes/README.md`, 최상위와 이 모듈의 `README.md`, `tools/diagnostics_table.py`의 머리글도 맞췄습니다. 최상위 `README.md`가 적던 적합성 사례의 수(21개)를 지금의 수(128개)로 고쳤습니다.

## 모듈: goethe-playground (끝자리)

GitHub Actions 의 검사를 줄이고 로컬 검사 `scripts/check.sh`로 옮긴 변경(goethe-lang 의 같은 항목)이 이 모듈의 검사도 옮깁니다. 이 모듈의 파일은 고치지 않았습니다.

- **약화.** PR마다 돌던 press 검사(빌드의 시험, 커밋된 `site/`와 원본의 일치, Python 3.9·3.14)가 PR에서 저절로 돌지 않고, 병합 전 작업자의 `scripts/check.sh --full`에 기댑니다. `main`이 곧 배포되는 판이라(설계 9절) `build.py --check`를 통과한 커밋만 배포된다는 것도 그렇습니다. PR마다 막던 Chromium selftest 는 주 1회 예약(Firefox, WebKit 과 함께)과 손으로 시작할 때로 줄었습니다.
- **로컬에서.** 빠른 검사가 `site/`의 일치와 `VERSION`의 일치를, 전체 검사가 빌드의 시험(3.9·3.14)과 selftest 를 돌립니다. selftest 는 Playwright 가 깔린 Python 이 있을 때만 돌고(`--selftest-python`), 없으면 요약에 "건너뜀"으로 남습니다. Chromium 밖의 브라우저(`--browser firefox`)는 실패해도 경고로만 셉니다.
- **미룬 것.** 이 모듈의 문서(`README.md`, `tools/README.md`, `docs/design.md` 8.4절·9절, `tools/selftest_browser.py`의 머리글, `static/selftest.html`의 주석)에 남은 "CI 가 PR마다 press 와 selftest 를 돌린다"는 문장은, selftest 를 고치는 다른 작업과 부딪히지 않게 다음 PG 작업에서 맞춥니다.

## 문서: goethe-lang/docs/work/claude-code.md

GitHub Actions의 검사를 소유자가 정한 둘(PR마다의 변경 조각 규칙 검사, 주 1회의 브라우저 selftest)만 남기고 나머지를 로컬의 `scripts/check.sh`로 옮긴 것을 반영했다(작업 번호 없음, CI 축소). 소유자가 정했고(2026-11-23), 스크립트의 꼴은 Claude 제안이다.
- §0.1의 2에서 기준선을 `sh scripts/check.sh`(빠른 검사) 하나로 돌리게 했다. PG 작업은 `--full --module goethe-playground`로 빌드의 시험도 돌린다.
- §0.3의 6에서 PR 규칙은 PR마다 `changes.yml`이 저절로, 로컬에서는 `scripts/check.sh`가 확인한다고 적고, 조각이 필요 없는 PR은 로컬에서 본문을 `--pr-body`로 준다고 적었다. PR을 올리기 전에 작업자가 `scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙인다는 것, Claude Code 세션도 이 규칙을 따른다는 것, 건너뜀이 있으면 그 사정을 적는다는 것, Actions에서 저절로 도는 것은 둘뿐이고 소유자가 청하지 않으면 워크플로를 손으로 돌리지 않는다는 것을 더했다. §0.3의 7에서 "CI 통과"를 "검사 통과"로 고쳤다.
- §0.4에 `scripts/check.sh --full`이 작업 밖에서 실패하는 경우를 더했다.
- §1.4의 구조에 `scripts/`와 `.githooks/pre-push`를 더하고 두 워크플로가 언제 도는지 고쳤다. 그 아래에 로컬 검사가 돌리는 것, 워크플로와 훅, PR 템플릿의 확인 칸을 다시 적었다.
- §2의 1에서 Python 3.9·3.13·3.14의 행렬을 `scripts/check.sh --full`이 `PATH`에서 찾은 판으로 돌린다고 고쳤다.
- §5.3에 CI 축소의 행을 더하고, C-01, C-03, PG 작업의 행에서 `ci.yml`의 작업을 `scripts/check.py`의 검사로 바꿨다. 여럿이 함께 고치는 파일의 규칙에 `scripts/check.py`의 검사 목록을 더했다.
- §5.6의 4에서 묶음 PR을 알아보는 것을 PR 규칙 검사로 고치고, 묶음 브랜치에서 `scripts/check.sh --full`을 돌려 요약을 붙인다고 적었다.

## 문서: goethe-lang/docs/work/project-session.md

GitHub Actions의 검사를 줄이고 로컬 검사 `scripts/check.sh`로 옮긴 소유자의 결정(2026-11-23)에 맞췄다. 프로젝트 세션은 PR의 무거운 검사를 Actions의 결과가 아니라 PR 본문에 붙은 요약으로 본다. PR 규칙 검사(`changes.yml`)는 그대로 PR마다 Actions에서 돈다.
- 1.1절에서 "PR마다 도는 CI"를 로컬 검사 `scripts/check.sh`로 고치고, PR을 올리기 전에 작업자가 `scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙인다고 적었다(`CONVENTIONS.md`의 "검사").
- 2.1절에 같은 규칙과, Claude Code 세션도 이 규칙을 따르며 프로젝트 세션은 검사를 돌리지 않고 R-1에서 요약을 본다는 것을 더했다.
- R-1에 요약을 보는 법을 더했다. 첫 줄이 `--full`만 주고 돌린 것인지, 찍힌 커밋이 PR의 머리 커밋과 같고 "커밋하지 않은 변경"과 "주의"가 없는지, 실패가 없는지, "건너뜀"의 사정이 본문에 적혔는지 본다. 요약이 없거나 낡았으면 Claude Code 세션에 다시 돌려 붙이게 한다.
- 6.1절 0단계의 넘어갈 조건 "적합성 묶음과 CI가 돈다"를 "적합성 묶음과 검사(`scripts/check.sh`)가 돈다"로 고쳤다.
