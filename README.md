# SWMagneto — Modular Attitude Control and Hardware-in-the-Loop Research Testbench

**Version:** 0.1.0 — software consolidation candidate

This version modernizes the original 2017 magnetic-field notebooks. The long-term
research target is a reproducible cyber-physical control benchmark; the current
code is **not yet** an attitude dynamics simulator, a controller, or a HIL bench.

## Repository layout

- Root: four unchanged 2017 notebooks and the original `environment.yml` (legacy,
  not the installation procedure for V0.1.0).
- [notebooks/](notebooks): four modern, output-free counterparts.
- [tests/](tests): numerical regression, artifact preservation, cross-process memory
  and notebook execution checks.
- [docs/CONSOLIDATION.md](docs/CONSOLIDATION.md): migration decisions, scope and
  known limitations.
- [docs/QUALIFICATION.md](docs/QUALIFICATION.md): actual test evidence and residual checks.
- `requirements.in`: explicitly pinned direct dependencies.
- `requirements.lock.txt`: resolved transitive dependencies with platform markers for Python 3.12.
- `requirements-linux-x86_64-py312.lock.txt`: actual Linux environment snapshot.

## Install on a workstation

Use Python **3.12** (local qualification used 3.12.16). From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python -m pip check
python -m ipykernel install --sys-prefix --name python3 --display-name "SWMagneto (Python 3.12)"
python -m jupyterlab
```

On Windows use PowerShell: `py -3.12 -m venv .venv`, then
`.venv\Scripts\Activate.ps1`. The remaining Python commands are identical.
Choose the SWMagneto kernel and open the notebooks under **notebooks/**,
not the historical notebooks at the root.

The universal lock is intended for Linux/macOS/Windows; only Linux x86-64 has
been locally executed. Its direct dependencies are modern stable versions
validated together, rather than a floating latest-version environment.
Use the named Linux lock only on the tested architecture if reproducing that
specific installation.

## Run tests

```bash
python -m pytest -q
```

The default tests execute notebook code in fresh, independent IPython processes
without requiring a network socket. To additionally qualify real Jupyter kernels:

```bash
SWMAGNETO_TEST_KERNEL=1 python -m pytest -q
```

PowerShell: `$env:SWMAGNETO_TEST_KERNEL = "1"; python -m pytest -q`.
The extra tests need permission to bind a local ZeroMQ socket. They are
intentionally opt-in: a skipped kernel test is **not** a passed kernel test.
Rich outputs are not stored in version control.

## Docker (provided, not locally built/qualified)

```bash
docker build -t swmagneto:0.1.0 .
docker run --rm swmagneto:0.1.0 python -m pytest -q
docker run --rm -p 127.0.0.1:8888:8888 swmagneto:0.1.0
```

Open the token-bearing local URL printed by JupyterLab. The Jupyter token
is not disabled. The image uses a non-root user and a Python 3.12 base tag.
The base image digest is not pinned in this candidate; Docker reproducibility
still requires image qualification and recording its digest.

## Scientific boundaries

Positions and relative coordinates are in metres, dipole moments in A·m² and
magnetic induction in tesla. The historical permeability approximation
`mu0/(4*pi) = 1e-7` is intentionally retained to avoid changing the reference.
The ideal dipole field is undefined at the dipole location; invalid or singular
inputs are rejected. The notebooks do not establish the accuracy of the ideal
dipole approximation near a real coil, nor qualify any physical hardware.

The original notebooks and existing author/contact information are preserved.
The original tree had no top-level license file. The maintainer should verify
provenance and licensing before broader redistribution or a new license grant.
