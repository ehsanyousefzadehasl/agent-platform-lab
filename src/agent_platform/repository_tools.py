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

    # path: str = "." defaults to the workspace root.
    def list_files(self, path: str = ".") -> str:
        directory = self._resolve_path(path)

        # iterdir() iterates over the entries in the directory, returning Path objects for each entry.
        # is_symlink() checks if the entry is a symbolic link, and is_file() checks if it's a regular file.
        files = [
            # relative_to produces a workspace-relative path
            # as_posix() converts the Path object to a string with forward slashes, which is a common format for file paths.
            entry.relative_to(self.workspace).as_posix()
            for entry in directory.iterdir()
            if not entry.is_symlink() and entry.is_file()
        ]

        # Python's iterdir() provides no guaranteed ordering, which is why we explicitly sort the results. So we must sort for having deterministic output, especially for testing purposes.
        return "\n".join(sorted(files)) # 	combines filenames into one string, and sorted ensures predictable ordering

        # we return a single string from list_files() instead of returning a Python list[str], even though a list might seem more natural
        # by doing this, we are respecting our existing interface contract.
        # ToolExecutor = Callable[[ToolCall], str]
        # history: list[str] = []