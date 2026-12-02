#!/usr/bin/env python3
"""Audit tracked repo size per top-level directory."""
import subprocess
from collections import defaultdict

files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0")
sizes = subprocess.run(
    ["git", "ls-files", "-z"],
    capture_output=True, text=True,
).stdout.split("\0")

# Use os.path.getsize on tracked files that exist in the working tree
import os
per_dir = defaultdict(int)
per_dir_n = defaultdict(int)
big = []
for f in files:
    if not f:
        continue
    if os.path.exists(f):
        s = os.path.getsize(f)
    else:
        continue
    top = f.split("/")[0] if "/" in f else "(root)"
    per_dir[top] += s
    per_dir_n[top] += 1
    big.append((s, f))

def h(n):
    for u in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}TB"

print("=== Tracked size per top-level dir ===")
for d, s in sorted(per_dir.items(), key=lambda kv: -kv[1]):
    print(f"{h(s):>10}  {per_dir_n[d]:>5} files  {d}")
total = sum(per_dir.values())
print(f"{h(total):>10}  TOTAL tracked (working-tree bytes)")

print("\n=== 20 biggest tracked files ===")
for s, f in sorted(big, reverse=True)[:20]:
    print(f"{h(s):>10}  {f}")
