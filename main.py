import os

from src.engine import CommandResult, run_game
from src.narrator import narrate
from src.nlu import NluContext, interpret
from src.state import GameState
from src.world import ACCUSATION_THRESHOLD, build_garnier_map


def main() -> None:
    rooms = build_garnier_map()
    state = GameState(current_room_id="foyer")
    ai_enabled = bool(os.environ.get("ANTHROPIC_API_KEY"))

    interpret_fn = None
    narrate_fn = None

    if ai_enabled:
        def interpret_fn(raw_input: str) -> str:
            current_room = rooms[state.current_room_id]
            context = NluContext(
                exits=list(current_room.exits.keys()),
                item_names=[item.name for item in current_room.items],
            )
            return interpret(raw_input, context)

        def narrate_fn(result: CommandResult) -> str:
            return narrate(result, state)

    run_game(
        state,
        rooms,
        accusation_threshold=ACCUSATION_THRESHOLD,
        interpret_fn=interpret_fn,
        narrate_fn=narrate_fn,
    )


if __name__ == "__main__":
    main()
