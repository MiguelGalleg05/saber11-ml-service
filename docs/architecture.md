# Arquitectura

## Vista general

```text
┌─────────────────┐     SoQL/HTTPS      ┌──────────────────┐
│  datos.gov.co   │ ──────────────────► │  ingest (DVC)    │
│  Saber 11       │                     │  data/raw/*.csv  │
└─────────────────┘                     └────────┬─────────┘
                                                 │
                                                 ▼
                                        ┌──────────────────┐
                                        │ prepare (DVC)    │
                                        │ train/test       │
                                        │ parquet          │
                                        └────────┬─────────┘
                                                 │
                                                 ▼
                                        ┌──────────────────┐
                                        │ train (DVC)      │
                                        │ Pipeline sklearn │
                                        │ model.joblib     │
                                        └────────┬─────────┘
                                                 │
                                                 ▼
                                        ┌──────────────────┐
                                        │ evaluate (DVC)   │
                                        │ metrics.json     │
                                        └────────┬─────────┘
                                                 │
                                                 ▼
┌──────────────┐    HTTP/JSON    ┌─────────────────────────┐
│ Navegador /  │ ◄─────────────► │ FastAPI + uvicorn       │
│ consumidor   │                 │ /health /model /predict │
└──────────────┘                 └───────────┬─────────────┘
                                             │
                                             ▼
                                  ┌─────────────────────┐
                                  │ Docker / Render     │
                                  │ URL pública         │
                                  └─────────────────────┘
```

## Componentes

| Componente | Archivo | Responsabilidad |
|---|---|---|
| Ingesta | `src/.../dataset.py` | Consulta Socrata, valida y guarda CSV crudo |
| Features | `src/.../features.py` | Limpieza, variables derivadas, split |
| Entrenamiento | `src/.../modeling/train.py` | Pipeline + artefacto versionado |
| Evaluación | `src/.../modeling/evaluate.py` | Métricas y reporte |
| Inferencia | `src/.../api/model.py` | Carga el artefacto y predice |
| HTTP | `src/.../api/main.py` | Endpoints, errores, demo |
| Contratos | `src/.../api/schemas.py` | Validación Pydantic |
| Orquestación | `dvc.yaml`, `params.yaml` | DAG reproducible |
| Empaquetado | `Dockerfile`, `compose.yaml` | Imagen y ejecución local |
| Despliegue | `render.yaml` | Servicio web en Render |

## Flujo de una predicción

1. El cliente envía `POST /predict` con 12 campos.
2. Pydantic rechaza campos faltantes, extraños o tipos inválidos (`422`).
3. `build_features` deriva estrato, educación ordinal, tamaño del hogar y
   binarias de recursos.
4. El `Pipeline` aplica `OneHotEncoder` + imputación y calcula
   `predict_proba`.
5. La API compara con el umbral (0.5) y responde con probabilidad, etiqueta,
   versión y disclaimer.

## Decisiones y trade-offs

| Decisión | Alternativa | Por qué |
|---|---|---|
| Serializar el `Pipeline` completo | Guardar solo el modelo | Evita divergencia entre entrenamiento e inferencia |
| `HistGradientBoostingClassifier` | Regresión logística | Mejor AUC sin sacrificar velocidad; sigue siendo tabular y explicable a alto nivel |
| Umbral 300 | Percentil o mediana | Regla comunicable y cercana a la meta del taller |
| `cache: false` para el modelo | Remoto DVC/S3 | Permite commit y deploy de un clic en el taller; en producción no se recomienda |
| Render free | AWS/GCP | Cero tarjeta, Docker nativo, URL pública; acepta cold starts |
| Demo HTML embebida | Streamlit/Gradio | Un solo contenedor y una sola dependencia |

## Seguridad y operación

- El contenedor corre como usuario `appuser` (UID 10001), no como root.
- No hay secretos en la imagen; el token de Socrata es opcional y solo se usa en
  ingesta local.
- CORS está abierto **solo para la demo**. En producción se restringe a dominios
  conocidos.
- `/health` es el endpoint de liveness/readiness; Render y Docker lo usan.
- Los errores de validación devuelven `422`; los fallos del modelo, `500` con
  traza en logs, nunca con datos personales.
- No se registran payloads completos en producción.

## Ética

El modelo aprende de contextos socioeconómicos. Puede amplificar desigualdades y
no debe usarse para decisiones individuales. El servicio incluye un disclaimer
en cada respuesta y la documentación insiste en el uso agregado y exploratorio.
