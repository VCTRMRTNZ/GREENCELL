"""Algorisme de Greencell"""

from greencell.models import Estacio, EstatEnergia, Admissio

def repartir(estacio: Estacio, n: int, limit_ompliment: int) -> int:

    candidates = sorted(estacio.antenes_en(EstatEnergia.ON, Admissio.ADMISSIO), key= lambda a: a.pendent())

    restants = n

    for a in candidates:
        cabuts = min(restants, a.espai(limit_ompliment))
        posats = a.afegir(cabuts)
        restants -= posats

    for a in candidates:
        cabuts = min(restants, limit_ompliment)
        posats = a.afegir(cabuts)
        restants -= posats

    return restants

