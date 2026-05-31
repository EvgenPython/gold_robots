import MetaTrader5 as mt5


def calculate_tp(
    direction: str,
    entry_price: float,
    stop_loss: float,
    rr_multiplier: float,
) -> float:

    risk = abs(
        entry_price - stop_loss
    )

    if direction == "BUY":
        return entry_price + (
            risk * rr_multiplier
        )

    if direction == "SELL":
        return entry_price - (
            risk * rr_multiplier
        )

    raise ValueError(
        f"Unknown direction: {direction}"
    )


def calculate_position_size(
    balance: float,
    risk_percent: float,
    entry_price: float,
    stop_loss: float,
    symbol: str,
) -> float:

    risk_money = balance * (
        risk_percent / 100
    )

    stop_distance = abs(
        entry_price - stop_loss
    )

    if stop_distance <= 0:
        raise ValueError(
            "Invalid stop distance"
        )

    info = mt5.symbol_info(
        symbol
    )

    if info is None:
        raise Exception(
            f"Cannot load symbol {symbol}"
        )

    tick_size = info.trade_tick_size
    tick_value = info.trade_tick_value

    if tick_size == 0:
        raise Exception(
            "Tick size = 0"
        )

    value_per_price_unit = (
        tick_value / tick_size
    )

    volume = risk_money / (
        stop_distance * value_per_price_unit
    )

    volume = max(
        info.volume_min,
        volume
    )

    volume = min(
        info.volume_max,
        volume
    )

    step = info.volume_step

    volume = round(
        volume / step
    ) * step

    return round(
        volume,
        2
    )