import csv
import random
from math import ceil

from greencell.dades import llegir_antenes

def generar_escenari(tipus, durada_s, llavor, ruta):
    tipus_valids = ("normal", "fallada", "collapse")
    
    if tipus not in tipus_valids:
        raise ValueError(f"Tipus d'escenari no vàlid {tipus}")
    
    if not isinstance(durada_s,int) or isinstance(durada_s,bool) or durada_s <= 0:
        raise ValueError("La durada ha de ser un entener positiu")
    
    #isinstance(durada_sm int) comprueva que la duración sea un entero y isinstance(durada_s,bool) evita aceptar True o False como enteros
    
    if tipus in ("fallada","collapse") and durada_s < 10:
        raise ValueError("La durada ha de ser com a mínim de 10 segons per generar una fallada")
    
    antenes = llegir_antenes("data/config_antenes.csv")
    
    if not antenes:
        raise ValueError("No hi ha antenes per generar l'escenari")
    
    antena_fallada = None
   
    if tipus in ("fallada", "collapse"):
        primera_estacio = antenes[0].id.split("/")[0]
        
        for antena in antenes:
             id_estacio = antena.id.split("/")[0]
             
             if id_estacio == primera_estacio:
                antena_fallada = antena
                break
            
    rng = random.Random(llavor)
    
    canals = {}
    
    for antena in antenes:
       if tipus == "collapse":
           minim = ceil(0.90*antena.canals_totals)
           canals[antena.id] = rng.randint(minim, antena.canals_totals)
       else:
           canals[antena.id] = min(30, antena.canals_totals)
       
       
    with open(ruta, "w", encoding="utf-8", newline="") as fitxer:
        escriptor = csv.writer(fitxer)
        escriptor.writerow(["temps_s", "id_antena", "canals_utilitzats"])
        for temps in range(0, durada_s, 5):
            for antena in antenes:
                if(
                    tipus in ("fallada","collapse")
                    and antena.id == antena_fallada.id
                    and temps >= durada_s/2
                ):
                    escriptor.writerow([temps, antena.id, ""])
                    continue
                
                if tipus == "collapse":
                    minim = ceil(0.9 * antena.canals_totals)
                    canvi = rng.randint(-1,1)
                    nou = canals[antena.id] + canvi
                    
                    canals[antena.id] = max(minim, min(nou,antena.canals_totals))
                
                else:
                    canvi = rng.randint(-2,2)
                    nou = canals[antena.id] + canvi
                    
                    canals[antena.id] = max(0,min(nou,antena.canals_totals))
                
                escriptor.writerow([temps, antena.id, canals[antena.id]])