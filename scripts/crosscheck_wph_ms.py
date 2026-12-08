"""Cross-check every downloaded mark scheme against its frozen question
paper: both documents list 'Total for Question N' for every question, so
the two sets of question numbers must be identical for the pairing to be
right (same paper, same question structure)."""
import re
import subprocess
import sys

PAIRS = [
    ("wph11-2023-oct", "public/qp/wph11-2023-oct-qp.pdf"),
    ("wph11-2023-june", "public/qp/wph11-2023-june-qp.pdf"),
    ("wph11-2022-jan", "public/qp/wph11-2022-jan-qp.pdf"),
    ("wph11-2020-june", "public/qp/wph11-2020-june-qp.pdf"),
    ("wph11-2020-jan", "public/qp/wph11-2020-jan-qp.pdf"),
    ("wph12-2021-jun", "public/qp/wph12-2021-jun-qp.pdf"),
    ("wph12-2021-jan", "public/qp/wph12-2021-jan-qp.pdf"),
    ("wph12-2020-june", "public/qp/wph12-2020-june-qp.pdf"),
    ("wph12-2020-jan", "public/qp/wph12-2020-jan-qp.pdf"),
]


def text(path):
    return subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True).stdout


def qnums(blob):
    return sorted(int(n) for n in re.findall(r"Total for Question (\d+)", blob))


bad = 0
for key, qp in PAIRS:
    qp_q = qnums(text(qp))
    ms_q = qnums(text(f"work/ms-archive/{key}.pdf"))
    same = qp_q == ms_q and qp_q
    tag = "MATCH" if same else "MISMATCH"
    if not same:
        bad += 1
    print(f"[{tag}] {key}: QP {qp_q}")
    print(f"        {'':7}MS {ms_q}")
sys.exit(1 if bad else 0)
