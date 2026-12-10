from greencell.models import Antena
from greencell.models import Nivell
from greencell.models import nivell_de
import pytest

def test_percentatge_amb_40_de_100_es_40():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 40
    assert a.percentatge() == 40.0

def test_pendent_20_a_100_w_en_100_canals_es_0_8():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    assert a.pendent() == pytest.approx(0.8)

@pytest.mark.parametrize("percentatge, esperat", [
    (0.0, Nivell.LOW),
    (29.9, Nivell.LOW),
    (30.0, Nivell.MID),
    (69.9, Nivell.MID),
    (70.0, Nivell.HIGH),
    (89.9, Nivell.HIGH),
    (90.0, Nivell.CRIT),
    (100.0, Nivell.CRIT),
])

def test_nivell_de_als_limits(percentatge, esperat):

    assert nivell_de(percentatge) == esperat


def test_antena_nivell_amb_75_de_100_canals_es_high():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 75
    assert a.nivell() == Nivell.HIGH
