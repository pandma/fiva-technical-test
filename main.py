"""
Punto de entrada de la prueba técnica.
"""
from alert_engine import process_user_alerts

def seed_data():
    """
    TODO: Insertar o inicializar aquí tus datos de prueba iniciales 
    (usuarios, contratos, tarifas disponibles, historial vacío).
    También puedes crear este archivo seed en tu database.py si usas SQLite.
    """
    pass

def run():
    print("Iniciando Prueba Técnica - Alerta Inteligente de Ahorro...\n")
    
    # 1. Llenamos datos falsos
    seed_data()
    
    # 2. Simulamos un cron/job que revisa varios usuarios
    test_user_ids = [1, 2, 3] 
    
    for uid in test_user_ids:
        print(f"--- Evaluando usuario {uid} ---")
        process_user_alerts(uid)

if __name__ == "__main__":
    run()
