from pydantic import BaseModel, Field


class GeneratorControlRequest(BaseModel):
    interval_ms: int = Field(default=1000, ge=200, le=10000)
    batch_size: int = Field(default=1, ge=1, le=25)


class GeneratorState(BaseModel):
    is_running: bool
    interval_ms: int
    batch_size: int
    generated_count: int
