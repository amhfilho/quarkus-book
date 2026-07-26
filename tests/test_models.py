from src.models import Clue, Item, Room


def test_item_creation():
    item = Item(id="candle", name="Vela", description="Uma vela antiga.", is_key_item=True)
    assert item.id == "candle"
    assert item.name == "Vela"
    assert item.description == "Uma vela antiga."
    assert item.is_key_item is True


def test_item_is_key_item_defaults_to_false():
    item = Item(id="rag", name="Pano", description="Um pano surrado.")
    assert item.is_key_item is False


def test_clue_creation():
    item = Item(id="letter", name="Carta", description="Uma carta rasgada.")
    clue = Clue(item=item, relevance_level=3)
    assert clue.item is item
    assert clue.relevance_level == 3


def test_room_creation_defaults():
    room = Room(id="foyer", name="Foyer Principal da Ópera", description="Um grande saguão.")
    assert room.exits == {}
    assert room.items == []
    assert room.clues == []
    assert room.sanity_drain == 0


def test_room_with_exits_and_items():
    candle = Item(id="candle", name="Vela", description="Uma vela antiga.")
    room = Room(
        id="foyer",
        name="Foyer Principal da Ópera",
        description="Um grande saguão.",
        exits={"norte": "palco"},
        items=[candle],
        sanity_drain=5,
    )
    assert room.exits == {"norte": "palco"}
    assert room.items == [candle]
    assert room.sanity_drain == 5


def test_room_mutable_defaults_are_independent_per_instance():
    room1 = Room(id="a", name="Sala A", description="")
    room2 = Room(id="b", name="Sala B", description="")
    room1.items.append(Item(id="x", name="X", description=""))
    assert room2.items == []


def test_room_with_clues():
    letter = Item(id="letter", name="Carta", description="Uma carta rasgada.")
    clue = Clue(item=letter, relevance_level=5)
    room = Room(
        id="camarim_soprano",
        name="Camarim da Soprano",
        description="Um camarim modesto.",
        clues=[clue],
    )
    assert room.clues == [clue]


def test_room_clues_are_independent_per_instance():
    room1 = Room(id="a", name="Sala A", description="")
    room2 = Room(id="b", name="Sala B", description="")
    item = Item(id="x", name="X", description="")
    room1.clues.append(Clue(item=item, relevance_level=1))
    assert room2.clues == []
