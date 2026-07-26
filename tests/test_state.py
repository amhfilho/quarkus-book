from src.state import GameState


def test_game_state_default_values():
    state = GameState(current_room_id="foyer")
    assert state.time_left_minutes == 480
    assert state.sanity == 100
    assert state.energy == 100
    assert state.inventory == []
    assert state.visited_rooms == set()


def test_advance_time_reduces_time_left():
    state = GameState(current_room_id="foyer")
    state.advance_time(10)
    assert state.time_left_minutes == 470


def test_advance_time_does_not_go_below_zero():
    state = GameState(current_room_id="foyer", time_left_minutes=5)
    state.advance_time(10)
    assert state.time_left_minutes == 0


def test_take_damage_reduces_energy():
    state = GameState(current_room_id="foyer")
    state.take_damage(30)
    assert state.energy == 70


def test_take_damage_does_not_go_below_zero():
    state = GameState(current_room_id="foyer", energy=10)
    state.take_damage(30)
    assert state.energy == 0


def test_drain_sanity_reduces_sanity():
    state = GameState(current_room_id="foyer")
    state.drain_sanity(20)
    assert state.sanity == 80


def test_drain_sanity_does_not_go_below_zero():
    state = GameState(current_room_id="foyer", sanity=5)
    state.drain_sanity(20)
    assert state.sanity == 0


def test_inventory_and_visited_rooms_are_independent_per_instance():
    state1 = GameState(current_room_id="a")
    state2 = GameState(current_room_id="b")
    state1.visited_rooms.add("a")
    assert state2.visited_rooms == set()


def test_game_state_discovered_clue_ids_defaults_to_empty_set():
    state = GameState(current_room_id="foyer")
    assert state.discovered_clue_ids == set()


def test_discovered_clue_ids_are_independent_per_instance():
    state1 = GameState(current_room_id="a")
    state2 = GameState(current_room_id="b")
    state1.discovered_clue_ids.add("letter")
    assert state2.discovered_clue_ids == set()
