# 실험용 정적 서버. --coi 를 주면 교차 출처 격리 헤더(COOP/COEP)를 붙인다. 127.0.0.1 에만 묶는다.
# 저장소로 옮기며 고침: 원래는 이 폴더의 부모(스크래치패드의 goethe-lang/prototype 사본)를 통째로 서빙했다.
# 이제는 /<이 폴더 이름>/ 아래는 이 폴더에서, 나머지(exp.html 이 "../goethe.py" 로 읽는 파일)는
# 환경 변수 GOETHE_DIR 이 가리키는 폴더, 없으면 저장소의 goethe-lang/prototype 에서 읽는다. 쓰지는 않는다.
# 쓰는 법: python3 serve.py 8000 [--coi]  →  http://127.0.0.1:8000/browser-exp/exp.html
import http.server, sys, os, functools, posixpath, urllib.parse
coi = "--coi" in sys.argv
port = int(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
name = os.path.basename(here)
work = os.path.abspath(os.environ.get("GOETHE_DIR") or os.path.join(here, "..", "..", "..", "goethe-lang", "prototype"))
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{".mjs": "text/javascript", ".goethe": "text/plain; charset=utf-8", ".world": "text/plain; charset=utf-8", ".jsonl": "text/plain; charset=utf-8", ".py": "text/plain; charset=utf-8"})
    def translate_path(self, path):
        p = posixpath.normpath(urllib.parse.unquote(urllib.parse.urlsplit(path).path))
        if p.startswith("/" + name + "/"):
            self.directory = os.path.dirname(here)
        else:
            self.directory = work
        return super().translate_path(p)
    def end_headers(self):
        if coi:
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=work)).serve_forever()
