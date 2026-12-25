from collections.abc import Callable
from dataclasses import dataclass

# A dataclass is a Python class designed primarily to hold data. 
# The decorator automatically generates common methods, including __init__().

# <frozen=True> prevents normal modification of attributes after the instance is created.
# Why do we use it? A Decision represents a decision already made during an agent iteration. 
# We want to preserve it rather than accidentally modify it later.

# A Decision represents what the decision-making component returns to the runner during a single iteration.
# Decision.is_final helps the runner determine whether to continue or terminate the loop.
@dataclass(frozen=True)
class Decision:
    content: str
    is_final: bool = False


# The outcome of an entire agent execution, rather than a single iteration.
@dataclass(frozen=True)
class AgentResult:
    output: str
    turns: int
    # The number of turns is valuable for observability, performance analysis and debugging.
    # A high number of turns may indicate inefficiency or difficulty, but does not necessarily mean poor response quality.


# Remember:
# - Decision — outcome of one iteration.
# - AgentResult — outcome of one complete agent run.



# Callable describes the expected input and output types of a function.

# Our policy receives:
# - str: The user's task.
# - tuple[str, ...]: The history of previous iterations.

# Why do we define this? 
# We establish a common interface so that AgentRunner can work with different decision-making implementations without changing its execution loop.
# Later, we can replace this simple Python function with one that communicates with Ollama.
# Policy is a type alias describing the expected interface of our decision-making function.
Policy = Callable[
    [str, tuple[str, ...]], # Input types
    Decision                # Return type
]


class MaxTurnsExceeded(RuntimeError):
    """Raised when an agent does not finish within its turn limit."""



class AgentRunner:
    # Notice that AgentRunner does not create its own policy. Instead, it receives one from outside.
    # This design pattern is called Dependency Injection — providing a component with its dependencies instead of letting it construct them internally.
    # Takeaway: We separate decision-making from execution management.

    # Fake policies make our tests deterministic: we control their decisions without depending on an LLM's unpredictable responses.
    def __init__(self, policy: Policy, max_turns: int = 5) -> None:
        if max_turns < 1:
            raise ValueError("max_turns must be at least 1")

        self.policy = policy
        self.max_turns = max_turns

    def run(self, task: str) -> AgentResult:
        history: list[str] = []
        
        # max_turns=5 allows at most five policy calls, regardless of their execution time.
        for turn in range(1, self.max_turns + 1):
            # passing a tuple instead of the original list a good design decision here 
            # because it prevents the policy from modifying the history. This ensures that the policy can only read the history, 
            # not change it, which is important for maintaining the integrity of the agent's decision-making process.

            # because lists and tuples are both ordered collections, but tuple is immutable, meaning its contents cannot be changed after creation.
            decision = self.policy(task, tuple(history))

            if decision.is_final:
                return AgentResult(decision.content, turn)

            history.append(decision.content)

        raise MaxTurnsExceeded(
            f"Agent exceeded the limit of {self.max_turns} turns"
        )