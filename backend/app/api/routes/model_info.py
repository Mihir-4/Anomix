from fastapi import APIRouter, HTTPException

from app.schemas.model_info import ModelInfoResponse
from app.services.fraud.model_registry import fraud_model_registry

router = APIRouter()


@router.get("/current", response_model=ModelInfoResponse)
def get_current_model_info() -> ModelInfoResponse:
    artifacts = fraud_model_registry.load()
    if artifacts is None:
        raise HTTPException(status_code=404, detail="No trained model artifacts found")
    return ModelInfoResponse(**artifacts.metadata)
