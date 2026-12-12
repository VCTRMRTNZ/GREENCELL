"""Models de consum de GreenCell: """

from greencell.models import Antena, Estacio

def potencia_antena(antena: Antena) -> float:
    return antena.potencia()

def potencia_estacio(estacio: Estacio) -> float:
    return sum(Antena.potencia(a) for a in estacio.antenes)