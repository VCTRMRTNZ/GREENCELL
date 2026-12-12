import json

class ErrorConfig(Exception):
    pass

def carregar_parametres(ruta): #ruta dice dónde está el archivo, fitxer es el archivo ya abierto, y parametres es lo que has leído
    try:
        with open(ruta, encoding = "utf-8") as fitxer:
            parametres = json.load(fitxer)
    except FileNotFoundError:
        raise ErrorConfig("No s'ha trobat el fitxer de configuració")
    except json.JSONDecodeError:
        raise ErrorConfig("El fitxer de configuració no és un JSON vàlid")
    return parametres



