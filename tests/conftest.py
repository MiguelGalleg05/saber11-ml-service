from __future__ import annotations

import random

import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from saber11_ml_service.api.main import create_app
from saber11_ml_service.config import FEATURE_COLUMNS, Settings, load_params
from saber11_ml_service.features import build_features
from saber11_ml_service.modeling.train import build_pipeline

AREAS = ["URBANO", "RURAL"]
CALENDARS = ["A", "B", "OTRO"]
CHARACTERS = ["ACADÉMICO", "TÉCNICO", "TÉCNICO/ACADÉMICO", "NO APLICA"]
JOURNEYS = ["COMPLETA", "MAÑANA", "TARDE", "NOCHE", "SABATINA", "UNICA"]
NATURES = ["OFICIAL", "NO OFICIAL"]
GENDERS = ["F", "M"]
EDUCATION = [
    "Ninguno",
    "Primaria incompleta",
    "Primaria completa",
    "Secundaria (Bachillerato) incompleta",
    "Secundaria (Bachillerato) completa",
    "Técnica o tecnológica completa",
    "Educación profesional completa",
    "Postgrado",
    "No sabe",
]
STRATA = [f"Estrato {i}" for i in range(1, 7)] + ["Sin Estrato"]
HOUSEHOLDS = ["1 a 2", "3 a 4", "5 a 6", "7 a 8", "9 o más"]


def synthetic_profiles(n: int = 400) -> pd.DataFrame:
    """Genera perfiles sintéticos para probar sin descargar datos."""
    random.seed(7)
    rows = []
    for _ in range(n):
        rows.append(
            {
                "cole_area_ubicacion": random.choice(AREAS),
                "cole_calendario": random.choice(CALENDARS),
                "cole_caracter": random.choice(CHARACTERS),
                "cole_jornada": random.choice(JOURNEYS),
                "cole_naturaleza": random.choice(NATURES),
                "estu_genero": random.choice(GENDERS),
                "fami_educacionmadre": random.choice(EDUCATION),
                "fami_educacionpadre": random.choice(EDUCATION),
                "fami_estratovivienda": random.choice(STRATA),
                "fami_personashogar": random.choice(HOUSEHOLDS),
                "fami_tienecomputador": random.choice(["Si", "No"]),
                "fami_tieneinternet": random.choice(["Si", "No"]),
            }
        )
    return pd.DataFrame(rows)


@pytest.fixture()
def client(tmp_path):
    """Cliente de la API con un modelo entrenado sobre datos sintéticos."""
    profiles = synthetic_profiles()
    features = build_features(profiles)
    signal = (
        features["estrato"].fillna(0)
        + features["educacion_madre_nivel"].fillna(0)
        + features["tiene_internet"] * 2
    )
    target = (signal > signal.median()).astype(int)

    pipeline = build_pipeline(load_params()["train"])
    pipeline.fit(features[FEATURE_COLUMNS], target)
    model_path = tmp_path / "model.joblib"
    joblib.dump(
        {
            "pipeline": pipeline,
            "features": FEATURE_COLUMNS,
            "version": "test-1.0.0",
            "trained_at": "2026-12-05T00:00:00+00:00",
            "positive_score": 300,
            "decision_threshold": 0.5,
            "target": "alto_desempeno",
            "training_rows": len(features),
        },
        model_path,
    )
    settings = Settings(model_path=model_path, metrics_path=tmp_path / "metrics.json")
    with TestClient(create_app(settings)) as test_client:
        yield test_client
