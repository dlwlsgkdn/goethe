#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""본문 글꼴 본명조(Noto Serif KR 가변)의 조각을 받아 static/fonts/ 에 둔다 (설계 3.2절, 8.2절, 10절 3단계).

서브셋을 만들지 않고, Google Fonts 가 한국어 글의 동시 출현으로 나눈 unicode-range 조각을 받은 그대로 둔다
(설계 8.2절, 조사 korean-web-typesetting.md 6절). 조각의 출처는 그 조각을 판 번호와 함께 npm 에 싣는
Fontsource 의 꾸러미 @fontsource-variable/noto-serif-kr 다. 꾸러미를 판으로 고정하고 SHA-256 과 npm 의
integrity(SHA-512)를 아래 기록과 대조한다. 글꼴 파일은 한 바이트도 고치지 않으므로 OFL 의 고친 판이 아니다.
Noto Serif KR 은 예약 글꼴 이름이 없다. 라이선스 고지는 Google Fonts 저장소의 그 글꼴 폴더에 있는 OFL.txt 를
그대로 OFL-NotoSerifKR.txt 로 둔다(꾸러미의 LICENSE 는 저작권 줄이 "Google Inc." 로 줄어 있어 쓰지 않는다).

124조각(6.3MB)을 모두 두지 않고, 책에 찍히는 글자를 담은 조각만 둔다. 고르는 글자는 원고
goethe-lang/docs/guide-human.md 전부(뒤 단계가 찍을 장까지)와, 빌드가 지금의 원본에서 찍는 장과 살아 있는 도판의
견본과 static/book.js 의 글 가운데 본문 글꼴로 찍히는 것이다. 같은 판면으로 찍는 코어 문법 치트북(site/cheatsheet.html,
PG-13)과 AI용 작성법(site/guide-ai.html, PG-14)과 도메인별 어휘 정리(site/vocabulary.html, PG-15)와 언어 안내서
(site/language/, PG-16b)의 글도 든다. 커밋된 site/ 가 아니라 빌드의 함수(build_chapters,
glyph_inputs)로 그 자리에서 찍어 읽으므로, 빌드가 글꼴에 없는 글자에서 멈춘 뒤에도 이 도구를 돌리면 그 글자의 조각이
더해진다. 갈래를 나누는 규칙과 대조는 press/build.py 의 것을 그대로 쓴다.

판을 올리거나 글이 늘어 조각이 모자랄 때만 도는 도구다. 빌드는 이 도구에 기대지 않고, 이 도구가 남긴 산출물만
읽는다. 조각의 cmap 을 읽는 데 fontTools 와 brotli 가 필요하다(tools/requirements-fonts.txt, subset_fonts.py 와 같다).

  python fetch_fonts.py                 npm 에서 꾸러미(약 6.4MB)와 OFL.txt 를 받아 온다
  python fetch_fonts.py --tgz PATH      받아 둔 꾸러미. 그 경로에 파일이 없으면 받아서 그 자리에 둔다
  python fetch_fonts.py --ofl PATH      받아 둔 OFL.txt. 없으면 받아서 그 자리에 둔다
  python fetch_fonts.py --check ...     쓰지 않고, 커밋된 산출물과 바이트까지 같은지 본다

쓰는 것:
  static/fonts/noto-serif-kr-<조각>-wght-normal.woff2   고른 조각(꾸러미의 files/ 의 것 그대로)
  static/fonts/OFL-NotoSerifKR.txt                       고지(Google Fonts 의 OFL.txt 그대로)
  static/fonts/noto-serif-kr.json                        출처와 해시, 조각마다의 unicode-range 와 cmap, 고른 근거
  static/book.css 의 본명조 구간                          조각마다의 @font-face (press/build.py 의 serif_css 가 짓는 글)
고르지 않게 된 옛 조각은 static/fonts/ 에서 지운다. site/fonts/ 는 press/build.py 가 복사한다.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
MODULE = TOOLS.parent
REPO = MODULE.parent
STATIC_FONTS = MODULE / "static" / "fonts"
SITE = MODULE / "site"
MANUSCRIPT = REPO / "goethe-lang" / "docs" / "guide-human.md"

sys.path.insert(0, str(MODULE / "press"))
import build  # noqa: E402  갈래의 규칙, 대조, 기록의 꼴, book.css 의 구간을 빌드와 한 벌로 쓴다

# ───────────────────────── 원본 ─────────────────────────

PACKAGE = "@fontsource-variable/noto-serif-kr"
VERSION = "5.3.1"
TARBALL_URL = "https://registry.npmjs.org/@fontsource-variable/noto-serif-kr/-/noto-serif-kr-5.3.1.tgz"
TARBALL_BYTES = 6379196
TARBALL_SHA256 = "845079cc0359e946936957abc4a7b506f6734f1f47c25ba5d6525c6944f2c8a4"
TARBALL_INTEGRITY = "sha512-cf29V+FWfw7/9dyzwCK6zKmf0z7XkdPPoq5UxgczmjZkV3RW1mr02/1LbEsRtiCKagRgVCb9/wQ+uYci1KzRMg=="
OFL_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifkr/OFL.txt"
OFL_BYTES = 4350
OFL_SHA256 = "5e0da210fb04058a8c0087985d2d456b931c2579811a49655721d3cf0c36b6d6"
FAMILY = "Noto Serif KR"
OFL_FILE = "OFL-NotoSerifKR.txt"
RECORD_FILE = "noto-serif-kr.json"
SLICE_FILE = re.compile(r"^noto-serif-kr-(.+)-wght-normal\.woff2$")
RECIPE = 1  # 고르는 규칙이나 기록의 꼴을 바꾸면 올린다
DISPLAY = "swap"  # 본문은 기다리지 않고 기기의 명조로 먼저 그린다(설계 3.6절, 조사 6절)
PINNED = {"fonttools": "4.60.2", "brotli": "1.2.1"}


def fail(msg, code=1):
    sys.stderr.write("fetch_fonts: " + msg + "\n")
    sys.exit(code)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def integrity(data):
    return "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode("ascii")


def load_font_tools():
    try:
        import brotli  # noqa: F401  woff2 를 푸는 데 쓴다
        import fontTools
        from fontTools.ttLib import TTFont
    except ImportError as e:
        req = TOOLS / "requirements-fonts.txt"
        fail("fontTools 와 brotli 가 필요합니다 (%s).\n"
             "저장소 밖에 가상환경을 만들어 그 안에만 설치하십시오.\n\n"
             "  python3 -m venv ~/.venvs/goethe-fonts\n"
             "  ~/.venvs/goethe-fonts/bin/pip install -r %s\n"
             "  ~/.venvs/goethe-fonts/bin/python %s\n" % (e, req, Path(__file__).resolve()), code=2)
    versions = {"fonttools": fontTools.version, "brotli": getattr(brotli, "__version__", "?")}
    for k, v in sorted(versions.items()):
        if v != PINNED[k]:
            sys.stderr.write("fetch_fonts: 경고: %s %s 입니다. 시험한 판은 %s 입니다. 조각은 받은 그대로이고 기록에는 "
                             "판을 적지 않으므로, cmap 을 읽은 결과가 같으면 산출물도 같습니다.\n" % (k, v, PINNED[k]))
    return versions, TTFont


# ───────────────────────── 받기 ─────────────────────────

def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "goethe-playground-fetch-fonts"})
    sys.stderr.write("fetch_fonts: 받는 중입니다: %s\n" % url)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def obtain(path, url, what, digest):
    """path 가 있으면 읽고, 주었는데 없으면 받아서 그 자리에 둔다. 주지 않았으면 받아서 메모리에만 둔다.
    받은 것은 해시가 digest 와 같을 때만 path 에 쓴다(다른 파일을 그 자리에 남기지 않는다)."""
    if path is not None and path.is_file():
        return path.read_bytes(), "%s (%s)" % (what, path)
    try:
        data = download(url)
    except OSError as e:
        fail("%s 를 받지 못했습니다(%s). 받아 둔 파일이 있으면 --tgz 나 --ofl 로 주십시오." % (url, e))
    if path is not None and sha256(data) == digest:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return data, "%s 를 받아 %s 에 두었습니다" % (what, path)
    return data, "%s 를 받았습니다" % what


def read_package(data):
    """꾸러미를 메모리에서 열어 (package.json, metadata.json, unicode.json, {조각 키: 바이트}, LICENSE) 를 돌려준다."""
    if len(data) != TARBALL_BYTES or sha256(data) != TARBALL_SHA256 or integrity(data) != TARBALL_INTEGRITY:
        fail("꾸러미가 기록과 다릅니다 (%s바이트, sha256 %s). %s@%s 의 것이어야 합니다. 다른 판을 쓰려면 이 스크립트의 "
             "VERSION, TARBALL_URL, TARBALL_BYTES, TARBALL_SHA256, TARBALL_INTEGRITY 를 먼저 고치십시오."
             % (format(len(data), ","), sha256(data), PACKAGE, VERSION))
    files, meta = {}, {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            name = m.name
            body = tf.extractfile(m).read()
            if name in ("package/package.json", "package/metadata.json", "package/unicode.json", "package/LICENSE"):
                meta[name[len("package/"):]] = body
            elif name.startswith("package/files/"):
                hit = SLICE_FILE.match(name[len("package/files/"):])
                if hit:
                    files[hit.group(1)] = body
    pkg = json.loads(meta["package.json"])
    if pkg.get("name") != PACKAGE or pkg.get("version") != VERSION:
        fail("꾸러미의 이름이나 판이 다릅니다: %s@%s" % (pkg.get("name"), pkg.get("version")))
    unicode = json.loads(meta["unicode.json"])   # {"[0]": "U+...", ..., "latin": "U+..."}. 차례가 CSS 의 차례다
    keys = [k.strip("[]") for k in unicode]
    if sorted(keys) != sorted(files):
        fail("unicode.json 의 조각과 files/ 의 조각이 다릅니다.")
    return pkg, json.loads(meta["metadata.json"]), {k.strip("[]"): v for k, v in unicode.items()}, files, meta["LICENSE"]


def words(text):
    return " ".join(text.split())


def check_ofl(ofl, package_license):
    """Google Fonts 의 OFL.txt 를 대조한다. 예약 글꼴 이름이 없고, 꾸러미의 LICENSE 와 본문이 같아야 한다."""
    if len(ofl) != OFL_BYTES or sha256(ofl) != OFL_SHA256:
        fail("OFL.txt 가 기록과 다릅니다 (%s바이트, sha256 %s). Google Fonts 저장소의 ofl/notoserifkr/OFL.txt 가 "
             "바뀌었으면 내용을 읽어 본 뒤 OFL_BYTES 와 OFL_SHA256 을 고치십시오." % (format(len(ofl), ","), sha256(ofl)))
    text = ofl.decode("utf-8")
    head, sep, body = text.partition("This Font Software is licensed under the SIL Open Font License")
    if not sep or "SIL OPEN FONT LICENSE Version 1.1" not in body:
        fail("OFL.txt 가 SIL OFL 1.1 의 꼴이 아닙니다.")
    if "Reserved Font Name" in head:
        fail("OFL.txt 가 예약 글꼴 이름을 선언합니다. 이 도구는 이름이 없는 것을 전제로 조각을 그대로 싣습니다.")
    lic = package_license.decode("utf-8")
    if sep not in lic or words(lic.partition(sep)[2]) != words(body):
        fail("꾸러미의 LICENSE 와 OFL.txt 의 본문이 다릅니다.")
    return head.strip()


# ───────────────────────── 고르기 ─────────────────────────

def needed_chars():
    """조각을 고르는 글자. {코드 포인트: [어디]}, 빌드가 대조하는(찍힌) 글자의 집합, 찍은 쪽의 이름을 돌려준다.

    찍힌 글은 커밋된 site/ 가 아니라 빌드의 함수로 지금의 원본에서 찍는다(검사기를 돌리므로 몇 초 걸린다).
    """
    live = []
    try:
        chapters = build.build_chapters(live=live)
        chapters.update(build.build_sheets())   # 코어 문법 치트북(PG-13)도 같은 판면과 글꼴로 찍힌다
        chapters.update(build.build_guides())   # AI용 작성법(PG-14)도 같은 판면과 글꼴로 찍힌다
        chapters.update(build.build_vocabularies())   # 도메인별 어휘 정리(PG-15)도 같은 판면과 글꼴로 찍힌다
        chapters.update(build.build_language())   # 언어 안내서(PG-16b)의 쪽들도 같은 판면과 글꼴로 찍힌다
        pages, fragments, scripts = build.glyph_inputs(chapters, live)
        chars = build.book_chars(pages, fragments, scripts)
    except build.BuildError as e:
        fail("빌드가 장을 찍지 못했습니다: %s" % e)
    except build.ScriptError as e:
        fail("static/book.js 를 끝까지 읽지 못했습니다: %s" % e)
    where = {}
    printed = set()
    for (kind, ch), at in chars.items():
        if kind == "본문":
            where.setdefault(ord(ch), []).extend(at)
            printed.add(ord(ch))
    for ch in MANUSCRIPT.read_text(encoding="utf-8"):
        if ord(ch) >= 0x20:
            where.setdefault(ord(ch), []).append(build.rel(str(MANUSCRIPT)))
    return where, printed, sorted(pages)


def read_cmaps(files, TTFont):
    """{조각 키: (cmap 코드 포인트 집합, name ID 1, fvar 의 wght (최소, 최대), name ID 0)}"""
    out = {}
    for k, data in files.items():
        f = TTFont(io.BytesIO(data))
        name = f["name"]
        axes = {a.axisTag: (a.minValue, a.maxValue) for a in f["fvar"].axes} if "fvar" in f else {}
        out[k] = (set(f["cmap"].getBestCmap()), name.getDebugName(1) or "", axes.get("wght"), name.getDebugName(0) or "")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="본명조(Noto Serif KR 가변)의 조각을 받아 static/fonts/ 에 둡니다.")
    ap.add_argument("--tgz", type=Path, help="%s@%s 의 꾸러미(.tgz). 없으면 이 경로에 받아 둡니다" % (PACKAGE, VERSION))
    ap.add_argument("--ofl", type=Path, help="Google Fonts 의 ofl/notoserifkr/OFL.txt. 없으면 이 경로에 받아 둡니다")
    ap.add_argument("--check", action="store_true", help="쓰지 않고, 커밋된 산출물과 바이트까지 같은지 봅니다")
    args = ap.parse_args(argv)

    versions, TTFont = load_font_tools()
    tgz, origin = obtain(args.tgz, TARBALL_URL, "%s@%s" % (PACKAGE, VERSION), TARBALL_SHA256)
    pkg, meta, ranges, files, package_license = read_package(tgz)
    ofl, ofl_origin = obtain(args.ofl, OFL_URL, "OFL.txt", OFL_SHA256)
    ofl_head = check_ofl(ofl, package_license)
    cmaps = read_cmaps(files, TTFont)

    problems = []
    for k, (cmap, family, wght, _c) in sorted(cmaps.items()):
        if not family.startswith(FAMILY) or wght != (200.0, 900.0):
            problems.append("조각 %s: 이름 %r, wght %r" % (k, family, wght))
    if problems:
        fail("조각이 %s 가변(wght 200–900)이 아닙니다.\n  " % FAMILY + "\n  ".join(problems))
    copyright_ = {c for (_m, _f, _w, c) in cmaps.values()}
    if len(copyright_) != 1:
        fail("조각마다 저작권 줄이 다릅니다: %r" % sorted(copyright_))

    where, printed, pages = needed_chars()
    order = list(ranges)   # unicode.json 의 차례 = CSS 의 차례(뒤의 것부터 본다)
    rng = {k: build.parse_ranges(ranges[k]) for k in order}
    chosen = [k for k in order if rng[k] & set(where)]
    # 빌드처럼 고른 조각 가운데 뒤의 것부터, 그 글자를 unicode-range 에 담고 cmap 에 가진 첫 조각에서 찍힌다
    record_slices = [{"key": k, "file": "noto-serif-kr-%s-wght-normal.woff2" % k, "bytes": len(files[k]),
                      "sha256": sha256(files[k]), "unicodeRange": ranges[k], "cmap": build.format_ranges(cmaps[k][0])}
                     for k in chosen]
    total = sum(s["bytes"] for s in record_slices)
    record = {
        "_about": "본문 글꼴 본명조의 조각. tools/fetch_fonts.py 가 쓴다. 손으로 고치지 않는다. press/build.py 가 이 기록으로 "
                  "조각의 해시와 book.css 의 본명조 구간을 대조하고, 찍히는 본문 글자가 조각의 cmap 에 있는지 본다.",
        "family": FAMILY,
        "recipe": RECIPE,
        "display": DISPLAY,
        "axes": {"wght": [200, 900]},
        "source": {"package": PACKAGE, "version": VERSION, "tarball": TARBALL_URL, "bytes": TARBALL_BYTES,
                   "sha256": TARBALL_SHA256, "integrity": TARBALL_INTEGRITY,
                   "font": {"version": meta.get("version"), "lastModified": meta.get("lastModified"),
                            "upstream": meta.get("source"), "slices": len(order),
                            "bytes": sum(len(v) for v in files.values())},
                   "copyright": copyright_.pop()},
        "ofl": {"file": OFL_FILE, "url": OFL_URL, "sha256": OFL_SHA256, "notice": ofl_head, "reserved_font_names": []},
        "basis": {"manuscript": build.rel(str(MANUSCRIPT)), "pages": ["goethe-playground/site/" + p for p in pages],
                  "samples": "살아 있는 도판의 견본(goethe-playground/site/engine/selftest.json 의 plates)",
                  "scripts": ["goethe-playground/static/book.js"], "chars": len(where), "printed": len(printed)},
        "bytes": total,
        "slices": record_slices,
    }
    coverage = build.serif_coverage(record)
    known = {ord(ch) for kind, ch in build.KNOWN_FALLBACK if kind == "본문"}
    missing_printed = sorted(c for c in printed if c not in coverage and c not in known)
    if missing_printed:
        fail("찍히는 본문 글자 가운데 본명조에 없는 것이 있습니다. 그 글자는 기기의 다른 글꼴로 떨어지고 빌드가 멈춥니다.\n"
             + "\n".join("  %s U+%04X  %s" % (chr(c), c, ", ".join(sorted(set(where[c]))[:3])) for c in missing_printed))
    rest = sorted(c for c in where if c not in coverage and c not in known)

    css_path = MODULE / "static" / "book.css"
    css = css_path.read_text(encoding="utf-8")
    try:
        old_block = build.css_block(css, build.rel(str(css_path)))
    except build.BuildError as e:
        fail(str(e))
    new_css = css.replace(old_block, build.serif_css(record))
    plan = {STATIC_FONTS / s["file"]: files[s["key"]] for s in record_slices}
    plan[STATIC_FONTS / OFL_FILE] = ofl
    plan[STATIC_FONTS / RECORD_FILE] = build.dump_json(record)
    plan[css_path] = new_css.encode("utf-8")
    stale = sorted(p for p in STATIC_FONTS.glob("noto-serif-kr-*-wght-normal.woff2") if p not in plan)

    out = sys.stdout.write
    out("원본: %s\n" % origin)
    out("  꾸러미 %s바이트 sha256 %s\n         %s\n" % (format(TARBALL_BYTES, ","), TARBALL_SHA256, TARBALL_INTEGRITY))
    out("  글꼴 %s %s (%s), 조각 %d개 %s바이트. 저작권: %s\n"
        % (FAMILY, meta.get("version"), meta.get("lastModified"), len(order),
           format(record["source"]["font"]["bytes"], ","), record["source"]["copyright"]))
    out("고지: %s, sha256 %s. 예약 글꼴 이름 없음. 첫 줄: %s\n" % (ofl_origin, OFL_SHA256, ofl_head))
    out("도구: fontTools %s, brotli %s\n" % (versions["fonttools"], versions["brotli"]))
    out("고르는 글자 %s자(원고 %s 전부와 찍힌 쪽 %s의 본문 글자 %s자)\n"
        % (format(len(where), ","), build.rel(str(MANUSCRIPT)), ", ".join(pages), format(len(printed), ",")))
    out("고른 조각 %d개, %s바이트: %s\n" % (len(chosen), format(total, ","), " ".join(chosen)))
    if known & set(where):
        out("  본명조에 없고 기기의 글꼴로 찍히는 것을 알고 둔 글자(press/build.py 의 KNOWN_FALLBACK): %s\n"
            % "".join(chr(c) for c in sorted(known & set(where))))
    if rest:
        out("  원고에만 나오고 본명조에 없는 글자 %d자(고정폭으로 찍히거나 아직 찍히지 않음): %s\n"
            % (len(rest), "".join(chr(c) for c in rest)))

    if args.check:
        bad = []
        for path, data in sorted(plan.items()):
            if not path.is_file():
                bad.append("없음  %s" % path.relative_to(REPO))
            elif path.read_bytes() != data:
                bad.append("다름  %s" % path.relative_to(REPO))
        bad += ["남음  %s (고르지 않은 조각)" % p.relative_to(REPO) for p in stale]
        if bad:
            fail("커밋된 산출물이 다시 받은 것과 다릅니다.\n  " + "\n  ".join(bad))
        out("확인: 산출물 %d개가 다시 받은 것과 바이트까지 같습니다.\n" % len(plan))
        return 0
    for path, data in sorted(plan.items()):
        if path.is_file() and path.read_bytes() == data:
            out("그대로  %s\n" % path.relative_to(REPO))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        out("씀      %s\n" % path.relative_to(REPO))
    for p in stale:
        p.unlink()
        out("지움    %s\n" % p.relative_to(REPO))
    out("다음: python3 goethe-playground/press/build.py 로 site/ 를 다시 찍으십시오.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
