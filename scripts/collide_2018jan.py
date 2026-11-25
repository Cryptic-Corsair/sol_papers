import fitz
doc = fitz.open('/home/z/my-project/download/wph01-2018-jan-solved.pdf')
INKFONTS = ('LXGWWenKai-Medium', 'LXGWWenKai-Regular')
def spans(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        if b['type'] != 0: continue
        for l in b['lines']:
            for s in l['spans']:
                out.append(s)
    return out
issues = 0
inkcount = 0
for pno in range(1, doc.page_count - 1):
    inkspans = [s for s in spans(pno) if s['font'] in INKFONTS]
    inkcount += len(inkspans)
    printspans = [s for s in spans(pno)
                  if s['font'] not in INKFONTS and set(s['text'].strip()) != {'.'}]
    for a in inkspans:
        ra = fitz.Rect(a['bbox'])
        if ra.x1 > 553 or ra.y1 > 796 or ra.x0 < 30:
            print(f'p{pno+1} ink out of bounds: {a["text"][:40]!r} bbox={ra}')
            issues += 1
        for b in printspans:
            rb = fitz.Rect(b['bbox'])
            inter = ra & rb
            if not inter.is_empty and inter.width > 2 and inter.height > 3:
                print(f'p{pno+1} OVERLAP ink {a["text"][:36]!r} vs print {b["text"][:36]!r} at {inter}')
                issues += 1
print('total ink spans:', inkcount)
print('collision/bounds issues:', issues)
