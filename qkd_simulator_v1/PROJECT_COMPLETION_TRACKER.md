# Project Completion Tracker

| Task ID | Task | Initial Status | Current Status | Files Changed | Tests | Remaining Work |
|---|---|---|---|---|---|---|
| BASE-1 | Preserve baseline and inventory | Completed | Verified | Baseline, inventory, status, evidence docs | Initial audit, syntax, dependency check, smoke runs | None |
| P0-1 | Equalize channel exposure | In progress | Verified | `main_qkd.py`, three experiment helpers, pipeline | Routing test and Aer noise statistical test | Root duplicate scripts remain historical standalone examples |
| P0-2 | Retain honest educational security labels | In progress | Verified | Pipeline, app, README, limitations, science notes | UI/output labels inspected | No formal proof implemented |
| P1-1 | Integrate post-processing pipeline | Not started | Verified for educational flow | `qkd_pipeline.py`, `app.py` | Ideal, Eve abort, EC/PA success and failure tests; direct 128-qubit runs | Certified post-processing is outside scope |
| P1-2 | Reproducible seed/config flow | Not started | Verified for seeded mode | Main, pipeline, Toeplitz, experiment runner | Seeded tests and byte-identical CSV rerun | Seeded mode is not secure randomness |
| PA-1 | Show requested and actual Toeplitz lengths | Not started | Verified | `qkd_pipeline.py`, `result_exports.py`, `app.py` | 128 requested / 90 actual regression; dashboard AppTest shows both columns | None |
| P2-1 | Automated tests | Not started | Verified | `tests/`, `pytest.ini`, `requirements-dev.txt` | 28 passed | Broader long-run statistics optional |
| P2-2 | Reproducible experiment artifacts | Not started | Verified | Runner and `results/generated/` | 2-run, 128-qubit four-scenario CSV/JSON; exact CSV rerun | Increase repeats before inferential claims |
| P3-1 | Dashboard completion | Not started | Verified | `app.py` | AppTest scenario, dataframe, downloads; headless server health endpoint returned `ok` | Manual browser interaction not tested |
| P3-2 | Documentation and diagrams | Not started | Verified | README, docs, science/limitations reports | Cross-checked with implementation | None for educational scope |
| P3-3 | Final reports and diff review | In progress | Verified | Tracker, roadmap, test/science reports, changelog | 27 pytest passed; 49 Python files compiled in memory; `pip check`; Streamlit health check; `git diff --check` | None for this release scope |
