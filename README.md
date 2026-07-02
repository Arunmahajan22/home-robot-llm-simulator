# Home Robot LLM

A simulated home robot system that turns natural language commands into safe, verified actions. The robot operates in a small apartment, tracks a dynamic world state, and uses a decision layer around an LLM to keep behavior safe.

## Architecture

- `src/reasoning_layer.py`: Claude LLM integration for intent extraction
- `src/planning_layer.py`: Task decomposition and action sequence planning
- `src/execution_layer.py`: Action execution with precondition checks and recovery
- `src/world_state.py`: World model for the robot, objects, and environment
- `src/robot_simulation.py`: Apartment layout and physics-like reachability rules
- `src/action_primitives.py`: Safe primitives for move, pick up, place, and speak
- `src/main.py`: Orchestrator and entry point

## Decision strategy

The system follows a simple three-step control loop:

1. Reasoning: interpret the user's command, extract the target object or room, and ask for clarification when the request is ambiguous.
2. Planning: turn that intent into a safe sequence of actions such as navigate, pick up, place, bring, or speak.
3. Execution: run each action only if the current world state satisfies the required preconditions, such as reachability, object presence, and valid destinations.

This design keeps language understanding, task planning, and safe execution separate while still allowing the robot to behave coherently in a simulated home environment.

## Quick start

1. Create a Python environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Set `ANTHROPIC_API_KEY` in the environment for Claude.
3. Run the main controller:
   ```powershell
   python -m src.main
   ```

## Goals

- Parse natural language safely
- Ask for clarification on ambiguous requests
- Validate actions against state and constraints
- Recover from failures before asking for help

## Testing

```powershell
pytest tests
```
