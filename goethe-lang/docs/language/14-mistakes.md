# 14장. 흔한 실수와 오류 메시지 읽는 법

앞의 장들에서 일부러 틀려 보며 많은 오류 메시지를 보았습니다. 이 장에서는 그 메시지를 읽는 법을 정리하고, 다른 언어에 익숙한 사람이 Goethe를 처음 쓸 때 자주 하는 실수를 모읍니다. 모든 예는 12장의 진술(`examples/ch12/`)에 한 군데씩 고쳐 넣은 것입니다.

## 1. 종료 코드

검사기의 종료 코드는 넷입니다.

| 코드 | 뜻 |
| --- | --- |
| 0 | 통과 |
| 1 | 진술을 읽었지만 검사에 실패했습니다. `diff`의 약화, `audit`의 미달, `monitor`의 위반도 여기입니다 |
| 2 | 파일이나 식을 읽지 못했거나 평가하지 못했습니다. 명령의 인자가 틀려도 여기입니다 |
| 3 | 검사기가 메시지를 달지 못한 예외입니다. `--json`에서만 나옵니다 |

2가 나오면 먼저 꼴을 고칩니다. 1이 나오면 진술의 뜻을 봅니다. 3은 검사기가 아직 다루지 못한 입력이라는 뜻입니다. 사람용 출력에서는 같은 입력이 Python의 Traceback으로 끝나고 종료 코드가 1이라, 실패와 구별되지 않습니다(부록 다). 마지막으로 고친 곳을 되돌려 원인이 되는 줄을 좁히고, 검사기를 통과시키려고 진술의 뜻을 바꾸지 않습니다(`goethe-lang/docs/guide-ai.md` 8절).

## 2. 오류 줄의 두 꼴

읽지 못한 오류(종료 코드 2)는 한 줄에 `오류: <파일>:<줄>: <메시지>` 꼴입니다. 검사기는 오류 하나에서 멈추지 않고 세 파일의 해석 오류를 모두 모아 한 번에 냅니다. 줄 번호는 원본 파일의 줄입니다.

```
  | 2  | Draft     | Submit                        | fits(basket: basket) equals no       | Draft     |
    nothing | Refused() |
```

검사: 읽지 못합니다(종료 코드 2). `share_basket.goethe:21: lifecycle #2: 칸 수가 맞지 않습니다 (5)` `share_basket.goethe:22: lifecycle 안의 알 수 없는 줄: nothing | Refused() |`

표의 행을 두 줄로 나눈 실수입니다. 행은 한 줄에 하나입니다(5장 5절). 오류가 둘 나왔는데, 둘째는 첫째의 결과입니다. 오류가 여럿이면 위의 것부터 고칩니다.

검사의 실패(종료 코드 1)는 `check`의 네 부분 가운데 하나에 `오류`로 나옵니다. 탐색이 찾은 실패에는 대괄호 안에 그 실패를 낸 자리(`[I2]`, `[lifecycle #12]`, `[L1]`)가 붙고, 다음 줄에 그곳에 이르는 가장 짧은 사건열이 `시나리오:`로 붙습니다. 그 사건열을 따라가 보면 무엇이 틀렸는지 대개 보입니다(7장 3절).

`주의`는 검사기가 읽기는 했지만 쓴 사람의 뜻과 다르게 읽었을 수 있다는 알림입니다. 종료 코드를 바꾸지 않습니다. `참고`는 검사가 닿지 않은 곳(다른 기능에 넘긴 칸 따위)을 알립니다.

## 3. --json

명령에 `--json`을 붙이면 같은 결과를 JSON으로 찍습니다. 진단마다 코드, 자리, 사건열, 허용되는 수리와 금지되는 수리, 사람에게 물어야 하는지가 나옵니다. AI가 수리를 반복할 때 읽는 꼴이고, 표로 정리한 것이 `goethe-lang/docs/guide-ai.md` 8절의 진단 표입니다. 행 7을 지워 빈칸을 만들어 봅니다.

```
  | 6  | Ready     | Cancel, PickupExpired         | all_lines_held(basket: basket) equals yes | Cancelled | nothing | for every line in basket.lines: ItemFreed(line: line)                                                        |
```

검사: 실패합니다(종료 코드 1). `빈칸: 상태 Ready 에서 사건 Submit 에 대한 행이 없습니다`

위 상자는 행 6과 7을 행 6만으로 바꾼 것입니다.

```
$ python3 $GOETHE check share_basket.goethe --json
      "code": "empty-cell",
      "message": "빈칸: 상태 Ready 에서 사건 Submit 에 대한 행이 없습니다",
      "repairs": {
        "allowed": [
          "행을 추가한다.",
          "동작을 요청에서 알 수 없으면 질문에 올린다."
        ],
        "forbidden": [
            "id": "fill-unknown-cell",
            "text": "답을 모르는 칸을 `ignored`나 `impossible`로 채운다."
      "ask_human": "conditional"
```

빈칸을 채울 행을 더하되, 그 칸의 동작을 요청에서 알 수 없으면 사람에게 물으라는 뜻입니다. 모르는 칸을 `ignored`나 `impossible`로 채우는 것은 금지된 수리입니다.

## 4. 다른 언어에서 온 버릇

다른 언어의 기호와 낱말은 Goethe에 없습니다.

```
  I4  for every basket in baskets: (count of PickupNotice(basket)) <= 1
```

검사: 읽지 못합니다(종료 코드 2). `식의 종류가 맞지 않습니다: 'for every basket in baskets: (count of PickupNotice(basket)) <= 1' 의 토큰 14 앞 은(는) 조건이 아닙니다`

비교는 `at most`처럼 낱말로 씁니다(6장 3절). `==`도, `>=`도 없습니다.

```
  I4  for every basket in baskets: (count of PickupNotice(basket)) == 1
```

검사: 읽지 못합니다(종료 코드 2). `식의 종류가 맞지 않습니다: 'for every basket in baskets: (count of PickupNotice(basket)) == 1' 의 토큰 14 앞 은(는) 조건이 아닙니다`

`if`는 없고 `whenever`를 씁니다(6장 8절).

```
  I4  for every basket in baskets: if basket.state is one of Ready: (count of PickupNotice(basket)) equals 1
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 (해석되지 않은 부분이 남음)`

`True`와 `False`도 없습니다. 이름으로 읽혀 알 수 없는 이름이 됩니다. 참거짓은 조건 그 자체로 씁니다.

```
  I4  for every basket in baskets: ((count of PickupNotice(basket)) at most 1) and (basket.state equals True)
```

검사: 읽지 못합니다(종료 코드 2). `알 수 없는 이름: True`

`whenever`를 생애 주기 표의 `when` 칸에 쓰면 오류입니다(5장 8절).

```
  | 2  | Draft     | Submit                        | whenever 1 equals 1: fits(basket: basket) equals no | Draft     | nothing | Refused()                                                                                                    |
```

검사: 읽지 못합니다(종료 코드 2). `whenever 은(는) lifecycle #2 의 when 칸 에 쓸 수 없습니다.`

## 5. 들여쓰기

절의 머리는 줄의 맨 앞에서 시작합니다. 들여 쓰면 앞 절의 내용으로 읽힙니다. `always`를 들여 쓰면 그 줄이 생애 주기 표 안의 줄이 됩니다.

```
  always
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle 안의 알 수 없는 줄: always`

## 6. 실수 모음

앞의 장들에서 본 실수를 모읍니다. 메시지의 앞부분으로 찾고, 그 장으로 가서 다시 읽으십시오.

| 메시지의 앞부분 | 흔한 원인 | 장 |
| --- | --- | --- |
| `절 '…' 이(가) 없습니다` | 적을 것이 없는 절을 빼먹음. `none`을 적습니다(`observes`는 `state : none`) | 1장, 4장 |
| `빈칸: 상태 … 에서 사건 …` | 표에 칸이 빠짐 | 1장, 5장 |
| `겹침: … 에 행이 여럿입니다` | `on` 칸에 사건을 두 행에 적음 | 5장 |
| `조건이 정확히 하나만 성립해야` | 한 칸의 조건들이 도달한 값에서 겹치거나 비어 있음 | 5장 |
| `공허함: 이 행에 도달하는 시나리오가 없습니다` | 조건이 틀렸거나 범위가 그 경우를 담지 못함. 가정 때문에 이를 수 없는 칸을 `ignored`로 적음 | 5장, 8장 |
| `impossible 이라고 했지만 도달할 수 있습니다` | 근거가 그 칸을 막지 못함 | 5장, 9장 |
| `observes 에 없는 …` | `received`나 `emitted`에 사건을 빠뜨림, 사건 이름의 오타 | 5장 |
| `이름 line 은(는) 이 행에서 묶이지 않습니다` | `emits`에서 `for every line in basket.lines:`를 빠뜨림 | 5장 |
| `알 수 없는 이름: shelves` | 모음에 영어의 복수형을 씀. `s`만 붙입니다 | 6장 |
| `'inclusive' 가 필요함` | `between`에 `inclusive`를 빠뜨림 | 6장 |
| `해석되지 않은 부분이 남음` | `or`, 기호, `if`, 곱셈의 `*` | 6장, 이 장 |
| `불변식이 깨집니다` | 표가 내보내야 할 사건을 빠뜨림, 또는 불변식이 의도와 다름 | 7장 |
| `뺄셈 결과가 음수` | 근거가 되는 불변식이 없거나 표가 수를 잘못 바꿈 | 7장 |
| `머물 수 있다고 선언하지 않은 상태` | `resting`에 없는 상태에 타이머와 기한이 없음 | 1장, 8장 |
| `그것을 성립시킬 타이머가 걸려 있지 않습니다` | 기한의 조건이 타이머가 보내는 상태를 담지 않음 | 8장 |
| `깨졌을 때의 동작(if broken)이 없습니다` | 고정된 꼴의 가정이나 타이머에 `if broken`을 빠뜨림 | 8장, 9장 |
| `깨졌을 때의 동작이 맞지 않습니다` | 한 사건에 걸린 가정들의 `drop`이 섞임 | 9장 |
| `충돌  E…` | 진술을 고쳐 사람이 답한 예시와 어긋남 | 11장, 13장 |
| `세계 파일을 해석하지 못했습니다` | 범위 파일의 빈칸, 콜론, 빠진 필드 | 1장, 3장 |
| `효과로 목록의 항목을 바꿀 수는 없습니다` | 효과의 대상을 줄로 적음 | 2장 |

## 7. 고칠 때 하지 않는 것

검사를 통과시키는 것이 목표가 아닙니다. 목표는 사람의 의도와 같은 진술입니다(`goethe-lang/docs/guide-ai.md` 1절). 그래서 오류를 없애는 길 가운데 금지된 것이 있습니다. 깨지는 불변식을 지우거나 느슨하게 고치는 것, `requires`를 낮추는 것, 답을 모르는 칸을 `ignored`나 `impossible`로 채우는 것, 고정된 꼴로 쓸 수 있는 가정을 `opaque`로 쓰는 것, 판정할 수 있는 요구를 `delegated`나 `outside`로 옮기는 것, 사람이 답한 예시를 고치거나 지우는 것, 어휘와 범위와 승인 줄과 승인 기록을 AI가 고치는 것, 위반이 관측된 기록을 지우거나 고치는 것입니다. 목록과 그 까닭은 `goethe-lang/docs/guide-ai.md` 8절에 있습니다.

이 가운데 하나가 정말 옳은 변경이라고 생각되면, 하지 말고 이유와 함께 사람에게 제안합니다. 사람은 의미 `diff`와 감사에서 그런 변경을 보게 되고(13장), 그때 진술 전체에 대한 믿음이 무너지기 때문입니다.

## 8. 이 장의 요약

- 종료 코드 2는 꼴, 1은 뜻의 문제입니다. 3은 검사기가 다루지 못한 입력입니다.
- 읽지 못한 오류는 `오류: <파일>:<줄>:` 꼴로 한꺼번에 나오고, 검사의 실패에는 자리와 사건열이 붙습니다. 위의 것부터 고칩니다.
- `--json`은 진단마다 코드, 허용되는 수리, 금지되는 수리, 사람에게 물을지를 줍니다.
- 기호, `if`, 맨 `or`, `True`는 없습니다. 절의 머리는 들여 쓰지 않습니다.
- 오류를 없애려고 보증을 약하게 하지 않습니다. 금지된 수리가 옳아 보이면 사람에게 제안합니다.

## 9. 다 배운 뒤에 읽을 것

이 안내서의 진술을 다 따라왔다면, 저장소의 주문 접수 예시를 읽어 보십시오. `goethe-lang/prototype/commerce.goethe`(어휘), `small.world`(범위), `place_order.goethe`(기능), `order_service.py`(구현)입니다. 나눔 창고와 뼈대가 같고, 결제사라는 바깥과 주고받는 사건, 결제된 주문의 취소를 환불 기능에 넘기는 칸(`handled by RefundOrder`), 다른 기능의 문장에 기대는 불변식(`given Inventory.I2`)이 더 있습니다. 도서 대출(`lend_book.goethe`)과 환불(`refund_order.goethe`)도 같은 폴더에 있습니다. 다른 사람이 쓴 진술을 검토하는 순서는 `goethe-lang/docs/guide-human.md`가 다룹니다.
