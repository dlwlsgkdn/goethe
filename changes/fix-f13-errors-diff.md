작업: C-20 발견 13
제목: 오류 줄에 파일과 줄 번호를 붙이고, diff 가 새 쪽의 어휘·범위·resting 을 봄 (0.2.0 전의 수리)
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 발견 13 가운데, 소유자가 2026-11-24에 0.2.0 전에 닫기로 한 두 부분을 닫은 수리입니다(C-20 마무리 PR #33이 열린 부분으로 적은 `13-line`과 `13-equiv-*`). 불변식을 항진식으로 바꾼 변경의 분류(`13-taut`)는 보류한 설계 부분이라 건드리지 않았고, 식 안의 한글 이름을 받을지(`13-hangul`)도 그대로 문법의 결정으로 남았습니다. 오류 줄의 자리만 고쳤습니다.

#### (가) 사람용 출력의 오류 줄에 파일과 줄 번호

- **꼴.** 사람용 출력의 `오류: …` 줄과 맨 앞의 `주의: …` 줄은 라벨 뒤에 `--json`의 `location`과 같은 자리를 `<파일>:<줄>: `로 붙입니다(예: `오류: small.world:5: 세계 파일을 해석하지 못했습니다: …`). 줄을 모르면 `<파일>: `이고, 자리에 파일이 없거나 명령줄의 인자 오류(`kind`가 `usage`인 `file-not-found`, `bad-arguments`)이면 붙이지 않습니다. 권고 꼴 `파일:줄`을 따랐습니다. 저장소에서 검사기 출력의 자리를 적는 꼴은 주의 하나(`comment-in-text`)의 문안 안에 있던 `<파일> <줄>번째 줄:`뿐이었고, 정해 둔 꼴은 아니어서 그 문안에서 파일과 줄을 빼고 같은 머리를 붙였습니다. `check`의 `  오류  [I2] …` 같은 결과 줄은 바꾸지 않았습니다.
- **비어 있던 자리를 채움.** `--json`의 `location`이 비던 오류에 자리를 붙였습니다. 식을 평가하다 난 오류(`unknown-name`, `unknown-define`, `unknown-field`, `untracked-count`, `bad-collection`, `unknown-instance`)는 그 식이 적힌 문장이나 행의 자리입니다(`Model.truth`). 어휘의 정의 본문에서 났으면 어휘 파일의 그 정의 줄(`Model.defined`, 정의의 호출), 사건의 효과에서 났으면 어휘 파일의 그 `effect:` 줄, `monitor`가 기한의 식을 평가하다 났으면 `check`와 같은 기한 문장의 자리입니다. 식 안의 한글 이름 오류(`expr-syntax`의 `ascii-name`)는 줄이 없던 것을 그 문장의 줄로, `per-line-list`는 파일이 없던 것을 기능 파일로 채웠습니다.
- 줄이 없는 오류: `no-lifecycle-field`, `unknown-list-entity`(어휘 파일 전체에 걸린 오류), `truncated`(범위 파일), `impl-*`(구현 파일), `ledger-syntax`(장부 파일)는 파일만 붙습니다. `bad-arguments`, `internal-error`는 자리가 없습니다.

#### (나) `diff`의 불건전한 "동치"

예전 `diff`는 이전 진술의 어휘와 범위를 양쪽에 쓰고 새 진술만 자체 검사해서, 새 쪽 어휘와 범위의 변경과 `resting`의 변경을 보지 못했습니다(보고서의 S/sound/s7, S/defects/runs/B1).

- **두 진술의 자체 검사.** 두 진술을 각자의 폴더에서 읽은 어휘와 범위로 `check`처럼 검사합니다(닫힘, 유한 범위 탐색, 예시. 장부에는 쓰지 않음). 어느 한쪽이라도 통과하지 못하면 그 오류를 `<파일>:<줄>:`과 함께 보이고 종료 코드 1이며, 판정은 "동치"가 되지 않습니다(다른 차이가 없으면 "check 를 통과하지 못한 진술이 있어 동치를 판정하지 않습니다"). 종료 코드 1은 기존 정의("자체 검사의 실패")를 그대로 따랐습니다. 사람용 출력의 절 이름이 "새 진술의 자체 검사"에서 "두 진술의 자체 검사 (각자의 어휘와 범위로)"가 되었습니다.
- **어휘·범위·`resting`의 변경.** 어휘 파일이나 범위 파일의 내용(주석과 빈 줄, 빈칸의 차이를 뺀 줄)이 바뀌었으면 보증의 변화에 "변경"으로 보입니다(새 코드 `vocabulary-changed`, `world-changed`. 자리는 새 쪽 파일의 처음 바뀐 줄). `resting`은 `lifecycle`의 딸린 절로 견주어 바뀌면 `clause-changed`("변경")입니다. 어휘와 범위의 변경을 강화와 약화로 나누는 규칙이 기존 문서에 없어서 보수적으로 "변경"(동치 아님, 다른 문제가 없으면 종료 코드 0, 재승인 필요)으로 두었습니다.
- **동작의 차이.** 이전 범위에서 견주고, 새 진술은 새 어휘로 그 범위를 다시 읽어 돌립니다. 새 어휘로 이전 범위를 읽지 못하거나, 이전 예시의 개체나 생애 주기 대상의 인스턴스가 달라지면 견주지 않고 참고(`behaviour-uncompared`)를 보이며, 이전 예시는 새 진술의 범위에서 돌립니다. 범위가 바뀐 새 진술은 이전 범위에서도 탐색합니다. 범위를 바꿔 실패를 감추지 못하게 하려는 것이고, 예전 `diff`가 새 진술을 이전 범위로 검사하던 보증을 그대로 둡니다.
- 같은 문안의 주의는 자리까지 같을 때만 한 번 보입니다(예전에는 문안만 견주어, 자리를 문안에서 뺀 `comment-in-text`가 두 기능 파일에 있으면 하나가 빠졌습니다).
- 이 PR의 독립 검토(검토 셋과 반박 검증)가 찾은 것을 고쳤습니다. 들여쓰기만 바꾼 어휘를 내용이 같다고 보아 "동치"(종료 코드 0)였던 것(들여쓰기는 어휘의 블록을 가릅니다), 새 어휘가 생애 주기의 대상을 바꿀 때의 `KeyError`, 위의 주의의 중복 제거, 새 쪽 자체 검사의 자리가 이전 쪽 어휘 파일을 가리키던 것, 효과와 감시의 평가 오류의 자리입니다.
- `--json`의 꼴(판 3)은 그대로입니다. 키를 더하지 않았고, `self_check`에 이전 진술의 문제도 들고(어느 쪽인지는 `location.file`), 동작을 견주지 못하면 `behaviour`가 `null`입니다. `result.py`의 판의 내력에 적었습니다.

#### 재실험

- `python3 -m tests.c20_finish_experiments`: `13-line`(기능·어휘·범위·평가 오류)이 모두 `오류: <파일>:<줄>: …`, `13-hangul`의 오류 줄에도 줄이 붙음. `13-equiv-vocab`, `13-equiv-world`, `13-equiv-resting`이 "판정: 동치", 종료 코드 0에서 "동작 또는 보증이 달라졌습니다", 종료 코드 1로 닫힘(각각 어휘·범위·`resting`의 "변경"과 자체 검사의 실패). 나머지 줄은 그대로입니다.
- `python3 -m tests.c20_compare_experiments`: `13-taut`(항진식, "변경" 셋, 종료 코드 0)은 그대로 열림(보류한 설계 부분). 오류 줄이 있는 `7-forge`, `12-typo`만 머리에 자리가 붙었습니다.

#### 적합성 사례와 시험

- 새 사례 33개(`c20-f13-`, 사람용 21개와 `--json` 12개): 오류 줄의 자리 10개(기능, 어휘, 범위, 식의 평가, 어휘 정의·효과의 평가, 감시의 평가. 앞의 넷의 `--json` 판은 C-03의 사례), `diff` 23개(어휘 s7, 범위 B1, `resting`, 들여쓰기만 바꾼 어휘, 생애 주기 대상의 변경, 견주지 못한 동작, 두 진술 모두의 실패, 이전 진술의 실패, 범위로 감춘 실패와 각 `--json` 판, 통과하는 `resting`·범위·어휘의 변경, 주석만 바꾼 어휘의 "동치", 두 파일의 같은 주의). 고정 자료는 `tests/fixtures/c20_f13/`입니다.
- 적합성 실행기의 `inputs` 줄은 `<경로> <놓을 곳>`으로 하위 폴더에 놓을 수 있습니다(`diff`의 새 진술 옆에 다른 어휘와 범위를 두려고). 세 실행기(`tests.conformance`, `test_c21_contract`, `test_diagnostics`)가 같은 함수(`conformance.place_inputs`)를 씁니다.
- 바뀐 기대 출력 18개: 사람용 오류·주의 줄 `c01-parse-error`, `c03-lint`, `c03-many-errors`, `c20-compare-test-forge`, `c21-feature-header`. 자리가 채워진 `--json` `c03-json-form-errors`(한글 이름의 줄), `c03-json-unknown-define`, `c03-json-unknown-field`, `c03-json-unknown-name`, `c03-json-untracked-count`, `c06-json-bad-collection`, `c06-json-unknown-instance`, `c06-json-per-line-list`(파일). 문안에서 파일과 줄을 뺀 `c03-json-lint`(`comment-in-text`). `diff`의 절 이름과 자체 검사 줄의 자리 `c01-demo-6-diff`, `c06-booking-diff`, `c20-compare-diff-no-drop`, `c20-compare-diff-weakened`. 그리고 `prototype/demo_output.txt`의 시연 6절.
- 단위 시험의 기대 글 다섯 곳(`test_c06_domains`, `test_c20_evidence`, `test_c21_contract`, `test_diagnostics`, `test_harness`)을 새 꼴에 맞췄습니다. `test_diagnostics`는 오류·주의 줄이 `location`의 자리를 붙이는지까지 봅니다.
- `docs/guide-ai.md` §8의 생성 구간에 새 코드 셋이 들어갔습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 이 수리에 맞춰 `site/`를 다시 찍고, 자체 검사 한 항목의 비교를 새 출력에 맞췄습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본 가운데 고친 것은 `static/selftest.js`의 그 항목뿐이고 `press/`, `frames/`, 작업실은 그대로입니다.

- **자체 검사(`static/selftest.js`)의 "직전 판과 견주기".** 소유자가 맥에서 돌린 브라우저 selftest가 이 PR의 머리(`a2f9b6a`)에서 50개 가운데 이 항목 하나로 실패했습니다. 작업실은 바꾼 원고를 칸의 이름(`place_order.goethe`)으로, 직전 판을 `place_order.직전.goethe`로 돌리는데, `diff`의 자체 검사 줄에 `<파일>:<줄>:`이 붙으면서 데모(`place_order_v2.goethe:12:`)와 파일 이름만 달라졌습니다. 예전 비교는 첫 줄("의미 diff: A → B")만 떼고 견주었습니다. 이제 첫 줄과, 줄마다의 자리 머리 `<파일>:<줄>:`에서 파일 이름만 떼고 견줍니다. 줄 번호와 나머지 글자, 종료 코드는 그대로 견주고, 항목 이름도 "데모의 diff 와 같다 (첫 줄과 자리 머리의 파일 이름만 빼고, 줄 번호는 견줌)"로 사실에 맞췄습니다. 작업실과 같은 이름으로 네이티브 CLI에서 다시 돌려 보니 옛 비교는 다르다고, 새 비교는 같다고 나왔습니다. 같은 꼴의 비교는 다른 항목에 없습니다. 교정지(`frames.json`)와 들인 원고(`selftest.json`)는 작업실이 빌드와 같은 이름으로 돌리고, 실험 페이지(`lab/`)는 데모의 명령과 이름 그대로 돌립니다.

- **엔진**(`site/engine/goethe_lang/`): `diff.py`, `model.py`, `registry.py`, `result.py`, `syntax.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md` §8의 "변경" 행에 새 코드 셋이 들어갔습니다.
- **틀의 견본**(`site/engine/frames.json`)과 **자체 검사의 기대 출력**(`site/engine/selftest.json`): "쓸 수 없는 것"과 공통 함정의 `오류:` 결과 줄에 `<파일>:<줄>:`이 붙었습니다. 작업실의 판정 줄은 `오류:`로 시작하는 줄을 그대로 보이므로 그 줄에도 자리가 보입니다(판정 줄 아래의 "틀린 자리"는 그대로입니다).
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 시연 6절의 자체 검사 절 이름과 줄의 자리가 바뀌었습니다.

## 선별 표: goethe-lang 13

재실험(`python3 -m tests.c20_finish_experiments`): 사람용 출력의 오류 줄에 파일과 줄 번호가 없던 것 닫힘. `오류:`·`주의:` 줄이 `--json`의 `location`과 같은 `<파일>:<줄>:`을 붙이고, 비어 있던 평가 오류의 `location`도 채움(사례 `c20-f13-line-forms`, `c20-f13-line-vocab`, `c20-f13-line-world`, `c20-f13-line-eval`, `c20-f13-line-define`, `c20-f13-line-effect`, `c20-f13-line-monitor`과 각 `--json` 판, `c03-json-unknown-name`). 새 쪽의 어휘·범위나 `resting`을 바꾼 변경을 `diff`가 "동치"(종료 코드 0)로 판정하던 것 닫힘. 두 진술을 각자의 어휘와 범위로 자체 검사해 한쪽이라도 실패하면 종료 코드 1, 어휘·범위·`resting`의 변경은 "변경"(사례 `c20-f13-diff-vocab`, `c20-f13-diff-world`, `c20-f13-diff-resting`, `c20-f13-diff-vocab-indent`, `c20-f13-diff-world-hide`, `c20-f13-diff-old-fails`, `c20-f13-diff-both-fail`과 각 `--json` 판). 불변식을 항진식으로 바꾼 변경의 분류와 한글 이름을 받을지는 그대로(보류한 설계 부분, 문법의 결정)
