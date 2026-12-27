"""Execute each modern notebook from a fresh IPython process or real kernel."""
from pathlib import Path
import os
import subprocess
import sys
import nbformat
from nbclient import NotebookClient
import pytest

ROOT = Path(__file__).resolve().parents[1]
NAMES = sorted((ROOT / "notebooks").glob("*.ipynb"))
EXTRAS = {
    "MagDipoleLoops3D.ipynb": '''
from unittest.mock import patch
with patch.object(go.Figure, "show", autospec=True) as show:
    plot_magDipoleEM(0,0,0,0,-90,8,2,5,10,0,0,0,0,True,True,True)
    assert show.call_count == 1
    assert len(show.call_args.args[0].data) == 20
''',
    "TestsIncrementauxAMettreEnLigne.ipynb": '''
assert len(slice_magnitudes) == len(heights) == 11
for h, observed in zip(heights, slice_magnitudes):
    grid = np.meshgrid(np.linspace(-1,1,20), np.linspace(-1,1,20), h)
    reference = np.linalg.norm(dipole(myDipoleMoment_M, grid, myDipolePosition_R0),axis=0)[...,0]
    np.testing.assert_allclose(observed, reference, rtol=1e-14)
# Cell 11's four summands must all be evaluated at the same z=1 plane.
expected = sum(dipole([0., .1, 0.], np.meshgrid(X, Y, 1.0), [x, y, 0.])
              for x, y in [(-2.,-2.),(-2.,2.),(2.,-2.),(2.,2.)])
np.testing.assert_allclose(np.stack([Bx3D, By3D, Bz3D]), expected, rtol=1e-14, atol=1e-22)
''',
    "ipyvolume-example.ipynb": '''
assert len(a.data) == 1
assert a.data[0].type == "volume"
assert len(a.data[0].value) == N**3
''',
}

@pytest.mark.parametrize("path", NAMES, ids=lambda p:p.name)
def test_notebook_ipython(path):
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "execute_notebook.py"),
                             str(path), "--extra-code", EXTRAS.get(path.name, "")],
                            cwd=ROOT, timeout=180, capture_output=True, text=True)
    print(result.stdout)
    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    assert "code cells OK" in result.stdout

@pytest.mark.skipif(os.environ.get("SWMAGNETO_TEST_KERNEL") != "1",
                    reason="opt-in Jupyter ZMQ kernel; needs permission to bind localhost sockets")
@pytest.mark.parametrize("path", NAMES, ids=lambda p:p.name)
def test_notebook_jupyter_kernel(path):
    nb = nbformat.read(path, as_version=4)
    if path.name in EXTRAS:
        nb.cells.append(nbformat.v4.new_code_cell(EXTRAS[path.name]))
    client = NotebookClient(nb, timeout=180, kernel_name="python3",
                            allow_errors=False, resources={"metadata":{"path":str(ROOT)}})
    executed = client.execute()
    for cell in executed.cells:
        for output in cell.get("outputs", []):
            assert output.output_type != "error"
            if output.output_type == "stream":
                assert "Traceback (most recent call last)" not in output.text
