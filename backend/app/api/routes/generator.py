from fastapi import APIRouter

from app.schemas.generator import GeneratorControlRequest, GeneratorState
from app.services.generator.runtime import generator_runtime

router = APIRouter()


@router.get("/state", response_model=GeneratorState)
def get_generator_state() -> GeneratorState:
    return generator_runtime.get_state()


@router.post("/start", response_model=GeneratorState)
def start_generator(request: GeneratorControlRequest) -> GeneratorState:
    generator_runtime.start(interval_ms=request.interval_ms, batch_size=request.batch_size)
    return generator_runtime.get_state()


@router.post("/stop", response_model=GeneratorState)
def stop_generator() -> GeneratorState:
    generator_runtime.stop()
    return generator_runtime.get_state()
