# goethe-playground 설계의 근거 자료

이 폴더에는 [`../design.md`](../design.md)를 쓸 때 근거로 삼은 조사 보고서 여덟 편, 독립 설계안 세 편, 세 안을 합친 초안 한 편이 있습니다. 모두 2026-11-22 작업 세션의 임시 폴더에 있던 것을 내용을 고치지 않고 그대로 옮겼습니다. 그 뒤에 검사기가 달라져 사실과 어긋나게 된 곳에는 본문을 고치지 않고 날짜를 적은 "덧붙임"을 붙입니다. 최종 설계는 `../design.md`이고, 이 폴더의 글은 그 근거를 따라가 볼 때 읽습니다.

## 파일

| 파일 | 무엇인가 |
| --- | --- |
| `api-surface.md` | `goethe.py`를 웹 UI의 엔진으로 쓰려면 무엇을 바꿔야 하는지 조사한 보고서입니다. 환경 의존 지점, 명령별 구조화된 결과, JSON 결과의 형태, 잘못된 입력 97종의 실행, 한 프로세스에서 연속 호출할 때의 전역 상태를 다룹니다. |
| `domain-envelope.md` | 검사기에 박힌 주문·재고 도메인의 범위와, 코드를 고치지 않고 할 수 있는 프로토타이핑의 한계를 실험으로 잰 보고서입니다. 틀의 원형(h1~h4)과 회의실 예약 실험이 여기서 나왔습니다. |
| `curriculum.md` | 웹페이지의 학습 과정(레슨)을 무엇으로 구성할 수 있는지 조사한 보고서입니다. 익혀야 하는 개념의 순서, 안내서의 연습과 자동 채점 가능성, 레슨 초안 16개를 다룹니다. |
| `tech-research.md` | 브라우저에서 검사기를 돌리는 기술(Pyodide), 코드 편집기, 비슷한 언어의 플레이그라운드를 조사하고 브라우저 실험을 한 보고서입니다. 설계 문서의 "실측"이 이 실험입니다. |
| `hosting.md` | 저장소 구조, 정적 호스팅 선택지, 빌드 도구, `goethe.py`를 복사본 없이 웹에 싣는 방법과 CI, 공유 링크를 조사한 보고서입니다. |
| `korean-web-typesetting.md` | 한글 책 조판을 웹에서 구현하는 기술(본문 명조, 고정폭 글꼴, 조판 규칙의 CSS, 지면 요소, 웹 글꼴 성능, 접근성)을 조사한 보고서입니다. |
| `book-like-interactive-precedents.md` | 책처럼 조판된 인터랙티브 기술 문서의 선례와, 책 지면 안에 코드 편집과 실행 결과를 넣는 방법을 조사한 보고서입니다. |
| `perf.md` | 검사기가 웹에서 인터랙티브하게 쓸 만큼 빠른지 네이티브 CPython 3.9.6으로 잰 보고서입니다. 명령별 시간, 범위 크기에 따른 상태 수, questions와 diff의 배수, 메모리를 다룹니다. |
| `book-first.md` | 독립 설계안 하나입니다. 관점은 "책 우선"입니다. |
| `workbench-first.md` | 독립 설계안 하나입니다. 관점은 "작업대 우선"입니다. |
| `prototyping-first.md` | 독립 설계안 하나입니다. 관점은 "프로토타이핑 우선"입니다. |
| `design-v1.md` | 세 안을 합친 초안입니다. 네 관점의 반박 32건을 이 초안에 받았고, 반박을 처리한 최종본이 `../design.md`입니다. |

## 설계 문서의 근거 표기와 파일

`../design.md`의 "근거 표기" 절에 있는 약어는 다음 파일을 가리킵니다. 예를 들어 "dom h2"는 `domain-envelope.md`의 실험 h2이고, "host 4.2절"은 `hosting.md`의 4.2절입니다.

| 표기 | 파일 |
| --- | --- |
| api | `api-surface.md` |
| dom | `domain-envelope.md` |
| cur | `curriculum.md` |
| tech | `tech-research.md` |
| host | `hosting.md` |
| typo | `korean-web-typesetting.md` |
| prec | `book-like-interactive-precedents.md` |
| perf | `perf.md` |
| 책 | `book-first.md` |
| 작 | `workbench-first.md` |
| 프 | `prototyping-first.md` |

초안 `design-v1.md`에는 따로 붙은 약어가 없습니다. 설계 문서는 `design-v1.md`라는 이름으로 부릅니다.

## 글 안의 경로

보고서 안의 `/private/tmp/...` 경로는 작업 당시의 임시 폴더라 지금은 없으며, 그 가운데 남길 만한 실험 자료는 [`../../research/`](../../research/)에 옮겼습니다. 어느 실험이 어느 폴더로 갔는지는 [`../../research/README.md`](../../research/README.md)에 적었습니다. 옮기지 않은 실험(조사 보고서의 실험 사례 폴더 대부분)은 보고서의 기록으로만 남습니다.

`/Users/dlwlsgkdn/goethe/...`로 시작하는 경로는 이 저장소이고, `goethe.py:줄` 같은 줄 번호는 2026-11-22 시점의 `goethe-lang/prototype/goethe.py`를 가리킵니다.
