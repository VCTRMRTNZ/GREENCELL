"""Test de l'algorime de Greencell"""

from greencell.models import Antena, Estacio, EstatEnergia, Admissio, Nivell, Avis
from greencell.algorisme import (
    repartir, aplicar_desconnexions, calcular_nivells,
    detectar_fallades, antena_a_obrir, cal_augmentar_capacitat,
    tendencia_creixent, augmentar_capacitat, antena_candidata_dormir,
    cal_posar_no_admissio, posar_no_admissio)

import random

def creacio_antenes_aux():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    e = Estacio("E1", [a1, a2, a3])

    return e

def test_repartir_omple_primer_la_mes_eficient():

    e = creacio_antenes_aux()

    sobrants = repartir(e, 70, 70)

    assert sobrants == 0
    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_repartir_fase_2_omple_fins_al_100():

    e = creacio_antenes_aux()

    sobrants = repartir(e, 250, 70)

    assert sobrants == 0

    assert e.antenes[0].canals == 80
    assert e.antenes[1].canals == 100
    assert e.antenes[2].canals == 70

def test_repartir_demanda_sense_cobrir():

    e = creacio_antenes_aux()

    sobrants = repartir(e, 320, 70)

    assert sobrants == 20

    assert e.antenes[0].canals == 100
    assert e.antenes[1].canals == 100
    assert e.antenes[2].canals == 100

def test_repartir_ordena_per_pendent():

    e = creacio_antenes_aux()
    
    repartir(e, 120, 70)

    assert e.antenes[0].canals == 50
    assert e.antenes[1].canals == 70
    assert e.antenes[2].canals == 0

def test_repartir_ignora_antenes_que_no_admeten():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.estat_energia = EstatEnergia.OFF
    a2.admissio = Admissio.NO_ADMISSIO
    
    e = Estacio("E1", [a1, a2, a3])

    repartir(e, 70, 70)

    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 0
    assert e.antenes[2].canals == 70

def test_desconnexions_amb_probabilitat_zero_no_treu_res():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    p = 0.0

    aplicar_desconnexions(e, r, p)

    assert e.antenes[0].canals == 50
    assert e.antenes[1].canals == 50
    assert e.antenes[2].canals == 50

def test_desconnexions_amb_probabilitat_1_ho_treu_tot():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e = Estacio("E1", [a1, a2, a3])

    r = random.Random(1)
    p = 1.0

    aplicar_desconnexions(e, r, p)

    assert e.antenes[0].canals == 0
    assert e.antenes[1].canals == 0
    assert e.antenes[2].canals == 0

def test_desconnexions_amb_la_mateixa_llavor_donen_el_mateix():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e1 = Estacio("E1", [a1, a2, a3])

    b1 = Antena("A1", 100, 20.0, 100.0)
    b2 = Antena("A2", 100, 20.0, 80.0)
    b3 = Antena("A3", 100, 20.0, 120.0)

    b1.canals = 50
    b2.canals = 50
    b3.canals = 50
    
    e2 = Estacio("E2", [b1, b2, b3])

    r1 = random.Random(42)
    r2 = random.Random(42)
    p = 0.3

    aplicar_desconnexions(e1, r1, p)
    aplicar_desconnexions(e2, r2, p)

    assert [a.canals for a in e1.antenes] == [a.canals for a in e2.antenes]
    assert [a.canals for a in e1.antenes] != [50, 50, 50]

def test_calcular_nivells_afegeix_el_percentatge_a_lhistorial():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e1 = Estacio("E1", [a1, a2, a3])

    calcular_nivells(e1, {})

    assert list(e1.historial_ocupacio) == [50.0]

def test_calcular_nievlls_respecta_la_finestra():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e1 = Estacio("E1", [a1, a2, a3], finestra=2)

    for a in e1.antenes:
        a.canals = 30
    calcular_nivells(e1, {})

    for a in e1.antenes:
        a.canals = 50
    calcular_nivells(e1, {})

    for a in e1.antenes:
        a.canals = 80
    calcular_nivells(e1, {})

    assert list(e1.historial_ocupacio) == [50.0, 80.0]

def test_detectar_fallades_mostra_buida_posa_antena_off():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a2.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    mostra = {"A1": 20, "A2": None, "A3": 35}

    fall = detectar_fallades(e1, mostra)

    assert a2.estat_energia == EstatEnergia.OFF
    assert a2.canals == 0
    assert a2.en_fallada == True

    assert fall == ["A2"]

    assert a1.estat_energia == EstatEnergia.ON
    assert a1.en_fallada == False
    assert a3.estat_energia == EstatEnergia.ON
    assert a3.en_fallada == False

def test_detectar_fallades_recupera_antena_amb_valor():
    a1 = Antena("A1", 100, 20.0, 100.0)

    a1.estat_energia = EstatEnergia.OFF
    a1.en_fallada = True
    
    e1 = Estacio("E1", [a1])

    mostra = {"A1": 30}

    fall = detectar_fallades(e1, mostra)

    assert a1.estat_energia == EstatEnergia.ON
    assert a1.admissio == Admissio.ADMISSIO
    assert a1.en_fallada == False

    assert fall != ["A1"]

def test_detectar_fallades_guarda_ultim_valor():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2])

    mostra = {"A1": 25, "A2": 40}

    fall = detectar_fallades(e1, mostra)

    assert a1.ultim_valor == 25
    assert a1.estat_energia == EstatEnergia.ON
    assert a1.admissio == Admissio.ADMISSIO
    assert a1.en_fallada == False

    assert a2.ultim_valor == 40
    assert a2.estat_energia == EstatEnergia.ON
    assert a2.admissio == Admissio.ADMISSIO
    assert a2.en_fallada == False    

    assert fall == []

def test_antena_a_obrir_tria_antena_off_si_no_hi_ha_no_admissio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    assert antena_a_obrir(e1, 80.0) is a3

def test_antena_a_obrir_retorna_none_si_no_hi_ha_candidates():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2])

    assert antena_a_obrir(e1, 80.0) is None

def test_antena_a_obrir_prefereix_no_admissio_a_off():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a2.admissio = Admissio.NO_ADMISSIO
    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    assert antena_a_obrir(e1, 80.0) is a2

def test_antena_a_obrir_no_admissio_tria_la_petita_si_percentatge_baix():

    a1 = Antena("A1", 50, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    a1.admissio = Admissio.NO_ADMISSIO
    a2.admissio = Admissio.NO_ADMISSIO
    
    e1 = Estacio("E1", [a1, a2])

    assert antena_a_obrir(e1, 90.0) is a1
    assert antena_a_obrir(e1, 95.0) is a1 #prova amb el valor frontera

def test_antena_a_obrir_no_admissio_tria_la_gran_si_percentatge_critic():

    a1 = Antena("A1", 50, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)

    a1.admissio = Admissio.NO_ADMISSIO
    a2.admissio = Admissio.NO_ADMISSIO
    
    e1 = Estacio("E1", [a1, a2])

    assert antena_a_obrir(e1, 96.0) is a2

def test_cal_augmentar_capacitat_fals_si_no_passa_res():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 40
    a2.canals = 40
    a3.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_cal_augmentar_capacitat_cert_si_hi_ha_sobrants():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 40
    a2.canals = 40
    a3.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    assert cal_augmentar_capacitat(e1, parametres, 5) is True

def test_cal_augmentar_capacitat_cert_si_percentatge_supera_95():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 96
    a2.canals = 96
    a3.canals = 96

    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    assert cal_augmentar_capacitat(e1, parametres, 0) is True

def test_cal_augmentar_capacitat_fals_si_percentatge_es_95():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 95
    a2.canals = 95
    a3.canals = 95

    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_cal_augmentar_capacitat_cert_si_historial_ple_tot_crit():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 40
    a2.canals = 40
    a3.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    for _ in range(24):
        e1.historial_ocupacio.append(92.0)

    assert cal_augmentar_capacitat(e1, parametres, 0) is True

def test_cal_augmentar_capacitat_fals_si_historial_no_esta_ple():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 40
    a2.canals = 40
    a3.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    for _ in range(23):
        e1.historial_ocupacio.append(92.0)

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_cal_augmentar_capacitat_fals_si_una_mostra_no_es_crit():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 40
    a2.canals = 40
    a3.canals = 40
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    for _ in range(24):
        e1.historial_ocupacio.append(92.0)
    e1.historial_ocupacio.append(85.0)

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_tendencia_creixent_cert_si_puja():

    assert tendencia_creixent([70 + i * 0.5 for i in range(24)]) is True

def test_tendencia_creixent_fals_si_es_constant():

    assert tendencia_creixent([80.0] * 24) is False

def test_tendencia_creixent_fals_si_baixa():

    assert tendencia_creixent([80 - i * 0.5 for i in range(24)]) is False

def test_cal_augmentar_cert_si_high_i_creixent():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 80
    a2.canals = 80
    a3.canals = 80
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    llista = [70 + i * 0.5 for i in range(24)]

    for valor in llista:
        e1.historial_ocupacio.append(valor)

    assert cal_augmentar_capacitat(e1, parametres, 0) is True

def test_cal_augmentar_fals_si_high_i_constant():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 80
    a2.canals = 80
    a3.canals = 80
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    for _ in range(24):
        e1.historial_ocupacio.append(80.0)

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_cal_augmentar_fals_si_creixent_pero_no_high():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 50
    a2.canals = 50
    a3.canals = 50
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    llista = [70 + i * 0.5 for i in range(24)]

    for valor in llista:
        e1.historial_ocupacio.append(valor)

    assert cal_augmentar_capacitat(e1, parametres, 0) is False

def test_augmentar_capacitat_obre_antena_apagada():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 96
    a2.canals = 96
    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    augmentar_capacitat(e1, parametres)

    assert a3.estat_energia == EstatEnergia.ON
    assert a3.admissio == Admissio.ADMISSIO
    assert e1.nivell() == Nivell.MID

def test_augmentar_capacitat_s_atura_quan_ja_es_mid():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 96
    a2.estat_energia = EstatEnergia.OFF
    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    augmentar_capacitat(e1, parametres)

    assert a2.estat_energia == EstatEnergia.ON
    assert a2.admissio == Admissio.ADMISSIO
    assert a3.estat_energia == EstatEnergia.OFF
    assert e1.nivell() == Nivell.MID

def test_augmentar_capacitat_avisa_si_no_queden_antenes():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 96
    a2.canals = 96
    a3.canals = 96
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    assert augmentar_capacitat(e1, parametres) == [Avis.CALEN_MES_ANTENES]

def test_augmentar_capacitat_buida_historial():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 80.0)
    a3 = Antena("A3", 100, 20.0, 120.0)

    a1.canals = 96
    a2.canals = 96
    a3.canals = 96
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"crit_instant": 95}

    llista = [70 + i * 0.5 for i in range(24)]

    for valor in llista:
        e1.historial_ocupacio.append(valor)
        e1.historial_demanda.append(valor)

    augmentar_capacitat(e1, parametres)

    assert len(e1.historial_ocupacio) == 0
    assert len(e1.historial_demanda) == 0

def test_antena_a_obrir_tria_la_off_de_menys_potencia_max():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.canals = 96
    a2.estat_energia = EstatEnergia.OFF
    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    assert antena_a_obrir(e1, 80) is a3

def test_antena_candidata_dormir_tria_la_de_menys_canals():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.canals = 50
    a2.canals = 20
    a3.canals = 80
    
    e1 = Estacio("E1", [a1, a2, a3])

    assert antena_candidata_dormir(e1) is a2

def test_antena_candidata_dormir_ignora_les_que_no_estan_en_admissio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    a4 = Antena("A4", 100, 20.0, 80.0)

    a1.canals = 50

    a2.canals = 20
    a2.admissio = Admissio.NO_ADMISSIO

    a3.canals = 80

    a4.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3, a4])

    assert antena_candidata_dormir(e1) is a1

def test_antena_candidata_dormir_retorna_none_si_no_n_hi_ha():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.estat_energia = EstatEnergia.OFF
    a2.estat_energia = EstatEnergia.OFF
    a3.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    assert antena_candidata_dormir(e1) is None

def test_cal_posar_no_admissio_cert_si_demanda_baixa():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [120] * 24:
        e1.historial_demanda.append(valor)

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is True

def test_cal_posar_no_admissio_fals_si_demanda_alta():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [147] * 24:
        e1.historial_demanda.append(valor)

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_fals_al_limit_del_marge():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [130] * 24:
        e1.historial_demanda.append(valor)

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_fals_si_historial_incomplet():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [120] * 23:
        e1.historial_demanda.append(valor)

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_fals_si_demanda_creix():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [60 + i for i in range(24)]:
        e1.historial_demanda.append(valor)

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_fals_si_ja_hi_ha_una_en_no_admissio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.admissio = Admissio.NO_ADMISSIO
    
    e1 = Estacio("E1", [a1, a2, a3])

    parametres = {"marge_dormir": 65}

    for valor in [50] * 24:
        e1.historial_demanda.append(valor)
    
    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_fals_si_no_hi_ha_dues_en_admissio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)

    a1.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2])

    parametres = {"marge_dormir": 65}

    assert cal_posar_no_admissio(e1, parametres) is False

def test_cal_posar_no_admissio_cert_amb_dues_antenes_en_admissio():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    
    e1 = Estacio("E1", [a1, a2])

    parametres = {"marge_dormir": 65}

    for valor in [50] * 24:
        e1.historial_demanda.append(valor)

    assert cal_posar_no_admissio(e1, parametres) is True

def test_posar_no_admissio_canvia_la_candidata():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.canals = 50
    a2.canals = 20
    a3.canals = 80
    
    e1 = Estacio("E1", [a1, a2, a3])

    posar_no_admissio(e1)

    assert a2.admissio == Admissio.NO_ADMISSIO
    assert a2.estat_energia == EstatEnergia.ON
    assert a1.admissio == Admissio.ADMISSIO
    assert a3.admissio == Admissio.ADMISSIO

def test_posar_no_admissio_buida_els_historials():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.canals = 50
    a2.canals = 20
    a2.canals = 80
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [50] * 24:
        e1.historial_demanda.append(valor)
        e1.historial_ocupacio.append(valor)

    posar_no_admissio(e1)

    assert len(e1.historial_ocupacio) == 0
    assert len(e1.historial_demanda) == 0

def test_posar_no_admissio_no_fa_res_si_no_hi_ha_candidata():

    a1 = Antena("A1", 100, 20.0, 100.0)
    a2 = Antena("A2", 100, 20.0, 120.0)
    a3 = Antena("A3", 100, 20.0, 80.0)

    a1.estat_energia = EstatEnergia.OFF
    a2.estat_energia = EstatEnergia.OFF
    a2.estat_energia = EstatEnergia.OFF
    
    e1 = Estacio("E1", [a1, a2, a3])

    for valor in [50] * 24:
        e1.historial_demanda.append(valor)
        e1.historial_ocupacio.append(valor)

    historial1_antic = e1.historial_ocupacio
    historial2_antic = e1.historial_demanda

    posar_no_admissio(e1)

    assert e1.historial_ocupacio == historial1_antic
    assert e1.historial_demanda == historial2_antic