import pytest

from agent_platform.runner import ToolCall
from agent_platform.tools import ToolRegistry


def echo(text: str) -> str:
    return text


def test_registry_executes_registered_tool() -> None:
    registry = ToolRegistry()
    registry.register("echo", echo)

    result = registry.execute(
        ToolCall("echo", {"text": "Hello"})
    )

    assert result == "Hello"


def test_registry_rejects_duplicate_name() -> None:
    registry = ToolRegistry()
    registry.register("echo", echo)

    with pytest.raises(ValueError, match="Tool already registered"):
        registry.register("echo", echo)


def test_registry_rejects_unknown_tool() -> None:
    registry = ToolRegistry()

    with pytest.raises(ValueError, match="Unknown tool"):
        registry.execute(ToolCall("unknown", {}))