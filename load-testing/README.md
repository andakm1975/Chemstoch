# ChemStoch HTTP load testing

RSF project No. 25-21-00741. Experiments: 5 December 2026.
Four local HTTP test series compare Docker Compose and a single-node Kubernetes
cluster (v1.36.1, one replica) before and after modification of SQLite access.
Both run on Docker Desktop 4.84.0, Engine 29.6.2, under Windows/WSL2.
This is not a cloud or multi-node scalability benchmark.

## Protocol

Each series contains 340 health requests (1, 10, 50, 100 maximum client threads)
and 184 simulation requests (1, 5, 10, 20, 100 threads; respectively 12, 12, 20,
40, 100 requests). A separate initial health probe is excluded from totals.
Each simulation uses the biodiesel model, constant 323 K, 100 min, eight scenarios
and default remaining API parameters. The closed-loop thread pool sends HTTP
requests to localhost; Kubernetes access uses kubectl port-forward. No browser
rendering or PSO optimization workload is included.
The script checks HTTP 200 and expected JSON keys; it does not compare
numerical trajectories or verify persisted records. Latencies are computed only
for successful requests; p95 uses the nearest-rank method. Throughput is
successful requests divided by total elapsed wall-clock time of the series
at the given load level.

## Results at 100 client threads

| Environment | Revision | Success / requests | Median (s) | p95 (s) | Successful requests/s |
|---|---|---:|---:|---:|---:|
| Docker | before | 97/100 | 17.937 | 23.524 | 4.104 |
| Docker | after | 100/100 | 24.758 | 28.499 | 3.486 |
| Kubernetes | before | 98/100 | 17.839 | 25.293 | 3.843 |
| Kubernetes | after | 100/100 | 21.292 | 25.099 | 3.966 |

The original runs returned three HTTP 500 errors in Docker and two in Kubernetes.
Both logs identify `sqlite3.OperationalError: database is locked` at INSERT.
The revised storage code serializes database access with a process-local lock,
requests WAL journal mode, sets a 30 s SQLite timeout and uses transaction
context managers and explicit connection closure. Numerical computation remains
outside the lock. The four experiments comprise 2,096 measured HTTP requests,
including 736 simulation requests. All 1,048 requests after the change succeeded.

Reliability improved in the observed runs. At 100 threads, median successful
response time increased in both environments. Docker throughput decreased
while Kubernetes throughput changed only slightly. Latencies before and after
are conditional on success, and the database contents and cache state were
not controlled. One run per configuration is insufficient for causal attribution
of timing differences or a general reliability guarantee. A process-local lock
does not coordinate writers across multiple server processes or replicas.
The service reports version 0.1.0 in both revisions; the changed source is
identified by SHA-256 below. The original Zenodo archive is not modified.

## Reproduction

From the repository root, start the desired local service using
[deployment instructions](../deployment/README.md). Then run:

```bash
python load-testing/load_http.py --port 8000 --output load-testing/results/repeat-docker.json
python load-testing/load_http.py --port 8002 --output load-testing/results/repeat-kubernetes.json
```

The first command assumes Docker Compose is available on port 8000, the
second assumes Kubernetes port-forward is active on port 8002. Run separately.
Use only on your own local service; each test adds records to the database.
Use new result filenames to preserve the original data. Reproduce the baseline
with the archived original source; reproduce the revised run with the modified
source. Verify source hashes; rebuilding an image alone does not verify that
the Kubernetes pod uses it.

## Data and figures

- [Raw results and selected baseline error traces](results/)
- [Combined CSV](comparison.csv)
- [Source identifiers](source-sha256.txt)
- [median](figures/median.png) ([SVG](figures/median.svg))
- [p95](figures/p95.png) ([SVG](figures/p95.svg))
- [throughput](figures/throughput.png) ([SVG](figures/throughput.svg))
- [errors](figures/errors.png) ([SVG](figures/errors.svg))

The v0.2.0 release retains the tested storage logic, but updates the API version identifier. The historical SHA-256 values identify the exact v0.1.0-labelled sources used in the recorded experiments; they are not expected to match v0.2.0.
