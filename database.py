"""
Capa de persistencia mínima o mock de estado.
Para esta prueba de 30 minutos, puedes usar variables globales en memoria 
(listas / diccionarios) o SQLite.

Si decides usar SQLite en lugar de listas, aquí tienes un boilerplate rápido.
"""
import sqlite3

class Database:
    def __init__(self, db_name=":memory:"):
        """Por defecto usamos SQLite en memoria para no requerir instalación extra."""
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        
    def setup_tables(self):
        """
        TODO: Crea aquí las tablas necesarias si decides usar SQLite.
        Ejemplo:
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT
            )
        ''')
        self.conn.commit()
        """
        pass

    def close(self):
        self.conn.close()

# Instancia simple que se puede importar en otros archivos
db = Database()
