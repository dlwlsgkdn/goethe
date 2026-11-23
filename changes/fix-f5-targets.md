작업: C-20 발견 5
제목: 이 기능 안에서 판정할 수 있는 기능 사이의 참조 셋을 오류로 닫음(발견 5의 남은 부분 가운데 찾는 범위와 무관한 것)
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 발견 5("대상 없는 `handled by`·`given`은 오류") 가운데 마무리 PR #33이 열림으로 적은 부분을 고쳤습니다. 소유자가 2026-11-24에 발견 5의 열린 부분을 0.2.0 전에 닫기로 정했고, 이 PR은 그 가운데 기능을 찾는 범위와 무관하게 이 기능 안에서 판정할 수 있는 셋만 닫습니다. 다른 기능을 가리키는 참조(보고서의 s5)는 같은 날 소유자가 0.2.0 범위에서 빼 보류로 옮겼습니다(아래 "보류로 옮긴 부분"). 예시와 시연의 출력, 기존 적합성 사례의 기대 출력은 바뀌지 않았습니다.

- **닫은 셋.** 닫힘 검사(`check [1/4]`)가 오류로 보고하고 `check`가 종료 코드 1로 끝납니다. 진단 코드 셋을 더했고, 기존 코드(`handled-no-target`, `given-form`, `given-unknown-statement`)와 같은 꼴과 같은 §8 행(`references`)을 씁니다.
  - `handled-form`: `handled by` 뒤가 기능 이름 하나(머리 줄 `feature <이름>`과 같은 꼴)가 아닙니다. 예: `handled by refund order`
  - `handled-self`: `handled by`가 이 기능 자신을 가리킵니다. 예: `PlaceOrder`의 `handled by PlaceOrder`
  - `given-circular`: `given`이 그 문장 자신을 가리킵니다. 예: I1의 `given PlaceOrder.I1`. 같은 기능의 다른 문장(`given PlaceOrder.I3`)은 그대로 받습니다.
- **넘김 참고.** `handled-form`이나 `handled-self`가 난 행에는 "… 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다"(`handed-off`) 참고를 붙이지 않습니다. 이름 없는 `handled by`(`handled-no-target`)와 같습니다.
- **적합성 사례.** 셋마다 사람용과 `--json` 판을 더했습니다. `c20-handled-self`, `c20-handled-form`, `c20-given-circular`과 `c20-json-handled-self`, `c20-json-handled-form`, `c20-json-given-circular`입니다. 고정 자료 `tests/fixtures/c20_handled_self.goethe`, `c20_handled_form.goethe`, `c20_given_circular.goethe`는 `prototype/place_order.goethe`에서 한 군데만 바꿨습니다. `tests/test_c20_model.py`에 같은 구멍과, 목록 안의 자기 참조, 꼴이 틀린 이름이 자기 참조로 겹쳐 보고되지 않음, 넘김 참고가 붙지 않음, 같은 기능의 다른 문장과 다른 기능을 가리키는 참조는 그대로 통과함을 시험으로 더했습니다.
- **기록.** `tests/c20_finish_experiments.py`의 `5-self` 세 줄이 이제 `check 종료 코드 1`과 지키는 사례의 이름을 찍습니다(마무리 PR #33 때는 셋 모두 종료 코드 0). `5-s5`는 여전히 종료 코드 0입니다.
- **문서.** `docs/guide-ai.md` §8의 결과 표(생성 구간)에 새 코드 셋, §10의 "기능 사이의 검사"에 새로 보는 것을 적었습니다. `tests/README.md`의 C-20 모델 단위 표에 사례를 더했습니다. README의 "지금 되지 않는 것"(넘겨받거나 기댄 기능이 실제로 있는지는 보지 않음)은 그대로 맞습니다.

**보류로 옮긴 부분(소유자 결정 2026-11-24, 0.2.0 범위 밖).** 보고서의 s5인 `handled by NoSuchFeature`와 `given Nonexistent.I99`는 여전히 `check` 종료 코드 0입니다. 다른 파일의 기능을 찾는 범위와 예시의 없는 대상(`RefundOrder`, `Inventory.I2`)은 파일 사이의 참조를 어떻게 해석할지라는 모듈 설계의 문제라서, 소유자가 0.2.0 범위에서 빼 보류로 옮겼습니다. 옮길 곳은 정해지지 않았습니다. 예시는 그대로 둡니다.

이 결정의 근거가 된 사실은 이렇습니다. 처음 권고안(검사하는 파일 안에서 찾고, 찾지 못하면 이름을 짚는 오류)을 사본에서 돌려 보니, 기능 파일 하나에는 기능이 하나뿐이라 다른 기능을 가리키는 참조가 모두 오류가 되었습니다. 기준 예시 `place_order.goethe`(와 `place_order_v2.goethe`, `place_order_missing_row.goethe`, playground의 연구 사본들)의 `handled by RefundOrder`, `given Inventory.I2`도 저장소에 없는 대상이어서 오류가 되고, `main` `9df370d`(PR #33 병합)의 적합성 사례 128개 가운데 79개가 실패했습니다(시연의 `c01-demo-*` 9개 가운데 `check`, `test`, `diff`, `audit`의 6개 포함). 또 저장소에는 이미 다른 파일을 찾는 규칙이 있습니다(`uses <어휘>`는 같은 폴더의 다른 파일에서 어휘를 찾고, 범위는 같은 폴더의 `small.world`이며, 어휘의 `since PlaceOrder.I1`은 기능을 가리킵니다).

보류는 0.2.0이 닫는다고 말하는 범위를 줄이는 계획의 변경이고, 검사기와 진술의 보증을 낮추지 않습니다(이 PR 전에도 다른 기능을 가리키는 참조의 대상은 보지 않았습니다). 그래서 `약화:`는 `없음`입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-20 발견 5(이 기능 안에서 판정할 수 있는 기능 사이의 참조 셋을 오류로 닫음)에 맞춰 `site/`를 다시 찍었습니다(`goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `check.py`, `closure.py`, `registry.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 8절(결과 표의 코드 셋)과 10절(기능 사이의 검사)이 바뀌었습니다.
- 틀 견본과 실험 페이지의 기대 출력(`frames.json`, `lab/expected.json`)은 그대로입니다.

## 선별 표: goethe-lang 5

재실험(`python3 -m tests.c20_finish_experiments`): 이 기능 안에서 판정할 수 있는 셋이 `check` 종료 코드 1로 닫힘. 자기 자신에게 넘기는 `handled by PlaceOrder`(사례 `c20-handled-self`, `c20-json-handled-self`), 꼴이 틀린 `handled by refund order`(사례 `c20-handled-form`, `c20-json-handled-form`), I1의 `given PlaceOrder.I1`(사례 `c20-given-circular`, `c20-json-given-circular`). 보고서의 s5(`handled by NoSuchFeature`, `given Nonexistent.I99`. `check` 종료 코드 0)는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 다른 파일의 기능을 찾는 범위와 예시의 없는 대상(`RefundOrder`, `Inventory.I2`)은 파일 사이의 참조 해석이라는 모듈 설계의 문제. 옮길 곳 없음. 예시는 그대로
