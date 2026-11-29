"""手書きの数字（scikit-learn の digits）を、ターミナルに文字で描く。

使い方: python3 show.py 番号...   例: python3 show.py 0 1 2
"""

import sys
import unicodedata

from sklearn.datasets import load_digits

SHADES = " .:-=+*#%@"


def draw(image):
    """8×8 のインクの濃さ（0〜16）を、濃さのちがう文字の 8 行にする"""
    rows = []
    for r in range(8):
        cells = image[r * 8 : (r + 1) * 8]
        rows.append("".join(SHADES[round(v / 16 * (len(SHADES) - 1))] * 2 for v in cells))
    return "|" + "|\n|".join(rows) + "|"


def pad(text, width):
    """全角の文字を 2 けたと数えて、右を空白で埋める"""
    used = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)
    return text + " " * (width - used)


digits = load_digits()
numbers = [int(i) for i in sys.argv[1:]]
pictures = [draw(digits.data[i]).splitlines() for i in numbers]
print("   ".join(pad(f"{i} 番（答え {digits.target[i]}）", 18) for i in numbers).rstrip())
for r in range(8):
    print("   ".join(picture[r] for picture in pictures))
