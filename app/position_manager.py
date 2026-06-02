import MetaTrader5 as mt5


class PositionManager:

    def has_open_position(
        self,
        symbol: str,
    ) -> bool:

        positions = mt5.positions_get(
            symbol=symbol
        )

        if positions is None:
            return False

        return len(
            positions
        ) > 0

    def get_open_position(
        self,
        symbol: str,
    ):

        positions = mt5.positions_get(
            symbol=symbol
        )

        if positions is None or len(positions) == 0:
            return None

        return positions[0]

    def modify_stop_loss(
        self,
        position,
        new_sl: float,
    ):

        new_sl = round(
            new_sl,
            2
        )

        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": position.ticket,
            "symbol": position.symbol,
            "sl": new_sl,
            "tp": position.tp,
            "magic": 777001,
            "comment": "move_sl_python_bot",
        }

        result = mt5.order_send(
            request
        )

        return result

    def manage_tp_ladder(
        self,
        symbol: str,
        active_trade: dict,
    ):

        position = self.get_open_position(
            symbol
        )

        if position is None:
            return "NO_POSITION", active_trade

        tick = mt5.symbol_info_tick(
            symbol
        )

        if tick is None:
            return "NO_TICK", active_trade

        action = active_trade["action"]

        current_price = tick.bid

        entry = round(
            active_trade["entry"],
            2
        )

        tp1 = round(
            active_trade["tp1"],
            2
        )

        tp2 = round(
            active_trade["tp2"],
            2
        )

        tp3 = round(
            active_trade["tp3"],
            2
        )

        if action == "BUY":

            if (
                not active_trade["tp1_reached"]
                and current_price >= tp1
            ):
                result = self.modify_stop_loss(
                    position,
                    entry
                )

                active_trade["tp1_reached"] = True

                return f"TP1_REACHED_SL_TO_ENTRY {result}", active_trade

            if (
                active_trade["tp1_reached"]
                and not active_trade["tp2_reached"]
                and current_price >= tp2
            ):
                result = self.modify_stop_loss(
                    position,
                    tp1
                )

                active_trade["tp2_reached"] = True

                return f"TP2_REACHED_SL_TO_TP1 {result}", active_trade

            if (
                active_trade["tp2_reached"]
                and not active_trade["tp3_reached"]
                and current_price >= tp3
            ):
                result = self.modify_stop_loss(
                    position,
                    tp2
                )

                active_trade["tp3_reached"] = True

                return f"TP3_REACHED_SL_TO_TP2 {result}", active_trade

        if action == "SELL":

            if (
                not active_trade["tp1_reached"]
                and current_price <= tp1
            ):
                result = self.modify_stop_loss(
                    position,
                    entry
                )

                active_trade["tp1_reached"] = True

                return f"TP1_REACHED_SL_TO_ENTRY {result}", active_trade

            if (
                active_trade["tp1_reached"]
                and not active_trade["tp2_reached"]
                and current_price <= tp2
            ):
                result = self.modify_stop_loss(
                    position,
                    tp1
                )

                active_trade["tp2_reached"] = True

                return f"TP2_REACHED_SL_TO_TP1 {result}", active_trade

            if (
                active_trade["tp2_reached"]
                and not active_trade["tp3_reached"]
                and current_price <= tp3
            ):
                result = self.modify_stop_loss(
                    position,
                    tp2
                )

                active_trade["tp3_reached"] = True

                return f"TP3_REACHED_SL_TO_TP2 {result}", active_trade

        return "POSITION_HOLD", active_trade