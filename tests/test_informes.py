
import csv

from greencell.informes import desar_csv, construir_informe
from greencell.models import (
    EstatEnergia,
    Admissio,
    Nivell,
    Avis,
    FilaAntena,
    ResultatMostra,
)


def crear_resultat():
    fila = FilaAntena(
        id_antena="EST01/ANT01",
        estat_energia=EstatEnergia.ON,
        admissio=Admissio.ADMISSIO,
        canals=40,
        percentatge=40.0,
        nivell=Nivell.MID,
        potencia_w=30.0,
    )

    return ResultatMostra(
        temps_s=10,
        id_estacio="EST01",
        files=[fila],
        potencia_w=30.0,
        potencia_ref_w=40.0,
        energia_opt_kwh=0.01,
        energia_ref_kwh=0.02,
        estalvi_percent=50.0,
        nivell_estacio=Nivell.MID,
        avisos=[Avis.CAP],
    )


def test_construir_informe():
    resultat = crear_resultat()

    informe = construir_informe(resultat)

    assert "EST01" in informe
    assert "10 s" in informe
    assert "MID" in informe
    assert "EST01/ANT01" in informe
    assert "40 canals" in informe
    assert "30.0 W" in informe


def test_construir_informe_estalvi():
    resultat = crear_resultat()

    informe = construir_informe(resultat)

    assert "50.0 %" in informe


def test_desar_csv_correcte(tmp_path):
    resultat = crear_resultat()
    ruta = tmp_path / "resultats.csv"

    desar_csv([resultat], ruta)

    assert ruta.exists()

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.reader(fitxer))

    assert len(files) == 2
    assert files[0][0] == "temps_s"
    assert files[1][0] == "10"
    assert files[1][1] == "EST01/ANT01"


def test_desar_csv_cap_resultat(tmp_path):
    ruta = tmp_path / "resultats.csv"

    desar_csv([], ruta)

    assert ruta.exists()

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.reader(fitxer))

    assert len(files) == 1
    assert files[0][0] == "temps_s"
