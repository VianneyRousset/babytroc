import asyncio
import logging
from collections.abc import Coroutine

logger = logging.getLogger(__name__)


class BackgroundTaskManager:
    def __init__(self) -> None:
        self._tasks: set[asyncio.Task] = set()

    def add_task(
        self,
        coro: Coroutine,
        *,
        name: str | None = None,
    ) -> asyncio.Task:
        """Schedule a coroutine"""

        task = asyncio.create_task(self._run_safe(coro), name=name)
        self._tasks.add(task)

        task.add_done_callback(self._tasks.discard)

        return task

    async def _run_safe(self, coro: Coroutine):
        """Ensure task exceptions are retrieved."""
        try:
            return await coro
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Unhandled error in background task.")

    async def shutdown(self) -> None:
        """Wait for active tasks to finish on app shutdown."""

        if not self._tasks:
            return

        logger.info("Waiting for %d background tasks to finish...", len(self._tasks))

        try:
            await asyncio.wait(self._tasks)

        except asyncio.CancelledError:
            for task in self._tasks:
                task.cancel()

            await asyncio.gather(*self._tasks, return_exceptions=True)

            raise


def get_background_task_manager() -> BackgroundTaskManager:
    return _background_task_manager


_background_task_manager = BackgroundTaskManager()
