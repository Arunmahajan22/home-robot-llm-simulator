from src.world_state import ObjectProperties, WorldState


def test_add_and_retrieve_object():
    state = WorldState()
    cup = ObjectProperties(id="cup", name="cup", location=(1.0, 1.0, 0.0))
    state.add_object(cup)

    retrieved = state.get_object("cup")
    assert retrieved is not None
    assert retrieved.name == "cup"
    assert retrieved.location == (1.0, 1.0, 0.0)


def test_update_object_location():
    state = WorldState()
    cup = ObjectProperties(id="cup", name="cup", location=(1.0, 1.0, 0.0))
    state.add_object(cup)

    updated = state.update_object_location("cup", (2.0, 2.0, 0.0))
    assert updated is True
    assert state.get_object("cup").location == (2.0, 2.0, 0.0)


def test_robot_position_update():
    state = WorldState()
    state.update_robot_position((2.5, 1.5, 0.0))
    assert state.robot.position == (2.5, 1.5, 0.0)
