# PlayMusic-API

API en Flask para buscar mensajes entre artistas guardados en MongoDB.

- Requisitos: Python 3.12 o superior, [uv](https://docs.astral.sh/uv/) y MongoDB en `localhost:27017`
- Instalar: `uv sync`
- Cargar los datos de prueba, desde `test_database`: `uv run python mongo_charge.py messages.json` y `uv run python mongo_charge.py users.json`
- La búsqueda de texto necesita un índice: `db.messages.createIndex({ message: "text" })`
- Ejecutar: `uv run python run.py`
- Pruebas: `uv run pytest` (sin MongoDB solo corre la de las páginas)
