FROM python:3.12-slim

WORKDIR /app

# системные зависимости
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

# папка под SQLite / данные
RUN mkdir -p /app/data

ENV PYTHONUNBUFFERED=1