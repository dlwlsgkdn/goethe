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

넓힌 구문 (document(text, extended=True), PG-14)
  AI용 작성법(goethe-lang/docs/guide-ai.md)을 고치지 않고 전부 읽는다. 문서 한 벌의 구문에 다섯을 더한다. 치트북과 장은
  넓힌 구문을 읽지 않는다(extended 를 주지 않으면 전처럼 모르는 구문에서 멈춘다).
  목록        '- <글>' 한 줄짜리 항목. 항목 사이에 빈 줄이 없다. 항목의 글이 다른 블록의 꼴(제목, 가로줄, 목록 따위)로
              시작하면 멈춘다('- - -' 같은 가로줄도 목록으로 읽지 않는다)
  번호 목록   '<n>. <글>' 한 줄짜리 항목. 번호는 1부터 하나씩 오른다(지면의 번호는 <ol> 이 붙이므로 원고와 같아야 한다)
  딸린 블록   항목 바로 뒤의 빈 줄 다음에 항목의 표지 너비('- ' 는 두 칸, '1. ' 은 세 칸)만큼 들여 쓴 줄들. 그 항목에 딸린
              블록(표, 목록, 문단, 코드 블록)으로 읽는다. 딸린 블록이 있는 목록은 CommonMark 의 느슨한 목록이므로 항목마다
              글을 문단으로 찍는다
  강조        '**<글>**'. 인라인 코드를 안에 둘 수 있다. 여는 '**' 는 왼쪽에, 닫는 '**' 는 오른쪽에 붙어야 한다(CommonMark 의
              flanking 규칙). 겹치지 않고, 한 줄 안에서 닫는다. '**' 바로 옆에 ASCII 밖의 구두점이나 기호(→, 「 따위)가 오면
              CommonMark 0.31 과 GitHub 의 GFM 0.29 와 유니코드 표의 판이 서로 다르게 가르므로 멈춘다
  언어 표시   '```<언어>' 로 여는 코드 블록. 언어는 소문자 낱말 하나이고 지면에 찍지 않는다(GitHub 처럼)
  표지 주석   줄 하나를 차지하는 '<!-- generated: <이름> -->', '<!-- /generated -->', '<!-- goethe-output -->'.
              문서 출력 검사(goethe-lang/tests/doc_outputs.py)와 생성 구간(goethe-lang/tools/diagnostics_table.py)의
              표지다. 낱말이 아니므로 지면에 찍지 않는다. 생성 구간은 열고 닫는 짝이 맞아야 하고(겹치지 않는다),
              goethe-output 바로 다음 줄은 코드 블록이어야 한다. 목록 안에는 두지 않는다. 그 밖의 HTML 은 여전히 모른다
  글자 관문: 탭, 줄바꿈 밖의 제어 문자(CR, NUL 따위), 띄어쓰기 밖의 공백 문자(NBSP, U+3000 따위), 공백만 있는 줄은 코드
  블록 안까지 어디서든 받지 않는다. CommonMark 가 이 변환기와 다르게 읽기 때문이다. 인라인 코드 밖의 자동 링크(http://,
  www., 전자 우편 주소 따위)와 제목 끝의 '#', 줄이 하나도 없는 코드 블록도 GitHub 이 다르게 찍으므로 멈춘다.
  넓힌 구문에서도 다른 깊이의 제목, '*' 나 '+' 의 목록, 여러 줄 항목, 항목 사이의 빈 줄, '*' 하나나 '***',
  닫지 않은 강조, 링크, HTML 따위는 모르는 구문이다. 링크가 될 수 없는 대괄호 한 쌍('[현재 진술]' 꼴. LITERAL_BRACKETS)만은
  책 한 벌(book)의 산문과 brackets 를 준 inline 에서만 글자 그대로 읽는다(PG-07e). 다른 문서는 전처럼 멈춘다.

책 한 벌 (book(text), PG-06a)
  책의 원고(goethe-lang/docs/guide-human.md) 전체를 읽는다. 쪽 머리('# '), 첫 장 앞의 앞붙이, '## <번호>. ' 장(1부터 하나씩),
  장 뒤의 번호 없는 '## ' 뒷붙이(연습 1의 답)로 나누고, 장마다 넓힌 구문으로 읽는다. 넓힌 구문에 하나를 더한다.
  바로 이어 들인 목록  항목 바로 다음 줄에 빈 줄 없이 표지 너비만큼 들인 목록. 그 항목에 딸린 목록이고 바깥 목록을 느슨하게
              만들지 않는다(CommonMark 의 tight). 딸린 것은 목록 하나뿐이고, 그 뒤에 빈 줄을 두고 다시 들인 블록은 멈춘다
"""
import html
import re
import string
import unicodedata

CHAPTER_HEAD = re.compile(r"^## (\d+)\. (\S.*)$")
PAGE_HEAD = re.compile(r"^# (\S.*)$")
ANY_H2 = re.compile(r"^## ")
FENCE = "```"
LANG_FENCE = re.compile(r"^```([a-z][a-z0-9+-]*)$")
CLOSE_LIKE = re.compile(r"^ {0,3}`{3,}[ \t]*$")
AUTOLINK = re.compile(r"(?i)(?:https?://|ftp://|www\.|mailto:|xmpp:)|[A-Za-z0-9._+-]@[A-Za-z0-9._-]")
ATX_CLOSE = re.compile(r"(?:^| )#+$")
BULLET = re.compile(r"^- (\S.*)$")
ORDERED = re.compile(r"^(\d{1,9})\. (\S.*)$")
MARK_OPEN = re.compile(r"^<!-- generated: ([a-z0-9][a-z0-9-]*) -->$")
MARK_CLOSE = "<!-- /generated -->"
MARK_OUTPUT = "<!-- goethe-output -->"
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

# 링크가 될 수 없는 대괄호 한 쌍(5단계 PG-07e. 연습 8 의 본문과 힌트가 검사기의 단추 이름 [현재 진술], [변이]를 글자 그대로 옮긴다).
# 안에 대괄호와 백틱이 없고 바로 뒤에 '(', '[', ':' 가 오지 않는 '[글]' 이다. 이 변환기는 링크의 정의('[글]: 주소')를 읽지 않으므로
# (그 줄은 ':' 때문에 여전히 멈춘다) CommonMark 와 GitHub 은 이것을 글자 그대로 찍는다. 그 밖의 '[' 와 ']' 는 여전히 모르는 구문이다.
# 대괄호 안의 글은 밖의 글과 같이 본다(안의 '_', '~', '&', '<', '\' 따위는 GitHub 이 구문으로 읽으므로 여전히 멈춘다)
# '[ ]', '[x]', '[X]' 은 목록 항목의 머리에서 GFM 의 할 일 목록(체크 상자)이 되고, '[^' 는 GitHub 의 각주이므로 넣지 않는다.
# 책 한 벌(book)과 brackets 를 준 inline 에서만 쓴다. 다른 문서(언어 안내서, AI용 작성법, 치트북)는 전처럼 '[' 에서 멈춘다
LITERAL_BRACKETS = re.compile(r"\[(?!\^|[ xX]?\])[^\[\]`]*[^\[\]`\s][^\[\]`]*\](?![(\[:])")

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


def _punct(ch, groups):
    """구두점인가. ASCII 구두점과 유니코드의 groups 갈래(CommonMark 0.31 은 "PS", GitHub 의 GFM 0.29 는 "P")."""
    return bool(ch) and (ch in string.punctuation or unicodedata.category(ch)[0] in groups)


def _flanking(before, after, groups="PS"):
    """'**' 앞뒤의 글자로 (왼쪽에 붙음, 오른쪽에 붙음) 을 본다(CommonMark 6.2). 줄의 끝은 빈 글자(공백과 같다)다."""
    space_before, space_after = before == "" or before.isspace(), after == "" or after.isspace()
    left = not space_after and (not _punct(after, groups) or space_before or _punct(before, groups))
    right = not space_before and (not _punct(before, groups) or space_after or _punct(after, groups))
    return left, right


def _strong(part, before, after, state, line, text):
    """인라인 코드 밖의 글 한 토막에서 '**' 를 <strong> 으로 바꾼다. state 는 [열려 있음] 이다(토막을 넘어 이어진다)."""
    out, pos = [], 0
    for m in re.finditer(r"\*+", part):
        if len(m.group()) != 2:
            raise MarkdownError(line, "모르는 구문입니다 (강조(*): '**' 만 읽습니다)", text)
        b = part[m.start() - 1] if m.start() > 0 else before
        a = part[m.end()] if m.end() < len(part) else after
        left, right = _flanking(b, a)
        odd = [c for c in (b, a) if c and not c.isascii() and unicodedata.category(c)[0] in "PS"]
        if odd:
            # ASCII 밖의 구두점과 기호(→, 「 따위)는 CommonMark 0.31 과 GitHub 의 GFM 0.29, 그리고 판마다의 유니코드 표가 서로
            # 다르게 가른다. 짐작하지 않고 멈춘다
            raise MarkdownError(line, f"강조의 '**' 옆의 기호({odd[0]!r})를 판마다 다르게 읽습니다 (기호와 '**' 사이를 띄우거나 "
                                "글자를 바꾸어 주십시오)", text)
        out.append(html.escape(part[pos:m.start()], quote=False))
        if state[0] and right:
            out.append("</strong>")
            state[0] = False
        elif not state[0] and left:
            out.append("<strong>")
            state[0] = True
        else:
            raise MarkdownError(line, "강조의 '**' 가 글자에 붙지 않았습니다 (여는 것은 뒤 글자에, 닫는 것은 앞 글자에 붙입니다)",
                                text)
        pos = m.end()
    out.append(html.escape(part[pos:], quote=False))
    return "".join(out)


def inline(text, line, strong=False, brackets=False):
    """한 줄의 글을 HTML 로 바꾼다. 인라인 코드를 알고, strong 이 참이면 강조('**')도 안다. brackets 가 참이면 링크가 될 수
    없는 대괄호 한 쌍(LITERAL_BRACKETS)을 글자 그대로 읽는다(책의 원고와 연습의 글. PG-07e). 모르는 구문이면 MarkdownError 다."""
    if text != text.rstrip():
        raise MarkdownError(line, "줄 끝의 공백", text)
    if "``" in text:
        raise MarkdownError(line, "백틱 둘 이상의 인라인 코드", text)
    parts = text.split("`")
    if len(parts) % 2 == 0:
        raise MarkdownError(line, "짝이 없는 백틱", text)
    out, state = [], [False]
    for k, part in enumerate(parts):
        if k % 2 == 1:
            if part == "" or part != part.strip():
                raise MarkdownError(line, "비었거나 앞뒤에 공백이 있는 인라인 코드", text)
            lang = ' lang="en"' if part.isascii() else ""
            out.append(f'<code{lang} translate="no">{html.escape(part, quote=False)}</code>')
            continue
        # 대괄호만 빼고 안의 글은 그대로 본다
        bare = LITERAL_BRACKETS.sub(lambda m: m.group()[1:-1], part) if brackets else part
        for ch, what in UNKNOWN_INLINE:
            if ch in bare and not (strong and ch == "*"):
                raise MarkdownError(line, f"모르는 구문입니다 ({what})", text)
        if strong and AUTOLINK.search(part):
            # GitHub 의 GFM 은 이런 글을 저절로 링크로 바꾼다(뒤의 '**' 까지 링크에 넣기도 한다). 인라인 코드로 감싸면 된다
            raise MarkdownError(line, f"모르는 구문입니다 (자동 링크: {AUTOLINK.search(part).group()!r})", text)
        if strong and "*" in part:
            # 인라인 코드의 경계는 백틱이다. 백틱은 구두점이므로 '**`코드`' 의 '**' 는 여는 것이 된다
            out.append(_strong(part, "`" if k > 0 else "", "`" if k < len(parts) - 1 else "", state, line, text))
        else:
            out.append(html.escape(part, quote=False))
    if state[0]:
        raise MarkdownError(line, "닫지 않은 강조('**')", text)
    return "".join(out)


def _text(fragment):
    """inline 이 지은 HTML 조각의 글(태그를 빼고 글자 참조를 푼 것). 표의 머리줄을 data-label 로 옮길 때 쓴다."""
    return html.unescape(re.sub(r"<[^>]*>", "", fragment))


def _cells(row, line):
    if not (row.startswith("|") and row.endswith("|")) or len(row) < 2:
        raise MarkdownError(line, "표의 행은 '|' 로 시작하고 끝나야 합니다", row)
    return [c.strip() for c in row[1:-1].split("|")]


def parse(lines, first_line, sections=False, extended=False, nested=False, headed=True, brackets=False):
    """장의 줄 목록을 블록 목록으로 읽는다. first_line 은 lines[0] 의 원고 줄 번호다.

    블록은 사전이다. 모두 kind 와 line(원고의 첫 줄 번호)을 가진다.
      {"kind": "chapter", "number": "5", "title": 글, "html": 제목의 HTML}
      {"kind": "paragraph", "text": 원고의 글, "html": HTML}
      {"kind": "fence", "text": 안의 글(줄바꿈으로 이은 것), "end": 닫는 줄의 번호}
      {"kind": "table", "head": [HTML...], "rows": [[HTML...]...], "end": 마지막 행의 번호}
    sections 가 참이면 문서 한 벌(document)로 읽는다. 첫 블록이 쪽 머리이고 절 머리를 받는다.
      {"kind": "title", "title": 글, "html": HTML}
      {"kind": "section", "number": "3", "title": 글, "html": HTML}
    extended 가 참이면 넓힌 구문(PG-14)도 읽는다. 코드 블록에 "lang"(언어 표시, 없으면 None)이 붙고, 다음이 더해진다.
      {"kind": "list", "ordered": 참거짓, "loose": 참거짓(느슨한 목록), "items": [{"line", "text", "html",
       "blocks": [딸린 블록...]}...], "end": 끝 줄}
      {"kind": "marker", "text": 표지 주석의 줄}   지면에 찍지 않는다(render 가 빈 글을 돌려준다)
    nested 는 목록 항목에 딸린 블록을 읽을 때다(머리, 절, 표지를 받지 않는다). headed 가 거짓이면 첫 줄을 장 머리로 읽지 않는다
    (책의 앞붙이와 뒷붙이: book).
    """
    blocks = []
    i, n = 0, len(lines)
    region = None   # 열린 생성 구간: (이름, 줄 번호)

    def il(text, no):
        return inline(text, no, strong=extended, brackets=brackets)
    il.brackets = brackets   # 목록에 딸린 블록(_list 의 parse)도 같은 규칙으로 읽는다

    def is_marker(ln):
        return extended and not nested and (ln in (MARK_CLOSE, MARK_OUTPUT) or bool(MARK_OPEN.match(ln)))

    def ends_block(j):
        """j 번째 줄이 블록 바로 뒤에 와도 되는 줄인가: 끝, 빈 줄, 표지 주석."""
        return j >= n or lines[j] == "" or is_marker(lines[j])

    while i < n:
        ln, no = lines[i], first_line + i
        if ln.strip() == "":
            if ln != "":
                raise MarkdownError(no, "공백만 있는 줄")
            i += 1
            continue
        if i == 0 and sections and not nested:
            m = PAGE_HEAD.match(ln)
            if not m:
                raise MarkdownError(no, "문서의 첫 줄은 '# <제목>' 이어야 합니다", ln)
            if extended and ATX_CLOSE.search(m.group(1)):
                raise MarkdownError(no, "제목 끝의 '#' (GitHub 은 닫는 표시로 읽어 지웁니다)", ln)
            blocks.append({"kind": "title", "line": no, "title": m.group(1), "html": il(m.group(1), no)})
            i += 1
            continue
        if sections and not nested and ANY_H2.match(ln):
            m = CHAPTER_HEAD.match(ln)
            want = sum(1 for b in blocks if b["kind"] == "section") + 1
            if not m:
                raise MarkdownError(no, "절 머리는 '## <번호>. <제목>' 이어야 합니다", ln)
            if int(m.group(1)) != want or m.group(1) != str(want):
                raise MarkdownError(no, f"절 번호는 차례로 올라야 합니다 ({want} 이어야 합니다)", ln)
            if i + 1 < n and lines[i + 1] != "":
                raise MarkdownError(no + 1, "절 머리 바로 뒤에는 빈 줄이 와야 합니다", lines[i + 1])
            if region is not None:
                raise MarkdownError(no, f"생성 구간 '{region[0]}'({region[1]}행)을 닫기 전에 절이 바뀝니다", ln)
            if extended and ATX_CLOSE.search(m.group(2)):
                raise MarkdownError(no, "제목 끝의 '#' (GitHub 은 닫는 표시로 읽어 지웁니다)", ln)
            blocks.append({"kind": "section", "line": no, "number": m.group(1), "title": m.group(2),
                           "html": il(m.group(2), no)})
            i += 1
            continue
        if i == 0 and not nested and headed:
            m = CHAPTER_HEAD.match(ln)
            if not m:
                raise MarkdownError(no, "장의 첫 줄은 '## <번호>. <제목>' 이어야 합니다", ln)
            blocks.append({"kind": "chapter", "line": no, "number": m.group(1), "title": m.group(2),
                           "html": il(m.group(2), no)})
            i += 1
            continue
        if extended and ln.startswith("<!--"):
            if nested:
                raise MarkdownError(no, "표지 주석은 목록 안에 두지 않습니다", ln)
            m = MARK_OPEN.match(ln)
            if m:
                if region is not None:
                    raise MarkdownError(no, f"생성 구간 '{region[0]}'({region[1]}행)이 닫히기 전에 다시 엽니다", ln)
                region = (m.group(1), no)
            elif ln == MARK_CLOSE:
                if region is None:
                    raise MarkdownError(no, "열지 않은 생성 구간을 닫습니다", ln)
                region = None
            elif ln == MARK_OUTPUT:
                if i + 1 >= n or not (lines[i + 1] == FENCE or LANG_FENCE.match(lines[i + 1])):
                    raise MarkdownError(no + 1, "goethe-output 표지 바로 다음 줄은 코드 블록이어야 합니다",
                                        lines[i + 1] if i + 1 < n else "")
            else:
                raise MarkdownError(no, "모르는 표지 주석입니다 (generated, /generated, goethe-output 만 읽습니다)", ln)
            blocks.append({"kind": "marker", "line": no, "text": ln})
            i += 1
            continue
        lang = None
        if extended and LANG_FENCE.match(ln):
            lang = LANG_FENCE.match(ln).group(1)
        if ln == FENCE or lang is not None:
            j = i + 1
            while j < n and lines[j] != FENCE:
                if extended and CLOSE_LIKE.match(lines[j]):
                    # CommonMark 는 세 칸까지 들인 줄과 더 긴 백틱도 닫는 줄로 읽는다. 상자가 어디서 끝나는지 짐작하지 않는다
                    raise MarkdownError(first_line + j, "코드 블록 안의 줄이 닫는 줄로 읽힙니다 (닫는 줄은 들이지 않은 ``` 하나입니다)",
                                        lines[j])
                j += 1
            if j == n:
                raise MarkdownError(no, "닫지 않은 코드 블록")
            if extended and j == i + 1:
                # 줄이 없는 상자를 GitHub 은 빈 상자로, 이 변환기는 빈 줄 하나로 찍는다(render 는 끝에 줄바꿈을 붙인다)
                raise MarkdownError(no, "빈 코드 블록", ln)
            block = {"kind": "fence", "line": no, "end": first_line + j, "text": "\n".join(lines[i + 1:j])}
            if extended:
                block["lang"] = lang
            blocks.append(block)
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
                rows.append([il(c, first_line + j) for c in cells])
                j += 1
            if not ends_block(j):
                raise MarkdownError(first_line + j, "표 바로 뒤에는 빈 줄이 와야 합니다", lines[j])
            blocks.append({"kind": "table", "line": no, "end": first_line + j - 1,
                           "head": [il(c, no) for c in head], "rows": rows,
                           "labels": [_text(il(c, no)) for c in head]})
            i = j
            continue
        if extended and (BULLET.match(ln) or ORDERED.match(ln)) and not UNKNOWN_LINE[1][0].match(ln):
            block, i = _list(lines, i, first_line, il, ends_block)
            blocks.append(block)
            continue
        for pat, what in UNKNOWN_LINE:
            if pat.match(ln):
                raise MarkdownError(no, f"모르는 구문입니다 ({what})", ln)
        if i + 1 < n and lines[i + 1] != "":
            raise MarkdownError(no + 1, "여러 줄 문단 (5장의 문단은 모두 한 줄입니다)", lines[i + 1])
        blocks.append({"kind": "paragraph", "line": no, "text": ln, "html": il(ln, no)})
        i += 1
    if region is not None:
        raise MarkdownError(region[1], f"생성 구간 '{region[0]}'을 닫지 않았습니다 ('{MARK_CLOSE}' 가 없습니다)")
    return blocks


def _list(lines, i, first_line, il, ends_block):
    """i 번째 줄에서 시작하는 목록 하나를 읽는다(넓힌 구문). (블록, 목록 다음 줄의 번호) 를 돌려준다.

    항목은 한 줄이다. 항목 바로 뒤에 빈 줄과, 항목의 표지 너비('- ' 는 두 칸, '1. ' 은 세 칸, '10. ' 은 네 칸. CommonMark 의
    내용 열)만큼 들인 줄들이 오면 그 항목에 딸린 블록이다. 항목 사이에 빈 줄은 없다. 항목의 글이 다른 블록의 꼴(제목, 가로줄,
    목록, 인용, 코드 블록 따위)로 시작하면 CommonMark 는 그것을 항목 안의 블록으로 읽으므로 멈춘다. 딸린 블록이 있는 항목이
    하나라도 있으면 CommonMark 에서 그 목록은 느슨한 목록이고, 항목마다 글을 문단(<p>)으로 찍는다(loose).
    """
    n = len(lines)
    ordered = bool(ORDERED.match(lines[i]))
    pat = ORDERED if ordered else BULLET
    items, start = [], first_line + i
    while True:
        ln, no = lines[i], first_line + i
        m = pat.match(ln)
        text = m.group(m.lastindex)
        if ordered and m.group(1) != str(len(items) + 1):
            raise MarkdownError(no, f"번호 목록의 번호는 1부터 하나씩 올라야 합니다 ({len(items) + 1} 이어야 합니다)", ln)
        for bad, what in UNKNOWN_LINE:
            if bad.match(text):
                raise MarkdownError(no, f"목록 항목의 글이 다른 블록의 꼴로 시작합니다 ({what})", ln)
        width = len(ln) - len(text)
        pad = " " * width
        item = {"line": no, "text": text, "html": il(text, no), "blocks": []}
        i += 1
        if i < n and lines[i].startswith(pad) and (BULLET.match(lines[i][width:]) or ORDERED.match(lines[i][width:])):
            # 빈 줄 없이 바로 이어 들인 목록(책의 원고 8장의 번호 목록 2). CommonMark 는 그 항목에 딸린 목록으로 읽고, 항목과
            # 목록 사이에 빈 줄이 없으므로 바깥 목록을 느슨하게 만들지 않는다(tight). 딸린 것은 목록 하나뿐이어야 한다
            j = i
            while j < n and lines[j] != "" and lines[j].startswith(pad):
                j += 1
            sub = [s[width:] for s in lines[i:j]]
            got = parse(sub, first_line + i, extended=True, nested=True, brackets=il.brackets)
            if len(got) != 1 or got[0]["kind"] != "list" or got[0]["end"] != first_line + j - 1:
                raise MarkdownError(first_line + i, "항목에 바로 이어 들인 줄은 목록 하나여야 합니다", lines[i])
            if j < n and lines[j] == "" and j + 1 < n and lines[j + 1].startswith(pad):
                raise MarkdownError(first_line + j + 1, "바로 이어 들인 목록 뒤에 빈 줄을 두고 다시 들인 블록은 읽지 않습니다",
                                    lines[j + 1])
            item["blocks"], item["tight"] = got, True
            i = j
        elif i < n and lines[i] == "" and i + 1 < n and lines[i + 1].startswith(pad):
            j = i + 1
            while j < n and (lines[j] == "" or lines[j].startswith(pad)):
                j += 1
            while lines[j - 1] == "":
                j -= 1
            sub = [s[width:] for s in lines[i + 1:j]]
            item["blocks"] = parse(sub, first_line + i + 1, extended=True, nested=True, brackets=il.brackets)
            i = j
        items.append(item)
        if i < n and pat.match(lines[i]):
            continue
        if i < n and lines[i] != "" and not ends_block(i):
            if lines[i].startswith(" "):
                raise MarkdownError(first_line + i, f"항목에 딸린 블록은 빈 줄 하나 뒤에 항목의 표지 너비({width}칸)만큼 들여 씁니다",
                                    lines[i])
            raise MarkdownError(first_line + i, "목록 항목은 한 줄입니다 (다음 줄이 항목에 이어진 글이나 다른 꼴의 목록입니다)",
                                lines[i])
        k = i
        while k < n and lines[k] == "":
            k += 1
        if k > i and k < n and pat.match(lines[k]):
            # 빈 줄이 몇이든 같은 꼴의 항목이 이어지면 CommonMark 는 한 목록(느슨한 목록)으로 읽는다
            raise MarkdownError(first_line + k, "목록의 항목 사이에 빈 줄이 있습니다 (항목 사이의 빈 줄은 읽지 않습니다)", lines[k])
        break
    loose = any(it["blocks"] and not it.get("tight") for it in items)
    return {"kind": "list", "line": start, "end": first_line + i - 1, "ordered": ordered, "loose": loose, "items": items}, i


def document(text, extended=False):
    """문서 한 벌(파일 전체)을 블록 목록으로 읽는다. 끝의 빈 줄은 뺀다. 모르는 구문이면 MarkdownError 다.

    extended 가 참이면 넓힌 구문(목록, 번호 목록, 딸린 블록, 강조, 언어 표시, 표지 주석: PG-14)도 읽는다."""
    lines = text.split("\n")
    if extended:
        _gate(lines)
    while lines and lines[-1].strip() == "":
        lines.pop()
    return parse(lines, 1, sections=True, extended=extended)


def book(text):
    """책의 원고(goethe-lang/docs/guide-human.md) 전체를 넓힌 구문으로 읽는다(PG-06a). 모르는 구문이면 MarkdownError 다.

    원고의 꼴은 이렇다. 첫 줄이 '# <제목>' 이고, 첫 장 머리 앞의 블록이 앞붙이다. 장은 '## <번호>. <제목>' 이고 번호는 1부터
    하나씩 오른다. 장 뒤에 번호 없는 '## <제목>' 의 뒷붙이(연습 1의 답)가 올 수 있다. 뒷붙이 뒤에 장이 다시 오지는 않는다.
    장과 뒷붙이는 그 머리줄부터 다음 '## ' 머리줄 앞까지이고 끝의 빈 줄은 뺀다(chapter 와 같다).

    돌려주는 것은 사전이다.
      title     {"kind": "title", "line", "title", "html"}
      front     [블록...]   앞붙이. 쪽 머리와 첫 장 사이(원고가 쓴 글 그대로)
      chapters  [{"number": 정수, "title", "first", "last", "blocks"}...]   blocks[0] 이 장 머리다(parse 와 같다)
      back      [{"title", "first", "last", "blocks"}...]   blocks[0] 이 {"kind": "back", "line", "title", "html"} 이다
    """
    lines = text.split("\n")
    _gate(lines)
    while lines and lines[-1].strip() == "":
        lines.pop()
    if not lines or not PAGE_HEAD.match(lines[0]):
        raise MarkdownError(1, "원고의 첫 줄은 '# <제목>' 이어야 합니다", lines[0] if lines else "")
    title_text = PAGE_HEAD.match(lines[0]).group(1)
    if ATX_CLOSE.search(title_text):
        raise MarkdownError(1, "제목 끝의 '#' (GitHub 은 닫는 표시로 읽어 지웁니다)", lines[0])
    heads = [i for i, ln in enumerate(lines) if ANY_H2.match(ln)]
    out = {"title": {"kind": "title", "line": 1, "title": title_text, "html": inline(title_text, 1, strong=True)},
           "front": [], "chapters": [], "back": []}
    front_end = heads[0] if heads else len(lines)
    front = lines[1:front_end]
    while front and front[-1] == "":
        front.pop()
    out["front"] = parse(front, 2, extended=True, headed=False, brackets=True)
    for k, start in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(lines)
        body = lines[start:end]
        while body and body[-1] == "":
            body.pop()
        no, ln = start + 1, lines[start]
        if start + 1 < len(lines) and lines[start + 1] != "":
            raise MarkdownError(no + 1, "장 머리 바로 뒤에는 빈 줄이 와야 합니다", lines[start + 1])
        m = CHAPTER_HEAD.match(ln)
        head_text = m.group(2) if m else ln[3:]
        if not head_text.strip() or head_text != head_text.strip() or ATX_CLOSE.search(head_text):
            raise MarkdownError(no, "장 머리의 글이 비었거나 앞뒤에 공백이나 '#' 이 있습니다", ln)
        if m:
            want = len(out["chapters"]) + 1
            if out["back"]:
                raise MarkdownError(no, "뒷붙이(번호 없는 '## ' 머리) 뒤에 장이 다시 옵니다", ln)
            if m.group(1) != str(want):
                raise MarkdownError(no, f"장 번호는 1부터 하나씩 올라야 합니다 ({want} 이어야 합니다)", ln)
            blocks = parse(body, no, extended=True, brackets=True)   # 원고의 산문은 대괄호 한 쌍을 글자 그대로 읽는다(PG-07e)
            out["chapters"].append({"number": want, "title": m.group(2), "first": no, "last": no + len(body) - 1,
                                    "blocks": blocks})
            continue
        if re.match(r"^## \d", ln):
            raise MarkdownError(no, "장 머리는 '## <번호>. <제목>' 입니다", ln)
        blocks = [{"kind": "back", "line": no, "title": head_text, "html": inline(head_text, no, strong=True)}]
        blocks += parse(body[1:], no + 1, extended=True, headed=False, brackets=True)
        out["back"].append({"title": head_text, "first": no, "last": no + len(body) - 1, "blocks": blocks})
    if not out["chapters"]:
        raise MarkdownError(1, "원고에 장('## 1. ' 꼴의 머리)이 없습니다")
    return out


def _gate(lines):
    """넓힌 구문의 글자 관문. CommonMark(GitHub)와 이 변환기가 다르게 읽을 수 있는 글자는 어디서든(코드 블록 안까지) 받지 않는다.

    탭(CommonMark 는 네 칸의 탭 자리로 펼친다), 줄바꿈 밖의 제어 문자(CR 하나는 줄 끝, NUL 은 U+FFFD 가 된다), 띄어쓰기
    밖의 공백 문자(NBSP, U+3000 따위. CommonMark 의 빈칸이 아니다), 공백만 있는 줄(CommonMark 의 빈 줄이다)."""
    for no, ln in enumerate(lines, 1):
        for ch in ln:
            if ch == "\t":
                raise MarkdownError(no, "탭 (띄어쓰기로 써 주십시오)", ln)
            if ch != " " and (ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F or unicodedata.category(ch) in ("Cc", "Zl", "Zp")):
                raise MarkdownError(no, f"띄어쓰기 밖의 공백이나 제어 문자 (U+{ord(ch):04X})", ln)
        if ln and ln.strip(" ") == "":
            raise MarkdownError(no, "공백만 있는 줄", ln)


# 판면(34em, 612px)에 드는 고정폭 14px 의 반각 칸 수(설계 3.4절의 2). 이보다 긴 줄이 있는 코드 상자는 넓은 창에서 방주 자리까지 넓힌다
TEXT_COLUMNS = 87
# 표의 첫 칸(행의 이름)이 이보다 길면 이름이 아니라 문장이다. 언어 안내서의 양식은 짧은 이름만 한 줄로 둔다(static/book.css 의 .language)
ROW_HEAD_COLUMNS = 60
# 장의 표의 첫 칸에서 이 칸 수까지의 코드(`more than 3`)는 휴대 전화 폭에서도 가르지 않는다. 더 긴 것은 빈칸에서 접는다
SHORT_NAME_COLUMNS = 11


def _columns(line):
    """고정폭으로 찍을 때의 칸 수(전각은 두 칸)."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in line)


def _whole_tokens(cell):
    """표 칸의 코드에서 자리(<변수>)와 옵션(--json)이 줄 끝에서 갈라지지 않게 싼다. 글은 그대로다. cell 은 inline 이 지은 HTML 이다."""
    return re.sub(r"(<code[^>]*>)(.*?)(</code>)",
                  lambda m: m.group(1) + re.sub(r"&lt;[^&<>]{1,40}&gt;|--[A-Za-z][\w-]*", r'<span class="nb">\g<0></span>', m.group(2)) + m.group(3), cell)


def _whole_name(cell):
    """행의 이름인 짧은 코드(SHORT_NAME_COLUMNS 칸 안쪽)를 빈칸에서도 갈라지지 않게 싼다. 글은 그대로다."""
    return re.sub(r"(<code[^>]*>)([^<]* [^<]*)(</code>)",
                  lambda m: f'{m.group(1)}<span class="nb">{m.group(2)}</span>{m.group(3)}'
                  if _columns(html.unescape(m.group(2))) <= SHORT_NAME_COLUMNS else m.group(0), cell)


def render(block, labels=False):
    """블록 하나를 HTML 로 찍는다. 장 머리는 h1 이다(장마다 파일 하나: 설계 3.1절).

    문서 한 벌의 쪽 머리는 h1, 절 머리는 id 가 s<번호> 인 h2 다. labels 가 참이면 표의 몸 칸마다 머리줄의 글을
    data-label 로 붙인다(좁은 화면에서 행을 쌓을 때 쓴다). 장은 labels 없이 찍는다: 좁은 화면에서도 표 그대로이고 칸의 코드를
    접으므로, 접지 않을 것을 싼다. 목록은 ul 이나 ol 이고 항목에 딸린 블록을 그 li 안에 찍는다. 표지 주석은 빈 글이다."""
    k = block["kind"]
    if k in ("title", "back"):
        return f"<h1>{block['html']}</h1>"
    if k == "section":
        return f'<h2 id="s{block["number"]}"><span class="no">{block["number"]}.</span> {block["html"]}</h2>'
    if k == "chapter":
        return f'<h1><span class="no chap">{block["number"]}.</span> {block["html"]}</h1>'   # 장 번호는 제목 앞의 픽셀 글(결정 270, 271)
    if k == "paragraph":
        return f"<p>{block['html']}</p>"
    if k == "fence":
        # 언어는 글이 ASCII 일 때만 영어로 적는다(한글 주석이나 한글 꼴이 든 상자는 쪽의 언어 그대로). 언어 표시는 찍지 않는다
        body = html.escape(block["text"], quote=False)
        lang = ' lang="en"' if block["text"].isascii() else ""
        wide = " wide" if max(map(_columns, block["text"].split("\n"))) > TEXT_COLUMNS else ""
        return (f'<div class="scroll{wide}"><pre class="code"{lang} translate="no"><code>{body}\n</code></pre></div>')
    if k == "list":
        tag = "ol" if block["ordered"] else "ul"
        # 느슨한 목록(딸린 블록이 있는 항목이 있음)은 CommonMark 처럼 항목마다 글을 문단으로 찍는다
        text = "<p>{}</p>" if block["loose"] else "{}"
        items = [f"<li>{text.format(it['html'])}" + "".join(render(b, labels) for b in it["blocks"]) + "</li>"
                 for it in block["items"]]
        return f"<{tag}>\n" + "\n".join(items) + f"\n</{tag}>"
    if k == "marker":
        return ""   # 표지 주석은 낱말이 아니라 검사의 표지다. 지면에 찍지 않는다
    if k == "table":
        head = "".join(f'<th scope="col">{c}</th>' for c in block["head"])
        rows = []
        # 칸이 좁아지는 장의 표에서는 점으로 이은 자리(<이름>.<이름>)를 한 이름으로 싼다
        for r in ([_whole_tokens(c).replace('</span>.<span class="nb">', ".") for c in r] for r in block["rows"]):
            rows.append("<tr>" + f'<th scope="row">{_whole_name(r[0])}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
        if labels:
            # 좁은 화면에서 행을 칸마다 한 줄로 쌓을 때 칸 앞에 붙일 머리(static/book.css 의 .sheet). 글자는 머리줄의 글이다
            rows = []
            lab = [html.escape(x, quote=True) for x in block["labels"]]
            empty = ' class="empty"'   # 빈 칸은 쌓을 때 감춘다
            for r in ([_whole_tokens(c) for c in r] for r in block["rows"]):
                long = ' class="long"' if _columns(html.unescape(re.sub(r"<[^>]*>", "", r[0]))) > ROW_HEAD_COLUMNS else ""
                cells = [f'<th scope="row"{long} data-label="{lab[0]}">{r[0]}</th>']
                cells += [f'<td data-label="{lab[k]}"{"" if c else empty}>{c}</td>' for k, c in enumerate(r) if k]
                rows.append("<tr>" + "".join(cells) + "</tr>")
        return ('<div class="scroll"><table class="tb">'
                f"<thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
    raise ValueError(k)
