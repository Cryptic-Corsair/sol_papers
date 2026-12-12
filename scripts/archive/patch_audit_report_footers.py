#!/usr/bin/env python3
"""Post-process the audit report docx: patch footer PAGE fields with explicit
format switches (ROMAN for front matter, arabic for body) and strip empty
<w:pgNumType/> elements (WPS compatibility)."""
import re
import shutil
import sys
import zipfile

SRC = "/home/z/my-project/download/WPH11-solved-papers-audit-2022-2021.docx"
TMP = SRC + ".tmp"

with zipfile.ZipFile(SRC) as zin:
    names = zin.namelist()
    data = {n: zin.read(n) for n in names}

docxml = data["word/document.xml"].decode("utf-8")

# 1. remove empty pgNumType emitted for the cover section
removed = len(re.findall(r"<w:pgNumType/>", docxml))
docxml = docxml.replace("<w:pgNumType/>", "")
print("removed empty pgNumType:", removed)

# 1b. remove the duplicate TOC entry that add_toc_placeholders.py leaves inside
# the field-begin paragraph (entry text + empty PAGEREF right after 'separate');
# the real cached entries are the plain TOC paragraphs further down.
toc_fix, n_toc = re.subn(
    r'(<w:r><w:fldChar w:fldCharType="separate"/></w:r>)<w:hyperlink[^>]*>.*?</w:hyperlink>(</w:p>)',
    r"\1\2",
    docxml, count=1, flags=re.S,
)
print("removed in-field duplicate TOC entry:", n_toc)
docxml = toc_fix
data["word/document.xml"] = docxml.encode("utf-8")

# 2. map footerReference rIds (document order) to footer files
rels = data["word/_rels/document.xml.rels"].decode("utf-8")
rid_to_target = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
footer_rids = re.findall(r'<w:footerReference[^>]*r:id="([^"]+)"', docxml)
print("footerReference order:", footer_rids, "->", [rid_to_target.get(r) for r in footer_rids])

# The front matter (TOC) section has no footer; the only footer belongs to the
# body. If a second footer ever appears, the first one is front matter (ROMAN).
formats = (["ROMAN"] * (len(footer_rids) - 1)) + ["arabic"]

if not footer_rids:
    print("ERROR: no footer references found")
    sys.exit(1)


def patch_footer(fname, fmt):
    key = "word/" + fname
    xml = data[key].decode("utf-8")
    new_xml, n = re.subn(
        r"(<w:instrText[^>]*>)\s*PAGE\s*(</w:instrText>)",
        r"\1 PAGE \\* " + fmt + r" \\* MERGEFORMAT \2",
        xml,
    )
    data[key] = new_xml.encode("utf-8")
    print(f"patched {key} with \\* {fmt} ({n} field(s))")


for rid, fmt in zip(footer_rids, formats):
    target = rid_to_target.get(rid, "")
    if "footer" in target:
        patch_footer(target, fmt)

with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED) as zout:
    for n in names:
        zout.writestr(n, data[n])
shutil.move(TMP, SRC)
print("done:", SRC)
