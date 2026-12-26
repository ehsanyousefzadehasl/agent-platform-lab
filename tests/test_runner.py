import pytest

from agent_platform.runner import (
    AgentRunner,
    Decision,
    MaxTurnsExceeded,
    ToolCall,
)

from agent_platform.tools import ToolRegistry


# This test verifies whether the runner correctly performs multiple iterations and returns the final result.
def test_runner_returns_final_answer() -> None:
    def policy(task: str, history: tuple[str, ...]) -> Decision:
        if not history:
            return Decision("Repository inspected")
        return Decision(f"Completed: {task}", is_final=True)

    result = AgentRunner(policy).run("inspect the repository")

    assert result.output == "Completed: inspect the repository"
    assert result.turns == 2


# Here, we deliberately provide a policy that never returns a final decision.

# This is an example of negative testing: verifying that our system handles failure conditions correctly, rather than only testing successful execution.
def test_runner_enforces_turn_limit() -> None:
    # It is an unfinished policy since it does not have a termination condition. It always returns a non-final decision (there is not is_final=True).
    def unfinished_policy(
        task: str, history: tuple[str, ...]
    ) -> Decision:
        return Decision("Still working")

    runner = AgentRunner(unfinished_policy, max_turns=2)

    # pytest.raises() verifies that the specified exception is raised when executing the code inside its block.
    # pytest.raises() expects a particular exception. If that exception is not raised, the test fails.
    with pytest.raises(MaxTurnsExceeded):
        runner.run("inspect the repository")


# The test should verify that constructing an AgentRunner with max_turns=0 raises ValueError.
def test_runner_rejects_invalid_turn_limit() -> None:
    def policy(task: str, history: tuple[str, ...]) -> Decision:
        return Decision("Still working")

    with pytest.raises(ValueError, match="max_turns must be at least 1"):
        AgentRunner(policy, max_turns=0)


# This tests the interaction between our runner, policy and executor without requiring an actual LLM or MCP server.
def test_runner_executes_tool() -> None:

    tool_call = ToolCall(
        name="read_file",
        arguments={"path": "README.md"}
    )

    def policy(task: str, history: tuple[str, ...]) -> Decision:
        if not history:
            return Decision("Inspect file", tool_call=tool_call)

        return Decision(history[-1], is_final=True)

    def executor(call: ToolCall) -> str:
        # This assertion below verifies that the runner passes the correct tool name and arguments to the executor.
        assert call == tool_call
        return "Found three TODOs"

    result = AgentRunner(
        policy=policy,
        tool_executor=executor
    ).run("Find TODOs")

    assert result.output == "Found three TODOs"
    assert result.turns == 2


# Test missing tool executor
def test_runner_rejects_tool_call_without_executor() -> None:

    def policy(task: str, history: tuple[str, ...]) -> Decision:
        return Decision(
            content="Inspect file",
            tool_call=ToolCall("read_file", {"path": "README.md"})
        )

    with pytest.raises(RuntimeError, match="No tool executor configured"):
        AgentRunner(policy=policy).run("Find TODOs")


def test_runner_with_tool_registry() -> None:

    def echo(text: str) -> str:
        return text

    registry = ToolRegistry()
    registry.register("echo", echo)

    def policy(task: str, history: tuple[str, ...]) -> Decision:
        if not history:
            return Decision(
                content="Use echo",
                tool_call=ToolCall("echo", {"text": task})
            )

        return Decision(history[-1], is_final=True)

    runner = AgentRunner(
        policy=policy,
        tool_executor=registry.execute
    )

    result = runner.run("Hello agent")

    assert result.output == "Hello agent"
    assert result.turns == 2