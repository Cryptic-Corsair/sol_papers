import fitz

for tag, src in [
    ('qp-2014june', '/home/z/my-project/work/sources/wph01-2014-june-qp.pdf'),
    ('ms-2014june', '/home/z/my-project/work/sources/wph01-2014-june-ms.pdf'),
]:
    doc = fitz.open(src)
    out = []
    for i, pg in enumerate(doc):
        out.append(f'\n===== PAGE {i+1} =====\n')
        out.append(pg.get_text())
    with open(f'/home/z/my-project/work/{tag}.txt', 'w') as f:
        f.write(''.join(out))
    print(tag, 'pages:', len(doc))
