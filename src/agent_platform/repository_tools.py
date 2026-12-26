# - Path: Python's object-oriented interface for filesystem paths.
from pathlib import Path


class RepositoryTools:
    def __init__(self, workspace: Path) -> None:
        # - resolve(): Converts a path into an absolute, 
        # normalized path, resolving symbolic links and .. components.
        self.workspace = workspace.resolve()

        if not self.workspace.is_dir():
            raise ValueError("Workspace must be a directory")

    def read_file(self, path: str) -> str:
        target = self._resolve_path(path)
        return target.read_text(encoding="utf-8")



    def _resolve_path(self, path: str) -> Path:
        # The / operator of Path joins filesystem paths.
        # Without resolving first, a purely textual path comparison could incorrectly consider this path to be inside the workspace.
        target = (self.workspace / path).resolve()

        # Checks whether the resolved target is within our workspace.
        # This is a basic security control, not a complete filesystem sandbox.
        if not target.is_relative_to(self.workspace):
            raise ValueError("Path is outside workspace")

        return target