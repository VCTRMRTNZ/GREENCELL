"""Simulació utilitzant mètodes i dades"""

from greencell.models import Estacio, Antena

def demanda_estacio(estacio, mostra) -> int:
    return sum(mostra[a.id] for a in estacio.antenes)
