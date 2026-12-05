# ChemStoch v0.2.0 — Research prototype and reproducibility package

This release consolidates research outputs of RSF project No. 25-21-00741.

## Changes since v0.1.0

- Preserved mathematical models, numerical algorithms and API endpoints.
- Added a separate PyTorch/CUDA ensemble-integration benchmark, with two recorded Kaggle sessions on one and two Tesla T4 GPUs.
- Documented local Docker Compose and single-node Kubernetes deployment, reference-result reproducibility and automatic Pod replacement.
- Added comparative HTTP load-testing protocols, tables and figures (2,096 requests across four series, up to 100 client threads).
- Improved SQLite storage using process-local synchronization, WAL, a 30-second timeout and transaction management. In the repeated tests, all 1,048 requests succeeded.
- Added a pilot online course with theory, exercises and three Jupyter notebooks, and bilingual documentation.
- Updated API and interface version labels and added automated storage regression checks.

## Research scope and limitations

This is a research prototype, not a validated industrial controller. GPU experiments are separate from the web application's CPU-based computational core. The preliminary oligomerization model remains deterministic and isothermal. Local Kubernetes tests do not demonstrate external cloud deployment, persistent storage after Pod removal or horizontal scalability. Load tests are single series per configuration; the online course has not been evaluated with learners. Recorded experiments retain their original version identifiers and source hashes.

The initial version remains archived under DOI [10.5281/zenodo.24840456](https://doi.org/10.5281/zenodo.24840456). The DOI for v0.2.0 will be assigned through Zenodo registration. All versions DOI: [10.5281/zenodo.24840455](https://doi.org/10.5281/zenodo.24840455).

---

# ChemStoch v0.1.0 — Initial Research Prototype

Initial research release of the computational platform associated with RSF project No. 25-21-00741.

### Included functionality
- Scenario-based simulation of biodiesel production.
- Preliminary isothermal α-methylstyrene oligomerization model.
- Monte Carlo, Latin hypercube and randomized Sobol scenario generation.
- Initial PSO, GA and experimental hybrid optimization implementations.
- Browser interface, REST API, SQLite storage and CSV export.
- Recorded numerical examples and automated tests.

### Scope
Research prototype for reproducible computational experiments. Parameter distributions and optimization criteria in the demonstration differ from the full research formulations. Independent experimental validation, industrial deployment and load testing are future work.
