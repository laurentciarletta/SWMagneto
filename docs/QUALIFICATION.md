# SWMagneto V0.1.0 — Qualification record

**Date:** 2026-12-27
**Baseline:** master, `9ffe1d78ad65347bac024a045e26a305500d69ca`
**Status:** consolidation candidate, locally qualified for numerical behaviour
and complete sequential notebook code execution. Full Jupyter/WebGL and
multiplatform qualification remain open.

## Q00 — Environment

| Item | Observed |
|---|---|
| OS | Linux 6.18.64 x86_64, glibc 2.41 |
| Python | CPython 3.12.16 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| Matplotlib | 3.11.2 |
| Plotly | 7.3.0 |
| ipywidgets | 8.1.9 |
| JupyterLab | 4.7.0 |
| nbclient | 0.11.0 |
| nbformat | 5.11.1 |
| ipykernel | 7.4.0 |
| pytest | 9.2.0 |

Executed in an isolated virtual environment. `pip check` returned "No broken
requirements found." JupyterLab reported both Plotly and the Jupyter widgets
manager enabled and OK; this checks installed extensions, not WebGL rendering.
The universal lock was generated and installing it into the test environment
required no package changes. The Linux package snapshot and universal lock
are both available at the root. A second, empty virtual environment was then
created and installed from the universal lock successfully: pip check passed
and the 38 non-notebook tests passed in 4.32 seconds.

## Q01–Q06 — Final local campaign

Command:

```bash
python -m pip install -r requirements.lock.txt
python -m pip check
python -m pytest -q -rA --junitxml=qualification.xml
```

**42 passed, 4 skipped, 0 failed (54.77 seconds).**

| Test family | Passed | Skipped | Evidence |
|---|---:|---:|---|
| Original notebooks and legacy environment blob hashes | 5 | 0 | All match base Git objects |
| Modern notebook schema, lineage and clean output | 4 | 0 | nbformat validation |
| Historical/modern scalar and vectorized field equivalence | 6 | 0 | rtol 2e-14, atol 1e-22 T |
| Analytic field, specialization, 2-D restriction, invariants | 6 | 0 | Independent expected values/invariants |
| Invalid inputs and singularities | 10 | 0 | Explicit ValueError |
| Coil geometry, lines and invalid integration parameters | 6 | 0 | Geometry and finite trajectories |
| Clean IPython notebook code execution | 4 | 0 | All cells + extra assertions |
| Named memory cross-process writer | 1 | 0 | Spawned child and parent observe same array |
| Real Jupyter kernel (nbclient) | 0 | 4 | Not locally validated |
| **Total** | **42** | **4** | **0 failed in final campaign** |

The per-test JUnit evidence is stored in
[evidence/pytest-linux-x86_64-py312.xml](evidence/pytest-linux-x86_64-py312.xml)
(hostname removed, results/timings retained).

All modern notebooks were executed in distinct Python processes using IPython:

| Notebook | Status | Test duration |
|---|---|---:|
| MagDipoleLoops3D | PASS — includes 20-trace interactive callback construction | 3.44 s |
| TestMemorySharing | PASS — file-backed independent interpreter and named-memory handles | 3.31 s |
| TestsIncrementauxAMettreEnLigne | PASS — all slices, consistent plane, file-backed field | 39.15 s |
| ipyvolume-example | PASS — finite scalar field and volume trace | 2.71 s |

Durations include interpreter start-up and rendering overhead; they are not
a scientific performance benchmark.

## What was attempted but not qualified

In the first run, 38 non-kernel tests passed and the four kernel-based notebook
tests failed prior to executing any cells: local TCP socket creation was
denied. A second attempt using Unix-domain IPC also failed at kernel startup
("Operation not permitted"). These are infrastructure failures, not evidence
of successful full Jupyter runs. The final campaign uses fresh IPython
processes that execute all code including magics, plotting calls, and
assertions, without binding a kernel socket. Real Jupyter tests are retained
and must be enabled with `SWMAGNETO_TEST_KERNEL=1` on a normal workstation.
The CI workflow proposes to run the full suite on Linux, macOS and Windows;
results are not yet part of this local record.

## Q07 — Deferred / acceptance gates

| Item | Status |
|---|---|
| Restore and replay Python 3.6 / old Jupyter environment | Not executed; isolated original scientific functions compared instead |
| Modern real Jupyter kernel | Blocked locally; attempt recorded above |
| JupyterLab slider and WebGL visual verification | Not executed |
| Docker build/test | Not executed; no Docker daemon available |
| Native macOS ARM64 and Windows | Not locally executed |
| Provenance/license verification | Maintainer review required |
| Physical coil validation, sensor/actuator interfaces, SIL/HIL/FPGA | Outside V0.1.0 scope |
| Deterministic timing and shared-memory concurrency | Outside qualification scope |
| Security scan and hash-locked distributions/base image | Not performed; version pins only |

**Acceptance conclusion:** V0.1.0 is a usable software consolidation candidate,
not a flight-qualified or real-time control system and not a fully validated
cross-platform Jupyter deployment. Do not equate 42 successful local tests
with hardware verification. Prior to promotion to master, run real kernel and
browser checks, qualification on intended OS targets, Docker build/test and
resolve provenance as appropriate.
