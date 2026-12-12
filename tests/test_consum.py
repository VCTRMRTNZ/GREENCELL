from greencell.models import Antena, EstatEnergia, Estacio
from greencell.consum import potencia_antena, potencia_estacio, energia_mostra, estalvi_percent
import pytest

@pytest.mark.parametrize("canals, esperat", [
    (0, 20.0),
    (50, 60.0),
    (100, 100.0)
])

def test_potencia_antena_segons_canals(canals, esperat):

    a = Antena("A1", 100, 20.0, 100.0)
    a.canals = canals

    assert potencia_antena(a) == pytest.approx(esperat)

def test_potencia_antena_off_es_zero():

    a = Antena("A1", 100, 20.0, 100.0)
    a.canals = 50
    a.estat_energia = EstatEnergia.OFF

    assert potencia_antena(a) == 0.0

def test_potencia_estacio_suma_les_antenes():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 50.0)

    a1.canals = 50
    a2.canals = 100

    e1 = Estacio("E1", [a1, a2])

    assert potencia_estacio(e1) == pytest.approx(110.0)

def test_potencia_estacio_una_antena_off():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 50.0)

    a1.canals = 50
    a2.estat_energia = EstatEnergia.OFF

    e1 = Estacio("E1", [a1, a2])

    assert potencia_estacio(e1) == pytest.approx(60.0)

@pytest.mark.parametrize("potencia_w, mostra_s, esperat", [
    (1000.0, 3600, 1.0),
    (500.0, 7200, 1.0),
    (0.0, 5, 0.0),
    (60.0, 5, ((60*5)/3600000)) #Faig el càlcul a la prova, degut al nombre petit que dona i el fet que sigui periòdic
])

def test_energia_mostra_en_kwh(potencia_w, mostra_s, esperat):

    assert energia_mostra(potencia_w, mostra_s) == pytest.approx(esperat)

@pytest.mark.parametrize("energia_ref, energia_opt, esperat", [
    (100.0, 80.0, 20.0),
    (100.0, 100.0, 0.0),
    (100.0, 120.0, -20.0),
    (0.0, 0.0, 0.0)
])

def test_estalvi_percent(energia_ref, energia_opt, esperat):

    assert estalvi_percent(energia_ref, energia_opt) == pytest.approx(esperat)
