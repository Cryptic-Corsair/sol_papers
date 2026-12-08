"""Freeze the nine verified new-spec mark schemes into public/ms and
append their entries to ms.lock.json. The nine existing WPH02 entries are
copied through byte for byte — nothing about them is touched."""
import hashlib
import json
import shutil

PAIRS = [
    ("wph11-2023-oct", "wph11-2023-oct-ms.pdf"),
    ("wph11-2023-june", "wph11-2023-june-ms.pdf"),
    ("wph11-2022-jan", "wph11-2022-jan-ms.pdf"),
    ("wph11-2020-june", "wph11-2020-june-ms.pdf"),
    ("wph11-2020-jan", "wph11-2020-jan-ms.pdf"),
    ("wph12-2021-jun", "wph12-2021-jun-ms.pdf"),
    ("wph12-2021-jan", "wph12-2021-jan-ms.pdf"),
    ("wph12-2020-june", "wph12-2020-june-ms.pdf"),
    ("wph12-2020-jan", "wph12-2020-jan-ms.pdf"),
]

lock = json.load(open("ms.lock.json"))
old = {p["file"]: p for p in lock["papers"]}
assert len(old) == 9, f"expected 9 frozen entries, found {len(old)}"

for key, fname in PAIRS:
    shutil.copyfile(f"work/ms-archive/{key}.pdf", f"public/ms/{fname}")
    data = open(f"public/ms/{fname}", "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    if fname in old:
        raise SystemExit(f"{fname} already locked — refusing to overwrite")
    old[fname] = {"file": fname, "sha256": digest, "bytes": len(data)}
    print(f"froze {fname}: {len(data)} bytes {digest[:12]}")

lock["papers"] = [old[p["file"]] for p in lock["papers"]] + [old[f] for _, f in PAIRS]
with open("ms.lock.json", "w") as fh:
    json.dump(lock, fh, indent=2)
    fh.write("\n")
print(f"ms.lock.json now pins {len(lock['papers'])} files")
