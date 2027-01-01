"""Algorisme de Greencell"""

from greencell.models import Estacio, EstatEnergia, Admissio, Nivell, Avis
from greencell.models import nivell_de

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

def aplicar_desconnexions(estacio, rng, p_desconnexio) -> None:
    for a in estacio.antenes_en(EstatEnergia.ON):
        caigudes = sum(1 for _ in range(a.canals) if rng.random() < p_desconnexio)
        a.treure(caigudes)

def calcular_nivells(estacio, parametres) -> None:
    return estacio.historial_ocupacio.append(estacio.percentatge())

def detectar_fallades(estacio, mostra):
    
    ids_en_fallada = []

    for a in estacio.antenes:
        valor = mostra[a.id]
        if valor is None:
            a.estat_energia = EstatEnergia.OFF
            a.canals = 0
            a.en_fallada = True
            ids_en_fallada.append(a.id)
        elif valor is not None and a.en_fallada == True:
            a.estat_energia = EstatEnergia.ON
            a.admissio = Admissio.ADMISSIO
            a.en_fallada = False
        if valor is not None:
            a.ultim_valor = valor
    return ids_en_fallada

def antena_a_obrir(estacio, percentatge):
    no_admissio = []
    for a in estacio.antenes:
        if a.estat_energia == EstatEnergia.ON and a.admissio == Admissio.NO_ADMISSIO:
            no_admissio.append(a)

    if no_admissio:
        if percentatge > 95:
            return max(no_admissio, key=lambda a: a.canals_totals)
        else:
            return min(no_admissio, key=lambda a: a.canals_totals)
    apagades = []
    for a in estacio.antenes:
        if a.estat_energia == EstatEnergia.OFF and not a.en_fallada:
            apagades.append(a)

    if apagades:
        return min(apagades, key=lambda a: a.potencia_max)
    
    return None

def cal_augmentar_capacitat(estacio, parametres, sobrants):
    if sobrants > 0:
        return True
    if estacio.percentatge() > parametres["crit_instant"]:
        return True
    if len(estacio.historial_ocupacio) == estacio.finestra and all(nivell_de(p) == Nivell.CRIT for p in estacio.historial_ocupacio):
        return True
    if len(estacio.historial_ocupacio) == estacio.finestra and estacio.nivell() in (Nivell.HIGH, Nivell.CRIT) and tendencia_creixent(estacio.historial_ocupacio):
        return True
    return False

def tendencia_creixent(historial):

    valors = list(historial)

    mig = len(valors) // 2

    if sum(valors[mig:]) / len(valors[mig:]) > sum(valors[:mig]) / len(valors[:mig]):
        return True
    else:
        return False

def augmentar_capacitat(estacio, parametres):

    while estacio.nivell() in [Nivell.HIGH, Nivell.CRIT]:
        antena = antena_a_obrir(estacio, estacio.percentatge())
        if antena == None:
            break
        antena.estat_energia = EstatEnergia.ON
        antena.admissio = Admissio.ADMISSIO

    avisos = []
    if estacio.nivell() == Nivell.CRIT:
        avisos.append(Avis.CALEN_MES_ANTENES)

    estacio.historial_ocupacio.clear()
    estacio.historial_demanda.clear()

    return avisos

def antena_candidata_dormir(estacio):

    return min(estacio.antenes_en(EstatEnergia.ON, Admissio.ADMISSIO), key=lambda a: a.canals, default=None)

def cal_posar_no_admissio(estacio, parametres) -> bool:

    if ((len(estacio.historial_demanda) == estacio.finestra) and 
        (list(estacio.antenes_en(EstatEnergia.ON, Admissio.NO_ADMISSIO)) == []) and 
        (len(list(estacio.antenes_en(EstatEnergia.ON, Admissio.ADMISSIO))) >= 2) and 
        (((sum(estacio.historial_demanda)/len(estacio.historial_demanda))/(estacio.capacitat_activa() - antena_candidata_dormir(estacio).canals_totals))*100 < parametres["marge_dormir"]) and 
        (tendencia_creixent(estacio.historial_demanda) is False)):

        return True
    else:
        return False

def posar_no_admissio(estacio):

    antena = antena_candidata_dormir(estacio)
    if antena == None:
        pass
    antena.admissio = Admissio.NO_ADMISSIO
    antena.mostres_en_no_admissio = 0

    estacio.historial_ocupacio.clear()
    estacio.historial_demanda.clear()