from src.main import RobotController
from src.world_state import ObjectProperties, WorldState


def test_pick_up_and_place_sequence():
    controller = RobotController()

    result = controller.process_command("Pick up the cup")
    assert "Picked up 'cup'" in result
    assert controller.state.robot.holding == "cup"

    result = controller.process_command("Move to the kitchen")
    assert "Navigated to" in result
    assert controller.state.robot.position == (1.5, 1.5, 0.0)

    result = controller.process_command("Place the cup in the kitchen")
    assert "Placed 'cup'" in result
    assert controller.state.robot.holding is None
    assert controller.state.get_object_location("cup") == (1.5, 1.5, 0.0)


def test_bring_command_returns_object_to_room():
    controller = RobotController()

    result = controller.process_command("Bring me the book to the bedroom")
    assert "Picked up 'book'" in result or "Picked up 'book' with care." in result
    assert controller.state.get_object_location("book") == (1.5, 4.5, 0.0)
    assert controller.state.robot.position == (1.5, 4.5, 0.0)


def test_ambiguous_command_asks_clarification():
    controller = RobotController()
    result = controller.process_command("Do the thing")

    assert "clarify" in result.lower() or "Which" in result
