"""Simulació utilitzant mètodes i dades"""

from greencell.models import Estacio, Antena, EstatEnergia, FilaAntena
from greencell.algorisme import repartir
from greencell.consum import potencia_antena
from dataclasses import replace

def demanda_estacio(estacio, mostra) -> int:
    return sum(mostra[a.id] for a in estacio.antenes)

def ajustar_a_demanda(estacio, demanda, limit_ompliment, rng) -> int:
    actuals = sum(a.canals for a in estacio.antenes_en(EstatEnergia.ON))
    diferencia = demanda - actuals
    if diferencia>0:
        return repartir(estacio, diferencia, limit_ompliment)
    elif diferencia == 0:
        return 0
    else:
        for _ in range(-diferencia):
            candidates = [a for a in estacio.antenes_en(EstatEnergia.ON) if a.canals > 0]
            a = rng.choice(candidates)
            a.treure(1)
        return 0

def potencia_referencia(estacio, mostra) -> float:

    return sum(potencia_antena(replace(a, canals=mostra[a.id], estat_energia=EstatEnergia.ON)) for a in estacio.antenes)

def files_estacio(estacio) -> list[FilaAntena]:
    a = [FilaAntena(id_antena=a.id, estat_energia=a.estat_energia, admissio=a.admissio, canals=a.canals, percentatge=a.percentatge(), nivell=a.nivell(), potencia_w=a.potencia()) for a in estacio.antenes]
    return a