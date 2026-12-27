# Changelog

## 0.1.0 — consolidation candidate (2026-12-27)

- Establish the 2017 master commit `9ffe1d78ad65347bac024a045e26a305500d69ca`
  as the immutable reference; do not alter any of the original notebooks or legacy environment.
- Add clean, separate modern notebooks for all four original experiments.
- Migrate to Python 3.12, NumPy 2, SciPy 1, Plotly 7, ipywidgets 8,
  JupyterLab 4 and Matplotlib 3 with pinned direct/transitive dependencies.
- Remove deprecated online Plotly calls and CDN use in modern notebooks.
- Guard point-dipole singularities, dimensions and nonfinite inputs;
  retain the historical physical approximation and numerical semantics.
- Correct the incremental field-slice colour-map association, display all
  eleven intended slice heights, align observation planes for the summed
  field and correct misleading labels.
- Replace legacy SharedArray examples with NumPy file maps and standard-library
  named shared memory; verify transfer between independent processes.
- Replace the ipyvolume example with Plotly Volume at smaller default
  resolution; retain the synthetic scalar-field equation.
- Add reproducible installation instructions, Docker recipe, regression and
  notebook smoke tests, qualification report and evidence.
- No new attitude model, controller, transport protocol, hardware firmware
  or fault-injection architecture is introduced in this consolidation.
