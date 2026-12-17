# Freqtrade high-frequency scalping strategy on 5m candles, long and short.
# Uses RSI thresholds for entries/exits with a tight profit target and hard stop.
# Note: populate_short_trend / populate_exit_short_trend are not the
# freqtrade hook names (see report at the end).
import talib.abstract as ta
from pandas import DataFrame
from freqtrade.strategy import IStrategy

class UltimateFuturesScalper(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = '5m'
    can_short = True
    
    # 0.5% profit target - we want many small wins per day
    minimal_roi = { "0": 0.005 }
    
    # HARD STOP LOSS: If we lose 10%, get out to prevent liquidation.
    stoploss = -0.10
    
    # The "Banker" Rule: Never sell if the trade is red, UNLESS it hits the 10% stoploss
    exit_profit_only = True
    
    # High frequency settings
    process_only_new_candles = True
    startup_candle_count = 100

    # Prepare RSI and EMA20; EMA20 is computed but never used by the signals below.
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe['rsi'] = ta.RSI(dataframe, timeperiod=14)
        dataframe['ema20'] = ta.EMA(dataframe, timeperiod=20)
        return dataframe

    # Long entry signal: oversold RSI with live volume.
    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # LONG: RSI is low, buy the quick dip
        dataframe.loc[
            (dataframe['rsi'] < 30) & 
            (dataframe['volume'] > 0),
            'enter_long'] = 1
        return dataframe

    # Long exit signal: RSI back above neutral.
    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Exit Long: RSI recovery
        dataframe.loc[(dataframe['rsi'] > 50), 'exit_long'] = 1
        return dataframe

    # Short entry signal: overbought RSI with live volume.
    # Named populate_short_trend, which freqtrade does not call (should be populate_entry_trend with enter_short).
    def populate_short_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # SHORT: RSI is high, bet on the quick drop
        dataframe.loc[
            (dataframe['rsi'] > 70) & 
            (dataframe['volume'] > 0),
            'enter_short'] = 1
        return dataframe

    # Short exit signal: RSI falls back below neutral.
    # Also not a freqtrade hook name (normally exit_short is set in populate_exit_trend).
    def populate_exit_short_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Exit Short: RSI drop
        dataframe.loc[(dataframe['rsi'] < 50), 'exit_short'] = 1
        return dataframe
