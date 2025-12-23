import json
from fastapi import HTTPException

from .db import get_conn, utcnow
from .models import CreateRequest, RequestResponse, BotTask, BotResult


def create_request(payload: CreateRequest) -> RequestResponse:
    now = utcnow()
    with get_conn() as conn:
        cur = conn.cursor()

        if payload.conversation_id is None:
            cur.execute(
                """
                INSERT INTO conversations (external_url, created_at, updated_at)
                VALUES (?, ?, ?)
                """,
                (None, now, now),
            )
            conversation_id = cur.lastrowid
            conversation_url = None
        else:
            cur.execute(
                "SELECT id, external_url FROM conversations WHERE id = ?",
                (payload.conversation_id,),
            )
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="Conversation not found")
            conversation_id = row["id"]
            conversation_url = row["external_url"]

        cur.execute(
            """
            INSERT INTO tasks (
                conversation_id, text, file_urls, status, answer_text, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conversation_id,
                payload.text,
                json.dumps(payload.file_urls, ensure_ascii=False),
                "pending",
                None,
                now,
                now,
            ),
        )
        task_id = cur.lastrowid
        conn.commit()

    return RequestResponse(
        id=task_id,
        conversation_id=conversation_id,
        status="pending",
        answer_text=None,
        conversation_url=conversation_url,
    )


def get_request(task_id: int) -> RequestResponse:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT t.id, t.conversation_id, t.status, t.answer_text, c.external_url
            FROM tasks t
            JOIN conversations c ON c.id = t.conversation_id
            WHERE t.id = ?
            """,
            (task_id,),
        )
        row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Task not found")

    return RequestResponse(
        id=row["id"],
        conversation_id=row["conversation_id"],
        status=row["status"],
        answer_text=row["answer_text"],
        conversation_url=row["external_url"],
    )


def bot_get_next_task() -> BotTask | None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT t.id, t.conversation_id, t.text, t.file_urls, c.external_url
            FROM tasks t
            JOIN conversations c ON c.id = t.conversation_id
            WHERE t.status = 'pending'
            ORDER BY t.id ASC
            LIMIT 1
            """
        )
        row = cur.fetchone()
        if row is None:
            return None

        now = utcnow()
        cur.execute(
            "UPDATE tasks SET status = 'in_progress', updated_at = ? WHERE id = ?",
            (now, row["id"]),
        )
        conn.commit()

    file_urls = json.loads(row["file_urls"]) if row["file_urls"] else []
    return BotTask(
        id=row["id"],
        conversation_id=row["conversation_id"],
        text=row["text"],
        file_urls=file_urls,
        conversation_url=row["external_url"],
    )


def bot_submit_result(task_id: int, result: BotResult) -> RequestResponse:
    now = utcnow()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE tasks
            SET status = 'done',
                answer_text = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (result.answer_text, now, task_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

        if result.conversation_url is not None:
            cur.execute(
                """
                UPDATE conversations
                SET external_url = ?, updated_at = ?
                WHERE id = (SELECT conversation_id FROM tasks WHERE id = ?)
                """,
                (result.conversation_url, now, task_id),
            )

        conn.commit()

    return get_request(task_id)