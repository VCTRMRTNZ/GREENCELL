import csv
import random
from greencell.dades import llegir_antenes

def generar_escenari(tipus, durada_s, llavor, ruta):
    antenes = llegir_antenes("data/config_antenes.csv")
    rng = random.Random(llavor)
    canals = {}
    for antena in antenes:
        canals[antena.id] = 30
    with open(ruta, "w", encoding="utf-8", newline="") as fitxer:
        escriptor = csv.writer(fitxer)
        escriptor.writerow(["temps_s", "id_antena", "canals_utilitzats"])
        for temps in range(0, durada_s, 5):
            for antena in antenes:
                canvi = rng.randint(-2, 2)
                nou = canals[antena.id] + canvi
                canals[antena.id] = max(0, min(nou, antena.canals_totals))
                escriptor.writerow([temps, antena.id, canals[antena.id]])