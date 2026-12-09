import logging
from collections.abc import Awaitable, Callable, Coroutine
from typing import Any, ParamSpec, TypeVar

from asynciolimiter import Limiter

Param = ParamSpec("Param")
RetType = TypeVar("RetType")


def job(
    *, period: float, logger: logging.Logger
) -> Callable[
    [Callable[Param, Awaitable[RetType]]], Callable[Param, Coroutine[Any, Any, None]]
]:

    def decorator(
        func: Callable[Param, Awaitable[RetType]],
    ) -> Callable[Param, Coroutine[Any, Any, None]]:

        async def wrapper(*args: Param.args, **kwargs: Param.kwargs) -> None:

            limiter = Limiter(1 / period)

            while True:
                await limiter.wait()
                logger.info("Starting job")

                try:
                    await func(*args, **kwargs)

                except Exception:
                    logger.exception("Job failed")

        return wrapper

    return decorator
