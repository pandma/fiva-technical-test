"""
Define aquí tus modelos de datos.
Puedes usar clases normales de Python, dataclasses (recomendado para la prueba), Pydantic o simplemente diccionarios.
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime

# TODO: Define el modelo de Usuario
@dataclass
class User:
    id: int
    name: str
    email: str


# TODO: Define el modelo de Tarifa disponible en el mercado
@dataclass
class Tariff:
    id: int
    name: str
    price_per_kwh: float


# TODO: Define el modelo de Contrato actual
@dataclass
class Contract:
    id: int
    user_id: int
    tariff_id: int
    monthly_consumption_kwh: float


# TODO: Define el modelo de Alerta enviada (para llevar el historial)
@dataclass
class AlertHistory:
    id: int
    user_id: int
    recommended_tariff_id: int
    estimated_savings_monthly: float
    sent_at: datetime
