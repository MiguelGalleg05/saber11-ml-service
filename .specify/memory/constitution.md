# Saber 11 ML Service Constitution

## Core Principles

### I. Reproducibilidad Primero
Todo pipeline DEBE ser reproducible con `uv run dvc repro`. Las dependencias se fijan con `uv.lock`. Los artefactos (`model.joblib`, `metrics.json`, `train.parquet`) son salidas del pipeline — nunca se copian manualmente ni se versionan con git. Ningún artefacto se considera válido si no puede regenerarse desde cero con un solo comando.

### II. Contrato HTTP Estable (NON-NEGOTIABLE)
Nada está terminado sin un `HTTP 200`. Los endpoints `GET /health`, `GET /model` y `POST /predict` DEBEN responder con los schemas definidos en `schemas.py` y no pueden cambiarse sin actualizar el spec. El contrato es el test: si `pytest` está verde y el contenedor responde 200, la fase está completa.

### III. Pruebas Automatizadas (NON-NEGOTIABLE)
Las pruebas describen el contrato, no la implementación. Los tests en `tests/` DEBEN estar en rojo al iniciar cada fase e ir a verde al terminarla. Está prohibido modificar los tests para hacerlos pasar; solo se modifica el código de producción.

### IV. Uso Ético de Datos Educativos
El modelo DEBE incluir un `disclaimer` explícito en cada respuesta de `/predict`. El umbral de decisión (300 puntos) DEBE estar documentado en `params.yaml` y en `/model`. Está **PROHIBIDO** usar `punt_matematicas`, `punt_lectura_critica`, `punt_sociales_ciudadanas`, `punt_ciencias_naturales` ni ningún otro puntaje por área como feature de entrada — constituye fuga de información. El modelo estima probabilidades; NUNCA decide sobre personas.

### V. Simplicidad y Starter
No se reinventa lo que ya está resuelto. El `dvc.yaml`, `params.yaml`, `Dockerfile`, `compose.yaml`, `schemas.py` y `config.py` están dados y son funcionales — se respetan. Se completan los `TODO` en `dataset.py`, `features.py`, `train.py`, `evaluate.py` y `api/main.py`. No se agregan dependencias sin justificación.

## Restricciones de Implementación

- Stack fijo: Python 3.12, uv, DVC, scikit-learn (HistGradientBoostingClassifier), FastAPI, Docker Compose en WSL.
- Métricas mínimas: ROC-AUC > 0.70, accuracy > línea base (~0.55).
- Latencia: `/predict` DEBE responder en menos de 1 segundo.
- El Pipeline completo (preprocesamiento + modelo) DEBE guardarse en `models/model.joblib` — no reimplementar limpieza en la API.

## Governance

Toda enmienda a esta constitución requiere actualizar `LAST_AMENDED_DATE` e incrementar `CONSTITUTION_VERSION`. Las fases del taller (datos → modelo → API → Docker) se ejecutan en orden; no se salta una fase sin evidencia del checkpoint anterior.

**Version**: 1.0.0 | **Ratified**: 2026-12-06 | **Last Amended**: 2026-12-06
