"""Pruebas del contrato HTTP. Fallan hasta que implementes la API."""

from __future__ import annotations

from saber11_ml_service.api.schemas import EXAMPLE_PROFILE
from saber11_ml_service.config import FEATURE_COLUMNS


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True
    assert body["model_version"] == "test-1.0.0"


def test_predict(client):
    response = client.post("/predict", json=EXAMPLE_PROFILE)
    assert response.status_code == 200
    body = response.json()
    assert body["label"] in {"alto", "no_alto"}
    assert 0 <= body["probability"] <= 1
    assert body["model_version"] == "test-1.0.0"
    assert "educativos" in body["disclaimer"]


def test_predict_requires_all_fields(client):
    payload = {k: v for k, v in EXAMPLE_PROFILE.items() if k != "fami_tieneinternet"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_rejects_extra_fields(client):
    payload = {**EXAMPLE_PROFILE, "nombre_estudiante": "Ana"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_demo_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Saber 11" in response.text


def test_model_metadata(client):
    response = client.get("/model")
    assert response.status_code == 200
    body = response.json()
    assert body["features"] == FEATURE_COLUMNS
    assert body["score_reference"] == 300
