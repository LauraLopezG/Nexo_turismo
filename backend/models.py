from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field, model_validator, field_validator

class TripRequest(BaseModel):
    destination: str = Field(default="", max_length=140)
    interests: list[str] = Field(default_factory=list, max_length=5)
    budget_cop: int | None = Field(default=None, ge=0, le=20_000_000)
    hours_available: float | None = Field(default=None, gt=0, le=16)
    starting_point: str = Field(default="", max_length=160)
    description: str = Field(default="", max_length=2500)
    origin_lat: float | None = None
    origin_lon: float | None = None

    @field_validator("interests")
    @classmethod
    def clean_interests(cls, value):
        cleaned = list(dict.fromkeys(item.strip() for item in value if item.strip()))
        if len(cleaned) > 5:
            raise ValueError("Selecciona hasta cinco intereses")
        return cleaned

    @model_validator(mode="after")
    def paired_coordinates(self):
        if (self.origin_lat is None) != (self.origin_lon is None):
            raise ValueError("Debes enviar latitud y longitud juntas")
        if self.origin_lat is not None and not (-90 <= self.origin_lat <= 90 and -180 <= self.origin_lon <= 180):
            raise ValueError("Coordenadas de origen inválidas")
        return self

class AgentDecision(BaseModel):
    normalized_destination: str
    interests: list[str]
    needs_clarification: bool
    clarifying_question: str
    tools: list[Literal["knowledge", "geocode", "places", "route"]]
    reason: str

class CuratorDecision(BaseModel):
    ordered_place_ids: list[str]
    summary: str
    budget_note: str
    uncertainties: list[str]

class MessageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)

class ConfirmRequest(BaseModel):
    confirm: bool
    note: str = Field(default="", max_length=300)
