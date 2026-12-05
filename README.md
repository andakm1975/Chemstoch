# ChemStoch

<p align="center">
  <img src="docs/images/chemstoch-banner.png" alt="ChemStoch — research software for stochastic modeling and optimization of chemical-technological processes" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-28617c" alt="Python 3.12">
  <img src="https://img.shields.io/badge/version-0.2.0-28617c" alt="Version 0.2.0">
  <img src="https://img.shields.io/badge/status-research%20prototype-64748b" alt="Research prototype">
  <img src="https://img.shields.io/badge/API-FastAPI-28617c" alt="FastAPI">
  <a href="https://github.com/andakm1975/Chemstoch/actions/workflows/tests.yml"><img src="https://github.com/andakm1975/Chemstoch/actions/workflows/tests.yml/badge.svg?branch=main" alt="Automated tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-28617c" alt="MIT License"></a>
  <a href="https://doi.org/10.5281/zenodo.24857427"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.24857427.svg" alt="DOI (v0.2.0)"></a>
</p>

<p align="center">
  <a href="README.ru.md">Русская документация</a> ·
  <a href="docs/validation.md">Mathematical models (RU)</a> ·
  <a href="examples/benchmark.json">Numerical results</a> ·
  <a href="CITATION.cff">Citation</a> ·
  <a href="LICENSE">License</a>
</p>

## Research overview

**ChemStoch** is a research software prototype for scenario-based modeling and numerical optimization of chemical-technological processes under parametric uncertainty. It combines kinetic equations, uncertainty sampling, numerical integration and population-based optimization in a reproducible computational workflow.

The platform is being developed at MIREA – Russian Technological University within [Russian Science Foundation project No. 25-21-00741](https://rscf.ru/project/25-21-00741/). The research prototype focuses on the computational foundations of stochastic process optimization and on integration of research algorithms into a browser-based environment.

## Scientific and computational scope

| Research component | Implementation in v0.2.0 |
|---|---|
| Chemical kinetics | Three-stage reversible transesterification model for biodiesel production |
| Additional process model | Preliminary isothermal α-methylstyrene oligomerization model |
| Parametric uncertainty | Independent illustrative variations in initial concentration and kinetic-rate multiplier |
| Scenario generation | Monte Carlo, Latin hypercube sampling and randomized Sobol sequences |
| Numerical integration | Vectorized fourth-order Runge–Kutta method; BDF integration for oligomerization |
| Temperature control | Piecewise-linear profile with six nodes; fixed initial node in optimization |
| Optimization | Particle swarm optimization (PSO), genetic algorithm (GA) and experimental alternating PSO/GA scheme |
| Evaluation | Separate search and evaluation ensembles; mean yield, standard deviation and objective value |
| Research software | Web interface, REST API, SQLite storage and CSV export |
| Performance and deployment | Separate GPU benchmark, verified local Docker and Kubernetes deployment, load testing |
| Educational materials | Pilot online course and three Jupyter notebooks |

## Software interface

<p align="center"><a href="docs/images/biodiesel-pso.png"><img src="docs/images/biodiesel-pso.png" alt="ChemStoch interface: PSO temperature optimization, concentration trajectories and convergence" width="100%"></a></p>

*Figure 1. Browser-based experiment on biodiesel temperature optimization. The screenshot documents the original v0.1.0 prototype; the mathematical interface is retained in v0.2.0.*

| Additional views | |
|---|---|
| [Main interface](docs/images/main-interface.png) | Model selection and experiment configuration |
| [Biodiesel simulation](docs/images/biodiesel-simulation.png) | Concentration dynamics under constant temperature |
| [API documentation](docs/images/api-docs.png) | Interactive OpenAPI documentation |

## Mathematical framework

For the biodiesel model, the reversible reaction scheme is

$$
\begin{aligned}
\mathrm{TG}+\mathrm{MeOH}&\rightleftharpoons\mathrm{DG}+\mathrm{E}\\
\mathrm{DG}+\mathrm{MeOH}&\rightleftharpoons\mathrm{MG}+\mathrm{E}\\
\mathrm{MG}+\mathrm{MeOH}&\rightleftharpoons\mathrm{G}+\mathrm{E}
\end{aligned}
$$

Here TG, DG and MG denote tri-, di- and monoglycerides; G denotes glycerol, E denotes methyl esters and MeOH denotes methanol. Reaction rates follow mass-action kinetics with temperature-dependent Arrhenius constants:

$$
k_i(T,\omega)=q(\omega)a_i\exp(b_i/T).
$$

The normalized ester yield for a scenario is

$$
Y(\omega)=\frac{C_E(t_f,\omega)}{3C_{TG}(0,\omega)}.
$$

The implemented demonstration objective is

$$
J=\overline{Y}-\lambda\sigma_Y-P(T),
$$

where the penalty $P(T)$ accounts for excessive heating and cooling rates. The temperature nodes are bounded by 315–335 K, and the initial node in optimization is fixed at 320.6 K. Rate restrictions are soft penalties rather than hard feasibility guarantees.

The prototype uses illustrative uncertainty distributions and a simplified objective. Parameter provenance, model assumptions and verification requirements are documented in [docs/validation.md](docs/validation.md).

## Architecture

```mermaid
flowchart TD
    UI[Browser interface] --> API[FastAPI / REST API]
    API --> CORE[Computational core]
    API --> DB[(SQLite)]
    CORE --> MODELS[Kinetic models]
    CORE --> SAMPLE[Scenario generation]
    CORE --> OPT[PSO / GA / hybrid]
    CORE --> OUTPUT[Trajectories and metrics]
    API --> CSV[CSV export]
    classDef primary fill:#e1f1f2,stroke:#287b83,color:#15394a
    classDef secondary fill:#edf2f7,stroke:#64748b,color:#15394a
    class UI,API,CORE primary
    class MODELS,SAMPLE,OPT,OUTPUT,DB,CSV secondary
```

The computational core is separated from the HTTP interface and local result storage. This structure provides a basis for future extension of the mathematical models and optimization algorithms.

## Illustrative numerical experiment

**Biodiesel production — fixed reaction time of 100 min.** The recorded experiment uses eight search scenarios and eight separate evaluation scenarios, Latin hypercube sampling, relative variation 0.1 and seed 42. Each optimizer uses a population of 10 and eight update iterations (90 objective evaluations including initialization).

| Method | Mean normalized ester yield, % | Standard deviation, percentage points |
|---|---:|---:|
| Constant temperature (323 K) | 82.514 | 0.368 |
| Particle swarm optimization | 85.481 | 0.048 |
| Genetic algorithm | 85.219 | 0.106 |
| Alternating PSO/GA scheme | 84.993 | 0.100 |

The results illustrate the operation of the numerical algorithms and the effect of temperature-profile selection for this particular scenario ensemble. They are from one run per method, not a statistical comparison of optimizer performance or evidence of industrial efficiency.

The banner uses selected mean concentration trajectories from the recorded PSO example. The underlying data and full recorded outputs are available in [benchmark.json](examples/benchmark.json), [pso.json](examples/pso.json) and the [examples directory](examples/).

## High-performance computing: CPU and GPU benchmark

A dedicated computational experiment investigates the efficiency
of parallel ensemble integration using PyTorch and NVIDIA CUDA.

The benchmark compares a single-threaded CPU implementation
with one and two NVIDIA Tesla T4 GPUs using double-precision
arithmetic (FP64).

Two independent benchmark sessions were performed for ensembles
of 512, 10,000 and 50,000 scenarios.

| Computing configuration | Speedup for 50,000 scenarios |
|---|---:|
| CPU (single thread) | 1.00× |
| Single Tesla T4 | 16.40–17.60× |
| Dual Tesla T4 | 11.55–12.17× |

The maximum absolute discrepancy between CPU and GPU
normalized yields in the initial benchmark was 6.66e-16.

<p align="center">
  <img src="gpu-benchmark/speedup.png" alt="CPU and GPU computational performance" width="85%">
</p>

### Reproducibility

- [Benchmark documentation](gpu-benchmark/README.md)
- [Source code and experimental results](gpu-benchmark/)
- [Kaggle computational notebook](https://www.kaggle.com/code/andakm1975/chemstoch-gpu-ensemble-benchmark)

The GPU benchmark is a research extension developed after
the initial v0.1.0 release and included in v0.2.0.

## Pilot online course

A pilot online course entitled "Digital Twins of
Chemical-Technological Processes" has been developed
within the research project.

The course comprises six academic hours and three modules:

1. Kinetic modeling and numerical experiments.
2. Stochastic modeling and scenario-based uncertainty.
3. Temperature optimization under uncertainty.

The educational materials include theoretical explanations,
Jupyter notebooks, practical exercises and self-assessment
questions.

- [Open the online course (in Russian)](https://andakm1975.github.io/Chemstoch/course/)
- [Course materials and computational notebooks](course/)

## Installation and quick start

Python 3.12 is the reference version for automated testing. Download or clone the repository, then open a terminal in its root directory.

### Windows — PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Windows — Git Bash

```bash
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Linux / macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

| Local endpoint | Purpose |
|---|---|
| http://127.0.0.1:8000/ | Web interface |
| http://127.0.0.1:8000/docs | Interactive API documentation |
| http://127.0.0.1:8000/health | Service status |

## Container deployment and Kubernetes orchestration

The ChemStoch research platform has been successfully deployed
and verified in three execution environments:

- Native Python environment;
- Docker Compose;
- Single-node Kubernetes cluster (v1.36.1).

### Deployment verification

| Verification procedure | Result |
|---|---|
| Docker image build | Passed |
| Docker Compose deployment | Passed |
| Kubernetes deployment | Passed |
| REST API availability | Passed |
| Numerical reproducibility | Confirmed |
| Automatic pod recreation | Confirmed |
| Service availability after recovery | Confirmed |

The reference PSO optimization experiment produced identical
displayed numerical results in all three environments.

| Numerical indicator | Python | Docker | Kubernetes |
|---|---:|---:|---:|
| Mean normalized ester yield, % | 85.4805 | 85.4805 | 85.4805 |
| Standard deviation, pp | 0.0483 | 0.0483 | 0.0483 |
| Baseline yield, % | 82.5138 | 82.5138 | 82.5138 |
| Objective value | 0.8547 | 0.8547 | 0.8547 |
| Number of objective evaluations | 90 | 90 | 90 |

### Running with Docker Compose

```bash
docker compose up --build -d
```

The web interface is available at http://127.0.0.1:8000/.
The deployment configuration provides local access to the
application and stores computational results in the data/ directory.

### Technical documentation

- [Deployment documentation](deployment/README.md)
- [Russian documentation](deployment/README.ru.md)
- [Kubernetes configuration](deployment/k8s/demo.yaml)
- [Experimental verification protocol](deployment/results/deployment-verification.txt)

The local Kubernetes deployment provides a foundation for
subsequent cloud deployment, persistent storage and scalability
studies.

## Load testing and concurrent database access

Comparative load testing was performed in Docker Compose
and a local single-node Kubernetes cluster with up to
100 concurrent client threads.

Four experimental series included 2,096 HTTP requests,
of which 736 were computational requests. Each computational
request involved eight stochastic simulation scenarios. Of the 2,096 requests, 2,091 succeeded.

The initial experiments revealed SQLite locking errors
under high concurrent load. The storage subsystem was
subsequently improved using thread synchronization,
WAL journaling and transaction management.

### Results at 100 concurrent client threads

| Metric | Docker before | Docker after | Kubernetes before | Kubernetes after |
|---|---:|---:|---:|---:|
| Successful requests | 97 | 100 | 98 | 100 |
| HTTP 500 errors | 3 | 0 | 2 | 0 |
| Error rate, % | 3 | 0 | 2 | 0 |
| Median response time, s | 17.94 | 24.76 | 17.84 | 21.29 |
| 95th percentile, s | 23.52 | 28.50 | 25.29 | 25.10 |
| Successful requests per second | 4.10 | 3.49 | 3.84 | 3.97 |

After the storage subsystem modification, all 1,048 HTTP
requests were completed successfully in the repeated tests.

The results demonstrate improved reliability under the
tested conditions and reveal a trade-off between reliability
and response time at high concurrent load.

One series was conducted per environment and revision; the timings are conditional on successful requests, and cache and database state were not controlled. Further experiments are required to assess long-term stability and horizontal scalability.

### Experimental materials

- [Load testing documentation](load-testing/)
- [Source code, raw results and comparative figures](load-testing/)

## Reproducibility and verification

Run automated tests from the repository root in an environment with the development dependencies installed:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -v
```

In Git Bash use `./.venv/Scripts/python.exe`; on Linux/macOS use `.venv/bin/python`.

The tests cover selected material balances, numerical consistency, scenario reproducibility, optimization bounds and API behavior. The [GitHub Actions workflow](https://github.com/andakm1975/Chemstoch/actions/workflows/tests.yml) provides current automated test results. These software and numerical checks do not replace independent experimental model validation.

To rerun the supplied examples, start the local server and execute `python examples/run_examples.py` using the project's Python environment. The archived results record the original computational environment.

## Repository structure

```text
Chemstoch/
├── app/
│   ├── __init__.py
│   ├── core.py              # Mathematical models and computational algorithms
│   ├── main.py              # API and result storage subsystem
│   └── index.html           # Web interface
├── docs/
│   ├── images/              # Graphics and software screenshots
│   └── validation.md        # Mathematical models and verification
├── examples/                # Reference computational experiments
├── gpu-benchmark/           # CPU and GPU performance studies
├── deployment/
│   ├── k8s/                 # Kubernetes configuration
│   ├── results/             # Experimental verification protocols
│   ├── README.md            # English deployment documentation
│   └── README.ru.md         # Russian deployment documentation
├── load-testing/            # Load testing and comparative analysis
├── course/                  # Pilot online course and computational notebooks
├── tests/                   # Automated tests
├── .github/
│   └── workflows/           # GitHub Actions configuration
├── .dockerignore            # Container build exclusions
├── .gitignore               # Version control exclusions
├── CITATION.cff             # Software citation metadata
├── LICENSE                  # MIT License
├── README.md                # English documentation
├── README.ru.md             # Russian documentation
├── RELEASE_NOTES.md         # Software release notes
├── requirements.txt         # Runtime dependencies
├── requirements-dev.txt     # Development and testing dependencies
├── Dockerfile               # Container build configuration
└── compose.yaml             # Local container deployment
```

## Research status and development directions

Version 0.2.0 consolidates the initial research prototype and the subsequent experimental, infrastructure and educational materials. The mathematical core is unchanged from v0.1.0.

The oligomerization model currently supports isothermal
deterministic simulation and requires further verification
of the kinetic scheme, dimensional consistency and parameter
normalization, followed by experimental validation.

The original computational core of version 0.1.0 is CPU-based.
Subsequent research extensions include GPU-accelerated ensemble
integration and comparative performance studies using one
and two NVIDIA Tesla T4 GPUs.

Experimental verification of Docker Compose deployment and
local Kubernetes orchestration has been completed, including
numerical reproducibility and automatic pod recreation.

The release includes the SQLite concurrency correction, comparative load-testing results and the pilot online course. GPU integration is a separate benchmark, not a GPU-enabled web service. External cloud deployment and student-based course evaluation remain future work. Historical experimental records retain the original version identifiers and source hashes.

### Further research directions

- Refinement and experimental validation of kinetic models;
- Advanced stochastic modeling methods;
- Development of hybrid optimization algorithms;
- Comparative studies of optimization performance;
- Integration of reinforcement learning methods;
- Multi-GPU parallel computing and workload distribution;
- Cloud deployment and scalable computing infrastructure;
- Persistent storage, extended load testing and multi-instance database architecture.

The prototype is intended for scientific research.
Its application to industrial process control requires
additional experimental validation.

## Citation, funding and rights

### Citation

Cite the version actually used. The recommended citation for release v0.2.0 is:

Akimov, A. A. (2026). *ChemStoch: Stochastic Modeling and Optimization of Chemical-Technological Processes* (Version v0.2.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24857427

- Current release v0.2.0: [GitHub](https://github.com/andakm1975/Chemstoch/releases/tag/v0.2.0) · [Zenodo DOI](https://doi.org/10.5281/zenodo.24857427)
- Initial release v0.1.0 DOI: [10.5281/zenodo.24840456](https://doi.org/10.5281/zenodo.24840456)
- All versions DOI: [10.5281/zenodo.24840455](https://doi.org/10.5281/zenodo.24840455)
- Current source repository: [GitHub](https://github.com/andakm1975/Chemstoch)
- Citation metadata: [CITATION.cff](CITATION.cff)

### Author

**Andrey Anatolievich Akimov**, PhD, Associate Professor

MIREA – Russian Technological University

ORCID: [0000-0003-3387-2959](https://orcid.org/0000-0003-3387-2959)

### Funding

The research was supported by the Russian Science Foundation, grant No. 25-21-00741.

https://rscf.ru/en/project/25-21-00741/

### License

ChemStoch is distributed under the [MIT License](LICENSE).

Copyright © 2026 Andrey Anatolievich Akimov.
