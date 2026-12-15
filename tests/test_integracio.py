import random
from pathlib import Path
from greencell.config import carregar_parametres
from greencell.dades import llegir_antenes, llegir_mostres, agrupar_per_estacio
from greencell.simulador import simular

def executar_simulacio():

    ruta_antenes = str(Path(__file__).parent.parent / "data" / "config_antenes.csv")
    ruta_mostres = str(Path(__file__).parent.parent / "data" / "mostres_normal.csv")
    ruta_config = str(Path(__file__).parent.parent / "config" / "parametres.json")

    parametres = carregar_parametres(ruta_config)
    antenes = llegir_antenes(ruta_antenes)
    mostres = llegir_mostres(ruta_mostres, antenes)
    estacions = agrupar_per_estacio(antenes)
    rng = random.Random(parametres["llavor"])

    resultats = list(simular(estacions, mostres, parametres, rng))

    return resultats, mostres, estacions

def test_integracio_dona_un_resultat_per_estacio_i_instant():

    resultats, mostres, estacions = executar_simulacio()

    assert len(resultats) == len(mostres) * len(estacions)

def test_integracio_lestalvi_no_es_negatiu():

    resultats, _, _ = executar_simulacio()

    assert all(r.estalvi_percent >= -1e-9 for r in resultats)

def test_integracio_amb_la_mateixa_llavor_dona_els_mateixos_valors():
    
    r1, _, _ = executar_simulacio()
    r2, _, _ = executar_simulacio()

    assert [r.potencia_w for r in r1] == [r.potencia_w for r in r2]