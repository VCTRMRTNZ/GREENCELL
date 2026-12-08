from greencell.models import Antena

def test_percentatge_amb_40_de_100_es_40():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 40
    assert a.percentatge() == 40.0

