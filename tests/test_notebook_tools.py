from pathlib import Path

from scripts.notebook_tools import (
    export_notebook,
    load_notebook,
    notebook_to_python_source,
    replace_in_code_cells,
)


def sample_notebook() -> dict:
    return {
        "cells": [
            {"cell_type": "markdown", "source": ["hello"]},
            {"cell_type": "code", "source": ["x = 1\n", "print(x)\n"]},
            {"cell_type": "code", "source": ["y = 'old'\n"]},
        ]
    }


def test_notebook_to_python_source_exports_only_code_cells():
    source = notebook_to_python_source(sample_notebook())

    assert "# %% [code cell 0]" in source
    assert "x = 1" in source
    assert "# %% [code cell 1]" in source
    assert "y = 'old'" in source
    assert "hello" not in source


def test_replace_in_code_cells_updates_notebook_json(tmp_path: Path):
    path = tmp_path / "demo.ipynb"
    path.write_text(
        '{"cells":[{"cell_type":"code","source":["value = \\"old\\"\\n"]}]}',
        encoding="utf-8",
    )

    replacements = replace_in_code_cells(path, '"old"', '"new"')

    assert replacements == 1
    assert '"new"' in "".join(load_notebook(path)["cells"][0]["source"])


def test_export_notebook_writes_python_mirror(tmp_path: Path):
    notebook_path = tmp_path / "demo.ipynb"
    notebook_path.write_text(
        '{"cells":[{"cell_type":"code","source":["print(123)\\n"]}]}',
        encoding="utf-8",
    )

    output_path = export_notebook(notebook_path, tmp_path / "out")

    assert output_path.name == "demo.py"
    assert "print(123)" in output_path.read_text(encoding="utf-8")
