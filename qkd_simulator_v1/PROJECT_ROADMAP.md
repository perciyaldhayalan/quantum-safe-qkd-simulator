# Project Roadmap

| Task ID | Priority | Description / baseline status | Files | Dependencies | Required change | Acceptance criteria / test | Status |
|---|---|---|---|---|---|---|---|
| P0-1 | P0 | Align channel exposure across Eve/no-Eve cases; baseline inconsistent | `main_qkd.py`, experiment helpers | Channel convention | Apply one configured end-to-end channel after Eve resend or direct transmission | Routing and noise tests show one channel per scenario | Verified |
| P0-2 | P0 | Prevent educational proxy/key budget from implying a security proof | estimation modules, app, README | None | Keep explicit labels; no certified-key claim | UI/docs call proxy and budget educational | Verified |
| P1-1 | P1 | Integrate real remaining sifted key with reconciliation, verification, optional Toeplitz demo | pipeline, Cascade v2, Toeplitz, app | P0-1, P0-2 | One pipeline, explicit abort/failure results | Tests show key lineage and hashing skipped on abort/failure | Verified for educational flow |
| P1-2 | P1 | Reproducible seeded runs | main, pipeline, app, experiment runner | P0-1 | Seed choices, sampling, Aer, Cascade, and demo hash; save config | Same config produces identical raw CSV | Verified |
| P2-1 | P2 | Automated tests with independent expectations | `tests/`, `pytest.ini`, requirements-dev | P0/P1 interfaces | Core, math, EC, PA, pipeline tests | `python -m pytest` passes | Verified: 28 passed |
| P2-2 | P2 | Generate machine-readable experiment evidence | `run_experiments.py`, `results/generated/` | P1-2 | Persist raw rows and metadata; distinguish historical screenshot data | Runner output reproducible | Verified: CSV/JSON generated and CSV repeat matched |
| P3-1 | P3 | Dashboard uses shared pipeline and exports results/config | `app.py` | P1-1 | Scenario, seed, EC/PA, abort display, downloads | AppTest runs Ideal scenario and exposes outputs/downloads | Verified with Streamlit AppTest |
| P3-2 | P3 | Explain design, limits, usage, and architecture | README, diagrams, project docs | Stable implementation | Update docs and diagrams | Commands and claims match implementation | Verified |
| P3-3 | P3 | Final tracker and test/scientific reports | tracker, reports, changelog | Ongoing | Keep evidence current | Reports match final run | Verified: final checks complete |
| P4-1 | P4 | Research-grade finite-key proof and advanced attacks | Future work | Literature and explicit protocol scope | Separate work after selecting a proof | Source-validated proof and assumptions required | Deferred |
