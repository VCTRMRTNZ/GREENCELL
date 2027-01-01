"""Simulació utilitzant mètodes i dades"""

from greencell.models import Estacio, Antena, EstatEnergia, FilaAntena, ResultatMostra, Avis
from greencell.algorisme import repartir, aplicar_desconnexions, calcular_nivells, detectar_fallades, cal_augmentar_capacitat, augmentar_capacitat, cal_posar_no_admissio, posar_no_admissio
from greencell.consum import potencia_antena, energia_mostra, estalvi_percent, potencia_estacio
from dataclasses import replace

def demanda_estacio(estacio, mostra) -> int:
    return sum(canals_mostra(a, mostra) for a in estacio.antenes)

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

    return sum(potencia_antena(replace(a, canals=canals_mostra(a, mostra), estat_energia=EstatEnergia.ON)) for a in estacio.antenes)

def files_estacio(estacio) -> list[FilaAntena]:
    a = [FilaAntena(id_antena=a.id, estat_energia=a.estat_energia, admissio=a.admissio, canals=a.canals, percentatge=a.percentatge(), nivell=a.nivell(), potencia_w=a.potencia()) for a in estacio.antenes]
    return a

def simular_mostra(estacio, mostra, temps_s, parametres, rng, energia_ref_acum, energia_opt_acum) -> ResultatMostra:

    fallades = detectar_fallades(estacio, mostra)
    demanda = demanda_estacio(estacio, mostra)
    aplicar_desconnexions(estacio, rng, parametres["p_desconnexio"])
    sobrants = ajustar_a_demanda(estacio, demanda, parametres["limit_ompliment"], rng)
    calcular_nivells(estacio, parametres)
    estacio.historial_demanda.append(demanda)

    avisos_capacitat = []
    if cal_augmentar_capacitat(estacio, parametres, sobrants):
        avisos_capacitat = augmentar_capacitat(estacio, parametres)
        if sobrants > 0:
            sobrants = repartir(estacio, sobrants, parametres["limit_ompliment"])

    elif cal_posar_no_admissio(estacio, parametres):
        posar_no_admissio(estacio)

    potencia_w = potencia_estacio(estacio)
    potencia_ref_w = potencia_referencia(estacio, mostra)
    energia_opt = energia_opt_acum + energia_mostra(potencia_w, parametres["mostra_s"])
    energia_ref = energia_ref_acum + energia_mostra(potencia_ref_w, parametres["mostra_s"])
    estalvi = estalvi_percent(energia_ref, energia_opt)
    avisos = []
    avisos.extend(avisos_capacitat)

    if fallades != []:
        avisos.append(Avis.FALLADA_ANTENA)
    if sobrants > 0:
        avisos.append(Avis.DEMANDA_SENSE_COBRIR)

    return ResultatMostra(
    temps_s=temps_s,
    id_estacio=estacio.id,
    files=files_estacio(estacio),
    potencia_w=potencia_estacio(estacio),
    potencia_ref_w=potencia_referencia(estacio, mostra),
    energia_opt_kwh=energia_opt,
    energia_ref_kwh=energia_ref,
    estalvi_percent=estalvi,
    nivell_estacio=estacio.nivell(),
    avisos=avisos,
)

def simular(estacions, mostres, parametres, rng):
    ref_acum = {e.id: 0.0 for e in estacions.values()}
    opt_acum = {e.id: 0.0 for e in estacions.values()}

    for temps_s in sorted(mostres):
        mostra = mostres[temps_s]
        for estacio in estacions.values():
            r = simular_mostra(estacio, mostra, temps_s, parametres, rng, ref_acum[estacio.id], opt_acum[estacio.id])
            ref_acum[estacio.id] = r.energia_ref_kwh
            opt_acum[estacio.id] = r.energia_opt_kwh
            yield r

def canals_mostra(antena, mostra):
    if mostra[antena.id] is None and antena.ultim_valor is None:
        return 0
    if mostra[antena.id] is None:
        return antena.ultim_valor
    if mostra[antena.id] is not None:
        return mostra[antena.id]
