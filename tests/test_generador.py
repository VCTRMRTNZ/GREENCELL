import csv
from types import SimpleNamespace
import pytest
from math import ceil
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
        
def test_generar_escenari_tipus_invalid(tmp_path):
    with pytest.raises(ValueError):
        generar_escenari("incorrecte",20,42,tmp_path / "error.csv")
        
def test_generar_escenari_durada_invalida(tmp_path):
    with pytest.raises(ValueError): #Esto implica que si la llamda no provoca un ValueError el test falla
        generar_escenari("normal",0,42,tmp_path / "error.csv")
        
def test_generar_escenari_fallada(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes_prova(),
    )
    
    ruta = tmp_path / "fallada.csv"
    
    generar_escenari("fallada", 20,42,ruta)
    
    with open(ruta, encoding="utf-8",newline="") as fitxer:
        files = list(csv.DictReader(fitxer))
    
    files_antena = [
        fila for fila in files
        if fila["id_antena"] == "EST01/ANT01"
    ]
    
    files_altra_antena = [fila for fila in files if fila ["id_antena"] == "EST01/ANT02"]
    
    assert all(fila["canals_utilitzats"] != "" for fila in files_altra_antena)
    
    assert len(files_antena) == 4
    
    assert files_antena [0]["canals_utilitzats"] != ""
    assert files_antena [1]["canals_utilitzats"] != ""
    
    assert files_antena [2]["canals_utilitzats"] == ""
    assert files_antena [3]["canals_utilitzats"] == ""
    
def test_generar_escenari_collapse_ocupacio_alta(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    antenes = antenes_prova()
    
    monkeypatch.setattr(generador,"llegir_antenes",lambda ruta:antenes,)
    
    ruta = tmp_path / "collapse.csv"
    
    generar_escenari("collapse", 10,42,ruta)
    
    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))
        
    for fila in files:
        if fila["canals_utilitzats"] == "":
            continue
            
        antena = next(a for a in antenes if a.id == fila["id_antena"])
        
        canals = int(fila["canals_utilitzats"])
        minim = ceil(0.9 * antena.canals_totals)
        
        assert minim <= canals <= antena.canals_totals
    
def test_generar_escenari_collapse_fallada(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(generador, "llegir_antenes", lambda ruta: antenes_prova(),)
    
    ruta = tmp_path / "collapse.csv"
    
    generar_escenari("collapse", 20,42,ruta)
    
    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))
        
    files_antena = [
        fila for fila in files
        if fila["id_antena"] == "EST01/ANT01"
    ]
    
    assert files_antena[0]["canals_utilitzats"] != ""
    assert files_antena[1]["canals_utilitzats"] != ""
    assert files_antena[2]["canals_utilitzats"] == ""
    assert files_antena[3]["canals_utilitzats"] == ""

def test_gener_escenari_sense_antenes(tmp_path, monkeypatch):
    import pytest
    import greencell.generador as generador
    
    monkeypatch.setattr(generador, "llegir_antenes", lambda ruta: [],)
    
    with pytest.raises(ValueError):
        generar_escenari("normal",20,40,tmp_path / "buit.csv")  
        
def test_generar_escenari_fallada_durada_insuficient(tmp_path, monkeypatch):
    import pytest
    import greencell.generador as generador
    
    monkeypatch.setattr(generador,"llegir_antenes",lambda ruta: antenes_prova(),)
    
    with pytest.raises(ValueError):
        generar_escenari("fallada", 5,42,tmp_path / "fallada.csv")  

def test_generar_escenari_fallada_durada_minima(tmp_path, monkeypatch):
    import greencell.generador as generador

    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes_prova(),
    )

    ruta = tmp_path / "fallada.csv"

    generar_escenari("fallada", 10, 42, ruta)

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))

    assert len(files) == 4
    files_antena = [
    fila for fila in files
    if fila["id_antena"] == "EST01/ANT01"
    ]

    assert files_antena[0]["canals_utilitzats"] != ""
    assert files_antena[1]["canals_utilitzats"] == ""
    
def test_generar_collapse_reproductible(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(generador,"llegir_antenes", lambda ruta: antenes_prova(),)
    
    ruta1 = tmp_path / "collapse1.csv"
    ruta2 = tmp_path / "collpase2.csv"
    
    generar_escenari("collapse",20,42,ruta1)
    generar_escenari("collapse",20,42,ruta2)
    
    assert ruta1.read_text(encoding="utf-8") == ruta2.read_text(encoding="utf-8")  
         
@pytest.mark.parametrize("durada",[-5,10.5,True,False])
def test_generar_escenari_durada_invalida_valors(tmp_path, durada):
    with pytest.raises(ValueError):
        generar_escenari("normal", durada, 42, tmp_path / "error.csv")

def test_generar_escenari_normal_sense_fallades(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(generador, "llegir_antenes", lambda ruta: antenes_prova(),)
    ruta = tmp_path / "normal.csv"
    
    generar_escenari("normal", 20, 42, ruta)
    
    with open(ruta, encoding = "utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))
    
    assert len(files) == 8
    assert all(fila["canals_utilitzats"] != "" for fila in files)
        
def test_generar_escenari_fallada_reproductible(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(generador, "llegir_antenes", lambda ruta: antenes_prova(),)
    
    ruta1 = tmp_path / "fallada1.csv"
    ruta2 = tmp_path / "fallada2.csv"
    
    generar_escenari("fallada", 20, 42, ruta1)
    generar_escenari("fallada", 20, 42, ruta2)
    
    assert ruta1.read_text(encoding="utf-8") == ruta2.read_text(encoding="utf-8")

@pytest.mark.parametrize("tipus", ["fallada", "collapse"])
def test_generar_escenari_durada_insuficient_per_tipus(tmp_path, tipus):
    with pytest.raises(ValueError):
        generar_escenari(tipus, 5, 42, tmp_path / "error.csv")
        
def test_generar_escenari_fallada_durada_imparell(tmp_path, monkeypatch):
    import greencell.generador as generador
    
    monkeypatch.setattr(generador, "llegir_antenes", lambda ruta: antenes_prova(),)
    
    ruta = tmp_path / "fallada.csv"
    
    generar_escenari("fallada", 25, 42, ruta)
    
    with open(ruta, encoding = "utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))
    
    files_antena = [
        fila for fila in files
        if fila["id_antena"] == "EST01/ANT01"
    ]

    assert len(files_antena) == 5

    assert all(
        fila["canals_utilitzats"] != ""
        for fila in files_antena[:3]
    )

    assert all(
        fila["canals_utilitzats"] == ""
        for fila in files_antena[3:]
    )    

def test_generar_collapse_mante_ocupacio_antenes_restants(tmp_path, monkeypatch):
    import greencell.generador as generador

    antenes = antenes_prova()

    monkeypatch.setattr(
        generador,
        "llegir_antenes",
        lambda ruta: antenes,
    )

    ruta = tmp_path / "collapse.csv"

    generar_escenari("collapse", 20, 42, ruta)

    with open(ruta, encoding="utf-8", newline="") as fitxer:
        files = list(csv.DictReader(fitxer))

    files_altra_antena = [
        fila for fila in files
        if fila["id_antena"] == "EST01/ANT02"
    ]

    minim = ceil(0.90 * 50)

    assert len(files_altra_antena) == 4

    for fila in files_altra_antena:
        canals = int(fila["canals_utilitzats"])
        assert minim <= canals <= 50