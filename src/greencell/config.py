import json

class ErrorConfig(Exception):
    pass

CLAUS = ["mostra_s", "finestra","llindar_mid","llindar_high","llindar_crit","crit_instant","marge_dormir","limit_ompliment","p_desconnexio","temps_max_no_admissio","llavor","espera_s"]

def carregar_parametres(ruta): #ruta dice dónde está el archivo, fitxer es el archivo ya abierto, y parametres es lo que has leído
    try:
        with open(ruta, encoding = "utf-8") as fitxer:
            parametres = json.load(fitxer)
    except FileNotFoundError:
        raise ErrorConfig("No s'ha trobat el fitxer de configuració")
    except json.JSONDecodeError:
        raise ErrorConfig("El fitxer de configuració no és un JSON vàlid")
    for clau in CLAUS:
        if clau not in parametres:
            raise ErrorConfig(f"Falta la clau:{clau}")
    return parametres



