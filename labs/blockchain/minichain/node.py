"""チェーンを持つ小さなノード。HTTP で、ほかのノードや学ぶ人とチェーンをやりとりする。

GET  /       ノードの名前・ブロックの数・最後のブロックのハッシュ
GET  /chain  持っているチェーン（JSON）
POST /chain  チェーンを届ける。乗りかえたら、ほかのノードにも伝える
"""

from __future__ import annotations

import sys
import threading
import urllib.error
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from minichain import chain as mc

MAX_BODY = 2_000_000


def choose(current: mc.Chain, incoming: mc.Chain) -> str | None:
    """incoming に乗りかえるなら None を、乗りかえないなら理由を返す。

    ノードは「正しいチェーンのうち、いちばん長いもの」を選ぶ。持っているチェーンが正しくなければ、
    長さによらず、届いた正しいチェーンに乗りかえる。
    """
    if incoming.difficulty != current.difficulty:
        return f"難しさが、このネットワークの {current.difficulty} と合いません"
    if incoming.blocks[0].hash != current.blocks[0].hash:
        return "はじまりのブロックが、このネットワークのものとちがいます"
    for i, reason in enumerate(mc.problems(incoming)):
        if reason:
            return f"#{i} {reason}"
    if mc.is_valid(current) and len(incoming.blocks) <= len(current.blocks):
        return f"いま持っているチェーン（ブロック {len(current.blocks)} 個）より長くありません"
    return None


class Node:
    def __init__(self, name: str, path: Path, peers: list[str]) -> None:
        self.name = name
        self.path = path
        self.peers = peers
        self.chain = mc.load(path)
        self.lock = threading.Lock()

    def log(self, message: str) -> None:
        print(f"[{self.name}] {message}", flush=True)

    def status(self) -> str:
        size = len(self.chain.blocks)
        return f"{self.name}  ブロック {size} 個  最後のハッシュ {mc.short(self.chain.last.hash)}"

    def receive(self, incoming: mc.Chain) -> str | None:
        """届いたチェーンを調べ、乗りかえたら None を、断ったら理由を返す。"""
        with self.lock:
            reason = choose(self.chain, incoming)
            if reason is None:
                self.chain = incoming
                mc.save(incoming, self.path)
        size = len(incoming.blocks)
        if reason:
            self.log(f"ブロック {size} 個のチェーンが届きました → 断りました（{reason}）")
            return reason
        self.log(f"ブロック {size} 個のチェーンが届きました → 乗りかえました")
        self.tell_peers(incoming)
        return None

    def tell_peers(self, chain: mc.Chain) -> None:
        body = mc.to_json(chain).encode()
        for peer in self.peers:
            request = urllib.request.Request(
                f"{peer}/chain",
                data=body,
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            try:
                with urllib.request.urlopen(request, timeout=10) as response:
                    answer = response.read().decode().strip()
            except urllib.error.HTTPError as error:
                answer = error.read().decode().strip()
            except OSError as error:
                answer = f"届きませんでした（{error}）"
            self.log(f"{peer} に伝えました → {answer}")


def handler_for(node: Node) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/":
                self.reply(HTTPStatus.OK, node.status() + "\n")
            elif self.path == "/chain":
                self.reply(HTTPStatus.OK, mc.to_json(node.chain), "application/json")
            else:
                self.reply(HTTPStatus.NOT_FOUND, "このページはありません。/ か /chain を開きます\n")

        def do_POST(self) -> None:
            if self.path != "/chain":
                self.reply(HTTPStatus.NOT_FOUND, "チェーンは /chain に届けます\n")
                return
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= MAX_BODY:
                self.reply(HTTPStatus.BAD_REQUEST, "❌ チェーンの JSON を、本文に入れて届けます\n")
                return
            try:
                incoming = mc.from_json(self.rfile.read(size).decode())
            except ValueError as error:
                self.reply(HTTPStatus.BAD_REQUEST, f"❌ チェーンとして読めません。{error}\n")
                return
            reason = node.receive(incoming)
            if reason:
                self.reply(HTTPStatus.CONFLICT, f"❌ 受け入れません。{reason}\n")
            else:
                size = len(incoming.blocks)
                text = f"✅ ブロック {size} 個のチェーンに乗りかえ、ほかのノードにも伝えました\n"
                self.reply(HTTPStatus.OK, text)

        def reply(self, status: HTTPStatus, text: str, kind: str = "text/plain") -> None:
            body = text.encode()
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            """1 回ごとのアクセスの記録は出さない（乗りかえの記録だけを残す）。"""

    return Handler


def serve(port: int, path: Path, peers: list[str], name: str) -> int:
    node = Node(name, path, peers)
    server = ThreadingHTTPServer(("127.0.0.1", port), handler_for(node))
    node.log(f"http://127.0.0.1:{port} で待っています（ブロック {len(node.chain.blocks)} 個）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    sys.stdout.flush()
    return 0
