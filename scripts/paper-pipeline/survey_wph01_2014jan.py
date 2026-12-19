"""Survey WPH01 January 2014 QP geometry: dotted rows, MCQ boxes, labels."""
import fitz

SRC = "/home/z/my-project/work/sources/wph01-2014-jan-qp.pdf"


def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count(".") / len(t) > 0.8


def main():
    doc = fitz.open(SRC)
    for pno, page in enumerate(doc):
        rows = {}
        labels = []
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                for sp in ln["spans"]:
                    if is_dots(sp["text"]):
                        y = round(sp["origin"][1], 2)
                        rows.setdefault(y, []).append(
                            (round(sp["bbox"][0], 1), round(sp["bbox"][2], 1),
                             len(sp["text"].strip())))
                    elif sp["text"].strip():
                        labels.append((round(sp["bbox"][0], 1),
                                       round(sp["bbox"][1], 1),
                                       sp["text"].strip()[:60]))
        boxes = []
        for dr in page.get_drawings():
            r = dr["rect"]
            if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
                boxes.append((round(r.x0, 1), round(r.y0, 1)))
        print(f"--- PDF page {pno + 1} rows={len(rows)} boxes={boxes}")
        for y in sorted(rows):
            print(f"  row y={y} {rows[y]}")
        for lab in labels:
            print(f"  txt {lab}")


if __name__ == "__main__":
    main()
