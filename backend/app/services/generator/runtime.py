import threading
import time

from app.core.config import settings
from app.schemas.generator import GeneratorState
from app.services.generator.synthetic import synthetic_transaction_factory
from app.services.transactions.store import transaction_store
from app.websocket.manager import dashboard_ws_manager


class GeneratorRuntime:
    def __init__(self) -> None:
        self._running = False
        self._interval_ms = settings.generator_default_interval_ms
        self._batch_size = settings.generator_default_batch_size
        self._generated_count = 0
        self._thread: threading.Thread | None = None

    def get_state(self) -> GeneratorState:
        return GeneratorState(
            is_running=self._running,
            interval_ms=self._interval_ms,
            batch_size=self._batch_size,
            generated_count=self._generated_count,
        )

    def start(self, interval_ms: int, batch_size: int) -> None:
        self._interval_ms = interval_ms
        self._batch_size = batch_size
        if self._running:
            self._publish_state()
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        self._publish_state()

    def stop(self) -> None:
        self._running = False
        self._publish_state()

    def _loop(self) -> None:
        while self._running:
            for _ in range(self._batch_size):
                transaction_store.insert(synthetic_transaction_factory.create())
                self._generated_count += 1
            self._publish_state()
            time.sleep(self._interval_ms / 1000)

    def _publish_state(self) -> None:
        dashboard_ws_manager.publish(
            {
                "type": "generator_state",
                "data": self.get_state().model_dump(),
            }
        )


generator_runtime = GeneratorRuntime()
