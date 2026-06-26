"""
Modelos de datos del sistema (eje 1).

Usamos dataclasses como capa de tipado sobre SQLite. Cada entidad sabe
reconstruirse desde una fila (`sqlite3.Row`) con `from_row`, parseando los
datetime que SQLite guarda como texto ISO.
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime


def _parse_dt(value) -> Optional[datetime]:
    """SQLite devuelve los datetime como texto ISO (o None)."""
    if value is None:
        return None
    return datetime.fromisoformat(value)


@dataclass
class User:
    id: int
    name: str
    email: str
    # None = nunca se le ha hecho un estudio = antigüedad máxima (prioridad alta).
    last_studied_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row) -> "User":
        return cls(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            last_studied_at=_parse_dt(row["last_studied_at"]),
        )


@dataclass
class Tariff:
    id: int
    name: str
    price_per_kwh: float       # término de energía (€/kWh)
    price_per_kw_day: float    # término de potencia (€/kW/día)
    updated_at: datetime       # última vez que cambió en el mercado

    @classmethod
    def from_row(cls, row) -> "Tariff":
        return cls(
            id=row["id"],
            name=row["name"],
            price_per_kwh=row["price_per_kwh"],
            price_per_kw_day=row["price_per_kw_day"],
            updated_at=_parse_dt(row["updated_at"]),
        )


@dataclass
class Contract:
    id: int
    user_id: int
    tariff_id: int
    monthly_consumption_kwh: float
    contracted_power_kw: float

    @classmethod
    def from_row(cls, row) -> "Contract":
        return cls(
            id=row["id"],
            user_id=row["user_id"],
            tariff_id=row["tariff_id"],
            monthly_consumption_kwh=row["monthly_consumption_kwh"],
            contracted_power_kw=row["contracted_power_kw"],
        )


# Sin from_row: solo escribimos alertas; nunca las leemos de vuelta como objeto.
@dataclass
class AlertHistory:
    id: int
    user_id: int
    recommended_tariff_id: int
    estimated_savings_monthly: float
    sent_at: datetime
