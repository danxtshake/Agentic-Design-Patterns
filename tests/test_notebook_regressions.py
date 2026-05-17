from pathlib import Path

from scripts.notebook_tools import load_notebook
from scripts.notebook_tools import export_all_notebooks

ROOT = Path(__file__).resolve().parents[1]


def notebook_source(name: str) -> str:
    notebook = load_notebook(ROOT / "chapter_notebooks" / name)
    return "\n".join(
        "".join(cell.get("source", []))
        for cell in notebook["cells"]
        if cell.get("cell_type") == "code"
    )


def test_a2a_notebook_uses_provider_and_keeps_demo_metadata():
    source = notebook_source("Chapter_15_Inter_Agent_(A2A).ipynb")

    assert "from notebook_provider import get_provider_config, load_local_env" in source
    assert "AgentSkill(" in source
    assert "AgentCard(" in source
    assert "async def start_server_in_background" in source
    assert "uvicorn.Server.serve()" in source or "await server.serve()" in source
    assert "asyncio.run(" not in source


def test_resource_optimization_notebook_uses_structured_classifier_output():
    source = notebook_source("Chapter_16_Resource_Optimization_(OI_Google_Search).ipynb")

    assert '"response_mime_type": "application/json"' in source
    assert '"enum": ["simple", "reasoning", "internet_search"]' in source


def test_all_notebooks_can_be_exported(tmp_path):
    exported = export_all_notebooks(ROOT / "chapter_notebooks", tmp_path)

    assert exported
    assert all(path.exists() for path in exported)
