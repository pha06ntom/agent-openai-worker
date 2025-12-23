# Agent API (OpenAI Chat Worker)

## 📌 Описание

Agent API — это сервис, который принимает запросы пользователей (POST), записывает их в очередь, а фоновый worker обрабатывает запросы через OpenAI API и сохраняет результат в БД (SQLite).  
Система поддерживает **сохранение истории чатов**, поэтому можно продолжать диалог, передавая `conversation_id`.

Архитектура спроектирована так, что:
- API принимает запросы и отдаёт статусы (`pending`, `in_progress`, `done`)
- Worker обрабатывает задачи в фоне
- История диалогов хранится в БД
- Масштабирование worker’ов горизонтальное
- Деплой: Docker (api + worker), Nginx на хосте (reverse proxy)

---

# 🚀 Возможности
- Асинхронная очередь задач
- OpenAI Chat
- Сохранение истории диалогов
- Простая интеграция
- Docker + Nginx
- Масштабируемые worker’ы

---

# 🧱 Архитектура

Client → API → SQLite DB ← Worker → OpenAI  
                    ↑  
                  Nginx  

---

# 📁 Структура проекта

```
/opt/agent
  ├── src/
  │   ├── api/
  │   ├── bot/
  ├── data/
  ├── requirements.txt
  ├── Dockerfile
  ├── docker-compose.yml
  └── .env
```

---

# ⚙️ Переменные окружения

```
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
API_BASE_URL=http://127.0.0.1:8000
```

---

# 🐋 Docker Compose

```
services:
  api:
    build: .
    command: python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
    env_file: .env
    volumes:
      - ./data:/app/data
    ports:
      - "127.0.0.1:8000:8000"
    restart: unless-stopped

  worker:
    build: .
    command: python -m src.bot.worker_chatgpt
    env_file: .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    depends_on:
      - api
```

---

# 🔥 Запуск

```
docker compose up -d --build
docker compose ps
```

Логи:
```
docker compose logs -f api
docker compose logs -f worker
```

---

# 🧪 Тестирование

## 1) Создать запрос

```
curl -X POST http://SERVER_IP/api/requests   -H "Content-Type: application/json"   -d '{
    "text": "Переведи на английский: Привет!",
    "file_urls": []
  }'
```

## 2) Проверить результат

```
curl http://SERVER_IP/api/requests/ID
```

## 3) Продолжить чат

```
curl -X POST http://SERVER_IP/api/requests   -H "Content-Type: application/json"   -d '{
    "conversation_id": 4,
    "text": "Сделай короче",
    "file_urls": []
  }'
```

---

# 📚 Устранение неполадок

### Ошибка зависимости `proxies`
В `requirements.txt` добавить:

```
httpx<0.28
```

Затем:
```
docker compose down
docker compose up -d --build
```

---

# ✔ Готово!