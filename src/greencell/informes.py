import csv
import os

def desar_csv(resultats, ruta):
    directori = os.path.dirname(os.fspath(ruta))
    if directori:
        os.makedirs(directori, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as fitxer:
        escriptor = csv.writer(fitxer)
        escriptor.writerow([
            "temps_s", "id_antena", "estat_energia", "admissio",
            "canals", "percentatge", "nivell", "potencia_w",
            "energia_ref_kwh", "energia_opt_kwh", "estalvi_percent", "avisos",
        ])
        for resultat in resultats:
            avisos = ";".join(avis.value for avis in resultat.avisos)
            for fila in resultat.files:
                escriptor.writerow([
                    resultat.temps_s, fila.id_antena,
                    fila.estat_energia.value, fila.admissio.value,
                    fila.canals, fila.percentatge, fila.nivell.value, fila.potencia_w,
                    resultat.energia_ref_kwh, resultat.energia_opt_kwh,
                    resultat.estalvi_percent, avisos,
                ])

COLORS = {"LOW": "\033[92m", "MID": "\033[93m", "HIGH": "\033[33m", "CRIT": "\033[91m"}
RESET = "\033[0m"

def construir_informe(resultat):
    color = COLORS[resultat.nivell_estacio.value]
    linies = []
    linies.append(f"Estació {resultat.id_estacio} - t = {resultat.temps_s} s")
    linies.append(f"{color}Nivell: {resultat.nivell_estacio.value}{RESET}")
    linies.append(f"Estalvi: {resultat.estalvi_percent:.1f} %")
    for fila in resultat.files:
        linies.append(f"{fila.id_antena}  {fila.canals} canals  {fila.potencia_w:.1f} W")
    return "\n".join(linies)