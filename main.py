from __future__ import annotations

import os
from typing import List

from src.execution_layer import ExecutionEngine
from src.planning_layer import TaskPlanner
from src.reasoning_layer import ActionIntent, ReasoningLayer
from src.world_state import ObjectProperties, WorldState


class RobotController:
    def __init__(self):
        self.reasoner = ReasoningLayer()
        self.planner = TaskPlanner()
        self.executor = ExecutionEngine()
        self.state = self._load_default_world_state()

    def _load_default_world_state(self) -> WorldState:
        state = WorldState()
        state.add_object(ObjectProperties(id="cup", name="cup", location=(1.0, 1.0, 0.0), fragile=True, material="ceramic", weight_kg=0.4))
        state.add_object(ObjectProperties(id="book", name="book", location=(4.0, 0.5, 0.0), fragile=False, material="paper", weight_kg=0.8))
        state.add_object(ObjectProperties(id="plant", name="plant", location=(0.5, 4.0, 0.0), fragile=False, material="plastic", weight_kg=1.0))
        state.update_robot_position((2.5, 1.5, 0.0))
        return state

    def process_command(self, command_text: str) -> str:
        intent = self.reasoner.parse_command(command_text, self.state)
        if intent.action == "clarify":
            return intent.clarification or "I need more information."

        primitive_actions = self.planner.decompose_intent(intent, self.state)
        if not primitive_actions:
            return "I did not get a valid plan from that request."

        results: List[str] = []
        for primitive in primitive_actions:
            result = self.executor.execute_action(primitive, self.state)
            self.state = result.updated_state or self.state
            results.append(result.message)
            if not result.success:
                break

        return "\n".join(results)

    def report_state(self) -> str:
        robot = self.state.robot
        object_states = [f"{obj.id}@{obj.location} visible={obj.visible}" for obj in self.state.objects.values()]
        return f"Robot: pos={robot.position} holding={robot.holding}\nObjects:\n" + "\n".join(object_states)


def main() -> None:
    print("Home Robot LLM simulator")
    print("Type a command, or 'exit' to quit.")
    controller = RobotController()
    while True:
        command = input("Command> ")
        if not command or command.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        response = controller.process_command(command)
        print(response)
        print(controller.report_state())


if __name__ == "__main__":
    main()
