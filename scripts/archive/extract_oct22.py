import fitz

qp = fitz.open("/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf")
ms = fitz.open("/home/z/my-project/work/sources/wph11-2022-oct-ms.pdf")

with open("/home/z/my-project/work/sources/qp_oct22_full.txt", "w") as f:
    for i, page in enumerate(qp):
        f.write(f"\n===== QP PAGE {i+1} =====\n")
        f.write(page.get_text())

with open("/home/z/my-project/work/sources/ms_oct22_full.txt", "w") as f:
    for i, page in enumerate(ms):
        f.write(f"\n===== MS PAGE {i+1} =====\n")
        f.write(page.get_text())

print("done", qp.page_count, ms.page_count)
