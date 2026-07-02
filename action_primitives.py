from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from src.robot_simulation import can_lift, can_reach, is_path_clear
from src.world_state import WorldState, Coordinate

@dataclass
class ActionResult:
    success: bool
    message: str
    updated_state: Optional[WorldState] = None
    data: Dict[str, object] = None

    def __post_init__(self):
        if self.data is None:
            self.data = {}


def navigate_to(destination: Tuple[float, float, float], state: WorldState) -> ActionResult:
    robot = state.get_robot_status()
    if not is_path_clear(robot.position, destination):
        return ActionResult(False, "Path blocked or unknown.", updated_state=state)

    state.update_robot_position(destination)
    return ActionResult(True, f"Navigated to {destination}.", updated_state=state)


def pick_up_object(object_id: str, state: WorldState) -> ActionResult:
    if state.robot.holding is not None:
        return ActionResult(False, "Gripper already holding something.", updated_state=state)

    obj = state.get_object(object_id)
    if obj is None:
        obj = state.resolve_object(object_id)
        if obj is None:
            return ActionResult(False, f"Object '{object_id}' not found or ambiguous.", updated_state=state)

    if not obj.visible:
        return ActionResult(False, f"I cannot see the {obj.name} clearly enough to pick it up.", updated_state=state)

    if not can_reach(state.robot.position, obj.location):
        return ActionResult(False, f"The {obj.name} is out of reach from my current position.", updated_state=state)

    if not can_lift(obj.weight_kg):
        return ActionResult(False, f"The {obj.name} is too heavy for my gripper.", updated_state=state)

    description = f"Picked up '{obj.name}' with care." if obj.fragile else f"Picked up '{obj.name}'."
    state.robot.set_holding(obj.id)
    state.update_object_location(obj.id, state.robot.position)
    return ActionResult(True, description, updated_state=state)


def place_object(object_id: str, destination: Tuple[float, float, float], state: WorldState) -> ActionResult:
    if state.robot.holding != object_id:
        held = state.robot.holding
        return ActionResult(False, f"I am holding '{held}' instead of '{object_id}'.", updated_state=state)

    state.robot.set_holding(None)
    state.update_object_location(object_id, destination)
    return ActionResult(True, f"Placed '{object_id}' at {destination}.", updated_state=state)


def speak(message: str, state: WorldState) -> ActionResult:
    return ActionResult(True, f"Robot says: {message}", updated_state=state)
