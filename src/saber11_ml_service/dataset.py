"""Ingesta reproducible del conjunto de datos.  ← TODO del equipo.

Fuente: Resultados únicos Saber 11, ICFES, datos.gov.co.
Documentación: https://www.datos.gov.co/d/kgxf-xxbe

Contrato que debes cumplir:
- `build_query(params)` devuelve los parámetros SoQL para el API de Socrata.
- `download_dataset(params)` devuelve un DataFrame con RAW_FEATURES + punt_global.
- `validate(df)` falla con un mensaje claro si faltan columnas o hay muy pocas filas.
- `main()` guarda el CSV en `RAW_PATH` y reporta cuántas filas descargó.

La etapa de DVC `ingest` ejecuta `python -m saber11_ml_service.dataset`.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from saber11_ml_service.config import RAW_PATH, load_params

RETRIES = 3
TIMEOUT_SECONDS = 90


def build_query(params: dict) -> dict[str, str]:
    """Construye la consulta SoQL.

    Pistas:
    - Selecciona solo las columnas de RAW_FEATURES y TARGET_COLUMN.
    - Filtra por `periodo` con el valor de params.yaml.
    - Ordena por `:id` y usa `$limit` para no traer todo el dataset.
    """
    raise NotImplementedError("TODO: implementa build_query (ver pistas en el docstring)")


def download_dataset(params: dict) -> pd.DataFrame:
    """Descarga el corte y devuelve un DataFrame.

    Pistas:
    - Usa `httpx.get(params["source"], params=build_query(params), timeout=...)`.
    - Reintenta hasta RETRIES veces con una espera creciente.
    - Si la respuesta no trae filas, lanza un error explicativo.
    - Puedes enviar `SOCRATA_APP_TOKEN` en la cabecera `X-App-Token` si existe.
    """
    raise NotImplementedError("TODO: implementa download_dataset con httpx")


def validate(df: pd.DataFrame) -> None:
    """Valida que el DataFrame tenga las columnas y el tamaño mínimos."""
    raise NotImplementedError("TODO: valida columnas faltantes y mínimo de filas")


def main() -> None:
    params = load_params()["ingest"]
    df = download_dataset(params)
    validate(df)
    output = Path(RAW_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False, encoding="utf-8")
    print(f"OK ingest: {len(df):,} filas -> {output}")


if __name__ == "__main__":
    main()
