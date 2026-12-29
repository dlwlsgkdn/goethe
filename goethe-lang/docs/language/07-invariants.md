# 7장. 불변식

생애 주기 표는 칸마다 무엇을 하는지 적습니다. 그러나 5장 11절에서 보았듯이, 표가 닫혀 있어도 틀린 진술일 수 있습니다. 물린 꾸러미의 물건을 풀지 않는 표도 통과했습니다. 그런 실수를 잡는 것이 불변식입니다. 불변식은 어느 때에도 성립해야 하는 조건이고, `always` 절에 문장으로 적습니다.

## 1. 불변식은 무엇을 지키는가

불변식은 표를 다시 적지 않습니다. "행 1이 쓰이면 상태가 `Ready`가 된다"는 문장은 아무것도 지키지 않습니다. 표가 이미 그렇게 말하기 때문입니다. 불변식에는 표의 여러 행이 함께 지켜야 하는 것을 적습니다. 보존되는 양, 넘으면 안 되는 한계, 일어나면 안 되는 조합입니다(`goethe-lang/docs/guide-ai.md` 6절).

나눔 창고에서 지켜야 할 것을 적어 봅니다.

- 떼어 둔 수와 내준 수를 더한 것은 선반에 있던 수를 넘지 않는다.
- 떼어 둔 수는 준비된 꾸러미들이 신청한 수와 같다.
- 내준 수는 받아 간 꾸러미들이 신청한 수와 같다.
- 받으러 오라는 알림은 꾸러미마다 한 번까지다.
- 신청서를 쓰는 중인 꾸러미에는 알림이 간 적이 없다.

## 2. always 절

이것을 `always` 절에 적은 것입니다. 5장의 기능 파일에서 `always`의 `none`을 바꿉니다.

```
always
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given Restock.I1
      requires checked
  I2  for every shelf in shelfs: shelf.set_aside equals
      (sum of line.quantity for line in lines of baskets in Ready where line.item equals shelf.item)
      requires checked
  I3  for every shelf in shelfs: shelf.given equals
      (sum of line.quantity for line in lines of baskets in Collected where line.item equals shelf.item)
      requires checked
  I4  for every basket in baskets: (count of PickupNotice(basket)) at most 1
      requires checked
  I5  for every basket in baskets in Draft: (count of PickupNotice(basket)) equals 0
      requires checked
```

검사: 통과합니다(종료 코드 0).

문장마다 아래에 `requires checked`를 적었습니다. 이 불변식이 검사로 확인되기를 요구한다는 뜻입니다(12장). I1 아래의 `given`은 4절에서 봅니다.

`always`의 문장은 범위 안에서 도달할 수 있는 모든 상태에서 참이어야 합니다. 처음 상태도, 어떤 사건열 뒤의 상태도 모두입니다. 검사기는 3장의 유한한 세계에서 모든 상태를 따라가며 문장마다 평가하고, 거짓이 되는 상태가 있으면 그곳에 이르는 가장 짧은 사건열을 보여 줍니다.

한 번도 견주지 않은 문장도 있습니다. `for every`로 볼 것이 범위에 하나도 없거나, `whenever`의 조건이 어느 상태에서도 참이 아니면 그 뒤의 조건은 한 번도 계산되지 않습니다. 그런 문장은 깨지지 않지만 확인된 것도 아닙니다. 그래서 `check`는 통과하면서 `주의`로 `한 번도 견주지 않아 checked 증거를 기록하지 않습니다`라고 알리고, 그 문장이 `requires checked`이면 감사에서 미달입니다(12장). `within`의 기한(8장 5절)과 `test`가 남기는 `tested`도 같습니다. 조건이 틀렸으면 고치고, 범위가 그 경우를 담지 못한 것이면 범위를 넓혀 달라고 범위를 쓰는 사람에게 청합니다. 5장 10절의 공허한 행과 같은 일이지만, 행은 실패이고 문장은 알림입니다.

## 3. 불변식이 잡는 실수

5장 11절의 실수를 다시 해 봅니다. 행 6에서 `ItemFreed`를 내보내는 것을 지웁니다.

```
  | 6  | Ready     | Cancel         | all_lines_held(basket: basket) equals yes | Cancelled | nothing | nothing                                                                                                      |
```

검사: 실패합니다(종료 코드 1). `[I2] 불변식이 깨집니다`

이번에는 실패합니다. 물린 꾸러미는 이제 준비된 꾸러미가 아닌데 그 물건이 떼어진 채 남으니, 떼어 둔 수가 준비된 꾸러미들의 신청과 같다는 I2가 깨집니다.

다른 실수도 해 봅니다. 받아 갈 때(행 5) 떼어 둔 물건을 푸는 것을 잊습니다.

```
  | 5  | Ready     | Collect        | all_lines_held(basket: basket) equals yes | Collected | nothing | for every line in basket.lines: ItemGiven(line: line)                |
```

검사: 실패합니다(종료 코드 1). `[I1] 불변식이 깨집니다` `[I2] 불변식이 깨집니다` `시나리오: Submit(b1) → Collect(b1)`

물건이 떼어진 채로 내준 것으로도 적히니 두 번 센 셈이고, I1과 I2가 함께 깨집니다.

표에서 어떤 사건을 내보내는 것을 빠뜨렸을 때 깨지는 불변식이 있어야, 그 사건이 표에 있어야 하는 까닭이 진술 안에 남습니다. `ItemHeld`와 `ItemFreed`는 I2가, `ItemGiven`은 I3이 지킵니다. I4와 I5는 `PickupNotice`가 두 번 가거나 신청 중에 가는 것을 막을 뿐, 빠뜨린 것은 잡지 않습니다. 빠뜨린 것은 8장의 기한 L1이 잡습니다. 지키는 불변식이 없는 사건은 11장의 판별 질문으로 사람에게 넘어갑니다. 질문이 많아지면 사람의 승인이 느려지고 부정확해집니다(`goethe-lang/docs/guide-ai.md` 6절).

## 4. given

I1은 이 기능만으로는 지킬 수 없습니다. 선반의 `on_hand`는 이 기능 밖에서 바뀌기 때문입니다. 창고에 물건을 채우거나 상한 것을 버리는 일은 다른 기능 `Restock`이 맡는다고 해 봅니다. 그 기능이 "떼어 두거나 내준 수보다 아래로 `on_hand`를 줄이지 않는다"는 문장 I1을 가지고 있다면, 이 기능의 I1은 그것에 기댑니다. 그 기댐을 `given <기능>.<문장 번호>`로 적습니다.

기능 사이의 합성은 지금 `given`과 `handled by`로 의존을 드러내는 데까지만 설계되어 있습니다(설계 문서 13절). 검사기는 `given`의 꼴과 이 기능 안의 참조만 봅니다. `Restock`이라는 기능과 그 I1이 정말 있는지는 보지 않습니다. 그래서 진술을 읽는 사람은 기댄 문장을 따로 확인해야 합니다. AI가 보고할 때도 기댄 문장을 목록에 적습니다(`goethe-lang/docs/guide-ai.md` 9절).

검사기가 보는 것은 셋입니다. `<이름>.<이름>` 꼴인지, 그 문장 자신을 가리키지 않는지, 이 기능의 문장을 가리키면 그 번호가 이 기능에 있는지입니다. 다른 기능을 가리키면 점 뒤가 문장 번호의 꼴인지도 보지 않습니다.

```
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given Restock
      requires checked
```

검사: 실패합니다(종료 코드 1). `I1: given 은 '<기능>.<문장 번호>' 꼴이어야 합니다: 'Restock'`

```
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given ShareBasket.I1
      requires checked
```

검사: 실패합니다(종료 코드 1). `I1: given ShareBasket.I1 이(가) 이 문장 자신을 가리킵니다`

```
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given ShareBasket.I9
      requires checked
```

검사: 실패합니다(종료 코드 1). `I1: given ShareBasket.I9 의 문장 I9 이(가) 이 기능 ShareBasket 에 없습니다`

`given`은 불변식에만 적습니다. 다른 문장에 적은 `given`은 검사기가 읽지 못합니다(부록 라). 기대는 문장이 여럿이면 쉼표로 이어 한 줄에 적습니다(`given Restock.I1, Stocktake.I2`). `given` 줄을 둘 적으면 읽지 못합니다(부록 라).

## 5. 뺄셈의 근거

2장 4절에서 미뤄 둔 정의 `free`를 이제 어휘에 넣을 수 있습니다. 선반에서 아직 아무에게도 떼어 두거나 내주지 않은 수입니다. 뺄셈의 결과가 음수가 아니라는 근거가 I1입니다. `line_fits`도 이 정의를 써서 다시 적습니다.

```
-- 선반에서 아직 아무에게도 떼어 두거나 내주지 않은 수.
define free(shelf) : Count
  is (shelf.on_hand - shelf.set_aside - shelf.given) since ShareBasket.I1

-- 이 줄을 이 선반에서 더 떼어 둘 수 있다.
define line_fits(shelf, line) : yes or no
  is free(shelf: shelf) at least line.quantity
```

검사: 통과합니다(종료 코드 0).

`since ShareBasket.I1`은 기능 `ShareBasket`의 문장 I1을 가리킵니다. 근거가 이 기능의 문장을 가리키면 검사기는 그 문장이 있는지 봅니다. 다른 기능의 문장을 가리키는 근거는 그 문장이 있는지 보지 않습니다. 그 식이 부르는 함수나 결정표(15장)의 명제를 가리키는 근거(`since Discount.I1`)는 그 명제가 있는지, 넘긴 인자에서 참인지 봅니다. 표의 `when`, `does`, `emits` 칸에서도, 불변식과 기한과 예시에서도 같습니다. 참인지는 탐색이 닿은 값에서만 봅니다. 그 식이 부르지 않는 함수나 결정표의 명제를 가리키면 어느 자리에서나 실패입니다(종료 코드 1). 다만 그 `since`가 아래의 첫째부터 넷째까지의 자리에 있지 않으면 먼저 읽지 못합니다(종료 코드 2). 식에 붙인 근거가 이 폴더에 없는 이름을 들면 어느 칸에서도 보지 않습니다. 그리고 탐색하는 모든 상태에서 정의의 결과가 결과 타입의 한계(`Count`는 0부터 9) 안인지 봅니다. 근거로 든 문장이 정말 뺄셈을 뒷받침하는지는 보지 않습니다. 그것은 사람이 읽고 판단합니다.

`since`는 검사기가 근거로 읽는 자리에만 적습니다. 다른 자리에 적으면 읽지 못합니다. 읽는 자리는 다섯입니다.

1. 수를 담는 식 전체의 끝. 정의의 결과, `does`의 새 값, 내보내는 사건의 값, 함수나 결정표에 넘기는 수(15장)입니다.
2. 거절할 수 있거나 `requires`가 있는 함수나 결정표의 부름 바로 뒤(15장 7절).
3. 수를 받는 함수나 결정표의 부름을 감싼 자리. 넘기는 수들의 근거입니다. 조건과 불변식에서도 읽습니다.
4. 리터럴(`2`처럼 바로 적은 수)이 아닌 수로 나누는 나눗셈과 나머지를 감싼 자리(6장 4절). 조건과 불변식에서도 읽습니다. 근거가 꼭 있어야 하는 것은 나누는 수가 타입으로 보아 0일 수 있을 때입니다.
5. 부르는 함수나 결정표의 명제를 근거로 들며 그 부름을 감싼 자리. 조건과 불변식에서도 읽습니다.

열거 값과 예·아니오 값을 담는 자리(필드의 새 값, 내보내는 사건의 값, 함수나 결정표에 넘기는 값)에는 그 값이 둘째, 셋째, 다섯째의 부름일 때만 적습니다(15장 7절).

불변식 안의 뺄셈은 담는 자리가 아니므로 근거를 적지 않습니다.

```
  I6  for every shelf in shelfs: ((shelf.on_hand - shelf.set_aside) since I1) at least 0
      requires checked
```

검사: 읽지 못합니다(종료 코드 2). `검사기가 보지 않습니다`

근거로 든 문장의 번호를 바꾸면, 정의가 근거를 잃습니다.

```
  I6  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given Restock.I1
      requires checked
```

검사: 실패합니다(종료 코드 1). `정의 free: 근거 ShareBasket.I1 이(가) 없습니다`

`free`를 어휘에 넣은 뒤 3절의 둘째 실수(받아 갈 때 물건을 풀지 않음)를 다시 해 보면, 뺄셈이 음수가 되었다는 오류도 함께 나옵니다. 쌀 둘을 떼어 둔 채 둘을 내주었다고 적었으니, 쌀 두 봉지가 있던 선반에서 넷이 빠진 셈입니다.

## 6. 이 장의 진술

어휘는 `free`를 더하고 `line_fits`를 고친 것이고, 기능은 5장의 파일에 2절의 `always` 절을 넣은 것입니다. 두 파일은 `examples/ch07/`에 있습니다. 검사기의 출력에서 불변식 다섯이 모두 성립한다는 줄을 봅니다.

```
$ python3 $GOETHE check share_basket.goethe
  도달 가능한 상태 93개, 전이 837개를 모두 확인했습니다
  통과  불변식 5개, 기한 0개의 조건, impossible 주장, 타이머 탈출, 담는 자리의 한계와 근거가 모든 상태에서 성립합니다
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

5장의 진술을 돌리면 `도달 가능한 상태 40개`가 나오는데, 이 장의 진술은 93개입니다. I4와 I5가 `PickupNotice`의 횟수를 세게 했기 때문입니다. 검사기는 `count of`가 묻는 사건(과 8장, 9장의 타이머, 가정, 기한이 쓰는 사건)만 세고, 센 횟수도 상태의 일부가 됩니다.

## 7. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 문장 | `I<n>  <조건>` | 도달할 수 있는 모든 상태에서 참이어야 합니다. 조건은 6장의 모든 것을 씁니다. 범위에서 한 번도 견주지 않은 문장에는 `checked`와 `tested`가 남지 않고, 가정을 지킨 사건만으로 `test`의 무작위 실행에서 깨지는 문장에는 `tested`가 남지 않습니다(12장 6절) |
| 기대는 문장 | `given <기능>.<문장 번호>, …` | 불변식에만 적습니다. 한 줄에 쉼표로 잇습니다. 꼴과 이 기능 안의 참조만 확인합니다 |
| 요구하는 증거 | `requires checked, tested` | 12장 |
| 어휘의 근거 | `since <기능>.<문장 번호>` | 이 기능의 문장을 가리키면 그 문장이 있는지를, 그리고 탐색에서 정의의 결과가 결과 타입의 한계를 넘지 않는지를 확인합니다 |

## 8. 이 장의 요약

- 불변식은 모든 도달 상태에서 참이어야 하는 조건이고, 표의 여러 행이 함께 지켜야 하는 양과 한계를 적습니다. 표를 다시 적지 않습니다.
- 표에서 내보내는 사건마다 그것을 빠뜨리면 깨지는 불변식이 있게 합니다.
- `given`은 다른 기능의 문장에 기대는 것을 드러냅니다. 검사기는 꼴만 확인하므로 사람이 따로 봅니다.
- 어휘의 뺄셈은 `since`로 불변식을 근거로 듭니다.
- 이 장의 파일은 `examples/ch07/`에 있습니다.

## 9. 해 볼 것

- 해 볼 것 7-1. 행 1의 `emits`에서 `ItemHeld`를 내보내는 것을 지우면(물건을 떼어 두지 않고 받으러 오라고만 알림) 어느 불변식이 깨질까요? 돌리기 전에 짐작해 보십시오. 답은 부록 마에 있습니다.
