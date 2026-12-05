# Starter · Saber 11 ML Service

Este es el **punto de partida** del taller, no la solución. Ya tiene el
andamiaje (Cookiecutter Data Science, `uv`, DVC y Spec Kit) y los contratos
expresados como pruebas. Tu equipo completa los `TODO`, escribe la
especificación y lleva el servicio hasta `HTTP 200`.

> La solución completa está en [`../../saber11-ml-service/`](../../saber11-ml-service/).
> Úsala solo como plan B o para comparar después de intentarlo.

## Qué ya está resuelto

| Pieza | Estado |
|---|---|
| Estructura Cookiecutter DS | ✅ |
| `pyproject.toml`, `uv.lock`, `.python-version` | ✅ |
| `dvc.yaml` y `params.yaml` declarados | ✅ (ejecuta `uv run dvc init`) |
| Spec Kit inicializado (`.specify/`, `.opencode/`) | ✅ |
| `config.py` con features y rutas | ✅ |
| `schemas.py` (contrato Pydantic) | ✅ |
| Carga del modelo (`api/model.py`) | ✅ |
| Dockerfile y `compose.yaml` | ✅ |
| Pruebas de contrato | ✅ (fallan hasta implementar) |
| Ingesta (`dataset.py`) | ⬜ TODO |
| Features y target (`features.py`) | ⬜ TODO |
| Pipeline (`train.py`) | ⬜ TODO |
| Métricas (`evaluate.py`) | ⬜ TODO |
| Endpoints (`api/main.py`) | ⬜ TODO |
| Especificación (`specs/`) | ⬜ la escribe el equipo |

## Arranque rápido

Desde Ubuntu (WSL), en la raíz del taller:

```bash
mkdir -p equipos
cp -r starter/saber11-starter equipos/equipo-01
cd equipos/equipo-01
git init
uv sync
uv run dvc init
uv run pytest          # rojo a propósito: las pruebas describen el contrato
opencode
```

Dentro de OpenCode, un comando a la vez:

```text
/speckit.constitution ...
/speckit.specify ...
/speckit.plan ...
/speckit.tasks ...
```

Revisa los artefactos en `specs/` y luego implementa por fases. El paso a paso
completo, con prompts y checkpoints, está en
[`../../guia_estudiante.md`](../../guia_estudiante.md).

## Comandos que usarás

```bash
uv run pytest                     # contrato
uv run dvc repro                  # datos + modelo + métricas
uv run uvicorn saber11_ml_service.api.main:app --reload --port 8000
docker compose up --build         # dentro de WSL
curl -i http://localhost:8000/health
```

## Reglas

1. No uses los puntajes por área como entrada: es fuga de información.
2. No copies la solución completa antes de intentarlo; el aprendizaje está en
   el flujo y en revisar el código que genera la IA.
3. Un checkpoint solo se marca con evidencia: test verde, archivo o URL.
4. El modelo estima probabilidades; no decide sobre personas.
