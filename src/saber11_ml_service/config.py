"""Configuración compartida del proyecto.

Las rutas son relativas a la raíz del proyecto (el directorio desde donde se
ejecutan los comandos). En Docker se pueden sobreescribir con variables de
entorno absolutas.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

TARGET_COLUMN = "punt_global"
TARGET_NAME = "alto_desempeno"
DEFAULT_THRESHOLD = 300.0

RAW_PATH = Path("data/raw/saber11_20221.csv")
TRAIN_PATH = Path("data/processed/train.parquet")
TEST_PATH = Path("data/processed/test.parquet")
MODEL_PATH = Path("models/model.joblib")
METRICS_PATH = Path("reports/metrics.json")
METRICS_MD_PATH = Path("reports/metrics.md")
FIGURES_DIR = Path("reports/figures")

# Variables que el usuario conoce y puede diligenciar en el formulario.
RAW_FEATURES = [
    "cole_area_ubicacion",
    "cole_calendario",
    "cole_caracter",
    "cole_jornada",
    "cole_naturaleza",
    "estu_genero",
    "fami_educacionmadre",
    "fami_educacionpadre",
    "fami_estratovivienda",
    "fami_personashogar",
    "fami_tienecomputador",
    "fami_tieneinternet",
]

CATEGORICAL_FEATURES = [
    "cole_area_ubicacion",
    "cole_calendario",
    "cole_caracter",
    "cole_jornada",
    "cole_naturaleza",
    "estu_genero",
]

NUMERIC_FEATURES = [
    "estrato",
    "educacion_madre_nivel",
    "educacion_padre_nivel",
    "personas_hogar",
    "tiene_computador",
    "tiene_internet",
]

# Columnas que recibe el pipeline de scikit-learn, en orden estable.
FEATURE_COLUMNS = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def _resolve_path(env_var: str, default: Path) -> Path:
    value = os.getenv(env_var)
    path = Path(value) if value else default
    return path if path.is_absolute() else Path.cwd() / path


def load_params(path: str | Path = "params.yaml") -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


@dataclass(frozen=True)
class Settings:
    """Configuración del servicio de inferencia."""

    model_path: Path = field(default_factory=lambda: _resolve_path("MODEL_PATH", MODEL_PATH))
    metrics_path: Path = field(default_factory=lambda: _resolve_path("METRICS_PATH", METRICS_PATH))
    model_version: str = field(default_factory=lambda: os.getenv("MODEL_VERSION", "1.0.0"))
    threshold: float = field(default_factory=lambda: float(os.getenv("DECISION_THRESHOLD", "0.5")))
    positive_score: float = field(
        default_factory=lambda: float(os.getenv("POSITIVE_SCORE", str(DEFAULT_THRESHOLD)))
    )
