from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Optional

try:
    from anthropic import Anthropic, HUMAN_PROMPT, AI_PROMPT
except ImportError:
    Anthropic = None
    HUMAN_PROMPT = ""  # type: ignore
    AI_PROMPT = ""  # type: ignore

from src.robot_simulation import ROOM_NAMES
from src.world_state import WorldState

ALLOWED_ACTIONS = {"move", "pick_up", "place", "speak", "bring", "clarify"}
KNOWN_OBJECTS = ["cup", "book", "plant", "vase", "remote"]
ROOM_SYNONYMS = {
    "living room": "living_room",
    "living_room": "living_room",
    "livingroom": "living_room",
    "kitchen": "kitchen",
    "bedroom": "bedroom",
    "user": "user",
}

@dataclass
class ActionIntent:
    action: str
    target: Optional[str] = None
    destination: Optional[str] = None
    parameters: Dict[str, object] = None
    clarification: Optional[str] = None
    raw_text: Optional[str] = None

    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {}


class ReasoningLayer:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.client = Anthropic(api_key=self.api_key) if Anthropic and self.api_key else None

    def _build_prompt(self, command_text: str, visible_objects: List[str]) -> str:
        object_list = ", ".join(sorted(visible_objects)) if visible_objects else "none"
        room_list = ", ".join(sorted(ROOM_NAMES + ["user"]))
        return (
            "You are a safe home robot decision-making assistant."
            " Parse the user's command into a JSON intent for the robot."
            " Allowed actions: move, pick_up, place, speak, bring, clarify."
            " The robot is in a small apartment with known rooms and visible objects."
            f" Known rooms: {room_list}."
            f" Visible objects: {object_list}."
            " If the command is ambiguous, do not guess — respond with a clarification request."
            " If a request is unsafe or you cannot fulfill it, respond with clarification."
            " Do not invent new objects."
            " Respond only with JSON in this exact schema:"
            " {\"action\": string, \"target\": string|null, \"destination\": string|null,"
            " \"parameters\": object, \"clarification\": string|null }"
            f" Command: {command_text}"
        )

    def parse_command(self, command_text: str, world_state: Optional[WorldState] = None) -> ActionIntent:
        visible_objects = []
        if world_state is not None:
            visible_objects = [obj.name for obj in world_state.objects.values() if obj.visible]

        if self.client is None:
            return self._fallback_parse(command_text, visible_objects)

        prompt = self._build_prompt(command_text, visible_objects)
        response = self.client.completions.create(
            model="claude-3.5-mini",
            prompt=HUMAN_PROMPT + prompt + AI_PROMPT,
            max_tokens_to_sample=300,
            temperature=0.0,
        )

        text = response.completion or response["completion"]
        intent = self._interpret_response(text)
        return self._validate_intent(intent, visible_objects)

    def _interpret_response(self, text: str) -> ActionIntent:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return ActionIntent(action="clarify", clarification="I could not understand the response.")

        return ActionIntent(
            action=str(data.get("action", "clarify")).strip(),
            target=self._normalize_optional_string(data.get("target")),
            destination=self._normalize_optional_string(data.get("destination")),
            parameters=data.get("parameters", {}) or {},
            clarification=self._normalize_optional_string(data.get("clarification")),
            raw_text=text,
        )

    def _normalize_optional_string(self, value: Optional[object]) -> Optional[str]:
        if value is None:
            return None
        text = str(value).strip()
        return text if text else None

    def _validate_intent(self, intent: ActionIntent, visible_objects: List[str]) -> ActionIntent:
        if intent.action not in ALLOWED_ACTIONS:
            return ActionIntent(action="clarify", clarification="I am not sure which action to take.")

        if intent.action == "clarify":
            return ActionIntent(action="clarify", clarification=intent.clarification or "Can you please clarify?", raw_text=intent.raw_text)

        if intent.action in {"pick_up", "bring"} and not intent.target:
            return ActionIntent(action="clarify", clarification="Which object should I handle?", raw_text=intent.raw_text)

        if intent.action == "place" and not intent.destination:
            return ActionIntent(action="clarify", clarification="Where should I place the object?", raw_text=intent.raw_text)

        if intent.action == "move" and not intent.destination:
            return ActionIntent(action="clarify", clarification="Where should I move to?", raw_text=intent.raw_text)

        if intent.target and visible_objects and intent.target.lower() not in [obj.lower() for obj in visible_objects]:
            if intent.action not in {"speak", "clarify"}:
                return ActionIntent(action="clarify", clarification=f"I do not see '{intent.target}' right now. Which object do you mean?", raw_text=intent.raw_text)

        return intent

    def _fallback_parse(self, command_text: str, visible_objects: List[str]) -> ActionIntent:
        lower = command_text.lower()
        target = self._extract_object(lower, visible_objects)
        destination = self._extract_room(lower)

        if self._contains_any(lower, ["bring", "fetch", "get", "grab"]):
            if target:
                if " to " in lower or " into " in lower:
                    destination = self._extract_room(lower)
                elif " from " in lower:
                    destination = "user"
                else:
                    destination = destination or "user"
                return ActionIntent(action="bring", target=target, destination=destination, raw_text=command_text)
            return ActionIntent(action="clarify", clarification="Which object should I bring?", raw_text=command_text)

        if self._contains_any(lower, ["pick up", "pick", "grab"]):
            if target:
                return ActionIntent(action="pick_up", target=target, raw_text=command_text)
            return ActionIntent(action="clarify", clarification="What should I pick up?", raw_text=command_text)

        if self._contains_any(lower, ["place", "put", "set"]):
            if target and destination:
                return ActionIntent(action="place", target=target, destination=destination, raw_text=command_text)
            if target:
                return ActionIntent(action="clarify", clarification="Where should I place the object?", raw_text=command_text)
            return ActionIntent(action="clarify", clarification="What would you like me to place and where?", raw_text=command_text)

        if self._contains_any(lower, ["move", "go to", "navigate to", "walk to"]):
            if destination:
                return ActionIntent(action="move", destination=destination, raw_text=command_text)
            return ActionIntent(action="clarify", clarification="Where should I move?", raw_text=command_text)

        if self._contains_any(lower, ["speak", "say", "tell", "announce"]):
            return ActionIntent(action="speak", parameters={"message": command_text}, raw_text=command_text)

        return ActionIntent(action="clarify", clarification="I need more detail to understand what to do.", raw_text=command_text)

    def _extract_object(self, text: str, visible_objects: List[str]) -> Optional[str]:
        for obj_name in visible_objects:
            if obj_name.lower() in text:
                return obj_name.lower()

        for known in KNOWN_OBJECTS:
            if known in text:
                return known
        return None

    def _extract_room(self, text: str) -> Optional[str]:
        for phrase, normalized in ROOM_SYNONYMS.items():
            if phrase in text:
                return normalized
        return None

    def _contains_any(self, text: str, options: List[str]) -> bool:
        return any(option in text for option in options)
