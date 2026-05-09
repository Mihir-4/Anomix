from fastapi import APIRouter

from app.api.routes import alerts, generator, live, model_info, review_history, reviews, transactions

api_router = APIRouter()
api_router.include_router(transactions.router, prefix="/transactions", tags=["transactions"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(generator.router, prefix="/generator", tags=["generator"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(review_history.router, prefix="/review-history", tags=["review-history"])
api_router.include_router(model_info.router, prefix="/model", tags=["model"])
api_router.include_router(live.router, prefix="/live", tags=["live"])
