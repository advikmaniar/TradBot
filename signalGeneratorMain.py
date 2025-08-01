import os
from datetime import datetime
import pandas as pd
import pandas_ta as ta
import requests
from strategies.strategy_engine import StrategyEngine
import config
import matplotlib.pyplot as plt
import mplfinance as mpf

# WATCHLIST = ["AMZN", "AAPL", "MSFT", "TSLA"]
WATCHLIST = ['AMZN']

class TradeAnalyzer:
    def __init__(self, symbol):
        self.symbol = symbol
        self.data_path = f"data/{symbol}_4h_last1000Days.csv"
        self.df = None
        self.signal = None

    def load_data(self):
        """
        Loads historical price data and initializes the strategy engine.
        """
        if not os.path.exists(self.data_path):
            print(f"{self.symbol}: CSV not found.")
            return False

        try:
            self.df = pd.read_csv(self.data_path, parse_dates=['timestamp'])
            self.engine = StrategyEngine(self.df)
            print(f"{self.symbol}: Data loaded successfully.")
            return True
        except Exception as e:
            print(f"{self.symbol}: Error loading data → {e}")
            return False
        
    def visualize_with_indicators(self, days=30):
        """
        Plots OHLC chart with EMA9, EMA20, RSI14 as subplots + signal markers.
        """
        df = self.df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)

        # Step 0: Filter to last `days` of data
        # if days:
        #     cutoff = df.index.max() - pd.Timedelta(days=days)
        #     df = df[df.index >= cutoff]


        # Step 1: Calculate Indicators
        df['EMA_9'] = ta.ema(df['close'], length=9)
        df['EMA_20'] = ta.ema(df['close'], length=20)
        df['RSI_14'] = ta.rsi(df['close'], length=14)

        # Step 2: Calculate signals from combined_confirmation logic
        signals = [None] * len(df)
        for i in range(20, len(df)): 
            sub_df = df.iloc[i - 5:i + 1].copy()  
            engine = StrategyEngine(sub_df.reset_index())
            signal = engine.combined_confirmation(lookback=4)
            signals[i] = signal

        df['signal'] = signals

        # Step 3: Prepare signal marker plots safely
        if days:
            zoom_start = df.index.max() - pd.Timedelta(days=days)
            df_zoomed = df[df.index >= zoom_start].copy()
        else:
            df_zoomed = df.copy()

        add_plots = [
            mpf.make_addplot(df_zoomed['EMA_9'], color='orange', width=1),
            mpf.make_addplot(df_zoomed['EMA_20'], color='blue', width=1),
            mpf.make_addplot(df_zoomed['RSI_14'], panel=1, color='purple', ylabel='RSI(14)')
        ]

        buy_signals = df_zoomed['close'].where(df_zoomed['signal'] == 'buy')
        sell_signals = df_zoomed['close'].where(df_zoomed['signal'] == 'sell')

        if not buy_signals.dropna().empty:
            add_plots.append(
                mpf.make_addplot(buy_signals, type='scatter', markersize=100, marker='^', color='green')
            )

        if not sell_signals.dropna().empty:
            add_plots.append(
                mpf.make_addplot(sell_signals, type='scatter', markersize=100, marker='v', color='red')
            )

        # Step 4: Save file path
        output_folder = "data/charts"
        os.makedirs(output_folder, exist_ok=True)
        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.symbol}_EMA_RSI_SIGNALS_{now}.png"
        filepath = os.path.join(output_folder, filename)

        # Step 5: Plot

        mpf.plot(
            df_zoomed,
            type='candle',
            volume=True,
            addplot=add_plots,
            style='yahoo',
            figsize=(14, 8),
            panel_ratios=(3, 1),
            tight_layout=True,
            savefig=filepath,
        )

        print(f"✅ Chart with indicators + signals saved to: {filepath}")


    def get_signal(self):
        """
        Retrieves trading signal using selected strategy.
        """
        if self.engine is None:
            print(f"{self.symbol}: Strategy engine not initialized.")
            return None

        # Strategies
        self.signal = self.engine.combined_confirmation(lookback=4, rsi_buy=60, rsi_sell=40)
        print("Trading Signal: ",self.signal)

        if self.signal:
            print(f"{self.symbol}: Signal identified → {self.signal.upper()}")
        else:
            print(f"{self.symbol}: No confirmed signal.")
        return self.signal

    def place_trade(self):
        """
        Sends a POST request to the webhook server to place a trade.
        """
        if not self.signal:
            print(f"{self.symbol}: No signal recieved.")
            return

        payload = {
            "secret": config.WEBHOOK_SECRET,
            "symbol": self.symbol,
            "side": self.signal,
            "qty": 1
        }
        try:
            response = requests.post(config.WEBHOOK_URL, json=payload)
            print(f"{self.symbol}: Trade request sent → Status: {response.status_code}")
        except Exception as e:
            print(f"{self.symbol}: Failed to place trade → {str(e)}")

    def export_historical_signals(self, output_folder="data/historic_signals"):
        """
        Generates and exports EMA, RSI, and combined signals to an Excel file for the current symbol.
        """
        if self.df is None or self.engine is None:
            print(f"{self.symbol}: Data not loaded or engine not initialized.")
            return

        # Generate signals
        ema_df = self.engine.generate_all_ema_signals()
        rsi_df = self.engine.generate_all_rsi_signals()
        combo_df = self.engine.generate_all_combined_signals()

        # Save to Excel
        ema_path = os.path.join(output_folder, f"{self.symbol}_ema_signals.csv")
        rsi_path = os.path.join(output_folder, f"{self.symbol}_rsi_signals.csv")
        combo_path = os.path.join(output_folder, f"{self.symbol}_combined_signals.csv")

        ema_df.to_csv(ema_path, index=False)
        rsi_df.to_csv(rsi_path, index=False)
        combo_df.to_csv(combo_path, index=False)

        print(f"📈 Historical signals exported to {output_folder}")

if __name__ == "__main__":
    for symbol in WATCHLIST:
        analyzer = TradeAnalyzer(symbol)
        print('Ticker: ',symbol,'---------')
        if analyzer.load_data():
            analyzer.visualize_with_indicators(days=30)
            analyzer.get_signal()
            analyzer.export_historical_signals()
            # analyzer.place_trade()
