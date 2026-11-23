# goethe-playground

Goethe의 작성법을 익히고 프로토타이핑을 해 볼 수 있는 웹 앱입니다. 화면은 인쇄된 책의 조판처럼 짭니다.

> **상태**: 설계 문서 10절의 1단계(작업실 0)를 마쳤고, 소유자가 직접 써 보는 일(완료 조건 7)이 남았습니다. 작업실은 조판 없이 원문 입력 셋과 교정지만 있는 가장 얇은 조각입니다. 책은 아직 없습니다. 검사기 `goethe.py`는 고치지 않았습니다.

## 무엇을 만드나요

서버 없는 정적 웹사이트 하나에 지면이 둘입니다.

- **작업실**: 어휘, 범위, 기능 세 파일을 넣으면 브라우저 안에서 검사기(`goethe-lang/prototype/goethe.py` 원본)가 돌아 결과를 보여 줍니다. 프로토타이핑을 하는 곳입니다.
- **책**: 사람용 안내서(`goethe-lang/docs/guide-human.md`)를 원고로 삼아 조판한 《Goethe 읽는 법》입니다. 원고의 예시와 연습을 그 자리에서 고쳐 볼 수 있습니다.

검사기는 다른 언어로 옮기지 않고 브라우저의 Pyodide에서 원본 그대로 돌립니다.

## 작업실 0에서 할 수 있는 것

- 틀 넷(주문 접수 변형, 상태 기계, 수량 예약, 속성으로 가르는 예약) 가운데 하나의 견본에서 시작해 어휘, 범위, 기능을 고칩니다. 틀 카드에는 그 틀에서 쓸 수 있는 것과 쓸 수 없는 것이, 빌드가 검사기를 실제로 돌려 얻은 메시지와 함께 있습니다. [넣어 보기]로 그 입력을 원고에 넣어 볼 수 있습니다.
- [찍기](⌘↵ 또는 Ctrl↵)를 누르면 check가 돌고, 통과하면 questions까지 이어집니다(예상 시간이 3초를 넘으면 [질문 뽑기]로 남깁니다). 교정지에는 검사기의 출력이 글자 그대로 실리고, 직전에 찍은 판과 달라진 줄에 세로줄이 그어집니다.
- [직전 판과 견주기]는 직전 판과 지금 원고 사이의 의미 diff를 냅니다. 어휘나 범위가 바뀌었으면 내지 않습니다.
- 파일 세 개를 끌어다 놓거나 [파일 들이기]로 고르면 검사기와 같은 규칙(소문자 확장자, 첫 줄의 `vocabulary`와 `feature`)으로 가려 넣습니다. UTF-8만 받고, 하나라도 받지 못하면 아무것도 들이지 않습니다. [원고 내려받기]는 세 파일을 zip 하나로 내려받고, 들인 파일을 고치지 않았으면 바이트까지 같습니다.
- 원고는 틀과 견본마다 이 브라우저에 남습니다. 사람이 쓴 글만 저장하고, 원고를 통째로 바꿀 때(넣어 본 입력을 고치기 시작함, 파일 들이기, 되살리기, 다른 탭의 저장)는 그 전의 원고를 "지난 원고"에 최근 12벌까지 남깁니다.
- [청탁서 복사]는 둘입니다. 대화창용은 `guide-ai.md` 전문, 틀의 견본, 지금의 원고, 의뢰, 쓸 수 없는 것의 표를 한 덩어리로 싣습니다. 에이전트용은 셸이 있는 에이전트에게 주는 짧은 글입니다.
- 탐색은 상태 2만 개까지입니다. 3초가 넘으면 [그만두기]가 보이고, 30초가 넘으면 끊고 엔진을 다시 띄웁니다.

## 문서

| 경로 | 내용 |
| --- | --- |
| [`docs/design.md`](docs/design.md) | 구현 설계: 화면, 엔진, 검사기에 요구하는 변경, 레슨, 단계별 계획, 위험, 정한 것 |
| [`docs/research/`](docs/research/) | 설계의 근거가 된 조사 보고서와 독립 설계안 |
| [`docs/measurements/`](docs/measurements/) | 단계마다 잰 것. 준비 단계의 AI 초안 통과율, 0단계의 Pyodide 시간과 견본의 폭, 1단계의 자체 검사와 감시 장치 |
| [`research/`](research/) | 설계와 측정에 쓴 실험 자료. 작업 당시의 기록입니다 |
| [`press/`](press/) | 빌드 `build.py`, 격리 실행 층 `runner.py`(빌드와 브라우저가 같은 파일을 씁니다), 테스트 `test_press.py`, 판 번호 `versions.json` |
| [`frames/`](frames/) | 틀 넷의 카드(`card.json`), goethe-lang에 짝이 없는 견본, 네 틀이 함께 쓰는 `common.json`. 문서 승인과 회의실 예약의 견본은 `goethe-lang/tests/fixtures/`에서 읽습니다 |
| [`static/`](static/) | 작업실과 자체 검사의 지면, 스크립트, 양식, 워커. 고정폭 글꼴 Goethe Mono와 그 `OFL.txt` |
| [`tools/`](tools/) | 판을 올릴 때만 돌리는 `subset_fonts.py`와, 로컬 전체 검사(`scripts/check.sh --full`)의 selftest가 쓰는 `selftest_browser.py`. 쓰는 법은 [`tools/README.md`](tools/README.md)에 있습니다 |
| `site/` | 배포되는 폴더이고 Vercel의 루트입니다. 찍어 낸 것을 커밋합니다. `workshop.html`, `selftest.html`, `engine/`, `static/`, `fonts/`는 빌드가 찍고, 표지 `index.html`과 0단계의 `specimen/`, `lab/`은 손으로 쓴 것입니다 |
| `VERSION`, `CHANGELOG.md` | 모듈의 버전과 변경 기록 |

## 다음 단계

1단계의 완료 조건 1~6은 자체 검사가 확인합니다([`docs/measurements/2026-11-22-stage1.md`](docs/measurements/2026-11-22-stage1.md)). 남은 것은 사람의 일입니다. 아래 셋은 [`goethe-lang/docs/work/project-session.md`](../goethe-lang/docs/work/project-session.md)의 P-19로 묶여 있습니다.

1. 완료 조건 7: 소유자가 자기 의뢰문 하나로 에이전트와 파일을 한 번 주고받아 보고, 걸린 것을 적습니다. [청탁서 복사 · 에이전트용]으로 시작해 에이전트가 쓴 세 파일을 작업실에 끌어다 놓으면 됩니다.
2. 0단계의 완료 조건 1: 견본(`site/specimen/`)을 보시고 13절 3번(활자, 맞춤, 진술의 글꼴, 지면)을 정해 주십시오. 작업실은 그때까지 견본의 기본값을 씁니다.
3. 설계 10절의 "1단계 뒤": 작업실 0을 써 보신 뒤 나머지의 순서와 v1의 크기를 정합니다(13절 2번). 2단계는 goethe-lang을 고치므로 그 앞에서 13절 4번(검사기 변경을 받을지)과 평가 보고서 발견 13의 선별이 먼저입니다.

그 뒤의 작업은 [`goethe-lang/docs/work/claude-code.md`](../goethe-lang/docs/work/claude-code.md)에 PG-xx로 적혀 있습니다. 단계의 산출물과 완료 조건은 설계 문서 10절에 있고, 어느 세션이 어떤 순서로 맡는지는 그 작업 문서가 정합니다. playground 2단계의 작업(PG-03, PG-04)은 goethe-lang의 C-03, C-06, C-21 뒤에 열립니다.

## 로컬에서 보기와 다시 찍기

```sh
# 사이트를 로컬에서 봅니다 (작업실은 jsDelivr에서 Pyodide를 받습니다)
python3 -m http.server 8000 --bind 127.0.0.1 -d goethe-playground/site
# 작업실: http://127.0.0.1:8000/workshop.html   자체 검사: http://127.0.0.1:8000/selftest.html?long=1

# goethe-lang/prototype/goethe.py, 예시, 틀, static/ 이 바뀌면 site/ 를 다시 찍습니다
python3 goethe-playground/press/build.py

# 커밋된 site/ 가 지금의 원본과 맞는지만 봅니다 (scripts/check.sh 의 빠른 검사가 돌리는 것과 같습니다)
python3 goethe-playground/press/build.py --check

# 빌드의 테스트 (형제 모듈을 찾으려면 press/ 에서 돌립니다)
cd goethe-playground/press && python3 -m unittest test_press
```

빌드는 Python 3.9 이상의 표준 라이브러리만 씁니다. 고정폭 글꼴을 다시 만드는 일과 헤드리스 브라우저로 자체 검사를 돌리는 일만 따로 설치가 필요합니다([`tools/README.md`](tools/README.md)).

PR을 올리기 전에 작업자가 저장소 최상위에서 `sh scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙입니다. Claude Code 세션도 이 규칙을 따릅니다. 이 모듈의 것으로는 빠른 검사가 `build.py --check`와 `VERSION`의 일치를, 전체 검사가 빌드의 테스트(Python 3.9와 3.14)와 selftest를 돌립니다. selftest는 Playwright가 깔린 Python이 있을 때만 돌고(`--selftest-python`), 없으면 요약에 "건너뜀"으로 남습니다. 2026-11-23부터 GitHub Actions는 이 검사를 자동으로 돌리지 않습니다. 자세한 것은 최상위 [`CONVENTIONS.md`](../CONVENTIONS.md)의 "검사"에 있습니다.

## 배포

Vercel에 올립니다(설계 9절). 사람이 병합한 `main`이 프로덕션이고, PR마다 미리보기가 생깁니다. 라이선스를 정할 때까지는 로그인해야 볼 수 있는 가제본으로 둡니다.

| 무엇 | 주소 |
| --- | --- |
| 프로덕션(`main`) | https://goethe-playground.vercel.app |
| 작업실 | https://goethe-playground.vercel.app/workshop.html |
| 견본 | https://goethe-playground.vercel.app/specimen/ |
| 자체 검사 | https://goethe-playground.vercel.app/selftest.html |
| 같은 배포의 팀 주소 | https://goethe-playground-another-lang.vercel.app |
| 대시보드 | https://vercel.com/another-lang/goethe-playground |

어느 주소든 Vercel에 로그인해야 열립니다. PR의 미리보기 주소는 그 PR에 붙는 Vercel 댓글에 있습니다.
