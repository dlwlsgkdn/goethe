import subprocess, os, shutil, unicodedata, re, sys, tempfile
# 저장소로 옮기며 고침: 원래는 P = os.path.abspath('proto') (goethe-lang/prototype 의 사본), 작업 폴더는 mkdtemp(dir='.').
# 이제는 GOETHE_DIR, 없으면 저장소의 goethe-lang/prototype 에서 읽고 작업 폴더는 시스템 임시 폴더에 만든다.
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.environ.get('GOETHE_DIR') or os.path.join(HERE, '..', '..', '..', 'goethe-lang', 'prototype'))
def w(s):
    return sum(2 if unicodedata.east_asian_width(c) in ('W','F') else 1 for c in s)
def run(files, argv):
    d = tempfile.mkdtemp(prefix='goethe-msgs-')
    for n in ['goethe.py','commerce.goethe','small.world','place_order.goethe','place_order_v2.goethe','place_order_missing_row.goethe','order_service.py','order_service_buggy.py','log_ok.jsonl','log_late.jsonl']:
        shutil.copy(os.path.join(P,n), d)
    for n, t in files.items():
        open(os.path.join(d,n),'w',encoding='utf-8').write(t)
    r = subprocess.run([sys.executable,'-B','goethe.py']+argv, cwd=d, capture_output=True, text=True)
    shutil.rmtree(d)
    return r.returncode, r.stdout, r.stderr
src = open(os.path.join(P,'place_order.goethe'),encoding='utf-8').read()
voc = open(os.path.join(P,'commerce.goethe'),encoding='utf-8').read()
wld = open(os.path.join(P,'small.world'),encoding='utf-8').read()
def drop(src, n):
    return '\n'.join(l for l in src.split('\n') if not l.startswith('  | %s ' % n)) 
cases = {
 'ex2 (7행 삭제)': ({'x.goethe': drop(src,'7')}, ['check','x.goethe']),
 'scene1 (11행 삭제)': ({'x.goethe': drop(src,'11')}, ['check','x.goethe']),
 'ex3 (at least→more than)': ({'commerce.goethe': voc.replace('at least line.quantity','more than line.quantity')}, ['check','place_order.goethe']),
 'ex6 (proved) audit': ({'place_order.goethe': src.replace('given Inventory.I2\n      requires checked','given Inventory.I2\n      requires proved')}, ['audit','place_order.goethe']),
 'ex7 ignored': ({'x.goethe': src.replace('| 11 | Cancelled       | PaymentApproved                                  | always                   | Cancelled       | RefundRequested                          |','| 11 | Cancelled       | PaymentApproved                                  | ignored |')}, ['check','x.goethe']),
 'ex7 impossible A1': ({'x.goethe': src.replace('| 11 | Cancelled       | PaymentApproved                                  | always                   | Cancelled       | RefundRequested                          |','| 11 | Cancelled       | PaymentApproved                                  | impossible since A1 |')}, ['check','x.goethe']),
 'ex10 guard pair': ({'x.goethe': src.replace('| not all_lines_fit(order) |','| all_lines_fit(order)     |')}, ['check','x.goethe']),
 'ex12 A1 at most 2': ({'x.goethe': src.replace('only after PaymentRequested, at most 1 in total\n      if broken: drop, emit Alert\n      requires monitored','only after PaymentRequested, at most 2 in total\n      if broken: drop, emit Alert\n      requires monitored')}, ['check','x.goethe']),
 'ex13 L1 narrowed': ({'x.goethe': src.replace('order.state is one of Paid, Cancelled','order.state is one of Paid')}, ['check','x.goethe']),
 'monitor late': ({}, ['monitor','place_order.goethe','log_late.jsonl']),
 'diff v2': ({}, ['diff','place_order.goethe','place_order_v2.goethe']),
}
labels = ('오류','충돌','발견','약화','미달','주의','참고','변경','강화')
allmsgs = []
for name,(files,argv) in cases.items():
    rc,out,err = run(files, argv)
    print('==', name, 'exit', rc, ('STDERR: '+err.strip().split('\n')[-1]) if err.strip() else '')
    ls = out.split('\n')
    for i,l in enumerate(ls):
        s = l.strip()
        if s.startswith(labels) or s.startswith('시나리오') or '미달' in s:
            allmsgs.append((name, s))
            print('   %3d  %s' % (w(s), s[:150]))
ws = [w(s) for _,s in allmsgs]
print('TOTAL lines', len(ws), ' <=38col:', sum(1 for x in ws if x<=38), ' <=76col (two lines):', sum(1 for x in ws if x<=76), ' max', max(ws))
