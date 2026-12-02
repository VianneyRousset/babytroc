# babycli/server.py
import sys
from os import environ
from typing import Annotated

from cyclopts import App, Parameter

from ._utils import console_ok, run_subprocess

server_app = App(
    name="server",
    help="Run the API server.",
)


@server_app.command(name="run")
def run(
    host: Annotated[
        str,
        Parameter(name="--host", help="Bind host."),
    ] = "0.0.0.0",  # noqa: S104
    port: Annotated[
        int,
        Parameter(name="--port", help="Bind port."),
    ] = 8080,
    workers: Annotated[
        int | None,
        Parameter(name="--workers", help="Number of worker processes."),
    ] = None,
    reload: Annotated[
        bool,
        Parameter(name="--reload", help="Enable auto-reload (dev only)."),
    ] = False,
    root_path: Annotated[
        str | None,
        Parameter(name="--root_path"),
    ] = None,
):
    """Run uvicorn server (runs migrations first)."""
    migrate_code = run_subprocess(["alembic", "upgrade", "head"])
    if migrate_code != 0:
        sys.exit(migrate_code)
    console_ok("Migrations applied")

    if root_path is None:
        root_path = environ.get("ROOT_PATH")

    cmd = [
        "uvicorn",
        "babytroc.main:application",
        f"--host={host}",
        f"--port={port}",
        f"--root-path={root_path}",
    ]
    if workers is not None:
        cmd.append(f"--workers={workers}")
    if reload:
        cmd.append("--reload")

    console_ok(f"Starting server on {host}:{port}")
    code = run_subprocess(cmd)
    sys.exit(code)
