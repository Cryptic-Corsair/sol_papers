"""Extract embedded images from the June 2015 MS (drawing answers) and
render the relevant MS pages for inspection."""
import fitz

MS = '/home/z/my-project/work/sources/wph02-2015-june-ms.pdf'
doc = fitz.open(MS)
print('pages:', len(doc))
for pno in range(len(doc)):
    page = doc[pno]
    imgs = page.get_images(full=True)
    if imgs:
        print(f'--- page {pno+1}: {len(imgs)} images')
        for k, im in enumerate(imgs):
            xref = im[0]
            pix = fitz.Pixmap(doc, xref)
            print(f'  img{k} xref={xref} {pix.width}x{pix.height} n={pix.n}')
            if pix.n > 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            out = f'/home/z/my-project/work/june2015/ms_p{pno+1}_img{k}.png'
            pix.save(out)
            print('   saved', out)
# also render pages 6, 10, 11 at high dpi for visual reference
for pno in (5, 9, 10):
    page = doc[pno]
    pix = page.get_pixmap(dpi=150)
    out = f'/home/z/my-project/work/june2015/ms_render_p{pno+1}.png'
    pix.save(out)
    print('rendered', out, pix.width, pix.height)
