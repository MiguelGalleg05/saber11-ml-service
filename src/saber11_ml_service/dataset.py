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

import os
import time

import httpx

from saber11_ml_service.config import RAW_FEATURES, RAW_PATH, TARGET_COLUMN, load_params

RETRIES = 3
TIMEOUT_SECONDS = 90


def build_query(params: dict) -> dict[str, str]:
    """Construye la consulta SoQL."""
    return {
        "$select": ",".join(RAW_FEATURES + [TARGET_COLUMN]),
        "$where": f"periodo='{params['periodo']}'",
        "$limit": str(params["limit"]),
        "$order": ":id",
    }


def download_dataset(params: dict) -> pd.DataFrame:
    """Descarga el corte y devuelve un DataFrame con reintentos."""
    headers = {}
    token = os.getenv("SOCRATA_APP_TOKEN")
    if token:
        headers["X-App-Token"] = token

    last_error: Exception | None = None
    for attempt in range(RETRIES):
        try:
            response = httpx.get(
                params["source"],
                params=build_query(params),
                headers=headers,
                timeout=TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            data = response.json()
            if not data:
                raise ValueError(
                    f"La API devolvió 0 filas para periodo={params['periodo']}. "
                    "Verifica el filtro o usa el CSV de respaldo."
                )
            return pd.DataFrame(data)
        except Exception as exc:
            last_error = exc
            if attempt < RETRIES - 1:
                time.sleep(2**attempt)

    raise RuntimeError(f"Falló después de {RETRIES} intentos: {last_error}") from last_error


def validate(df: pd.DataFrame) -> None:
    """Valida que el DataFrame tenga las columnas y el tamaño mínimos."""
    required = set(RAW_FEATURES + [TARGET_COLUMN])
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en los datos descargados: {missing}")
    min_rows = 1000
    if len(df) < min_rows:
        raise ValueError(f"Muy pocas filas: {len(df):,} < {min_rows:,}. Verifica el filtro de periodo.")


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
