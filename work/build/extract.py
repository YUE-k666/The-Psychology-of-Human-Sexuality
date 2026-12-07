import sys, fitz, re, glob, os
pdf = glob.glob('/home/lilipan/gsk/job/书籍/*.pdf')[0]
W = '/home/lilipan/gsk/job/书籍/中文版/work'
d = fitz.open(pdf)
starts = [26,46,71,97,123,148,174,196,226,252,271,293,313,336,357,383]
parts = {'ch00': (1, 25)}
for i in range(15): parts['ch%02d' % (i+1)] = (starts[i], starts[i+1]-1)
parts['ch16'] = (383, 391)  # glossary

def style(s):
    t = s['text']; f = s['font']
    core = t.strip()
    if not core or 'Dingbats' in f: return '• ' if 'Dingbats' in f else t
    m = '**' if ('Bold' in f) else ('*' if re.search(r'It$|Italic', f) else '')
    return t.replace(core, m + core + m) if m else t

def heading(s):
    f, z, c = s['font'], round(s['size'],1), s['color']
    if 'Myriad' not in f: return 0
    if z >= 12: return 2
    if f.startswith('MyriadPro-Semibold') and z == 10.0 and c == 1328797: return 3
    if f == 'MyriadPro-SemiboldIt' and z == 9.0: return 4
    return 0

def join(lines):
    out = ''
    for t in lines:
        t = t.strip()
        if out.endswith('-') and t[:1].islower(): out = out[:-1] + t
        else: out += (' ' if out else '') + t
    out = re.sub(r'\*\*(\s*)\*\*', r'\1', out)
    return re.sub(r'(?<![*])\*( )\*(?![*])', r'\1', out)

total = {}
refmode = False
for name, (a, b) in parts.items():
    out = []
    refmode = False
    for pno in range(a, b+1):
        pg = d[pno-1]
        items = []
        figs = [fitz.Rect(i['bbox']) for i in pg.get_image_info()]
        figs = [r for r in figs if r.width > 60 and r.height > 60 and pno > 25]
        blocks = pg.get_text('dict')['blocks']
        # vector diagrams drawn with Helvetica labels
        hv = [fitz.Rect(l['bbox']) for bl in blocks for l in bl.get('lines',[]) if any('Helvetica' in s['font'] for s in l['spans'])]
        if len(hv) > 3:
            u = fitz.Rect(hv[0])
            for r in hv[1:]: u |= r
            for dr in pg.get_drawings():
                r = dr['rect']
                if r.y0 > 62 and r.height > 3 and r.y1 > u.y0-60 and r.y0 < u.y1+60: u |= r
            figs.append(u + (-6,-6,6,6))
        for k, r in enumerate(sorted(figs, key=lambda r:(r.y0, r.x0))):
            r = r & pg.rect
            fn = 'p%03d_%d.jpg' % (pno, k+1)
            pg.get_pixmap(clip=r, dpi=170, colorspace=fitz.csRGB).save(W+'/images/'+fn)
            items.append((r.y0, r.x0, '![](images/%s){width=%d%%}' % (fn, min(100, max(30, round(r.width/500*100))))))
        for bl in blocks:
            lines = [l for l in bl.get('lines', []) if ''.join(s['text'] for s in l['spans']).strip()]
            if not lines: continue
            first = lines[0]['spans'][0]
            x0,y0,x1,y1 = bl['bbox']
            if y0 < 62 and pno > 25: continue          # running head
            if y0 > 705 and any('Third Edition' in s['text'] or '©' in s['text'] and 'Wiley' in s['text'] for l in lines for s in l['spans']): continue
            if any('Helvetica' in s['font'] for l in lines for s in l['spans']): continue
            base = min(l['bbox'][0] for l in lines)
            cur, lvl, box = [], 0, False
            ly = y0
            def flush():
                if cur:
                    t = join(cur)
                    if lvl: t = '#'*lvl + ' ' + t.replace('*','')
                    elif box: t = '> ' + t
                    items.append((ly, x0, t))
                cur.clear()
            for l in lines:
                s0 = l['spans'][0]
                h = heading(s0)
                bx = 'Myriad' in s0['font'] and round(s0['size'],1) == 9.5
                txt = ''.join(s['text'] if h else style(s) for s in l['spans'])
                new = (l['bbox'][0] < base + 5) if refmode else (l['bbox'][0] > base + 7)
                if h != lvl or bx != box or (not h and new):
                    flush(); ly = l['bbox'][1]
                lvl, box = h, bx
                cur.append(txt)
                if h == 2: refmode = txt.strip() == 'References'
            flush()
        items.sort(key=lambda i:(round(i[0]/4), i[1]))
        out.append('[[PDF p.%d]]' % pno)
        out += [i[2] for i in items]
        if pno >= 25: d[pno-1].get_pixmap(dpi=80, colorspace=fitz.csRGB).save(W+'/pages/p%03d.png' % pno)
    full = '\n\n'.join(out) + '\n'
    m = re.search(r'^## References\s*$', full, re.M)
    if m:
        rest = full[m.end():]
        n = re.search(r'^## (?!References)', rest, re.M)
        refs, tail = (rest[:n.start()], rest[n.start():]) if n else (rest, '')
        refs = re.sub(r'\[\[PDF p\.\d+\]\]\n\n|^## References\n\n', '', refs, flags=re.M).strip()
        open(W+'/src/%s.refs.md' % name, 'w').write(refs + '\n')
        full = full[:m.start()] + tail
    open(W+'/src/%s.md' % name, 'w').write(full)
    total[name] = len(full.split())
print(total, sum(total.values()), len(os.listdir(W+'/images')))
