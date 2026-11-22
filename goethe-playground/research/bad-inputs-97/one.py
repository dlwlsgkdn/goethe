# -*- coding: utf-8 -*-
import sys, os, json, io, contextlib
sys.dont_write_bytecode = True
g, d = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
sys.path.insert(0, g)
os.chdir(d)
import goethe
out = {}
stray = io.StringIO()
try:
    with contextlib.redirect_stdout(stray), contextlib.redirect_stderr(io.StringIO()):
        res = goethe.run(args)
        text = goethe.render(res)
    out = {"exit": res.get("exit"), "error": res.get("error"), "text": text, "stray": stray.getvalue(), "leak": None}
except BaseException as e:
    out = {"leak": "%s: %s" % (type(e).__name__, e)}
sys.stdout.write(json.dumps(out, ensure_ascii=False))
