"""Tests de simulació"""

from greencell.models import Antena, Estacio
from greencell.algorisme import repartir
from greencell.simulador import demanda_estacio, ajustar_a_demanda
import random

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

def test_ajustar_a_demanda_reparteix_quan_falten_canals():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 70, 70, r)

    assert sobrants == 0
    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_ajustar_a_demanda_nomes_reparteix_la_diferencia():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 70
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 100, 70, r)

    assert sobrants == 0
    assert e.antenes[0].canals == 30
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0