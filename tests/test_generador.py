import csv
from types import SimpleNamespace

from greencell.generador import generar_escenari


def antenes_prova():
    return [
        SimpleNamespace(id="EST01/ANT01", canals_totals=40),
        SimpleNamespace(id="EST01/ANT02", canals_totals=50),
    ]


def test_generar_escenari_correcte(tmp_path, monkeypatch):
    import greencell.generador as generador

    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes_prova(),
    )

    ruta = tmp_path / "escenari.csv"

    generar_escenari("normal", 10, 42, ruta)

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.reader(fitxer))

    assert files[0] == ["temps_s", "id_antena", "canals_utilitzats"]
    assert len(files) == 5
    assert files[1][0] == "0"
    assert files[3][0] == "5"


def test_generar_escenari_reproductible(tmp_path, monkeypatch):
    import greencell.generador as generador

    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes_prova(),
    )

    ruta1 = tmp_path / "escenari1.csv"
    ruta2 = tmp_path / "escenari2.csv"

    generar_escenari("normal", 20, 42, ruta1)
    generar_escenari("normal", 20, 42, ruta2)

    assert ruta1.read_text(encoding="utf-8") == ruta2.read_text(encoding="utf-8")


def test_generar_escenari_limits_canals(tmp_path, monkeypatch):
    import greencell.generador as generador

    antenes = antenes_prova()

    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes,
    )

    ruta = tmp_path / "escenari.csv"

    generar_escenari("normal", 1000, 42, ruta)

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))

    limits = {antena.id: antena.canals_totals for antena in antenes}

    for fila in files:
        canals = int(fila["canals_utilitzats"])
        assert 0 <= canals <= limits[fila["id_antena"]]