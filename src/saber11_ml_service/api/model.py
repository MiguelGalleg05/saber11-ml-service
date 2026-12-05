"""Carga del artefacto y lógica de inferencia."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from saber11_ml_service.config import FEATURE_COLUMNS
from saber11_ml_service.features import build_features


class ModelService:
    def __init__(self, path: Path, decision_threshold: float = 0.5) -> None:
        if not path.exists():
            raise FileNotFoundError(
                f"No existe el modelo en {path}. Ejecuta `uv run dvc repro` antes de iniciar la API."
            )
        artifact: dict[str, Any] = joblib.load(path)
        self.pipeline = artifact["pipeline"]
        self.features: list[str] = artifact.get("features", FEATURE_COLUMNS)
        self.version: str = artifact.get("version", "0.0.0")
        self.trained_at: str = artifact.get("trained_at", "desconocido")
        self.positive_score: float = float(artifact.get("positive_score", 300))
        self.decision_threshold = decision_threshold
        self.target: str = artifact.get("target", "alto_desempeno")

    def predict(self, profile: dict[str, Any]) -> tuple[int, float]:
        frame = build_features(pd.DataFrame([profile]))
        missing = set(self.features).difference(frame.columns)
        if missing:
            raise ValueError(f"Faltan variables para el modelo: {sorted(missing)}")
        probability = float(self.pipeline.predict_proba(frame[self.features])[0, 1])
        prediction = int(probability >= self.decision_threshold)
        return prediction, probability
