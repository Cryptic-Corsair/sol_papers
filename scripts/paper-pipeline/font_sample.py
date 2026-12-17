"""Render Caveat ink samples at candidate sizes to match the user's screenshot."""
import fitz

F400 = '/home/z/my-project/scripts/paper-pipeline/fonts/caveat-400.ttf'
F600 = '/home/z/my-project/scripts/paper-pipeline/fonts/caveat-600.ttf'

doc = fitz.open()
page = doc.new_page(width=595, height=842)

f4 = fitz.Font(fontfile=F400)
f6 = fitz.Font(fontfile=F600)

lines = [
    ('Caveat 400 @15', 15, f4, 60),
    ('Resolve: u = 37 sin 53\u00b0 = 29.5 m s\u207b\u00b9', 15, f4, 90),
    ('W = 9.1 \u00d7 10\u207b\u00b4 kg \u00d7 9.81 N kg\u207b\u00b9 = 8.9 \u00d7 10\u207b\u00b3 N', 15, f4, 120),
    ('h = \u00bd g t\u00b2 = 0.0338 m = 3.4 cm', 15, f4, 150),
    ('Caveat 600 @15', 15, f6, 185),
    ('Resolve: u = 37 sin 53\u00b0 = 29.5 m s\u207b\u00b9', 15, f6, 215),
    ('Caveat 400 @17', 17, f4, 250),
    ('Resolve: u = 37 sin 53\u00b0 = 29.5 m s\u207b\u00b9', 17, f4, 282),
    ('The centre of gravity is the single point at which the whole weight', 17, f4, 314),
    ('Caveat 600 @17', 17, f6, 350),
    ('The centre of gravity is the single point at which the whole weight', 17, f6, 382),
]
INK = (0.078, 0.161, 0.522)
for label, size, f, y in lines:
    fnt = 'cav4' if f is f4 else 'cav6'
    ff = F400 if f is f4 else F600
    page.insert_text((45, y), label, fontsize=8, fontname='helv', color=(0.4, 0.4, 0.4))
    page.insert_text((45, y + 16), 'handwriting sample goes here', fontsize=size,
                     fontname=fnt, fontfile=ff, color=INK)

page.insert_text((45, 430), 'sub/sup test @17 with sup 10.5', fontsize=8, fontname='helv', color=(0.4, 0.4, 0.4))
page.insert_text((45, 452), 'D = 8.9 \u00d7 10', fontsize=17, fontname='cav4', fontfile=F400, color=INK)
w = f4.text_length('D = 8.9 \u00d7 10', 17)
page.insert_text((45 + w, 452 - 5.5), '\u22123', fontsize=10.5, fontname='cav4', fontfile=F400, color=INK)
w2 = w + f4.text_length('\u22123', 10.5)
page.insert_text((45 + w2, 452), ' \u2212 1.1 \u00d7 10', fontsize=17, fontname='cav4', fontfile=F400, color=INK)
w3 = w2 + f4.text_length(' \u2212 1.1 \u00d7 10', 17)
page.insert_text((45 + w3, 452 - 5.5), '\u22123', fontsize=10.5, fontname='cav4', fontfile=F400, color=INK)
w4 = w3 + f4.text_length('\u22123', 10.5)
page.insert_text((45 + w4, 452), ' = 7.8 \u00d7 10', fontsize=17, fontname='cav4', fontfile=F400, color=INK)
w5 = w4 + f4.text_length(' = 7.8 \u00d7 10', 17)
page.insert_text((45 + w5, 452 - 5.5), '\u22123', fontsize=10.5, fontname='cav4', fontfile=F400, color=INK)
page.insert_text((45 + w5 + f4.text_length('\u22123', 10.5), 452), ' N', fontsize=17, fontname='cav4', fontfile=F400, color=INK)

# glyph coverage check on the characters the paper needs
needed = set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
             ' \u00d7\u2212\u00f7=\u2248\u00bd\u03c0\u03b7\u03c1\u03c3\u03b5\u0394\u221a\u00b0\u221d()[]{}.,'
             '\u207b\u00b9\u00b2\u00b3\u2074\u2192\u2032\u2019\u2013\u00f7\u0394\u03c6\u03c9\u2264\u2265%+*/\u00a0')
missing = [ch for ch in needed if not f4.has_glyph(ord(ch))]
print('missing glyphs in Caveat 400:', missing)

doc.subset_fonts()
doc.save('/tmp/render/font_sample.pdf')
print('saved')
