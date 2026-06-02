import math
import MetaTrader5 as mt5


def calculate_tp(
    direction: str,
    entry_price: float,
    stop_loss: float,
    rr_multiplier: float,
) -> float:

    risk = abs(entry_price - stop_loss)

    if direction == "BUY":
        return round(
            entry_price + risk * rr_multiplier,
            2
        )

    if direction == "SELL":
        return round(
            entry_price - risk * rr_multiplier,
            2
        )

    raise ValueError(f"Unknown direction: {direction}")


def calculate_position_size(
    balance: float,
    risk_percent: float,
    entry_price: float,
    stop_loss: float,
    symbol: str,
) -> float:

    if risk_percent > 0.5:
        raise ValueError(
            "Risk percent cannot be greater than 0.5%"
        )

    risk_money = balance * (risk_percent / 100)

    stop_distance = abs(entry_price - stop_loss)

    if stop_distance <= 0:
        raise ValueError("Invalid stop distance")

    info = mt5.symbol_info(symbol)

    if info is None:
        raise Exception(f"Cannot load symbol {symbol}")

    tick_size = info.trade_tick_size
    tick_value = info.trade_tick_value

    if tick_size <= 0:
        raise Exception("Tick size <= 0")

    if tick_value <= 0:
        raise Exception("Tick value <= 0")

    value_per_price_unit = tick_value / tick_size

    raw_volume = risk_money / (
        stop_distance * value_per_price_unit
    )

    step = info.volume_step
    min_volume = info.volume_min
    max_volume = info.volume_max

    if step <= 0:
        raise Exception("Volume step <= 0")

    volume = math.floor(raw_volume / step) * step
    volume = round(volume, 2)

    if volume < min_volume:
        raise ValueError(
            f"Calculated volume {volume} is lower than broker minimum {min_volume}. "
            f"Trade skipped to keep risk <= {risk_percent}%"
        )

    if volume > max_volume:
        volume = max_volume

    return round(volume, 2)