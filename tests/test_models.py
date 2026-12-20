from greencell.models import Antena, Nivell, EstatEnergia, Estacio, Admissio, FilaAntena, ResultatMostra
from greencell.models import nivell_de
import pytest

def test_percentatge_amb_40_de_100_es_40():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 40
    assert a.percentatge() == 40.0

def test_pendent_20_a_100_w_en_100_canals_es_0_8():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    assert a.pendent() == pytest.approx(0.8)

@pytest.mark.parametrize("percentatge, esperat", [
    (0.0, Nivell.LOW),
    (29.9, Nivell.LOW),
    (30.0, Nivell.MID),
    (69.9, Nivell.MID),
    (70.0, Nivell.HIGH),
    (89.9, Nivell.HIGH),
    (90.0, Nivell.CRIT),
    (100.0, Nivell.CRIT),
])

def test_nivell_de_als_limits(percentatge, esperat):

    assert nivell_de(percentatge) == esperat


def test_antena_nivell_amb_75_de_100_canals_es_high():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 75
    assert a.nivell() == Nivell.HIGH

@pytest.mark.parametrize("canals, esperat", [
    (0, 20.0),
    (50, 60.0),
    (100, 100.0),
])

def test_potencia_segons_canals(canals, esperat):

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)

    a.canals = canals
    assert a.potencia() == pytest.approx(esperat)

def test_potencia_antena_off_es_zero():

    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = 50

    a.estat_energia = EstatEnergia.OFF

    assert a.potencia() == pytest.approx(0.0)


@pytest.mark.parametrize("canals, limit, esperat", [

    (0, 100, 100),
    (40, 100, 60),
    (40, 70, 30),
    (70, 70, 0),
    (80, 70, 0),
    (0, 29, 29),
])

def test_espai_segons_canals_i_limit(canals, limit, esperat):
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = canals

    assert a.espai(limit) == esperat

@pytest.mark.parametrize("inicials, n, afegits, finals", [

    [0, 30, 30, 30],
    [90, 30, 10, 100],
    [100, 50, 0, 100],
    [50, 0, 0, 50],
])

def test_afegir_no_passa_de_la_capacitat(inicials, n, afegits, finals):
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = inicials

    b = a.afegir(n)

    assert b == afegits
    assert a.canals == finals

@pytest.mark.parametrize("inicials, n, trets, finals", [

    [50, 20, 20, 30],
    [10, 30, 10, 0],
    [0, 5, 0, 0],
    [40, 0, 0, 40],
])

def test_treure_no_baixa_de_zero(inicials, n, trets, finals):
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a.canals = inicials

    b = a.treure(n)

    assert b == trets
    assert a.canals == finals


def test_estacio_finestra_per_defecte_es_24():
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    list = [Antena]
    e = Estacio('034-008-08019-001-01', list)

    assert e.historial_demanda.maxlen == 24

def test_estacio_finestra_personalitzada():
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    list = [Antena]
    e = Estacio('034-008-08019-001-01', list, finestra=5)

    assert e.historial_ocupacio.maxlen == 5

def test_historials_no_es_comparteixen():
    a = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    list = [a]
    b = Estacio('034-008-08019-001-01', list)

    c = Antena('034-008-08019-001-01/001-02', 100, 20.0, 100.0)
    list = [c]
    d = Estacio('034-008-08019-001-02', list)

    b.historial_ocupacio.append(10)

    assert len(d.historial_ocupacio) == 0

@pytest.mark.parametrize("estat, admissio, esperats", [
    (EstatEnergia.ON, Admissio.ADMISSIO, ["034-008-08019-001-01/001-01", "034-008-08019-001-01/001-04"]),
    (EstatEnergia.ON, Admissio.NO_ADMISSIO, ["034-008-08019-001-01/001-02"]),
    (EstatEnergia.ON, None, ["034-008-08019-001-01/001-01", "034-008-08019-001-01/001-02", "034-008-08019-001-01/001-04"]),
    (EstatEnergia.OFF, None, ["034-008-08019-001-01/001-03"]),

])

def test_antenes_en_filtra_per_estat(estat, admissio, esperats):
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a2 = Antena('034-008-08019-001-01/001-02', 100, 20.0, 100.0)
    a3 = Antena('034-008-08019-001-01/001-03', 100, 20.0, 100.0)
    a4 = Antena('034-008-08019-001-01/001-04', 100, 20.0, 100.0)

    a2.admissio = Admissio.NO_ADMISSIO
    a3.estat_energia = EstatEnergia.OFF

    list2 = [a1, a2, a3, a4]

    e = Estacio('034-008-08019-001-01', list2)

    assert [x.id for x in e.antenes_en(estat, admissio)] == esperats

def test_capacitat_activa_nomes_compta_on_i_admissio():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a2 = Antena('034-008-08019-001-01/001-02', 50, 20.0, 100.0)
    a3 = Antena('034-008-08019-001-01/001-03', 80, 20.0, 100.0)
    a4 = Antena('034-008-08019-001-01/001-04', 100, 20.0, 100.0)

    a1.canals = 30
    a1.estat_energia = EstatEnergia.ON
    a1.admissio = Admissio.ADMISSIO

    a2.canals = 40
    a2.estat_energia = EstatEnergia.ON
    a2.admissio = Admissio.NO_ADMISSIO
    
    a3.estat_energia = EstatEnergia.OFF

    a4.canals = 20
    a4.estat_energia = EstatEnergia.ON
    a4.admissio = Admissio.ADMISSIO

    list3 = [a1, a2, a3, a4]

    e = Estacio('034-008-08019-001-01', list3)

    assert e.capacitat_activa() == 200

def test_canals_admissio_ignora_no_admissio():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a2 = Antena('034-008-08019-001-01/001-02', 50, 20.0, 100.0)
    a3 = Antena('034-008-08019-001-01/001-03', 80, 20.0, 100.0)
    a4 = Antena('034-008-08019-001-01/001-04', 100, 20.0, 100.0)

    a1.canals = 30
    a1.estat_energia = EstatEnergia.ON
    a1.admissio = Admissio.ADMISSIO

    a2.canals = 40
    a2.estat_energia = EstatEnergia.ON
    a2.admissio = Admissio.NO_ADMISSIO
    
    a3.estat_energia = EstatEnergia.OFF

    a4.canals = 20
    a4.estat_energia = EstatEnergia.ON
    a4.admissio = Admissio.ADMISSIO

    list4 = [a1, a2, a3, a4]

    e = Estacio('034-008-08019-001-01', list4)

    assert e.canals_admissio() == 50

def test_estacio_percentatge_amb_50_de_200_es_25():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a2 = Antena('034-008-08019-001-01/001-02', 50, 20.0, 100.0)
    a3 = Antena('034-008-08019-001-01/001-03', 80, 20.0, 100.0)
    a4 = Antena('034-008-08019-001-01/001-04', 100, 20.0, 100.0)

    a1.canals = 30
    a1.estat_energia = EstatEnergia.ON
    a1.admissio = Admissio.ADMISSIO

    a2.canals = 40
    a2.estat_energia = EstatEnergia.ON
    a2.admissio = Admissio.NO_ADMISSIO
    
    a3.estat_energia = EstatEnergia.OFF

    a4.canals = 20
    a4.estat_energia = EstatEnergia.ON
    a4.admissio = Admissio.ADMISSIO

    list5 = [a1, a2, a3, a4]

    e = Estacio('034-008-08019-001-01', list5)

    assert e.percentatge() == pytest.approx(25.0)

def test_estacio_percentatge_sense_capacitat_es_zero():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)

    a1.estat_energia = EstatEnergia.OFF

    e = Estacio('034-008-08019-001-01', [a1])

    assert e.percentatge() == pytest.approx(0.0)

def test_estacio_nivell_amb_75_per_cent_es_high():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)

    a1.estat_energia = EstatEnergia.ON
    a1.admissio = Admissio.ADMISSIO
    a1.canals = 75
    
    e = Estacio('034-008-08019-001-01', [a1])

    assert e.nivell() == Nivell.HIGH

def test_resultat_mostra_es_pot_crear_sense_avisos():
    f = FilaAntena('034-008-08019-001-01/001-01', EstatEnergia.ON, Admissio.ADMISSIO, 40, 40.0, Nivell.HIGH, 52.0)

    r = ResultatMostra(1, '034-008-08019-001-01/001-01', [f], 20.0, 20.0, 20.0, 20.0, 20.0, Nivell.LOW)

    assert r.avisos == []
    assert r.files[0].canals == 40

def test_antena_en_fallada_per_defecte_es_false():
    a1 = Antena('034-008-08019-001-01/001-01', 100, 20.0, 100.0)
    a2 = Antena('034-008-08019-001-01/001-02', 50, 20.0, 100.0)
    a3 = Antena('034-008-08019-001-01/001-03', 80, 20.0, 100.0)
    a4 = Antena('034-008-08019-001-01/001-04', 100, 20.0, 100.0)

    a1.en_fallada = True

    list5 = [a1, a2, a3, a4]

    e = Estacio('034-008-08019-001-01', list5)

    assert a1.en_fallada == True
    assert a2.en_fallada == False
    assert a3.en_fallada == False
    assert a4.en_fallada == False