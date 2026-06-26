"""
Punto de entrada: simula una ejecución diaria del cron.

Flujo: seed → seleccionar a quién estudiar hoy (eje 2) → estudiar y decidir
alerta (ejes "estudio" y anti-spam) para los seleccionados.
"""
import sys
from datetime import datetime, timedelta

from database import db
from models import User, Tariff, Contract, AlertHistory
from alert_engine import (
    ranked_candidates, select_users_for_study, process_user_alerts, STUDY_BUDGET,
)

NOW = datetime.now()


def days_ago(n):
    return NOW - timedelta(days=n)


def seed_data():
    """
    Datos de prueba que ejercitan todas las ramas (budget=3, 4 elegibles → recorta 1):
    - U1 gran consumidor, estudio viejo  → score alto, ahorra mucho   → ALERTA
    - U4 consumidor medio, mercado cambió → score medio, ahorra       → ALERTA
    - U2 pequeño consumidor              → estudiado, ahorro < 15€    → descartado por umbral
    - U5 elegible extra                  → fuera del top-N            → no se estudia (budget)
    - U3 alerta hace 10 días             → excluido en el pre-filtro  → no se estudia (anti-spam)
    """
    # Tarifas de mercado (T2 es la barata; T2/T3 actualizadas hace poco → cambio de mercado).
    db.insert_tariff(Tariff(1, "Estándar", 0.20, 0.12, updated_at=days_ago(60)))
    db.insert_tariff(Tariff(2, "Verde",    0.12, 0.08, updated_at=days_ago(5)))
    db.insert_tariff(Tariff(3, "Media",    0.16, 0.10, updated_at=days_ago(5)))

    # Usuarios.
    db.insert_user(User(1, "Ana",    "ana@x.com",    last_studied_at=days_ago(90)))
    db.insert_user(User(2, "Bea",    "bea@x.com",    last_studied_at=days_ago(90)))
    db.insert_user(User(3, "Carlos", "carlos@x.com", last_studied_at=days_ago(40)))
    db.insert_user(User(4, "Diana",  "diana@x.com",  last_studied_at=days_ago(20)))
    db.insert_user(User(5, "Elena",  "elena@x.com",  last_studied_at=days_ago(35)))

    # Contratos (tariff_id = tarifa actual del usuario).
    db.insert_contract(Contract(1, user_id=1, tariff_id=1, monthly_consumption_kwh=400, contracted_power_kw=6))
    db.insert_contract(Contract(2, user_id=2, tariff_id=3, monthly_consumption_kwh=80,  contracted_power_kw=3))
    db.insert_contract(Contract(3, user_id=3, tariff_id=1, monthly_consumption_kwh=350, contracted_power_kw=5))
    db.insert_contract(Contract(4, user_id=4, tariff_id=1, monthly_consumption_kwh=250, contracted_power_kw=5))
    db.insert_contract(Contract(5, user_id=5, tariff_id=3, monthly_consumption_kwh=150, contracted_power_kw=4))

    # Carlos recibió una alerta hace 10 días → debe quedar excluido del pre-filtro.
    db.insert_alert(AlertHistory(None, user_id=3, recommended_tariff_id=2,
                                 estimated_savings_monthly=30.0, sent_at=days_ago(10)))


def run():
    # La consola de Windows usa cp1252 por defecto y no codifica los emojis/flechas.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("Iniciando Prueba Técnica - Alerta Inteligente de Ahorro...\n")

    db.setup_tables()
    seed_data()

    # 1. Eje 2: ¿a quién estudiamos hoy? (pre-filtro + score + presupuesto)
    ranking = ranked_candidates(NOW)
    selected = select_users_for_study(budget=STUDY_BUDGET, now=NOW)

    print(f"Candidatos elegibles (pre-filtro pasado), ordenados por prioridad:")
    for score, uid in ranking:
        mark = "→ ESTUDIAR" if uid in selected else "  (fuera del budget)"
        print(f"  User {uid}: score={score:7.1f}  {mark}")
    print(f"\nPresupuesto del día: {STUDY_BUDGET} estudios. Seleccionados: {selected}\n")

    # 2. Estudio caro + decisión de alerta solo para los seleccionados.
    for uid in selected:
        print(f"--- Evaluando usuario {uid} ---")
        process_user_alerts(uid, now=NOW)


if __name__ == "__main__":
    run()
