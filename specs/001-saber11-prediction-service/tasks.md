# Tasks: Servicio de Predicción Saber 11

**Input**: `specs/001-saber11-prediction-service/plan.md` + `spec.md`

**Prerequisites**: spec.md ✅, plan.md ✅

---

## Fase 1: Datos + DVC (US1 prereq)

**Goal**: Pipeline reproducible produce `train.parquet` y `test.parquet`

**Checkpoint**: `uv run dvc repro ingest prepare` → OK; archivos en `data/processed/`

- [ ] T001 Completar `src/saber11_ml_service/dataset.py` — función `load_data`: consulta SoQL a `https://www.datos.gov.co/resource/kgxf-xxbe.json`, filtra `periodo=20221`, selecciona columnas de `config.RAW_FEATURES` + `punt_global`, valida columnas, guarda `data/raw/saber11_20221.csv`
- [ ] T002 Completar `src/saber11_ml_service/features.py` — función `build_features`: deriva `estrato` (1-6, 0 para Sin Estrato), `educacion_madre_nivel` y `educacion_padre_nivel` (usar `EDUCATION_LEVEL`), `personas_hogar` (usar `HOUSEHOLD_SIZE`), `tiene_computador` y `tiene_internet` (1 si "Si", 0 si no). Limpiar categóricas con `_clean_category`
- [ ] T003 Completar `src/saber11_ml_service/features.py` — función `build_target`: convierte `punt_global` en 0/1 usando el umbral (default 300)
- [ ] T004 Verificar: `uv run dvc repro ingest prepare` sin errores
- [ ] T005 Verificar checkpoint: `uv run pytest tests/test_features.py` → verde (5 tests pasan)

**Checkpoint DATA ✅** — `dvc.lock` actualizado, `train.parquet` y `test.parquet` existen, target tiene ambas clases

---

## Fase 2: Modelo + Métricas (US1 prereq)

**Goal**: `model.joblib` entrenado con ROC-AUC > 0.70

**Checkpoint**: `uv run dvc repro train evaluate` → OK; `reports/metrics.json` existe

- [ ] T006 Completar `src/saber11_ml_service/modeling/train.py` — función `build_pipeline`: construir `sklearn.pipeline.Pipeline` con `OneHotEncoder` para categóricas, `SimpleImputer(strategy='median')` para numéricas y `HistGradientBoostingClassifier`. Guardar Pipeline completo en `models/model.joblib` con joblib
- [ ] T007 Completar `src/saber11_ml_service/modeling/evaluate.py` — función `compute_metrics`: calcular ROC-AUC, accuracy, precisión, recall, F1, Brier score, línea base y matriz de confusión. Escribir `reports/metrics.json` y `reports/metrics.md`
- [ ] T008 Verificar: `uv run dvc repro train evaluate` → OK
- [ ] T009 Verificar checkpoint: `cat reports/metrics.json` → `roc_auc` > 0.70

**Checkpoint MODEL ✅** — `models/model.joblib` existe, ROC-AUC > 0.70, accuracy > línea base (~0.55)

**Revisión ética** (antes de continuar):
- ¿Por qué no usamos `punt_matematicas` como entrada? (fuga de información)
- ¿Qué error duele más: falso negativo o falso positivo?
- ¿Qué NO debe decidir este modelo?

---

## Fase 3: API FastAPI (US1, US2, US3, US4)

**Goal**: `pytest` verde, `/health` 200, `/predict` 200, payload incompleto 422

**Checkpoint**: `uv run pytest` → verde; `curl /health` → 200

- [ ] T010 [US2] Completar `GET /health` en `src/saber11_ml_service/api/main.py`: responder 200 con `status`, `model_loaded`, `model_version` y `uptime_seconds`; responder 503 si el modelo no cargó
- [ ] T011 [US3] Completar `GET /model` en `main.py`: responder 200 con `version`, `features`, `metrics` (del `reports/metrics.json`) y `decision_threshold`
- [ ] T012 [US1] Completar `POST /predict` en `main.py`: usar `ModelService`, devolver `probability` (redondeada a 4 decimales), `label`, `decision_threshold`, `score_reference`, `model_version` y `disclaimer` no vacío. Si el modelo lanza `ValueError` o `KeyError`, responder 422
- [ ] T013 [US4] Completar `GET /` en `main.py`: servir `src/saber11_ml_service/api/static/index.html`
- [ ] T014 Verificar: `uv run pytest` → 0 fallos, 0 errores
- [ ] T015 Verificar: `uv run uvicorn saber11_ml_service.api.main:app --reload --port 8000` + `curl -i http://localhost:8000/health` → 200
- [ ] T016 Verificar: `curl -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d @tests/payload.json` → 200
- [ ] T017 Verificar: `curl -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"estu_genero":"F"}'` → 422

**Checkpoint API ✅** — `pytest` verde, `/health` 200, `/predict` 200, payload incompleto 422, `/docs` carga. Detener Uvicorn con Ctrl+C

---

## Fase 4: Docker + WSL

**Goal**: Contenedor `healthy`, HTTP 200 desde WSL y demo visible en Windows

**Checkpoint**: `docker compose ps` → `Up (healthy)`; `curl http://localhost:8000/health` → 200

- [ ] T018 Leer `Dockerfile` y `compose.yaml` — entender qué hace cada instrucción (no modificar)
- [ ] T019 En WSL: `docker compose up --build -d`
- [ ] T020 Verificar: `docker compose ps` → contenedor `Up (healthy)`
- [ ] T021 Verificar: `curl -i http://localhost:8000/health` → `HTTP/1.1 200 OK` con `model_loaded: true`
- [ ] T022 Verificar: abrir `http://localhost:8000` en Windows → carga la interfaz

**Checkpoint DOCKER ✅** — contenedor `healthy`, 200 desde WSL, demo visible en Windows

---

## Fase 5: Cierre y Evidencia

- [ ] T023 Actualizar `README.md` con: descripción del servicio, requisitos, comandos (`uv sync`, `uv run dvc repro`, `uv run pytest`, `docker compose up --build`), cómo verificar el 200, nota ética
- [ ] T024 Guardar evidencias en `reports/evidencias.txt` (docker compose ps + curl /health + curl /predict)
- [ ] T025 Commit final: `git add . && git commit -m "feat: servicio Saber 11 con pipeline, API y Docker"`

**Checkpoint 200 ✅** — README actualizado, evidencias guardadas, commit hecho

---

## Dependencies

- T001-T005 (Fase 1) → T006-T009 (Fase 2) → T010-T017 (Fase 3) → T018-T022 (Fase 4)
- T003 (build_target) depende de T002 (build_features)
- T012 (predict) depende de T006 (model.joblib existe)
- T019-T022 requieren WSL con Docker activo
