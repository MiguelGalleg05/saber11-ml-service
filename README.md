# Saber 11 ML Service

Servicio de predicción que estima la probabilidad de que un estudiante alcance **300+ puntos en Saber 11** a partir de su contexto académico y socioeconómico. El modelo corre como API REST en un contenedor Docker y responde en menos de 1 segundo.

> Proyecto construido en el taller **"De Unnamed.ipynb a Status 200"** del programa **[Estudia](https://estudia.com.co)**, donde estoy formándome en Análisis de Datos. El reto: llevar un modelo de ML desde un notebook hasta un servicio HTTP real con pipeline reproducible, pruebas automatizadas y despliegue con Docker.

---

## Demo

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "cole_area_ubicacion": "URBANO",
    "cole_calendario": "A",
    "cole_caracter": "ACADÉMICO",
    "cole_jornada": "COMPLETA",
    "cole_naturaleza": "OFICIAL",
    "estu_genero": "F",
    "fami_educacionmadre": "Secundaria (Bachillerato) completa",
    "fami_educacionpadre": "Primaria completa",
    "fami_estratovivienda": "Estrato 2",
    "fami_personashogar": "3 a 4",
    "fami_tienecomputador": "Si",
    "fami_tieneinternet": "Si"
  }'
```

```json
{
  "prediction": 0,
  "label": "no_alto",
  "probability": 0.076,
  "decision_threshold": 0.5,
  "score_reference": 300.0,
  "model_version": "1.0.0",
  "disclaimer": "Estimación estadística con fines educativos. No debe usarse para aceptar, rechazar o etiquetar a una persona."
}
```

---

## Qué hace este proyecto

| Capa | Qué se implementó |
|---|---|
| **Datos** | Ingesta desde la API pública de datos.gov.co (20,049 registros Saber 11 periodo 20221) con DVC para reproducibilidad |
| **Features** | Variables socioeconómicas y académicas: estrato, educación de padres, tamaño del hogar, acceso a tecnología |
| **Modelo** | Pipeline scikit-learn con OneHotEncoder + SimpleImputer + HistGradientBoostingClassifier — **ROC-AUC 0.8676** |
| **API** | FastAPI con endpoints `/health`, `/model`, `/predict` y `/docs`. Validación estricta con Pydantic |
| **Docker** | Imagen multi-stage con `uv`, healthcheck automático, corre con `docker compose up --build` |
| **Calidad** | 11 tests automatizados (pytest), pipeline DVC reproducible de punta a punta |

---

## Métricas del modelo

| Métrica | Valor |
|---|---:|
| ROC-AUC | **0.8676** |
| Accuracy | 0.7815 |
| Precisión | 0.7701 |
| Recall | 0.7580 |
| F1 | 0.7640 |
| Línea base | ~0.55 |

> El modelo usa **solo variables de contexto** (tipo de colegio, estrato, educación de los padres, etc.). No usa puntajes por área porque ya son parte del resultado — usarlos sería fuga de información.

---

## Stack tecnológico

- **Python 3.12** · **uv** (gestión de dependencias)
- **DVC** (pipeline reproducible de datos y modelo)
- **scikit-learn** (HistGradientBoostingClassifier)
- **FastAPI** + **uvicorn** (API REST)
- **Pydantic** (validación de entrada)
- **Docker** + **Docker Compose** (despliegue)
- **pytest** (pruebas de contrato)

---

## Cómo correrlo

**Requisitos:** Docker Desktop, uv

```bash
# 1. Clonar
git clone https://github.com/MiguelGalleg05/saber11-ml-service
cd saber11-ml-service

# 2. Instalar dependencias
uv sync

# 3. Reproducir pipeline (descarga datos, entrena modelo, evalúa)
uv run dvc repro

# 4. Correr tests
uv run pytest

# 5. Levantar con Docker
docker compose up --build

# 6. Verificar
curl -i http://localhost:8000/health
# → HTTP/1.1 200 OK  {"status":"ok","model_loaded":true,...}
```

Documentación interactiva: **http://localhost:8000/docs**

---

## Estructura del proyecto

```text
├── src/saber11_ml_service/
│   ├── dataset.py          # Ingesta desde datos.gov.co
│   ├── features.py         # Feature engineering y target
│   ├── modeling/
│   │   ├── train.py        # Pipeline scikit-learn
│   │   └── evaluate.py     # Métricas (ROC-AUC, F1, Brier...)
│   └── api/
│       ├── main.py         # Endpoints FastAPI
│       ├── schemas.py      # Contratos Pydantic
│       └── model.py        # Carga del modelo
├── dvc.yaml                # Pipeline reproducible (ingest→prepare→train→evaluate)
├── params.yaml             # Hiperparámetros y configuración
├── Dockerfile              # Imagen multi-stage
├── compose.yaml            # Docker Compose
└── tests/                  # 11 pruebas de contrato
```

---

## Nota ética

Este modelo **estima probabilidades con fines educativos**. No debe usarse para tomar decisiones sobre personas: admisiones, becas, clasificaciones. Un modelo que predice desempeño a partir de variables socioeconómicas refleja desigualdades estructurales del sistema educativo — no capacidades individuales.

---

*Construido como parte del programa **Estudia** — formación en Análisis de Datos.*
