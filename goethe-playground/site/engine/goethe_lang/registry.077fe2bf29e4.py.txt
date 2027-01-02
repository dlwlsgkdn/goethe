# -*- coding: utf-8 -*-
"""진단 레지스트리: 검사기가 사람과 AI에게 알리는 모든 것(오류, 주의, 참고, 발견)을 한곳에 등록한다.

진단 하나는 안정된 코드 하나다. 코드는 한 번 정하면 바꾸거나 다른 뜻으로 다시 쓰지 않는다.
코드마다 심각도, 사람용 출력의 라벨, 존댓말 한국어 문안 틀(영어 틀은 비워 둘 수 있다)이 있고,
docs/guide-ai.md §8 표의 행(GUIDE)에 묶여 그 행의 뜻, 할 일(허용되는 수리), 금지되는 수리,
사람에게 물어야 하는지를 함께 갖는다. §8 의 표와 금지 목록은 tools/diagnostics_table.py 가 여기서 생성한다.

검사 모듈은 문안을 직접 쓰지 않고 diag(코드, …)나 GoetheError(코드, …)로 진단을 만든다.
사람용 출력과 --json 은 같은 진단에서 나온다.

아래는 모듈마다 구역을 나눈다. 진단을 더하는 작업은 자기 모듈의 구역에만 더한다(작업 문서 §5.3).
"""
import re


# ───────────────────────── 틀 ─────────────────────────

SEVERITIES = ("error", "warning", "note")
ASK = ("always", "conditional", "never")   # 사람에게 묻는가: 늘 / 할 일에 적힌 경우에 / 묻지 않음
LOCATION_KEYS = ("file", "role", "line", "section", "row", "statement")

FORBIDDEN = {}   # 금지되는 수리: 아이디 → 문장. guide-ai.md §8 의 금지 목록이다.
GUIDE = {}       # §8 표의 행: 아이디 → Guide
ENTRIES = {}     # 코드 → Entry
ZONES = []       # 구역의 순서


def forbidden(fid, text):
    FORBIDDEN[fid] = text


class Guide:
    """§8 표의 한 행. result 는 표의 '결과' 칸(출력에서 찾을 글), allowed 의 문장들을 이으면 '할 일'이다."""

    def __init__(self, gid, result, meaning, allowed, forbid=(), ask="never"):
        assert ask in ASK, ask
        for f in forbid:
            assert f in FORBIDDEN, f
        self.id, self.result, self.meaning = gid, result, meaning
        self.allowed, self.forbidden, self.ask = list(allowed), list(forbid), ask
        self.codes = []

    @property
    def action(self):
        return " ".join(self.allowed)


def guide(gid, result, meaning, allowed, forbid=(), ask="never"):
    assert gid not in GUIDE, gid
    GUIDE[gid] = Guide(gid, result, meaning, allowed, forbid, ask)


class Entry:
    """코드 하나. kind 는 명령을 멈추는 오류의 갈래다: syntax, eval, limit, usage(종료 코드 2), internal(종료 코드 3).

    label 은 사람용 출력에서 그 진단의 줄머리에 붙는 낱말이다(없으면 None).
    parts 는 문안 안에 끼워 넣는 조각의 틀이다(예: 식 해석 오류의 이유).
    forms 는 값 form 으로 고르는 다른 문안의 틀이다. form 을 주지 않은 진단은 text 를 쓰므로, 예전의 문안과 값은 그대로다
    (C-48: 포화된 횟수를 읽은 불변식의 위반, 횟수끼리 더하거나 견주는 비교의 주의).
    shape 는 진단의 값에서 문안에만 쓰는 값을 지어 내는 함수다. 그 값은 --json 의 params 에 싣지 않으므로 키는 그대로다
    (평가 반복 15바퀴의 오류 2, C-59: 조건이 정확히 하나만 성립하지 않는 칸과 행).
    """

    def __init__(self, zone, code, severity, label, text, gid, kind=None, en=None, parts=None, forms=None, shape=None):
        assert severity in SEVERITIES, severity
        assert gid in GUIDE, gid
        self.zone, self.code, self.severity, self.label = zone, code, severity, label
        self.text, self.en, self.kind, self.parts = text, en, kind, dict(parts or {})
        self.forms = dict(forms or {})
        self.shape = shape
        self.guide = GUIDE[gid]

    def guide_at(self, role):
        """그 코드의 할 일과 금지. role 은 진단의 자리의 role 이다. 기능의 글을 고치라는 안내(form, expr)는 자리가 어휘나 범위이면
        맞지 않는다. 사람이 확정한 파일이므로 world-field 처럼 사람에게 묻고 고치지 않게 한다(평가 반복 18바퀴의 오류 5, C-66.
        예전에는 어휘에서 난 expr-syntax 도 ask_human 이 never 였다)."""
        return GUIDE["human-file"] if self.guide.id in ("form", "expr") and role in ("vocabulary", "world") else self.guide

    def template(self, params):
        """값 params 에 맞는 문안의 틀. form 이 있으면 forms 의 그 틀이고, 없으면 text 다."""
        form = params.get("form")
        return self.text if form is None else self.forms[form]


_zone = None


def zone(name):
    global _zone
    assert name not in ZONES, name
    ZONES.append(name)
    _zone = name


def entry(code, severity, label, text, gid, kind=None, en=None, parts=None, forms=None, shape=None):
    assert code not in ENTRIES, code
    e = Entry(_zone, code, severity, label, text, gid, kind, en, parts, forms, shape)
    ENTRIES[code] = e
    GUIDE[gid].codes.append(code)


def lookup(code):
    """등록된 코드의 Entry. 등록되지 않은 코드면 KeyError 다. 레지스트리를 거치지 않는 진단은 없다."""
    return ENTRIES[code]


def part(code, piece, **params):
    """코드 code 의 조각 틀 piece 를 채운 글."""
    return ENTRIES[code].parts[piece].format(**params)


def clean(text):
    """표준 출력에도 JSON 에도 같은 글자로 적을 수 있는 글. 짝 없는 대리 문자(\\ud800)는 UTF-8 이 아니라 그 이스케이프로 적는다."""
    return text.encode("utf-8", "backslashreplace").decode("utf-8")


class Diagnostic:
    """진단 하나. at 은 자리(LOCATION_KEYS), who 는 사람용 출력의 [ ] 안에 보이는 문장 이름,
    trace 는 시나리오의 사건열 [(사건, 주문), …] 이다. 나머지 키워드는 문안 틀을 채우는 값이다."""

    def __init__(self, code, at=None, who=None, trace=None, **params):
        self.entry = lookup(code)
        self.code, self.params = code, params
        self.at = {k: None for k in LOCATION_KEYS}
        self.at.update(at or {})
        unknown = set(self.at) - set(LOCATION_KEYS)
        assert not unknown, unknown
        self.who, self.trace = who, trace
        shown = dict(params, **self.entry.shape(params)) if self.entry.shape else params    # 문안에만 쓰는 값(C-59)
        # 틀에 없는 값이 빠지면 여기서 KeyError. message 는 사람용 출력에 찍히는 글 그대로다(C-63). 원래 값은 params 에 있다
        self.message = clean(self.entry.template(params).format(**shown))

    @property
    def guide(self):
        """그 진단의 할 일과 금지(Entry.guide_at). 자리는 나중에 채워지므로(GoetheError.locate) 쓸 때 본다."""
        return self.entry.guide_at(self.at["role"])

    def to_dict(self):
        from .ir import trace_json      # 받은 사건의 값을 싣는 걸음(C-37 라)
        e, g = self.entry, self.guide
        return {
            "code": self.code, "severity": e.severity, "label": e.label, "kind": e.kind,
            "message": self.message, "who": self.who, "location": dict(self.at),
            "trace": None if self.trace is None else trace_json(self.trace),
            "params": jsonable(self.params),
            "repairs": {"allowed": [with_guide(x) for x in g.allowed],
                        "forbidden": [{"id": f, "text": with_guide(FORBIDDEN[f])} for f in g.forbidden]},
            "ask_human": g.ask,
        }


def with_guide(text):
    """할 일과 금지의 글 text 의 맨 절 번호에 문서 이름을 붙인 글. 이 글들은 guide-ai.md 의 표와 같은 글이라 그 문서의 절을 번호로만
    가리킨다. --json 은 문서 밖에서 읽히므로 이름을 붙인다(C-72, 평가 반복 19바퀴의 오류 12)."""
    return re.sub(r"(?<![\d.])(\d+절)", r"docs/guide-ai.md \1", text)


def diag(code, at=None, who=None, trace=None, **params):
    return Diagnostic(code, at, who, trace, **params).to_dict()


def jsonable(v):
    if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
        return repr(v)          # JSON 에는 NaN 과 무한대가 없다
    if isinstance(v, dict):
        return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        items = sorted(v) if isinstance(v, set) else v
        return [jsonable(x) for x in items]
    return v


# ───────────────────────── 금지되는 수리 (guide-ai.md §8) ─────────────────────────

forbidden("weaken-invariant", "깨지는 불변식을 지우거나 조건을 느슨하게 고친다.")
forbidden("lower-requires", "`requires`를 낮춘다.")
# 22-2 의 답(사용자가 2026-12-29 에 정함, 결정 433): state 줄의 필드는 test 가 꼭 견주는 보증이다(결정 427, 429)
forbidden("drop-state", "`observes`의 `state` 줄에서 필드를 빼서 통과시킨다.")
forbidden("fill-unknown-cell", "답을 모르는 칸을 `ignored`나 `impossible`로 채운다.")
forbidden("opaque-assumption", "고정된 꼴로 쓸 수 있는 가정을 `opaque`로 쓴다.")
forbidden("move-out", "판정할 수 있는 요구를 `delegated`나 `outside`로 옮긴다.")
forbidden("edit-examples", "사람이 답한 예시를 고치거나 지운다.")
forbidden("edit-human-files", "사람이 문장마다 확정하지 않은 글로 어휘 파일이나 범위 파일을 고치거나, `approved:` 줄을 승인으로 바꾼다(2절).")


# ───────────────────────── §8 표의 행 ─────────────────────────
# 앞의 열한 행은 레지스트리를 만들기 전의 §8 표 그대로다. 그 뒤의 행은 C-03 에서 더했다.

guide("empty-cell", "`빈칸: 상태 S 에서 사건 E`", "표에 행이 없다.",
      ["행을 추가한다.", "동작을 요청에서 알 수 없으면 질문에 올린다."],
      ["fill-unknown-cell"], "conditional")
# C-54 다(결정 259): 구문 짝만 받던 guard-pair("조건 확인 필요")를 없앴다. 겹침과 빈틈은 탐색이 도달한 값마다 본다
guide("guard", "`조건이 정확히 하나만 성립해야`", "같은 칸(상태와 사건의 짝)의 조건이 탐색이 도달한 값에서 겹치거나 빈다.",
      ["함께 나온 시나리오의 값에서 조건이 정확히 하나만 성립하도록 조건을 고친다.",
       # C-50(평가 반복 9바퀴의 오류 1): 포화(Model.CAP)로 멈춘 횟수를 읽은 판정은 실제 횟수로는 다를 수 있다
       "오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 조건을 고치지 말고 9절의 보고에 적는다."],
      ["fill-unknown-cell"])
guide("impossible", "`impossible 이라고 했지만 도달할 수 있습니다`", "불가능하다는 주장이 틀렸다.",
      ["함께 나온 시나리오를 보고 실제 동작을 행으로 쓴다."], ["fill-unknown-cell"])
UNDEFINED = ("오류 줄이 `조건의 값이 정해지지 않습니다`라고 하면 표를 고치기 전에 함께 적힌 까닭의 나눗셈이나 부름을 고친다(나누는 수가 0 이 되지 "
             "않게 하거나, 그 `since`의 근거가 참이 되게 한다). 그 식이 어휘에 있으면 사람에게 알린다.")
guide("invariant", "`불변식이 깨집니다`", "표와 불변식이 어긋난다.",
      ["시나리오를 보고 어느 쪽이 사람의 의도인지 판단해 그쪽에 맞춘다.", "판단할 수 없으면 묻는다.",
       # C-48(평가 반복 7바퀴의 오류 1): 포화(Model.CAP)로 멈춘 횟수를 읽은 위반은 실제 횟수로는 참일 수 있다
       "오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 참인 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다.",
       # C-76(평가 반복 20바퀴의 오류 4): 값이 정해지지 않은 조건도 깨진 것이다. 고칠 것은 표가 아니라 그 식이다
       UNDEFINED],
      ["weaken-invariant"], "conditional")
# C-52(결정 254): 일부 칸에만 닿은 행의 주의(unreached-cells)도 이 줄이다. C-55(결정 267): 넘긴 행은 모든 칸일 수도 있다
guide("vacuous", "`공허함: 이 행에 도달하는 시나리오가 없습니다`, `… 에는 탐색이 닿지 않았습니다`, `한 번도 견주지 않아 …`",
      "쓰이지 않는 행이다. 주의 줄은 행의 일부 칸(`handled by`로 넘긴 행은 모든 칸일 수도 있음)에 탐색이 닿지 않은 것이거나, 볼 것이 없거나 "
      "`whenever`의 조건이 늘 거짓이거나 기점 사건이 일어나지 않아 `always`나 `within`의 문장을 한 번도 견주지 않은 것이다. 그 문장에는 그 명령의 "
      "증거(`check`는 `checked`, `test`는 `tested`)가 남지 않는다.",
      ["조건이 틀렸으면 고친다.", "범위가 좁아서라면 범위의 확장을 사람에게 제안한다.",
       # C-50(평가 반복 9바퀴의 오류 1): 상한 없이 더 걸으면 닿는 행이다
       "오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 행을 지우지 말고 9절의 보고에 적는다.",
       # C-52(10-1의 답 (나), 결정 254): 일부 칸에만 닿은 행의 주의
       "주의 줄이 `… 에는 탐색이 닿지 않았습니다`이면 행을 고치지 말고 9절 보고의 \"검사가 닿지 않는 곳\"에 그 칸을 적는다.",
       # C-85(결정 450)
       "주의 줄이 `한 번도 견주지 않아 …`이면 같은 곳에 그 문장을 적는다. 증거를 얻으려고 문장이나 `requires`를 고치지 않는다."],
      ["edit-human-files"], "conditional")
# C-102(결정 478): check 의 주의. 가정이나 타이머가 서로를 막아 아무 일도 일어나지 않은 탐색
guide("never-received", "`받는 사건 … 은(는) 탐색의 어느 상태에서도 오지 못했습니다`", "그 사건의 칸이 모두 `impossible`이고, 가정이나 타이머가 범위의 어느 상태에서도 "
      "그 사건을 허락하지 않는다. 판정은 그대로다.",
      ["적힌 가정이나 타이머가 서로를 막는지 본다. 막으면 어느 것이 틀렸는지 사람에게 묻는다.", "일부러 막은 것이면 9절의 보고에 적는다."],
      ["fill-unknown-cell"], "conditional")
# C-87(결정 454). C-86 은 탐색이 견주지 않은 문장의 것(walks-only, input-only)을 위의 행에 두었다. C-88(결정 455): check 의 주의
guide("unheld", "`성립하지 않는 상태에 닿아 … 증거를 기록하지 않습니다`, `예시 E1 의 입력에서 성립하지 않아 …` (test), `예시 E1 의 입력에서는 성립하지 않습니다` "
      "(check)",
      "구현은 진술과 맞지만, `test`의 무작위 실행이 지난 상태나 예시의 입력에서 그 문장이 성립하지 않는다. 그 문장에는 `tested`가 남지 않는다. `check`는 "
      "사건의 횟수를 상한에서 멈춰 세고 범위가 연 입력으로만 판정하므로 통과할 수 있다. 함수와 결정표의 `check`는 범위가 열지 않은 예시의 입력에서 "
      "성립하지 않는 명제를 알리기만 한다. 판정과 `checked`는 그대로다.",
      ["문장과 표(함수는 갈래) 가운데 어느 쪽이 틀렸는지 확인하고 9절의 보고에 적는다."], ["weaken-invariant", "lower-requires"], "conditional")
guide("timer", "`타이머가 걸려 있지 않습니다`", "머물 수 없는 상태에서 빠져나갈 길이 없다.",
      ["타이머와 그 사건의 행을 확인한다. 걸린 타이머가 보내는 상태가 머무는 상태가 아니라는 글이면 그 사건의 행의 next와 "
       "`resting:`을 확인하고, 그 상태에 머물 수 있는지는 사람에게 묻는다.",
       # C-50(평가 반복 9바퀴의 오류 2): 기한의 조건이 포화된 횟수를 읽은 위반은 실제 횟수로는 성립할 수 있다
       "기한의 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 타이머를 더하거나 참인 기한을 지우거나 약하게 고치지 "
       "말고 9절의 보고에 적는다.",
       UNDEFINED], ["move-out"])
guide("negative", "`… 의 한계 … 밖입니다`, `0 으로 나눕니다`", "어휘의 `define`이나 효과, 행의 식의 값이 정해지지 않는다.",
      ["표가 그 양을 음수로 만들지 않게 고치거나 근거가 되는 불변식을 쓴다.",
       # C-52(평가 반복 10바퀴의 오류 4): 행이 포화된 횟수를 읽어 난 값의 오류는 실제 횟수로는 값이 정해질 수 있다
       "오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 표와 불변식을 고치지 말고 9절의 보고에 적는다."], ["weaken-invariant"])
guide("conflict", "`충돌 E1`", "사람이 이전에 답한 예시와 어긋난다.",
      ["멈추고 사람에게 묻는다.", "예시를 고치지 않는다.",
       "충돌 줄이 `expect 의 값이 정해지지 않습니다`나 `확인하지 못합니다`라고 하면 함께 적힌 까닭(나눗셈, 한계 밖의 값, 맞는 행이 없거나 둘인 걸음, 새 진술이 받지 않는 사건, "
       "새 선언과 맞지 않는 이름이나 값)을 알린다."], ["edit-examples"], "always")
guide("mismatch", "`불일치 발견` (test)", "구현이 진술과 다르다.",
      ["구현을 고친다.", "진술이 틀렸다고 판단되면 멈추고 사람에게 묻는다.",
       # C-50(평가 반복 9바퀴의 오류 1): 진술이 요구하는 것이 포화된 횟수를 읽었다. C-51(결정 250)부터 전수 대조에서만 난다
       "불일치 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 구현을 진술에 맞추지 말고 사람에게 알린다."],
      ["weaken-invariant", "lower-requires", "drop-state"], "conditional")
guide("unmet", "`미달` (audit)", "요구한 증거가 없다.",
      ["해당 명령을 실행해 증거를 쌓는다.",
       # C-85(결정 450)
       "`한 번도 견주지 않습니다`이면 다시 실행해도 채워지지 않으므로 `공허함` 행의 할 일을 따른다."], ["lower-requires"])
guide("expr", "`식을 해석하지 못했습니다`", "문법 오류.",
      ["5절의 문법으로 고쳐 쓴다."], ["weaken-invariant"])

guide("form", "`… 해석하지 못했습니다`, `칸 수가 맞지 않습니다`, `알 수 없는 절` 따위",
      "기능 파일이 4절의 형식을 따르지 않는다.",
      ["오류가 가리키는 줄을 4절의 형식으로 고친다."], ["weaken-invariant"])
guide("human-file", "`세계 파일을 해석하지 못했습니다`, `효과를 해석하지 못했습니다`, `어휘 … 을(를) 찾지 못했습니다`, `쓰이지 않는 정의 …`",
      "사람이 확정한 어휘나 범위 파일을 읽지 못한다.",
      ["확정받지 않은 글로 어휘와 범위 파일을 고치지 않는다.",
       "오류가 가리키는 파일과 줄을 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절)."],
      ["edit-human-files"], "always")
guide("policy", "`policy 절은 더 쓰지 않습니다`", "없앤 절을 썼다.",
      ["`policy` 절을 지운다. `none`만 적은 절도 지운다.",
       "입력에서 결과를 정하는 표가 필요하면 결정표 파일(`decision`)로 적는다(4절)."])
guide("names", "`알 수 없는 이름`, `어휘에 없는 정의`, `알 수 없는 필드`, `횟수를 추적하지 않는 사건`",
      "식이 어휘와 범위에 없는 것을 가리킨다.",
      ["어휘와 범위에 있는 이름으로 고친다.", "필요한 정의가 어휘에 없으면 그 정의의 초안을 보고서에 적어 확정을 받는다(2절)."],
      ["edit-human-files"], "conditional")
guide("limit", "`탐색이 상태 상한 … 에 걸려 끝나지 않았습니다`, `… 은(는) 탐색이 셀 수 있는 수 … 을(를) 넘습니다`",
      "탐색이 끝나지 않아 통과의 근거가 없다(`mutant-unfinished`는 그 변이를 진술이 기각하는지만 모른다). 가정이나 타이머의 "
      "`at most <n> in total`에 탐색이 셀 수 있는 것보다 큰 수를 적어도 그렇다.",
      ["상태 상한에 걸렸다는 글이면 `--max-states`를 늘려 다시 실행한다.", "범위를 줄여야 하면 사람에게 제안한다.",
       "`at most`의 수가 크다는 글이면 그 수를 스스로 줄이지 말고 사람에게 묻는다."],
      ["edit-human-files"], "conditional")
guide("section", "`절 '…' 이(가) 없습니다`", "있어야 하는 절이 빠졌다.",
      ["절을 더한다.", "내용이 없으면 `none`이라고 적는다(`observes`는 `state : none`). `lifecycle`이 없다는 글이면 `none`이 아니라 표를 "
       "더한다. 상태를 다루면 `lifecycle <엔티티>.<필드>`, 이름 붙은 상태가 없으면 `reactions <엔티티>`다."], ["move-out"])
guide("references", "`어휘에 없는 상태`, `observes 에 없는 …`, `근거 … 이(가) 이 기능에 없습니다`, `내보내는 행이 없습니다`",
      "표, `observes`, 문장 번호가 서로 맞지 않는다.",
      ["이름의 오타를 고치거나 `observes`에 사건을 더한다.", "근거로 든 번호를 실제 문장의 번호로 고친다.",
       # C-50의 독립 검토: 칸의 빈 항목과 빈 칸(평가 반복 9바퀴의 오류 5)에는 고칠 이름이 없다
       "칸의 빈 항목이나 빈 칸이면 쉼표를 지우거나 칸을 채운다."])
# C-54 다(결정 259, 263): 조건으로 나눈 행은 짝이 아니어도 되고, 조건 행과 한 칸에 둘 수 있는 끝은 impossible since 행 하나다
guide("overlap", "`겹침: … 에 행이 여럿입니다`", "한 칸(상태와 사건의 짝)에 결과가 다른 행이 여럿이다.",
      ["그 칸의 행을 하나로 합친다.", "조건으로 나눌 때는 when 칸에 겹치지 않고 모두 덮는 조건을 쓴다.",
       "생애 주기 표와 `reactions` 표에서 조건 행과 한 칸에 둘 수 있는 끝은 근거가 있는 `impossible since <근거>` 행 하나다."],
      ["fill-unknown-cell"])
guide("if-broken", "`깨졌을 때의 동작(if broken)이 없습니다`", "가정이나 타이머가 깨졌을 때의 동작이 없다.",
      ["`if broken` 절을 쓴다.", "동작을 요청에서 알 수 없으면 질문에 올린다."],
      ["opaque-assumption"], "conditional")
guide("no-exit", "`머물 수 있다고 선언하지 않은 상태 …`", "머물 수 없는 상태에 타이머나 기한이 없다. 둘 다 있어야 한다. "
      # C-102(결정 477)
      "`기다리는 기한이 없습니다`는 `within` 문장이 있어도 그 상태에서는 모두 아직 시작되지 않았거나 이미 성립했다는 뜻이다.",
      ["그 상태를 `resting`에 넣을지, 타이머와 `within` 문장이 필요한지 판단해 고친다.", "판단할 수 없으면 묻는다."],
      ["move-out"], "conditional")
guide("sub-basis", "`뺄셈에 since 근거가 없습니다`, `정의 …: 근거 … 이(가) 없습니다`, `… since 근거가 없습니다`, "
      "`since guard …`, `부른 … 의 담는 자리와 근거가 확인되지 않습니다`",
      "어휘의 뺄셈이나 새 꼴의 담는 자리와 나눗셈이 기댈 근거가 없다.",
      ["어휘가 근거로 가리킨 문장을 이 기능에 쓴다.",
       "어휘에 `since`가 없으면 확정받지 않은 글로 어휘를 고치지 않고 사람에게 알린다.",
       "고칠 문장은 초안으로 내어 확정을 받는다(2절).",
       # C-57(13-3 의 답 (가), 결정 280): 부른 함수나 결정표의 담는 자리와 근거가 확인되지 않음(callee-basis)
       "부른 함수나 결정표의 근거가 확인되지 않으면 부르는 쪽이 아니라 그 파일을 고쳐 그 파일의 check 가 통과하게 한다.",
       # C-60(결정 313 의 2): 인용한 다른 단위의 명제가 없거나, 그 식이 부르지 않거나, 넘긴 인자에서 거짓임
       "인용한 함수나 결정표의 명제가 없거나 거짓이면 인용의 단위와 번호를 고치거나 넘기는 인자에서 참인 명제를 든다.",
       # C-61(평가 반복 16바퀴의 오류 10): callee-basis 의 꼴 unopened 는 그 파일이 아니라 부르는 쪽의 범위의 탓이다
       "오류가 `이 범위가 그 입력을 열지 않습니다`이면 그 파일을 고치지 않고, 그 입력 타입의 `values` 줄을 초안으로 내어 "
       "사람의 확정을 받는다(2절)."],
      ["edit-human-files"], "conditional")
guide("handed-off", "`… 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다` (참고)",
      "다른 기능에 넘긴 칸이라 이 탐색이 따라가지 않았다.",
      ["9절 보고의 \"검사가 닿지 않는 곳\"에 넘긴 칸으로 적는다."])
guide("unused-vocabulary", "`… 쓰지 않는 선언 …` (check 의 참고)",
      "어휘의 그 선언을 이 기능과 범위가 쓰지 않는다. 지워도 이 검사의 답은 그대로다.",
      ["다른 기능이 쓰는 선언이면 그대로 둔다. 판정과 종료 코드는 그대로다.",
       "쓰려던 선언이면 기능에서 그 이름을 빠뜨리거나 틀리게 적은 곳을 고친다.",
       "어느 기능도 쓰지 않으면 사람에게 알린다(2절)."],
      ["edit-human-files"], "conditional")
guide("spec-not-checked", "`진술 자체가 check 를 통과하지 못합니다` (test, questions)",
      "진술이 check를 통과하지 못해 구현과 대조하지 않았다(test). 변이를 만들지 않았다(questions).",
      ["check를 실행해 진술을 먼저 고친다.", "`충돌` 줄이 함께 나오면 그 행을 따른다."])
guide("question", "`사람이 답해야 하는 질문` (questions)", "진술과 예시가 배제하지 못한 변이다.",
      ["질문을 시나리오와 함께 그대로 사람에게 보고한다.", "답을 짐작해 예시로 적지 않는다."],
      ["edit-examples"], "always")
guide("weakened", "`약화` (diff)", "보증이 약해졌다. diff 는 종료 코드 1로 끝난다.",
      ["의도한 변경이 아니면 되돌린다.", "의도한 변경이면 이유와 함께 사람에게 보고한다."],
      ["lower-requires", "weaken-invariant", "edit-examples", "move-out", "drop-state"], "always")
guide("changed", "`강화`, `추가`, `변경`, 동작의 차이 (diff)", "진술이 허용하는 동작이나 보증이 달라졌다.",
      ["달라진 것을 사람에게 보고하고 다시 승인을 받는다."], ["edit-human-files"], "always")
guide("approval-reset", "`참고  approved: 줄이 바뀌었습니다` (diff)",
      "진술을 고치며 `approved:` 줄을 `unapproved`로 되돌렸다. diff 의 판정에 세지 않는다.",
      ["사람에게 승인을 요청한다."], ["edit-human-files"], "always")
guide("unexplored", "`새 진술을 이전 범위 … 에서 탐색하지 못했습니다` (diff)",
      "어휘와 범위가 함께 바뀌어, 범위를 줄여 실패를 감추지 않았는지 diff 가 볼 수 없다. diff 는 종료 코드 1로 끝난다.",
      ["어휘를 바꾼 변경과 범위를 바꾼 변경을 나눠 diff 를 따로 돌린다.",
       "나눌 수 없으면(필드 이름을 바꾼 경우 따위) 새 범위가 이전 범위의 개체를 모두 담는지 사람에게 확인을 받는다."],
      ["edit-human-files"], "always")
# C-50 이 더한 포화의 문장(발견 줄이 '포화된 횟수 … 을(를) 읽은 판정'이면 함께 보고)은 C-51 에서 걷었다. monitor 는 횟수를
# 상한 없이 세어 걸으므로(9-1의 답 (가), 결정 250) 그 알림이 나지 않는다
guide("observed", "`발견` (monitor)", "운영 로그의 동작이 진술과 어긋난다.",
      ["로그의 사건과 진술 가운데 어느 쪽이 틀렸는지 사람에게 보고한다.",
       "발견 줄이 `조건의 값이 정해지지 않습니다`라고 하면 함께 적힌 까닭의 나눗셈을 고쳐야 한다고 보고에 적는다."],
      ["weaken-invariant", "move-out"], "always")
guide("unexercised", "`참고` (monitor), `증거도 없습니다`", "로그가 그 문장을 시험하지 못했다. 기한이 되었어도 `whenever`의 조건이 거짓이거나 "
      "볼 것이 없어 견주지 않은 기한도 그렇다.",
      ["그 문장을 시험하는 사건이 든 로그로 다시 실행한다.", "그런 로그가 없으면 증거가 없다고 보고한다."])
guide("nothing-to-send", "`시험할 것이 없습니다` (test)",
      "구현과 견준 것이 없다. 기능이 받는 사건이 없거나, 이 범위의 걸음이 모두 `handled by`로 넘긴 칸에 닿거나, 범위에 대상의 인스턴스가 없다.",
      ["받는 사건이 있어야 하는 기능이면 `received` 줄과 표의 행을 더한다.",
       "이 기능이 스스로 할 일을 `handled by`로 넘겼으면 그 행을 고친다.",
       "대상의 인스턴스가 든 범위가 있으면 그 범위로 다시 실행한다.",
       "어느 것도 아니면 `test`로 남길 증거가 없다고 보고한다. `tested`를 요구한 문장은 audit 에서 미달로 남는다."],
      ["lower-requires", "fill-unknown-cell", "edit-human-files"])
guide("void", "`주의` (audit): 증거를 무효로 처리함", "진술이나 구현이 증거를 쌓은 뒤에 바뀌었다.",
      ["check, test, monitor를 다시 실행해 증거를 쌓는다."], ["lower-requires"])
guide("unapproved", "`승인되지 않은 진술입니다` (audit)", "사람이 아직 승인하지 않았다.",
      ["사람에게 승인을 요청한다."], ["edit-human-files"], "always")
guide("not-found", "`… 파일 … 을(를) 찾지 못했습니다`, `… 파일 … 을(를) 읽지 못했습니다`, `파일 … 을(를) 열어 읽을 수 없습니다`",
      "명령에 준 파일이 없거나, 있어도 보통 파일이 아니거나(폴더, 파이프, 장치) 열어 읽을 수 없다(읽을 권한 따위).",
      # C-48(평가 반복 7바퀴의 오류 5): 열지 못하는 파일(file-unreadable)도 이 행이다. 보통 파일이 아닌 것의 글은 C-98(결정 471)부터 따로다
      ["파일 이름과 경로를 고쳐 다시 실행한다.", "파이프나 장치로 준 것이면 파일로 저장해 그 경로로 다시 실행한다.", "읽을 권한이 없는 파일이면 권한을 바꾸지 말고 사람에게 알린다."],
      # C-48 의 독립 검토: 사람에게 알리는 경우가 할 일에 있으므로 묻기는 conditional 이다(다른 행과 같은 꼴)
      [], "conditional")
# C-52의 독립 검토: unknown-stock 의 entity 꼴(범위 … 의 Batch b2 이(가) 범위에 없는 Shelf C …)의 글도 이 행이다
guide("world-ref", "`범위 … 에 없는 주문`, `없는 재고`", "예시나 로그, 범위의 필드가 범위에 없는 개체를 가리킨다. `… 이(가) 그 이름으로 찾습니다`로 "
      "끝나는 글은 식이 그 필드로 찾는다는 뜻이다.",
      ["예시라면 사람에게 알린다.", "범위의 줄이면 그 이름의 개체가 범위에 없다고 사람에게 알린다.", "확정받지 않은 글로 범위 파일을 고치지 않는다."], ["edit-examples", "edit-human-files"], "always")
# C-75: unknown-instance 는 식의 조회에서만 난다. 예전에는 위의 행에 있어, 식을 고칠 일인데 예시를 두고 사람에게 알리라고만 했다
guide("lookup", "`범위에 없는 <엔티티>`, `<엔티티> of …: … 은(는) …`", "식의 `<엔티티> of` 뒤에 적은 것이 범위에 있는 그 엔티티의 이름이 아니다.",
      ["어떻게 적을지 말하는 글이면 그 꼴로 고친다.", "그 이름의 개체가 범위에 있어야 하면 사람에게 알린다.", "확정받지 않은 글로 범위 파일을 고치지 않는다."],
      ["edit-examples", "edit-human-files"], "conditional")
guide("log", "`로그 … 번째 줄을 해석하지 못했습니다`, `증거 장부 … 을(를) 읽지 못했습니다`, `증거 장부 … 에 쓰지 못했습니다`",
      "로그나 증거 장부가 정해진 꼴이 아니거나, 장부에 쓸 수 없다.",
      # 1단계의 사(PR #174가 넘긴 것): 로그는 기록 형식 2판이다(제안 문서 5절)
      ["로그는 줄마다 v(2), seq, t, dir, event, args 가 있는 기록 형식 2판의 JSON 으로 만든다. args 에는 사건의 엔티티 "
       "인자와 값을 이름으로 모두 싣는다.",
       # C-48 의 독립 검토: 장부에 쓰지 못한 것(ledger-write)의 할 일도 이 행에 적는다
       "장부가 깨졌거나 장부에 쓰지 못했으면 사람에게 알린다. 장부는 도구가 쓰므로 손으로 고치지 않고, 쓸 권한도 바꾸지 않는다."],
      [], "conditional")
guide("silent", "`주의:` (조용히 받던 입력)", "검사기가 읽기는 했지만 쓴 사람의 뜻과 다르게 읽었을 수 있다.",
      ["주의가 가리키는 줄을 고친다.", "예시에 걸린 주의는 고치지 않고 사람에게 알린다.",
       "어휘와 범위에 걸린 주의는 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절)."],
      ["edit-examples", "edit-human-files"], "conditional")
# 아래 두 행은 C-21 에서 더했다. 같은 인터프리터에서 부르는 goethe.run() 이 내는 결과다(cli 구역).
guide("usage", "`명령의 인자가 맞지 않습니다`", "명령줄의 인자가 명령의 꼴과 맞지 않는다.",
      ["`python3 goethe.py <명령> --help`의 꼴대로 인자를 고쳐 다시 실행한다."])
guide("internal", "`검사기가 이 입력을 처리하다가 멈췄습니다` (종료 코드 3)",
      "검사기가 아직 메시지를 달지 못한 자리에서 멈췄다. 입력이 틀렸을 수도, 검사기의 결함일 수도 있다.",
      ["마지막으로 고친 곳을 되돌려 어느 줄이 원인인지 좁힌다.",
       "검사기를 통과시키려고 진술의 뜻을 바꾸지 않는다. 원인을 모르면 진단의 예외 이름과 함께 사람에게 알린다."],
      ["weaken-invariant", "edit-human-files"], "conditional")
# C-20 모델 단위(평가 보고서 v0.1.0 의 발견 8과 13): 시험되지 않은 기한, 탐색 중의 카운터 포화
guide("within-vacuous", "`공허함: 기점 사건 … 이(가) 탐색에서 한 번도 일어나지 않아`", "기한이 시험되지 않았다.",
      ["기점 사건이나 조건이 틀렸으면 고친다.", "범위가 좁아서라면 범위의 확장을 사람에게 제안한다."],
      ["edit-human-files"], "conditional")
guide("saturated", "`… 포화` (check)",
      "탐색이 사건의 횟수를 상한에서 멈춰 셌다. 상한 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가한다. "
      "그래서 횟수끼리 더하거나 견주는 문장은 거짓 위반이 날 수 있다. 횟수를 필드와 견주는 문장과 횟수를 읽어 값을 정하는 "
      "`does`, `emits` 칸도 실제와 다를 수 있고, 담는 자리의 한계 확인과 불변식이 포화된 횟수를 읽은 거짓 통과는, 실제 횟수로 "
      "한계를 넘거나 불변식이 깨지는 시나리오를 찾으면 그 시나리오와 함께 알린다. 횟수를 `is one of`의 수들과 견주는 문장은 거짓 통과가 날 수 있다.",
      ["9절 보고의 \"검사가 닿지 않는 곳\"에 포화된 사건으로 적는다.",
       "상한 너머의 횟수가 뜻을 가르는 문장이면 지우거나 약하게 고치지 말고 사람에게 알린다."], ["weaken-invariant"], "conditional")
# 1단계의 사(PR #169가 넘긴 것, 평가 반복 2바퀴의 발견 12): 범위의 끝은 포화의 행에서 떼어 제 행을 둔다. bound 안에서
# 닿지 못한 행과 기한(결정 156의 (나))도 이 행이다
guide("scope-edge", "`범위의 끝`, `bound 안에서 닿지 못했습니다` (check, questions, diff)",
      "탐색이 범위의 `bound`로 줄인 한계를 넘는 갱신에서 끊겼다. 그 너머의 상태와 공허함은 확인하지 않았다.",
      ["9절 보고의 \"검사가 닿지 않는 곳\"에 범위의 끝으로 적는다.",
       "bound 너머가 뜻을 가르는 문장이면 사람에게 알린다. bound는 사람이 정한다."],
      ["weaken-invariant", "edit-human-files"], "conditional")


# C-20 비교 단위(평가 보고서 v0.1.0 의 발견 1, 6, 7, 12): 비활성 문장, 구현을 따로 돌리지 못함
guide("inactive", "`변이를 하나도 기각하지 못한 문장` (questions)",
      "그 문장이 이 범위의 어떤 변이도 기각하지 않았다. 지키는 것이 없거나, 변이가 그 문장이 지키는 곳을 건드리지 않는다.",
      ["9절 보고의 \"검사가 닿지 않는 곳\"에 비활성 문장으로 적는다.",
       "문장이 표를 다시 적은 것이면(6절) 지키는 양이나 한계로 고쳐 쓴다. 지우지 않는다."],
      ["weaken-invariant"])
guide("impl-run", "`구현 … 을(를) 불러오지 못했습니다`, `별도 프로세스`, `시간 제한` (test)",
      "구현을 별도 프로세스에서 불러오거나 돌리지 못했다.",
      ["구현 파일이 `Service` 클래스를 두는지, 불러올 때 예외를 내거나 끝나지 않는지 확인해 고친다.",
       "검사기를 부르거나 고치는 코드를 구현에 두지 않는다."], ["edit-human-files"])


# C-05(결정 62): design.md §6 의 세 구문을 쓸 수 없는 자리에 씀
guide("construct-place", "`… 에 쓸 수 없습니다. 쓸 수 있는 자리는`",
      "`whenever`, `exactly when`, `between … inclusive`를 쓸 수 없는 자리에 썼다.",
      ["`always` 문장, `within` 문장의 조건, `expect`로 옮기거나 그 자리에서 쓸 수 있는 식으로 고쳐 쓴다(5절).",
       "`when` 칸이면 그 구문 없이 쓴 조건으로 고친다.",
       "어휘의 정의나 사건의 효과에 쓰였으면 확정받지 않은 글로 어휘를 고치지 않고 사람에게 알린다.",
       "고칠 문장은 초안으로 내어 확정을 받는다(2절)."],
      ["weaken-invariant", "edit-human-files"], "conditional")


# ───────────────────────── 구역: syntax (파일을 읽는 단계) ─────────────────────────

zone("syntax")
entry("world-syntax", "error", "오류", "세계 파일을 해석하지 못했습니다: {text}", "human-file", "syntax",
      # 콜론이 빠진 인스턴스 줄(평가 반복 8바퀴의 오류 11, C-49). 예전에는 까닭 없이 위의 글뿐이었다
      forms={"colon": "세계 파일을 해석하지 못했습니다: {text} (인스턴스 줄은 '<엔티티> <이름>:' 뒤에 필드를 적습니다. "
                      "필드가 없어도 콜론은 적습니다: '{fix}')",
             # 목록 필드가 있는 엔티티의 인스턴스 줄(평가 반복 17바퀴의 오류 9, C-63). 예전에는 까닭 없이 위의 글뿐이었다
             "item": "세계 파일을 해석하지 못했습니다: {text} ('{item}' 을(를) 읽지 못했습니다. 콜론 뒤에는 항목을 쉼표로 이어 "
                     "적습니다. 항목은 '<필드> <값>' 이거나 목록 {field} 의 '<이름> x <수>' 이고, 목록의 이름은 적지 않습니다)",
             # 결정 361의 5(C-66). 예전에는 이름 뒤의 글을 말없이 버렸다
             "trailing": "세계 파일을 해석하지 못했습니다: {text} (world 줄에는 이름만 적습니다. {name} 뒤의 글 {rest!r} 은(는) "
                         "읽지 않습니다)"})
# 결정 361의 9(C-66). 예전에는 머리가 없는 범위를 받아 증거의 범위를 checked up to None 으로 적었다
entry("world-head", "error", "오류", "범위 파일에 world 줄이 없습니다. 첫 줄에 'world <이름>' 을 적습니다", "human-file", "syntax")
entry("effect-syntax", "error", "오류", "효과를 해석하지 못했습니다: {text}", "human-file", "syntax",
      # 뒤가 빈 effect:(평가 반복 23바퀴의 오류 1, C-81). 예전에는 효과가 없는 사건으로 읽었다
      forms={"blank": "효과를 해석하지 못했습니다: effect: 뒤가 비었습니다. 효과가 없는 사건에는 effect: 줄을 적지 않습니다"})
entry("vocabulary-not-found", "error", "오류", "어휘 {name} 을(를) 찾지 못했습니다", "human-file", "syntax")
# C-42(결정 162): 새 꼴의 기능 옆에 같은 이름의 어휘 파일이 둘 이상이면 말없이 고르지 않는다. 옛 꼴은 지금처럼 첫 파일이다
entry("vocabulary-twice", "error", "오류", "어휘 {name} 이(가) 이 폴더의 파일 {n}개({files})에 있습니다. 같은 폴더에는 "
      "같은 이름의 어휘를 하나만 둡니다(결정 162)", "human-file", "syntax")
entry("unknown-section", "error", "오류", "알 수 없는 절: {text}", "form", "syntax")
entry("outside-section", "error", "오류", "절 밖에 있는 줄: {text}", "form", "syntax")
# 뜻 없이 통과하던 줄(결정 336, C-64). 예전에는 말없이 버려, 지워도 어느 명령의 출력도 달라지지 않았다. 글은 그 줄을 읽지
# 않는다는 것과 그 자리에 적는 것을 알린다
entry("section-text", "error", "오류",
      "{section} 절의 머리 줄에서 절 이름 뒤의 글 {text!r} 은(는) 읽지 않습니다. 머리 줄에는 절 이름만 적습니다", "form", "syntax",
      forms={"lifecycle": "lifecycle 절의 머리 줄에서 대상과 resting: 사이의 글 {text!r} 은(는) 읽지 않습니다. 머리 줄에는 "
                          "'lifecycle <엔티티>.<상태 필드> resting: <상태>, …' 만 적습니다",
             # 같은 절의 머리 줄이 뒤에 또 있어 버려지는 머리 줄(syntax.check_covered)
             "covered": "{section} 절의 머리 줄에서 절 이름 뒤의 글 {text!r} 은(는) 읽지 않습니다. 뒤에 {section} 절의 머리 줄이 또 "
                        "있어 이 줄은 버려집니다"})
entry("observes-line", "error", "오류",
      "observes 의 줄 {text!r} 은(는) 읽지 않습니다. observes 에는 'received :', 'emitted :', 'state :' 와 timer 로 시작하는 "
      "줄만 적습니다", "form", "syntax",
      forms={"none": "observes 의 줄 {text!r} 은(는) 읽지 않습니다. 바꾸는 필드가 없으면 'state : none' 으로 적고, 받거나 내보내는 "
                     "사건이 없으면 그 줄을 뺍니다",
             # 결정 457(C-91). 예전에는 이름이 아닌 글도 사건의 이름으로 받았다
             "call": "observes 의 {key} 에 적은 {text!r} 에서 괄호를 빼고 {event} 만 적습니다. {key} 에는 사건의 이름만 적습니다",
             "name": "observes 의 {key} 에 적은 {text!r} 은(는) 사건의 이름이 아닙니다. {key} 에는 사건의 이름만 적고, 여럿이면 쉼표로 잇습니다. "
                     "이름은 영문자나 _ 로 시작하고 영문자, 숫자, _ 로만 이어집니다"})
# 나머지 짝은 18-1 과 221-4 의 답(결정 361, C-66)이 더했다
entry("clause-unread", "error", "오류",
      "{id}: 이 문장의 부속 절은 읽지 않습니다", "form", "syntax",
      forms={"always-if-broken": "{id}: 불변식에 적은 if broken 은 읽지 않습니다. if broken 은 가정과 타이머에만 적습니다",
             "within-if-broken": "{id}: 기한에 적은 if broken 은 읽지 않습니다. if broken 은 가정과 타이머에만 적습니다",
             "delegated-if-broken": "{id}: 위임에 적은 if broken 은 읽지 않습니다. if broken 은 가정과 타이머에만 적습니다",
             "outside-if-broken": "{id}: 관할 밖에 적은 if broken 은 읽지 않습니다. if broken 은 가정과 타이머에만 적습니다",
             "examples-if-broken": "{id}: 예시에 적은 if broken 은 읽지 않습니다. if broken 은 가정과 타이머에만 적습니다",
             "assumes-expect": "{id}: 가정에 적은 expect 는 읽지 않습니다. expect 는 예시에만 적습니다",
             "always-expect": "{id}: 불변식에 적은 expect 는 읽지 않습니다. expect 는 예시에만 적습니다",
             "within-expect": "{id}: 기한에 적은 expect 는 읽지 않습니다. expect 는 예시에만 적습니다",
             "delegated-expect": "{id}: 위임에 적은 expect 는 읽지 않습니다. expect 는 예시에만 적습니다",
             "outside-expect": "{id}: 관할 밖에 적은 expect 는 읽지 않습니다. expect 는 예시에만 적습니다",
             "delegated-given": "{id}: 위임에 적은 given 은 읽지 않습니다. given 은 always 의 불변식에만 적습니다",
             "outside-given": "{id}: 관할 밖에 적은 given 은 읽지 않습니다. given 은 always 의 불변식에만 적습니다",
             "examples-given": "{id}: 예시에 적은 given 은 읽지 않습니다. given 은 always 의 불변식에만 적습니다",
             "assumes-since": "{id}: 가정 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 적습니다",
             "within-since": "{id}: 기한 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 적습니다",
             "delegated-since": "{id}: 위임 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 적습니다",
             "outside-since": "{id}: 관할 밖의 문장 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 "
                              "적습니다",
             "examples-since": "{id}: 예시 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 적습니다",
             "assumes-given": "{id}: 가정에 적은 given 은 읽지 않습니다. given 은 always 의 불변식에만 적습니다",
             "within-given": "{id}: 기한에 적은 given 은 읽지 않습니다. given 은 always 의 불변식에만 적습니다",
             "always-since": "{id}: 불변식 아래에 따로 적은 since 는 읽지 않습니다. since 는 어휘의 정의의 식과 표의 칸에 적고, "
                             "불변식이 기댄 다른 기능의 문장은 given 으로 적습니다",
             "delegated-requires": "{id}: 위임에 적은 requires 는 읽지 않습니다. 위임은 검사기가 확인하지 않으므로 증거를 "
                                   "요구하지 않습니다",
             "outside-requires": "{id}: 관할 밖에 적은 requires 는 읽지 않습니다. 관할 밖은 검사기가 확인하지 않으므로 증거를 "
                                 "요구하지 않습니다",
             "examples-requires": "{id}: 예시에 적은 requires 는 읽지 않습니다. 예시에는 trace 와 expect 만 적습니다"})
entry("given-twice", "error", "오류",
      "{id}: given 줄을 두 번 적었습니다. 기댄 문장이 여럿이면 한 줄에 쉼표로 이어 적습니다"
      "(given <기능>.<문장 번호>, <기능>.<문장 번호>)", "form", "syntax")
# 두 번 적어 앞의 것이 말없이 버려지던 줄과 절, 머리만 둔 절(18-1 과 221-4 의 답, 결정 361, C-66)
entry("clause-twice", "error", "오류",
      "{id}: 같은 부속 절을 두 번 적었습니다", "form", "syntax",
      forms={"requires": "{id}: requires 줄을 두 번 적었습니다. 요구하는 증거가 여럿이면 한 줄에 쉼표로 이어 적습니다"
                         "(requires checked, tested)",
             "fn-requires": "{id}: requires 줄을 두 번 적었습니다. 함수와 결정표의 명제에는 requires checked 한 줄만 적습니다",
             "if-broken": "{id}: if broken 줄을 두 번 적었습니다. 동작이 여럿이면 한 줄에 쉼표로 이어 적습니다"
                          "(if broken: <동작>, <동작>)",
             "expect": "{id}: expect 줄을 두 번 적었습니다. 조건이 여럿이면 한 줄에 and 로 이어 적습니다"
                       "(expect: (<조건>) and (<조건>))"})
entry("observes-twice", "error", "오류",
      "observes 에 {name} 줄을 두 번 적었습니다. 여럿이면 한 줄에 쉼표로 이어 적습니다", "form", "syntax")
entry("section-twice", "error", "오류",
      "{section} 절을 두 번 적었습니다. 한 절은 한 번만 적고 내용을 그 아래에 모읍니다", "form", "syntax")
entry("section-empty", "error", "오류",
      "{section} 절에 머리만 있습니다. 내용이 없으면 none 이라고 적습니다", "form", "syntax")
# 말없이 넘기던 나머지 꼴(결정 371, C-67)
entry("section-none", "error", "오류",
      "{section} 절에 문장과 none 을 함께 적었습니다. none 은 문장이 하나도 없는 절에만 적습니다", "form", "syntax",
      forms={"twice": "{section} 절에 none 을 거듭 적었습니다. 내용이 없는 절에는 none 을 한 번만 적습니다"})     # 결정 387(C-70)
entry("requires-blank", "error", "오류",
      "{id}: requires 의 쉼표 앞이나 뒤에 증거의 이름이 없습니다. 빈 항목을 지우거나 빠뜨린 이름을 적습니다"
      "(requires checked, tested)", "form", "syntax",
      forms={"fn": "{id}: requires 의 쉼표 앞이나 뒤에 증거의 이름이 없습니다. 함수와 결정표의 명제에는 requires checked 만 적습니다",
             # 결정 387(C-70): 뒤가 통째로 빈 requires
             "empty": "{id}: requires 뒤에 증거의 이름이 없습니다. 이름을 적거나(requires checked, tested) 그 줄을 뺍니다",
             # C-85(결정 451의 1). 예전에는 표의 requireschecked 를 requires checked 로 읽었다
             "glued": "{id}: {text!r} 의 requires 뒤에 빈칸이 없습니다. 'requires {rest}' 처럼 띄어 적습니다",
             "fn-empty": "{id}: requires 뒤에 증거의 이름이 없습니다. 함수와 결정표의 명제에는 requires checked 만 적습니다"})
entry("approval-line", "error", "오류",
      "승인 줄 {text!r} 의 approved 바로 뒤에 콜론이 없습니다. 이 줄은 사람이 승인했으면 'approved: <누가>, <무엇>', 아니면 'unapproved' 입니다",
      "form", "syntax",
      forms={"twice": "승인 줄을 두 번 적었습니다: {before!r}, {text!r}. approved: 와 unapproved 가운데 한 줄만 적습니다",
             # 결정 385, 387(C-70)
             "missing": "기능 {name} 에 승인 줄이 없습니다. 머리줄 아래에 사람이 승인했으면 'approved: <누가>, <무엇>', 아니면 'unapproved' 를 "
                        "적습니다",
             "blank": "승인 줄 {text!r} 에 누가 무엇을 승인했는지 없습니다. 사람이 승인했으면 'approved: <누가>, <무엇>', 아니면 'unapproved' 입니다",
             "extra": "승인 줄 {text!r} 의 unapproved 뒤에는 아무것도 적지 않습니다. 사람이 승인했으면 'approved: <누가>, <무엇>', 아니면 "
                      "'unapproved' 입니다"})
entry("no-statement-id", "error", "오류", "문장 번호 없이 시작한 줄: {text}", "form", "syntax",
      # 결정 502(C-112). 예전에는 말없이 앞 문장의 설명에 붙었다
      forms={"numberlike": "{id} 의 설명에 이어 쓴 줄이 문장 번호처럼 시작합니다: {text!r}. 다음 문장이면 '{number}  <글>' 처럼 대문자 번호와 "
                           "빈칸으로 적고, {id} 의 설명이면 줄이 {word} (으)로 시작하지 않게 줄을 바꿔 적습니다(결정 502)"})
# 1단계의 사(3-1): 겹친 문장 번호는 오류다. 예전에는 lint 의 주의였다(옛 꼴은 이제 읽지 않는다)
entry("duplicate-statement-id", "error", "오류", "문장 번호 {id} 이(가) 여러 문장에 쓰였습니다. 문장 번호는 기능 안에서 "
      "한 번만 씁니다", "form", "syntax",
      forms={"function": "문장 번호 {id} 이(가) 여러 문장에 쓰였습니다. 문장 번호는 함수 안에서 한 번만 씁니다",   # C-54 가
             "decision": "문장 번호 {id} 이(가) 여러 문장에 쓰였습니다. 문장 번호는 결정표 안에서 한 번만 씁니다"})   # C-54 나
# 평가 반복 11바퀴의 오류 4(C-55): 글이 받는 꼴을 알린다. 예전에는 해석하지 못했다는 말뿐이었다. 타이머 줄(observes 의
# timer)도 같은 해석을 쓰지만 opaque 를 받지 않으므로 꼴 timer 로 따로 적는다. 앞의 글은 그대로다
entry("assumption-form", "error", "오류",
      "{id}: 가정의 형식을 해석하지 못했습니다: {text!r}. 가정은 '<사건>, <사건>: only after <사건>, at most <n> in total'"
      "(콜론 앞의 사건은 하나 이상, n 은 0 이상의 정수)이나 'opaque: <글>' 로 적습니다", "form", "syntax",
      # 타이머의 줄은 타이머라고 적는다(결정 443의 4, C-82. 예전에는 "가정의 형식을"이었다)
      forms={"timer": "{id}: 타이머의 형식을 해석하지 못했습니다: {text!r}. 타이머는 'timer <번호> : <사건>, <사건>: only after "
                      "<사건>, at most <n> in total; if broken: <동작>'(콜론 앞의 사건은 하나 이상, n 은 0 이상의 정수)로 "
                      "적습니다. opaque 는 가정에만 씁니다",
             "same-line": "{id}: 가정의 if broken 은 같은 줄에 적지 않습니다: {text!r}. 가정의 다음 줄에 {broken!r} 을(를) 따로 적습니다"
                          "(같은 줄에 ; 로 이어 적는 것은 타이머입니다)",
             # 결정 493(C-106). 예전에는 말없이 설명의 일부로 읽어, 적은 동작이 사라졌다
             "opaque-same-line": "{id}: opaque 가정의 글에 적은 'if broken:' 은 동작으로 읽지 않습니다: {text!r}. 깨졌을 때의 동작이면 "
                                 "가정의 다음 줄에 {broken!r} 을(를) 따로 적고, 설명이면 콜론을 뺍니다(결정 493)",
             # 평가 반복 54바퀴의 54-1(결정 496). 예전에는 opaque 가정에서 말없이 설명이 되었고, 다른 가정에서는 위의 글이었다
             "broken-blank": "{id}: {text!r} 의 if 와 broken 사이가 빈칸 하나가 아닙니다. {broken!r} 처럼 빈칸 하나로 적습니다",
             # 결정 361의 8(C-66). 예전에는 말없이 받았다
             "opaque-empty": "{id}: opaque: 뒤에 글이 없습니다. 무엇을 믿고 넘기는지 한 문장으로 적습니다"})
# table 은 표의 이름(lifecycle 이나 reactions)이다. reactions 표의 줄에도 lifecycle 이라 적던 것을 고쳤다(평가 반복 8바퀴의 오류 7)
entry("lifecycle-line", "error", "오류", "{table} 안의 알 수 없는 줄: {text}", "form", "syntax")
entry("unknown-ending", "error", "오류", "{table} #{rid}: 알 수 없는 결과 {text!r}", "form", "syntax",
      # C-85(결정 451의 1). 예전에는 impossible sinceA1 과 handled byKiosk 를 띄어 적은 것과 같게 읽었다
      forms={"glued": "{table} #{rid}: 결과 {text!r} 의 {words} 뒤에 빈칸이 없습니다. '{words} {rest}' 처럼 띄어 적습니다"})
entry("cell-count", "error", "오류", "lifecycle #{rid}: 칸 수가 맞지 않습니다 ({n})", "form", "syntax")
entry("within-form", "error", "오류", "{id}: within 문장을 해석하지 못했습니다", "form", "syntax",
      # C-112(평가 반복 59바퀴의 이웃). 예전에는 단위를 말하지 않았다
      forms={"unit": "{id}: 기한의 단위 {unit} 은(는) 쓸 수 없습니다. 기한은 '<수> <단위>' 이고, 단위는 {units} 가운데 하나입니다"})
# C-31(결정 88): within 의 기한은 단위 다섯(seconds, minutes, hours, days, weeks)의 표준형으로만 쓴다
entry("within-unit", "error", "오류", "{id}: {detail}", "form", "syntax",
      parts={"not-canonical": "{written} 은(는) 표준형이 아닙니다. 표준형은 {canonical} 입니다"
                              "(기한의 초를 나머지 없이 나누는 가장 큰 단위)",
             "singular": "단위 {unit} 은(는) 받지 않습니다. 수가 1이어도 복수 {plural} 로 씁니다"})
entry("example-form", "error", "오류", "{id}: 예시에는 trace 와 expect 가 필요합니다", "form", "syntax")
# C-37 라: 사건의 값을 싣는 trace 의 꼴은 'Insert(m1, coin: 1000)' 이다(7칸 행의 표와 reactions 표에서만)
entry("example-trace", "error", "오류", "{id}: trace 의 {item} 을(를) 읽지 못했습니다. {reason}", "form", "syntax",
      parts={"form": "trace 는 '<사건>(<인스턴스>)' 나 '<사건>(<인스턴스>, <이름>: <값>, …)' 를 쉼표로 잇습니다",
             "old-table": "trace 는 '<사건>(<인스턴스>)' 를 쉼표로 잇습니다. 사건의 값을 싣는 꼴 "
                          "'<사건>(<인스턴스>, <이름>: <값>)' 은 7칸 행의 표와 reactions 표에서만 받습니다",
             "value": "받는 사건 {event} 의 값은 선언된 이름으로 적고 그 타입의 값이어야 하며, 표가 읽는 값({names})은 "
                      "빠뜨리지 않습니다",
             "twice": "값 {name} 을(를) 두 번 적었습니다. 한 걸음의 값은 이름마다 하나입니다",
             # 1단계의 사(5-1): 예전에는 lint 의 주의(example-unknown-event)였고 그 걸음은 아무 일도 일으키지 않았다
             "unreceived": "사건 {event} 은(는) 이 기능의 observes 의 received 에 없습니다. trace 에는 이 기능이 받는 "
                           "사건만 적습니다"})
# 1단계의 사(6-1의 (가), 결정 213): 새 꼴의 예시의 expect 가 읽지 못하는 이름. 예전에는 그 예시의 충돌(example-conflict)이었다
entry("example-expect", "error", "오류", "{id}: expect 의 {name} 을(를) 읽지 못했습니다. {reason}", "form", "syntax",
      parts={"unknown": "{name} 은(는) 범위 파일의 인스턴스 이름도, 열거 값도, yes 나 no 도 아닙니다. expect 에서는 범위 "
                        "파일의 인스턴스 이름을 그대로 씁니다",
             "field": "{name} 은(는) 표의 대상 {subject} 의 인스턴스가 아니라 {entity} 의 인스턴스라서 .필드를 바로 붙이지 "
                      "못합니다. {lookup} of {name} 로 찾아 정의의 인자로 넘기거나 for some 으로 고릅니다",
             # 1단계의 사(PR #180 남은 질문 29, 결정 223): 대상의 인스턴스의 없는 필드와 열거 값의 .필드
             "no-field": "{subject} 에는 필드 {field} 이(가) 없습니다. 표의 대상의 인스턴스에는 {subject} 의 필드({fields})를 "
                         "붙입니다(결정 223)",
             "enum-field": "{value} 은(는) 열거 값이라 .필드를 붙이지 못합니다. .필드는 범위 파일의 인스턴스 이름에 "
                           "붙입니다(결정 223)",
             # 1단계의 사(PR #180 남은 질문 65, 결정 232): 예·아니오 값의 .필드. 묶은 변수의 없는 필드(bound-field)도 결정 232
             # 이고, 아래에서 결정 237 이 for every, sum of 로 넓혔다
             "yesno-field": "{value} 은(는) 예·아니오 값이라 .필드를 붙이지 못합니다. .필드는 범위 파일의 인스턴스 이름에 "
                            "붙입니다(결정 232)",
             # 1단계의 사(PR #180 남은 질문 75, 결정 237): binder 는 변수를 묶은 겉말(for some, for every, sum of)
             "bound-field": "{var} 은(는) {binder} 이(가) 도는 {entity} 의 개체인데 {entity} 에는 필드 {field} 이(가) "
                            "없습니다. {var} 에는 {entity} 의 필드({fields})를 붙입니다(결정 232, 237)",
             # 1단계의 사(PR #180 남은 질문 76, 결정 238): 목록(목록 필드, '<목록 필드> of <모음>')의 항목에 붙인 id.
             # 엔티티의 복수형의 개체에 붙인 id 는 인스턴스의 이름이라 받는다(결정 223 의 c1.id)
             "item-id": "{var} 은(는) {binder} 이(가) 도는 목록의 항목({entity})이라 id 가 없습니다. 목록의 항목에는 "
                        "{entity} 의 필드({fields})를 붙입니다(결정 238)",
             # 평가 반복의 발견 3: 경로의 .필드 뒤에 다시 붙인 .필드(c1.value.zzz, m1.drawer.total). 경로를 잇는 꼴은 2단계다
             "ref-path": "{path} 의 값은 {entity} 의 인스턴스 이름이라 .{field} 을(를) 바로 붙이지 못합니다. 어휘에 "
                         "{entity} 을(를) 받는 정의를 두고 {lookup} of {path} 를 그 인자로 넘겨 읽습니다(결정 223)",
             # C-59(결정 305, 독립 검토 docs-4): 참조 필드 뒤에는 한 겹 더 붙인다
             "value-path": "{path} 은(는) 인스턴스가 아니라서 .필드를 붙이지 못합니다. .필드는 범위 파일의 인스턴스 "
                           "이름이나 묶은 변수에 붙이고, 그 필드가 참조 필드이면 한 번 더 붙입니다(결정 223, 305)",
             # C-59(PR #205 의 남은 질문 5, 사용자가 2026-12-22 에 정함): 참조 필드를 한 겹 거치는 경로는 읽는다. 그 겹의
             # 엔티티에 없는 필드는 이 글이다. 두 겹은 위의 ref-path 다
             "ref-field": "{path} 은(는) {entity} 의 인스턴스를 가리키는데 {entity} 에는 필드 {field} 이(가) 없습니다. "
                          "{entity} 의 필드({fields})를 붙입니다(결정 262, 305)"})
entry("policy-unsupported", "error", "오류",
      # 2단계의 바(결정 273): 새 꼴의 policy 절은 none 만 적었어도 오류다. 예전에는 none 이 아닌 줄만 이 코드였다
      "policy 절은 더 쓰지 않습니다. none 만 적은 절도 지웁니다. 입력에서 결과를 정하는 표는 결정표 파일(decision)로 적습니다.",
      "policy", "syntax")
entry("expr-syntax", "error", "오류", "식을 해석하지 못했습니다 ({reason}): {text!r}, 토큰 {pos}", "expr", "syntax",
      parts={"need-symbol": "'{c}' 가 필요함", "need-word": "'{c}' 가 필요함", "need-name": "이름이 필요함",
             "trailing": "해석되지 않은 부분이 남음", "need-term": "항이 필요함",
             "too-deep": "괄호가 {n}겹보다 깊게 겹침. 안쪽의 식을 어휘의 정의로 나눔",     # 결정 384(C-70)
             "ascii-name": "식의 이름에는 영문자, 숫자, _ 만 쓸 수 있음: {name}",
             # C-37 나: 새 꼴(grammar: 2)의 식
             "need-paren": "괄호가 필요함. 다른 연산을 섞거나 비교를 산술·and 와 섞을 때는 괄호로 묶음",
             "fraction": "정수가 아닌 수 {text}. 식의 수와 반올림 단위는 정수임",
             "direction": "반올림 방향(down, up, toward zero, half up, half even)이 필요함",
             "positional": "{name} 의 인자에 이름이 필요함. '{name}(<매개변수>: <식>)' 꼴로 씀",
             "round-unit": "반올림 단위 {n} 은(는) 1 이상이어야 함",
             # 평가 반복 60바퀴의 60-2(C-113): 이름으로 잘못 읽힌 문법의 낱말. 예전에는 위의 글이나 '해석되지 않은 부분이 남음'이었다
             "word-use": "{name} 은(는) {use} 꼴로 씀",
             "no-word": "{name} 은(는) 없는 낱말임. 'whenever <조건>: <결과>' 꼴로 씀",
             "nested-rule": "괄호가 필요함. {name} 을(를) 다른 조건 안에 쓸 때는 {use} 처럼 괄호로 묶음",
             "not-a-word": "{name} 은(는) 식에 쓰는 낱말이 아니고, 그 이름의 정의나 함수도 없음",
             "where-since": "괄호가 필요함. since 가 where 의 조건에 붙어 읽힘. 합의 근거이면 '(sum of <식> for <변수> in <모음> where "
                            "<조건>) since <근거>' 처럼 합을 괄호로 묶음",
             # 평가 반복 1바퀴(C-40)의 발견 10: 항으로 읽은 either 를 호출로 읽어 엉뚱한 안내를 내던 곳. 2단계의 라 전에는
             # "either … or 는 아직 받지 않는 꼴임"이었다
             "either-form": "either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀. 묶음은 괄호로 묶은 조건이나 "
                            "not 이고, 부름은 '(<부름> equals yes)' 처럼 견주어 괄호로 묶음",
             # 2단계의 라(10절의 괄호 규칙, 부록의 cond): either 의 두 항과, either … or 를 다른 조건과 섞는 것
             # C-61(평가 반복 16바퀴의 오류 11): 예·아니오를 내는 부름은 equals yes 를 붙인 비교라(결정 260) 괄호 없이 두 항이 되지
             # 않는다. 예전 글은 부름도 된다고 했다
             "either-atom": "괄호가 필요함. either … or 의 두 항은 괄호로 묶은 조건이나 not 이고, 부름은 "
                            "'(<부름> equals yes)' 처럼 견주어 괄호로 묶음",
             "either-mix": "괄호가 필요함. either … or 는 두 항만 잇고, 다른 조건과 잇거나 not, whenever, exactly when 의 "
                           "항으로 쓸 때는 괄호로 묶음",
             # C-37 다(결정 149): 숫자에 붙여 쓴 '-' 는 음수 리터럴이고 뺄셈은 양쪽을 띄운 '-' 만이다
             "minus": "'-' 는 양쪽을 띄운 뺄셈(a - 1)이거나 숫자에 붙인 음수(-1)임. 한쪽만 붙인 '-' 는 쓰지 않음",
             # C-37 라(결정 175): is one of 의 목록
             "oneof-values": "is one of 의 값은 모두 이름이거나 모두 정수 리터럴임. 둘을 섞거나 식을 쓰지 않음",
             # 평가 반복 3바퀴(C-43)의 오류 7: whenever 의 조건과 결과는 한 칸이다(부록의 pitem)
             "whenever-and": "whenever 의 조건과 결과는 각각 한 칸임. and 로 이은 조건은 괄호를 한 겹 더 둘러 "
                             "'whenever ((A) and (B)): C' 나 'whenever A: ((B) and (C))' 로 씀",
             # C-61(평가 반복 16바퀴의 오류 8): exactly when 의 양쪽도 한 칸이다. 예전에는 '해석되지 않은 부분이 남음'뿐이었다
             "exactly-and": "exactly when 의 양쪽은 각각 한 칸임. and 로 이은 조건은 괄호를 한 겹 더 둘러 "
                            "'((A) and (B)) exactly when C' 나 'A exactly when ((B) and (C))' 로 씀",
             # 평가 반복 8바퀴의 오류 11(C-49): 기호로 쓴 비교. 예전에는 '해석되지 않은 부분이 남음'뿐이었다
             "symbol-compare": "비교를 기호 '{sym}' 로 쓰지 않음. {use} 로 씀"})
# C-54 다(PR #199 의 남은 질문 6, 결정 288): 공통 글이 함수의 requires(결정 120)와 결정표의 칸(3-2 의 (가), 결정 290)을 적는다
# C-59(15-1 의 답 (가), 사용자가 2026-12-22 에 정함): 새 꼴의 표의 when 칸과 함수의 when 갈래도 between A and B inclusive
# 를 받는다. 글의 끝에 그 자리를 더했다
entry("construct-place", "error", "오류",
      "{construct} 은(는) {place} 에 쓸 수 없습니다. 쓸 수 있는 자리는 always 문장, within 문장의 조건, "
      "examples 의 expect, 함수의 requires 이고, 결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 "
      "between A and B inclusive 만 받습니다",
      "construct-place", "syntax",
      parts={"lifecycle-when": "lifecycle #{rid} 의 when 칸",
             # C-59: 새 꼴의 표(lifecycle 과 reactions)의 when 칸. 표의 이름을 쓴다(between 은 받고 whenever, exactly when 만)
             "table-when": "{table} #{rid} 의 when 칸",
             "define": "어휘의 정의 {name}", "effect": "어휘의 사건 {event} 의 효과",
             "where": "{where} 의 sum of … where 조건",
             # C-54 가: 함수의 when 갈래는 조건의 자리다(결정 137). requires 와 always 는 명제의 자리라 받는다(결정 120)
             "function-when": "함수 {name} 의 when 갈래",
             # C-54 나: 결정표의 머리 행의 식은 조건의 자리다. 칸에 한해 between A and B inclusive 를 받는다(3-2 의 (가))
             "decision-head": "결정표 {name} 의 머리 행",
             # C-54 나: 결정표의 result 칸은 값의 자리다. 결과가 예·아니오이면 조건으로 읽고, 명제의 구문은 받지 않는다
             # (독립 검토 semantics-2. 함수의 gives 의 값에 남은 같은 빈틈은 남은 질문에 둔다)
             "decision-result": "결정표 {name} 의 행 {row} 의 result 칸",
             # C-57(199-11 의 답 (가), 결정 286): 함수의 gives 의 값도 값의 자리다. 결정표의 result 칸과 같은 검사
             "function-gives": "함수 {name} 의 {branch} 의 값"},
      # C-54 나(독립 검토 semantics-3): 결정표의 머리 행의 between … inclusive 는 그 열의 칸으로 옮길 수 있다(3-2 의 (가)).
      # 앞의 글은 그대로이고 그 자리만 이 글이다
      forms={"decision-head": "{construct} 은(는) {place} 에 쓸 수 없습니다. 머리에는 견줄 식만 적고 between A and B "
                              "inclusive 는 그 열의 칸에 적습니다(3-2 의 (가)). 그 밖에 쓸 수 있는 자리는 always 문장, "
                              "within 문장의 조건, examples 의 expect, 함수의 requires, 새 꼴의 표의 when 칸, 함수의 "
                              "when 갈래의 조건입니다"})
entry("file-not-found", "error", "오류", "{what} 파일 {path} 을(를) 찾지 못했습니다", "not-found", "usage",
      # 결정 471(C-98): 그 자리에 있지만 보통 파일이 아니면 이 글이다. 까닭은 장부와 승인 기록(ledger-syntax, approval-syntax)의 것과 같다
      forms={"not-file": "{what} 파일 {path} 을(를) 읽지 못했습니다: {reason}"},
      parts={"feature": "기능", "world": "범위", "log": "로그", "impl": "구현",
             "folder": "파일이 아니라 폴더입니다. 파일의 경로를 줍니다",
             "special": "보통 파일이 아닙니다(파이프나 장치 따위). 파일로 저장해 그 경로를 줍니다"})
# C-48(평가 반복 7바퀴의 오류 5): 있는 파일을 열거나 읽다가 난 OSError(읽을 권한 따위). 예전에는 Traceback 이었다.
# 폴더의 코드는 예전처럼 file-not-found 이고 글만 다르다(위의 not-file 꼴. 어휘는 찾을 때 건너뛰어 vocabulary-not-found). 무엇의
# 파일인지는 자리(role)에 있다
# 어휘를 찾으려고 기능 옆의 파일 목록을 읽지 못한 폴더도 이 코드다(평가 반복 8바퀴의 오류 9, C-49. 예전에는 Traceback)
# 보통 파일이 아닌 것은 열지 않고 그 까닭을 말한다(not-file, C-99). 승인이 묶이는 small.world 가 그럴 때다
entry("file-unreadable", "error", "오류", "파일 {path} 을(를) 열어 읽을 수 없습니다(읽을 권한 따위)", "not-found", "usage",
      forms={"folder": "기능 파일이 있는 폴더 {path} 의 파일 목록을 읽을 수 없어 어휘 {name} 을(를) 찾지 못했습니다"
                       "(읽을 권한 따위)",
             "not-file": "파일 {path} 을(를) 읽지 못했습니다: {reason}"},
      parts={"folder": "파일이 아니라 폴더입니다", "special": "보통 파일이 아닙니다(파이프나 장치 따위)"})
# C-42(평가 반복 2바퀴의 오류 4): 기능, 어휘, 범위 파일에 UTF-8 로 읽을 수 없는 바이트가 있으면 어느 파일이든 이 한 줄이다.
# 자리의 줄은 처음 읽지 못한 바이트가 있는 줄이다(syntax.utf8_file)
# 로그(monitor)의 UTF-8 이 아닌 바이트도 이 코드다(평가 반복 8바퀴의 오류 9, C-49. 예전에는 Traceback). 글은 form 으로 가른다
entry("file-encoding", "error", "오류", "UTF-8이 아닌 파일입니다: 바이트 {bytes} 을(를) UTF-8 로 읽을 수 없습니다. "
      "기능, 어휘, 범위 파일은 UTF-8 로 저장합니다", "human-file", "syntax",
      forms={"log": "UTF-8이 아닌 로그입니다: 바이트 {bytes} 을(를) UTF-8 로 읽을 수 없습니다. 로그의 줄은 UTF-8 로 "
                    "적은 JSON 입니다"})
entry("timer-form", "error", "오류", "timer 줄을 해석하지 못했습니다: {text}", "form", "syntax")
# 1단계의 사(PR #180 남은 질문 4, 결정 221): 까닭(reason)을 parts 로 가른다. 꼴이 틀린 define 줄의 글은 예전 그대로다(line)
entry("define-form", "error", "오류", "{reason}: {text}", "human-file", "syntax",
      parts={"line": "define 줄을 해석하지 못했습니다",
             "result": "define 줄을 해석하지 못했습니다. 결과 타입에 one of 밖의 쉼표가 있습니다. 결과 타입에는 타입 "
                       "이름(또는 one of …, yes or no)만 적고, 한계는 type 선언에 적습니다(결정 221)",
             # 평가 반복 8바퀴의 설계 변경 8-4 (가)(결정 246): 결과 타입 뒤에 덧붙은 글. 예전에는 말없이 받았다
             "trailing": "define 줄을 해석하지 못했습니다. 결과 타입 {type} 뒤에 글 '{rest}' 이(가) 덧붙어 있습니다. "
                         "결과 타입에는 타입 이름(또는 one of …, yes or no)만 적고, 본문은 다음 줄의 is 뒤에 적습니다"
                         "(결정 246)"})
# C-42(평가 반복 2바퀴의 오류 2): 옛 꼴의 타입이 빈 필드 줄도 이 코드다(예전에는 글 필드로 읽어 탐색이 TypeError 로 멈춤).
# 까닭(reason)을 parts 로 가른다. 이름이 없는 entity 줄의 글은 예전 그대로다
entry("entity-form", "error", "오류", "{reason}: {text}", "human-file", "syntax",
      parts={"name": "entity 줄에 이름이 없습니다",
             "field": "엔티티 {entity} 의 필드 {field} 에 타입이 없습니다. 필드 줄은 '<이름> : <타입>' 꼴입니다",
             # 1단계의 사(PR #169의 남은 질문 (5)의 10)
             "world-word": "엔티티 이름 {name} 의 소문자 {word} 은(는) 범위 파일의 줄 낱말이라 인스턴스 줄이 그 줄로 "
                           "읽힙니다. 다른 이름을 씁니다"})
# 평가 반복 1바퀴(C-40)의 발견 4와 그 이웃: event 나 vocabulary 로 시작하지만 꼴이 틀린 어휘의 머리(예전에는 Traceback)
entry("event-form", "error", "오류", "event 줄을 해석하지 못했습니다: {text}", "human-file", "syntax",
      # 결정 457(C-91). 예전에는 event 123(basket) 을 받았다
      forms={"name": "event 줄의 {event} 은(는) 사건의 이름으로 쓸 수 없습니다. 이름은 영문자나 _ 로 시작하고 영문자, 숫자, _ 로만 이어집니다: "
                     "{text}"})
entry("vocabulary-form", "error", "오류", "vocabulary 줄에 이름이 없습니다: {text}", "human-file", "syntax",
      # 결정 361의 5(C-66). 예전에는 말없이 버렸다
      forms={"trailing": "vocabulary 줄의 글 {rest!r} 은(는) 읽지 않습니다. 이 줄에는 이름과 owner: human, grammar: 2 만 한 번씩 "
                         "적습니다: {text}",
             # 결정 371의 2(C-67). 예전에는 뒤의 이름이 앞의 것을 말없이 덮었다
             "twice": "vocabulary 줄을 두 번 적었습니다: {text}. vocabulary 줄은 첫 줄에 한 번만 적고, 다른 어휘는 다른 파일에 적습니다",
             # 평가 반복 58바퀴의 58-1(C-111). 예전에는 말없이 버려, 이름도 한계도 없는 어휘로 읽었다
             "indented": "vocabulary 줄은 줄의 맨 앞에서 시작합니다. 앞의 빈칸을 지웁니다: {text}"})
# 항목의 이름 필드를 '<엔티티> of <경로>' 로 찾는 엔티티의 인스턴스가 범위에 없음. 대상이 Order, 찾는 엔티티가 Stock 이면
# 예전 글이고, 그 밖에는 엔티티의 이름으로 적는다(form entity. 평가 반복 10바퀴의 오류 1, C-52)
entry("unknown-stock", "error", "오류", "범위 {world} 의 주문 {order} 이(가) 범위에 없는 재고 {sku} 을(를) 가리킵니다",
      "world-ref", "syntax",
      forms={"entity": "범위 {world} 의 {subject} {order} 이(가) 범위에 없는 {entity} {sku} 을(를) 가리킵니다",
             # 결정 416(C-76): 식의 조회가 범위에 적힌 이름을 찾지 못한 것. 예전에는 조회를 적은 줄만 가리켰다
             "looked": "범위 {world} 의 {subject} {order} 이(가) 범위에 없는 {entity} {sku} 을(를) 가리킵니다. {text} 이(가) 그 이름으로 찾습니다"})
entry("unknown-order", "error", "오류", "{where}: 범위 {world} 에 없는 주문 {order} 을(를) 가리킵니다", "world-ref",
      "syntax", parts={"log-line": "로그 {no}번째 줄"})
# 어휘, 범위, 기능, 함수, 결정표에 적은 정수의 자릿수(평가 반복 17바퀴의 오류 1, C-63). 예전에는 ValueError 의 Traceback 이었다
entry("number-digits", "error", "오류", "정수는 {most}자리까지 적습니다(받은 수는 {digits}자리)", "form", "syntax")
entry("log-syntax", "error", "오류", "로그 {no}번째 줄을 해석하지 못했습니다: {reason}", "log", "syntax",
      # deep 과 digits(평가 반복 17바퀴의 오류 1, C-63): 예전에는 깊이 겹친 줄이 Traceback 이었다
      parts={"deep": "너무 깊이 겹친 JSON 입니다",
             "digits": "정수는 {most}자리까지 적습니다(받은 수는 {digits}자리)",
             "not-json": "JSON 이 아닙니다", "missing": "{key} 이(가) 없습니다", "t": "기한을 세려면 t 는 수여야 합니다",
             # C-93(결정 460): 이름은 바깥에서 온 글이라 !r 로 적는다(줄바꿈이 들어도 한 줄). 장부와 어댑터의 답도 같다
             "twice": "이름 {name!r} 을(를) 두 번 적었습니다. 한 사전에서 이름은 한 번만 적습니다",
             # C-37 마: 기록 형식 2판의 줄(제안 문서 5절, 결정 125, 136, 190~193). 정해지지 않은 곳은 가장 좁게 받는다(PR의 남은 질문)
             "v": "v 는 기록 형식의 판 번호 2 여야 합니다(받은 값: {value})",
             "extra": "기록 형식 2판의 줄에 없는 키 {keys} 이(가) 있습니다. 키는 v, seq, t, dir, event, args 입니다",
             "seq": "seq 는 0 이상의 정수여야 합니다",
             "seq-order": "seq 는 앞 줄의 seq {prev} 에 1을 더한 수여야 합니다(받은 값: {got})",
             "t-int": "기록 형식 2판의 t 는 0 이상의 정수(초)여야 합니다",
             "t-order": "t 가 앞 줄의 t {prev} 보다 작습니다",
             "dir": "dir 은 in 이나 out 이어야 합니다",
             "event": "event 는 사건의 이름(글)이어야 합니다",
             "args": "args 는 이름을 열쇠로 하는 사전이어야 합니다",
             "mixed": "한 로그에 기록 형식 2판의 줄과 옛 꼴의 줄을 섞어 쓰지 않습니다",
             "grammar": "기록 형식 2판의 로그는 grammar: 2 의 기능에만 씁니다. 옛 꼴의 기능은 옛 꼴의 로그로 대조합니다",
             "need-v2": "기능 {feature} 은(는) 사건의 값을 읽거나 실으므로 로그를 v, seq, t, dir, event, args 를 가진 "
                        "기록 형식 2판의 줄로 씁니다",
             # 1단계의 사(결정 140): 옛 꼴의 로그 줄은 오류다
             "old": "v 가 없는 옛 꼴의 줄은 더는 받지 않습니다. 로그는 v, seq, t, dir, event, args 를 가진 기록 형식 2판의 "
                    "줄로 씁니다",
             "undeclared": "어휘에 선언하지 않은 받는 사건 {event} 은(는) 기록 형식 2판에서 인스턴스를 읽을 수 없습니다",
             "in-params": "받는 사건 {event} 의 엔티티 인자가 대상 {subject} 하나가 아니라서 아직 기록 형식 2판으로 읽지 "
                          "않습니다",
             "out-params": "내보내는 사건 {event} 의 첫 엔티티 인자가 대상 {subject} 이(가) 아니라서 아직 기록 형식 2판으로 "
                           "읽지 않습니다",
             # 1단계의 사: 목록의 항목 인자는 항목의 필드를 이름으로 가진 사전이다
             "item": "사건 {event} 의 {name} 은(는) 항목의 필드 {keys} 을(를) 열쇠로 가진 사전이어야 합니다(받은 값: {value})",
             # 범위에 이름 있는 인스턴스로도 있는 엔티티(결정 488)
             "item-or-name": "사건 {event} 의 {name} 은(는) 인스턴스의 이름(글)이나 항목의 필드 {keys} 을(를) 열쇠로 가진 사전이어야 합니다"
                             "(받은 값: {value})",
             # 1단계의 사: 대상만 정한 출력으로 견준 줄의 다른 엔티티 인자와 값
             "instance": "내보낸 사건 {event} 의 {name} {value} 은(는) 범위의 {entity} 인스턴스가 아닙니다",
             "value-sent": "내보낸 사건 {event} 의 {name} 값 {value} 은(는) 타입 {type} 의 값({allowed})이 아닙니다",
             "args-keys": "사건 {event} 의 args 는 {keys} 을(를) 가져야 합니다(받은 키: {got})",
             "entity": "사건 {event} 의 {name} 은(는) 인스턴스의 이름(글)이어야 합니다(받은 값: {value})",
             "value-kind": "사건 {event} 의 {name} 은(는) {kind} 이어야 합니다(받은 값: {value})",
             "kind-int": "가장 작은 단위로 센 정수",
             "kind-name": "값의 이름(글)",
             # 1단계의 사: 범위가 열지 않아도 그 타입의 값이면 받아 대조한다. 타입 밖의 값만 오류다
             "value": "받는 사건 {event} 의 {name} 값 {value} 은(는) 타입 {type} 의 값({allowed})이 아닙니다",
             # 1단계의 사: 받아 대조한 걸음에서 진술이 다음 상태를 정하지 못하면(값이 정해지지 않음, 조건이 정확히 하나만
             # 성립하지 않음) 그 걸음을 지나가지 않고 멈춘다. 범위가 열지 않은 받은 값이나 bound 너머의 상태에서 닿는다
             "undefined": "받은 사건 {event} 에서 진술이 다음 상태를 정하지 못합니다: {detail}",
             # C-95(결정 465): 넘긴 칸 뒤의 출력의 효과를 수에 반영하지 못하는 줄. undefined 와 같은 길로 멈춘다
             "handed": "handled by 칸 뒤의 출력 {event} 의 효과({effect})를 수에 반영하지 못합니다: {detail}. 이 진술이 정하지 않은 출력이라 "
                       "넘겨받은 기능이나 범위의 일일 수 있습니다",
             "unreceived": "이 기능이 받지 않는 사건 뒤의 출력 {event} 의 효과({effect})를 수에 반영하지 못합니다: {detail}. 이 진술이 정하지 "
                           "않은 출력이라 다른 기능이나 범위의 일일 수 있습니다",
             # C-99(결정 473): 이 기능의 emitted 에 없는 출력은 다른 기능의 것으로 본다
             "unemitted": "이 기능의 emitted 에 없는 출력 {event} 의 효과({effect})를 수에 반영하지 못합니다: {detail}. 이 진술이 정하지 "
                          "않은 출력이라 다른 기능이나 범위의 일일 수 있습니다",
             # C-50의 독립 검토가 더한 포화의 조각(guard-count-saturated)은 C-51 에서 걷었다. monitor 는 횟수를 상한 없이
             # 센다(9-1의 답 (가), 결정 250)
             # C-61: 칸(상태 × 사건)과 겹친 행을 check 의 글(guard)처럼 적는다(guard_count)
             "guard-count": "{cell}: 조건이 정확히 하나만 성립해야 하는데 {n}개가 성립합니다{rows}"})
entry("ledger-syntax", "error", "오류", "증거 장부 {path} 을(를) 읽지 못했습니다: {reason}", "log", "syntax",
      parts={"json": "JSON 이 아닙니다",
             # 평가 반복 5바퀴의 오류 1(C-46): 기능 항목의 꼴이 어긋난 장부가 Traceback 으로 멈추던 자리
             # 문장의 이름은 장부에서 읽은 열쇠라 !r 로 적는다(줄바꿈이 든 열쇠도 한 줄 오류로 남게)
             "top": "맨 위는 기능의 이름을 열쇠로 하는 사전이어야 합니다",
             "entry": "{noun} {feature} 의 항목은 사전이어야 합니다",
             "items": "{noun} {feature} 의 items 는 문장의 이름을 열쇠로 하는 사전이어야 합니다",
             "item": "{noun} {feature} 의 items 에서 문장 {statement!r} 의 증거는 증거의 종류를 열쇠로 하는 사전이어야 합니다",
             "tested_impl": "{noun} {feature} 의 tested_impl 은 글 path 와 hash 를 가진 사전이어야 합니다",
             "monitored_logs": "{noun} {feature} 의 monitored_logs 는 로그마다 글 path 를 가진 사전을 두는 사전이어야 합니다",
             # 평가 반복 6바퀴의 오류 1~4(C-47): 읽거나 다시 쓰다가 Traceback 으로 멈추던 장부와, test 가 받지 않는 실행 인자.
             # deep 은 읽을 때(json.load)와 다시 쓸 때(파이썬 인코더) 둘 다 쓴다. 어느 쪽에서 멈추는지는 파이썬의 판에 달렸다
             "deep": "값이 너무 깊이 겹쳐 있어 다룰 수 없습니다. 장부는 고치지 않았습니다",
             "folder": "파일이 아니라 폴더입니다",
             "special": "보통 파일이 아닙니다(파이프나 장치 따위)",
             "unreadable": "파일을 열어 읽을 수 없습니다",
             # 평가 반복 16바퀴의 오류 4(C-61): 장부를 다시 쓰거나 감사가 문장의 이름을 찍다가 UnicodeEncodeError 로 멈추던 글
             "surrogate": "글에 짝 없는 대리 문자(\\ud800 따위)가 있어 UTF-8 로 적을 수 없습니다. 장부는 고치지 않았습니다",
             # 평가 반복 31바퀴의 오류 1(C-93, 결정 460). 예전에는 마지막 것만 읽었다
             "twice": "한 사전에 이름 {name!r} 을(를) 두 번 적었습니다. 장부는 고치지 않았습니다",
             "tested_run": "{noun} {feature} 의 tested_impl 의 {key} 는 정수여야 합니다(test 의 --{flag} 에 다시 넘기는 값)",
             # C-48(평가 반복 7바퀴의 W-1, 결정 245): test 가 받지 않는 큰 값
             "tested_max": "{noun} {feature} 의 tested_impl 의 {key} {value} 이(가) test 의 --{flag} 의 위 한계 {most} 보다 큽니다",
             # C-51(186-3의 답, 결정 252): test 가 받지 않는 음수(결정 249). 위 한계와 같은 길
             "tested_min": "{noun} {feature} 의 tested_impl 의 {key} {value} 이(가) 0 보다 작습니다(test 의 --{flag} 는 음수를 받지 않습니다)"})
# C-48(평가 반복 7바퀴의 오류 4): 장부를 쓰지 못함(장부나 그 폴더에 쓸 권한이 없음 따위). 증거는 기록하지 않았다.
# 예전에는 check, test --impl, monitor 가 Traceback 으로 멈췄다(check 는 판정도 찍지 않았다)
entry("ledger-write", "error", "오류", "증거 장부 {path} 에 쓰지 못했습니다(쓸 권한 따위). 증거를 기록하지 않았습니다",
      "log", "syntax",
      # C-63(평가 반복 17바퀴의 오류 1): 이름이 UTF-8 이 아닌 구현이나 로그. 예전에는 UnicodeEncodeError 의 Traceback 이었다
      forms={"name": "증거 장부 {path} 에 쓰지 못했습니다. 구현이나 로그의 파일 이름이 UTF-8 이 아니어서 장부에 적을 수 없습니다. "
                     "증거를 기록하지 않았습니다"})
# C-06: 엔티티를 어휘에서 읽으면서 생긴 오류. 범위 파일의 값을 어휘의 필드와 견준다.
entry("world-field", "error", "오류", "세계 파일을 해석하지 못했습니다: {text} ({reason})", "human-file", "syntax",
      parts={"state": "{entity}.{field} 는 생애 주기의 상태라 범위 파일에 적지 않습니다",
             "unknown": "{entity} 에 없는 필드 {field}",
             "list": "목록 {field} 의 이름은 적지 않고 항목마다 '<이름> x <수>' 로 적습니다",
             "number": "필드 {field} 에는 수를 적어야 합니다",
             "value": "필드 {field} 의 값 {value} 이(가) 어휘에 없습니다",
             "yesno": "필드 {field} 은(는) 예·아니오 값이라 yes 나 no 를 적습니다. {value} 은(는) 받지 않습니다(결정 161)",
             "ref": "필드 {field} 이(가) 가리키는 {entity} {value} 이(가) 범위에 없습니다",
             "no-list": "{entity} 에 '<이름> x <수>' 항목을 받을 목록 필드가 하나 있어야 합니다",
             "item-shape": "'<이름> x <수>' 항목은 이름 필드 하나와 수 필드 하나로 된 엔티티의 목록에만 적을 수 있습니다. "
                           "{entity} 은(는) 그렇지 않습니다",
             "missing": "필드 {field} 의 값이 없습니다",
             "limit": "필드 {field} 의 값 {value} 이(가) {type} 의 한계 {lo}~{hi} 밖입니다",
             # C-37 라(결정 173): 새 꼴의 인스턴스 줄의 값은 그 타입의 값(step 의 눈금, one of)이다
             "member": "필드 {field} 의 값 {value} 이(가) {type} 의 값이 아닙니다({allowed})",
             # 적지 않은 바뀌는 수 필드에 검사기가 둔 값 0(평가 반복 9바퀴의 오류 6, C-50). 예전 글은 limit, member 그대로였다
             "limit-unwritten": "필드 {field} 을(를) 적지 않아 검사기가 값 0 을 두었는데, 0 이(가) {type} 의 한계 {lo}~{hi} "
                                "밖입니다. 이 필드의 값을 적습니다",
             "member-unwritten": "필드 {field} 을(를) 적지 않아 검사기가 값 0 을 두었는데, 0 이(가) {type} 의 값이 "
                                 "아닙니다({allowed}). 이 필드의 값을 적습니다",
             "define": "인스턴스 이름 {name} 이(가) 어휘의 매개변수 없는 정의 {name} 과(와) 같습니다. 그 정의는 괄호 없이도 "
                       "부르므로 인스턴스는 다른 이름을 씁니다",
             # C-37 라(결정 177): 새 꼴에서 열거 값, 예·아니오 값과 같은 이름의 인스턴스
             "enum-name": "인스턴스 이름 {name} 이(가) 열거 값이나 예·아니오 값의 이름과 같습니다. 식에서 그 이름은 "
                          "인스턴스를 가리키므로 인스턴스는 다른 이름을 씁니다",
             # 1단계의 사(3-1): 새 꼴의 범위에서 겹친 머리, 인스턴스, 필드. 예전에는 뒤의 것이 앞의 것을 말없이 덮었다
             "twice-world": "world 머리줄이 둘째입니다. 범위 파일에는 'world <이름>' 을 한 번만 적습니다(앞의 이름 {name})",
             "twice-instance": "{entity} {name} 이(가) 이 범위에 이미 있습니다. 인스턴스마다 한 줄만 적습니다",
             "twice-field": "필드 {field} 을(를) 이 줄에 두 번 적었습니다. 필드의 값은 한 번만 적습니다"})
# 적힌 표의 이름을 적는다(평가 반복 23바퀴의 오류 4, C-81. 예전에는 reactions 표에도 lifecycle 이라고 했다)
entry("unknown-subject", "error", "오류", "{table} 의 대상 {subject} 이(가) 어휘에 없습니다", "names", "syntax",
      forms={"not-one-of": "lifecycle 의 대상 {subject} 은(는) 어휘에 있지만 one of 필드가 아닙니다. 생애 주기의 대상은 one of 필드나 "
                           "이름 붙은 열거 타입(type <이름> is one of …)의 필드입니다"})
entry("unknown-list-entity", "error", "오류", "어휘의 필드 {field} 이(가) 가리키는 엔티티 {entity} 이(가) 어휘에 없습니다",
      "human-file", "syntax")
entry("effect-target", "error", "오류", "{reason}: {text}", "human-file", "syntax",
      parts={"not-numeric": "효과의 대상이 어휘에 선언된 수 필드가 아닙니다", "item": "효과로 목록의 항목을 바꿀 수는 없습니다",
             # C-37 다: 새 꼴에서 effect: 는 내보내는 사건에만 붙는다(결정 135)
             "received": "받는 사건 {event} 에는 effect: 를 적지 않습니다. effect: 는 내보내는 사건이 다른 엔티티에 주는 "
                         "효과에만 적습니다(결정 112, 135)",
             # C-37 라: 효과의 근거는 어휘에 적지 않는다(결정 169)
             "since": "효과에는 근거(since)를 적지 않습니다. 효과의 근거는 그 사건을 내보내는 행의 when 이고, 조건 없는 "
                      "행(any)이 내보내면 타입으로 확인되어야 합니다(결정 169)",
             # 1단계의 사: PR #172의 남은 질문 (2)11, (3)5, (5)5의 권고
             "form": "새 꼴의 효과의 대상은 '<개체>.<필드>' 나 '<엔티티> of <경로> <필드>' 로 적습니다(언어 안내서 2장)",
             "changes": "{entity}.{field} 은(는) (changes) 필드가 아닙니다. 효과는 (changes) 가 붙은 필드만 바꿉니다(언어 안내서 2장)",
             "own": "사건 {event} 의 효과가 이 기능의 대상 {entity} 의 필드를 바꿉니다. 대상 자신의 필드는 행의 does 로 "
                    "바꾸고, effect: 는 다른 엔티티에 주는 효과에만 적습니다(결정 112)",
             # 평가 반복 59바퀴의 59-1(C-112). 예전에는 own 이라, does 로 옮겨도 오류였다
             "another": "사건 {event} 의 효과가 이 기능의 대상과 같은 엔티티 {entity} 의 다른 인스턴스를 바꿉니다. 이 기능에서는 대상이 "
                        "아닌 {entity} 을(를) 효과로도 행의 does 로도 아직 바꾸지 못합니다(언어 안내서 부록 라)"})
# C-21(G5): 기능 파일의 첫 줄. 예전에는 Traceback 이었다(PR #16 의 남은 질문 1).
entry("feature-header", "error", "오류",
      "기능 파일의 첫 줄을 해석하지 못했습니다. 'feature <이름> uses <어휘>' 꼴이어야 합니다: {text!r}", "form", "syntax",
      # 결정 361의 5(C-66). 예전에는 말없이 버렸다
      forms={"trailing": "feature 줄의 글 {rest!r} 은(는) 읽지 않습니다. 이 줄에는 'feature <이름> uses <어휘> grammar: 2' 만 "
                         "적습니다: {text!r}",
             # 결정 371의 2(C-67). 예전에는 뒤의 줄이 앞의 것을 말없이 덮었다
             "twice": "feature 줄을 두 번 적었습니다: {text!r}. feature 줄은 첫 줄에 한 번만 적고, 다른 기능은 다른 파일에 적습니다"})


# C-20 비교(발견 12): drop 에 뜻이 생겨(없으면 사건을 표대로 처리) 깨졌을 때의 동작에 모르는 낱말을 받지 않는다
entry("broken-action", "error", "오류",
      "{id}: 깨졌을 때의 동작(if broken) {text!r} 을(를) 해석하지 못했습니다. drop 과 emit <사건> 만 쓸 수 있습니다",
      "form", "syntax",
      # 221-3 의 답(결정 363, C-66). 예전에는 말없이 받았다
      forms={"opaque": "{id}: 깨졌을 때의 동작(if broken) {text!r} 을(를) 해석하지 못했습니다. opaque 가정에는 emit <사건> 만 쓸 수 "
                       "있습니다",
             "opaque-drop": "{id}: opaque 가정의 if broken 에는 {text} 을 적지 않습니다. 어느 사건이 가정을 깬 것인지 정해지지 않아 버릴 "
                            "사건이 없습니다. emit <사건> 만 적거나, 할 일이 없으면 if broken 줄을 뺍니다",
             # 결정 387(C-70)
             "blank": "{id}: if broken 의 쉼표 앞이나 뒤에 동작이 없습니다. 빈 항목을 지우거나 빠뜨린 emit <사건> 을 적습니다",
             "opaque-next": "{id}: 따로 적은 줄 {text!r} 은(는) 가정의 글로 읽혀 아무 일도 하지 않습니다. 깨졌을 때의 동작은 if broken 줄 "
                            "하나에 모두 적습니다(if broken: emit <사건>, emit <사건>)",
             # 결정 457(C-91). 예전에는 emit 뒤의 빈칸 없는 아무 글을 사건의 이름으로 삼았다
             "call": "{id}: if broken 의 {text!r} 에서 괄호를 빼고 'emit {event}' 으로 적습니다. if broken 의 emit 뒤에는 사건의 이름만 적고, "
                     "사건은 표의 대상의 인스턴스로 나갑니다",
             "name": "{id}: if broken 의 emit 뒤에 적은 {text!r} 은(는) 사건의 이름이 아닙니다. emit 뒤에는 사건의 이름 하나만 적습니다. "
                     "이름은 영문자나 _ 로 시작하고 영문자, 숫자, _ 로만 이어집니다"})


# 어휘의 숨은 기본값과 읽히지 않던 글의 수리(평가 보고서 2026-11-24-proposal-vocabulary-grammar 의 발견 2, 3, 12,
# 소유자 결정 2026-11-24). 어휘에 적혀 있지만 버리던 글을 읽는다. 새 구문은 없다.
entry("define-result", "error", "오류", "정의 {name}: 결과 타입 {result} 은(는) {expect}인데 본문은 {got}입니다",
      "human-file", "syntax",
      parts={"number": "수", "condition": "조건(yes or no)", "value": "수도 조건도 아닌 값",
             "enum": "열거의 값", "entity": "{entity} 개체", "other": "열거도 개체도 아닌 값",
             "yesno": "예·아니오 값", "list": "{entity} 의 목록"},
      # C-86(결정 453): 본문이 열거이지만 결과 타입의 값이 아닌 것. 예전에는 받았다
      forms={"enum-value": "정의 {name}: 본문의 {text} 은(는) 결과 타입 {result} 의 값({values})이 아닙니다",
             "enum-values": "정의 {name}: 본문의 {text} 이(가) 내는 값({got})은 모두 결과 타입 {result} 의 값({values})이어야 합니다"})
entry("vocabulary-owner", "error", "오류",
      "어휘 {name} 의 owner 가 {owner} 입니다. 어휘는 사람이 문장마다 확정하므로 owner: human 이어야 합니다",
      "human-file", "syntax")
entry("effect-twice", "error", "오류",
      "사건 {event} 에 effect: 줄이 둘 이상 있습니다. 사건 하나에는 효과를 하나만 적을 수 있습니다: {text}",
      "human-file", "syntax")


# 한 사건에 걸린 가정과 타이머를 모두 함께 적용하는 수리(PR #45 의 '검사기에서 찾은 것' 4번, 소유자 선별 2026-11-25).
# 예전에는 마지막 하나만 적용했다. 함께 적용할 수 없는 조합(drop 이 섞임)만 오류다. 새 구문은 없다.
guide("if-broken-conflict", "`깨졌을 때의 동작이 맞지 않습니다`",
      "한 사건에 걸린 가정과 타이머 가운데 `drop`이 있는 것과 없는 것이 섞여, 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정해지지 않는다.",
      ["그 사건에 걸린 문장들의 `if broken`이 모두 `drop`을 적거나 모두 적지 않게 맞춘다.",
       "어느 쪽이 맞는지 요청에서 알 수 없으면 질문에 올린다."],
      ["opaque-assumption"], "conditional")
entry("broken-conflict", "error", "오류",
      "{id}: 사건 {event} 에 걸린 {other} 와(과) 깨졌을 때의 동작이 맞지 않습니다. {drop_id} 은(는) drop 으로 사건을 버리고 "
      "{keep_id} 은(는) 표대로 처리하므로, 함께 깨지면 어느 쪽을 따를지 정할 수 없습니다",
      "if-broken-conflict", "syntax")


# C-37 나(goethe 2 1단계): 새 꼴(grammar: 2)의 표지, 수 타입의 한계, 호출 인자의 이름, 단위, 리터럴 0 으로 나눔.
# 새 코드는 지금 있는 §8 행에 묶는다(새 행을 더하지 않는다).
entry("grammar-form", "error", "오류", "{reason}", "form", "syntax",
      parts={"value": "꼴의 표지 grammar: {value} 은(는) 받지 않습니다. 새 꼴의 표지는 grammar: 2 뿐입니다",
             "mismatch": "기능 {feature} 은(는) {feature_form} 인데 어휘 {vocab} 은(는) {vocab_form} 입니다. "
                         "기능과 그 어휘는 같은 꼴이어야 합니다",
             "old": "옛 꼴(표지 없음)", "new": "새 꼴(grammar: 2)",
             # 1단계의 사(결정 140): 옛 꼴은 오류다. 옮기는 길은 이전 도구다
             "retired": "{what} {name} 의 머리줄에 꼴의 표지 grammar: 2 가 없습니다. 표지가 없는 옛 꼴은 더는 받지 않습니다. "
                        "1단계의 꼴로 옮기고 머리줄에 grammar: 2 를 적습니다(이전 도구 tools/migrate_stage1.py, 결정 140)",
             "feature": "기능", "vocabulary": "어휘"})
entry("type-limit", "error", "오류", "타입 {name}: {reason}", "human-file", "syntax",
      parts={"step": "step {step} 은(는) 1 이상이어야 합니다. 단위의 1보다 잘게 재는 양은 더 작은 단위의 타입으로 선언합니다",
             "fraction": "{what} {value} 은(는) 정수가 아닙니다. step 과 한계는 정수입니다",
             "unbounded": "아래 한계와 위 한계가 함께 있어야 합니다. 한계 없는 정수는 선언할 수 없습니다",
             "order": "아래 한계 {lo} 이(가) 위 한계 {hi} 보다 큽니다",
             "form": "한계 {text!r} 을(를) 해석하지 못했습니다. at least, at most, between … and … inclusive, step, "
                     "one of 만 쓸 수 있습니다",
             "builtin": "새 꼴에서는 선언하지 않은 기본 타입 {name} 을(를) 쓸 수 없습니다. 한계가 있는 수 타입을 "
                        "선언해 씁니다",
             # 1단계의 사(결정 146): 수 타입의 밑은 integer 하나다
             "decimal": "decimal 은 없앴습니다. 수 타입의 밑은 integer 하나이고 단위는 integer 뒤에 적습니다"
                        "('type <이름> is integer <단위>, …', 결정 146)",
             "grid": "{what} {value} 이(가) step {step} 의 배수가 아닙니다. step 의 눈금은 0 에서 세므로 한계와 one of 의 "
                     "값은 step 의 배수입니다",
             "outside": "one of 의 값 {value} 이(가) {what} {limit} 밖입니다. one of 의 값은 다른 한계 안에 있어야 합니다",
             "twice": "{what} 을(를) 두 번 적었습니다. 아래 한계, 위 한계, step, one of 는 한 번씩 적습니다",
             "lower": "아래 한계", "upper": "위 한계", "member": "one of 의 값", "step-word": "step",
             "one-of": "one of",
             # C-42(결정 167): 한 one of 안의 겹친 값은 말없이 받지 않는다(열거의 one of 는 vocab-head, vocab-line)
             "one-of-twice": "one of 의 값 {value} 을(를) 두 번 적었습니다. 한 one of 안의 값은 한 번씩 "
                             "적습니다(결정 167)"})
entry("call-args", "error", "오류", "{name} 을(를) 부르는 인자가 맞지 않습니다: {reason}", "names", "syntax",
      parts={"unknown": "{arg} 은(는) {name} 의 매개변수가 아닙니다. 매개변수는 {params} 입니다",
             "twice": "인자 {arg} 이(가) 두 번 있습니다",
             "missing": "매개변수 {arg} 의 인자가 없습니다"})
entry("unit-mismatch", "error", "오류", "단위가 맞지 않습니다: {reason}", "expr", "syntax",
      # 1단계의 사(평가 반복 3바퀴의 문서 고침 후보): 단위의 이름 뒤에 조사를 붙이지 않는다('단위 없음 와(과)' 따위)
      parts={"add": "{op} 의 양쪽 단위가 다릅니다(왼쪽 {a}, 오른쪽 {b}). 더하기, 빼기, 견주기는 같은 단위끼리만 합니다",
             "times": "{op} 의 양쪽에 단위가 있습니다(왼쪽 {a}, 오른쪽 {b}). 결과의 단위를 as <단위> 로 적어야 합니다",
             "store": "{what} 은(는) {want} 인데 식의 단위는 {got} 입니다",
             "none": "단위 없음"})
entry("expr-kind", "error", "오류", "식의 종류가 맞지 않습니다: {reason}", "expr", "syntax",
      parts={"condition": "{text} 은(는) 조건이 아닙니다. 이 자리(표의 when, 문장, where, and·either·not·whenever 의 항)에는 "
                          "비교, 술어, and, either, not 을 씁니다",
             "number": "{text} 은(는) 수가 아닙니다. 산술의 항, 크기를 견주는 비교(at most 따위)의 양쪽, 담는 자리에는 "
                       "수를 씁니다",
             # C-37 라(결정 161, 177): becomes 의 새 값은 수, 열거 값, 예·아니오 값이고 조건은 어느 필드에도 담지 않는다
             "becomes": "{text} 은(는) 조건이라 becomes 의 새 값이 될 수 없습니다. 새 값은 그 필드의 타입의 값(수, 열거 값, "
                        "예·아니오 값)이고 조건은 담지 않습니다",
             "term": "{text} 은(는) equals 와 is not 이 견주는 항이 아닙니다. 양쪽에는 수, 경로, 호출을 쓰고, "
                     "조건끼리는 exactly when 으로 잇습니다",
             "compare": "{a} 와(과) {b} 은(는) 종류가 달라 견줄 수 없습니다. equals 와 is not 은 같은 종류끼리 씁니다",
             # 1단계의 사(PR #172의 남은 질문 (1)4의 권고): 서로 다른 엔티티를 가리키는 참조끼리
             "entities": "{a}({ea}) 와(과) {b}({eb}) 은(는) 서로 다른 엔티티를 가리켜 견줄 수 없습니다. equals 와 is not 은 "
                         "같은 엔티티의 개체끼리 씁니다",
             "argument": "{name} 의 인자 {param} 에 {text} 을(를) 줍니다. 이 매개변수에는 {entity} 개체를 씁니다",
             "key": "{text} 은(는) 조회(<엔티티> of …)의 열쇠가 될 수 없습니다. 열쇠에는 조건이 아닌 값을 씁니다",
             "count": "{text} 은(는) count of 의 사건 인자가 될 수 없습니다. 사건이 가리키는 개체를 씁니다",
             # 결정 495(C-106). 예전에는 탐색이 untracked-count 로 멈추거나, 돌 항목이 없으면 말없이 통과했다
             "count-item": "{text} 은(는) 목록의 항목이라 이름이 없습니다. 누구의 {event} 을(를) 셀지 정해지지 않습니다(결정 495). 범위의 "
                           "{subject} 을(를) 모두 돌려면 'for every {var} in {all}' 로 적고, 하나의 것만 세려면 이름이 있는 개체(표의 "
                           "대상, 참조가 가리키는 개체, 예시에서는 범위의 이름)를 적습니다",
             # 평가 반복 3바퀴(C-43)의 멈춤 가: 식의 sum of, for every, for some 이 모음이 아닌 것을 돎
             "collection": "{text} 은(는) 모음이 아닙니다. sum of, for every, for some 의 in 뒤에는 '<엔티티의 복수형>', "
                           "'<엔티티의 복수형> in <상태>', '<개체>.<목록 필드>', '<목록 필드> of <모음>' 가운데 하나를 "
                           "적습니다",
             "oneof": "{text} 은(는) 열거 값이 아닙니다. is one of 뒤의 이름은 열거 값과 견주고, 수와 견줄 때는 정수 "
                      "리터럴을 씁니다",
             # C-37 라(결정 175): 수 리터럴의 is one of
             "oneof-number": "{text} 은(는) 수가 아닙니다. is one of 뒤의 정수 리터럴은 수와 견줍니다",
             # C-37 라(결정 174): 새 꼴에서 서로 다른 열거끼리의 equals, is not, is one of. C-44(결정 200): 겹치지 않는 열거끼리만
             "enum-value": "{value} 은(는) {text} 의 값({values})이 아닙니다. equals, is not, is one of 는 같은 열거의 "
                           "값끼리 견줍니다",
             "enum-types": "{a}({av}) 와(과) {b}({bv}) 은(는) 겹치는 값이 없는 열거라 견줄 수 없습니다. equals 와 is not 은 "
                           "값이 하나라도 겹치는 열거끼리 씁니다",
             # C-42(결정 161): 새 꼴의 예·아니오 값(yes or no 필드)은 조건이 아니고 equals yes, equals no 로만 견준다
             # 2단계의 바(결정 260의 2): 결과 타입이 yes or no 인 맨 부름도 같은 글이다. {rule} 은 경로면 161, 부름이면 260 이다
             "yesno-bare": "{text} 은(는) 예·아니오 값이라 그대로 조건이 되지 않습니다. 조건에는 '{text} equals yes' 나 "
                           "'{text} equals no' 를 씁니다(결정 {rule})",
             "yesno": "{text}: 예·아니오 값은 '<경로> equals yes' 나 '<경로> equals no' 로만 견줍니다(결정 161)",
             # 2단계의 라(결정 260의 1, 3): 결과 타입이 yes or no 인 부름을 yes, no 와 견주는 그 밖의 꼴(쪽을 바꾼 꼴, is not)
             "yesno-call": "{text}: 예·아니오를 내는 부름은 yes 나 no 와는 '<부름> equals yes' 나 '<부름> equals no' 로만 견줍니다(결정 260). "
                           "부름끼리는 equals 와 is not 으로 견줍니다(결정 275)",
             # C-37 라: 내보내는 사건의 수가 아닌 값(예·아니오 값, 열거 값)
             "value": "{text} 은(는) 사건 {event} 의 값 {name}({type})이 될 수 없습니다. 같은 종류의 값을 싣습니다{hint}",
             # C-37 라(결정 177): does 의 becomes 가 열거 필드와 예·아니오 필드에 담는 값
             "update": "{text} 은(는) {field}({type})의 새 값이 될 수 없습니다. 그 필드의 타입의 값을 담습니다{hint}",
             # C-85(결정 451의 4): 엔티티의 소문자 이름과 같은 열거 값. 예전에는 "lamp 은(는) Lamp.tint(one of red, lamp)의 새 값이 될
             # 수 없습니다" 였다
             "taken": "{text} 은(는) 이 자리에서 {what} 의 열거 값이 아니라 {entity} 개체의 이름으로 읽습니다. 표의 대상, 매개변수, for "
                      "every 따위로 묶은 이름이 같은 이름의 열거 값보다 먼저입니다. 열거 값의 이름을 다르게 합니다",
             # C-54 가: 함수를 부르는 인자와 함수의 결과(갈래의 값)는 그 타입의 값이다
             # {noun} 은 함수나 결정표(C-54 나)
             "fn-argument": "{text} 은(는) {noun} {name} 의 입력 {param}({type})이 될 수 없습니다. 그 타입의 값을 줍니다{hint}",
             # C-61(평가 반복 16바퀴의 오류 11): 예·아니오 값의 자리에 준 조건(결정 161). 예전에는 yes or no 의 자리에 yes or no 를
             # 내는 부름을 줄 수 없다고만 적어 까닭이 되지 않았다. 부름의 답은 이제 담는다(함수와 결정표는 결정 421, 정의는 425)
             "condition-value": ". 비교 같은 조건은 값으로 담지 않으므로, 성립하는 경우와 아닌 경우를 두 행(함수는 두 갈래, 문장은 두 "
                                "문장)으로 나누어 yes 와 no 를 적습니다. 정의와 함수와 결정표를 부른 예·아니오 답은 그대로 담습니다",
             "fn-result": "{text} 은(는) {noun} {name} 의 결과({type})가 될 수 없습니다. 결과 타입의 값을 적습니다"})
# C-59(PR #205 의 남은 질문 2 의 답 (가), 결정 303): 결과가 yes or no 인 함수의 값과 결정표의 result 칸의 yes, no 를 값으로
# 받아, 그것을 알리던 조각 fn-yesno(C-57, 결정 279)와 dc-yesno(C-58, 결정 299 의 3)를 지웠다
entry("zero-divisor", "error", "오류", "{where}: 리터럴 0 으로 나눕니다({op})", "expr", "syntax")
# 결정 397(C-72): 검사기가 근거로 읽지 않는 자리의 since(numeric.unread_sinces). 예전에는 말없이 받았다. 함수와 결정표의 파일은
# function-form 의 since-place 와 since-inner 가 이미 막는다
entry("since-unread", "error", "오류",
      "{where}: {text} 에 붙인 since {refs} 은(는) 검사기가 보지 않습니다. 담는 값의 근거이면 식 전체를 괄호로 묶고 그 뒤에 "
      "적습니다. 식 안쪽의 since 는 리터럴이 아닌 수로 나누는 나눗셈과, 수를 받거나 거절할 수 있거나 requires 가 있는 "
      "함수·결정표의 부름에 붙입니다. 그 밖의 함수·결정표의 부름에는 그 단위의 명제(Pick.I1 처럼)를 근거로 들 때만 붙입니다", "expr", "syntax",
      forms={"condition": "{where}: {text} 에 붙인 since {refs} 은(는) 검사기가 보지 않습니다. 조건과 문장은 값을 담지 않으므로 "
                          "since 는 리터럴이 아닌 수로 나누는 나눗셈과, 수를 받는 함수·결정표의 부름에 붙입니다. 그 밖의 "
                          "함수·결정표의 부름에는 그 단위의 명제(Pick.I1 처럼)를 근거로 들 때만 "
                          "붙입니다. 그런 근거가 아니면 since 를 지웁니다",
             "word": "{where}: {text} 에 붙인 since {refs} 은(는) 검사기가 보지 않습니다. 열거 값과 예·아니오 값과 엔티티에는 넘을 "
                     "한계가 없습니다. since 를 지웁니다"})


# C-37 다(goethe 2 1단계): 어휘와 범위의 새 꼴. 머리는 낱말로 가르고, 사건의 값, 정의의 매개변수와 읽는 것(결정 103),
# 범위의 values 와 bound(결정 108, 109)를 본다. 새 꼴(grammar: 2)의 어휘를 쓰는 파일에서만 난다. 새 코드는 지금 있는
# §8 행에 묶는다(새 행을 더하지 않는다).
entry("vocab-head", "error", "오류", "어휘의 머리를 해석하지 못했습니다: {reason}: {text}", "human-file", "syntax",
      parts={"unknown": "{word} 은(는) 어휘의 머리 낱말이 아닙니다. 머리는 vocabulary, type, entity, define, event 로 "
                        "시작합니다",
             "record": "record 는 아직 받지 않는 꼴입니다(레코드는 4단계)",
             "type-form": "type 줄은 'type <이름> is <바탕>' 꼴이고, 지금 받는 바탕은 integer, yes or no, one of 입니다",
             "type-later": "{base} 은(는) 아직 받지 않는 타입입니다(글과 모음은 4단계)",
             "twice": "{word} {name} 은(는) 이미 앞에 선언되었습니다",
             # C-42(결정 162): 종류가 달라도 같은 이름이면 어느 쪽을 읽을지 말없이 고르게 된다
             "twice-other": "{name} 은(는) 이미 앞에 {other} 로 선언되었습니다. {word} 에는 다른 이름을 씁니다(결정 162)",
             # 결정 501(C-112). 예전에는 범위와 식의 소문자 이름이 말없이 뒤의 것을 가리켰다
             "twice-case": "엔티티 {name} 의 이름이 {line}행의 엔티티 {before} 와(과) 대소문자만 다릅니다. 범위와 식은 둘을 모두 "
                           "{lookup} (으)로 가리키므로 다른 이름을 씁니다(결정 501)",
             "entity-later": "created by 와 removed by 는 아직 받지 않는 꼴입니다(만들고 지우는 엔티티는 4단계)",
             "entity-form": "entity 줄은 'entity <이름>' 꼴입니다",
             # 결정 361의 7(C-66): type 줄의 one of. 예전에는 빈 항목을 말없이 버렸다
             "one-of-blank": "one of 의 쉼표 앞이나 뒤에 값이 없습니다. 값을 하나 이상 쓰고, 여럿이면 쉼표로 이어 씁니다(끝에 쉼표를 "
                             "두지 않음)",
             # 결정 371의 4(C-67). 예전에는 'Red Blue' 를 값 하나로 받았다
             # C-85(결정 451의 1). 예전에는 'one offline, online' 의 값을 fline, online 으로 읽었다
             "one-of-glued": "one of 와 첫 값 사이에 빈칸이 없습니다({value!r}). 'type {name} is one of <값>, <값>' 처럼 one of 뒤를 "
                             "띄어 적습니다",
             "one-of-word": "one of 의 값 {value!r} 을(를) 읽지 못했습니다. 값은 글자, 숫자, 밑줄, 점, 붙임표로 된 한 낱말로 적고, 여럿이면 쉼표로 이어 씁니다"
                            "(one of Red, Blue)",
             "define-name": "매개변수 없는 정의 {name} 은(는) 괄호 없이도 부르므로 {what} 와(과) 이름이 겹치면 안 됩니다. "
                            "다른 이름을 씁니다",
             # 1단계의 사(7-1의 (가), 결정 215): 사건의 이름과 열거 값
             "event-name": "사건 {name} 의 이름이 {what} 와(과) 같습니다. 사건의 이름과 상태·열거 값의 이름은 출력과 글에서 "
                           "어느 쪽인지 갈리지 않으므로 다른 이름을 씁니다(결정 215)",
             "clash-enum": "열거 값 {value}", "clash-entity": "엔티티 {entity} 의 소문자 이름",
             "clash-value": "사건 {event} 의 값 {value}", "clash-now": "now", "clash-yesno": "예·아니오 값 {value}",
             # C-42(결정 167): 열거 타입과 정의의 결과 타입의 one of
             "one-of-twice": "one of 의 값 {value} 을(를) 두 번 적었습니다. 한 one of 안의 값은 한 번씩 "
                             "적습니다(결정 167)",
             # C-44(결정 196): 새 꼴의 열거 값의 이름 yes, no
             "enum-yesno": "열거 값의 이름으로 {value} 을(를) 쓸 수 없습니다. yes 와 no 는 예·아니오 값의 이름이라 다른 "
                           "이름을 씁니다(결정 196)",
             # C-110(결정 500): 결정표의 칸의 any 와 같은 이름
             "enum-any": "열거 값의 이름으로 {value} 을(를) 쓸 수 없습니다. 결정표의 칸에 적은 any 는 그 식을 보지 않는다는 말이라 이 값을 "
                         "가리키지 못하므로 다른 이름을 씁니다(결정 500)"})
entry("vocab-line", "error", "오류", "어휘의 줄을 해석하지 못했습니다: {reason}: {text}", "human-file", "syntax",
      parts={"field": "필드 줄은 '<이름> : <타입>' 이나 '<이름> : <타입> (changes)' 꼴이고, 타입은 이름, yes or no, "
                      "one of …, list of <이름> 입니다",
             "event": "event 아래에는 effect: 줄만 씁니다",
             "define": "정의의 본문은 is 로 시작하고, 그 앞에는 줄을 쓰지 않습니다",
             "none": "{head} 줄 아래에는 줄을 쓰지 않습니다",
             "twice": "엔티티 {entity} 의 필드 {field} 은(는) 이미 앞에 선언되었습니다(결정 162)",
             # C-42(결정 167): 필드의 one of
             "one-of-twice": "one of 의 값 {value} 을(를) 두 번 적었습니다. 한 one of 안의 값은 한 번씩 "
                             "적습니다(결정 167)",
             # C-44(결정 196): 새 꼴의 필드의 one of 에 적은 열거 값의 이름 yes, no
             "enum-yesno": "열거 값의 이름으로 {value} 을(를) 쓸 수 없습니다. yes 와 no 는 예·아니오 값의 이름이라 다른 "
                           "이름을 씁니다(결정 196)",
             # C-110(결정 500): 결정표의 칸의 any 와 같은 이름
             "enum-any": "열거 값의 이름으로 {value} 을(를) 쓸 수 없습니다. 결정표의 칸에 적은 any 는 그 식을 보지 않는다는 말이라 이 값을 "
                         "가리키지 못하므로 다른 이름을 씁니다(결정 500)"})
entry("event-value", "error", "오류", "사건 {event} 의 인자 {name}: {reason}", "human-file", "syntax",
      parts={"unknown": "타입 {type} 이(가) 어휘에 없습니다",
             "builtin": "{type} 은(는) 한계가 없어 사건의 값에 쓸 수 없습니다. 한계가 있는 타입을 선언해 씁니다",
             "inline": "괄호 안에서는 쉼표가 인자를 가르므로 {type} 처럼 쉼표나 한계를 적는 타입은 type 으로 이름을 "
                       "붙여 선언해 씁니다",
             "not-yet": "{type} 은(는) 아직 사건의 값에 받지 않는 타입입니다(글과 모음은 4단계)",
             "entity": "{type} 은(는) 엔티티입니다. 사건이 가리키는 엔티티는 이름만 적습니다",
             "twice": "같은 이름의 인자가 두 번 있습니다",
             # 1단계의 사(5-2)
             "clash": "값의 이름이 {what} 와(과) 같습니다. 받은 값은 행의 식에서 이름으로 읽으므로 다른 이름을 씁니다",
             # 2단계의 바(결정 261): 받는 사건의 값의 이름이 행의 when, does, emits 칸의 문법의 낱말(syntax.ROW_WORDS)
             "word": "값의 이름이 문법의 낱말 {name} 과(와) 같습니다. 받은 값은 행의 식에서 이름으로 읽으므로 다른 이름을 "
                     "씁니다(결정 261)",
             "not-entity": "{name} 은(는) 엔티티의 이름이 아닙니다. 사건이 가리키는 엔티티는 그 엔티티의 소문자 이름으로 적고, "
                           "값은 '이름: 타입'으로 적습니다",
             # 1단계의 사(PR #180 남은 질문 21, 결정 222): 기능이 observes 의 received 에 적은 사건의 엔티티 인자.
             # name 은 대상이 아닌 인자들(other)이나 대상의 소문자 이름(none)이다
             "received-other": "{entities} 을(를) 가리킵니다. 기능 {feature} 이(가) 받는 사건의 엔티티 인자는 표의 대상 "
                               "{subject} 을(를) 가리키는 {var} 하나입니다. 다른 엔티티의 사건은 그 엔티티를 표의 대상으로 "
                               "하는 기능이 받습니다(결정 222)",
             "received-none": "없습니다. 기능 {feature} 이(가) 받는 사건의 엔티티 인자는 표의 대상 {subject} 을(를) 가리키는 "
                              "{var} 하나입니다(결정 222)"})
entry("define-param", "error", "오류", "정의 {name} 의 매개변수 {param}: {reason}", "human-file", "syntax",
      parts={"value": "{type} 은(는) 엔티티가 아닙니다. 정의는 인자로 받은 개체의 필드만 읽으므로(결정 103) 매개변수의 "
                      "타입에는 엔티티를 적습니다",
             "unknown": "타입 {type} 이(가) 어휘에 없습니다",
             "twice": "같은 이름의 매개변수가 두 번 있습니다",
             "untyped": "{param} 은(는) 엔티티의 이름이 아니고 타입도 적지 않았습니다. 정의는 인자로 받은 개체의 필드만 "
                        "읽으므로(결정 103) '{param}: <엔티티>' 처럼 엔티티 타입을 적습니다"})
entry("define-reads", "error", "오류", "정의 {name}: {reason}. 정의는 인자로 받은 개체의 필드만 읽습니다(결정 103)",
      "human-file", "syntax",
      parts={"count": "count of 를 읽습니다", "now": "now 를 읽습니다",
             "collection": "모든 {entity} 의 모음을 읽습니다",
             "name": "매개변수가 아닌 이름 {text} 을(를) 읽습니다"},
      # C-85(결정 451의 3)
      forms={"inline-value": "정의 {name}: {text} 은(는) 정의 {owner} 의 결과 타입에 바로 적은 값이라 식에 쓸 수 없습니다. 'type <이름> is "
                             "{result}' 로 이름을 붙여 선언하고, 결과 타입에는 그 이름을 적습니다"})
entry("define-cycle", "error", "오류", "정의 {name}: {path} 처럼 자기 자신을 다시 부릅니다. 값이 정해지지 않습니다",
      "human-file", "syntax")
entry("world-values", "error", "오류", "범위 파일의 values 줄을 해석하지 못했습니다: {text} ({reason})", "human-file",
      "syntax",
      parts={"form": "'values <타입>: <값>, <값>' 이나 'values <타입>: all' 꼴이어야 합니다",
             "unknown": "어휘에 없는 타입 {type}",
             "kind": "{type} 은(는) 수 타입도 열거 타입도 아닙니다. values 는 수와 열거 타입에만 적습니다",
             "member": "{value} 은(는) 타입 {type} 의 값이 아닙니다({allowed})",
             "fraction": "{value} 은(는) 정수가 아닙니다",
             "twice": "값 {value} 이(가) 두 번 있습니다",
             "line-twice": "타입 {type} 의 values 줄이 둘 이상 있습니다",
             "empty": "값이 없습니다",
             "too-many": "타입 {type} 의 값이 {n}개라 all 로 열 수 없습니다. all 은 값이 1000개 이하인 타입에만 씁니다"})
entry("world-bound", "error", "오류", "범위 파일의 bound 줄을 해석하지 못했습니다: {text} ({reason})", "human-file",
      "syntax",
      parts={"form": "'bound <엔티티>.<필드>: up to <수>' 꼴이어야 합니다",
             "unknown": "{entity} 에 없는 필드 {field}",
             "kind": "{entity}.{field} 은(는) 한계가 있는 수 타입의 필드가 아닙니다",
             "changes": "{entity}.{field} 은(는) (changes) 필드가 아닙니다. bound 는 (changes) 수 필드에만 적습니다",
             "outside": "{n} 이(가) {type} 의 한계 {lo}~{hi} 밖입니다",
             "twice": "{entity}.{field} 의 bound 줄이 둘 이상 있습니다",
             "initial": "{entity} {id} 의 처음 값 {value} 이(가) bound {n} 을(를) 넘습니다"})
# 1단계의 사(결정 190): 새 꼴에서는 받는 사건을 모두 어휘에 선언한다. 읽을 때의 오류다(기록 형식 2판의 undeclared 와 같은 까닭)
entry("received-undeclared", "error", "오류",
      "observes 의 수신 사건 {event} 이(가) 어휘 {vocab} 에 선언되어 있지 않습니다. 받는 사건은 모두 어휘에 "
      "'event {event}(<대상>)' 처럼 선언합니다(결정 190)", "names", "syntax",
      # 평가 반복 24바퀴의 오류 5(C-83): received 에 적은 none, nothing. 예전에는 event none(<대상>) 을 선언하라고 했다. emitted 의
      # 같은 낱말(emitted-none)과 같은 글이다
      forms={"none": "observes 의 received 에 적은 {event} 은(는) 사건 이름이 아닙니다. 받는 사건이 없으면 received 줄을 뺍니다"})
# 평가 반복 9바퀴의 설계 변경 9-2의 답 (가)(결정 251, C-51): observes 의 state 줄의 모르는 이름과 어휘에도 observes 에도
# 없는 사건의 count of. 예전에는 앞의 것을 말없이 받고 뒤의 것은 lint 의 count-unknown-event 주의만 냈다. 글은 in 칸의
# 모르는 상태(unknown-state)와 맞췄다
entry("state-undeclared", "error", "오류",
      "observes 의 state 에 적은 {name} 의 {entity} 은(는) 어휘 {vocab} 에 없는 엔티티입니다. state 에는 어휘의 "
      "엔티티({entities})의 필드를 '<엔티티>.<필드>' 로 씁니다", "names", "syntax",
      forms={"field": "observes 의 state 에 적은 {name} 의 {field} 은(는) {entity} 에 없는 필드입니다. state 에는 "
                      "{entity} 의 필드({fields}) 가운데 이 기능이 바꾸는 것을 '{entity}.<필드>' 로 씁니다",
             "path": "observes 의 state 에 적은 {name!r} 은(는) '<엔티티>.<필드>' 꼴이 아닙니다. state 에는 어휘 {vocab} 의 "
                     "필드를 '<엔티티>.<필드>' 로 씁니다",
             # 평가 반복 11바퀴의 설계 변경 11-3의 답 (가)(결정 266, C-55): none 은 줄 전체가 none 일 때만 받는다. 예전에는
             # 다른 이름과 섞인 none 을 말없이 버렸다
             "none": "observes 의 state 에 적은 none 은(는) 줄 전체가 none 하나일 때만 씁니다. 바꾸는 필드가 없으면 줄 전체를 "
                     "'state : none' 으로 쓰고, 바꾸는 필드가 있으면 none 을 빼고 '<엔티티>.<필드>' 만 씁니다"})
# 결정 398(C-72): 이 기능이 바꾸는 필드가 state 줄에 빠졌다(syntax.changed_fields). 예전에는 말없이 받았다. fields 는 빠진 필드마다
# 바꾸는 곳을 붙인 글이다. 이름의 잘못(state-undeclared)이 아니라 줄을 덜 적은 것이라 '4절의 형식'의 행에 둔다
entry("state-missing", "error", "오류",
      "observes 의 state 에 이 기능이 바꾸는 {fields} 이(가) 없습니다. 'state : {state}' 이라고 적습니다. state 에는 이 기능이 바꾸는 "
      "필드를 모두 적습니다",
      "form", "syntax",
      # 결정 400(C-73): state 줄이 아예 없는 기능. 예전에는 받았다
      forms={"line": "observes 에 state 줄이 없습니다. 'state : {state}' 이라고 적습니다. state 에는 이 기능이 바꾸는 필드를 "
                     "모두 적고, 없으면 none 을 적습니다"})
# 평가 반복 11바퀴의 설계 변경 11-1의 답 (가)(결정 264, C-55): 가정과 타이머가 제약하는 사건(콜론 앞)은 observes 의 received
# 에, only after 뒤의 사건은 received 나 emitted 에 있어야 한다. 콜론 앞의 빈 항목도 같은 코드다. 예전에는 말없이 받았다(모르는
# 사건의 횟수는 늘 0 이라 그 가정은 늘 지켜지거나 늘 깨졌다). 글은 옆 자리의 state-undeclared(결정 251)와 observes-empty
# (결정 256)에 맞췄다. 겹친 이름(Go, Go)은 예전처럼 받는다
entry("assumption-event", "error", "오류",
      "{what} {id} 의 콜론 앞에 적은 {event} 은(는) observes 의 received 에 없는 사건입니다. 콜론 앞에는 이 기능이 받는 "
      "사건({received}) 가운데 제약할 것을 씁니다", "references", "syntax",
      forms={"after": "{what} {id} 의 only after 뒤에 적은 {event} 은(는) observes 의 received 에도 emitted 에도 없는 "
                      "사건입니다. only after 뒤에는 이 기능이 받거나 내보내는 사건({events}) 가운데 하나를 씁니다",
             "empty": "{what} {id} 의 콜론 앞의 쉼표 앞이나 뒤에 사건이 없습니다. 콜론 앞에는 observes 의 received 의 사건을 "
                      "쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)"},
      parts={"assumption": "가정", "timer": "타이머"})
entry("count-undeclared", "error", "오류",
      "{where}: count of {event} 의 {event} 은(는) 어휘 {vocab} 에도 observes 에도 없는 사건입니다. count of 에는 어휘에 "
      "선언한 사건이나 observes 에 적은 사건을 씁니다", "names", "syntax")
entry("values-missing", "error", "오류", "받는 사건 {event} 의 값 {name}: {reason}", "human-file", "syntax",
      parts={"missing": "수 타입 {type} 에 범위 {world} 의 values 줄이 없습니다. 받는 사건의 값의 수 타입은 범위가 values "
                        "로 열어야 합니다(결정 108. yes or no 와 열거 타입은 values 줄이 없으면 선언된 전체로 엶, 결정 150)"})

# C-37 라: 표의 새 꼴. 7칸 행(# in on when next does emits)과 reactions 표(결정 102), 이름의 묶음(결정 113),
# 갱신의 세 낱말과 for every(결정 114), does 와 효과(결정 135), when 칸의 any(결정 168)
entry("row-form", "error", "오류", "{place}: {reason}", "form", "syntax",
      parts={"always": "새 꼴의 행(7칸 행과 reactions 표의 행)에서 조건이 없으면 when 칸에 any 를 적습니다. always 는 "
                       "문장의 낱말입니다(결정 168)",
             "per": "{text!r}: per line 은 없앴습니다. 내보냄을 줄마다 펼치려면 'for every <이름> in <모음>: <사건>(…)' 으로 "
                    "적습니다(결정 114)",
             "emit": "내보냄 {text!r} 은(는) '<사건>(<이름>: <식>, …)' 꼴이 아닙니다. 값이 없어도 괄호를 적습니다(언어 안내서 5장)",
             "does": "갱신 {text!r} 은(는) '<대상>.<필드> becomes <식>', '… increases by <식>', '… decreases by <식>' 꼴이 "
                     "아닙니다. 갱신이 없으면 nothing 을 적고, 여럿이면 ; 로 가릅니다",
             "every-becomes": "갱신 {text!r}: for every 안에서는 becomes 를 쓰지 않습니다. 같은 필드에 여러 번 닿는 갱신은 "
                              "increases by 와 decreases by 끼리만 더합니다(결정 114)",
             "cells": "칸 수가 맞지 않습니다({n}). reactions 표의 행은 번호, on, when, does, emits 의 다섯 칸이고, 끝은 번호, "
                      "on, 끝의 세 칸입니다",
             # 1단계의 사(결정 168의 3): 새 꼴의 생애 주기 표에 6칸 행을 쓰지 않는다
             "six": "6칸 행은 옛 꼴의 행입니다. 새 꼴의 생애 주기 표의 행은 7칸(# in on when next does emits)이고, 조건이 "
                    "없으면 when 칸에 any, 갱신이 없으면 does 칸에 nothing 을 적습니다(결정 168)",
             "both": "feature 는 lifecycle 표와 reactions 표 가운데 하나만 가집니다(결정 102)",
             # 14-2 의 답 (가)(사용자가 2026-12-21 에 정함): 새 꼴의 표의 머리 행은 열의 이름과 차례가 정해져 있다
             "head-row": "머리 행 '{text}' 이(가) 정해진 머리 행 '{want}' 과(와) 다릅니다. 행의 칸은 이 차례로 읽으므로 머리 "
                         "행도 이 열 이름과 차례로 적습니다",
             # 203-1 의 답 (가)(사용자가 2026-12-22 에 정함, 결정 293 의 이웃): 머리 행이 없는 표와 행 뒤의 머리 행
             "head-missing": "표에 머리 행이 없습니다. 행 {rid} 보다 먼저 머리 행 '{want}' 을(를) 적습니다. 행의 칸은 "
                             "머리 행의 차례로 읽습니다",
             "head-after": "머리 행 '{text}' 이(가) 행 {rid} 뒤에 있습니다. 머리 행은 표의 첫 행보다 먼저 적습니다",
             # C-79(평가 반복 22바퀴의 오류 2)
             "row-id": "행 '{text}' 의 번호가 비었습니다. 첫 칸에 표 안에서 겹치지 않는 번호를 적습니다",
             # 22-1 의 답(사용자가 2026-12-29 에 정함, 결정 432): 표의 행의 규칙은 세 표에서 같다. 번호의 글은 decision-form 의 것과 같다
             "row-bar": "행 '{text}' 은(는) 세로 막대 하나로 열고 하나로 닫아야 합니다",
             "row-number": "행의 번호 {text!r} 은(는) 1 이상의 정수가 아닙니다",
             "header": "reactions 표의 머리는 'reactions <엔티티>' 입니다: {text!r}",
             # 1단계의 사(PR #172의 남은 질문 (1)5의 권고)
             "path": "새 꼴의 lifecycle 머리줄은 대상을 'lifecycle <엔티티>.<필드>' 로 적습니다: {text!r}",
             # 9-2의 답 (가)(결정 251, C-51): 콜론 없는 resting 과 resting 이 없는 머리줄. 예전에는 머무는 상태가 없는 표로 받았다
             "resting-colon": "새 꼴의 lifecycle 머리줄은 머무는 상태를 'resting: <상태>, …' 로 적습니다. resting 바로 "
                              "뒤에 콜론을 붙입니다: {text!r}",
             "resting-missing": "새 꼴의 lifecycle 머리줄은 대상 뒤에 머무는 상태를 'resting: <상태>, …' 로 "
                                "적습니다: {text!r}",
             "collection": "{text!r}: for every 는 모음을 돕니다. in 뒤에는 '<엔티티의 복수형>', '<엔티티의 복수형> in <상태>', "
                           "'<개체>.<목록 필드>', '<목록 필드> of <모음>' 가운데 하나를 적습니다"})
entry("row-update", "error", "오류", "{place}: 갱신 {text!r}: {reason}", "form", "syntax",
      parts={"target": "does 는 표의 대상 {var} 의 필드만 갱신합니다. 다른 엔티티의 수 필드는 내보내는 사건의 효과(어휘의 effect:)로 "
                       "늘리고 줄입니다(결정 112, 135)",
             # 평가 반복 59바퀴의 59-1(C-112). 예전에는 둘 다 target 이거나 꼴의 오류라, 말대로 효과로 옮겨도 오류였다
             "another": "does 는 표의 대상 {var} 의 필드만 갱신합니다. 대상과 같은 엔티티의 다른 인스턴스는 사건의 효과(effect:)로도 "
                        "아직 바꾸지 못합니다(언어 안내서 부록 라)",
             "item": "does 는 표의 대상 {var} 의 필드만 갱신합니다. 대상의 목록의 항목은 사건의 효과(effect:)로도 아직 바꾸지 "
                     "못합니다(언어 안내서 부록 라)",
             "state": "상태 필드 {field} 은(는) next 칸이 바꿉니다",
             # C-111(평가 반복 57바퀴): changes 는 그것만 붙이면 풀리는 갱신에만 쓴다(table.update_problem). 예전에는 없는 필드와, 붙여도 바꿀 수 없는
             # 필드에도 이 글이었다
             "changes": "{entity}.{field} 은(는) (changes) 필드가 아닙니다. (changes) 가 붙은 필드만 바뀝니다(언어 안내서 2장)",
             "unknown": "{entity} 에는 필드 {field} 이(가) 없습니다. {entity} 의 필드는 {fields} 입니다",
             "no-fields": "{entity} 에는 필드 {field} 이(가) 없습니다. 어휘의 entity {entity} 아래에 적은 필드가 없습니다",
             "number": "{entity}.{field} 은(는) 수, 열거, 예·아니오 필드가 아닙니다. does 의 갱신은 지금 이 세 가지 필드만 "
                       "받습니다",
             # C-37 라(결정 177): 열거 필드와 예·아니오 필드의 갱신
             "becomes": "{entity}.{field} 은(는) 수 필드가 아닙니다. 열거 필드와 예·아니오 필드는 becomes 로만 갱신합니다",
             # 부름이 아닌 새 값에 붙인 것만이다. 부름을 감싼 since 는 emits 에서처럼 받거나 since-unread 다(결정 420, C-77). 까닭의 글은
             # C-78(평가 반복 21바퀴의 오류 3)이 고쳤다. 예전에는 수 필드가 아니라서라고 했다
             "word-since": "{entity}.{field} 에 담는 새 값이 수도 부름도 아니라서 since 근거를 붙이지 않습니다(결정 109, 169, 420)",
             "twice": "필드 {field} 을(를) 한 행에서 두 번 갱신합니다. 같은 필드는 한 행에서 한 번만 갱신합니다(언어 안내서 5장)",
             "effect": "필드 {field} 을(를) 내보내는 사건 {event} 의 효과도 바꿉니다. 한 전이에서 같은 필드를 does 와 어휘의 "
                       "효과가 함께 바꿀 수 없습니다(결정 135)"})
entry("row-emit", "error", "오류", "{place}: 내보내는 사건 {event}: {reason}", "form", "syntax",
      parts={"undeclared": "어휘에 선언되지 않은 사건은 값을 실을 수 없습니다",
             "twice": "인자 {name} 이(가) 두 번 있습니다",
             "unknown": "{name} 은(는) 이 사건의 인자가 아닙니다. 인자는 {allowed} 입니다",
             "entity": "엔티티 인자 {name} 은(는) 행의 대상 {subject} 이(가) 아니라 {entity} 을(를) 가리키므로 이름으로 "
                       "적습니다(결정 113)",
             # 결정 396(C-72). 예전에는 말없이 받았다
             "subject": "{name} 은(는) 행의 대상 {subject} 입니다. 행의 대상은 emits 에 적지 않습니다(결정 113). {name} 을(를) "
                        "지웁니다",
             # 결정 492(C-106). 예전에는 말없이 받았다
             "item": "{name} 은(는) 행의 대상 {subject} 을(를) 적는 자리인데 {text} 은(는) 목록의 항목이라 이름이 없습니다. 누구의 "
                     "사건인지 정해지지 않습니다(결정 492). 범위의 {subject} 을(를) 모두 돌려면 'for every {var} in {all}' 로 적고, "
                     "항목의 값을 실으려면 {name} 을(를) 지우고 사건의 값으로 싣습니다",
             "missing": "값 {name} 이(가) 없습니다. 사건이 싣는 값은 모두 이름을 붙여 적습니다(언어 안내서 5장)",
             # 1단계의 사(PR #180 남은 질문 49, 결정 227): observes 의 emitted 에만 적은 사건(결정 190)의 이름. place 는 observes.
             # what 은 vocab-head 의 clash-enum 이나 clash-yesno(예·아니오 값 yes, no. 남은 질문 69, 결정 234)다
             "enum-name": "이름이 어휘 {vocab} 의 {what} 와(과) 같습니다. 사건의 이름과 상태·열거 값의 이름은 출력과 글에서 "
                          "어느 쪽인지 갈리지 않으므로 다른 이름을 씁니다(결정 215, 227)",
             # 1단계의 사(PR #180 남은 질문 38, 결정 226): 가정과 타이머의 if broken 의 emit. place 는 '<문장 번호> if broken'
             "broken-entity": "엔티티 인자 {names} 은(는) 표의 대상 {subject} 이(가) 아니라 {entities} 을(를) 가리킵니다. if "
                              "broken 의 emit 은 인자를 적지 않고 표의 대상의 인스턴스로 내보내므로, 대상을 가리키는 엔티티 "
                              "인자가 있는 사건을 씁니다(결정 113, 226)",
             # 1단계의 사(PR #180 남은 질문 68, 결정 233): if broken 의 emit 이 엔티티 인자가 없는 사건(인자가 없거나 값만 실음)
             "broken-none": "엔티티 인자가 없습니다. if broken 의 emit 은 인자를 적지 않고 표의 대상의 인스턴스로 내보내므로, "
                            "대상을 가리키는 엔티티 인자가 있는 사건을 씁니다(결정 226, 233)",
             # C-78(평가 반복 21바퀴의 21-1, 결정 426): 효과가 있는 사건을 내보내는 if broken. 예전에는 효과가 말없이 빠졌다
             "broken-effect": "효과(effect)가 있는 사건은 표의 행의 emits 에서만 내보냅니다. if broken 에는 효과가 없는 사건을 따로 두어 "
                              "적고, 상태를 바꾸는 효과는 행이 내보내는 사건에 적습니다(결정 426)",
             # 1단계의 사(PR #180 남은 질문 79, 결정 239): 행의 emits 칸의 엔티티 인자가 없는 사건(인자가 없거나 값만 실음).
             # 결정 233 의 broken-none 과 맞춘다. 예전에는 받아 탐색이 Incremented(c1) 을 냈다
             "none": "엔티티 인자가 없습니다. 행의 emits 는 사건을 표의 대상의 인스턴스로 내보내므로, 대상을 가리키는 엔티티 "
                     "인자가 있는 사건을 씁니다(결정 233, 239)"})
entry("row-name", "error", "오류", "{place}: {reason}", "names", "syntax",
      parts={"unbound": "이름 {name} 은(는) 이 행에서 묶이지 않습니다. 행에서 쓰는 이름은 대상({var}), on 칸의 사건이 모두 "
                        "싣는 값({values}), for every 의 변수, 열거 값, 매개변수 없는 정의입니다(결정 113)",
             "common": "이름 {name} 은(는) on 칸의 사건 가운데 {events} 이(가) 같은 이름과 같은 타입으로 싣지 않습니다. on 칸에 "
                       "사건이 여럿이면 모든 사건이 싣는 값만 씁니다(결정 113)",
             # on 칸의 빈 항목(평가 반복 9바퀴의 오류 5, C-50). 예전에는 'on 칸의 사건 가운데  이(가)'(빈 이름)였다
             "empty-on": "이름 {name} 을(를) 묶을 수 없습니다. on 칸의 쉼표 앞이나 뒤에 사건이 없습니다. on 칸에는 받는 사건을 "
                         "쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "shadow": "for every 의 변수 {name} 은(는) 이 행에서 이미 묶인 이름(대상이나 받은 사건의 값)입니다. 다른 이름을 "
                       "씁니다"})
# 1단계의 사(6-2의 (가), 결정 214): 새 꼴의 lifecycle 표의 next 칸의 모르는 상태. 예전에는 lint 의 주의였다
entry("next-unknown-state", "error", "오류",
      "lifecycle #{rid}: next 칸의 {state} 은(는) 어휘에 없는 상태입니다. next 칸에는 {field} 의 상태({states}) 가운데 "
      "하나를 씁니다", "references", "syntax")
# 1단계의 사(PR #180 남은 질문 35, 결정 225): 새 꼴의 표(lifecycle, reactions)의 겹친 행 번호. 예전에는 lint 의 주의였다
# (결정 210 의 2 의 duplicate-statement-id 와 같은 꼴). table 은 표의 이름이다
entry("duplicate-row-id", "error", "오류", "{table} 의 행 번호 #{rid} 이(가) 여러 행에 쓰였습니다. 행 번호는 표 안에서 한 번만 "
      "씁니다", "form", "syntax")


# ───────────────────────── 구역: lint (조용히 받던 입력의 경고, G9와 발견 13) ─────────────────────────
# 종료 코드는 바꾸지 않는다. 사람용 출력에서는 맨 앞의 '주의: …' 줄이다.

zone("lint")
entry("count-unknown-event", "warning", "주의",
      "{where}: count of {event} 의 사건 {event} 이(가) observes 에 없어서 그 횟수는 늘 0 입니다", "silent")
entry("count-over-cap", "warning", "주의",
      "{where}: 사건 횟수는 {cap} 에서 멈추므로(포화) '{op} {n}' 비교는 실제 횟수와 다를 수 있습니다", "saturated",
      # C-48(평가 반복 7바퀴의 오류 1): 횟수끼리 견주거나 횟수를 더한 비교(form="terms"). 주의가 참인 문장에도 붙으므로
      # 할 일은 "줄을 고친다"(silent)가 아니라 포화의 행(보고에 적고, 지우거나 약하게 고치지 않음)이다(C-48 의 독립 검토)
      forms={"terms": "{where}: 사건 횟수는 {cap} 에서 멈추므로(포화) 횟수 {events} 을(를) 더하거나 견주는 '{op}' 비교는 "
                      "실제 횟수와 다를 수 있습니다",
             # C-50(평가 반복 9바퀴의 오류 1): 횟수를 필드와 견주는 비교와, does 와 emits 칸(담는 자리의 값)이 읽는 횟수
             "field": "{where}: 사건 횟수는 {cap} 에서 멈추므로(포화) 횟수 {events} 을(를) 필드와 견주는 '{op}' 비교는 "
                      "실제 횟수와 다를 수 있습니다",
             # 2단계의 마(PR #205 의 넘길 것 6): 횟수와 필드가 같은 쪽에 섞인 비교. 거짓으로 통과할 수 있는 쪽에만 낸다
             "mixed": "{where}: 사건 횟수는 {cap} 에서 멈추므로(포화) 횟수 {events} 을(를) 필드와 섞은 '{op}' 비교는 "
                      "실제 횟수로는 성립하지 않아도 통과할 수 있습니다",
             # 다를 수 있는 것은 그 칸이 횟수를 읽어 정한 값(필드의 값, 내보낸 값)과 그 값의 타입의 한계 확인이다(독립 검토)
             "cell": "{where}: 사건 횟수는 {cap} 에서 멈추므로(포화) {cell} 칸이 횟수 {events} 을(를) 읽어 정한 값과 "
                     "그 값의 한계 확인은 실제 횟수와 다를 수 있습니다"})
# 어휘에 없는 emitted 의 사건과, emitted 에 없는 사건을 내보내는 if broken(18-1 의 답, 결정 361의 10, C-66). 받는 것은 그대로이고
# (결정 190, 226) 주의만 낸다. 한 줄(기능의 emitted, 가정이나 타이머)에 하나씩, 사건을 모아 적는다. 예전에는 아무 말이 없었다
entry("emitted-undeclared", "warning", "주의",
      "observes 의 emitted 에 적은 {events} 은(는) 어휘 {vocab} 에 선언되어 있지 않습니다. 견줄 선언이 없어 이름이 틀렸는지는 보지 "
      "못합니다", "silent")
entry("broken-unlisted", "warning", "주의",
      "{what} {id} 의 if broken 이 내보내는 {events} 이(가) observes 의 emitted 에 없습니다", "silent",
      parts={"assumption": "가정", "timer": "타이머"})
# 1단계의 사(3-1): 받는 사건과 쉬는 상태의 목록에 같은 이름을 두 번(판정은 그대로라 주의다)
entry("listed-twice", "warning", "주의", "{where} 에 {name} 을(를) 두 번 적었습니다. 한 번만 적습니다", "silent",
      parts={"received": "observes 의 received", "resting": "lifecycle 머리줄의 resting:"})
# 194-2(소유자가 2026-12-19에 직접 정함, 결정 276, C-56): 가정과 타이머의 콜론 앞에 같은 이름을 겹쳐 적은 것(Resume, Resume).
# 판정과 셈은 그대로다. 겹친 이름은 그 사건이 한 번 일어날 때마다 적은 수만큼 at most 의 셈에 들어가므로(model.constraint_ok)
# 글이 그것을 말한다. 예전에는 말없이 받았다(C-55의 결정 264의 3)
entry("assumption-twice", "warning", "주의",
      "{what} {id} 의 콜론 앞에 {name} 을(를) {n}번 적었습니다. {name} 은(는) 한 번 일어날 때마다 at most {max} in total 의 "
      "셈에 {n}번 들어갑니다. 그렇게 셀 뜻이 아니면 한 번만 적습니다", "silent",
      parts={"assumption": "가정", "timer": "타이머"})
entry("comment-in-text", "warning", "주의",
      "-- 앞에 빈칸이 없어 낱말 중간부터 주석으로 잘렸습니다: {text!r}", "silent")   # 파일과 줄은 자리(location)에 있다
entry("requires-unknown-kind", "warning", "주의",
      "{id}: requires 의 {kind!r} 은(는) 증거의 종류(proved, checked, tested, monitored, assumed)가 아닙니다. "
      "쉼표가 빠졌을 수 있습니다", "silent")
entry("log-unknown-event", "warning", "주의",
      "로그 {no}번째 줄의 수신 사건 {event} 은(는) 이 기능의 observes 에 없어서 상태와 횟수를 바꾸지 않습니다. 시각은 지난 것으로 보고, "
      "다음 수신 사건 앞까지 나온 출력 가운데 진술이 요구한 적 없는 것은 견주지 않습니다", "silent",
      # C-99(결정 473): 이름마다 한 번 낸다
      forms={"sent": "로그 {no}번째 줄의 출력 {event} 은(는) 이 기능의 emitted 에도 어휘에도 없어 꼴과 효과를 보지 못하고 다른 기능의 "
                     "출력으로 셌습니다. 이름이 맞는지 봅니다"})
# C-96(평가 반복 34바퀴의 오류 3): 예전에는 "아무 일도 일으키지 않습니다"였다. 그 줄 하나로 시각이 지나 기한이 판정되고 증거가 남을 수 있어 사실이 아니었다.
# 아래의 두 주의도 같았고, "판정에 넣지 않았습니다"도 사실이 아니었다(그 사건에 걸린 가정을 판정하고, 뒤의 출력을 견준다)
# 받는 사건이지만 표에 그 칸의 행이 없는 걸음. 판정은 그대로 두고(그 걸음은 상태와 횟수를 바꾸지 않는 걸음) 주의로 적는다.
# 예전에는 말없이 '위반 없음'이었다(평가 반복 8바퀴의 오류 13, C-49). check 는 그 표를 닫힘 검사의 오류로 멈춘다
# 그 걸음이 drop 없는 가정을 깨 if broken 의 경보를 기대에 넣었으면(평가 반복 10바퀴의 오류 3, C-52) 글이 그것을 말한다
# (꼴 alert, lifecycle-alert. 평가 반복 11바퀴의 오류 2, C-55)
entry("log-no-row", "warning", "주의",
      "로그 {no}번째 줄의 수신 사건 {event} 에 맞는 reactions 표의 행이 없어 상태와 횟수를 바꾸지 않았습니다"
      "(check 의 reactions-missing). 시각은 지난 것으로 봅니다", "silent",
      forms={"lifecycle": "로그 {no}번째 줄의 수신 사건 {event} 에 맞는 lifecycle 표의 행이 상태 {state} 에 없어 상태와 횟수를 "
                          "바꾸지 않았습니다(check 의 empty-cell). 시각은 지난 것으로 봅니다",
             "alert": "로그 {no}번째 줄의 수신 사건 {event} 에 맞는 reactions 표의 행이 없습니다(check 의 reactions-missing). "
                      "상태는 그대로이고 {whose} 경보 {alerts} 을(를) 판정했습니다. 시각은 지난 것으로 봅니다",
             "lifecycle-alert": "로그 {no}번째 줄의 수신 사건 {event} 에 맞는 lifecycle 표의 행이 상태 {state} 에 "
                                "없습니다(check 의 empty-cell). 상태는 그대로이고 {whose} 경보 {alerts} 을(를) 판정했습니다. "
                                "시각은 지난 것으로 봅니다"})
# impossible 행에 닿은 걸음. 판정은 그대로 두고(그 걸음은 상태와 횟수를 바꾸지 않는 걸음) 주의로 적는다. 예전에는 말없이 '위반
# 없음'이었다(평가 반복 9바퀴의 오류 4, C-50). check 가 그 행을 impossible-reached 로 알린다고 적지 않는다. 로그가 깬 가정이
# 근거인 행은 check 의 탐색이 닿지 않는다(가정 아래의 사건만 넣음. 독립 검토)
# 그 걸음의 if broken 경보를 판정했으면 꼴 alert 이다(평가 반복 11바퀴의 오류 2, C-55. log-no-row 와 같음)
entry("log-impossible-row", "warning", "주의",
      "로그 {no}번째 줄의 수신 사건 {event} 이(가) {table} #{rid} 의 impossible 행에 닿아 상태와 횟수를 바꾸지 "
      "않았습니다. 진술은 이 걸음이 일어나지 않는다고 적었습니다. 시각은 지난 것으로 봅니다", "silent",
      forms={"alert": "로그 {no}번째 줄의 수신 사건 {event} 이(가) {table} #{rid} 의 impossible 행에 닿았습니다. 진술은 이 "
                      "걸음이 일어나지 않는다고 적었습니다. 상태는 그대로이고 {whose} 경보 {alerts} 을(를) 판정했습니다. "
                      "시각은 지난 것으로 봅니다"})


# ───────────────────────── 구역: model (식의 평가) ─────────────────────────

zone("model")
entry("unknown-name", "error", "오류", "알 수 없는 이름: {name}", "names", "eval",
      # C-48(평가 반복 7바퀴의 오류 6): 모음의 자리(for every, for some, sum of 의 in 뒤)에 쓴 모르는 이름
      forms={"collection": "알 수 없는 이름: {name}. 모음은 엔티티 이름의 소문자 뒤에 s 만 붙여 부릅니다"
                           "(영어의 복수형이 달라도 s 만. Copy 의 모음은 copys)"})
entry("unknown-define", "error", "오류", "어휘에 없는 정의: {name}", "names", "eval",
      # C-76(평가 반복 20바퀴의 오류 8): 같은 폴더의 함수나 결정표를 어휘의 글이 부른 것. 예전에는 위의 글이었다
      forms={"unit": "{place}에서는 함수와 결정표를 부르지 못합니다: {name}. 셈을 거기에 바로 적거나, 기능의 식에서 부릅니다"},
      parts={"define": "어휘의 정의", "effect": "사건의 효과"})
entry("unknown-field", "error", "오류", "알 수 없는 필드: {name}", "names", "eval",
      # 평가 반복의 발견 12: 다른 엔티티를 가리키는 필드 뒤에 이은 .필드(machine.drawer.total). 잇는 꼴은 2단계다
      forms={"path": "알 수 없는 필드: {name}. {path} 의 값은 {entity} 의 인스턴스 이름이라 .{name} 을(를) 바로 붙이지 "
                     "못합니다. 어휘에 {entity} 을(를) 받는 정의를 두고 {lookup} of {path} 를 그 인자로 넘겨 읽습니다",
             # C-66(평가 반복 18바퀴의 오류 6): 표의 대상이 아닌 인스턴스에 바로 붙인 .필드. example-expect 의 field 와 같은 글이다
             "instance": "{instance}.{name} 을(를) 읽지 못했습니다. {instance} 은(는) 표의 대상 {subject} 의 인스턴스가 아니라 "
                         "{entity} 의 인스턴스라서 .필드를 바로 붙이지 못합니다. {lookup} of {instance} 로 찾아 정의의 인자로 "
                         "넘기거나 for some 으로 고릅니다",
             # 결정 411(C-75): 개체를 받는 매개변수에 그 이름을 넘긴 것. 예전에는 '알 수 없는 필드: cap' 뿐이라 고칠 곳을 알 수 없었다
             "argument": "알 수 없는 필드: {name}. {text} 은(는) {entity} 의 개체가 아니라 그 이름이라 {noun} {callee} 이(가) "
                         ".{name} 을(를) 읽지 못합니다. {text} 대신 {lookup} of {text} 이라고 적습니다",
             "argument-call": "알 수 없는 필드: {name}. {text} 이(가) 낸 값은 {entity} 의 개체가 아니라 그 이름이라 {noun} {callee} "
                              "이(가) .{name} 을(를) 읽지 못합니다. {text} 의 정의가 {lookup} of <경로> 로 찾은 개체를 내게 합니다"})
entry("untracked-count", "error", "오류", "횟수를 추적하지 않는 사건: {event}", "names", "eval")
entry("bad-node", "error", "오류", "평가할 수 없는 노드: {node}", "expr", "eval")
# C-42(평가 반복 2바퀴의 오류 2): 옛 꼴의 식은 값의 종류를 미리 보지 않아, 수와 글이나 목록의 항목을 견주면 탐색이
# TypeError 로 멈췄다. 옛 꼴에 타입 규칙을 새로 두지 않고 셈하지 못한 자리만 알린다(model.mismatch)
entry("value-kind", "error", "오류", "{op}: 값 {values} 은(는) 종류가 맞지 않아 견주거나 셈할 수 없습니다", "expr", "eval")
# C-06: 어휘에서 읽은 엔티티의 평가
entry("unknown-instance", "error", "오류", "범위에 없는 {kind}: {name}", "lookup", "eval",
      # 결정 411, 412(C-75): '<엔티티> of …' 의 열쇠가 그 엔티티의 이름이 아닌 것. 예전에는 "범위에 없는 Box: ('Box', 'b1')" 이었다
      forms={"entity": "{lookup} of {name}: {name} 은(는) 이름이 아니라 이미 {kind} 의 개체입니다. {lookup} of 없이 {name} 이라고만 "
                       "적습니다",
             "other": "{lookup} of {name}: {name} 은(는) {kind} 이(가) 아니라 {entity} 을(를) 가리킵니다. {lookup} of 뒤에는 {kind} "
                      "의 인스턴스의 이름이나 {kind} 을(를) 가리키는 필드를 적습니다",
             "word": "{lookup} of {name}: {name} 은(는) {kind} 을(를) 가리키지 않는 값입니다. {lookup} of 뒤에는 {kind} 의 인스턴스의 "
                     "이름이나 {kind} 을(를) 가리키는 필드를 적습니다"})
entry("bad-collection", "error", "오류", "상태로 고를 수 없는 모음: {entity}", "names", "eval")
# 평가 반복 3바퀴(C-43)의 멈춤 가: 식이 돌 수 없는 값(수, 예·아니오, null 따위)을 돌면 탐색 중에 이 오류 한 줄이다
# (예전에는 TypeError. model.items_of). 예전에 돌던 값(이름 필드의 글자, 개체 하나)은 판정을 바꾸지 않으려 꼴을
# 가리지 않고 예전처럼 돈다(결정 140). 새 꼴은 모음이 아닌 줄 아는 것을 읽을 때 expr-kind 의 collection 으로 막는다
entry("not-collection", "error", "오류", "{text}: 값 {value} 은(는) 모음이 아니라서 돌 수 없습니다. in 뒤에는 엔티티의 "
      "복수형이나 목록 필드를 적습니다", "expr", "eval")
entry("per-line-list", "error", "오류", "lifecycle #{rid}: {entity} 에 목록 필드가 하나가 아니어서 per line 을 쓸 수 없습니다",
      "human-file", "eval")


# ───────────────────────── 구역: closure (닫힘 검사, check [1/4]) ─────────────────────────

zone("closure")
entry("missing-section", "error", "오류", "절 '{section}' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.", "section",
      # observes 의 맨 none 은 읽지 않는다(observes-line, 결정 336, C-64)
      # 표의 절은 none 을 받지 않는다. 예전에는 none 을 적으라고 했고, 그대로 적으면 읽지 못했다(평가 반복 22바퀴의 오류 5, C-79)
      forms={"observes": "절 'observes' 이(가) 없습니다. 바꾸는 필드가 없으면 'state : none' 이라고 적어야 합니다.",
             "table": "절 'lifecycle' 이(가) 없습니다. 기능에는 표가 하나 있어야 하고, 표의 자리에는 none 을 적지 못합니다. 상태를 다루면 "
                      "'lifecycle <엔티티>.<필드>  resting: <상태>, …' 표를, 이름 붙은 상태가 없으면 'reactions <엔티티>' 표를 적습니다."})
# 1단계의 사(PR #180 남은 질문 31, 결정 224): 새 꼴은 in 칸의 모르는 상태를 읽을 때 이 코드로 알린다(table.check_rows, 종료
# 코드 2, 갈래 syntax). 결정 214 의 next-unknown-state 와 맞춰 글이 상태의 목록을 알린다. 닫힘 검사의 이 검사(closure.py)는
# 옛 자리에 그대로 두었다(새 꼴의 입력으로는 닿지 않음)
entry("unknown-state", "error", "오류",
      "lifecycle #{rid}: in 칸의 {state} 은(는) 어휘에 없는 상태입니다. in 칸에는 {field} 의 상태({states}) 가운데 하나를 "
      "씁니다", "references", "syntax",
      # 쉼표 사이나 끝의 빈 항목(평가 반복 8바퀴의 오류 11, C-49). 예전에는 'in 칸의  은(는) 어휘에 없는 상태'였다
      forms={"empty": "lifecycle #{rid}: in 칸의 쉼표 앞이나 뒤에 상태가 없습니다. in 칸에는 {field} 의 상태({states}) "
                      "가운데 하나를 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             # lifecycle 머리줄의 resting: (결정 246, 평가 반복 8바퀴의 설계 변경 8-4 (가)). 예전에는 말없이 받았다
             "resting": "lifecycle 머리줄의 resting: 에 적은 {state} 은(는) 어휘에 없는 상태입니다. resting: 에는 {field} 의 "
                        "상태({states}) 가운데 머물 수 있는 것을 씁니다",
             # 쉼표 없이 빈 in 칸(평가 반복 9바퀴의 오류 5, C-50). 예전에는 'in 칸의  은(는) 어휘에 없는 상태'였다
             "blank": "lifecycle #{rid}: in 칸이 비었습니다. in 칸에는 {field} 의 상태({states}) 가운데 하나를 씁니다",
             # resting: 의 빈 항목과 빈 목록(9-2의 답 (가), 결정 251, C-51). in 칸의 empty, blank 와 같은 글. 예전에는 빈
             # 항목을 말없이 버리고 빈 목록을 머무는 상태가 없는 표로 받았다
             "resting-empty": "lifecycle 머리줄의 resting: 의 쉼표 앞이나 뒤에 상태가 없습니다. resting: 에는 {field} 의 "
                              "상태({states}) 가운데 머물 수 있는 것을 쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "resting-blank": "lifecycle 머리줄의 resting: 이 비었습니다. resting: 에는 {field} 의 상태({states}) 가운데 "
                              "머물 수 있는 것을 씁니다",
             # 상태로 고른 모음의 in 뒤의 상태가 아닌 열거 값(평가 반복 17바퀴의 오류 3, C-63). 예전에는 말없이 받아 모음이
             # 늘 비었다. collection-none 은 상태가 없는 대상(reactions 표)이다
             "collection": "{where}: 모음의 in 뒤에 적은 {state} 은(는) 상태가 아닙니다. 상태로 고르는 모음의 in 뒤에는 "
                           "{field} 의 상태({states}) 가운데 하나를 씁니다",
             # 어휘의 효과의 양에 적은 모르는 이름(C-112). 어휘를 읽을 때는 표의 대상을 모르므로 상태를 늘어놓지 못한다
             "collection-effect": "사건 {event} 의 효과: 모음의 in 뒤에 적은 {state} 은(는) 어휘에 없는 이름입니다. 상태로 고르는 모음의 "
                                  "in 뒤에는 {entity} 의 상태 가운데 하나를 씁니다",
             "collection-none": "{where}: 모음의 in 뒤에 {state} 을(를) 적었지만 {entity} 에는 상태가 없습니다. reactions 표의 "
                                "대상은 상태로 고르지 않고 '<복수형>' 만 씁니다"})
# 표의 이름은 표의 갈래를 따른다(reactions #n). 예전에는 reactions 표의 행에도 lifecycle 이라 적었다(평가 반복 11바퀴의 오류 1,
# C-55. 빈 항목의 두 꼴은 C-50 의 독립 검토가 먼저 고쳤다)
entry("unknown-received", "error", "오류", "{table} #{rid}: observes 에 없는 수신 사건 {event}", "references",
      # on 칸의 빈 항목(평가 반복 9바퀴의 오류 5, C-50). 예전에는 'observes 에 없는 수신 사건 '(빈 이름)이었다
      forms={"empty": "{table} #{rid}: on 칸의 쉼표 앞이나 뒤에 사건이 없습니다. on 칸에는 observes 의 수신 사건을 쓰거나, "
                      "여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "blank": "{table} #{rid}: on 칸이 비었습니다. on 칸에는 observes 의 수신 사건을 씁니다"})
# 194-1(PR #194 가 남긴 것, C-56): reactions 표의 행이면 표의 이름(reactions #n)을 쓴다. unknown-received 처럼(C-55). 판정은 그대로다
entry("unknown-emitted", "error", "오류", "{table} #{rid}: observes 에 없는 송신 사건 {event}", "references")
# 근거의 세 글의 aside 는 C-78(평가 반복 21바퀴의 오류 7)이다: 파일에 있지만 근거가 되지 못하는 절의 문장. kind 는 ir.ASIDE 다
entry("unknown-basis", "error", "오류", "{table} #{rid}: 근거 {ref} 이(가) 이 기능에 없습니다", "references",
      forms={"aside": "{table} #{rid}: 근거로 든 {ref} 은(는) {kind}의 문장이라 근거가 되지 못합니다. 근거는 가정, 타이머, 불변식, 기한의 "
                      "번호입니다"})
entry("empty-cell", "error", "오류", "빈칸: 상태 {state} 에서 사건 {event} 에 대한 행이 없습니다", "empty-cell")
entry("reactions-missing", "error", "오류", "reactions: 받는 사건 {event} 에 대한 행이 없습니다", "empty-cell")   # C-37 라
entry("overlap", "error", "오류", "겹침: {state} × {event} 에 행이 여럿입니다 ({rows})", "overlap")
entry("unused-emitted", "error", "오류", "observes 의 송신 사건 {event} 을(를) 내보내는 행이 없습니다", "references")
# 평가 반복 3바퀴(C-43)의 오류 6: emitted 에 적은 none, nothing 은 사건 이름이 아니다. 받게 하지 않고 줄을 빼라고 알린다
# PR #189 의 남은 질문 5의 답(결정 256, C-52): observes 의 received, emitted, state 줄의 빈 항목과 빈 state 줄. 결정 251 의
# resting: 과 같은 규칙이고 글은 in 칸과 on 칸, resting: 의 빈 항목의 글과 맞췄다. 예전에는 말없이 받았다
entry("observes-empty", "error", "오류",
      "observes 의 received 의 쉼표 앞이나 뒤에 사건이 없습니다. received 에는 어휘에 선언한 받는 사건을 쓰거나, 여럿을 "
      "쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)", "form", "syntax",
      forms={"received": "observes 의 received 의 쉼표 앞이나 뒤에 사건이 없습니다. received 에는 어휘에 선언한 받는 사건을 "
                         "쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "emitted": "observes 의 emitted 의 쉼표 앞이나 뒤에 사건이 없습니다. emitted 에는 내보내는 사건을 쓰거나, 여럿을 "
                        "쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "state": "observes 의 state 의 쉼표 앞이나 뒤에 이름이 없습니다. state 에는 어휘의 필드를 '<엔티티>.<필드>' 로 "
                      "쓰거나, 여럿을 쉼표로 이어 씁니다(끝에 쉼표를 두지 않음)",
             "state-blank": "observes 의 state 가 비었습니다. 'state : {state}' 이라고 적습니다. state 에는 이 기능이 바꾸는 필드를 모두 "
                            "적고, 없으면 none 을 적습니다",
             # 결정 439(C-82, PR #245 의 남은 질문 1의 답): 줄째로 빈 received 와 emitted. 예전에는 말없이 받았다. 꼴 *-blank 는 적을
             # 사건이 표에 있을 때, *-no-events 는 없을 때다. 둘 다 none 이라는 낱말은 없다(받는 사건이나 내보내는 사건이 없으면 줄을 뺀다)
             "received-blank": "observes 의 received 가 비었습니다. 'received : {events}' 이라고 적습니다. received 에는 이 기능이 받는 "
                               "사건을 모두 적고, 없으면 received 줄을 뺍니다",
             "received-no-events": "observes 의 received 가 비었습니다. received 에는 이 기능이 받는 사건을 모두 적고, 없으면 received 줄을 뺍니다",
             "emitted-blank": "observes 의 emitted 가 비었습니다. 'emitted : {events}' 이라고 적습니다. emitted 에는 이 기능이 내보내는 "
                              "사건을 모두 적고, 없으면 emitted 줄을 뺍니다",
             "emitted-no-events": "observes 의 emitted 가 비었습니다. emitted 에는 이 기능이 내보내는 사건을 모두 적고, 없으면 emitted 줄을 뺍니다"})
entry("emitted-none", "error", "오류", "observes 의 emitted 에 적은 {word} 은(는) 사건 이름이 아닙니다. 내보내는 사건이 "
      "없으면 emitted 줄을 뺍니다", "form")
entry("no-if-broken", "error", "오류", "{what} {id}: 깨졌을 때의 동작(if broken)이 없습니다", "if-broken",
      parts={"assumption": "가정", "timer": "타이머"})
# 17-2 의 답 (가)(결정 334, C-63): 탐색은 가정과 타이머가 제약하는 사건을 적힌 수까지 센다. 그 수의 상한이다
entry("assumption-over-cap", "error", "오류",
      "{what} {id} 의 at most {max} in total 은(는) 탐색이 셀 수 있는 수 {most} 을(를) 넘습니다. 넘은 뒤의 판정은 확인할 수 없습니다",
      "limit", parts={"assumption": "가정", "timer": "타이머"})
entry("no-exit", "error", "오류", "머물 수 있다고 선언하지 않은 상태 {states} 에 타이머와 within 문장이 없습니다", "no-exit",
      # C-101(평가 반복 39바퀴의 39-2): 하나만 없는 때. 예전에는 있는 것도 없다고 했다
      forms={"no-timer": "머물 수 있다고 선언하지 않은 상태 {states} 에 타이머가 없습니다. within 문장만으로는 모자라고 둘 다 있어야 합니다",
             "no-within": "머물 수 있다고 선언하지 않은 상태 {states} 에 within 문장이 없습니다. 타이머만으로는 모자라고 둘 다 있어야 합니다"})
entry("sub-no-since", "error", "오류", "정의 {name}: 뺄셈에 since 근거가 없습니다", "sub-basis")
entry("sub-unknown-basis", "error", "오류", "정의 {name}: 근거 {since} 이(가) 없습니다", "sub-basis",
      forms={"aside": "정의 {name}: 근거로 든 {since} 은(는) {kind}의 문장이라 근거가 되지 못합니다. 근거는 가정, 타이머, 불변식, 기한의 "
                      "번호입니다"})
# C-20 모델 단위: 대상 없는 기능 사이의 참조(발견 5)와, 기한이 가리키는 없는 사건·상태(발견 8)
# 197-2(C-57): handled-no-target, handled-form, handled-self 는 표의 이름을 쓴다(194-1 의 unknown-emitted 와 같음)
entry("handled-no-target", "error", "오류", "{table} #{rid}: handled by 뒤에 넘겨받을 기능의 이름이 없습니다", "references")
entry("given-form", "error", "오류", "{id}: given 은 '<기능>.<문장 번호>' 꼴이어야 합니다: {text!r}", "references")
entry("given-unknown-statement", "error", "오류", "{id}: given {ref} 의 문장 {sid} 이(가) 이 기능 {feature} 에 없습니다",
      "references", forms={"aside": "{id}: given {ref} 의 {sid} 은(는) {kind}의 문장이라 근거가 되지 못합니다. 근거는 가정, 타이머, "
                                    "불변식, 기한의 번호입니다"})
# 발견 5의 남은 부분 가운데 기능을 찾는 범위와 무관하게 이 기능 안에서 판정할 수 있는 것
entry("handled-form", "error", "오류", "{table} #{rid}: handled by 뒤에는 기능 이름 하나를 적어야 합니다: {text!r}",
      "references")
entry("handled-self", "error", "오류", "{table} #{rid}: handled by 가 이 기능 {feature} 자신을 가리킵니다. 넘긴 칸은 다른 기능이 넘겨받아야 합니다",
      "references")
entry("given-circular", "error", "오류", "{id}: given {ref} 이(가) 이 문장 자신을 가리킵니다", "references")
entry("within-unknown-event", "error", "오류", "{id}: 기한의 기점 사건 {event} 이(가) observes 에 없습니다", "references")
entry("within-unknown-state", "error", "오류", "{id}: 기한의 조건이 가리키는 상태 {state} 이(가) 어휘에 없습니다",
      "references")
# C-37 나: 새 꼴의 근거(결정 109, 111, 133). 담는 자리에 닿는 식은 타입의 한계로 안전하거나 since 근거가 있어야 하고,
# 0 일 수 있는 수로 나누는 식은 since 근거가 있어야 한다. 근거가 정말 성립하는지는 탐색이 본다(negative)
entry("no-basis", "error", "오류", "{where}: {reason}", "sub-basis",
      parts={"define": "결과가 {type} 의 한계 {lo}~{hi} 를 넘을 수 있는데 since 근거가 없습니다(식의 범위 {range})",
             # C-54 가: 함수의 갈래의 값(결과)도 담는 자리다. since 가 없으면 선언된 전체에서 타입으로 확인되어야 한다(결정 133)
             # 함수의 since 는 값의 맨 바깥에 하나다. guard 는 when 갈래에만, 다른 단위의 명제는 그 값이 부르는 단위의 것만이다
             # (function.sinces. 예전 글은 'when 갈래의 값 끝의 since guard 로만' 이었다. C-60)
             "function": "결과가 {type} 의 한계 {lo}~{hi} 를 넘을 수 있는데 since 근거가 없습니다(입력의 선언된 전체에서 식의 범위 "
                         "{range}). 함수의 근거는 값 끝의 since 로 적습니다(when 갈래의 since guard, 그 값이 부르는 단위의 since <단위>.<명제>)",
             "function-member": "결과가 {type} 의 값({allowed})이 아닐 수 있는데 since 근거가 없습니다(입력의 선언된 전체에서 식의 "
                                "범위 {range}{grid}). 함수의 근거는 값 끝의 since 로 적습니다(when 갈래의 since guard, 그 값이 부르는 단위의 since <단위>.<명제>)",
             # 함수에 준 인자도 담는 자리다(결정 133, 8절의 판정의 호출의 인자). 함수와 기능이 함께 쓴다
             # {hint} 는 함수 안이면 조각 function-hint, 기능이면 argument-hint
             # {noun} 은 부른 것이 함수인지 결정표인지(C-54 나)
             "function-argument": "{noun} {name} 의 입력 {param} 에 준 값이 {type} 의 한계 {lo}~{hi} 를 넘을 수 있는데 since 근거가 "
                                  "없습니다(식의 범위 {range}){hint}",
             "function-argument-member": "{noun} {name} 의 입력 {param} 에 준 값이 {type} 의 값({allowed})이 아닐 수 있는데 since "
                                         "근거가 없습니다(식의 범위 {range}{grid}){hint}",
             # C-78(평가 반복 21바퀴의 오류 4): since 를 적지 못하는 자리(함수의 when 조건, 결정표의 머리와 칸, requires, always)에서 준 인자.
             # 예전에는 값 끝의 since 를 권했다. cue 는 그 한계 안인 것을 확인한 식(function.capped), 만들지 못하면 -open 의 글이다
             "function-argument-place": "{noun} {name} 의 입력 {param} 에 준 값이 {type} 의 한계 {lo}~{hi} 를 넘을 수 있습니다(식의 범위 "
                                        "{range}). {owner}의 {place} 에는 since 를 적지 못하므로, '{name}({param}: {cue})' 처럼 "
                                        "한계를 넘지 않는 식을 넘깁니다",
             "function-argument-open": "{noun} {name} 의 입력 {param} 에 준 값이 {type} 의 값({allowed})이 아닐 수 있습니다(식의 범위 "
                                       "{range}{grid}). {owner}의 {place} 에는 since 를 적지 못하므로, 그 타입의 값만 내는 식을 넘깁니다",
             # 기능에서 근거를 적을 두 자리(결정 420, C-77. 평가 반복 20바퀴의 오류 6). 예전에는 자리를 말하지 않았다
             "argument-hint": ". 근거는 부름 바로 뒤나 인자의 식에 적습니다: {name}({param}: …) since <근거>, {name}({param}: (…) since <근거>)",
             "function-hint": ". 함수의 근거는 값 끝의 since 로 적습니다(when 갈래의 since guard, 그 값이 부르는 단위의 since <단위>.<명제>)",
             # C-54 나: 결정표의 근거는 result 칸 끝의 since 다(function.sinces)
             "decision": "결과가 {type} 의 한계 {lo}~{hi} 를 넘을 수 있는데 since 근거가 없습니다(입력의 선언된 전체에서 식의 범위 "
                         "{range}). 결정표의 근거는 result 칸 끝의 since 로 적습니다(since guard, 그 칸이 부르는 단위의 since <단위>.<명제>)",
             "decision-member": "결과가 {type} 의 값({allowed})이 아닐 수 있는데 since 근거가 없습니다(입력의 선언된 전체에서 식의 "
                                "범위 {range}{grid}). 결정표의 근거는 result 칸 끝의 since 로 적습니다(since guard, 그 칸이 부르는 단위의 since <단위>.<명제>)",
             "decision-hint": ". 결정표의 근거는 result 칸 끝의 since 로 적습니다(since guard, 그 칸이 부르는 단위의 since <단위>.<명제>)",
             "divisor": "나누는 수 {text} 이(가) 0 일 수 있는데 since 근거가 없습니다",
             # C-72(평가 반복 19바퀴의 오류 3의 곁의 글): since 를 나눗셈이 아니라 나누는 수에 바로 적은 자리. 판정은 그대로다
             "divisor-since": "나누는 수 {text} 이(가) 0 일 수 있는데 나눗셈에 since 근거가 없습니다. 나누는 수에 바로 적은 since 는 "
                              "나눗셈의 근거가 아닙니다. 나눗셈 전체를 괄호로 묶고 그 뒤에 'since {refs}' 를 적습니다",
             # 평가 반복 14바퀴의 오류 4: since 를 적지 못하는 자리(함수의 requires, when 갈래의 조건, always 의 명제, 갈래 없는
             # gives 의 값과 결정표의 머리 행의 식, 칸, always 의 명제, 칸이 모두 any 인 행의 result 칸)의 나눗셈. 판정은
             # 그대로이고 글만 since 를 적으라고 하지 않는다(196-10 (나)대로 requires 는 근거가 되지 않는다). cue 는 나누는 수를
             # 고칠 길의 식에 넣을 꼴(겹친 식은 괄호로 묶고, 원문의 꼴로 옮기지 못하면 자리표시)
             "divisor-place": "나누는 수 {text} 이(가) 0 일 수 있습니다. {noun}의 {place} 에는 since 를 적지 못하므로, 나누는 수를 "
                              "0 이 될 수 없는 타입의 입력으로 받거나 'larger of {cue} and 1' 처럼 0 이 되지 않는 식으로 "
                              "적습니다",
             # C-59(PR #203 의 넘길 것 4): 기능 쪽에서 since 를 적지 못하는 자리는 사건의 효과뿐이다(effect-since, 결정 169).
             # 그 자리는 divisor 의 글("since 근거가 없습니다") 대신 이 글이다. 판정은 그대로다
             "divisor-effect": "나누는 수 {text} 이(가) 0 일 수 있습니다. 사건의 효과에는 since 를 적지 못하므로(결정 169), "
                               "나누는 수를 0 이 될 수 없는 타입의 값으로 받거나 'larger of {cue} and 1' 처럼 0 이 되지 "
                               "않는 식으로 적습니다",
             "unknown-range": "타입으로 정할 수 없음",
             # C-37 라: 표의 행이 담는 값(does 의 새 값, 내보낸 사건의 값)과 조건 없는 행이 내보내는 효과(결정 169)
             "row": "{what}: {type} 의 한계 {lo}~{hi} 를 넘을 수 있는데 since 근거가 없습니다(새 값의 범위 {range})",
             "effect-any": "사건 {event} 의 효과 {text!r}: 조건 없는 행 #{rid} 이(가) 내보내므로 타입으로 확인되어야 하는데 "
                           "새 값이 {type} 의 한계 {lo}~{hi} 를 넘을 수 있습니다(새 값의 범위 {range}, 결정 169)",
             # C-37 라(결정 173): 한계 안이어도 step 의 눈금이나 one of 의 값이 아닐 수 있는 담는 값
             "define-member": "결과가 {type} 의 값({allowed})이 아닐 수 있는데 since 근거가 없습니다(식의 범위 {range}{grid})",
             "row-member": "{what}: 새 값이 {type} 의 값({allowed})이 아닐 수 있는데 since 근거가 없습니다"
                           "(새 값의 범위 {range}{grid})",
             "effect-any-member": "사건 {event} 의 효과 {text!r}: 조건 없는 행 #{rid} 이(가) 내보내므로 타입으로 확인되어야 "
                                  "하는데 새 값이 {type} 의 값({allowed})이 아닐 수 있습니다(새 값의 범위 {range}{grid}, "
                                  "결정 169)"})
entry("since-unknown", "error", "오류", "{where}: 근거 {ref} 이(가) 이 기능에 없습니다", "sub-basis",
      # 결정 313 의 2(C-60): 행의 does 와 emits 의 since 는 그 식이 바로 부르는 함수나 결정표의 명제도 받는다
      forms={"unit-uncalled": "{where}: 근거 {ref} 의 {unit} 을(를) 그 since 가 감싼 식이 부르지 않습니다. 근거로 인용하는 "
                              "명제는 그 식이 바로 부르는 함수나 결정표의 것입니다",
             "aside": "{where}: 근거로 든 {ref} 은(는) {kind}의 문장이라 근거가 되지 못합니다. 근거는 가정, 타이머, 불변식, 기한의 "
                      "번호입니다",
             "unit-statement": "{where}: 근거 {ref}: {noun} {unit} 에 명제 {id} 이(가) 없습니다({unit} 의 명제: {ids})"})
entry("since-guard", "error", "오류", "{where}: {reason}", "sub-basis",
      parts={"place": "since guard 를 쓸 수 없는 자리입니다. since guard 는 새 꼴의 표(7칸 행과 reactions 표)에서 when 이 "
                      "있는 행의 does 와 emits 에만 씁니다(결정 169)",
             "any": "since guard 의 근거가 될 when 이 없습니다. {place} 은(는) 조건 없는 행(any)입니다(결정 169)"})


# ───────────────────────── 구역: explore (유한 범위 탐색, check [2/4]) ─────────────────────────

zone("explore")
entry("truncated", "error", "오류",
      "탐색이 상태 상한 {limit}개에 걸려 끝나지 않았습니다. 범위를 줄이거나 --max-states 를 늘려야 합니다",
      "limit", "limit",
      # 결정 479(C-103): 상태는 모두 보았고, 다시 들어온 상태의 기한을 보는 걷기가 상한에 걸렸다
      forms={"deadlines": "탐색이 상태 상한 {limit}개에 걸려, 다시 들어온 상태를 기다리는 기한이 있는지 모두 보지는 못했습니다. 범위를 줄이거나 --max-states 를 늘려야 "
                          "합니다"})
# 194-1(C-56): 표의 이름을 쓴다(unknown-emitted 와 같음)
entry("impossible-reached", "error", "오류", "{table} #{rid} 은 impossible 이라고 했지만 도달할 수 있습니다", "impossible")
REST = "(상태 없음)"    # table.REST 와 같다. reactions 표의 대상이 머무는 자리
# reactions 표에는 상태가 없으므로 글에 상태를 적지 않는다(평가 반복 18바퀴의 오류 7, C-66). --json 의 state 는 그대로다
entry("empty-cell-reached", "error", "오류", "빈칸에 도달: {where}사건 {event}", "empty-cell",
      shape=lambda p: {"where": "" if p["state"] == REST else f"상태 {p['state']} 에서 "})


def guard_cell(p):
    """'조건이 정확히 하나만' 의 칸(상태 × 사건)과 성립한 행(평가 반복 15바퀴의 오류 2, C-59). 상태가 없는 reactions 표는
    상태 대신 표의 이름을 적는다. 성립한 행이 둘 이상이면(겹침) 닫힘 검사의 겹침(closure-overlap)처럼 뒤에 행의 번호를
    붙인다. 판정과 --json 의 값은 그대로다"""
    state = "reactions" if p["state"] == REST else p["state"]
    rows = p.get("rids") or []
    return {"cell": f"{state} × {p['event']}",
            "rows": " (" + ", ".join("#" + r for r in rows) + ")" if len(rows) > 1 else ""}


def guard_count(state, event, rids):
    """로그와 무작위 실행이 닿은 '조건이 정확히 하나만' 의 글(log-syntax 의 조각). 칸과 행의 꼴은 check 의 것과 같다(C-61)."""
    return part("log-syntax", "guard-count", n=len(rids), **guard_cell({"state": state, "event": event, "rids": rids}))


entry("guard", "error", "오류", "{cell}: 조건이 정확히 하나만 성립해야 하는데 {n}개가 성립합니다{rows}", "guard",
      # C-50(평가 반복 9바퀴의 오류 1): 그 걸음의 조건이 읽은 횟수가 포화되었고, 시나리오를 상한 없이 다시 걸으면 조건이
      # 정확히 하나만 성립하면 덧붙인다. 판정은 그대로다
      forms={"saturated": "{cell}: 조건이 정확히 하나만 성립해야 하는데 {n}개가 성립합니다{rows}. 포화된 횟수 {counts} 을(를) "
                          "읽은 판정이라 실제 횟수로는 다를 수 있습니다"},
      shape=guard_cell)
# 1단계의 사(평가 반복 2바퀴의 오류 9): "정의"는 어휘의 define 에만 쓴다. 예전 글은 "잘 정의되지 않음"이었다
entry("negative-reached", "error", "오류", "값이 정해지지 않음: {detail}", "negative",
      # C-52(평가 반복 10바퀴의 오류 4): 그 걸음의 행이 포화된 횟수를 읽어 난 것이면 불변식(invariant-broken)처럼 덧붙인다.
      # 판정은 그대로다. 자리에는 다시 걸어 찾은 그 걸음의 행을 적는다(포화되지 않았을 때도)
      forms={"saturated": "값이 정해지지 않음: {detail}. 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 값이 "
                          "정해질 수 있습니다"})
entry("timer-exit", "error", "오류", "상태 {state} 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (인스턴스 {order})", "timer",
      # C-63(평가 반복 17바퀴의 오류 8): 타이머는 걸려 있는데 머물지 않는 상태로 보낸다. 예전에는 위의 글이었다. 판정은 그대로다
      forms={"not-resting": "상태 {state} 에 타이머가 걸려 있지만, {sends} 은(는) 머무는 상태(resting)가 아닙니다 "
                            "(인스턴스 {order})"},
      parts={"send": "{timer} 이(가) 보내는 {to}"})
# 결정 477(평가 반복 40바퀴의 40-1, C-102): 타이머와 within 이 다 있는 기능에서, 기다리는 기한이 하나도 없는 머물 수 없는 상태. 예전에는 통과했다
entry("no-deadline", "error", "오류",
      "머물 수 있다고 선언하지 않은 상태 {state} 에서 기다리는 기한이 없습니다 (인스턴스 {order}): {why}. 이 상태에 들어갈 때의 사건에서 시작하고 이 "
      "상태를 벗어나야 성립하는 within 문장을 적거나, 머물러도 되면 resting 에 넣습니다", "no-exit",
      # C-103: 처음에는 아무 사건 없이 그 상태에 있어, 기한을 적는 길로는 고칠 수 없다. 판정은 그대로다
      forms={"initial": "머물 수 있다고 선언하지 않은 상태 {state} 에서 기다리는 기한이 없습니다 (인스턴스 {order}): {why}. 처음에는 아무 사건 "
                        "없이 이 상태에 있어 시작된 기한이 있을 수 없으므로, resting 에 넣습니다",
             # 결정 479(평가 반복 41바퀴의 41-3): 한 번 채워진 기한은 기점이 다시 일어나야 다시 기다린다
             "again": "머물 수 있다고 선언하지 않은 상태 {state} 에서 기다리는 기한이 없습니다 (인스턴스 {order}): {why}. 한 번 성립한 기한은 기점 사건이 다시 "
                      "일어나야 다시 기다립니다. 이 상태에 다시 들어오는 사건 {enter} 에서 시작하고 이 상태를 벗어나야 성립하는 within 문장을 더 적거나, 머물러도 "
                      "되면 resting 에 넣습니다"},
      parts={"not-started": "{id} 의 기점 사건 {event} 이(가) 아직 일어나지 않음", "held": "{id} 은(는) 이 상태에서 이미 성립함",
             "lapsed": "{id} 은(는) 마지막 기점 사건 {event} 뒤에 이미 성립했음"})
entry("within", "error", "오류",
      "{event}({order}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 "
      "({order} 의 상태 {state})", "timer",
      # C-50(평가 반복 9바퀴의 오류 2): 기한의 조건이 읽은 횟수가 포화되었으면 불변식(invariant-broken)처럼 덧붙인다
      forms={"saturated": "{event}({order}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 "
                          "않습니다 ({order} 의 상태 {state}). 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 "
                          "성립할 수 있습니다",
             # C-76(평가 반복 20바퀴의 오류 4): 값이 정해지지 않은 조건은 성립하지 않은 것으로 본다. 그 까닭을 덧붙인다. 판정은 그대로다
             "undefined": "{event}({order}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 "
                          "({order} 의 상태 {state}). 조건의 값이 정해지지 않습니다: {detail}",
             "undefined-saturated": "{event}({order}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 타이머가 걸려 있지 않습니다 "
                                    "({order} 의 상태 {state}). 조건의 값이 정해지지 않습니다: {detail}. 포화된 횟수 {counts} 을(를) "
                                    "읽은 판정이라 실제 횟수로는 성립할 수 있습니다"},
      parts={"after": "타이머 {event} 뒤에 {detail}"})
entry("invariant-broken", "error", "오류", "불변식이 깨집니다", "invariant",
      # C-48(평가 반복 7바퀴의 오류 1): 위반한 상태에서 그 문장이 읽은 횟수가 포화되었으면(form="saturated") 덧붙인다.
      # 판정은 그대로다. counts 는 "사건(인스턴스)" 들이다
      forms={"saturated": "불변식이 깨집니다. 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다",
             "undefined": "불변식이 깨집니다. 조건의 값이 정해지지 않습니다: {detail}",      # within 의 것과 같다(C-76)
             "undefined-saturated": "불변식이 깨집니다. 조건의 값이 정해지지 않습니다: {detail}. 포화된 횟수 {counts} 을(를) 읽은 판정이라 "
                                    "실제 횟수로는 성립할 수 있습니다"})
entry("negative", "error", "오류", "{detail}", "negative",
      parts={"subtraction": "뺄셈 결과가 음수입니다 ({a} - {b})", "reserved": "Stock({sku}).reserved 가 음수가 됩니다",
             "field": "{kind}({id}).{field} 가 음수가 됩니다",   # field: C-06 의 일반형. reserved 와 같은 글을 낸다
             # C-37 나: 새 꼴의 담는 자리(정의의 결과, 효과가 바꾸는 필드)는 타입의 한계 안이어야 한다(결정 109)
             "limit": "{what} 의 값 {value} 이(가) {type} 의 한계 {lo}~{hi} 밖입니다",
             # C-37 라(결정 173): 담는 자리의 값은 그 타입의 값(step 의 눈금, one of)이다
             "member": "{what} 의 값 {value} 이(가) {type} 의 값이 아닙니다({allowed})",
             "zero": "{a} 을(를) 0 으로 나눕니다",
             # C-54 가: 기능이 부른 함수. 인자가 입력 타입의 값이 아님, requires 가 거짓, 맞는 갈래가 하나가 아님, 거절
             "fn-argument": "함수 {name} 의 입력 {param} 에 준 값 {value} 이(가) {type} 의 값이 아닙니다({allowed})",
             "fn-requires": "함수 {name} 을(를) requires 가 거짓인 입력 {input} 으로 불렀습니다",
             "fn-branches": "함수 {name} 의 입력 {input} 에 맞는 갈래가 {n}개입니다",
             "fn-refused": "함수 {name} 이(가) 입력 {input} 을(를) 거절합니다(refused {word})",
             # C-54 나: 부른 결정표. 인자가 입력 타입의 값이 아님, 맞는 행이 하나가 아님(결정표는 requires 가 없음). 거절은
             # C-59(14-1 의 답 (가))부터다
             "dc-argument": "결정표 {name} 의 입력 {param} 에 준 값 {value} 이(가) {type} 의 값이 아닙니다({allowed})",
             "dc-branches": "결정표 {name} 의 입력 {input} 에 맞는 행이 {n}개입니다",
             "dc-refused": "결정표 {name} 이(가) 입력 {input} 을(를) 거절합니다(refused {word})",
             # 함수 파일의 check 가 그 함수의 결과를 볼 때(function-negative 가 함수의 이름을 앞에 붙인다)
             "fn-result-limit": "결과 {value} 이(가) {type} 의 한계 {lo}~{hi} 밖입니다",
             "fn-result-member": "결과 {value} 이(가) {type} 의 값이 아닙니다({allowed})"})
entry("vacuous", "error", "오류", "공허함: 이 행에 도달하는 시나리오가 없습니다", "vacuous",
      # C-50(평가 반복 9바퀴의 오류 1): 상한 없이 더 걸으면 이 행에 닿는다(explore.saturated_rows). 판정은 그대로다
      forms={"saturated": "공허함: 이 행에 도달하는 시나리오가 없습니다. 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"})
# 197-2(C-57): 표의 이름을 쓴다(reactions 표의 행을 lifecycle 이라 적지 않음)
entry("handed-off", "note", "참고", "{table} #{rid} 은 {handler} 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다",
      "handed-off")
# 결정 367(C-67): 기능이 쓰지 않는 어휘의 줄은 check 가 참고로만 알린다(unused.unused_notes). 판정과 종료 코드는 그대로다
entry("vocabulary-unused", "note", "참고",
      "어휘 {vocab} 에서 기능 {feature} 과(와) 범위 {world} 이(가) 쓰지 않는 선언 {n}개: {names}. 어휘는 여러 기능이 함께 쓰므로 "
      "잘못은 아닙니다", "unused-vocabulary")
# 결정 386(C-70): 예전에는 check 의 참고였다(결정 382의 6)
entry("unused-define", "error", "오류",
      "쓰이지 않는 정의 {name} 의 본문이 어휘에 없는 것을 읽습니다: {what}. 이름을 고치거나 그 정의를 지웁니다",
      "human-file", "syntax",
      parts={"field": "엔티티 {entity} 의 필드 {name}", "define": "정의 {name}",
             "value": "{entity} 의 필드 {name}({entity} 의 값은 엔티티가 아니라서 필드가 없음)"})
# C-20 모델 단위: 기점 사건이 일어나지 않는 기한(발견 8)과 탐색 중의 카운터 포화(발견 13)
entry("within-vacuous", "error", "오류", "공허함: 기점 사건 {event} 이(가) 탐색에서 한 번도 일어나지 않아 이 기한을 시험하지 못했습니다",
      "within-vacuous")
entry("saturated", "warning", "주의",
      "사건 {event} 의 횟수가 상한 {cap} 에 이른 뒤에도 일어나 더 세지 않았습니다(포화). "
      "그 뒤의 상태에서 이 사건의 횟수를 쓰는 확인은 상한 {cap} 까지만 유효합니다", "saturated",
      # C-50(평가 반복 9바퀴의 오류 1의 a): does 와 emits 칸이 포화된 횟수를 읽어 탐색에서는 한계 안이었던 담는 자리가
      # 상한 없이 더 걸은 시나리오에서는 한계를 넘는다(explore.limit_notes)
      forms={"limit": "{table} #{rid}: 담는 자리의 한계 확인이 포화된 횟수 {counts} 을(를) 읽었습니다. 실제 횟수로는 "
                      "다음 시나리오에서 {detail}",
             # C-64(결정 334): 불변식이 포화된 횟수를 읽어 탐색에서는 성립했지만, 상한 없이 더 걸은 시나리오에서는 깨진다
             # (explore.invariant_notes)
             "invariant": "불변식 {id} 은(는) 횟수를 상한에서 멈춰 센 탐색에서는 성립했지만, 실제 횟수로는 다음 시나리오에서 "
                          "깨집니다. 상한을 넘은 횟수: {counts}",
             # C-100(평가 반복 38바퀴의 38-2): 그 탐색이 한 번도 견주지 않은 불변식(statement-uncompared 가 함께 난다)은 성립했다고 하지 않는다
             "invariant-uncompared": "불변식 {id} 은(는) 횟수를 상한에서 멈춰 센 탐색에서는 견주지 않았고, 실제 횟수로는 다음 시나리오에서 "
                                     "깨집니다. 상한을 넘은 횟수: {counts}",
             # C-63(결정 334): 가정이나 타이머가 적힌 수로 제약하는 사건은 더 세지만, 식은 멈춘 수를 읽는다
             "raised": "사건 {event} 의 횟수가 상한 {cap} 에 이른 뒤에도 일어났습니다(포화). 이 사건을 제약하는 가정과 타이머는 "
                       "{most} 까지 세어 판정하지만, 식이 읽는 횟수는 {cap} 에서 멈추므로 그 뒤의 상태에서 이 사건의 횟수를 "
                       "쓰는 확인은 상한 {cap} 까지만 유효합니다",
             # C-51(독립 검토): test 의 무작위 실행은 횟수를 상한 없이 세므로(결정 250) 탐색이 닿지 않은 상태에서 진술이
             # 다음 상태를 정하지 못하는 걸음(wd, guard-error)에 닿는다. 그 걸음은 견줄 기대가 없어 건너뛰고 수를 알린다
             "walk": "test 의 무작위 실행이 횟수를 상한 없이 세며 걷다가, 진술이 다음 상태를 정하지 못하는 걸음 {count}개를 "
                     "견주지 않고 건너뛰었습니다. 처음 건너뛴 걸음의 시나리오: {scenario}: {detail}"})
# C-37 다: 범위의 bound 로 줄인 한계를 넘는 갱신은 범위의 끝이다. 진술의 오류가 아니고 그 자리에서 탐색을 끊는다(결정 138)
entry("scope-edge", "warning", "주의",
      "범위의 끝: {entity}.{field} 이(가) 범위의 bound {n} 을(를) 넘는 갱신 {count}곳에서 탐색을 끊었습니다. "
      "그 너머의 상태와 공허함은 확인하지 않았습니다(결정 138)", "scope-edge")
# 1단계의 사(PR #169의 남은 질문 (5)의 11): questions 와 diff 의 비교도 bound 를 넘는 걸음에서 끊는다
entry("scope-edge-compare", "warning", "주의",
      "범위의 끝: {what} 범위의 bound 를 넘는 걸음 {count}곳에서 끊었습니다. 그 너머에서 갈리는 동작은 보지 "
      "않았습니다(결정 138)", "scope-edge",
      parts={"questions": "변이와 견주다가", "diff": "두 진술을 견주다가"})
# 1단계의 사(결정 156의 (나)): 범위의 끝에서만 끊은 탐색이 bound 안에서 닿지 못한 행과 기한. 실패가 아니다
# C-52(평가 반복 10바퀴의 설계 변경 10-1의 답 (나), 결정 254): 한 행이 묶는 칸 가운데 탐색이 닿지 않은 칸. 판정은 그대로다
entry("unreached-cells", "warning", "주의",
      "{table} #{rid}: 이 행이 묶는 칸 가운데 {cells} 에는 탐색이 닿지 않았습니다. 그 칸의 동작은 확인하지 않았습니다",
      "vacuous")
# C-102(결정 478, 평가 반복 40바퀴의 40-2): 칸이 모두 impossible 이고 탐색에서 한 번도 오지 못한 받는 사건
entry("never-received", "warning", "주의", "받는 사건 {event} 은(는) 탐색의 어느 상태에서도 오지 못했습니다. 이 사건이 온 뒤의 일은 하나도 확인하지 않았습니다. "
      "이 사건에 걸린 가정이나 타이머는 {by} 입니다", "never-received")
# C-85(결정 450): 한 번도 견주지 않은 always 의 문장. 예전에는 checked 증거를 남겼고 audit 이 충족으로 보았다. 기능, 함수, 결정표가 같은 글이다.
# C-86(결정 452): within 의 기한과, test 의 tested 도 같다
entry("statement-uncompared", "warning", "주의", "{id}: 한 번도 견주지 않아 {kind} 증거를 기록하지 않습니다. {reason}", "vacuous",
      parts={"every": "이 범위에는 for every 로 볼 것이 없었습니다",
             "whenever": "이 범위에서는 whenever 의 조건이 참인 때가 없었습니다",
             "whenever-after": "이 범위에서는 기점 사건 {event} 뒤에 whenever 의 조건이 참인 때가 없었습니다",
             "anchor": "이 범위에서는 기점 사건 {event} 이(가) 일어나지 않았습니다",
             "whenever-input": "값을 내는 열거한 입력에서는 whenever 의 조건이 참인 때가 없었습니다",
             "no-input": "값을 내는 열거한 입력이 없습니다"},
      # C-88(결정 455): 함수와 결정표의 check 가 범위가 열지 않은 예시의 입력에서만 견준 명제(거기서 성립함). "한 번도"는 열거한 입력의 말이다
      forms={"input-only": "{id}: 열거한 입력에서 한 번도 견주지 않아 {kind} 증거를 기록하지 않습니다. {reason}"})
# C-87(결정 454): test 가 돌린 상태나 입력에서 성립하지 않은 always 의 문장. 예전에는 탐색이나 열거한 입력에서 성립했으면 말없이 tested 를 남겼다
entry("statement-unheld", "warning", "주의",
      "{id}: 무작위 실행이 성립하지 않는 상태에 닿아 {kind} 증거를 기록하지 않습니다. 횟수를 상한에서 멈춰 센 탐색에서는 성립했습니다", "unheld",
      # walks-only 와 input-only 는 탐색이나 열거한 입력에서는 견주지 않은 문장이다(결정 452의 4, C-86)
      forms={"walks-only": "{id}: 무작위 실행이 성립하지 않는 상태에 닿아 {kind} 증거를 기록하지 않습니다. 탐색에서는 견주지 않은 문장입니다. {reason}",
             "input": "{id}: 예시 {examples} 의 입력에서 성립하지 않아 {kind} 증거를 기록하지 않습니다. 열거한 입력에서는 성립했습니다",
             "input-only": "{id}: 예시 {examples} 의 입력에서 성립하지 않아 {kind} 증거를 기록하지 않습니다. 열거한 입력에서는 견주지 않은 명제입니다. "
                           "{reason}"})
# C-88(결정 455): 함수와 결정표의 check. 범위가 열지 않은 예시의 입력에서 성립하지 않는 명제. 그 까닭으로 증거를 거두지는 않는다. 예전에는 말없이 통과했고,
# 구현을 넣은 test 만 알렸다. input-only 는 열거한 입력에서 견주지 않아 checked 가 남지 않는 명제다(결정 450)
entry("statement-unheld-example", "warning", "주의",
      "{id}: 열거한 입력에서는 성립하지만, 범위가 열지 않은 예시 {examples} 의 입력에서는 성립하지 않습니다", "unheld",
      forms={"input-only": "{id}: 열거한 입력에서 한 번도 견주지 않아 {kind} 증거를 기록하지 않습니다. {reason}. "
                           "범위가 열지 않은 예시 {examples} 의 입력에서는 성립하지 않습니다"})
entry("bound-unreached", "warning", "주의",
      "{what} 에 bound 안에서 닿지 못했습니다. 범위의 끝에서 끊은 탐색이라 공허함으로 판정하지 않습니다(결정 138, 156)",
      "scope-edge", parts={"row": "{table} #{rid}", "within": "기한 {id} 의 기점 사건 {event}"})


# ───────────────────────── 구역: check (예시, check [4/4]) ─────────────────────────

zone("check")
entry("example-conflict", "error", "충돌", "{id}  {trace_text}  ⇒  {expect}", "conflict",
      # C-76(평가 반복 20바퀴의 오류 4): expect 의 값이 정해지지 않은 것도 충돌이다. 그 까닭을 덧붙인다. 판정은 그대로다
      forms={"undefined": "{id}  {trace_text}  ⇒  {expect} (expect 의 값이 정해지지 않습니다: {detail})",
             # C-105(결정 484): diff 가 이전 예시를 새 진술에서 다시 돌리지 못함. 예전에는 까닭 없이 충돌이라고 하거나, 그 사건을 지나치고
             # 충돌이 없다고 했다
             # C-106(결정 486): 그 진술의 예시에 진술이 답하지 않는 걸음이 있음(check, questions, diff 의 자체 검사). 예전에는 말없이 통과했다
             "unanswered": "{id}  {trace_text}  ⇒  {expect} (이 예시를 확인하지 못합니다: {detail})",
             "unconfirmed": "{id}  {trace_text}  ⇒  {expect} (사람이 답한 이 예시를 새 진술에서는 확인하지 못합니다: {detail}. "
                            "일부러 바꾼 것이어도 사람에게 다시 물어야 합니다)"},
      parts={"unreceived": "새 진술은 사건 {event} 을(를) 받지 않습니다(observes 의 received 에 없음. 받고 아무 일도 하지 않는 ignored 행과 다름)",
             "instance": "범위 {world} 에 표의 대상 {subject} 의 인스턴스 {order} 이(가) 없습니다",
             "untold": "새 표가 읽는 {event} 의 값 {names} 을(를) 이 사건열이 싣지 않습니다",
             "gone": "새 어휘의 사건 {event} 에는 값 {names} 이(가) 없습니다",
             "value": "새 어휘의 사건 {event} 에서 {names} 은(는) 타입 {type} 이고, {value} 은(는) 그 타입의 값이 아닙니다",
             # 걸음의 답이 없음: 탐색이 닿으면 오류로 보는 네 갈래(empty-cell-reached, guard, impossible-reached, negative-reached).
             # diff 와 check 가 같은 말을 쓴다(결정 486)
             "no-row": "표에 {k}번째 걸음 {step} 에 맞는 행이 없습니다",
             "overlap": "표에 {k}번째 걸음 {step} 에 맞는 행이 둘 이상입니다({rows})",
             "impossible": "표의 #{row} 이(가) {k}번째 걸음 {step} 은(는) 일어나지 않는다고 합니다(impossible)",
             "undefined": "{k}번째 걸음 {step} 의 값이 정해지지 않습니다: {detail}"})


# ───────────────────────── 구역: impl (구현 대조, 명령 test) ─────────────────────────

zone("impl")
entry("spec-not-checked", "error", None, "진술 자체가 check 를 통과하지 못합니다. 먼저 check 를 실행해 고쳐야 합니다.",
      "spec-not-checked")
entry("test-mismatch", "error", "불일치", "불일치 발견  (가장 짧은 반례, 사건 {n}개)", "mismatch",
      # C-50(평가 반복 9바퀴의 오류 1): 진술이 요구하는 것이 포화된 횟수를 읽었고, 반례를 상한 없이 다시 걸으면 구현이 한
      # 것과 맞으면 덧붙인다. 판정은 그대로다. C-51(9-1의 답 (가), 결정 250)부터 무작위 실행은 횟수를 상한 없이 세어 걸으므로
      # 이 알림은 전수 대조(탐색이 낸 상태에서 한 걸음씩)의 불일치에만 난다
      # C-56(평가 반복 12바퀴의 오류 2): 무작위 실행에서 찾은 반례는 가장 짧다고 하지 않는다. 걸음은 씨앗(--seed)마다 다르고
      # 줄이지 않는다. 전수 대조(탐색한 상태마다 가장 짧은 사건열에 한 걸음을 더해 너비 우선으로 넣음)의 반례는 지금처럼
      # 가장 짧은 반례다. 판정과 종료 코드는 그대로다
      forms={"saturated": "불일치 발견  (가장 짧은 반례, 사건 {n}개). 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다",
             "walk": "불일치 발견  (무작위 실행에서 찾은 반례, 사건 {n}개)",
             # C-64(219-3 의 답, 결정 338): 넘긴 칸에 닿은 사건이 drop 없는 가정을 깬 걸음은 if broken 의 경보만 견준다
             "alert": "불일치 발견  (넘긴 칸의 if broken 경보가 빠진 반례, 사건 {n}개)",
             # 2단계의 마(fn_impl): 함수와 결정표는 입력 하나의 결과를 견준다
             "unit": "불일치 발견  (범위의 차례로 처음 어긋난 입력)"},
      parts={"alert-due": "{step}. 그 기능의 동작은 견주지 않지만, {ids} 이(가) 깨졌으므로 emits {emits} 은(는) 있어야 합니다",
             "emits": "emits {emits}", "state": "사건은 같지만 상태가 다릅니다: 주문 {orders}, 예약 {reserved}",
             "fields": "사건은 같지만 상태가 다릅니다: {fields}",   # fields: C-06 의 새 꼴 구현
             # C-79(결정 429), C-82(결정 440): 이 걸음이 바꾸지 않는 필드가 걸음 앞의 값과 다름
             "fields-still": "사건은 같지만 상태가 다릅니다: {fields}. 이 걸음이 바꾸지 않는 필드는 걸음 앞의 값 그대로여야 합니다: {still}",
             # C-20 비교(발견 7): 구현은 별도 프로세스에서 돈다. 사건을 처리하다 예외를 내거나 프로세스가 끝난 경우
             "raised": "예외 {exception}: {detail}", "exited": "구현의 프로세스가 끝났습니다 (종료 코드 {status})",
             # 2단계의 마(fn_impl): 함수는 상태가 없으므로 같은 프로세스에서 한 번 더 부른 결과도 같아야 한다
             "object": "{text} (수나 글이 아닌 객체)",
             "huge": "아주 큰 정수({bits}비트)",
             "again": " (같은 프로세스에서 이 입력을 두 번째로 부른 때. 첫 번째에는 맞았습니다)",
             "exited-reset": "시나리오의 첫 사건을 넣기 전의 reset 에서 구현의 프로세스가 끝났습니다 (종료 코드 {status})",
             # C-50(PR #185 가 넘긴 결함, 평가 반복 9바퀴의 오류 11): 적은 반례를 새 프로세스에서 다시 넣으면 끝나지 않는다
             "exited-unconfirmed": "구현의 프로세스가 끝났습니다 (종료 코드 {status}). 이 반례만 새 프로세스에 넣었을 때는 "
                                   "끝나지 않았습니다. 대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다",
             # 평가 반복 3바퀴(C-43)의 멈춤 다의 이웃: observe() 가 사전이 아닌 값을 돌려줘 예전에 멈추던 때(견줄 것이 있거나
             # in 을 받지 않는 값. AttributeError, TypeError). 견줄 것이 없는 걸음의 목록이나 글은 예전처럼 맞음이다(impl.compare)
             "observe": "사건은 같지만 observe() 가 사전이 아닌 값 {value} 을(를) 돌려줍니다. 관찰하는 상태는 "
                        "'<엔티티>.<필드>' 를 열쇠로 하는 사전으로 돌려줍니다",
             # C-18: 어댑터 프로토콜 jsonl 2(adapter.py, docs/adapter-protocol.md). 어긴 답은 그 걸음의 불일치다
             "protocol": "어댑터가 프로토콜 jsonl 2 를 어겼습니다: {detail}",
             "proto-line": "{op} 의 답이 JSON 객체 한 줄이 아닙니다(받은 줄: {line})",
             "proto-twice": "{op} 의 답에 이름 {name!r} 을(를) 두 번 적었습니다. 한 사전에서 이름은 한 번만 적습니다",     # 결정 460(C-93)
             "proto-keys": "{op} 의 답은 키 {keys} 을(를) 가져야 합니다(받은 키: {got})",
             "proto-v": "{op} 의 답의 v 는 2 여야 합니다(받은 값: {value})",
             "proto-op": "{op} 의 답의 op 는 {op} 이어야 합니다(받은 값: {value})",
             "proto-records": "handle 의 답의 records 는 내보낸 사건의 줄의 목록이어야 합니다",
             "proto-record": "handle 의 답의 {k}번째 줄: {reason}",
             "proto-object": "기록 형식 2판의 줄(JSON 객체)이 아닙니다",
             "proto-dir": "내보낸 사건의 줄의 dir 은 out 이어야 합니다",
             "proto-seq": "seq 는 받은 줄의 seq 에 이어 {want} 이어야 합니다(받은 값: {got})",
             "proto-t": "t 는 받은 줄의 t {want} 와(과) 같아야 합니다(받은 값: {got})",
             "proto-state": "observe 의 답의 state 는 '<엔티티>.<필드>' 를 열쇠로 하는 사전이어야 합니다"})
# C-20 비교(발견 7): 구현은 별도 프로세스와 임시 폴더에서 시간 제한을 두고 돈다(작업 문서 §2의 9)
entry("impl-load", "error", "오류", "구현 {path} 을(를) 불러오지 못했습니다: {detail}", "impl-run", "eval",
      # C-18: 어댑터 프로그램(Python 이 불러올 확장자가 아닌 --impl)은 검사기가 직접 실행한다
      parts={"exec": "실행하지 못했습니다({error}). 어댑터 프로그램은 실행 권한과 첫 줄의 #! 이 있어야 합니다",
             # 2단계의 마(fn_impl): 함수와 결정표의 구현은 Python 모듈만 받는다
             "unit": "함수와 결정표의 구현은 아직 Python 이 불러올 확장자로 끝나는 모듈만 받습니다"})
entry("impl-process", "error", "오류", "구현을 돌릴 별도 프로세스를 띄우지 못했습니다: {detail}", "impl-run", "eval")
entry("impl-timeout", "error", "오류", "구현이 시간 제한 {seconds}초 안에 대조를 끝내지 못했습니다", "impl-run", "limit",
      # C-50(평가 반복 9바퀴의 오류 10): Python 클래스로 불러오는 동안 걸렸다. 어댑터 프로그램의 이름이 .py 로 끝나면 그렇다.
      # 안내는 tools/adapter_kit.py 의 것과 같다
      forms={"loading": "구현이 시간 제한 {seconds}초 안에 대조를 끝내지 못했습니다. {path} 을(를) Python 클래스로 불러오는 "
                        "중이었습니다. Python 이 불러올 확장자로 끝나는 파일은 Python 클래스로 불러옵니다. 어댑터 프로그램이면 "
                        "다른 이름(예: 확장자 없음)으로 둡니다(docs/adapter-protocol.md 1절)",
             "loading-unit": "구현이 시간 제한 {seconds}초 안에 대조를 끝내지 못했습니다. {path} 을(를) 불러오는 중이었습니다"})
# C-83(PR #246 의 남은 질문): 받는 사건이 없는 기능. 예전에는 IndexError 로 멈췄다. monitor 의 log-no-evidence 처럼 통과이고 증거가 없다
entry("test-no-evidence", "note", None, "기능 {name} 은(는) 받는 사건이 없어 구현에 보낼 사건이 없습니다. 시험할 것이 없습니다", "nothing-to-send",
      # C-84(소유자의 답, 결정 448): 견준 것이 0건인 test. 예전에는 'tested 0 cases' 를 장부에 적었고 audit 이 충족으로 보았다
      forms={"no-instance": "범위 {world} 에 {subject} 인스턴스가 없어 기능 {name} 의 구현에 보낼 사건이 없습니다. 시험할 것이 없습니다",
             "handed": "기능 {name} 의 걸음은 이 범위에서 모두 {where}에 닿아 구현과 견준 것이 없습니다. 이 범위에는 시험할 것이 없습니다",
             "handed-alerts": "기능 {name} 의 걸음은 이 범위에서 모두 {where}에 닿아, 따로 견준 if broken 의 경보 {count}건 말고는 구현과 견준 것이 "
                              "없습니다. 그 경보는 tested 의 건수로 세지 않습니다. 이 범위에는 그 밖에 시험할 것이 없습니다"})
entry("impl-unstable", "error", "오류",
      "구현의 프로세스가 대조 중에 끝났습니다 (종료 코드 {status}). 사건을 하나씩 다시 넣었을 때는 끝나지 않아 "
      "끝나게 한 시나리오를 찾지 못했습니다. 앞선 대조에 기대는 상태(전역 변수 따위)가 구현에 있을 수 있습니다",
      "impl-run", "eval",
      forms={"unit": "구현의 프로세스가 대조 중에 끝났습니다 (종료 코드 {status}). 입력을 하나씩 다시 넣었을 때는 끝나지 않아 "
                     "끝나게 한 입력을 찾지 못했습니다. 앞선 대조에 기대는 상태(전역 변수 따위)가 구현에 있을 수 있습니다"})


# ───────────────────────── 구역: questions (판별 질문) ─────────────────────────

zone("questions")
entry("open-question", "note", None, "사람이 답해야 하는 질문: {target} ({change})", "question",
      # C-66(평가 반복 18바퀴의 오류 9 의 출력 쪽): 두 선택지가 내보낸 사건에 실은 것만 다르면 답을 예시로 남길 수 없다
      parts={"values-only": "이 시나리오의 답은 예시로 남길 수 없습니다. 두 선택지는 내보낸 사건의 값만 다르고, expect 는 그 값을 읽지 않습니다. "
                            "그 값을 내는 식을 함수로 옮기면 그 함수의 예시로 남길 수 있습니다",
             "entities-only": "이 시나리오의 답은 예시로 남길 수 없습니다. 두 선택지는 내보낸 사건에 실은 개체만 다르고, expect 는 그것을 읽지 "
                              "않습니다",
             # 가정을 깬 걸음에는 check 를 통과한 진술도 답이 없을 수 있고, 그 걸음이 든 예시는 충돌이다(결정 486의 5, C-106)
             "unanswered": "현재 진술이 이 걸음에 답하지 않아, 진술을 고친 뒤에 답을 예시로 남길 수 있습니다",
             "unanswered-before": "현재 진술이 {k}번째 걸음에 답하지 않아, 진술을 고친 뒤에 답을 예시로 남길 수 있습니다",
             # 함수의 requires 의 as 를 바꾼 변이(C-81)
             "outside": "이 입력을 받지 않는다는 답은 예시로 남길 수 없습니다. 예시에는 requires 가 받는 입력의 결과만 적습니다",
             # 변이 쪽이 받지 않는 입력(평가 반복 24바퀴의 오류 3, C-83). 지금 진술의 답은 예시로 남길 수 있으므로 recordable 은 두지 않는다
             "outside-variant": "변이를 고르면 예시를 남기지 않고 requires 를 고칩니다. 이 입력을 받지 않는다는 답은 예시로 남길 수 없습니다. "
                                "현재 진술의 결과는 예시로 남길 수 있습니다"})
# 18-2 의 답(사용자가 2026-12-26 에 정함, C-66): 변이 하나가 상태 상한에 걸리면 그 변이만 알리고 나머지 질문은 그대로 낸다
entry("mutant-unfinished", "warning", "주의",
      "{target}: {change}: 상태 상한 {limit}개 안에서 탐색을 끝내지 못했고, 원본과 갈리는 시나리오도 찾지 못해 묻지 않았습니다. "
      "범위를 줄이거나 --max-states 를 늘려야 합니다", "limit",
      forms={"asked": "{target}: {change}: 상태 상한 {limit}개 안에서 탐색을 끝내지 못했습니다. 원본과 갈리는 시나리오는 찾아 "
                      "아래에서 묻습니다"})
# C-20 비교(발견 1): 변이를 하나도 기각하지 못한 불변식과 기한은 이 범위에서 비활성이다
entry("statement-inactive", "warning", "주의",
      "{id}: 이 범위의 변이 {n}개 가운데 어느 것도 기각하지 못했습니다(이 범위에서 비활성)", "inactive")


# ───────────────────────── 구역: diff (의미 diff) ─────────────────────────

zone("diff")
entry("behaviour-changed", "note", None, "동작이 달라졌습니다: {trace_text}", "changed")
entry("statement-removed", "warning", "약화", "{id} 이(가) 삭제되었습니다: {text}", "weakened")
entry("requires-lowered", "warning", "약화", "{id}: 요구 증거에서 {kinds} 이(가) 빠졌습니다", "weakened")
entry("statement-added", "note", "추가", "{id}: {text}", "changed")
entry("requires-raised", "note", "강화", "{id}: 요구 증거에 {kinds} 이(가) 추가되었습니다", "changed")
entry("statement-changed", "note", "변경", "{id}: 문장이 바뀌었습니다", "changed")
# C-31(결정 88의 4): within 의 기한을 초로 견주어 늘어난 기한은 약화다. 줄어든 기한은 statement-changed 다
entry("deadline-extended", "warning", "약화", "{id}: 기한이 늘었습니다: {before} → {after}", "weakened")
entry("clause-changed", "note", "변경", "{id}: {clause} 이(가) 바뀌었습니다: {before} → {after}", "changed")
# 22-2 의 답(결정 433): observes 의 state 줄의 필드. 예전에는 clause-changed 였다. 표의 대상이 바뀌면 지금도 그렇다
entry("state-field-removed", "warning", "약화", "{id}: state 에서 {fields} 이(가) 빠졌습니다. test 가 더는 꼭 견주지 않습니다", "weakened")
entry("state-field-added", "note", "강화", "{id}: state 에 {fields} 이(가) 추가되었습니다. test 가 꼭 견줍니다", "changed")
# C-20 발견 13: diff 가 새 쪽의 어휘와 범위를 읽는다. 강화·약화로 나누는 규칙이 없어 '변경'으로 둔다(동치 아님)
entry("vocabulary-changed", "note", "변경", "어휘 파일의 내용이 바뀌었습니다: {before} → {after} (줄 {n}개)", "changed")
# C-105(평가 반복 48바퀴의 48-1, 결정 483): 동작의 비교는 인자를 이름으로 견주므로 이 차례를 동작의 차이로 적지 않는다
entry("sent-order-changed", "note", "참고", "내보내는 사건 {event} 의 엔티티 인자의 차례가 바뀌었습니다: {before} → {after}. 이 차례는 진술의 "
      "동작에 들지 않지만, 구현이 돌려주는 차례가 바뀝니다", "changed")
entry("world-changed", "note", "변경", "범위 파일의 내용이 바뀌었습니다: {before} → {after} (줄 {n}개)", "changed")
# 2단계의 마(fn_diff)와 바(diff): 함수와 결정표, 기능이 부른 단위의 파일
entry("called-changed", "note", "변경", "부른 {noun} {name} 의 파일의 내용이 바뀌었습니다: {before} → {after} (줄 {n}개)", "changed")
# PR #45 의 구멍 2: 동작의 비교가 보지 않는 표의 글. 강화와 약화로 나누는 규칙이 없어 '변경'으로 둔다
entry("ending-changed", "note", "변경", "{id}: {cells} 의 끝이 바뀌었습니다: {before} → {after}", "changed")
# 조건 행과 짝인 impossible(결정 263)과 칸 전체의 impossible 사이의 변경은 form="part" 로 적는다(2단계의 마)
entry("impossible-removed", "warning", "약화", "{id}: {cells} 이(가) 더는 impossible 이 아닙니다: {before} → {after}",
      "weakened", forms={"part": "{id}: {cells} 에서 impossible 이라고 한 곳이 줄었습니다: {before} → {after}"})
entry("impossible-added", "note", "강화", "{id}: {cells} 이(가) impossible 이 되었습니다: {before} → {after}", "changed",
      forms={"part": "{id}: {cells} 에서 impossible 이라고 한 곳이 늘었습니다: {before} → {after}"})
# approved: 줄을 unapproved 로 되돌림. 진술을 고칠 때 늘 하는 일이라 판정에 세지 않는다
entry("approval-reset", "note", "참고", "approved: 줄이 바뀌었습니다: {before} → {after}. 사람의 승인을 다시 받습니다",
      "approval-reset")
# 같은 번호의 문장이 다른 절로 옮겨 감. 검사하는 절에서 delegated·outside 로 옮기면 약화
entry("statement-moved-out", "warning", "약화", "{id}: {before} 에서 {after} 로 옮겼습니다. 검사기가 더는 확인하지 않습니다",
      "weakened")
entry("statement-moved-in", "note", "강화", "{id}: {before} 에서 {after} 로 옮겼습니다", "changed")
entry("statement-moved", "note", "변경", "{id}: {before} 에서 {after} 로 옮겼습니다", "changed")
# PR #45 의 구멍 3: 범위를 바꿨는데 새 어휘로 이전 범위를 읽지 못해, 새 진술을 이전 범위에서 탐색하지 못함
entry("old-world-unexplored", "error", "오류",
      "범위가 바뀌었는데 새 어휘로 이전 범위를 읽지 못해 새 진술을 이전 범위 {world} 에서 탐색하지 못했습니다. "
      "범위를 줄여 실패를 감추지 않았는지 이 diff 로는 알 수 없습니다", "unexplored",
      # C-66(평가 반복 18바퀴의 오류 2): 표의 대상이 바뀌어 이전 범위에 새 대상의 인스턴스가 없다. 읽기는 했다
      # statement 는 어휘 파일은 같고 표의 대상, 상태 필드, 부른 함수가 달라 읽지 못한 것이다
      forms={"none": "범위가 바뀌었는데 이전 범위 {world} 에 새 표의 대상 {subject} 의 인스턴스가 없어 새 진술을 그 범위에서 "
                     "탐색하지 못했습니다. 범위를 줄여 실패를 감추지 않았는지 이 diff 로는 알 수 없습니다",
             "statement": "범위가 바뀌었는데 새 진술로는 이전 범위를 읽지 못해 새 진술을 이전 범위 {world} 에서 탐색하지 "
                          "못했습니다. 범위를 줄여 실패를 감추지 않았는지 이 diff 로는 알 수 없습니다"})
entry("behaviour-uncompared", "note", "참고",
      "새 어휘로는 이전 범위 {world} 에서 동작을 견주지 못했습니다: {reason}", "changed",
      parts={"instances": "표의 대상의 인스턴스가 달라집니다 ({before} → {after})"},
      forms={"signature": "입력이 달라 결과를 견주지 못했습니다: {before} → {after}",
             "statement": "이전 범위 {world} 에서 새 진술과 동작을 견주지 못했습니다: {reason}"})     # 어휘 파일은 같다(C-66)
# 2단계의 마(fn_diff): 함수와 결정표의 머리줄과 requires, 갈래의 식
entry("signature-changed", "note", "변경", "머리줄이 바뀌었습니다: {before} → {after}", "changed")
entry("inputs-removed", "warning", "약화", "{id}: 받는 입력이 줄었습니다. 이전에 받던 열거한 입력 {n}가지를 받지 않습니다(처음 "
      "것: {input})", "weakened")
entry("inputs-added", "note", "강화", "{id}: 받는 입력이 늘었습니다. 이전에 받지 않던 열거한 입력 {n}가지를 받습니다(처음 것: "
      "{input})", "changed")
entry("rules-changed", "note", "참고", "{noun} 또는 requires 의 식은 달라졌습니다. 견준 것은 열거한 입력 {n}가지뿐이라 범위가 열지 않은 입력의 "
      "결과는 다를 수 있습니다", "changed",
      # 결정 383(C-70): 기능의 표. 견준 것은 이전 범위의 사건열이다
      parts={"now": "행 {rows}", "gone": "이전 표의 행 {rows}"},
      forms={"table": "{table} 표의 글은 달라졌습니다({rows}). 견준 것은 범위 {world} 의 사건열뿐이라 범위 밖의 동작은 다를 수 "
                      "있습니다"})


# ───────────────────────── 구역: monitor (로그 감시) ─────────────────────────

zone("monitor")
# C-50 이 발견 셋(missing-output, unexpected-output, deadline-missed)에 더한 포화의 꼴(form saturated)은 C-51 에서 걷었다.
# monitor 는 사건의 횟수를 상한 없이 세어 걸으므로(평가 반복 9바퀴의 설계 변경 9-1의 답 (가), 결정 250) 발견이 포화된 횟수를
# 읽지 않는다
entry("missing-output", "error", "발견", "t={t}s {event}: 진술이 요구한 출력이 없습니다: {missing}", "observed")
entry("unexpected-output", "error", "발견", "t={t}s: 진술에 없는 출력 {event}", "observed")
entry("assumption-broken", "error", "발견", "t={t}s {event}: 가정 {id} 이(가) 깨진 것이 관측되었습니다", "observed",
      # 사용자가 2026-12-29 에 정함(PR #243 의 남은 질문 1, 결정 434). 예전에는 타이머도 가정이라고 적었다
      forms={"timer": "t={t}s {event}: 타이머 {id} 이(가) 깨진 것이 관측되었습니다"})
entry("deadline-missed", "error", "발견",
      # C-72(평가 반복 19바퀴의 오류 5): 기한은 그동안 한 번 성립했는가가 아니라 끝나는 때에 성립하는가다(결정 62)
      "기한 {id} 위반: {order} 의 {event}(t={start}s)에서 {deadline} 뒤인 t={due}s, 곧 기한이 끝나는 때에 조건이 성립하지 "
      "않습니다 (그때의 상태 {state})", "observed",
      # C-76(평가 반복 20바퀴의 오류 2): 조건의 값이 정해지지 않으면 check 처럼 성립하지 않은 것이다. 예전에는 WDViolation 으로 멈췄다
      forms={"undefined": "기한 {id} 위반: {order} 의 {event}(t={start}s)에서 {deadline} 뒤인 t={due}s, 곧 기한이 끝나는 때에 조건이 "
                          "성립하지 않습니다 (그때의 상태 {state}). 조건의 값이 정해지지 않습니다: {detail}",
             # C-105(평가 반복 44바퀴의 44-1, 결정 481): 조건이 읽은 횟수의 출력 가운데 그때까지 로그에 나오지 않은 것
             "unsent": "기한 {id} 위반: {order} 의 {event}(t={start}s)에서 {deadline} 뒤인 t={due}s, 곧 기한이 끝나는 때에 조건이 성립하지 "
                       "않습니다 (그때의 상태 {state}). 그때까지 나오지 않아 횟수에 넣지 않은 출력: {unsent}",
             "undefined-unsent": "기한 {id} 위반: {order} 의 {event}(t={start}s)에서 {deadline} 뒤인 t={due}s, 곧 기한이 끝나는 때에 조건이 "
                                 "성립하지 않습니다 (그때의 상태 {state}). 조건의 값이 정해지지 않습니다: {detail}. 그때까지 나오지 않아 횟수에 넣지 "
                                 "않은 출력: {unsent}"})
entry("deadline-undecided", "note", "참고", "로그가 끝나서 판정하지 못한 기한 {n}건", "unexercised")
# C-72(평가 반복 19바퀴의 오류 5): 기점 사건은 있었는데 기한이 끝나기 전에 로그가 끝난 때의 글(form undecided)
entry("log-no-evidence", "note", None, "위반 없음. 다만 이 로그에는 감시 대상 문장을 시험하는 사건이 하나도 없습니다.",
      "unexercised",
      forms={"undecided": "위반 없음. 다만 기한이 끝나기 전에 로그가 끝나, 이 로그가 시험한 감시 대상 문장이 하나도 없습니다.",
             # C-83(PR #246 의 남은 질문): 이 로그가 타이머만 시험한 때. 타이머는 증거로 세지 않는다
             "timers": "위반 없음. 타이머 {timers} 은(는) 지켜졌습니다. 다만 타이머는 증거로 세지 않고, 이 로그에는 그 밖의 감시 대상 문장을 "
                       "시험하는 사건이 없습니다.",
             "timers-undecided": "위반 없음. 타이머 {timers} 은(는) 지켜졌습니다. 다만 타이머는 증거로 세지 않고, 기한이 끝나기 전에 로그가 끝나 "
                                 "이 로그가 시험한 그 밖의 감시 대상 문장은 없습니다.",
             # C-86(결정 452): 기한은 되었지만 견준 문장이 없는 때. 까닭은 문장마다 statement-unexercised 가 적는다
             "uncompared": "위반 없음. 다만 이 로그에서 한 번이라도 견준 감시 대상 문장이 하나도 없습니다.",
             "timers-uncompared": "위반 없음. 타이머 {timers} 은(는) 지켜졌습니다. 다만 타이머는 증거로 세지 않고, 이 로그에서 한 번이라도 견준 "
                                  "그 밖의 감시 대상 문장은 없습니다."})
# C-83(PR #246 의 남은 질문): 통과한 monitor 가 타이머마다 시험되었는지 적는 글. 증거의 문장이 아니라 진단으로 두지 않는다
TIMER_KEPT = "타이머 {ids}: 이 로그가 시험했고 지켜졌습니다. 타이머는 증거로 세지 않습니다"
TIMER_UNEXERCISED = "타이머 {ids}: 이 로그에는 이 타이머를 시험하는 사건이 없습니다"
entry("statement-unexercised", "note", "참고", "{id}: 이 로그에는 이 문장을 시험하는 사건이 없어 증거를 기록하지 않습니다",
      "unexercised",
      forms={"undecided": "{id}: 기한이 끝나기 전에 로그가 끝나 이 문장을 시험하지 못했으므로 증거를 기록하지 않습니다",
             # C-86(결정 452): 기한은 되었지만 뒤의 조건을 견주지 않았다. 예전에는 monitored 를 남겼다
             "uncompared": "{id}: 기한이 되었지만 한 번도 견주지 않아 증거를 기록하지 않습니다. {reason}"},
      parts={"every": "이 로그에서는 그때 for every 로 볼 것이 없었습니다",
             "whenever": "이 로그에서는 그때 whenever 의 조건이 거짓이었습니다"})


# ───────────────────────── 구역: evidence (증거 장부와 감사, 명령 audit) ─────────────────────────

zone("evidence")
entry("ledger-stale", "warning", "주의", "장부의 증거는 다른 판의 진술에 대한 것이어서 모두 무효로 처리했습니다.", "void")
entry("tested-void", "warning", "주의", "tested 증거를 무효로 처리했습니다: {reason}.", "void",
      parts={"no-record": "어느 구현을 테스트했는지 장부에 기록이 없습니다",
             "missing": "구현 {path} 을(를) 찾을 수 없습니다",
             "not-file": "구현 {path} 은(는) 보통 파일이 아니라서(파이프, 장치, 폴더) 다시 대조할 수 없습니다",
             "changed": "구현 {path} 이(가) 테스트한 뒤에 바뀌었습니다 (기록 {recorded}, 현재 {current})",
             # C-20 증거(발견 4): 감사가 장부의 실행 기록으로 test 를 다시 돌린다
             "no-run": "테스트의 실행 인자가 장부에 기록되어 있지 않습니다",
             "failed": "구현 {path} 을(를) 다시 대조했더니 통과하지 않습니다",
             # C-106(결정 487): 진술이 check 를 통과하지 못해 구현을 돌리지 않음. 예전에는 위의 글이라 대조한 것처럼 읽혔다
             "refused": "진술이 check 를 통과하지 못해 구현 {path} 을(를) 다시 대조하지 않았습니다",
             "differs": "다시 대조한 결과가 장부와 다릅니다 ({statements})",
             # C-86(결정 452): 옛 검사기가 견주지 않은 문장에 적은 것
             "uncompared": "다시 대조했더니 한 번도 견주지 않는 문장입니다 ({statements})",
             # C-87(결정 454): 성립하지 않는 것을 본 문장에 옛 검사기가 적은 것
             "unheld": "다시 대조했더니 무작위 실행이 성립하지 않는 상태에 닿는 문장입니다 ({statements})",
             "unheld-input": "다시 대조했더니 예시의 입력에서 성립하지 않는 명제입니다 ({statements})",
             # 발견 4(0.2.0 전 수리), 결정 475(C-101): 걷지 않았거나 기본 크기보다 짧게 걸은 test 는 늦은 버그에 닿지 않는다
             "no-walks": "장부의 테스트는 무작위 실행을 하지 않았습니다(--walks {walks} --length {length}). "
                         "기본 크기(--walks {full_walks} --length {full_length})로 다시 돌려야 tested 로 칩니다",
             "short-walks": "장부의 테스트는 무작위 실행을 기본 크기보다 줄였습니다(--walks {walks} --length {length}). "
                            "기본 크기(--walks {full_walks} --length {full_length})로 다시 돌려야 tested 로 칩니다",
             # C-84(결정 448): 옛 검사기가 적은 'tested 0 cases'. 예전에는 충족으로 보았다
             "no-cases": "구현 {path} 을(를) 다시 대조했더니 견준 것이 0건입니다. 0건은 tested 로 치지 않습니다",
             # C-48(평가 반복 7바퀴의 오류 3): 구현 파일을 열어 읽지 못함(읽을 권한 따위). 예전에는 Traceback 이었다
             "unreadable": "구현 {path} 을(를) 열어 읽을 수 없습니다"})
entry("evidence-unmet", "error", "미달", "{id}: 요구한 증거 {missing} 이(가) 없습니다", "unmet",
      # C-85, C-86(결정 450, 452): 그 명령을 다시 돌려도 채워지지 않는 까닭
      forms={"uncompared": "{id}: 요구한 증거 {missing} 이(가) 없습니다. {by} 가 이 문장을 한 번도 견주지 않습니다. {reason}",
             # C-88(결정 455): 함수와 결정표의 check 가 예시의 입력에서만 견준 명제
             "input-only": "{id}: 요구한 증거 {missing} 이(가) 없습니다. {by} 가 열거한 입력에서 이 문장을 한 번도 견주지 않습니다. {reason}",
             "unheld": "{id}: 요구한 증거 {missing} 이(가) 없습니다. test 의 무작위 실행이 이 문장이 성립하지 않는 상태에 닿습니다",
             # C-88(평가 반복 26바퀴의 오류 4와 그 형제): 두 명령의 까닭이 다르면 둘 다 적는다
             "uncompared-unheld": "{id}: 요구한 증거 {missing} 이(가) 없습니다. {by} 가 이 문장을 한 번도 견주지 않습니다. {reason}. "
                                  "test 의 무작위 실행은 이 문장이 성립하지 않는 상태에 닿습니다",
             "uncompared-apart": "{id}: 요구한 증거 {missing} 이(가) 없습니다. {by} 가 이 문장을 한 번도 견주지 않습니다. {reason}. "
                                 "{other} 도 견주지 않습니다. {other_reason}"})
# C-20 증거(발견 4): 요구가 없거나 4절의 표가 허용하지 않는 assumed 를 요구한 문장은 무엇으로도 확인되지 않는다
guide("requires-form", "`미달` (audit): `요구하는 증거(requires)가 없습니다`, `assumed 는 opaque 가정에만`",
      "문장이 요구하는 증거를 적지 않았거나, 증거가 있어야 하는 문장에 `assumed`를 적어 무엇으로도 확인되지 않는다.",
      ["4절의 표에서 그 문장이 요구할 수 있는 증거를 `requires`로 적는다.",
       "어떤 증거를 요구할지 정할 수 없으면 사람에게 묻는다."], ["lower-requires"], "conditional")
entry("requires-empty", "error", "미달",
      "{id}: 요구하는 증거(requires)가 없습니다. 요구가 없는 문장은 충족으로 치지 않습니다", "requires-form")
entry("assumed-not-allowed", "error", "미달",
      "{id}: assumed 는 opaque 가정에만 요구할 수 있습니다. 이 문장은 증거 없이 믿고 넘기지 않습니다", "requires-form")
entry("unapproved", "error", "주의", "승인되지 않은 진술입니다.", "unapproved")
# C-20 증거(발견 4): 감사는 장부의 기계 증거를 믿지 않고 장부에 적힌 실행으로 다시 만들어 본다(소유자가 PR #20 에서 정함)
guide("rerun-void", "`주의` (audit): 다시 만들지 못한 증거를 무효로 처리함",
      "장부의 증거를 감사가 다시 만들어 보니 같은 결과가 나오지 않았다. 장부를 손으로 썼거나, 로그가 바뀌었다.",
      ["check, test, monitor를 다시 실행해 증거를 쌓는다.", "장부는 도구가 쓰므로 손으로 고치지 않는다."],
      ["lower-requires"])
entry("checked-void", "warning", "주의", "checked 증거를 무효로 처리했습니다: {reason}.", "rerun-void",
      parts={"no-run": "탐색의 실행 기록(상태 상한)이 장부에 없습니다",
             "failed": "탐색을 다시 돌렸더니 통과하지 않습니다",
             # C-85(결정 450): 옛 검사기가 견주지 않은 문장에 적은 것
             "uncompared": "다시 돌렸더니 한 번도 견주지 않는 문장입니다 ({statements})",
             "differs": "다시 돌린 결과가 장부와 다릅니다 ({statements})"})
entry("monitored-void", "warning", "주의", "monitored 증거를 무효로 처리했습니다: {reason}.", "rerun-void",
      parts={"no-run": "로그 {log} 을(를) 어디서 읽었는지 장부에 기록이 없습니다",
             "missing": "로그 {path} 을(를) 찾을 수 없습니다",
             "not-file": "로그 {path} 은(는) 보통 파일이 아니라서(파이프, 장치, 폴더) 다시 읽을 수 없습니다",
             "failed": "로그 {log} 을(를) 다시 대조했더니 통과하지 않습니다",
             "uncompared": "다시 대조했더니 한 번도 견주지 않는 문장입니다 ({statements})",
             "differs": "다시 대조한 결과가 장부와 다릅니다 ({statements})"})
# 발견 4(0.2.0 전 수리): 위반을 본 monitor 도 실행을 기록하고, 감사는 기록된 로그를 모두 다시 대조한다.
# 위반이 나온 로그가 하나라도 있으면 감사는 실패한다(가장 나쁜 결과가 이긴다. 소유자가 2026-11-24 에 정함)
forbidden("edit-log", "위반이 관측된 운영 로그를 지우거나 고친다.")
# C-96(결정 466): 끝까지 다시 대조하지 못한 로그도 같은 줄에 둔다(할 일이 같고, guide-ai.md 의 줄 수를 늘리지 않는다)
guide("violated-run", "`위반`, `끝까지 다시 대조하지 못했습니다` (audit): 기록된 로그에서 위반이 관측되거나 대조가 멈춤",
      "장부에 기록된 monitor 실행 가운데 하나를 감사가 다시 대조했더니 위반이 나왔거나, 읽지 못하는 줄이나 한계를 벗어난 수에서 "
      "멈췄다. 위반이 관측된 문장의 monitored 증거는 다른 로그가 있어도 무효이고, 어느 쪽이든 감사는 실패한다.",
      ["위반이나 멈춘 까닭을 사람에게 보고한다. 로그의 사건과 진술, 구현 가운데 어느 쪽이 틀렸는지는 사람이 정한다."],
      ["edit-log", "weaken-invariant", "move-out"], "always")
entry("monitored-violated", "error", "위반",
      "로그 {log} 을(를) 다시 대조했더니 위반 {n}건이 관측됩니다({which}). 위반이 관측된 문장의 monitored 증거는 "
      "다른 로그가 있어도 무효입니다", "violated-run",
      parts={"lifecycle": "생애 주기의 출력", "reactions": "반응 표의 출력"})
entry("monitored-stopped", "error", "오류",
      "로그 {log} 을(를) 끝까지 다시 대조하지 못했습니다. 이 로그의 monitored 증거는 무효이고, 남은 줄에 위반이 있는지는 모릅니다. "
      "멈춘 까닭: {reason}",
      "violated-run", parts={"crash": "다시 대조하던 monitor 가 예외로 끝났습니다. monitor 를 이 로그로 돌리면 그 예외가 나옵니다"})
# C-20 증거(발견 2): 승인 기록은 사람이 쓰는 <기능>.approval 이고 해시로 내용에 묶인다(소유자가 PR #20 에서 정함)
forbidden("write-approval", "승인 기록 파일(`<기능>.approval`)을 만들거나 고친다. 승인 기록은 사람이 쓴다.")
guide("approval-record", "`승인이 기록 파일 … 에 묶여 있지 않습니다`, `승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다`, "
      "`승인 기록 … 을(를) 읽지 못했습니다` (audit)",
      "승인 기록이 없거나, 승인한 뒤에 진술·어휘·범위가 바뀌었거나, 기록이 정해진 꼴이 아니다.",
      ["사람에게 승인을 요청한다. 승인 뒤에 바뀐 것은 의미 diff로 보인다.", "승인 기록은 고치지 않는다."],
      ["write-approval", "edit-human-files"], "always")
entry("approval-unbound", "warning", "주의",
      "승인이 기록 파일 {path} 에 묶여 있지 않습니다. 승인한 사람이 그 파일에 지금의 해시 {hash} 를 적으면 "
      "승인 뒤의 변경을 감사가 잡습니다", "approval-record")
entry("approval-stale", "error", "오류",
      "승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다 (기록 {path} 의 해시 {recorded}, 지금 {current})",
      "approval-record",
      # C-54 가: 기능이 부르는 같은 폴더의 함수 파일도 승인의 해시에 든다(ledger.approval_hash)
      forms={"functions": "승인 뒤에 진술, 어휘, 범위, 기능이 부르는 함수 가운데 하나가 바뀌었습니다 (기록 {path} 의 해시 "
                          "{recorded}, 지금 {current})",
             # C-54 나(독립 검토 INT-3): 기능이 부르는 것에 결정표가 있으면 결정표도 적는다. 함수만 부르면 위의 글 그대로다
             "decisions": "승인 뒤에 진술, 어휘, 범위, 기능이 부르는 함수나 결정표 가운데 하나가 바뀌었습니다 (기록 {path} 의 "
                          "해시 {recorded}, 지금 {current})",
             # 결정 316(C-60): 함수와 결정표의 승인 기록. 그 단위가 부르는 단위가 있을 때다(없으면 위의 글 그대로)
             "unit": "승인 뒤에 진술, 어휘, 범위, 이 단위가 부르는 함수나 결정표 가운데 하나가 바뀌었습니다 (기록 {path} 의 해시 "
                     "{recorded}, 지금 {current})"})
entry("approval-syntax", "error", "오류", "승인 기록 {path} 을(를) 읽지 못했습니다: {reason}", "approval-record", "syntax",
      parts={"line": "{no}번째 줄이 '<이름>: <값>' 꼴이 아니거나 모르는 이름입니다",
             "missing": "{key} 이(가) 없습니다", "questions": "questions 는 수여야 합니다",
             "twice": "{no}번째 줄에 {key} 을(를) 다시 적었습니다. 이름마다 한 줄만 적습니다",      # 결정 460(C-93)
             "hash": "hash 는 16진수 12자리여야 합니다",
             # C-48(평가 반복 7바퀴의 오류 2): 열지 못하는 기록. 예전에는 Traceback 이었다(장부의 ledger-syntax 와 같은 글)
             "folder": "파일이 아니라 폴더입니다", "special": "보통 파일이 아닙니다(파이프나 장치 따위)",
             "unreadable": "파일을 열어 읽을 수 없습니다"})


# ───────────────────────── 구역: function (2단계의 함수, C-54 가) ─────────────────────────
# 함수 파일(function)의 읽기, 갈래의 확인(열거한 값), 담는 자리와 근거(선언된 전체), 명제(값을 내는 입력), 기능이 함수를 부르는
# 것. 새 §8 행은 두지 않고 뜻이 같은 행에 묶는다(guide-ai.md 의 줄 수를 지킴)

zone("function")
# C-54 나(196-9 의 답): 좁힌 구간으로 확인하지 못한 까닭. function-negative 와 decision-negative 가 함께 쓴다
INTERVAL_PARTS = {"interval-limit": "식의 범위 {range} 가 {type} 의 한계 {lo}~{hi} 를 넘을 수 있습니다",
                  "interval-member": "값이 {type} 의 값({allowed})이 아닐 수 있습니다(식의 범위 {range}{grid})",
                  "interval-zero": "나누는 수 {text} 이(가) 0 일 수 있습니다(그 수의 범위 {range})"}
# C-57(199-1 의 답 (가), 결정 283): 결정표의 칸의 between … inclusive 와 열거 입력의 is one of 를 더했다
NOT_NARROWED = ("조건이 단순한 비교(입력과 정수 리터럴을 at least, at most, more than, less than, equals 로 견준 것, 결정표의 "
                "칸과 함수의 when 갈래의 between <정수> and <정수> inclusive, 열거나 예·아니오 입력과 값 하나의 equals, 열거 입력의 is one of, 그것들을 "
                "and 로 이은 것)가 아니거나 값에 부름이 있어 입력의 구간을 좁혀 확인하지도 못했습니다")
# 함수와 결정표의 절에서 none 을 받지 않는 둘(C-72, 평가 반복 19바퀴의 오류 6). 함수는 늘 값을 내고, examples 는 적지 않아도 되는 절이다
GIVES_NEEDS = "값을 정하는 식 하나나 'when <조건>: <값>' 갈래를 적습니다. gives 에는 none 을 적지 못합니다"
EXAMPLES_BLANK = "{name} 절에 머리만 있습니다. 예시가 없으면 절의 머리도 지웁니다"
entry("function-form", "error", "오류", "함수 파일을 해석하지 못했습니다: {reason}", "form", "syntax",
      parts={"header": "머리줄은 'function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  "
                       "grammar: 2' 꼴이어야 합니다({text!r})",
             "mark": "함수 {name} 의 머리줄에 꼴의 표지 grammar: 2 가 없습니다. 함수는 2단계의 꼴이라 표지가 없는 옛 꼴이 "
                     "없습니다. 머리줄에 grammar: 2 를 적습니다",
             "param": "입력 {param} 에 타입이 없습니다. 함수의 입력은 '<이름>: <타입>' 으로 적습니다",
             "param-twice": "입력 {param} 이(가) 두 번 있습니다",
             "param-clash": "입력의 이름 {param} 이(가) {what} 과(와) 같습니다. 식에서 어느 쪽인지 갈리지 않습니다",
             "type": "{what}의 타입 {type} 은(는) 함수에 쓸 수 없습니다. 함수의 입력과 결과는 어휘 {vocab} 의 수 타입, 이름 붙은 "
                     "열거 타입, 이름 붙은 예·아니오 타입, yes or no 입니다",
             "approval": "둘째 줄은 unapproved 나 approved: … 입니다({text!r})",
             "section-unknown": "알 수 없는 절 {name}. 함수의 절은 requires, gives, always 와, 적지 않아도 되는 "
                                "examples 입니다",
             "section-order": "절 {name} 의 자리가 맞지 않습니다. 함수의 절은 requires, gives, always, examples 의 차례로 "
                              "하나씩 적습니다",
             "section-missing": "절 {name} 이(가) 없습니다. 내용이 없으면 none 이라고 적습니다",
             "section-missing-gives": "절 {name} 이(가) 없습니다. " + GIVES_NEEDS,
             "section-blank": "{name} 절에 머리만 있습니다. 내용이 없으면 none 이라고 적습니다",
             "section-blank-gives": "{name} 절에 머리만 있습니다. " + GIVES_NEEDS,
             "section-blank-examples": EXAMPLES_BLANK,
             "outside": "절 밖의 줄입니다({text!r})",
             "not-yet": "{what} 은(는) 아직 받지 않습니다({later})",
             "gives-mixed": "gives 에 when 갈래와 갈래 없는 식을 섞어 적었습니다. 갈래로 나누면 모든 줄을 when 갈래로 적습니다",
             "refused-bare": "갈래 없는 gives 는 거절하지 못합니다. 거절은 when 갈래에 적습니다",
             "since-guard": "since guard 는 when 갈래의 값에만 적습니다. 갈래 없는 gives 에는 근거가 될 조건이 없습니다"
                            "(결정 168, 169)",
             # 2단계의 마(fn_cited): 다른 단위의 명제를 인용하는 since. 결정표도 이 조각을 쓴다
             # 결정 313 의 2(C-60): guard 와 다른 단위의 명제를 한 목록에 섞어 적는다. 그것을 막던 조각 since-mixed 는 지웠다
             "since-ref": "{noun}의 since 에는 guard 와, 그 값이 부르는 함수나 결정표의 명제('<단위>.<명제>')만 적습니다. 여럿이면 "
                          "쉼표로 잇습니다(since {ref})",
             "since-unit": "since {ref} 의 {unit} 을(를) 그 값이 부르지 않습니다. 근거로 인용하는 명제는 그 값이 바로 부르는 함수나 "
                           "결정표의 것입니다",
             "since-statement": "since {ref}: {noun} {unit} 에 명제 {id} 이(가) 없습니다({unit} 의 명제: {ids})",
             # 2단계의 마(fn_examples): examples 절. 결정표도 이 조각을 쓴다
             "example-form": "예시 {id} 은(는) '{id}  call: {name}(<입력>: <값>, …)' 과 그 아래의 'expect: <조건>' 이나 'expect: "
                             "refused <사유>' 로 적습니다",
             "example-call": "예시 {id} 의 call 은 '{name}({params})' 꼴로, 입력마다 이름을 붙여 적습니다",
             "example-value": "예시 {id} 의 입력 {param} 에는 타입 {type} 의 값 하나를 리터럴로 적습니다",
             "example-refused": "예시 {id} 의 refused {word}: 머리줄의 refuses 에 적은 사유({words})여야 합니다",
             "since-place": "since 는 갈래의 값에만 적습니다({where})",
             "since-inner": "since {refs} 는 갈래의 값 전체의 근거라 값의 맨 끝에 하나만 적습니다. 식 안쪽의 since 는 받지 "
                            "않습니다",
             "evidence": "명제 {id} 의 증거 줄은 requires checked 여야 합니다. 함수의 명제에 요구할 수 있는 증거는 checked 뿐입니다",
             "clause": "명제 {id} 에는 {clause} 절을 쓸 수 없습니다",
             "twice": "함수 {name} 이(가) 같은 폴더에 둘 있습니다({files})",
             # C-57(13-1 의 답 (가), 결정 278): 부록의 function 은 입력을 하나 이상 받는다
             "no-param": "함수 {name} 에 입력이 없습니다. 함수는 입력을 하나 이상 받습니다(언어 안내서 15장). 입력 없는 값은 "
                         "어휘에 매개변수 없는 define 으로 적습니다",
             "clash": "함수 {name} 의 이름이 어휘 {vocab} 의 {what} 과(와) 같습니다",
             "clash-feature": "함수 {name} 의 이름이 같은 폴더의 기능 {name} 과(와) 같습니다. 부름이 어느 쪽인지 갈리지 않습니다",
             "cycle": "함수 {name}: {path} 처럼 자기 자신을 다시 부릅니다. 함수에는 재귀가 없습니다(언어 안내서 15장)"},
      forms={"command": "{name} 은(는) 함수 파일입니다. 이 명령은 기능만 받습니다(함수에는 상태와 사건열이 없음)"})
# C-57(199-2 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 284): 함수 쪽의 선택 규칙(결정 118, 134). when 갈래의 조건이 살피는
# 식(비교, is one of, between 의 왼쪽 식과 그대로 조건으로 쓴 예·아니오 값. 같은 나무는 하나)이 둘 이상이거나 갈래가 다섯을
# 넘으면 결정표로 쓴다. 결정표 쪽은 decision-choice 다
CHOICE = ("함수 {name} 의 when 갈래가 살피는 식은 {exprs}({n}개)이고 갈래는 {rows}개입니다. 살펴볼 식이 둘 이상이거나 갈래가 "
          "다섯을 넘는 규칙은 함수의 when 갈래가 아니라 결정표로 씁니다(결정 118, 134)")
# 14-1 의 답 (다)와 (마)(사용자가 2026-12-21 에 정함): 거절이 있는 함수의 글(꼴 refuses)에 고칠 길을 적는다. 14-1 의 답
# (가)(사용자가 2026-12-22 에 정함, C-59)부터 결정표도 거절하므로 그 길은 결정표의 refused 다. 예전 글은 "결정표는 거절하지
# 못하므로, 거절은 식 하나로 가르는 함수에 두고 나머지를 거절 없는 결정표로 빼 부릅니다"였다
entry("function-choice", "error", "오류", CHOICE, "form", "syntax",
      forms={"refuses": CHOICE + ". 거절은 결정표의 result 칸에 'refused <사유>' 로 적고 결정표의 머리줄에 refuses "
                                 "<사유> 를 적습니다"})
entry("function-refuses", "error", "오류", "함수 {name}: {reason}", "references",
      parts={"undeclared": "갈래 {branch} 이(가) refused {word} 을(를) 내는데 머리줄의 refuses 에 그 사유가 없습니다. 거절은 "
                           "머리줄에 드러나야 합니다(언어 안내서 15장)",
             "unused": "머리줄이 refuses {word} 을(를) 적었는데 그 사유로 거절하는 갈래가 없습니다"})
entry("function-overlap", "error", "오류",
      "겹침: 함수 {name} 의 입력 {input} 에 맞는 갈래가 {n}개입니다(갈래 {branches}). 열거한 입력 가운데 갈래가 겹치는 입력은 "
      "{count}가지입니다", "overlap")
entry("function-gap", "error", "오류",
      "빈틈: 함수 {name} 의 입력 {input} 에 맞는 갈래가 없습니다. 열거한 입력 가운데 맞는 갈래가 없는 입력은 {count}가지입니다. "
      "그 밖의 경우를 뜻하는 갈래는 없습니다", "empty-cell")
entry("function-vacuous", "error", "오류", "공허함: 함수 {name} 의 갈래 {branch} 에 맞는 입력이 열거한 입력 가운데 없습니다",
      "vacuous")
entry("function-reads", "error", "오류", "함수 {name}: {reason}", "names", "syntax",
      parts={"field": "{text} 은(는) 상태를 읽습니다. 함수는 입력만 읽습니다(언어 안내서 15장)",
             "count": "count of 는 사건의 횟수(상태)를 읽습니다. 함수는 입력만 읽습니다(언어 안내서 15장)",
             "collection": "모음 {text} 은(는) 범위의 개체(상태)를 읽습니다. 함수는 입력만 읽습니다(언어 안내서 15장)",
             "lookup": "{text} 은(는) 범위의 개체(상태)를 찾습니다. 함수는 입력만 읽습니다(언어 안내서 15장)",
             "name": "알 수 없는 이름 {text}. 함수의 식은 입력, 열거 값, yes, no 만 이름으로 씁니다",
             # 평가 반복 60바퀴의 작은 것 3(C-113). 예전에는 알 수 없는 이름이라고만 했다
             "none": "none 은 값이 아닙니다. gives 에는 값을 정하는 식 하나나 'when <조건>: <값>' 갈래를 적고, 값을 내지 않는 갈래는 "
                     "머리줄에 refuses <사유> 를 적고 'when <조건>: refused <사유>' 로 적습니다",
             "now": "now 는 함수에서 쓸 수 없습니다. 함수는 같은 입력에 늘 같은 결과를 냅니다(언어 안내서 15장)",
             "result": "result 는 always 의 명제에서만 씁니다",
             "define": "어휘의 정의 {text} 을(를) 부릅니다. 함수는 함수와 결정표만 부릅니다",
             "feature": "기능 {text} 을(를) 부릅니다. 함수는 기능을 부르지 못합니다(기능이 함수를 부름. 언어 안내서 15장)",
             "unknown": "알 수 없는 함수나 결정표 {text} 을(를) 부릅니다. 같은 폴더에 같은 어휘를 쓰는 함수나 결정표 파일이 "
                        "있어야 합니다",
             "vocabulary": "함수 {text} 은(는) 어휘 {uses} 를 씁니다. 같은 어휘({vocab})를 쓰는 함수와 결정표만 부릅니다",
             # C-54 나(독립 검토 INT-3): 부른 이름의 파일이 결정표일 때. 함수일 때는 위의 글 그대로다
             "decision-vocabulary": "결정표 {text} 은(는) 어휘 {uses} 를 씁니다. 같은 어휘({vocab})를 쓰는 함수와 결정표만 "
                                    "부릅니다"},
      # 기능이 부른 이름의 함수 파일이 다른 어휘를 쓸 때(함수가 함수를 부를 때와 같은 까닭)
      forms={"feature": "기능 {name}: {reason}"})
entry("function-values", "error", "오류", "함수 {name} 의 입력 {param}: {reason}", "human-file", "syntax",
      # 예·아니오와 이름 붙은 열거 타입의 입력은 values 줄이 없으면 선언된 전체로 연다(196-3 의 답, 사용자가 2026-12-19 에
      # 정함. 발견 22, 받는 사건의 값의 결정 150 과 같은 길). 그래서 이 조각은 수 타입의 입력에만 나온다
      parts={"missing": "타입 {type} 에 범위 {world} 의 values 줄이 없습니다. 함수의 입력은 범위가 values 로 열어야 합니다"
                        "(결정 108, 언어 안내서 15장)"},
      forms={"too-many": "함수 {name}: 열거한 입력이 {n}가지로 상한 {cap} 을(를) 넘어 갈래를 확인하지 않았습니다. 범위의 values "
                         "줄을 줄입니다"})
entry("function-always", "error", "오류",
      "함수 {name} 의 명제 {id} 이(가) 입력 {input} 에서 거짓입니다(결과 {result}). 확인한 것은 값을 내는 열거한 입력입니다",
      "invariant")
entry("function-negative", "error", "오류", "함수 {name} 의 {where}: 입력 {input} 에서 {detail}", "negative",
      # too-many: C-54 나(196-9 의 답)부터 단순한 비교로 좁히지 못한 때만 나온다. 앞의 글은 그대로이고 까닭을 덧붙인다
      forms={"too-many": "함수 {name} 의 {where}: since guard 를 볼 선언된 전체의 입력이 {n}가지로 상한 {cap} 을(를) 넘어 "
                         "근거를 확인하지 않았습니다. " + NOT_NARROWED,
             # [2/3] 이 타입으로 확인한 값이 열거한 입력에서 정해지지 않음(부른 함수가 그 입력에서 값을 내지 못함 따위)
             "enumerated": "함수 {name} 의 {where}: 열거한 입력 {input} 에서 {detail}",
             # C-54 나(196-9 의 답, 사용자가 2026-12-19 에 정함): 넓은 타입에서 since guard 의 조건이 단순한 비교이면 그것으로
             # 좁힌 입력의 구간에서 값을 구간으로 확인한다. {detail} 은 아래 조각 interval-*
             "interval": "함수 {name} 의 {where}: since guard 의 조건으로 좁힌 입력의 구간({ranges})에서 {detail}"},
      parts=INTERVAL_PARTS)
# C-57(199-10 의 답 (가), 결정 285): 기능에서 requires 가 있는 함수의 근거는 부름을 바로 감싼 since guard 하나뿐이다. 예전 글은
# 'since <근거>' 였다. 자리마다의 꼴(feature-nowhere, feature-any)은 거절할 수 있는 함수의 부름(function-call)과 같다
REQUIRES = "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 "
entry("requires-since", "error", "오류", REQUIRES + "합니다(언어 안내서 15장). 부름 바로 뒤에 since guard 를 적습니다", "sub-basis",
      # 함수 파일 안: 이 부름의 근거는 when 갈래의 값의 맨 바깥의 since guard(명제를 섞은 목록도 됨)뿐이다(function.sinces)
      forms={"guard": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 합니다(언어 안내서 15장). 이 "
                      "갈래의 값 끝에 since guard 를 적습니다",
             # C-54 나: 결정표 안. 이 부름의 근거는 result 칸의 맨 바깥의 since guard 뿐이다(함수의 when 갈래의 값과 같은 가장 좁은 꼴)
             "decision-guard": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 합니다(언어 안내서 15장). "
                               "이 행의 result 칸 끝에 since guard 를 적습니다",
             "decision-nowhere": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 하는데(언어 안내서 15장), "
                                 "결정표의 {place} 에는 since 를 적지 못해 아직 부르지 못합니다. since 는 result 칸 끝에만 적습니다",
             "decision-inner": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 하는데(언어 안내서 15장), "
                               "결정표의 since guard 는 result 칸 끝에 하나만 적으므로 그 부름이 result 칸 전체일 때만 근거가 "
                               "됩니다. 칸의 안쪽에서는 아직 부르지 못합니다",
             "decision-any": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 하는데(언어 안내서 15장), 칸이 "
                             "모두 any 인 행에는 since guard 의 근거가 될 조건이 없어 아직 부르지 못합니다",
             "bare": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 합니다(언어 안내서 15장). gives 를 "
                     "when 갈래로 나누고 그 값 끝에 since guard 를 적습니다",
             "nowhere": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 하는데(언어 안내서 15장), 함수의 "
                        "{place} 에는 since 를 적지 못해 아직 부르지 못합니다. since 는 when 갈래의 값 끝에만 적습니다",
             # 갈래의 값 끝에 since guard 가 이미 있는데 부름이 값의 안쪽에 있음(since 는 값의 맨 바깥에 하나만)
             "inner": "{where}: 함수 {name} 은(는) requires 가 있어 부르는 쪽이 since 로 그 근거를 보여야 하는데(언어 안내서 15장), 함수의 "
                      "since guard 는 갈래의 값 끝에 하나만 적으므로 그 부름이 갈래의 값 전체일 때만 근거가 됩니다. 값의 안쪽에서는 "
                      "아직 부르지 못합니다",
             # C-57(199-10): 기능에서 since guard 를 적지 못하는 자리, 조건 없는 행, guard 가 든 근거 목록
             "feature-nowhere": REQUIRES + "하는데(언어 안내서 15장), 이 자리에는 since guard 를 적지 못해 아직 부르지 못합니다. since guard "
                                           "는 새 꼴의 표에서 when 이 있는 행의 does 와 emits 에만 씁니다(결정 169)",
             "feature-any": REQUIRES + "하는데(언어 안내서 15장), 조건 없는 행(any)에는 since guard 의 근거가 될 when 이 없어 아직 부르지 "
                                       "못합니다. 행을 when 의 조건으로 나누고 그 행의 does 나 emits 에서 부름 바로 뒤에 since "
                                       "guard 를 적습니다(결정 169)"})
# 200-2 의 답 (가)(사용자가 2026-12-21 에 정함): requires 가 있는 함수의 부름도 since guard, I1 처럼 guard 가 든 근거 목록을
# 받는다(결정 287 과 같음). 그 목록을 알리던 꼴 guard-list 는 지웠다
# C-57(13-3 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 280): 부르는 쪽(기능, 함수, 결정표)의 check 는 부른 함수와 결정표의
# 담는 자리와 근거([2/3], 선언된 전체)도 돌린다. 그것이 통과하지 않으면 부르는 쪽도 오류다. 부른 단위가 다시 부르는 단위의 것도
# 본다(꼴 nested). {detail} 은 그 단위의 첫 진단의 글이다. 부른 단위의 갈래와 명제는 보지 않는다(가장 좁은 꼴)
CALLEE = "그 파일의 check 가 통과해야 부를 수 있습니다"
entry("callee-basis", "error", "오류",
      "{where}: 부른 {noun} {name} 의 담는 자리와 근거가 확인되지 않습니다({file}: {detail}). " + CALLEE, "sub-basis",
      forms={"nested": "{where}: 부른 {noun} {name} 이(가) 부르는 {inner_noun} {inner} 의 담는 자리와 근거가 확인되지 "
                       "않습니다({file}: {detail}). " + CALLEE,
             # 2단계의 마: 다른 단위의 명제를 인용한 since 는 범위가 연 입력에서도 본다(function.cited_failures)
             "unopened": "{where}: 부른 {inner_noun} {inner} 의 값은 다른 단위의 명제를 근거로 들어 범위가 연 입력에서도 보아야 하는데, "
                         "이 범위가 그 입력을 열지 않습니다({detail})"})
# 2단계의 마(fn_cited, 발견 18): 다른 단위의 명제를 since 로 인용한 값에서, 부르는 쪽이 넘긴 인자에 그 명제가 거짓이다. 그 단위의
# check 는 범위가 연 입력에서만 그 명제를 보았으므로 여기서 드러날 수 있다
entry("cited-false", "error", "오류",
      "{where}: 근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 단위의 입력 "
      "{caller} 이(가) 그 인자를 넘깁니다", "sub-basis",
      # 결정 313 의 2(C-60): 기능 표의 행이 인용한 것. 탐색이 도달한 값에서 보고, 그 인자를 넘긴 시나리오를 함께 싣는다
      forms={"row": "근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 행이 그 "
                    "인자를 넘깁니다",
             # 넘긴 인자가 포화된 횟수를 읽어 난 것이면 값이 정해지지 않는 걸음(negative-reached)처럼 덧붙인다. 판정은 그대로다
             "row-saturated": "근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 "
                              "행이 그 인자를 넘깁니다. 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 참일 수 있습니다",
             # 결정 407(C-74): 표 밖의 문장(불변식, 기한)과 예시의 expect 가 인용한 것. 인자를 넘긴 것의 이름만 행과 다르다
             "statement": "근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 문장이 그 "
                          "인자를 넘깁니다",
             "statement-saturated": "근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 "
                                    "문장이 그 인자를 넘깁니다. 포화된 횟수 {counts} 을(를) 읽은 판정이라 실제 횟수로는 참일 수 있습니다",
             "example": "근거로 인용한 명제 {ref} 이(가) {noun} {name} 의 입력 {input} 에서 거짓입니다(결과 {result}). 이 예시가 그 "
                        "인자를 넘깁니다"})
# 거절할 수 있는 함수의 부름은 부르는 쪽이 since 로 거절 갈래에 닿지 않음을 보일 때만 받는다(196-1 의 답, 사용자가
# 2026-12-19 에 정함. 발견 20). 가장 좁은 꼴은 requires 가 있는 함수의 부름과 같다: 부름이 since 바로 안에 있어야 하고(as 는
# 지남), 함수와 결정표 안에서는 when 갈래의 값과 result 칸 전체에 붙인 since guard(명제를 섞은 목록도 됨)뿐이다. 근거가 성립하는지는 기능이면 탐색이
# 도달한 값에서(negative-reached), 함수와 결정표이면 [2/3] 이 선언된 전체에서 본다(function-negative). 꼴(form)은 requires-since 와
# 같은 자리를 가른다
REFUSING = ("{where}: 거절할 수 있는 {noun} {name} 을(를) 부릅니다. 부르는 쪽은 since 로 거절 {spot}에 닿지 않음을 보여야 "
            "합니다(발견 20). ")


def callee_noun(p):
    """부른 것의 이름. 결정표도 거절하므로(14-1 의 답 (가), C-59) 결정표의 부름이면 값 callee 가 decision 이다. 함수의 부름의
    값은 예전 그대로다(--json 의 키가 같음)."""
    # 결정표의 거절은 칸(결정 304)이고 함수의 거절은 갈래다(C-59 의 독립 검토 docs-6)
    dc = p.get("callee") == "decision"
    return {"noun": "결정표" if dc else "함수", "spot": "칸" if dc else "갈래"}


entry("function-call", "error", "오류", REFUSING + "부름 바로 뒤에 since guard 를 적습니다", "form", "syntax",
      shape=callee_noun,
      forms={"guard": REFUSING + "이 갈래의 값 끝에 since guard 를 적습니다",
             "bare": REFUSING + "gives 를 when 갈래로 나누고 그 값 끝에 since guard 를 적습니다",
             "nowhere": REFUSING + "함수의 {place} 에는 since 를 적지 못해 아직 부르지 못합니다. since 는 when 갈래의 값 끝에만 "
                                   "적습니다",
             "inner": REFUSING + "함수의 since guard 는 갈래의 값 끝에 하나만 적으므로 그 부름이 갈래의 값 전체일 때만 근거가 "
                                 "됩니다. 값의 안쪽에서는 아직 부르지 못합니다",
             "decision-guard": REFUSING + "이 행의 result 칸 끝에 since guard 를 적습니다",
             "decision-nowhere": REFUSING + "결정표의 {place} 에는 since 를 적지 못해 아직 부르지 못합니다. since 는 result 칸 끝에만 "
                                            "적습니다",
             "decision-inner": REFUSING + "결정표의 since guard 는 result 칸 끝에 하나만 적으므로 그 부름이 result 칸 전체일 때만 "
                                          "근거가 됩니다. 칸의 안쪽에서는 아직 부르지 못합니다",
             "decision-any": REFUSING + "칸이 모두 any 인 행에는 since guard 의 근거가 될 조건이 없어 아직 부르지 못합니다",
             # 독립 검토의 재확인 SEM-3: 기능에서 since guard 를 적지 못하는 자리(결정 169). 예전에는 적지 못하는 since guard 를
             # 적으라고 안내했다
             "feature-nowhere": REFUSING + "이 자리에는 since guard 를 적지 못해 아직 부르지 못합니다. since guard 는 새 꼴의 표에서 "
                                           "when 이 있는 행의 does 와 emits 에만 씁니다(결정 169)",
             "feature-any": REFUSING + "조건 없는 행(any)에는 since guard 의 근거가 될 when 이 없어 아직 부르지 못합니다. 행을 "
                                       "when 의 조건으로 나누고 그 행의 does 나 emits 에서 부름 바로 뒤에 since guard 를 적습니다"
                                       "(결정 169)"})
# C-57(199-13 의 답 (가), 결정 287): since guard, I1 처럼 guard 가 든 근거 목록도 받는다. 그 목록을 알리던 꼴 guard-list 는 지웠다


# ───────────────────────── 구역: decision (2단계의 결정표, C-54 나) ─────────────────────────
# 결정표 파일(decision)의 읽기, 선택 규칙(결정 118, 134), 행의 확인(열거한 값), 담는 자리와 근거(선언된 전체), 명제. 판정은 함수와
# 같은 펼친 꼴(행마다 조건 하나와 결과 하나, 8절)에서 하므로 코드마다 함수의 것과 짝을 둔다. 새 §8 행은 두지 않고 함수의 코드와
# 같은 행에 묶는다(guide-ai.md 의 줄 수를 지킴). 함수의 조각과 글이 같은 것은 function-form 의 조각을 그대로 쓴다

zone("decision")
entry("decision-form", "error", "오류", "결정표 파일을 해석하지 못했습니다: {reason}", "form", "syntax",
      parts={"header": "머리줄은 'decision <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2' 꼴이어야 "
                       "합니다({text!r})",
             "mark": "결정표 {name} 의 머리줄에 꼴의 표지 grammar: 2 가 없습니다. 결정표는 2단계의 꼴이라 표지가 없는 옛 꼴이 "
                     "없습니다. 머리줄에 grammar: 2 를 적습니다",
             "param": "입력 {param} 에 타입이 없습니다. 결정표의 입력은 '<이름>: <타입>' 으로 적습니다",
             "type": "{what}의 타입 {type} 은(는) 결정표에 쓸 수 없습니다. 결정표의 입력과 결과는 어휘 {vocab} 의 수 타입, 이름 "
                     "붙은 열거 타입, 이름 붙은 예·아니오 타입, yes or no 입니다",
             "section-unknown": "알 수 없는 절 {name}. 결정표의 절은 table, always 와, 적지 않아도 되는 examples 입니다",
             "section-order": "절 {name} 의 자리가 맞지 않습니다. 결정표의 절은 table, always, examples 의 차례로 하나씩 "
                              "적습니다",
             "section-missing": "절 {name} 이(가) 없습니다. table 에는 머리 행과 행을, always 에는 명제나 none 을 적습니다",
             "section-blank": "{name} 절에 머리만 있습니다. table 에는 머리 행과 행을, always 에는 명제나 none 을 적습니다",
             "section-blank-examples": EXAMPLES_BLANK,
             "table-line": "table 의 줄은 '|' 로 시작하고 끝나는 표의 행이어야 합니다({text!r})",
             "head": "table 의 머리 행은 '| # | <살펴볼 식> | … | result |' 꼴이어야 합니다({text!r})",
             "no-rows": "table 에 행이 없습니다. 머리 행 아래에 행을 하나 이상 적습니다",
             "cells": "행 {row} 의 칸이 {n}개입니다. 머리 행처럼 {want}개(번호, 살펴볼 식 {exprs}개, result)를 적습니다",
             "row-id": "행의 번호 {text!r} 은(는) 1 이상의 정수가 아닙니다",
             "row-twice": "행 번호 {row} 이(가) 두 번 있습니다",
             "blank": "행 {row} 의 칸이 비었습니다. 보지 않는 열은 any 로 적습니다(언어 안내서 15장)",
             "condition-cell": "행 {row} 의 칸 {text!r}: 머리 {head} 은(는) 조건이라 칸에 yes, no, any 만 적습니다",
             "value-cell": "행 {row} 의 칸 {text!r}: 값만 쓴 칸은 열거 값, 정수 리터럴, yes, no 입니다. 다른 식과 견주려면 "
                           "'equals <식>' 으로 적습니다",
             "cell": "행 {row} 의 칸 {text!r}: 칸은 '<비교> <항>', 'is one of <값>, …', 'between <항> and <항> inclusive', "
                     "값 하나, any 가운데 하나입니다(언어 안내서 15장). 조건을 and 나 or 로 잇지 않습니다",
             # 독립 검토의 재확인 SEM-1: 해석하지 못한 칸은 칸에 적은 글과 해석기가 댄 까닭을 함께 싣는다
             "cell-syntax": "행 {row} 의 칸 {text!r} 을(를) 해석하지 못했습니다({why}). 칸은 '<비교> <항>', "
                            "'is one of <값>, …', 'between <항> and <항> inclusive', 값 하나, any 가운데 하나입니다(언어 안내서 15장). "
                            "조건을 and 나 or 로 잇지 않습니다",
             # C-59(199-5 의 답 (A)): 부름을 머리에 둔 열의 칸 yes, no 를 equals yes, equals no 로 받아 조각 call-cell 을 지웠다.
             # 14-1 의 답 (가)(결정 292의 1 을 바꿈): 결정표도 거절한다. 머리줄의 refuses 를 막던 조각 refuses 를 지웠고,
             # result 칸의 refused 는 'refused <사유>' 꼴이 아닐 때만 이 글이다(예전에는 refused 이면 늘 오류였다)
             "refused": "행 {row} 의 result {text!r}: 거절은 'refused <사유>' 로 적고, 그 사유를 머리줄의 refuses 에 "
                        "적습니다(언어 안내서 15장)",
             "since-any": "행 {row} 의 칸이 모두 any 라 since guard 의 근거가 될 조건이 없습니다(결정 111, 169)",
             "since-place": "since 는 result 칸에만 적습니다({where})",
             "since-inner": "since {refs} 는 result 칸 전체의 근거라 칸의 맨 끝에 하나만 적습니다. 식 안쪽의 since 는 받지 "
                            "않습니다",
             "evidence": "명제 {id} 의 증거 줄은 requires checked 여야 합니다. 결정표의 명제에 요구할 수 있는 증거는 checked 뿐입니다",
             "twice": "함수나 결정표 {name} 이(가) 같은 폴더에 둘 있습니다({files})",
             "no-param": "결정표 {name} 에 입력이 없습니다. 결정표는 입력을 하나 이상 받습니다(언어 안내서 15장). 입력 없는 값은 "
                         "어휘에 매개변수 없는 define 으로 적습니다",
             "clash": "결정표 {name} 의 이름이 어휘 {vocab} 의 {what} 과(와) 같습니다",
             "clash-feature": "결정표 {name} 의 이름이 같은 폴더의 기능 {name} 과(와) 같습니다. 부름이 어느 쪽인지 갈리지 않습니다",
             "cycle": "결정표 {name}: {path} 처럼 자기 자신을 다시 부릅니다. 함수와 결정표에는 재귀가 없습니다(언어 안내서 15장)"},
      forms={"command": "{name} 은(는) 결정표 파일입니다. 이 명령은 기능만 받습니다(결정표에는 상태와 사건열이 없음)"})
# 선택 규칙(결정 118, 134): 식 하나만 살피고 행이 다섯 이하인 결정표는 오류다. 살피는 식은 any 가 아닌 칸이 있는 머리의 식이다
# (모든 칸이 any 인 열은 보지 않으므로 세지 않음. 가장 좁은 꼴)
entry("decision-choice", "error", "오류",
      "결정표 {name} 이(가) 살피는 식은 {exprs}이고 행은 {rows}개입니다. 식 하나만 살피고 행이 다섯 이하인 규칙은 결정표가 "
      "아니라 함수의 when 갈래로 씁니다(결정 118, 134)", "form", "syntax")
entry("decision-reads", "error", "오류", "결정표 {name}: {reason}", "names", "syntax",
      parts={"field": "{text} 은(는) 상태를 읽습니다. 결정표는 입력만 읽습니다(언어 안내서 15장)",
             "count": "count of 는 사건의 횟수(상태)를 읽습니다. 결정표는 입력만 읽습니다",
             "collection": "모음 {text} 은(는) 범위의 개체(상태)를 읽습니다. 결정표는 입력만 읽습니다",
             "lookup": "{text} 은(는) 범위의 개체(상태)를 찾습니다. 결정표는 입력만 읽습니다",
             "name": "알 수 없는 이름 {text}. 결정표의 식은 입력, 열거 값, yes, no 만 이름으로 씁니다",
             "none": "none 은 값이 아닙니다. result 칸에는 값을 적고, 값을 내지 않는 행은 머리줄에 refuses <사유> 를 적고 "
                     "refused <사유> 로 적습니다",
             "now": "now 는 결정표에서 쓸 수 없습니다. 결정표는 같은 입력에 늘 같은 결과를 냅니다",
             "result": "result 는 always 의 명제에서만 씁니다",
             "define": "어휘의 정의 {text} 을(를) 부릅니다. 결정표는 함수와 결정표만 부릅니다",
             "feature": "기능 {text} 을(를) 부릅니다. 결정표는 기능을 부르지 못합니다(기능이 결정표를 부름. 언어 안내서 15장)",
             "unknown": "알 수 없는 함수나 결정표 {text} 을(를) 부릅니다. 같은 폴더에 같은 어휘를 쓰는 함수나 결정표 파일이 "
                        "있어야 합니다",
             "vocabulary": "{text} 은(는) 어휘 {uses} 를 씁니다. 같은 어휘({vocab})를 쓰는 함수와 결정표만 부릅니다"})
entry("decision-values", "error", "오류", "결정표 {name} 의 입력 {param}: {reason}", "human-file", "syntax",
      parts={"missing": "타입 {type} 에 범위 {world} 의 values 줄이 없습니다. 결정표의 수 입력은 범위가 values 로 열어야 "
                        "합니다(결정 108, 언어 안내서 15장)"},
      forms={"too-many": "결정표 {name}: 열거한 입력이 {n}가지로 상한 {cap} 을(를) 넘어 행을 확인하지 않았습니다. 범위의 values "
                         "줄을 줄입니다"})
entry("decision-overlap", "error", "오류",
      "겹침: 결정표 {name} 의 입력 {input} 에 맞는 행이 {n}개입니다(행 {branches}). 열거한 입력 가운데 행이 겹치는 입력은 "
      "{count}가지입니다", "overlap")
entry("decision-gap", "error", "오류",
      "빈틈: 결정표 {name} 의 입력 {input} 에 맞는 행이 없습니다. 열거한 입력 가운데 맞는 행이 없는 입력은 {count}가지입니다. "
      "그 밖의 경우를 뜻하는 행은 없습니다", "empty-cell")
entry("decision-vacuous", "error", "오류", "공허함: 결정표 {name} 의 행 {branch} 에 맞는 입력이 열거한 입력 가운데 없습니다",
      "vacuous")
# C-59(14-1 의 답 (가), 사용자가 2026-12-22 에 정함): 결정표도 거절한다. 함수의 function-refuses 와 짝이고 글은 행으로 적는다
entry("decision-refuses", "error", "오류", "결정표 {name}: {reason}", "references",
      parts={"undeclared": "행 {branch} 이(가) refused {word} 을(를) 내는데 머리줄의 refuses 에 그 사유가 없습니다. 거절은 "
                           "머리줄에 드러나야 합니다(언어 안내서 15장)",
             "unused": "머리줄이 refuses {word} 을(를) 적었는데 그 사유로 거절하는 행이 없습니다"})
entry("decision-always", "error", "오류",
      "결정표 {name} 의 명제 {id} 이(가) 입력 {input} 에서 거짓입니다(결과 {result}). 확인한 것은 열거한 입력입니다",
      "invariant",
      # C-59(결정 304, 독립 검토 decision-2): 거절한 결정표는 함수처럼 거절한 입력을 빼고 명제를 본다
      forms={"refusing": "결정표 {name} 의 명제 {id} 이(가) 입력 {input} 에서 거짓입니다(결과 {result}). 확인한 것은 값을 내는 "
                         "열거한 입력입니다"})
entry("decision-negative", "error", "오류", "결정표 {name} 의 {where}: 입력 {input} 에서 {detail}", "negative",
      forms={"too-many": "결정표 {name} 의 {where}: since guard 를 볼 선언된 전체의 입력이 {n}가지로 상한 {cap} 을(를) 넘어 "
                         "근거를 확인하지 않았습니다. " + NOT_NARROWED,
             "enumerated": "결정표 {name} 의 {where}: 열거한 입력 {input} 에서 {detail}",
             "interval": "결정표 {name} 의 {where}: since guard 의 조건으로 좁힌 입력의 구간({ranges})에서 {detail}"},
      parts=INTERVAL_PARTS)


# ───────────────────────── 구역: cli (같은 인터프리터에서 부르는 goethe.run, C-21) ─────────────────────────
# 명령줄의 사람용 출력에는 나오지 않는다. 인자 오류는 argparse 가 표준 오류에 usage 를 찍고,
# 검사기 안의 예외는 Traceback 이다. --json 과 goethe.run() 의 결과에만 이 진단이 들어간다.

zone("cli")
entry("bad-arguments", "error", "오류", "명령의 인자가 맞지 않습니다: {detail}", "usage", "usage")
entry("internal-error", "error", "오류", "검사기가 이 입력을 처리하다가 멈췄습니다 ({exception}, {function})", "internal",
      "internal")
