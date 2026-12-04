# ChemStoch

**Stochastic Modeling and Optimization of Chemical-Technological Processes**

![Python](https://img.shields.io/badge/Python-3.12-28617c) ![Version](https://img.shields.io/badge/version-0.1.0-28617c) ![Status](https://img.shields.io/badge/status-research%20prototype-64748b) ![API](https://img.shields.io/badge/API-FastAPI-28617c) 
[![Tests](https://github.com/andakm1975/Chemstoch/actions/workflows/tests.yml/badge.svg)](https://github.com/andakm1975/Chemstoch/actions/workflows/tests.yml)

[Русская документация](README.ru.md) · [Mathematical model and verification (RU)](docs/validation.md) · [Numerical experiments](examples/benchmark.json)

## Research overview

ChemStoch is a research prototype for scenario-based simulation and numerical optimization of chemical-technological processes under parametric uncertainty. It integrates kinetic models, scenario generation, metaheuristic optimization and a web interface in a reproducible computational workflow.

The prototype is being developed in the context of [Russian Science Foundation project No. 25-21-00741](https://rscf.ru/project/25-21-00741/) at MIREA – Russian Technological University.

## Scientific and computational scope

| Component | Implementation in v0.1.0 |
|---|---|
| Biodiesel production | Three reversible transesterification stages; scenario-based kinetic simulation |
| α-Methylstyrene oligomerization | Preliminary isothermal kinetic model |
| Scenario generation | Monte Carlo, Latin hypercube sampling, randomized Sobol sequences |
| Numerical optimization | Particle swarm optimization, genetic algorithm, experimental alternating PSO/GA scheme |
| Evaluation | Independent search and evaluation ensembles, mean yield and variability |
| Software | FastAPI, browser interface, SQLite and CSV export |

## Architecture

```mermaid
flowchart TD
    UI[Web interface] --> API[FastAPI / REST]
    API --> CORE[Computational core]
    API --> DB[(SQLite)]
    CORE --> MODELS[Kinetic models]
    CORE --> SAMPLE[Scenario generation]
    CORE --> OPT[PSO / GA / hybrid]
    CORE --> OUTPUT[Trajectories and performance metrics]
```

## Illustrative numerical experiment

The archived control experiment uses eight search scenarios, eight independent evaluation scenarios and 90 objective evaluations per optimizer. The reported values are from a single run per method.

| Method | Mean normalized ester yield, % | Standard deviation, percentage points |
|---|---:|---:|
| Constant temperature, 323 K | 82.514 | 0.368 |
| PSO | 85.481 | 0.048 |
| GA | 85.219 | 0.106 |
| Hybrid | 84.993 | 0.100 |

These results demonstrate software functionality. The distributions and objective are illustrative and differ from the full research formulation. The comparison does not establish statistical superiority or industrial performance. See [recorded outputs](examples/benchmark.json) and [verification notes](docs/validation.md).

## Quick start (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ in your browser. OpenAPI documentation: http://127.0.0.1:8000/docs.

For Linux/macOS use `python3 -m venv .venv` and `.venv/bin/python` instead of the Windows executable path. A Docker Compose configuration is supplied; container execution requires separate verification.

## Reproducibility and tests

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

The `examples/` directory contains numerical results and a script for running examples. Automated tests cover selected mass balances, numerical consistency, reproducibility, optimization bounds and API behavior. These checks do not replace independent experimental validation.

## Repository structure

```text
app/           Kinetic models, optimization, API, web interface
examples/      Numerical experiments and recorded results
docs/          Mathematical description and verification
tests/         Automated tests
.github/       Continuous integration workflow
```

## Research status

Version 0.1.0 is a preliminary research implementation, not a production process controller. The oligomerization model requires verification against the source kinetic scheme and experimental data. Further work includes model validation, optimizer comparison, integration of additional stochastic methods and scalable deployment.

## Funding

The research was supported by the Russian Science Foundation, grant No. 25-21-00741, https://rscf.ru/en/project/25-21-00741/.

## Citation and license

See the repository citation metadata and approved license when available.
