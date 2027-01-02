# -*- coding: utf-8 -*-
"""명령의 결과: 명령마다 run_X 가 이 꼴의 사전을 만들고, print_X 가 그것을 사람이 읽는 글로 찍는다.

결과는 JSON 으로 그대로 옮길 수 있는 값(사전, 목록, 글, 수, 참거짓, None)만 담는다. --json 이 찍는 것이 이것이다.

  format       결과 꼴의 판. 꼴을 바꾸면 올린다
  command      명령 이름
  exit         종료 코드. 0 통과, 1 실패, 2 입력을 해석하거나 평가하지 못함,
               3 검사기가 메시지를 달지 못한 예외(goethe.run() 과 --json 에서만. 사람용 출력은 Traceback 이다)
  summary      {"result": "pass" | "fail" | "error", "errors": n, "warnings": n, "notes": n}
  diagnostics  이 실행이 낸 모든 진단(registry.diag 의 사전), 사람용 출력에 나오는 차례대로
  errors       명령을 멈춘 진단들(종료 코드 2, 3). 사람용 출력에서는 '오류: …' 줄이다
  warnings     조용히 받던 입력의 경고(lint). 사람용 출력에서는 맨 앞의 '주의: …' 줄이다
그 밖의 키는 명령마다 다르다. 명령이 도중에 멈추면 멈추기 전까지의 키만 있다.

판의 내력:
  1  C-03 에서 처음 정함
  2  C-20 증거 단위. audit 의 행에 status(met, trusted, unmet)와 trusted 를 더하고, 행의 evidence 에서
     증거가 아니던 "assumed" 를 뺐다. 결과에 taken_on_trust, verified, voids, unbound, approval_stale,
     approval_record 를 더했다. 다른 명령의 꼴은 1 과 같다
  3  C-20 비교 단위. questions 의 변이 항목(excluded, answered, open, indistinguishable)에 operator 를 더하고,
     원본과 구별되지 않는 변이를 excluded(by 가 None 이던 항목)에서 indistinguishable 로 옮겼다. 탐색을 일찍
     멈추고 기각한 변이에는 partial 이 있다. 결과에 indistinguishable 과 inactive(statement-inactive 진단의
     목록)를 더했다. diff 의 결과에 weakened(약화된 문장 번호의 목록)를 더했다. 다른 명령의 꼴은 2 와 같다
     C-20 발견 13 에서 키는 더하지 않고 판을 그대로 두었다. diff 의 self_check 에 이전 진술의 문제도 들고(어느 쪽인지는
     location.file), 동작을 견주지 못하면 behaviour 가 None 이다(behaviour-uncompared 진단)
     PR #45 의 구멍 셋을 고칠 때도 키는 더하지 않았다. diff 의 guarantees 에 표의 글(ending-changed), 기능의 머리와
     observes 의 목록(clause-changed 의 id feature, observes), 예시(statement-added/removed/changed, clause-changed 의
     expect)가 들고, self_check 에 이전 범위를 탐색하지 못한 것(old-world-unexplored)이 든다
  4  C-37 사(1단계의 전환). 1단계가 더한 결과의 모양을 모아 올렸다. audit 의 reliance(explored, bounds,
     scope_edges, inputs[{event, name, type, values, opened, read}], states, branches[{rows, pair}], limits, since,
     walk_edges, log_edges), check 와 questions 의 시나리오 걸음의 셋째(받은 사건의 값 {이름: 값}), questions 의
     as_sites(항목마다 mutated), test 의 scope_edges, monitor 의 beyond_bound. 옛 꼴은 이제 읽지 않으므로 reliance 와
     그 키, test 의 scope_edges, monitor 의 beyond_bound 는 늘 있다(없거나 0 이면 [] 와 0. walk_edges 는 다시 만든
     tested 증거가 없으면 None. 예전에는 새 꼴에만 있거나 값이 있을 때만 있었다). 그 밖의 것은 있을 때만 있다:
     inputs 의 read 는 표가 읽는 값일 때(값은 참), branches 의 pair 는 결정 199의 짝일 때, 시나리오 걸음의 셋째는 받은
     사건이 값을 실을 때, questions 의 as_sites 는 단위를 바꿔 붙인 식이 있을 때(결정 170). questions 와 diff 의 결과에
     scope_edges(범위의 끝에서 끊은 걸음의 수)를, monitor 의 결과에 unopened_values(범위가 열지 않은 받은 값의 수)를
     더했다. C-44 가 판을 올리지 않고 더한 questions 의 conflicts(원본에서 어긋나는 예시가 있을 때만 있음)도 이 판에 든다
     C-52 가 판을 올리지 않고 audit 의 reliance 에 unreached_cells([{row, cells[{state, event}]}]. 행이 묶는 칸 가운데
     탐색이 닿지 않은 칸. 그런 칸이 있을 때만 있음, 결정 254. reactions 표의 칸은 state 가 null)를 더했다
     C-54 다 가 판을 올리지 않고 audit 의 reliance 의 branches 에 by 를 더했다. 한 칸의 조건 행이 둘 이상이고 구문 짝(G 와
     not G, 결정 199의 두 짝)이 아닐 때만 있고 값은 'explored'다(탐색이 도달한 값마다 정확히 한 갈래가 성립하는지 봄, 결정 259)
     C-54 마 가 판을 올리지 않고 더한 것. 기능의 결과는 예전 키 그대로이고, 있을 때만 있는 키만 늘었다: audit 의 reliance 의
     branches 에 whole({gap, overlap{input, rows}}. 선언된 전체에서 본 겹침과 빈틈)과 calls 에 since(부른 단위가 다른 단위의
     명제를 인용한 근거), questions 의 open 의 항목에 merged(같은 경계를 옮겨 한 질문으로 묶은 변이의 수. 그 target 은 묶은
     것들의 이름). 함수와 결정표를 받은 questions, test, diff, audit 의 결과에는 feature 대신 unit({kind, name})이
     있다. questions 는 edges(경계마다 범위에 있는 값과 없는 값, 질문을 만들었는지인 asked), test 는 mismatch(어긋난 입력
     하나)를 두고, diff 의 behaviour 는 갈래의 짝마다이고, audit 의 reliance 는 inputs, refusals, whole, since, cited, edges,
     calls 다. 두 명령을 더했다: expand 의 entries(행이나 갈래마다의 펼친 꼴), fmt 의 text(새 글)와
     changes([{line, before, after}])
     C-54 바 가 판을 올리지 않고 더한 것. 기능의 audit 의 reliance 에 impossible([{row, since[{id, text}]}]. impossible 행마다
     근거로 든 문장. 그런 행이 있을 때만 있음)과 edges([{row, cond, expr, values, missing}]. 표의 조건에 바로 적은 경계마다
     탐색이 닿은 양쪽 값과 닿지 않은 값. 그런 경계가 있을 때만 있고, 다시 만든 checked 증거가 없으면 None)를 더했다. branches 의
     whole 은 선언된 전체에서 겹침과 빈틈이 없을 때도 있고(gap 과 overlap 이 None), 남은 값을 짝인 impossible 행이 맡으면 그
     안에 ending 이 있다. 기능의 diff 의 guarantees 에 부른 단위의 파일이 바뀐 것(called-changed)이 든다
     C-60 이 판을 올리지 않고 함수와 결정표의 결과를 기능의 것에 맞췄다(결정 316). check 의 evidence 가 None 이 아니라
     기능의 것과 같은 꼴이고(명제가 없으면 statements 가 빈 목록), test 에 evidence 가 있다. audit 에 stale, void, voids,
     verified, unbound, approval_stale, approval_record 가 있고, 행의 evidence 에 다시 만든 tested 의 글도 든다
     C-61 이 판을 올리지 않고 더한 것(평가 반복 16바퀴). 기능의 audit 의 calls 에 approval(부른 단위의 승인 줄)과 edges(그
     단위의 열거가 닿지 않는 경계. 이 범위에서 열거하지 못하면 None 이고 까닭인 unexamined 가 values, limit, check 가운데 하나). 기능의
     questions 는 원본이 check 를 통과하지 못하면 mutants 대신 refusal(spec-not-checked)과 problems(check 의 오류)를 둔다
     C-63 이 판을 올리지 않고 더한 것(평가 반복 17바퀴). 기능의 test 의 skipped([{kind, exhaustive, random}]. 진술이 구현의
     동작을 정하지 않아 견주지 않은 걸음의 갈래와 수. 갈래 handled 의 alerts 는 넘긴 칸에 닿은 사건 가운데
     if broken 의 경보가 걸린 것. 그런 걸음과 사건이 있을 때만 있음. C-64 부터 alerts 가 있으면 그 경보만 따로 견준 수
     alerts_compared 와, 구현이 그 앞의 넘긴 걸음에서 멈춰 견주지 못한 수 alerts_blocked, drop 이 있는 가정의 것이라
     견주지 않고 monitor 가 보는 사건 alerts_dropped 가 함께 있음. cases 에는 들지 않음). 진단의 message 는 사람용 출력에 찍히는 글과 같게, 짝 없는 대리 문자를 \\ud800 처럼 적는다(params 는
     원래 값)
     C-64 가 판을 올리지 않고 더한 것. 기능의 expand 와 audit 의 reliance 의 unwritten({changes, zero[{field, instances,
     every}]}. 적지 않아도 정해지는 것: 그대로인 (changes) 필드들과, 범위에 적지 않아 0 에서 시작하는 필드와 그 개체. every 는 그
     엔티티의 개체 모두가 적지 않았는가. (changes) 필드가 있을 때만 있음, 결정 337)
     C-66 이 판을 올리지 않고 더한 것(평가 반복 18바퀴). 기능의 questions 에 unfinished([{target, change, operator, asked}].
     상태 상한에 걸려 탐색을 끝내지 못한 변이. asked 는 갈리는 시나리오를 찾아 물었는가)와 unjudged(그 가운데 원본과 다른지도
     기각하는 문장도 모르는 변이의 수), open 의 항목에 recordable(답을 예시로 남길 수 없으면 false)과 note(그 까닭과 할 일).
     모두 있을 때만 있음
     C-78 이 판을 올리지 않고 더한 것(평가 반복 21바퀴). 기능의 test 의 unseen([필드의 이름]. state 줄에 없고 구현이 돌려주지 않아 견주지
     않은 필드. 있을 때만 있음, 결정 427)
     C-79 가 판을 올리지 않고 더한 것(평가 반복 22바퀴). 기능의 audit 의 unseen(다시 돌린 test 의 unseen 과 같은 꼴. 있을 때만 있음,
     결정 430). audit 의 trust 의 assumptions 에는 타이머의 번호도 든다
     C-80 이 판을 올리지 않고 더한 것. 새 진단 코드 둘(diff 의 state-field-removed 와 state-field-added)과, 진단의 params 의 새 값
     (row-form 의 part 둘, 타이머를 깬 assumption-broken 의 form)
     C-81 이 판을 올리지 않고 더한 것(평가 반복 23바퀴). 함수와 결정표의 questions 에 as_sites(기능의 것과 같은 꼴. as 가 있을 때만 있음,
     결정 437)와, open 의 항목의 recordable, note(지금 진술이 받지 않는 입력을 묻는 질문). 진단의 params 의 새 값(effect-syntax 의
     form blank, unknown-subject 의 table 과 form not-one-of). 진단 코드 no-lifecycle-field 는 없어졌다(missing-section 이 맡음)
     C-82 가 판을 올리지 않고 더한 것. 기능의 audit 의 trust 의 timers(그 assumptions 가운데 타이머의 번호. 있을 때만 있음, 결정 443)와,
     진단의 params 의 새 값(observes-empty 의 form 넷과 events, 경보를 판정한 log-no-row 와 log-impossible-row 의 whose)
     C-83 이 판을 올리지 않고 더한 것(평가 반복 24바퀴). 받는 사건이 없는 기능의 test 의 no_evidence(새 진단 코드 test-no-evidence.
     그때만 있고 evidence 는 None, states 와 cases 따위는 없음, 결정 444). 타이머가 있는 기능의 위반이 없는 monitor 의 timers({exercised,
     unexercised}. 증거로 세지 않음, 결정 446). 함수의 questions 의 open 의 항목에서 변이가 받지 않는 입력을 묻는 것의 note(recordable 은
     없음, 결정 447). 진단의 params 의 새 값(received-undeclared 의 form none, log-no-evidence 의 form 둘과 timers)
     C-84 가 판을 올리지 않고 더한 것. 견준 것이 0건인 기능의 test 의 no_evidence(evidence 는 None. 걸음이 있었으면 states, cases(0),
     skipped 따위는 전처럼 있음, 결정 448). 진단의 params 의 새 값(test-no-evidence 의 form 셋과 where, count, world, subject)
     C-85 가 판을 올리지 않고 더한 것(평가 반복 25바퀴). check 의 새 진단 코드 statement-uncompared(reason). 그 문장은 evidence 의 statements 에
     들지 않고, exploration 의 invariants 와 always 의 statements 는 전처럼 적힌 수다(결정 450). 진단의
     params 의 새 값(evidence-unmet 의 form uncompared 와 reason, unknown-ending 과 requires-blank 의 form glued, define-reads 의
     form inline-value. 결정 451)
     C-86 이 판을 올리지 않고 더한 것. statement-uncompared 가 within 의 기한과 test 의 결과에도 있고, 그 params 에 kind(남기지 않은 증거의 종류)와
     form(broken, broken-input. 있을 때만)이 늘었다. 그 문장은 evidence 의 statements 에 들지 않는다. exploration 의 within 은 전처럼 적힌 수다.
     위반이 없지만 증거도 없는 monitor 의 unexercised 에, 기한은 되었지만 견주지 않은 문장이 든다(예전에는 빈 목록). 진단의 params 의 새
     값(statement-unexercised 의 form uncompared 와 reason, log-no-evidence 의 form uncompared 와 timers-uncompared, evidence-unmet 의 by 와
     form broken. 결정 452). define-result 의 form
     enum-value, enum-values 와 text, values, got(결정 453)
    C-87 이 판을 올리지 않고 더한 것. test 의 새 진단 코드 statement-unheld(kind, form 과 reason, examples. 기능이면 trace 도)와 evidence-unmet 의 form
    unheld. C-86 이 statement-uncompared 와 evidence-unmet 의 form 에 둔 broken, broken-input 은 여기로 옮겼다(그 사이에 낸 판은 없음). 그
    문장은 evidence 의 statements 에 들지 않는다(결정 454)
    C-88 이 판을 올리지 않고 더한 것. 함수와 결정표의 check 의 새 진단 코드 statement-unheld-example(examples). 그 명제는 전처럼 evidence 의
    statements 에 든다. form 이 input-only 이면 열거한 입력에서 견주지 않은 것이라 들지 않고 kind 와 reason 이 있다. statement-uncompared 와
    evidence-unmet 의 form 에 input-only(예시의 입력에서만 견준 명제)가 늘었다(결정 455). evidence-unmet 의 form uncompared-unheld(check 는 견주지
    않고 test 는 성립하지 않는 것을 봄)와 uncompared-apart(두 명령이 막힌 곳이 다름. other 와 other_reason 이 뒤의 명령의 것)도 늘었다(결정 456)
    C-94 가 판을 올리지 않고 더한 것(평가 반복 32바퀴). monitor 의 skipped([{kind, steps, outputs}]. kind 는 handled 하나다. 넘긴 칸에 닿은
    걸음과 그 뒤의 견주지 않은 출력의 수. 그 걸음에서 견준 if broken 의 경보가 있으면 그 수 alerts_compared 도. 그런 걸음이 있을 때만 있음,
    결정 461). 기능의 audit 의 reliance 의 since 의 how 의 새 값 not-reached(탐색이 그 행에 닿지 않음)와 not-computed(그 값을 셈한 적이
    없음), branches 의 by 의 새 값 not-reached(탐색이 그 칸에 닿지 않음. 이때는 조건 행이 하나인 칸에도 있음), limits 의 uncomputed(도달한
    값에서 보지 못한 정의와 필드의 글. 그런 것이 있을 때만 있고 reached 와 fields 에서 빠짐), calls 의 since 의 how 의 새 값
    not-computed(범위가 연 입력 가운데 그 갈래에 맞는 것이 없음, 결정 462)
    C-95 가 판을 올리지 않고 더한 것(평가 반복 33바퀴). 함수와 결정표의 check 의 places 의 how 의 새 값 not-computed(열거한 입력 가운데 그 값을 낸
    것이 없음. 예전에는 inputs 가 0 인 explored 였다, 결정 464). log-syntax 의 why 의 새 값 handed(monitor 가 넘긴 칸 뒤의 출력의 효과를 수에
    반영하지 못함, 결정 465)
    C-96 이 판을 올리지 않고 더한 것(평가 반복 34바퀴). 로그를 읽다가 멈춘 monitor(종료 코드 2)의 findings(멈추기 전까지 본 위반. 있을 때만 있음)와
    audit 의 voids 의 새 진단 코드 monitored-stopped(params 의 log 와 reason, 결정 466). monitor 의 skipped 의 kind 의 새 값 unreceived(이 기능이 받지 않는 사건의 수와 그 뒤의
    견주지 않은 출력의 수. 그런 출력이 있을 때만 있음)와 log-syntax 의 why 의 새 값 unreceived(그 출력의 효과를 수에 반영하지 못함, 결정 467)
    C-99 가 판을 올리지 않고 더한 것(평가 반복 37바퀴). monitor 의 skipped 의 kind 의 새 값 unemitted(이 기능의 emitted 에 없는 출력의 수 outputs. steps 는
    없고, 그런 출력이 있을 때만 있음. 그런 출력은 handled 와 unreceived 의 outputs 에서 빠짐)와 log-syntax 의 why 의 새 값 unemitted(그 출력의 효과를 수에
    반영하지 못함), log-unknown-event 의 form 의 새 값 sent(어휘에도 emitted 에도 없는 출력. 이름마다 한 번, 결정 473). file-unreadable 과 tested-void 의 not-file(보통 파일이 아님)
    C-100 이 판을 올리지 않고 더한 것(평가 반복 38바퀴). saturated 의 form 의 새 값 invariant-uncompared(탐색이 한 번도 견주지 않은 불변식이 실제 횟수로는
    깨짐. 예전에는 invariant 였다). monitor 의 skipped 의 kind 의 새 값 opaque(진술이 따로 요구한 것보다 더 나온 opaque 가정의 if broken 의 경보의 수 outputs 와
    그것을 적은 가정의 번호 statements. steps 는 없고, 그런 출력이 있을 때만 있음. 그런 출력은 handled 와 unreceived 의 outputs 에서 빠짐, 결정 474)
    C-101 이 판을 올리지 않고 더한 것(평가 반복 39바퀴). 위반이 없는 monitor 의 opaque([가정의 번호]. 지켜졌는지 기계가 알 수 없는 가정. 있을 때만 있음).
    no-exit 의 form(no-timer 와 no-within. 타이머와 within 문장 가운데 하나만 없는 때)
    C-105 가 판을 올리지 않고 더한 것(평가 반복 44~49바퀴). deadline-missed 의 params 의 unsent(기한이 끝날 때까지 나오지 않아 횟수에 넣지 않은 출력의
    글. 그런 것이 있을 때만 있음, 결정 481). 기능의 diff 의 guarantees 의 새 진단 코드 sent-order-changed(event, before, after, 결정 483).
    기능의 diff 의 conflicts 의 params 의 form 의 새 값 unconfirmed(이전 예시를 새 진술에서 다시 돌리지 못함)와, 그 까닭인 detail(결정 484)
    C-106 이 판을 올리지 않고 더한 것. 기능의 check, questions, diff 의 자체 검사의 example-conflict 의 params 의 form 의 새 값 unanswered(진술이 답하지 않는
    걸음이 있어 그 예시를 확인하지 못함)와, 그 까닭인 detail(결정 486). 값이 정해지지 않는 걸음도 이 충돌이라 주의 example-step-skipped 는 더 나오지 않는다.
    기능의 questions 의 open 의 항목에서 지금 진술이 답하지 않는 걸음을 묻는 것의 recordable(false)과 note(있을 때만 있음, 결정 486의 5).
    예시만 어긋나 구현을 돌리지 않은 test 의 conflicts(어긋난 예시의 진단들. 그때만 있음, 결정 487). audit 의 tested-void 의 reason 의 새 글(진술이 check 를
    통과하지 못해 구현을 다시 대조하지 않음). log-syntax 의 params 의 why 의 새 값 item-or-name(인스턴스의 이름도 항목의 사전도 아님, 결정 488).
    assumption-form 의 params 의 form 의 새 값 same-line(if broken 을 가정과 같은 줄에 적음)과 opaque-same-line(opaque 가정의 글에 if broken: 을
    적음, 결정 493), 그 글인 broken
goethe.run() 의 인자 오류에는 command 가 None 이고 usage(argparse 가 표준 오류에 찍었을 글)가, --help 에는 help(도움말)가 있다.
"""
FORMAT = 4


def new(command):
    return {"format": FORMAT, "command": command, "exit": None, "summary": None,
            "diagnostics": [], "errors": [], "warnings": []}


def add(res, d):
    """진단 d 를 결과에 더하고 d 를 돌려준다."""
    res["diagnostics"].append(d)
    return d


def warn(res, ws):
    """경고들을 결과에 더한다."""
    for w in ws:
        res["warnings"].append(add(res, w))


def finish(res, code):
    res["exit"] = code
    counts = {s: 0 for s in ("error", "warning", "note")}
    for d in res["diagnostics"]:
        counts[d["severity"]] += 1
    res["summary"] = {"result": {0: "pass", 1: "fail"}.get(code, "error"),
                      "errors": counts["error"], "warnings": counts["warning"], "notes": counts["note"]}
    return res


def failed(res, err):
    """GoetheError 로 멈춘 결과. 이미 모은 부분은 그대로 두고 멈춘 진단을 더한다."""
    for d in err.diagnostics:
        res["errors"].append(add(res, d.to_dict()))
    return finish(res, 2)


def place(d):
    """사람용 출력의 '오류: …', '주의: …' 줄에서 라벨 뒤에 붙는 자리. --json 의 location 과 같은 값이다.

    자리에 파일이 있으면 '<파일>:<줄>: '(줄을 모르면 '<파일>: ')이다. 명령줄의 인자 오류(kind 가 usage)는
    파일 안의 자리가 아니므로 붙이지 않는다(발견 13).
    """
    loc = d.get("location") or {}
    if not loc.get("file") or d.get("kind") == "usage":
        return ""
    return f"{loc['file']}:{loc['line']}: " if loc.get("line") is not None else f"{loc['file']}: "


def print_warnings(res):
    for d in res["warnings"]:
        print(f"주의: {place(d)}{d['message']}")
    if res["warnings"]:
        print()


def print_errors(res):
    for d in res["errors"]:
        print(f"오류: {place(d)}{d['message']}")
