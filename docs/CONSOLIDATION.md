# Consolidation V0.1.0 — migration specification

Date: 2026-12-27. Baseline: master commit
`9ffe1d78ad65347bac024a045e26a305500d69ca`, 2017-12-10.
Dedicated branch: `consolidation-v0.1.0`.

## Preservation

Four notebooks and the original environment file retain their exact historical
bytes; the test suite computes their Git blob identifiers and compares them
to the baseline. The original README (11 bytes, project name only) is replaced
by operating instructions; the prior content remains accessible in Git history.

The modern notebooks preserve source attribution and relevant original
experiments, but are output-free to avoid 2017 base64 widget/HTML state and
unnecessary repository bloat. The 11.3 MB historical incremental notebook is
retained untouched. Its counterpart is much smaller and regenerates outputs.

## Migration traceability

| ID | Historical source / issue | Correction or decision | Validation |
|---|---|---|---|
| C01 | Python 3.6.3 metadata; unpinned conda YAML | Python 3.12 and pinned packages; universal dependency lock; old YAML unchanged | dependency check, install & notebook execution |
| C02 | `MagDipoleLoops3D`: `plotly.plotly` cloud API, obsolete margin object and CDN initialization | local `graph_objects.Figure`, dict margin, `plotly_mimetype` renderer; retain controls | geometry, finite lines, figure callback smoke check |
| C03 | Point dipole functions silently divide by zero; shape not checked | finite input checks, explicit singularity error; first-axis component convention; float64 conversion | analytic values, old/new scalar and batched comparisons, invalid/zero input tests |
| C04 | Field-line integration accepts zero or negative step | fail on nonpositive/nonfinite radius or step; bound integration to 100,000 steps | unit tests |
| C05 | Incremental cell 8 colour map for z=0.05 used z=0.01 magnitude; only a subset plotted; altitude set unordered | ordered original 11 heights, compute each map and vector lines directly from its own B components, label z and units | slice assertions |
| C06 | Incremental cell 11 summed one field evaluated at z=0 and three at z=1, not a physical field at a point | all four evaluated at common z=1; explicitly label reference and 3D plane | common-plane assertion |
| C07 | Incremental cells 12/14 mislabeled elevations 1 and 0.5 | actual elevations in plot titles | source review, notebook execution |
| C08 | `TemporaryFile` left open | context-managed file and equality check | notebook execution |
| C09 | `SharedArray` undeclared, fixed name, attach depends on external state, and reassignment of buffer does not publish Bx/By | temporary NumPy memory maps and explicit transfer; volatile `multiprocessing.shared_memory`; deterministic cleanup; separate interpreter validation | cross-process tests and in-notebook assertions |
| C10 | `ipyvolume` volumetric widget at 256³ voxels | plotly Volume, 48³ default, adjustable 2–128; preserve equation; different visualization semantics | array/trace shapes and finite field check |
| C11 | No regression suite, environment lock or qualification report | pytest, dedicated IPython subprocess execution, optional nbclient kernel execution, Docker recipe | see QUALIFICATION.md |

The underlying formula stays the ideal dipole formula with the historical
coefficient 1e-7. The algebra is rearranged using normalized relative
coordinates for simpler broadcasting. Comparison tolerances allow normal
floating-point rounding (relative 2e-14; absolute 1e-22 T). This is an
implementation check, not experimental model validation.

2-D results are restrictions of 3-D fields for in-plane moments and
observation points, not a separate 2-D physics law. The specialized field
uses a unit dipole directed along +z. A source location is rejected rather
than replaced with a numerical epsilon. Extremely small or extreme
coordinates can still raise numerical overflow; no near-field finite-coil
model is introduced. The field-line stepper is the original explicit scheme
with a safety bound, not a validated adaptive field-line integrator.

## Dependency and implementation references

- Plotly local renderers: https://plotly.com/python/renderers/
- Plotly transparent volume surfaces: https://plotly.com/python/3d-volume-plots/
- Python 3.12 shared memory lifecycle: https://docs.python.org/3.12/library/multiprocessing.shared_memory.html
- NumPy file maps: https://numpy.org/doc/stable/reference/generated/numpy.lib.format.open_memmap.html

`requirements.in` lists the exercised direct pins. The universal lock was
compiled for Python 3.12 using `uv pip compile --universal --python-version 3.12 requirements.in -o requirements.lock.txt`.
The Linux snapshot was recorded with `python -m pip freeze --all` excluding pip
itself. Versions are intentionally pinned; do not update a dependency without
rerunning qualification.

## Scope / limitations

- No claim of historical environment replay: Python 3.6/old Jupyter were not restored.
- No full attitude dynamics, actuator/controller, deterministic transport,
  SIL/HIL/FPGA, watchdog or Hexanode integration yet.
- Memory maps and volatile named shared memory are distinct mechanisms;
  current tests are sequenced, not tests of concurrent racing writers,
  synchronization, real-time guarantees or fault recovery.
- Volume visual output is not pixel-identical and resolution differs. Browser
  WebGL and slider UX must be verified manually in JupyterLab.
- Docker, ARM64 macOS and Windows require independent qualification.
- Original author/contact notices are preserved. No new license is declared:
  baseline has no explicit root license; provenance review remains open.
