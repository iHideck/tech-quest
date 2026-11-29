"""2 つの特徴量の平面を、モデルの答えで塗り分けて、ターミナルに描く。

使い方: from drawmap import draw_map
        draw_map(predict, X, y)
predict は (点の数, 2) の配列を受け取り、答えが 1 である確率を返す関数。
"""

import numpy as np

WIDTH, HEIGHT = 56, 18


def draw_map(predict, X, y, left=-1.6, right=2.6, top=1.6, bottom=-1.1):
    xs = np.linspace(left, right, WIDTH)
    ys = np.linspace(top, bottom, HEIGHT)
    grid = np.array([[a, b] for b in ys for a in xs])
    ones = np.asarray(predict(grid)).reshape(HEIGHT, WIDTH) > 0.5
    canvas = [["·" if one else " " for one in row] for row in ones]
    for (a, b), label in zip(X, np.ravel(y), strict=True):
        col = round((a - left) / (right - left) * (WIDTH - 1))
        row = round((top - b) / (top - bottom) * (HEIGHT - 1))
        if 0 <= row < HEIGHT and 0 <= col < WIDTH:
            canvas[row][col] = "o" if label else "x"
    print("+" + "-" * WIDTH + "+")
    for row in canvas:
        print("|" + "".join(row) + "|")
    print("+" + "-" * WIDTH + "+")
    print("o: 答えが 1 の点   x: 答えが 0 の点   ·: モデルが 1 と答える場所")
