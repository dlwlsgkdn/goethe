# 9장. 가정

기능은 혼자 움직이지 않습니다. 바깥의 사람과 시스템이 사건을 보내고, 기능은 그것을 받아 처리합니다. 바깥이 어떻게 움직일지에 대한 기대가 가정입니다. 이 장에서는 가정을 적고, 가정이 깨졌을 때 무엇을 할지 적습니다.

## 1. 가정과 보증

설계는 기능을 가정과 보증의 짝으로 봅니다. 환경이 가정을 지키는 동안 기능은 보증을 지킵니다(설계 문서 3절). 가정은 기능의 첫머리, `assumes` 절에 둡니다(4장 2절).

가정은 사람이 확정합니다. AI가 초안을 쓰더라도 사람이 문장 하나하나를 확인합니다(결정 9). 틀린 가정 위에서는 검사가 아무리 통과해도 뜻이 없기 때문입니다. 그리고 설계는 모든 가정에 그것이 깨졌을 때의 동작을 함께 적게 합니다(설계 문서 3절. `opaque` 가정은 할 일이 없으면 적지 않습니다). 바깥은 약속을 어길 수 있고, 그때 기능이 무엇을 하는지도 진술의 일부입니다.

가정은 줄일수록 좋습니다. 환경이 지켜 주기를 기대하는 대신 표에서 직접 다룰 수 있으면 그렇게 합니다(`goethe-lang/docs/guide-ai.md` 6절). 5장의 표는 받을 수 없는 꾸러미를 받으러 와도 거절하는 행으로 다루었습니다. 그것도 좋은 진술입니다. 이 장에서는 창구의 사정을 하나 더 알게 되었다고 해 봅니다.

## 2. 고정된 꼴의 가정

창구의 프로그램은 받으러 오라는 알림이 간 꾸러미만 화면에 띄우고, 한 꾸러미를 두 번 내주지 않게 막습니다. 그렇다면 `Collect`는 `PickupNotice` 뒤에만, 꾸러미마다 한 번까지만 옵니다. 이것을 가정으로 적습니다.

```
assumes
  A1  Collect: only after PickupNotice, at most 1 in total
      if broken: drop, emit Alarm
      requires monitored
```

검사: 통과합니다(종료 코드 0).

`<사건>, <사건>: only after <사건>, at most <n> in total`은 검사기가 읽는 고정된 꼴입니다(설계 문서 5절). 생애 주기 대상의 인스턴스마다, 앞의 사건들은 뒤의 사건이 일어난 뒤에만 오고, 모두 합쳐 n번까지 온다는 뜻입니다. 이 n번은 이 기능이 받은 것만 셉니다. 이 기능이 같은 사건을 내보내기도 하면, 스스로 내보낸 것은 들지 않습니다(결정 489). 8장의 타이머와 꼴이 같습니다. 탐색은 이 약속이 깨졌는지 볼 때 앞의 사건들을 n까지 셉니다(결정 334). 그래서 n번을 다 쓴 뒤에 무엇이 일어나는지도 봅니다. 식의 `count of`가 읽는 횟수는 이 사건도 3에서 멈춥니다(6장 10절). n은 100까지 적고, 넘으면 `check`가 실패합니다(종료 코드 1). n이 크거나, 앞의 사건이나 인스턴스가 여럿이면 탐색할 상태가 많아져 상태의 상한(`--max-states`)에 걸릴 수 있습니다.

`only after PickupNotice`는 그 꾸러미에 `PickupNotice`가 한 번이라도 있은 뒤라는 뜻입니다. `Collect`마다 짝이 되는 `PickupNotice`를 요구하지 않습니다. 콜론 앞에는 이 기능이 받는 사건(`observes`의 `received`)을 적고, `only after` 뒤에는 이 기능이 받거나 내보내는 사건(`received`나 `emitted`)을 적습니다. 그 밖의 이름과 콜론 앞의 빈 항목(`Collect, :`)은 읽지 못합니다(종료 코드 2, 결정 264). 콜론 앞에 같은 이름을 겹쳐 적으면(`Collect, Collect`) 읽기는 하지만, 그 사건이 한 번 올 때마다 적은 수만큼 `at most`의 셈에 들어간다는 `주의`를 냅니다(결정 276). 판정은 바뀌지 않습니다.

꼴은 `only after`와 `at most`를 늘 함께 적습니다(결정 265). 순서만 말하고 싶으면 `at most` 뒤에 이 기능에서 참인 횟수의 위쪽 끝을 적고, 횟수만 말하고 싶으면 `only after` 뒤에 이 기능에서 그 사건보다 늘 먼저 오는 사건을 적습니다. 위의 A1은 둘 다 참입니다. 알림 뒤에만 오고, 한 꾸러미를 두 번 내주지 않습니다. 꼴을 채우려고 참인지 모르는 수나 사건을 지어 적지 않습니다. 둘 다 가정이어서, 운영 중의 기록이 그 수를 넘거나 그 사건보다 먼저 오면 `monitor`가 가정이 깨졌다고 판정합니다(12장). 참인 값을 모르면 사람에게 묻습니다. 두 부분을 따로 적는 꼴은 아직 없습니다.

`requires monitored`는 이 가정이 운영 중의 사건 기록으로 감시되기를 요구한다는 뜻입니다(12장). 고정된 꼴의 가정이 요구할 수 있는 증거는 이것 하나입니다.

꼴이 틀리면 읽지 못합니다.

```
assumes
  A1  Collect only after PickupNotice
      if broken: drop, emit Alarm
      requires monitored
```

검사: 읽지 못합니다(종료 코드 2). `A1: 가정의 형식을 해석하지 못했습니다: 'Collect only after PickupNotice'`

## 3. 가정이 표를 바꾼다

검사기는 고정된 꼴의 가정을 지키는 사건열만 따라갑니다. A1이 있으면 `Draft`의 꾸러미에 `Collect`가 오는 사건열은 없습니다. 알림이 아직 가지 않았으니까요. 받아 간 꾸러미에 `Collect`가 다시 오는 사건열도 없습니다. 두 번째이니까요. 그래서 두 칸을 `impossible`로 바꿀 수 있고, 근거는 A1입니다.

```
  | 4  | Draft     | Collect, PickupExpired        | impossible since A1, T1 |
```

검사: 통과합니다(종료 코드 0).

```
  | 9  | Collected | Collect                       | impossible since A1 |
```

검사: 통과합니다(종료 코드 0).

8장의 행 12(`Draft`에서 `PickupExpired`)는 행 4에 합쳤습니다. 두 칸이 모두 `Draft`에서 일어날 수 없는 사건이고, 근거가 A1과 T1이기 때문입니다.

물린 꾸러미에 `Collect`가 오는 칸(행 10)은 A1 아래에서도 일어날 수 있습니다. 알림이 간 뒤에 물렸다면 `Collect`는 A1을 어기지 않습니다. 그 칸을 `impossible`로 적으면 검사기가 잡습니다.

```
  | 10 | Cancelled | Collect                       | impossible since A1 |
```

검사: 실패합니다(종료 코드 1). `lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다`

검사기는 근거로 든 문장이 정말 그 칸을 막는지는 보지 않습니다. 근거가 이 기능에 있는지와, 범위 안에서 그 칸에 정말 이를 수 없는지만 봅니다. 그 칸을 막는 문장을 근거로 드는 것은 쓰는 사람의 몫이고, 맞는지는 사람이 읽고 판단합니다(`goethe-lang/docs/guide-ai.md` 6절).

## 4. if broken

가정이 깨지면 무엇을 할지를 `if broken:` 부속 절에 적습니다. 동작은 두 가지뿐이고 쉼표로 늘어놓습니다(설계 문서 5절).

- `drop`은 가정을 깬 사건을 버립니다. 상태가 바뀌지 않고, 표의 행도 쓰이지 않습니다.
- `emit <사건>`은 그 사건을 내보냅니다. 여기서는 사람이 살피도록 경보(`Alarm`)를 냅니다. `emit` 뒤에는 사건의 이름만 적습니다. 사건은 표의 대상의 인스턴스로 나가므로 `emits` 칸처럼 괄호를 붙이지 않고, 붙이면 읽지 못합니다. 이름만 적으므로 그 사건이 싣는 값은 진술이 정하지 않습니다. 운영 로그에는 그 타입의 어느 값이 실려도 됩니다(부록 바의 19). 효과(`effect:`)가 있는 사건은 여기에 적지 못합니다. 그런 사건은 표의 행의 `emits`에서만 내보내므로(2장 5절), 경보로는 효과가 없는 사건을 따로 둡니다.

`drop`이 있으면 깬 사건을 버리고 적은 사건만 내보냅니다. `drop`이 없으면 깬 사건도 표대로 처리하면서 적은 사건을 함께 내보냅니다. 이때 행의 조건과 식이 읽는 횟수(`count of`)에는 그 걸음에서 내보내는 경보가 아직 들지 않습니다. 다른 값처럼 사건이 오기 전의 값을 읽습니다(결정 333). 그 사건이 `impossible` 행에 닿으면 상태와 필드는 그대로 두고 적은 사건만 내보냅니다. A1은 알림 없이 온 `Collect`를 버리고 경보를 냅니다. 창구의 프로그램이 약속을 어겼다면 물건을 내주지 않고 사람을 부르는 것입니다.

`drop`으로 버린 사건은 `at most <n> in total`이 세는 횟수에 들지 않습니다. `count of`(6장 10절)에도 들지 않습니다. 가정과 타이머가 세는 받은 사건은 `count of`가 세는 사건과 같고, 다른 것은 `handled by` 행에 닿은 사건을 `monitor`가 가정의 판정에서만 세는 것 하나입니다(`test`도 그 칸의 `if broken` 경보를 견줄 때는 그렇게 셉니다). 가정이 깨졌든 아니든 `impossible` 행과 행이 없는 칸에 닿은 사건은 세지 않습니다. `only after` 뒤에 `if broken`의 경보를 적었을 때, `handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 경보도 예시와 `monitor`가 똑같이 그 판정에 넣습니다(6장 10절).

| 받은 사건이 지난 길 | `count of` | 가정과 타이머의 `at most` |
| --- | --- | --- |
| 처리로 끝나는 행(`lifecycle`의 7칸 행, `reactions` 표의 행)이 처리함 | 셉니다 | 셉니다 |
| `ignored` 행이 처리함 | 셉니다 | 셉니다 |
| 가정이나 타이머를 깨고 `if broken`의 `drop`으로 버려짐 | 세지 않습니다 | 세지 않습니다 |
| 가정이나 타이머가 깨졌지만 `drop`이 없어 처리로 끝나는 행이나 `ignored` 행이 처리함 | 셉니다 | 셉니다 |
| `impossible` 행에 닿음 | 세지 않습니다 | 세지 않습니다 |
| 행이 없는 칸에 닿음 | 세지 않습니다 | 세지 않습니다 |
| `handled by` 행에 닿음 | 세지 않습니다 | `check`와 예시, `test`는 그 칸을 따라가지 않아 세지 않습니다. `monitor`는 셉니다 |

경보 `Alarm`은 어휘에 사건으로 선언하고, `observes`의 `emitted`에도 더합니다. 타이머 T1도 깨졌을 때 경보를 내게 고칩니다.

```
  timer T1 : PickupExpired: only after PickupNotice, at most 1 in total; if broken: drop, emit Alarm
```

검사: 통과합니다(종료 코드 0).

두 가지 밖의 낱말은 오류입니다.

```
assumes
  A1  Collect: only after PickupNotice, at most 1 in total
      if broken: drop, alert
      requires monitored
```

검사: 읽지 못합니다(종료 코드 2). `A1: 깨졌을 때의 동작(if broken) 'alert' 을(를) 해석하지 못했습니다. drop 과 emit <사건> 만 쓸 수 있습니다`

`if broken`을 빼면 닫힘 검사가 잡습니다.

```
assumes
  A1  Collect: only after PickupNotice, at most 1 in total
      requires monitored
```

검사: 실패합니다(종료 코드 1). `가정 A1: 깨졌을 때의 동작(if broken)이 없습니다`

## 5. 한 사건에 걸린 가정 여럿

한 사건을 가정이나 타이머 여럿이 제약하면 검사기는 모두 함께 적용합니다(결정 45). 그 사건은 모두가 지켜질 때만 일어나고, 하나라도 깨지면 가정을 깬 사건입니다. 그래서 그 문장들의 `if broken`은 모두 `drop`을 적거나 모두 적지 않아야 합니다. 섞이면 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정할 수 없습니다.

```
assumes
  A1  Collect: only after PickupNotice, at most 1 in total
      if broken: drop, emit Alarm
      requires monitored
  A3  Collect: only after Submit, at most 2 in total
      if broken: emit Alarm
      requires monitored
```

검사: 읽지 못합니다(종료 코드 2). `A3: 사건 Collect 에 걸린 A1 와(과) 깨졌을 때의 동작이 맞지 않습니다.`

가정들이 서로를 막을 수도 있습니다. 사건 둘이 저마다 다른 하나가 일어난 뒤에만 온다고 적으면 어느 것도 먼저 올 수 없습니다. 그러면 검사기가 따라갈 사건열이 없어, 칸이 모두 `impossible`인 표는 아무것도 확인하지 않은 채 통과합니다. 검사기는 한 번도 오지 못한 받는 사건과 그 사건에 걸린 가정을 주의로 알립니다(`받는 사건 … 은(는) 탐색의 어느 상태에서도 오지 못했습니다`). 판정은 바꾸지 않으므로(결정 478) 어느 가정이 틀렸는지는 사람이 정합니다.

## 6. opaque

모든 가정을 고정된 꼴로 적을 수 있지는 않습니다. 나눔 창고의 진술은 선반의 `on_hand`가 실제로 선반에 놓인 물건의 수와 같다고 믿습니다. 누가 몰래 가져가면 진술의 모든 수가 틀어지지만, 이것은 사건의 차례로 적을 수 있는 약속이 아닙니다. 이런 가정은 `opaque:` 뒤에 한 문장으로 적습니다. 기계가 확인할 수 없는 가정이라는 뜻입니다.

```
assumes
  A1  Collect: only after PickupNotice, at most 1 in total
      if broken: drop, emit Alarm
      requires monitored
  A2  opaque: the on_hand of every shelf matches what is really on it
      if broken: emit Alarm
      requires assumed
```

검사: 통과합니다(종료 코드 0).

`opaque` 가정이 요구하는 것은 `assumed`입니다. 아무것도 확인하지 않고 사람이 책임진다는 뜻이고, 감사 표에 "충족"이 아니라 "신뢰"로 나옵니다(12장). `opaque` 가정의 `if broken`에는 `emit <사건>`만 적습니다. `drop`이나 다른 낱말, 사건 이름이 빠진 `emit`은 검사기가 읽지 못합니다. 동작을 다른 줄에 따로 적어도 읽지 못합니다. 어느 사건이 가정을 깬 것인지 정해지지 않아 `drop`이 버릴 것이 없기 때문입니다(부록 라). 깨졌을 때 할 일이 없으면 `if broken` 줄을 뺍니다.

`if broken`은 가정의 다음 줄에 적습니다. `opaque:` 뒤의 글은 사람이 읽는 설명이라, 거기에 이어 적은 동작은 동작으로 읽히지 않습니다. 그래서 설명에 `if broken:`이 있으면 검사기가 읽지 못합니다(결정 493). 설명에 그 말이 필요하면 콜론 없이 적습니다. 다음 줄에 적을 때 `if`와 `broken` 사이를 빈칸 하나로 띄우지 않아도 읽지 못합니다(결정 496).

```
  A2  opaque: the on_hand of every shelf matches what is really on it; if broken: emit Alarm
      requires assumed
```

검사: 읽지 못합니다(종료 코드 2). `opaque 가정의 글에 적은 'if broken:' 은 동작으로 읽지 않습니다`

위의 A2에 적은 `Alarm`은 수가 어긋난 것이 드러났을 때 나옵니다. 그때가 언제인지는 기계가 알 수 없습니다. 그래서 운영 기록에 이 `Alarm`이 나와도 `monitor`는 위반으로 적지 않고, 견주지 않은 출력으로 세어 A2의 경보라고 적습니다(12장). A1이나 표의 행이 요구한 `Alarm`은 다릅니다. 나와야 할 때 빠지면 위반입니다. `test`는 구현을 시험 환경에서 돌리므로 이 가정이 지켜지는 것으로 봅니다. 구현이 거기서 A2의 `Alarm`을 내면 불일치입니다.

검사기는 `opaque` 가정을 탐색에 쓰지 않습니다. 고정된 꼴로 적을 수 있는 A1을 `opaque`로 바꿔 보면 그것이 드러납니다.

```
assumes
  A1  opaque: people only come to collect a basket after they hear it is ready
      if broken: emit Alarm
      requires assumed
```

검사: 실패합니다(종료 코드 1). `lifecycle #4 은 impossible 이라고 했지만 도달할 수 있습니다`

A1이 탐색을 막지 않으니, A1을 근거로 든 칸에 다시 이를 수 있게 되었습니다. 고정된 꼴로 쓸 수 있는 가정을 `opaque`로 쓰는 것은 금지된 수리입니다(`goethe-lang/docs/guide-ai.md` 8절).

## 7. 이 장의 진술

어휘에 `event Alarm(basket)`을 더하고, 기능의 `assumes`, `emitted`, 타이머, 표의 행 4와 9를 고친 것입니다. 파일은 `examples/ch09/`에 있습니다.

```
$ python3 $GOETHE check share_basket.goethe
  통과  상태 4 × 수신 사건 4 = 16칸이 모두 채워져 있습니다
  통과  불변식 5개, 기한 1개의 조건, impossible 주장, 타이머 탈출, 담는 자리의 한계와 근거가 모든 상태에서 성립합니다
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

## 8. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 고정된 꼴 | `A<n>  <사건>, …: only after <사건>, at most <n> in total` | 인스턴스마다 앞의 사건들은 뒤의 사건이 한 번이라도 있은 뒤에만, 모두 합쳐 n번까지 옵니다. 검사기는 이것을 지키는 사건열만 따라갑니다. 앞의 사건은 `received`에, 뒤의 사건은 `received`나 `emitted`에 있어야 합니다. 두 부분은 늘 함께, 참인 값으로 적습니다. n은 100까지입니다 |
| 기계가 확인할 수 없는 것 | `A<n>  opaque: <한 문장>` | 탐색에 쓰지 않습니다. `requires assumed`입니다. 문장에 `if broken:`을 적으면 읽지 못합니다 |
| 깨졌을 때 | `if broken: drop, emit <사건>` | 동작은 `drop`과 `emit <사건>`뿐입니다. `emit` 뒤에는 이름만 적습니다. 효과가 있는 사건은 적지 못합니다. `drop`이 없으면 표대로 처리하며 함께 내보냅니다. 고정된 꼴의 모든 가정과 타이머에 적습니다. `opaque`에는 `emit <사건>`만 적고, 할 일이 없으면 줄을 뺍니다 |
| 한 사건에 여럿 | 같은 사건을 제약하는 가정과 타이머 | 모두 함께 적용합니다. `if broken`은 모두 `drop`을 적거나 모두 적지 않습니다 |
| 요구하는 증거 | 고정된 꼴은 `requires monitored`, `opaque`는 `requires assumed` | 12장 |

## 9. 이 장의 요약

- 가정은 환경에 대한 기대이고, 기능의 첫머리에 둡니다. 사람이 확정합니다.
- 고정된 꼴의 가정은 검사기의 탐색을 좁힙니다. 그 덕에 이를 수 없게 된 칸은 `impossible since A…`로 적습니다.
- 고정된 꼴은 `only after`와 `at most`를 늘 함께 적습니다. 한쪽만 뜻해도 다른 쪽에 이 기능에서 참인 값을 적고, 지어낸 값을 적지 않습니다.
- 고정된 꼴의 모든 가정에 `if broken`을 적습니다. 동작은 `drop`과 `emit <사건>`뿐입니다.
- 기계가 확인할 수 없는 가정은 `opaque`로 적고 `assumed`를 요구합니다. 고정된 꼴로 쓸 수 있는 것을 `opaque`로 쓰지 않습니다.
- 이 장의 파일은 `examples/ch09/`에 있습니다.

## 10. 해 볼 것

- 해 볼 것 9-1. A1의 `if broken`에서 `drop`을 빼면(`if broken: emit Alarm`) 알림 없이 온 `Collect`는 어떻게 처리될까요? 검사기는 통과라고 할까요? 답은 부록 마에 있습니다.
