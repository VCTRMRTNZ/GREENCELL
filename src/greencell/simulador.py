"""Simulació utilitzant mètodes i dades"""

from greencell.models import Estacio, Antena, EstatEnergia
from greencell.algorisme import repartir

def demanda_estacio(estacio, mostra) -> int:
    return sum(mostra[a.id] for a in estacio.antenes)

def ajustar_a_demanda(estacio, demanda, limit_ompliment, rng) -> int:
    actuals = sum(a.canals for a in estacio.antenes_en(EstatEnergia.ON))
    diferencia = demanda - actuals
    if diferencia>0:
        return repartir(estacio, diferencia, limit_ompliment)
    return 0