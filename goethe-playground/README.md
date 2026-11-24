# goethe-playground

Goethe의 작성법을 익히고 프로토타이핑을 해 볼 수 있는 웹 앱입니다. 화면은 인쇄된 책의 조판처럼 짭니다.

> **상태**: 설계 문서 10절 2단계(검사기의 접점과 일반화)의 작업이 모두 병합되었습니다. 작업실 0은 검사기를 같은 인터프리터의 입구(`goethe.run`, `goethe.render`)로 부르고(PG-03), 틀 넷의 견본은 제 엔티티 이름으로 씁니다(PG-04). 검사기 쪽 변경은 goethe-lang의 C-03, C-06, C-21이 했고, playground는 그 원본을 복사해 씁니다. 작업실은 여전히 조판 없이 원문 입력 셋과 교정지만 있는 가장 얇은 조각이고, 책은 아직 없습니다. 0단계와 1단계의 사람 몫 완료 조건, 2단계가 가져온 동작 변경을 받을지의 결정이 아직 남았고, 3단계(조판기와 5장 한 장)부터는 그 판단을 기다립니다(아래 "다음 단계").

## 무엇을 만드나요

서버 없는 정적 웹사이트 하나에 지면이 둘입니다.

- **작업실**: 어휘, 범위, 기능 세 파일을 넣으면 브라우저 안에서 검사기(`goethe-lang/prototype/`의 `goethe.py`와 검사기 패키지 `goethe_lang/`의 원본)가 돌아 결과를 보여 줍니다. 프로토타이핑을 하는 곳입니다.
- **책**: 사람용 안내서(`goethe-lang/docs/guide-human.md`)를 원고로 삼아 조판한 《Goethe 읽는 법》입니다. 원고의 예시와 연습을 그 자리에서 고쳐 볼 수 있습니다.

검사기는 다른 언어로 옮기지 않고 브라우저의 Pyodide에서 원본 그대로 돌립니다.

## 작업실 0에서 할 수 있는 것

- 틀 넷(주문 접수 변형, 상태 기계, 수량 예약, 속성으로 가르는 예약) 가운데 하나의 견본에서 시작해 어휘, 범위, 기능을 고칩니다. 틀 카드에는 그 틀에서 쓸 수 있는 것과 쓸 수 없는 것이, 빌드가 검사기를 실제로 돌려 얻은 메시지와 함께 있습니다. [넣어 보기]로 그 입력을 원고에 넣어 볼 수 있습니다.
- [찍기](⌘↵ 또는 Ctrl↵)를 누르면 check가 돌고, 통과하면 questions까지 이어집니다(예상 시간이 3초를 넘으면 [질문 뽑기]로 남깁니다). 교정지에는 검사기의 출력이 글자 그대로 실리고, 직전에 찍은 판과 달라진 줄에 세로줄이 그어집니다.
- [찍기]로 찍은 판에 자리가 있는 오류가 있으면 그 줄이 원문 칸에서 선택되고, 판정 줄 아래에 "틀린 자리"와 [그 줄로] 단추가 놓입니다. 세 칸 가운데 하나의 파일을 가리키지만 줄이 없는 오류는 "어딘가"라고 적습니다. 검사기의 `오류:` 줄에도 자리가 `<파일>:<줄>:`(줄이 없으면 `<파일>:`)로 붙어 있습니다.
- 질문 뽑기가 도는 동안 진행 줄에 "변이 5 / 19" 꼴의 진행이 변이마다 보입니다.
- [직전 판과 견주기]는 직전 판과 지금 원고 사이의 의미 diff를 냅니다. 어휘나 범위가 바뀌었으면 작업실이 내지 않습니다(아래 "아직 되지 않는 것").
- 파일 세 개를 끌어다 놓거나 [파일 들이기]로 고르면 검사기와 같은 규칙(소문자 확장자, 첫 줄의 `vocabulary`와 `feature`)으로 가려 넣습니다. UTF-8만 받고, 하나라도 받지 못하면 아무것도 들이지 않습니다. [원고 내려받기]는 세 파일을 zip 하나로 내려받고, 들인 파일을 고치지 않았으면 바이트까지 같습니다.
- 원고는 틀과 견본마다 이 브라우저에 남습니다. 사람이 쓴 글만 저장하고, 원고를 통째로 바꿀 때(넣어 본 입력을 고치기 시작함, 파일 들이기, 되살리기, 다른 탭의 저장)는 그 전의 원고를 "지난 원고"에 최근 12벌까지 남깁니다.
- [청탁서 복사]는 둘입니다. 대화창용은 `guide-ai.md` 전문, 틀의 견본, 지금의 원고, 의뢰, 쓸 수 없는 것의 표를 한 덩어리로 싣습니다. 에이전트용은 셸이 있는 에이전트에게 주는 짧은 글입니다.
- 탐색은 상태 2만 개까지입니다. 시간은 워커가 작업을 시작한 때부터 탭이 보이는 동안만 셉니다. 3초가 넘으면 [그만두기]가 보입니다. check와 diff는 30초가 넘으면 끊고 엔진을 다시 띄웁니다. 질문 뽑기는 변이 하나를 끝낼 때마다 진전을 알리므로, 진전 없이 30초가 지날 때만 끊습니다. 엔진을 받는 동안은 3초 뒤 [그만두기]가 보이고 90초에 끊습니다.
- 검사기가 메시지를 달지 못한 예외는 화면에 Traceback을 보이지 않고, 교정지를 종료 코드 3과 빈 글로 두고 조판자 주를 띄웁니다.

## 아직 되지 않는 것

- **책.** 《Goethe 읽는 법》의 조판은 아직 없습니다. 설계 문서 10절의 3단계(조판기와 5장 한 장)부터 4단계, 5단계, 증보가 책을 세웁니다.
- **작업실 본판.** 조판된 진술로 읽기, 질문에 답해 예시로 남기기, 쇄 사이에 약해진 곳 보기는 6단계입니다. 지금의 원문 칸은 편집기가 아닌 글 상자입니다.
- **check, questions, diff 밖의 명령.** 작업실은 이 셋만 부릅니다. test, monitor, audit은 터미널의 `goethe-lang/prototype/goethe.py`에서 돌리십시오.
- **어휘나 범위를 바꾼 원고의 diff.** 작업실의 [직전 판과 견주기]는 기능 파일만 견줍니다. 직전 판의 기능 파일만 지금의 어휘·범위와 한 폴더에 놓고 돌리므로, 어휘나 범위가 바뀌었으면 단추가 꺼집니다. goethe-lang의 diff는 C-20 발견 13(PR #36)부터 진술마다 자기 폴더의 어휘와 범위를 읽지만, 작업실이 직전 판의 어휘와 범위를 따로 실을지는 아직 정하지 않았습니다. 꺼진 단추에 뜨는 까닭("diff 는 새 진술의 어휘와 범위를 버리고 옛것으로 양쪽을 돌리기 때문입니다")은 그 수리 전의 diff를 설명하는 글입니다.
- **정한 활자.** 작업실과 견본은 0단계 견본의 기본값을 씁니다. 활자와 맞춤은 소유자가 견본을 보고 정합니다(아래 "다음 단계").
- **공개.** 라이선스를 정할 때까지 로그인해야 볼 수 있는 가제본입니다(아래 "배포").

## 문서

| 경로 | 내용 |
| --- | --- |
| [`docs/design.md`](docs/design.md) | 구현 설계: 화면, 엔진, 검사기에 요구하는 변경, 레슨, 단계별 계획, 위험, 정한 것 |
| [`docs/research/`](docs/research/) | 설계의 근거가 된 조사 보고서와 독립 설계안 |
| [`docs/measurements/`](docs/measurements/) | 단계마다 잰 것. 준비 단계의 AI 초안 통과율, 0단계의 Pyodide 시간과 견본의 폭, 1단계의 자체 검사와 감시 장치, 2단계의 작업실 전환(PG-03)과 틀 다시 쓰기(PG-04) |
| [`research/`](research/) | 설계와 측정에 쓴 실험 자료. 작업 당시의 기록입니다 |
| [`press/`](press/) | 빌드 `build.py`, 격리 실행 층 `runner.py`(빌드와 브라우저가 같은 파일을 씁니다), 테스트 `test_press.py`, 판 번호 `versions.json` |
| [`frames/`](frames/) | 틀 넷의 카드(`card.json`), goethe-lang에 짝이 없는 견본, 네 틀이 함께 쓰는 `common.json`. 문서 승인과 회의실 예약의 견본은 `goethe-lang/tests/fixtures/`에서 읽습니다 |
| [`static/`](static/) | 작업실과 자체 검사의 지면, 스크립트, 양식, 워커. 고정폭 글꼴 Goethe Mono와 그 `OFL.txt` |
| [`tools/`](tools/) | 판을 올릴 때만 돌리는 `subset_fonts.py`와, 브라우저 selftest가 쓰는 `selftest_browser.py`. selftest는 GitHub Actions에서 주 1회 예약과 손으로 시작할 때 돌고, 로컬에서는 Playwright가 있는 Python이 있을 때 `scripts/check.sh --full`이 돌립니다. 쓰는 법은 [`tools/README.md`](tools/README.md)에 있습니다 |
| `site/` | 배포되는 폴더이고 Vercel의 루트입니다. 찍어 낸 것을 커밋합니다. `workshop.html`, `selftest.html`, `engine/`, `static/`, `fonts/`는 빌드가 찍고, 표지 `index.html`과 0단계의 `specimen/`, `lab/`은 손으로 쓴 것입니다. 다만 `lab/expected.json`은 빌드가 찍습니다 |
| `VERSION`, `CHANGELOG.md` | 모듈의 버전과 변경 기록 |

## 다음 단계

2단계까지의 작업(PG-00~PG-04)은 병합되었습니다. 3단계부터의 작업(PG-05~PG-09)은 [`goethe-lang/docs/work/claude-code.md`](../goethe-lang/docs/work/claude-code.md)에 적혀 있고, 두 가지를 기다립니다.

1. **소유자의 P-19**([`goethe-lang/docs/work/project-session.md`](../goethe-lang/docs/work/project-session.md)). 설계 문서가 소유자에게 남긴 일입니다.
   - 1단계의 완료 조건 7: 소유자가 자기 의뢰문 하나로 에이전트와 파일을 한 번 주고받아 보고, 걸린 것을 적습니다. [청탁서 복사 · 에이전트용]으로 시작해 에이전트가 쓴 세 파일을 작업실에 끌어다 놓으면 됩니다.
   - 0단계의 완료 조건 1: 견본(`site/specimen/`)을 보시고 설계 문서 13절 3번(활자, 맞춤, 진술의 글꼴, 지면)을 정해 주십시오.
   - 설계 문서 10절의 "1단계 뒤": 나머지의 순서와 v1의 크기를 정합니다(13절 2번).
   - 2단계가 goethe-lang에 가져온 "달라지는 동작"(설계 문서 5.1절, 13절 4번) 가운데 일반화 단계 A의 동작 변경을 받아들이는지 정합니다. 결과는 설계 문서 13절과 `goethe-lang/docs/decisions.md`에 적습니다.
2. **단계마다의 P-20.** 3단계부터는 한 단계가 세션 하나가 PR 하나로 맡기에 큽니다. 그래서 단계를 열 때마다 P-20이 세션 단위, 맡는 파일, 선행을 나누고, 사람이 할 일(새 글의 승인, 처음 보는 사람의 관찰)을 가립니다. 그 전에는 PG 작업을 시작하지 않습니다.

공개 준비(PG-10)는 P-20과 함께 P-04, P-13을 기다립니다.

단계의 산출물과 완료 조건은 설계 문서 10절에 있고, 어느 세션이 어떤 순서로 맡는지는 그 작업 문서가 정합니다.

## 로컬에서 보기와 다시 찍기

```sh
# 사이트를 로컬에서 봅니다 (작업실은 jsDelivr에서 Pyodide를 받습니다)
python3 -m http.server 8000 --bind 127.0.0.1 -d goethe-playground/site
# 작업실: http://127.0.0.1:8000/workshop.html   자체 검사: http://127.0.0.1:8000/selftest.html?long=1

# goethe-lang/prototype/ 의 goethe.py 와 goethe_lang/, 예시, goethe-lang/docs/guide-ai.md, 틀(goethe-lang/tests/fixtures/ 의 견본 포함), static/ 이 바뀌면 site/ 를 다시 찍습니다
python3 goethe-playground/press/build.py

# 커밋된 site/ 가 지금의 원본과 맞는지만 봅니다 (저장소 최상위의 scripts/check.sh 가 돌리는 것과 같습니다)
python3 goethe-playground/press/build.py --check

# 빌드의 테스트 (형제 모듈을 찾으려면 press/ 에서 돌립니다)
cd goethe-playground/press && python3 -m unittest test_press
```

빌드는 Python 3.9 이상의 표준 라이브러리만 씁니다. 고정폭 글꼴을 다시 만드는 일과 헤드리스 브라우저로 자체 검사를 돌리는 일만 따로 설치가 필요합니다([`tools/README.md`](tools/README.md)).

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

`build.py --check`는 PR과 `main` 푸시에서 저절로 돌지 않습니다. 그래서 배포되는 `main`의 `site/`가 원본과 맞는지는 병합 전에 작업자가 돌리는 `scripts/check.sh`에 기댑니다(최상위 `CONVENTIONS.md`의 "검사").
