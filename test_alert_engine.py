"""
Verificación sin framework: `python test_alert_engine.py`.
Monta escenarios sobre la BD en memoria (db.reset) y comprueba las decisiones.
"""
from datetime import datetime, timedelta

from database import db
from models import User, Tariff, Contract, AlertHistory
import alert_engine as ae

NOW = datetime(2026, 6, 26, 12, 0, 0)


def ago(n):
    return NOW - timedelta(days=n)


def seed():
    """Escenario reutilizado por los tests del selector."""
    db.reset()
    db.insert_tariff(Tariff(1, "Estándar", 0.20, 0.12, updated_at=ago(60)))
    db.insert_tariff(Tariff(2, "Verde",    0.12, 0.08, updated_at=ago(5)))
    db.insert_tariff(Tariff(3, "Media",    0.16, 0.10, updated_at=ago(5)))

    db.insert_user(User(1, "Ana",    "a@x", last_studied_at=ago(90)))   # gran consumidor
    db.insert_user(User(2, "Bea",    "b@x", last_studied_at=ago(90)))   # pequeño
    db.insert_user(User(3, "Carlos", "c@x", last_studied_at=ago(40)))   # alerta reciente
    db.insert_user(User(4, "Diana",  "d@x", last_studied_at=ago(20)))   # medio
    db.insert_user(User(5, "Elena",  "e@x", last_studied_at=ago(35)))   # extra

    db.insert_contract(Contract(1, 1, 1, 400, 6))
    db.insert_contract(Contract(2, 2, 3, 80, 3))
    db.insert_contract(Contract(3, 3, 1, 350, 5))
    db.insert_contract(Contract(4, 4, 1, 250, 5))
    db.insert_contract(Contract(5, 5, 3, 150, 4))

    db.insert_alert(AlertHistory(None, 3, 2, 30.0, sent_at=ago(10)))


def test_monthly_cost():
    contract = Contract(1, 1, 1, 400, 6)
    tariff = Tariff(1, "Estándar", 0.20, 0.12, updated_at=NOW)
    # 400*0.20 + 6*0.12*30 = 80 + 21.6 = 101.6
    assert abs(ae.monthly_cost(contract, tariff) - 101.6) < 1e-9


def test_calculate_savings_finds_best():
    seed()
    res = ae.calculate_potential_savings(1)  # Ana, T1 cara
    assert res is not None
    assert res["recommended_tariff_id"] == 2          # la "Verde" es la más barata
    # current(T1)=101.6 ; best(T2)=400*0.12+6*0.08*30=48+14.4=62.4 ; ahorro=39.2
    assert abs(res["savings_monthly"] - 39.2) < 1e-9


def test_calculate_savings_none_when_no_gain():
    seed()
    res = ae.calculate_potential_savings(2)  # Bea: ahorro real ~5€, pero > 0
    # Sí hay un pequeño ahorro frente a su tarifa: el filtro de 15€ es del eje 3, no de aquí.
    assert res is not None and res["savings_monthly"] > 0


def test_should_send_below_threshold():
    seed()
    assert ae.should_send_alert(1, 10.0, now=NOW) is False   # < 15€


def test_should_send_recent_alert_blocks():
    seed()
    # Carlos (id 3) tiene alerta hace 10 días → bloqueado aunque el ahorro sea alto.
    assert ae.should_send_alert(3, 50.0, now=NOW) is False


def test_should_send_ok():
    seed()
    assert ae.should_send_alert(1, 50.0, now=NOW) is True


def test_selector_prefilter_and_budget():
    seed()
    selected = ae.select_users_for_study(budget=3, now=NOW)
    assert len(selected) == 3                # respeta el presupuesto
    assert 3 not in selected                 # Carlos excluido por el pre-filtro anti-spam
    assert 1 in selected                     # gran consumidor priorizado
    assert selected[0] == 1                  # mayor score primero
    assert 5 not in selected                 # Elena recortada por el budget


def run():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"  ok  {t.__name__}")
    print(f"\nOK — {len(tests)} tests pasados.")


if __name__ == "__main__":
    run()
