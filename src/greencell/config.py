import json

class ErrorConfig(Exception):
    pass

def carregar_parametres(ruta): #ruta dice dónde está el archivo, fitxer es el archivo ya abierto, y parametres es lo que has leído
    with open(ruta, encoding = "utf-8") as fitxer:
        parametres = json.load(fitxer)
    return parametres



