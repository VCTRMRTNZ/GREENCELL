# GREENCELL - Projecte final FES

**Autors:** Víctor Martínez i Kevin Montecinos
**Assignatura:** Fonaments d'Enginyeria del Software - UAB 26/27

**Estat:** Beta

## 1. Descripció del projecte

GreenCell és un analitzador del consum energètic d'equips de comunicació en estacions base.

L'MVP és un simulador de terminal que llegeix la configuració de les antenes i les mostres de demanda mitjançant fitxers CSV, reparteix la càrrega prioritzant les antenes més eficients i compara el consum energètic amb un escenari de referència en què totes les antenes estan actives.

## 2. Requisits

Per executar el projecte cal tenir instal·lat:

- Python 3.10 o superior.
- pip.
- Git (per clonar el repositori).

## 3. Instal·lació

Clona el repositori:

```bash
git clone https://github.com/VCTRMRTNZ/GREENCELL.git
```

Entra a la carpeta del projecte:

```bash
cd GREENCELL
```

Crea un entorn virtual:

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instal·la les dependències:

```bash
python -m pip install -r requirements.txt
```

Instal·la el projecte en mode editable:

```bash
python -m pip install -e .
```

## 4. Estructura del projecte

```text
GREENCELL/
├── config/
│   └── parametres.json
├── data/
│   ├── config_antenes.csv
│   └── mostres_normal.csv
├── docs/
│   └── CONTRACTE.md
├── output/
├── src/
│   └── greencell/
│       ├── algorisme.py
│       ├── config.py
│       ├── consum.py
│       ├── dades.py
│       ├── generador.py
│       ├── informes.py
│       ├── main.py
│       ├── models.py
│       └── simulador.py
├── tests/
├── pyproject.toml
├── requirements.txt
└── README.md
```

### Descripció dels mòduls

| Mòdul | Funció |
|---|---|
| `models.py` | Models de dades, classes i enumeracions. |
| `config.py` | Lectura i validació dels paràmetres JSON. |
| `dades.py` | Lectura i validació dels fitxers CSV d'entrada. |
| `consum.py` | Càlcul de potència, energia i estalvi. |
| `algorisme.py` | Repartiment de canals i gestió de les antenes. |
| `simulador.py` | Execució de la simulació. |
| `informes.py` | Construcció d'informes i exportació CSV. |
| `generador.py` | Generació d'escenaris de demanda. |
| `main.py` | Punt d'entrada de l'aplicació. |

## 5. Configuració

Els paràmetres de simulació es troben a:

```text
config/parametres.json
```

Aquest fitxer conté, entre d'altres:

- `mostra_s`: durada de cada mostra.
- `limit_ompliment`: límit de la primera fase de repartiment.
- `p_desconnexio`: probabilitat de desconnexió.
- `llavor`: llavor aleatòria.
- `espera_s`: espera configurada entre mostres.

Els paràmetres següents queden **reservats per al final** i encara no s'utilitzen en la implementació actual:

- `finestra`
- `llindar_mid`, `llindar_high` i `llindar_crit`
- `crit_instant`
- `marge_dormir`
- `temps_max_no_admissio`

## 6. Execució

Des de la carpeta arrel del projecte, executa:

```bash
python -m greencell.main --espera 0
```

Per defecte, l'aplicació utilitza:

- Configuració: `config/parametres.json`
- Dades: `data/`
- Llavor: la definida al fitxer de configuració.
- Espera entre mostres: el valor de `espera_s` definit al fitxer de configuració (actualment, 1 segon).

Si no s'indica `--espera`, la simulació utilitza el valor configurat a `espera_s`. Amb una espera d'1 segon i 360 mostres, l'execució pot durar aproximadament 6 minuts.

Si s'indica `--espera 0`, la simulació s'executa sense pauses entre mostres.

### Arguments disponibles

| Argument | Descripció |
|---|---|
| `--config` | Ruta del fitxer de configuració JSON. |
| `--dades` | Carpeta que conté els fitxers CSV d'entrada. |
| `--espera` | Temps d'espera en segons entre mostres. |
| `--llavor` | Llavor per controlar l'aleatorietat. |

Exemple:

```bash
python -m greencell.main --config config/parametres.json --dades data --espera 1 --llavor 42
```

L'aplicació mostra els informes de simulació al terminal i desa els resultats en:

```text
output/resultats.csv
```

## 7. Fitxers d'entrada i sortida

### Fitxers d'entrada

**`config_antenes.csv`**

Conté la configuració de les antenes:

- `id_antena`
- `canals_totals`
- `potencia_min_w`
- `potencia_max_w`

**`mostres_normal.csv`**

Conté les mostres de demanda:

- `temps_s`
- `id_antena`
- `canals_utilitzats`

### Fitxer de sortida

**`output/resultats.csv`**

Conté els resultats de la simulació, incloent-hi l'estat de les antenes, els canals utilitzats, els nivells d'ocupació, la potència, l'energia i l'estalvi energètic.

## 8. Tests

Per executar tota la bateria de proves:

```bash
pytest
```

Per executar les proves d'un mòdul concret:

```bash
pytest tests/test_config.py
```

Els tests es troben a la carpeta `tests/`, amb un fitxer `test_<modul>.py` per a cada mòdul provat.

## 9. Documentació

El contracte de noms, signatures, models de dades i formats dels fitxers es troba a:

```text
docs/CONTRACTE.md
```
