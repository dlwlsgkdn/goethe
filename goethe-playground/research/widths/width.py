import unicodedata, sys, re, os
# 저장소로 옮기며 고침: 원래는 'proto/demo_output.txt' (goethe-lang/prototype 의 사본)를 읽었다.
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.environ.get('GOETHE_DIR') or os.path.join(HERE, '..', '..', '..', 'goethe-lang', 'prototype'))
def w(s):
    n = 0
    for ch in s:
        ea = unicodedata.east_asian_width(ch)
        n += 2 if ea in ('W', 'F') else 1
    return n
lines = open(os.path.join(P, 'demo_output.txt'), encoding='utf-8').read().split('\n')
# split into blocks by the run_demo header
blocks = []
cur = None
i = 0
while i < len(lines):
    if lines[i].startswith('═') and i + 3 < len(lines) and lines[i+3].startswith('═'):
        cur = {'title': lines[i+1], 'cmd': lines[i+2], 'lines': []}
        blocks.append(cur)
        i += 4
        continue
    if cur is not None:
        cur['lines'].append(lines[i])
    i += 1
for b in blocks:
    ls = [l for l in b['lines'] if not l.startswith('(종료 코드')]
    while ls and ls[-1] == '':
        ls.pop()
    ws = [w(l) for l in ls]
    def over(c):
        return sum(1 for x in ws if x > c)
    def wrapped(c):
        import math
        return sum(max(1, math.ceil(x / c)) for x in ws)
    print(b['cmd'])
    print('   lines=%d max=%d  >87col(612px):%d  >114col(800px):%d  >51col(358px):%d  >38col(270px 방주):%d' % (len(ls), max(ws), over(87), over(114), over(51), over(38)))
    print('   wrapped line count at 87col: %d, at 51col: %d' % (wrapped(87), wrapped(51)))
