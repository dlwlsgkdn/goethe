작업: C-20 발견 4
제목: 감사가 위반을 본 monitor의 로그와 걷지 않은 test를 증거로 치지 않음(발견 4의 열린 두 부분)
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 발견 4 가운데 마무리 PR #33이 열린 채로 적은 두 부분을 0.2.0 전에 닫는 수리입니다. 소유자가 2026-11-24에 두 부분을 0.2.0 전에 닫기로 정하고 권고안대로 진행하라고 했습니다. 같은 발견의 `monitored` 로그 위조와 w0은 보류여서 건드리지 않았습니다. 이 조각 하나로 0.2.0이 되지는 않습니다(발견 5와 13의 열린 부분을 닫는 PR이 따로 있습니다).

- **위반을 본 `monitor`(권고: 가장 나쁜 결과가 이긴다).** 지금까지 `monitor`는 위반을 보면 장부에 아무것도 쓰지 않았고, 감사는 장부의 증거가 이름으로 가리키는 로그만 다시 대조했습니다. 그래서 시연의 둘째 로그(`log_late.jsonl`)로 `monitor`가 L1 위반과 A1의 깨짐을 보고해도(종료 코드 1) 뒤의 `audit`은 첫 로그의 `monitored`로 통과했습니다(종료 코드 0).
  - `monitor`는 위반을 보면 증거는 기록하지 않고, 그 로그를 읽었다는 실행의 기록(`monitored_logs`의 한 항목)만 남깁니다. 장부의 꼴은 그대로입니다. `monitored_logs`는 전부터 `{로그 경로: {"path": 로그 경로}}`였고, 이제 위반을 본 로그도 같은 꼴로 들어갑니다. `monitor`의 출력(사람용, `--json`)은 바뀌지 않았습니다.
  - `audit`은 장부에 기록된 로그를 모두(증거를 준 것이든 아니든) 다시 대조합니다. 그 가운데 하나에서라도 위반이 나오면 새 진단 `monitored-violated`(`위반`, error)로 로그와 위반의 문안을 짚고, 위반이 가리킨 문장(시연에서는 L1, A1)의 `monitored`를 다른 로그가 다시 만들었어도 무효로 하고, 종료 코드 1로 끝납니다. 문장을 가리키지 않는 위반(진술에 없는 출력, 빠진 출력)도 감사를 실패시키지만 다른 문장의 증거는 건드리지 않습니다. 로그를 대조한 차례는 상관없습니다. 장부가 다른 판의 진술에 대한 것이면(`ledger-stale`) 옛 로그를 다시 대조하지 않습니다.
  - 진단은 결과의 기존 목록 `voids`에 들어가므로 결과 꼴의 판(`format` 3)은 그대로입니다. `guide-ai.md` §8에 새 결과 행 `violated-run`과 금지되는 수리 `edit-log`("위반이 관측된 운영 로그를 지우거나 고친다.")를 더했습니다(`tools/diagnostics_table.py`로 생성).
- **걷지 않은 `test`.** 장부의 `test` 기록이 무작위 실행을 하지 않았으면(`--walks`나 `--length`가 0 이하) 감사가 그 `tested`를 다시 돌리지 않고 무효로 합니다(`tested-void`의 새 이유 `no-walks`: "장부의 테스트는 무작위 실행을 하지 않았습니다(--walks 0 --length 0). 걷지 않은 테스트는 tested 로 치지 않습니다"). `test` 자신의 동작과 출력은 그대로입니다. 최소값을 1보다 높일지는 정하지 않았습니다(PR의 남은 질문).

**바뀐 기대 출력.** 소유자가 허용한 둘입니다.

- `prototype/demo_output.txt` 9절과 적합성 사례 `c01-demo-9-audit`: 감사가 `위반  로그 log_late.jsonl …` 줄과 위반 두 건의 문안을 보이고, A1과 L1이 "미달"(L1은 `checked up to small`만), 결과 줄이 "결과: 실패. 요구 증거 미달 2건. 기록된 로그 1개에서 위반이 관측되었습니다.", 종료 코드 1입니다. 8절까지는 그대로입니다.
- `c03-json-demo-9-audit`: 위의 `--json` 판입니다. `voids`에 `monitored-violated`가 들고 종료 코드 1입니다.

**적합성 사례와 시험.** 닫은 구멍마다 사람용과 `--json` 사례를 더했습니다.

- `c20-evidence-monitor-violated`, `c20-evidence-json-monitor-violated`: 위반을 본 로그를 먼저, 좋은 로그를 나중에 대조한 장부(시연과 반대 차례)에서도 감사가 실패합니다.
- `c20-evidence-tested-no-walks`, `c20-evidence-json-tested-no-walks`: 사건 40개 뒤 환불을 잃는 구현(`tests/fixtures/c20_impl_late_loss.py`)을 `--walks 0 --length 0`으로 대조한 `tested`가 무효이고 감사가 실패합니다.
- `tests/test_c20_evidence.py`에 시험 일곱을 더했습니다(위반을 본 실행의 기록, 두 차례, 위반 로그만 있는 장부, 문장을 가리키지 않는 위반, 낡은 장부, `--walks 0`·`--length 0`의 세 꼴, 한 걸음이라도 걸은 `test`). 기존 시험 `test_logs_with_the_same_name_in_two_folders`는 "위반이 있는 로그는 기록하지 않는다"에 기대 감사의 통과를 기대했으므로, 소유자의 결정대로 감사가 `late/log_ok.jsonl`의 위반을 짚고 실패하는 것을 기대하도록 고쳤습니다. 같은 이름의 다른 로그가 좋은 로그의 증거를 무효로 만들지 않는다는 원래의 뜻은 그대로 봅니다.

**다시 돌린 실험.** `python3 -m tests.c20_finish_experiments`의 두 줄이 바뀌었습니다. 이 기록에 닫힌 구멍의 사례 이름과 무효의 이유를 찍게 했습니다.

- 4-late(시연의 둘째 로그 뒤의 감사): `audit` 종료 코드 0, L1 충족 → 종료 코드 1, `위반  로그 log_late.jsonl …`, L1 미달
- 4-weak(`--walks 0 --length 0`으로 만든 늦은 버그 구현의 `tested`): `audit` 종료 코드 0 → 종료 코드 1, `tested 증거를 무효로 처리했습니다: 장부의 테스트는 무작위 실행을 하지 않았습니다…`, lifecycle 미달

`python3 -m tests.c20_evidence_experiments`와 `python3 -m tests.c20_compare_experiments`의 출력은 `main`과 같습니다(임시 폴더 이름과 해시를 뺀 비교). 발견 4에서 열린 채로 남은 것은 보류한 둘(w0의 승인 `audit` 종료 코드 0, `monitored`의 로그 위조)입니다. 위반을 본 로그 파일을 지우면 감사가 그 위반을 다시 대조하지 못하는데(지금은 증거를 주지 않은 로그가 없어지면 건너뜁니다), 이것은 로그 위조와 같은 갈래로 보고 고치지 않았습니다.

**문서.** `README.md`의 증거 문단, `docs/guide-ai.md` 3절의 감사 문단, `tests/README.md`의 증거 단위 사례 표를 맞췄습니다. 코드의 머리말(`evidence.py`, `monitor.py`)도 고쳤습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 발견 4 수리(감사가 위반을 본 로그와 걷지 않은 `test`를 증거로 치지 않음)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `evidence.py`, `monitor.py`, `registry.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 3절(감사가 위반을 본 로그를 다시 대조하고 걷지 않은 `test`를 치지 않음)과 8절(새 결과 행 `violated-run`, 금지되는 수리 `edit-log`)이 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 9절의 감사가 `log_late.jsonl`의 위반을 짚고 A1과 L1을 미달로 보이며 종료 코드 1로 끝납니다. 8절까지는 그대로입니다.

## 선별 표: goethe-lang 4

재실험(`python3 -m tests.c20_finish_experiments`): 위반을 관측한 `monitor`(시연의 둘째 로그) 뒤의 감사가 `monitored-violated`와 A1·L1 미달로 `audit` 종료 코드 1로 닫힘(사례 `c01-demo-9-audit`, `c03-json-demo-9-audit`, `c20-evidence-monitor-violated`, `c20-evidence-json-monitor-violated`). `--walks 0 --length 0`으로 만든 늦은 버그 구현의 `tested`가 무효로 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-tested-no-walks`, `c20-evidence-json-tested-no-walks`). 남은 열림은 보류한 w0과 `monitored`의 로그 위조
