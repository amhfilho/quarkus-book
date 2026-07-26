from dataclasses import dataclass, field


@dataclass
class Item:
    id: str
    name: str
    description: str
    is_key_item: bool = False


@dataclass
class Clue:
    item: Item
    relevance_level: int


@dataclass
class Room:
    id: str
    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    items: list[Item] = field(default_factory=list)
    clues: list[Clue] = field(default_factory=list)
    sanity_drain: int = 0
