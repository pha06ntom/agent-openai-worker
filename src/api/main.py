from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .models import CreateRequest, RequestResponse, BotTask, BotResult
from . import crud

app = FastAPI(title="Agent API (ChatGPT via OpenAI API)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


@app.post("/api/requests", response_model=RequestResponse)
def create_request(payload: CreateRequest):
    return crud.create_request(payload)


@app.get("/api/requests/{task_id}", response_model=RequestResponse)
def get_request(task_id: int):
    return crud.get_request(task_id)


@app.get("/api/bot/tasks/next", response_model=BotTask | None)
def bot_next():
    return crud.bot_get_next_task()


@app.post("/api/bot/tasks/{task_id}/result", response_model=RequestResponse)
def bot_result(task_id: int, payload: BotResult):
    return crud.bot_submit_result(task_id, payload)