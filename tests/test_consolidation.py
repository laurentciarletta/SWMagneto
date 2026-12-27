"""Numerical and preservation qualification for the 2017 notebooks."""
import ast
import hashlib
import json
from pathlib import Path
import numpy as np
import pytest
import nbformat

ROOT = Path(__file__).resolve().parents[1]
MAIN = "TestsIncrementauxAMettreEnLigne.ipynb"
LOOPS = "MagDipoleLoops3D.ipynb"
BLOBS = {
    LOOPS: "d5839fe5a6960988c6cdda4574582b21348d36c4",
    MAIN: "1ac6867b7b63213ecebfef18f919b0e03a643ec8",
    "TestMemorySharing.ipynb": "ccbcb411d1f71c6a1a373f3e64201d0a367e8123",
    "ipyvolume-example.ipynb": "9120742e27700a915eff1d9a86fbba45a389465e",
    "environment.yml": "d01b452f33356c941af7ccca9de04f0f2ce300fe",
}

def definitions(file, names, modern=True):
    """Load exactly the requested function definitions, never notebook side effects."""
    nb = json.loads((ROOT / ("notebooks" if modern else ".") / file).read_bytes())
    defs = []
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        # Notebook IPython magic cells are otherwise not Python syntax.
        source = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("%"))
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                defs.append(node)
    assert {node.name for node in defs} == set(names)
    namespace = {"np": np}
    exec(compile(ast.Module(body=defs, type_ignores=[]), str(file), "exec"), namespace)
    return namespace

@pytest.fixture(scope="module")
def science():
    return definitions(MAIN, ["dipole", "VerticalMagneticDipoleField"])

@pytest.fixture(scope="module")
def loops():
    return definitions(LOOPS, ["VerticalMagneticDipoleField", "VerticalMagneticDipoleLine",
                               "MagneticDipoleLine", "MagneticDipoleLoop"])

@pytest.mark.parametrize("filename,sha", BLOBS.items())
def test_legacy_blob_unchanged(filename, sha):
    raw = (ROOT / filename).read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert blob == sha

@pytest.mark.parametrize("filename", [LOOPS, MAIN, "TestMemorySharing.ipynb", "ipyvolume-example.ipynb"])
def test_modern_notebook_schema_and_clean_outputs(filename):
    nb = nbformat.read(ROOT / "notebooks" / filename, as_version=4)
    nbformat.validate(nb)
    assert nb.metadata.swmagneto.version == "0.1.0"
    assert nb.metadata.swmagneto.source == filename
    assert all(c.execution_count is None and not c.outputs for c in nb.cells if c.cell_type == "code")

@pytest.mark.parametrize("moment,point,offset", [
    ([1, 2, 3], [1, 1, 2], [0, 0, 0]),
    ([0, 1], [1, 1], [-0.2, 0.1]),
    ([0, 0, 1], [0, 0, 2], [0, 0, 0]),
    ([1, -2, 3], [0.25, 2, -3], [0.1, 0.2, 0.3]),
])
def test_matches_historical_scalar(science, moment, point, offset):
    legacy = definitions(MAIN, ["dipole"], modern=False)["dipole"]
    np.testing.assert_allclose(science["dipole"](moment, point, offset),
                               legacy(moment, point, offset), rtol=2e-14, atol=1e-22)

@pytest.mark.parametrize("dimension", [2, 3])
def test_matches_historical_vectorized(science, dimension):
    rng = np.random.default_rng(86479)
    m = rng.normal(size=dimension)
    r = rng.uniform(0.25, 2, size=(dimension, 11, 7, 3))
    r0 = np.zeros(dimension)
    legacy = definitions(MAIN, ["dipole"], modern=False)["dipole"]
    result = science["dipole"](m, r, r0)
    assert result.shape == r.shape
    np.testing.assert_allclose(result, legacy(m, r, r0), rtol=2e-14, atol=1e-22)

@pytest.mark.parametrize("point,expected", [
    ([0., 0., 1.], [0., 0., 2e-7]),
    ([1., 0., 0.], [0., 0., -1e-7]),
    ([0., 0., 2.], [0., 0., 2e-7/8]),
])
def test_analytic_axis_equator(science, point, expected):
    np.testing.assert_allclose(science["dipole"]([0.,0.,1.], point, [0.,0.,0.]), expected,
                               rtol=1e-14, atol=1e-22)

def test_vertical_specialization(science, loops):
    x, y = np.meshgrid(np.linspace(-1, 1, 20), np.linspace(-1, 1, 20))
    z = np.full_like(x, 0.25)
    expected = science["dipole"]([0, 0, 1], np.stack([x,y,z]), [0,0,0])
    for func in (science["VerticalMagneticDipoleField"], loops["VerticalMagneticDipoleField"]):
        np.testing.assert_allclose(func(x,y,z), expected, rtol=2e-14, atol=1e-22)

def test_in_plane_restriction(science):
    xy = np.array([[1.,2.,3.],[4.,5.,6.]])
    planar = science["dipole"]([0,1], xy, [0,0])
    full = science["dipole"]([0,1,0], np.vstack([xy, np.zeros(3)]), [0,0,0])
    np.testing.assert_allclose(planar, full[:2])
    np.testing.assert_array_equal(full[2], np.zeros(3))

def test_symmetry_scale_translation_and_superposition(science):
    d = science["dipole"]
    m = np.array([1., -2., 3.])
    n = np.array([0.3, 0.8, 1.2])
    p = np.array([1.,2.,4.])
    shift = np.array([4.,5.,6.])
    f = d(m,p,[0,0,0])
    np.testing.assert_allclose(d(m,-p,[0,0,0]),f)
    np.testing.assert_allclose(d(m,2*p,[0,0,0]),f/8)
    np.testing.assert_allclose(d(m,p+shift,shift),f)
    np.testing.assert_allclose(d(m+n,p,[0,0,0]),f+d(n,p,[0,0,0]))

@pytest.mark.parametrize("m,r,r0", [
    ([0,1,0],[0,0,0],[0,0,0]),
    ([0,1],[1,1],[1,1]),
    ([0,1],[1,2,3],[0,0]),
    ([0,1,0],[1,2,3],[0,0]),
    ([0,1,float("nan")],[1,2,3],[0,0,0]),
    ([0,1,0],[1,float("inf"),3],[0,0,0]),
    ([1],[2],[0]),
    ([1,2,3],[[0,1],[0,1],[0,1]],[0,0,0]),
])
def test_bad_inputs(science, m,r,r0):
    with pytest.raises(ValueError):
        science["dipole"](m,r,r0)

@pytest.mark.parametrize("file", [MAIN, LOOPS])
def test_vertical_singularity(file):
    f = definitions(file, ["VerticalMagneticDipoleField"])["VerticalMagneticDipoleField"]
    with pytest.raises(ValueError, match="undefined"):
        f(0,0,0)

def test_loop_geometry(loops):
    x,y,z = loops["MagneticDipoleLoop"]([1.,2.,3.],0.,-90.,.5,nseg=20)
    pts = np.stack([x[0],y[0],z[0]])
    np.testing.assert_allclose(pts[:,0],pts[:,-1],atol=1e-14)
    np.testing.assert_allclose(np.linalg.norm(pts-np.array([[1.],[2.],[3.]]),axis=0),.5)
    np.testing.assert_allclose(z[0],3.)

def test_field_lines(loops):
    y,z = loops["VerticalMagneticDipoleLine"](5.,.2)
    assert y.size == z.size > 2
    assert np.isfinite(y).all() and np.isfinite(z).all()
    coords=loops["MagneticDipoleLine"]([0,0,0],0,-90,[3,5],naz=8,stepSize=.2)
    assert len(coords)==3 and all(len(a)==16 for a in coords)
    assert all(np.isfinite(line).all() for axis in coords for line in axis)

@pytest.mark.parametrize("radius,step", [(0,1),(1,0),(1,-1),(float("nan"),1)])
def test_bad_line_step(loops,radius,step):
    with pytest.raises(ValueError):
        loops["VerticalMagneticDipoleLine"](radius,step)
