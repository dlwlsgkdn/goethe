작업: C-22
제목: 안내서를 C-05(세 구문)와 C-07(환불, 도서 대출)에 맞춤
약화: 없음

## 모듈: goethe-lang (끝자리)

`docs/guide-human.md`, `docs/guide-ai.md`, `README.md`를 C-05(PR #67)와 C-07(PR #73, #74, #76, #77)이 병합된 지금의 검사기와 예시에 맞췄습니다(`docs/work/claude-code.md`의 C-22). 프로젝트 세션이 이 작업에 분배한 여섯 항목(PR #64, #67, #73, #74, #76, #77의 넘길 것)을 처리했습니다. 평가 주기 밖의 문서 정정이며 검사기, 예시, 기대 출력, 문법은 바꾸지 않았습니다.

- **`guide-human.md` §4(정확한 뜻).** "설계에는 … 프로토타입에는 아직 없습니다"를 지우고, 표에 `whenever A: B`, `A exactly when B`, `x between 1 and 5 inclusive`의 세 행을 더했습니다(결정 62의 뜻, PR #64 본문의 초안을 지금의 검사기에 맞춰 `inclusive`를 뺄 수 없다는 것을 더함). 표 아래에 세 구문을 쓸 수 있는 자리(`always` 문장, `within` 문장의 조건, `expect`)와 쓰지 않는 자리(`when` 칸, 어휘의 정의와 사건의 효과, 쓰면 `construct-place`), 판정 시점을 적었습니다.
- **`guide-human.md` §7(승인하기).** `questions`가 세 구문도 바꿔 본다는 것(함의의 방향, 양방향과 한 방향, 구간의 끝)과 그 변이가 질문이 되지 않는다는 것을 적고, "도구가 바꿔 보지 않는 곳"을 세 구문 밖의 불변식과 기한의 글로 좁혔습니다. "질문이 되지 않으므로 직접 읽는다"는 결론은 그대로입니다. 비활성 문단에 자기 변이만 기각한 문장도 비활성으로 나온다는 것을 더했습니다.
- **`guide-ai.md` §5.** 모음 규칙의 행에, 영어의 복수형이 달라도 `s`만 붙인다는 것(`Copy`의 모음은 `copys`, `copies`는 `unknown-name`)을 적었습니다. 문법은 그대로입니다.
- **`guide-ai.md` §6.** `whenever`와 `exactly when`을 요청이 말한 방향만큼 쓰라는 단락을 더했습니다. 결정 62의 뜻에서 바로 따라 나오는 만큼이고, 이 선택이 판별 질문으로 가지 않는다는 §10의 사실을 가리킵니다.
- **`guide-ai.md` §11.** 참고할 파일에 환불(`refund_order.goethe`, `refund.world`, `refund_service.py`)과 도서 대출(`lend_book.goethe`, `library.goethe`, `library.world`, `lend_service.py`)의 행을 더하고, 명령에 줄 `--world`를 적었습니다.
- **`README.md`.** "명령" 표의 `questions` 행에 세 구문의 변이를 더했습니다. "모듈 구성"의 `prototype/` 행을 예시 셋으로 고치고, 파일 표에 환불과 도서 대출의 요청문, 진술, 어휘, 범위, 구현, 결함 구현의 행을 더했습니다. `run_demo.sh`와 적합성 묶음에는 넣지 않았고, 파일 표의 `run_demo.sh` 행에 주문 접수 예시의 실행이라고 적었습니다.
- `goethe-playground/site/`: 빌드가 `guide-ai.md`와 `guide-human.md`를 읽으므로 `press/build.py`로 다시 찍었습니다(`engine/brief.json`, `engine/manifest.json`, `ch05.html`의 원고 행 번호와 해시). 원고에 새 글자는 없습니다.
