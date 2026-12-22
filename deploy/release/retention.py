"""Propose retention buckets without deleting any backups."""

import os
import sys
from datetime import datetime
from pathlib import Path

limits = [
    int(os.getenv(name, default))
    for name, default in zip(("DAILY", "WEEKLY", "MONTHLY"), ("14", "8", "6"), strict=True)
]
if min(limits) < 1:
    raise ValueError("Keep at least one generation in every bucket")
seen = [set(), set(), set()]
for folder in sorted(Path(sys.argv[1]).glob("????????T??????Z"), reverse=True):
    if not (folder / "SHA256SUMS").is_file():
        continue
    stamp = datetime.strptime(folder.name, "%Y%m%dT%H%M%SZ")
    keep = False
    for limit, bucket, key in zip(
        limits,
        seen,
        (stamp.date(), stamp.isocalendar()[:2], (stamp.year, stamp.month)),
        strict=True,
    ):
        if len(bucket) < limit and key not in bucket:
            bucket.add(key)
            keep = True
    print(folder.name, "keep" if keep else "review")
