import pandas as pd


def add_indicators(df: pd.DataFrame, settings: dict) -> pd.DataFrame:
    df = df.copy()

    ema_fast_period = settings["ema"]["fast_period"]
    ema_slow_period = settings["ema"]["slow_period"]

    macd_fast = settings["macd"]["fast_period"]
    macd_slow = settings["macd"]["slow_period"]
    macd_signal = settings["macd"]["signal_period"]

    atr_period = settings["atr"]["period"]

    df["ema_fast"] = df["close"].ewm(
        span=ema_fast_period,
        adjust=False
    ).mean()

    df["ema_slow"] = df["close"].ewm(
        span=ema_slow_period,
        adjust=False
    ).mean()

    ema_macd_fast = df["close"].ewm(
        span=macd_fast,
        adjust=False
    ).mean()

    ema_macd_slow = df["close"].ewm(
        span=macd_slow,
        adjust=False
    ).mean()

    df["macd"] = ema_macd_fast - ema_macd_slow

    df["macd_signal"] = df["macd"].ewm(
        span=macd_signal,
        adjust=False
    ).mean()

    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["close"].shift()).abs()
    low_close = (df["low"] - df["close"].shift()).abs()

    true_range = pd.concat(
        [high_low, high_close, low_close],
        axis=1
    ).max(axis=1)

    df["atr"] = true_range.rolling(
        window=atr_period
    ).mean()

    df.dropna(inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df