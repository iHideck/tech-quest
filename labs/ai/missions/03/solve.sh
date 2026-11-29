#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >train.py <<'EOF'
"""手書きの数字を読むモデルを作り、model.pkl に保存する。"""

import pickle

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

data = np.load("train.npz")
X, y = data["X"], data["y"]

X_fit, X_val, y_fit, y_val = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
model = KNeighborsClassifier(n_neighbors=3)
model.fit(X_fit, y_fit)
print(f"取っておいた画像での正解率: {model.score(X_val, y_val):.3f}")

model.fit(X, y)
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
EOF
python3 train.py
