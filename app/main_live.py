import json
from pathlib import Path

import MetaTrader5 as mt5

from app.mt5_connector import MT5Connector
from app.market_data import MarketData
from app.signal_engine import SignalEngine
from app.strategy import should_exit_trade
from app.indicators import add_indicators
from app.risk import calculate_position_size
from app.executor import Executor
from app.position_manager import PositionManager
from app.state_manager import StateManager
from app.logger import TradeLogger


BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG = (
    BASE_DIR
    / "config"
    / "mt5_settings.json"
)


def load_settings():

    with open(
        CONFIG,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


def main():

    cfg = load_settings()

    mt = MT5Connector()
    md = MarketData()
    engine = SignalEngine()
    executor = Executor()
    positions = PositionManager()
    state = StateManager()
    logger = TradeLogger()

    try:

        mt.connect()

        mt.ensure_symbol(
            cfg["symbol"]
        )

        active_trade = (
            state.get_active_trade()
        )

        if positions.has_open_position(
            cfg["symbol"]
        ):

            print(
                "\nOPEN POSITION FOUND"
            )

            if active_trade:

                status, trade = (
                    positions.manage_tp_ladder(
                        cfg["symbol"],
                        active_trade
                    )
                )

                state.update_active_trade(
                    trade
                )

                print(
                    status
                )

                active_trade = trade

                if active_trade.get(
                    "tp1_reached",
                    False
                ):

                    m15 = md.get_candles(
                        cfg["symbol"],
                        "M15"
                    )

                    m15 = add_indicators(
                        m15,
                        engine.cfg
                    )

                    exit_signal = should_exit_trade(
                        direction=active_trade["action"],
                        m15=m15,
                        candles_in_trade=999,
                        breakeven_active=True,
                    )

                    if exit_signal:

                        position = positions.get_open_position(
                            cfg["symbol"]
                        )

                        if position is not None:

                            result = executor.close_position(
                                position=position,
                                enabled=cfg["allow_live_trading"],
                                reason="EXIT_SIGNAL"
                            )

                            print(
                                "\nEXIT SIGNAL RESULT:"
                            )

                            print(
                                result
                            )

                            if (
                                result is not None
                                and result.retcode == mt5.TRADE_RETCODE_DONE
                            ):

                                state.clear_active_trade()

                                print(
                                    "\nPOSITION CLOSED BY EXIT SIGNAL → CLEAR STATE"
                                )

                        return

                return

            else:

                print(
                    "NO ACTIVE TRADE STATE"
                )

            return

        if active_trade:

            print(
                "\nPOSITION CLOSED → CLEAR STATE"
            )

            state.clear_active_trade()

        m15 = md.get_candles(
            cfg["symbol"],
            "M15"
        )

        last_candle = (
            m15.iloc[-1]["time"]
        )

        if not state.is_new_m15_candle(
            last_candle
        ):

            print(
                "\nM15 ALREADY PROCESSED"
            )

            return

        print(
            "\nNEW M15 CANDLE"
        )

        h4 = md.get_candles(
            cfg["symbol"],
            "H4"
        )

        h1 = md.get_candles(
            cfg["symbol"],
            "H1"
        )

        signal = engine.generate(
            h4,
            h1,
            m15
        )

        print(
            "\n========== SIGNAL =========="
        )

        print(
            signal
        )

        state.update_last_m15_candle(
            last_candle
        )

        if signal.action.value == "WAIT":
            return

        account = mt5.account_info()

        risk_percent = cfg.get(
            "risk_percent",
            0.5
        )

        lot = calculate_position_size(
            balance=account.balance,
            risk_percent=risk_percent,
            entry_price=signal.entry_price,
            stop_loss=signal.stop_loss,
            symbol=cfg["symbol"],
        )

        print(
            "\n========== RISK =========="
        )

        print(
            f"Balance: {account.balance}"
        )

        print(
            f"Risk percent: {risk_percent}%"
        )

        print(
            f"Lot: {lot}"
        )

        order = executor.prepare_order(
            signal,
            lot,
            cfg["symbol"]
        )

        print(
            "\n========== ORDER PREVIEW =========="
        )

        for k, v in order.items():

            print(
                f"{k}: {v}"
            )

        logger.write(
            symbol=cfg["symbol"],
            signal=signal,
            volume=lot,
            status="PREVIEW"
        )

        print(
            "\nLOG SAVED"
        )

        result = executor.send_market_order(
            order,
            cfg["allow_live_trading"]
        )

        if result:

            print(
                "\nORDER RESULT:"
            )

            print(
                result
            )

            if cfg["allow_live_trading"]:

                state.save_active_trade(
                    order
                )

    finally:

        mt.disconnect()


if __name__ == "__main__":
    main()