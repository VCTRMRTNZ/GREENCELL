from greencell.models import Antena, EstatEnergia
from greencell.consum import potencia_antena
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