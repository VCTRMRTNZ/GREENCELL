"""Models de dades de GreenCell: enums, Antena, Estacio i Resultats"""

from enum import Enum

class EstatEnergia(Enum):
    
    ON = "on"
    OFF = "off"


class Admissio(Enum):

    ADMISSIO = "ADMISSIO"
    NO_ADMISSIO = "NO_ADMISSIO"


class Nivell(Enum):

    LOW = "LOW"
    MID = "MID"
    HIGH = "HIGH"
    CRIT = "CRIT"


class Avis(Enum):

    CAP = "CAP"
    FALLADA_ANTENA = "FALLADA_ANTENA"
    DEMANDA_SENSE_COBRIR = "DEMANDA_SENSE_COBRIR"
    CALEN_MES_ANTENES = "CALEN_MES_ANTENES"

