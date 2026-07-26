from dataclasses import dataclass
from typing import Callable

from src.models import Room
from src.state import GameState


@dataclass
class CommandResult:
    message: str
    should_quit: bool = False


DEFAULT_ACCUSATION_THRESHOLD = 10

COMMANDS_HELP_TEXT = (
    "Comandos disponíveis:\n"
    "  ir [direção]       - move para outra sala (ex: ir norte)\n"
    "  examinar [item]    - observa a sala atual ou um item específico\n"
    "  pegar [item]       - guarda um item no seu bolso\n"
    "  inventario         - lista o que você carrega\n"
    "  status             - mostra tempo restante, sanidade e energia\n"
    "  acusar [suspeito]  - encerra o caso apontando um culpado\n"
    "  ajuda              - mostra esta lista de comandos novamente\n"
    "  sair               - encerra o jogo"
)

INTRO_TEXT = (
    "O Eclipse de Prata\n"
    "\n"
    "Paris, outono de 1899. Você é um investigador particular, chamado às pressas "
    "à Ópera Garnier após a morte do Conde Henri de La Tour — encontrado sem "
    "ferimentos visíveis, mas com os olhos cristalizados como vidro.\n"
    "\n"
    "As portas do teatro serão reabertas ao amanhecer. Você tem até lá para reunir "
    "provas e apontar um culpado.\n"
    "\n"
    f"{COMMANDS_HELP_TEXT}"
)


def _describe_room(room: Room) -> str:
    if not room.items:
        return room.description

    item_names = ", ".join(item.name for item in room.items)
    return f"{room.description}\nVocê percebe os seguintes itens: {item_names}."


def _build_prompt(state: GameState, rooms: dict[str, Room]) -> str:
    room_name = rooms[state.current_room_id].name
    return (
        f"[Tempo: {state.time_left_minutes} min | Sanidade: {state.sanity} | "
        f"Energia: {state.energy} | {room_name}] > "
    )


def process_command(
    raw_input: str,
    state: GameState,
    rooms: dict[str, Room],
    accusation_threshold: int = DEFAULT_ACCUSATION_THRESHOLD,
) -> CommandResult:
    tokens = raw_input.strip().lower().split()
    if not tokens:
        return CommandResult(message="Comando vazio.")

    verb, *args = tokens
    argument = " ".join(args)

    if verb == "ir":
        return _handle_ir(argument, state, rooms)
    if verb == "examinar":
        return _handle_examinar(argument, state, rooms)
    if verb == "pegar":
        return _handle_pegar(argument, state, rooms)
    if verb == "inventario":
        return _handle_inventario(state)
    if verb == "status":
        return _handle_status(state)
    if verb == "ajuda":
        return CommandResult(message=COMMANDS_HELP_TEXT)
    if verb == "acusar":
        return _handle_acusar(argument, state, rooms, accusation_threshold)
    if verb == "sair":
        return CommandResult(message="Até a próxima, detetive.", should_quit=True)

    return CommandResult(message=f"Comando não reconhecido: '{verb}'.")


def _handle_ir(direction: str, state: GameState, rooms: dict[str, Room]) -> CommandResult:
    if not direction:
        return CommandResult(message="Ir para onde?")

    current_room = rooms[state.current_room_id]
    destination_id = current_room.exits.get(direction)
    state.advance_time(10)

    if destination_id is None:
        return CommandResult(message="Não há saída nessa direção.")

    state.current_room_id = destination_id
    destination_room = rooms[destination_id]

    if destination_id not in state.visited_rooms:
        state.visited_rooms.add(destination_id)
        state.drain_sanity(destination_room.sanity_drain)

    return CommandResult(message=f"{destination_room.name}\n{_describe_room(destination_room)}")


def _handle_examinar(target: str, state: GameState, rooms: dict[str, Room]) -> CommandResult:
    current_room = rooms[state.current_room_id]
    state.advance_time(15)

    if not target:
        return CommandResult(message=_describe_room(current_room))

    for item in current_room.items:
        if item.name.lower() == target:
            return CommandResult(message=item.description)

    return CommandResult(message=f"Você não vê '{target}' aqui.")


def _handle_pegar(target: str, state: GameState, rooms: dict[str, Room]) -> CommandResult:
    if not target:
        return CommandResult(message="Pegar o quê?")

    current_room = rooms[state.current_room_id]
    state.advance_time(10)

    for item in current_room.items:
        if item.name.lower() == target:
            current_room.items.remove(item)
            state.inventory.append(item)
            for clue in current_room.clues:
                if clue.item.id == item.id:
                    state.discovered_clue_ids.add(item.id)
            return CommandResult(message=f"Você pegou: {item.name}.")

    return CommandResult(message=f"Você não vê '{target}' aqui.")


def _handle_acusar(
    suspect: str, state: GameState, rooms: dict[str, Room], accusation_threshold: int
) -> CommandResult:
    if not suspect:
        return CommandResult(message="Acusar quem?")

    total_relevance = sum(
        clue.relevance_level
        for room in rooms.values()
        for clue in room.clues
        if clue.item.id in state.discovered_clue_ids
    )

    if total_relevance >= accusation_threshold:
        message = f"Você acusa {suspect}. As evidências reunidas confirmam sua teoria. Caso encerrado!"
    else:
        message = (
            f"Você acusa {suspect}, mas as evidências reunidas não são suficientes "
            "para sustentar a acusação. Caso encerrado sem solução."
        )

    return CommandResult(message=message, should_quit=True)


def _handle_inventario(state: GameState) -> CommandResult:
    if not state.inventory:
        return CommandResult(message="Seu bolso está vazio.")

    lines = [f"- {item.name}: {item.description}" for item in state.inventory]
    return CommandResult(message="\n".join(lines))


def _handle_status(state: GameState) -> CommandResult:
    message = (
        f"Tempo restante: {state.time_left_minutes} min | "
        f"Sanidade: {state.sanity} | Energia: {state.energy}"
    )
    return CommandResult(message=message)


def run_game(
    state: GameState,
    rooms: dict[str, Room],
    accusation_threshold: int = DEFAULT_ACCUSATION_THRESHOLD,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    interpret_fn: Callable[[str], str] | None = None,
    narrate_fn: Callable[[CommandResult], str] | None = None,
) -> None:
    def present(result: CommandResult) -> str:
        return narrate_fn(result) if narrate_fn else result.message

    def emit(message: str) -> None:
        output_fn(f"{message}\n")

    emit(INTRO_TEXT)

    state.visited_rooms.add(state.current_room_id)
    starting_room = rooms[state.current_room_id]
    intro = CommandResult(message=f"{starting_room.name}\n{_describe_room(starting_room)}")
    emit(present(intro))

    while state.time_left_minutes > 0:
        raw_input = input_fn(_build_prompt(state, rooms))
        command = interpret_fn(raw_input) if interpret_fn else raw_input
        result = process_command(command, state, rooms, accusation_threshold)
        emit(present(result))
        if result.should_quit:
            return

    emit(present(CommandResult(message="O tempo acabou. Sua investigação chega ao fim...")))
