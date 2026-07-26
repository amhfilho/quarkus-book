from src.models import Clue, Item, Room

ACCUSATION_THRESHOLD = 15


def build_garnier_map() -> dict[str, Room]:
    convite_amassado = Item(
        id="convite_amassado",
        name="Convite Amassado",
        description=(
            "Um convite amassado, jogado perto da entrada. No verso, uma letra apressada: "
            "'Meia-noite. Câmara sob o palco. — G.'"
        ),
    )
    foyer = Room(
        id="foyer",
        name="Foyer Principal da Ópera",
        description=(
            "Um grande saguão de mármore, iluminado por velas quase apagadas. "
            "Foi aqui que a notícia da morte do Conde Henri de La Tour se espalhou, "
            "gelando o sangue de todos os presentes."
        ),
        exits={"norte": "palco"},
        items=[convite_amassado],
        clues=[Clue(item=convite_amassado, relevance_level=4)],
    )

    punhal_ritualistico = Item(
        id="punhal_ritualistico",
        name="Punhal Ritualístico",
        description=(
            "Um punhal antigo, gravado com símbolos que nenhum idioma conhecido explica. "
            "Estava escondido sob uma tábua solta — o tipo de esconderijo que só alguém "
            "que conhece cada centímetro do teatro saberia encontrar."
        ),
    )
    pingente_eclipse = Item(
        id="pingente_eclipse",
        name="Pingente em Formato de Eclipse",
        description=(
            "Um pingente de prata em forma de eclipse solar, encontrado perto de onde o "
            "corpo do Conde foi descoberto. Pertence a Madame Vance — ela nunca se separa dele."
        ),
        is_key_item=True,
    )
    palco = Room(
        id="palco",
        name="Palco",
        description=(
            "O palco vazio, com o pano de fundo ainda pendurado sobre as tábuas escuras. "
            "Foi aqui que o corpo do Conde Henri de La Tour foi encontrado — sem ferimentos "
            "visíveis, mas com os olhos cristalizados como vidro."
        ),
        exits={"sul": "foyer", "leste": "camarim_soprano"},
        items=[punhal_ritualistico, pingente_eclipse],
        clues=[
            Clue(item=punhal_ritualistico, relevance_level=6),
            Clue(item=pingente_eclipse, relevance_level=5),
        ],
    )

    bilhete_rasgado = Item(
        id="bilhete_rasgado",
        name="Bilhete Rasgado",
        description=(
            "Um bilhete rasgado, escrito em uma caligrafia estranha — palavras que parecem "
            "não pertencer a nenhuma língua viva. Madame Vance jura não reconhecer a letra."
        ),
    )
    frasco_perfume = Item(
        id="frasco_perfume",
        name="Frasco de Perfume Quebrado",
        description="Cacos de um frasco de perfume francês, espalhados pelo chão.",
    )
    camarim_soprano = Room(
        id="camarim_soprano",
        name="Camarim da Soprano",
        description=(
            "O camarim de Madame Vance, a Prima Donna. Um espelho rachado reflete a luz "
            "trêmula das velas."
        ),
        exits={"oeste": "palco"},
        items=[bilhete_rasgado, frasco_perfume],
        clues=[Clue(item=bilhete_rasgado, relevance_level=7)],
    )

    return {room.id: room for room in (foyer, palco, camarim_soprano)}
