import MetaTrader5 as mt5

from app.models import Signal


class Executor:

    def prepare_order(
        self,
        signal: Signal,
        volume: float,
        symbol: str,
    ):

        if signal.action.value == "WAIT":
            return None

        return {
            "symbol": symbol,
            "action": signal.action.value,
            "volume": volume,

            "entry": signal.entry_price,

            "stop_loss": signal.stop_loss,

            "tp1": signal.tp1,
            "tp2": signal.tp2,
            "tp3": signal.tp3,
        }

    def send_market_order(
        self,
        order,
        enabled=False,
    ):

        if not enabled:

            print(
                "\nLIVE TRADING DISABLED"
            )

            return None

        tick = mt5.symbol_info_tick(
            order["symbol"]
        )

        if tick is None:
            raise Exception(
                "Cannot get tick"
            )

        action = (
            mt5.ORDER_TYPE_BUY
            if order["action"] == "BUY"
            else mt5.ORDER_TYPE_SELL
        )

        price = (
            tick.ask
            if action == mt5.ORDER_TYPE_BUY
            else tick.bid
        )

        request = {
            "action": mt5.TRADE_ACTION_DEAL,

            "symbol": order["symbol"],

            "volume": order["volume"],

            "type": action,

            "price": price,

            "sl": order["stop_loss"],

            "deviation": 20,

            "magic": 777001,

            "comment": "python_live_bot",

            "type_time": mt5.ORDER_TIME_GTC,

            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        print(
            "\nSENDING ORDER..."
        )

        result = mt5.order_send(
            request
        )

        return result