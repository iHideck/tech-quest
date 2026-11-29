"""XOR を学ぶ、小さなニューラルネットワーク。設定は config.toml から読む。"""

import tomllib

import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
Y = np.array([[0], [1], [1], [0]], dtype=float)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def train(X, y, hidden, lr, epochs, seed, show=False):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, 1, (X.shape[1], hidden))
    b1 = np.zeros(hidden)
    W2 = rng.normal(0, 1, (hidden, 1))
    b2 = np.zeros(1)
    for epoch in range(1, epochs + 1):
        h = np.tanh(X @ W1 + b1)
        out = sigmoid(h @ W2 + b2)
        d_out = (y - out) / len(X)
        d_h = (d_out @ W2.T) * (1 - h**2)
        W2 -= lr * h.T @ d_out
        b2 -= lr * d_out.sum(axis=0)
        W1 -= lr * X.T @ d_h
        b1 -= lr * d_h.sum(axis=0)
        if show and (epoch == 1 or epoch % max(1, epochs // 5) == 0):
            p = np.clip(out, 1e-12, 1 - 1e-12)
            loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
            print(f"{epoch:5d} 回目  誤差 {loss:.4f}")
    return W1, b1, W2, b2


def predict(params, X):
    W1, b1, W2, b2 = params
    return sigmoid(np.tanh(X @ W1 + b1) @ W2 + b2)


if __name__ == "__main__":
    with open("config.toml", "rb") as f:
        config = tomllib.load(f)
    hidden, lr, epochs = config["hidden"], config["learning_rate"], config["epochs"]
    params = train(X, Y, hidden, lr, epochs, seed=0, show=True)
    for x, answer, p in zip(X, Y, predict(params, X), strict=True):
        mark = "○" if (p[0] > 0.5) == (answer[0] == 1) else "×"
        print(f"入力 {x.astype(int)}  正解 {int(answer[0])}  出力 {p[0]:.3f}  {mark}")
