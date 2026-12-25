"""Models de dades de GreenCell: enums, Antena, Estacio i Resultats"""

from enum import Enum
from dataclasses import dataclass, field
from collections import deque

class EstatEnergia(Enum):
    
    ON = "ON"
    OFF = "OFF"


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

LLINDARS_PER_DEFECTE = (30.0, 70.0, 90.0)

@dataclass
class Antena():

    id: str
    canals_totals: int
    potencia_min: float
    potencia_max: float

    canals: int = 0
    estat_energia: EstatEnergia = EstatEnergia.ON
    admissio: Admissio = Admissio.ADMISSIO
    mostres_en_no_admissio: int = 0
    ultim_valor: int | None = None
    en_fallada: bool = False

    def percentatge(self) -> float:
        if(self.canals_totals == 0):
            return 0
        return self.canals/self.canals_totals*100

    def pendent(self) -> float:
        if(self.canals_totals == 0):
            return 0.0
        return (self.potencia_max-self.potencia_min)/self.canals_totals

    def nivell(self) -> Nivell:
        return nivell_de(self.percentatge())

    def potencia(self) -> float:
        if(self.estat_energia == EstatEnergia.OFF):
            return 0.0
        else:
            return self.potencia_min + self.pendent()*self.canals

    def espai(self, limit_pct: int = 100) -> int:
        return max(0, (self.canals_totals*limit_pct//100) - self.canals)

    def afegir(self, n: int) -> int:
        afegits = min(n, self.espai())
        self.canals += afegits

        return afegits

    def treure(self, n: int) -> int:
        trets = min(n, self.canals)
        self.canals -= trets

        return trets

@dataclass
class Estacio():
    id: str
    antenes: list[Antena]

    finestra: int = 24
    historial_demanda: deque = field(init=False)
    historial_ocupacio: deque = field(init=False)

    def __post_init__(self) -> None:
        self.historial_demanda = deque(maxlen=self.finestra)
        self.historial_ocupacio = deque(maxlen=self.finestra)

    def antenes_en(self, estat_energia: EstatEnergia, admissio: Admissio | None = None) -> list[Antena]:
        return (a for a in self.antenes if (a.estat_energia == estat_energia and (admissio is None or a.admissio == admissio)))

    def capacitat_activa(self) -> int:
        return sum(a.canals_totals for a in self.antenes_en(EstatEnergia.ON, Admissio.ADMISSIO))

    def canals_admissio(self) -> int:
        return sum(a.canals for a in self.antenes_en(EstatEnergia.ON, Admissio.ADMISSIO))

    def percentatge(self) -> float:
        if(self.capacitat_activa() == 0):
            return 0.0
        return self.canals_admissio() / self.capacitat_activa() * 100

    def nivell(self) -> Nivell:
        return nivell_de(self.percentatge())
    

def nivell_de(percentatge: float, llindars=LLINDARS_PER_DEFECTE) -> Nivell:
    mid, high, crit = llindars
    if(percentatge < mid):
        return Nivell.LOW
    elif(percentatge < high):
        return Nivell.MID
    elif(percentatge < crit):
        return Nivell.HIGH
    else:
        return Nivell.CRIT
    
@dataclass
class FilaAntena():
    
    id_antena: str
    estat_energia: EstatEnergia
    admissio: Admissio
    canals: int
    percentatge: float
    nivell: Nivell
    potencia_w: float

@dataclass
class ResultatMostra():

    temps_s: int
    id_estacio: str
    files: list[FilaAntena]
    potencia_w: float
    potencia_ref_w: float
    energia_opt_kwh: float
    energia_ref_kwh: float
    estalvi_percent: float
    nivell_estacio: Nivell

    avisos: list[Avis] = field(default_factory=list)

