# 11장. 예시와 판별 질문

검사기가 통과라고 답해도, 진술이 사람이 원한 것인지는 모릅니다. 검사기는 진술이 스스로 모순되지 않는지, 빠진 칸이 없는지를 볼 뿐이고, 그것이 의도와 같은지는 사람만 판정할 수 있습니다. 설계는 이 판정을 승인이라고 부르고, 승인을 문서를 읽고 버튼을 누르는 일이 아니라 질문에 답하는 일로 정했습니다(결정 8, 설계 문서 10절). 이 장에서는 검사기가 질문을 만드는 법과, 사람의 답을 예시로 남기는 법을 봅니다.

## 1. 왜 질문인가

결정 8은 그 까닭을 이렇게 적습니다. AI가 진술까지 쓰면 사람은 검토자가 되는데, 읽기만 하는 검토는 빠진 것을 놓칩니다.

그 대신 검사기가 진술을 한 군데 바꾼 변이를 만들고, 원래 진술과 변이의 결과가 갈리는 사건열을 찾아, 어느 쪽이 의도인지 묻습니다(설계 문서 10절). 이것이 판별 질문입니다.

## 2. questions

10장까지 지은 진술로 `questions`를 돌려 봅니다.

```
$ python3 $GOETHE questions share_basket.goethe
기능 ShareBasket: 진술을 한 군데씩 바꾼 변이 42개를 만들었습니다.
검토되지 않은 문장이 기각한 변이 34개  (사람에게 묻지 않습니다)
이미 답한 변이 0개  (examples 가 배제합니다)
사람이 답해야 하는 질문 8개
  질문 1 / 8     대상: 정의 line_fits 의 'at least'
    시나리오 : Submit(b1)      [b1 의 주문 내용: rice x 2, beans x 1]
    현재 진술: b1: Draft → Ready, rice.set_aside 0 → 2, beans.set_aside 0 → 1, emits ItemHeld(b1, beans, 1), ItemHeld(b1, rice, 2), PickupNotice(b1)  (lifecycle #1)
    변이     : b1: Draft → Draft, emits Refused(b1)  (lifecycle #2)      (at least → more than)
    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]
  질문 7 / 8     대상: lifecycle #6 의 칸 Ready, Cancel
    시나리오 : Submit(b1) → Cancel(b1)      [b1 의 주문 내용: rice x 2, beans x 1]
    현재 진술: b1: Ready → Cancelled, rice.set_aside 2 → 0, beans.set_aside 1 → 0, emits ItemFreed(b1, beans, 1), ItemFreed(b1, rice, 2)  (lifecycle #6)
    변이     : 무시  (lifecycle #6)      (무시(ignored)로 바꿈)
    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]
```

출력의 몇 줄을 생략했습니다. 검사기는 변이 42개를 만들었습니다. 그 가운데 34개는 진술의 다른 문장이 스스로 막았습니다. 이를테면 행 1에서 `ItemHeld`를 빼는 변이는 I2가 깨지므로 물을 필요가 없습니다. 7장에서 내보내는 사건마다 그것을 지키는 불변식을 두라고 한 까닭이 여기 있습니다. 불변식이 많이 지킬수록 사람에게 가는 질문이 줄어듭니다. 설계 문서 10절은 주문 접수의 프로토타입에서 변이 7개 가운데 사람에게 간 질문이 2개였다고 적습니다.

남은 8개는 진술의 어느 문장도 막지 못한 변이입니다. 질문 1은 `line_fits`의 `at least`를 `more than`으로 바꾼 변이입니다. 그러면 쌀이 정확히 두 봉지 남았을 때 쌀 둘을 신청한 `b1`이 거절됩니다. 원래 진술은 받아 주고, 변이는 거절합니다. 어느 쪽이 의도인지는 진술만 보아서는 알 수 없고, 사람이 정해야 합니다. 출력의 "주문 내용"은 주문 접수 예시의 낱말로 꾸러미의 줄을 적은 것입니다(부록 라).

질문에는 셋 가운데 하나로 답합니다. 현재 진술이 맞으면 `[현재 진술]`, 변이가 맞으면 `[변이]`, 둘 다 틀리면 `[둘 다 아님]`입니다. 변이가 맞다면 진술을 고쳐야 하고, 둘 다 아니면 진술과 요청을 다시 보아야 합니다.

## 3. 답을 예시로 남기기

사람이 답하면 그 답을 `examples` 절에 남깁니다. 예시는 `trace:`(사건열)와 `expect:`(사건열 뒤에 참이어야 하는 조건)의 짝입니다. 나눔 창고를 운영하는 사람이 여덟 질문에 모두 `[현재 진술]`이라고 답했다고 하고, 그 답을 다섯 예시로 적습니다.

```
examples
  E1  trace: Submit(b1)
      expect: b1.state equals Ready
  E2  trace: Submit(b1), Submit(b2)
      expect: (b2.state equals Draft) and ((count of Refused(b2)) equals 1)
  E3  trace: Submit(b1), Cancel(b1), Collect(b1)
      expect: (count of Refused(b1)) equals 1
  E4  trace: Cancel(b1)
      expect: b1.state equals Cancelled
  E5  trace: Submit(b1), Cancel(b1)
      expect: free(shelf: shelf of rice) equals 2
```

검사: 통과합니다(종료 코드 0).

예시 하나가 질문 여럿을 함께 막기도 합니다. E2는 거절된 꾸러미가 `Draft`에 남고 거절이 한 번 나갔다고 적어, 질문 2(거절을 내보내지 않는 변이)와 질문 4(거절하며 취소하는 변이)를 함께 막습니다. E5는 물린 꾸러미의 쌀이 다시 선반에 남는다고 적어 질문 7을 막습니다.

`trace`와 `expect`에서는 범위 파일의 인스턴스 이름(`b1`, `rice`)을 그대로 씁니다. 꾸러미처럼 생애 주기 대상의 인스턴스에는 `b1.state`처럼 바로 필드를 붙일 수 있습니다. 다른 인스턴스는 `shelf of rice`처럼 찾고, 필드가 필요하면 정의에 넘깁니다(E5의 `free`). `expect`에는 6장의 모든 낱말을 쓸 수 있고, 조건은 사건열 뒤의 상태에서 평가합니다(결정 62).

예시는 사람이 답한 것만 옮깁니다. AI가 답을 짐작해 예시로 지어내지 않습니다(`goethe-lang/docs/guide-ai.md` 2절). 예시는 사람의 판정을 기록한 것이기 때문입니다.

예시를 넣고 `questions`를 다시 돌리면 남은 질문이 없습니다.

```
$ python3 $GOETHE questions share_basket.goethe
이미 답한 변이 8개  (examples 가 배제합니다)
사람이 답해야 하는 질문 0개
```

## 4. check가 예시를 보는 법

`check`의 넷째 부분이 예시입니다. 검사기는 예시마다 사건열을 처음 상태부터 돌리고, 끝의 상태에서 `expect`를 평가합니다.

```
$ python3 $GOETHE check share_basket.goethe
[4/4] 예시 (사람이 답한 판별 질문)
  통과  E1  Submit(b1)  ⇒  b1.state equals Ready
  통과  E5  Submit(b1) → Cancel(b1)  ⇒  free(shelf: shelf of rice) equals 2
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

예시가 있으면 뒤에 진술을 고칠 때 예시와 어긋나는지가 드러납니다. 행 10을 `ignored`로 바꾸면 물린 꾸러미를 받으러 와도 거절하지 않게 되고, 사람이 답한 E3과 어긋납니다.

```
  | 10 | Cancelled | Collect                       | ignored |
```

검사: 실패합니다(종료 코드 1). `충돌  E3  Submit(b1) → Cancel(b1) → Collect(b1)  ⇒  (count of Refused(b1)) equals 1`

이것을 충돌이라고 부릅니다. 충돌이 나면 진술을 쓰는 쪽은 멈추고 사람에게 묻습니다. 예시를 고치거나 지워 충돌을 없애지 않습니다. 사람이 답한 예시를 고치거나 지우는 것은 금지된 수리입니다(`goethe-lang/docs/guide-ai.md` 8절).

예시에서 이름을 다르게 쓰면 검사기가 읽을 때 짚어 줍니다.

```
  E4  trace: Cancel(b9)
```

검사: 읽지 못합니다(종료 코드 2). `E4: 범위 pantry_small 에 없는 주문 b9 을(를) 가리킵니다`

```
  E4  trace: Cancle(b1)
```

검사: 읽지 못합니다(종료 코드 2). `E4: trace 의 Cancle(b1) 을(를) 읽지 못했습니다. 사건 Cancle 은(는) 이 기능의 observes 의 received 에 없습니다`

받는 사건이 아닌 이름은 읽지 못합니다. 선반처럼 생애 주기 대상이 아닌 인스턴스에 바로 필드를 붙여도, 다른 엔티티를 가리키지 않는 필드 뒤에 다시 필드를 이어도(`b1.state.zzz`) 읽지 못합니다. 다른 엔티티를 가리키는 필드 뒤에는 한 번 더 이을 수 있습니다(`b1.home.on_hand`, 6장 2절). 이런 `expect`는 정의를 거쳐 씁니다(E5의 `free`).

```
      expect: rice.set_aside equals 0
```

검사: 읽지 못합니다(종료 코드 2). `E5: expect 의 rice.set_aside 을(를) 읽지 못했습니다. rice 은(는) 표의 대상 Basket 의 인스턴스가 아니라 Shelf 의 인스턴스라서 .필드를 바로 붙이지 못합니다. shelf of rice 로 찾아 정의의 인자로 넘기거나 for some 으로 고릅니다`

`expect`가 없는 예시는 읽지 못합니다.

```
  E4  trace: Cancel(b1)
```

검사: 읽지 못합니다(종료 코드 2). `E4: 예시에는 trace 와 expect 가 필요합니다`

## 5. 질문이 되지 않는 변이

모든 변이가 질문이 되지는 않습니다. 34개는 다른 문장이 막았습니다. `questions`는 6장의 `whenever`, `exactly when`, `between`을 바꾼 변이(방향 바꾸기, 한 방향과 양방향의 교체, 구간 끝 빼기)도 만들지만, 이 변이는 표의 동작을 바꾸지 않으므로 질문이 되지 않습니다(`goethe-lang/docs/guide-ai.md` 10절). 그래서 `whenever`와 `exactly when` 가운데 어느 것을 쓸지는 판별 질문으로 확인되지 않습니다. 6장 8절처럼 요청이 말한 방향만큼 쓰고, 진술을 읽는 사람이 그 낱말을 직접 봅니다.

`questions`는 변이를 하나도 막지 못한 문장도 알려 줍니다. 그런 문장은 이 범위에서 아무것도 지키지 않거나, 표를 다시 적었을 수 있습니다. 그 문장을 지우지 말고, 지키는 양이나 한계로 고쳐 쓸 수 있는지 봅니다(`goethe-lang/docs/guide-ai.md` 8절의 `statement-inactive`).

## 6. 이 장의 진술

10장의 기능에 `examples` 절을 더한 것입니다. 파일은 `examples/ch11/`에 있습니다. 예시가 `count of Refused`를 물으므로 검사기가 거절의 횟수도 세게 되어, 따라가는 상태가 많아지고 횟수의 상한에 대한 `주의`도 나옵니다(6장 10절).

```
$ python3 $GOETHE check share_basket.goethe
  도달 가능한 상태 8960개, 전이 76416개를 모두 확인했습니다
  주의  사건 Refused 의 횟수가 상한 3 에 이른 뒤에도 일어나 더 세지 않았습니다(포화). 그 뒤의 상태에서 이 사건의 횟수를 쓰는 확인은 상한 3 까지만 유효합니다
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

## 7. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 예시 | `E<n>  trace: <사건>(<인스턴스>), …` | 사건열은 처음 상태부터 돕니다. 인스턴스는 범위 파일의 이름입니다 |
| 기대 | `expect: <조건>` | 사건열 뒤의 상태에서 평가합니다. 생애 주기 대상의 인스턴스에만 `.필드`를 바로 붙입니다. 사건의 횟수는 3에서 멈추지 않고 실제 횟수로 셉니다 |
| 절 | `examples` | 절째 빼도 됩니다. 사람이 답한 것만 적습니다 |
| 질문 | `python3 $GOETHE questions <기능>` | 다른 문장과 예시가 막지 못한 변이를 사건열과 함께 묻습니다 |

## 8. 이 장의 요약

- 승인은 질문에 답하는 일입니다. 검사기가 진술을 한 군데씩 바꾼 변이를 만들고, 결과가 갈리는 사건열로 어느 쪽이 의도인지 묻습니다.
- 다른 문장이 막은 변이는 묻지 않습니다. 불변식이 많이 지킬수록 질문이 줄어듭니다.
- 사람의 답은 `trace`와 `expect`의 예시로 남기고, 사람이 답한 것만 적습니다.
- 진술을 고쳐 예시와 어긋나면 충돌입니다. 예시를 고치지 말고 사람에게 묻습니다.
- 이 장의 파일은 `examples/ch11/`에 있습니다.

## 9. 해 볼 것

- 해 볼 것 11-1. 질문 1에 `[변이]`라고 답했다면(남은 물건이 신청한 수보다 많을 때만 떼어 준다) 진술의 무엇을 고치고 어떤 예시를 적어야 할까요? 답은 부록 마에 있습니다.
