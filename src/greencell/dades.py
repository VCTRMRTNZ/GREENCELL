import csv
from greencell.models import Antena, Estacio


class ErrorDades(Exception):
    pass

def posicio(ruta,lector):
    return f"{ruta}, línia {lector.line_num}"

def id_estacio(id_antena):
    parts = id_antena.split("/")

    if len(parts) != 2:
        raise ErrorDades("ID d'antena mal format")

    if not parts[0].strip() or not parts[1].strip():
        raise ErrorDades("ID d'antena mal format")

    return parts[0].strip()


def llegir_antenes(ruta):
    antenes = []
    
    ids_vistos = set()

    try:
        with open(ruta, encoding="utf-8", newline="") as fitxer:
            lector = csv.DictReader(fitxer)
            for fila in lector:
                try:
                    id_antena = fila["id_antena"].strip()
                    canals_totals = int(fila["canals_totals"])
                    potencia_min = float(fila["potencia_min_w"])
                    potencia_max = float(fila["potencia_max_w"])

                except (ValueError, KeyError, TypeError,AttributeError):
                    raise ErrorDades(f"{posicio(ruta,lector)}: Dades d'antena incorrectes")

                try:
                    id_estacio(id_antena)
                except ErrorDades as error:
                    raise ErrorDades(f"{posicio(ruta,lector)}: {error}")

                if canals_totals <= 0:
                    raise ErrorDades(f"{posicio(ruta,lector)}: Una antena ha de tenir almenys un canal")

                if potencia_min < 0 or potencia_max < 0:
                    raise ErrorDades(f"{posicio(ruta,lector)}: Les potències no poden ser negatives")

                if potencia_max < potencia_min:
                    raise ErrorDades(f"{posicio(ruta,lector)}: La potencia màxima no pot ser inferior a la mínima")

                if id_antena in ids_vistos:
                    raise ErrorDades(f"{posicio(ruta,lector)}: Antena duplicada: {id_antena}")
                ids_vistos.add(id_antena) #append no existe en un conjunto, solo en las listas
                
                antena = Antena(
                    id_antena,
                    canals_totals,
                    potencia_min,
                    potencia_max,
                )
                antenes.append(antena) 

    except OSError as error:
        raise ErrorDades(f"No s'ha pogut llegir el fitxer d'antenes: {error}")

    except csv.Error as error:
        raise ErrorDades(f"Error en el CSV d'antenes: {error}")

    if not antenes:
        raise ErrorDades("El fitxer d'antenes està buit")

    return antenes


def agrupar_per_estacio(antenes):
    grups = {}

    for antena in antenes:
        estacio = id_estacio(antena.id)

        if estacio not in grups:
            grups[estacio] = []

        grups[estacio].append(antena)

    estacions = {}

    for id_est, llista in grups.items():
        estacions[id_est] = Estacio(id_est, llista)

    return estacions


def llegir_mostres(ruta, antenes):
    mostres = {}
    antenes_per_id = {a.id: a for a in antenes}

    try:
        with open(ruta, encoding="utf-8", newline="") as fitxer:
            lector = csv.DictReader(fitxer)
            for fila in lector:
                try:
                    temps = int(fila["temps_s"])
                    id_antena = fila["id_antena"].strip()
                    valor = fila["canals_utilitzats"].strip()
                    canals_utilitzats = None if valor == "" else int(valor)

                except (ValueError, KeyError, TypeError, AttributeError):
                    raise ErrorDades(f"{posicio(ruta, lector)}: valors de mostra incorrectes")

                try:
                    id_estacio(id_antena)
                except ErrorDades as error:
                    raise ErrorDades(f"{posicio(ruta,lector)}: {error}")

                antena = antenes_per_id.get(id_antena)

                if antena is None:
                    raise ErrorDades(f"{posicio(ruta, lector)}: antena inexistent")

                if temps < 0 or (canals_utilitzats is not None and canals_utilitzats < 0):
                    raise ErrorDades(f"{posicio(ruta, lector)}: els valors no poden ser negatius")

                if canals_utilitzats is not None and canals_utilitzats > antena.canals_totals:
                    raise ErrorDades(f"{posicio(ruta, lector)}: canals superiors al màxim")

                if temps not in mostres:
                    mostres[temps] = {}
                
                if id_antena in mostres[temps]:
                    raise ErrorDades(f"{posicio(ruta, lector)}: mostra duplicada, antena {id_antena} a l'instant {temps}")

                mostres[temps][id_antena] = canals_utilitzats

    except OSError as error:
        raise ErrorDades(f"No s'ha pogut llegir el fitxer de mostres: {error}")

    except csv.Error as error:
        raise ErrorDades(f"Error en el CSV de mostres: {error}")

    if not mostres:
        raise ErrorDades("El fitxer de mostres està buit")

    ids_esperats = set(antenes_per_id)

    for temps, mostres_instant in mostres.items():
        ids_rebuts = set(mostres_instant)
        ids_faltants = ids_esperats - ids_rebuts

        if ids_faltants:
            raise ErrorDades(
                f"{ruta}: a l'instant {temps} falten mostres per a: "
                f"({','.join(sorted(ids_faltants))})"
            )

    return mostres
