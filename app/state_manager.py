import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

STATE_FILE = (
    BASE_DIR
    / "state"
    / "state.json"
)


class StateManager:

    def load_state(self) -> dict:
        if not STATE_FILE.exists():
            return {}

        try:
            with open(
                STATE_FILE,
                "r",
                encoding="utf-8"
            ) as f:
                content = f.read().strip()

                if not content:
                    return {}

                return json.loads(content)

        except json.JSONDecodeError:
            return {}

    def save_state(
        self,
        state: dict
    ) -> None:

        STATE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                state,
                f,
                indent=4,
                ensure_ascii=False
            )

    def is_new_m15_candle(
        self,
        candle_time
    ) -> bool:

        state = self.load_state()

        last_time = state.get(
            "last_m15_candle_time"
        )

        current_time = str(
            candle_time
        )

        return current_time != last_time

    def update_last_m15_candle(
        self,
        candle_time
    ) -> None:

        state = self.load_state()

        state["last_m15_candle_time"] = str(
            candle_time
        )

        self.save_state(
            state
        )

    def save_active_trade(
        self,
        order: dict
    ) -> None:

        state = self.load_state()

        state["active_trade"] = {
            "symbol": order["symbol"],
            "action": order["action"],
            "entry": order["entry"],
            "stop_loss": order["stop_loss"],
            "tp1": order["tp1"],
            "tp2": order["tp2"],
            "tp3": order["tp3"],
            "volume": order["volume"],

            "tp1_reached": False,
            "tp2_reached": False,
            "tp3_reached": False
        }

        self.save_state(
            state
        )

    def get_active_trade(self) -> dict | None:

        state = self.load_state()

        return state.get(
            "active_trade"
        )

    def update_active_trade(
        self,
        trade: dict
    ) -> None:

        state = self.load_state()

        state["active_trade"] = trade

        self.save_state(
            state
        )

    def clear_active_trade(self) -> None:

        state = self.load_state()

        if "active_trade" in state:
            del state["active_trade"]

        self.save_state(
            state
        )