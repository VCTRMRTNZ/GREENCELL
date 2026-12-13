import csv
import os

def desar_csv(resultats, ruta):
    os.makedirs("output", exist_ok=True)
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