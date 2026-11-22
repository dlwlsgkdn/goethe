import struct, sys
def tables(data, off):
    num = struct.unpack('>H', data[off+4:off+6])[0]
    t = {}
    for i in range(num):
        tag, cs, o, l = struct.unpack('>4sIII', data[off+12+16*i: off+28+16*i])
        t[tag.decode()] = (o, l)
    return t
def cmap_lookup(data, t, cps):
    o, l = t['cmap']
    n = struct.unpack('>H', data[o+2:o+4])[0]
    subs = []
    for i in range(n):
        pid, eid, so = struct.unpack('>HHI', data[o+4+8*i:o+12+8*i])
        fmt = struct.unpack('>H', data[o+so:o+so+2])[0]
        subs.append((fmt, pid, eid, o+so))
    out = {}
    subs.sort(key=lambda s: -s[0])
    for fmt, pid, eid, so in subs:
        if fmt == 12:
            ng = struct.unpack('>I', data[so+12:so+16])[0]
            for i in range(ng):
                s, e, g = struct.unpack('>III', data[so+16+12*i: so+28+12*i])
                for cp in cps:
                    if s <= cp <= e and cp not in out:
                        out[cp] = g + cp - s
            if out: return out
        if fmt == 4:
            segx2 = struct.unpack('>H', data[so+6:so+8])[0]
            sc = segx2 // 2
            ends = struct.unpack('>%dH' % sc, data[so+14: so+14+segx2])
            starts = struct.unpack('>%dH' % sc, data[so+16+segx2: so+16+2*segx2])
            deltas = struct.unpack('>%dh' % sc, data[so+16+2*segx2: so+16+3*segx2])
            ro_off = so+16+3*segx2
            ros = struct.unpack('>%dH' % sc, data[ro_off: ro_off+segx2])
            for cp in cps:
                if cp in out or cp > 0xFFFF: continue
                for i in range(sc):
                    if starts[i] <= cp <= ends[i]:
                        if ros[i] == 0:
                            out[cp] = (cp + deltas[i]) & 0xFFFF
                        else:
                            p = ro_off + 2*i + ros[i] + 2*(cp - starts[i])
                            g = struct.unpack('>H', data[p:p+2])[0]
                            out[cp] = (g + deltas[i]) & 0xFFFF if g else 0
                        break
            if out: return out
    return out
def report(path, chars):
    data = open(path, 'rb').read()
    offs = [0]
    if data[:4] == b'ttcf':
        n = struct.unpack('>I', data[8:12])[0]
        offs = struct.unpack('>%dI' % n, data[12:12+4*n])
    off = offs[0]
    t = tables(data, off)
    upem = struct.unpack('>H', data[t['head'][0]+18: t['head'][0]+20])[0]
    nh = struct.unpack('>H', data[t['hhea'][0]+34: t['hhea'][0]+36])[0]
    hm = t['hmtx'][0]
    g = cmap_lookup(data, t, [ord(c) for c in chars])
    res = []
    for c in chars:
        gid = g.get(ord(c), 0)
        if gid == 0:
            res.append('%s:없음' % c); continue
        idx = min(gid, nh-1)
        aw = struct.unpack('>H', data[hm+4*idx: hm+4*idx+2])[0]
        res.append('%s:%.3fem' % (c, aw/upem))
    print(path.split('/')[-1], 'upem', upem, ' '.join(res))
for p in ['/System/Library/Fonts/Menlo.ttc', '/System/Library/Fonts/Courier.ttc', '/System/Library/Fonts/SFNSMono.ttf', '/System/Library/Fonts/AppleSDGothicNeo.ttc']:
    try:
        report(p, 'aM|가행→⇒═')
    except Exception as e:
        print(p, 'ERR', repr(e))
