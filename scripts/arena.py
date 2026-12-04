"""Dados da Arena dos Modelos: treina modelos de verdade numa serie sintetica e mede o erro.

Nada aqui e escolhido a mao: o ranking sai do RMSE medido no conjunto de teste (hold-out).
Dependencias: numpy, scikit-learn.
"""
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

N, H, LAGS = 120, 24, 12


def make_series(seed=4):
    rng = np.random.default_rng(seed)
    t = np.arange(N)
    y = (50 + 0.35 * t + (t > 84) * 0.25 * (t - 84)          # tendencia com mudanca de regime
         + 12 * np.sin(2 * np.pi * t / 12) + 4 * np.sin(2 * np.pi * t / 6 + 1)
         + rng.normal(0, 3, N))
    return y


def _fourier(t):
    return np.column_stack([t, np.sin(2 * np.pi * t / 12), np.cos(2 * np.pi * t / 12),
                            np.sin(2 * np.pi * t / 6), np.cos(2 * np.pi * t / 6)])


def _lag_xy(y, start):
    X = [np.r_[y[i - LAGS:i][::-1], np.sin(2 * np.pi * i / 12), np.cos(2 * np.pi * i / 12)] for i in range(start, len(y))]
    return np.array(X), y[start:]


def _recursive(model, y_train, scaler=None, ys=None):
    hist = list(y_train)
    out = []
    for k in range(H):
        i = len(hist)
        x = np.r_[np.array(hist[-LAGS:])[::-1], np.sin(2 * np.pi * i / 12), np.cos(2 * np.pi * i / 12)].reshape(1, -1)
        if scaler is not None:
            x = scaler.transform(x)
        p = model.predict(x)[0]
        if ys is not None:
            p = p * ys[1] + ys[0]
        hist.append(p)
        out.append(p)
    return np.array(out)


def run(seed=4):
    y = make_series(seed)
    ntr = N - H
    tr, te = y[:ntr], y[ntr:]
    t = np.arange(N)
    preds = {}
    preds["Naive sazonal"] = np.array([tr[ntr - 12 + (k % 12)] for k in range(H)])
    lr = LinearRegression().fit(_fourier(t[:ntr]), tr)
    preds["Tendência + Fourier"] = lr.predict(_fourier(t[ntr:]))
    X, yy = _lag_xy(tr, LAGS)
    rf = RandomForestRegressor(n_estimators=200, random_state=0).fit(X, yy)
    preds["Random Forest"] = _recursive(rf, tr)
    gb = GradientBoostingRegressor(random_state=0).fit(X, yy)
    preds["Gradient Boosting"] = _recursive(gb, tr)
    sc = StandardScaler().fit(X)
    ys = (yy.mean(), yy.std())
    mlp = MLPRegressor(hidden_layer_sizes=(32, 16), max_iter=4000, random_state=0).fit(sc.transform(X), (yy - ys[0]) / ys[1])
    preds["Rede Neural (MLP)"] = _recursive(mlp, tr, sc, ys)
    rows = []
    for name, p in preds.items():
        rmse = float(np.sqrt(np.mean((p - te) ** 2)))
        mape = float(np.mean(np.abs((p - te) / te)) * 100)
        rows.append({"name": name, "pred": p, "rmse": rmse, "mape": mape})
    rows.sort(key=lambda r: r["rmse"])
    return y, ntr, rows


if __name__ == "__main__":
    y, ntr, rows = run()
    for r in rows:
        print(f'{r["name"]:22s} RMSE {r["rmse"]:.2f}  MAPE {r["mape"]:.1f}%')
