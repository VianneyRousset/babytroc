import functools
import inspect
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Concatenate, TypeVar

from fastapi_mail import FastMail
from sqlalchemy.ext.asyncio import AsyncSession

from .config import Config
from .tasks import BackgroundTaskManager

logger = logging.getLogger(__name__)
T1 = TypeVar("T1")
T2 = TypeVar("T2")

type EventHandler = Callable[[Any, Any], Awaitable[None]]


@dataclass
class _Registration:
    handler: EventHandler
    critical: bool


class UnintializedEventManagementError(RuntimeError):
    def __init__(self):
        super().__init__("Uninitialized event management.")


class DependencyInjector:
    def __init__(self, ressources: dict[str, Any] | None = None):
        self._ressources: dict[str, Any] = ressources or {}

    def register(self, **kwargs):
        self._ressources = self._ressources | kwargs

    def inject(
        self,
        fun: Callable[Concatenate[AsyncSession, T1, ...], T2],
    ) -> Callable[[AsyncSession, T1], T2]:

        return functools.update_wrapper(
            functools.partial(
                fun,
                **{
                    p.name: self._ressources[p.name]
                    for p in inspect.signature(fun).parameters.values()
                    if p.name in self._ressources
                    and p.kind != inspect.Parameter.POSITIONAL_ONLY
                    and isinstance(self._ressources[p.name], p.annotation)
                },
            ),
            fun,
        )


_handlers: dict[type, list[_Registration]] = defaultdict(list)
_background_task_manager = BackgroundTaskManager()
_dependency_injector = DependencyInjector()


async def init_event_management(
    config: Config,
    email_client: FastMail,
):
    """Prepare the event management dependencies injection."""

    _dependency_injector.register(
        config=config,
        email_client=email_client,
        background_task_manager=_background_task_manager,
    )

    global _handlers

    _handlers = defaultdict(
        list,
        {
            event_type: [
                _Registration(
                    _dependency_injector.inject(reg.handler),
                    critical=reg.critical,
                )
                for reg in registrations
            ]
            for event_type, registrations in _handlers.items()
        },
    )


async def shutdown_event_management():
    """Shutdown the event management."""

    await _background_task_manager.shutdown()


def on(event_type: type, *, critical: bool = True):
    """Register a handler for an event type."""

    def decorator(fn: EventHandler):
        _handlers[event_type].append(
            _Registration(
                handler=_dependency_injector.inject(fn),
                critical=critical,
            )
        )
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
