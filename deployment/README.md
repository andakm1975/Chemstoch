# ChemStoch — container deployment and recovery experiment

[Русская документация](README.ru.md) · [Main project](../README.md)

Russian Science Foundation project No. 25-21-00741. Experiment date: 5 December 2026 (UTC+05:00). The deployment experiment uses the ChemStoch v0.1.0 application image. These materials extend the repository after the archived v0.1.0 release; they are not part of that archive.

## Objective

Verify local container deployment, reproducibility of a reference stochastic optimization experiment and automatic replacement of a deleted application Pod in a single-node Kubernetes cluster.

## Experimental environment

| Component | Configuration |
|---|---|
| Docker Desktop | 4.84.0 |
| Docker Engine | 29.6.2, Linux/amd64 |
| Docker Compose | 5.3.1 |
| Kubernetes | v1.36.1, kind, one node |
| Node | desktop-control-plane, Debian GNU/Linux 13, WSL2 |
| Application image | chemstoch-chemstoch:latest (locally built) |
| Kubernetes service | ClusterIP, TCP 8000 |

## Reference numerical experiment

Biodiesel transesterification; PSO; reaction time 100 min; baseline temperature 323 K; Latin hypercube sampling; eight scenarios; relative variation 0.1; dispersion weight 0.15; seed 42; population 10; eight iterations. The uncertainty distributions are illustrative.

| Metric | Local Python | Docker Compose | Kubernetes |
|---|---:|---:|---:|
| Mean normalized yield, % | 85.4805 | 85.4805 | 85.4805 |
| Yield standard deviation, percentage points | 0.0483 | 0.0483 | 0.0483 |
| Baseline yield, % | 82.5138 | 82.5138 | 82.5138 |
| Objective on evaluation ensemble | 0.8547 | 0.8547 | 0.8547 |
| Search objective evaluations | 90 | 90 | 90 |

The values agree to the displayed precision. This is a reference functional experiment, not a full cross-platform numerical validation.

## Recovery experiment

The original Pod `chemstoch-54485dd967-vjkfr` was deliberately deleted. The Deployment's ReplicaSet created the replacement Pod `chemstoch-54485dd967-fc8g2`, which reached Running and 1/1 Ready. A subsequent HTTP request to the replacement instance returned HTTP 200 and `{"status":"ok","version":"0.1.0"}`. Event timestamps indicate container startup approximately one second after the recorded scheduling event, at the resolution of the event display; end-to-end downtime and recovery latency were not measured.

The [verification log](results/deployment-verification.txt) records the environment, Deployment status, events and HTTP checks supplied by the experiment operator. The numerical table above was transcribed from the observed application interface.

## Reproduction

From the repository root, using Git Bash or another compatible shell and a running Docker Desktop Linux engine:

```bash
docker compose up --build -d
docker compose ps
curl -i http://127.0.0.1:8000/health
```

Create and start a local single-node Kubernetes cluster in Docker Desktop. Confirm that the intended context is active. The following commands reproduce the imperative deployment used in the experiment (for a new namespace):

```bash
kubectl --context docker-desktop get nodes
kubectl --context docker-desktop create namespace chemstoch
kubectl --context docker-desktop create deployment chemstoch --image=chemstoch-chemstoch:latest -n chemstoch
kubectl --context docker-desktop expose deployment chemstoch --port=8000 --target-port=8000 --type=ClusterIP -n chemstoch
kubectl --context docker-desktop get deployments,pods,services -n chemstoch -o wide
kubectl --context docker-desktop port-forward -n chemstoch service/chemstoch 8001:8000
```

Open `http://127.0.0.1:8001/` and reproduce the reference experiment. The local image was accessible to the Docker Desktop kind cluster in the tested environment; other clusters may need an explicit image import or registry.

To repeat the recovery check, use a separate terminal and only the dedicated demonstration namespace. **Deleting a Pod can destroy its local SQLite history and interrupt its port-forward connection.** Save any required results first.

```bash
kubectl --context docker-desktop get pods -n chemstoch
kubectl --context docker-desktop delete pod -l app=chemstoch -n chemstoch
kubectl --context docker-desktop rollout status deployment/chemstoch -n chemstoch --timeout=120s
kubectl --context docker-desktop get pods -n chemstoch
kubectl --context docker-desktop port-forward -n chemstoch service/chemstoch 8002:8000
```

From another terminal:

```bash
curl -i http://127.0.0.1:8002/health
```

An equivalent declarative configuration is supplied in [k8s/demo.yaml](k8s/demo.yaml) for future deployment. The recorded experiment used the commands above; applying this YAML has not yet been tested.

## Scope and next steps

The experiment verifies local container execution, the reference numerical result and automatic replacement of a Pod. A single-node local cluster with one replica and ephemeral storage does not demonstrate cloud deployment, uninterrupted availability, persistent data recovery or multi-node fault tolerance. These are subsequent research and engineering tasks.
