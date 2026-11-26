"""원고(goethe-lang/docs/guide-human.md)의 한 장을 읽는 엄격한 변환기 (설계 8.1절, 8.2절, 10절 3단계).

3단계의 변환기다. 5장에 필요한 구문만 읽는다. 모르는 구문을 만나면 줄 번호와 함께 MarkdownError 를
낸다. 빌드는 그 자리에서 멈춘다(설계 8.2절 "모르는 구문을 만나면 빌드가 실패한다"). 구문을 짐작해
그럴듯하게 찍는 일은 하지 않는다. 다른 장을 찍는 단계(4단계)가 구문을 하나씩 더한다.

읽는 것 (5장이 쓰는 것이 전부다)
  장 머리     '## <번호>. <제목>' 한 줄. 장의 첫 줄이다
  문단        한 줄짜리 문단. 빈 줄로 나뉜다
  코드 블록   ``` 만 있는 줄로 열고 닫는다. 언어 표시가 없다. 안의 글은 손대지 않는다
  표          '|' 로 시작하고 끝나는 줄. 머리줄 다음에 '| --- | --- |' 꼴의 구분 줄(맞춤 표시 없음)
  인라인 코드  백틱 하나로 감싼 글. 문단과 표의 칸 안

모르는 것 (만나면 MarkdownError)
  다른 깊이의 제목, 목록, 인용, 가로줄, 들여쓴 코드, 언어 표시가 붙은 코드 블록, 닫지 않은 코드 블록,
  여러 줄 문단, 맞춤 표시가 있는 표, 칸 수가 다른 행, 강조(* _ ~), 링크와 그림([ ] !), HTML 과 자동 링크
  (< >), 역슬래시 이스케이프, 문자 참조(&), 백틱 둘 이상이나 짝이 없는 백틱, 줄 끝의 공백(강제 줄바꿈)

낱말을 바꾸지 않는다(설계 3.2절의 조판 원칙 1). 따옴표도 고치지 않는다. 바꾸는 것은 HTML 의 꼴뿐이고,
그 글자는 html.escape 로 감싼다. 표준 라이브러리만 쓰고 Python 3.9 이상에서 돈다.

문서 한 벌 (document, PG-13)
  장이 아니라 파일 하나를 한 쪽으로 찍는 원고(goethe-lang/docs/cheatsheet.md)를 읽는다. 위의 구문에 둘을 더한다.
  쪽 머리   '# <제목>' 한 줄. 파일의 첫 줄이다
  절 머리   '## <번호>. <제목>'. 번호는 1부터 차례로 오른다
  그 밖의 구문은 장과 같이 읽고, 모르는 구문에서 같이 멈춘다. 장(chapter, parse)의 동작은 바꾸지 않는다.
"""
import html
import re

CHAPTER_HEAD = re.compile(r"^## (\d+)\. (\S.*)$")
PAGE_HEAD = re.compile(r"^# (\S.*)$")
ANY_H2 = re.compile(r"^## ")
FENCE = "```"
TABLE_DELIM = re.compile(r"^\|(?: ?-{3,} ?\|)+$")

# 줄 머리의 꼴 → 모르는 구문의 이름. 위에서부터 처음 맞는 것 하나를 알린다.
UNKNOWN_LINE = [
    (re.compile(r"^#{1,6}( |$)"), "제목"),
    (re.compile(r"^ {0,3}([-*_])( *\1){2,} *$"), "가로줄"),
    (re.compile(r"^ {0,3}[-*+]( |$)"), "목록"),
    (re.compile(r"^ {0,3}\d{1,9}[.)]( |$)"), "번호 목록"),
    (re.compile(r"^ {0,3}>"), "인용"),
    (re.compile(r"^( {4}|\t)"), "들여쓴 코드"),
    (re.compile(r"^ {0,3}(```|~~~)"), "코드 블록의 꼴"),
    (re.compile(r"^ {1,3}\S"), "줄 머리의 공백"),
    (re.compile(r"^ {0,3}(=+|-+) *$"), "밑줄 제목"),
]

# 인라인 코드 밖에서 만나면 안 되는 글자 → 구문의 이름. 위에서부터 처음 맞는 것 하나를 알린다.
UNKNOWN_INLINE = [
    ("\\", "역슬래시 이스케이프"), ("&", "문자 참조(&)"), ("!", "그림(!)"),
    ("<", "HTML 이나 자동 링크(<)"), (">", "HTML 이나 자동 링크(>)"),
    ("[", "링크([)"), ("]", "링크(])"),
    ("*", "강조(*)"), ("_", "강조(_)"), ("~", "취소선(~)"),
]


class MarkdownError(Exception):
    """모르는 구문. line 은 원고의 줄 번호(1부터)다."""

    def __init__(self, line, what, text=""):
        self.line, self.what, self.text = line, what, text
        tail = f": {text[:60]!r}" if text else ""
        super().__init__(f"{line}행: {what}{tail}")


def chapter(text, number):
    """원고에서 '## <number>. ' 로 시작하는 장을 찾는다.

    (제목, 첫 줄 번호, 줄 목록) 을 돌려준다. 장은 그 머리줄부터 다음 '## ' 머리줄 앞까지이고, 끝의 빈 줄은
    뺀다. 장이 없거나 둘 이상이면 MarkdownError 다.
    """
    lines = text.split("\n")
    heads = [(i, CHAPTER_HEAD.match(ln)) for i, ln in enumerate(lines)]
    found = [(i, m) for i, m in heads if m and int(m.group(1)) == number]
    if len(found) != 1:
        raise MarkdownError(1, f"'## {number}. ' 로 시작하는 장이 {len(found)}개입니다 (하나여야 합니다)")
    start, m = found[0]
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if ANY_H2.match(lines[j]):
            end = j
            break
    body = lines[start:end]
    while body and body[-1].strip() == "":
        body.pop()
    return m.group(2), start + 1, body


def inline(text, line):
    """한 줄의 글을 HTML 로 바꾼다. 인라인 코드만 안다. 모르는 구문이면 MarkdownError 다."""
    if text != text.rstrip():
        raise MarkdownError(line, "줄 끝의 공백", text)
    if "``" in text:
        raise MarkdownError(line, "백틱 둘 이상의 인라인 코드", text)
    parts = text.split("`")
    if len(parts) % 2 == 0:
        raise MarkdownError(line, "짝이 없는 백틱", text)
    out = []
    for k, part in enumerate(parts):
        if k % 2 == 1:
            if part == "" or part != part.strip():
                raise MarkdownError(line, "비었거나 앞뒤에 공백이 있는 인라인 코드", text)
            lang = ' lang="en"' if part.isascii() else ""
            out.append(f'<code{lang} translate="no">{html.escape(part, quote=False)}</code>')
            continue
        for ch, what in UNKNOWN_INLINE:
            if ch in part:
                raise MarkdownError(line, f"모르는 구문입니다 ({what})", text)
        out.append(html.escape(part, quote=False))
    return "".join(out)


def _cells(row, line):
    if not (row.startswith("|") and row.endswith("|")) or len(row) < 2:
        raise MarkdownError(line, "표의 행은 '|' 로 시작하고 끝나야 합니다", row)
    return [c.strip() for c in row[1:-1].split("|")]


def parse(lines, first_line, sections=False):
    """장의 줄 목록을 블록 목록으로 읽는다. first_line 은 lines[0] 의 원고 줄 번호다.

    블록은 사전이다. 모두 kind 와 line(원고의 첫 줄 번호)을 가진다.
      {"kind": "chapter", "number": "5", "title": 글, "html": 제목의 HTML}
      {"kind": "paragraph", "text": 원고의 글, "html": HTML}
      {"kind": "fence", "text": 안의 글(줄바꿈으로 이은 것), "end": 닫는 줄의 번호}
      {"kind": "table", "head": [HTML...], "rows": [[HTML...]...], "end": 마지막 행의 번호}
    sections 가 참이면 문서 한 벌(document)로 읽는다. 첫 블록이 쪽 머리이고 절 머리를 받는다.
      {"kind": "title", "title": 글, "html": HTML}
      {"kind": "section", "number": "3", "title": 글, "html": HTML}
    """
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        ln, no = lines[i], first_line + i
        if ln.strip() == "":
            if ln != "":
                raise MarkdownError(no, "공백만 있는 줄")
            i += 1
            continue
        if i == 0 and sections:
            m = PAGE_HEAD.match(ln)
            if not m:
                raise MarkdownError(no, "문서의 첫 줄은 '# <제목>' 이어야 합니다", ln)
            blocks.append({"kind": "title", "line": no, "title": m.group(1), "html": inline(m.group(1), no)})
            i += 1
            continue
        if sections and ANY_H2.match(ln):
            m = CHAPTER_HEAD.match(ln)
            want = sum(1 for b in blocks if b["kind"] == "section") + 1
            if not m:
                raise MarkdownError(no, "절 머리는 '## <번호>. <제목>' 이어야 합니다", ln)
            if int(m.group(1)) != want or m.group(1) != str(want):
                raise MarkdownError(no, f"절 번호는 차례로 올라야 합니다 ({want} 이어야 합니다)", ln)
            if i + 1 < n and lines[i + 1] != "":
                raise MarkdownError(no + 1, "절 머리 바로 뒤에는 빈 줄이 와야 합니다", lines[i + 1])
            blocks.append({"kind": "section", "line": no, "number": m.group(1), "title": m.group(2),
                           "html": inline(m.group(2), no)})
            i += 1
            continue
        if i == 0:
            m = CHAPTER_HEAD.match(ln)
            if not m:
                raise MarkdownError(no, "장의 첫 줄은 '## <번호>. <제목>' 이어야 합니다", ln)
            blocks.append({"kind": "chapter", "line": no, "number": m.group(1), "title": m.group(2),
                           "html": inline(m.group(2), no)})
            i += 1
            continue
        if ln == FENCE:
            j = i + 1
            while j < n and lines[j] != FENCE:
                j += 1
            if j == n:
                raise MarkdownError(no, "닫지 않은 코드 블록")
            blocks.append({"kind": "fence", "line": no, "end": first_line + j, "text": "\n".join(lines[i + 1:j])})
            i = j + 1
            continue
        if ln.startswith(FENCE):
            raise MarkdownError(no, "언어 표시가 붙은 코드 블록", ln)
        if ln.startswith("|"):
            head = _cells(ln, no)
            if i + 1 >= n or not TABLE_DELIM.match(lines[i + 1]):
                raise MarkdownError(no + 1, "표의 머리줄 다음에는 '| --- |' 꼴의 구분 줄(맞춤 표시 없이)이 와야 합니다",
                                    lines[i + 1] if i + 1 < n else "")
            if len(_cells(lines[i + 1], no + 1)) != len(head):
                raise MarkdownError(no + 1, "구분 줄의 칸 수가 머리줄과 다릅니다", lines[i + 1])
            rows, j = [], i + 2
            while j < n and lines[j].startswith("|"):
                cells = _cells(lines[j], first_line + j)
                if len(cells) != len(head):
                    raise MarkdownError(first_line + j, f"칸이 {len(cells)}개입니다 (머리줄은 {len(head)}개)", lines[j])
                rows.append([inline(c, first_line + j) for c in cells])
                j += 1
            if j < n and lines[j] != "":
                raise MarkdownError(first_line + j, "표 바로 뒤에는 빈 줄이 와야 합니다", lines[j])
            blocks.append({"kind": "table", "line": no, "end": first_line + j - 1,
                           "head": [inline(c, no) for c in head], "rows": rows,
                           "labels": [c.replace("`", "") for c in head]})
            i = j
            continue
        for pat, what in UNKNOWN_LINE:
            if pat.match(ln):
                raise MarkdownError(no, f"모르는 구문입니다 ({what})", ln)
        if i + 1 < n and lines[i + 1] != "":
            raise MarkdownError(no + 1, "여러 줄 문단 (5장의 문단은 모두 한 줄입니다)", lines[i + 1])
        blocks.append({"kind": "paragraph", "line": no, "text": ln, "html": inline(ln, no)})
        i += 1
    return blocks


def document(text):
    """문서 한 벌(파일 전체)을 블록 목록으로 읽는다. 끝의 빈 줄은 뺀다. 모르는 구문이면 MarkdownError 다."""
    lines = text.split("\n")
    while lines and lines[-1].strip() == "":
        lines.pop()
    return parse(lines, 1, sections=True)


def render(block, labels=False):
    """블록 하나를 HTML 로 찍는다. 장 머리는 h1 이다(장마다 파일 하나: 설계 3.1절).

    문서 한 벌의 쪽 머리는 h1, 절 머리는 id 가 s<번호> 인 h2 다. labels 가 참이면 표의 몸 칸마다 머리줄의 글을
    data-label 로 붙인다(좁은 화면에서 행을 쌓을 때 쓴다). 장(ch05)은 labels 없이 찍는다."""
    k = block["kind"]
    if k == "title":
        return f"<h1>{block['html']}</h1>"
    if k == "section":
        return f'<h2 id="s{block["number"]}"><span class="no">{block["number"]}.</span> {block["html"]}</h2>'
    if k == "chapter":
        return f'<h1><span class="no">{block["number"]}.</span> {block["html"]}</h1>'
    if k == "paragraph":
        return f"<p>{block['html']}</p>"
    if k == "fence":
        body = html.escape(block["text"], quote=False)
        return (f'<div class="scroll"><pre class="code" lang="en" translate="no"><code>{body}\n</code></pre></div>')
    if k == "table":
        head = "".join(f'<th scope="col">{c}</th>' for c in block["head"])
        rows = []
        for r in block["rows"]:
            rows.append("<tr>" + f'<th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
        if labels:
            # 좁은 화면에서 행을 칸마다 한 줄로 쌓을 때 칸 앞에 붙일 머리(static/book.css 의 .sheet). 글자는 머리줄의 글이다
            rows = []
            lab = [html.escape(x, quote=True) for x in block["labels"]]
            empty = ' class="empty"'   # 빈 칸은 쌓을 때 감춘다
            for r in block["rows"]:
                cells = [f'<th scope="row" data-label="{lab[0]}">{r[0]}</th>']
                cells += [f'<td data-label="{lab[k]}"{"" if c else empty}>{c}</td>' for k, c in enumerate(r) if k]
                rows.append("<tr>" + "".join(cells) + "</tr>")
        return ('<div class="scroll"><table class="tb">'
                f"<thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
    raise ValueError(k)
