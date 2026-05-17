"""Small utilities for editing and exporting repo notebooks consistently."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = REPO_ROOT / "chapter_notebooks"
PYTHON_MIRROR_DIR = REPO_ROOT / "scripts" / "notebook-in-python"


def load_notebook(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_notebook(path: Path, notebook: dict) -> None:
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def code_cells(notebook: dict) -> list[str]:
    return [
        "".join(cell.get("source", []))
        for cell in notebook["cells"]
        if cell.get("cell_type") == "code"
    ]


def replace_in_code_cells(path: Path, old: str, new: str, *, count: int = -1) -> int:
    notebook = load_notebook(path)
    replacements = 0

    for cell in notebook["cells"]:
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        if old not in source:
            continue

        max_count = count - replacements if count >= 0 else -1
        updated = source.replace(old, new, max_count)
        replacements += source.count(old) if max_count == -1 else min(source.count(old), max_count)
        cell["source"] = [line + "\n" for line in updated.splitlines()]

        if count >= 0 and replacements >= count:
            break

    if replacements:
        save_notebook(path, notebook)
    return replacements


def notebook_to_python_source(notebook: dict) -> str:
    chunks: list[str] = []
    code_index = 0
    for cell in notebook["cells"]:
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", [])).rstrip()
        chunks.append(f"# %% [code cell {code_index}]\n{source}\n")
        code_index += 1
    return "\n".join(chunks).rstrip() + "\n"


def export_notebook(path: Path, output_dir: Path = PYTHON_MIRROR_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{path.stem}.py"
    output_path.write_text(
        notebook_to_python_source(load_notebook(path)),
        encoding="utf-8",
    )
    return output_path


def export_all_notebooks(
    notebook_dir: Path = NOTEBOOK_DIR,
    output_dir: Path = PYTHON_MIRROR_DIR,
) -> list[Path]:
    return [export_notebook(path, output_dir) for path in sorted(notebook_dir.glob("*.ipynb"))]


def iter_notebooks(paths: Iterable[str]) -> list[Path]:
    return [Path(path) for path in paths]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    export_one = subparsers.add_parser("export", help="Export one notebook to Python.")
    export_one.add_argument("notebook")
    export_one.add_argument("--output-dir", default=str(PYTHON_MIRROR_DIR))

    export_all = subparsers.add_parser("export-all", help="Export every chapter notebook.")
    export_all.add_argument("--notebook-dir", default=str(NOTEBOOK_DIR))
    export_all.add_argument("--output-dir", default=str(PYTHON_MIRROR_DIR))

    args = parser.parse_args()
    if args.command == "export":
        print(export_notebook(Path(args.notebook), Path(args.output_dir)))
    elif args.command == "export-all":
        for path in export_all_notebooks(Path(args.notebook_dir), Path(args.output_dir)):
            print(path)


if __name__ == "__main__":
    main()
