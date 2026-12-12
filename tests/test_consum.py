from greencell.models import Antena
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