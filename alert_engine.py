"""
Motor principal de evaluación de ahorros y reglas de producto.
"""
from datetime import datetime

def calculate_potential_savings(user_id: int) -> dict:
    """
    Evalúa el consumo de un usuario contra las tarifas disponibles en el mercado.
    
    Retorna un diccionario con la mejor tarifa y el ahorro mensual estimado, 
    o None si no hay ahorro que merezca la pena calcularse.
    """
    # TODO: Implementar lógica de cálculo
    return {
        "recommended_tariff_id": 2, 
        "savings_monthly": 25.50
    }

def should_send_alert(user_id: int, estimated_savings_monthly: float) -> bool:
    """
    Lógica de producto: "No molestar al usuario".
    
    Reglas que queremos implementar:
    1. ¿El ahorro es significativo? (Por ejemplo: Mínimo 15€ al mes).
    2. ¿Le hemos avisado a este usuario recientemente? (Por ejemplo: Hace menos de 30 días).
    """
    # TODO: Implementar validaciones revisando el historial y el límite de ahorro
    return True

def process_user_alerts(user_id: int):
    """
    Flujo principal de ejecución para un usuario individual:
    1. Calcula el ahorro
    2. Verifica reglas de producto
    3. Simula el 'envío' de la alerta y guarda en el historial
    """
    savings_data = calculate_potential_savings(user_id)
    if not savings_data:
        print(f"Usuario {user_id}: Sin ahorro potencial.")
        return
        
    savings = savings_data.get('savings_monthly', 0)
    
    if should_send_alert(user_id, savings):
        print(f"✅ ¡Alerta enviada! User ID: {user_id} - Ahorro estimado: {savings}€/mes")
        # TODO: Registrar esta alerta en el AlertHistory o base de datos correspondiente
    else:
        print(f"❌ Alerta descartada para el User ID {user_id} por las reglas de anti-spam.")
