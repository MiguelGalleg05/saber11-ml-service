# Feature Specification: Servicio de Predicción Saber 11

**Feature Branch**: `001-saber11-prediction-service`

**Created**: 2026-12-06

**Status**: Draft

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Predecir probabilidad de alcanzar 300+ (Priority: P1)

Un consumidor del servicio envía el perfil académico y socioeconómico de un estudiante y recibe la probabilidad estimada de que ese estudiante alcance 300 o más puntos en Saber 11.

**Why this priority**: Es el núcleo del servicio. Sin esto no hay nada que desplegar.

**Independent Test**: Se puede probar con `curl -X POST /predict -d @tests/payload.json` y verificar que devuelve `probability`, `label`, `decision_threshold` y `disclaimer`.

**Acceptance Scenarios**:

1. **Given** un payload JSON con todos los campos requeridos, **When** se hace POST a `/predict`, **Then** el servicio responde HTTP 200 con `probability` (float entre 0 y 1), `label` (0 o 1), `decision_threshold` (0.5), `model_version` y `disclaimer` no vacío.
2. **Given** un payload JSON incompleto (falta un campo obligatorio), **When** se hace POST a `/predict`, **Then** el servicio responde HTTP 422.
3. **Given** un payload con un campo extra no declarado en el schema, **When** se hace POST a `/predict`, **Then** el servicio responde HTTP 422.
4. **Given** que el modelo no está cargado, **When** se hace POST a `/predict`, **Then** el servicio responde HTTP 503.

---

### User Story 2 - Verificar estado del servicio (Priority: P2)

Un operador o sistema externo consulta si el servicio está disponible y el modelo está cargado antes de enviar predicciones.

**Why this priority**: Permite healthchecks de Docker y detectar fallos antes de enviar tráfico real.

**Independent Test**: `curl -i http://localhost:8000/health` devuelve `{"status":"ok","model_loaded":true}` con HTTP 200.

**Acceptance Scenarios**:

1. **Given** el servicio corriendo con modelo cargado, **When** se hace GET a `/health`, **Then** responde HTTP 200 con `status: "ok"`, `model_loaded: true`, `model_version` y `uptime_seconds`.
2. **Given** el servicio corriendo sin modelo, **When** se hace GET a `/health`, **Then** responde HTTP 503.

---

### User Story 3 - Consultar metadata del modelo (Priority: P3)

Un analista quiere saber qué features usa el modelo, qué métricas tiene y cuál es el umbral de decisión antes de confiar en las predicciones.

**Why this priority**: Transparencia y trazabilidad. Requerido por la constitución (ética).

**Independent Test**: `curl http://localhost:8000/model` devuelve features, métricas (ROC-AUC) y umbral.

**Acceptance Scenarios**:

1. **Given** el modelo cargado, **When** se hace GET a `/model`, **Then** responde HTTP 200 con `version`, `features` (lista), `metrics` (dict con `roc_auc` al menos) y `decision_threshold`.

---

### User Story 4 - Interfaz web de demostración (Priority: P4)

Un asistente al taller quiere ver el servicio funcionando en un navegador sin escribir curl.

**Why this priority**: Evidencia visual para la demo de 3 minutos.

**Independent Test**: Abrir `http://localhost:8000` en Windows muestra la interfaz HTML.

**Acceptance Scenarios**:

1. **Given** el contenedor corriendo, **When** se abre `http://localhost:8000` en el navegador, **Then** carga `index.html` sin errores.

---

### Edge Cases

- ¿Qué pasa si `fami_estratovivienda` tiene un valor fuera del rango 1-6? → El OneHotEncoder lo mapea a "Sin Estrato" (valor 0).
- ¿Qué pasa si el modelo no existe en disco al arrancar el contenedor? → GET /health devuelve 503; POST /predict devuelve 503.
- ¿Qué pasa si el JSON tiene puntajes por área (punt_matematicas, etc.)? → El schema los rechaza con 422.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El servicio DEBE exponer `GET /health` respondiendo HTTP 200 cuando el modelo está cargado.
- **FR-002**: El servicio DEBE exponer `POST /predict` que acepte el schema definido en `schemas.py` y devuelva probabilidad, label, umbral y disclaimer.
- **FR-003**: El servicio DEBE exponer `GET /model` con versión, features, métricas y umbral de decisión.
- **FR-004**: El servicio DEBE exponer `GET /` sirviendo `api/static/index.html`.
- **FR-005**: La entrada DEBE ser validada con Pydantic; campos faltantes o extra devuelven HTTP 422.
- **FR-006**: Las features de entrada NO DEBEN incluir puntajes por área (`punt_matematicas`, `punt_lectura_critica`, etc.).
- **FR-007**: Cada respuesta de `/predict` DEBE incluir un `disclaimer` ético no vacío.
- **FR-008**: El umbral de decisión (300 puntos → 0.5 de probabilidad) DEBE estar documentado y ser configurable via `params.yaml`.
- **FR-009**: El servicio DEBE correr en un contenedor Docker con `docker compose up --build` en WSL.
- **FR-010**: El pipeline de datos y modelo DEBE ejecutarse con `uv run dvc repro` y producir `model.joblib` con ROC-AUC > 0.70.

### Key Entities

- **EstudianteProfile**: Perfil de entrada — contexto académico (tipo colegio, calendario, área) y socioeconómico (estrato, educación padres, hogar, computador, internet). Nunca incluye puntajes.
- **PredictionResponse**: Salida de `/predict` — probabilidad, label binario, umbral, versión del modelo, disclaimer.
- **ModelMetadata**: Salida de `/model` — features usadas, métricas de evaluación, umbral, versión.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `uv run pytest` termina en verde (0 fallos) después de implementar todos los TODOs.
- **SC-002**: `curl -i http://localhost:8000/health` devuelve `HTTP/1.1 200 OK` con `model_loaded: true`.
- **SC-003**: ROC-AUC en `reports/metrics.json` es mayor a 0.70 sobre el conjunto de prueba.
- **SC-004**: `POST /predict` con payload válido responde en menos de 1 segundo.
- **SC-005**: El contenedor Docker aparece como `healthy` en `docker compose ps`.
- **SC-006**: `POST /predict` con payload incompleto devuelve HTTP 422 (no 500).

## Assumptions

- Los datos se obtienen de la API pública de datos.gov.co (periodo 20221); si falla, el facilitador provee CSV de respaldo.
- El entorno de ejecución es WSL (Ubuntu) con Docker Desktop instalado.
- El modelo se guarda como Pipeline completo de scikit-learn (`model.joblib`) — incluye preprocesamiento y clasificador.
- No se requiere autenticación en los endpoints para este taller.
- La demo es local (`localhost:8000`); no se despliega en la nube durante el taller.
