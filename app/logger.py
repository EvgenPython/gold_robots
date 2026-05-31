from pathlib import Path
import csv
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_FILE = (
    BASE_DIR
    / "logs"
    / "trades.csv"
)


class TradeLogger:

    HEADER = [
        "time",

        "symbol",

        "action",

        "entry",

        "sl",

        "tp1",
        "tp2",
        "tp3",

        "volume",

        "score",

        "status"
    ]

    def __init__(self):

        LOG_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not LOG_FILE.exists():

            with open(
                LOG_FILE,
                "w",
                newline="",
                encoding="utf-8"
            ) as f:

                writer = csv.writer(
                    f
                )

                writer.writerow(
                    self.HEADER
                )

    def write(
        self,
        symbol,
        signal,
        volume,
        status,
    ):

        with open(
            LOG_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as f:

            writer = csv.writer(
                f
            )

            writer.writerow([
                datetime.now(),

                symbol,

                signal.action.value,

                signal.entry_price,

                signal.stop_loss,

                signal.tp1,
                signal.tp2,
                signal.tp3,

                volume,

                signal.score,

                status
            ])