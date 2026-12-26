from collections.abc import Callable

from agent_platform.runner import ToolCall

# Callable[..., str] is a callable with an unspecified parameter signature that returns a string. Different tools can accept different arguments.
ToolFunction = Callable[..., str]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolFunction] = {}
        # in self._tools: The underscore indicates an internal attribute by Python naming convention.

    def register(self, name: str, function: ToolFunction) -> None:
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = function

    def execute(self, call: ToolCall) -> str:
        if call.name not in self._tools:
            raise ValueError(f"Unknown tool: {call.name}")

        function = self._tools[call.name]

        return function(**call.arguments) # ** unpacks the dictionary into keyword arguments, allowing us to call the function with the correct parameters.