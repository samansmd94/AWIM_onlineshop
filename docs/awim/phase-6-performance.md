# Phase 6 local performance verification

POSTGRES_DB=gj_phase6_perf uv run --locked pytest -qs -c pyproject.toml scripts/verification/phase6_performance.py --tb=short

Isolated PostgreSQL 17 on the development Mac, Django test client, temporary media. Eight roots, 80% simple and 20% three-option products, one to three image records per parent pointing to one fixture. No network image delivery measured. Single client, one warm-up then five requests per case. Cells give median SQL count / median milliseconds / nearest-rank p95 milliseconds (the maximum of five, too few for capacity planning). Peak process RSS includes fixture construction. Synthetic sales and payment traffic were not generated. No production latency or throughput guarantee.

| Operation | 100 | 1,000 | 10,000 |
|---|---|---|---|
| home | 3 / 3.54 / 3.74 | 3 / 3.46 / 3.56 | 3 / 3.49 / 3.64 |
| department | 10 / 20.79 / 22.04 | 10 / 22.49 / 24.26 | 10 / 42.66 / 89.89 |
| search | 9 / 49.81 / 52.06 | 9 / 86.91 / 90.31 | 9 / 545.09 / 546.4 |
| combined | 9 / 29.67 / 31.88 | 9 / 45.09 / 47.99 | 9 / 221.82 / 228.0 |
| detail | 18 / 31.07 / 33.44 | 18 / 32.31 / 37.26 | 19 / 39.66 / 43.61 |
| quick | 10 / 12.35 / 12.55 | 10 / 12.94 / 23.79 | 10 / 13.06 / 13.25 |
| admin | 10 / 40.88 / 69.19 | 10 / 36.52 / 80.53 | 10 / 40.66 / 42.24 |
| edit | 31 / 43.06 / 58.87 | 29 / 36.08 / 39.74 | 29 / 38.85 / 95.91 |
| inventory | 7 / 15.09 / 15.13 | 7 / 17.23 / 24.98 | 7 / 25.76 / 27.0 |
| dashboard | 15 / 11.28 / 12.87 | 15 / 13.88 / 13.91 | 15 / 54.7 / 70.11 |
| readiness | 9 / 3.5 / 3.65 | 9 / 3.46 / 3.51 | 9 / 5.29 / 5.39 |
| csv20 | 9 / 6.37 / 6.57 | 9 / 6.54 / 6.66 | 9 / 11.57 / 12.87 |
| export100 | 5 / 13.65 / 14.48 | 5 / 13.44 / 16.65 | 5 / 17.9 / 20.39 |
| bulk20 | 453 / 125.46 / 178.86 | 453 / 124.4 / 128.35 | 453 / 125.22 / 127.81 |

RSS 100 167329792 bytes

RSS 1000 167542784 bytes

RSS 10000 182648832 bytes

First run passed in 17.83s with one query logger overflow. Its final batch count was invalid. Cleared the test query buffer between samples and repeated, 1 passed in 15.89s without the warning. Inventory previously rendered a selector with every product, 176.92 ms median at 10k. Now uses category and exact product ID or SKU search. Unsorted results use EXISTS instead of selecting a price subquery on every product. Broad search matched every product and still costs 545 ms at 10k. Combined price ordering uses effective discounts and available inventory. Avoid broad interactive searches at larger scales until production measurements justify indexing changes. The older stage3 benchmark has a different distribution and is not a controlled comparison.

CSV dry run validates 20 existing simple items, export fetches 100 parents, bulk execution changes 20 prices and stocks and rolls back after each measurement. Prefetching and reservation annotations bound repeated reads. Execution deliberately retains per-item service locks, validation, savepoints and audit writes. Batches approaching the 500 row limit need separate timeout measurement. The benchmark excludes browser delivery, external integrations and contention. Concurrency is tested separately.
