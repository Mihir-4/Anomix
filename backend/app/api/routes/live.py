from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.generator.runtime import generator_runtime
from app.services.transactions.store import transaction_store
from app.websocket.manager import dashboard_ws_manager

router = APIRouter()


@router.websocket("/dashboard")
async def dashboard_stream(websocket: WebSocket) -> None:
    await dashboard_ws_manager.connect(websocket)
    try:
        await websocket.send_json(
            {
                "type": "dashboard_snapshot",
                "data": transaction_store.get_live_snapshot(limit=50),
            }
        )
        await websocket.send_json(
            {
                "type": "generator_state",
                "data": generator_runtime.get_state().model_dump(),
            }
        )
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        dashboard_ws_manager.disconnect(websocket)
