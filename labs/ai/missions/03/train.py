"""手書きの数字を読むモデルを作り、model.pkl に保存する。"""

import pickle

import numpy as np
from sklearn.tree import DecisionTreeClassifier

data = np.load("train.npz")
X, y = data["X"], data["y"]

model = DecisionTreeClassifier(random_state=0)
model.fit(X, y)
print(f"正解率: {model.score(X, y):.3f}")

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
