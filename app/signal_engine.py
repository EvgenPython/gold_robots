import json
from pathlib import Path

from app.strategy import generate_signal
from app.indicators import add_indicators


BASE_DIR = Path(__file__).resolve().parent.parent

SETTINGS = (
    BASE_DIR
    / "config"
    / "strategy_settings.json"
)


class SignalEngine:

    def __init__(self):

        with open(
            SETTINGS,
            "r",
            encoding="utf-8"
        ) as f:
            self.cfg = json.load(f)

    def generate(
        self,
        h4,
        h1,
        m15
    ):

        h4 = add_indicators(
            h4,
            self.cfg
        )

        h1 = add_indicators(
            h1,
            self.cfg
        )

        m15 = add_indicators(
            m15,
            self.cfg
        )

        return generate_signal(
            h4=h4,
            h1=h1,
            m15=m15,
            settings=self.cfg
        )