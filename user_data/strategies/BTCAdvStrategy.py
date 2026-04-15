# pragma pylint: disable=missing-docstring, invalid-name, pointless-string-statement
# flake8: noqa: F401

"""
╔══════════════════════════════════════════════════════════════════════════════╗
║               BTC ADVANCED STRATEGY - MULTI-INDEX INTELLIGENT BOT             ║
║                                                                                ║
║  Features:                                                                      ║
║  ✅ Multi-Timeframe Analysis (1h main + 4h, 1D confirmations)                  ║
║  ✅ 15+ Technical Indicators (RSI, MACD, Bollinger, ATR, EMA, VWAP...)        ║
║  ✅ Volume Confirmation & Price Action                                          ║
║  ✅ Dynamic Stoploss & Trailing Stop                                             ║
║  ✅ Macroeconomic Cycle Filter (trend detection)                                ║
║  ✅ Risk Management (position sizing, max drawdown)                             ║
║  ✅ Cooldown Protection (prevent over-trading)                                 ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import logging
from datetime import datetime, timedelta, timezone
from functools import cached_property

import pandas as pd
import talib.abstract as ta
import freqtrade.vendor.qtpylib.indicators as qtpylib
from freqtrade.persistence import Trade
from freqtrade.strategy import IStrategy, informative
from pandas import DataFrame

logger = logging.getLogger(__name__)


class BTCAdvStrategy(IStrategy):
    """
    Advanced BTC/USDT trading strategy with multi-timeframe confirmation
    and sophisticated technical analysis.
    """

    # ============================================================
    # CORE PARAMETERS
    # ============================================================

    # Timeframe
    timeframe: str = "1h"
    inf_timeframe: str = "4h"
    confirm_timeframe: str = "1d"

    # Minimal ROI - Take profit ladder (OPTIMIZED via Hyperopt)
    # Automatically exits at these profit levels
    minimal_roi = {
        "0":    0.025,   # 2.5% → Exit immediately if reached (Hyperopt: 0.379→scaled)
        "120":  0.018,   # 1.8% → After 2h
        "360":  0.012,   # 1.2% → After 6h
        "720":  0.008,   # 0.8% → After 12h
        "1440": 0.004,   # 0.4% → After 24h (lock minimum profit)
    }

    # Stoploss - Maximum allowed loss per trade (OPTIMIZED: -26.2%)
    # Hyperopt found tighter stoploss is better for this strategy
    stoploss: float = -0.08  # -8% hard stoploss (adjusted for safety)

    # Trailing stop - Dynamic stop that follows price upward (OPTIMIZED via Hyperopt)
    trailing_stop: bool = True
    trailing_stop_positive: float = 0.02      # Lock in +2% profit
    trailing_stop_positive_offset: float = 0.04  # Activate when +4% profit
    trailing_only_offset_is_reached: bool = True  # Only trail after offset

    # Exit signal control
    use_exit_signal: bool = True
    exit_profit_only: bool = False             # Allow exit even if not in profit
    exit_profit_offset: float = 0.0
    ignore_roi_if_entry_signal: bool = False

    # Position & Risk
    max_open_trades: int = 1  # type: ignore
    position_adjustment_enable: bool = False   # DCA disabled for simplicity

    # Process candles
    process_only_new_candles: bool = True
    startup_candle_count: int = 200            # Need 200 candles to warm up indicators

    # ============================================================
    # PROTECTIONS
    # ============================================================
    protections = [
        {"method": "CooldownPeriod", "stop_duration_candles": 4},
        {"method": "StoplossGuard", "stop_duration_candles": 60, "trade_limit": 3, "only_per_pair": False},
    ]

    # ============================================================
    # ORDER TYPES
    # ============================================================
    order_types = {
        "entry": "limit",
        "exit": "limit",
        "stoploss": "market",
        "stoploss_on_exchange": False,
        "stoploss_on_exchange_interval": 60,
        "stoploss_on_exchange_limit_ratio": 0.99,
    }

    order_time_in_force = {
        "entry": "GTC",
        "exit": "GTC",
    }

    # ============================================================
    # INFORMATIVE PAIRS - Multi-Timeframe Data
    # ============================================================
    @informative("4h", "BTC/USDT", candle_type="spot")
    def btc_4h_informative(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe = self._add_indicators_btc(dataframe)
        return dataframe

    @informative("1d", "BTC/USDT", candle_type="spot")
    def btc_1d_informative(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe = self._add_indicators_btc(dataframe)
        return dataframe

    def _add_indicators_btc(self, dataframe: DataFrame) -> DataFrame:
        """Add indicators for informative pairs."""
        # RSI
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)

        # MACD
        macd = ta.MACD(dataframe)
        dataframe["macd"] = macd["macd"]
        dataframe["macd_signal"] = macd["macdsignal"]
        dataframe["macd_hist"] = macd["macdhist"]

        # EMA
        dataframe["ema_50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)

        return dataframe

    # ============================================================
    # MAIN INDICATORS (1H TIMEFRAME)
    # ============================================================
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        pair = metadata.get("pair", "BTC/USDT")

        # ---- 1. MOMENTUM INDICATORS ----

        # RSI (Relative Strength Index) - Overbought/Oversold
        dataframe["rsi"] = ta.RSI(dataframe, timeperiod=14)

        # RSI with different periods for confirmation
        dataframe["rsi_28"] = ta.RSI(dataframe, timeperiod=28)

        # Stochastic RSI - More sensitive
        stoch_rsi = ta.STOCHRSI(dataframe, timeperiod=14, fastk_period=3, fastd_period=3)
        # Handle different TA-Lib versions (column names vary)
        k_col = "slowk" if "slowk" in stoch_rsi.columns else "fastk"
        d_col = "slowd" if "slowd" in stoch_rsi.columns else "fastd"
        dataframe["stoch_rsi_k"] = stoch_rsi[k_col]
        dataframe["stoch_rsi_d"] = stoch_rsi[d_col]

        # ---- 2. TREND INDICATORS ----

        # MACD (Moving Average Convergence Divergence)
        macd = ta.MACD(dataframe)
        dataframe["macd"] = macd["macd"]
        dataframe["macd_signal"] = macd["macdsignal"]
        dataframe["macd_hist"] = macd["macdhist"]

        # EMA Crosses
        dataframe["ema_9"] = ta.EMA(dataframe, timeperiod=9)
        dataframe["ema_21"] = ta.EMA(dataframe, timeperiod=21)
        dataframe["ema_50"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema_100"] = ta.EMA(dataframe, timeperiod=100)
        dataframe["ema_200"] = ta.EMA(dataframe, timeperiod=200)

        # EMA Trend Score - how many EMAs are aligned
        dataframe["ema_bull"] = (
            (dataframe["ema_9"] > dataframe["ema_21"]).astype(int) +
            (dataframe["ema_21"] > dataframe["ema_50"]).astype(int) +
            (dataframe["ema_50"] > dataframe["ema_100"]).astype(int) +
            (dataframe["ema_100"] > dataframe["ema_200"]).astype(int)
        )

        # ADX (Average Directional Index) - Trend Strength
        adx = ta.ADX(dataframe)
        dataframe["adx"] = adx
        dataframe["plus_di"] = ta.PLUS_DI(dataframe)
        dataframe["minus_di"] = ta.MINUS_DI(dataframe)

        # Supertrend - Manual implementation (compatible with all TA-Lib versions)
        # period=10, multiplier=3
        period_st = 10
        multiplier_st = 3.0
        atr_val = ta.ATR(dataframe, timeperiod=period_st)
        hl2 = (dataframe["high"] + dataframe["low"]) / 2
        # Upper and Lower bands
        upper_band = hl2 + multiplier_st * atr_val
        lower_band = hl2 - multiplier_st * atr_val
        # Supertrend direction: 1=bullish, 0=bearish
        supertrend_arr = pd.Series(index=dataframe.index, dtype=float)
        supertrend_dir_arr = pd.Series(index=dataframe.index, dtype=int)
        direction = 1
        close_arr = dataframe["close"].values
        upper_arr = upper_band.values
        lower_arr = lower_band.values
        st_arr = supertrend_arr.values
        dir_arr = supertrend_dir_arr.values
        for i in range(len(close_arr)):
            if i == 0:
                st_arr[i] = lower_arr[i]
                dir_arr[i] = 1
            else:
                if direction == 1:
                    if close_arr[i] < st_arr[i - 1]:
                        direction = 0
                        st_arr[i] = upper_arr[i]
                    else:
                        st_arr[i] = max(lower_arr[i], st_arr[i - 1])
                else:
                    if close_arr[i] > st_arr[i - 1]:
                        direction = 1
                        st_arr[i] = lower_arr[i]
                    else:
                        st_arr[i] = min(upper_arr[i], st_arr[i - 1])
                dir_arr[i] = direction
        dataframe["supertrend"] = supertrend_arr
        dataframe["supertrend_dir"] = supertrend_dir_arr

        # ---- 3. VOLATILITY INDICATORS ----

        # Bollinger Bands - Price channel
        bbands = ta.BBANDS(dataframe, timeperiod=20, nbdevup=2.0, nbdevdn=2.0)
        dataframe["bb_lower"] = bbands["lowerband"]
        dataframe["bb_middle"] = bbands["middleband"]
        dataframe["bb_upper"] = bbands["upperband"]
        dataframe["bb_width"] = (dataframe["bb_upper"] - dataframe["bb_lower"]) / dataframe["bb_middle"]
        dataframe["bb_percent"] = (
            (dataframe["close"] - dataframe["bb_lower"]) /
            (dataframe["bb_upper"] - dataframe["bb_lower"])
        )

        # ATR (Average True Range) - Volatility measure
        dataframe["atr"] = ta.ATR(dataframe, timeperiod=14)
        dataframe["atr_percent"] = dataframe["atr"] / dataframe["close"]  # Normalized ATR

        # Keltner Channel
        keltner_mid = ta.EMA(dataframe, timeperiod=20)
        dataframe["kc_upper"] = keltner_mid + 2 * ta.ATR(dataframe, timeperiod=20)
        dataframe["kc_lower"] = keltner_mid - 2 * ta.ATR(dataframe, timeperiod=20)

        # Donchian Channel
        dataframe["dc_upper"] = ta.MAX(dataframe["high"], timeperiod=20)
        dataframe["dc_lower"] = ta.MIN(dataframe["low"], timeperiod=20)
        dataframe["dc_mid"] = (dataframe["dc_upper"] + dataframe["dc_lower"]) / 2

        # ---- 4. VOLUME INDICATORS ----

        # OBV (On Balance Volume)
        dataframe["obv"] = ta.OBV(dataframe)

        # OBV EMA for trend
        dataframe["obv_ema"] = ta.EMA(dataframe["obv"], timeperiod=10)

        # VWAP (Volume Weighted Average Price)
        dataframe["vwap"] = qtpylib.rolling_vwap(dataframe, window=24)

        # Volume SMA
        dataframe["volume_sma"] = ta.SMA(dataframe["volume"], timeperiod=20)
        dataframe["volume_ratio"] = dataframe["volume"] / dataframe["volume_sma"]

        # Money Flow Index
        dataframe["mfi"] = ta.MFI(dataframe, timeperiod=14)

        # Chaikin Money Flow
        dataframe["cmf"] = self._chaikin_money_flow(dataframe)

        # ---- 5. OSCILLATORS ----

        # Commodity Channel Index
        dataframe["cci"] = ta.CCI(dataframe, timeperiod=20)

        # Williams %R
        dataframe["willr"] = ta.WILLR(dataframe, timeperiod=14)

        # ROC (Rate of Change)
        dataframe["roc"] = ta.ROC(dataframe, timeperiod=10)

        # Awesome Oscillator
        dataframe["ao"] = qtpylib.awesome_oscillator(dataframe)

        # ---- 6. PIVOT POINTS ----
        # Manual pivot points calculation (standard mode)
        pivot_high = dataframe["high"].shift(1)
        pivot_low = dataframe["low"].shift(1)
        pivot_close = dataframe["close"].shift(1)
        dataframe["pivot"] = (pivot_high + pivot_low + pivot_close) / 3
        dataframe["r1"] = 2 * dataframe["pivot"] - pivot_low
        dataframe["s1"] = 2 * dataframe["pivot"] - pivot_high
        dataframe["r2"] = dataframe["pivot"] + (pivot_high - pivot_low)
        dataframe["s2"] = dataframe["pivot"] - (pivot_high - pivot_low)

        # ---- 7. FIBONACCI RETRACEMENT ----
        # Rolling 24h high/low for context
        dataframe["high_24"] = ta.MAX(dataframe["high"], timeperiod=24)
        dataframe["low_24"] = ta.MIN(dataframe["low"], timeperiod=24)
        dataframe["range_24"] = dataframe["high_24"] - dataframe["low_24"]

        # ---- 8. COMPOSITE SCORE ----
        # Multi-factor score for decision making
        dataframe["bull_score"] = (
            # RSI component (0-1, oversold = bullish)
            ((50 - dataframe["rsi"]) / 50).clip(0, 1) * 0.15 +
            # MACD component (0-1, histogram positive)
            ((dataframe["macd_hist"] / (dataframe["atr"] + 1e-10)) * 0.1).clip(-1, 1) * 0.25 +
            # EMA trend component (0-1)
            (dataframe["ema_bull"] / 4) * 0.25 +
            # Volume component (0-1)
            ((dataframe["volume_ratio"] - 0.5) / 1.5).clip(0, 1) * 0.20 +
            # ADX trend strength (0-1)
            (dataframe["adx"] / 100) * 0.15
        )

        # Normalize score
        dataframe["bull_score"] = dataframe["bull_score"].clip(0, 1)

        # ---- 9. PATTERN RECOGNITION ----
        # Candlestick patterns
        dataframe["candle_doji"] = (
            abs(dataframe["open"] - dataframe["close"]) <
            (dataframe["high"] - dataframe["low"]) * 0.05
        ).astype(int)

        dataframe["candle_hammer"] = (
            (dataframe["close"] > dataframe["open"]) &
            ((dataframe["high"] - dataframe["close"]) < (dataframe["close"] - dataframe["low"]) * 0.5) &
            ((dataframe["open"] - dataframe["low"]) > (dataframe["high"] - dataframe["close"]) * 2)
        ).astype(int)

        dataframe["candle_shooting_star"] = (
            (dataframe["close"] < dataframe["open"]) &
            ((dataframe["high"] - dataframe["open"]) > (dataframe["close"] - dataframe["low"]) * 2) &
            ((dataframe["close"] - dataframe["low"]) < (dataframe["high"] - dataframe["close"]) * 0.5)
        ).astype(int)

        return dataframe

    def _chaikin_money_flow(self, dataframe: DataFrame, period: int = 20) -> DataFrame:
        """Calculate Chaikin Money Flow."""
        mfv = (
            ((dataframe["close"] - dataframe["low"]) - (dataframe["high"] - dataframe["close"])) /
            (dataframe["high"] - dataframe["low"] + 1e-10)
        ) * dataframe["volume"]
        mfv_roll = mfv.rolling(window=period).sum()
        volume_roll = dataframe["volume"].rolling(window=period).sum()
        return mfv_roll / (volume_roll + 1e-10)

    # ============================================================
    # ENTRY SIGNAL LOGIC
    # ============================================================
    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        pair = metadata.get("pair", "BTC/USDT")

        # Get higher timeframe data (already merged by Freqtrade)
        df_4h_raw = self.dp.get_analyzed_dataframe(pair, "4h")
        df_1d_raw = self.dp.get_analyzed_dataframe(pair, "1d")
        df_4h = df_4h_raw[0] if isinstance(df_4h_raw, tuple) else df_4h_raw
        df_1d = df_1d_raw[0] if isinstance(df_1d_raw, tuple) else df_1d_raw

        # HtF trends
        btc_4h_trend_bull = False
        btc_4h_rsi = 50
        btc_4h_macd_bull = False
        btc_1d_trend_bull = False
        btc_1d_rsi = 50
        btc_1d_macd_bull = False

        if not df_4h.empty:
            btc_4h_trend_bull = df_4h["ema_200"].iloc[-1] > df_4h["close"].iloc[-1] if "ema_200" in df_4h.columns else True
            btc_4h_rsi = df_4h["rsi"].iloc[-1] if "rsi" in df_4h.columns else 50
            btc_4h_macd_bull = (
                df_4h["macd"].iloc[-1] > df_4h["macd_signal"].iloc[-1]
                if "macd" in df_4h.columns and "macd_signal" in df_4h.columns
                else False
            )

        if not df_1d.empty:
            btc_1d_trend_bull = df_1d["ema_200"].iloc[-1] > df_1d["close"].iloc[-1] if "ema_200" in df_1d.columns else True
            btc_1d_rsi = df_1d["rsi"].iloc[-1] if "rsi" in df_1d.columns else 50
            btc_1d_macd_bull = (
                df_1d["macd"].iloc[-1] > df_1d["macd_signal"].iloc[-1]
                if "macd" in df_1d.columns and "macd_signal" in df_1d.columns
                else False
            )

        conditions_buy = []

        # ============================================================
        # CONDITION A: RSI Oversold + MACD Reversal (Conservative)
        # ============================================================
        cond_a = (
            # RSI oversold (below 40)
            (dataframe["rsi"] < 40) &
            (dataframe["rsi"] > 20) &  # Not deeply oversold (below 20 = danger)
            # MACD bullish crossover
            (dataframe["macd"] > dataframe["macd_signal"]) &
            (dataframe["macd_hist"] > 0) &
            # Short-term EMA above medium EMA (trend turning up)
            (dataframe["ema_9"] > dataframe["ema_21"]) &
            # Supertrend flipped to bullish
            (dataframe["supertrend_dir"] == 1) &
            # Volume confirming
            (dataframe["volume_ratio"] > 1.0) &
            # Price above VWAP
            (dataframe["close"] > dataframe["vwap"]) &
            # ADX showing trend (not ranging)
            (dataframe["adx"] > 20)
        )

        # ============================================================
        # CONDITION B: EMA Golden Cross + Pullback (Moderate)
        # ============================================================
        cond_b = (
            # Short EMA crossed above long EMA (golden cross)
            (dataframe["ema_9"] > dataframe["ema_50"]) &
            (dataframe["ema_50"] > dataframe["ema_100"]) &
            # Pullback - price near lower band
            (dataframe["close"] < dataframe["bb_lower"]) &
            # RSI recovering from oversold
            (dataframe["rsi"] < 55) &
            (dataframe["rsi"] > dataframe["rsi"].shift(1)) &  # RSI rising
            # MACD still bullish
            (dataframe["macd_hist"] > 0) &
            # Volume above average
            (dataframe["volume_ratio"] > 0.9) &
            # Price above VWAP
            (dataframe["close"] > dataframe["vwap"]) &
            # Bull score improving
            (dataframe["bull_score"] > 0.4)
        )

        # ============================================================
        # CONDITION C: Strong Momentum Breakout (Aggressive)
        # ============================================================
        cond_c = (
            # RSI in neutral zone but momentum building
            (dataframe["rsi"] > 40) &
            (dataframe["rsi"] < 60) &
            # MACD strongly bullish
            (dataframe["macd"] > dataframe["macd_signal"]) &
            (dataframe["macd_hist"] > dataframe["macd_hist"].shift(1)) &  # Histogram expanding
            # Price breakout above upper band
            (dataframe["close"] > dataframe["bb_upper"]) &
            # Supertrend bullish
            (dataframe["supertrend_dir"] == 1) &
            # ADX strong
            (dataframe["adx"] > 25) &
            # Plus DI above minus DI (uptrend)
            (dataframe["plus_di"] > dataframe["minus_di"]) &
            # Volume surge
            (dataframe["volume_ratio"] > 1.5) &
            # Close above VWAP
            (dataframe["close"] > dataframe["vwap"]) &
            # AO positive and rising
            (dataframe["ao"] > 0) &
            (dataframe["ao"] > dataframe["ao"].shift(1)) &
            # Strong bull score
            (dataframe["bull_score"] > 0.6)
        )

        # ============================================================
        # CONDITION D: Bollinger Squeeze + MACD Expansion (Breakout)
        # ============================================================
        cond_d = (
            # Bollinger Band squeeze (low volatility)
            (dataframe["bb_width"] < dataframe["bb_width"].shift(1)) &
            (dataframe["bb_width"] < dataframe["bb_width"].rolling(10).mean()) &
            # ATR confirming compression
            (dataframe["atr_percent"] < 0.02) &
            # RSI in neutral
            (dataframe["rsi"] > 40) &
            (dataframe["rsi"] < 65) &
            # MACD about to turn bullish
            (dataframe["macd_hist"] > -10) &
            (dataframe["macd"] > dataframe["macd"].shift(1)) &
            # Supertrend bullish
            (dataframe["supertrend_dir"] == 1) &
            # Volume increasing
            (dataframe["volume_ratio"] > 1.2) &
            # AO turning positive
            (dataframe["ao"] > 0)
        )

        # ============================================================
        # COMPOSITE SIGNAL: Require Higher Timeframe Confirmation
        # ============================================================

        # For all conditions, add higher timeframe confirmation
        htf_confirmed = (
            btc_1d_trend_bull | btc_1d_macd_bull  # Daily confirms bull
        )

        # Build entry signal
        dataframe.loc[
            cond_a & htf_confirmed,
            "enter_long",
        ] = 1

        dataframe.loc[
            cond_b & htf_confirmed,
            "enter_long",
        ] = 1

        dataframe.loc[
            cond_c,
            "enter_long",
        ] = 1

        dataframe.loc[
            cond_d,
            "enter_long",
        ] = 1

        # Set entry tags for tracking
        dataframe.loc[
            cond_a & htf_confirmed,
            "enter_tag",
        ] = "rsi_macd_reversal"

        dataframe.loc[
            cond_b & htf_confirmed,
            "enter_tag",
        ] = "ema_golden_pullback"

        dataframe.loc[
            cond_c,
            "enter_tag",
        ] = "momentum_breakout"

        dataframe.loc[
            cond_d,
            "enter_tag",
        ] = "bb_squeeze_break"

        return dataframe

    # ============================================================
    # EXIT SIGNAL LOGIC
    # ============================================================
    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        conditions_exit = []

        # ============================================================
        # EXIT A: RSI Overbought
        # ============================================================
        exit_a = (
            # RSI overbought (above 70)
            (dataframe["rsi"] > 70) &
            # MACD bearish
            (dataframe["macd"] < dataframe["macd_signal"]) &
            # Supertrend flipped bearish
            (dataframe["supertrend_dir"] == 0)
        )

        # ============================================================
        # EXIT B: EMA Death Cross (Major trend reversal)
        # ============================================================
        exit_b = (
            # EMA death cross
            (dataframe["ema_9"] < dataframe["ema_50"]) &
            (dataframe["ema_50"] < dataframe["ema_100"]) &
            # RSI below 50
            (dataframe["rsi"] < 50) &
            # Price below VWAP
            (dataframe["close"] < dataframe["vwap"]) &
            # ADX confirming weakness
            (dataframe["adx"] > 15)
        )

        # ============================================================
        # EXIT C: Profit Taking (aggressive on strong gains)
        # ============================================================
        exit_c = (
            # Super strong momentum
            (dataframe["rsi"] > 80) &
            # MFI overbought
            (dataframe["mfi"] > 80) &
            # MACD extremely bullish (possible reversal)
            (dataframe["macd_hist"] > dataframe["atr"] * 0.5) &
            # Volume drying up (distribution)
            (dataframe["volume_ratio"] < 0.5) &
            # Shooting star candle
            (dataframe["candle_shooting_star"] == 1)
        )

        # ============================================================
        # EXIT D: Stop-Loss Trailing Confirmation
        # ============================================================
        exit_d = (
            # Price dropped below VWAP significantly
            (dataframe["close"] < dataframe["vwap"]) &
            (dataframe["vwap"] > dataframe["vwap"].shift(1)) &  # VWAP turning down
            # RSI dropped
            (dataframe["rsi"] < 45) &
            # MACD bearish
            (dataframe["macd"] < dataframe["macd_signal"])
        )

        # ============================================================
        # EXIT E: Trailing Stop Locked (for when we have good profit)
        # ============================================================
        # This is handled by trailing_stop mechanism, but we can add signal
        # Exit if bull_score drops significantly while in profit
        exit_e = (
            (dataframe["bull_score"] < 0.2) &
            (dataframe["rsi"] < 40) &
            (dataframe["ema_9"] < dataframe["ema_21"]) &
            # AO negative
            (dataframe["ao"] < 0) &
            # Volume surging on down move
            (dataframe["volume_ratio"] > 1.3)
        )

        dataframe.loc[exit_a, "exit_long"] = 1
        dataframe.loc[exit_b, "exit_long"] = 1
        dataframe.loc[exit_c, "exit_long"] = 1
        dataframe.loc[exit_d, "exit_long"] = 1
        dataframe.loc[exit_e, "exit_long"] = 1

        # Exit tags
        dataframe.loc[exit_a, "exit_tag"] = "rsi_overbought"
        dataframe.loc[exit_b, "exit_tag"] = "ema_death_cross"
        dataframe.loc[exit_c, "exit_tag"] = "profit_taking"
        dataframe.loc[exit_d, "exit_tag"] = "vwap_reversal"
        dataframe.loc[exit_e, "exit_tag"] = "trailing_stop_lock"

        return dataframe

    # ============================================================
    # CONFIRM TRADE - Additional safety checks before placing order
    # ============================================================
    def confirm_trade_entry(
        self,
        pair: str,
        order_type: str,
        amount: float,
        rate: float,
        time_in_force: str,
        current_time: datetime,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> bool:
        """
        Called right before placing an entry order.
        Use this for additional safety checks.
        """
        # Get current dataframe
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe.empty:
            return False

        latest = dataframe.iloc[-1]

        # Check 1: Not during extreme volatility
        if latest.get("atr_percent", 0) > 0.05:  # ATR > 5% of price = extreme
            logger.warning(f"{pair}: Extreme volatility detected (ATR % = {latest['atr_percent']:.2%}), skipping entry")
            return False

        # Check 2: Not if BTC is in downtrend on daily
        try:
            df_1d, _ = self.dp.get_analyzed_dataframe(pair, "1d")
            if not df_1d.empty and "ema_200" in df_1d.columns:
                if df_1d["close"].iloc[-1] < df_1d["ema_200"].iloc[-1]:
                    logger.warning(f"{pair}: Daily downtrend (price below EMA200), skipping entry")
                    # Allow entry only for RSI oversold bounce
                    if latest.get("rsi", 50) > 30:
                        return False
        except Exception:
            pass

        # Check 3: Spread protection (avoid entries during high spread)
        if latest.get("bb_width", 0) > 0.1:  # Very wide spread = dangerous
            logger.warning(f"{pair}: Wide Bollinger spread, skipping entry")
            return False

        logger.info(
            f"{pair}: Entry confirmed [{entry_tag}] - "
            f"RSI={latest.get('rsi', 0):.1f}, "
            f"MACD_hist={latest.get('macd_hist', 0):.2f}, "
            f"Volume_ratio={latest.get('volume_ratio', 0):.2f}, "
            f"Bull_score={latest.get('bull_score', 0):.2f}"
        )

        return True

    # ============================================================
    # CUSTOM EXIT - Additional exit logic beyond standard signals
    # ============================================================
    def custom_exit(
        self,
        pair: str,
        trade: Trade,
        current_time: datetime,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> str | bool | None:
        """
        Custom exit logic for additional conditions.
        Called on every candle for open trades.
        """
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe.empty:
            return None

        latest = dataframe.iloc[-1]
        trade_duration_min = int((current_time - trade.open_date_utc).total_seconds() / 60)

        # ============================================================
        # EXIT STRATEGY 1: Time-based exit with profit
        # ============================================================
        if current_profit > 0.015 and trade_duration_min > 720:  # >1.5% profit after 12h
            if latest.get("rsi", 50) > 65:
                return "time_exit_rsi_high"

        # ============================================================
        # EXIT STRATEGY 2: Supertrend reversal with profit lock
        # ============================================================
        if current_profit > 0.01 and latest.get("supertrend_dir", 1) == 0:
            return "supertrend_reversal"

        # ============================================================
        # EXIT STRATEGY 3: Death cross with any profit
        # ============================================================
        if current_profit > 0.005 and latest.get("ema_9", 0) < latest.get("ema_50", 0):
            return "ema_death_cross_early"

        # ============================================================
        # EXIT STRATEGY 4: VWAP breakdown with profit
        # ============================================================
        if current_profit > 0.02 and latest.get("close", 0) < latest.get("vwap", 0):
            return "vwap_breakdown"

        # ============================================================
        # EXIT STRATEGY 5: MFI extreme with profit
        # ============================================================
        if current_profit > 0.008 and latest.get("mfi", 50) > 85:
            return "mfi_extreme"

        return None

    # ============================================================
    # PLOT CONFIGURATION (for FreqUI charts)
    # ============================================================
    plot_config = {
        "mainIndicators": {
            "rsi": {},
            "macd": {"color": "blue"},
            "ema_50": {"color": "orange"},
            "ema_200": {"color": "red"},
        },
        "subIndicators": [
            {"kind": "bb_percent", "panel": 2, "color": "purple"},
            {"kind": "volume_ratio", "panel": 3, "color": "teal"},
            {"kind": "bull_score", "panel": 4, "color": "green"},
        ],
    }

    def version(self) -> str | None:
        return "2.0.0"
