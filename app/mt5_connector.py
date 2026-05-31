import MetaTrader5 as mt5
from pathlib import Path


class MT5Connector:
    def __init__(
        self,
        terminal_path=None,
        login=None,
        password=None,
        server=None
    ):
        self.terminal_path = terminal_path
        self.login = login
        self.password = password
        self.server = server

    def connect(self):

        if self.terminal_path:
            success = mt5.initialize(
                path=self.terminal_path,
                login=self.login,
                password=self.password,
                server=self.server
            )
        else:
            success = mt5.initialize()

        if not success:
            raise Exception(
                f"MT5 connection failed: {mt5.last_error()}"
            )

        terminal = mt5.terminal_info()

        if terminal is None:
            raise Exception("Cannot get terminal info")

        print("\n========== MT5 CONNECTED ==========")
        print(f"Company: {terminal.company}")
        print(f"Connected: {terminal.connected}")
        print(f"Trade allowed: {terminal.trade_allowed}")
        print("===================================\n")

        return True

    def ensure_symbol(self, symbol):

        if not mt5.symbol_select(symbol, True):
            raise Exception(
                f"Cannot enable symbol: {symbol}"
            )

        info = mt5.symbol_info(symbol)

        if info is None:
            raise Exception(
                f"Cannot get info for {symbol}"
            )

        print(f"Symbol loaded: {symbol}")
        print(f"Digits: {info.digits}")
        print(f"Point: {info.point}")

        return info

    def disconnect(self):
        mt5.shutdown()