from src.engine import COMMANDS_HELP_TEXT, INTRO_TEXT, process_command, run_game
from src.models import Clue, Item, Room
from src.state import GameState


def test_intro_text_mentions_key_facts():
    assert "Conde Henri de La Tour" in INTRO_TEXT
    assert "amanhecer" in INTRO_TEXT
    assert "ir [direção]" in INTRO_TEXT
    assert "acusar [suspeito]" in INTRO_TEXT
    assert "sair" in INTRO_TEXT


def test_intro_text_includes_commands_help_text():
    assert COMMANDS_HELP_TEXT in INTRO_TEXT


def make_input(commands: list[str]):
    iterator = iter(commands)

    def input_fn(prompt: str = "") -> str:
        return next(iterator)

    return input_fn


def make_rooms() -> dict[str, Room]:
    candle = Item(id="candle", name="Vela", description="Uma vela de cera derretida.")
    candle_clue = Clue(item=candle, relevance_level=6)
    diary = Item(id="diary", name="Diário", description="Um diário com páginas rasgadas.")
    diary_clue = Clue(item=diary, relevance_level=7)
    foyer = Room(
        id="foyer",
        name="Foyer",
        description="Um saguão empoeirado.",
        exits={"norte": "camarim"},
        items=[candle],
        clues=[candle_clue],
    )
    camarim = Room(
        id="camarim",
        name="Camarim",
        description="Um camarim assombrado.",
        exits={"sul": "foyer"},
        sanity_drain=10,
        items=[diary],
        clues=[diary_clue],
    )
    return {"foyer": foyer, "camarim": camarim}


def test_ir_moves_to_connected_room_and_consumes_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("ir norte", state, rooms)

    assert state.current_room_id == "camarim"
    assert state.time_left_minutes == 470
    assert "Camarim" in result.message
    assert result.should_quit is False


def test_ir_message_lists_items_present_in_destination_room():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("ir norte", state, rooms)

    assert "Diário" in result.message


def test_ir_without_direction_asks_where_and_does_not_consume_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("ir", state, rooms)

    assert state.current_room_id == "foyer"
    assert state.time_left_minutes == 480
    assert "onde" in result.message.lower()


def test_ir_invalid_direction_consumes_time_and_returns_message():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("ir leste", state, rooms)

    assert state.current_room_id == "foyer"
    assert state.time_left_minutes == 470
    assert "não há saída" in result.message.lower()


def test_ir_first_visit_drains_sanity_equal_to_room_sanity_drain():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    process_command("ir norte", state, rooms)

    assert state.sanity == 90


def test_ir_revisit_does_not_drain_sanity_again():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    process_command("ir norte", state, rooms)
    process_command("ir sul", state, rooms)
    process_command("ir norte", state, rooms)

    assert state.sanity == 90


def test_examinar_room_returns_description_and_lists_items_and_consumes_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("examinar", state, rooms)

    assert rooms["foyer"].description in result.message
    assert "Vela" in result.message
    assert state.time_left_minutes == 465


def test_examinar_room_without_items_returns_only_description():
    state = GameState(current_room_id="vazia")
    rooms = {"vazia": Room(id="vazia", name="Sala Vazia", description="Uma sala vazia.")}

    result = process_command("examinar", state, rooms)

    assert result.message == "Uma sala vazia."


def test_examinar_item_in_room_returns_item_description():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("examinar vela", state, rooms)

    assert result.message == "Uma vela de cera derretida."


def test_examinar_unknown_target_returns_not_found_message():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("examinar espelho", state, rooms)

    assert "não vê" in result.message.lower()


def test_inventario_lists_items():
    candle = Item(id="candle", name="Vela", description="Uma vela de cera derretida.")
    state = GameState(current_room_id="foyer", inventory=[candle])
    rooms = make_rooms()

    result = process_command("inventario", state, rooms)

    assert "Vela" in result.message


def test_inventario_empty_message():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("inventario", state, rooms)

    assert "vazio" in result.message.lower()


def test_status_reports_time_sanity_energy():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("status", state, rooms)

    assert "480" in result.message
    assert "100" in result.message


def test_ajuda_returns_commands_help_text():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("ajuda", state, rooms)

    assert result.message == COMMANDS_HELP_TEXT
    assert result.should_quit is False


def test_ajuda_does_not_consume_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    process_command("ajuda", state, rooms)

    assert state.time_left_minutes == 480


def test_sair_sets_should_quit_true():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("sair", state, rooms)

    assert result.should_quit is True


def test_unknown_command_returns_message():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("dançar", state, rooms)

    assert "não reconhecido" in result.message.lower()


def test_run_game_shows_intro_text_before_room_description():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    outputs: list[str] = []

    run_game(state, rooms, input_fn=make_input(["sair"]), output_fn=outputs.append)

    assert outputs[0] == f"{INTRO_TEXT}\n"


def test_run_game_output_messages_end_with_blank_line_for_readability():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    outputs: list[str] = []

    run_game(
        state,
        rooms,
        input_fn=make_input(["examinar", "sair"]),
        output_fn=outputs.append,
    )

    assert all(message.endswith("\n") for message in outputs)


def test_run_game_prints_starting_room_description_before_reading_input():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    outputs: list[str] = []

    run_game(state, rooms, input_fn=make_input(["sair"]), output_fn=outputs.append)

    assert "Foyer" in outputs[1]
    assert rooms["foyer"].description in outputs[1]
    assert "Vela" in outputs[1]


def test_run_game_marks_starting_room_as_visited_without_draining_sanity():
    state = GameState(current_room_id="camarim")
    rooms = make_rooms()

    run_game(state, rooms, input_fn=make_input(["sair"]), output_fn=lambda _msg: None)

    assert "camarim" in state.visited_rooms
    assert state.sanity == 100


def test_run_game_processes_commands_until_sair():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    outputs: list[str] = []

    run_game(
        state,
        rooms,
        input_fn=make_input(["ir norte", "sair"]),
        output_fn=outputs.append,
    )

    assert state.current_room_id == "camarim"
    assert any("Até a próxima" in message for message in outputs)


def test_run_game_stops_when_time_runs_out():
    state = GameState(current_room_id="foyer", time_left_minutes=10)
    rooms = make_rooms()
    outputs: list[str] = []

    run_game(state, rooms, input_fn=make_input(["examinar"]), output_fn=outputs.append)

    assert state.time_left_minutes == 0
    assert any("tempo acabou" in message.lower() for message in outputs)


def test_run_game_uses_interpret_fn_to_translate_raw_input():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    translations = {"quero ir para o norte": "ir norte", "sair": "sair"}

    def fake_interpret(raw_input: str) -> str:
        return translations[raw_input]

    run_game(
        state,
        rooms,
        input_fn=make_input(["quero ir para o norte", "sair"]),
        output_fn=lambda _msg: None,
        interpret_fn=fake_interpret,
    )

    assert state.current_room_id == "camarim"


def test_run_game_uses_narrate_fn_to_rewrite_output_messages():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    outputs: list[str] = []

    def fake_narrate(result):
        return f"[NARRADO] {result.message}"

    run_game(
        state,
        rooms,
        input_fn=make_input(["sair"]),
        output_fn=outputs.append,
        narrate_fn=fake_narrate,
    )

    assert outputs[0] == f"{INTRO_TEXT}\n"
    assert all(message.startswith("[NARRADO]") for message in outputs[1:])


def test_run_game_prompt_includes_time_sanity_energy_and_room_name():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    prompts: list[str] = []

    def capturing_input(prompt: str = "") -> str:
        prompts.append(prompt)
        return "sair"

    run_game(state, rooms, input_fn=capturing_input, output_fn=lambda _msg: None)

    assert "480" in prompts[0]
    assert "100" in prompts[0]
    assert "Foyer" in prompts[0]


def test_run_game_prompt_updates_across_turns_as_state_changes():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    prompts: list[str] = []

    def capturing_input(prompt: str = "") -> str:
        prompts.append(prompt)
        return "ir norte" if len(prompts) == 1 else "sair"

    run_game(state, rooms, input_fn=capturing_input, output_fn=lambda _msg: None)

    assert "Foyer" in prompts[0]
    assert "Camarim" in prompts[1]
    assert "470" in prompts[1]


def test_pegar_moves_item_to_inventory_and_consumes_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("pegar vela", state, rooms)

    assert any(item.id == "candle" for item in state.inventory)
    assert all(item.id != "candle" for item in rooms["foyer"].items)
    assert state.time_left_minutes == 470
    assert "Vela" in result.message


def test_pegar_marks_associated_clue_as_discovered():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    process_command("pegar vela", state, rooms)

    assert "candle" in state.discovered_clue_ids


def test_pegar_without_target_asks_what_and_does_not_consume_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("pegar", state, rooms)

    assert state.time_left_minutes == 480
    assert "quê" in result.message.lower()


def test_pegar_unknown_item_returns_not_found_message_and_consumes_time():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("pegar espada", state, rooms)

    assert state.time_left_minutes == 470
    assert "não vê" in result.message.lower()


def test_acusar_with_enough_relevance_succeeds_and_quits():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    process_command("pegar vela", state, rooms)
    process_command("ir norte", state, rooms)
    process_command("pegar diário", state, rooms)

    result = process_command("acusar regente", state, rooms)

    assert result.should_quit is True
    assert "confirmam sua teoria" in result.message


def test_acusar_without_enough_relevance_fails_but_quits():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    process_command("pegar vela", state, rooms)

    result = process_command("acusar regente", state, rooms)

    assert result.should_quit is True
    assert "não são suficientes" in result.message


def test_acusar_without_target_asks_who_and_does_not_quit():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()

    result = process_command("acusar", state, rooms)

    assert result.should_quit is False
    assert "quem" in result.message.lower()


def test_acusar_custom_threshold_overrides_default():
    state = GameState(current_room_id="foyer")
    rooms = make_rooms()
    process_command("pegar vela", state, rooms)

    result = process_command("acusar regente", state, rooms, accusation_threshold=5)

    assert "confirmam sua teoria" in result.message
