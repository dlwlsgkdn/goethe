# 변경 기록: goethe-playground

버전 규칙과 작업 주기는 저장소 최상위의 [`CONVENTIONS.md`](../CONVENTIONS.md)에 있습니다. 최신 버전이 위에 옵니다.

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
