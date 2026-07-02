from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.robot_simulation import ROOM_NAMES
from src.world_state import WorldState
from src.reasoning_layer import ActionIntent

PrimitiveAction = Dict[str, Any]

ROOM_SYNONYMS = {
    "living room": "living_room",
    "living_room": "living_room",
    "livingroom": "living_room",
    "kitchen": "kitchen",
    "bedroom": "bedroom",
    "user": "user",
}

class TaskPlanner:
    def decompose_intent(self, intent: ActionIntent, world_state: WorldState) -> List[PrimitiveAction]:
        actions: List[PrimitiveAction] = []

        if intent.action == "clarify":
            return [{"type": "speak", "message": intent.clarification or "Can you clarify that?"}]

        if intent.action == "move":
            room = self.resolve_room(intent.destination)
            if room is None:
                return [{"type": "speak", "message": "I need a clear room or location to move to."}]
            actions.append({"type": "navigate", "destination": room})
            return actions

        if intent.action == "pick_up":
            if not intent.target:
                return [{"type": "speak", "message": "Which object should I pick up?"}]
            actions.append({"type": "navigate_to_target", "target": intent.target})
            actions.append({"type": "pick_up", "target": intent.target})
            return actions

        if intent.action == "place":
            if not intent.target or not intent.destination:
                return [{"type": "speak", "message": "I need a target and a destination to place the item."}]
            room = self.resolve_room(intent.destination)
            if room is None:
                return [{"type": "speak", "message": "I do not know that destination. Please name a room."}]
            actions.append({"type": "navigate", "destination": room})
            actions.append({"type": "place", "target": intent.target, "destination": room})
            return actions

        if intent.action == "bring":
            if not intent.target:
                return [{"type": "speak", "message": "Which object should I bring?"}]
            room = self.resolve_room(intent.destination or "user")
            if room is None:
                return [{"type": "speak", "message": "Please tell me where to bring the object."}]
            actions.append({"type": "navigate_to_target", "target": intent.target})
            actions.append({"type": "pick_up", "target": intent.target})
            actions.append({"type": "navigate", "destination": room})
            actions.append({"type": "place", "target": intent.target, "destination": room})
            return actions

        if intent.action == "speak":
            message = intent.parameters.get("message", "I am ready.")
            actions.append({"type": "speak", "message": message})
            return actions

        return [{"type": "speak", "message": "I cannot understand that request yet."}]

    def resolve_room(self, room_name: Optional[str]) -> Optional[str]:
        if room_name is None:
            return None
        key = room_name.strip().lower()
        if key in ROOM_SYNONYMS:
            return ROOM_SYNONYMS[key]
        if key in ROOM_NAMES:
            return key
        return None
