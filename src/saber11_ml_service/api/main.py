"""Aplicación FastAPI: health, metadatos y predicción.  ← TODO del equipo.

La API debe cumplir el contrato de `specs/.../contracts/openapi.yaml` (o el que
genere tu equipo con Spec Kit):

- `GET /health`  → 200 con status, model_loaded, model_version, uptime_seconds.
- `GET /model`   → 200 con versión, features, métricas y umbral.
- `POST /predict`→ 200 con predicción, probabilidad y disclaimer.
- `GET /`        → demo HTML (ya está en `api/static/index.html`).

La validación estricta la aporta `StudentProfile` (campos extra → 422).
El modelo se carga en el lifespan; si falta `models/model.joblib`, la app debe
fallar temprano con un mensaje que diga cómo generarlo.

Este archivo ya trae la estructura y las rutas; completa los cuerpos marcados
con TODO. No cambies el contrato sin actualizar la especificación.
"""

from __future__ import annotations

import os
import time
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from saber11_ml_service.api.model import ModelService
from saber11_ml_service.api.schemas import (
    HealthResponse,
    PredictionResponse,
    StudentProfile,
)
from saber11_ml_service.config import Settings

STATIC_DIR = Path(__file__).parent / "static"
DISCLAIMER = (
    "Estimación estadística con fines educativos. No debe usarse para aceptar, "
    "rechazar o etiquetar a una persona."
)


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or Settings()
    started_at = time.monotonic()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.model = ModelService(app_settings.model_path, app_settings.threshold)
        yield

    app = FastAPI(
        title="Saber 11 ML Service",
        description=(
            "Servicio de predicción construido en el taller **De Unnamed.ipynb a Status 200**. "
            "Estima la probabilidad de que un estudiante alcance 300+ puntos en Saber 11 "
            "a partir de su contexto académico y socioeconómico."
        ),
        version=app_settings.model_version,
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    app.state.started_at = started_at
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.get("/", include_in_schema=False)
    def demo() -> FileResponse:
        # TODO: devuelve STATIC_DIR / "index.html".
        raise HTTPException(status_code=501, detail="TODO: sirve la demo HTML")

    @app.get("/health", response_model=HealthResponse, tags=["operación"])
    def health(request: Request) -> HealthResponse:
        # TODO: responde 200 aunque el modelo no esté cargado; usa status
        # "degraded" y model_loaded=False. Incluye uptime_seconds.
        raise HTTPException(status_code=501, detail="TODO: implementa /health")

    @app.get("/model", tags=["operación"])
    def model_info(request: Request) -> dict:
        # TODO: devuelve versión, trained_at, target, score_reference,
        # decision_threshold, features y el contenido de metrics.json si existe.
        raise HTTPException(status_code=501, detail="TODO: implementa /model")

    @app.post("/predict", response_model=PredictionResponse, tags=["predicción"])
    def predict(profile: StudentProfile, request: Request) -> PredictionResponse:
        # TODO: llama a request.app.state.model.predict(profile.model_dump()),
        # redondea la probabilidad y devuelve label "alto"/"no_alto",
        # decision_threshold, score_reference, model_version y DISCLAIMER.
        # Si el modelo lanza ValueError/KeyError, responde 422.
        raise HTTPException(status_code=501, detail="TODO: implementa /predict")

    return app


app = create_app()


def run() -> None:
    uvicorn.run(
        "saber11_ml_service.api.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        log_level=os.getenv("LOG_LEVEL", "info"),
    )


if __name__ == "__main__":
    run()
