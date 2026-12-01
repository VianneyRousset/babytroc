from dataclasses import dataclass
from typing import Any

import pytest
from fastapi_mail import FastMail

from babytroc.infrastructure.config import Config
from babytroc.infrastructure.events import _handlers, emit, on
from babytroc.infrastructure.tasks import BackgroundTaskManager


@dataclass(frozen=True)
class _UnhandledEvent:
    pass


@pytest.fixture(autouse=True)
def _isolate_test_event_handlers():
    """Save and restore the global handler registry around each test.

    Tests in this file register handlers for `_TestEvent` / `_UnhandledEvent`.
    `_handlers` is the application-wide registry populated at import time by
    every `@on(...)` in `babytroc.domains.*.handlers`; clearing it leaks
    across xdist worker boundaries (loadfile dist) and silently disables
    handlers like `award_stars_on_item_created` for any test running on the
    same worker afterwards.
    """
    snapshot = {k: list(v) for k, v in _handlers.items()}
    try:
        yield
    finally:
        _handlers.clear()
        for k, v in snapshot.items():
            _handlers[k] = v


async def test_emit_calls_registered_handler() -> None:
    results = []

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent)
    async def handler(db, event):
        results.append(event.value)

    await emit(None, _TestEvent(value=42))
    assert results == [42]


async def test_emit_with_no_handlers_does_nothing() -> None:
    await emit(None, _UnhandledEvent())


@pytest.mark.usefixtures("app")
async def test_emit_with_dependency_injection() -> None:

    args: dict[str, Any] = {}

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent)
    async def handler(
        db,
        event,
        config: Config,
        email_client: FastMail,
        background_task_manager: BackgroundTaskManager,
    ):
        args["config"] = config
        args["email_client"] = email_client
        args["background_task_manager"] = background_task_manager

    await emit(None, _TestEvent(value=42))
    assert isinstance(args["config"], Config)
    assert isinstance(args["email_client"], FastMail)
    assert isinstance(args["background_task_manager"], BackgroundTaskManager)


async def test_multiple_handlers_run_in_order() -> None:
    results = []

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent)
    async def first(db, event):
        results.append("first")

    @on(_TestEvent)
    async def second(db, event):
        results.append("second")

    await emit(None, _TestEvent(value=1))
    assert results == ["first", "second"]


async def test_critical_handler_propagates_exception() -> None:

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent, critical=True)
    async def failing(db, event):
        msg = "boom"
        raise RuntimeError(msg)

    with pytest.raises(RuntimeError, match="boom"):
        await emit(None, _TestEvent(value=1))


async def test_non_critical_handler_swallows_exception(caplog) -> None:
    results = []

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent, critical=False)
    async def failing(db, event):
        msg = "non-critical failure"
        raise RuntimeError(msg)

    @on(_TestEvent)
    async def after(db, event):
        results.append("ran")

    await emit(None, _TestEvent(value=1))
    assert results == ["ran"]
    assert "non-critical failure" in caplog.text


async def test_handler_receives_db_session() -> None:
    received_db = []

    @dataclass(frozen=True)
    class _TestEvent:
        value: int

    @on(_TestEvent)
    async def handler(db, event):
        received_db.append(db)

    sentinel = object()
    await emit(sentinel, _TestEvent(value=1))
    assert received_db == [sentinel]
