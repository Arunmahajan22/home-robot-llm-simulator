# Home Robot LLM

A simulated home robot system that turns natural language commands into safe, verified actions. The robot operates in a small apartment, tracks a dynamic world state, and uses a decision layer around an LLM to keep behavior safe.

## What this project does

You can give the robot commands such as:

- `Move to the kitchen`
- `Pick up the cup`
- `Place the cup in the living room`
- `Bring me the cup from the kitchen`

The system interprets the command, plans the actions, and executes them only when the current state allows it.

## Architecture

- `src/reasoning_layer.py`: parses natural language into structured intents
- `src/planning_layer.py`: turns intents into action sequences
- `src/execution_layer.py`: runs actions with safety checks and recovery
- `src/world_state.py`: stores robot, object, and room state
- `src/robot_simulation.py`: simulates apartment layout and reachability
- `src/action_primitives.py`: defines safe robot primitives
- `src/main.py`: starts the interactive simulator

## Decision strategy

The system follows a simple three-step control loop:

1. Reasoning: interpret the user's command, extract the target object or room, and ask for clarification if the request is ambiguous.
2. Planning: turn that intent into a safe sequence of actions such as navigate, pick up, place, bring, or speak.
3. Execution: run each action only if the current world state satisfies the required preconditions, such as reachability, object presence, and valid destinations.

This design keeps language understanding, task planning, and safe execution separate while still allowing the robot to behave coherently in a simulated home environment.

## Quick start

### 1. Create a Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Set your Anthropic API key

If you want the reasoning layer to use Claude, set:

```powershell
$env:ANTHROPIC_API_KEY="your-api-key-here"
```

If the API key is not set, the project can still fall back to its built-in parser logic.

### 3. Run the simulator

```powershell
python -m src.main
```

Then type commands such as:

```text
Move to the kitchen
Pick up the cup
Place the cup in the kitchen
Bring me the cup from the kitchen
exit
```

## Goals

- Parse natural language safely
- Ask for clarification on ambiguous requests
- Validate actions against state and constraints
- Recover from failures before asking for help

## Testing

The project includes automated tests under the `tests` folder.

To run them, use:

```powershell
pytest tests
```

This command runs all test files in the `tests` directory and checks that the parser, planner, and execution flow still behave correctly.

