from __future__ import annotations

from typing import Tuple, Optional

Coordinate = Tuple[float, float, float]

ROOMS = {
    "kitchen": ((0.0, 0.0), (3.0, 3.0)),
    "living_room": ((3.0, 0.0), (6.0, 3.0)),
    "bedroom": ((0.0, 3.0), (3.0, 6.0)),
}

ROOM_NAMES = list(ROOMS.keys())
MAX_REACH_METERS = 1.5
MAX_GRIPPER_WEIGHT_KG = 2.0
USER_LOCATION: Coordinate = (5.0, 1.5, 0.0)


def distance(a: Coordinate, b: Coordinate) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def is_in_room(position: Coordinate, room_name: str) -> bool:
    bounds = ROOMS.get(room_name)
    if bounds is None:
        return False
    (x1, y1), (x2, y2) = bounds
    return x1 <= position[0] <= x2 and y1 <= position[1] <= y2


def is_location_in_any_room(position: Coordinate) -> bool:
    return any(is_in_room(position, room_name) for room_name in ROOMS)


def get_room_for_position(position: Coordinate) -> Optional[str]:
    for room_name in ROOMS:
        if is_in_room(position, room_name):
            return room_name
    return None


def can_reach(robot_position: Coordinate, target_position: Coordinate) -> bool:
    return distance(robot_position, target_position) <= MAX_REACH_METERS


def is_path_clear(start: Coordinate, end: Coordinate) -> bool:
    if not is_location_in_any_room(start) or not is_location_in_any_room(end):
        return False
    return True


def can_lift(weight_kg: float) -> bool:
    return weight_kg <= MAX_GRIPPER_WEIGHT_KG
