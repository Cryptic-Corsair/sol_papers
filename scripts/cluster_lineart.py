"""Cluster header/footer line art hits by position to see what they are."""
import json
from collections import Counter, defaultdict
from pathlib import Path

report = json.loads(Path("/home/z/my-project/work/pmt_scan.json").read_text())

for name, data in report.items():
    tops = [h for h in data["hits"] if h["kind"] == "lineart" and h["page_area"] == "top"]
    bottoms = [h for h in data["hits"] if h["kind"] == "lineart" and h["page_area"] == "bottom"]
    print(f"\n=== {name}  pages={data['pages']} top_lineart={len(tops)} bottom_lineart={len(bottoms)}")

    for label, group in (("TOP", tops), ("BOTTOM", bottoms)):
        # Cluster by rounded bbox (2pt grid).
        clusters = Counter()
        xs, ys = defaultdict(list), defaultdict(list)
        for h in group:
            x0, y0, x1, y1 = h["bbox"]
            key = (round(x0 / 2) * 2, round(y0 / 2) * 2, round(x1 / 2) * 2, round(y1 / 2) * 2)
            clusters[key] += 1
            xs[key].append(h)
        # Print the 6 biggest clusters for this strip.
        biggest = clusters.most_common(6)
        pages_with = len({h["page"] for h in group})
        print(f"  {label}: pages touched={pages_with}, unique bbox clusters={len(clusters)}")
        for key, cnt in biggest:
            sample = xs[key][0]
            print(f"    bbox~{key} count={cnt} items={sample['items']} fill={sample['fill']} stroke={sample['stroke']}")
