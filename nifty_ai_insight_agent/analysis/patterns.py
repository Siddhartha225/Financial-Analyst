from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


@dataclass(frozen=True)
class PatternSignal:
    name: str
    direction: str
    strength: str
    description: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def detect_patterns(indicator_data: pd.DataFrame) -> list[dict[str, str]]:
    signals: list[PatternSignal] = []
    latest = indicator_data.iloc[-1]
    previous = indicator_data.iloc[-2]
    close = float(latest["close"])

    sma_20 = latest.get("sma_20")
    sma_50 = latest.get("sma_50")
    prev_sma_20 = previous.get("sma_20")
    prev_sma_50 = previous.get("sma_50")

    if pd.notna(sma_20) and pd.notna(sma_50):
        if close > sma_20 > sma_50:
            signals.append(
                PatternSignal(
                    "uptrend_alignment",
                    "bullish",
                    "medium",
                    "Close is above the 20-day average, which is above the 50-day average.",
                )
            )
        elif close < sma_20 < sma_50:
            signals.append(
                PatternSignal(
                    "downtrend_alignment",
                    "bearish",
                    "medium",
                    "Close is below the 20-day average, which is below the 50-day average.",
                )
            )

    if all(pd.notna(value) for value in (sma_20, sma_50, prev_sma_20, prev_sma_50)):
        if prev_sma_20 <= prev_sma_50 and sma_20 > sma_50:
            signals.append(
                PatternSignal(
                    "golden_cross",
                    "bullish",
                    "high",
                    "The 20-day average crossed above the 50-day average.",
                )
            )
        elif prev_sma_20 >= prev_sma_50 and sma_20 < sma_50:
            signals.append(
                PatternSignal(
                    "death_cross",
                    "bearish",
                    "high",
                    "The 20-day average crossed below the 50-day average.",
                )
            )

    rsi = latest.get("rsi_14")
    if pd.notna(rsi):
        if rsi >= 70:
            signals.append(
                PatternSignal(
                    "overbought_rsi",
                    "bearish",
                    "medium",
                    "RSI is above 70, indicating stretched upside momentum.",
                )
            )
        elif rsi <= 30:
            signals.append(
                PatternSignal(
                    "oversold_rsi",
                    "bullish",
                    "medium",
                    "RSI is below 30, indicating stretched downside momentum.",
                )
            )

    upper = latest.get("bollinger_upper")
    lower = latest.get("bollinger_lower")
    if pd.notna(upper) and close > float(upper):
        signals.append(
            PatternSignal(
                "bollinger_upper_breakout",
                "bullish",
                "medium",
                "Close is above the upper Bollinger Band.",
            )
        )
    elif pd.notna(lower) and close < float(lower):
        signals.append(
            PatternSignal(
                "bollinger_lower_breakdown",
                "bearish",
                "medium",
                "Close is below the lower Bollinger Band.",
            )
        )

    high_20 = indicator_data["high"].tail(20).max()
    low_20 = indicator_data["low"].tail(20).min()
    if close >= float(high_20) * 0.995:
        signals.append(
            PatternSignal(
                "near_20_day_resistance_breakout",
                "bullish",
                "low",
                "Close is near the highest price from the last 20 sessions.",
            )
        )
    if close <= float(low_20) * 1.005:
        signals.append(
            PatternSignal(
                "near_20_day_support_breakdown",
                "bearish",
                "low",
                "Close is near the lowest price from the last 20 sessions.",
            )
        )

    macd = latest.get("macd")
    macd_signal = latest.get("macd_signal")
    prev_macd = previous.get("macd")
    prev_macd_signal = previous.get("macd_signal")
    if all(pd.notna(value) for value in (macd, macd_signal, prev_macd, prev_macd_signal)):
        if prev_macd <= prev_macd_signal and macd > macd_signal:
            signals.append(
                PatternSignal(
                    "macd_bullish_crossover",
                    "bullish",
                    "medium",
                    "MACD crossed above its signal line.",
                )
            )
        elif prev_macd >= prev_macd_signal and macd < macd_signal:
            signals.append(
                PatternSignal(
                    "macd_bearish_crossover",
                    "bearish",
                    "medium",
                    "MACD crossed below its signal line.",
                )
            )

    return [signal.to_dict() for signal in signals]

