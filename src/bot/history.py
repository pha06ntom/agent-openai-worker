from typing import List, Dict
from src.api.db import get_conn, utcnow


def load_messages(conversation_id: int) -> List[Dict[str, str]]:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT role, text
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        )
        rows = cur.fetchall()
    return [{"role": r["role"], "content": r["text"]} for r in rows]


def append_message(conversation_id: int, role: str, text: str) -> None:
    now = utcnow()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO messages (conversation_id, role, text, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (conversation_id, role, text, now),
        )
        conn.commit()