"""
Motor de evaluación de ahorros y reglas de producto.

Tres responsabilidades:
- Eje 2 (priorización): decidir a QUÉ usuarios lanzar el estudio caro hoy.
- Estudio caro: cruzar consumo contra el mercado y calcular el ahorro.
- Eje 3 (anti-spam): decidir si la alerta merece enviarse.

Idea de optimización:
    Lo caro NO son las lecturas a BD, sino el "estudio" (calculate_potential_savings).
    Por eso no optimizamos micro-queries: optimizamos CUÁNTOS estudios lanzamos.
    El eje 2 responde a las dos preguntas del README:
    - "¿a quién SÍ y a quién NO hoy?"  → pre-filtro barato + score + presupuesto (top-N).
    - "¿cada cuánto por perfil?"        → la urgencia crece con la antigüedad; como el
      score multiplica por el gasto, los grandes consumidores se reestudian con más
      frecuencia de forma emergente (sin cadencias fijas que mantener).
"""
from datetime import datetime, timedelta

from database import db
from models import AlertHistory

DAYS_PER_MONTH = 30
MIN_SAVINGS_EUR = 15.0      # umbral de ahorro mensual para notificar
ANTISPAM_DAYS = 30          # no más de 1 alerta por usuario en este periodo
STUDY_BUDGET = 3            # tope de estudios caros por ejecución del cron
TARGET_DAYS = 30            # cadencia objetivo (normaliza la antigüedad)
MARKET_WEIGHT = 1.0         # peso del flag de cambio de mercado en la urgencia

# Antigüedad asumida para usuarios nunca estudiados (prioridad máxima por tiempo).
NEVER_STUDIED_DAYS = 365


def monthly_cost(contract, tariff) -> float:
    """Factura mensual = término de energía + término de potencia."""
    energy = contract.monthly_consumption_kwh * tariff.price_per_kwh
    power = contract.contracted_power_kw * tariff.price_per_kw_day * DAYS_PER_MONTH
    return energy + power


# --- Eje 2: selección de usuarios para el estudio caro ---

def priority_score(user, contract, current_tariff, market_last_update, now) -> float:
    """
    Valor esperado de estudiar a este usuario hoy: impacto × urgencia.

    - impacto  = gasto mensual actual (cuanto más gasta, más € puede ahorrar → más vale
                 la pena gastar cómputo en él).
    - urgencia = probabilidad de que el resultado haya cambiado desde el último estudio:
                 sube con la ANTIGÜEDAD (cuanto más viejo, más puede haberse movido) y con
                 el CAMBIO DE MERCADO (si ninguna tarifa cambió, reestudiar aporta poco).

    Multiplicamos (no sumamos) porque ambos factores deben darse: un gran consumidor cuyo
    estudio es de ayer y el mercado no se movió no urge; un estudio viejo de quien casi no
    gasta, tampoco. Solo usa lecturas baratas; NO ejecuta el estudio caro.
    """
    spend = monthly_cost(contract, current_tariff)

    if user.last_studied_at is None:
        days_since = NEVER_STUDIED_DAYS
        market_changed = 1.0
    else:
        days_since = (now - user.last_studied_at).days
        market_changed = 1.0 if (
            market_last_update is not None and market_last_update > user.last_studied_at
        ) else 0.0

    staleness = days_since / TARGET_DAYS
    urgency = staleness + MARKET_WEIGHT * market_changed
    return spend * urgency


def ranked_candidates(now: datetime = None) -> list:
    """
    Pre-filtro barato + score, ordenado por prioridad desc.
    Devuelve [(score, user_id)]. No aplica todavía el presupuesto.
    """
    now = now or datetime.now()
    cutoff = now - timedelta(days=ANTISPAM_DAYS)

    # El pre-filtro anti-spam corre en SQL (no traemos usuarios que igual no podríamos
    # notificar). El score solo lee datos ya cargados/indexados, barato comparado con el
    # estudio. Esto hace una consulta por usuario (N+1); aceptable a esta escala. Si el
    # volumen creciera, se unen contratos y tarifas en la propia query de elegibles.
    market_last_update = db.market_last_update()
    candidates = []
    for user in db.eligible_user_rows(cutoff):
        contract = db.get_contract_for_user(user.id)
        if contract is None:
            continue
        current_tariff = db.get_tariff(contract.tariff_id)
        if current_tariff is None:
            continue
        score = priority_score(user, contract, current_tariff, market_last_update, now)
        candidates.append((score, user.id))

    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates


def select_users_for_study(budget: int = STUDY_BUDGET, now: datetime = None) -> list:
    """Aplica el presupuesto: top-N por score. Devuelve los ids a estudiar hoy."""
    return [user_id for _, user_id in ranked_candidates(now)[:budget]]


# --- Estudio caro ---

def calculate_potential_savings(user_id: int) -> dict:
    """
    EL ESTUDIO CARO. Aquí está el coste que el eje 2 intenta no malgastar: en real
    cruzaría consumo horario, histórico y tarifas complejas. Por eso solo se llama para
    los usuarios que el selector eligió, nunca para toda la base.

    Retorna la mejor tarifa y el ahorro mensual estimado, o None si no hay ahorro
    (None = "no merece la pena"; el umbral de 15€ es del eje 3, no de aquí).
    """
    contract = db.get_contract_for_user(user_id)
    if contract is None:
        return None
    current_tariff = db.get_tariff(contract.tariff_id)
    if current_tariff is None:
        return None

    market = db.get_market_tariffs(exclude_id=current_tariff.id)
    if not market:
        return None

    current_cost = monthly_cost(contract, current_tariff)
    best_tariff = min(market, key=lambda t: monthly_cost(contract, t))
    savings = current_cost - monthly_cost(contract, best_tariff)

    if savings <= 0:
        return None
    return {
        "recommended_tariff_id": best_tariff.id,
        "savings_monthly": round(savings, 2),
    }


# --- Eje 3: reglas de producto (anti-spam) ---

def should_send_alert(user_id: int, estimated_savings_monthly: float,
                      now: datetime = None) -> bool:
    """
    Puerta final autoritativa (eje 3): 1) ahorro >= 15€/mes. 2) sin alerta en 30 días.

    La regla de 30 días también vive en el pre-filtro del selector, pero a propósito:
    allí evita malgastar el estudio caro (optimización); aquí es la garantía real de que
    no spameamos, aunque alguien llame a esta función por otro camino.
    """
    if estimated_savings_monthly < MIN_SAVINGS_EUR:
        return False

    now = now or datetime.now()
    last_alert = db.last_alert_at(user_id)
    if last_alert is not None and (now - last_alert).days < ANTISPAM_DAYS:
        return False
    return True


# --- Flujo individual ---

def process_user_alerts(user_id: int, now: datetime = None):
    """Estudio → marca last_studied_at → reglas de producto → envío + registro."""
    now = now or datetime.now()
    savings_data = calculate_potential_savings(user_id)

    # El estudio se ejecutó: marca la fecha independientemente del resultado.
    db.set_last_studied_at(user_id, now)

    if not savings_data:
        print(f"Usuario {user_id}: Sin ahorro potencial.")
        return

    savings = savings_data["savings_monthly"]
    if should_send_alert(user_id, savings, now=now):
        print(f"✅ ¡Alerta enviada! User ID: {user_id} - Ahorro estimado: {savings}€/mes")
        db.insert_alert(AlertHistory(
            id=None,
            user_id=user_id,
            recommended_tariff_id=savings_data["recommended_tariff_id"],
            estimated_savings_monthly=savings,
            sent_at=now,
        ))
    else:
        print(f"❌ Alerta descartada para el User ID {user_id} por las reglas de anti-spam.")
