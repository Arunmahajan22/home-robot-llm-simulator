from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from src.robot_simulation import get_room_for_position

Coordinate = Tuple[float, float, float]

@dataclass
class ObjectProperties:
    id: str
    name: str
    location: Coordinate
    visible: bool = True
    weight_kg: float = 0.5
    fragile: bool = False
    material: str = "generic"
    last_seen: datetime = field(default_factory=datetime.utcnow)

    def update_location(self, new_location: Coordinate) -> None:
        self.location = new_location
        self.last_seen = datetime.utcnow()

@dataclass
class RobotStatus:
    position: Coordinate = (0.0, 0.0, 0.0)
    gripper_open: bool = True
    holding: Optional[str] = None
    battery_pct: float = 100.0
    last_updated: datetime = field(default_factory=datetime.utcnow)

    def update_position(self, new_position: Coordinate) -> None:
        self.position = new_position
        self.last_updated = datetime.utcnow()

    def set_holding(self, object_id: Optional[str]) -> None:
        self.holding = object_id
        self.gripper_open = object_id is None
        self.last_updated = datetime.utcnow()

@dataclass
class WorldState:
    objects: Dict[str, ObjectProperties] = field(default_factory=dict)
    robot: RobotStatus = field(default_factory=RobotStatus)

    def add_object(self, obj: ObjectProperties) -> None:
        self.objects[obj.id] = obj

    def get_object(self, object_id: str) -> Optional[ObjectProperties]:
        return self.objects.get(object_id)

    def resolve_object(self, query: str) -> Optional[ObjectProperties]:
        normalized = query.strip().lower()
        exact = self.get_object(normalized)
        if exact:
            return exact

        matches: List[ObjectProperties] = []
        for obj in self.objects.values():
            if obj.id.lower() == normalized or obj.name.lower() == normalized:
                return obj
            if normalized in obj.id.lower() or normalized in obj.name.lower():
                matches.append(obj)

        if len(matches) == 1:
            return matches[0]
        return None

    def get_objects_by_name(self, query: str) -> List[ObjectProperties]:
        normalized = query.strip().lower()
        results: List[ObjectProperties] = []
        for obj in self.objects.values():
            if normalized in obj.id.lower() or normalized in obj.name.lower():
                results.append(obj)
        return results

    def update_object_location(self, object_id: str, location: Coordinate) -> bool:
        obj = self.get_object(object_id)
        if obj is None:
            return False
        obj.update_location(location)
        return True

    def remove_object(self, object_id: str) -> bool:
        if object_id in self.objects:
            del self.objects[object_id]
            return True
        return False

    def get_robot_status(self) -> RobotStatus:
        return self.robot

    def is_object_visible(self, object_id: str) -> bool:
        obj = self.get_object(object_id)
        return obj.visible if obj else False

    def set_object_visibility(self, object_id: str, visible: bool) -> None:
        obj = self.get_object(object_id)
        if obj:
            obj.visible = visible
            obj.last_seen = datetime.utcnow()

    def update_robot_position(self, position: Coordinate) -> None:
        self.robot.update_position(position)

    def get_object_location(self, object_id: str) -> Optional[Coordinate]:
        obj = self.get_object(object_id)
        return obj.location if obj else None

    def get_room_for_object(self, object_id: str) -> Optional[str]:
        obj = self.get_object(object_id)
        if obj is None:
            return None
        return get_room_for_position(obj.location)

    def get_objects_in_room(self, room_name: str) -> List[ObjectProperties]:
        return [obj for obj in self.objects.values() if get_room_for_position(obj.location) == room_name]
