from __future__ import annotations

from typing import Dict, Optional

from src.action_primitives import ActionResult, navigate_to, pick_up_object, place_object, speak
from src.robot_simulation import ROOMS, USER_LOCATION
from src.world_state import WorldState

class ExecutionEngine:
    def __init__(self) -> None:
        self.max_retries = 2

    def execute_action(self, action: Dict[str, object], state: WorldState) -> ActionResult:
        action_type = action.get("type")

        if action_type == "navigate":
            destination = action.get("destination")
            return self._navigate(destination, state)

        if action_type == "navigate_to_target":
            target = action.get("target")
            return self._navigate_to_target(target, state)

        if action_type == "pick_up":
            return self._pick_up(action.get("target"), state)

        if action_type == "place":
            return self._place(action.get("target"), action.get("destination"), state)

        if action_type == "speak":
            return speak(str(action.get("message", "")), state)

        return ActionResult(False, f"Unknown action type: {action_type}", updated_state=state)

    def _navigate(self, destination: Optional[str], state: WorldState) -> ActionResult:
        if destination is None:
            return ActionResult(False, "No destination provided.", updated_state=state)

        room = str(destination)
        if room == "user":
            return navigate_to(USER_LOCATION, state)

        bounds = ROOMS.get(room)
        if bounds is None:
            return ActionResult(False, f"Unknown destination '{room}'.", updated_state=state)

        (x1, y1), (x2, y2) = bounds
        midpoint = ((x1 + x2) / 2.0, (y1 + y2) / 2.0, 0.0)
        return navigate_to(midpoint, state)

    def _navigate_to_target(self, target: Optional[str], state: WorldState) -> ActionResult:
        if target is None:
            return ActionResult(False, "No target provided for navigation.", updated_state=state)

        obj = state.resolve_object(str(target))
        if obj is None:
            return ActionResult(False, f"Target '{target}' is not known or is ambiguous.", updated_state=state)
        return navigate_to(obj.location, state)

    def _pick_up(self, target: Optional[str], state: WorldState) -> ActionResult:
        if target is None:
            return ActionResult(False, "No target provided for pick up.", updated_state=state)

        last_result: Optional[ActionResult] = None
        for attempt in range(1, self.max_retries + 1):
            result = pick_up_object(str(target), state)
            if result.success:
                return result
            last_result = result
        return ActionResult(False, f"Pick up failed after {self.max_retries} attempts: {last_result.message}", updated_state=state)

    def _place(self, target: Optional[str], destination: Optional[str], state: WorldState) -> ActionResult:
        if target is None or destination is None:
            return ActionResult(False, "Missing target or destination for place.", updated_state=state)

        room = str(destination)
        if room == "user":
            return place_object(str(target), USER_LOCATION, state)

        bounds = ROOMS.get(room)
        if bounds is None:
            return ActionResult(False, f"Unknown placement destination '{room}'.", updated_state=state)

        (x1, y1), (x2, y2) = bounds
        drop_point = ((x1 + x2) / 2.0, (y1 + y2) / 2.0, 0.0)
        return place_object(str(target), drop_point, state)
