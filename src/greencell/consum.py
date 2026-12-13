"""Models de consum de GreenCell: """

from greencell.models import Antena, Estacio

def potencia_antena(antena: Antena) -> float:
    return antena.potencia()

def potencia_estacio(estacio: Estacio) -> float:
    return sum(Antena.potencia(a) for a in estacio.antenes)

def energia_mostra(potencia_w: float, mostra_s: int) -> float:
    return (mostra_s/3600*potencia_w)/1000

def estalvi_percent(energia_ref: float, energia_opt: float) -> float:
    if energia_ref == 0:
        return 0.0
    return ((energia_ref-energia_opt)/energia_ref)*100