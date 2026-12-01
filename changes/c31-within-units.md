작업: C-31
제목: `within`의 시간 단위(문법 제안 2, 결정 88)
약화: `diff`가 `within`의 기한을 초로 견주어, 초가 같고 단위만 바뀐 변경(`within 172800 seconds` → `within 2 days`)에는 사람의 재승인을 요구하지 않는다. 그 전에는 문장이 바뀌었다는 '변경'으로 재승인을 요구했다(결정 88의 6). 승인 기록(`.approval`)의 해시는 글에 묶이므로 감사는 그대로 맞지 않음을 잡는다
상태: C-31 완료

## 모듈: goethe-lang (끝자리)

**깨는 변경.** `within`의 기한은 이제 단위 다섯(`seconds`, `minutes`, `hours`, `days`, `weeks`)으로 쓰고, 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴(표준형)이 아니면 읽을 때의 오류(종료 코드 2)입니다(결정 88). 그 전에 받던 `within <n> seconds` 가운데 n이 0이 아니고 60으로 나누어떨어지는 것은 표준형이 아니어서, 다시 쓰기 전에는 `check`, `test`, `questions`, `monitor`, `audit`이 읽지 못합니다. 예외는 `diff`의 이전 진술 하나입니다.

옮기는 법:

- 기한의 초 n을 604800(`weeks`), 86400(`days`), 3600(`hours`), 60(`minutes`)의 차례로 나누어 보고, 처음 나머지 없이 떨어지는 단위로 씁니다. 하나도 떨어지지 않거나 n이 0이면 `seconds` 그대로입니다. 단위 낱말은 수가 1이어도 복수입니다. 예: `within 1209600 seconds` → `within 2 weeks`, `within 259200 seconds` → `within 3 days`, `within 86400 seconds` → `within 1 days`, `within 600 seconds` → `within 10 minutes`, `within 60 seconds` → `within 1 minutes`, `within 35 seconds`는 그대로입니다.
- 읽지 못하는 파일은 오류 `within-unit`이 줄과 표준형을 함께 보입니다(`L1: within 60 seconds 은(는) 표준형이 아닙니다. 표준형은 within 1 minutes 입니다(…)`). 그 표준형으로 고쳐 쓰면 됩니다. 기한의 뜻(초)은 바뀌지 않습니다.
- 다시 쓴 진술은 진술 해시와 승인 해시가 바뀌므로(해시의 셈은 그대로입니다) 그 진술의 증거를 명령을 다시 돌려 다시 쌓습니다. 승인 기록(`<기능>.approval`)이 있으면 감사가 승인 뒤의 변경으로 잡습니다. 승인 기록은 고치지 않고, `diff <옛 파일> <새 파일>`이 "판정: 동치"인 것을 보여 사람에게 다시 승인을 청합니다(언어 안내서 13장 6절).

바꾼 것:

- **읽기(`syntax.py`).** `within <n> <단위> of <사건>(<변수>): <조건>`을 읽습니다. IR의 기한에 초(`seconds`)와 함께 진술에 쓴 수와 단위(`amount`, `unit`)를 둡니다. 표준형이 아닌 꼴과 단수(`1 minute`)는 새 오류 `within-unit`이고, 다섯 밖의 낱말(`secs` 따위)은 예전처럼 `within-form`입니다. 0초는 `within 0 seconds`를 표준형으로 둡니다.
- **`diff`.** 이전 진술에 한해 결정 88 전의 글(`within <n> seconds`, 표준형이 아니어도)을 읽습니다. 새 진술의 옛 글은 오류입니다. 기한을 초로 견주어, 초가 같고 나머지 글도 같으면 바뀌지 않은 것으로 봅니다. 늘어난 기한은 새 진단 `deadline-extended`의 "약화"이고 종료 코드 1입니다(결정 46의 분류에 더함). 줄어든 기한과 기한 밖의 글의 변경은 지금처럼 `statement-changed`("변경")입니다.
- **`monitor`.** 기한 위반(`deadline-missed`)의 메시지가 기한을 진술에 쓴 단위로 보입니다(`… 이후 3일 안에 조건을 만족하지 못했습니다`). 단위는 한국어로 옮겨 적습니다(`seconds` 초, `minutes` 분, `hours` 시간, `days` 일, `weeks` 주). 초로 쓴 기한의 메시지(`35초`)는 그대로입니다. `--json`의 `params`에 `deadline`이 더해집니다. 로그의 시각(`0s`, `t=259200s`)은 로그가 초로 적으므로 그대로입니다.
- **`check`.** 지금 `check`의 메시지는 기한의 길이를 싣지 않으므로, 결정 88의 5가 `check`에서 바꾸는 것은 표준형을 보이는 읽기 오류뿐입니다.
- **다시 쓴 파일.** `prototype/`의 예시 둘(`refund_order.goethe`의 L1 `within 1 minutes`, `lend_book.goethe`의 L1 `within 2 weeks`와 L2 `within 3 days`), `tests/fixtures/`의 넷(`approval/approve_doc.goethe`, `booking/reserve_room.goethe`, `reserve_room_v2.goethe`, `rr_missing.goethe`), 언어 안내서의 예시 일곱(`docs/language/examples/ch08`~`ch13`). 다시 쓴 진술마다 이 판의 `diff`(옛 파일과 새 파일)가 "보증의 변화 없음"이고 재승인을 요구하지 않습니다.
- **적합성 사례.** 새 사례 열하나(`c31-`): 표준형의 읽기, 표준형이 아닌 꼴과 단수의 오류(사람용, `--json`), 단위만 바뀐 `diff`(동치), 늘어난 기한(약화, 사람용과 `--json`), 줄어든 기한(변경), 새 쪽의 옛 글(오류), 시간 단위의 기한 위반(사람용, `--json`). 기대 출력이 바뀐 기존 사례 여섯: `c03-many-errors`, `c03-json-many-errors`(그 고정 자료의 `within 35 second`가 단수라 `within-unit`의 문안으로), `c03-json-demo-8-monitor-late`(`params`의 `deadline: "35초"`), `c06-approval-monitor`(`259200초` → `3일`), `c06-approval-audit`, `c06-booking-audit`(다시 쓴 진술의 진술 해시).
- **단위 시험** `tests/test_c31_within.py`(20개).
- **`docs/guide-ai.md`.** §4의 기한 줄을 `within <n> <단위> of …`로 고쳤습니다. §8의 생성 구간을 다시 만들어 `within-unit`이 형식의 행에, `deadline-extended`가 약화의 행에 들었습니다. 파일의 줄 수(386행)는 그대로입니다.
- **언어 안내서 `docs/language/`.** 8장 4절의 꼴과 단위, 표준형이 아니면 읽지 못한다는 상자(`within 48 hours`)와 그 `검사:` 줄, 5절과 8절의 표와 요약의 "초" 글, 12장의 위반 메시지와 진술 해시, 13장의 `diff`(기한을 늘리면 약화)와 그 글, 약화의 목록, 진술 해시와 승인 해시, 부록 가(문법의 `기한`과 `단위`, 표준형의 규칙), 부록 나(낱말 표), 부록 라(지금 없는 것, 제안 중인 것에서 제안 2를 뺌), `examples/manifest.json`. 언어 안내서의 검사기 `tests/language_guide.py`의 채택되지 않은 구문 목록 `PROPOSED`에서 `within`의 단위 꼴을 빼고 그 시험을 맞췄습니다(제안 3~5의 꼴은 그대로, 결정 89). 13장의 진술은 소유자가 2026-12-01에 새 해시로 다시 승인했고, 승인 기록 `examples/ch13/share_basket.approval`의 `hash:` 줄 하나를 소유자의 허락으로 `2d2530498fba`로 고쳤습니다(다른 줄은 그대로).
- **치트북 `docs/cheatsheet.md`.** 7절의 기한 행.

## 모듈: goethe-playground (끝자리)

- **틀 견본과 연구 자료.** 결정 88의 6에 따라 `frames/seats/seats/book_seats.goethe`(`within 5 minutes`)와 `research/` 아래의 `.goethe` 열(`within 3 days`, `10 minutes`, `5 minutes`, `2 days`, `7 minutes`, `1 days`)을 표준형으로 다시 썼습니다. 기록인 글(`research/roundtrip/*/request.md`의 그때의 청탁서)은 다시 쓰지 않았습니다.
- **`site/`.** goethe-lang의 검사기, 레지스트리, `guide-ai.md`, 치트북, 언어 안내서, 예시가 바뀌어 다시 찍었습니다. 조판기(`press/`)의 코드는 고치지 않았습니다.
