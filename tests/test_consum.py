from greencell.models import Antena, EstatEnergia, Estacio
from greencell.consum import potencia_antena, potencia_estacio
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