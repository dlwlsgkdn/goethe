작업: 없음(CI 축소)
제목: GitHub Actions 의 자동 검사를 끄고 로컬 검사 scripts/check.sh 로 옮김
약화: PR마다 깨끗한 러너에서 돌던 검사(ci.yml, changes.yml)를 껐습니다. 이제 작업자가 로컬에서 scripts/check.sh --full 을 돌리고 요약을 PR 본문에 붙이는 자기 보고에 기대며, 판이 빠지거나 요약이 낡아도 기계가 막지 않습니다. 주 1회의 Firefox·WebKit selftest 기록도 멈췄습니다

## 모듈: goethe-lang (끝자리)

GitHub Actions 의 자동 검사를 끄고, 같은 검사를 작업자의 로컬에서 한 번에 돌리는 스크립트로 옮긴 변경입니다. 평가 주기 밖의 변경이며 소유자가 2026-11-23에 정했습니다. 이번 달 Actions 사용량이 무료 2,000분 가운데 1,857분이었고 거의 모두 11/22~23 이틀에 썼습니다. 검사 워크플로가 PR 푸시와 `main` 병합마다 4~10분씩 돌았고, `main` 병합 때는 10분 제한에 걸려 취소되기도 했습니다(실행 115, 119). 스크립트의 꼴과 빠른 검사·전체 검사의 경계, 다시 켤 조건의 목록은 Claude의 제안입니다. 검사기, 예시, 시험 코드, 기대 출력은 바꾸지 않았습니다.

- **약화.** PR마다 깨끗한 러너에서 돌던 검사(회귀 테스트, 시연 재현, 적합성 묶음, 문서 출력 검사, §8 표의 일치, 단위 시험, `VERSION`과 `CHANGELOG.md`의 일치, 그리고 Python 3.9·3.13·3.14 의 행렬)가 자동으로 돌지 않습니다. 이제 PR을 올리기 전에 작업자가 `scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙입니다. Claude Code 세션도 따릅니다. 요약을 붙이지 않거나 다른 커밋의 요약을 붙이거나 판이 빠진 채 돌려도 기계가 막지 않습니다. 다시 켤 조건은 최상위 `CONVENTIONS.md`의 "검사"에 있습니다(협업자가 생길 때, 저장소를 공개할 때, Actions 의 분이 넉넉해질 때, 통과라고 보고된 PR이 깨진 채 들어온 것이 발견될 때, 브랜치 보호를 걸 때).
- **로컬 검사.** 최상위 `scripts/check.sh`(표준 셸)가 `scripts/check.py`(Python 3.9 표준 라이브러리)를 부릅니다. 빠른 검사(기본)는 단위 시험을 뺀 goethe-lang 의 검사와 두 모듈의 일치 검사, 변경 조각의 검사를 돌고, 전체 검사(`--full`)는 단위 시험과 판 행렬을 더합니다. 검사마다 작업 트리의 사본을 따로 만들어 동시에 돌립니다(검사기가 진술 옆에 쓰는 `.goethe-evidence.json`이 서로 섞이지 않게). 실패가 있으면 1 로 끝납니다. `--changed`는 바뀐 모듈의 검사만 돕니다.
- **단위 시험의 조각.** PR #28(닫음)이 CI 의 행렬로 나누려던 조각 넷(`c21-bad-inputs`, `c21-cases`, `no-bypass`, `rest`)과 빠짐·겹침의 검사를 `scripts/unit_shards.py`로 가져와, 로컬에서 조각을 프로세스 여럿으로 동시에 돌리는 데 씁니다. 판마다 조각들이 돌린 시험을 합쳐 `discover`가 찾는 시험과 같고 어느 시험도 두 번 돌지 않았는지 봅니다. 시험 코드는 그대로이고, 손으로 돌리는 `python3 -m unittest discover -s tests -t .`도 그대로입니다. 쓰는 법과 잰 시간은 `tests/README.md`의 "단위 시험을 조각으로 나눠 돌림"에 있습니다.
- **워크플로.** `ci.yml`과 `changes.yml`의 `pull_request`, `push`, `schedule` 트리거를 껐고 파일은 남겨 `workflow_dispatch`로만 돕니다. `ci.yml`은 같은 `scripts/check.sh --full`을 판마다 돌고, 둘 다 `concurrency`(같은 브랜치의 앞 실행을 취소)와 짧은 `timeout-minutes`를 둡니다. 수동 워크플로 `bundle.yml`은 끝에서 `ci.yml`과 `changes.yml`을 부르던 것을 뺐습니다. CI 에서만 하던 일 가운데 저장소에 쓰는 것은 버전 묶음뿐이고, 묶음은 이미 Claude Code 세션이 `tools/changes.py bundle`을 로컬에서 돌려 여는 것이 기본 경로입니다. 배포는 Vercel 의 GitHub 연동이 `main`을 그대로 내보내므로 Actions 와 상관없습니다.
- **훅.** 선택형 git 훅 `.githooks/pre-push`가 빠른 검사를 돌립니다. `git config core.hooksPath .githooks`로 켭니다(최상위 `README.md`).
- **규칙 문서.** 최상위 `CONVENTIONS.md`에 "검사" 절을 더하고, "PR마다 Actions 가 확인한다"는 문장을 위 규칙으로 바꿨습니다. `CLAUDE.md`, `.github/pull_request_template.md`의 확인 칸, `changes/README.md`, 최상위와 goethe-lang 의 `README.md`도 맞췄습니다.

## 모듈: goethe-playground (끝자리)

GitHub Actions 의 자동 검사를 끄고 로컬 검사 `scripts/check.sh`로 옮긴 변경(goethe-lang 의 같은 항목)이 이 모듈의 검사도 옮깁니다. 이 모듈의 파일은 문서만 고쳤습니다.

- **약화.** PR마다 돌던 press 검사(빌드의 시험, 커밋된 `site/`와 원본의 일치, Python 3.9·3.14)와 Chromium selftest, 주 1회의 Firefox·WebKit selftest 기록이 자동으로 돌지 않습니다. `main`이 곧 배포되는 판이라(설계 9절) `build.py --check`를 통과한 커밋만 배포된다는 것도 이제 병합 전 작업자의 `scripts/check.sh --full`에 기댑니다.
- **로컬에서.** 빠른 검사가 `site/`의 일치와 `VERSION`의 일치를, 전체 검사가 빌드의 시험(3.9·3.14)과 selftest 를 돕니다. selftest 는 Playwright 가 깔린 Python 이 있을 때만 돌고(`--selftest-python`), 없으면 요약에 "건너뜀"으로 남습니다. Chromium 밖의 브라우저(`--browser firefox`)는 실패해도 경고로만 셉니다.
- **문서.** `README.md`, `tools/README.md`, `docs/design.md` 8.4절과 9절에서 CI 가 PR마다 돈다고 적은 곳을 로컬 검사로 고쳤습니다.
