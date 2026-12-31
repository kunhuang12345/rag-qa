from fastapi.responses import Response
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    content: str = Field(min_length=1)


class ChatResponse(BaseModel):
    thread_id: str


class EventStreamResponse(Response):
    media_type: str = "text/event-stream"
