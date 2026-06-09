from pydantic import BaseModel


class ResponseMeta(BaseModel):
    duration_ms: int
