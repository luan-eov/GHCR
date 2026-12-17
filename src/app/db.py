from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone


def get_connection(db_path: str) -> sqlite3.Connection:
    """Abre uma conexão SQLite com rows acessíveis por nome de coluna."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str) -> None:
    """Cria o arquivo/banco (se necessário) e garante a tabela de itens."""
    parent = os.path.dirname(db_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def utc_now() -> str:
    """Retorna o horário atual em UTC no formato ISO-8601 com sufixo Z."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def row_to_item(row: sqlite3.Row) -> dict:
    """Converte uma linha do banco para o dict público da API."""
    return {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
