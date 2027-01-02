# 8장. 기한과 타이머

지금까지의 진술에서 준비된 꾸러미는 `Ready`에 언제까지고 머물 수 있었습니다. 이웃이 끝내 받으러 오지 않으면 떼어 둔 쌀과 콩은 선반에 묶인 채 다른 이웃에게 가지 못합니다. 이 장에서는 "받으러 오라고 알린 뒤 이틀 안에는 꾸러미가 받아 가졌거나 취소되어 있다"는 기한을 적습니다.

## 1. 기한 없는 언젠가는 없다

Goethe는 기한 없는 "언젠가"를 쓸 수 없게 합니다(설계 문서 3절의 제한 2). 진행에 관한 진술은 모두 기한을 가집니다. 같은 절의 제한 1은 모든 진술이 유한한 사건 기록 위에서 참과 거짓을 판정할 수 있어야 한다고 정합니다.

그래서 오래 머물러도 되는 상태와 그렇지 않은 상태를 나눕니다. 생애 주기 표의 머리줄 `resting:`에 적은 상태는 머물러도 됩니다. 적지 않은 상태에는 정해진 시간 안에 빠져나가는 길이 있어야 합니다. 그 길은 둘로 적습니다. 언제까지 빠져나가야 하는지를 적는 `within` 문장과, 시간이 다 되었다는 사건을 넣어 주는 타이머입니다.

## 2. 타이머

타이머는 시간이 다 되었음을 알리는 사건입니다. Goethe에서 타이머는 시계가 아니라 바깥에서 넣어 줄 수 있는 사건입니다(설계 문서 11절). 그래서 검사기와 시험은 시간을 기다리지 않고 그 사건을 넣어 볼 수 있습니다.

나눔 창고의 타이머는 받으러 올 시간이 지났다는 사건 `PickupExpired`입니다. 어휘에 사건을 선언하고, 기능의 `observes` 절에 타이머 줄을 더합니다.

```
  timer T1 : PickupExpired: only after PickupNotice, at most 1 in total; if broken: drop
```

검사: 통과합니다(종료 코드 0).

타이머 줄은 `timer <번호> : <사건>: only after <사건>, at most <n> in total; if broken: <동작>` 꼴이고 한 줄에 씁니다. 위의 줄은 이렇게 읽습니다. 꾸러미마다 `PickupExpired`는 `PickupNotice`가 일어난 뒤에만 오고, 모두 합쳐 한 번까지 옵니다. 이 약속이 깨지면(알림 전에 오거나 두 번 오면) 그 사건을 버립니다(`drop`). `at most`의 수는 타이머가 한 꾸러미에 모두 몇 번까지 올 수 있는지이고, 다시 걸릴 때마다 새로 세지 않습니다. 검사기는 타이머를 이 수까지 세므로, 타이머를 다 쓴 뒤에 머물 수 없는 상태로 다시 들어가는 사건열이 있으면 기한이 깨진다고 알립니다. 수는 100까지 적습니다(9장 2절).

이 꼴은 9장의 가정과 같습니다(설계 문서 5절). 가정처럼 타이머에도 깨졌을 때의 동작(`if broken`)을 함께 적어야 합니다(설계 문서 8절). 동작은 9장에서 자세히 보고, 여기서는 버린다는 뜻의 `drop`만 씁니다. `if broken`을 빼면 오류입니다.

```
  timer T1 : PickupExpired: only after PickupNotice, at most 1 in total
```

검사: 실패합니다(종료 코드 1). `타이머 T1: 깨졌을 때의 동작(if broken)이 없습니다`

타이머 줄은 9장의 `opaque` 꼴을 받지 않습니다.

```
  timer T1 : opaque: the clock ticks
```

검사: 읽지 못합니다(종료 코드 2). `T1: 타이머의 형식을 해석하지 못했습니다: 'opaque: the clock ticks'`

## 3. 표에 타이머의 사건을 더하기

타이머의 사건도 받는 사건이므로 `received`에 더하고, 생애 주기 표에 그 사건의 칸을 모두 채웁니다. 상태가 넷이고 받는 사건이 넷이 되었으니 칸은 열여섯입니다.

- `Draft`에서 `PickupExpired`는 올 수 없습니다. 알림이 간 적이 없기 때문입니다. 근거는 타이머 T1입니다(행 12).
- `Ready`에서 `PickupExpired`를 받으면 물렸을 때와 똑같이 물건을 풀고 `Cancelled`가 됩니다. 그래서 행 6의 `on` 칸에 더합니다.
- `Collected`와 `Cancelled`에서는 무시합니다. 받아 간 뒤나 물린 뒤에 타이머가 울릴 수 있습니다(행 8, 11).

```
lifecycle Basket.state                    resting: Draft, Collected, Cancelled
  | #  | in        | on                            | when                           | next      | does    | emits                                                                                                        |
  | 1  | Draft     | Submit                        | fits(basket: basket) equals yes | Ready     | nothing | for every line in basket.lines: ItemHeld(line: line), PickupNotice()                                         |
  | 2  | Draft     | Submit                        | fits(basket: basket) equals no | Draft     | nothing | Refused()                                                                                                    |
  | 3  | Draft     | Cancel                        | any                            | Cancelled | nothing | nothing                                                                                                      |
  | 4  | Draft     | Collect                       | any                            | Draft     | nothing | Refused()                                                                                                    |
  | 12 | Draft     | PickupExpired                 | impossible since T1 |
  | 5  | Ready     | Collect                       | all_lines_held(basket: basket) equals yes | Collected | nothing | for every line in basket.lines: ItemFreed(line: line), for every line in basket.lines: ItemGiven(line: line) |
  | 6  | Ready     | Cancel, PickupExpired         | all_lines_held(basket: basket) equals yes | Cancelled | nothing | for every line in basket.lines: ItemFreed(line: line)                                                        |
  | 7  | Ready     | Submit                        | ignored |
  | 8  | Collected | Submit, Cancel, PickupExpired | ignored |
  | 9  | Collected | Collect                       | any                            | Collected | nothing | Refused()                                                                                                    |
  | 10 | Cancelled | Collect                       | any                            | Cancelled | nothing | Refused()                                                                                                    |
  | 11 | Cancelled | Submit, Cancel, PickupExpired | ignored |
  requires checked
```

검사: 통과합니다(종료 코드 0).

머리줄의 `resting:`에서 `Ready`를 뺐습니다. 이제 `Ready`는 머물 수 없는 상태입니다. 행 번호는 행을 가리키는 이름이고, 겹치지 않는 1 이상의 정수이면 됩니다. 검사기는 번호의 차례를 보지 않으므로 차례대로가 아니어도 됩니다. 새 행에 12를 붙여, 앞 장에서 본 행의 번호를 그대로 두었습니다.

행 12를 `impossible since T1`이라고 적은 까닭이 있습니다. `ignored`라고 적으면 그 행에 이르는 사건열이 없어 공허하다는 오류가 납니다. 검사기는 타이머의 약속(T1)을 지키는 사건열만 따라가기 때문입니다.

```
  | 12 | Draft     | PickupExpired                 | ignored |
```

검사: 실패합니다(종료 코드 1). `[lifecycle #12] 공허함: 이 행에 도달하는 시나리오가 없습니다`

## 4. within

이제 기한을 적습니다. `within` 절의 문장은 `within <n> <단위> of <사건>(<변수>): <조건>` 꼴입니다. 단위는 `seconds`, `minutes`, `hours`, `days`, `weeks` 다섯이고, 수가 1이어도 복수로 씁니다(`within 1 days`).

```
within
  L1  within 2 days of PickupNotice(basket): basket.state is one of Collected, Cancelled
      requires checked
```

검사: 통과합니다(종료 코드 0).

"꾸러미에 `PickupNotice`가 일어나고 이틀 뒤에는, 그 꾸러미가 받아 가졌거나 취소되어 있다"는 뜻입니다. 기점 사건의 괄호 안 변수 `basket`이 그 꾸러미이고, 조건에서 그 이름으로 가리킵니다. 조건은 기한이 끝나는 때에 평가합니다(결정 62). 조건에는 6장의 모든 낱말을 쓸 수 있습니다. 같은 기한은 한 가지로만 씁니다. 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴(표준형)만 받고, 같은 이틀을 다른 단위로 쓰면 읽지 못합니다(결정 88). 단수(`1 day`)도 읽지 못합니다.

```
  L1  within 48 hours of PickupNotice(basket): basket.state is one of Collected, Cancelled
```

검사: 읽지 못합니다(종료 코드 2). `L1: within 48 hours 은(는) 표준형이 아닙니다. 표준형은 within 2 days 입니다(기한의 초를 나머지 없이 나누는 가장 큰 단위)`

기한이 끝나는 때에 무엇을 보는지는 넷으로 정해져 있습니다.

- 그 시각에 온 사건까지 센 뒤에 조건을 봅니다. 이틀이 되는 바로 그 시각에 온 `PickupExpired`가 꾸러미를 취소하면 L1을 지킨 것입니다. 내보낸 사건의 `count of`도 그 시각까지 진술이 요구한 대로 나온 것만 셉니다(결정 481). 그래서 `(count of <응답>(basket)) at least 1`은 응답이 늦으면 어긋납니다. 상태와 효과는 출력을 기다리지 않고 받은 사건의 줄에서 바뀌므로, 조건을 상태로만 적으면 늦은 출력은 보지 못합니다.
- 그 전에 한 번 성립한 것으로는 모자랍니다. 기한이 끝나는 때에 성립해야 합니다. 거꾸로 그 사이 내내 성립할 필요는 없습니다.
- 기점 사건이 일어날 때마다 기한이 따로 시작합니다. 꾸러미가 둘이면 기한도 둘이고, 한 꾸러미에 기점 사건이 두 번 일어나도 둘입니다. 내보낸 사건의 기한은 기록에서 그 출력의 줄에 적힌 시각에 시작합니다(결정 480). 그 출력을 내게 한 받은 사건의 시각이 아닙니다.
- 운영 기록이 기한보다 먼저 끝나면 판정하지 않습니다. 조건이 이미 성립했어도 같습니다(12장 5절).

## 5. 검사기가 기한에서 보는 것

검사기의 탐색에는 시계가 없습니다. 그래서 `check`는 기한의 길이를 보지 않습니다. 이틀이 맞는지는 운영 중의 사건 기록을 대조하는 `monitor`가 봅니다(12장). `check`가 보는 것은 이렇습니다(`goethe-lang/docs/guide-ai.md` 10절).

- 기점 사건이 `observes`에 있고 탐색에서 실제로 일어나는가.
- 조건이 가리키는 상태가 어휘에 있는가.
- 기점 사건 뒤에 조건이 성립하지 않는 상태라면, 그 조건을 성립시킬 타이머가 걸려 있는가.

이와 따로, 머물 수 없는 상태마다 둘을 봅니다. 하나는 그 상태에서 올 수 있는 타이머의 사건이 대상을 머물러도 되는 상태로 보내는지입니다(타이머 탈출). 다른 하나는 그 상태에 있는 동안 기다리는 기한, 곧 기점 사건이 마지막으로 일어난 뒤 조건이 한 번도 성립하지 않은 기한이 하나는 있는지입니다(6절).

셋째가 핵심입니다. `Ready`의 꾸러미는 조건(`Collected`나 `Cancelled`)을 만족하지 않습니다. 이웃이 오지 않아도 그 상태를 빠져나가게 해 줄 것이 T1입니다. T1은 `PickupNotice` 뒤에 올 수 있고, 표의 행 6이 그것을 받아 `Cancelled`로 보냅니다. 그래서 통과합니다.

기한의 조건도 한 번도 견주지 않을 수 있습니다. 기점 사건 뒤의 어느 상태에서도 `whenever`의 조건이 참이 아니거나 `for every`로 볼 것이 없으면, 그 뒤의 조건은 계산되지 않습니다. 이때 `check`는 통과하면서 `한 번도 견주지 않아 checked 증거를 기록하지 않습니다`라고 알립니다(7장 2절). `monitor`도 기한이 되었을 때 그렇게 지나간 기한에는 `monitored`를 남기지 않고, 그 까닭을 `참고`로 적습니다.

조건에서 `Cancelled`를 빼 봅니다. 타이머가 꾸러미를 `Cancelled`로 보내도 조건이 성립하지 않으니, 조건을 성립시킬 타이머가 없게 됩니다.

```
  L1  within 2 days of PickupNotice(basket): basket.state is one of Collected
```

검사: 실패합니다(종료 코드 1). `[L1] PickupNotice(b1) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 (b1 의 상태 Ready)`

`Ready`에서 `PickupExpired`를 무시하게 바꾸면 타이머가 울려도 빠져나가지 못합니다.

```
  | 6  | Ready     | Cancel                        | all_lines_held(basket: basket) equals yes | Cancelled | nothing | for every line in basket.lines: ItemFreed(line: line)                                                        |
  | 13 | Ready     | PickupExpired                 | ignored |
```

검사: 실패합니다(종료 코드 1). `[L1] 상태 Ready 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (인스턴스 b1)`

조건의 상태 이름에 오타가 있으면 검사기가 읽지 못합니다.

```
  L1  within 2 days of PickupNotice(basket): basket.state is one of Colected, Cancelled
```

검사: 읽지 못합니다(종료 코드 2). `식의 종류가 맞지 않습니다: Colected 은(는) basket.state 의 값(Draft, Ready, Collected, Cancelled)이 아닙니다`

기점 사건이 `observes`에 없으면 오류입니다.

```
  L1  within 2 days of PickupSent(basket): basket.state is one of Collected, Cancelled
```

검사: 실패합니다(종료 코드 1). `L1: 기한의 기점 사건 PickupSent 이(가) observes 에 없습니다`

## 6. 머물 수 없는 상태의 규칙

머물 수 없는 상태에는 타이머와 `within` 문장이 모두 있어야 합니다. 둘 다 없으면 1장 6절에서 본 오류가 나고, 하나만 없으면 그 하나가 없다고 합니다. `within` 문장만 지워 봅니다.

```
within
  none
```

검사: 실패합니다(종료 코드 1). `머물 수 있다고 선언하지 않은 상태 Ready 에 within 문장이 없습니다. 타이머만으로는 모자라고 둘 다 있어야 합니다`

`within` 문장이 기능 어딘가에 하나 있는 것으로는 모자랍니다. 검사기는 머물 수 없는 상태마다, 거기 있는 동안 기다리는 기한이 하나는 있는지 봅니다(결정 477). L1의 조건에 `Ready`를 더해 봅니다. 알림이 가서 기한은 시작되었지만, `Ready`에 그대로 있어도 조건이 성립합니다. 그러면 `Ready`를 빠져나가게 하는 기한이 없습니다.

```
  L1  within 2 days of PickupNotice(basket): basket.state is one of Ready, Collected, Cancelled
```

검사: 실패합니다(종료 코드 1). `머물 수 있다고 선언하지 않은 상태 Ready 에서 기다리는 기한이 없습니다 (인스턴스 b1): L1 은(는) 이 상태에서 이미 성립함`

그래서 기한은 그 상태에 들어갈 때 일어나는 사건을 기점으로 삼고, 그 상태를 벗어나야 참이 되는 조건을 적습니다. 머물 수 없는 상태가 둘이면 둘 다 그런 기한이 있어야 합니다. 필드의 값에 따라 기한 없이 머물러도 되는 경우(보류 따위)가 있으면, 그 경우를 `resting:`에 넣을 상태로 따로 둡니다.

떠났다가 다시 들어올 수 있는 상태에는, 다시 들어오는 사건에서 시작하는 기한도 적습니다. 이를테면 받아 간 꾸러미를 도로 `Ready`로 보내는 사건을 더한다고 합시다. 알림에서 이틀이 지난 뒤에 되돌아온 꾸러미는 L1이 이미 끝나 아무 기한도 보지 않습니다. `check`는 시간을 세지 않으므로, 기점 사건이 마지막으로 일어난 뒤 한 번이라도 성립한 기한은 더 기다리지 않는 것으로 칩니다(결정 479). 되돌아오는 사건에서 시작하는 기한을 하나 더 적거나, 그 행이 `PickupNotice`를 다시 내보내게 합니다. 어느 길이든 타이머도 하나 더 있어야 통과합니다. 한 꾸러미에 많아야 한 번 오는 `PickupExpired`가 되돌아오기 전에 이미 왔을 수 있기 때문입니다. 둘째 길은 알림이 많아야 한 번이라는 I4와도 부딪치므로 I4를 함께 고칠지 정해야 합니다. 기한 자체의 뜻은 4절 그대로이고, `monitor`는 기한이 끝나는 때의 상태를 봅니다.

처음 상태는 `resting:`에 넣습니다. 처음에는 아무 사건도 없이 그 상태에 있어, 시작된 기한이 있을 수 없기 때문입니다.

거꾸로 `Ready`를 다시 `resting:`에 넣어도 검사는 통과합니다. 머물러도 된다고 선언한 상태에도 타이머와 기한을 둘 수 있기 때문입니다.

```
lifecycle Basket.state                    resting: Draft, Ready, Collected, Cancelled
```

검사: 통과합니다(종료 코드 0).

그러나 그것은 "받으러 오지 않으면 언제까지고 기다려도 된다"고 선언하는 것입니다. 어느 상태를 `resting`에 넣을지는 요청이 정하는 것이고, 정할 수 없으면 사람에게 묻습니다(`goethe-lang/docs/guide-ai.md` 8절).

조건을 넓히는 것도 마찬가지입니다. 조건에 `Draft`를 더해도 통과합니다.

```
  L1  within 2 days of PickupNotice(basket): basket.state is one of Collected, Cancelled, Draft
```

검사: 통과합니다(종료 코드 0).

기한이 약해졌는데 검사기는 그것을 알지 못합니다. 조건을 넓히거나 기한을 늘리는 것은 보증을 약하게 하는 변경이고, 13장의 `diff`가 그런 변경을 보여 줍니다.

## 7. 이 장의 진술

어휘에 `event PickupExpired(basket)`을 더하고, 기능의 `observes`, `lifecycle`, `within`을 고친 것입니다. 파일은 `examples/ch08/`에 있습니다.

```
$ python3 $GOETHE check share_basket.goethe
  통과  상태 4 × 수신 사건 4 = 16칸이 모두 채워져 있습니다
  도달 가능한 상태 244개, 전이 2469개를 모두 확인했습니다
  통과  불변식 5개, 기한 1개의 조건, impossible 주장, 타이머 탈출, 담는 자리의 한계와 근거가 모든 상태에서 성립합니다
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

## 8. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 머물러도 되는 상태 | `lifecycle … resting: <상태>, …` | 여기 없는 상태에는 상태마다 타이머와 `within` 문장이 있어야 합니다. 그 상태에 있는 동안, 기점 사건이 마지막으로 일어난 뒤 한 번도 성립하지 않은 기한이 하나는 있어야 하고(결정 477, 479), 그 상태에서 타이머의 사건을 받으면 머물러도 되는 상태로 가야 합니다 |
| 타이머 | `timer <번호> : <사건>: only after <사건>, at most <n> in total; if broken: <동작>` | 한 줄에 씁니다. `if broken`이 있어야 하고, `opaque` 꼴은 받지 않습니다. 타이머의 사건은 `received`에도 적습니다. n은 100까지입니다 |
| 기한 | `L<n>  within <n> <단위> of <사건>(<변수>): <조건>` | 단위는 `seconds`, `minutes`, `hours`, `days`, `weeks`이고 수가 1이어도 복수입니다. 기한의 초를 나머지 없이 나누는 가장 큰 단위로 씁니다(표준형. 0초는 `within 0 seconds`). 기점 사건은 `observes`에 있어야 하고, 조건이 가리키는 상태는 어휘에 있어야 합니다 |
| 기한의 평가 | 기한이 끝나는 때 | 그 시각에 온 사건까지 센 뒤의 상태에서 조건을 한 번 봅니다. 그 전에 성립했다가 풀렸으면 어긴 것이고, 내내 성립할 필요는 없습니다. 기점 사건마다 따로 재고, 기록이 그 전에 끝나면 판정하지 않습니다. `monitor`는 견주지 않은 출력(12장 5절)을 기점으로 세지 않습니다. `check`는 기한의 길이를 보지 않고, 조건을 성립시킬 타이머가 걸려 있는지 봅니다. 길이는 `monitor`가 봅니다. 조건을 한 번도 견주지 않은 기한에는 증거가 남지 않습니다 |

## 9. 이 장의 요약

- 기한 없는 "언젠가"는 쓸 수 없습니다. 머물 수 없는 상태에는 상태마다 타이머와 `within` 문장을 둡니다.
- 타이머는 시계가 아니라 바깥이 넣어 주는 사건이고, 가정과 같은 꼴로 언제 오는지와 깨졌을 때의 동작을 적습니다.
- `within`은 기점 사건 뒤 기한이 끝나는 때에 조건이 참이라는 문장입니다. 한 번 성립했던 것으로는 모자랍니다. 기한은 표준형 하나로만 씁니다. `check`는 기한의 길이가 아니라 탈출 경로를 봅니다.
- 타이머의 약속 덕에 이를 수 없는 칸은 `impossible since T1`으로 적습니다.
- 이 장의 파일은 `examples/ch08/`에 있습니다.

## 10. 해 볼 것

- 해 볼 것 8-1. L1의 기점 사건을 `PickupNotice`에서 `Refused`로 바꾸면 검사기는 무엇이라고 할까요? 거절된 꾸러미가 어느 상태에 있는지 생각해 보십시오. 답은 부록 마에 있습니다.
