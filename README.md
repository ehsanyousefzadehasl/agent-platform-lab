# agent-platform-lab
A small platform for running, observing, and evaluating AI coding agents through MCP tools.

The project will progressively add:

- an agent execution loop;
- repository tools exposed through MCP;
- evaluation and tracing;
- Docker packaging;
- Kubernetes deployment;
- human approval and security controls.

## Learning notes

### Unit 1: Basics

We hear a lot these buzz words nowadays, "agents," "LLMs," ...

So, **What is an agent?** This is the first question that I ask for entering this new realm! The easiest-to-understand description that I have found so far is:


>An agent is an LLM that can decide to use tools while working toward a task


And an *AI* agent combines:

>1. An **LLM** model that `selects` **actions**;
>2. **Instructions** defining its objective and constraints;
>3. **Tools** for interacting with external systems;
>4. An **execution loop** that `observes` *results* and chooses the next action.


Here, there is a delicate distinction between **instructions** and **prompts**. We have heard prompt, promptong, prompt engineering, which is delicately different than instructions. 

A **prompt** is the input text or messages provided to an LLM, which is given by the user. However, instructions are the part that tells the LLM how to behave, what its role is, and what contraints to follow, which are usually defined by the developer. For example the following one shows instructions for the agent:

>instructions = """
>You are a repository assistant.
>Help users understand their code.
>Use available tools to inspect files.
>Never modify files without approval.
>"""

And this one is an user prompt:

>user_prompt = "Find all TODOs in this repository."


The LLM receives both and uses them to decide what to do.

One important distinction: instructions influence the LLM's behavior, but **security restrictions** must still be enforced in **Python**, as we will see later.



I personally prefer seeing good practical examples to build intuitions about concepts. To follow that tradition, Let's consider a practical and detailed example for understanding an agent's distinctino from a bare LLM.

Consider the case, we have an LLM and the following question is prompted to it:


>User: What files exist in my Documents folder?
>
>LLM: I do not know!


This is because, the LLM generates text based on what you gave it.

An agent adds the ability for the LLM to take actions using tools and get more data into its response generation. So, if we have an agent, the following process will continue, so we will get the response we want.


>User: asks the same question
>
> ↓
>
>LLM
>
> ↓
>
>LLM `decides`: "I need to inspect that folder" and finds the corresponding tool
>
> ↓
>
>Agent calls **that tool**, for example: list_files(), a python module
>
> ↓
>
>Agent gets the result from that tool and passes it back into the LLM model for preparing the response
>
> ↓
>
>LLM: generates repsonse based on the query and the results from that tool
>
> ↓
>
>**Answer**

So, now it is clear for us why:

>Agent is an LLM that can decide to use tools while working toward a task.


In the next step, the question that comes up is: what is actually a **tool**?

>A tool is a function that an agent can call to interact with something outside the LLM. 

For example for our need for the earlier example:

```python
# Source - https://stackoverflow.com/a/3207973
# Posted by pycruft, modified by community. See post 'Timeline' for change history
# Retrieved 2026-10-19, License - CC BY-SA 4.0

from os import listdir
from os.path import isfile, join


def list_files(mypath):
    onlyfiles = [f for f in listdir(mypath) if isfile(join(mypath, f))]
    return onlyfiles
```

So, to wrapup what we learned so far:


>- LLM: Decides which tool to use.
>- Tool: Performs the actual operation.
>- Agent: Coordinates the process.


In the next step, we reach to the **agent loop**! This loop lets an LLM to make multiple decisions in an interactive way with tools and their results until it completes a task. For example, the user asks: "find TODOs in my README file in the files I shared with you," then:


>1. LLM decides → read_file("README.md")
>2. Tool executes → returns file contents
>3. LLM examines contents
>4. LLM decides → return final answer
>5. Agent stops


Because after each tool execution, the LLM gets another opportunity to decide what to do next, which is called an action. For example an LLM can have tool action or final action.


>An Action describes a decision. It does not execute anything itself.


So, the agent loop takes care of that action and consumes it. The loop checks the action's type, and calls the appropriate tool.

So, now the next concept in this constellation is **tool executor**.

A tool executor is the part of the agent loop that runs the tool requested by the LLM. For example"

```python
if action.kind == "tool":
    result = execute_tool(
        action.name,
        action.arguments
    )
```

Then, the result of the tool is passed to the LLM via the agent loop.


>The executor should only allow approved tools (via **tool registery**), not arbitrary functions (like Python functions generated by LLM. We must never give permission for executing those generated functions! Letting LLM execute its generated scripts does not sound secure at all!).


The LLM might request a dangerous operation, such as deleting files. The tool executor acts as a controlled boundary, allowing only permitted operations.

A tool registry is a collection of tools that our agent is allowed to use. A registry is one layer of protection; registered tools still need appropriate permissions and input validation.


For remaining on the secure and safe side of the story, besides tool registry, defining a workspace boundary is a necessity.


>The restriction must be enforced by the tool's code, not merely described in the LLM's instructions. Stronger isolation may also require operating-system permissions or sandboxing.


And security should never ever be handled via prompting:


>Security must be enforced by code, not just by prompts.

Here is where MCP comes into the game.

#### Model Concept Protocol (MCP)

MCP is a standard protocol that lets AI applications connect to external tools and data sources.

Without MCP, we might integrate each tool directly into our agent. With MCP, tools can be provided by a separate MCP server.


![MCP](assets/MCP.png)

Why use MCP? We can connect different agents to the same tools through a standardized interface rather than building a custom integration for each one.

>MCP doesn't automatically make tools safe; **workspace restrictions and permissions** still matter.

There are two important components:

>MCP Server: Exposes tools
>MCP Client: Connects to the server, discovers **available tools**, and *requests* their execution



>**Important**: An MCP server doesn't have to run on a different computer. It can be a local process.






#### A tool schema
It describes a tool so the LLM knows:
- What the tool does
- What arguments it accepts
- Which arguments are required

For example, the read_file tool's schema could be sth like as follows:

```jsonc
{
    "name": "read_file", // Tool identifier
    "description": "Read a file from the repository",  // Tool purpose
    "inputSchema": { // Defines the structure of the tool's arguments
        "type": "object", // Arguments must be a JSON object (like a Python dictionary)
        "properties": { // Defines the accepted argument names and their schemas
            "path": { // Argument name
                "type": "string" // Argument value must be a string
            } 
        },
        "required": ["path"] // Arguments that must be provided
    }
}

// Example arguments
{"path": "README.md"}
```

The LLM can use this information to generate a tool request such as:

```python
read_file(path="README.md")
```

> **Takeaway**: A tool schema defines the contract between the agent and the tool.


>**Important**: The schema describes the tool's interface. The actual Python implementation performs the operation and enforces security restrictions.


Tool discovery is the process through which an MCP client discovers available tools and their schemas from one or more MCP servers. The agent makes these tool definitions available to the LLM, which then decides which tool to use for the given task.

```
Agent connects to MCP server
              ↓
Client requests: tools/list
              ↓
Server responds:
  - read_file
  - list_files
  - search_files
```

> **Why is this useful?** We don't have to hardcode every tool into the agent. MCP servers can advertise their capabilities.



#### Agent runner: Design concepts

| Concept | Meaning |
|---|---|
| Dataclass | A Python class that simplifies structured data storage. |
| Decision | Represents a decision made in a single agent iteration. |
| AgentResult | Represents the final output and execution statistics of an agent run. |
| Immutability | Prevents accidental modification of recorded data. |
| Policy | Defines the interface for the agent's decision-making function. |
| Dependency injection | Providing dependencies externally rather than constructing them internally. |
| History | Previous iteration results, passed to the policy as an immutable tuple. |
| Bounded execution | Limiting the number of iterations to prevent indefinite execution. |
| Custom exception | Identifying and handling a specific failure, such as exceeding the turn limit. |

> **Takeaway:** The policy makes decisions, while the runner coordinates
> execution. This separation allows us to replace the decision-making
> implementation without modifying the execution loop.

**Important:** A turn limit restricts the number of iterations, not the
execution time. The number of turns is useful for observability and
performance analysis but does not directly indicate response quality.


### Unit 2: Installable package and CLI

**pyproject.toml** defines project metadata, dependencies, build configuration, and executable commands. The src/ layout prevents accidental imports from the repository root.

```
The [project.scripts] entry creates the agent-platform terminal command.
```

The project uses the `src/` layout so application imports come from the installed
package rather than accidentally resolving against files in the repository root.

`pyproject.toml` provides one place for package metadata, dependencies, build
configuration, test configuration, and CLI entry points.


```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
agent-platform "inspect the repository"
```

In Linux/ Mac, it is different:

```
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

Question:

```
Why use an installable package instead of running loose Python scripts?
```

Answer:

```
It provides reproducible dependencies, stable imports, testable modules, and a defined command-line interface suitable for deployment.
```

### Unit 3: Build a bounded agent loop

An agent repeatedly asks a model for the next action until it produces a final answer. A turn limit prevents infinite or excessively expensive execution.


### Workspace boundaries
Let's start with remembering:

> An agent should not be allowed to access arbitrary files on your computer.

A **workspace** is a designated directory within which the agent is permitted to operate.

> A **path traversal** occurs when a supplied path attempts to access files outside the intended directory, for example using ../.



### Python tips

All of the code is read and commented for making it easier for the human to read and understand it. 

> Reading a code and understanding and confirming the changes to be applied by AI is one of the skills to learn these days and this is what I practice in this repository.

I started this part while being in the middle of implementing tool registery. I keep asking questions about different Python syntax and implementation decisions and enumerate those here.

1. We rejected duplicate tool registerations and raised an exception. The reason is that without check, a second registeration would silently overwrite the first one in the dictionary.

2. `collections` and `collection.abs` difference.
a. `collections` provides specialized containers such as `deque`, `Counter` and `defaultdict`.
b. `collections.abc` provides abstract base classes (ABCs) describing interfaces and expected behaviours of objects.

Examples from `collections.abc`:
- Callable — an object that can be called.
- Iterable — an object that can be iterated over.
- Mapping — an object providing a mapping between keys and values.
We use **Callable** to describe **the interface of tool functions**.


3. `**` unpacks the dictionary into keyword arguments, allowing us to call the function with the correct parameters. Remember:  `return function(**call.arguments)`

4. **Integration test** is a test verifying that multiple components work correctly together, whereas a **unit test** verifies individual components in isolation.

5. There is a distinction between referencing a callable and invoking it. 

```python
registry.execute        # Reference to a bound method
registry.execute(call)  # Execute the method and obtain its result
```

6. Two important engineering principles:
    a. **Least privilege**: Give an agent only the tools and permissions necessary for its task.
    b. **Separation of concerns**: `RepositoryTools` implements functionality; `ToolRegistry` controls which functionality is exposed.

Different agents can therefore have different tool registries and workspace permissions, configured by the application.

7. **pytest fixture**: A fixture provides resources or setup required by a test. `tmp_path` is a built-in pytest fixture that automatically provides a unique temporary directory for each test function. So, we do not need to create or manage that directory ourselves.

8. Three types of tests:
    a. **Positive**: The purpose is verifying expected behavior. E.g., 	Directory containing files
    b. **Negative**: The purpose is verifying rejection of invalid requests. E.g., Accessing outside the workspace
    c. **Edge Case**: The purpose is verifying unusual or boundary conditions. E.g., Empty directory

9.