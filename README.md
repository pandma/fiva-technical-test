# Prueba Técnica: Alerta Inteligente de Ahorro

¡Hola! Bienvenido/a a la prueba técnica de Python. En esta sesión trabajaremos en el diseño e implementación de un sistema de **"Alerta Inteligente de Ahorro"**.

## 🎯 Objetivo

El propósito de este reto no es crear un producto completo y listo para producción, sino ver **cómo piensas**, cómo estructuras el código y cómo resuelves problemas cotidianos de producto y algoritmos.

Dado que es una prueba ágil de **~30 minutos**, queremos simplificar al máximo la infraestructura. **No necesitas instalar PostgreSQL, MySQL, Redis ni frameworks pesados (como Django o FastAPI).** Utilizaremos estructuras en memoria o SQLite (que ya viene incluido de serie en Python) para que puedas enfocarte en el código y puedas ejecutar esto fácilmente en Windows, Mac o Linux.

## ⚙️ Los 3 Ejes de la Prueba

Durante la prueba abordaremos las siguientes áreas clave:

### 1. Diseño de Datos (Data Modeling)

Necesitamos representar conceptos fundamentales del negocio eléctrico:

- **Usuario/Cliente:** Información básica del usuario.
- **Contrato/Consumo:** Histórico o media de lo que gasta el cliente actualmente y a qué precio.
- **Tarifa:** Ofertas disponibles en el mercado con sus respectivos precios.
- **Alerta:** Registro de las notificaciones que hemos enviado a los usuarios para llevar un control.

**Tarea:** Diseñar las entidades necesarias en `models.py` (puedes usar clases, dataclasses, diccionarios, o tablas de DB) para sostener el sistema.

### 2. Algoritmia y Rendimiento (Performance)

En nuestro negocio, realizamos **"estudios" energéticos** que comparan la tarifa actual del usuario con nuevas propuestas del mercado. A veces un usuario no ahorra hoy, pero como los precios del mercado cambian semanalmente, podría estar ahorrando dentro de un mes.

Sin embargo, realizar un "estudio" completo requiere de una **computación excesiva** (consultar el consumo horario, evaluar histórico, cruzar con tarifas complejas), por lo que recalcular los estudios de todos los usuarios habitualmente no es viable.

El objetivo de este reto es optimizar y automatizar el análisis de estudios antiguos de manera eficaz. Te pedimos que reflexiones e implementes una lógica para decidir de antemano de qué estudios tirar, respondiendo (en código o debate) a preguntas como:

- ¿Cada cuánto tiempo ejecutarías un estudio para cada usuario en base a su perfil?
- ¿Cómo discriminas de manera eficaz a qué usuarios priorizar (a cuáles SÍ y a cuáles NO hacerles el estudio hoy) antes de iniciar la computación pesada?

**Tarea:** Esboza o implementa en `alert_engine.py` la estructura o algoritmo para evaluar a qué conjunto de usuarios lanzarías el cálculo costoso de ahorro en un día de ejecución del cron.

### 3. Lógica de Producto (Anti-Spam / No molestar)

A los usuarios no les gusta recibir notificaciones irrelevantes o repetitivas. Queremos aportar valor real.
**Tarea:** Implementar reglas de validación en el negocio. Por ejemplo:

- Solo notificar si el ahorro estimado es superior a **15€ al mes**.
- No enviar más de una alerta de ahorro al mismo usuario en un periodo de **30 días**.

---

## 🚀 Estructura del Proyecto

Hemos preparado un _scaffolding_ (esqueleto) básico para que arranques rápido:

- `database.py`: Utilidad básica para conectar a una base de datos SQLite (opcional, puedes usar mocks en memoria).
- `models.py`: Donde modelarás tus estructuras de datos.
- `alert_engine.py`: Donde reside la lógica principal del motor de ahorros y las decisiones de producto.
- `main.py`: Punto de entrada principal para simular la ejecución.

## 🛠️ Instrucciones de inicio

1. Revisa `models.py` e implementa las propiedades mínimas que creas que necesitan las entidades.
2. Añade algunos datos de prueba en `main.py` -> `seed_data()`.
3. Ve a `alert_engine.py` e implementa las funciones de cálculo y reglas de "no molestar".
4. Ejecuta `python main.py` en tu terminal para probar que tu sistema toma las decisiones correctas.

¡Mucha suerte y disfruta programando!
