"""Test de l'algorime de Greencell"""

from greencell.models import Antena, Estacio
from greencell.algorisme import repartir

def creacio_antenes_aux():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    e = Estacio("E1", [a1, a2, a3])

    return e

def test_repartir_omple_primer_la_mes_eficient():

    e = creacio_antenes_aux()

    sobrants = repartir(e, 70, 70)

    assert sobrants == 0
    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_repartir_fase_2_omple_fins_al_100():

    e = creacio_antenes_aux()

    sobrants = repartir(e, 250, 70)

    assert sobrants == 0

    assert e.antenes[0].canals == 80
    assert e.antenes[1].canals == 100
    assert e.antenes[2].canals == 70