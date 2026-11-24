import fitz

for name in ["wph11-2022-oct-qp.pdf", "wph11-2022-oct-ms.pdf"]:
    path = f"/home/z/my-project/work/sources/{name}"
    doc = fitz.open(path)
    print(f"=== {name}: {doc.page_count} pages, page size {doc[0].rect} ===")
    # Print first page text to confirm identity
    print(doc[0].get_text()[:400])
    print("---")
