import csv
from greencell.models import Antena

class ErrorDades(Exception):
    pass

def llegir_antenes(ruta):
    antenes = []
    with open(ruta, encoding = "utf-8",newline="") as fitxer:
        for fila in csv.DictReader(fitxer):
            antena = Antena(
                fila["id_antena"],
                int(fila["canals_totals"]),
                float(fila["potencia_min_w"]),
                float(fila["potencia_max_w"]),
            )
            antenes.append(antena)
    return antenes
def id_estacio(id_antena):
    return id_antena.split("/")[0]