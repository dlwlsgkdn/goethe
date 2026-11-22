# goethe-playground 실험 자료

이 폴더에는 [`../docs/design.md`](../docs/design.md)를 쓰면서(2026-11-22) 돌린 실험 가운데 다시 쓸 만한 것을 작업 세션의 임시 폴더에서 옮겨 두었습니다. 설계 문서의 "재실행 n"과 "실측"이 가리키는 자료가 대부분 여기 있습니다. 조사 보고서와 설계안은 [`../docs/research/`](../docs/research/)에 있습니다.

## 위상

**작업 당시의 기록이며 유지하는 코드가 아닙니다.** 테스트와 CI에 들어가지 않고, `goethe.py`가 바뀌면 고치지 않은 채로 깨질 수 있습니다. 설계가 실제로 쓸 코드(`press/runner.py`, `static/worker.mjs`, 틀 카드 등)는 이것을 참고해 새로 씁니다. 결과가 설계 문서의 수치와 달라지면 설계 문서의 기록이 아니라 지금의 실행이 사실입니다.

옮기면서 고친 것은 경로뿐입니다. 임시 폴더를 가리키던 경로를 환경 변수나 인자, 또는 저장소 안의 상대 경로로 바꾸었고, 원본 폴더에 장부(`.goethe-evidence.json`)나 `__pycache__`를 남기지 않도록 작업 폴더를 시스템 임시 폴더로 옮겼습니다. 고친 자리마다 "저장소로 옮기며 고침"이라는 주석이 있습니다. `frames/run_frames.py`, `questions-time/time_questions.py`, `generalized-examples/check_examples.py` 세 개는 옮길 때 새로 썼습니다. 작업 당시에는 같은 일을 셸에서 했고 스크립트가 남지 않았기 때문입니다.

## goethe.py를 어디서 가져오는가

이 폴더에는 `goethe.py` 사본이 없습니다. 스크립트마다 두 가지 가운데 하나를 씁니다.

- **원본.** `goethe-lang/prototype/goethe.py`입니다. 따로 정하지 않으면 스크립트가 저장소 안의 이 폴더에서 `goethe.py`와 예시 파일을 읽습니다. 다른 폴더를 쓰려면 환경 변수 `GOETHE_DIR`에 그 폴더를 줍니다. 그 폴더에는 쓰지 않습니다.
- **합친 시제품.** 구조화된 결과(`run()`, `render()`, `--json`, 종류 코드)와 일반화 단계 A를 얹은 `goethe.py`입니다(설계 문서 재실행 10, 11). 보존 브랜치 `prototype/goethe-run-json`에 커밋되어 있습니다. 브랜치를 바꾸지 않고 저장소 최상위에서 이렇게 폴더를 만듭니다.

  ```sh
  M=$(mktemp -d)
  cp goethe-lang/prototype/* "$M"/
  git show prototype/goethe-run-json:goethe-lang/prototype/goethe.py > "$M"/goethe.py
  ```

  아래에서 `"$M"`은 이 폴더입니다. 만든 뒤 `cd "$M" && python3 -B -m unittest test_goethe`가 15개 통과하고 `sh run_demo.sh | diff - demo_output.txt`가 0줄이면 제대로 된 것입니다.

## 폴더

명령은 모두 저장소 최상위에서 돌린다고 보고 적었습니다. `python3 -B`로 돌리면 `__pycache__`가 생기지 않습니다. 결과는 2026-11-22 저장소로 옮긴 뒤 이 기기(Apple M1, macOS, 네이티브 Python 3.9.6)에서 다시 돌린 것입니다.

| 폴더 | 무엇인가 | 설계 문서 | 쓰는 goethe.py |
| --- | --- | --- | --- |
| `runner/` | 격리 실행 층과 그 위의 실험 | 재실행 3, 4, 5, 6, 15. 4절, 8.1절의 `press/runner.py` | 원본 |
| `browser-exp/` | 브라우저 실험 페이지(Pyodide 워커) | "실측". 0단계 산출물, 1단계의 `worker.mjs`, `runner.py` | 원본 |
| `frames/` | 틀의 원형 셋과 막힌 범위의 예 | 재실행 3, 13. 7.1절, 7.3절, 8.1절의 `frames/` | 원본 |
| `widths/` | 표 폭, 교정지의 열, 방주 폭, 고정폭 폴백 | 재실행 6, 16. 3.2~3.4절, 0단계 완료 조건 4 | 원본 |
| `questions-time/` | 변이 수와 questions 시간 | 재실행 4, 9. 4절, 0단계 완료 조건 4 | 원본 |
| `exercise-fill-blank/` | 연습 "빈칸 채우기"의 전 조합 증명 | 재실행 12. 6.2절, 6.3절, 2a 조건 5 | 합친 시제품 |
| `bad-inputs-97/` | 잘못된 입력 97종의 생성기와 비교 스크립트 | 재실행 11. 5.1절 G3·G4·G6, 2a 조건 3 | 원본과 합친 시제품 |
| `generalized-examples/` | 일반화 단계 A의 견본(회의실 예약 등) | 재실행 10. 5.1절 G8, 2b 조건 9 | 합친 시제품 |
| `variant-answer/` | 판별 질문에 [변이]로 답한 예시 | 재실행 14. 2절 | 원본 |
| `unittest-discovery/` | `python3 -m unittest`의 두 꼴 | 재실행 17. 8.4절 | 없음 |
| `roundtrip/` | AI 왕복의 첫 측정: 의뢰마다 청탁서(`request.md`), 어휘와 범위, 초안이 쓴 최종 기능 파일, check와 questions의 출력 | 10절 준비 단계, 7.5절. 보고서는 `../docs/measurements/2026-11-22-ai-roundtrip.md` | 원본 |

### runner/ — 격리 실행 층

`goethe.py`를 고치지 않고 한 프로세스 안에서 작업마다 폴더 하나를 만들어 `goethe.main()`을 부르는 얇은 층(`runner.py`, 옮기기 전 73줄)과, 그 위에서 돌린 실험입니다. 1단계의 `press/runner.py`가 이것의 후신입니다.

| 파일 | 원래 자리 | 하는 일 |
| --- | --- | --- |
| `runner.py` | `pg/book-first/exp/` (`pg/factcheck/exp/`의 것과 같은 파일) | 격리 실행 층 |
| `exp1.py` | `pg/book-first/exp/` | 데모 9단계를 한 작업으로 두 번, Traceback 이 나는 입력 20건의 분류, `sys.path`와 `sys.modules`의 누적 |
| `exp2.py` | `pg/book-first/exp/` | 출력 글자를 바꾸지 않는 줄 단위 조판기 시제품, lifecycle 표의 상태별 묶음, 상한 2만에서 주문 4~6개 |
| `ledger_and_errors.py` | `pg/factcheck/exp/a.py` | 한 작업 안의 장부(audit 미달 수의 변화), 오류가 어디로 나오는가 |
| `guide_scenes.py` | `pg/factcheck/exp/b.py` | 안내서의 장면과 연습 2, 3, 4, 6, 재실행 5와 15 |

```sh
python3 goethe-playground/research/runner/exp1.py
python3 goethe-playground/research/runner/exp2.py            # 약 25초
python3 goethe-playground/research/runner/ledger_and_errors.py
python3 goethe-playground/research/runner/guide_scenes.py
```

다시 돌린 결과입니다.

- `exp1.py`: 데모 9단계가 두 번 모두 9/9 같습니다. Traceback 입력 20건 가운데 18건이 서로 다른 (함수, 예외) 쌍 14개로 갈리고, 그 뒤 같은 프로세스의 check가 그대로 통과합니다. `sys.path`는 7 → 7, `sys.modules`는 107 → 107입니다. 설계 문서의 106보다 하나 많은 것은 옮기며 `runner.py`에 `atexit`를 더했기 때문입니다.
- `exp2.py`: 조판기 시제품은 출력 12건 262줄에서 태그를 걷어낸 글자열이 원문과 모두 같습니다. 표는 네 묶음(4, 3, 3, 2행)입니다. 칸별 최대 글자 수는 쉼표를 빼고 on 15, when 24, next 15, emits 22입니다(쉼표를 남긴 값은 `widths/rows_from_parser.py`). 상한 2만에서 주문 4개는 check 1.8초(상태 13,120개), questions 5.8초이고, 5개와 6개는 3.6초와 4.6초에 상한 메시지로 끝납니다(재실행 4).
- `ledger_and_errors.py`: 데모 9단계가 상한 유무와 관계없이 9/9입니다. 한 작업 안에서 audit의 미달은 `[audit]` 8, `[check, audit]` 5, `[check, test, audit]` 2, `[check, test, monitor, audit]` 0입니다.
- `guide_scenes.py`: 11행을 지운 글이 `place_order_missing_row.goethe`와 같습니다(재실행 5). 연습 6을 원고의 순서(원본 check, test, monitor 뒤에 사본 check, audit)로 돌리면 미달 6건입니다(재실행 15).

### browser-exp/ — 브라우저 실험 페이지

설계 문서의 "실측"(Pyodide 314.0.8, 데모 아홉 명령이 네이티브와 같음)을 낸 페이지입니다. 0단계에서 이것을 거의 그대로 Vercel에 올립니다. 원래 자리는 `pg/tech-research/_exp/`이고 보고서는 `../docs/research/tech-research.md`입니다.

| 파일 | 하는 일 |
| --- | --- |
| `exp.html` | 워커를 띄워 Pyodide를 받고, 표준 라이브러리 임포트, 데모 9개 명령의 출력 대조, 인터럽트 버퍼, `terminate()` 뒤 재생성 시간을 잽니다. 결과는 화면의 JSON과 `window.__R`에 있습니다 |
| `worker.mjs` | 모듈 워커. jsDelivr의 Pyodide 314.0.8을 싣고 `runner.py`로 `goethe.py`를 돌립니다 |
| `runner.py` | `goethe.py`를 `__main__`으로 실행하고 출력, 종료 코드, 시간을 돌려줍니다. 네이티브와 Pyodide가 같은 코드를 씁니다 |
| `serve.py` | 127.0.0.1 전용 정적 서버. `--coi`를 주면 COOP/COEP 헤더를 붙입니다 |
| `expected.json` | 네이티브 Python 3.9.6에서 찍은 데모 9개 명령의 출력(작업 당시) |
| `native_baseline.py` | `expected.json`을 만듭니다 |
| `native_inproc.py`, `native_inproc.json` | 같은 9개 명령을 한 프로세스 안에서 돌린 시간(작업 당시)과 그것을 만드는 스크립트 |
| `alt_mpy.html`, `alt_brython.html` | 대안 런타임(MicroPython, Brython) 실험 |

```sh
python3 -B goethe-playground/research/browser-exp/serve.py 8000          # --coi 를 붙이면 인터럽트 실험까지
# 브라우저에서 http://127.0.0.1:8000/browser-exp/exp.html
python3 -B goethe-playground/research/browser-exp/native_inproc.py /tmp/native_inproc.json
python3 -B goethe-playground/research/browser-exp/native_baseline.py /tmp/expected.json
```

`exp.html`은 `../goethe.py`와 예시 파일을 읽습니다. `serve.py`가 `/browser-exp/` 아래는 이 폴더에서, 나머지는 `GOETHE_DIR`(없으면 `goethe-lang/prototype`)에서 내어 줍니다. 배포할 때는 페이지 폴더의 부모에 `goethe.py`와 예시 파일을 두면 됩니다. `native_*.py`는 인자를 주지 않으면 이 폴더의 `expected.json`과 `native_inproc.json`(작업 당시의 기록)을 덮어씁니다.

다시 돌린 결과입니다. `native_inproc.py`는 9개 명령이 모두 `same=True`입니다. `native_baseline.py`가 새로 찍은 출력은 기록된 `expected.json`과 9/9 같습니다. `serve.py`로 띄운 `exp.html`을 데스크톱 앱의 내장 브라우저(Chrome 계열)에서 열면 Pyodide 314.0.8(Python 3.14.2)에서 9개 명령의 출력과 종료 코드가 모두 같고 재생성 3회까지 끝납니다. `alt_mpy.html`과 `alt_brython.html`은 옮긴 뒤 돌려 보지 않았습니다.

### frames/ — 틀의 원형

작업실 0의 틀 셋(7.1절)이 될 견본입니다. 검사기를 고치지 않은 채 `entity Order`와 `orders`를 그대로 쓰는 "위장 견본"입니다(8.1절의 "2단계 전의 위장 견본"). 폴더 이름의 h1~h4, i1, f5는 `domain-envelope.md`의 실험 번호입니다.

| 폴더 | 원래 자리 | 무엇인가 |
| --- | --- | --- |
| `h1-approval/` | `pg/factcheck/frames/h1` (`pg/domain-envelope/exp/h1`과 같음) | 문서 승인. 상태 기계 틀. 구현 `doc_service.py`와 로그 둘(`log.jsonl`, 키를 `doc`로 바꾼 `log_doc.jsonl`)이 함께 있습니다 |
| `h3-todo/` | `pg/factcheck/frames/h3fix` | 할 일 목록. I2 두 줄을 뺀 통과하는 판입니다 |
| `h3b-todo-count-saturation/` | `pg/final/frames/h3` (`pg/domain-envelope/exp/h3`과 같음) | 할 일 목록에 I2를 더한 판(dom h3b). 횟수가 3에서 포화해 거짓 경보가 납니다. 7.3절 횟수 주의의 시험 입력입니다 |
| `h4-seats/` | `pg/final/frames/h4` (`pg/domain-envelope/exp/h4`와 같음) | 좌석 예약. 재고를 회차별 좌석 수로 읽은 예약 틀 |
| `blocked/h2-resubmit/` | `pg/domain-envelope/exp/h2` | 반려 뒤 재제출. 되돌아가는 생애 주기에 타이머를 다시 걸 수 없는 예 |
| `blocked/i1-total-field/` | `pg/domain-envelope/exp/i1` | 주문에 `total` 속성을 더한 예 |
| `blocked/f5-other-entity/` | `pg/domain-envelope/exp/f5_other_entity` | 범위 파일에 다른 엔티티(`customer`)를 적은 예 |
| `run_frames.py` | 새로 씀 | 위 폴더를 `runner/runner.py`로 돌립니다 |

`pg/final/frames/`에도 h1, h3, h4가 있었지만 위의 것과 같은 파일이고 구현과 로그가 빠져 있어 `pg/factcheck/frames/h1`을 골랐습니다. `blocked/`의 i1과 f5는 check에 필요한 세 파일만 옮겼습니다.

```sh
python3 goethe-playground/research/frames/run_frames.py
```

다시 돌린 결과입니다.

| 폴더 | check | questions | audit |
| --- | --- | --- | --- |
| `h1-approval` | 통과, 상태 64개, 6ms | 질문 0개 | 미달 4건으로 실패(정상) |
| `h3-todo` | 통과, 상태 100개 | **질문 1개** (lifecycle #2 의 emits TaskReopened) | 승인되지 않은 진술이라 실패, 미달 0건 |
| `h3b-todo-count-saturation` | 실패, 상태 144개, `[I2] 불변식이 깨집니다` | | |
| `h4-seats` | 통과, 상태 1,120개, 104ms | 질문 0개 | 승인되지 않은 진술이라 실패, 미달 0건 |
| `blocked/h2-resubmit` | 실패, `[L1] 상태 InReview 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다` (상태 49,729개, 2.2초) | | |
| `blocked/i1-total-field` | 종료 2, `오류: 알 수 없는 필드: total` | | |
| `blocked/f5-other-entity` | 종료 2, `오류: 세계 파일을 해석하지 못했습니다: customer c1: vip` | | |

설계 문서의 재실행 13과 7.1절은 "세 견본 모두 열린 질문은 0개"라고 적었지만, 통과하는 할 일 목록(`h3-todo`)에는 질문이 1개 남습니다. I2가 배제하던 변이(lifecycle #2 가 TaskReopened 를 내보내지 않음)가 I2를 빼면서 질문으로 돌아온 것으로 보입니다. 설계 문서는 고치지 않았습니다.

`h1-approval`에서 `cd`로 들어가 따로 돌리면 `test approve_doc.goethe --impl doc_service.py`가 통과하고(`tested 60512 cases`), `monitor approve_doc.goethe log.jsonl`이 기한 L1 위반을 내고, `log_doc.jsonl`로는 `KeyError: 'order'`로 죽습니다. 이 셋은 장부를 쓰므로 임시 폴더에 복사해서 돌립니다.

### widths/ — 표 폭, 교정지의 열, 방주 폭

| 파일 | 원래 자리 | 하는 일 |
| --- | --- | --- |
| `rows_from_parser.py` | `pg/maint/` | 검사기의 파서 결과(`goethe.load()`의 `feat.rows`)만으로 lifecycle 표의 상태별 묶음, 칸별 최대 폭, 상태 × 사건 격자의 빈칸을 냅니다 |
| `msgs.py` | `pg/learner-page/` | 검사기가 내는 오류, 충돌, 발견, 약화, 시나리오 줄의 폭(한글 2칸)을 재어 방주 폭 38칸에 드는지 셉니다 |
| `width.py` | `pg/learner-page/` | `demo_output.txt`의 명령별 줄 폭과, 판면 폭별로 줄을 바꾸면 몇 줄이 되는지 셉니다 |
| `adv.py` | `pg/learner-page/` | macOS 시스템 고정폭 글꼴(Menlo 등)의 글리프 폭과 한글 글리프 유무를 TTF에서 직접 읽습니다 |

```sh
(cd goethe-lang/prototype && python3 -B ../../goethe-playground/research/widths/rows_from_parser.py)
python3 -B goethe-playground/research/widths/msgs.py
python3 -B goethe-playground/research/widths/width.py
python3 -B goethe-playground/research/widths/adv.py          # macOS 에서만
```

`rows_from_parser.py`는 현재 폴더의 `goethe.py`와 예시 파일을 읽기만 합니다. 다시 돌린 결과는 재실행 6, 16과 같습니다. 표는 네 묶음이고 칸별 최대 글자 수가 on 16, when 24, next 15, emits 23(합 78), 네 칸 행의 끝말 27입니다. `place_order_missing_row.goethe`의 빈칸은 (Cancelled, PaymentApproved) 하나입니다. 검사기의 문장 57줄 가운데 38칸 안에 드는 것은 5줄이고 최장은 140칸입니다. Menlo는 반각이 0.602em이고 한글 글리프가 없습니다.

### questions-time/ — 변이 수와 questions 시간

원래 자리는 `pg/factcheck/cap/`입니다. 견본만 옮겼고, 잰 명령은 남아 있지 않아 `time_questions.py`를 새로 썼습니다. `more_emits2.goethe`는 0단계 완료 조건 4에서 Pyodide의 questions 시간을 잴 때 다시 씁니다.

| 파일 | 무엇인가 |
| --- | --- |
| `more_emits.goethe`, `more_emits2.goethe` | 주문 접수의 행마다 송신 사건 `Alert`(그리고 `Audit`)를 더해 변이를 13개, 19개로 늘린 판 |
| `cnt.goethe` | 주문 접수에 `I6 count of Submit(order) at most 3`을 더한 판. 횟수를 추적하게 되어 상태가 늘어납니다 |
| `w4.world`, `w5.world`, `w6.world` | 주문 4, 5, 6개 범위 (`runner/exp2.py`가 만드는 것과 같은 꼴) |
| `x1.world` ~ `x4.world` | 주문 4개에 재고 수량만 바꾼 범위 |
| `time_questions.py` | 새로 씀. 임시 폴더에서 check 와 questions 를 돌려 시간을 잽니다 |

```sh
python3 -B goethe-playground/research/questions-time/time_questions.py                 # w4, 상한 2만, 변이 7·13·19개
python3 -B goethe-playground/research/questions-time/time_questions.py --world x1.world
python3 -B goethe-playground/research/questions-time/time_questions.py --features cnt.goethe
```

다시 돌린 결과입니다. w4, 상한 2만에서 check는 셋 모두 1.8~1.9초(상태 13,120개)이고, questions는 변이 7개 5.8초, 13개 16.4초, 19개 27.5초입니다(재실행 9의 5.7, 16.1, 26.8초). check만 따로 보면 상태 수는 small 1,232, x1 13,552, x2와 x3 14,128, x4 14,344개이고 w5는 상한에 걸립니다. `cnt.goethe`는 small 범위에서도 상한 2만에 걸립니다.

### exercise-fill-blank/ — 연습 "빈칸 채우기"의 전 조합

6.2절의 연습 12 "빈칸 채우기"(작업 당시 이름은 ex7)에서, 자리가 내미는 선택지 28조합과 원문 견본 5개를 고친 힌트 목록으로 갈라 봅니다. 원래 자리는 `pg/final/ex7/ex7new.py`입니다. 합친 시제품의 `run()`과 종류 코드가 필요합니다.

```sh
python3 goethe-playground/research/exercise-fill-blank/ex7new.py "$M"
```

다시 돌린 결과는 재실행 12와 같습니다. 33가지 가운데 합격 1, 나머지 32가 모두 의도한 힌트 하나에 떨어집니다(next-wrong 15, emits-wrong 4, impossible 6, ignored 1, handled 1, cell-count 1, next-typo 1, 검사기 문장만 2, overlap 1).

초안의 힌트 목록으로 돌린 비교(`pg/factcheck/ex7.py`, `ex7all.py`: 12조합이 틀린 힌트, 7조합이 힌트 없음)는 옮기지 않았습니다. 고친 목록이 그것을 대신하고, 그 스크립트는 보존되지 않은 중간 시제품에 기댑니다.

### bad-inputs-97/ — 잘못된 입력 97종

| 파일 | 원래 자리 | 하는 일 |
| --- | --- | --- |
| `robust.py` | `pg/api-surface/_exp/` | 생성기. 사례 97개를 폴더로 만들고, 원본 `goethe.py`를 돌려 결과를 분류합니다 |
| `robust_results.json` | `pg/api-surface/_exp/` | 작업 당시 `robust.py`가 낸 분류(원본 기준) |
| `all.py` | `pg/final/r97/` | 같은 97종을 원본 CLI, 합친 시제품의 CLI, 합친 시제품의 `run()`+`render()` 셋으로 돌려 견줍니다 |
| `one.py` | `pg/final/r97/` | `all.py`가 사례마다 부르는, `run()`과 `render()`를 한 번 돌리는 스크립트 |
| `rows_summary.json` | `pg/final/r97/rows.json`에서 만듦 | 작업 당시 `all.py`의 결과(190,840바이트)에서 출력 전문을 뺀 요약 |

생성된 사례 폴더(약 10MB)와 `rows.json` 전문은 옮기지 않았습니다. 다시 만듭니다.

```sh
python3 -B goethe-playground/research/bad-inputs-97/robust.py <출력폴더>              # 만들고 원본으로 돌림. 약 1분
python3 -B goethe-playground/research/bad-inputs-97/robust.py <출력폴더> --no-run     # 만들기만
python3 -B goethe-playground/research/bad-inputs-97/robust.py <출력폴더> F01 C03      # 고른 사례만
python3 -B goethe-playground/research/bad-inputs-97/all.py "$M" <출력폴더>            # 약 3분 30초
```

`robust.py`는 `<출력폴더>`를 먼저 지웁니다. 그래서 이 스크립트가 만든 것 말고 다른 것이 들어 있는 폴더는 받지 않습니다. `all.py`는 `<출력폴더>/cases`를 지우고 다시 만들며 `<출력폴더>/rows.json`을 씁니다. 원본 `goethe.py`는 `GOETHE_ORIG`로 바꿀 수 있습니다.

다시 돌린 결과입니다. `robust.py`는 사례 97개를 만들고 TRACEBACK 36, GoetheError 29, 정상 종료(통과) 14, 정상 종료(실패 보고) 12, GoetheError(부분 출력 뒤) 4, argparse 2로 가릅니다. 기록된 `robust_results.json`과 다른 것은 메시지 안의 임시 폴더 경로 둘(O05, I06)뿐입니다. `all.py`는 `run()` 밖으로 새는 예외 0건, CLI가 Traceback 으로 죽는 34건은 모두 `render`가 빈 글과 종료 3, 62건은 글과 종료 코드가 CLI와 같고, 남는 1건(I07, 구현 파일이 스스로 `print` 함)이 어긋납니다(재실행 11). 새로 만든 `rows.json`은 임시 폴더 경로를 빼면 작업 당시의 것과 모든 칸이 같습니다.

### generalized-examples/ — 일반화 단계 A의 견본

2단계의 G8(새 도메인의 회귀 예시 `approval/`, `booking/`, `ticket/`)이 될 견본입니다. 원래 자리는 `pg/final/merge/booking`, `ticket`, `total`과 `pg/final/doc`(여기서는 `approval/`)입니다. `frames/h1-approval/`과 달리 `entity Document`와 `document d1:`을 씁니다.

| 폴더 | 무엇인가 |
| --- | --- |
| `booking/` | 회의실 예약(`entity Room`, `entity Reservation`). 행 하나를 지운 `rr_missing.goethe`와 7행의 다음 상태를 바꾼 `reserve_room_v2.goethe`가 함께 있습니다 |
| `approval/` | 문서 승인을 `entity Document`로 적은 것 |
| `ticket/` | 주문 접수의 엔티티 이름을 `Ticket`으로 바꾼 것 |
| `total/` | 주문에 `total : Count` 속성과 그것을 쓰는 불변식 I6을 더한 것 |
| `check_examples.py` | 새로 씀. 폴더마다 임시 폴더에 복사해 check(와 diff)를 돌립니다 |

```sh
python3 -B goethe-playground/research/generalized-examples/check_examples.py "$M"/goethe.py
python3 -B goethe-playground/research/generalized-examples/check_examples.py goethe-lang/prototype/goethe.py
```

다시 돌린 결과는 재실행 10과 같습니다. 합친 시제품으로는 회의실 예약이 상태 4,352개, 문서 승인이 64개, ticket과 total이 1,232개로 통과하고, `rr_missing.goethe`는 빈칸(Held, Confirm)으로 실패하며, v2와의 diff는 "동작 또는 보증이 달라졌습니다"를 냅니다. 원본으로는 여섯 작업 모두 종료 2(식 해석 오류 또는 `알 수 없는 필드: total`)로 멈춥니다.

### variant-answer/ — [변이]로 답한 예시

`po.goethe`는 주문 접수에 판별 질문의 [변이] 쪽 답 `E3 … count of OrderRejected(o3) equals 0`을 예시로 적은 것입니다. 원래 자리는 `pg/final/va/`입니다(재실행 14).

```sh
D=$(mktemp -d); cp goethe-lang/prototype/* goethe-playground/research/variant-answer/po.goethe "$D"/
(cd "$D" && python3 -B goethe.py check po.goethe; python3 -B goethe.py questions po.goethe)
```

다시 돌린 결과는 재실행 14와 같습니다. check는 `충돌  E3`로 종료 1이고, questions는 종료 0으로 사람이 답하지 않은 lifecycle #5 의 OrderConfirmed 변이를 "이미 답한 변이"로 옮깁니다(이미 답한 변이 2개, 질문 1개).

### unittest-discovery/ — unittest의 두 꼴

`press/test_press.py`가 형제 모듈 `press/runner.py`를 임포트하는 최소 견본입니다. 원래 자리는 `pg/factcheck/ut/goethe-playground/press/`입니다(재실행 17).

```sh
cd goethe-playground/research/unittest-discovery
python3 -B -m unittest press/test_press.py     # 형제 모듈을 찾지 못해 errors=1
python3 -B -m unittest discover -s press       # 통과
```

다시 돌린 결과는 재실행 17과 같습니다.

## 옮기지 않은 것

- `goethe.py` 사본 전부. 원본은 `goethe-lang/prototype/goethe.py`이고, 합친 시제품은 보존 브랜치 `prototype/goethe-run-json`에 있습니다. JSON 시제품(재실행 2, 7)과 일반화 시제품(재실행 2)처럼 합친 시제품에 흡수된 중간 판도 옮기지 않았습니다.
- 원본의 줄 범위를 갈아 끼워 시제품을 만들던 생성 스크립트(`pg/final/patch_final.py`, `pg/synth/patch_codes.py`, `pg/api-surface/_exp/make_refactor.py`). 10절 준비 단계에 적은 대로 `goethe.py`가 바뀌면 다시 돌지 않고, 결과는 보존 브랜치에 있습니다.
- 보존되지 않은 중간 시제품에 기대는 스크립트(`pg/factcheck/printx.py`(재실행 8), `pg/factcheck/ex7.py`, `ex7all.py`, `pg/final/werr/`). 재실행 8이 보인 `print_X`의 문제는 `bad-inputs-97/all.py`가 확인하는 `render`가 대신합니다.
- 생성물. 97종 사례 폴더(`cases/`, `cases2/`), `rows.json` 전문, `_out.txt`, `demo_*.txt`, `out_*.txt`, `.goethe-evidence.json`, `__pycache__`.
- `domain-envelope.md`가 표로 기록한 실험 사례 폴더 약 130개와 그 도구(`pg/domain-envelope/exp/`). 틀과 막힌 범위에 쓰는 h1~h4, i1, f5만 골랐습니다. 나머지는 보고서의 기록으로만 남습니다.
