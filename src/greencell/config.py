
import json


class ErrorConfig(Exception):
    pass


CLAUS = [
    "mostra_s",
    "finestra",
    "llindar_mid",
    "llindar_high",
    "llindar_crit",
    "crit_instant",
    "marge_dormir",
    "limit_ompliment",
    "p_desconnexio",
    "temps_max_no_admissio",
    "llavor",
    "espera_s",
]


def carregar_parametres(ruta):
    try:
        with open(ruta, encoding="utf-8") as fitxer:
            parametres = json.load(fitxer)

    except FileNotFoundError:
        raise ErrorConfig("No s'ha trobat el fitxer de configuració")

    except OSError as error:
        raise ErrorConfig(f"No s'ha pogut llegir el fitxer de configuració: {error}")

    except json.JSONDecodeError:
        raise ErrorConfig("El fitxer de configuració no és un JSON vàlid")

    if not isinstance(parametres, dict):
        raise ErrorConfig("La configuració ha de ser un objecte JSON")

    # Comprovar que existeixen totes les claus
    for clau in CLAUS:
        if clau not in parametres:
            raise ErrorConfig(f"Falta la clau: {clau}")

    tipus_enters = [
        "mostra_s",
        "finestra",
        "temps_max_no_admissio",
        "llavor",
    ]

    tipus_numerics = [
        "llindar_mid",
        "llindar_high",
        "llindar_crit",
        "crit_instant",
        "marge_dormir",
        "limit_ompliment",
        "p_desconnexio",
        "espera_s",
    ]

    for clau in tipus_enters:
        if type(parametres[clau]) is not int:
            raise ErrorConfig(f"El paràmetre {clau} ha de ser enter")

    for clau in tipus_numerics:
        if type(parametres[clau]) not in (int, float):
            raise ErrorConfig(f"El paràmetre {clau} ha de ser numèric")

    return parametres
