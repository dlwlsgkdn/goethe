# Goethe 언어 안내서

Goethe를 처음 보는 분이 첫 장부터 읽어 나가면 Goethe 진술을 쓰고 읽을 수 있게 되도록 지은 안내서입니다. 프로그래밍은 하지만 Goethe는 처음인 분을 독자로 생각했습니다.

## 1. 이 안내서를 읽는 법

장마다 개념을 먼저 글로 설명하고, 예를 보인 뒤, 정확한 규칙을 적습니다. 규칙을 한눈에 보는 표는 장의 끝 가까이에 둡니다. 새 낱말은 쓰기 전에 뜻을 밝히고, 뒤 장에서 다룰 것은 앞 장에서 미리 쓰지 않습니다. 다만 1장 시작하기는 한 바퀴를 먼저 돌아보는 장이라 뒤 장의 것을 조금씩 쓰고, 그때마다 어느 장에서 자세히 다루는지 적습니다.

안내서 전체가 작은 도메인 하나를 장마다 조금씩 키워 갑니다. 동네의 나눔 창고에서 이웃이 쌀이나 콩 같은 물건을 꾸러미로 신청하고, 창고가 물건을 따로 떼어 두었다가, 이웃이 와서 받아 가는 일입니다. 장마다 그 장까지 지은 파일이 `examples/` 아래의 폴더에 있습니다.

상자 아래의 `검사:` 줄은 그 상자를 검사기에 넣어 돌린 결과입니다. 이 안내서의 모든 상자는 `goethe-lang/tests/test_language_guide.py`가 지금의 검사기로 다시 돌려, 원고가 말한 결과와 같은지 봅니다.

## 2. 차례

| 장 | 파일 | 다루는 것 |
| --- | --- | --- |
| 머리말 | `00-preface.md` | Goethe가 무엇이고 무엇이 아닌가, 누가 쓰고 누가 읽는가, 닫힌 세계, 문장의 뜻은 적힌 그대로 |
| 1장 | `01-getting-started.md` | 검사기를 돌리고 첫 세 파일을 빈 파일에서 짓기 |
| 2장 | `02-vocabulary.md` | 타입, 엔티티와 필드, 정의, 사건과 효과 |
| 3장 | `03-world.md` | 유한한 세계와 그 세계 안에서의 확인 |
| 4장 | `04-feature-file.md` | 절과 문장과 번호, 승인 |
| 5장 | `05-lifecycle.md` | 상태와 사건, 닫힘, 네 가지 끝, `when`의 갈래, `emits` |
| 6장 | `06-conditions.md` | 값과 이름, 비교, `and`와 `not`, 양화, 함의, 모음, 셈과 합, 정의 부르기, `either … or` |
| 7장 | `07-invariants.md` | `always`와 `given` |
| 8장 | `08-deadlines.md` | `within`, 타이머, `resting` |
| 9장 | `09-assumptions.md` | `assumes`, `opaque`, `if broken` |
| 10장 | `10-boundaries.md` | 위임, 관할 밖, 넘기기, 없앤 절 `policy` |
| 11장 | `11-examples.md` | 예시와 판별 질문 |
| 12장 | `12-evidence.md` | `requires`, check, test, monitor, audit, 다섯 낱말 |
| 13장 | `13-changes.md` | 진술을 고칠 때: diff, 약화, 승인 |
| 14장 | `14-mistakes.md` | 흔한 실수와 오류 메시지 읽는 법 |
| 15장 | `15-functions.md` | 함수 파일과 결정표 파일: 갈래와 행, 범위의 값, 거절, 기능에서 부르기 |
| 부록 가 | `appendix-a-grammar.md` | 문법 요약 |
| 부록 나 | `appendix-b-words.md` | 예약된 낱말 |
| 부록 다 | `appendix-c-commands.md` | 명령, 선택, 종료 코드 |
| 부록 라 | `appendix-d-limits.md` | 지금 없는 것과 검사기가 보지 않는 것 |
| 부록 마 | `appendix-e-answers.md` | 해 볼 것의 답 |
| 부록 바 | `appendix-f-laws.md` | 문장마다 적지 않는 언어의 법칙 |

## 3. 함께 읽을 문서

이미 아는 문법을 찾아볼 때는 빠른 참조인 `goethe-lang/docs/cheatsheet.md`를 봅니다. 다른 사람이 쓴 진술을 검토하는 법은 `goethe-lang/docs/guide-human.md`에, AI가 진술과 구현을 쓸 때 지키는 규칙은 `goethe-lang/docs/guide-ai.md`에 있습니다. 이 안내서는 그 두 문서의 내용을 되풀이하지 않고 가리킵니다. 언어의 규칙과 그 이유는 `goethe-lang/docs/design.md`와 `goethe-lang/docs/decisions.md`에 있습니다.
