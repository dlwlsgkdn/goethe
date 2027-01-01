# 부록 마. 해 볼 것의 답

장마다 끝에 둔 "해 볼 것"의 답입니다. 답의 상자도 다른 상자처럼 검사기에 넣어 돌린 것입니다. 상자마다 어느 장의 파일에 넣었는지 적었습니다.

## 1. 해 볼 것 1-1

1장의 어휘에 상태를 더합니다. 받는 사건 `Collect`도 선언합니다.

```
  state : one of Draft, Ready, Collected

-- 받는 사건
event Submit(basket)
event Collect(basket)
```

검사: 실패합니다(종료 코드 1). `빈칸: 상태 Collected 에서 사건 Submit 에 대한 행이 없습니다` `머물 수 있다고 선언하지 않은 상태 Collected 에 타이머와 within 문장이 없습니다`

상태가 늘면 표의 칸이 늘고, 새 상태를 `resting`에 넣을지도 정해야 합니다. 기능 파일을 이렇게 고칩니다. 받는 사건에 `Collect`를 더하고, 상태 셋과 사건 둘의 여섯 칸을 모두 채우고, `Collected`를 머물러도 되는 상태에 넣었습니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved

assumes
  none

observes
  received : Submit, Collect
  emitted  : PickupNotice
  state    : Basket.state

lifecycle Basket.state                    resting: Draft, Ready, Collected
  | # | in        | on              | when | next      | does    | emits          |
  | 1 | Draft     | Submit          | any  | Ready     | nothing | PickupNotice() |
  | 2 | Ready     | Submit          | ignored |
  | 3 | Ready     | Collect         | any  | Collected | nothing | nothing        |
  | 4 | Draft     | Collect         | ignored |
  | 5 | Collected | Submit, Collect | ignored |
  requires checked

always
  none

within
  none

delegated
  none

outside
  none
```

검사: 통과합니다(종료 코드 0).

`Draft`에서 `Collect`를 받는 칸(행 4)을 빠뜨리기 쉽습니다. 이 칸을 어떻게 다룰지는 5장과 9장에서 다시 봅니다.

## 2. 해 볼 것 2-1

2장의 어휘에 더합니다. 떼어 둔 수가 있는 수와 같거나 넘으면 빈 것으로 봅니다.

```
define empty(shelf) : yes or no
  is shelf.on_hand at most shelf.set_aside
```

검사: 통과합니다(종료 코드 0).

`(shelf.on_hand - shelf.set_aside) at most 0`으로 써도 통과합니다. 괄호를 빼면 읽지 못합니다. 비교 안의 뺄셈은 수를 담는 자리가 아니라서 `since` 근거가 없어도 됩니다(6장 4절).

## 3. 해 볼 것 3-1

꾸러미마다 상태가 둘이므로 꾸러미 넷이면 2 × 2 × 2 × 2 = 16입니다. 3장의 범위에 더해 돌려 봅니다.

```
  basket b3: beans x 1
  basket b4: rice x 1, beans x 1
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE check share_basket.goethe
  도달 가능한 상태 16개, 전이 64개를 모두 확인했습니다
```

## 4. 해 볼 것 5-1

합칠 수 없습니다. 일곱 칸 행의 `next` 칸에는 상태를 하나만 적습니다. 세 행은 모두 "그 자리에 머물며 거절한다"이지만 머무는 자리가 `Draft`, `Collected`, `Cancelled`로 서로 다릅니다. `in` 칸에 상태를 여럿 적고 `next`를 하나로 두면, 둘은 다른 상태로 옮겨 가는 행이 되어 버립니다. 9장에서 가정을 적은 뒤에는 행 4와 9가 `impossible`로 바뀌어 이 물음이 줄어듭니다.

## 5. 해 볼 것 6-1

5장의 기능의 `always` 절에 넣습니다.

```
always
  I1  for every basket in baskets in Cancelled: (count of ItemGiven(basket)) equals 0
```

검사: 통과합니다(종료 코드 0).

## 6. 해 볼 것 6-2

상태를 고르는 것이니 `is one of`가 가장 읽기 쉽습니다. `either … or`로도 쓸 수 있습니다. 두 문장 모두 준비되었거나 받아 간 꾸러미에서 참이어야 하므로 통과합니다.

```
always
  I1  for every basket in baskets in Ready, Collected: basket.state is one of Ready, Collected
  I2  for every basket in baskets in Ready, Collected: either (basket.state equals Ready) or (basket.state equals Collected)
```

검사: 통과합니다(종료 코드 0).

## 7. 해 볼 것 7-1

I2가 깨집니다. 준비된 꾸러미의 줄만큼 떼어 둔 수가 늘지 않기 때문입니다. 그 밖에도 오류가 더 나옵니다. `ItemHeld`를 내보내는 행이 없어지고, 떼어 둔 것이 없으니 받아 가거나 물릴 때(행 5, 6) 조건 `all_lines_held`가 거짓이 되어 그 칸에서 성립하는 조건이 없게 됩니다. 그래서 쓰이지 않게 된 행(2, 5, 6, 8, 9)도 "공허함"으로 나옵니다. 7장의 진술에 고쳐 넣었습니다.

```
  | 1  | Draft     | Submit         | fits(basket: basket) equals yes           | Ready     | nothing | PickupNotice()                                                                                               |
```

검사: 실패합니다(종료 코드 1). `[I2] 불변식이 깨집니다` `observes 의 송신 사건 ItemHeld 을(를) 내보내는 행이 없습니다` `[lifecycle] Ready × Collect: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다`

## 8. 해 볼 것 8-1

거절된 꾸러미는 `Draft`에 남습니다. `Draft`는 기한의 조건(`Collected`나 `Cancelled`)을 만족하지 않고, `Draft`에서 빠져나가게 해 줄 타이머도 없습니다. 8장의 진술에 고쳐 넣었습니다.

```
  L1  within 2 days of Refused(basket): basket.state is one of Collected, Cancelled
```

검사: 실패합니다(종료 코드 1). `[L1] Refused(b1) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 (b1 의 상태 Draft)`

기점을 옮기면 `Ready`도 기한을 잃습니다. `Ready`에 들어갈 때 일어나는 사건은 `PickupNotice`이지 `Refused`가 아니기 때문입니다. 그래서 `머물 수 있다고 선언하지 않은 상태 Ready 에서 기다리는 기한이 없습니다`라는 오류도 함께 납니다(8장 6절).

## 9. 해 볼 것 9-1

`drop`이 없으면 가정을 깬 사건도 표대로 처리하면서 경보를 함께 냅니다. 알림 없이 `Draft`에 온 `Collect`는 표에서 `impossible`인 칸이지만, `check`는 가정을 지키는 사건열만 따라가므로 그 칸에 이르지 않고 통과합니다.

```
  A1  Collect: only after PickupNotice, at most 1 in total
      if broken: emit Alarm
      requires monitored
```

검사: 통과합니다(종료 코드 0).

가정이 깨진 사건을 넣어 보는 것은 `test`입니다. 구현은 `if broken`대로 해야 하므로, 진술을 이렇게 바꾸면 12장의 구현(`drop`대로 버리는 구현)과도 다시 견줘야 합니다.

## 10. 해 볼 것 11-1

`line_fits`의 `at least`를 `more than`으로 바꿉니다. 정의는 어휘에 있으므로 사람이 고칩니다.

```
  is free(shelf: shelf) more than line.quantity
```

검사: 실패합니다(종료 코드 1). `충돌  E1  Submit(b1)  ⇒  b1.state equals Ready` `충돌  E2  Submit(b1) → Submit(b2)  ⇒  (b2.state equals Draft) and ((count of Refused(b2)) equals 1)`

E1과 E2가 함께 충돌합니다. E1은 질문 1에 `[현재 진술]`이라고 답한 기록이고, E2는 `b1`이 물건을 다 가져간다는 앞의 뜻 위에서 답한 기록입니다. 뜻을 바꾸면 사람은 그 예시들을 다시 답해야 합니다. 진술을 쓰는 쪽이 예시를 고쳐 충돌을 없애지 않고, 사람에게 다시 묻습니다(11장 4절).

## 11. 해 볼 것 12-1

12장의 폴더에서, `b2`의 `ItemGiven` 줄을 뺀 기록을 만들어 대조합니다.

```
$ grep -v '"ItemGiven", "args": {"basket": "b2"' log_ok.jsonl > log_missing.jsonl
$ python3 $GOETHE monitor share_basket.goethe log_missing.jsonl
오류: log_missing.jsonl:6: 로그 6번째 줄을 해석하지 못했습니다: seq 는 앞 줄의 seq 4 에 1을 더한 수여야 합니다(받은 값: 6)
```

기록의 줄마다 차례 `seq`가 있어서, 줄 하나를 지우면 차례가 이어지지 않는 곳에서 기록을 읽지 못합니다. 빠진 줄이 기록을 읽을 때 드러납니다. 뒤의 줄들의 `seq`를 다시 매겨 차례를 이으면, 받아 갔다는 사건을 받았는데 진술이 요구한 출력 가운데 하나(`ItemGiven(b2, rice, 1)`)가 기록에 없다는 위반이 나옵니다.

## 12. 해 볼 것 13-1

`impossible`로 끝나던 칸을 다른 끝으로 바꾸는 것은 약화입니다(13장 4절). 게다가 그 칸에는 이를 수 없으므로 새 진술의 `check`도 공허함으로 실패합니다. 13장의 진술에 고쳐 넣었습니다.

```
  | 4  | Draft     | Collect, PickupExpired        | ignored |
```

검사: 실패합니다(종료 코드 1). `[lifecycle #4] 공허함: 이 행에 도달하는 시나리오가 없습니다`

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
  약화  lifecycle #4: Draft 에서 Collect, PickupExpired 이(가) 더는 impossible 이 아닙니다: impossible since A1, T1 → ignored
  오류  share_basket.goethe:23: [lifecycle #4] 공허함: 이 행에 도달하는 시나리오가 없습니다
판정: 보증이 약해졌습니다 (lifecycle #4) (사람의 재승인이 필요합니다)
```

`diff`는 약화와 함께, 새 진술의 자체 검사가 실패한 것도 보여 줍니다.

## 13. 해 볼 것 15-1

공허함으로 실패합니다. `People`은 9까지이므로 9보다 많은 식구 수는 없고, 더한 갈래에는 맞는 입력이 없습니다.

```
  when people at least 4: 5
  when people more than 9: 6
```

검사: 실패합니다(종료 코드 1). `공허함: 함수 Allowance 의 갈래 4 에 맞는 입력이 열거한 입력 가운데 없습니다`

식구가 열 이상인 집에 6개를 주려면 먼저 타입 `People`의 한계를 넓혀야 합니다. 타입은 어휘에 있으므로 고친 문장을 사람이 확정합니다. 그때는 갈래 3도 `people between 4 and 9 inclusive`로 고쳐야 두 갈래가 겹치지 않습니다.

## 14. 해 볼 것 15-2

살펴볼 식이 `waiting` 하나이고 갈래가 둘이므로 함수로 적습니다. 나머지는 선반에 두므로 몫을 아래로 맞춥니다.

```
function Share(on_hand: Count, waiting: Count) : Count, refuses NoOneWaiting       uses Pantry  grammar: 2
unapproved

requires
  none

gives
  when waiting equals 0: refused NoOneWaiting
  when waiting at least 1: on_hand divided by waiting rounded down to 1 since guard

always
  I1  (result times waiting) at most on_hand
      requires checked
```

검사: 통과합니다(종료 코드 0).

I1은 집마다 `result`씩 나누어 준 수가 남은 수를 넘지 않는다는 말입니다. 갈래 2의 `since guard`는 기다리는 집이 하나 이상이라는 조건이 0으로 나누지 않는 근거라는 뜻입니다. 빼면 실패합니다.

```
  when waiting at least 1: on_hand divided by waiting rounded down to 1
```

검사: 실패합니다(종료 코드 1). `함수 Share 의 갈래 2 의 값: 나누는 수 waiting 이(가) 0 일 수 있는데 since 근거가 없습니다`
