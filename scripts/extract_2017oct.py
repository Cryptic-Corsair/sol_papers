"""Extract full text of the October 2017 WPH01 QP and MS for study."""
import fitz

for src, out in [
    ('/home/z/my-project/work/sources/wph01-2017-oct-qp.pdf',
     '/home/z/my-project/work/sources/qp_2017oct.txt'),
    ('/home/z/my-project/work/sources/wph01-2017-oct-ms.pdf',
     '/home/z/my-project/work/sources/ms_2017oct.txt'),
]:
    doc = fitz.open(src)
    with open(out, 'w', encoding='utf-8') as f:
        for i, p in enumerate(doc):
            f.write(f'\n===== PAGE {i+1} ({len(doc)} total) =====\n')
            f.write(p.get_text())
    print(out, len(doc), 'pages')
