"""Pruebas de features y target. Fallan hasta que implementes `features.py`."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from saber11_ml_service.features import build_features, build_target


def test_engineered_features():
    raw = pd.DataFrame(
        [
            {
                "cole_area_ubicacion": "URBANO",
                "cole_calendario": "A",
                "cole_caracter": "ACADÉMICO",
                "cole_jornada": "COMPLETA",
                "cole_naturaleza": "OFICIAL",
                "estu_genero": "F",
                "fami_educacionmadre": "Secundaria (Bachillerato) completa",
                "fami_educacionpadre": "Postgrado",
                "fami_estratovivienda": "Estrato 3",
                "fami_personashogar": "3 a 4",
                "fami_tienecomputador": "Si",
                "fami_tieneinternet": "No",
            }
        ]
    )
    result = build_features(raw).iloc[0]
    assert result["estrato"] == 3
    assert result["educacion_madre_nivel"] == 4
    assert result["educacion_padre_nivel"] == 8
    assert result["personas_hogar"] == 3.5
    assert result["tiene_computador"] == 1
    assert result["tiene_internet"] == 0


def test_missing_category_is_handled():
    raw = pd.DataFrame(
        [
            {
                "cole_area_ubicacion": None,
                "cole_calendario": "",
                "cole_caracter": "ACADÉMICO",
                "cole_jornada": "COMPLETA",
                "cole_naturaleza": "OFICIAL",
                "estu_genero": "M",
                "fami_educacionmadre": None,
                "fami_educacionpadre": "No sabe",
                "fami_estratovivienda": None,
                "fami_personashogar": None,
                "fami_tienecomputador": None,
                "fami_tieneinternet": "No",
            }
        ]
    )
    result = build_features(raw).iloc[0]
    assert result["cole_area_ubicacion"] == "Sin dato"
    assert result["estrato"] == 0
    assert math.isnan(result["educacion_madre_nivel"])
    assert result["personas_hogar"] is None or math.isnan(result["personas_hogar"])


@pytest.mark.parametrize("score,expected", [(299, 0), (300, 1), (450, 1)])
def test_target_threshold(score, expected):
    df = pd.DataFrame({"punt_global": [score]})
    assert int(build_target(df, 300).iloc[0]) == expected
