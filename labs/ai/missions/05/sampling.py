"""言語モデルが次の文字を選ぶときの、温度付きのソフトマックスと、top-k のサンプリング。"""


def softmax(logits, temperature=1.0):
    """点数の並び logits を、温度で調整した確率の並びにする（合計は 1）。

    logits に 1000 のような大きな数があっても、あふれずに計算できるようにする。
    """
    raise NotImplementedError("softmax を書きましょう")


def sample_top_k(logits, k, temperature, rng):
    """点数の高い k 個だけを候補に残し、温度付きの確率で 1 つ選んで、その番号を返す。

    rng は numpy の乱数の道具（np.random.default_rng() で作ったもの）。
    """
    raise NotImplementedError("sample_top_k を書きましょう")
