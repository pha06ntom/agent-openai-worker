import os
import time
from typing import Optional
import requests
from dotenv import load_dotenv

from .chatgpt_client import ChatGPTClient
from .history import load_messages, append_message

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def bot_get_next() -> Optional[dict]:
    try:
        r = requests.get(f"{API_BASE_URL}/api/bot/tasks/next", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def bot_submit(task_id: int, answer: str):
    payload = {"answer_text": answer, "conversation_url": None}
    r = requests.post(
        f"{API_BASE_URL}/api/bot/tasks/{task_id}/result",
        json=payload,
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def main():
    client = ChatGPTClient(model=MODEL)
    print(f"[worker-chatgpt] started. API={API_BASE_URL} model={MODEL}")

    while True:
        task = bot_get_next()
        if not task:
            time.sleep(2)
            continue

        task_id = task["id"]
        conversation_id = task["conversation_id"]
        text = task["text"]

        print(f"[worker-chatgpt] task={task_id} conversation={conversation_id}")

        try:
            history = load_messages(conversation_id)

            history.append({"role": "user", "content": text})
            append_message(conversation_id, "user", text)

            answer = client.chat(history)

            append_message(conversation_id, "assistant", answer)

            bot_submit(task_id, answer)
            print(f"[worker-chatgpt] done task={task_id}")
        except Exception as e:
            print(f"[worker-chatgpt] ERROR task={task_id}: {e}")
            time.sleep(2)


if __name__ == "__main__":
    main()