import pytest

from pathlib import Path

from agent_platform.repository_tools import RepositoryTools


def test_read_file(tmp_path: Path) -> None:
    file = tmp_path / "example.txt"
    file.write_text("Hello agent", encoding="utf-8")

    tools = RepositoryTools(tmp_path)

    assert tools.read_file("example.txt") == "Hello agent"


def test_read_file_rejects_path_traversal(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    private_file = tmp_path / "private.txt"
    private_file.write_text("Secret data", encoding="utf-8")

    tools = RepositoryTools(workspace)

    with pytest.raises(ValueError, match="Path is outside workspace"):
        tools.read_file("../private.txt")