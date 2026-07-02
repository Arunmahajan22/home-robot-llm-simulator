from src.reasoning_layer import ReasoningLayer, ActionIntent
from src.world_state import WorldState, ObjectProperties


def build_world_state() -> WorldState:
    state = WorldState()
    state.add_object(ObjectProperties(id="cup", name="cup", location=(1.0, 1.0, 0.0)))
    state.add_object(ObjectProperties(id="book", name="book", location=(4.0, 0.5, 0.0)))
    return state


def test_fallback_parse_bring_cup_from_kitchen():
    state = build_world_state()
    reasoner = ReasoningLayer()
    intent = reasoner.parse_command("Bring me the cup from the kitchen", state)

    assert intent.action == "bring"
    assert intent.target == "cup"
    assert intent.destination == "user"
    assert intent.clarification is None


def test_fallback_parse_move_living_room():
    state = build_world_state()
    reasoner = ReasoningLayer()
    intent = reasoner.parse_command("Move to the living room", state)

    assert intent.action == "move"
    assert intent.destination == "living_room"


def test_fallback_parse_place_cup_in_kitchen():
    state = build_world_state()
    reasoner = ReasoningLayer()
    intent = reasoner.parse_command("Place the cup in the kitchen", state)

    assert intent.action == "place"
    assert intent.target == "cup"
    assert intent.destination == "kitchen"


def test_fallback_parse_speak():
    state = build_world_state()
    reasoner = ReasoningLayer()
    intent = reasoner.parse_command("Say hello there", state)

    assert intent.action == "speak"
    assert intent.parameters["message"] == "Say hello there"


def test_fallback_parse_ambiguous_request():
    state = build_world_state()
    reasoner = ReasoningLayer()
    intent = reasoner.parse_command("Get the thing", state)

    assert intent.action == "clarify"
    assert "Which object" in intent.clarification
