import pandas as pd
import pandas_ta as ta

class StrategyEngine:

    def __init__(self, df):
        self.df = df.copy()
        self._prepare_indicators()

    def _prepare_indicators(self):
        self.df['EMA9'] = ta.ema(self.df['close'], length=9)
        self.df['EMA20'] = ta.ema(self.df['close'], length=20)
        self.df['RSI14'] = ta.rsi(self.df['close'], length=14)

    def ema_crossover(self, lookback=3, direction='both'):
        """
        Detects EMA crossover in the most recent candles.
        """
        for i in range(-lookback, -1):
            prev = self.df.iloc[i - 1]
            curr = self.df.iloc[i]

            if pd.isna(prev['EMA9']) or pd.isna(prev['EMA20']) or pd.isna(curr['EMA9']) or pd.isna(curr['EMA20']):
                return None 

            crossed_up = prev['EMA9'] < prev['EMA20'] and curr['EMA9'] > curr['EMA20']
            crossed_down = prev['EMA9'] > prev['EMA20'] and curr['EMA9'] < curr['EMA20']

            if direction == 'buy' and crossed_up:
                return 'buy'
            elif direction == 'sell' and crossed_down:
                return 'sell'
            elif direction == 'both':
                if crossed_up:
                    return 'buy'
                elif crossed_down:
                    return 'sell'

        return None

    def rsi_breakout(self, threshold_buy=60, threshold_sell=40, lookback=3, direction='both'):
        """
        Detects RSI crossing above/below a threshold in recent candles.
        """
        for i in range(-lookback, -1):
            prev = self.df.iloc[i - 1]
            curr = self.df.iloc[i]

            if pd.isna(prev['RSI14']) or pd.isna(curr['RSI14']):
                continue

            crossed_above = prev['RSI14'] <= threshold_buy and curr['RSI14'] > threshold_buy
            crossed_below = prev['RSI14'] >= threshold_sell and curr['RSI14'] < threshold_sell

            if direction == 'buy' and crossed_above:
                return 'buy'
            elif direction == 'sell' and crossed_below:
                return 'sell'
            elif direction == 'both':
                if crossed_above:
                    return 'buy'
                elif crossed_below:
                    return 'sell'
        return None


    def combined_confirmation(self, lookback=4, rsi_buy=60, rsi_sell=40):
        """
        Confirms a trading signal only when both EMA and RSI agree in direction.
        """
        ema_signal = self.ema_crossover(lookback=lookback, direction='both')

        if ema_signal == 'buy':
            rsi_signal = self.rsi_breakout(lookback=lookback, threshold_buy=rsi_buy, direction='buy')
        elif ema_signal == 'sell':
            rsi_signal = self.rsi_breakout(lookback=lookback, threshold_sell=rsi_sell, direction='sell')
        else:
            return None

        if ema_signal == rsi_signal:
            return ema_signal
        
        return None
    
    def generate_all_ema_signals(self, lookback=4):
        signals = []
        for i in range(20, len(self.df)):
            window = self.df.iloc[i - lookback - 1: i + 1].copy()
            engine = StrategyEngine(window.reset_index(drop=True))
            signal = engine.ema_crossover(lookback=lookback, direction='both')
            if signal:
                signals.append({
                    'timestamp': self.df.iloc[i]['timestamp'],
                    'signal': signal,
                    'price': self.df.iloc[i]['close']
                })
        return pd.DataFrame(signals)

    def generate_all_rsi_signals(self, lookback=4, threshold_buy=60, threshold_sell=40):
        signals = []
        for i in range(20, len(self.df)):
            window = self.df.iloc[i - lookback - 1: i + 1].copy()
            engine = StrategyEngine(window.reset_index(drop=True))
            signal = engine.rsi_breakout(lookback=lookback, threshold_buy=threshold_buy,
                                         threshold_sell=threshold_sell, direction='both')
            if signal:
                signals.append({
                    'timestamp': self.df.iloc[i]['timestamp'],
                    'signal': signal,
                    'price': self.df.iloc[i]['close']
                })
        return pd.DataFrame(signals)

    def generate_all_combined_signals(self, lookback=4, rsi_buy=60, rsi_sell=40):
        signals = []
        for i in range(20, len(self.df)):
            window = self.df.iloc[i - lookback - 1: i + 1].copy()
            engine = StrategyEngine(window.reset_index(drop=True))
            signal = engine.combined_confirmation(lookback=lookback, rsi_buy=rsi_buy, rsi_sell=rsi_sell)
            if signal:
                signals.append({
                    'timestamp': self.df.iloc[i]['timestamp'],
                    'signal': signal,
                    'price': self.df.iloc[i]['close']
                })
        return pd.DataFrame(signals)

