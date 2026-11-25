# P-06의 나머지: 환불과 도서 대출의 초안

> **상태: 지금 문법본은 소유자가 2026-11-25에 확정.** 이 폴더의 파일은 AI가 쓴 초안이었다(2026-11-25). 지금 문법본(요청문, 어휘, 범위)은 소유자가 2026-11-25에 확정했고, 확정본은 예시 자리 `prototype/`에 있다(P-06 할 일 4). 이 폴더의 지금 문법본 자리에는 확정본을 가리키는 한 줄만 남겼다. 제안 문법본(`*.proposed.*`)은 두 문법을 견주는 시험이고 확정 대상이 아니다(`docs/decisions.md`의 결정 33).

`docs/work/project-session.md`의 P-06 할 일 1~3의 결과다. 소유자가 2026-11-25에 권장안대로 진행하도록 프로젝트 세션에 맡겼고, 맡긴 범위는 초안과 비교 문서까지다.

| 파일 | 무엇 | 문법 | 확정본 |
| --- | --- | --- | --- |
| `refund/request.md` | 두 번째 기능 환불(`RefundOrder`)의 한국어 요청문 | | `prototype/refund_order.request.md` |
| `refund/commerce-additions.goethe` | 예시 어휘 `prototype/commerce.goethe`의 끝에 더할 줄 | 지금 | `prototype/commerce.goethe`의 끝 |
| `refund/refund.world` | 환불의 작은 범위 | 지금 | `prototype/refund.world` |
| `refund/commerce-additions.proposed.goethe`, `refund/refund.proposed.world` | 같은 것을 제안 문법으로 | 제안 | |
| `library/request.md` | 세 번째 기능 도서 대출(`LendBook`)의 한국어 요청문 | | `prototype/lend_book.request.md` |
| `library/library.goethe` | 새 어휘 `Library` | 지금 | `prototype/library.goethe` |
| `library/library.world` | 도서 대출의 작은 범위 | 지금 | `prototype/library.world` |
| `library/library.proposed.goethe`, `library/library.proposed.world` | 같은 것을 제안 문법으로 | 제안 | |

두 문법의 비교는 [`../vocabulary-grammar-comparison.md`](../vocabulary-grammar-comparison.md)에 있다. 지금 문법으로 적을 수 없어 비틀거나 뺀 곳도 거기에 적었다(§2.3, §3.3). 비교 문서가 보인 지금 문법본은 확정 전의 초안이다. 확정하며 어휘와 범위의 줄은 바뀌지 않았고(머리의 주석만 바뀌었다), 요청문에는 소유자가 정한 문장이 더해졌다(RQ3, RQ6, 환불의 범위 문장, LQ9, 도서 대출의 범위 문장).

## 자리

확정 전에는 예시 자리 `prototype/`에 넣지 않았다. `prototype/`의 파일은 검사기의 시험, 시연(`run_demo.sh`), 적합성 묶음, playground의 사이트가 읽으므로, 확정되지 않은 글이 그 출력에 섞이지 않게 하려는 것이었다. 확정된 뒤 P-06 할 일 4가 확정본과 요청문을 `prototype/`에 넣었다. 범위 파일의 이름은 예시 범위 `small.world`와 겹치지 않게 `refund.world`, `library.world`로 두었다. C-07의 기능은 `--world`로 범위를 준다.
