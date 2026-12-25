import pytest
from greencell.dades import (
    ErrorDades,
    llegir_antenes,
    llegir_mostres,
    id_estacio,
    agrupar_per_estacio,
)
from greencell.models import Antena

def test_id_estacio_correcte():
    assert id_estacio("EST01/ANT01") == "EST01"


def test_id_estacio_sense_separador():
    with pytest.raises(ErrorDades):
        id_estacio("EST01ANT01")


def test_id_estacio_estacio_buida():
    with pytest.raises(ErrorDades):
        id_estacio("/ANT01")

def test_llegir_antenes_correcte(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )

    antenes = llegir_antenes(ruta)

    assert len(antenes) == 1
    assert antenes[0].id == "EST01/ANT01"
    assert antenes[0].canals_totals == 100


def test_llegir_antenes_valors_negatius(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,-10,10,50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_antenes(ruta)


def test_llegir_antenes_potencia_incorrecta(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,50,10\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_antenes(ruta)


def test_llegir_antenes_fitxer_buit(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_antenes(ruta)

def test_llegir_antenes_id_incorrecte(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01ANT01,100,10,50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_antenes(ruta)


def test_llegir_mostres_correcte(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01/ANT01,40\n",
        encoding="utf-8"
    )

    mostres = llegir_mostres(ruta, antenes)

    assert mostres == {0: {"EST01/ANT01": 40}}


def test_llegir_mostres_antena_inexistent(tmp_path):
    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01/ANT02,40\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, [])


def test_llegir_mostres_canals_superiors(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01/ANT01,120\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, antenes)


def test_llegir_mostres_valors_negatius(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "-1,EST01/ANT01,40\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, antenes)

def test_llegir_mostres_fitxer_buit(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, antenes)

def test_llegir_mostres_id_incorrecte(tmp_path):
    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01ANT01,40\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, [])

def test_agrupar_per_estacio():
    antenes = [
        Antena("EST01/ANT01", 100, 10, 50),
        Antena("EST01/ANT02", 100, 10, 50),
        Antena("EST02/ANT01", 100, 10, 50),
    ]

    estacions = agrupar_per_estacio(antenes)

    assert len(estacions) == 2
    assert len(estacions["EST01"].antenes) == 2
    assert len(estacions["EST02"].antenes) == 1


def test_llegir_antenes_canals_totals_zero(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,0,10,50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades):
        llegir_antenes(ruta)


def test_llegir_mostres_instant_amb_antena_faltant(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n"
        "EST01/ANT02,100,10,50\n",
        encoding="utf-8"
    )

    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01/ANT01,40\n"
        "5,EST01/ANT01,50\n"
        "5,EST01/ANT02,60\n",
        encoding="utf-8"
    )
    
    with pytest.raises(ErrorDades):
        llegir_mostres(ruta, antenes)


def test_llegir_mostres_mostra_buida_retorna_none(tmp_path):
    antenes = [Antena("034-008-08019-001-01/001-01", 100, 20.0, 100.0)]
    ruta = tmp_path / "m.csv"
    ruta.write_text("temps_s,id_antena,canals_utilitzats\n0,034-008-08019-001-01/001-01,\n", encoding="utf-8")
    assert llegir_mostres(str(ruta), antenes)[0]["034-008-08019-001-01/001-01"] is None


def test_llegir_antenes_duplicada(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    
    with pytest.raises(ErrorDades, match="Antena duplicada"):
        llegir_antenes(ruta)

def test_llegir_mostres_duplicada(tmp_path):
    ruta_antenes = tmp_path / "antenes.csv"
    ruta_antenes.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,50\n",
        encoding="utf-8"
    )
    
    antenes = llegir_antenes(ruta_antenes)

    ruta = tmp_path / "mostres.csv"
    ruta.write_text(
        "temps_s,id_antena,canals_utilitzats\n"
        "0,EST01/ANT01,40\n"
        "0,EST01/ANT01,50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades, match="mostra duplicada"):
        llegir_mostres(ruta, antenes)


def test_llegir_antenes_potencia_negativa(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,-10,50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades, match="potències no poden ser negatives"):
        llegir_antenes(ruta)


def test_llegir_antenes_potencia_maxima_negativa(tmp_path):
    ruta = tmp_path / "antenes.csv"
    ruta.write_text(
        "id_antena,canals_totals,potencia_min_w,potencia_max_w\n"
        "EST01/ANT01,100,10,-50\n",
        encoding="utf-8"
    )

    with pytest.raises(ErrorDades, match="potències no poden ser negatives"):
        llegir_antenes(ruta)