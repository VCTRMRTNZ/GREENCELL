import argparse
import sys
from greencell.config import carregar_parametres, ErrorConfig
from greencell.dades import llegir_antenes, llegir_mostres, agrupar_per_estacio, ErrorDades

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
    except (ErrorConfig, ErrorDades) as error:
        print(error)
        sys.exit(1)
    print(f"Estacions: {len(estacions)}")
    print(f"Mostres: {len(mostres)}")

if __name__ == "__main__":
    main()