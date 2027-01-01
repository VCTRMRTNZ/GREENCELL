"""Tests de simulació"""

from greencell.models import Antena, Estacio, EstatEnergia, Nivell, Avis, Admissio
from greencell.simulador import demanda_estacio, ajustar_a_demanda, potencia_referencia, files_estacio, simular_mostra, simular
import random, pytest

def creacio_antenes_aux():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    e = Estacio("E1", [a1, a2, a3])

    return e

def test_demanda_estacio_suma_les_antenes_de_lestacio():

    e = creacio_antenes_aux()

    mostra = {"A1": 30, "A2": 20, "A3": 10, "ALTRA": 99}
    assert demanda_estacio(e, mostra) == 60

def test_ajustar_a_demanda_reparteix_quan_falten_canals():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 70, 70, r)

    assert sobrants == 0
    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_ajustar_a_demanda_nomes_reparteix_la_diferencia():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 70
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 100, 70, r)

    assert sobrants == 0
    assert e.antenes[0].canals == 30
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_ajustar_a_demanda_treu_canals_quan_sobren():
    
    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 120, 70, r)

    assert sobrants == 0
    assert sum(a.canals for a in e.antenes) == 120

def test_ajustar_a_demanda_amb_demanda_zero_buida_lestacio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50

    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    sobrants = ajustar_a_demanda(e, 0, 70, r)

    assert sobrants == 0
    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 0
    assert e.antenes[2].canals == 0

def test_ajustar_a_demanda_treure_amb_la_mateixa_llavor_es_igual():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50

    e1 = Estacio("E1", [a1, a2, a3])

    b1 = Antena("B1", 100, 20.0, 100.0)
    b2 = Antena("B2", 100, 20.0, 80.0)
    b3 = Antena("B3", 100, 20.0, 120.0)

    b1.canals = 50
    b2.canals = 50
    b3.canals = 50

    e2 = Estacio("E2", [b1, b2, b3])

    r1 = random.Random(7)
    ajustar_a_demanda(e1, 120, 70, r1)

    r2 = random.Random(7)
    ajustar_a_demanda(e2, 120, 70, r2)

    assert [a.canals for a in e1.antenes] == [a.canals for a in e2.antenes]

def test_potencia_referencia_usa_els_canals_del_fitxer():

    e = creacio_antenes_aux()

    mostra = {"A1": 50, "A2": 50, "A3": 50}

    assert potencia_referencia(e, mostra) == pytest.approx(180.0)

def test_potencia_referencia_ignora_lestat_actual():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 70
    a2.canals = 0
    a2.estat_energia = EstatEnergia.OFF

    e1 = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 50, "A2": 50, "A3": 50}

    assert potencia_referencia(e1, mostra) == pytest.approx(180.0)
    assert a2.estat_energia == EstatEnergia.OFF
    assert a1.canals == 70

def test_files_estacio_una_fila_per_antena():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 0
    a2.estat_energia = EstatEnergia.OFF
    a3.canals = 100

    e = Estacio("E1", [a1, a2, a3])

    files = files_estacio(e)

    assert len(files) == 3
    assert files[0].id_antena == "A1"
    assert files[0].canals == 50
    assert files[0].nivell == Nivell.MID
    assert files[0].potencia_w == pytest.approx(60.0)

    assert files[1].estat_energia == EstatEnergia.OFF
    assert files[1].potencia_w == pytest.approx(0.0)

    assert files[2].nivell == Nivell.CRIT
    assert files[2].potencia_w == pytest.approx(120.0)

def test_simular_mostra_calcula_un_cas_a_ma():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 40, "A2": 40, "A3": 40}

    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 70, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(1)

    r = simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert r.temps_s == 0
    assert r.id_estacio == "E1"
    assert len(r.files) == 3
    assert r.potencia_w == pytest.approx(142.0)
    assert r.potencia_ref_w == pytest.approx(156.0)
    assert r.energia_opt_kwh == pytest.approx(0.142)
    assert r.energia_ref_kwh == pytest.approx(0.156)
    assert r.estalvi_percent == pytest.approx(8.974, rel=1e-3)
    assert r.nivell_estacio == Nivell.MID
    assert r.avisos == []

def test_simular_acumula_lenergia_entre_mostres():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])
    estacions = {"E1": e}

    mostres = {0: {"A1": 40, "A2": 40, "A3": 40}, 5: {"A1": 40, "A2": 40, "A3": 40}, 10: {"A1": 40, "A2": 40, "A3": 40}}

    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 70, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(1)

    resultats = list(simular(estacions, mostres, parametres, rng))

    assert len(resultats) == 3
    assert [r.temps_s for r in resultats] == [0, 5, 10]
    assert resultats[2].energia_opt_kwh == pytest.approx(0.426)
    assert resultats[2].energia_ref_kwh == pytest.approx(0.468)

def test_demanda_estacio_fallada_usa_ultim_valor():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    mostra = {"A1": None, "A2": 20}

    a1.ultim_valor = 30
    
    e = Estacio("E1", [a1, a2])

    assert demanda_estacio(e, mostra) == 50

def test_demanda_estacio_fallada_sense_ultim_valor_es_zero():

    a1 = Antena("A1", 100, 20.0, 100.0)

    mostra = {"A1": None}

    a1.ultim_valor = None
    
    e = Estacio("E1", [a1])

    assert demanda_estacio(e, mostra) == 0

def test_potencia_referencia_fallada_usa_ultim_valor():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    mostra = {"A1": None, "A2": 20}

    a1.ultim_valor = 30
    
    e = Estacio("E1", [a1, a2])

    assert potencia_referencia(e, mostra) == pytest.approx(76.0)

def test_simular_mostra_fallada_afegeix_avis_i_reparteix_demanda():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    mostra1 = {"A1": 40, "A2": 40, "A3": 40}

    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 70, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(1)

    r1 = simular_mostra(e, mostra1, 0, parametres, rng, 0.0, 0.0)

    mostra2 = {"A1": 40, "A2": None, "A3": 40}

    r2 = simular_mostra(e, mostra2, 5, parametres, rng, 0.0, 0.0)

    assert Avis.FALLADA_ANTENA in r2.avisos

    fila_a2 = next(f for f in r2.files if f.id_antena == "A2")
    assert fila_a2.estat_energia == EstatEnergia.OFF
    assert fila_a2.canals == 0

    assert sum(f.canals for f in r2.files) == 120

def test_simular_mostra_recupera_antena_i_treu_avis():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 0
    a2.canals = 0
    a3.canals = 0

    e = Estacio("E1", [a1, a2, a3])

    mostra1 = {"A1": 40, "A2": 40, "A3": 40}

    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 70, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(1)

    r1 = simular_mostra(e, mostra1, 0, parametres, rng, 0.0, 0.0)

    mostra2 = {"A1": 40, "A2": None, "A3": 40}

    r2 = simular_mostra(e, mostra2, 5, parametres, rng, 0.0, 0.0)

    mostra3 = {"A1": 40, "A2": 40, "A3": 40}

    r3 = simular_mostra(e, mostra3, 10, parametres, rng, 0.0, 0.0)

    assert Avis.FALLADA_ANTENA not in r3.avisos

    fila_a2 = next(f for f in r3.files if f.id_antena == "A2")
    assert fila_a2.estat_energia == EstatEnergia.ON

    assert sum(f.canals for f in r3.files) == 120

def test_simular_mostra_obre_antena_si_hi_ha_demanda_sense_cobrir():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    a1.canals = 0
    a2.estat_energia = EstatEnergia.OFF
    
    e = Estacio("E1", [a1, a2])

    mostra = {"A1": 100, "A2": 50}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(0)

    r = simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert a2.estat_energia == EstatEnergia.ON
    assert a2.admissio == Admissio.ADMISSIO
    assert a1.canals == 100
    assert a2.canals == 50
    assert Avis.DEMANDA_SENSE_COBRIR not in r.avisos

def test_simular_mostra_avisa_si_calen_mes_antenes():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    
    e = Estacio("E1", [a1, a2])

    mostra = {"A1": 100, "A2": 100}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(0)

    r = simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert Avis.CALEN_MES_ANTENES in r.avisos

def test_simular_mostra_no_obre_antenes_si_no_cal():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    a1.canals = 0
    a2.estat_energia = EstatEnergia.OFF
    
    e = Estacio("E1", [a1, a2])

    mostra = {"A1": 20, "A2": 0}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95}
    rng = random.Random(0)

    r = simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert a1.canals == 20
    assert a2.estat_energia == EstatEnergia.OFF

def test_simular_mostra_posa_una_antena_en_no_admissio_amb_demanda_baixa():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)
    
    e = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 20, "A2": 20, "A3": 20}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95, "marge_dormir": 65}
    rng = random.Random(0)

    for _ in range(24):
        simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert len([a for a in e.antenes if a.admissio == Admissio.NO_ADMISSIO]) == 1

def test_simular_mostra_no_posa_cap_antena_en_no_admissio_amb_historial_incomplet():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)
    
    e = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 20, "A2": 20, "A3": 20}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95, "marge_dormir": 65}
    rng = random.Random(0)

    for _ in range(23):
        simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert len([a for a in e.antenes if a.admissio == Admissio.NO_ADMISSIO]) == 0

def test_simular_mostra_nomes_posa_una_antena_en_no_admissio_a_la_vegada():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)
    
    e = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 20, "A2": 20, "A3": 20}
    parametres = {"p_desconnexio": 0.0, "limit_ompliment": 100, "mostra_s": 3600, "crit_instant": 95, "marge_dormir": 65}
    rng = random.Random(0)

    for _ in range(30):
        simular_mostra(e, mostra, 0, parametres, rng, 0.0, 0.0)

    assert len([a for a in e.antenes if a.admissio == Admissio.NO_ADMISSIO]) == 1