# 조사 보고: goethe.py 를 웹 UI 의 엔진으로 쓰려면 무엇을 바꿔야 하는가

조사 대상은 `/Users/dlwlsgkdn/goethe/goethe-lang/prototype/goethe.py` (1,602줄, 전체를 읽음)이다. 아래에서 `goethe.py:줄` 은 이 원본의 줄 번호다. 저장소는 건드리지 않았다 (`git status --short` 0줄).

실험은 모두 사본 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/api-surface` (이하 `$S`) 안에서 했다. 스크래치패드는 재부팅이나 정리로 지워질 수 있다.

- 기준선: `$S` 에서 `sh run_demo.sh` 의 출력이 `demo_output.txt` 와 같고, `python3 -m unittest test_goethe` 는 `Ran 15 tests ... OK` 이다 (Python 3.9.6).
- 잘못된 입력 97종: `$S/_exp/robust.py`, 결과 `$S/_exp/robust_results.json`, 경우별 출력 `$S/_exp/cases/<ID>/_out.txt`
- 한 프로세스 연속 호출: `$S/_exp/inproc.py`, `$S/_exp/pyc_stale.py`
- 리팩터링 시제품: 생성 스크립트 `$S/_exp/make_refactor.py`, 결과 `$S/_exp/refactor/goethe.py` (1,872줄), 원본과의 출력 비교 `$S/_exp/robust_cmp.py`

미확인: Pyodide 안에서 goethe.py 를 직접 실행해 보지 못했다 (내려받기를 하지 않았다). Pyodide 에 관한 서술은 문서 인용이거나 "미확인"으로 표시했다.

---

## 1. 파일시스템, argv, stdout, sys.path, 작업 디렉터리, 환경 의존 지점

표의 마지막 열은 "파일을 가상 FS 에 써 두고 경로로 부를 때"의 전망이다. goethe.py 가 쓰는 파일 API 는 `open`, `os.listdir`, `os.path.*`, `importlib.util.spec_from_file_location` 뿐이다. Pyodide 문서는 기본 파일시스템이 인메모리 MEMFS 이고 JS 에서 `pyodide.FS.writeFile` 로 쓴 파일을 파이썬이 읽는다고 적는다 (https://pyodide.org/en/stable/usage/file-system.html, 페이지 표기 Version 314.0.8). 실제 실행은 미확인이다.

| 함수 | 줄 | 무엇에 의존하는가 | 가상 FS 에서 그대로 동작할지 |
|---|---|---|---|
| `read_lines` | 292-301 (open 294) | 경로로 파일을 읽음. 인코딩은 utf-8 고정이라 로캘 의존 없음 | 동작할 것 (미확인) |
| `parse_world` / `parse_vocab` / `parse_feature` | 321 / 340, 342 / 441, 444 | `read_lines(path)`. 경로를 `v.path`, `f.path` 로 보관 (해시 계산에 다시 씀) | 위와 같음 |
| `find_vocab` | 580-588 | `os.path.abspath` (작업 디렉터리), `os.listdir`, 기능 파일과 같은 폴더의 모든 `*.goethe` 첫 줄을 읽음 (584-586) | 동작할 것. 다만 폴더의 다른 파일에 영향받음: UTF-8 이 아닌 `.goethe` 하나로 Traceback (5번 V10) |
| `load` | 591-600 | 기능 파일 첫 물리 줄을 따로 읽음 (592-593). `--world` 가 없으면 기능 파일 폴더의 `small.world` (597) | 동작할 것. `small.world` 가 없으면 FileNotFoundError (O05) |
| `spec_hash`, `hashes` | 603-610, 1065-1066 | 세 파일을 경로로 다시 읽음, `hashlib.sha256` | Pyodide 문서는 hashlib 을 "OpenSSL 에 의존하는 해시는 없음"이라고만 적음 (https://pyodide.org/en/stable/usage/wasm-constraints.html). sha256 동작은 미확인 |
| `ledger_path` / `ledger_load` / `ledger_record` | 1035-1062 | 기능 파일 폴더의 `.goethe-evidence.json` 을 읽고 씀 | 쓰기 가능한 FS 필요. MEMFS 는 새로고침하면 사라짐 (위 file-system 문서) |
| `file_hash` | 1047-1049 | 구현 파일을 바이너리로 읽음 | 동작할 것 |
| `load_impl` | 1134-1140 | `os.path.abspath`, `sys.path.insert(0, ...)` (1136), `spec_from_file_location` + `exec_module`. 이름을 `[:-3]` 으로 잘라 `.py` 확장자를 가정 (1137) | import 자체는 될 것 (미확인). 전역 상태 문제는 6번 |
| `cmd_test` | 1166, 1209, 1211 | `os.path.basename`, `file_hash`, `os.path.relpath` (장부에 구현의 상대 경로를 기록) | 동작할 것 |
| `cmd_monitor` | 1442 | 로그를 경로로 열어 줄 단위로 읽음 | 동작할 것 |
| `cmd_audit` | 1509, 1521-1526 | 장부, 그리고 장부에 적힌 구현 파일의 존재와 해시 | 구현 파일이 같은 FS 에 남아 있어야 함 |
| `cmd_diff` | 1349 | `os.path.basename` | 동작할 것 |
| `main` | 1567-1598 | 인자 없는 `ap.parse_args()` (1592) 라서 `sys.argv` 를 읽음. 인자 오류면 argparse 가 stderr 에 usage 를 쓰고 `SystemExit(2)` | 프로세스 안에서 부르려면 `sys.argv` 를 바꿔 끼우고 `SystemExit` 를 잡아야 함 (6번 P7) |
| 모든 `cmd_*` | print 87곳 | `sys.stdout` | `redirect_stdout` 으로 가로챌 수 있음 (P1 에서 확인) |
| `__main__` | 1601-1602 | `sys.exit(main())` | import 해서 쓰면 실행되지 않음 |

추가로 확인한 사실:

- `print(` 는 파일 전체에 88곳이고, 87곳이 `cmd_*` 안, 1곳이 `main` 의 `오류:` 줄이다 (1597). 파서, 모델, 탐색, 닫힘 검사에는 print 가 없다.
- `os.environ`, 시간, 네트워크, 스레드, 서브프로세스, `input()` 은 쓰지 않는다. 난수는 `random.Random(args.seed)` 지역 인스턴스다 (1192).
- stdout 인코딩에 의존한다. `PYTHONIOENCODING=ascii python3 goethe.py check place_order.goethe` 는 첫 print 에서 `UnicodeEncodeError: 'ascii' codec can't encode characters` 로 죽는다.
- 작업 디렉터리에 의존한다. 상대 경로 인자는 cwd 기준이다 (`inproc.py p9`: cwd 가 다르면 `FileNotFoundError: ... 'place_order.goethe'`).
- import 부작용은 없다 (`import goethe` 뒤 `sys.path` 변화 0, 출력 없음).
- 쓰는 표준 모듈 (argparse, copy, hashlib, importlib.util, json, os, random, re, sys, collections) 은 Pyodide 의 "제거된 모듈" 목록에 없다 (위 wasm-constraints 문서).
- 도메인이 코드에 박혀 있다. 상태 목록은 엔티티 이름이 `Order` 일 때만 채워진다 (363). 컬렉션은 `orders`, `stocks`, `lines of` 뿐이고 (185-197), 필드도 고정이며 (671-691), 세계 파일은 `stock X: on_hand N` 과 `order o: SKU x N` 만 받는다 (328-332).
  - 실험 (`$S/_exp/newdomain`): `entity Ticket` 으로 쓴 최소 진술은 `IndexError: list index out of range` (goethe.py:652) 로 죽는다.
  - 엔티티 이름만 `Order` 로 바꾸면 2상태 4칸짜리 약 25줄 진술이 `결과: 통과` 한다. `lifecycle Ticket.state` 머리의 엔티티 이름은 읽지 않는다 (493).
- `cmd_test` 의 통과 출력에는 `위임 D1(예약 사건의 순서)은 ...` 이 기능과 무관하게 고정 문구로 들어 있다 (1208).

---

## 2. 명령별로 print 전에 이미 계산되어 있는 구조화된 데이터

공통: `load()` 가 `(vocab, feat, world)` 를 만든다 (591-600). `Model` (623-763), `explore()` 의 `rep` (894-998), `closure()` 의 문자열 목록 (808-874), `exploration_problems()` 의 `(who, msg, tr)` 목록 (1011-1030) 이 재료다.

`rep` 의 키:

- `errors`: `{키 튜플: (설명, 시나리오)}`
- `reached`: `{행 번호: (시나리오, 직전 상태, Res, 주문)}`
- `frontier`: `{행 번호: 넘겨받는 기능}`
- `inv`: `{불변식 번호: 시나리오}`, `wd`: `{정의 이름: (설명, 시나리오)}`
- `edges`, `states`, `truncated`, `max_states`
- `order`: 너비 우선 순서의 상태 목록, `trace`: 상태를 시나리오로 바꾸는 함수

시나리오는 `[(사건, 주문), ...]`, 한 걸음의 결과는 `Res(st, em, row, kind, info)` (615) 다.

| 명령 | 출력 부분 | 나오는 변수 (줄) | 비고 |
|---|---|---|---|
| check | 머리 줄 | `feat.name`, `vocab.name`, `world.name`, `len(world.orders)`, `len(world.stocks)` (1073-1074) | |
| | [1/4] 닫힘 | `problems = closure(...)` (1078), 통과 줄은 `len(vocab.states)`, `len(feat.received)` (1082-1083) | 문자열 목록. 종류 코드와 대상 식별자가 없음 |
| | [2/4] 탐색 | `rep` (1088), `probs` (1093), `rep["frontier"]` (1103) | [1/4] 를 출력한 뒤에 계산함. 여기서 GoetheError 가 나면 부분 출력 뒤 `오류:` 가 됨 (E03) |
| | [3/4] 행별 시나리오 | `rep["reached"][row]` (1109), 문장은 `describe()` (782-796) | 구조는 있고 사람이 읽는 문장은 describe 가 만듦 |
| | [4/4] 예시 | `run_example(model, ex)` 를 출력 루프 안에서 계산 (1115) | |
| | 결과 | `bad` (1075, 1084, 1102, 1116), 통과면 `ledger_record` (1126) | |
| test | 사전 검사 | `closure(...) or exploration_problems(...)` (1160) | 어떤 문제인지 버리고 한 줄만 출력 |
| | 불일치 | `fail(tr, pre, r, o, what)` (1168-1174) | `what` 은 `compare()` 가 만든 문자열 (1147-1153). 구현이 실제로 낸 사건과 상태는 문자열 안에만 있음 |
| | 통과 | `rep["states"]`, `exhaustive`, `cases`, `args.walks`, `args.length` (1206-1207), `ih` (1209) | |
| questions | 첫 줄 | `ms = mutants(...)` (1282): `(target, change, v2, f2)` | 변이 자리 (어느 정의의 몇 번째 부등호, 어느 행의 어느 emit) 가 한국어 문자열 안에만 있음 (1229, 1234) |
| | 세 묶음 | `auto`, `answered`, `open_q` (1284-1303). `open_q` 의 `hit = (tr, a, b, r1, r2, o)` | 첫 줄 뒤 루프에서 GoetheError 가능 (1289, 1272) |
| diff | 동작의 차이 | `hits = distinguish(..., collect_all=True)` (1353) | |
| | 보증의 변화 | `stmt_index(old/new)` (1363): `{번호: (본문, 요구 증거 집합, 딸린 절)}` | 약화, 추가, 강화, 변경의 판정이 print 와 한 루프에 섞여 있음 (1364-1387) |
| | 자체 검사, 충돌, 판정 | `probs`, `probs2` (1393-1394), `conflicts` (1403), `changed` (1350, 1355, 1390) | 새 기능의 어휘와 세계는 버림 (`_, new, _ = load(...)`, 1345) |
| monitor | 전부 | `findings` (문자열 목록, 1427, 1436, 1458, 1474), `n_in`, `n_out`, `deadlines`, `exercised`, `seen`, `unseen` | 출력이 모두 루프 뒤 (1477-)라 이미 "계산 뒤 출력" 모양. 발견이 문자열이고 로그 줄 번호를 세지 않음 |
| audit | 표 | `shash`, `entry`, `stale`, `items`, `void` (1508-1526), `rows` (1530-1533). 행별 `got`, `ok`, `shown` 은 출력 루프 안 (1537-1543) | |
| | 신뢰 목록 | `opq`, `handed`, `ext`, `approved` (1545-1556) | print 사이에서 계산 |

화면에 쓸 만한데 반환되지 않는 것:

- 상태 × 사건 칸 채움 `by_cell` 은 `closure` 의 지역 변수다 (815-823). 같은 정보가 `Model.rows` 에 있다 (645-649).
- 도달 가능한 상태 그래프는 부모 포인터와 간선 수만 남고 간선 목록은 저장하지 않는다 (896, 969, 995).

---

## 3. 명령별 JSON 결과 형태와 최소 리팩터링 범위

### 3.1 제안하는 형태

아래는 시제품이 실제로 내는 형태다. `python3 goethe.py --json <명령>` 을 데모의 9개 호출에 돌려 모두 `json.load` 로 다시 읽히는 것을 확인했다 (check 약 5.4KB, questions 약 3.3KB, audit 약 2.3KB).

```
Step    = [event: string, order: string]            Trace = Step[]
Emit    = [name, order] | [name, order, sku, qty: number]
Outcome = { kind: "transition"|"ignored"|"broken"|"handled"|"impossible"|"no-row"|"guard-error"|"wd",
            order: string, row: string|null, emits: Emit[], info: any,
            from?: string, to?: string, text: string }        // text = describe() 의 문장
Ref     = [kind: "row"|"statement"|"cell"|"observes"|"missing-section"|"lifecycle"|"define"|"world", ident]
Problem = { message: string, ref: Ref, line: number|null, who?: string, trace?: Trace|null }
Base    = { command: string, exit: 0|1|2, error?: { message: string, line: number|null, path: string|null } }

check     = Base & { feature, vocabulary, world: {name, orders: number, stocks: number},
              source: { sections: {[절]: line}, rows: {[행 번호]: line}, statements: {[문장 번호]: line} },
              closure: { states: number, received: number, problems: Problem[] },
              exploration?: { truncated: boolean, states, edges, invariants, within: number,
                              problems: Problem[], frontier: {row, handler}[] },
              rows?: { row, line, trace: Trace, outcome: Outcome }[],
              examples?: { id, line, ok: boolean, trace: Trace, expect: string }[],
              evidence?: { kind: "checked", detail: string, statements: string[] } }
test      = Base & { feature, spec_ok: boolean, impl?: string,
              mismatch?: { trace: Trace, expected: Outcome,
                           actual: { kind: "emits"|"state", emits?: Emit[], order_state?: {}, reserved?: {}, text } },
              states?, exhaustive?, random?, cases?, walks?, length?: number, impl_hash?: string, evidence? }
questions = Base & { feature, mutants: number,
              excluded: { target, change, site, violates: string[], equivalent?: true }[],
              answered: { target, change, site, examples: string[] }[],
              open:     { target, change, site, trace, order, order_lines: [sku, qty][],
                          current: Outcome, mutant: Outcome }[] }
              // site = {kind:"define", name, index, from, to} | {kind:"row", row, line, emit}
diff      = Base & { old, new, behaviour?: { trace, order, before: Outcome, after: Outcome }[],
              guarantees?: { kind: "약화"|"추가"|"강화"|"변경", id, message }[], changed?: boolean,
              self_check?: { closure: Problem[], exploration: Problem[] },
              conflicts?: { id, trace, expect }[] }
monitor   = Base & { feature, log, received: number, emitted: number,
              findings: { kind: "missing-output"|"deadline"|"assumption-broken"|"unexpected-output",
                          message, line: number /* 로그의 줄 */, statement: string|null }[],
              undecided: number, seen?: string[], unseen?: string[] }
audit     = Base & { feature, spec_hash, approval: string, approved, stale: boolean, void: string|null,
              rows: { id, line, requires: string[], ok: boolean, evidence: {[종류]: string} }[], unmet: number,
              trust: { assumptions, opaque, delegated, outside: string[], handed: [row, handler][], external: [id, given][] } }
```

- `?` 가 붙은 단계 키는 그 단계까지 계산이 끝났을 때만 있다. 탐색 중 GoetheError 가 나면 `closure` 와 `error` 만 남는다. 원본 CLI 의 "부분 출력 뒤 `오류:`" 를 이 방식으로 바이트 단위까지 재현했다.
- 아직 문자열로만 남는 것: `message`, `who`, `target`, `change`, `void`. 종류 코드 (다국어화나 종류별 설명 연결에 쓸 것) 는 시제품에 넣지 않았다.
- 시제품에 없는 것 (2번의 "반환되지 않는 것"): 파싱된 진술 자체 (행 목록, 문장 목록), 칸 채움 행렬, 상태 그래프의 간선.

### 3.2 최소 리팩터링의 범위 (시제품으로 잰 실제 줄 수)

방법:

- 각 `cmd_X(args)` 를 `run_X(args) -> dict` (출력 없음) 와 `print_X(res) -> 종료 코드` 로 나눈다.
- `main` 은 `COMMANDS[cmd] = (run, print)` 로 연결한다.
- `run(argv) -> dict` 입구와 `--json` 옵션을 더한다.

`git diff --no-index --numstat` 으로 원본과 시제품을 비교하면 +557 / −287 이다. 함수별 수치는 difflib 으로 구간마다 잰 것이다 (합계 +560 / −290).

| 원본 구간 | 대상 | 원본 줄 | 새 줄 | + | − | 내용 |
|---|---|---|---|---|---|---|
| 1071-1129 | `cmd_check` → `outcome`, `failed`, `print_error`, `located`, `run_check`, `print_check` | 59 | 111 | 95 | 43 | 공용 도우미 4개 포함 |
| 1147-1216 | `compare`, `cmd_test` → `run_test`, `print_test` | 70 | 99 | 70 | 41 | `compare` 가 dict 를 돌려줌 |
| 1221-1235 | `mutants` | 15 | 17 | 4 | 2 | 변이 자리 (site) 를 5번째 원소로 |
| 1278-1319 | `cmd_questions` → `run_questions`, `print_questions` | 42 | 56 | 49 | 35 | |
| 1343-1411 | `cmd_diff` → `guarantee_changes`, `run_diff`, `print_diff` | 69 | 97 | 79 | 51 | 보증 비교를 함수로 뽑음 |
| 1416-1501 | `cmd_monitor` → `run_monitor`, `print_monitor` | 86 | 100 | 41 | 27 | 발견을 dict 로, 로그 줄 번호 추가 |
| 1506-1563 | `cmd_audit` → `run_audit`, `print_audit` | 58 | 72 | 40 | 26 | |
| 1566-1598 | `main` → `arg_parser`, `run`, `main(argv=None)`, `COMMANDS` | 33 | 58 | 29 | 4 | |
| 소계 | 계산과 출력의 분리 | | | 407 | 229 | |
| 26-27 | `GoetheError(line, path)`, `Line(str)`, `Problem(str)`, `Found(tuple)` | 2 | 39 | 38 | 1 | 4번의 자리 정보 |
| 404-421 | `parse_stmts` + `parse_expr` | 18 | 33 | 17 | 2 | |
| 428-436 | `parse_constraint` | 9 | 10 | 4 | 3 | |
| 439-577 | `parse_feature` + `source_map`, `ref_line` | 139 | 166 | 58 | 31 | |
| 808-874 | `closure` (문제 14곳에 ref) | 67 | 74 | 24 | 17 | |
| 1011-1030 | `exploration_problems` | 20 | 25 | 12 | 7 | |
| 소계 | 줄 번호와 자리 정보 | | | 153 | 61 | |

기존 출력과 테스트를 깨지 않는지 (실행 결과):

- `$S/_exp/refactor` 에서 `sh run_demo.sh` 의 출력이 `demo_output.txt` 와 `diff` 로 동일하다.
- 같은 폴더에서 `python3 -m unittest test_goethe` → `Ran 15 tests in 5.269s OK`.
- 잘못된 입력 97종의 출력을 원본과 비교하면 (`robust_cmp.py`) `같음 96, 다름 1` 이다. 다른 1건은 `--json` 이 더해진 argparse usage 줄이다.
- 달라지는 점: Traceback 으로 죽는 36건 중 12건은 원본이 죽기 전에 찍던 부분 출력 (2~31줄) 이 사라진다 (T10, E05, E06, X03, W06, V08, V11, O04, O06, I03, I04, I05). 계산을 다 끝낸 뒤 출력하기 때문이다. demo 와 테스트에는 영향이 없다.

호출부를 그대로 두기 위해 쓴 방법:

- `Problem` 은 `str` 의 하위 클래스이고 `Found` 는 길이 3인 `tuple` 의 하위 클래스다. 그래서 `print(f"  오류  {p}")`, `for who, msg, tr in probs`, `p[0]` (1292) 이 그대로 동작한다.
- `test_goethe.py` 는 goethe.py 를 서브프로세스로 띄워 stdout 의 부분 문자열, 종료 코드, 장부 파일 내용만 본다 (test_goethe.py:30-33, 46-51). 내부 함수 이름에는 묶여 있지 않다.

시제품에 넣지 않은 것 (아래 줄 수는 재지 않은 추정):

- 경로 대신 글자열을 받는 입구 (FS 없이 쓰기): 약 60~90줄. 손댈 곳은 `read_lines` 호출부 4곳 (321, 342, 444, 606), `open` 7곳 (294, 584, 592, 1042, 1048, 1061, 1442), `os.listdir` 1곳 (582), `load_impl` 이다. 1번 표대로 가상 FS 에 파일을 써 두는 방식이면 이 변경 없이도 동작할 것으로 보인다 (미확인).
- 장부 기록 여부를 고르는 선택지: 시제품의 `run_check`, `run_test`, `run_monitor` 는 원본처럼 통과하면 항상 장부에 쓴다.

---

## 4. 소스 위치: 지금 어디까지 보존되고 무엇을 더해야 하는가

현재 상태:

- `read_lines` 는 빈 줄을 포함해 모든 줄을 순서대로 돌려준다 (292-301). 그래서 "목록의 순번 + 1 = 원본 줄 번호"가 성립한다. 주석 (`--` 뒤) 만 자르므로 줄 안의 열 위치도 주석 앞까지는 보존된다.
- 그 번호를 쓰는 호출부가 없다. `parse_world` (321), `parse_vocab` (342), `parse_feature` (444) 모두 `for ln in read_lines(path)` 로 순번을 버린다.
- `parse_feature` 는 절별 버퍼에 `ln.strip()` 한 문자열만 넣는다 (463). 여기서 줄 번호와 들여쓰기 폭 (열 정보) 이 사라진다.
- `parse_stmts` 는 이어지는 줄을 `" "` 로 이어 붙여 한 문자열로 만든다 (420). 문장이 몇 줄에 걸쳤는지, 딸린 절이 어느 줄인지 남지 않는다.
- `parse_vocab` 은 줄을 블록으로 묶으면서 `strip()` 한다 (345-349).
- `tokenize` 는 `m.start()` 를 버리고 (42-55), `Parser.fail` 은 "글 전체 + 토큰 순번"만 메시지에 넣는다 (94). 문자 위치가 없다.
- AST 는 위치 없는 튜플이다. `walk` 는 튜플의 `e[1:]` 을 전부 자식으로 본다 (201-209). 조건 상보성 판정은 튜플 동등 비교다 (843). 그래서 위치를 튜플 안에 넣으면 이 둘이 깨진다. 위치는 옆 표에 두어야 한다.
- `GoetheError` 는 `pass` 뿐인 클래스다 (26-27). 출력 메시지 어디에도 줄 번호가 없다.
- 문제는 문자열 안의 번호로만 대상을 가리킨다: `lifecycle #3`, `가정 A1`, `정의 available`, `빈칸: 상태 S 에서 사건 E`.
- `exploration_problems` 는 `rep["errors"]` 의 키 (`("impossible", 행)`, `("no-row", (상태, 사건))`, `("guard", 상태, 사건)`) 를 버리고 `who = "lifecycle"` 로 뭉갠다 (1016-1021).
- 평가 중 오류 (239, 279, 664, 691) 는 어느 문장을 평가하다 났는지 모른다.

시제품에서 확인한 것 (기능 파일, 줄 단위, +153 / −61):

- 더한 것: 줄 번호를 단 `Line(str)`, 문장과 행과 타이머의 `line` (문장은 `end_line`, `clause_lines` 까지), `GoetheError.line/.path`, `source_map(feat)`, 문제의 `ref` → `line`.
- `check place_order_missing_row.goethe --json` 의 결과:
  - 닫힘의 `빈칸: 상태 Cancelled 에서 사건 PaymentApproved ...` → `ref ["cell", ["Cancelled","PaymentApproved"]]`, `line 18` (lifecycle 머리 줄)
  - `observes 의 송신 사건 RefundRequested ...` → `line 12`
  - 탐색의 `빈칸에 도달` → `line 18`. 행은 `{"row":"1","line":20,...}`, 예시는 `{"id":"E2","line":66,"ok":false,...}`
- 해석 오류의 줄 (`goethe.run(["check", ...])` 을 프로세스 안에서 호출): S01 절 이름 오타 → 4, T01 칸 수 → 22, E01 닫히지 않은 괄호 → 20, E08 within → 51, E09 가정 → 5, X01 trace → 65, S05 policy → 54.

더 필요한 것 (시제품에 없음):

1. 이어 쓴 줄의 귀속. N02 (`i2` 소문자) 와 N04 (`require` 오타) 는 실제로 틀린 줄이 38, 37 인데 문장 시작 줄 35 로 보고된다. 틀린 줄이 앞 문장 본문에 이어 붙기 때문이다 (420). 고치려면 이어 붙일 때 "붙인 글의 오프셋 → (줄, 열)" 조각 표를 남기고 `tokenize` 가 토큰 시작 위치를 보존해야 한다. 표의 조건 칸도 `split("|")` 에서 칸의 시작 열을 남겨야 한다 (502).
2. 평가 중 오류의 귀속. E03 (`어휘에 없는 정의: fits_all`) 과 E04 (`알 수 없는 필드: reservd`) 는 시제품에서도 `line=None` 이다. 탐색 전에 이름, 필드, 정의, 사건, 주문 이름을 정적으로 대조하는 단계가 있어야 문장 번호에 묶인다.
3. 어휘 파일과 세계 파일. V04, O02 는 `line=None, path=None` 이다. `parse_world` 는 `enumerate` 만 더하면 되고, `parse_vocab` 은 블록에 시작 줄을 실어야 한다. `정의 X` 문제는 기능 파일이 아니라 어휘 파일을 가리켜야 하므로 문제에 `path` 가 필요하다.
4. 줄이 없는 문제. 빈칸은 본질상 줄이 없어서 시제품은 lifecycle 머리 줄에 붙였다. 절 누락과 탐색 상한도 줄이 없다 (시제품에서 `line: null`).
5. 변이의 자리. 정의 변이는 지금 `{name, index}` 뿐이다. 열 정보가 생기면 부등호 낱말을 정확히 짚을 수 있다.

---

## 5. 망가진 입력에 대한 견고성 (97종 실행)

실행: `cd $S/_exp && python3 robust.py`. 경우마다 예시 파일을 격리 폴더에 복사해 한 군데만 고친 뒤 `python3 goethe.py <명령>` 을 서브프로세스로 돌렸다. 요약 출력은 `{'TRACEBACK': 36, 'GoetheError': 29, '정상 종료(통과)': 14, '정상 종료(실패 보고)': 12, 'GoetheError(부분 출력 뒤)': 4, 'argparse': 2} 총 97` 이다.

분류의 뜻:

- TB: 파이썬 Traceback 으로 죽음 (종료 코드 1)
- GE: `오류: ...` 한 줄 (종료 코드 2)
- GE*: 앞 단계를 출력한 뒤 `오류:`
- 실패: 정상적인 실패 보고 (1)
- 통과: 종료 코드 0

명령을 적지 않은 행은 모두 `check place_order.goethe` 다.

| ID | 잘못된 입력 | 코드 | 분류 | 핵심 출력 (TB 는 예외 @ goethe.py 줄) |
|---|---|---|---|---|
| F01 | 빈 기능 파일 | 1 | TB | AttributeError 'NoneType' ... 'group' @594 load |
| F02 | 첫 줄 (feature ... uses ...) 누락 | 1 | TB | 같음 @594 |
| F03 | 첫 줄에 uses 없음 | 1 | TB | 같음 @594 |
| F04 | 첫 줄 앞에 주석 한 줄 | 1 | TB | 같음 @594 |
| F05 | 첫 줄 앞에 빈 줄 | 1 | TB | 같음 @594 |
| F06 | 없는 어휘 (uses Nope) | 2 | GE | 어휘 Nope 을(를) 찾지 못했습니다 |
| F07 | 없는 기능 파일 경로 | 1 | TB | FileNotFoundError @592 load |
| F08 | UTF-8 BOM | 2 | GE | 알 수 없는 절: (BOM)feature PlaceOrder ... |
| F09 | CRLF 줄바꿈 | 0 | 통과 | 정상 |
| S01 | 절 이름 오타 (asumes) | 2 | GE | 알 수 없는 절: asumes |
| S02 | 절 이름 뒤 콜론 (always:) | 2 | GE | 알 수 없는 절: always: |
| S03 | 필수 절 (outside) 삭제 | 1 | 실패 | 절 'outside' 이(가) 없습니다. 내용이 없으면 none ... |
| S04 | 첫 절 앞의 들여쓴 줄 | 2 | GE | 절 밖에 있는 줄: ... |
| S05 | policy 에 none 아닌 내용 | 2 | GE | policy 결정표는 아직 지원하지 않습니다 ... |
| S06 | 절 머리를 들여씀 | 2 | GE | lifecycle 안의 알 수 없는 줄: always (앞 절의 내용으로 읽힘) |
| T01 | 표 칸 수 오류 (5칸) | 2 | GE | lifecycle #3: 칸 수가 맞지 않습니다 (5) |
| T02 | 표 칸 수 오류 (2칸) | 1 | TB | IndexError @506 parse_feature |
| T03 | 4칸 행 끝의 `\|` 누락 | 0 | 통과 | 관대하게 받아들임 |
| T04 | 행이 `\|` 로 시작하지 않음 | 2 | GE | lifecycle 안의 알 수 없는 줄: ... |
| T05 | 결과 칸에 모르는 말 (skipped) | 2 | GE | lifecycle #7: 알 수 없는 결과 'skipped' |
| T06 | 행 번호 중복 (#3 이 둘) | 0 | 통과 | 조용히 통과. 둘째 #3 (원래 #5) 에 첫째 #3 의 시나리오 `Cancel(o1)` 가 찍힘 |
| T07 | next 에 어휘에 없는 상태 (Shipped) | 1 | 실패 | 닫힘은 못 잡고 탐색이 `빈칸에 도달: 상태 Shipped ...` 로 보고 |
| T08 | in 에 어휘에 없는 상태 (Drafft) | 1 | 실패 | lifecycle #3: 어휘에 없는 상태 Drafft |
| T09 | lifecycle 머리에 resting 누락 | 1 | 실패 | [L1] 상태 Draft 에서 벗어나게 해 줄 타이머가 ... |
| T10 | 행 번호가 수가 아님 (8a, handled 행) | 1 | TB | ValueError int('8a') @1103 cmd_check |
| E01 | 조건식의 닫히지 않은 괄호 | 2 | GE | 식을 해석하지 못했습니다 (')' 가 필요함): 'all_lines_fit(order', 토큰 3 |
| E02 | 조건식에 모르는 단어 나열 | 2 | GE | ... (해석되지 않은 부분이 남음): 'stock enough', 토큰 1 |
| E03 | 어휘에 없는 정의 호출 | 2 | GE* | [1/4], [2/4] 머리 출력 뒤 `오류: 어휘에 없는 정의: fits_all` |
| E04 | 모르는 필드 (stock.reservd) | 2 | GE* | 알 수 없는 필드: reservd |
| E05 | 타입 불일치 (문자열 at most 수) | 1 | TB | TypeError '>=' str/int @254 ev |
| E06 | count of 의 인자가 수 | 1 | TB | TypeError 'int' not subscriptable @266 ev |
| E07 | 모르는 이름 (ordr.state) | 2 | GE* | 알 수 없는 이름: ordr |
| E08 | within 형식 오류 | 2 | GE | L1: within 문장을 해석하지 못했습니다 |
| E09 | 가정 형식 오류 | 2 | GE | A1: 가정의 형식을 해석하지 못했습니다: '...' |
| E10 | timer 줄 콜론 누락 | 1 | TB | AttributeError @480 parse_feature |
| E11 | `<=` 기호 사용 | 2 | GE | ... (해석되지 않은 부분이 남음): '... stock.reserved <= stock.on_hand', 토큰 9 |
| E12 | 조건 칸이 수 하나 (3) | 1 | 실패 | 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 |
| N01 | 문장 번호 중복 (I1 이 둘) | 0 | 통과 | 조용히 통과 ("불변식 5개") |
| N02 | 문장 번호 소문자 (i2) | 2 | GE | 앞 문장 I1 에 이어 붙어 `해석되지 않은 부분이 남음: '<I1 본문> i2 for every ...'` |
| N03 | 첫 문장에 번호 없음 | 2 | GE | 문장 번호 없이 시작한 줄: ... |
| N04 | 딸린 절 오타 (require) | 2 | GE | `... stock.on_hand require checked', 토큰 14` |
| N05 | impossible since 의 없는 근거 (A9) | 1 | 실패 | lifecycle #10: 근거 A9 이(가) 이 기능에 없습니다 |
| X01 | trace 콜론 누락 | 2 | GE | E1: 예시에는 trace 와 expect 가 필요합니다 |
| X02 | trace 에 괄호 없음 (Submit o1) | 1 | 실패 | 형식 오류가 아니라 `충돌 E1 (시작 상태) ⇒ ...` (빈 trace 로 읽힘) |
| X03 | trace 에 세계에 없는 주문 (o9) | 1 | TB | KeyError 'o9' @727 step |
| X04 | trace 에 없는 사건 (Sumbit) | 1 | 실패 | `충돌 E1 Sumbit(o1) ⇒ ...` (모르는 사건은 조용히 무시) |
| X05 | expect 누락 | 2 | GE | E1: 예시에는 trace 와 expect 가 필요합니다 |
| X06 | expect 에 없는 주문 (o9.state) | 1 | 실패 | `충돌 E1 ...` (`run_example` 이 GoetheError 를 삼킴, 1007) |
| W01 | 들여쓰기를 전부 탭으로 | 0 | 통과 | 정상 |
| W02 | 칸과 낱말 사이를 탭으로 | 0 | 통과 | 정상 |
| W03 | 한글 상태 이름 (초안) | 2 | GE | `(':' 가 필요함): 'for every order in orders in 초안: ...', 토큰 5` (식의 토큰이 ASCII 만 받음, 36) |
| W04 | 한글 사건 이름 (제출), 예시 포함 | 0 | 통과 | 정상. 표와 trace 에서는 한글이 되고, 식 안 (`count of 제출(...)`) 은 W03 과 같은 이유로 안 됨 |
| W05 | 한글 문장 번호 (불3) | 2 | GE | 앞 문장에 이어 붙어 `해석되지 않은 부분이 남음` (번호는 `[A-Z]\d+` 만, 407) |
| W06 | 세계의 주문 이름만 한글 (예시는 o1) | 1 | TB | KeyError 'o1' @727 step |
| W07 | 한글 기능 이름 | 0 | 통과 | 정상 |
| W08 | 전각 공백 들여쓰기 | 0 | 통과 | 정상 |
| W09 | 문장 안의 `--` | 0 | 통과 | 조용히 주석으로 잘림 |
| V01 | 빈 어휘 파일 | 2 | GE | 어휘 Commerce 을(를) 찾지 못했습니다 |
| V02 | 어휘 첫 줄 앞에 주석 | 2 | GE | 같은 메시지 (파일은 있는데 첫 줄이 `vocabulary 이름` 이 아님, 585-586) |
| V03 | define 머리에 괄호 없음 | 1 | TB | AttributeError @376 parse_vocab |
| V04 | event effect 형식 오류 | 2 | GE | 효과를 해석하지 못했습니다: ... |
| V05 | Order.state 의 one of 누락 | 2 | GE | 엉뚱한 곳을 가리킴: `'... orders in AwaitingPayment, Paid where ...', 토큰 21` |
| V06 | define 본문 식 오류 | 2 | GE | (항이 필요함): '... at least', 토큰 18 |
| V07 | entity 에 이름 없음 | 1 | TB | IndexError @356 parse_vocab |
| V08 | 뺄셈 있는 define 에 매개변수 없음 | 1 | TB | IndexError @923 explore |
| V09 | 같은 폴더에 깨진 다른 .goethe | 0 | 통과 | 영향 없음 |
| V10 | 같은 폴더에 CP949 .goethe | 1 | TB | UnicodeDecodeError @585 find_vocab |
| V11 | 자기 자신을 부르는 define | 1 | TB | RecursionError @229 ev |
| O01 | world: on_hand → onhand | 1 | TB | AttributeError @329 parse_world |
| O02 | world 에 모르는 줄 | 2 | GE | 세계 파일을 해석하지 못했습니다: customer c1: vip |
| O03 | world 에 이름 없음 | 1 | TB | IndexError @326 parse_world |
| O04 | 빈 world 파일 | 1 | TB | KeyError 'o1' @727 step (예시가 o1 을 가리킴) |
| O05 | world 파일 없음 | 1 | TB | FileNotFoundError @294 read_lines |
| O06 | 주문이 없는 재고를 가리킴 (Z) | 1 | TB | KeyError 'Z' @688 field |
| O07 | 수량 형식 오류 (A x two) | 0 | 통과 | 조용히 통과 (주문 내용이 빈 목록이 됨, 332) |
| O08 | 주문 0개인 world 로 test | 1 | 실패 | 진술 자체가 check 를 통과하지 못합니다 ... |
| O09 | 주문 6개 world, 기본 상한 | 1 | 실패 | 탐색이 상태 상한 200000개에 걸려 ... (58초 걸림, 아래) |
| I01 | test: 구현에 Service 없음 | 1 | TB | AttributeError module has no attribute 'Service' @1140 |
| I02 | test: 구현에 문법 오류 | 1 | TB | SyntaxError @1139 load_impl |
| I03 | test: handle 이 예외 | 1 | TB | ValueError: boom @1187 cmd_test |
| I04 | test: handle 이 None 반환 | 1 | TB | TypeError 'NoneType' not iterable @1149 compare |
| I05 | test: observe 에 키 누락 | 1 | TB | KeyError 'order_state' @1151 compare |
| I06 | test: 구현 파일 없음 | 1 | TB | FileNotFoundError @1139 |
| I07 | test: 구현이 최상위에서 print | 0 | 통과 | 검사기 출력 맨 앞에 `IMPL LOADED` 가 섞임 |
| I08 | test: 확장자가 .py 가 아님 | 1 | TB | AttributeError 'NoneType' ... 'loader' @1138 |
| M01 | monitor: JSON 아닌 줄 | 1 | TB | JSONDecodeError @1446 |
| M02 | monitor: t 누락 | 1 | TB | KeyError 't' @1447 |
| M03 | monitor: 없는 주문 | 1 | TB | KeyError 'o9' @727 step |
| M04 | monitor: 모르는 사건 | 0 | 통과 | 조용히 `위반은 없지만 증거도 없습니다` |
| M05 | monitor: 로그 파일 없음 | 1 | TB | FileNotFoundError @1442 |
| M06 | monitor: dir 이 모르는 말 (inbound) | 1 | 실패 | 송신으로 취급되어 `진술에 없는 출력 Submit(o1)` |
| M07 | monitor: t 가 문자열 | 1 | TB | TypeError str + int @1467 |
| C01 | 모르는 명령 (chek) | 2 | argparse | usage + invalid choice (stderr) |
| C02 | --max-states many | 2 | argparse | invalid int value: 'many' |
| C03 | audit: 장부가 깨진 JSON | 1 | TB | JSONDecodeError @1043 ledger_load |
| C04 | diff: 새 기능이 uses Nope | 2 | GE | 어휘 Nope 을(를) 찾지 못했습니다 |
| C05 | questions: 어휘에 없는 정의 | 2 | GE* | 첫 줄 출력 뒤 `오류: 어휘에 없는 정의: fits_all` |

읽는 법:

- Traceback 36건이 나는 자리는 약 24곳이다.
  - 정규식 불일치 뒤의 `.group`: 594, 480, 376, 329
  - 목록 색인: 506, 356, 326, 923
  - 이름 조회: 727, 688
  - 식의 타입: 254, 266, 229
  - 파일 없음: 592, 294, 1442, 1139
  - 구현 접점: 1138, 1139, 1140, 1149, 1151, 1187
  - 로그: 1446, 1447, 1467
  - 장부: 1043
- 학습자가 가장 먼저 만날 입력이 Traceback 이다: 빈 편집기 (F01), 첫 줄을 아직 안 쓴 상태 (F02~F05), 세계의 주문 이름 오타 (X03, W06, O04), 재고 이름 오타 (O06).
- 조용히 받아들이거나 엉뚱하게 보고하는 것은 Traceback 보다 눈에 덜 띈다: T06, N01, W09, O07, X02, X04, X06, M04, M06, V02, V05, N02, N04, W05.
- 해석 단계의 GoetheError 는 첫 오류 하나만 보고하고 멈춘다 (예외로 중단, `main` 1596-1598). 여러 오류를 한꺼번에 주지 않는다.
- 탭, CRLF, 전각 공백, 한글 기능 이름과 사건 이름은 문제없다 (F09, W01, W02, W04, W07, W08).

실행 시간과 메모리:

- 주문 6개 world 의 `check` 는 기본 상한 200000 에 닿을 때까지 `58.17 real`, `134479872 maximum resident set size` 다 (O09 폴더에서 `/usr/bin/time -l`).
- 주문 4개 world 는 상태 13,120개로 check `1.89 real`, questions `5.92 real` 이다.
- 예시 (주문 3개) 를 프로세스 안에서 재면: check 126ms, test 858ms (`--walks 0` 이면 363ms), questions 439ms, diff 215ms, monitor 2ms, audit 2ms.
- 탐색에는 중단 수단이 없다 (894-998). `handle` 이 무한 루프인 구현으로 test 하면 5초 제한에 걸릴 때까지 끝나지 않는다.
- Pyodide 에서의 속도는 미확인이다.

---

## 6. 한 프로세스에서 연속 호출할 때의 전역 상태

실행: `cd $S/_exp && python3 inproc.py [p1..p9]`. `goethe` 를 import 하고 `sys.argv` 를 바꿔 가며 `goethe.main()` 을 `redirect_stdout` 안에서 부른다.

goethe 모듈 자체에는 호출 사이에 남는 상태가 없다.

- 모듈 전역은 상수뿐이다: `TOK`, `CMP`, `FLIP` (36-39), `SECTIONS`, `REQUIRED_SECTIONS` (287-289), `Res` (615), `MAX_STATES` (879), `Model.CAP` (624). `global` 문과 캐시가 없다.
- P1: 데모의 9단계를 한 프로세스에서 연속 호출한 출력이 `demo_output.txt` 와 `9/9 단계 동일` 이다.
- P8: 같은 check 를 30회 반복하면 `서로 다른 출력의 수: 1; gc 객체 수 10255 → 10256; 회당 147ms` 다.

`main()` 을 프로세스 안에서 부를 때의 문제 (P7):

- `main()` 은 인자를 받지 않는다 (1566, 1592). `sys.argv` 를 바꿔 끼워야 한다.
- 인자 오류는 `SystemExit(2)` 와 stderr usage 로 나온다 (`모르는 명령: SystemExit(2); stdout=''`).
- GoetheError 가 아닌 예외는 `main()` 밖으로 나온다 (`없는 파일: FileNotFoundError`, `빈 파일: AttributeError`).
- 실행 중 GoetheError 는 `rc=2` 이고, 그 전에 7줄이 이미 stdout 에 나가 있다.

`sys.path` 누적 (P2):

- `load_impl` 이 호출마다 `sys.path.insert(0, 폴더)` 를 하고 빼지 않는다 (1136).
- `test 5회 뒤 sys.path 길이: 8 → 13`, `sys.path[:6] = ['proc/p2', 'proc/p2', 'proc/p2', 'proc/p2', 'proc/p2', 'proc/p1']`.

구현 모듈의 재적재: 직접 지정한 파일은 새로 읽히고, 그 파일이 import 한 모듈은 옛것이 쓰인다.

- `module_from_spec` 은 모듈을 `sys.modules` 에 등록하지 않는다 (P2: `sys.modules 에 goethe_impl_* : []`). 그래서 `--impl` 로 준 파일은 호출마다 다시 실행된다.
- 구현이 `from order_service import ...` 로 가져온 모듈은 `sys.modules['order_service']` 에 남는다.

P3 (`python3 inproc.py p3`, 단독 실행), 요청한 시나리오의 결과:

1. `test --impl order_service_buggy.py` → `불일치 발견 (가장 짧은 반례, 사건 3개) ... Submit(o1) → Cancel(o1) → PaymentApproved(o1) ... 구현이 한 것: emits nothing`
2. `order_service.py` 를 고친 뒤 (Draft 에서 Cancel 하면 Alert 를 내게) 같은 프로세스에서 다시 buggy 를 test → 1과 똑같은 3개짜리 반례가 나온다. 옛 `order_service` 가 쓰였다.
3. 같은 파일을 새 프로세스에서 test → `사건 1개 ... Cancel(o1) ... 구현이 한 것: emits Alert(o1)`
4. 같은 프로세스에서 `--impl order_service.py` 를 직접 주면 → 3과 같은 1개짜리 반례가 나온다. 새 코드가 쓰였다.
5. `importlib.invalidate_caches()` 만으로는 여전히 `새 프로세스와 다름` 이다.
6. `del sys.modules['order_service']` 뒤에는 `새 프로세스와 같음` 이다.

폴더 사이의 오염 (P4):

- 폴더 A 의 buggy 를 test 한 뒤 폴더 B (다르게 고친 `order_service.py`) 의 buggy 를 test 하면 `B 에서 쓰인 order_service 의 실제 경로: proc/p4a/order_service.py` 다. 결과가 새 프로세스와 다르다.
- 전체 실행에서도 같은 일이 났다. P1 이 먼저 돈 뒤의 P3 에서 `sys.modules['order_service'].__file__ = proc/p1/order_service.py` 였다.

바이트코드 캐시 (`pyc_stale.py`):

- 이 기기는 `PYTHONDONTWRITEBYTECODE=1` 이라 기본으로는 문제가 없다 (`8회 중 옛 코드가 쓰인 횟수: 0`).
- 캐시를 켜면 (`env -u PYTHONDONTWRITEBYTECODE PYTHONPYCACHEPREFIX=$S/_exp/pyc`) 문제가 난다. 같은 경로의 구현을 같은 크기로, 같은 초 안에 고쳤을 때 (`>= qty` → `<= qty`) 옛 코드가 쓰인다.
  - mtime 을 같은 초로 고정한 경우: `한 프로세스 rc=0, 새 프로세스 rc=0 (기대 1)`. 새 프로세스에서도 틀린다.
  - mtime 을 건드리지 않고 연달아 쓰고 실행한 경우: `8회 중 옛 코드가 쓰인 횟수: 4` (버그를 넣은 4회 전부).
- Pyodide 의 바이트코드 쓰기 기본값은 미확인이다.

`sys.modules` 미등록의 부작용:

- 구현 파일에 `from __future__ import annotations` 와 `ClassVar` 필드가 있는 `@dataclass` 를 쓰면 `AttributeError: 'NoneType' object has no attribute '__dict__'` (dataclasses.py:660, `sys.modules.get(cls.__module__)`) 로 죽는다 (`$S/_exp/proc/dc`).
- 같은 파일을 `python3 -c "import impl"` 로 가져오면 성공한다.

장부 파일 (P6):

- 위치는 기능 파일 폴더의 `.goethe-evidence.json` 이고 (1036), 키는 파일 경로가 아니라 기능 이름이다 (1054, 1060).
- 이름이 같은 두 파일 (`place_order.goethe`, `draft2.goethe`) 을 차례로 check 하면 한 항목이 덮인다: `spec_hash 9c894fcb6d31 → f1591b363926`. 그 뒤 `audit place_order.goethe` 는 `rc=1`, `주의 장부의 증거는 다른 판의 진술에 대한 것이어서 모두 무효로 처리했습니다` 다.
- 실패한 check 는 장부를 지우지 않는다 (`통과한 check 뒤에 실패한 check → 장부의 checked 항목 수 7`).
- check, test, monitor 는 통과하면 매번 장부를 쓴다 (1126, 1212, 1495). audit 는 앞선 호출이 남긴 파일과 그때의 구현 파일에 의존한다 (1509-1526).

구현 코드와의 공유:

- 구현은 검사기와 같은 인터프리터에서 돈다. stdout (I07), `sys.modules`, cwd 를 공유한다.

---

## 7. 함의

### 웹 엔진으로 쓰기 전에 반드시 해야 하는 변경

1. **출력하지 않고 구조화된 결과를 돌려주는 입구.** 지금은 87개 print 가 유일한 결과물이다 (1, 2번). 시제품 기준으로 `cmd_*` 6개와 `main` 의 분리가 +407 / −229 줄이고, demo 출력과 회귀 테스트 15개는 그대로 통과한다 (3.2). `main()` 이 `sys.argv` 를 읽고 `SystemExit` 를 내는 문제도 이 입구로 함께 없어진다.
2. **어떤 입력에도 Traceback 이 새지 않게.** 97종 중 36종이 Traceback 이고, 빈 편집기가 곧바로 `AttributeError` 다 (F01). 최소한 입구에서 모든 예외를 구조화된 오류로 바꾸고, 가장 흔한 자리부터 메시지를 달아야 한다: 첫 줄 (594), 세계의 줄 형식 (326, 329), 없는 주문과 재고 이름 (727, 688), 식의 타입 (254, 266), 구현 접점 (1138-1151, 1187). 줄 수는 재지 않았다.
3. **구현 적재의 격리.** 한 프로세스를 재사용하면 `order_service.py` 를 고친 뒤 buggy 를 다시 test 해도 옛 코드가 쓰이고 (P3), 폴더 사이에 섞이며 (P4), `sys.path` 가 계속 늘어난다 (P2). 바이트코드 캐시가 켜진 환경에서는 직접 지정한 파일도 옛 코드가 쓰일 수 있다. 호출마다 사용자 폴더에서 온 모듈을 `sys.modules` 에서 지우고 `sys.path` 를 되돌리고 바이트코드를 쓰지 않게 하거나, test 를 매번 새 인터프리터에서 돌려야 한다.
4. **끝나지 않는 실행을 끊을 수단.** 탐색에 중단 지점이 없고 기본 상한이 200000 이다. 네이티브에서도 58초, 134MB 다 (5번). 구현의 무한 루프도 막을 수 없다. 엔진 안에 취소가 없으므로, 밖에서 끊을 수 있는 실행 단위와 웹용의 더 낮은 `--max-states` 기본값이 필요하다.
5. **장부의 수명과 위치.** check 는 통과할 때마다 파일을 쓰고, 이름이 같은 진술끼리 서로 덮으며, audit 는 그 파일에 의존한다 (6번). 예제나 탭마다 폴더를 나눌지, 초기화와 보존을 어떻게 할지 정해지지 않으면 audit 화면이 앞선 실행의 잔재를 보여 준다.
6. **편집기에 줄 표시를 첫 판부터 넣는다면 줄 번호.** 지금은 어떤 출력에도 줄 번호가 없다 (4번). 기능 파일의 줄 단위 보존은 시제품 기준 +153 / −61 줄이다. 줄 표시를 뒤로 미룬다면 이 항목은 아래 목록으로 내려간다.

### 나중에 해도 되는 변경

- 경로 대신 글자열을 받는 입구. 가상 FS 에 파일을 써 두면 지금 코드로도 동작할 것으로 보인다 (미확인). 다만 `find_vocab` 이 폴더의 모든 `.goethe` 를 훑으므로 (V10) 예제마다 폴더를 나누는 편이 안전하다.
- 열 단위 위치, 이어 쓴 줄의 정확한 귀속 (N02, N04), 어휘와 세계 파일의 줄 번호, 평가 중 오류의 문장 귀속 (E03, E04) (4번의 1~3).
- 첫 오류에서 멈추지 않고 여러 오류를 한 번에 보고하기.
- 조용히 받아들이는 입력 막기: 행 번호와 문장 번호의 중복 (T06, N01), `--` 잘림 (W09), 수량 형식 (O07), 예시의 오타가 "충돌"로 나오는 것 (X02, X04, X06), 로그의 모르는 사건과 방향 (M04, M06), 닫힘 검사가 `next` 상태를 보지 않는 것 (T07).
- 메시지의 종류 코드, `who` / `target` / `change` / `void` 의 구조화, 칸 채움 행렬과 상태 그래프 간선의 노출 (2, 3번).
- 식 안의 한글 식별자 (W03, `TOK` 36) 와 한글 문장 번호 (W05, 407).
- 도메인 고정 풀기 (`Order`, `Stock`, `orders`, `stocks`, 세계 형식, test 의 D1 고정 문구). 지금 엔진으로 "프로토타이핑"할 수 있는 것은 주문과 재고 세계 안의 진술뿐이다 (1번의 Ticket 실험).
- 탐색의 진행률 보고와 엔진 안의 취소 지점.
- 구현 모듈을 `sys.modules` 에 등록하지 않아 생기는 dataclass 오류 (6번). 3번 항목을 어떤 방식으로 풀든 함께 정리된다.