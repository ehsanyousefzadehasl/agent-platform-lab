from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    content: str
    is_final: bool = False


@dataclass(frozen=True)
class AgentResult:
    output: str
    turns: int


Policy = Callable[[str, tuple[str, ...]], Decision]


class MaxTurnsExceeded(RuntimeError):
    """Raised when an agent does not finish within its turn limit."""


class AgentRunner:
    def __init__(self, policy: Policy, max_turns: int = 5) -> None:
        if max_turns < 1:
            raise ValueError("max_turns must be at least 1")

        self.policy = policy
        self.max_turns = max_turns

    def run(self, task: str) -> AgentResult:
        history: list[str] = []

        for turn in range(1, self.max_turns + 1):
            decision = self.policy(task, tuple(history))

            if decision.is_final:
                return AgentResult(decision.content, turn)

            history.append(decision.content)

        raise MaxTurnsExceeded(
            f"Agent exceeded the limit of {self.max_turns} turns"
        )