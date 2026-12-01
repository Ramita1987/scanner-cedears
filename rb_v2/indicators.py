"""Pure USD OHLCV indicators; input must contain completed bars only."""
import numpy as np
import pandas as pd

def wilder(series, period=14):
    s = series.astype(float)
    out = pd.Series(np.nan, index=s.index)
    valid = s.dropna()
    if len(valid) < period:
        return out
    if not valid.index.equals(s.loc[valid.index[0]:].index):
        raise ValueError("Missing observations inside Wilder series")
    seed = valid.iloc[:period].mean()
    tail = pd.concat([pd.Series([seed], index=valid.index[period-1:period]), valid.iloc[period:]])
    out.loc[tail.index] = tail.ewm(alpha=1/period, adjust=False).mean()
    return out

def indicators(bars):
    required = ["open","high","low","close","volume"]
    if not isinstance(bars.index, pd.DatetimeIndex) or not bars.index.is_monotonic_increasing or not bars.index.is_unique:
        raise ValueError("Expected unique chronological timestamps")
    df = bars[required].astype(float).copy()
    if not np.isfinite(df.to_numpy()).all() or (df[required[:4]] <= 0).any().any() or (df.volume < 0).any():
        raise ValueError("Invalid OHLCV")
    if ((df.high < df[["open","close","low"]].max(axis=1)) | (df.low > df[["open","close","high"]].min(axis=1))).any():
        raise ValueError("Inconsistent OHLC")
    c = df.close
    df["ema20"] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    for n in (20,50,100,200):
        df[f"sma{n}"] = c.rolling(n).mean()
    delta = c.diff()
    gain, loss = wilder(delta.clip(lower=0)), wilder(-delta.clip(upper=0))
    df["rsi"] = (100 - 100/(1+gain/loss.replace(0,np.nan))).mask((loss==0)&(gain>0),100).mask((loss==0)&(gain==0),50)
    tr = pd.concat([df.high-df.low,(df.high-c.shift()).abs(),(df.low-c.shift()).abs()],axis=1).max(axis=1)
    df["atr"] = wilder(tr)
    df["relative_volume"] = df.volume / df.volume.shift().rolling(20).mean().replace(0,np.nan)
    df["resistance20"] = df.high.shift().rolling(20).max()
    df["support20"] = df.low.shift().rolling(20).min()
    return df

def relative_strength(asset, benchmark, period=20):
    aligned = pd.concat([asset.rename("asset"),benchmark.rename("benchmark")],axis=1,join="inner").dropna()
    ratio = aligned.asset / aligned.benchmark
    return ratio / ratio.shift(period) - 1
