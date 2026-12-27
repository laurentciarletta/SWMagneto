"""Execute a trusted project notebook in a fresh terminal IPython process.

This is a non-ZMQ fallback for environments where Jupyter cannot bind sockets.
Rich outputs are captured and discarded; this does not validate the browser UI.
"""
import argparse
from pathlib import Path
import sys
import nbformat
from IPython.terminal.interactiveshell import TerminalInteractiveShell
from IPython.utils.capture import capture_output

def run(path, extra_code=""):
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    shell = TerminalInteractiveShell.instance()
    cells = [(i, c.source) for i, c in enumerate(notebook.cells) if c.cell_type == "code"]
    if extra_code:
        cells.append(("assertions", extra_code))
    rich_count = 0
    for i, source in cells:
        with capture_output(stdout=True, stderr=True, display=True) as captured:
            result = shell.run_cell(source, store_history=False)
        rich_count += len(captured.outputs)
        stderr, stdout = captured.stderr, captured.stdout
        if not result.success or "Traceback (most recent call last)" in stdout + stderr:
            print(f"{Path(path).name}: cell {i} FAILED\n{stdout}\n{stderr}", file=sys.stderr)
            # Avoid dumping huge rich MIME outputs.
            if result.error_before_exec:
                print(repr(result.error_before_exec), file=sys.stderr)
            if result.error_in_exec:
                print(repr(result.error_in_exec), file=sys.stderr)
            return 1
        if stderr.strip():
            print(f"{Path(path).name}: cell {i} stderr: {stderr[:1000]}")
        print(f"{Path(path).name}: cell {i} OK ({len(captured.outputs)} rich outputs)")
    print(f"{Path(path).name}: {len(cells)} code cells OK, {rich_count} rich outputs captured")
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--extra-code", default="")
    args = parser.parse_args()
    return run(args.notebook, args.extra_code)

if __name__ == "__main__":
    raise SystemExit(main())
