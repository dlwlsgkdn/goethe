#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""본문 글꼴 IBM Plex Sans KR(굵기 300, 400, 500)의 조각과 픽셀 글꼴 Galmuri11 을 받아 static/fonts/ 에 둔다
(설계 3.2절, 8.2절, 결정 258, 270).

두 글꼴 모두 만든 이가 npm 에 판 번호와 함께 싣는 꾸러미에서 받는다. 꾸러미를 판으로 고정하고 크기와 SHA-256 과
npm 의 integrity(SHA-512)를 아래 기록과 대조한다. 글꼴 파일은 한 바이트도 고치지 않고 받은 그대로 둔다. 꾸러미는
npm 으로 설치하지 않고 메모리에서 열기만 하므로 꾸러미의 스크립트는 돌지 않는다(@ibm/plex-sans-kr 의 postinstall 은
원격 측정을 보낸다).

  본문  IBM Plex Sans KR 1.1.0 (꾸러미 @ibm/plex-sans-kr). 결정 270(goethe Admin 디자인 시스템)으로 Pretendard(결정 258)
        에서 바꿨다. 정적 글꼴 셋, 굵기 300(Light), 400(Regular), 500(Medium)을 만든 이(IBM)가 unicode-range 로 나눈 조각
        (fonts/split/woff2/hinted/IBMPlexSansKR-<굵기 이름>-NN.woff2, 굵기마다 94개)과 굵기마다 그 조각의 unicode-range 를
        적은 CSS(같은 폴더의 IBMPlexSansKR-<굵기 이름>.css)를 그대로 쓴다. CSS 의 src 에 있는 local() 은 버린다(기기에 깔린
        다른 판의 같은 이름 글꼴을 쓰지 않는다). 서브셋을 만들지 않는다. 저작권자가 나눠 싣는 조각을 고치지 않고 골라 싣는
        것이므로 OFL 의 고친 판(Modified Version)이 아니고, 예약 글꼴 이름 "Plex" 를 그대로 쓸 수 있다. 고지는 꾸러미의
        LICENSE.txt 를 그대로(줄 끝의 CRLF 도) OFL-Plex.txt 로 둔다.
  픽셀  Galmuri 2.40.3 (꾸러미 galmuri)의 dist/Galmuri11.woff2 한 파일. 결과의 영수증(판정 줄, 상태 낱말, 교정지의
        머리)과 기계의 이름표(LCD, 읽기 설정의 판 이름)에 12px 의 배수로 쓴다(결정 258, 270). 한글 11,172자를 모두
        담으므로 고르지 않고 통째로 둔다. 고지는 꾸러미의
        dist/LICENSE.txt 를 그대로 OFL-Galmuri.txt 로 둔다. LICENSE.txt 는 예약 글꼴 이름을 적지 않지만 꾸러미의
        galmuri.css 머리가 "Galmuri" 를 예약 이름으로 적으므로 기록에는 예약 이름으로 적는다(고치지 않고 싣으므로
        어느 쪽이든 그대로 쓸 수 있다).

IBM Plex Sans KR 의 조각은 모두(굵기 셋 2.8MB) 두지 않고, 책과 작업실에 찍히는 글자를 담은 조각만 굵기마다 둔다(고르는
규칙은 굵기마다 같다). 고르는 글자는 원고 goethe-lang/docs/guide-human.md 전부(뒤 단계가 찍을 장까지)와, 빌드가 지금의
원본에서 찍는 장과 살아 있는 도판의 견본과 static/book.js 의 글 가운데 본문 글꼴로 찍히는 것이다. 같은 판면으로 찍는
코어 문법 치트북(PG-13), AI용 작성법(PG-14), 도메인별 어휘 정리(PG-15), 언어 안내서(PG-16b)의 글과, 작업실의 글(static/workshop.html, static/workshop.js
의 문자열, 틀의 카드 frames/*/card.json 과 frames/common.json 의 글)도 든다. 커밋된 site/ 가 아니라 빌드의 함수
(build_chapters, glyph_inputs, workshop_glyph_inputs)로 그 자리에서 찍어 읽으므로, 빌드가 글꼴에 없는 글자에서 멈춘
뒤에도 이 도구를 돌리면 그 글자의 조각이 더해진다. 갈래(본문, 고정폭, 픽셀)를 나누는 규칙과 대조는 press/build.py 의
것을 그대로 쓴다. 픽셀 갈래로 찍히는 글자는 Galmuri11 에 모두 있는지 본다.

판을 올리거나 글이 늘어 조각이 모자랄 때만 도는 도구다. 빌드는 이 도구에 기대지 않고, 이 도구가 남긴 산출물만
읽는다. 글꼴의 cmap 을 읽는 데 fontTools 와 brotli 가 필요하다(tools/requirements-fonts.txt, subset_fonts.py 와 같다).

  python fetch_fonts.py                      npm 에서 두 꾸러미(약 17MB 와 13MB)를 받아 온다
  python fetch_fonts.py --plex PATH          받아 둔 @ibm/plex-sans-kr 꾸러미(.tgz). 그 경로에 파일이 없으면 받아서 그 자리에 둔다
  python fetch_fonts.py --galmuri PATH       받아 둔 galmuri 꾸러미(.tgz). 없으면 받아서 그 자리에 둔다
  python fetch_fonts.py --check ...          쓰지 않고, 커밋된 산출물과 바이트까지 같은지 본다

쓰는 것:
  static/fonts/IBMPlexSansKR-<굵기 이름>-<조각>.woff2   굵기마다 고른 조각(꾸러미의 것 그대로)
  static/fonts/Galmuri11.woff2                          픽셀 글꼴(꾸러미의 것 그대로)
  static/fonts/OFL-Plex.txt, OFL-Galmuri.txt            고지(꾸러미의 LICENSE.txt 와 dist/LICENSE.txt 그대로)
  static/fonts/plex-sans-kr.json, galmuri.json          출처와 해시, 굵기와 조각마다의 unicode-range 와 cmap, 고른 근거
  static/book.css 와 static/workshop.css 의 글꼴 구간   굵기와 조각마다와 픽셀 글꼴의 @font-face (press/build.py 의
                                                         font_css 가 짓는 글. 두 파일에 같은 글이 들어간다)
고르지 않게 된 옛 조각과 옛 본문 글꼴(본명조와 Pretendard. 결정 258, 270 으로 걷어 냄)의 파일은 static/fonts/ 에서 지운다.
site/fonts/ 는 press/build.py 가 복사한다.
"""
import argparse
import base64
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
MODULE = TOOLS.parent
REPO = MODULE.parent
STATIC_FONTS = MODULE / "static" / "fonts"
MANUSCRIPT = REPO / "goethe-lang" / "docs" / "guide-human.md"
CSS_FILES = [MODULE / "static" / "book.css", MODULE / "static" / "workshop.css"]

sys.path.insert(0, str(MODULE / "press"))
import build  # noqa: E402  갈래의 규칙, 대조, 기록의 꼴, CSS 의 구간을 빌드와 한 벌로 쓴다

# ───────────────────────── 원본 ─────────────────────────

SANS = {
    "package": "@ibm/plex-sans-kr",
    "version": "1.1.0",
    "tarball": "https://registry.npmjs.org/@ibm/plex-sans-kr/-/plex-sans-kr-1.1.0.tgz",
    "bytes": 17153875,
    "sha256": "d351afb104446fe1b877144a36f10b3c05ea675de187b573c35a73023c5f9ae5",
    "integrity": "sha512-oGwlBC7BYvcvOvs7d8SoumXJwNO3rjbplteyeYI7zgQmEWI+4qLdRhI/zBUO4Ioo55YymSMiMtRPqAAPZBrJqA==",
}
SANS_WEIGHTS = {300: "Light", 400: "Regular", 500: "Medium"}   # 싣는 굵기와 만든 이의 굵기 이름(파일 이름과 name ID 17)
SANS_DIR = "fonts/split/woff2/hinted/"   # 만든 이의 조각. 이름은 hinted 이나 힌팅 표(fpgm, prep, cvt)는 없다
SANS_LICENSE = "LICENSE.txt"   # 줄 끝이 CRLF 다. 받은 그대로 둔다
SANS_FAMILY = "IBM Plex Sans KR"
SANS_HOLDER = "IBM Corp."   # 고지의 저작권자. 판권이 찍는다. 고지의 머리와 글꼴의 name ID 0 에 있는지 본다
SANS_RFN = ["Plex"]
SANS_OFL_FILE = "OFL-Plex.txt"
SANS_RECORD = "plex-sans-kr.json"
SANS_SLICE = re.compile(r"^IBMPlexSansKR-([A-Za-z]+)-(\d+)\.woff2$")


def sans_css(weight):
    """그 굵기의 만든 이의 조각 CSS(꾸러미 안의 경로). 차례와 unicode-range 를 여기서 읽는다."""
    return "%sIBMPlexSansKR-%s.css" % (SANS_DIR, SANS_WEIGHTS[weight])


def sans_prefix(weight):
    """그 굵기의 조각 파일 이름의 머리(꾸러미 안의 경로)."""
    return "%sIBMPlexSansKR-%s-" % (SANS_DIR, SANS_WEIGHTS[weight])

PIXEL = {
    "package": "galmuri",
    "version": "2.40.3",
    "tarball": "https://registry.npmjs.org/galmuri/-/galmuri-2.40.3.tgz",
    "bytes": 13197211,
    "sha256": "7d6b2b8534d157dd5e4eb8e01145f7388c0383bed8a96f5ec719eaacf1f86816",
    "integrity": "sha512-eXflXih1AWy2J+jWeT5sGVj4PUCb1bMK7lnwKDKMzEd3lx+F6myuxqp6c0eZlD7EMXOicUYaM+FH7DAoQ7mWbw==",
}
PIXEL_FONT = "dist/Galmuri11.woff2"
PIXEL_LICENSE = "dist/LICENSE.txt"
PIXEL_CSS = "dist/galmuri.css"   # 예약 글꼴 이름을 적은 머리 주석만 읽는다
PIXEL_FAMILY = "Galmuri11"
PIXEL_RFN = ["Galmuri"]
PIXEL_FILE = "Galmuri11.woff2"
PIXEL_OFL_FILE = "OFL-Galmuri.txt"
PIXEL_RECORD = "galmuri.json"

RECIPE = 2  # 고르는 규칙이나 기록의 꼴을 바꾸면 올린다(2: 본문 글꼴의 기록이 굵기마다의 조각 faces 를 적는다. 결정 270)
DISPLAY = "swap"  # 본문과 결과의 글은 기다리지 않고 기기의 글꼴로 먼저 그린다(설계 3.6절, 조사 6절)
PINNED = {"fonttools": "4.60.2", "brotli": "1.2.1"}
# 걷어 낸 옛 본문 글꼴의 산출물. 남아 있으면 지운다. 본명조는 결정 258, Pretendard 는 결정 270 으로 걷어 냈다
RETIRED = ["noto-serif-kr-*-wght-normal.woff2", "OFL-NotoSerifKR.txt", "noto-serif-kr.json",
           "PretendardVariable.subset.*.woff2", "OFL-Pretendard.txt", "pretendard.json"]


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
            sys.stderr.write("fetch_fonts: 경고: %s %s 입니다. 시험한 판은 %s 입니다. 글꼴은 받은 그대로이고 기록에는 "
                             "판을 적지 않으므로, cmap 을 읽은 결과가 같으면 산출물도 같습니다.\n" % (k, v, PINNED[k]))
    return versions, TTFont


# ───────────────────────── 받기 ─────────────────────────

def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "goethe-playground-fetch-fonts"})
    sys.stderr.write("fetch_fonts: 받는 중입니다: %s\n" % url)
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def obtain(path, src, option):
    """path 가 있으면 읽고, 주었는데 없으면 받아서 그 자리에 둔다. 주지 않았으면 받아서 메모리에만 둔다.
    받은 것은 해시가 기록과 같을 때만 path 에 쓴다(다른 파일을 그 자리에 남기지 않는다)."""
    what = "%s@%s" % (src["package"], src["version"])
    if path is not None and path.is_file():
        return path.read_bytes(), "%s (%s)" % (what, path)
    try:
        data = download(src["tarball"])
    except OSError as e:
        fail("%s 를 받지 못했습니다(%s). 받아 둔 꾸러미가 있으면 %s 로 주십시오." % (src["tarball"], e, option))
    if path is not None and sha256(data) == src["sha256"]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return data, "%s 를 받아 %s 에 두었습니다" % (what, path)
    return data, "%s 를 받았습니다" % what


def open_package(data, src, keep):
    """꾸러미를 메모리에서 열어 {꾸러미 안의 경로(package/ 뺀 것): 바이트} 를 돌려준다. keep(경로) 가 참인 파일만 읽는다."""
    if len(data) != src["bytes"] or sha256(data) != src["sha256"] or integrity(data) != src["integrity"]:
        fail("꾸러미가 기록과 다릅니다 (%s바이트, sha256 %s). %s@%s 의 것이어야 합니다. 다른 판을 쓰려면 이 스크립트의 "
             "기록(SANS 나 PIXEL)을 먼저 고치십시오." % (format(len(data), ","), sha256(data), src["package"], src["version"]))
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.startswith("package/"):
                name = m.name[len("package/"):]
                if name == "package.json" or keep(name):
                    out[name] = tf.extractfile(m).read()
    pkg = json.loads(out["package.json"])
    if pkg.get("name") != src["package"] or pkg.get("version") != src["version"]:
        fail("꾸러미의 이름이나 판이 다릅니다: %s@%s" % (pkg.get("name"), pkg.get("version")))
    return out


FACE = re.compile(r"/\* Subset: (\d+) \*/\s*@font-face\s*\{(.*?)\}", re.S)


def sans_slices(files, weight):
    """그 굵기의 만든 이의 조각 CSS 를 읽어 [(조각 키, 파일 이름, unicode-range)] 를 CSS 의 차례로 돌려준다.
    블록마다 글꼴 이름과 굵기와 꼴이 맞아야 하고, src 의 url() 은 하나여야 한다(local() 은 버린다). CSS 의 조각과
    꾸러미의 그 굵기의 조각 파일이 하나씩 맞아야 한다. IBM 의 CSS 는 unicode-range 끝에 ; 를 적지 않는다."""
    path, style = sans_css(weight), SANS_WEIGHTS[weight]
    css = files[path].decode("utf-8")
    out = []
    for key, body in FACE.findall(css):
        fam = re.search(r"font-family:\s*'([^']+)'\s*;", body)
        wght = re.search(r"font-weight:\s*(\d+)\s*;", body)
        italic = re.search(r"font-style:\s*(\w+)\s*;", body)
        src = re.findall(r'url\("([^"]+)"\)\s*format\("woff2"\)', body)
        rng = re.search(r"unicode-range:\s*([^;}]+)", body)
        if (not (fam and wght and italic and rng) or len(src) != 1 or fam.group(1) != SANS_FAMILY
                or int(wght.group(1)) != weight or italic.group(1) != "normal"):
            fail("%s 의 조각 Subset: %s 을 읽지 못했습니다(%s 굵기 %d 의 normal, url 하나여야 합니다)."
                 % (path, key, SANS_FAMILY, weight))
        hit = SANS_SLICE.match(src[0])
        if not hit or hit.group(1) != style or hit.group(2) != key:
            fail("%s 의 조각 Subset: %s 의 파일 이름이 다릅니다: %s" % (path, key, src[0]))
        out.append((key, src[0], " ".join(rng.group(1).split())))
    on_disk = sorted(p[len(SANS_DIR):] for p in files if p.startswith(sans_prefix(weight)))
    if sorted(f for _k, f, _r in out) != on_disk or css.count("@font-face") != len(out):
        fail("%s 의 조각과 %s 의 %s 조각 파일이 다릅니다." % (path, SANS_DIR, style))
    return out


def check_ofl(license_bytes, rfn, where, declared=None):
    """꾸러미의 LICENSE.txt 를 대조한다. SIL OFL 1.1 이고, 예약 글꼴 이름이 rfn 과 같아야 한다.
    declared 를 주면 LICENSE.txt 대신 그 글(꾸러미의 다른 파일의 머리)에서 예약 이름을 읽는다. 저작권 줄(머리)을 돌려준다."""
    text = license_bytes.decode("utf-8")
    i = text.lower().find("this font software is licensed under the sil open font license")
    if i < 0 or "SIL OPEN FONT LICENSE Version 1.1" not in text[i:]:
        fail("%s 가 SIL OFL 1.1 의 꼴이 아닙니다." % where)
    head = text[:i].strip()
    names = re.findall(r'Reserved Font Names? "?([^".,\n]+)"?', head if declared is None else declared)
    if sorted(n.strip() for n in names) != sorted(rfn):
        fail("%s 의 예약 글꼴 이름이 %r 입니다(기록은 %r). 이름이 바뀌었으면 내용을 읽어 본 뒤 기록을 고치십시오."
             % (where, names, rfn))
    return head


# ───────────────────────── 고르기 ─────────────────────────

def needed_chars():
    """조각을 고르는 글자. ({코드 포인트: [어디]}, 빌드가 대조하는 본문 글자의 집합, {픽셀 글자: [어디]},
    찍은 쪽의 이름, 작업실의 글의 출처)를 돌려준다.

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
        wpages, wfragments, wscripts = build.workshop_glyph_inputs()
        wchars = build.book_chars(wpages, wfragments, wscripts)
    except build.BuildError as e:
        fail("빌드가 장을 찍지 못했습니다: %s" % e)
    except build.ScriptError as e:
        fail("스크립트를 끝까지 읽지 못했습니다: %s" % e)
    where, pixel = {}, {}
    printed = set()
    for (kind, ch), at in chars.items():
        if kind == "본문":
            where.setdefault(ord(ch), []).extend(at)
            printed.add(ord(ch))
        elif kind == "픽셀":
            pixel.setdefault(ord(ch), []).extend(at)
    # 작업실은 빌드가 글자를 대조하지 않는다(갈래를 나누는 양식이 책과 다르다. 시험이 본다). 갈래를 가리지 않고
    # 모두 고르는 근거에 넣는다
    for (_kind, ch), at in wchars.items():
        where.setdefault(ord(ch), []).extend(at)
    for ch in MANUSCRIPT.read_text(encoding="utf-8"):
        if ord(ch) >= 0x20:
            where.setdefault(ord(ch), []).append(build.rel(str(MANUSCRIPT)))
    return where, printed, pixel, sorted(pages), sorted(set(wpages) | set(wfragments) | set(wscripts))


@contextlib.contextmanager
def provisional(records, ofl):
    """build 가 글꼴 기록과 고지를 임시 자리에서 읽게 한다. {기록 파일 이름: 기록}, {고지 파일 이름: 바이트}.
    고정폭의 기록과 고지는 커밋된 것을 그대로 옮긴다."""
    saved = build.FONTS_DIR, build.MONO_RECORD, build.SANS_RECORD, build.PIXEL_RECORD
    with tempfile.TemporaryDirectory() as tmp:
        mono = build.read_json(build.MONO_RECORD)
        shutil.copy(build.MONO_RECORD, tmp)
        shutil.copy(os.path.join(build.FONTS_DIR, mono["ofl"]["file"]), tmp)
        for name, rec in records.items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False))
        for name, data in ofl.items():
            with open(os.path.join(tmp, name), "wb") as fh:
                fh.write(data)
        build.FONTS_DIR = tmp
        build.MONO_RECORD = os.path.join(tmp, os.path.basename(saved[1]))
        build.SANS_RECORD = os.path.join(tmp, SANS_RECORD)
        build.PIXEL_RECORD = os.path.join(tmp, PIXEL_RECORD)
        try:
            yield
        finally:
            build.FONTS_DIR, build.MONO_RECORD, build.SANS_RECORD, build.PIXEL_RECORD = saved


def read_font(data, TTFont):
    """글꼴 하나의 cmap 과 이름과 굵기. {"cmap": 코드 포인트 집합, "id1": name ID 1, "family": name ID 16(없으면 1),
    "style": name ID 17(없으면 2), "weight": OS/2 의 usWeightClass, "wght": fvar 의 wght (최소, 최대) 또는 None,
    "copyright": name ID 0, "version": name ID 5}.

    본문 글꼴은 ID 1 이 아니라 ID 16 으로 본다. IBM Plex Sans KR 의 ID 1 은 굵기마다 다르고("… Light"), Medium 의 것은
    줄여 적었다("IBM Plex Sans KR Medm")."""
    f = TTFont(io.BytesIO(data))
    name = f["name"]
    axes = {a.axisTag: (a.minValue, a.maxValue) for a in f["fvar"].axes} if "fvar" in f else {}
    return {"cmap": set(f["cmap"].getBestCmap()), "id1": name.getDebugName(1) or "",
            "family": name.getDebugName(16) or name.getDebugName(1) or "",
            "style": name.getDebugName(17) or name.getDebugName(2) or "",
            "weight": f["OS/2"].usWeightClass if "OS/2" in f else None, "wght": axes.get("wght"),
            "copyright": name.getDebugName(0) or "", "version": name.getDebugName(5) or ""}


def main(argv=None):
    ap = argparse.ArgumentParser(description="본문 글꼴 IBM Plex Sans KR(굵기 300, 400, 500)의 조각과 픽셀 글꼴 Galmuri11 을 받아 "
                                             "static/fonts/ 에 둡니다.")
    ap.add_argument("--plex", type=Path, help="%s@%s 의 꾸러미(.tgz). 없으면 이 경로에 받아 둡니다" % (SANS["package"], SANS["version"]))
    ap.add_argument("--galmuri", type=Path, help="%s@%s 의 꾸러미(.tgz). 없으면 이 경로에 받아 둡니다" % (PIXEL["package"], PIXEL["version"]))
    ap.add_argument("--check", action="store_true", help="쓰지 않고, 커밋된 산출물과 바이트까지 같은지 봅니다")
    args = ap.parse_args(argv)

    versions, TTFont = load_font_tools()

    # 본문: IBM Plex Sans KR 의 굵기 셋의 조각. 꾸러미는 설치하지 않고 메모리에서만 연다(postinstall 의 원격 측정을 돌리지 않는다)
    tgz, sans_origin = obtain(args.plex, SANS, "--plex")
    keep = {sans_css(w) for w in SANS_WEIGHTS} | {SANS_LICENSE}
    prefixes = tuple(sans_prefix(w) for w in SANS_WEIGHTS)
    sfiles = open_package(tgz, SANS, lambda n: n in keep or n.startswith(prefixes))
    del tgz
    order = {w: sans_slices(sfiles, w) for w in SANS_WEIGHTS}   # {굵기: [(조각 키, 파일 이름, unicode-range)]}
    # 지금의 판은 세 굵기의 조각 차례와 unicode-range 가 같다. 달라도 고르기와 기록과 CSS 는 굵기마다 따로라 그대로 맞는다
    same_ranges = len({tuple((k, r) for k, _f, r in o) for o in order.values()}) == 1
    sans_ofl = sfiles[SANS_LICENSE]
    sans_head = check_ofl(sans_ofl, SANS_RFN, "@ibm/plex-sans-kr 의 " + SANS_LICENSE)
    fonts = {(w, k): read_font(sfiles[SANS_DIR + f], TTFont) for w, o in order.items() for k, f, _r in o}
    problems = ["굵기 %d 조각 %s: ID 16 %r, ID 17 %r, usWeightClass %r, wght %r" % (w, k, v["family"], v["style"], v["weight"], v["wght"])
                for (w, k), v in sorted(fonts.items())
                if v["family"] != SANS_FAMILY or v["style"] != SANS_WEIGHTS[w] or v["weight"] != w or v["wght"] is not None]
    if problems:
        fail("조각이 %s 의 정적 굵기(name ID 16 이 글꼴 이름, ID 17 이 굵기 이름, usWeightClass 가 CSS 의 굵기이고 가변이 아닌 것)가 "
             "아닙니다.\n  " % SANS_FAMILY + "\n  ".join(problems))
    sans_copyright = {v["copyright"] for v in fonts.values()}
    sans_version = {v["version"] for v in fonts.values()}
    if len(sans_copyright) != 1 or len(sans_version) != 1:
        fail("조각마다 저작권 줄이나 판이 다릅니다: %r %r" % (sorted(sans_copyright), sorted(sans_version)))
    if SANS_HOLDER not in sans_head or SANS_HOLDER not in next(iter(sans_copyright)):
        fail("고지의 머리(%r)나 글꼴의 저작권 줄(%r)에 저작권자 %s 가 없습니다. 내용을 읽어 본 뒤 SANS_HOLDER 를 고치십시오."
             % (sans_head, next(iter(sans_copyright)), SANS_HOLDER))

    # 픽셀: Galmuri11 한 파일
    tgz, pixel_origin = obtain(args.galmuri, PIXEL, "--galmuri")
    pfiles = open_package(tgz, PIXEL, lambda n: n in (PIXEL_FONT, PIXEL_LICENSE, PIXEL_CSS))
    del tgz
    pixel_ofl = pfiles[PIXEL_LICENSE]
    pixel_head = check_ofl(pixel_ofl, [], "galmuri 의 " + PIXEL_LICENSE)
    check_ofl(pixel_ofl, PIXEL_RFN, "galmuri 의 " + PIXEL_CSS, declared=pfiles[PIXEL_CSS].decode("utf-8").split("*/")[0])
    pixel_font = pfiles[PIXEL_FONT]
    pf = read_font(pixel_font, TTFont)
    pcmap, pcopyright, pversion = pf["cmap"], pf["copyright"], pf["version"]
    if pf["id1"] != PIXEL_FAMILY + " Regular" or pf["wght"] is not None:
        fail("%s 가 %s Regular(가변이 아닌 것)가 아닙니다: %r %r" % (PIXEL_FONT, PIXEL_FAMILY, pf["id1"], pf["wght"]))

    # 판권은 두 기록과 고지를 읽어 찍는다. 아직 받지 않은 글꼴의 기록은 임시 자리의 가짜 기록(조각 전부)으로 찍어 고른다.
    # 판권에서 갈리는 것은 조각의 수와 바이트(ASCII 숫자와 쉼표)뿐이라 고른 결과는 기록이 있든 없든 같다
    every = [{"weight": w, "style": SANS_WEIGHTS[w], "bytes": sum(len(sfiles[SANS_DIR + f]) for _k, f, _r in o),
              "slices": [{"file": f} for _k, f, _r in o]} for w, o in order.items()]
    with provisional({SANS_RECORD: {"family": SANS_FAMILY, "source": SANS, "bytes": sum(f["bytes"] for f in every), "faces": every,
                                    "ofl": {"file": SANS_OFL_FILE, "holder": SANS_HOLDER, "reserved_font_names": SANS_RFN}},
                      PIXEL_RECORD: {"family": PIXEL_FAMILY, "source": PIXEL, "ofl": {"file": PIXEL_OFL_FILE},
                                     "file": PIXEL_FILE}},
                     {SANS_OFL_FILE: sans_ofl, PIXEL_OFL_FILE: pixel_ofl}):
        where, printed, pixel_where, pages, workshop = needed_chars()
    # 굵기마다 같은 규칙으로 고른다. 빌드처럼 굵기마다 고른 조각 가운데 뒤의 것부터, 그 글자를 unicode-range 에 담고
    # cmap 에 가진 첫 조각에서 찍힌다
    faces = []
    for w, o in order.items():
        chosen = [(k, f, r) for k, f, r in o if build.parse_ranges(r) & set(where)]
        slices = [{"key": k, "file": f, "bytes": len(sfiles[SANS_DIR + f]), "sha256": sha256(sfiles[SANS_DIR + f]),
                   "unicodeRange": r, "cmap": build.format_ranges(fonts[(w, k)]["cmap"])} for k, f, r in chosen]
        faces.append({"weight": w, "style": SANS_WEIGHTS[w], "bytes": sum(s["bytes"] for s in slices), "slices": slices})
    total = sum(f["bytes"] for f in faces)
    basis = {"manuscript": build.rel(str(MANUSCRIPT)), "pages": ["goethe-playground/site/" + p for p in pages],
             "samples": "살아 있는 도판의 견본(goethe-playground/site/engine/selftest.json 의 plates)",
             "scripts": ["goethe-playground/static/book.js"],
             "workshop": ["goethe-playground/" + w for w in workshop]}
    sans = {
        "_about": "본문 글꼴 IBM Plex Sans KR 의 굵기 300, 400, 500 의 조각(결정 270). tools/fetch_fonts.py 가 쓴다. 손으로 고치지 "
                  "않는다. press/build.py 가 이 기록으로 조각의 해시와 book.css, workshop.css 의 글꼴 구간을 대조하고, 찍히는 본문 "
                  "글자가 굵기마다 조각의 cmap 에 있는지 본다(세 굵기 모두에 있어야 한다).",
        "family": SANS_FAMILY,
        "recipe": RECIPE,
        "display": DISPLAY,
        "source": dict(SANS, dir=SANS_DIR, css={str(w): sans_css(w) for w in SANS_WEIGHTS},
                       font={"version": sans_version.pop(),
                             "weights": {str(w): {"slices": len(o), "bytes": sum(len(sfiles[SANS_DIR + f]) for _k, f, _r in o)}
                                         for w, o in order.items()}},
                       copyright=sans_copyright.pop()),
        "ofl": {"file": SANS_OFL_FILE, "from": SANS_LICENSE, "sha256": sha256(sans_ofl), "notice": sans_head,
                "holder": SANS_HOLDER, "reserved_font_names": SANS_RFN,
                "note": "LICENSE.txt 의 줄 끝은 CRLF 다. 파일은 받은 그대로 두고, 판권은 줄 끝을 LF 로 읽어 찍는다."},
        "basis": dict(basis, chars=len(where), printed=len(printed)),
        "bytes": total,
        "faces": faces,
    }
    pixel = {
        "_about": "픽셀 글꼴 Galmuri11. 결과의 영수증과 기계의 이름표에 12px 의 배수로 쓴다(결정 258, 270). tools/fetch_fonts.py 가 쓴다. "
                  "손으로 고치지 않는다. "
                  "press/build.py 가 이 기록으로 파일의 해시와 CSS 의 글꼴 구간을 대조하고, 픽셀 자리에 찍히는 글자가 cmap 에 있는지 본다.",
        "family": PIXEL_FAMILY,
        "recipe": RECIPE,
        "display": DISPLAY,
        "weight": 400,
        "source": dict(PIXEL, file=PIXEL_FONT, font={"version": pversion}, copyright=pcopyright),
        "ofl": {"file": PIXEL_OFL_FILE, "from": PIXEL_LICENSE, "sha256": sha256(pixel_ofl), "notice": pixel_head,
                "reserved_font_names": PIXEL_RFN,
                "note": "LICENSE.txt 는 예약 글꼴 이름을 적지 않지만 꾸러미의 dist/galmuri.css 머리가 \"Galmuri\" 를 예약 이름으로 "
                        "적는다. 파일을 고치지 않고 싣으므로 어느 쪽이든 그대로 쓸 수 있다."},
        "file": PIXEL_FILE,
        "bytes": len(pixel_font),
        "sha256": sha256(pixel_font),
        "basis": {"printed": len(pixel_where)},
        "cmap": build.format_ranges(pcmap),
    }
    coverage = build.sans_coverage(sans)   # 세 굵기 모두가 찍을 수 있는 글자
    known = {ord(ch) for kind, ch in build.KNOWN_FALLBACK if kind == "본문"}
    missing_printed = sorted(c for c in printed if c not in coverage and c not in known)
    if missing_printed:
        fail("찍히는 본문 글자 가운데 IBM Plex Sans KR 의 굵기 셋 모두에 있지는 않은 것이 있습니다. 그 글자는 기기의 다른 글꼴로 "
             "떨어지고 빌드가 멈춥니다.\n"
             + "\n".join("  %s U+%04X  %s" % (chr(c), c, ", ".join(sorted(set(where[c]))[:3])) for c in missing_printed))
    pknown = {ord(ch) for kind, ch in build.KNOWN_FALLBACK if kind == "픽셀"}
    missing_pixel = sorted(c for c in pixel_where if c not in pcmap and c not in pknown)
    if missing_pixel:
        fail("픽셀 자리에 찍히는 글자 가운데 Galmuri11 에 없는 것이 있습니다. 빌드가 멈춥니다.\n"
             + "\n".join("  %s U+%04X  %s" % (chr(c), c, ", ".join(sorted(set(pixel_where[c]))[:3])) for c in missing_pixel))
    rest = sorted(c for c in where if c not in coverage and c not in known)

    block = build.font_css(sans, pixel)
    plan = {STATIC_FONTS / s["file"]: sfiles[SANS_DIR + s["file"]] for f in faces for s in f["slices"]}
    plan[STATIC_FONTS / PIXEL_FILE] = pixel_font
    plan[STATIC_FONTS / SANS_OFL_FILE] = sans_ofl
    plan[STATIC_FONTS / PIXEL_OFL_FILE] = pixel_ofl
    plan[STATIC_FONTS / SANS_RECORD] = build.dump_json(sans)
    plan[STATIC_FONTS / PIXEL_RECORD] = build.dump_json(pixel)
    for css_path in CSS_FILES:
        css = css_path.read_text(encoding="utf-8")
        try:
            old_block = build.css_block(css, build.rel(str(css_path)))
        except build.BuildError as e:
            fail(str(e))
        plan[css_path] = css.replace(old_block, block).encode("utf-8")
    stale = sorted(p for p in STATIC_FONTS.glob("IBMPlexSansKR-*.woff2") if p not in plan)
    stale += sorted(p for pat in RETIRED for p in STATIC_FONTS.glob(pat))

    out = sys.stdout.write
    out("원본: %s\n" % sans_origin)
    out("  꾸러미 %s바이트 sha256 %s\n         %s\n" % (format(SANS["bytes"], ","), SANS["sha256"], SANS["integrity"]))
    out("  글꼴 %s %s. 저작권: %s\n" % (SANS_FAMILY, sans["source"]["font"]["version"], sans["source"]["copyright"]))
    for w, o in order.items():
        out("    굵기 %d(%s): 조각 %d개 %s바이트, %s\n"
            % (w, SANS_WEIGHTS[w], len(o), format(sans["source"]["font"]["weights"][str(w)]["bytes"], ","), sans_css(w)))
    out("    세 굵기의 조각 차례와 unicode-range 가 %s\n" % ("같습니다" if same_ranges else "다릅니다(굵기마다 따로 고릅니다)"))
    out("  고지: %s, sha256 %s. 예약 글꼴 이름 %s. 첫 줄: %s\n"
        % (SANS_LICENSE, sans["ofl"]["sha256"], ", ".join(SANS_RFN), sans_head.splitlines()[0]))
    out("원본: %s\n" % pixel_origin)
    out("  꾸러미 %s바이트 sha256 %s\n         %s\n" % (format(PIXEL["bytes"], ","), PIXEL["sha256"], PIXEL["integrity"]))
    out("  글꼴 %s(%s) %s바이트 sha256 %s, 글자 %s자. 저작권: %s\n"
        % (PIXEL_FONT, pversion, format(len(pixel_font), ","), pixel["sha256"], format(len(pcmap), ","), pcopyright))
    out("  고지: %s, sha256 %s. 예약 글꼴 이름 %s(%s 의 머리). 첫 줄: %s\n"
        % (PIXEL_LICENSE, pixel["ofl"]["sha256"], ", ".join(PIXEL_RFN), PIXEL_CSS, pixel_head.splitlines()[0]))
    out("도구: fontTools %s, brotli %s\n" % (versions["fonttools"], versions["brotli"]))
    out("고르는 글자 %s자(원고 %s 전부, 찍힌 쪽 %d개의 본문 글자 %s자, 작업실의 글 %s)\n"
        % (format(len(where), ","), build.rel(str(MANUSCRIPT)), len(pages), format(len(printed), ","), ", ".join(workshop)))
    out("고른 조각 %d개, %s바이트\n" % (sum(len(f["slices"]) for f in faces), format(total, ",")))
    for f in faces:
        out("  굵기 %d: %d개 %s바이트: %s\n"
            % (f["weight"], len(f["slices"]), format(f["bytes"], ","), " ".join(s["key"] for s in f["slices"])))
    out("픽셀 자리에 찍히는 글자 %s자가 모두 %s 에 있습니다\n" % (format(len(pixel_where), ","), PIXEL_FAMILY))
    if known & set(where):
        out("  IBM Plex Sans KR 에 없고 기기의 글꼴로 찍히는 것을 알고 둔 글자(press/build.py 의 KNOWN_FALLBACK): %s\n"
            % "".join(chr(c) for c in sorted(known & set(where))))
    if rest:
        out("  찍힌 본문 글자가 아닌 것 가운데 IBM Plex Sans KR 에 없는 글자 %d자(원고에만 나오거나, 고정폭이나 작업실의 단축키로 "
            "찍힘): %s\n" % (len(rest), "".join(chr(c) for c in rest)))

    if args.check:
        bad = []
        for path, data in sorted(plan.items()):
            if not path.is_file():
                bad.append("없음  %s" % path.relative_to(REPO))
            elif path.read_bytes() != data:
                bad.append("다름  %s" % path.relative_to(REPO))
        bad += ["남음  %s (고르지 않은 조각이나 걷어 낸 글꼴)" % p.relative_to(REPO) for p in stale]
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
