작업: C-21
제목: playground 접점의 마무리
약화: 없음
상태: C-21 완료

## 모듈: goethe-lang (끝자리)

goethe-playground 2단계가 요구한 접점 가운데 C-03과 C-06의 할 일에 없던 것을 채운 변경입니다(`docs/work/claude-code.md`의 C-21, playground 설계 5.1절의 G1·G4·G6·G7). PR #16의 남은 질문 1(기능 파일의 첫 줄에 남긴 Traceback)을 G4와 함께 고쳤습니다. 발견 13의 입력 견고성 가운데 C-03이 0.1.11의 "고치지 않고 남긴 것"으로 둔 자리입니다. 0.2.0 선별 표의 13행은 바꾸지 않았습니다. 그 행이 적은 보고서의 다섯 항목에는 이 자리가 들지 않기 때문입니다. 기존 적합성 사례(C-01, C-03, C-06)의 기대 출력과 시연 출력은 하나도 바뀌지 않았습니다.

- **같은 인터프리터의 입구**(`prototype/goethe_lang/cli.py`, `goethe.py`가 내보냅니다): `goethe.run(argv, progress=None)`은 명령 하나를 돌려 결과(`--json`이 찍는 사전)를 돌려주고, 아무것도 찍지 않으며, `KeyboardInterrupt` 말고는 어떤 예외도 밖으로 내지 않습니다. `goethe.render(결과)`는 CLI가 표준 출력에 찍는 것과 같은 글이고, `goethe.main(argv=None)`이 둘을 잇는 명령줄입니다. 인자의 해석을 `goethe.py`에서 `cli.py`로 옮겼고, 프로그램 이름을 `goethe.py`로 고정했습니다(명령줄에서 부를 때와 같습니다).
- **예외의 구조화(G4)**: 검사기가 메시지를 달지 못한 예외는 `run()`에서 `internal-error`(kind `internal`, 종료 코드 3)가 됩니다. 진단에 예외의 이름, 그것이 난 가장 안쪽 함수, 예외의 글(300자까지)이 실립니다. 구현 파일이 부른 `sys.exit`와 `progress`가 던진 예외도 같습니다. 인자 오류는 `bad-arguments`(kind `usage`, 종료 코드 2)이고 결과의 `usage`에 argparse가 표준 오류에 찍었을 글이, `--help`의 결과에는 `help`에 도움말이 있습니다. `render()`는 두 오류에 빈 글을 돌려줍니다. CLI의 표준 출력이 비어 있기 때문입니다.
- **진행 알림(G7)**: `questions`가 변이 하나를 끝낼 때마다 `progress({"command", "done", "total", "target", "change"})`를 부릅니다. 데모의 변이 7개에 7번입니다. 명령줄에서는 넘기지 않으므로 CLI의 표면은 그대로입니다.
- **기능 파일의 첫 줄(G5)**: 첫 줄에 `uses <어휘>`가 없으면(빈 파일, 첫 줄을 지움, `uses`가 없음, 앞의 주석이나 빈 줄) Traceback 대신 `feature-header` 오류 한 줄입니다(1번째 줄). 뒤에 다시 나온 `uses` 없는 `feature` 줄도 같습니다. 예전에 받던 첫 줄은 그대로 받습니다.
- **진단 레지스트리**: `syntax` 구역에 `feature-header`를, 새 `cli` 구역에 `bad-arguments`와 `internal-error`를 더했습니다. 결과 꼴(`result.py`)의 설명에 종료 코드 3을 적었습니다. `guide-ai.md` 8절의 표에 두 행(`usage`, `internal`)을 더해 `tools/diagnostics_table.py`로 다시 생성했고, 8절 머리의 `--json` 단락에 종료 코드 3을 적었습니다.
- **`--json`**: `--json`을 주면 `main`이 `run()`의 결과를 찍습니다. 그래서 `--json`과 함께 준 인자가 틀리면 표준 출력에 `bad-arguments`의 결과가 찍히고(usage는 전처럼 표준 오류), 검사기 안의 예외는 Traceback 대신 `internal-error`의 결과와 종료 코드 3입니다. `--json`이 없는 사람용 출력, 종료 코드, Traceback은 예전 그대로입니다.
- **시험**: `tests/test_c21_contract.py`(테스트 11개)를 먼저 커밋했고 그때 10개가 실패했습니다. 통과한 하나는 파서의 속성을 고정하는 시험으로, 지금의 속성을 그대로 적은 것입니다. 적합성 사례마다 `render(run(argv))`가 기대 출력과 같은지(`--json` 사례는 결과가 같은지), goethe-playground의 잘못된 입력 97종(`goethe-playground/research/bad-inputs-97/robust.py`를 그 자리에서 읽습니다)에서 새는 예외가 없고 글과 종료 코드가 CLI와 같은지, 진행 알림, 인자 오류와 도움말, 예외의 구조화, `main(argv)`, 조판기가 읽는 파서의 속성(`feat.rows`의 키, 문장 목록의 `id`·`text`·`requires`·`line` 따위)을 봅니다. 적합성 사례 `c21-*` 넷을 더했습니다(모두 95개). `tests/test_diagnostics.py`는 사람용 출력에 나오지 않는 두 코드와 종료 코드 3을 받게 고쳤습니다.
- **잘못된 입력 97종**: C-06(0.1.12) 뒤에 Traceback이 13건이었고 이제 8건입니다. 기능 파일의 첫 줄 5건(F01~F05)이 오류 한 줄이 되었습니다. 남은 8건(평가 중의 예외 E05, V08, V11과 구현 파일의 예외 I01~I04, I08)은 CLI에서 전처럼 Traceback이고, `run()`에서는 `internal-error`, `render()`는 빈 글입니다. 나머지 89건은 `render(run(argv))`의 글과 종료 코드가 CLI와 같습니다. 구현 파일이 스스로 찍는 사례(I07)도 같습니다(C-03이 구현의 출력을 결과에 담습니다).
- **문서**: README "명령"에 같은 인터프리터의 입구와 종료 코드 3을, "모듈 구성"에 `goethe.py`와 `cli.py`의 바뀐 몫을 적었습니다. `tests/README.md`에 C-21의 사례와 시험을 적었습니다.
- **goethe-playground**: 검사기와 `guide-ai.md`가 바뀌어 `site/`를 다시 찍었습니다(작업 문서 §5.3). 자체 검사의 "멈추는 입력" 견본이 더는 멈추지 않아 아직 Traceback인 입력으로 바꿨습니다(goethe-playground의 같은 작업). PR #13, #17의 선례를 따랐고 별도 커밋입니다.

달라지는 동작은 다음과 같습니다.

- 기능 파일의 첫 줄에 `uses <어휘>`가 없는 입력은 Traceback(종료 코드 1) 대신 `오류:` 한 줄과 종료 코드 2입니다.
- `--json`을 주었을 때 검사기 안의 예외는 Traceback(종료 코드 1) 대신 `internal-error`의 JSON과 종료 코드 3이고, 인자 오류는 표준 출력에 `bad-arguments`의 JSON이 찍힙니다(종료 코드 2는 같습니다).
- `goethe.main()`은 예전처럼 종료 코드를 돌려주고, 이제 `argv`를 받습니다. goethe-playground의 `press/runner.py`가 `sys.argv`를 바꿔 끼우고 부르는 방식은 그대로 돕니다.

보증의 약화는 없습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 검사기가 같은 인터프리터의 입구(`goethe.run`, `render`, `main(argv)`)와 진행 알림을 얻고, 기능 파일의 첫 줄을 오류 한 줄로 바꾼 데(goethe-lang의 같은 작업, `docs/work/claude-code.md`의 C-21) 맞춘 변경입니다. C 작업이 이 모듈의 원본을 고친 것은 PR #13, #17의 선례를 따른 것이고 별도 커밋입니다. 소유자가 빼라고 하면 그 커밋만 되돌립니다. 평가 주기 밖의 변경이며, playground에 검사 논리를 더하지 않았습니다(설계 8.3절). 작업실을 새 입구로 옮기는 일(2단계의 조건 8)은 PG-03이 합니다.

- 빌드의 테스트 `press/test_press.py`의 `test_crash_is_caught_without_traceback`: 견본을 빈 기능 파일에서, 불변식이 이름(`sku`)을 수와 비교하는 원고(잘못된 입력 97종의 E05)로 바꿨습니다. 기대하는 예외는 `TypeError`, 함수는 `ev`입니다.
- 자체 검사 `static/selftest.js`의 "멈춤" 시험: 기능 파일의 첫 줄에 기대던 입력 셋을, 아직 Traceback인 평가 중의 예외 둘로 바꿨습니다. 불변식이 이름을 수와 비교하는 원고(E05)와, 뺄셈이 있는 정의에 매개변수가 없는 어휘(V08)입니다. 판정(조판자 주가 뜨고 Traceback 글자가 없음)은 그대로입니다. 이 길도 고쳐지면 검사기 안의 예외를 일부러 일으키는 방식으로 바꿔야 합니다.
- `site/`를 다시 찍었습니다. 엔진 패키지의 사본(`goethe.py`, `__init__`, `cli`, `questions`, `registry`, `result`, `syntax`), `brief.json`(`guide-ai.md`), `frames.json`과 `lab/expected.json`의 엔진 해시, `static/selftest.js`가 바뀌었습니다. 틀 견본의 출력과 카드의 결과 줄은 그대로입니다.
- 격리 실행 층 `press/runner.py`는 고치지 않았습니다. 검사기가 `goethe.main()`(인자 없이 부르면 `sys.argv`를 읽습니다), `goethe.load`, `goethe.mutants`를 그대로 남깁니다.
