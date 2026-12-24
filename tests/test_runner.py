import pytest

from agent_platform.runner import (
    AgentRunner,
    Decision,
    MaxTurnsExceeded,
)


def test_runner_returns_final_answer() -> None:
    def policy(task: str, history: tuple[str, ...]) -> Decision:
        if not history:
            return Decision("Repository inspected")
        return Decision(f"Completed: {task}", is_final=True)

    result = AgentRunner(policy).run("inspect the repository")

    assert result.output == "Completed: inspect the repository"
    assert result.turns == 2


def test_runner_enforces_turn_limit() -> None:
    def unfinished_policy(
        task: str, history: tuple[str, ...]
    ) -> Decision:
        return Decision("Still working")

    runner = AgentRunner(unfinished_policy, max_turns=2)

    with pytest.raises(MaxTurnsExceeded):
        runner.run("inspect the repository")