# 1장. 시작하기

이 장에서는 빈 폴더에서 시작해 파일 세 개를 한 줄씩 짓고, 검사기가 통과라고 답할 때까지 갑니다. 그다음 일부러 몇 군데를 틀리게 고쳐, 검사기가 무엇이라고 답하는지 봅니다. 여기서 쓰는 낱말은 모두 뒤의 장에서 다시 자세히 다룹니다. 이 장에서는 한 바퀴를 돌아보는 데 필요한 만큼만 설명합니다.

## 1. 준비

검사기는 저장소의 `goethe-lang/prototype/goethe.py` 하나입니다. Python 3.14만 있으면 돌아가고, 따로 설치할 것은 없습니다. 확인하는 판은 Python 3.14 하나이고, 다른 판에서 도는지는 확인하지 않습니다. `python3 --version`이 3.14가 아니면 3.14를 들인 뒤(예: `uv python install 3.14`) `PATH="$HOME/.local/bin:$PATH" python3.14 -m venv ~/.venvs/goethe && . ~/.venvs/goethe/bin/activate`를 돌리십시오(uv는 `python3.14`를 `~/.local/bin`에 둡니다). 그 셸에서는 `python3`가 3.14입니다. 이 안내서에서는 검사기의 자리를 셸 변수 `GOETHE`에 적어 두고 씁니다. 저장소를 받은 자리에 맞게 고쳐 적으십시오.

```
export GOETHE=~/goethe/goethe-lang/prototype/goethe.py
```

그다음 작업할 빈 폴더를 하나 만들고 그 안으로 들어갑니다. 이 장의 파일 세 개는 모두 이 폴더에 둡니다. 검사기는 기능 파일과 같은 폴더에서 어휘와 범위를 찾기 때문입니다.

```
mkdir pantry
cd pantry
```

이 안내서의 예는 동네의 나눔 창고입니다. 이웃이 쌀이나 콩 같은 물건을 꾸러미로 신청하면 창고가 물건을 떼어 두고, 이웃이 와서 받아 갑니다. 이 장에서는 그 가운데 가장 작은 조각 하나, 꾸러미를 신청하면 받을 준비가 된다는 것만 적습니다.

## 2. 어휘 파일

어휘 파일은 이 도메인에 무엇이 있는지 적습니다. `pantry.goethe`라는 파일을 만들고 첫 줄을 씁니다.

```
vocabulary Pantry                          owner: human  grammar: 2
```

첫 줄은 이 파일이 어휘이고 이름이 `Pantry`라는 것을 밝힙니다. 뒤의 `owner: human`은 이 어휘를 사람이 확정했다는 표시입니다. 어휘는 AI가 초안을 내더라도 사람이 문장마다 확정하는 파일이기 때문입니다(머리말 3절). 가운데의 빈칸은 보기 좋으라고 넣은 것이고 뜻이 없습니다. 끝의 `grammar: 2`는 이 파일을 goethe 2의 꼴로 썼다는 표지입니다. 표지가 없는 파일은 검사기가 읽지 않습니다.

빈 줄 하나를 두고 엔티티를 적습니다. 엔티티는 이 도메인에 있는 것 한 종류입니다. 여기서는 꾸러미 신청 하나가 엔티티 `Basket`입니다.

```
vocabulary Pantry                          owner: human  grammar: 2

entity Basket
  state : one of Draft, Ready

-- 받는 사건
event Submit(basket)
```

`entity Basket` 아래에 들여 쓴 줄이 꾸러미의 필드입니다. 필드 `state`는 `Draft`(신청서를 쓰는 중)와 `Ready`(받을 준비가 됨) 가운데 하나의 값을 가집니다. 이 필드가 곧 꾸러미의 상태가 됩니다. 마지막 줄 `event Submit(basket)`은 기능이 받을 사건 `Submit`을 선언합니다. 기능이 받는 사건은 어휘에 선언되어 있어야 합니다. 어휘 파일은 이것으로 다 되었습니다.

## 3. 범위 파일

범위 파일은 검사기가 살펴볼 작은 세계를 적습니다. 같은 폴더에 `small.world`를 만듭니다. 검사기는 따로 말하지 않으면 이 이름의 범위를 씁니다.

```
world pantry_small
  basket b1: -
```

첫 줄은 이 세계의 이름입니다. 둘째 줄은 이 세계에 꾸러미가 `b1` 하나 있다는 뜻입니다. 콜론 뒤에는 그 꾸러미의 내용을 적는데, 지금은 적을 것이 없어서 `-`를 적었습니다. 세계에 꾸러미가 하나뿐이므로, 검사기는 이 꾸러미 하나에 일어날 수 있는 일을 모두 따라가 봅니다.

## 4. 기능 파일의 첫 두 줄

이제 기능 파일 `share_basket.goethe`를 만들고 첫 두 줄을 씁니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved
```

검사: 실패합니다(종료 코드 1). `절 'assumes' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.`

첫 줄은 이 파일이 기능 `ShareBasket`이고 어휘 `Pantry`를 쓴다는 뜻입니다. 둘째 줄 `unapproved`는 아직 아무도 이 진술을 승인하지 않았다는 표시입니다. 이 상태로 검사기를 돌려 봅니다.

```
$ python3 $GOETHE check share_basket.goethe
기능 ShareBasket  (어휘 Pantry, 범위 pantry_small: 대상의 인스턴스 1개)
[1/4] 닫힘 검사
  오류  절 'assumes' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.
  오류  절 'observes' 이(가) 없습니다. 바꾸는 필드가 없으면 'state : none' 이라고 적어야 합니다.
  오류  절 'lifecycle' 이(가) 없습니다. 기능에는 표가 하나 있어야 하고, 표의 자리에는 none 을 적지 못합니다. 상태를 다루면 'lifecycle <엔티티>.<필드>  resting: <상태>, …' 표를, 이름 붙은 상태가 없으면 'reactions <엔티티>' 표를 적습니다.
결과: 실패. 위 오류를 해결해야 합니다.
```

검사기는 어휘와 범위를 찾아 읽고(첫 줄), 기능 파일에 있어야 할 절이 없다고 답했습니다. 출력의 몇 줄은 생략했습니다. 기능 파일에는 정해진 절 일곱 개가 모두 있어야 하고, 적을 것이 없는 절에도 `none`이라고 적어야 합니다(`observes`에는 `state : none`). 표만은 비울 수 없습니다. 상태를 다루는 기능은 `lifecycle` 표를, 이름 붙은 상태가 없는 기능은 `reactions` 표(5장 12절)를 적습니다. 적히지 않은 것을 짐작하지 않는다는 규칙(머리말 5절) 때문입니다. 첫 줄의 "대상의 인스턴스 1개"는 범위에 있는 표의 대상의 수이고, 여기서는 꾸러미 하나를 뜻합니다.

## 5. 기능 파일을 채우기

절을 차례대로 채웁니다. 다 채운 파일은 이렇습니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved

assumes
  none

observes
  received : Submit
  emitted  : PickupNotice
  state    : Basket.state

lifecycle Basket.state                    resting: Draft, Ready
  | # | in    | on     | when | next  | does    | emits          |
  | 1 | Draft | Submit | any  | Ready | nothing | PickupNotice() |
  | 2 | Ready | Submit | ignored |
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

절마다 무엇을 적었는지 짧게 봅니다.

- `assumes`는 환경에 대한 가정입니다. 지금은 없으므로 `none`입니다(9장).
- `observes`는 이 기능이 받는 사건(`received`), 내보내는 사건(`emitted`), 이 기능이 바꾸는 필드(`state`)입니다. 이 기능은 신청(`Submit`)을 받고, 받을 준비가 되었다는 알림(`PickupNotice`)을 내보냅니다(5장).
- `lifecycle`은 생애 주기 표입니다. 머리줄은 꾸러미의 `state` 필드가 상태라는 것과, `Draft`와 `Ready`가 오래 머물러도 되는 상태(`resting`)라는 것을 적습니다. 표의 행 1은 `Draft`에서 `Submit`을 받으면 언제나(`any`) `Ready`가 되고, 필드를 따로 바꾸지 않으며(`does` 칸의 `nothing`), `PickupNotice`를 내보낸다는 뜻입니다. 행 2는 `Ready`에서 `Submit`을 또 받으면 무시한다(`ignored`)는 뜻입니다. 표 아래 `requires checked`는 이 표가 검사로 확인되기를 요구한다는 뜻입니다(5장, 12장).
- 나머지 네 절은 지금 적을 것이 없어 `none`입니다. 각각 7장, 8장, 10장에서 다룹니다.

검사기를 다시 돌립니다.

```
$ python3 $GOETHE check share_basket.goethe
주의: share_basket.goethe:9: observes 의 emitted 에 적은 PickupNotice 은(는) 어휘 Pantry 에 선언되어 있지 않습니다. 견줄 선언이 없어 이름이 틀렸는지는 보지 못합니다

기능 ShareBasket  (어휘 Pantry, 범위 pantry_small: 대상의 인스턴스 1개)

[1/4] 닫힘 검사
  통과  상태 2 × 수신 사건 1 = 2칸이 모두 채워져 있습니다

[2/4] 유한 범위 탐색
  도달 가능한 상태 2개, 전이 2개를 모두 확인했습니다
  통과  불변식 0개, 기한 0개의 조건, impossible 주장, 타이머 탈출, 담는 자리의 한계와 근거가 모든 상태에서 성립합니다

[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)
  #1  Submit(b1)
       ⇒ b1: Draft → Ready, emits PickupNotice(b1)  (lifecycle #1)
  #2  Submit(b1) → Submit(b1)
       ⇒ 무시  (lifecycle #2)

[4/4] 예시 (사람이 답한 판별 질문)
  (없음)

결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

통과했습니다. 맨 앞의 `주의`는 내보내는 사건 `PickupNotice`를 어휘에 아직 선언하지 않았다는 것입니다. 2장에서 선언합니다. 그 아래의 출력은 네 부분입니다.

- 닫힘 검사는 상태 둘과 받는 사건 하나의 조합, 곧 두 칸에 모두 행이 있는지 보았습니다.
- 유한 범위 탐색은 꾸러미 `b1`이 놓일 수 있는 상태를 모두 따라갔습니다. 처음 상태(`Draft`)와 `Submit` 뒤의 상태(`Ready`), 두 개입니다.
- 행별 시나리오는 표의 행마다 그 행이 실제로 쓰이는 가장 짧은 사건열을 보여 줍니다. 행 2는 `Submit`을 두 번 받아야 쓰입니다. 진술을 읽는 사람은 이 사건열을 보고 그것이 원한 동작인지 판정합니다.
- 예시는 사람이 답한 질문의 기록입니다. 아직 없습니다(11장).

마지막 줄은 검사가 통과해서 증거를 장부에 적었다는 뜻입니다. 장부는 같은 폴더의 `.goethe-evidence.json`이고, 검사기가 쓰는 파일이므로 손으로 고치지 않습니다(12장).

## 6. 일부러 틀려 보기

이제 몇 군데를 일부러 틀리게 고쳐 봅니다. 검사기가 무엇을 잡는지 알면 오류 메시지를 읽기가 쉬워집니다. 하나를 고쳐 보고 나면 원래대로 되돌린 뒤 다음 것을 해 보십시오.

먼저 표에서 행 2를 지웁니다.

```
  | # | in    | on     | when | next  | does    | emits          |
  | 1 | Draft | Submit | any  | Ready | nothing | PickupNotice() |
  requires checked
```

검사: 실패합니다(종료 코드 1). `빈칸: 상태 Ready 에서 사건 Submit 에 대한 행이 없습니다`

`Ready`에서 `Submit`을 받으면 어떻게 되는지 적은 행이 없어졌습니다. 검사기는 이것을 빈칸이라고 부릅니다. 빈칸을 아무 일도 없는 것으로 읽지 않는 것이 Goethe의 규칙입니다. 정말 아무 일도 없어야 하면 `ignored`라고 적습니다.

다음은 머리줄에서 `Ready`를 머물러도 되는 상태에서 뺍니다.

```
lifecycle Basket.state                    resting: Draft
```

검사: 실패합니다(종료 코드 1). `머물 수 있다고 선언하지 않은 상태 Ready 에 타이머와 within 문장이 없습니다`

머물러도 된다고 적지 않은 상태는, 정해진 시간 안에 빠져나가는 길이 있어야 합니다. Goethe에는 기한 없는 "언젠가"가 없기 때문입니다(설계 문서 3절). 그 길을 적는 법은 8장에서 다룹니다.

다음은 첫 줄의 어휘 이름에 오타를 냅니다.

```
feature ShareBasket                              uses Pantri  grammar: 2
```

검사: 읽지 못합니다(종료 코드 2). `어휘 Pantri 을(를) 찾지 못했습니다`

이번에는 종료 코드가 2입니다. 1은 진술을 읽었지만 검사에 실패했다는 뜻이고, 2는 파일을 읽지 못했다는 뜻입니다. 검사기는 같은 폴더에서 첫 줄이 `vocabulary Pantri`인 파일을 찾았지만 없었습니다.

마지막으로 범위 파일에서 콜론을 지웁니다.

```
world pantry_small
  basket b1
```

검사: 읽지 못합니다(종료 코드 2). `세계 파일을 해석하지 못했습니다: basket b1`

범위 파일의 인스턴스 줄은 이름 뒤에 콜론이 있어야 합니다. 적을 내용이 없어도 콜론 뒤를 비우거나 `-`를 적습니다(3장).

## 7. 이 장의 요약

- 진술은 어휘(`pantry.goethe`), 범위(`small.world`), 기능(`share_basket.goethe`)의 세 파일이고, 한 폴더에 둡니다.
- `python3 $GOETHE check <기능 파일>`이 검사기를 돌립니다. 종료 코드 0은 통과, 1은 검사의 실패, 2는 파일을 읽지 못함입니다.
- 기능 파일에는 일곱 절이 모두 있어야 하고, 적을 것이 없으면 `none`이라고 적습니다(`observes`는 `state : none`, 표는 비울 수 없습니다).
- 생애 주기 표에는 상태와 받는 사건의 모든 조합에 행이 있어야 합니다. 빈칸은 오류입니다.
- 이 장의 세 파일은 `goethe-lang/docs/language/examples/ch01/`에 있습니다.

## 8. 해 볼 것

- 해 볼 것 1-1. 상태 `Collected`(받아 감)를 어휘에 더하고, `Ready`에서 사건 `Collect`를 받으면 `Collected`가 되게 해 보십시오. 검사기가 통과할 때까지 무엇을 더 고쳐야 하는지 보십시오. 답은 부록 마에 있습니다.
