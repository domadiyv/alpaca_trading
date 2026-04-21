import numpy as np
import pandas as pd


def summarize(equity: pd.Series, starting_cash: float) -> dict:
    if equity.empty:
        return {"total_return": 0.0, "sharpe": 0.0, "max_drawdown": 0.0, "bars": 0}

    final = float(equity.iloc[-1])
    total_return = (final / starting_cash) - 1.0

    returns = equity.pct_change().dropna()
    sharpe = 0.0
    if len(returns) > 1 and returns.std() > 0:
        # Annualization: assume daily bars; scale if you change timeframe.
        sharpe = float(np.sqrt(252) * returns.mean() / returns.std())

    running_max = equity.cummax()
    drawdown = (equity - running_max) / running_max
    max_dd = float(drawdown.min()) if not drawdown.empty else 0.0

    return {
        "bars": int(len(equity)),
        "final_equity": final,
        "total_return": total_return,
        "sharpe": sharpe,
        "max_drawdown": max_dd,
    }
