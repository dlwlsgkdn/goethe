# 12장. 증거와 장부

지금까지는 `check` 하나로 진술을 검사했습니다. 그런데 진술이 옳아도 구현이 진술대로 움직이는지, 운영 중에 바깥이 가정을 지키는지는 `check`가 알 수 없습니다. 이 장에서는 문장마다 무엇으로 뒷받침되기를 요구하는지 적는 법(`requires`)과, 그 증거를 쌓는 세 명령(`check`, `test`, `monitor`), 그리고 쌓인 증거를 감사하는 `audit`을 봅니다.

## 1. 다섯 가지 증거

증거는 다섯 종류이고, 낱말로 적습니다(설계 문서 7절).

| 증거 | 무엇을 했는가 | 여전히 믿어야 하는 것 |
| --- | --- | --- |
| `proved` | 모든 입력과 모든 사건열에 대해 증명 | 검사기, 어휘, 가정 |
| `checked` | 정한 범위 안의 모든 사건열을 탐색 | 범위 밖의 동작 |
| `tested` | 진술에서 만든 사례로 구현을 실행 | 표본에 없는 사례 |
| `monitored` | 운영 중 사건 기록을 문장과 대조 | 위반은 일어난 뒤에 압니다 |
| `assumed` | 아무것도 하지 않음. 사람이 책임 | 전부 |

한 문장이 여러 증거를 함께 가질 수 있고, 증거는 순서가 있는 등급이 아니라 집합입니다(결정 7). 결정 기록은 그 까닭을 증명과 테스트가 서로 다른 결함을 잡는다는 조사의 사례로 적습니다. `checked`는 진술만 보고 구현은 보지 않습니다. `tested`는 구현을 실행하지만 표본에 든 사례만 봅니다. 그래서 하나가 다른 하나를 대신하지 못합니다.

`proved`는 지금의 검사기에 없습니다. 요구하면 감사가 영원히 미달로 남습니다(부록 라).

## 2. requires

문장이 요구하는 증거는 문장 아래의 `requires` 부속 절에 적습니다. 생애 주기 표는 표 아래 한 줄에 적습니다. 달성한 증거는 진술 파일에 적지 않습니다. 도구가 장부에 기록합니다(설계 문서 7절).

문장의 종류마다 요구할 수 있는 증거가 정해져 있습니다(`goethe-lang/docs/guide-ai.md` 4절). 그 밖의 조합은 감사에서 영원히 미달로 남습니다.

| 문장 | 요구할 수 있는 증거 |
| --- | --- |
| `lifecycle` | `checked`, `tested` |
| `always`의 불변식 | `checked`, `tested` |
| `within`의 기한 | `checked`, `monitored` |
| 고정된 꼴의 가정 | `monitored` |
| `opaque` 가정 | `assumed` |

나눔 창고의 진술에서 표와 불변식 I1부터 I3까지는 구현으로도 시험되기를 요구하고, 기한 L1은 운영 중에도 감시되기를 요구하도록 고칩니다. 먼저 표의 마지막 행 아래 줄입니다.

```
  | 11 | Cancelled | Submit, Cancel, PickupExpired | ignored |
  requires checked, tested
```

검사: 통과합니다(종료 코드 0).

```
within
  L1  within 2 days of PickupNotice(basket): basket.state is one of Collected, Cancelled
      requires checked, monitored
```

검사: 통과합니다(종료 코드 0).

I1부터 I3까지의 `requires`도 `checked, tested`로 바꿉니다. 고친 진술은 `examples/ch12/share_basket.goethe`에 있습니다. `requires`가 없는 문장은 감사에서 미달입니다. 다섯 낱말 밖의 낱말을 적으면 `check`가 `주의`를 냅니다.

```
  I4  for every basket in baskets: (count of PickupNotice(basket)) at most 1
      requires verified
```

검사: 통과합니다(종료 코드 0). `I4: requires 의 'verified' 은(는) 증거의 종류(proved, checked, tested, monitored, assumed)가 아닙니다. 쉼표가 빠졌을 수 있습니다`

## 3. 장부

`check`가 통과하면 마지막 줄에 증거를 장부에 기록했다고 적습니다. 장부는 기능 파일과 같은 폴더의 `.goethe-evidence.json`입니다. 장부는 명령이 쓰고, 사람도 AI도 손으로 고치지 않습니다(`goethe-lang/docs/guide-ai.md` 2절).

증거는 진술의 해시와 구현의 해시에 묶입니다(설계 문서 7절의 "결속"). 진술이나 어휘나 범위가 바뀌면 그 전에 쌓은 증거는 모두 무효이고(부르는 함수와 결정표의 글도 묶이는데, 그 승인 줄은 뺍니다), 구현이 바뀌면 그 구현으로 쌓은 `tested`가 무효입니다. 진술이 바뀌어 증거가 무효가 되는 것은 13장 3절에서 봅니다.

장부는 기능, 함수, 결정표의 이름마다 기록합니다(함수와 결정표는 15장). 같은 폴더에 같은 이름의 기능을 여럿 두고 명령을 돌리면 증거가 섞이므로 그렇게 하지 않습니다.

## 4. test

`test`는 구현을 진술과 견줍니다. 구현은 Python 클래스 `Service` 하나를 가진 파일입니다. 구현이 갖출 접점은 셋입니다(설계 문서 11절). 초기 상태로 시작하기, 사건 하나를 받아 내보낸 사건을 돌려주기, 관찰 가능한 상태를 보여주기입니다. 나눔 창고의 구현은 `examples/ch12/basket_service.py`입니다. 그 머리 부분입니다.

```
class Service:
    def __init__(self, world):
        entities = world["entities"]
        self.shelves = {
            sid: {"on_hand": s["on_hand"], "set_aside": s.get("set_aside", 0), "given": s.get("given", 0)}
            for sid, s in entities.get("Shelf", {}).items()
        }
        self.baskets = {
            bid: {"lines": list(b["lines"]), "state": "Draft",
                  "noticed": False,   # PickupNotice 를 내보냈는가 (A1, T1 의 '그 뒤에만')
                  "collects": 0,      # 받아들인 Collect 의 수 (A1)
                  "expiries": 0}      # 받아들인 PickupExpired 의 수 (T1)
            for bid, b in entities.get("Basket", {}).items()
        }

    def observe(self):
        return {
            "Basket.state": {bid: b["state"] for bid, b in self.baskets.items()},
            "Shelf.set_aside": {sid: s["set_aside"] for sid, s in self.shelves.items()},
            "Shelf.given": {sid: s["given"] for sid, s in self.shelves.items()},
        }

    def handle(self, event, basket_id):
        return getattr(self, "_on_" + event)(basket_id, self.baskets[basket_id])
```

`Service(world)`는 범위 파일의 값을 받아 처음 상태를 만듭니다. `handle(event, basket_id)`는 꾸러미 하나에 사건 하나를 넣고 내보낸 사건의 목록을 돌려줍니다. 줄을 싣는 사건은 `("ItemHeld", "b1", "rice", 2)`처럼 줄의 값을 붙입니다. 대상 말고 다른 엔티티 인자를 싣는 사건은 `("Withdrawn", "t1", "a")`처럼 그 인스턴스의 이름을 선언한 차례대로 붙입니다. 대상은 어휘의 선언에서 몇째 인자이든 이렇게 둘째 자리에 한 번만 둡니다. 행이 다른 꾸러미를 적어 내보낸 사건이면 둘째 자리는 그 꾸러미입니다. `observe()`는 관찰할 수 있는 상태를 `"<엔티티>.<필드>"` 열쇠로 돌려줍니다. 꼭 돌려줘야 하는 것은 기능의 `state` 줄(5장 4절)에 적은 필드입니다. 그 가운데 이 기능이 바꾸지 않는 필드는 범위의 값 그대로 돌려줍니다(목록 필드는 받은 목록 그대로). 어휘의 다른 사건의 효과가 바꾸는 필드도 돌려주면 견줍니다. 돌려주지 않으면 실패가 아니라 견주지 않았다고 출력에 적습니다. `audit`도 그 필드의 이름을 적습니다(6절). 구현은 검사기를 부르지 않는 평범한 코드이고, 위임된 항목에서 무엇을 골랐는지 주석으로 남깁니다. 구현의 계약 전체는 `goethe-lang/docs/guide-ai.md` 7절에 있습니다.

구현은 가정이 깨진 사건도 받아야 합니다. 검사기는 그런 사건도 넣어 봅니다. 위 구현은 알림 없이 온 `Collect`를 `if broken: drop, emit Alarm`대로 버리고 경보를 냅니다. 경보가 값이나 다른 엔티티를 싣는 사건이면 선언한 것을 모두 붙여도, 대상만 돌려주어도 됩니다. 다만 표의 어느 행도 사건의 값을 읽거나 싣지 않는 기능과, 대상이 선언의 첫 엔티티 인자가 아닌 경보에서는 `("Alarm", "b1")`처럼 대상만 돌려주어야 하고 더 붙이면 불일치입니다. 이것은 Python 클래스의 규칙이고, 운영 로그와 어댑터(`goethe-lang/docs/adapter-protocol.md`)는 어느 기능에서나 선언한 것을 모두 싣습니다(대상이 선언의 첫 엔티티 인자가 아닌 사건은 아직 그 둘로 견주지 못합니다. `event Alarm(level: Level, basket)`처럼 값만 앞에 온 것은 견줍니다).

`test`를 돌립니다.

```
$ python3 $GOETHE test share_basket.goethe --impl basket_service.py
구현 basket_service.py 을(를) 기능 ShareBasket 와(과) 대조
  전수 대조  : 도달 가능한 상태 8960개 × 모든 사건 = 107520건
  무작위 실행: 2000회 × 최대 60걸음 = 120000건
결과: 통과. 'tested 227520 cases' 증거를 구현 해시 aa87e48f1681 에 묶어 기록했습니다.
```

`test`는 두 가지를 합니다. 전수 대조는 `check`가 찾은 모든 상태에서 모든 사건을 구현에 넣어, 내보낸 사건과 바뀐 상태가 진술과 같은지 봅니다. 무작위 실행은 사건열을 무작위로 길게 만들어 구현에 넣어 봅니다. `--walks`와 `--length`로 줄여 돌릴 수 있지만, 짧은 실행은 기본 크기가 찾는 잘못에 닿지 않을 수 있어 감사가 그 기록을 `tested`로 치지 않습니다. `test`의 결과 줄이 그렇다고 말합니다. 장부에는 마지막 `test`의 기록만 남으므로, 줄여 돌렸으면 감사 전에 기본 크기로 다시 돌립니다. 한 번의 `handle`이 내보낸 사건들은 차례 없이 견줍니다. 한 행이 내보내는 사건들의 차례에는 뜻이 없기 때문입니다(부록 바의 5). 출력의 "사건의 차례" 줄이 이것을 말합니다. `handled by`로 넘긴 칸에 닿은 걸음처럼 진술이 구현의 동작을 다 정하지 않는 걸음은 견주지 않고, 그런 걸음이 있으면 "견주지 않음" 줄에 수를 적습니다. 다만 넘긴 칸에 닿은 사건이 `drop` 없는 가정을 깨면 `if broken`의 경보만은 견줍니다. 넘긴 칸에서도 경보는 이 진술이 요구하기 때문입니다. 그 경보를 내지 않은 구현은 실패합니다. 다만 사건이 서로 다른 상태의 넘긴 칸에 나눠 닿아 가정을 깨면 `test`는 모르고 `monitor`만 압니다.

`test`는 구현을 돌리기 전에 진술부터 봅니다. 닫힘 검사나 탐색을 통과하지 못하거나 예시가 충돌인 진술이면(11장 4절) 구현을 돌리지 않고 실패하며, 예시 때문이면 그 충돌도 적습니다(결정 487). 사람이 답한 것과 어긋난 진술에 구현을 맞춰 보아도 증거가 되지 않기 때문입니다.

구현이 틀리면 반례를 보여 줍니다. 전수 대조는 탐색이 찾은 상태마다 그 상태에 이르는 가장 짧은 사건열에 사건 하나를 더해 넣어 보므로, 거기서 찾은 반례는 그 가운데 가장 짧은 것이고 "가장 짧은 반례"로 나옵니다(구현이 진술에 없는 것, 예를 들어 버린 사건의 수를 따로 기억하면 다른 길로만 닿는 더 짧은 반례가 있을 수 있습니다). 무작위 실행에서만 찾은 반례는 씨앗(`--seed`)마다 길이가 달라, "무작위 실행에서 찾은 반례"로 나옵니다. 기한이 지난 꾸러미의 물건을 풀지 않는 틀린 구현(`basket_service_buggy.py`)으로 돌려 봅니다.

```
$ python3 $GOETHE test share_basket.goethe --impl basket_service_buggy.py
불일치 발견  (가장 짧은 반례, 사건 2개)
  시나리오          : Submit(b1) → PickupExpired(b1)
  진술이 요구하는 것: b1: Ready → Cancelled, rice.set_aside 2 → 0, beans.set_aside 1 → 0, emits ItemFreed(b1, beans, 1), ItemFreed(b1, rice, 2)  (lifecycle #6)
  구현이 한 것      : b1: Ready → Cancelled, emits nothing
결과: 실패. 증거를 기록하지 않았습니다.
```

구현은 진술과 다른 프로세스에서, 임시 폴더를 작업 폴더로 삼아, 시간 제한 안에서 돕니다. 구현이 이 걸음에서 그대로여야 할 필드를 바꾸었으면, `구현이 한 것`의 줄이 그 필드의 있어야 할 값도 적습니다. 값의 타입이 진술과 다르면 그것이 보이게 적습니다. 수의 자리에 글 `2`를 돌려주었으면 `"2"`, 이름의 자리에 수 7을 돌려주었으면 `수 7`, `True`를 돌려주었으면 `True (수나 글이 아닌 객체)`입니다. 글도 수도 아닌 객체는 찍은 글이 이름과 같아도 그 이름이 아니고, 글의 하위 타입이면 그 글입니다(결정 499). 사건에 싣는 수는 정수만 맞습니다. 값이든 목록의 항목의 필드이든 `2`의 자리에 `2.0`을, `1`의 자리에 `True`를 돌려주면 어긋난 것입니다(결정 498). 받는 사건이 없는 기능에는 보낼 사건이 없으므로, `test`는 시험할 것이 없다고 알리고 증거를 남기지 않습니다(종료 코드 0). 받는 사건이 있어도 걸음이 모두 `handled by`로 넘긴 칸에 닿으면 견준 것이 0건이라 같습니다. 행이 모두 `handled by`인 기능이 그렇습니다. 다만 `drop`이 있는 가정이 버리는 사건은 그 칸에 닿지 않으므로 견줍니다. 0건인 기능의 표에 `tested`를 요구하면 감사에서 미달로 남습니다. 넘긴 칸의 경보만 견준 것도 0건으로 셉니다. 진술과 어긋나면 고칠 것은 구현입니다. 진술이 틀렸다고 생각되면 진술을 고치지 말고 사람에게 묻습니다(`goethe-lang/docs/guide-ai.md` 8절).

## 5. monitor

`monitor`는 운영 중에 남은 사건 기록을 진술과 대조합니다. 기록은 한 줄에 사건 하나인 JSON 파일입니다. 줄마다 기록 형식의 판 `v`(2), 차례 `seq`, 시각 `t`(초), 방향 `dir`(`in`은 받은 사건, `out`은 내보낸 사건), 사건 이름 `event`, 사건의 인자 `args`가 있습니다. `args`에는 생애 주기 대상의 소문자 이름(`basket`)을 열쇠로 한 인스턴스를 적고, 줄을 싣는 사건에는 줄의 필드(`item`, `quantity`)를 `line`의 사전으로 적습니다. 줄의 엔티티가 범위에 이름 있는 인스턴스로도 있으면, 그 인스턴스를 싣는 사건에는 사전이 아니라 이름을 적습니다(표의 대상이면 늘 이름입니다. 다만 이 기능이 견주지 않는 줄에서는 다른 기능이 실은 사전도 읽습니다. 결정 488, 490). 한 줄에 같은 이름을 두 번 적지 않습니다. `args`나 `line` 안에서도 같고, 두 번 적은 로그는 읽지 못합니다(종료 코드 2).

```
{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Submit", "args": {"basket": "b2"}}
{"v": 2, "seq": 1, "t": 0, "dir": "out", "event": "ItemHeld", "args": {"basket": "b2", "line": {"item": "rice", "quantity": 1}}}
{"v": 2, "seq": 2, "t": 0, "dir": "out", "event": "PickupNotice", "args": {"basket": "b2"}}
{"v": 2, "seq": 3, "t": 3600, "dir": "in", "event": "Collect", "args": {"basket": "b2"}}
{"v": 2, "seq": 4, "t": 3600, "dir": "out", "event": "ItemFreed", "args": {"basket": "b2", "line": {"item": "rice", "quantity": 1}}}
{"v": 2, "seq": 5, "t": 3600, "dir": "out", "event": "ItemGiven", "args": {"basket": "b2", "line": {"item": "rice", "quantity": 1}}}
{"v": 2, "seq": 6, "t": 4000, "dir": "in", "event": "Submit", "args": {"basket": "b3"}}
{"v": 2, "seq": 7, "t": 4000, "dir": "out", "event": "ItemHeld", "args": {"basket": "b3", "line": {"item": "beans", "quantity": 1}}}
{"v": 2, "seq": 8, "t": 4000, "dir": "out", "event": "PickupNotice", "args": {"basket": "b3"}}
{"v": 2, "seq": 9, "t": 176800, "dir": "in", "event": "PickupExpired", "args": {"basket": "b3"}}
{"v": 2, "seq": 10, "t": 176800, "dir": "out", "event": "ItemFreed", "args": {"basket": "b3", "line": {"item": "beans", "quantity": 1}}}
```

`b2`는 알림 한 시간 뒤에 받아 갔고, `b3`은 이틀이 다 되었을 때 기한이 지나 취소되었습니다.

```
$ python3 $GOETHE monitor share_basket.goethe log_ok.jsonl
로그 log_ok.jsonl: 수신 사건 4개, 송신 사건 7개를 기능 ShareBasket 와(과) 대조
  위반 없음. 동작이 진술과 일치하고, 이 로그가 시험한 가정과 기한이 지켜졌습니다.
  타이머 T1: 이 로그가 시험했고 지켜졌습니다. 타이머는 증거로 세지 않습니다
결과: 통과. 'monitored' 증거를 장부에 기록했습니다.
```

`monitor`는 표대로 내보냈는지, 가정이 지켜졌는지, 그리고 `check`가 보지 않던 초의 수를 봅니다(8장 5절). "지켜졌습니다"는 이 로그가 시험한 것만 말합니다. `opaque` 가정 A2가 지켜졌는지는 기계가 알 수 없습니다. 알림 뒤 20만 초가 지나서야 받아 간 기록(`log_late.jsonl`)은 L1을 어깁니다.

```
$ python3 $GOETHE monitor share_basket.goethe log_late.jsonl
  발견  기한 L1 위반: b2 의 PickupNotice(t=0s)에서 2일 뒤인 t=172800s, 곧 기한이 끝나는 때에 조건이 성립하지 않습니다 (그때의 상태 Ready)
결과: 위반이 관측되었습니다.
```

기한은 그것이 끝나는 때의 상태로만 판정합니다(8장 4절). `log_ok.jsonl`의 `b3`은 기한이 끝나는 바로 그 시각에 취소되었고, `monitor`는 그 시각의 사건까지 센 뒤에 보므로 지킨 것입니다. 기록이 기한보다 먼저 끝나면 그 기한은 판정하지 않습니다. 꾸러미를 이미 받아 갔어도 같습니다. 그런 기한은 `참고`가 알리고, 판정한 기한이 하나도 없는 문장에는 `monitored` 증거도 남지 않습니다. 타이머가 있는 기능이면 기록이 그 타이머를 시험했는지도 알립니다. 타이머를 지킨 것은 증거로 세지 않습니다.

기록에는 다른 기능의 일도 섞입니다. `monitor`는 이 기능의 `emitted`에 없는 출력을 어디에 나오든 다른 기능의 것으로 봅니다. `handled by`로 넘긴 칸이나 이 기능이 받지 않는 사건(`received`에 없는 사건) 뒤에서는, 다음에 받은 사건 앞까지 `emitted`에 있는 출력도 견주지 않습니다. `opaque` 가정의 `if broken`이 내보내는 사건은 표의 행이나 다른 가정, 타이머가 요구한 만큼만 견주고, 더 나온 것은 어디에 나오든 견주지 않습니다. 그 가정이 깨졌는지를 기계가 알 수 없기 때문입니다(9장 6절). 견주지 않은 출력은 위반으로 세지 않고, 까닭마다 "견주지 않음" 줄에 수를 적습니다. 진술이 요구한 출력이 빠진 것은 어디서든 위반입니다. 넘긴 칸에 닿은 사건이 `drop` 없는 가정을 깨면 `if broken`의 경보도 나와야 합니다. 견주지 않은 출력에 어휘가 적은 효과(`effect:`)가 있으면, 그 출력이 바꾼 재고 같은 수를 반영해 뒤의 사건을 판정합니다. 바뀐 수가 타입의 한계를 벗어나거나 효과를 셈할 수 없으면 그 줄에서 멈춥니다(종료 코드 2). 다른 기능이나 범위의 일일 수 있습니다. 다른 기능이 효과 없이 바꾼 필드는 기록에 없어 반영하지 못합니다.

견주지 않는 줄은 어휘의 선언에 맞는 꼴인지만 봅니다. 이 표의 대상이 아닌 엔티티의 것이어도, 범위에 없는 인스턴스의 것이어도 읽으므로, 여러 기능이 기록 하나를 함께 쓸 수 있습니다. 받지 않는 사건이 왔거나 어휘에도 없는 출력이 나왔으면 `주의`로 알립니다. 다만 두 기능이 같은 사건을 `emitted`에 적으면 서로의 출력이 위반으로 나오므로 기록을 함께 쓰지 못합니다.

대신 구현이 `emitted`에 없는 사건이나 `opaque` 가정의 경보를 잘못 낸 것은 `monitor`가 잡지 못합니다. 견주는 걸음에서 낸 것은 `test`가 잡습니다. 구현이 받지 말아야 할 사건에 반응해 낸 출력은 어느 명령도 잡지 못합니다.

위반이 관측된 기록은 지우거나 고치지 않습니다. 그것도 금지된 수리입니다(`goethe-lang/docs/guide-ai.md` 8절). 기록과 진술과 구현 가운데 무엇이 틀렸는지는 사람이 정합니다.

## 6. audit

`audit`은 문장마다 요구한 증거와 달성한 증거를 견줍니다. `audit`은 장부를 믿지 않습니다. 장부에 적힌 실행으로 `check`, `test`, `monitor`를 다시 돌려, 다시 만들어진 증거만 증거로 칩니다(`goethe-lang/docs/guide-ai.md` 3절).

증거를 쌓는 차례대로 돌려 봅니다.

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE test share_basket.goethe --impl basket_service.py
결과: 통과. 'tested 227520 cases' 증거를 구현 해시 aa87e48f1681 에 묶어 기록했습니다.
$ python3 $GOETHE monitor share_basket.goethe log_ok.jsonl
결과: 통과. 'monitored' 증거를 장부에 기록했습니다.
$ python3 $GOETHE audit share_basket.goethe
감사 보고: ShareBasket   진술 해시 8fb90cc072d8   unapproved
  문장      요구                상태  달성한 증거
  lifecycle checked, tested     충족  [checked up to pantry_small; tested 227520 cases, basket_service.py@aa87e48f1681]
  A1        monitored           충족  [monitored, log_ok.jsonl]
  A2        assumed             신뢰  [증거 없음]
  L1        checked, monitored  충족  [checked up to pantry_small; monitored, log_ok.jsonl]
이 단위가 기대는 것
  가정      A1, A2, 타이머 T1   (그중 기계가 확인할 수 없는 것: A2)
  위임      D2
  관할 밖   O1, O2
  넘긴 칸   없음
  밖의 문장  I1 given Restock.I1 (확인하지 않음)
  적지 않음 행의 does 에도 내보낸 사건의 효과에도 적지 않은 (changes) 필드는 그대로입니다
            범위에 적지 않아 0 에서 시작하는 필드: Shelf.set_aside, Shelf.given
  주의  승인되지 않은 진술입니다.
결과: 실패. 승인되지 않은 진술입니다.
```

요구한 증거는 모두 충족되었습니다. A2는 `assumed`라서 충족이 아니라 신뢰로 나옵니다. 아래의 "이 단위가 기대는 것"은 검사가 닿지 않는 곳입니다. 가정과 타이머, 위임, 관할 밖, 다른 기능에 넘긴 칸, 다른 기능의 문장에 기댄 것을 모아 둡니다. 타이머는 `가정` 줄에 `타이머 T1`처럼 적습니다. AI가 보고할 때 적는 "검사가 닿지 않는 곳"과 같은 것들입니다(`goethe-lang/docs/guide-ai.md` 9절). 진술을 승인하는 사람은 이 목록을 따로 읽습니다.

`test`가 견주지 않은 필드(4절)가 있으면 문장의 표 바로 아래에 `견주지 않음: Shelf.given …`처럼 그 이름이 한 줄로 나옵니다. `tested` 증거가 그 필드에 대해서는 말하지 않는다는 뜻이고, 감사의 결과는 바꾸지 않습니다. 지킬 필드이면 `state` 줄에 더 적습니다.

"적지 않음" 두 줄은 진술과 범위에 적지 않았지만 정해져 있는 것입니다. 행의 `does`에도 내보낸 사건의 효과에도 적지 않은 `(changes)` 필드는 그대로입니다. 이 기능의 행이나 사건의 효과가 바꾸는 수 필드는 범위 파일에 적지 않으면 0에서 시작합니다(그 밖의 수 필드를 빼면 읽지 못합니다). 앞의 것은 `(changes)` 필드가 있는 기능마다 같고(없으면 두 줄 모두 적지 않습니다), 뒤의 것은 이 범위에서 그런 필드의 이름을 댑니다. 어떤 필드의 첫 값을 깜빡 잊고 적지 않았으면 여기서 보입니다. `expand`도 맨 앞에 같은 두 줄을 적습니다.

`check`가 한 번도 견주지 않은 불변식(7장 2절)과 기한(8장 5절)에는 `checked`가 남지 않으므로, `requires checked`이면 미달입니다. 문장의 표 아래에 `check 가 이 문장을 한 번도 견주지 않습니다`와 그 까닭이 나옵니다. 이런 미달은 `check`를 다시 돌려도 채워지지 않습니다. 함수와 결정표(15장)의 명제도 같습니다.

다른 두 증거도 같습니다. `test`는 탐색과 무작위 실행 어디에서도 견주지 않은 불변식에 `tested`를 남기지 않고, `monitor`는 기한이 되었어도 조건을 견주지 않은 기한에 `monitored`를 남기지 않습니다. 세 명령 모두 통과하고 종료 코드는 0이며, 빠진 문장과 까닭을 알립니다. 증거는 하나라도 견준 문장에만 남깁니다.

`test`는 성립하지 않는 것을 본 문장에도 `tested`를 남기지 않습니다. 탐색은 사건의 횟수를 3까지만 세고 무작위 실행은 끝까지 세므로(6장 10절), `(count of Fill(b1)) at most 3` 같은 불변식은 `check`를 통과하고도 무작위 실행에서 깨질 수 있습니다. 이때 `test`는 `무작위 실행이 성립하지 않는 상태에 닿아 tested 증거를 기록하지 않습니다`라고 그 상태에 이른 시나리오와 함께 알립니다. 구현은 진술과 맞으므로 `test`는 통과하고, `requires tested`인 그 문장은 감사에서 미달입니다. 문장과 표 가운데 틀린 쪽을 고칩니다. 불변식은 가정 아래의 주장이므로, 탐색에서 성립했고 가정이나 타이머를 깬 사건이 있어야만 깨지는 것은 세지 않습니다.

감사는 아직 실패입니다. 진술이 승인되지 않았기 때문입니다. 승인은 13장에서 봅니다.

위반이 관측된 기록이 장부에 있으면, 감사는 그 기록을 다시 대조해 위반을 찾고 실패합니다. 위반이 관측된 문장의 `monitored`는 다른 기록이 있어도 무효입니다. 가장 나쁜 결과가 이깁니다. 읽지 못하는 줄이나 한계를 벗어난 수에서 멈춰 끝까지 다시 대조하지 못한 기록이 있어도 실패합니다. 남은 줄에 위반이 있는지 모르기 때문입니다. 멈추기 전까지 본 위반은 `monitor`도 감사도 멈춘 까닭과 함께 알립니다. 위반을 보고 멈춘 기록도 장부에 남습니다. 파일이 없어졌거나, 그 자리에 파일이 아닌 것(폴더, 파이프)이 있거나, `/dev/stdin < 파일`로 돌려 넣어 다시 읽을 수 없는 기록은 대조하지 못하고, 그 기록이 준 증거만 무효가 됩니다. 파이프로 준 기록은 `monitor`가 처음부터 받지 않습니다(종료 코드 2). 파일로 저장해 줍니다.

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE monitor share_basket.goethe log_ok.jsonl
결과: 통과. 'monitored' 증거를 장부에 기록했습니다.
$ python3 $GOETHE monitor share_basket.goethe log_late.jsonl
결과: 위반이 관측되었습니다.
$ python3 $GOETHE audit share_basket.goethe
  위반  로그 log_late.jsonl 을(를) 다시 대조했더니 위반 1건이 관측됩니다(L1). 위반이 관측된 문장의 monitored 증거는 다른 로그가 있어도 무효입니다
  L1        checked, monitored  미달  [checked up to pantry_small]
```

## 7. 요구할 수 없는 증거

`proved`는 검사기에 없으므로 요구하면 미달로 남고, `assumed`는 `opaque` 가정 말고는 요구할 수 없습니다. I4와 I5에 그렇게 적어 봅니다.

```
  I4  for every basket in baskets: (count of PickupNotice(basket)) at most 1
      requires proved
  I5  for every basket in baskets in Draft: (count of PickupNotice(basket)) equals 0
      requires assumed
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE check share_basket.goethe
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
$ python3 $GOETHE audit share_basket.goethe
  I4        proved              미달  [checked up to pantry_small]
  I5        assumed             미달  [checked up to pantry_small]
  미달  I5: assumed 는 opaque 가정에만 요구할 수 있습니다. 이 문장은 증거 없이 믿고 넘기지 않습니다
```

`check`는 통과하지만 감사는 미달입니다. `requires`를 낮춰 감사를 통과시키는 것은 금지된 수리입니다(`goethe-lang/docs/guide-ai.md` 8절). 13장의 `diff`는 그런 변경을 "약화"로 따로 보여 줍니다.

## 8. 정확한 규칙

| 명령 | 꼴 | 쌓는 증거 |
| --- | --- | --- |
| `check` | `check <기능>` | `checked up to <범위>`. 한 번도 견주지 않은 불변식과 기한에는 남기지 않고 알립니다(7장 2절) |
| `test` | `test <기능> --impl <구현.py>` | `tested <n> cases`. 구현의 해시에 묶입니다. 한 번도 견주지 않았거나 무작위 실행에서 성립하지 않은 불변식에는 남기지 않고 알립니다. 기능의 무작위 실행을 기본 크기(`--walks 2000 --length 60`)보다 줄인 실행은 감사가 치지 않습니다 |
| `monitor` | `monitor <기능> <로그.jsonl>` | 위반이 없으면 로그가 시험한 문장에 `monitored`. 조건을 견주지 않은 기한에는 남기지 않고 알립니다 |
| `audit` | `audit <기능>` | 쌓지 않습니다. 장부의 실행을 다시 돌려 요구와 견주고, 승인을 봅니다 |

| 로그의 열쇠 | 뜻 |
| --- | --- |
| `v`, `seq` | 기록 형식의 판(늘 `2`)과 줄마다 하나씩 느는 번호. `v`가 없는 옛 꼴의 줄은 읽지 못합니다 |
| `t` | 시각(초) |
| `dir` | `in`(받은 사건) 또는 `out`(내보낸 사건) |
| `event` | 사건 이름 |
| `args` | 사건의 인자를 이름마다. 대상(`basket`)은 인스턴스의 이름, 줄(`line`)은 그 필드(`item`, `quantity`)의 사전입니다 |

## 9. 이 장의 요약

- 증거는 `proved`, `checked`, `tested`, `monitored`, `assumed`의 다섯이고, 순서가 아니라 집합입니다. `proved`는 지금 없습니다.
- 문장마다 요구하는 증거를 `requires`로 적고, 문장의 종류마다 요구할 수 있는 증거가 정해져 있습니다.
- 달성한 증거는 명령이 장부에 기록하고, 한 번도 견주지 않은 문장과 `test`가 성립하지 않는 것을 본 문장에는 남기지 않습니다. 장부는 진술과 구현의 해시에 묶입니다.
- `test`는 구현을, `monitor`는 운영 기록을 진술과 견주고, `audit`은 장부를 다시 돌려 요구와 견줍니다.
- 이 장의 파일은 `examples/ch12/`에 있습니다.

## 10. 해 볼 것

- 해 볼 것 12-1. 기록 `log_ok.jsonl`에서 `b2`의 `ItemGiven` 줄을 지우고 `monitor`를 돌리면 무엇이라고 할까요? 답은 부록 마에 있습니다.
