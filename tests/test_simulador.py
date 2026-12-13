"""Tests de simulació"""

from greencell.models import Antena, Estacio
from greencell.simulador import demanda_estacio

def creacio_antenes_aux():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    e = Estacio("E1", [a1, a2, a3])

    return e

def test_demanda_estacio_suma_les_antenes_de_lestacio():

    e = creacio_antenes_aux()

    mostra = {"A1": 30, "A2": 20, "A3": 10, "ALTRA": 99}
    assert demanda_estacio(e, mostra) == 60