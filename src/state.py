from dataclasses import dataclass, field

from src.models import Item


@dataclass
class GameState:
    current_room_id: str
    time_left_minutes: int = 480
    sanity: int = 100
    energy: int = 100
    inventory: list[Item] = field(default_factory=list)
    visited_rooms: set[str] = field(default_factory=set)
    discovered_clue_ids: set[str] = field(default_factory=set)

    def advance_time(self, minutes: int) -> None:
        self.time_left_minutes = max(0, self.time_left_minutes - minutes)

    def take_damage(self, amount: int) -> None:
        self.energy = max(0, self.energy - amount)

    def drain_sanity(self, amount: int) -> None:
        self.sanity = max(0, self.sanity - amount)
