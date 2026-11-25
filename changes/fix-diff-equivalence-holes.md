작업: 없음(프로젝트 세션이 분배한 검사기 수리)
제목: 의미 diff의 "동치"가 보지 못하던 구멍 셋의 수리(문법 동결 안의 버그 수정)
약화: 없음
상태: C-25 완료

## 모듈: goethe-lang (끝자리)

PR #45(C-22)가 "프로젝트 세션에 넘길 것 > 검사기에서 찾은 것" 1~3으로 적은 `diff`의 구멍 셋을 고쳤습니다. 소유자가 2026-11-25에 셋 다 고치기로 선별했습니다. 새 구문은 없고 지금 진술에 적힌 글을 견주는 버그 수정입니다. 예시(`place_order.goethe`, `place_order_v2.goethe`, `commerce.goethe`, `small.world`)와 시연(`demo_output.txt`)은 그대로이고, 시연의 `diff` 출력도 한 글자도 바뀌지 않았습니다.

- **(1) 판정 줄과 예시의 충돌.** 판정 줄이 예시와의 충돌을 보지 않아, 충돌이 있어도 "판정: 동치"를 찍고 종료 코드 1로 끝났습니다. 이제 약화, 달라진 동작이나 보증, 자체 검사의 실패 다음 차례로 충돌을 보아 "사람이 이전에 답한 예시와 충돌해 동치를 판정하지 않습니다 (E3)"를 찍습니다. 판정이 "동치"이면 종료 코드는 늘 0입니다. 새 진술의 자체 검사가 이전 예시와 번호, 사건열, `expect`가 같은 예시를 건너뛰는 것은 어휘와 범위가 모두 그대로이고 동작을 견줄 수 있을 때로 좁히고, 번호가 아니라 그 셋으로 골라 번호만 같은 다른 예시는 건너뛰지 않습니다. 그때 건너뛴 예시는 같은 글을 같은 어휘로 읽어 같은 범위의 충돌 절에서 돌고, 충돌은 이제 판정 줄과 종료 코드에 듭니다. 예전에는 범위만 그대로이면 건너뛰어서, 어휘가 바뀌어 같은 글의 예시가 새 어휘로 다르게 읽히면(이전 어휘에만 있던 엔티티의 복수형 따위) 새 진술의 `check`가 그 예시에서 실패해도 어디에도 나오지 않았습니다. 판정 줄을 만드는 일은 `diff.verdict`로 떼었습니다.
- **(2) 동작을 바꾸지 않는 글.** 동작의 비교가 보지 않던 글을 견주어 보증의 변화에 보입니다.
  - 생애 주기 표의 칸(상태, 사건)마다 끝을 견줍니다. 두 쪽 모두 `ignored`, `impossible since`, `handled by`로 끝나는 칸에서 `handled by`의 대상, `impossible since`의 근거, `ignored`와 `handled by` 사이가 바뀌면 새 진단 `ending-changed`("변경  lifecycle #8: Paid 에서 Cancel 의 끝이 바뀌었습니다: handled by RefundOrder → handled by Refunds")입니다. `impossible since`로 끝나던 칸이 다른 끝(전이 행 포함)이 되면 `impossible-removed`("약화", 종료 코드 1), 거꾸로 새로 `impossible since`가 되면 `impossible-added`("강화")입니다. 그런 칸은 가정 때문에 도달하지 않아 동작의 비교에 나오지 않고, 도달 가능한 칸과 함께 쓴 행으로 옮기면 `check`의 공허함에도 걸리지 않습니다. 전이 행과 `ignored`·`handled by` 사이를 오간 칸은 예전처럼 동작으로만 견줍니다(도달하면 동작이 다르므로). 칸마다 견주므로 행의 번호를 바꾸거나 행을 나눠도 칸의 끝이 같으면 나오지 않고, 같은 두 행 사이의 같은 변경은 한 줄로 묶습니다. `impossible since`의 근거는 적은 차례를 빼고 봅니다.
  - `observes`의 `received`, `emitted`, `state` 목록, 생애 주기의 대상(어휘에 묶인 대상이어서 머리줄에 적지 않아도 같음), 기능의 이름과 `uses`는 `clause-changed`의 "변경"입니다(`observes: state 이(가) 바뀌었습니다: …`).
  - `approved:` 줄은 승인하는 쪽으로 바뀌면 `clause-changed`의 "변경"이고, `unapproved`로 되돌린 것은 새 진단 `approval-reset`("참고")이어서 판정에 세지 않습니다. 진술을 고치면 `approved:` 줄을 `unapproved`로 되돌리라고 `guide-ai.md` 1절이 시키므로, 그것까지 "변경"으로 세면 AI가 고친 진술은 리팩터링이라도 "동치"가 될 수 없습니다. 이 진단은 §8 표에 새 행(`approval-reset`)을 두었습니다.
  - 예시는 문장처럼 견줍니다. 지우면 `statement-removed`의 "약화"(종료 코드 1), 더하면 "추가", 사건열을 바꾸면 "변경", `expect`를 바꾸면 `clause-changed`의 "변경"입니다. 예시의 번호만 바꿔도 지우고 더한 것으로 보입니다.
  - 같은 번호의 문장이 다른 절로 옮겨 가면 새 진단으로 보입니다. 가정·타이머·불변식·기한을 `delegated`나 `outside`로 옮기면 `statement-moved-out`("약화", 종료 코드 1. 금지되는 수리 `move-out`), 거꾸로는 `statement-moved-in`("강화"), 그 밖(가정과 타이머 사이, `delegated`와 `outside` 사이)은 `statement-moved`("변경")입니다. 예전에는 글과 요구 증거가 같으면 절이 바뀌어도 "동치"였습니다(둘째 검토가 찾은 것).
  - 예시는 같은 번호의 다른 문장과 짝짓지 않습니다. 번호가 겹쳐도(`check`는 주의만 냅니다) 하나가 다른 하나를 덮지 않습니다. 뒤에 나온 것은 `<번호> (<절> <n>번째)`의 이름으로 견줍니다. 처음 수리에서는 예시를 문장과 한 이름표에 넣어, 예시의 번호가 불변식 I5와 같으면 I5의 약화가 가려져 "동치", 종료 코드 0이었습니다(수리 전의 `main`은 "약화"로 보였으므로 처음 수리가 만든 회귀입니다. 독립 검토가 찾았습니다). 같은 번호의 문장끼리 뒤의 것이 앞의 것을 덮던 것(수리 전부터)도 함께 고쳤습니다.
  - §8 표의 `약화` 행(`weakened`)의 금지되는 수리에 "사람이 답한 예시를 고치거나 지운다"(`edit-examples`)를 더했습니다.
- **(3) 어휘와 범위를 함께 바꿔 감춘 실패.** 범위가 바뀌면 새 진술을 이전 범위에서도 탐색하는데, 새 어휘로 이전 범위를 읽지 못하면 이 탐색을 건너뛰어, 어휘와 범위를 함께 바꿔 범위를 줄이면 실패를 감출 수 있었습니다(종료 코드 0). 이제 그때 자체 검사에 새 진단 `old-world-unexplored`("범위가 바뀌었는데 새 어휘로 이전 범위를 읽지 못해 새 진술을 이전 범위 small.world 에서 탐색하지 못했습니다 …", 오류)가 나오고 종료 코드 1입니다. 새 어휘로 이전 범위는 읽었지만 생애 주기 대상의 인스턴스가 달라져 동작을 견주지 못한 경우에는, 읽은 이전 범위에서 새 진술을 탐색합니다(예전에는 탐색하지 않았습니다). 그 범위를 새 어휘로 탐색하지 못하면(이전 어휘로는 보지 않던 개체가 재고에 없는 품목을 담는 따위) 멈추지 않고 같은 `old-world-unexplored` 오류로 남깁니다. §8 표에 행 `unexplored`(늘 사람에게 물음)를 더했습니다. 할 일은 어휘의 변경과 범위의 변경을 나눠 `diff`를 따로 돌리는 것이고, 나눌 수 없으면 새 범위가 이전 범위의 개체를 모두 담는지 사람이 확인합니다.
- **결과의 꼴.** `--json`의 키는 더하지 않았고 `format`은 3 그대로입니다. 새 진단은 `guarantees`(`ending-changed`, `impossible-removed`, `impossible-added`, `approval-reset`, `statement-moved-out`, `statement-moved-in`, `statement-moved`, 위의 `clause-changed`, 예시의 `statement-*`)와 `self_check`(`old-world-unexplored`)에 듭니다. 칸의 진단은 자리에 행과 줄을, 예시와 `observes`의 진단은 절을 적습니다.
- **문서.** `docs/guide-human.md` §8의 "'동치'여도 직접 읽을 것" 목록을 고친 동작에 맞게 범위 밖의 동작, 검사기가 읽고 버리는 딸린 절(기한·가정의 `given`, 위임·관할 밖·예시의 `requires`, `since`), 행의 번호와 나눔 셋으로 줄이고, 절을 옮긴 문장을 보증의 변화에 더하고, "동치"가 말하는 것에 표의 끝, `observes`의 목록, 예시, 기능의 머리를 더했습니다. 판정의 차례와 "동치이면 종료 코드 0", 어휘와 범위를 함께 바꿨을 때의 오류와 나눠 돌리는 법, 자체 검사가 건너뛰는 예시를 적고, `handled by`의 대상만 바꾼 `diff`의 출력 예(표지 붙음)를 더했습니다. 소유자의 이 작업 지시로 고쳤습니다(작업 문서 §2의 6은 `guide-human.md`를 C-22의 몫으로 둡니다). README의 "명령" 표 `diff` 행에 종료 코드 1의 세 까닭과 "동치"의 조건을 적고, "빠른 시작"의 `diff` 블록에 자체 검사의 두 오류와 판정 줄을 더했습니다(PR #45의 넘길 것). `docs/guide-ai.md`는 §8의 생성 구간을 다시 만들고 §10에 "의미 diff" 항목을 더했습니다.
- **시험.** 새 단위 시험 `tests/test_fix_diff.py`(33개)입니다. 처음 18개는 수리 전에 먼저 썼고, 그때 13개가 실패했습니다. 그 가운데 다섯은 수리 전에도 맞던 동작(같은 진술은 동치, 근거의 차례만 바꾼 것은 동치, 어휘만 바뀐 것은 견줌, 감춘 실패가 실제로 있음, 건너뛴 예시가 충돌 절에 나옴)을 지킵니다. 나머지 열다섯(`ReviewTest`)은 수리 뒤의 독립 검토 세 차례가 찾은 것을 재현합니다. 첫째 검토의 아홉은 처음 수리에서, 둘째 검토의 넷은 첫째 검토를 반영한 판에서, 셋째 검토의 둘은 둘째 검토를 반영한 판에서 모두 실패했습니다. 새 적합성 사례 열여덟 개(`fix-diff-*`)가 같은 실험을 출력째로 고정합니다. 고정 자료는 `tests/fixtures/fix_diff/`에 있습니다.
- **바뀐 기대 출력.** 열세 사례입니다.
  - `c20-f13-diff-uncompared`, `c20-f13-json-diff-uncompared`: 구멍 3 그대로의 사례여서 `old-world-unexplored`가 나오고 종료 코드가 0에서 1로 바뀌었습니다. 사례의 설명도 고쳤습니다.
  - `c20-compare-diff-no-drop`, `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`: 고정 자료가 `unapproved`로 적혀 있어 `approved:` 줄의 "참고"가 한 줄 더 나옵니다. 판정은 그대로입니다.
  - `c20-f13-diff-vocab-indent`, `c20-f13-json-diff-vocab-indent`: 어휘가 바뀌었으므로 이전과 같은 예시 E2도 새 진술의 자체 검사에서 다시 돌아 "충돌 … E2"가 자체 검사 절에도 나옵니다. 판정과 종료 코드는 그대로입니다.
  - `c20-f13-diff-subject`, `c20-f13-json-diff-subject`: 생애 주기 대상의 "변경"(`Order.state → Stock.state`)이 한 줄 더 나옵니다.
  - `c20-f13-diff-world-hide`, `c20-f13-json-diff-world-hide`: `emitted`에서 뺀 `OrderRejected`가 "변경"으로 나옵니다.
  - `c03-json-diff-guarantees`, `c03-json-demo-6-diff`: "약화" 진단의 금지되는 수리에 `edit-examples`와 `move-out`이 더해졌습니다.

#### 이전 평가의 실험을 다시 돌린 결과

평가 보고서 v0.1.0의 발견 13의 실험(`tests/c20_finish_experiments.py`의 13-equiv 셋과 13-sat, 13-line 따위, `tests/c20_compare_experiments.py`의 13-remove, 13-lower, 13-taut, 13-w1)을 수리 전과 뒤에 이 브랜치의 사본에서 돌렸습니다. 두 스크립트의 출력은 수리 전과 마지막 수리 뒤가 글자까지 같습니다.

| 실험 | 수리 전 | 수리 뒤 | 발견 |
| --- | --- | --- | --- |
| 13-equiv-vocab, 13-equiv-world, 13-equiv-resting (s7·B1) | "달라졌습니다", 종료 코드 1 | 같음 | 닫힘(PR #36) 그대로 |
| 13-remove, 13-lower, 13-w1 | "보증이 약해졌습니다", 종료 코드 1 | 같음(diff 출력에는 `approved:` 줄의 "참고"가 더 나오지만 실험 스크립트가 고르는 줄이 아님) | 닫힘 그대로 |
| 13-taut (불변식을 항진식으로) | "달라졌습니다", 종료 코드 0 | 같음 | 보류 그대로(강화·약화를 가리는 규칙 없음) |
| 12-diff (drop 을 지운 변경) | "달라졌습니다", 종료 코드 0 | 같음(위와 같음) | 발견 12, 이번 범위 밖 |
| 13-sat, 13-line, 13-comma, 13-dash, 13-ex, 13-hangul | | 같음 | 이번 범위 밖 |
| 구멍 1 (`fix-diff-1-conflict`) | "판정: 동치", 종료 코드 1 | "달라졌습니다"(받는 사건의 "변경")와 충돌, 종료 코드 1. 충돌만 있으면 충돌을 말하는 판정 | 닫힘 |
| 구멍 2 (`fix-diff-2-*`) | 모두 "동치", 종료 코드 0(`fix-diff-2-example-id`는 수리 전에도 "약화", 처음 수리의 회귀) | "변경"이나 "추가"(종료 코드 0), 예시 삭제와 `impossible`이 빠진 칸은 "약화"(종료 코드 1) | 닫힘 |
| 구멍 3 (`fix-diff-3-hidden`, `c20-f13-diff-uncompared`) | "달라졌습니다", 종료 코드 0 | `old-world-unexplored`, 종료 코드 1 | 닫힘 |

열린 채로 남은 것은 범위 밖의 동작, 검사기가 읽고 버리는 딸린 절(기한·가정의 `given`은 PR #37의 N5로 소유자가 고치지 않기로 함. 위임·관할 밖·예시의 `requires`, `since`도 같음), 새 진술에만 있는 수신 사건의 행이 하는 일(목록의 "변경"으로는 보이지만 동작의 차이는 순서를 바꿔 돌려야 보임)입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 이 수리(의미 diff의 구멍 셋)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **엔진**(`site/engine/goethe_lang/`): `diff.py`, `registry.py`, `result.py`의 사본과 `manifest.json`의 해시가 바뀌었습니다.
- **청탁서**(`site/engine/brief.json`): 그대로 싣는 `guide-ai.md`의 8절(약화 행의 금지 목록과 새 코드, 새 행 `unexplored`와 `approval-reset`, 변경 행의 새 코드)과 10절("의미 diff")이 바뀌었습니다.
- 작업실의 [직전 판과 견주기]는 판정 줄을 그대로 싣고 종료 코드가 0이 아니면 붉게 칠하므로, 붉은 "판정: 동치"는 더 나오지 않습니다. 자체 검사(`static/selftest.js`)가 견주는 데모의 `diff` 출력(`place_order.goethe` → `place_order_v2.goethe`)은 바뀌지 않았습니다.
