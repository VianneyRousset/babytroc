from cyclopts import App

from .cache import cache_app
from .check import check_app
from .config import config_app
from .danger import danger_mode_app
from .db import db_app
from .lint import lint_app
from .logs import logs_app
from .server import server_app
from .setup import setup_app
from .stats import stats_app
from .test import test_app
from .user import user_app

app = App(
    name="babycli",
    help="Babytroc API operations CLI.",
)

app.command(cache_app)
app.command(check_app)
app.command(config_app)
app.command(danger_mode_app)
app.command(db_app)
app.command(lint_app)
app.command(logs_app)
app.command(server_app)
app.command(setup_app)
app.command(stats_app)
app.command(user_app)
app.command(test_app)


def main():
    app()
