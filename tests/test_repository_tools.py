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


def test_list_files(tmp_path: Path) -> None:
    (tmp_path / "b.txt").touch()
    (tmp_path / "a.txt").touch()
    (tmp_path / "subdirectory").mkdir()

    tools = RepositoryTools(tmp_path)

    result = tools.list_files()

    assert result == "a.txt\nb.txt"
    # Engineering takeaway: A well-designed test can verify multiple related properties through a single assertion.
    # Behavior	               - Evidence
    # File discovery	       - Both files appear
    # Alphabetical ordering	   - a.txt appears before b.txt
    # Directory exclusion	   - subdirectory is absent
    # Output formatting	       - Filenames are separated by \n


def test_list_files_empty_directory(tmp_path: Path) -> None:
    tools = RepositoryTools(tmp_path)

    assert tools.list_files() == ""


def test_list_files_rejects_path_traversal(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    tools = RepositoryTools(workspace)

    with pytest.raises(ValueError, match="Path is outside workspace"):
        tools.list_files("..")