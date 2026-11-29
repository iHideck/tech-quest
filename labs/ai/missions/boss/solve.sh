#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >train.py <<'EOF'
import csv
import pickle

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

with open("train.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
texts = [r["本文"] for r in rows]
labels = [int(r["迷惑"]) for r in rows]

model = make_pipeline(
    CountVectorizer(analyzer="char", ngram_range=(1, 3)),
    KNeighborsClassifier(n_neighbors=3),
)
X_fit, X_val, y_fit, y_val = train_test_split(
    texts, labels, test_size=0.25, random_state=0, stratify=labels
)
model.fit(X_fit, y_fit)
print(f"取っておいたメッセージでの F1: {f1_score(y_val, model.predict(X_val)):.3f}")

model.fit(texts, labels)
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
EOF
cat >filter.py <<'EOF'
import pickle
import sys

with open("model.pkl", "rb") as f:
    model = pickle.load(f)
messages = [line.rstrip("\n") for line in sys.stdin]
for label in model.predict(messages):
    print(label)
EOF
python3 train.py
python3 filter.py <inbox.txt
