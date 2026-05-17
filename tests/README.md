# Tests

This directory contains lightweight regression tests for the notebook maintenance workflow.

## Source of truth

The chapter notebooks in `chapter_notebooks/` are the source of truth.

The generated Python files in `scripts/notebook-in-python/` are **mirrors for easier review**, not the canonical version of the content. The current workflow is:

```text
chapter_notebooks/*.ipynb
        │
        ├── inspected directly by tests
        └── exported to Python by scripts/notebook_tools.py
```

There is currently **no Python → notebook reverse sync** tool. Editing a generated `.py` mirror does not update the original notebook unless the notebook itself is changed separately.

## Test files

### `test_notebook_tools.py`

Unit-tests the reusable helpers in `scripts/notebook_tools.py`.
- tests the utility code in scripts/notebook_tools.py
- e.g. “can this exporter turn notebook JSON into Python correctly?”

It checks that:

- only code cells are exported into Python mirrors
- text replacement in notebook code cells updates notebook JSON correctly
- a notebook can be exported to a `.py` mirror

These tests protect the tooling itself.

```ascii
.ipynb is source of truth
        ↓
tests inspect .ipynb
        ↓
notebook_tools exports .py mirrors
```

### `test_notebook_regressions.py`

Regression-tests notebook behavior that has already broken during maintenance.

- reads the actual .ipynb notebooks
- checks notebook invariants directly
- also verifies every notebook can be exported to Python

Current checks include:

- the Chapter 15 A2A notebook keeps explicit `AgentSkill` and `AgentCard` examples
- the Chapter 15 A2A notebook uses notebook-safe async server patterns instead of `asyncio.run(...)`
- the Chapter 16 resource-optimization notebook keeps structured JSON output for the classifier
- every notebook can be exported successfully through the shared notebook exporter

These tests protect notebook invariants directly by reading the `.ipynb` files.

## Running the tests

From the repository root:

```bash
python -m pytest -q
```

## When to add a new regression test

Add one when:

- a notebook bug was subtle enough to reappear later
- a shared repo convention should not drift, such as loading models through `notebook_provider.py`
- a notebook has an important teaching shape that should remain visible

The test should capture the smallest durable invariant, not every line of a notebook cell.

## Relationship to exported Python mirrors

Use the mirrors to:

- read notebook code more easily
- review generated code in a normal editor
- inspect notebooks without parsing raw `.ipynb` JSON

Do **not** assume the mirrors are authoritative. If you change a notebook, regenerate the mirrors with:

```bash
python scripts/notebook_tools.py export-all
```

If you want a future workflow where `.py` mirrors are edited first and then synced back into `.ipynb`, that would require a separate reverse-conversion tool and a different set of tests.
