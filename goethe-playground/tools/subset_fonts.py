#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""고정폭 글꼴 Goethe Mono 를 만든다.

D2Coding 1.4.0 공식 릴리스의 Regular 와 Bold TTF 에서 쓰는 글자만 남기고(서브셋), 힌팅을
지우고, 글꼴 이름을 바꿔 woff2 로 저장한다. D2Coding 은 SIL OFL 1.1 이고 OFL.txt 에서
'D2Coding' 과 'D2Coding-Bold' 를 예약 글꼴 이름으로 선언한다. 서브셋은 OFL 이 말하는
고친 판(Modified Version)이므로 그 이름을 쓸 수 없다(OFL 3항, OFL-FAQ 2.6).

판을 올릴 때만 도는 도구다. 빌드는 이 도구에 기대지 않는다. 대신 이 도구가 남기는
static/fonts/goethe-mono.json 의 글자 목록으로, 고정폭으로 찍을 글자가 글꼴에 있는지
표준 라이브러리만으로 확인할 수 있다.

  python subset_fonts.py                        공식 릴리스를 받아 온다 (약 21MB)
  python subset_fonts.py --zip PATH             받아 둔 릴리스 zip. 없으면 그 경로에 받는다
  python subset_fonts.py --regular R.ttf --bold B.ttf --ofl OFL.txt
  python subset_fonts.py --check ...            쓰지 않고, 커밋된 산출물과 바이트까지 견준다

어느 길이든 원본의 SHA-256 을 아래 기록과 대조한다. 같은 원본과 같은 판의 fontTools,
brotli 로 다시 돌리면 같은 바이트가 나온다. 필요한 판은 requirements-fonts.txt 에 있다.
"""
import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import unicodedata
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
MODULE = TOOLS.parent
REPO = MODULE.parent
STATIC_FONTS = MODULE / "static" / "fonts"
SITE_FONTS = MODULE / "site" / "fonts"

# ───────────────────────── 원본 ─────────────────────────

SOURCE_NAME = "D2Coding"
SOURCE_VERSION = "1.4.0"
RELEASE_PAGE = "https://github.com/naver/d2-coding-font/releases/tag/VER1.4.0"
RELEASE_URL = ("https://github.com/naver/d2-coding-font/releases/download/"
               "VER1.4.0/D2Coding-Ver1.4.0-20261003.zip")
RELEASE_SHA256 = "17e2da5e2879006eb725b87943f7988736ef8b6c9f8b84bc8e3bdbcb8dd46744"
# zip 안의 경로와 SHA-256. 키는 쓰는 이름이다.
MEMBERS = {
    "Regular": ("D2Coding/D2Coding-Ver1.4.0-20261003.ttf",
                "d5f2b6bf5b1826cfbf3734c70582f0cd42ea2e1d6c2636ae681b612bc9c5682f"),
    "Bold": ("D2Coding/D2CodingBold-Ver1.4.0-20261003.ttf",
             "14a0cfa4d96fbd976bc4b1a6ef81e51df353a1689d5273ebcd908c857a4f2752"),
    "OFL": ("OFL.txt",
            "1807e8dec4d65f474cbf9be39f5e2254ecb81702babc320749e272ea66ffcc69"),
}
# OFL.txt 가 선언하는 예약 글꼴 이름. 새 글꼴의 name 테이블 어디에도 남기지 않는다.
RESERVED_NAMES = ("D2Coding", "D2Coding-Bold")

# ───────────────────────── 새 글꼴 ─────────────────────────

FAMILY = "Goethe Mono"
PS_FAMILY = "GoetheMono"
RECIPE = 1  # 글자 목록이나 처리 방식을 바꾸면 올린다. name ID 5 에 찍힌다.
FACES = (("Regular", 400), ("Bold", 700))
# 힌팅을 남기면 woff2 가 Regular 131KB 에서 285KB, Bold 142KB 에서 320KB 가 된다(README).
KEEP_HINTING = False
PINNED = {"fonttools": "4.60.2", "brotli": "1.2.1"}
DESCRIPTION = (
    "Goethe Mono is a Modified Version of a font licensed under the SIL Open Font "
    "License 1.1, made for goethe-playground. It is a subset (ASCII, the KS X 1001 "
    "Hangul syllables, Hangul compatibility jamo, KS X 1001 row 1 and the symbols the "
    "Goethe checker prints) with hinting removed, renamed because the original "
    "declares Reserved Font Names. The original copyright notice and the license are "
    "in OFL.txt.")

# 저장소에서 고정폭으로 찍히는 글: 원문(.goethe, .world), 검사기와 그 출력, 시연 스크립트,
# 구현 예시, 안내서(인라인 코드와 코드 블록). 여기에 나오는 비ASCII 글자는 모두 담아야 한다.
MONO_SOURCES = ("goethe-lang/prototype", "goethe-lang/docs/guide-human.md")
# 위 글에 나오는 비ASCII 기호. KS X 1001 1행에 이미 있는 것(→ ×)도 이유를 남기려고 적는다.
EXTRA = "→⇒×═─"

# 폭을 재서 보고하는 견본. 힣(U+D7A3, 유니코드 한글 음절의 끝)은 KS X 1001 밖이라 견본으로 따로 담는다.
SAMPLES = (("반각", "M0|"), ("전각", "가힣읽"), ("기호", "→⇒×═"))
PX = 14  # 설계 3.2절의 고정폭 크기


def fail(msg):
    sys.stderr.write("subset_fonts: " + msg + "\n")
    sys.exit(1)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


# ───────────────────────── 도구 ─────────────────────────

def load_font_tools():
    try:
        import brotli  # noqa: F401  woff2 압축에 쓴다
        import fontTools
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError as e:
        req = TOOLS / "requirements-fonts.txt"
        sys.stderr.write(
            "subset_fonts: fontTools 와 brotli 가 필요합니다 (%s).\n"
            "저장소 밖에 가상환경을 만들어 그 안에만 설치하십시오.\n\n"
            "  python3 -m venv ~/.venvs/goethe-fonts\n"
            "  ~/.venvs/goethe-fonts/bin/pip install -r %s\n"
            "  ~/.venvs/goethe-fonts/bin/python %s\n" % (e, req, Path(__file__).resolve()))
        sys.exit(2)
    versions = {"fonttools": fontTools.version,
                "brotli": getattr(brotli, "__version__", "?")}
    for k, v in sorted(versions.items()):
        if v != PINNED[k]:
            sys.stderr.write(
                "subset_fonts: 경고: %s %s 입니다. 기록된 판은 %s 이라 산출물의 바이트가 "
                "커밋된 것과 다를 수 있습니다.\n" % (k, v, PINNED[k]))
    return versions, subset, TTFont


# ───────────────────────── 원본 읽기 ─────────────────────────

def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "goethe-playground-subset-fonts"})
    sys.stderr.write("subset_fonts: 받는 중입니다: %s\n" % url)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def read_sources(args):
    """{'Regular': bytes, 'Bold': bytes, 'OFL': bytes} 와 출처 설명을 돌려준다."""
    local = [args.regular, args.bold, args.ofl]
    if any(local):
        if not all(local):
            fail("--regular, --bold, --ofl 은 함께 주셔야 합니다.")
        if args.zip:
            fail("--zip 과 --regular/--bold/--ofl 은 함께 쓸 수 없습니다.")
        data = {"Regular": args.regular.read_bytes(), "Bold": args.bold.read_bytes(),
                "OFL": args.ofl.read_bytes()}
        origin = "로컬 파일 (%s, %s, %s)" % (args.regular, args.bold, args.ofl)
    else:
        if args.zip and args.zip.is_file():
            blob = args.zip.read_bytes()
            origin = "받아 둔 릴리스 %s" % args.zip
        else:
            blob = download(RELEASE_URL)
            origin = "공식 릴리스 %s" % RELEASE_URL
        if sha256(blob) != RELEASE_SHA256:
            fail("릴리스 zip 의 SHA-256 이 기록과 다릅니다.\n  기록 %s\n  받은 것 %s"
                 % (RELEASE_SHA256, sha256(blob)))
        if args.zip and not args.zip.is_file():
            args.zip.parent.mkdir(parents=True, exist_ok=True)
            args.zip.write_bytes(blob)
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            data = {k: z.read(path) for k, (path, _) in MEMBERS.items()}
    for k, (path, want) in MEMBERS.items():
        got = sha256(data[k])
        if got != want:
            fail("%s 의 SHA-256 이 D2Coding %s 공식 릴리스의 %s 와 다릅니다.\n  기록 %s\n  받은 것 %s\n"
                 "다른 판에서 만들려면 이 스크립트 머리의 원본 기록을 먼저 고치십시오."
                 % (k, SOURCE_VERSION, path, want, got))
    ofl = data["OFL"].decode("utf-8")
    for rfn in RESERVED_NAMES:
        if "Reserved Font Name %s." % rfn not in ofl:
            fail("OFL.txt 에서 예약 글꼴 이름 %s 의 선언을 찾지 못했습니다. 원본이 바뀌었는지 "
                 "확인하십시오." % rfn)
    return data, origin


# ───────────────────────── 담을 글자 ─────────────────────────

def ksx1001_row(row):
    """KS X 1001 의 한 행(94칸). 표준 라이브러리의 euc_kr 코덱으로 2바이트 부호를 푼다."""
    out = set()
    for cell in range(1, 95):
        try:
            out.add(ord(bytes([0xA0 + row, 0xA0 + cell]).decode("euc_kr")))
        except UnicodeDecodeError:
            pass
    return out


def charset():
    hangul = set()
    for row in range(16, 41):  # 16~40행이 한글 음절이다
        hangul |= ksx1001_row(row)
    parts = {
        "ascii": set(range(0x20, 0x7F)),
        "ksx1001_hangul": hangul,
        "compat_jamo": set(range(0x3131, 0x3164)),  # 현대 자모 51자. 한글 조합 중에 보인다
        "ksx1001_row1": ksx1001_row(1),             # 문장 부호와 흔한 기호
        "extra": {ord(c) for c in EXTRA},
        "samples": {ord(c) for _, chars in SAMPLES for c in chars},
    }
    if len(hangul) != 2350 or not all(0xAC00 <= c <= 0xD7A3 for c in hangul):
        fail("KS X 1001 한글 음절이 2,350자가 아닙니다 (%d). euc_kr 코덱을 확인하십시오." % len(hangul))
    if len(parts["ksx1001_row1"]) != 94:
        fail("KS X 1001 1행이 94자가 아닙니다 (%d)." % len(parts["ksx1001_row1"]))
    return parts


def ranges(cps, per_line=12):
    """코드 포인트를 'XXXX' 나 'XXXX-YYYY'(16진, 양끝 포함)로 묶어 한 줄에 per_line 개씩.

    읽는 쪽은 " ".join(줄들).split() 로 풀면 된다.
    """
    spans = []
    for c in sorted(cps):
        if spans and spans[-1][1] == c - 1:
            spans[-1][1] = c
        else:
            spans.append([c, c])
    tokens = ["%04X" % a if a == b else "%04X-%04X" % (a, b) for a, b in spans]
    return [" ".join(tokens[i:i + per_line]) for i in range(0, len(tokens), per_line)]


# ───────────────────────── 저장소 글 ─────────────────────────

def repo_texts():
    try:
        raw = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=str(REPO), capture_output=True, check=True).stdout
        names = sorted({n for n in raw.decode("utf-8").split("\0") if n})
    except (OSError, subprocess.CalledProcessError):
        names = []
        for root, dirs, files in os.walk(str(REPO)):
            dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__", "node_modules"))
            for f in sorted(files):
                names.append(os.path.relpath(os.path.join(root, f), str(REPO)))
    for name in names:
        path = REPO / name
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # 글이 아닌 파일(woff2 따위)
        yield name.replace(os.sep, "/"), text


def is_mono_source(rel):
    return any(rel == s or rel.startswith(s + "/") for s in MONO_SOURCES)


def scan_repo(covered):
    files = 0
    syllables, mono = {}, {}
    rest = {}
    for rel, text in repo_texts():
        files += 1
        for ch in set(text):
            o = ord(ch)
            if o < 0x80 or unicodedata.category(ch)[0] == "C":
                continue
            if 0xAC00 <= o <= 0xD7A3:
                syllables.setdefault(o, []).append(rel)
            elif is_mono_source(rel):
                mono.setdefault(o, []).append(rel)
            else:
                rest.setdefault(o, []).append(rel)
    return {
        "files": files,
        "syllables": syllables,
        "mono": mono,
        "missing_syllables": {c: f for c, f in syllables.items() if c not in covered},
        "missing_mono": {c: f for c, f in mono.items() if c not in covered},
        "rest_uncovered": {c: f for c, f in rest.items() if c not in covered},
    }


# ───────────────────────── 서브셋과 이름 ─────────────────────────

def rename(font, style):
    name = font["name"]
    def keep(i):
        rec = name.getName(i, 3, 1, 0x409)
        if rec is None:
            fail("원본 %s 에 name ID %d (Windows, 영어)가 없습니다." % (style, i))
        return rec.toUnicode()
    copyright_, designer = keep(0), keep(9)
    license_, license_url, version = keep(13), keep(14), keep(5)
    ps = "%s-%s" % (PS_FAMILY, style)
    records = {
        0: copyright_,
        1: FAMILY,
        2: style,
        3: "%s-goethe.%d;%s" % (SOURCE_VERSION, RECIPE, ps),
        4: "%s %s" % (FAMILY, style),
        5: "%s; goethe-playground subset %d" % (version, RECIPE),
        6: ps,
        9: designer,
        10: DESCRIPTION,
        13: license_,
        14: license_url,
    }
    # 다른 언어와 플랫폼의 이름, 상표 고지(7), 제조사(8, 11, 12), CID 이름(20),
    # 꺼 둔 기능의 이름(256, 257)은 옮기지 않는다. 모두 원래 이름을 싣고 있거나 원본 배포자를 가리킨다.
    name.names = []
    for i in sorted(records):
        name.setName(records[i], i, 3, 1, 0x409)


def build_face(ttf, style, cps, subset, TTFont):
    font = TTFont(io.BytesIO(ttf), recalcTimestamp=False)
    absent = sorted(cps - set(font.getBestCmap()))
    if absent:
        fail("원본 %s 에 글리프가 없는 글자가 있습니다: %s"
             % (style, " ".join("U+%04X" % c for c in absent)))
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.hinting = KEEP_HINTING
    opts.glyph_names = False   # post 3판
    opts.name_IDs = ["*"]      # 이름은 rename() 이 새로 짓는다
    opts.name_languages = ["*"]
    opts.drop_tables = list(opts.drop_tables) + ["FFTM"]
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=sorted(cps))
    sub.subset(font)
    # 겹친 글리프의 부품으로 끌려 들어온 글리프(예: ≒ 의 부품인 ≓)는 cmap 에서 뺀다.
    # 글리프는 부품으로 남고, cmap 은 담기로 한 글자와 정확히 같아진다.
    for table in font["cmap"].tables:
        if hasattr(table, "cmap") and table.cmap:
            table.cmap = {u: g for u, g in table.cmap.items() if u in cps}
    if "GSUB" in font:  # 원본의 GSUB 는 cv01, ss01(점 찍은 0)뿐이고 서브셋이 그 둘을 뺀다
        fl = font["GSUB"].table.FeatureList
        if fl is None or not fl.FeatureRecord:
            del font["GSUB"]
    if "gasp" in font and not KEEP_HINTING:  # 힌팅이 없으므로 모든 크기에서 부드럽게만 그린다
        font["gasp"].gaspRange = {0xFFFF: 0x000F}
    rename(font, style)
    buf = io.BytesIO()
    subset.save_font(font, buf, opts)
    return buf.getvalue()


# ───────────────────────── 확인과 측정 ─────────────────────────

def inspect_face(data, style, parts, cps, TTFont):
    font = TTFont(io.BytesIO(data))
    problems = []
    for rec in font["name"].names:
        text = rec.toUnicode()
        if any(r.lower() in text.lower() for r in RESERVED_NAMES):
            problems.append("name ID %d 에 예약 글꼴 이름이 남아 있습니다: %r" % (rec.nameID, text))
    if font["name"].getDebugName(1) != FAMILY or font["name"].getDebugName(2) != style:
        problems.append("글꼴 이름이 %s %s 가 아닙니다." % (FAMILY, style))
    cmap = font.getBestCmap()
    if set(cmap) != cps:
        problems.append("cmap 이 담을 글자와 다릅니다 (빠짐 %d, 더함 %d)."
                        % (len(cps - set(cmap)), len(set(cmap) - cps)))
    upm = font["head"].unitsPerEm
    hmtx = font["hmtx"]
    adv = {c: hmtx[cmap[c]][0] for c in cmap}
    half = adv[ord("M")]
    full = 2 * half
    for c in parts["ascii"]:
        if adv[c] != half:
            problems.append("ASCII U+%04X 의 폭이 %d 입니다 (반각 %d)." % (c, adv[c], half))
    for c in sorted(c for c in cps if 0xAC00 <= c <= 0xD7A3 or 0x3131 <= c <= 0x3163):
        if adv[c] != full:
            problems.append("한글 U+%04X 의 폭이 %d 입니다 (전각 %d)." % (c, adv[c], full))
    odd = sorted(c for c in adv if adv[c] not in (half, full))
    if odd:
        problems.append("반각도 전각도 아닌 글자: %s" % " ".join("U+%04X" % c for c in odd))
    samples = []
    for kind, chars in SAMPLES:
        for ch in chars:
            a = adv[ord(ch)]
            samples.append({"kind": kind, "char": ch, "cp": "U+%04X" % ord(ch), "advance": a,
                            "em": a / upm, "px14": a * PX / upm})
    hist = Counter(adv.values())
    narrow_symbols = "".join(chr(c) for c in sorted(adv) if c >= 0x80 and adv[c] == half)
    return {
        "upm": upm, "half": half, "full": full, "samples": samples,
        "count_half": hist[half], "count_full": hist[full],
        "narrow_non_ascii": narrow_symbols, "problems": problems,
        "glyphs": len(font.getGlyphOrder()),
    }


# ───────────────────────── 주 ─────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="D2Coding 1.4.0 에서 고정폭 글꼴 Goethe Mono (Regular, Bold) woff2 를 만듭니다.")
    ap.add_argument("--zip", type=Path, help="D2Coding 1.4.0 릴리스 zip. 없으면 이 경로에 받아 둡니다")
    ap.add_argument("--regular", type=Path, help="D2Coding-Ver1.4.0-20261003.ttf")
    ap.add_argument("--bold", type=Path, help="D2CodingBold-Ver1.4.0-20261003.ttf")
    ap.add_argument("--ofl", type=Path, help="릴리스의 OFL.txt")
    ap.add_argument("--check", action="store_true",
                    help="쓰지 않고, 커밋된 산출물과 바이트까지 같은지 봅니다")
    args = ap.parse_args(argv)

    versions, subset, TTFont = load_font_tools()
    src, origin = read_sources(args)
    parts = charset()
    cps = set().union(*parts.values())

    scan = scan_repo(cps)
    if scan["missing_syllables"] or scan["missing_mono"]:
        lines = []
        for c, f in sorted({**scan["missing_syllables"], **scan["missing_mono"]}.items()):
            lines.append("  %s U+%04X  %s" % (chr(c), c, ", ".join(sorted(f)[:3])))
        fail("저장소 글에 이 글꼴에 없는 글자가 있습니다. EXTRA 에 더하고 RECIPE 를 올리십시오.\n"
             + "\n".join(lines))

    faces = {}
    for style, weight in FACES:
        data = build_face(src[style], style, cps, subset, TTFont)
        info = inspect_face(data, style, parts, cps, TTFont)
        if info["problems"]:
            fail("%s 확인에 실패했습니다.\n  " % style + "\n  ".join(info["problems"]))
        faces[style] = (weight, data, info)

    files = {"%s-%s.woff2" % (PS_FAMILY, s): faces[s][1] for s, _ in FACES}
    files["OFL.txt"] = src["OFL"]
    manifest = {
        "family": FAMILY,
        "recipe": RECIPE,
        "hinting": KEEP_HINTING,
        "source": {
            "name": SOURCE_NAME, "version": SOURCE_VERSION, "release": RELEASE_PAGE,
            "url": RELEASE_URL, "sha256": RELEASE_SHA256,
            "files": {k: {"path": p, "sha256": h} for k, (p, h) in MEMBERS.items()},
            "reserved_font_names": list(RESERVED_NAMES),
        },
        "tools": versions,
        "charset": {
            "count": len(cps),
            "parts": {k: len(v) for k, v in parts.items()},
            "extra": EXTRA,
            "ranges": ranges(cps),
        },
        "faces": {
            s: {"file": "%s-%s.woff2" % (PS_FAMILY, s), "weight": w, "bytes": len(d),
                "sha256": sha256(d), "glyphs": i["glyphs"], "upm": i["upm"], "half": i["half"],
                "full": i["full"], "samples": {x["char"]: x["advance"] for x in i["samples"]}}
            for s, (w, d, i) in faces.items()
        },
        "ofl": {"file": "OFL.txt", "sha256": sha256(src["OFL"])},
    }
    plan = {}
    for name, data in files.items():
        plan[STATIC_FONTS / name] = data
        plan[SITE_FONTS / name] = data
    plan[STATIC_FONTS / "goethe-mono.json"] = (
        json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")

    # ── 보고 ──
    out = sys.stdout.write
    out("원본: %s %s, %s\n" % (SOURCE_NAME, SOURCE_VERSION, origin))
    out("  zip      sha256 %s\n" % RELEASE_SHA256)
    for k, (p, h) in MEMBERS.items():
        out("  %-8s sha256 %s  (%s)\n" % (k, h, p))
    out("도구: fontTools %s, brotli %s\n" % (versions["fonttools"], versions["brotli"]))
    p = parts
    known = p["ascii"] | p["ksx1001_hangul"] | p["compat_jamo"] | p["ksx1001_row1"]
    out("담는 글자 %s자: ASCII %d, KS X 1001 한글 음절 %s, 호환 자모 %d, KS X 1001 1행 %d, "
        "덧붙인 기호 %s 가운데 새로 더한 것 %s, 측정 견본 가운데 새로 더한 것 %s\n"
        % (format(len(cps), ","), len(p["ascii"]), format(len(p["ksx1001_hangul"]), ","),
           len(p["compat_jamo"]), len(p["ksx1001_row1"]), EXTRA,
           "".join(chr(c) for c in sorted(p["extra"] - known)),
           "".join(chr(c) for c in sorted(p["samples"] - known - p["extra"]))))
    out("저장소 글 %d개: 한글 음절 %d자가 모두 들어 있습니다. 고정폭으로 찍히는 글의 비ASCII 글자 "
        "%d자(%s)가 모두 들어 있습니다.\n"
        % (scan["files"], len(scan["syllables"]), len(scan["mono"]),
           "".join(chr(c) for c in sorted(scan["mono"]))))
    if scan["rest_uncovered"]:
        out("  고정폭 밖의 글에만 나오고 담지 않은 글자 %d자: %s\n"
            % (len(scan["rest_uncovered"]), "".join(chr(c) for c in sorted(scan["rest_uncovered"]))))
    for style, (weight, data, info) in faces.items():
        out("%s  %s-%s.woff2  %s바이트  글리프 %s개  sha256 %s\n"
            % (style, PS_FAMILY, style, format(len(data), ","), format(info["glyphs"], ","),
               sha256(data)))
        for s in info["samples"]:
            out("  %s %s %s  %4d / %d = %.3fem = %gpx (%dpx)\n"
                % (s["kind"], s["char"], s["cp"], s["advance"], info["upm"], s["em"], s["px14"], PX))
        out("  반각 %d, 전각 %d: 한글은 반각의 정확히 2배입니다. 담은 글자 가운데 반각 %s자, 전각 %s자이고 "
            "다른 폭은 없습니다.\n"
            % (info["half"], info["full"], format(info["count_half"], ","),
               format(info["count_full"], ",")))
        out("  반각인 비ASCII 글자: %s\n" % info["narrow_non_ascii"])

    if args.check:
        bad = []
        for path, data in sorted(plan.items()):
            if not path.is_file():
                bad.append("없음      %s" % path.relative_to(REPO))
            elif path.read_bytes() != data:
                bad.append("다름      %s" % path.relative_to(REPO))
        if bad:
            fail("커밋된 산출물이 다시 만든 것과 다릅니다.\n  " + "\n  ".join(bad))
        out("확인: 산출물 %d개가 다시 만든 것과 바이트까지 같습니다.\n" % len(plan))
        return 0
    for path, data in sorted(plan.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        out("썼습니다: %s\n" % path.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
