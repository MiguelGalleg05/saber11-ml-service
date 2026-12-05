# Implementation Plan: Servicio de Predicción Saber 11

**Branch**: `001-saber11-prediction-service` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Servicio HTTP que estima la probabilidad de que un estudiante alcance 300+ puntos en Saber 11, usando exclusivamente variables de contexto académico y socioeconómico (nunca puntajes por área). Se construye con un pipeline reproducible (DVC) y se expone mediante FastAPI en un contenedor Docker.

## Technical Context

**Language/Version**: Python 3.12 (fijado en `.python-version`)

**Primary Dependencies**: uv (gestión), DVC (pipeline), scikit-learn + HistGradientBoostingClassifier (modelo), FastAPI + uvicorn (API), pytest (pruebas)

**Storage**: Archivos locales — `data/raw/`, `data/processed/`, `models/model.joblib`, `reports/metrics.json`

**Testing**: pytest — `tests/test_features.py` y `tests/test_api.py` (contratos ya escritos)

**Target Platform**: WSL (Ubuntu) + Docker Compose

**Project Type**: ML service (pipeline reproducible + API REST)

**Performance Goals**: `/predict` < 1 segundo de latencia; ROC-AUC > 0.70

**Constraints**: No usar puntajes por área; respetar `dvc.yaml`, `params.yaml`, `schemas.py` y `config.py` tal como están

**Scale/Scope**: Dataset Saber 11 periodo 20221 (~20k estudiantes); demo local

## Constitution Check

- ✅ Reproducibilidad: pipeline via `uv run dvc repro`, artefactos en `dvc.lock`
- ✅ Contrato HTTP: tests en `tests/test_api.py` verifican 200/422/503
- ✅ Pruebas: tests en rojo al inicio, deben ir a verde al terminar cada fase
- ✅ Ética: disclaimer en cada `/predict`, umbral documentado, puntajes por área excluidos
- ✅ Simplicidad: se completan TODOs, no se reescribe el starter

## Project Structure

### Documentation (this feature)

```text
specs/001-saber11-prediction-service/
├── spec.md        ✅ creado
├── plan.md        ✅ este archivo
└── tasks.md       → creado por siguiente paso
```

### Source Code (ya existe en el starter)

```text
src/saber11_ml_service/
├── config.py             ✅ DADO — features y rutas
├── dataset.py            ⬜ TODO: ingesta desde datos.gov.co
├── features.py           ⬜ TODO: build_features + build_target
├── modeling/
│   ├── train.py          ⬜ TODO: build_pipeline (OneHot + Imputer + HistGB)
│   └── evaluate.py       ⬜ TODO: compute_metrics (ROC-AUC, accuracy, F1...)
└── api/
    ├── schemas.py        ✅ DADO — contrato Pydantic
    ├── model.py          ✅ DADO — carga del modelo
    └── main.py           ⬜ TODO: endpoints /health /model /predict /

data/
├── raw/saber11_20221.csv          → generado por etapa ingest
└── processed/train.parquet        → generado por etapa prepare
         test.parquet

models/model.joblib                 → generado por etapa train
reports/metrics.json                → generado por etapa evaluate

tests/
├── conftest.py           ✅ DADO
├── payload.json          ✅ DADO
├── test_features.py      ✅ DADO (en rojo)
└── test_api.py           ✅ DADO (en rojo)
```

## Fases de Implementación

### Fase 1 — Datos + DVC (dataset.py + features.py)
- Completar `dataset.py`: consulta SoQL a datos.gov.co, filtra periodo 20221, guarda CSV
- Completar `features.py`: `build_features` (estrato, educación padres, hogar, computador, internet) + `build_target` (punt_global >= 300 → 1)
- Verificar: `uv run dvc repro ingest prepare` → `train.parquet` y `test.parquet` existen

### Fase 2 — Modelo + Métricas (train.py + evaluate.py)
- Completar `train.py`: `build_pipeline` = OneHotEncoder + SimpleImputer(median) + HistGradientBoostingClassifier
- Completar `evaluate.py`: `compute_metrics` → ROC-AUC, accuracy, F1, Brier, matriz de confusión
- Verificar: `uv run dvc repro train evaluate` → `model.joblib` existe y ROC-AUC > 0.70

### Fase 3 — API FastAPI (api/main.py)
- Completar `main.py`: GET /health, GET /model, POST /predict, GET /
- Verificar: `uv run pytest` verde; `curl /health` → 200; `curl /predict` → 200; payload incompleto → 422

### Fase 4 — Docker + WSL
- Leer y entender `Dockerfile` y `compose.yaml` (ya funcionales)
- Verificar: `docker compose up --build -d` → contenedor `healthy`; `curl http://localhost:8000/health` → 200
