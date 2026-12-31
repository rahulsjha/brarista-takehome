"""The web app:  uvicorn fitbot.app:app --reload"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .catalogue import Catalogue
from .config import WEB_DIR
from .llm import LLMClient, LLMError
from .pipeline import handle_message
from .store import ChatLog


SORRY = "Sorry, I'm having trouble right now. Please try again in a minute."


class ChatRequest(BaseModel):
    message: str
    history: list[str] | None = None  # what she said earlier in this chat, oldest first


def create_app(llm=None, catalogue: Catalogue | None = None, log: ChatLog | None = None) -> FastAPI:
    app = FastAPI(title="Fitbot")
    llm = llm or LLMClient()
    catalogue = catalogue or Catalogue()
    log = log or ChatLog()

    @app.post("/api/chat")
    def chat(request: ChatRequest):
        try:
            return handle_message(request.message, llm, catalogue, log, request.history)
        except LLMError as exc:
            return JSONResponse(status_code=502, content={"error": str(exc), "reply": SORRY, "size": None})

    @app.get("/")
    def index():
        return FileResponse(WEB_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
    return app


app = create_app()
