# 13장. 진술을 고칠 때

진술은 한 번 쓰고 끝나지 않습니다. 요청이 바뀌고, 운영에서 배운 것이 생기고, 질문의 답이 진술을 고치게 합니다. 이 장에서는 진술을 승인하는 법, 고친 진술을 이전 것과 견주는 의미 `diff`, 그리고 보증이 약해지는 변경을 알아보는 법을 봅니다.

## 1. 승인

11장에서 사람이 여덟 질문에 답했고, 12장에서 요구한 증거가 모두 쌓였습니다. 이제 사람이 진술을 승인할 수 있습니다. 승인은 사람이 합니다. AI는 승인 줄을 승인으로 바꾸지 않고, 승인 기록을 만들거나 고치지 않습니다(`goethe-lang/docs/guide-ai.md` 2절, 8절).

승인은 두 곳에 남습니다. 하나는 기능 파일의 둘째 줄입니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
approved: human, 8 questions
```

검사: 통과합니다(종료 코드 0).

다른 하나는 기능 파일 옆의 승인 기록입니다. 이름은 기능 파일 이름에서 `.goethe`를 `.approval`로 바꾼 것(`share_basket.approval`)입니다. 승인한 진술의 해시를 적어, 승인 뒤에 진술이 바뀌면 감사가 알아챌 수 있게 합니다.

```
# 사람이 쓰는 승인 기록. 검사기는 이 파일을 쓰지 않는다
approved by: pantry desk
date: 2026-12-14
questions: 8
hash: cf89f558c2c7
```

해시는 승인 기록 없이 `audit`을 돌리면 "지금의 해시"로 알려 줍니다. 해시는 기능, 어휘, 범위의 글로 만들고, 승인 줄은 뺍니다. 그래서 승인 줄만 바꿔도 해시는 그대로입니다. 기록에는 같은 이름을 두 번 적지 않습니다. `hash:`가 두 줄이면 감사가 기록을 읽지 못합니다(종료 코드 2). 이 장의 폴더 `examples/ch13/`에는 승인한 진술과 그 기록이 있습니다. 증거를 다시 쌓고 감사를 돌립니다.

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE test share_basket.goethe --impl basket_service.py
결과: 통과. 'tested 227520 cases' 증거를 구현 해시 aa87e48f1681 에 묶어 기록했습니다.
$ python3 $GOETHE monitor share_basket.goethe log_ok.jsonl
결과: 통과. 'monitored' 증거를 장부에 기록했습니다.
$ python3 $GOETHE audit share_basket.goethe
감사 보고: ShareBasket   진술 해시 35832bd80bd0   approved: human, 8 questions
결과: 실패. 승인 뒤에 진술이 바뀌었습니다.
```

증거는 모두 충족되었고, 승인 기록이 지금의 진술과 맞으면 감사가 처음으로 통과합니다. 지금 이 폴더의 기록은 `policy` 절을 없애고(결정 273) 차례를 맡기던 위임 D1을 지우기(결정 341) 전의 것이라, 감사가 승인이 낡았다고 알립니다. 사람이 다시 승인하면 `결과: 통과`가 됩니다.

## 2. 고치기 전의 진술을 남긴다

나눔 창고에서 이틀은 너무 짧다는 말이 나와, 받으러 오는 기한을 사흘로 늘리기로 했다고 해 봅니다. 진술을 고치기 전에 지금의 진술을 다른 이름으로 남겨 둡니다. `diff`가 두 진술을 견주기 때문입니다. 이 장의 폴더에는 승인한 진술의 사본 `before.goethe`가 이미 있습니다.

```
cp share_basket.goethe before.goethe
```

기한을 바꾸고, 승인 줄을 `unapproved`로 되돌립니다. 승인은 고치기 전의 진술에 대한 것이기 때문입니다(4장 1절).

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved
```

검사: 통과합니다(종료 코드 0).

```
  L1  within 3 days of PickupNotice(basket): basket.state is one of Collected, Cancelled
```

검사: 통과합니다(종료 코드 0).

## 3. 의미 diff

`diff <이전 기능> <새 기능>`은 두 진술의 뜻을 견줍니다(설계 문서 10절). 글자의 차이가 아니라, 동작이 어떻게 달라졌는지, 보증이 어떻게 달라졌는지, 사람이 답한 예시와 어긋나는지를 보여 줍니다.

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
의미 diff: before.goethe → share_basket.goethe
동작의 차이
  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.
보증의 변화
  약화  L1: 기한이 늘었습니다: within 2 days → within 3 days
  참고  approved: 줄이 바뀌었습니다: approved: human, 8 questions → unapproved. 사람의 승인을 다시 받습니다
판정: 보증이 약해졌습니다 (L1) (사람의 재승인이 필요합니다)
```

출력은 네 부분입니다. 동작의 차이는 이전 진술이 받는 사건으로 사건열을 만들어 두 진술을 돌려, 결과가 갈리는 사건열을 보여 줍니다. 기한의 길이는 `check`가 보지 않으므로(8장 5절) 동작의 차이는 없습니다. 보증의 변화는 문장과 `requires`가 어떻게 달라졌는지입니다. 두 진술의 자체 검사는 각자를 `check`한 결과이고, 예시와의 충돌은 이전 진술의 예시가 새 진술에서 어긋나는지입니다. 충돌로 나온 예시가 새 진술에도 그대로 있으면 자체 검사에는 다시 나오지 않습니다. 자체 검사가 통과라고 해도 충돌이 있으면 종료 코드는 1입니다. 예시가 부르는 함수나 정의의 인자는 이름으로 새 진술에 넘깁니다.

새 진술이 이전 예시를 다시 돌리지 못할 때도 있습니다. 사건열의 사건을 `observes`의 `received`에서 뺐거나, 예시에 적은 이름이나 값이 새 어휘에 없거나, 그 걸음에 맞는 행이 없을 때입니다. 그런 예시는 일부러 바꾼 것이어도 까닭과 함께 충돌로 나옵니다(결정 484). 사람이 답한 것을 새 진술에서 확인하지 못했기 때문입니다. 사건을 `ignored`로 바꾼 것은 다릅니다. 받고 아무 일도 하지 않는다고 적은 것이므로 예시를 다시 돌려, 답이 같으면 충돌이 아닙니다.

기한을 늘린 것은 보증을 느슨하게 한 것이므로 "약화"로 나오고, `diff`는 종료 코드 1로 끝납니다(4절). `diff`는 기한을 초로 견주어, 줄인 기한은 "변경"으로 보입니다. 기한을 적는 꼴은 하나라(8장) 단위만 고칠 일은 없습니다. 다만 이전 진술에 남은 옛 꼴 `within <n> seconds`는 읽고, 새 진술이 같은 기한을 지금의 꼴로 적었으면 바뀌지 않은 것으로 봅니다(결정 88). 승인 줄을 되돌린 것은 판정에 세지 않는 "참고"입니다(결정 46).

감사도 다시 돌려 봅니다. 진술이 바뀌었으니 그 전에 쌓은 증거는 무효이고(12장 3절), 승인도 다시 받아야 합니다.

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE audit share_basket.goethe
  주의  승인되지 않은 진술입니다.
결과: 실패. 요구 증거 미달 6건. 승인되지 않은 진술입니다.
```

## 4. 약화

보증이 약해지는 변경은 `diff`가 "약화"로 따로 보여 주고, 종료 코드 1로 끝납니다(설계 문서 7절의 "약화의 가시화"). 무엇이 약화인지는 결정 46과 `goethe-lang/docs/guide-ai.md` 8절의 표가 정합니다. 문장을 지운 것, 요구한 증거를 낮춘 것, `impossible`로 끝나던 칸을 다른 끝으로 바꾼 것, 문장을 `delegated`나 `outside`로 옮긴 것, 예시를 지운 것, 기한을 늘린 것(결정 88), `observes`의 `state` 줄에서 필드를 뺀 것(결정 433), 함수나 결정표(15장)가 받는 입력을 줄인 것입니다.

받는 입력은 함수의 줄 맨 앞 `requires`의 조건을 좁히거나, 함수나 결정표의 입력의 타입을 좁히면 줄어듭니다. 부르는 쪽이 넘기던 값을 더는 받지 않으므로 약화입니다. `diff`는 이전 범위가 연 입력에서만 보므로, 범위가 열지 않은 입력만 줄었으면 약화로 나오지 않습니다.

I1의 `requires`에서 `tested`를 빼 봅니다.

```
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
      given Restock.I1
      requires checked
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
보증의 변화
  약화  I1: 요구 증거에서 tested 이(가) 빠졌습니다
판정: 보증이 약해졌습니다 (I1) (사람의 재승인이 필요합니다)
```

불변식 하나를 지워 봅니다.

```
  I4  for every basket in baskets: (count of PickupNotice(basket)) at most 1
      requires checked
```

검사: 통과합니다(종료 코드 0).

위 상자는 I4와 I5 가운데 I5를 지운 자리입니다.

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
  약화  I5 이(가) 삭제되었습니다: for every basket in baskets in Draft: (count of PickupNotice(basket)) equals 0
판정: 보증이 약해졌습니다 (I5) (사람의 재승인이 필요합니다)
```

검사를 통과하려고 진술을 약하게 만드는 것은 금지된 수리입니다. 깨지는 불변식을 지우거나 느슨하게 고치는 것, 요구한 증거를 낮추는 것, `state` 줄에서 필드를 빼는 것이 그렇습니다(`goethe-lang/docs/guide-ai.md` 8절). 의도한 약화라면 이유와 함께 사람에게 보고합니다. 저장소의 작업 규칙도 같은 생각을 따릅니다. 보증을 약하게 하는 변경은 변경 기록에 "약화"로 따로 남깁니다(`CONVENTIONS.md`).

## 5. 동작이 달라질 때

물린 꾸러미를 받으러 오면 거절하면서 경보도 내도록 행 10을 바꿉니다.

```
  | 10 | Cancelled | Collect                       | any                                       | Cancelled | nothing | Refused(), Alarm()                                                                                           |
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
동작의 차이
  시나리오: Submit(b1) → Cancel(b1) → Collect(b1)
    이전: b1: Cancelled → Cancelled, emits Refused(b1)  (lifecycle #10)
    이후: b1: Cancelled → Cancelled, emits Alarm(b1), Refused(b1)  (lifecycle #10)
판정: 동작 또는 보증이 달라졌습니다 (사람의 재승인이 필요합니다)
```

`diff`는 달라진 동작을 사건열로 보여 줍니다. 어휘에서 인자나 목록의 항목의 필드의 이름만 바뀌어 두 줄이 같은 글이 될 때는 그 이름을 붙여 적습니다(`line: {size: Large, need: 2}`). 사람은 그 사건열을 보고 다시 승인할지 정합니다. 행 10을 `ignored`로 바꾸면 동작이 달라질 뿐 아니라 사람이 답한 예시 E3과 어긋납니다.

```
  | 10 | Cancelled | Collect                       | ignored |
```

검사: 실패합니다(종료 코드 1). `충돌  E3  Submit(b1) → Cancel(b1) → Collect(b1)  ⇒  (count of Refused(b1)) equals 1`

```
$ python3 $GOETHE diff before.goethe share_basket.goethe
사람이 이전에 답한 예시와의 충돌
  충돌  E3  Submit(b1) → Cancel(b1) → Collect(b1)  ⇒  (count of Refused(b1)) equals 1
판정: 동작 또는 보증이 달라졌습니다 (사람의 재승인이 필요합니다)
```

## 6. 승인 뒤에 바뀐 진술

승인 줄을 그대로 둔 채 진술을 고치면 어떻게 될까요? 승인 기록의 해시가 지금의 진술과 맞지 않으므로 감사가 잡습니다.

```
  L1  within 3 days of PickupNotice(basket): basket.state is one of Collected, Cancelled
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE audit share_basket.goethe
  오류  승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다 (기록 share_basket.approval 의 해시 cf89f558c2c7, 지금 9a8e75112163)
결과: 실패. 요구 증거 미달 6건. 승인 뒤에 진술이 바뀌었습니다.
```

해시는 어휘와 범위도 묶으므로, 어휘나 범위만 바뀌어도 승인은 낡습니다. 승인 기록은 고치지 않습니다. 사람에게 다시 승인을 청하고, 승인 뒤에 무엇이 바뀌었는지는 `diff`로 보여 줍니다.

## 7. diff가 보지 않는 것

`diff`의 "같은 동작"은 이전 범위에서, 이전 진술이 받는 사건으로 만든 사건열에 대해서만의 말입니다. 범위 밖의 동작은 견주지 않습니다. 표의 `when`, `does`, `emits` 칸에 적은 `since`와 `impossible since`는 검사기가 읽는 근거라, 바뀌면 동작이 같아도 변경으로 나옵니다. 표의 다른 글은 견주지 않고 동작으로만 견줍니다. 내보내는 사건의 인자와 함수의 입력은 이름으로 견주므로, 적은 차례만 바꾼 것은 동작의 차이가 아닙니다. 글이 바뀌었는데 동작의 차이가 드러나지 않으면 그 행을 "참고"로 적습니다. 어휘의 `since`는 검사기가 읽어 확인하고(7장 5절), 바꾸면 어휘가 바뀐 것으로 나옵니다. 어휘와 범위를 함께 바꿔 새 진술을 이전 범위에서 탐색할 수 없으면 `diff`는 종료 코드 1로 끝납니다. 범위를 줄여 실패를 감추지 않았는지 볼 수 없기 때문입니다. 그때는 어휘를 바꾼 변경과 범위를 바꾼 변경을 나눠 따로 견줍니다(`goethe-lang/docs/guide-ai.md` 8절, 10절).

## 8. 정확한 규칙

| 명령과 파일 | 꼴 | 규칙 |
| --- | --- | --- |
| 승인 줄 | `approved: <누가>, <무엇>` | 사람이 씁니다. 진술을 고치면 `unapproved`로 되돌립니다 |
| 승인 기록 | 기능 파일 이름의 `.goethe`를 `.approval`로 바꾼 파일 | 사람이 씁니다. `hash:`는 기능, 어휘, 범위(같은 폴더의 `small.world`가 있으면 그것)의 해시이고 승인 줄은 뺍니다 |
| 의미 diff | `diff <이전 기능> <새 기능>` | 약화가 있거나, 두 진술 가운데 하나라도 자체 검사를 통과하지 못하거나, 예시와 충돌하거나, 이전 범위에서 탐색하지 못하면 종료 코드 1입니다 |

| diff의 분류 | 무엇 |
| --- | --- |
| 약화 | 문장의 삭제, 요구한 증거를 낮춤, `observes`의 `state` 줄에서 필드를 뺌(`test`가 그 필드를 더는 꼭 견주지 않음), `impossible`로 끝나던 칸을 다른 끝으로, 문장을 `delegated`나 `outside`로 옮김, 예시의 삭제, 기한을 늘림, 함수나 결정표가 받는 입력을 줄임(함수의 `requires`의 조건이나 입력의 타입을 좁힘) |
| 강화 | 요구한 증거를 높임, `state` 줄에 필드를 더함, 칸이 새로 `impossible`이 됨, 문장을 `delegated`나 `outside`에서 검사하는 절로 옮김, 함수가 받는 입력을 늘림(`requires`의 조건을 넓힘) |
| 추가 | 문장이나 예시를 더함 |
| 변경 | 그 밖의 글의 차이. 기한을 줄인 것, 표의 `does`나 `emits` 칸과 `impossible since`의 근거가 바뀐 것, 어휘나 범위 파일의 내용이 바뀐 것도 여기에 듭니다. 이전 진술의 옛 꼴 `within <n> seconds`를 같은 길이의 지금 꼴로 고친 것은 차이가 아닙니다 |
| 참고 | 승인 줄을 `unapproved`로 되돌림. 표의 글이 바뀌었지만 이전 범위에서 동작의 차이가 드러나지 않음. 함수나 결정표의 식이 바뀌었지만 견준 입력에서 결과의 차이가 드러나지 않음. 어휘에서 내보내는 사건의 엔티티 인자(목록의 항목이면 그 필드)의 차례를 바꿔, 구현이 돌려주는 차례가 바뀜(12장 4절) |

## 9. 이 장의 요약

- 승인은 사람이 승인 줄과 승인 기록에 남깁니다. 승인 기록의 해시가 진술, 어휘, 범위를 묶습니다.
- 진술을 고치기 전의 사본을 남기고, `diff`로 동작의 차이, 보증의 변화, 예시와의 충돌을 봅니다.
- 보증이 약해지는 변경은 "약화"로 따로 나오고 `diff`가 1로 끝납니다. 조건을 넓히는 것처럼 "변경"으로만 나오는 약화도 있으니 바뀐 문장을 읽습니다.
- 승인 뒤에 바뀐 진술은 감사가 잡습니다. 승인 기록은 고치지 않고 다시 승인을 청합니다.
- 이 장의 파일은 `examples/ch13/`에 있습니다.

## 10. 해 볼 것

- 해 볼 것 13-1. 행 4의 `impossible since A1, T1`을 `ignored`로 바꾸고 `diff`를 돌려 보십시오. 무엇이라고 할까요? 답은 부록 마에 있습니다.
