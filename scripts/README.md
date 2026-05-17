# Scripts and Notebook Tooling

This directory contains the small amount of repo-specific tooling used to keep the notebooks maintainable.

## Why this exists

The chapter notebooks are the primary teaching artifacts, but raw `.ipynb` JSON is awkward to review, patch, diff, and test. Editing notebooks ad hoc also makes it easy for:

- notebook code and copied Python snippets to drift apart
- one-off fixes to be lost in throwaway patch scripts
- regressions to reappear silently in later chapters
- shared conventions, such as loading models from `notebook_provider.py`, to be applied inconsistently

The tooling here gives the notebooks a repeatable maintenance path:

```text
chapter_notebooks/*.ipynb
        │
        ▼
scripts/notebook_tools.py
        │
        ├── edit notebooks through shared helpers
        ├── export readable Python mirrors
        └── support regression tests
        ▼
scripts/notebook-in-python/*.py
```

The goal is simple: notebooks remain the source of truth, while generated Python mirrors make review and testing much less fragile. The mirror directory is generated output and is intentionally not committed.

## Primary tool: `notebook_tools.py`

`scripts/notebook_tools.py` is the shared utility for notebook maintenance.

### Export one notebook

```bash
python scripts/notebook_tools.py export chapter_notebooks/Chapter_15_Inter_Agent_(A2A).ipynb
```

This writes:

```text
scripts/notebook-in-python/Chapter_15_Inter_Agent_(A2A).py
```

### Export every notebook

```bash
python scripts/notebook_tools.py export-all
```

Use this after changing notebooks so the Python mirrors remain synchronized.

### Programmatic helpers

The module also exposes reusable functions for future maintenance work:

- `load_notebook(path)`
- `save_notebook(path, notebook)`
- `code_cells(notebook)`
- `replace_in_code_cells(path, old, new, count=-1)`
- `notebook_to_python_source(notebook)`
- `export_notebook(path)`
- `export_all_notebooks()`

When changing notebook contents from code, prefer these helpers over creating temporary one-off patch scripts.

## Recommended workflow

When editing any notebook:

1. Update the notebook itself.
2. Prefer repo conventions already established elsewhere:
   - load shared models through `notebook_provider.py`
   - keep notebook-safe async usage (`await ...`) separate from script-style usage (`asyncio.run(...)`)
3. Regenerate Python mirrors:

   ```bash
   python scripts/notebook_tools.py export-all
   ```

4. Run the regression suite:

   ```bash
   python -m pytest -q
   ```

If a recurring failure appears, add a regression test rather than relying on memory.

## Tests

The notebook tooling is covered by:

- `tests/test_notebook_tools.py`
  - verifies the shared conversion/editing helpers
- `tests/test_notebook_regressions.py`
  - checks notebook-specific invariants and confirms every Python mirror is up to date

Current examples of protected behavior include:

- Chapter 15 A2A keeps explicit `AgentSkill` and `AgentCard` objects
- notebook versions use top-level `await` rather than `asyncio.run(...)`
- Chapter 16 classifier responses stay schema-constrained JSON
- every notebook can be exported successfully

## Other scripts in this directory

### Model discovery

- `find-google-api-model.py`
- `available-model-2026-05-17.txt`

These are used to inspect available Gemini models for the configured account.

### Notebook/kernel helpers

- `find-jupyter-kernels.ps1`
- `list-kernel-files.ps1`
- `kill-latest-kernel.ps1`

These are small local utilities for diagnosing or resetting Jupyter kernel state.

### Focused diagnostics

Some scripts may exist temporarily while investigating a notebook issue, but recurring workflows should graduate into `notebook_tools.py` or tests. If a script only served one repair, delete it once the durable tool or regression test exists.

## Dependency note

Development tooling lives in `requirements-dev.txt`, including:

- `pytest`
- `ipykernel>=6,<7`
- notebook execution/formatting helpers

Install dev tools with:

```bash
python -m pip install -r requirements-dev.txt
```

On Windows, the repo currently pins `ipykernel` below 7 because the 7.x line has shown issues with VS Code Jupyter in this workflow.
