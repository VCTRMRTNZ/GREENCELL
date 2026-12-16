import argparse
import sys
from greencell.config import carregar_parametres, ErrorConfig
from greencell.dades import llegir_antenes, llegir_mostres, agrupar_per_estacio, ErrorDades
import random
import time
from greencell.simulador import simular
from greencell.informes import construir_informe, desar_csv

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/parametres.json")
    parser.add_argument("--dades", default="data")
    parser.add_argument("--espera", type=float)
    parser.add_argument("--llavor", type=int)
    args = parser.parse_args()

    try:
        parametres = carregar_parametres(args.config)
        antenes = llegir_antenes(f"{args.dades}/config_antenes.csv")
        mostres = llegir_mostres(f"{args.dades}/mostres_normal.csv", antenes)
        estacions = agrupar_per_estacio(antenes)

        print(f"Estacions: {len(estacions)}")
        print(f"Mostres: {len(mostres)}")

        llavor = args.llavor if args.llavor is not None else parametres["llavor"]
        rng = random.Random(llavor)
        espera = args.espera if args.espera is not None else parametres["espera_s"]
        resultats = []

        for resultat in simular(estacions,mostres,parametres,rng):
            print(construir_informe(resultat))
            resultats.append(resultat)

            if espera > 0:
                time.sleep(espera)
        desar_csv(resultats,"output/resultats.csv")

    except (ErrorConfig, ErrorDades,OSError) as error:
        print(error, file = sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
