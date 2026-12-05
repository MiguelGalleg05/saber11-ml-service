"""Evaluación del modelo sobre el conjunto de prueba.  ← TODO del equipo.

La etapa de DVC `evaluate` ejecuta `python -m saber11_ml_service.modeling.evaluate`.

Contrato:
- `compute_metrics(y_true, probabilities, decision_threshold)` devuelve un dict
  con ROC-AUC, accuracy, precision, recall, F1, Brier y matriz de confusión.
- `main()` ya está resuelto: carga el artefacto, calcula las métricas y escribe
  `reports/metrics.json` y `reports/metrics.md`.

Las métricas son la evidencia del checkpoint MODEL. No basta con que el código
corra: ROC-AUC debe superar 0,70 y la línea base (clase mayoritaria) debe quedar
documentada.
"""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from saber11_ml_service.config import (
    FEATURE_COLUMNS,
    METRICS_MD_PATH,
    METRICS_PATH,
    MODEL_PATH,
    TARGET_NAME,
    TEST_PATH,
    load_params,
)


def compute_metrics(
    y_true: pd.Series,
    probabilities: pd.Series | list[float],
    decision_threshold: float,
) -> dict:
    """Calcula las métricas del modelo."""
    proba = np.array(probabilities)
    y_pred = (proba >= decision_threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    positive_rate = float(pd.Series(y_true).mean())
    baseline = max(positive_rate, 1 - positive_rate)

    return {
        "roc_auc": round(float(roc_auc_score(y_true, proba)), 4),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred)), 4),
        "recall": round(float(recall_score(y_true, y_pred)), 4),
        "f1": round(float(f1_score(y_true, y_pred)), 4),
        "brier": round(float(brier_score_loss(y_true, proba)), 4),
        "baseline_accuracy": round(baseline, 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def main() -> None:
    params = load_params()
    artifact = joblib.load(MODEL_PATH)
    pipeline = artifact["pipeline"]
    test = pd.read_parquet(TEST_PATH)
    X = test[FEATURE_COLUMNS]
    y = test[TARGET_NAME]

    probabilities = pipeline.predict_proba(X)[:, 1]
    calculated = compute_metrics(y, probabilities, float(artifact["decision_threshold"]))

    metrics = {
        "model_version": artifact["version"],
        "trained_at": artifact["trained_at"],
        "n_train": int(artifact["training_rows"]),
        "n_test": len(test),
        "positive_rate": round(float(y.mean()), 4),
        "threshold_score": float(params["prepare"]["threshold"]),
        "decision_threshold": float(artifact["decision_threshold"]),
        **calculated,
    }

    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    matrix = metrics["confusion_matrix"]
    markdown = f"""# Métricas del modelo

| Métrica | Valor |
|---|---:|
| ROC-AUC | {metrics["roc_auc"]:.4f} |
| Exactitud (accuracy) | {metrics["accuracy"]:.4f} |
| Precisión | {metrics["precision"]:.4f} |
| Recall | {metrics["recall"]:.4f} |
| F1 | {metrics["f1"]:.4f} |
| Brier score | {metrics["brier"]:.4f} |
| Línea base (clase mayoritaria) | {metrics["baseline_accuracy"]:.4f} |

- Filas de entrenamiento: {metrics["n_train"]:,}
- Filas de prueba: {metrics["n_test"]:,}
- Tasa de positivos (≥ {metrics["threshold_score"]:.0f} puntos): {metrics["positive_rate"]:.1%}
- Matriz de confusión: TN={matrix["tn"]}, FP={matrix["fp"]}, FN={matrix["fn"]}, TP={matrix["tp"]}
- Versión del modelo: {metrics["model_version"]} ({metrics["trained_at"]})
"""
    METRICS_MD_PATH.write_text(markdown, encoding="utf-8")
    print(f"OK evaluate: ROC-AUC={metrics['roc_auc']:.4f} accuracy={metrics['accuracy']:.4f}")


if __name__ == "__main__":
    main()
