
import json
import pytest

from greencell.config import (
    ErrorConfig,
    CLAUS,
    carregar_parametres,
)


def test_carregar_parametres_correcte(tmp_path):
    ruta = tmp_path / "config.json"
    parametres = {clau: 1 for clau in CLAUS}

    ruta.write_text(
        json.dumps(parametres),
        encoding="utf-8"
    )

    resultat = carregar_parametres(ruta)

    assert resultat == parametres


def test_carregar_parametres_fitxer_inexistent(tmp_path):
    ruta = tmp_path / "inexistent.json"

    with pytest.raises(ErrorConfig):
        carregar_parametres(ruta)


def test_carregar_parametres_json_incorrecte(tmp_path):
    ruta = tmp_path / "config.json"
    ruta.write_text("{json incorrecte", encoding="utf-8")

    with pytest.raises(ErrorConfig):
        carregar_parametres(ruta)


def test_carregar_parametres_clau_absent(tmp_path):
    ruta = tmp_path / "config.json"
    parametres = {clau: 1 for clau in CLAUS}
    parametres.pop("mostra_s")

    ruta.write_text(
        json.dumps(parametres),
        encoding="utf-8"
    )

    with pytest.raises(ErrorConfig):
        carregar_parametres(ruta)

def test_carregar_parametres_tipus_enter_incorrecte(tmp_path):
    ruta = tmp_path / "config.json"
    parametres = {clau: 1 for clau in CLAUS}
    parametres["mostra_s"] = "cinc"

    ruta.write_text(json.dumps(parametres), encoding="utf-8")

    with pytest.raises(ErrorConfig):
        carregar_parametres(ruta)


def test_carregar_parametres_tipus_numeric_incorrecte(tmp_path):
    ruta = tmp_path / "config.json"
    parametres = {clau: 1 for clau in CLAUS}
    parametres["p_desconnexio"] = "0.027778"

    ruta.write_text(json.dumps(parametres), encoding="utf-8")

    with pytest.raises(ErrorConfig):
        carregar_parametres(ruta)