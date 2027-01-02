# Goethe

사람이 읽고 AI가 쓰는 명세 언어입니다. 엔티티의 생애 주기, 불변식, 정책 규칙을 표와 번호 붙은 문장으로 적고, AI가 만든 구현을 그 문장에 대조해 검사합니다.

> **상태**: 설계 초안과 프로토타입 단계입니다. 문법은 바뀔 수 있습니다. 프로토타입은 주문 접수 예시 하나를 끝까지 돌리는 데 필요한 만큼에서 출발했고, 지금은 엔티티와 필드를 어휘에서 읽습니다. 되지 않는 것은 아래 "지금 되지 않는 것"에 있습니다.

## 왜 만드나요

AI가 코드를 쓰게 되면서 쓰는 비용은 0에 가까워졌지만, 사람이 읽는 속도는 그대로입니다. 직접 짜지 않은 코드를 다시 이해하는 비용이 병목이 되었습니다.

자연어 명세는 이 문제를 풀지 못합니다. 모호하고, 코드와 기계적으로 묶이지 않으며, 길어지면 코드보다 검토하기 어렵습니다. 기존의 형식 명세 언어는 정밀하지만 사람이 쓰기 어려워서 퍼지지 못했습니다.

Goethe는 그 사이를 노립니다. 쓰는 일은 AI에게 맡기고, 언어는 사람이 읽고 판정하기 쉽게만 설계합니다. 사람은 코드 대신 진술을 읽고, 진술과 코드가 맞는지는 기계가 검사합니다.

## 핵심 생각

- **진술이 원본입니다.** 코드는 파생물입니다. 둘이 어긋나면 검사가 실패합니다.
- **닫힘을 강제합니다.** 상태와 사건의 모든 조합에 결과를 적어야 합니다. 말없이 빠진 칸은 오류입니다.
- **문장마다 증거를 요구합니다.** 유한 범위 검사, 테스트, 운영 감시, 가정 중 무엇이 그 문장을 뒷받침하는지 항상 보입니다.
- **승인은 질문에 답하는 일입니다.** 도구가 진술을 한 군데씩 바꿔 보고, 결과가 갈리는 시나리오를 내밀어 어느 쪽이 의도인지 묻습니다.
- **판정할 수 있는 것만 진술합니다.** 사건 로그에서 참과 거짓이 갈리는 요구만 적습니다. 구현이 정해도 되는 것은 `delegated`에, 지연 시간이나 비용처럼 측정으로 관리할 것은 `outside`에 적습니다.
- **구현 언어를 가리지 않습니다.** 검사는 사건과 관찰 가능한 상태라는 경계에서 이루어집니다.

## 어떻게 생겼나요

주문 접수 기능의 일부입니다. 전체는 [`prototype/place_order.goethe`](prototype/place_order.goethe)에 있습니다.

```
lifecycle Order.state                     resting: Draft, Paid, Cancelled
  | #  | in              | on                                      | when                                        | next            | does    | emits                                                                        |
  | 1  | Draft           | Submit                                  | all_lines_fit(order: order) equals yes      | AwaitingPayment | nothing | for every line in order.lines: StockReserved(line: line), PaymentRequested() |
  | 2  | Draft           | Submit                                  | all_lines_fit(order: order) equals no       | Draft           | nothing | OrderRejected()                                                              |
  | 6  | AwaitingPayment | PaymentDeclined, PaymentTimeout, Cancel | all_lines_reserved(order: order) equals yes | Cancelled       | nothing | for every line in order.lines: StockReleased(line: line)                     |
  | 8  | Paid            | Cancel                                  | handled by RefundOrder |
  | 10 | Paid            | PaymentApproved, PaymentDeclined        | impossible since A1 |
  | 11 | Cancelled       | PaymentApproved                         | any                                         | Cancelled       | nothing | RefundRequested()                                                            |

always
  I1  for every stock in stocks: stock.reserved at most stock.on_hand
      requires checked
  I5  for every order in orders in Cancelled:
      (count of RefundRequested(order)) equals (count of PaymentApproved(order))
      requires checked, tested

delegated
  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order

outside
  O1  latency, throughput, cost, availability: SLO catalog and load tests
```

11행은 표를 채우다 보면 피할 수 없이 만나는 칸입니다. 시간 초과로 취소된 주문에 승인이 늦게 도착하면 환불을 요청합니다. 자연어 요구에는 흔히 빠지는 경우입니다.

## 빠른 시작

Python 표준 라이브러리만 씁니다. 확인하는 판은 Python 3.14 하나이고, 다른 판에서 도는지는 확인하지 않습니다.

```
cd prototype
sh run_demo.sh
```

아홉 가지 실행이 약 10초에 끝납니다. 전체 출력은 [`prototype/demo_output.txt`](prototype/demo_output.txt)에 있습니다. 아래 명령은 모두 `prototype/` 안에서 실행합니다.

### 빈칸을 찾습니다

11행을 지운 진술을 검사하면 빈칸과 거기에 이르는 가장 짧은 시나리오를 보고합니다.

<!-- goethe-output -->
```
$ python3 goethe.py check place_order_missing_row.goethe
  오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다
  오류  [lifecycle] 빈칸에 도달: 상태 Cancelled 에서 사건 PaymentApproved
        시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)
```

### 구현의 버그를 반례로 보여줍니다

늦게 도착한 승인을 무시하는 구현은 코드를 읽지 않아도 잡힙니다.

<!-- goethe-output -->
```
$ python3 goethe.py test place_order.goethe --impl order_service_buggy.py
불일치 발견  (가장 짧은 반례, 사건 3개)
  시나리오          : Submit(o1) → Cancel(o1) → PaymentApproved(o1)
  진술이 요구하는 것: o1: Cancelled → Cancelled, emits RefundRequested(o1)  (lifecycle #11)
  구현이 한 것      : o1: Cancelled → Cancelled, emits nothing
```

올바른 구현은 도달 가능한 상태 1,232개에서 모든 사건을 넣어 본 것을 포함해 135,835건을 통과합니다. 구현은 별도 프로세스에서 돌고, 검사기는 그 출력만 진술과 견줍니다.

### 사람에게 물을 것만 남깁니다

진술의 변이 41개 중 31개는 사람이 검토하지 않은 문장(불변식, 기한, 표 자체)이 기각하고, 1개는 이전에 답한 예시가 기각하고, 1개는 이 범위에서 원본과 구별되지 않습니다. 사람에게는 8개를 묻습니다. 기각한 변이는 기각한 문장과 함께 보이고, 변이를 하나도 기각하지 못한 불변식(이 예시에서는 I6~I10)은 "이 범위에서 비활성"으로 보고합니다.

<!-- goethe-output -->
```
$ python3 goethe.py questions place_order.goethe
  질문 1 / 8     대상: lifecycle #2 의 emits OrderRejected
    시나리오 : Submit(o1) → Submit(o3)      [o3 의 주문 내용: A x 2]
    현재 진술: o3: Draft → Draft, emits OrderRejected(o3)  (lifecycle #2)
    변이     : o3: Draft → Draft, emits nothing  (lifecycle #2)      (OrderRejected 을(를) 내보내지 않음)
    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]
```

### 변경을 동작의 차이로 보여줍니다

늦은 승인을 무시하도록 "단순화"하고 요구 증거를 낮춘 변경본을 비교한 결과입니다. 새 진술이 스스로 `check`를 통과하지 못한다는 것과 판정도 함께 나옵니다.

<!-- goethe-output -->
```
$ python3 goethe.py diff place_order.goethe place_order_v2.goethe
동작의 차이
  시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)
    이전: o1: Cancelled → Cancelled, emits RefundRequested(o1)  (lifecycle #11)
    이후: 무시  (lifecycle #12)
보증의 변화
  약화  I5: 요구 증거에서 checked 이(가) 빠졌습니다
두 진술의 자체 검사 (각자의 어휘와 범위로)
  오류  place_order_v2.goethe:12: observes 의 송신 사건 RefundRequested 을(를) 내보내는 행이 없습니다
  오류  place_order_v2.goethe:45: [I5] 불변식이 깨집니다   시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)
사람이 이전에 답한 예시와의 충돌
  충돌  E2  Submit(o1) → PaymentTimeout(o1) → PaymentApproved(o1)  ⇒  (count of RefundRequested(o1)) equals 1
판정: 보증이 약해졌습니다 (I5) (사람의 재승인이 필요합니다)
```

## 명령

| 명령 | 하는 일 |
| --- | --- |
| `check <기능>` | 닫힘 검사, 유한 범위의 전수 탐색, 불변식, 행별 시나리오, 예시를 검사합니다. 함수 파일과 결정표 파일(`check <함수>`, `check <결정표>`)에는 갈래와 행이 범위의 모든 입력을 정확히 한 번 덮는지, 값이 결과 타입에 담기는지, 부름의 근거, `always`의 명제를 검사합니다 |
| `test <기능> --impl <구현>` | 도달 가능한 모든 상태에서 모든 사건을 구현에 넣어 대조하고, 무작위 실행을 더합니다. 구현은 별도 프로세스와 임시 폴더에서 시간 제한을 두고 돌립니다. 함수 파일과 결정표 파일에는 범위가 연 입력과 예시의 입력을 모두 넣어 진술과 같은 이름의 함수가 돌려준 값과 거절(사유와 같은 이름의 예외)을 견줍니다 |
| `questions <기능>` | 진술의 변이(부등호, 내보내는 사건, 다음 상태, 조건, 칸 종류, 그리고 불변식·기한·예시에 쓴 `whenever`·`exactly when`·`between`의 함의 방향, 양방향과 한 방향, 구간 끝)를 만들고, 사람이 답해야 하는 판별 질문만 남깁니다. 기각한 변이와 비활성 문장도 보입니다. 함수의 갈래, 결정표의 칸, 기능의 표의 조건 행이 둘 이상인 칸에서는 경계를 이웃한 갈래와 함께 옮긴 변이를 만들고, 함수와 결정표에서는 양쪽 값이 범위에 다 있지는 않은 경계를 따로 적습니다 |
| `diff <이전> <이후>` | 동작의 차이, 보증의 변화(동작을 바꾸지 않는 글의 변경도), 두 진술의 자체 검사, 이전 예시와의 충돌을 보여주고 판정을 찍습니다. 보증이 약해졌거나, 두 진술의 자체 검사가 실패하거나(범위를 바꾼 새 진술은 이전 범위에서도 탐색하고, 어휘와 범위를 함께 바꿔 그러지 못하면 실패), 예시와 충돌하면 종료 코드 1입니다. 판정 "동치"는 종료 코드 0일 때뿐입니다. 함수와 결정표는 이전 범위가 연 입력마다 결과를 견줍니다. 부르는 함수나 결정표의 파일이 바뀐 것은 동작이 같아도 적습니다 |
| `monitor <기능> <로그>` | 운영 사건 로그를 진술과 대조하고 가정과 기한을 감시합니다 |
| `audit <기능>` | 문장별 요구 증거와 달성 증거, 이 단위가 기대는 것(가정, 위임, 축소, 범위의 끝, `impossible` 행이 근거로 든 문장, 표의 조건에 적은 경계의 양쪽 값에 닿았는지, 선언된 전체에서 본 겹침과 빈틈 따위)을 보여줍니다. 함수와 결정표에서는 거절 갈래로 가는 입력의 수, 다른 단위의 명제를 인용한 `since`와 그 명제가 확인된 입력, 경계의 양쪽 값, 부른 단위를 적습니다. 기능에서는 부른 단위마다 승인 줄과, 그 단위의 열거가 닿지 않은 경계도 적습니다 |
| `expand <파일>` | 검사기가 판정하는 펼친 꼴(조건, 갱신 묶음, 행에 적은 차례의 내보냄 목록, 다음 상태. 함수와 결정표는 조건과 결과의 쌍)을 보여줍니다. `(changes)` 필드가 있는 기능은 맨 앞에 적지 않아도 정해지는 것 둘을 한 번 적습니다. 판정하지 않습니다 |
| `fmt <파일>` | 식을 표준형으로 바꿔 쓴 글을 표준 출력에 찍습니다(`not (not (A))`는 `A`, `not (not (A) and not (B))`는 `either (A) or (B)` 따위). 파일은 고치지 않습니다 |

모든 명령에 `--json`을 붙이면 같은 결과를 사람이 읽는 글 대신 JSON으로 찍습니다. 종료 코드는 같습니다. 결과에는 진단 목록, 요약, 종료 코드가 들어가고, 진단마다 안정된 코드, 자리(파일, 줄, 절, 행, 문장), 시나리오, 허용되는 수리와 금지되는 수리, 사람에게 물어야 하는지가 붙습니다. 결과의 `format`은 결과 꼴의 판이며, 꼴이 바뀌면 오릅니다(지금 4. 내력은 `prototype/goethe_lang/result.py`의 첫머리에 있습니다). 진단의 코드와 문안은 `prototype/goethe_lang/registry.py` 한곳에 있고, `docs/guide-ai.md` §8의 표는 거기서 생성합니다.

`--json`의 종료 코드 3은 검사기가 아직 메시지를 달지 못한 예외(`internal-error`)입니다. 사람용 출력에서는 그 입력이 전처럼 Traceback으로 끝납니다. 인자가 맞지 않으면 usage는 전처럼 표준 오류로 가고, `--json`을 주었으면 표준 출력에 `bad-arguments`의 결과가 찍힙니다.

같은 인터프리터에서 검사기를 부를 때(goethe-playground가 브라우저의 Pyodide에서 그렇게 합니다)는 `prototype/`를 `sys.path`에 넣고 `import goethe`를 합니다. `goethe.run(argv, progress=None)`은 명령 하나를 돌려 결과(`--json`이 찍는 것과 같은 사전)를 돌려주고, 아무것도 찍지 않으며, `KeyboardInterrupt` 말고는 어떤 예외도 밖으로 내지 않습니다. `goethe.render(결과)`는 CLI가 표준 출력에 찍는 것과 같은 글이고, `goethe.main(argv=None)`은 명령줄입니다. `questions`에 `progress`를 주면 변이 하나를 끝낼 때마다 `{"command", "done", "total", "target", "change"}`로 부릅니다.

해석 오류는 첫 하나에서 멈추지 않고 모두 `오류:` 줄로 보고합니다. 읽기는 했지만 쓴 사람의 뜻과 다르게 읽혔을 수 있는 입력(쉼표가 빠진 `requires`, 낱말에 붙은 `--` 따위)에는 출력 맨 앞에 `주의:` 줄이 붙습니다. 종료 코드는 바꾸지 않습니다.

탐색은 상태 20만 개를 상한으로 하고 `--max-states`로 바꿀 수 있습니다. 상한에 걸리면 통과가 아니라 실패로 처리하고 증거를 기록하지 않습니다. `questions`의 변이가 걸리면 그 변이만 따로 알립니다.

증거는 `.goethe-evidence.json`에 진술의 해시와 함께 기록됩니다. 진술, 어휘, 범위 중 하나라도 바뀌면 이전 증거는 모두 무효가 됩니다. 부르는 함수와 결정표의 글도 승인 줄만 빼고 묶입니다. `tested` 증거는 테스트한 구현 파일의 해시에도 묶여 있어서, 구현이 바뀌면 `audit`가 그 증거를 무효로 처리합니다. `monitored` 증거는 로그가 실제로 시험한 문장에만 기록됩니다. 위반을 본 `monitor`는 증거를 기록하지 않지만, 그 로그를 읽었다는 실행의 기록은 남깁니다. `audit`는 장부를 믿지 않습니다. 장부에 적힌 실행(탐색의 상태 상한, 구현과 실행 인자, 로그)으로 `check`, `test`, `monitor`를 장부에 쓰지 않은 채 다시 돌려, 다시 만들어진 증거만 증거로 칩니다. 기록된 로그는 모두 다시 대조하고, 그 가운데 하나에서라도 위반이 나오면 위반이 관측된 문장의 `monitored`는 다른 로그가 있어도 무효이고 감사는 실패합니다(가장 나쁜 결과가 이깁니다). 끝까지 다시 대조하지 못하고 멈춘 로그가 있어도 실패합니다. 기능의 무작위 실행을 기본 크기(`--walks 2000 --length 60`)보다 줄인 `test`의 기록은 `tested`로 치지 않습니다. 구현을 실행하는 `test`는 별도 프로세스와 임시 폴더에서 시간 제한을 두고 돌립니다. 손으로 쓴 장부의 증거는 무효가 됩니다. `requires`가 없는 문장은 감사에서 미달입니다. `assumed`는 증거가 없다는 뜻이어서 `opaque` 가정에만 요구할 수 있고(다른 문장에서는 미달), 감사 표에 "충족"이 아니라 "신뢰"로 나옵니다. 감사가 통과하면 결과 줄이 신뢰한 문장의 개수를 따로 적습니다.

## 언어 개요

파일은 다섯 종류입니다.

| 파일 | 담는 것 | 누가 쓰나요 |
| --- | --- | --- |
| 어휘 | 타입, 엔티티, 이름 붙은 정의, 사건의 효과 | AI가 초안을 내고 사람이 문장마다 확정 |
| 범위 | 검사가 전수 탐색하는 유한한 세계 | AI가 초안을 내고 사람이 문장마다 확정 |
| 기능 | 아래 일곱 개의 절과 예시 | AI가 쓰고 사람이 승인 |
| 함수 | 입력에서 값 하나를 정하는 규칙(살펴볼 식이 하나이고 갈래가 다섯까지) | AI가 쓰고 사람이 승인 |
| 결정표 | 같은 일을 하는 표(살펴볼 식이 둘 이상이거나 갈래가 다섯을 넘음) | AI가 쓰고 사람이 승인 |

기능 파일의 절은 아래 순서로 쓰고(검사기는 `examples`를 뺀 일곱 절이 있는지는 보지만 순서는 강제하지 않습니다), 내용이 없으면 `none`이라고 적습니다(`observes`는 `state : none`). 표만은 비울 수 없어, 상태를 다루면 `lifecycle <엔티티>.<필드>`를, 이름 붙은 상태가 없으면 `reactions <엔티티>`를 적습니다.

| 절 | 담는 것 |
| --- | --- |
| `assumes` | 환경에 대한 가정과 그것이 깨졌을 때의 동작 |
| `observes` | 받는 사건과 내보내는 사건, 이 기능이 바꾸는 필드, 타이머 |
| `lifecycle` | 상태와 사건의 모든 조합에 대한 결과 |
| `always` | 어느 시점에도 성립하는 불변식 |
| `within` | 기한이 있는 진행 조건 |
| `delegated` | 구현에 맡기는 자유와 그 한계 |
| `outside` | 이 언어가 진술하지 않는 요구와 그것을 다루는 곳 |
| `examples` | 사람이 판별 질문에 답한 기록. 회귀 검사가 됩니다 |

문장이 요구할 수 있는 증거는 다섯 가지입니다.

| 증거 | 뜻 | 프로토타입 |
| --- | --- | --- |
| `proved` | 모든 입력과 모든 사건열에 대해 증명 | 없음 |
| `checked` | 정한 범위 안의 모든 사건열을 탐색 | `check` |
| `tested` | 진술에서 만든 사례로 구현을 실행 | `test` |
| `monitored` | 운영 중 사건 로그를 진술과 대조 | `monitor` |
| `assumed` | 증거 없이 사람이 책임 | `audit`에 표시 |

읽는 사람을 위한 규칙도 언어의 일부입니다. 기본값과 축약이 없고, 한 방향 함의와 양방향 함의를 다른 단어로 쓰며, 부등호 대신 `at least`와 `at most`를 쓰고, 담는 값이 타입의 한계를 넘을 수 있으면 `since`로 근거를 붙입니다.

## 구현 언어

구현은 어떤 언어로 써도 됩니다. `checked`는 진술만 보고, `tested`와 `monitored`는 사건과 관찰 가능한 상태만 보기 때문입니다. 구현이 갖춰야 할 접점은 세 가지입니다.

1. 초기 상태로 시작하기
2. 사건 하나를 받아 내보낸 사건을 돌려주기
3. 관찰 가능한 상태를 보여주기

조건이 두 가지 붙습니다. 타이머는 실제 시계가 아니라 밖에서 넣어 줄 수 있는 사건이어야 하고, `proved`를 요구하려면 그 언어를 다루는 검증기가 있어야 합니다.

프로토타입은 구현을 별도 프로세스에서 돌려 그 출력만 받습니다. Python 클래스는 `prototype/goethe_lang/implhost.py`가 불러오고, [`prototype/order_service.py`](prototype/order_service.py)가 그 접점의 예입니다. 다른 언어의 구현은 같은 세 접점을 표준 입출력의 JSON 줄로 주고받는 어댑터 프로그램으로 붙입니다(어댑터 프로토콜 jsonl 2, [`docs/adapter-protocol.md`](docs/adapter-protocol.md)). `test --impl`에 Python이 불러올 확장자(`.py`, `.pyc` 따위)가 아닌 파일을 주면 검사기가 그 프로그램을 띄워 기록 형식 2판의 줄을 주고받습니다. 예시는 Node.js로 쓴 [`adapters/cart_quantity.js`](adapters/cart_quantity.js)이고, 어댑터가 프로토콜을 지키는지는 `tools/adapter_kit.py`가 봅니다.

표가 사건의 값을 읽거나 내보내는 사건에 값을 실으면(새 꼴의 `event Insert(machine, coin: Coin)`) 구현 대조는 받는 사건의 값을 이름 붙은 인자로 넣고(`handle("Insert", "m1", coin=500)`, 결정 195), 구현은 값을 싣는 사건을 끝에 `{이름: 값}`을 붙여 돌려줍니다(`("ChangeGiven", "m1", {"amount": 0})`, 결정 194). 그렇지 않은 기능은 예전처럼 `handle(사건, 인스턴스)`로 부릅니다. 수는 그 타입의 가장 작은 단위로 센 정수이고, 열거 값과 예·아니오 값은 이름입니다(결정 193). 운영 로그는 줄마다 JSON 하나이고, 새 꼴의 기능은 기록 형식 2판 `{"v": 2, "seq": 7, "t": 30, "dir": "in", "event": "Insert", "args": {"machine": "m1", "coin": 500}}`으로 씁니다. 첫 `seq`는 0 이상의 아무 수이고 그 뒤는 줄마다 꼭 1씩 늘며, `t`는 초를 센 정수이며 줄지 않고(결정 191), `args`에는 사건의 엔티티 인자(인스턴스의 이름)와 값을 이름으로 모두 싣습니다. 1단계의 사(C-37 사)부터 `monitor`는 2판의 로그만 읽고, 옛 꼴의 줄(`v` 키가 없는 줄)은 오류입니다(`log-syntax`의 `old`. 결정 140). 목록의 항목을 인자로 싣는 사건(`Reserved(order, line)`)은 `args`에 항목의 필드를 이름으로 가진 사전으로 싣습니다(`"line": {"sku": "A", "quantity": 2}`, 결정 208). 받는 사건은 모두 어휘에 선언하고, 선언하지 않은 받는 사건은 `check`도 읽을 때 오류로 봅니다(`received-undeclared`, 결정 190). 범위의 `bound`를 넘은 로그도 끊지 않고 끝까지 대조하고, "bound 를 넘은 걸음 n개를 진술과 대조함"을 `monitor`의 출력과 `audit`에 적습니다(결정 188, 189). 자세한 것은 `tests/README.md`의 "기록 형식 2판과 구현 접점"에 있습니다.

## 모듈 구성

| 경로 | 역할 |
| --- | --- |
| `docs/principles.md` | 언어의 원칙: 대원칙, 원칙 열, 부딪칠 때의 차례, 작업에 대는 법 |
| `docs/design.md` | 설계 명세 요약 |
| `docs/decisions.md` | 문서 지도와 결정 기록 |
| `docs/research.md` | 선행 연구 조사 보고서 |
| `docs/research-strategy.md` | 진행 계획의 근거가 된 외부 사례 조사 보고서 |
| `docs/guide-human.md` | 사람을 위한 안내서: 읽고, 승인하고, 변경을 검토하는 법 |
| `docs/guide-ai.md` | AI를 위한 작성 지침 |
| `docs/language/` | 언어 안내서: 처음 보는 사람이 첫 장부터 읽어 Goethe 코어를 배우는 원고. 장마다 파일 하나이고, 예시 파일은 `docs/language/examples/`에 있습니다 |
| `docs/work/project-session.md` | 진행 계획과 프로젝트 세션의 작업 |
| `docs/work/claude-code.md` | Claude Code 세션의 작업 |
| `docs/work/claude-code-done.md` | 끝난 작업의 기록. 필요할 때만 읽습니다 |
| `tests/` | 적합성 묶음, 문서 출력 검사, 언어 안내서의 예 검사, 진단 레지스트리의 테스트, 같은 인터프리터 입구의 테스트. 쓰는 법은 `tests/README.md`에 있습니다 |
| `tools/diagnostics_table.py` | `docs/guide-ai.md` §8의 표와 금지 목록을 진단 레지스트리에서 생성합니다. `--check`는 저장소 최상위의 로컬 검사 `scripts/check.sh`가 씁니다 |
| `tools/migrate_stage1.py` | goethe 2 1단계의 이전 도구(C-37 바). 옛 꼴의 어휘, 기능, 범위, 로그를 `grammar: 2`의 꼴로 옮겨 봅니다. 원본은 고치지 않고 미리 보기로 보고하거나 `--out`의 다른 폴더에 씁니다. 1단계의 사부터 검사기는 옛 꼴을 오류로 보고, 옛 꼴을 읽는 것은 이 도구뿐입니다. 사람이 정할 새 값(수 타입의 위 한계, `bound` 줄, 처음 값)은 파일에 넣지 않고 초안과 함께 보고하고(결정 128), 옮겼지만 판정이 바뀔 수 있는 곳(뺄셈 따위)도 따로 적습니다 |
| `tools/write_approval.py` | 승인 기록 명령(결정 141). 소유자가 기능이나 함수, 결정표의 파일 옆에 승인 기록 `<이름>.approval`을 지금 해시로 씁니다(`python3 tools/write_approval.py <기능> --by <이름> --questions <수>`). Claude Code 세션과 AI 작업자는 돌리지 않습니다(`docs/guide-ai.md` §8의 금지된 수리 `write-approval`) |
| `prototype/` | 검사기와 예시 셋(주문 접수, 환불, 도서 대출). 아래 파일이 모두 여기에 있습니다 |
| `goethe.py` | 검사기의 진입점. `goethe_lang/`의 `main`, `run`, `render`(명령줄과 같은 인터프리터의 입구)와 `load`, `mutants`를 내보냅니다 |
| `goethe_lang/` | 검사기의 본체. 모듈은 아래 표에 있습니다 |
| `commerce.goethe` | 주문 접수와 환불의 어휘 |
| `place_order.goethe` | 주문 접수 기능의 진술 |
| `small.world` | 주문 접수의 유한 범위(`--world`를 주지 않으면 명령이 이것을 씁니다): 재고 2종, 장바구니 2개, 주문서 3장, 주문 3건 |
| `order_service.py` | 주문 접수의 구현. `goethe.py`를 참조하지 않는 평범한 코드 |
| `order_service_buggy.py` | 버그가 하나 있는 주문 접수 구현 |
| `place_order_missing_row.goethe` | 11행을 지운 진술 |
| `place_order_v2.goethe` | 늦은 승인을 무시하도록 바꾼 변경본 |
| `log_ok.jsonl`, `log_late.jsonl` | 운영 사건 로그 두 개 |
| `refund_order.request.md`, `refund_order.goethe` | 환불 기능의 요청문과 진술. 어휘는 `commerce.goethe`를 함께 씁니다 |
| `refund.world` | 환불의 유한 범위: 결제된 주문 2건과 그 환불 자리 2개. 명령에 `--world refund.world`를 줍니다 |
| `refund_service.py` | 환불의 구현 |
| `refund_service_buggy.py`, `refund_service_buggy_answers.py` | 버그가 하나씩 있는 환불 구현 둘 |
| `lend_book.request.md`, `lend_book.goethe` | 도서 대출 기능의 요청문과 진술 |
| `library.goethe` | 도서 대출의 어휘 |
| `library.world` | 도서 대출의 유한 범위: 회원 2명, 책 2권, 대출 자리 4개. 명령에 `--world library.world`를 줍니다 |
| `lend_service.py` | 도서 대출의 구현 |
| `lend_service_buggy.py`, `lend_service_buggy_limit.py`, `lend_service_buggy_overdue.py` | 버그가 하나씩 있는 도서 대출 구현 셋 |
| `run_demo.sh`, `demo_output.txt` | 주문 접수 예시의 전체 실행과 그 출력 |
| `test_goethe.py` | 검사기의 회귀 테스트. `python3 -m unittest test_goethe`로 실행합니다 |

검사기 `prototype/goethe_lang/`의 모듈입니다. 파일의 머리에서 가져오는(`import`) 모듈은 모두 이 표에서 자기보다 위에 있습니다. 서로 부르는 모듈은 한쪽이 함수 안에서 가져옵니다. 그런 것은 표의 아래쪽 모듈일 수 있습니다(예: 단위의 종류를 보고 갈래를 정하는 `impl.py`의 `fn_impl.py`).

| 모듈 | 하는 일 |
| --- | --- |
| `ir.py` | 구문이 만드는 자료형(어휘, 기능, 범위)과 식 트리의 모양 |
| `registry.py` | 진단 레지스트리: 모든 진단의 코드, 심각도, 문안, 할 일과 금지된 수리 |
| `errors.py` | 검사기의 오류 두 가지. 레지스트리의 코드로 만듭니다 |
| `result.py` | 명령 결과의 꼴. `--json`이 찍는 것이 이것입니다 |
| `expr.py` | 조건식의 구문: 토큰과 파서. 옛 꼴의 파서와 새 꼴(`grammar: 2`)의 파서가 있습니다 |
| `table.py` | 표의 행과 칸을 읽는 것. 기능의 표와 결정표가 함께 씁니다 |
| `core.py` | 핵심 꼴: 생애 주기 표의 행과 어휘의 효과를 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)와 처리하지 않는 끝으로 펼칩니다. 실행, 닫힘 검사, 탐색의 읽지 않은 행은 이 펼친 꼴을 봅니다 |
| `numeric.py` | 새 꼴(머리줄에 `grammar: 2`를 단 파일)의 수: 호출 인자의 이름을 매개변수에 잇고, 단위와 리터럴 0으로 나눔을 보며, 담는 자리와 나누는 수의 근거(타입으로 확인하거나 `since`)를 셈합니다(C-37 나) |
| `syntax.py` | 어휘·범위·기능 파일을 읽어 IR로 바꿉니다 |
| `reading.py` | 식을 계산하지 않고 읽어 보는 것: 탐색이 계산하면 읽지 못해 멈출 식과 그 오류의 글 |
| `model.py` | 진술의 실행 의미: 식의 평가와 사건 하나의 전이 |
| `fmt.py` | 사건, 시나리오, 전이를 사람이 읽는 글로 바꿉니다 |
| `closure.py` | 닫힘 검사 |
| `lint.py` | 조용히 받던 입력의 경고(`주의:`)와, 범위에 없는 주문을 가리키는 예시의 오류. 명령은 이것으로 파일을 읽습니다 |
| `boundary.py` | 갈래의 경계를 이웃한 갈래와 함께 옮긴 변이(`questions.py`와 `fn_questions.py`가 씁니다) |
| `fn_cited.py` | 함수와 결정표가 다른 단위의 명제를 인용하는 `since` |
| `explore.py` | 유한 범위 탐색 |
| `ledger.py` | 증거 장부와 승인 기록(`<기능>.approval`)을 읽고 쓰고, 진술·승인의 해시를 계산합니다 |
| `unused.py` | 어휘에서 이 기능이 쓰지 않는 것 |
| `fn_examples.py` | 함수와 결정표의 `examples` 절 |
| `function.py` | 함수 파일을 읽고 `check`합니다. 결정표도 읽은 뒤에는 같은 길로 판정합니다 |
| `check.py` | `check` |
| `monitor.py` | 로그 감시(`monitor`) |
| `adapter.py` | 다른 언어의 구현을 붙이는 어댑터의 프로토콜(jsonl 2) |
| `impl.py` | 구현 대조(`test`). 구현은 `implhost.py`의 별도 프로세스에서 돌리고 그 출력만 견줍니다 |
| `implhost.py` | 구현을 불러 돌리는 별도 프로세스의 스크립트. 검사기의 다른 모듈을 가져오지 않습니다 |
| `questions.py` | 변이와 판별 질문(`questions`), 비활성 문장의 보고. 두 진술의 동작이 갈리는 가장 짧은 시나리오도 찾습니다(`diff`도 씁니다) |
| `formatter.py` | 식의 표준형(`fmt`) |
| `diff.py` | 의미 diff(`diff`) |
| `whole.py` | 갈래의 겹침과 빈틈을 선언된 전체에서 보는 보고(`audit`) |
| `fn_questions.py` | 함수와 결정표의 `questions` |
| `fn_impl.py` | 함수와 결정표의 `test` |
| `decision.py` | 결정표 파일을 읽어 함수와 같은 꼴로 바꿉니다 |
| `fn_diff.py` | 함수와 결정표의 `diff` |
| `fn_audit.py` | 함수와 결정표의 `audit` |
| `expand.py` | 펼친 꼴(`expand`) |
| `evidence.py` | 감사(`audit`). 장부의 기계 증거를 다시 만들어 봅니다. `check`와 `monitor`는 이 프로세스에서 부르고, 구현을 실행하는 `test`는 별도 프로세스로 돌립니다 |
| `cli.py` | 명령줄 인자를 해석하고, 명령 이름을 위 모듈의 `run_X`(결과 만들기)와 `print_X`(찍기)에 잇습니다. `--json`이면 결과를 JSON으로 찍습니다. 검사기 오류는 `오류:` 줄과 종료 코드 2입니다. 같은 인터프리터의 입구 `run`(예외를 모두 결과로 쌈), `render`, `main`이 여기에 있습니다 |

## 지금 되지 않는 것

- **증명이 없습니다.** 가장 강한 증거는 주문 3개와 재고 2종 범위의 전수 탐색입니다. 그 밖의 범위에 대해서는 아무것도 보장하지 않습니다.
- **탐색 모델에 시간이 없습니다.** `within`은 기점 사건 뒤에 조건이 성립하지 않는 모든 상태에서, 그 조건을 성립시키는 타이머가 걸려 있는지와, 머물 수 없는 상태마다 기다리는 기한이 하나는 있는지만 확인합니다. 기한의 길이는 로그 감시에서만 봅니다.
- **사건의 횟수는 3에서 멈춰 셉니다.** 탐색을 유한하게 두려는 프로토타입의 제한입니다. 탐색 중에 횟수가 실제로 3을 넘으면 `check`가 `주의`로 그 사건과 시나리오를 보고하고, 그 사건의 횟수를 쓰는 확인은 3까지만 유효합니다. 가정과 타이머의 `at most <n> in total`이 깨졌는지는 n까지(100까지) 세어 봅니다. 그 판정에만 쓰는 사건은 3을 넘어도 알리지 않습니다. 예시(`examples`)와 `test`의 무작위 실행, `monitor`는 멈추지 않고 실제 횟수로 셉니다(`test`의 전수 대조는 탐색의 상태에서 걸어 멈춘 수를 읽습니다).
- **함수 파일과 결정표 파일은 `monitor`를 받지 않습니다.** `check`와 `test`의 증거는 기능처럼 장부에 적히고 승인 기록(`.approval`)도 둘 수 있지만, `always`의 명제에는 `requires checked`만 적습니다. `audit`는 `check`를 그 자리에서 다시 돌리므로 장부가 비어 있어도 `checked`는 충족됩니다. 함수의 `ensures`, 시간과 레코드·글·모음의 타입도 아직 없습니다(`docs/guide-ai.md` 4절과 10절).
- **무손실 포매터, 기능 사이의 합성이 없습니다.** `fmt`는 식의 표준형으로 바꿔 쓴 글을 찍을 뿐 파일을 고치지 않으며, 생애 주기 표의 `does`·`emits` 칸과 어휘와 범위 파일은 다루지 않습니다. `handled by`로 넘긴 칸과 `given`으로 기댄 바깥 문장은 목록으로만 보고합니다. 넘겨받거나 기댄 기능이 실제로 있는지는 보지 않습니다.
- **승인 절차가 없습니다.** `approved: human, 3 questions`는 형태를 보이려고 적어 둔 값입니다. 승인은 기능 옆의 승인 기록 `<기능>.approval`(승인한 사람, 날짜, 답한 질문 수, 해시)로 내용에 묶을 수 있고, 기록이 있으면 승인 뒤에 진술·어휘·범위가 바뀐 감사는 실패합니다. 예시 가운데 주문 접수(`place_order.goethe`)에는 승인 기록 `place_order.approval`이 있습니다. 1단계의 사가 진술을 새 꼴로 옮긴 뒤 소유자가 2026-12-14에 다시 승인했고, 소유자의 요청으로 Claude 세션이 `tools/write_approval.py`를 대신 돌려 그 기록을 지금의 해시로 다시 썼습니다(커밋 `a79392b`, `docs/decisions.md`의 결정 242). 그것을 고친 변형(`place_order_v2.goethe`, `place_order_missing_row.goethe`)에는 기록이 없어서 감사가 "묶여 있지 않습니다"라는 주의를 찍습니다.
- **식의 문법이 좁습니다.** 이 예시에 필요한 만큼만 지원합니다. 엔티티와 필드는 어휘에서 읽지만, 생애 주기는 기능 하나에 하나이고, 행의 `does`는 대상의 수, 열거, 예·아니오 필드를 `becomes`, `increases by`, `decreases by`로 바꾸며, 어휘의 사건의 효과는 내보내는 사건이 다른 엔티티의 수 필드를 늘리고 줄이는 것뿐입니다(`docs/guide-ai.md` 10절).
- **구현의 격리는 프로세스까지입니다.** `test`는 구현을 별도 프로세스와 임시 폴더에서 시간 제한(600초)을 두고 돌리지만, 같은 사용자의 권한으로 돌아 파일과 다른 프로세스에 닿을 수 있습니다. 샌드박스는 없습니다. 별도 프로세스를 띄우지 못하는 곳(브라우저의 Pyodide 따위)에서는 `test`가 오류로 끝납니다.
- **판별 질문의 수를 줄이는 규칙이 없습니다.** 변이 연산자를 넓히자 예시의 질문이 2개에서 8개가 되었습니다. 어떤 변이를 먼저 묻고 몇 개까지 묻는지는 정하지 않았습니다.
- **가장 큰 미지수는 사람입니다.** 사람이 AI가 쓴 형식 진술을 얼마나 정확히 판정하는지는 측정된 적이 없습니다. 이 설계 전체가 그 판정에 기댑니다.

## 설계의 근거

- 주어진 명세에 대한 검증은 빠르게 자동화되고 있습니다. 명세가 주어졌을 때의 성공률이 Dafny 82%, Verus 44%, Lean 27%였습니다. ([Vericoding 벤치마크, 2025](https://arxiv.org/abs/2509.22908))
- 반면 명세가 의도와 맞는지는 사용자만 판정할 수 있습니다. ([Lahiri, 2026](https://arxiv.org/pdf/2603.17150))
- 검증된 분산 시스템에서 발견된 버그 16건은 모두 명세, 도구, 환경과 맞닿은 층에 있었습니다. ([Fonseca 외, 2017](https://www.cs.purdue.edu/homes/pfonseca//papers/eurosys2017-dsbugs.pdf))
- 표의 분리성과 포괄성 검사는 두 검토팀이 이미 본 요구사항에서 누락 17건을 찾았습니다. ([Heitmeyer 외](https://apps.dtic.mil/sti/tr/pdf/ADA465574.pdf))
- 시간 논리는 쓰기 오류율이 읽기의 약 두 배였고, 읽기 오류는 암묵적 의미에서 나왔습니다. ([Greenman 외](https://arxiv.org/pdf/2211.01677))
- AWS는 다수 엔지니어가 TLA+를 지나치게 수학적이라 느껴 상태 기계 기반의 P를 도입했습니다. ([Brooker, Desai](https://queue.acm.org/detail.cfm?id=3712057))

Lean에서는 백엔드가 아니라 신뢰의 구조를 가져왔습니다. 진술과 증명을 나누고, 증명되지 않은 구멍을 숨기지 않으며, 무엇을 믿고 있는지 목록으로 뽑는다는 점입니다.

## 다음 단계

진행 계획은 [`docs/work/`](docs/work/)의 작업 문서가 정합니다.

## 라이선스

이 모듈의 코드와 문서는 저장소 최상위의 [`LICENSE`](../LICENSE)대로 Apache License 2.0을 따릅니다([결정 55](docs/decisions.md#d55)). 저작권자는 "The goethe authors"로 표기하고([결정 57](docs/decisions.md#d57)), 고지는 최상위의 [`NOTICE`](../NOTICE)에 있습니다.

사용자가 복사해 가실 예시 명세에는 MIT-0을 따로 드리기로 했지만([결정 56](docs/decisions.md#d56)), 어느 파일이 예시 명세인지와 Apache-2.0 대신 드리는지 함께 드리는지는 아직 정하지 않았습니다.
