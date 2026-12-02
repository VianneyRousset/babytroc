from fastapi import APIRouter

from . import admins, moderators, reportings

router = APIRouter()

router.include_router(
    router=admins.router,
    prefix="/admins",
)

router.include_router(
    router=moderators.router,
    prefix="/moderators",
)

router.include_router(
    router=reportings.router,
    prefix="/reportings",
)
