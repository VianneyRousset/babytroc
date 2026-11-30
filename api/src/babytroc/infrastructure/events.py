import functools
import inspect
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from fastapi_mail import FastMail

from .config import Config
from .tasks import BackgroundTaskManager

logger = logging.getLogger(__name__)

type EventHandler = Callable[[Any, Any], Awaitable[None]]


@dataclass
class _Registration:
    handler: EventHandler
    critical: bool


class UnintializedEventManagementError(RuntimeError):
    def __init__(self):
        super().__init__("Uninitialized event management.")


_handlers: dict[type, list[_Registration]] = defaultdict(list)
_background_task_manager = BackgroundTaskManager()


async def init_event_management(
    config: Config,
    email_client: FastMail,
):
    """Prepare the event management dependencies injection."""

    global _handlers

    injected_arguments = {
        "config": (Config, config),
        "email_client": (FastMail, email_client),
        "background_task_manager": (BackgroundTaskManager, _background_task_manager),
    }

    _handlers = {
        event_type: [
            _Registration(
                functools.partial(
                    reg.handler,
                    **{
                        p.name: injected_arguments[p.name][1]
                        for p in inspect.signature(reg.handler).parameters.values()
                        if p.name in injected_arguments
                        and p.kind != inspect.Parameter.POSITIONAL_ONLY
                        and p.annotation is injected_arguments[p.name][0]
                    },
                ),
                critical=reg.critical,
            )
            for reg in handlers
        ]
        for event_type, handlers in _handlers.items()
    }


async def shutdown_event_management():
    """Shutdown the event management."""

    await _background_task_manager.shutdown()


def on(event_type: type, *, critical: bool = True):
    """Register a handler for an event type."""

    def decorator(fn: EventHandler):
        _handlers[event_type].append(_Registration(handler=fn, critical=critical))
        return fn

    return decorator


async def emit(db: Any, event: object) -> None:
    """Dispatch event to all registered handlers.

    Critical handlers propagate exceptions (rolling back the transaction).
    Non-critical handlers log and swallow exceptions.
    """

    for reg in _handlers[type(event)]:
        if reg.critical:
            await reg.handler(db, event)
        else:
            try:
                await reg.handler(db, event)
            except Exception:
                logger.exception(
                    "Non-critical handler %s failed for %s",
                    reg.handler.__name__,
                    type(event).__name__,
                )
