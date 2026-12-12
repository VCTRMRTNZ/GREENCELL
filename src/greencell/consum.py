"""Models de consum de GreenCell: """

from greencell.models import Antena

def potencia_antena(antena: Antena) -> float:
    return antena.potencia()
