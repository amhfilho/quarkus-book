from src.models import Room
from src.world import ACCUSATION_THRESHOLD, build_garnier_map


def test_build_garnier_map_returns_three_rooms():
    rooms = build_garnier_map()
    assert set(rooms.keys()) == {"foyer", "palco", "camarim_soprano"}
    for room_id, room in rooms.items():
        assert isinstance(room, Room)
        assert room.id == room_id


def test_foyer_connects_to_palco():
    rooms = build_garnier_map()
    assert rooms["foyer"].exits["norte"] == "palco"


def test_palco_connects_back_to_foyer_and_to_camarim():
    rooms = build_garnier_map()
    assert rooms["palco"].exits["sul"] == "foyer"
    assert rooms["palco"].exits["leste"] == "camarim_soprano"


def test_camarim_connects_back_to_palco():
    rooms = build_garnier_map()
    assert rooms["camarim_soprano"].exits["oeste"] == "palco"


def test_exits_reference_only_existing_rooms():
    rooms = build_garnier_map()
    for room in rooms.values():
        for destination_id in room.exits.values():
            assert destination_id in rooms


def test_clue_items_are_also_listed_in_room_items():
    rooms = build_garnier_map()
    for room in rooms.values():
        item_ids_in_room = {item.id for item in room.items}
        for clue in room.clues:
            assert clue.item.id in item_ids_in_room


def test_all_clues_combined_relevance_meets_accusation_threshold():
    rooms = build_garnier_map()
    total_relevance = sum(clue.relevance_level for room in rooms.values() for clue in room.clues)
    assert total_relevance >= ACCUSATION_THRESHOLD


def test_pendant_is_marked_as_key_item():
    rooms = build_garnier_map()
    pendant = next(item for item in rooms["palco"].items if item.id == "pingente_eclipse")
    assert pendant.is_key_item is True
