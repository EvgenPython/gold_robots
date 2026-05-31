from datetime import datetime

import MetaTrader5 as mt5
import pandas as pd


TIMEFRAME_MAP = {
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4
}


class MarketData:

    def get_candles(
        self,
        symbol,
        timeframe,
        bars=300
    ):

        tf = TIMEFRAME_MAP[timeframe]

        rates = mt5.copy_rates_from_pos(
            symbol,
            tf,
            0,
            bars
        )

        if rates is None:
            raise Exception(
                f"Cannot load candles {symbol} {timeframe}"
            )

        df = pd.DataFrame(rates)

        if df.empty:
            raise Exception(
                "Received empty dataframe"
            )

        df["time"] = pd.to_datetime(
            df["time"],
            unit="s"
        )

        df.rename(
            columns={
                "tick_volume": "volume"
            },
            inplace=True
        )

        return df[
            [
                "time",
                "open",
                "high",
                "low",
                "close",
                "volume"
            ]
        ]

    def print_info(
        self,
        df,
        timeframe
    ):

        print("\n===================")
        print(f"{timeframe}")

        print(
            f"Bars: {len(df)}"
        )

        print(
            f"From: {df.iloc[0]['time']}"
        )

        print(
            f"To: {df.iloc[-1]['time']}"
        )

        print(
            "\nLast candle:"
        )

        print(
            df.tail(1)
        )

        print("===================")