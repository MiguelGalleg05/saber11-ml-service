"""Contratos de entrada y salida de la API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EXAMPLE_PROFILE = {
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
    "fami_tieneinternet": "Si",
}


class StudentProfile(BaseModel):
    """Contexto académico y socioeconómico usado por el modelo.

    El modelo estima una probabilidad; no emite una decisión sobre una persona.
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"example": EXAMPLE_PROFILE},
    )

    cole_area_ubicacion: str = Field(..., description="URBANO o RURAL")
    cole_calendario: str = Field(..., description="A, B u OTRO")
    cole_caracter: str = Field(..., description="Carácter del colegio")
    cole_jornada: str = Field(..., description="Jornada escolar")
    cole_naturaleza: str = Field(..., description="OFICIAL o NO OFICIAL")
    estu_genero: str = Field(..., description="F o M")
    fami_educacionmadre: str = Field(..., description="Máximo nivel educativo de la madre")
    fami_educacionpadre: str = Field(..., description="Máximo nivel educativo del padre")
    fami_estratovivienda: str = Field(..., description="Estrato, por ejemplo 'Estrato 2'")
    fami_personashogar: str = Field(..., description="Personas en el hogar, por ejemplo '3 a 4'")
    fami_tienecomputador: Literal["Si", "No"] = Field(..., description="¿Tiene computador?")
    fami_tieneinternet: Literal["Si", "No"] = Field(..., description="¿Tiene internet?")


class PredictionResponse(BaseModel):
    prediction: int = Field(..., description="1 = probabilidad alta; 0 = probabilidad baja")
    label: Literal["alto", "no_alto"]
    probability: float = Field(..., ge=0, le=1)
    decision_threshold: float
    score_reference: float = Field(..., description="Puntaje de referencia usado como meta")
    model_version: str
    disclaimer: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    model_loaded: bool
    model_version: str
    uptime_seconds: float
