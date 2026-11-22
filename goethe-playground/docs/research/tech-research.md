# 외부 기술 조사 보고 (조사일 2026-11-22)

근거 표기: [문서] = 해당 URL 을 이번에 직접 열어 확인, [레지스트리] = npm/jsDelivr/GitHub API 를 curl 로 조회, [실험] = 사본 폴더에서 직접 실행. 실험 파일은 모두 `/private/tmp/claude-501/-Users-dlwlsgkdn-goethe/db4f922f-8dee-487e-a1ce-4ba66d48982c/scratchpad/pg/tech-research/_exp/` 에 있다 (`exp.html`, `worker.mjs`, `runner.py`, `serve.py`, `native_baseline.py`, `native_inproc.py`, `alt_mpy.html`, `alt_brython.html`). 저장소는 건드리지 않았다 (`git status --short` 출력 없음).

실험 환경과 한계: Apple M1(성능 코어 4 + 효율 코어 4), 네이티브 Python 3.9.6, 브라우저는 Chrome/156 기반 내장 브라우저. 이 브라우저 창은 숨겨진 상태였고 다른 작업과 공유되어 시간 측정에 잡음이 크다. 아래 시간 수치는 "자릿수 확인용"이다. 네이티브 Python 3.14 가 이 기기에 없어 같은 버전끼리의 속도 비교는 하지 못했다.

---

## 1. Pyodide

### 1a. 현재 버전, 크기, 로드 시간

| 항목 | 값 | 근거 |
|---|---|---|
| 안정 버전 | 314.0.8 (2026-11-13) | [문서] https://pyodide.org/en/stable/project/changelog.html , [레지스트리] `registry.npmjs.org/pyodide` dist-tags `latest: 314.0.8`, time `2026-11-13T21:30:37Z` |
| 그 밖의 태그 | `next: 315.0.0-alpha.2`, `stable-0.29: 0.29.5`, `stable-0.27: 0.27.8` | [레지스트리] 같은 조회 |
| 파이썬 버전 | 3.14.2 | [문서] changelog 314.0.0(2026-06-09) "Upgraded to Python 3.14.2." / [실험] 워커에서 `sys.version` = `3.14.2 (main, Nov 13 2026, 20:18:53) [Clang 23.0.0git ...` |
| Emscripten | 5.0.3 | [문서] changelog 314.0.0 "ABI Break Upgraded Emscripten to 5.0.3" |

코어 파일 크기 (jsDelivr `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/`):

| 파일 | 원본 바이트 | Brotli 전송 바이트 |
|---|---|---|
| pyodide.asm.wasm | 9,597,892 | 3,439,687 |
| python_stdlib.zip | 2,545,550 | 2,505,155 |
| pyodide.asm.mjs | 1,250,259 | 262,080 |
| pyodide-lock.json | 119,077 | 24,708 |
| pyodide.mjs | 17,758 | 7,220 |
| 합계 (첫 방문 시 받는 것) | 13,530,536 | 6,238,850 (약 6.2 MB) |

- 원본 크기 근거: [레지스트리] `data.jsdelivr.com/v1/packages/npm/pyodide@314.0.8?structure=flat`. Brotli 크기 근거: `curl -sI -H "Accept-Encoding: br" <URL>` 의 `content-length`. [실험]의 Resource Timing `encodedBodySize` 도 같은 값(3439687, 2505155, 262080, 24708, 7220)이었다.
- gzip 전송 크기: 미확인 (HEAD 응답에 content-length 가 없었다).
- GitHub 릴리스 자산: `pyodide-core-314.0.8.tar.bz2` 6,759,200 바이트, 전체 배포본 `pyodide-314.0.8.tar.bz2` 337,497,951 바이트. [레지스트리] `api.github.com/repos/pyodide/pyodide/releases/latest`
- jsDelivr 응답 헤더: `cache-control: public, max-age=31536000`, `access-control-allow-origin: *`, `cross-origin-resource-policy: cross-origin`, `timing-allow-origin: *`.

로드 시간:
- 공개 수치: 로드맵 문서에 "At present a first load of Pyodide requires a 6.4 MB download", "the environment initialization takes 4 to 5 seconds". [문서] https://pyodide.org/en/stable/project/roadmap.html . 이 문장이 언제 쓰였는지는 미확인이라 현재 버전 수치로 보기 어렵다. 다운로드 크기 6.4 MB 는 위 실측 6.2 MB 와 비슷하다.
- [실험] HTTP 캐시가 이미 데워진 상태에서 `new Worker` 부터 `loadPyodide` 완료까지 1,204 ms (`importMs 31`, `loadPyodideMs 1166`, 자원 `transferSize` 는 pyodide.mjs 만 7520, 나머지 0).
- [실험] 같은 페이지를 창이 숨겨진 상태에서 다시 재면 3.6~5.5 초였다. 원인 추정 근거: 네이티브 파이썬을 `taskpolicy -b`(백그라운드 우선순위)로 돌리면 `check` 0.161 s → 0.628 s, `test` 0.916 s → 4.795 s 로 같은 폭으로 느려졌다.
- 캐시가 빈 상태(네트워크 다운로드 포함)의 로드 시간: 미확인. 처음 실행 때 이미 캐시가 차 있었다.

### 1b. 표준 라이브러리

- [문서] changelog 314.0.0: "We do not unvendor stdlibs anymore.", "`sqlite3` and `lzma` are now bundled into Pyodide by default.", "The `pydecimal` and `test` packages have been removed from the distribution.", "The `fullstdlib` option in loadPyodide is deprecated and a no-op.", "The `ssl` module is now a stub implementation…", "We do not provide hash functions in hashlib that are provided by OpenSSL."
- [문서] https://pyodide.org/en/stable/usage/wasm-constraints.html : 제거된 모듈은 curses, dbm, ensurepip, fcntl, grp, idlelib, lib2to3, msvcrt, pwd, resource, syslog, termios, tkinter, turtle.py, turtledemo, venv, winreg, winsound. 임포트는 되지만 동작하지 않는 것은 multiprocessing, threading, sockets. 따로 받아야 하는 것은 `pydoc_data`(`loadPackage('pydoc_data')`), 시간대 자료 `tzdata`.
- [실험] 추가 다운로드 없이 임포트 성공: `argparse, copy, hashlib, importlib.util, json, os, random, re, sys, collections, runpy, contextlib, io, time, dataclasses, typing, textwrap, difflib, itertools, functools, unittest, sqlite3, decimal, threading, subprocess` 전부 `ok`. (threading, subprocess 는 임포트만 확인했다.)
- [실험] `hashlib.sha256(b"abc").hexdigest()` = `ba7816bf…f20015ad` (표준 시험 벡터와 일치). `hashlib.algorithms_available` = blake2b, blake2s, md5, sha1, sha224, sha256, sha384, sha3_224, sha3_256, sha3_384, sha3_512, sha512, shake_128, shake_256.
- [실험] `sys.platform` = `emscripten`.
- 결론: 질문에 나온 argparse, hashlib(sha256), importlib.util, json, re, random, collections, copy, os 는 모두 추가 다운로드 없이 된다.

goethe.py 를 수정 없이 실행한 결과 [실험]:
- 방법: 파일 10개를 `pyodide.FS.writeFile("/work/…")` 로 쓰고, `sys.argv` 를 설정한 뒤 `runpy.run_path("goethe.py", run_name="__main__")` 로 실행. `SystemExit` 을 잡아 종료 코드로 썼다 (`_exp/runner.py`).
- 결과: `run_demo.sh` 의 9개 명령 모두 출력 문자열과 종료 코드가 네이티브 3.9.6 과 완전히 같았다 (`sameOutput: true, sameCode: true` 9건, 세 번 반복 모두 동일). 장부 파일 `/work/.goethe-evidence.json` 도 MEMFS 에 쓰였다 (1,168자).
- `test --impl order_service.py` 가 쓰는 `importlib.util.spec_from_file_location` (goethe.py:1137) 도 MEMFS 경로에서 그대로 동작했다.

### 1c. 워커, 출력 캡처, 파일시스템, 모듈 임포트

- 워커: [문서] https://pyodide.org/en/stable/usage/webworker.html "Pyodide requires a module-type worker because `pyodide.asm.mjs` is an ES module." changelog 314.0.0 "Classic (non-module) workers: No longer supported". 권장 형태는 파일 3개다: 워커(`import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs"`), 요청마다 id 를 붙여 Promise 로 감싸는 얇은 API(`new Worker("./webworker.mjs", { type: "module" })`), 사용처.
- stdout: [문서] https://pyodide.org/en/stable/usage/streams.html , js-api. `loadPyodide({stdout, stderr})` 콜백, 또는 `pyodide.setStdout({batched})`(줄 단위, 개행 제거됨), `{raw}`(문자 코드 단위), `{write}`(Uint8Array). 브라우저 기본값은 `console.log`. [실험]에서는 파이썬 쪽 `contextlib.redirect_stdout(io.StringIO())` 로 잡았고 네이티브와 바이트까지 같았다.
- 파일시스템: [문서] https://pyodide.org/en/stable/usage/file-system.html . 기본은 MEMFS(새로 고치면 사라짐). `pyodide.FS.writeFile(path, data, {encoding:"utf8"})`, `pyodide.FS.readFile(path, {encoding:"utf8"})`, `pyodide.FS.mkdirTree(dir)`. 지속 저장은 `pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, {}, dir)`. 홈 디렉터리 기본값은 `/home/pyodide` (js-api 의 `env` 설명). [실험] `mkdirTree`, `writeFile`, `readFile`, `readdir` 모두 워커에서 동작.
- 사용자 코드를 모듈로: [문서] https://pyodide.org/en/stable/usage/loading-custom-python-code.html 은 "파일시스템에 올리고 `pyodide.pyimport("이름")`" 을 권하고, `runPython` 에 수백 줄을 넣는 것은 "not scalable" 이라고 한다. 묶음은 `pyodide.unpackArchive(buffer, "gztar")`. FAQ(https://pyodide.org/en/stable/usage/faq.html ): 방금 쓴 파일이 임포트되지 않으면 "call importlib.invalidate_caches() before importing the module". [실험] `FS.writeFile("/exp/runner.py")` → `sys.path.insert(0,"/exp")` → `pyodide.pyimport("runner").run_cli` 호출이 동작.

### 1d. 실행 중단

- [문서] https://pyodide.org/en/stable/usage/keyboard-interrupts.html : `pyodide.setInterruptBuffer(buf)` 에 SharedArrayBuffer 를 넘기고, 중단하려면 버퍼에 2 를 쓴다. 기본 동작은 `KeyboardInterrupt`. "You also will need to use a SharedArrayBuffer, which means that your server must set appropriate security headers." 워커 안에서 돌릴 때만 쓸 수 있다.
- [실험] 헤더 없는 서버: 워커에서 `crossOriginIsolated=false`, `SharedArrayBuffer` 없음. `Cross-Origin-Opener-Policy: same-origin` 과 `Cross-Origin-Embedder-Policy: require-corp` 를 붙인 서버: `crossOriginIsolated=true`, jsDelivr 의 Pyodide 도 그대로 로드됨(jsDelivr 가 `cross-origin-resource-policy: cross-origin` 을 보냄). 무한 루프에 2 를 쓰자 8 ms 뒤 `KeyboardInterrupt` 로 멈췄고, 직후 `1+1` 이 `2` 를 돌려줘 인터프리터가 살아 있었다.
- [실험] 헤더 유무는 속도에 영향이 없었다 (같은 조건에서 `check` 0.94 s 대 0.99 s).
- 정적 호스팅과 헤더: GitHub Pages 는 이 헤더를 설정할 수 없다는 요청 토론이 열려 있다 (https://github.com/orgs/community/discussions/13309 , 검색 결과 요약 기준이며 본문은 열어 보지 않음). 우회책 coi-serviceworker 는 [문서] README(https://github.com/gzuidhof/coi-serviceworker ) 기준 "will reload the page on the user's first load", "It can't be loaded from a CDN: it must be served from your own origin", 기존 서비스 워커를 해제한다. npm 최신 0.1.7 (2023-07-09). Cloudflare Pages 는 `_headers` 파일로 설정할 수 있다 (https://developers.cloudflare.com/pages/configuration/headers/ , 검색 결과 요약 기준).
- [실험] `worker.terminate()` 후 재생성: 무한 루프 중인 워커를 죽이고 새 워커가 초기화와 파일 10개 재기록까지 마치는 데 1,016 / 1,045 / 1,004 ms (캐시 있음). 재시작 직후 첫 `check` 는 0.205 s 로, 데워진 뒤(0.149 s)보다 조금 느렸다. 창이 숨겨진 상태에서는 3.6~4.7 초.

| | 인터럽트 버퍼 | terminate 후 재생성 |
|---|---|---|
| 필요한 것 | 교차 출처 격리 헤더 | 없음 |
| 멈추는 시간 [실험] | 8 ms | 약 1.0 초 (캐시 있음) |
| 인터프리터 상태 | 유지 (MEMFS 파일, 임포트된 모듈) | 전부 사라짐. 파일을 다시 써야 함 |
| 멈출 수 없는 경우 | 인터럽트를 확인하지 않는 C 코드 ([문서]) | 없음 |

### 1e. 순수 파이썬 속도

- 공개 수치: [문서] 로드맵 "Pyodide is currently around 3x to 5x slower than native Python." LWN 기사는 "near native" 에서 "3 to 5 times slower" 로 전한다 (검색 결과 요약 기준, https://lwn.net/SubscriberLink/855875/7fb51a7bf3a9cd66 ). pyperformance 로 잰 최신 공개 표는 찾지 못했다: 미확인.
- [실험] goethe.py 9개 명령, 같은 러너로 프로세스 안에서 잰 시간 (첫 실행, 브라우저가 느려지기 전):

| 명령 | 네이티브 3.9.6 (초) | Pyodide 3.14.2 (초) | 배율 |
|---|---|---|---|
| check place_order | 0.151 | 0.163 | 1.08 |
| check missing_row | 0.079 | 0.095 | 1.20 |
| test (order_service) | 0.893 | 1.036 | 1.16 |
| test (buggy) | 0.145 | 0.151 | 1.04 |
| questions | 0.467 | 0.451 | 0.97 |
| diff | 0.234 | 0.251 | 1.07 |
| monitor ok / late | 0.013 / 0.013 | 0.030 / 0.029 | 2.3 |
| audit | 0.013 | 0.030 | 2.3 |

- 주의: 파이썬 버전이 다르다(3.9.6 대 3.14.2). 이 배율은 "이 기기의 `python3` 대비 체감 속도"이지 WASM 자체의 손실이 아니다. 같은 버전 비교는 미확인.
- 창이 숨겨져 느려진 상태에서는 `check` 0.85~0.99 s, `test` 5.7~6.8 s 였다.

### 1f. CDN 경로와 자체 호스팅

- [문서] https://pyodide.org/en/stable/usage/downloading-and-deploying.html : 릴리스 경로 `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/`, 디버그 빌드 `…/v314.0.8/debug/`, 개발판 `https://cdn.jsdelivr.net/pyodide/dev/full/`(테스트 전용).
- 워커에서 쓰는 정확한 주소: `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs`. [실험] 동적 `import()` 와 `loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/" })` 로 동작.
- npm 경로 `https://cdn.jsdelivr.net/npm/pyodide@314.0.8/pyodide.mjs` 도 200 을 돌려주고 `cache-control: …immutable` 이다 ([레지스트리] HEAD). 이 경로로 `loadPyodide` 가 끝까지 되는지는 미확인.
- 자체 호스팅: [문서] "`npm install pyodide` installs the same file set as `pyodide-core`". 필요한 파일은 pyodide.mjs, pyodide.asm.mjs, pyodide.asm.wasm, python_stdlib.zip, pyodide-lock.json. WASM MIME 형식을 제대로 주는 정적 호스트면 되고 문서는 GitHub Pages 를 예로 든다. 위치는 `indexURL` 로 지정하고, `stdLibURL`, `lockFileURL` 을 따로 줄 수도 있다 (js-api).
- npm 패키지 `pyodide@314.0.8`: 파일 14개, 풀린 크기 13,876,577 바이트 ([레지스트리]).

### 1g. 대안 비교

| 런타임 | 확인한 버전 | 전송 크기 (Brotli) | 표준 라이브러리 | goethe.py 수정 없이 | 근거 |
|---|---|---|---|---|---|
| Pyodide | 314.0.8 / CPython 3.14.2 | 약 6.2 MB | CPython 그대로 (일부 제거) | 됨. 9개 명령 출력 동일 | [실험] 1b |
| MicroPython WASM (PyScript 빌드) | `@micropython/micropython-webassembly-pyscript` 1.29.0-6 (2026-08-24) | wasm 170,998 + mjs 26,981 바이트 | 부분 집합 | 안 됨 | [실험] 아래 |
| Brython | 3.15.0 (2026-10-10) | brython.min.js 233,907 + brython_stdlib.js 1,084,238 바이트 | 순수 파이썬 모듈 다수 포함, 일부는 JS 재구현 | 안 됨 | [실험] 아래 |
| RustPython | README 는 "CPython >= 3.15.0" 목표 | 미확인 | CPython `Lib/` 를 쓰는 것으로 보임 | 미확인 (실험 안 함) | [문서] https://github.com/RustPython/RustPython README: "is in development", "is not totally production-ready". npm `rustpython_wasm` 최신은 0.1.0-pre-alpha.2 (2019-04-21) [레지스트리] |
| PyScript | `@pyscript/core` 0.7.31 (2026-07-13) | 인터프리터에 따름 | 인터프리터에 따름 | Pyodide 를 고르면 위와 같음 | 인터프리터가 아니라 Pyodide 또는 MicroPython 위의 층이다. [문서] https://docs.pyscript.net/2026.2.1/user-guide/architecture/ : MicroPython 은 "only about 170KB", "Code relying on full standard library features may behave differently or fail in MicroPython." |

- [실험] MicroPython (`_exp/alt_mpy.html`): 로드 134 ms. `import argparse` → `ImportError: no module named 'argparse'`. `import importlib` → ImportError. `from collections import Counter` → ImportError (deque, namedtuple 은 됨). `re.findall` → `AttributeError: module 're' has no attribute 'findall'`. `import goethe` → `SyntaxError: invalid syntax`. goethe.py 는 `re.findall` 을 goethe.py:332, 575 에서, `Counter` 를 goethe.py:23 에서 쓴다. [문서] https://docs.micropython.org/en/latest/library/index.html 목록에도 argparse, importlib, copy 가 없다.
- [실험] Brython (`_exp/alt_brython.html`): argparse, hashlib, importlib.util, re, collections 등은 임포트됨. sha256 값도 맞음. 그러나 `os.listdir(".")` → `NotImplementedError: posix.listdir is not implemented`, 쓰기용 `open("x.json","w")` → `FileNotFoundError`, `import runpy` → ModuleNotFoundError. goethe.py 는 `os.listdir` 을 goethe.py:582 에서, 장부 쓰기를 goethe.py:1061 에서 한다. `exec` 로 `check` 를 돌리면 `JavascriptError: Cannot read properties of undefined (reading 'startsWith')` 로 끝났다 (이 오류는 내 실행 방식 탓일 수 있으나, 앞의 두 결함만으로도 수정 없이는 안 된다).
- 결론: 조사한 것 가운데 수정 없이 돌린 것은 Pyodide(와 Pyodide 를 고른 PyScript)뿐이다. RustPython 은 미확인.

---

## 2. 브라우저 코드 편집기

### 2a. CodeMirror 6

현재 버전 ([레지스트리] `registry.npmjs.org`, 2026-11-22 조회, 모두 MIT):

| 패키지 | 버전 | 게시일 |
|---|---|---|
| @codemirror/state | 6.7.6 | 2026-09-22 |
| @codemirror/view | 6.43.15 | 2026-10-19 |
| @codemirror/language | 6.13.1 | 2026-10-07 |
| @codemirror/lint | 6.9.8 | 2026-11-13 |
| @codemirror/autocomplete | 6.20.4 | 2026-10-19 |
| @codemirror/commands | 6.11.1 | 2026-09-15 |
| @codemirror/merge | 6.12.3 | 2026-10-19 |
| codemirror (묶음) | 6.0.2 | 2025-06-19 |
| @lezer/lr | 1.4.12 | 2026-10-30 |
| @lezer/generator | 1.8.1 | 2026-09-25 |

사용자 정의 언어 강조의 두 방법 ([문서] https://codemirror.net/examples/lang-package/ , https://codemirror.net/docs/ref/ ):

| | StreamLanguage | Lezer 문법 |
|---|---|---|
| 작성물 | JS 객체 하나. `token(stream, state)` 가 토큰 종류 문자열을 돌려줌. `startState`, `copyState`, `blankLine`, `indent`, `languageData`, `tokenTable` | `.grammar` 파일 → `lezer-generator` 로 파서 모듈 생성 → `LRLanguage.define` → `LanguageSupport` |
| 빌드 도구 | 필요 없음 | `lezer-generator` 실행 또는 Rollup 플러그인 |
| 결과물 | 토큰 열. 문서 표현: "doesn't produce a structured syntax tree, and quickly breaks down when you need more than tokenizing" | 점진적이고 오류에 견디는 구문 트리. 강조(`styleTags`), 들여쓰기(`indentNodeProp`), 접기(`foldNodeProp`), 구문 단위 선택 |
| 문서의 평가 | 기본 강조에는 더 쉬움 | 예제 저장소 `codemirror/lang-example` 에서 시작하라고 권함 |

- 들여쓰기와 줄 단위 구조를 가진 언어를 Lezer 로 적을 때 드는 추가 비용(외부 토크나이저 등): 미확인.
- Goethe 쪽 사실: 파일은 줄 단위다. 절 머리말(`assumes`, `observes`, `lifecycle`, `always`, `within`, `policy`, `delegated`), 번호 붙은 문장(`A1`, `I2`, `L1`), `|` 표, `--` 주석으로 이루어진다 (`place_order.goethe`, `commerce.goethe`).

린트 API ([문서] https://codemirror.net/docs/ref/ 의 lint 절):
- `linter(source, config)`: 편집이 멈춘 뒤 진단 함수를 실행. `delay` 기본값 "Defaults to 750ms". 그 밖에 `needsRefresh`, `markerFilter`, `tooltipFilter`, `hideOn`, `autoPanel`.
- `Diagnostic`: `from`, `to`, `severity`, `message`, `source`, `markClass`, `renderMessage`(DOM 노드로 그리기), `actions`(`name`, `apply` 를 가진 버튼).
- `setDiagnostics(state, diagnostics)`: 바깥에서 계산한 진단을 넣는 트랜잭션. `lintGutter()`, `forEachDiagnostic`, `diagnosticCount`, `openLintPanel`, `lintKeymap`(F8 로 다음 진단).
- Goethe 쪽 사실: 검사기의 오류 메시지에는 줄 번호나 위치가 없다. 예: `GoetheError(f"알 수 없는 절: {ln.strip()}")` (goethe.py:459), `f"lifecycle 안의 알 수 없는 줄: {l}"` (goethe.py:501), `f"문장 번호 없이 시작한 줄: {s}"` (goethe.py:415). `Diagnostic` 은 `from`, `to` 문자 위치가 필요하다.

### 2b. Monaco 와 비교

| | CodeMirror 6 | Monaco |
|---|---|---|
| 최신 버전 | 위 표 | `monaco-editor` 0.57.0 (2026-09-24), 풀린 크기 101,674,083 바이트 [레지스트리] |
| 번들 크기 (공식) | 기본 구성 + 언어 하나: 축소 후 "around 400 kilobytes (135 kilobytes when gzipped)". 최소 구성: "250 kilobytes (75 kilobytes gzipped)". [문서] https://codemirror.net/examples/bundle/ | 공식 수치는 미확인 |
| 번들 크기 (사례) | Replit: "a mere 8.23 MB" (1.26 MB parsed and gzipped), 확장과 언어 묶음 포함 | Replit: "51.17 MB" (5.01 MB parsed and gzipped). [문서] https://frontier.replit.com/codemirror/ (2022-03-10). Sourcegraph: Monaco 가 2.4 MB, 검색 페이지 JS 의 약 40%. 제거 후 6 MB → 3.4 MB. [문서] https://sourcegraph.com/blog/migrating-monaco-codemirror (2022-10-25) |
| 모바일 | 홈페이지: "Use the platform's native selection and editing features on phones." [문서] https://codemirror.net/ | README FAQ "Is the editor supported in mobile browsers or mobile web app frameworks?" 답 "No." [문서] https://github.com/microsoft/monaco-editor README |
| 배포 | 공식 문서는 번들러를 권함: "for actual deployment, you'll want to do classical bundling" | AMD 로더 방식 (TypeScript Sandbox 예) |
| 사용자 정의 언어 | StreamLanguage 또는 Lezer | Monarch 토크나이저 (README 가 Monarch playground 를 안내) |

두 사례 수치는 2022년 것이고 각 회사 앱 기준이다. 번들러 없이 ESM CDN 으로 CodeMirror 6 을 싣는 방법의 공식 지원 여부: 미확인.

### 2c. 파이프 표 정렬과 셀 편집

| 이름 | 버전 | 방식 | 비고 |
|---|---|---|---|
| `codemirror-markdown-tables` (ckant) | 1.0.1 (2026-07-24) | 표 텍스트를 HTML 표 위젯으로 그림. Tab / Shift+Tab / Enter / 화살표로 셀 이동, 편집 중 자동 정렬, 모바일 터치 지원 | peer 의존성에 `@codemirror/lang-markdown`, `@lezer/markdown`. GFM 표 대상. [레지스트리] README |
| `@markwhen/codemirror-tables` | 0.1.1 (2026-02-20) | 위젯 표 + 셀마다 중첩 CodeMirror. Joplin 에서 떼어낸 것 | `@lezer/markdown` 의존. [레지스트리] README |
| `@susisu/mte-kernel` | 2.1.1 (2020-11-28) | 편집기와 무관한 표 정렬/이동 로직. `ITextEditor` 인터페이스(10개 메서드)를 구현해 붙임 | 폭 계산에 동아시아 문자 폭(`meaw`)을 씀. 구분 행이 없으면 넣는다: `completeTable` 의 "Completes a table by adding missing delimiter and cells", `delimiterInserted`. [문서] https://github.com/susisu/mte-kernel `lib/formatter.js` |
| `@tgrosinger/md-advanced-tables` | 3.11.0 (2024-09-05) | mte-kernel 의 TypeScript 포크. 정렬, 수식 추가. Obsidian Advanced Tables 가 사용 | [레지스트리] README |

Goethe 표와의 차이 (사실):
- 구분 행(`|---|`)이 없다. 머리 행은 첫 셀이 `#` 이다. 두 칸 들여쓰기가 있다 (`place_order.goethe` 의 lifecycle 표).
- 행마다 칸 수가 다르다. 전이 행은 6칸, `ignored` / `impossible since …` / `handled by …` 행은 4칸이다 (goethe.py:509, 521).
- 파서는 `l.strip().strip("|").split("|")` 뒤 칸마다 `strip()` 한다 (goethe.py:502). 칸 안의 공백 채움은 의미에 영향이 없다.
- 위 확장들이 구분 행 없는 표를 그대로 인식하는지는 실험하지 않았다: 미확인. GFM 표 전용 두 확장은 Markdown 구문 트리에 의존하고, mte-kernel 은 구분 행을 끼워 넣는다는 것까지만 확인했다.

---

## 3. 비슷한 언어의 웹 플레이그라운드와 튜토리얼

| 사례 | 실행 위치 | 공유 링크 | 단계형 튜토리얼 | 오류 표시 | 근거 |
|---|---|---|---|---|---|
| Gleam Language Tour | 클라이언트. Rust 컴파일러를 WASM 으로, Web Worker 에서 컴파일하고 실행. GitHub Pages | 미확인 | 있음. `src/content/chapterN_…/lessonNN_…/{code.gleam, en.html}`, Back / Contents / Next | 출력 영역에 `log`, `error`, `warnings` 를 나눠 표시 (워커가 `{log, error, warnings}` 반환) | [문서] https://gleam.run/news/gleams-new-interactive-language-tour/ (2024-01-19), [레지스트리] 저장소 `static/worker.js`(2,203바이트), `static/index.js`(3,306바이트) |
| Lark IDE | 클라이언트. "Written in Svelte, and uses Pyodide and Monaco-Editor". `lark-parser.github.io/ide` | 미확인 | 없음. 예제 문법 목록(Hello World, JSON, Calculator 등) | 미확인 | [문서] https://github.com/lark-parser/ide README, https://www.lark-parser.org/ide/ |
| TypeScript Playground | 클라이언트. Monaco 위의 Sandbox, 웹 워커 | URL 해시 `#code/<lz-string 압축>`, `#example/<id>`, `#src=`; 컴파일러 옵션은 쿼리 | 없음. 예제 메뉴와 `#handbook-N` | 미확인 | [문서] https://www.typescriptlang.org/_playground-handbook/url-structure.html , https://www.typescriptlang.org/dev/sandbox/ |
| Spectacle (TLA+, 옛 이름 tla-web) | 클라이언트. "implements a full TLA+ interpreter in Javascript", tree-sitter 문법. GitHub Pages | URL 매개변수 (`specpath`, `constants[...]`, `trace`) | 없음 | 미확인 | [문서] https://github.com/will62794/spectacle README (저장소 최종 푸시 2026-10-23) |
| lean4web | 서버. "the Lean server is running on a web server, and not in the browser". bubblewrap 격리. "a severe security risk" 라고 스스로 경고 | URL 해시 `#code=`, `#codez=`(LZ-string), `#url=`, `#project=` | 없음 | VS Code Lean4 확장 코드를 재사용 (lean4monaco) | [문서] https://github.com/leanprover-community/lean4web README, `doc/Usage.md` |
| Alloy4Fun | 서버. Meteor + Java REST 서비스 + MongoDB, Docker | DB 에 저장한 퍼머링크. 비밀 문단이 있으면 공개용과 비공개용 두 링크. 계정 없음, 잃어버린 링크는 복구 불가 | 도전 과제 (`//SECRET` 로 숨긴 검사 명령) | 인스턴스와 반례를 편집기 아래 그래프로. 구문 오류 표시는 미확인 | [문서] https://arxiv.org/abs/1907.02275 , https://github.com/haslab/Alloy4Fun README |
| Rust Playground | 서버. Docker 컨테이너 안에서 컴파일하고 실행. 네트워크 차단, 시간과 메모리 제한 | GitHub Gist (토큰 필요) | 없음 | 미확인 | [문서] https://github.com/rust-lang/rust-playground README |
| Go Playground / Tour of Go | 서버. "runs on go.dev's servers … inside a sandbox". 가짜 시계로 출력이 결정적이라 캐시 가능 | Share 버튼 (저장 방식 미확인) | Tour 가 단계형. Playground 는 예제 드롭다운 | 미확인 | [문서] https://go.dev/play/ , https://go.dev/blog/playground (2013, 현재 구조가 아니라는 주석 있음) |
| Svelte 튜토리얼 | 클라이언트. Svelte 부분은 웹 워커 안의 Rollup, SvelteKit 부분은 WebContainers | 미확인 | 있음. 4부 → 주제 → 수업, `solve` 버튼, 이전/다음 | 미확인 | [문서] https://svelte.dev/tutorial/svelte/welcome-to-svelte , https://github.com/sveltejs/svelte.dev/pull/207 ("faster, more robust and works on mobile iOS") |
| Ruff Playground | 클라이언트. WASM + Monaco + React/Vite | 별도 백엔드 (Workers KV 에 저장) | 없음 | 미확인 | 검색 결과 요약 기준 (저장소 `playground/README.md`) |
| Ellie (Elm) | "Elixir backend and an Elm frontend", PostgreSQL, AWS(무료 구간 아님). 컴파일 위치 미확인 | 미확인 | 없음 | 미확인 | [문서] https://github.com/ellie-app/ellie README |
| FM Playground | Limboole, Z3, nuXmv, Alloy, Dafny, Spectra 통합. Python + Node + PostgreSQL. 실행 위치 미확인 | 미확인 | 없음 | 미확인 | [문서] https://github.com/fm4se/fm-playground README |
| Quint | 웹 플레이그라운드 없음. 문서의 Lessons + 로컬 REPL + Quint Studio(내려받기) | 해당 없음 | 문서형 수업 (Hello World, Types, Booleans, …) | 해당 없음 | [문서] https://quint.sh/docs/getting-started |
| Dafny | 공식 README 는 VS Code 설치를 권함. FM Playground 에 통합됨 | 미확인 | 미확인 | 미확인 | 검색 결과 요약 기준 |
| P | 공식 웹 플레이그라운드를 찾지 못함. 튜토리얼은 저장소를 받아 IDE 로 여는 방식 | 해당 없음 | 문서형 | 해당 없음 | 검색 결과 요약 기준 (https://p-org.github.io/P/tutsoutline ) |

---

## 4. 가져올 만한 패턴과 피해야 할 것

### 가져올 만한 패턴

1. **기존 검사기를 그대로 브라우저에서 실행하고 정적으로 호스팅한다.** Gleam Tour(컴파일러를 WASM 으로), Lark IDE(파이썬 라이브러리를 Pyodide 로), Spectacle 이 모두 GitHub Pages 에서 서버 없이 돈다. Goethe 는 goethe.py 가 Pyodide 에서 수정 없이 같은 출력을 낸다 (1b 실험).
2. **워커 하나, 디바운스, "가장 최근 요청만 대기".** Gleam Tour 의 `index.js` 는 `workerWorking` 과 `queuedWork` 두 변수로 처리하고, 워커는 `{log, error, warnings}` 한 덩어리를 돌려준다. 페이지 스크립트와 워커를 합쳐 약 5.5 KB 다.
3. **수업 하나 = 폴더 하나 (시작 코드 + 언어 코드가 붙은 본문 파일).** Gleam Tour 의 `lessonNN_이름/{code.gleam, en.html}` 구조. 정적 생성기 하나로 목차와 이전/다음을 만든다. 본문 파일 이름에 언어 코드가 있어 한국어 본문(`ko.html`)을 같은 틀에 둘 수 있다.
4. **URL 해시에 압축한 상태를 담는 공유 링크.** TypeScript Playground(`#code/`), lean4web(`#codez=`) 방식. 서버와 DB 가 필요 없다. [실험] 예시 파일 기준 길이: 기능 파일 하나 1,447자, 어휘+범위+기능 2,231자, 구현 파일까지 3,698자 (deflate + base64url). 브라우저 내장 `CompressionStream` 은 워커에서도 쓸 수 있고 2023년 5월부터 널리 지원된다 ([문서] https://developer.mozilla.org/en-US/docs/Web/API/CompressionStream ; `deflate-raw` 형식 지원 여부는 그 페이지에서 확인하지 못함).
5. **내장 예제와 "고쳐 보기" 과제.** TypeScript 의 `#example/<id>`, Go 의 예제 드롭다운, Svelte 의 `solve` 버튼, Alloy4Fun 의 숨긴 검사 명령. Goethe 저장소에는 이미 "고장 난" 짝이 있다: `place_order_missing_row.goethe`(11행 삭제), `order_service_buggy.py`, `log_late.jsonl`.
6. **결과를 두 곳에 보여 준다: 출력 패널과 편집기 안 진단.** Gleam Tour 는 출력 영역에 종류별로 나누고, lean4web 은 편집기 진단을 쓴다. CodeMirror 는 `setDiagnostics` 로 워커 결과를 밀어 넣을 수 있다.
7. **편집기 의존성을 작게.** Gleam Tour 는 CodeFlask 1.4.1 과 30줄 남짓한 Prism 문법으로 강조한다. CodeMirror 6 최소 구성은 gzip 75 KB 이고 StreamLanguage 는 빌드 도구가 필요 없다.

### 피해야 할 것

1. **서버에서 사용자 코드를 실행하는 구조.** Rust Playground(Docker), lean4web(bubblewrap, 스스로 "severe security risk"), Alloy4Fun(Meteor + Java + MongoDB), Ellie(유료 AWS)는 모두 운영할 서버와 격리 장치가 있다. Goethe 의 `test --impl` 은 사용자 파이썬을 실행하므로 서버에 두면 같은 부담이 생긴다.
2. **공유 링크를 DB 나 외부 서비스에 맡기는 것.** Rust(Gist 토큰), Ruff(Workers KV), Alloy4Fun(MongoDB, 잃어버린 링크 복구 불가).
3. **핵심 기능이 교차 출처 격리에 기대는 것.** Svelte 는 Svelte 수업을 WebContainers 에서 웹 워커의 Rollup 으로 되돌렸고 이유를 "faster, more robust and works on mobile iOS" 라고 적었다. GitHub Pages 는 헤더를 못 붙이고, coi-serviceworker 는 첫 방문에 페이지를 다시 읽는다. Pyodide 의 인터럽트 버퍼가 여기에 해당하며, terminate 후 재생성은 헤더 없이 약 1초에 된다 (1d 실험).

덧붙여, 크기를 줄이려 MicroPython 이나 Brython 으로 바꾸면 검사기를 고쳐야 한다 (1g 실험). Monaco 는 모바일을 지원하지 않는다고 README 가 밝힌다.

---

## 설계에 주는 함의 (사실에서 바로 나오는 것만)

- 검사기를 다시 쓰거나 포팅할 필요가 없다. Pyodide 314.0.8 이 goethe.py 를 그대로 돌리고 출력이 바이트까지 같다. CLI 를 `sys.argv` + `runpy` 로 부르면 저장소의 goethe.py 를 한 벌만 유지할 수 있다.
- 비용은 첫 방문 약 6.2 MB 다운로드와 약 1초의 초기화다 (캐시가 빈 상태의 시간은 미확인). 예시 크기의 검사 한 번은 0.1~1초라 편집할 때마다 다시 돌릴 수 있는 범위다. `test` 가 가장 길다(약 1초).
- 정적 호스팅만으로 된다. 교차 출처 격리 없이도 중단은 워커 재생성(약 1초, 파일 재기록 필요)으로 가능하다.
- 검사기 출력은 줄 위치가 없는 텍스트라, 편집기 안 밑줄 표시를 하려면 위치 정보를 얻는 방법이 따로 필요하다 (goethe.py:415, 459, 501).
- Goethe 의 표는 GFM 표가 아니어서(구분 행 없음, 행마다 칸 수 다름) 기존 Markdown 표 확장을 그대로 쓸 수 있는지 미확인이다. 칸 안 공백은 의미가 없으므로(goethe.py:502) 자동 정렬 자체는 명세의 뜻을 바꾸지 않는다.
- 공유 링크는 예시 규모에서 2,000~4,000자로 URL 해시에 들어간다.
- 측정하지 못한 것: 캐시 없는 첫 로드 시간, 모바일 기기에서의 동작과 메모리, 같은 파이썬 버전끼리의 속도 배율, RustPython 호환성.