"""Limpieza, variables derivadas y partición train/test.  ← TODO del equipo.

La etapa de DVC `prepare` ejecuta `python -m saber11_ml_service.features`.

Contrato:
- `build_features(df)` devuelve el DataFrame con las columnas derivadas que
  consume el modelo (ver `config.NUMERIC_FEATURES`).
- `build_target(df, threshold)` devuelve una Serie 0/1 llamada `alto_desempeno`.
- `main()` ya está resuelto: limpia, divide 80/20 estratificado y guarda parquet.

Regla ética: NUNCA uses los puntajes por área (`punt_matematicas`,
`punt_lectura_critica`, etc.) como entrada. Ya son parte del resultado.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from saber11_ml_service.config import (
    FEATURE_COLUMNS,
    FIGURES_DIR,
    RAW_PATH,
    TARGET_COLUMN,
    TARGET_NAME,
    TEST_PATH,
    TRAIN_PATH,
    load_params,
)
from saber11_ml_service.plots import save_target_distribution

EDUCATION_LEVEL = {
    "Ninguno": 0,
    "Primaria incompleta": 1,
    "Primaria completa": 2,
    "Secundaria (Bachillerato) incompleta": 3,
    "Secundaria (Bachillerato) completa": 4,
    "Técnica o tecnológica incompleta": 5,
    "Técnica o tecnológica completa": 6,
    "Educación profesional incompleta": 6,
    "Educación profesional completa": 7,
    "Postgrado": 8,
}

HOUSEHOLD_SIZE = {
    "1 a 2": 1.5,
    "3 a 4": 3.5,
    "5 a 6": 5.5,
    "7 a 8": 7.5,
    "9 o más": 10.0,
}


def _clean_category(series: pd.Series) -> pd.Series:
    """Normaliza texto: nulos, vacíos y espacios se vuelven 'Sin dato'."""
    return (
        series.fillna("Sin dato")
        .astype(str)
        .str.strip()
        .replace({"": "Sin dato", "nan": "Sin dato", "None": "Sin dato"})
    )


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Deriva las variables numéricas que verá el modelo.

    Debes producir, como mínimo:
    - `estrato`: número 1–6, 0 para "Sin Estrato".
    - `educacion_madre_nivel` y `educacion_padre_nivel`: usa EDUCATION_LEVEL.
    - `personas_hogar`: usa HOUSEHOLD_SIZE.
    - `tiene_computador` y `tiene_internet`: 1 si la respuesta es "Si", 0 si no.

    Las columnas categóricas se limpian con `_clean_category` para que el
    OneHotEncoder reciba valores estables.
    """
    raise NotImplementedError("TODO: implementa build_features (ver docstring)")


def build_target(df: pd.DataFrame, threshold: float) -> pd.Series:
    """Convierte `punt_global` en 0/1 usando el umbral (por defecto 300)."""
    raise NotImplementedError("TODO: implementa build_target")


def main() -> None:
    params = load_params()
    prepare = params["prepare"]
    raw = pd.read_csv(RAW_PATH)
    featured = build_features(raw)
    featured[TARGET_NAME] = build_target(featured, float(prepare["threshold"]))
    featured[TARGET_COLUMN] = pd.to_numeric(featured[TARGET_COLUMN], errors="coerce")
    featured = featured.dropna(subset=[TARGET_COLUMN]).reset_index(drop=True)

    train, test = train_test_split(
        featured,
        test_size=float(prepare["test_size"]),
        random_state=int(prepare["random_state"]),
        stratify=featured[TARGET_NAME],
    )

    columns = [*FEATURE_COLUMNS, TARGET_NAME, TARGET_COLUMN]
    Path(TRAIN_PATH).parent.mkdir(parents=True, exist_ok=True)
    train[columns].to_parquet(TRAIN_PATH, index=False)
    test[columns].to_parquet(TEST_PATH, index=False)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    save_target_distribution(
        train[TARGET_NAME].value_counts().sort_index(),
        FIGURES_DIR / "target_distribution.svg",
    )
    print(
        f"OK prepare: train={len(train):,} test={len(test):,} "
        f"positivos_train={train[TARGET_NAME].mean():.1%}"
    )


if __name__ == "__main__":
    main()
