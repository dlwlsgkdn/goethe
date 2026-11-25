# P-06의 나머지: 환불과 도서 대출의 초안

> **상태: 확정 전 초안.** 이 폴더의 파일은 모두 AI가 쓴 초안이다(2026-11-25). 지금 문법본(요청문, 어휘, 범위)은 소유자가 문장 단위로 확정한다. 제안 문법본(`*.proposed.*`)은 두 문법을 견주는 시험이고 확정 대상이 아니다(`docs/decisions.md`의 결정 33).

`docs/work/project-session.md`의 P-06 할 일 1~3의 결과다. 소유자가 2026-11-25에 권장안대로 진행하도록 프로젝트 세션에 맡겼고, 맡긴 범위는 초안과 비교 문서까지다.

| 파일 | 무엇 | 문법 |
| --- | --- | --- |
| `refund/request.md` | 두 번째 기능 환불(`RefundOrder`)의 한국어 요청문 | |
| `refund/commerce-additions.goethe` | 예시 어휘 `prototype/commerce.goethe`의 끝에 더할 줄의 초안 | 지금 |
| `refund/refund.world` | 환불의 작은 범위 | 지금 |
| `refund/commerce-additions.proposed.goethe`, `refund/refund.proposed.world` | 같은 것을 제안 문법으로 | 제안 |
| `library/request.md` | 세 번째 기능 도서 대출(`LendBook`)의 한국어 요청문 | |
| `library/library.goethe` | 새 어휘 `Library` | 지금 |
| `library/library.world` | 도서 대출의 작은 범위 | 지금 |
| `library/library.proposed.goethe`, `library/library.proposed.world` | 같은 것을 제안 문법으로 | 제안 |

두 문법의 비교는 [`../vocabulary-grammar-comparison.md`](../vocabulary-grammar-comparison.md)에 있다. 지금 문법으로 적을 수 없어 비틀거나 뺀 곳도 거기에 적었다(§2.3, §3.3).

## 자리

확정 전이므로 예시 자리 `prototype/`에 넣지 않았다. `prototype/`의 파일은 검사기의 시험, 시연(`run_demo.sh`), 적합성 묶음, playground의 사이트가 읽으므로, 확정되지 않은 글이 그 출력에 섞이지 않게 하려는 것이다. 지금 문법본은 지금 검사기로 읽을 수 있는 꼴이다(어휘 파일의 첫 줄이 `vocabulary` 머리줄이다). 다만 `refund/commerce-additions.goethe`는 머리줄이 없는 줄 묶음이라 그것만으로는 어휘가 아니고, `commerce.goethe`의 끝에 붙여야 읽힌다. 제안 문법본은 지금 검사기가 읽지 못한다.

확정되면 P-06 할 일 4가 확정본과 요청문을 `prototype/`에 넣는다. 그때 범위 파일의 이름은 예시 범위 `small.world`와 겹치지 않게 `refund.world`, `library.world`로 두었다. C-07의 기능은 `--world`로 범위를 준다.
