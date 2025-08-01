from alpaca_trade_api.rest import REST, TimeFrame
from alpaca_trade_api.rest import TimeFrameUnit
from datetime import datetime, timedelta, timezone
import config
import pandas as pd

class AlpacaClient:
    def __init__(self):
        self.client = REST(
            config.ALPACA_API_KEY,
            config.ALPACA_SECRET_KEY,
            config.ALPACA_BASE_URL
        )

    def _format_datetime(self, dt):
        return dt.isoformat(timespec='seconds').replace('+00:00', 'Z')

    def submit_market_order(self, symbol, qty, side):
        """
        Place a market order
        """
        return self.client.submit_order(
            symbol=symbol,
            qty=qty,
            side=side,
            type='market',
            time_in_force='gtc'
        )

    def get_4h_data(self, symbol, days=config.DEFAULT_LOOKBACK_DAYS):
        """
        Fetch hourly data, filter for 4-hour candles, return DataFrame
        """
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)

        start_str = self._format_datetime(start_date)
        end_str = self._format_datetime(end_date)

        df = self.client.get_bars(
            symbol,
            TimeFrame(4, TimeFrameUnit.Hour), 
            start=start_str,
            end=end_str,
            feed='iex'
        ).df.reset_index()

        df["symbol"] = symbol
        return df

    def get_4h_data_multiple(self, symbols, days=config.DEFAULT_LOOKBACK_DAYS):
        """
        Fetch and return 4H data for multiple symbols
        """
        all_data = []
        for symbol in symbols:
            df = self.get_4h_data(symbol, days=days)
            all_data.append(df)
        return pd.concat(all_data, ignore_index=True)

# Exported instance
alpaca = AlpacaClient()
