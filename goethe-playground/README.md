# goethe-playground

Goethe의 작성법을 익히고 프로토타이핑을 해 볼 수 있는 웹 앱입니다. 화면은 인쇄된 책의 조판처럼 짭니다.

> **상태**: 설계 문서 10절의 0단계(견본과 배포 경로)를 하고 있습니다. 책 지면의 견본, 브라우저 실험 페이지, 고정폭 글꼴, 그 도구와 CI가 들어왔고, Vercel 배포와 그 확인이 남았습니다. 책과 작업실은 아직 없습니다.

## 무엇을 만드나요

서버 없는 정적 웹사이트 하나에 지면이 둘입니다.

- **작업실**: 어휘, 범위, 기능 세 파일을 넣으면 브라우저 안에서 검사기(`goethe-lang/prototype/goethe.py` 원본)가 돌아 결과를 보여 줍니다. 프로토타이핑을 하는 곳입니다.
- **책**: 사람용 안내서(`goethe-lang/docs/guide-human.md`)를 원고로 삼아 조판한 《Goethe 읽는 법》입니다. 원고의 예시와 연습을 그 자리에서 고쳐 볼 수 있습니다.

검사기는 다른 언어로 옮기지 않고 브라우저의 Pyodide에서 원본 그대로 돌립니다. 데모의 아홉 명령이 고치지 않은 상태로 네이티브와 같은 출력을 냈습니다.

## 문서

| 경로 | 내용 |
| --- | --- |
| [`docs/design.md`](docs/design.md) | 구현 설계: 화면, 엔진, 검사기에 요구하는 변경, 레슨, 단계별 계획, 위험, 정한 것 |
| [`docs/research/`](docs/research/) | 설계의 근거가 된 조사 보고서와 독립 설계안 |
| [`docs/measurements/`](docs/measurements/) | 단계마다 잰 것. 준비 단계의 AI 초안 통과율과, 0단계의 Pyodide 시간과 견본의 폭이 있습니다 |
| [`research/`](research/) | 설계와 측정에 쓴 실험 자료. 작업 당시의 기록입니다 |
| [`tools/`](tools/) | 판을 올릴 때만 돌리는 도구: 엔진 사본을 찍는 `stage_engine.py`, 고정폭 글꼴을 만드는 `subset_fonts.py`. 쓰는 법은 [`tools/README.md`](tools/README.md)에 있습니다 |
| `static/fonts/` | 고정폭 글꼴 Goethe Mono(woff2 두 벌), `OFL.txt`, 출처와 SHA-256과 담은 글자를 적은 `goethe-mono.json` |
| `press/versions.json` | Pyodide와 그 안의 Python의 판 번호. 이 한 곳에만 적습니다 |
| `site/` | 배포되는 폴더이고 Vercel의 루트입니다. 찍어 낸 것을 커밋합니다. 지금은 표지 `index.html`, 엔진 사본 `engine/`, 글꼴 사본 `fonts/`와 아래 둘이 있습니다 |
| `site/specimen/` | 5장의 한 쪽을 손으로 짠 견본. 진술의 글꼴(고정폭과 명조)과 산문 맞춤(양끝과 왼쪽)을 바꿔 가며 봅니다 |
| `site/lab/` | 실험 페이지. 검사기 원본을 브라우저의 Pyodide에서 돌려 데모 아홉 명령이 네이티브와 같은지 봅니다. 측정 페이지 `measure.html`도 여기 있습니다 |
| `VERSION`, `CHANGELOG.md` | 모듈의 버전과 변경 기록 |

## 다음 단계

0단계에서 남은 일입니다. 완료 조건의 번호는 설계 문서 10절의 것입니다.

1. 이 변경을 올린 뒤 `site/`를 Vercel에 배포합니다. Root Directory는 `goethe-playground/site`, 빌드 명령은 없음, 보호 범위는 All Deployments입니다(설계 9절).
2. 완료 조건 1: 견본을 보시고 13절 3번(활자, 맞춤, 진술의 글꼴, 지면)을 정해 주십시오.
3. 완료 조건 2: 배포된 주소의 실험 페이지가 Chrome에서 9/9인지 보고, Firefox와 Safari에서도 돌려 결과를 기록합니다. 로컬에서는 Chromium 계열 한 곳에서 9/9를 확인했습니다.
4. 완료 조건 3: 로그인하지 않은 `curl -sI` 요청이 프로덕션 도메인과 생성 URL 양쪽에서 `engine/` 아래 파일에 200을 받지 못하는지 봅니다.

완료 조건 4의 측정은 [`docs/measurements/2026-11-22-stage0.md`](docs/measurements/2026-11-22-stage0.md)에 있습니다(캐시가 빈 상태의 적재 시간은 근사만 했습니다). 조건 5(CI가 Python 3.9와 3.14에서 통과)는 PR의 CI에서 봅니다. 0단계를 마치면 1단계(작업실 0)입니다.

## 로컬에서 보기와 다시 찍기

```sh
# 사이트를 로컬에서 봅니다 (실험 페이지는 jsDelivr에서 Pyodide를 받습니다)
python3 -m http.server 8000 --bind 127.0.0.1 -d goethe-playground/site

# goethe-lang/prototype/goethe.py 나 예시가 바뀌면 엔진 사본을 다시 찍습니다
python3 goethe-playground/tools/stage_engine.py

# 커밋된 site/ 가 지금의 원본과 맞는지만 봅니다 (CI가 돌리는 것과 같습니다)
python3 goethe-playground/tools/stage_engine.py --check
```

고정폭 글꼴을 다시 만드는 법은 [`tools/README.md`](tools/README.md)에 있습니다. 이 도구만 fontTools가 필요합니다.

## 배포

Vercel에 올립니다. 라이선스를 정할 때까지는 로그인해야 볼 수 있는 가제본으로 둡니다.
