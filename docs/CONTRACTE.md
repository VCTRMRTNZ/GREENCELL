# Contracte de noms i signatures de GreenCell

Aquest fitxer fixa els noms que fem servir igual al codi, als tests i als CSV. Parteix del disseny de l'L2 i recull els canvis ja implementats a `models.py`.

**Regla:** qualsevol canvi de nom, signatura o columna es fa en el mateix PR que actualitza aquest fitxer, i s'avisa a l'altre membre abans del merge.

## 1. Convencions

- Tot en català, sense accents ni ç als identificadors: `admissio`, `potencia`, `percentatge`.
- Funcions i variables en `snake_case`; classes en `CamelCase`; membres d'enums i constants en MAJÚSCULES.
- Unitats: temps en segons (enter), potència en W, energia en kWh, percentatges de 0 a 100 (`float`), canals en enter.
- Els identificadors d'estació i d'antena són sempre `str`, mai enters, perquè no es perdin els zeros a l'esquerra.
- L'aleatorietat passa sempre per un `random.Random(llavor)` que es passa per paràmetre. No es fa servir el `random` global.
- Imports: `from greencell.models import ...` (mai `src.greencell`). Disposició `src/greencell` amb `pip install -e .` (la configura Kevin a `pyproject.toml`). Mentrestant: `export PYTHONPATH=src`.
- Python 3.10 o superior.

## 2. Enums (`models.py`)

El valor de cada membre és el string igual al nom, així que al CSV es pot fer servir `.value`.

| Enum | Membres |
| --- | --- |
| `EstatEnergia` | `ON`, `OFF` |
| `Admissio` | `ADMISSIO`, `NO_ADMISSIO` |
| `Nivell` | `LOW`, `MID`, `HIGH`, `CRIT` |
| `Avis` | `CAP`, `FALLADA_ANTENA`, `DEMANDA_SENSE_COBRIR`, `CALEN_MES_ANTENES` |

### Nivells

| Nivell | Percentatge |
| --- | --- |
| `LOW` | menys del 30 % |
| `MID` | del 30 % (inclòs) al 70 % (exclòs) |
| `HIGH` | del 70 % (inclòs) al 90 % (exclòs) |
| `CRIT` | 90 % o més |

Funció del mòdul: `nivell_de(percentatge, llindars=LLINDARS_PER_DEFECTE) -> Nivell`.
Constant: `LLINDARS_PER_DEFECTE = (30.0, 70.0, 90.0)`.

## 3. Classes (`models.py`)

### `Antena`

Atributs (en aquest ordre; els tres primers de potència/canals no tenen valor per defecte):

| Atribut | Tipus | Per defecte |
| --- | --- | --- |
| `id` | `str` | (obligatori) |
| `canals_totals` | `int` | (obligatori) |
| `potencia_min` | `float` | (obligatori) |
| `potencia_max` | `float` | (obligatori) |
| `canals` | `int` | `0` |
| `estat_energia` | `EstatEnergia` | `ON` |
| `admissio` | `Admissio` | `ADMISSIO` |
| `mostres_en_no_admissio` | `int` | `0` |
| `ultim_valor` | `int \| None` | `None` |
| `en_fallada` | `bool` | `False` |

Mètodes:

| Mètode | Retorna | Descripció |
| --- | --- | --- |
| `pendent()` | `float` | `(potencia_max - potencia_min) / canals_totals` |
| `percentatge()` | `float` | `canals / canals_totals * 100` |
| `nivell()` | `Nivell` | `nivell_de(self.percentatge())` |
| `potencia()` | `float` | `potencia_min + pendent() * canals`; **0.0 si està OFF**. És l'única definició de la fórmula |
| `espai(limit_pct=100)` | `int` | canals lliures fins al límit; mai negatiu |
| `afegir(n)` | `int` | afegeix com a molt `n` canals sense passar de `canals_totals`; **no llança error**, retorna quants n'ha afegit |
| `treure(n)` | `int` | treu com a molt `n` canals sense baixar de 0; **no llança error**, retorna quants n'ha tret |

### `Estacio`

| Atribut | Tipus | Per defecte |
| --- | --- | --- |
| `id` | `str` | (obligatori) |
| `antenes` | `list[Antena]` | (obligatori) |
| `finestra` | `int` | `24` |
| `historial_demanda` | `deque` | creat a `__post_init__` amb `maxlen=finestra` |
| `historial_ocupacio` | `deque` | creat a `__post_init__` amb `maxlen=finestra` |

`historial_demanda` i `historial_ocupacio` no es passen al constructor. `finestra` s'ha de passar en crear l'estació: canviar-la després no modifica les cues.

Mètodes:

| Mètode | Retorna | Descripció |
| --- | --- | --- |
| `antenes_en(estat_energia, admissio=None)` | `list[Antena]` | antenes amb aquest estat (i, si es dona, aquesta admissió) |
| `capacitat_activa()` | `int` | suma de `canals_totals` de les antenes `ON` i `ADMISSIO` |
| `canals_admissio()` | `int` | suma de `canals` de les antenes `ON` i `ADMISSIO` |
| `percentatge()` | `float` | `canals_admissio() / capacitat_activa() * 100`; **0.0 si `capacitat_activa()` és 0** |
| `nivell()` | `Nivell` | `nivell_de(self.percentatge())` |

Només compten per a la capacitat les antenes `ON` i en `ADMISSIO`.

### `FilaAntena`

Una fila per antena dins d'un `ResultatMostra`. Tots els camps són obligatoris.

| Atribut | Tipus |
| --- | --- |
| `id_antena` | `str` |
| `estat_energia` | `EstatEnergia` |
| `admissio` | `Admissio` |
| `canals` | `int` |
| `percentatge` | `float` |
| `nivell` | `Nivell` |
| `potencia_w` | `float` |

### `ResultatMostra`

| Atribut | Tipus | Per defecte |
| --- | --- | --- |
| `temps_s` | `int` | (obligatori) |
| `id_estacio` | `str` | (obligatori) |
| `files` | `list[FilaAntena]` | (obligatori) |
| `potencia_w` | `float` | (obligatori) |
| `potencia_ref_w` | `float` | (obligatori) |
| `energia_opt_kwh` | `float` | (obligatori) |
| `energia_ref_kwh` | `float` | (obligatori) |
| `estalvi_percent` | `float` | (obligatori) |
| `nivell_estacio` | `Nivell` | (obligatori) |
| `avisos` | `list[Avis]` | llista buida |

## 4. Funcions per mòdul

| Mòdul (propietari) | Funció | Retorna |
| --- | --- | --- |
| `config.py` (Kevin) | `carregar_parametres(ruta)` | `dict` amb les claus del JSON; llença `ErrorConfig` |
| `dades.py` (Kevin) | `llegir_antenes(ruta)` | `list[Antena]` |
| | `llegir_mostres(ruta, antenes)` | `dict[int, dict[str, int \| None]]`: `temps_s` → `{id_antena: canals_utilitzats}`; `None` = mostra buida (fallada) |
| | `agrupar_per_estacio(antenes)` | `dict[str, Estacio]` |
| | `id_estacio(id_antena)` | `str`; tots els errors són `ErrorDades` |
| `consum.py` (Víctor) | `potencia_antena(antena)` | `float` en W; OFF dona 0 (delega a `Antena.potencia()`) |
| | `potencia_estacio(estacio)` | `float` en W; suma de les antenes |
| | `energia_mostra(potencia_w, mostra_s)` | `float` en kWh |
| | `estalvi_percent(energia_ref, energia_opt)` | `float` |
| `algorisme.py` (Víctor) | `aplicar_desconnexions(estacio, rng, p_desconnexio)` | `None` |
| | `repartir(estacio, n, limit_ompliment)` | `int` amb els canals sense col·locar; només usa antenes ON i ADMISSIO, per pendent creixent; fase 1 fins al `limit_ompliment` i fase 2 fins al 100 % |
| | `calcular_nivells(estacio, parametres)` | `None`; afegeix el percentatge de l'estació a `historial_ocupacio`. La demanda `D` l'afegeix el simulador a `historial_demanda`. `parametres` no s'usa |
| | `detectar_fallades(estacio, mostra)` | `list[str]` amb els ids de les antenes en fallada (mostra `None`); les posa OFF amb 0 canals i `en_fallada=True`, i recupera (ON i ADMISSIO) les que tornen a tenir valor. Vegeu la secció 8 |
| | `antena_a_obrir(estacio, percentatge)` | `Antena \| None`. Tria quina antena s'ha d'obrir: primer les `ON` en `NO_ADMISSIO` (la de més `canals_totals` si `percentatge` supera el 95 %, la de menys si no) i, si no n'hi ha, la OFF de menys potencia_max que no estigui en fallada; `None` si no en queda cap |
| | `tendencia_creixent(historial)` | `bool`; `True` si la mitjana de la segona meitat de l'historial és més gran que la de la primera |
| | `cal_augmentar_capacitat(estacio, parametres, sobrants)` | `bool`; `True` si es compleix algun dels disparadors de la secció 9 |
| | `augmentar_capacitat(estacio, parametres)` | `list[Avis]`; obre antenes amb `antena_a_obrir` (les deixa `ON` i `ADMISSIO`) mentre l'estació sigui `HIGH` o `CRIT` i en quedin; després buida `historial_ocupacio` i `historial_demanda`. Retorna `[Avis.CALEN_MES_ANTENES]` si l'estació segueix en `CRIT`, o `[]` |
| | `antena_candidata_dormir(estacio)` | `Antena \| None`; l'antena `ON` i en `ADMISSIO` amb menys canals, o `None` si no n'hi ha cap |
| | `cal_posar_no_admissio(estacio, parametres)` | `bool`; `True` si es compleix el que diu la secció 10 |
| | `posar_no_admissio(estacio)` | `None`; posa la candidata en `NO_ADMISSIO`, posa a 0 `mostres_en_no_admissio` i buida `historial_demanda` i `historial_ocupacio` |
| `simulador.py` (Víctor) | `simular(estacions, mostres, parametres, rng)` | generador de `ResultatMostra` |
| `informes.py` (Kevin) | `construir_informe(resultat)` | `str` amb colors; no imprimeix |
| | `desar_csv(resultats, ruta)` | `None` |
| `generador.py` (Kevin) | `generar_escenari(tipus, durada_s, llavor, ruta)` | `None`; `tipus` = `normal`, `fallada`, `collapse` |

## 5. Fitxers i claus

### JSON `config/parametres.json`

`mostra_s`, `finestra`, `llindar_mid`, `llindar_high`, `llindar_crit`, `crit_instant`, `marge_dormir`, `limit_ompliment`, `p_desconnexio`, `temps_max_no_admissio`, `llavor`, `espera_s`.

`finestra` s'ha de passar a `Estacio(..., finestra=...)` i `llindar_mid`, `llindar_high` i `llindar_crit` formen la tupla de `nivell_de`.

### CSV d'entrada

- `config_antenes.csv`: `id_antena`, `canals_totals`, `potencia_min_w`, `potencia_max_w`.
- `mostres.csv`: `temps_s`, `id_antena`, `canals_utilitzats`.

### CSV de sortida (`output/`)

`temps_s`, `id_antena`, `estat_energia`, `admissio`, `canals`, `percentatge`, `nivell`, `potencia_w`, `energia_ref_kwh`, `energia_opt_kwh`, `estalvi_percent`, `avisos`.

### Línia d'ordres

```
python -m greencell.main --config --dades --espera --llavor
```

### Tests

Un fitxer `tests/test_<modul>.py` per mòdul; funcions `test_<què>_<resultat>`, per exemple `test_nivell_limit_30_es_mid`.

## 6. Format de commit

`TIPUS[ruta]: comentari breu`

- Tipus: `ADD`, `UPD`, `FIX`, `TEST`, `DOC`, `DEL`, `REF`.
- Comentari en català, en imperatiu, sense punt final.
- Commits separats per al codi (`ADD`) i per als tests (`TEST`).
- Exemple: `ADD[src/greencell/consum.py]: afegeix potencia_estacio`.

## 7. Regles del domini

- Una estació mai es queda sense antenes: encara que no hi hagi connexions, ha de quedar com a mínim una antena `ON`. (Aplica a l'apagat; queda per a l'entrega final.)

## 8. Fallades d'antena

- Una mostra buida arriba a `mostres[temps][id_antena]` com a `None`. El tipus passa a ser `int | None`.
- `Antena` guanya `en_fallada: bool = False`, al final dels atributs.
- Mentre duri la fallada, l'antena està OFF amb 0 canals i `en_fallada=True`, i a cada mostra surt l'avís `FALLADA_ANTENA`. La demanda de l'estació segueix comptant el seu `ultim_valor`.
- Quan torna a arribar un valor, l'antena passa a ON i ADMISSIÓ, amb `en_fallada=False` i sense avís.

## 9. Regla 5A: augmentar capacitat

`simular_mostra` aplica la regla just després de `calcular_nivells` (la mostra actual ja és a `historial_ocupacio`) i abans de calcular la potència:

1. Si `cal_augmentar_capacitat(...)` és `True`, crida `augmentar_capacitat(...)`.
2. Si queda demanda sense col·locar (`sobrants > 0`), la reparteix de nou amb `repartir`, ara que hi ha antenes obertes.
3. Els avisos que retorna `augmentar_capacitat` s'afegeixen als `avisos` del resultat.

Disparadors de `cal_augmentar_capacitat` (n'hi ha prou amb un):

- Hi ha demanda sense cobrir (`sobrants > 0`).
- El percentatge de l'estació supera `crit_instant`.
- L'historial és ple (`finestra` mostres) i totes són de nivell `CRIT`.
- L'historial és ple, l'estació és `HIGH` o `CRIT` i `tendencia_creixent(historial_ocupacio)` és `True`.

Efectes visibles:

- `parametres` de `simular_mostra` ha de portar la clau `crit_instant`.
- `ResultatMostra.avisos` pot contenir `CALEN_MES_ANTENES`.
- Una antena acabada d'obrir entra amb 0 canals fins que `repartir` hi col·loca demanda.

## 10. Regla 5B: posar una antena en NO ADMISSIÓ

`simular_mostra` afegeix la demanda a `historial_demanda` just després de `calcular_nivells`, abans de decidir. Si no s'ha fet 5A en aquesta mostra, aplica 5B (com a alternativa: o una o l'altra).

`cal_posar_no_admissio` retorna `True` si es compleixen totes aquestes condicions:

- `historial_demanda` és ple (`finestra` mostres).
- No hi ha cap antena `ON` en `NO_ADMISSIO`.
- Hi ha almenys 2 antenes `ON` i `ADMISSIO`.
- La demanda projectada és menor que `marge_dormir`: la mitjana de `historial_demanda` dividida per la capacitat activa sense la candidata, per 100.
- La demanda no creix (`tendencia_creixent(historial_demanda)` és fals).

Efectes visibles:

- `parametres` de `simular_mostra` ha de portar la clau `marge_dormir`.
- Una antena en `NO_ADMISSIO` continua `ON` amb els canals que ja té; no n'accepta de nous. L'apagat arriba amb la regla de buidatge.