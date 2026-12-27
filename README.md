# Goethe

**사람이 읽고 AI가 쓰는 명세 언어입니다.** 기능이 어떻게 동작해야 하는지를 표와 번호 붙은 문장으로 적고, AI가 만든 구현을 그 문장에 대조해 검사합니다. 사람은 코드 대신 진술을 읽고 판정합니다.

> **먼저 알아 두실 것**
>
> - **실험입니다.** 잘 안 될 수 있습니다. 한 사람이 취미로 진행하는 비영리 프로젝트입니다.
> - **문법은 바뀝니다.** 호환을 약속하지 않습니다. 지금 있는 것은 설계 초안과 Python 프로토타입 하나, 그것으로 돌리는 작은 예시 기능 몇 개입니다.
> - **핵심 가설은 아직 검증되지 않았습니다.** 사람이 AI가 쓴 형식 진술을 얼마나 정확히 판정하는지는 측정된 적이 없고, 이 설계 전체가 그 판정에 기댑니다. 그 측정이 이 프로젝트의 다음 일입니다.

## 왜 만드나요

AI가 코드를 쓰게 되면서 쓰는 비용은 0에 가까워졌지만, 사람이 읽는 속도는 그대로입니다. 직접 짜지 않은 코드를 다시 이해하는 일이 병목이 되었습니다.

자연어 명세는 이 문제를 풀지 못합니다. 모호하고, 코드와 기계적으로 묶이지 않으며, 길어지면 코드보다 검토하기 어렵습니다. 기존의 형식 명세 언어는 정밀하지만 사람이 쓰기 어려워서 널리 퍼지지 못했습니다.

Goethe는 그 사이를 노립니다. 쓰는 일은 AI에게 맡기고, 언어는 사람이 읽고 판정하기 쉽게만 설계합니다. 진술과 코드가 맞는지는 기계가 검사합니다.

## 어떻게 생겼나요

주문 접수 기능의 일부입니다. 전체는 [`goethe-lang/prototype/place_order.goethe`](goethe-lang/prototype/place_order.goethe)에 있습니다.

```
lifecycle Order.state                     resting: Draft, Paid, Cancelled
  | #  | in              | on                                      | when                                        | next            | does    | emits                                                                        |
  | 1  | Draft           | Submit                                  | all_lines_fit(order: order) equals yes      | AwaitingPayment | nothing | for every line in order.lines: StockReserved(line: line), PaymentRequested() |
  | 2  | Draft           | Submit                                  | all_lines_fit(order: order) equals no       | Draft           | nothing | OrderRejected()                                                              |
  | 6  | AwaitingPayment | PaymentDeclined, PaymentTimeout, Cancel | all_lines_reserved(order: order) equals yes | Cancelled       | nothing | for every line in order.lines: StockReleased(line: line)                     |
  | 10 | Paid            | PaymentApproved, PaymentDeclined        | impossible since A1 |
  | 11 | Cancelled       | PaymentApproved                         | any                                         | Cancelled       | nothing | RefundRequested()                                                            |

always
  I1  for every stock in stocks: stock.reserved at most stock.on_hand
      requires checked
```

상태와 사건의 모든 조합에 결과를 적어야 하고, 빠진 칸은 오류입니다. 11행이 그렇게 드러나는 칸입니다. 시간 초과로 취소된 주문에 결제 승인이 늦게 도착하면 환불을 요청해야 하는데, 자연어 요구에는 흔히 빠지는 경우입니다.

## 핵심 생각

- **진술이 원본입니다.** 코드는 파생물입니다. 둘이 어긋나면 검사가 실패합니다.
- **닫힘을 강제합니다.** 말없이 빠진 칸을 허용하지 않습니다.
- **문장마다 증거를 요구합니다.** 유한 범위 검사, 테스트, 운영 감시, 가정 가운데 무엇이 그 문장을 뒷받침하는지 항상 보입니다.
- **승인은 질문에 답하는 일입니다.** 도구가 진술을 한 군데씩 바꿔 보고, 결과가 갈리는 시나리오를 내밀어 어느 쪽이 의도인지 묻습니다.
- **판정할 수 있는 것만 진술합니다.** 구현이 정해도 되는 것과 측정으로 관리할 것은 따로 적습니다.
- **구현 언어를 가리지 않습니다.** 검사는 사건과 관찰 가능한 상태라는 경계에서 이루어집니다.

## 5분 안에 돌려 보기

Python 3.14만 있으면 됩니다. 따로 설치할 것이 없고 표준 라이브러리만 씁니다. 확인하는 판은 Python 3.14 하나이고, 다른 판에서 도는지는 확인하지 않습니다. `python3 --version`이 3.14가 아니면 3.14를 들인 뒤(예: `uv python install 3.14`) `PATH="$HOME/.local/bin:$PATH" python3.14 -m venv ~/.venvs/goethe && . ~/.venvs/goethe/bin/activate`를 돌리십시오(uv는 `python3.14`를 `~/.local/bin`에 둡니다). 그 셸에서는 `python3`가 3.14입니다.

```sh
git clone https://github.com/dlwlsgkdn/goethe.git
cd goethe/goethe-lang/prototype
sh run_demo.sh
```

아홉 가지 실행이 몇 초 안에 끝납니다. 그중 하나는 버그가 있는 구현을 코드를 읽지 않고 잡아내는 장면입니다.

```
$ python3 goethe.py test place_order.goethe --impl order_service_buggy.py
불일치 발견  (가장 짧은 반례, 사건 3개)
  시나리오          : Submit(o1) → Cancel(o1) → PaymentApproved(o1)
  진술이 요구하는 것: o1: Cancelled → Cancelled, emits RefundRequested(o1)  (lifecycle #11)
  구현이 한 것      : o1: Cancelled → Cancelled, emits nothing
```

검사기의 명령은 여덟 개입니다.

| 명령 | 하는 일 |
| --- | --- |
| `check` | 닫힘, 불변식, 예시를 유한 범위의 전수 탐색으로 검사합니다 |
| `test` | 도달 가능한 모든 상태에서 모든 사건을 구현에 넣어 진술과 대조합니다 |
| `questions` | 진술의 변이를 만들어 사람이 답해야 하는 판별 질문만 남깁니다 |
| `diff` | 두 판 사이의 동작 차이와 보증의 변화를 보여줍니다 |
| `monitor` | 운영 사건 로그를 진술과 대조합니다 |
| `audit` | 문장별 요구 증거와 달성 증거를 보여줍니다 |
| `expand` | 표와 함수, 결정표를 검사기가 판정하는 펼친 꼴로 보여줍니다 |
| `fmt` | 식을 표준형으로 바꿔 쓴 글을 찍습니다. 파일은 고치지 않습니다 |

나머지 실행 예와 언어 개요는 [`goethe-lang/README.md`](goethe-lang/README.md)에 있습니다.

## 지금 되는 것과 되지 않는 것

되는 것은 다음과 같습니다.

- 주문 접수 예시를 진술, 구현, 검사, 변경 비교, 로그 감시, 감사까지 끝까지 돌립니다. 같은 폴더([`goethe-lang/prototype/`](goethe-lang/prototype/))에 다른 예시 기능이 있고, 새 꼴(goethe 2)로 쓴 예시는 [`goethe-lang/docs/proposals/goethe-2-examples/`](goethe-lang/docs/proposals/goethe-2-examples/)에 있습니다.
- 검사기의 지금 동작을 기대 출력으로 고정한 적합성 사례([`goethe-lang/tests/conformance/`](goethe-lang/tests/conformance/))를, PR을 올리기 전에 로컬 검사(`scripts/check.sh`)가 모두 돌립니다. 지금의 사례 수는 `goethe-lang/`에서 돌린 `python3 -m tests.conformance`의 끝줄에 나옵니다.

되지 않는 것은 다음과 같습니다.

- **증명이 없습니다.** 가장 강한 증거는 주문 3개와 재고 2종이라는 작은 범위의 전수 탐색입니다. 그 밖의 범위는 아무것도 보장하지 않습니다.
- **문법이 아직 좁습니다.** 식의 문법과 엔티티는 지금의 예시들에 필요한 만큼만 구현되어 있습니다. 새 꼴(goethe 2)은 단계를 나눠 구현하는 중이고, 어디까지 되었는지는 제안 문서 [`goethe-2-core-grammar.md`](goethe-lang/docs/proposals/goethe-2-core-grammar.md) 머리의 상태 줄에 있습니다.
- **기능 사이의 합성이 없습니다.** 승인은 사람이 손으로 쓰는 승인 기록(`<기능>.approval`)으로 진술에 묶고, `audit`가 그 묶임을 확인합니다(본보기는 [`goethe-lang/prototype/place_order.approval`](goethe-lang/prototype/place_order.approval)). 그 기록은 소유자가 [`goethe-lang/tools/write_approval.py`](goethe-lang/tools/write_approval.py)로 씁니다([결정 141](goethe-lang/docs/decisions.md#d141)).
- **다른 언어의 구현은 어댑터를 따로 씁니다.** Python 클래스가 아닌 구현은 어댑터 프로토콜 jsonl 2([`goethe-lang/docs/adapter-protocol.md`](goethe-lang/docs/adapter-protocol.md))를 받는 프로그램으로 붙이고, 언어마다의 어댑터는 없습니다. 예시는 Node.js 하나입니다.

첫 비판적 평가는 발견 13건을 냈고, 그중 "같은 오해로 쓴 표와 불변식은 모든 관문을 통과한다"를 포함한 여럿이 아직 열려 있습니다. 숨기지 않고 [`평가 보고서`](goethe-lang/docs/reviews/2026-11-22-v0.1.0.md)와 [`변경 기록`](goethe-lang/CHANGELOG.md)에 그대로 두었습니다.

## 이웃한 도구와의 관계

TLA+, P, Quint 같은 형식 명세 언어는 Goethe보다 훨씬 성숙했고, 증명과 대규모 모델 검사를 갖추고 있습니다. 실제 시스템을 검증하시려면 그쪽을 쓰셔야 합니다. Markdown으로 명세를 쓰는 도구는 읽기 쉽지만 코드가 명세를 지켰는지를 기계적으로 답하지 못합니다.

Goethe가 시험하는 것은 그 사이의 한 가지 물음입니다. 닫힘 표, 증거 장부, 판별 질문 같은 장치를 **읽는 사람 쪽에** 맞춰 설계하면 사람이 AI가 쓴 진술의 결함을 더 잘 찾는가 하는 것입니다. 그렇다는 증거는 아직 없습니다. 설계가 기댄 선행 연구는 [`goethe-lang/docs/research.md`](goethe-lang/docs/research.md)에 정리했습니다.

## 저장소 구성

| 모듈 | 내용 | 상태 |
| --- | --- | --- |
| [`goethe-lang/`](goethe-lang/) | 언어의 설계 문서, 사람용과 AI용 안내서, 프로토타입 검사기, 적합성 묶음 | 설계 초안과 프로토타입 |
| [`goethe-playground/`](goethe-playground/) | 브라우저 안에서 검사기를 돌려 Goethe를 써 보는 웹 앱. 화면은 책의 조판처럼 짭니다 | 책 《Goethe 읽는 법》(살아 있는 도판과 연습 포함), 치트북, AI용 작성법, 어휘 정리, 언어 안내서를 찍음. 작업실은 본판 전의 얇은 판 |

처음 읽으실 문서는 다음 순서를 권합니다.

1. [`goethe-lang/README.md`](goethe-lang/README.md): 언어 개요와 실행 예
2. [`goethe-lang/docs/guide-human.md`](goethe-lang/docs/guide-human.md): 진술을 읽고, 승인하고, 변경을 검토하는 법
3. [`goethe-lang/docs/design.md`](goethe-lang/docs/design.md)와 [`decisions.md`](goethe-lang/docs/decisions.md): 설계와 그 결정의 기록
4. [`goethe-lang/docs/guide-ai.md`](goethe-lang/docs/guide-ai.md): AI에게 주는 작성 지침

playground는 로컬에서 볼 수 있습니다. 작업실은 처음 열 때 Pyodide를 내려받습니다.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 -d goethe-playground/site
# http://127.0.0.1:8000/workshop.html
```

## 검사

검사는 작업자가 로컬에서 돌립니다. GitHub Actions가 저절로 돌리는 것은 PR마다의 변경 조각의 PR 규칙 검사뿐입니다. 브라우저 selftest도 로컬에서만 돕니다. 표준 셸과 Python 3.14만 있으면 됩니다. 기본 `python3`가 다른 판이어도 스크립트가 `python3.14`를 `PATH`와 `~/.local/bin`에서 찾아 돌리고, 찾지 못하면 검사를 하나도 돌리지 않은 채 종료 코드 2로 멈춰 들이는 명령을 알려 줍니다. 저장소 최상위에서 다음을 돌리면 빠른 검사가 몇 분 안에 끝납니다. 실패가 있으면 0이 아닌 코드로 끝납니다.

```sh
sh scripts/check.sh
```

PR을 올리기 전에는 바뀐 모듈의 빠른 검사를 돌리고, 끝에 찍히는 요약을 PR 본문의 "확인" 칸에 붙입니다. Claude Code 세션도 이 규칙을 따릅니다. 붙이는 요약은 커밋하지 않은 변경 없이 PR의 머리 커밋에서 돌린 것이어야 합니다.

```sh
sh scripts/check.sh --changed
```

이것은 단위 시험, playground 빌드의 시험, 브라우저 selftest를 돌리지 않습니다. 그래서 더하거나 고친 시험 파일과 고친 코드를 바로 보는 시험 파일을 따로 돌리고, playground의 화면 코드를 바꿨으면 브라우저 selftest도 돌려 결과를 함께 적습니다. 셋을 모두 돌리는 전체 검사는 PR마다 돌리지 않습니다. Playwright가 있는 Python이 없어 돌지 못한 selftest는 요약에 "건너뜀"으로 남습니다.

```sh
sh scripts/check.sh --full
```

선택형 git 훅 `.githooks/pre-push`는 푸시하기 전에 빠른 검사를 PR 규칙(`tools/changes.py pr-check`)만 빼고 돌리고, 실패하면 푸시를 멈춥니다. 푸시하는 커밋이 아니라 지금의 작업 트리를 봅니다. 다음으로 켭니다.

```sh
git config core.hooksPath .githooks
```

끌 때는 다음을 돌립니다.

```sh
git config --unset core.hooksPath
```

한 번만 건너뛰려면 `git push --no-verify`로 푸시합니다. 훅은 PR을 올리기 전에 고친 곳의 시험을 돌리는 것을 대신하지 않습니다. 검사의 목록, 건너뜀의 처리, Actions를 다시 켤 조건은 [`CONVENTIONS.md`](CONVENTIONS.md)의 "검사"에 있습니다.

## 앞으로의 순서

날짜는 약속하지 않습니다. 순서만 정해 두었습니다.

1. **기반**: 검사기를 모듈로 나누고, 두 번째와 세 번째 예시 기능을 더해 언어가 첫 예시에만 맞춰져 있지 않은지 봅니다.
2. **독해 실험**: 같은 내용을 Goethe와 구조화된 한국어 산문으로 적어, 사람이 어느 쪽에서 결함을 더 잘 찾는지 잽니다. 계속할지 멈출지의 기준은 결과를 보기 전에 적어 둡니다.
3. **그 결과에 따라**: 언어로 키울지, 검토 절차로 좁힐지, 멈출지를 정합니다. 표준형과 버전 규칙, 결정표, 증명은 그 뒤의 일입니다.

## 만드는 방식

설계와 구현에 AI의 도움을 받으며, 결정 기록이 누가 무엇을 얼마나 검토했는지 남깁니다([결정 59](goethe-lang/docs/decisions.md#d59)). 이 저장소의 문서와 코드는 대부분 AI(Claude)가 썼고, 무엇을 받아들일지는 프로젝트 소유자가 정합니다. 변경은 평가, 선별, 반영, 확인, 버전으로 이어지는 한 주기로 진행하며, 누가 무엇을 정했는지는 결정 기록과 변경 기록에 남깁니다. 자세한 내용은 [`CONVENTIONS.md`](CONVENTIONS.md)에 있습니다.

설계, 예시, 검사기, 안내서의 저자가 사실상 하나라는 점은 이 프로젝트의 알려진 약점입니다. 바깥의 눈이 가장 필요한 이유이기도 합니다.

## 의견과 기여

지금 가장 도움이 되는 것은 반박입니다. 진술을 읽다가 잘못 이해하신 곳, 검사기가 통과시키면 안 될 것을 통과시킨 사례, "이미 있는 도구로 된다"는 지적을 [Issues](https://github.com/dlwlsgkdn/goethe/issues)에 남겨 주십시오.

혼자 틈틈이 하는 프로젝트라 답이 늦을 수 있고, 응답 기한을 약속하지 못합니다. 공개하기 전까지는 외부의 코드 기여를 받지 않습니다. 공개한 뒤에는 CLA 없이 받고, 필요하면 DCO 서명을 받습니다([결정 58](goethe-lang/docs/decisions.md#d58)).

## 라이선스

코드와 문서는 [Apache License 2.0](LICENSE)을 따릅니다([결정 55](goethe-lang/docs/decisions.md#d55)). 저작권자는 "The goethe authors"로 표기하고([결정 57](goethe-lang/docs/decisions.md#d57)), 고지는 [`NOTICE`](NOTICE)에 있습니다.

사용자가 복사해 가실 예시 명세에는 MIT-0을 따로 드리기로 했지만([결정 56](goethe-lang/docs/decisions.md#d56)), 어느 파일이 예시 명세인지와 Apache-2.0 대신 드리는지 함께 드리는지는 아직 정하지 않았습니다.

playground에 들어 있는 고정폭 글꼴 Goethe Mono는 D2Coding의 서브셋이며 SIL Open Font License를 따릅니다. 고지는 [`goethe-playground/static/fonts/OFL.txt`](goethe-playground/static/fonts/OFL.txt)에 있습니다.
