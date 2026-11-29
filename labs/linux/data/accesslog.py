#!/usr/bin/env python3
"""作り物のアクセスログ（Web サーバーが、来たリクエストを 1 行ずつ書く記録）を作る。

使い方:
  python3 accesslog.py lesson > access.log      レッスン 02 のログ。何度作っても同じ中身になる
  python3 accesslog.py mission <ログ> <記録先>  ミッション linux-02 のログ。毎回ちがう

どちらのログにも、わなを 2 つ入れる。
  - 見張りの /status は、状態コードが 200 で、大きさが 404。grep 404 だけだと数えてしまう
  - 犯人の IP と頭が同じ IP（203.0.113.4 と 203.0.113.45 など）。grep 203.0.113.4 だけだと両方拾う
"""

from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

SIZES = {
    "/": 5120,
    "/products": 8240,
    "/products/tea": 6312,
    "/products/coffee": 6577,
    "/about": 2911,
    "/cart": 3022,
    "/css/style.css": 1873,
    "/images/logo.png": 15360,
    "/robots.txt": 68,
}
# ふつうの客がページを見る重み。いちばん見られるページが 1 つに決まるよう、差を付けておく
WEIGHTS = {
    "/": 9,
    "/products": 6,
    "/products/tea": 5,
    "/products/coffee": 3,
    "/about": 1,
    "/cart": 2,
    "/css/style.css": 3,
    "/images/logo.png": 3,
}
SCAN_PATHS = [
    "/wp-login.php",
    "/.env",
    "/admin.php",
    "/phpmyadmin/",
    "/config.php",
    "/.git/config",
    "/backup.zip",
    "/wp-admin/",
    "/xmlrpc.php",
    "/server-status",
    "/old/",
    "/test.php",
]
NOT_FOUND_SIZE = 162
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


@dataclass(frozen=True)
class Request:
    ip: str
    method: str
    path: str
    status: int
    size: int


def page(rng: random.Random, ip: str) -> Request:
    path = rng.choices(list(WEIGHTS), weights=list(WEIGHTS.values()))[0]
    return Request(ip, "GET", path, 200, SIZES[path])


def missing(ip: str, path: str) -> Request:
    return Request(ip, "GET", path, 404, NOT_FOUND_SIZE)


def customer(rng: random.Random, ip: str, count: int, typos: list[str]) -> list[Request]:
    """ふつうの客。ページを見て回り、ときどきカートに入れる。typos は打ちまちがえた道（404）"""
    requests = [missing(ip, path) for path in typos]
    while len(requests) < count:
        if rng.random() < 0.08:
            requests.append(Request(ip, "POST", "/api/cart", 200, 64))
        else:
            requests.append(page(rng, ip))
    return requests


def scanner(rng: random.Random, ip: str, misses: int, visits: int) -> list[Request]:
    """ありもしないページを片っ端から試す、のぞき見のアクセス"""
    paths = [SCAN_PATHS[i % len(SCAN_PATHS)] for i in range(misses)]
    found = [Request(ip, "GET", "/robots.txt", 200, SIZES["/robots.txt"])]
    found += [page(rng, ip) for _ in range(visits - 1)]
    return [missing(ip, path) for path in paths] + found


def monitor(ip: str, count: int) -> list[Request]:
    """お店が動いているかを見張る係。/status の返事は、いつも 404 バイト"""
    return [Request(ip, "GET", "/status", 200, 404) for _ in range(count)]


def failed_cart(ip: str) -> Request:
    return Request(ip, "POST", "/api/cart", 500, 512)


def render(rng: random.Random, requests: list[Request], start: datetime, gap: int) -> str:
    rng.shuffle(requests)
    lines = []
    when = start
    for r in requests:
        when += timedelta(seconds=rng.randint(1, gap))
        stamp = f"{when:%d}/{MONTHS[when.month - 1]}/{when:%Y:%H:%M:%S} +0900"
        lines.append(f'{r.ip} - - [{stamp}] "{r.method} {r.path} HTTP/1.1" {r.status} {r.size}')
    return "\n".join(lines) + "\n"


def lesson() -> str:
    rng = random.Random(7)
    requests = (
        customer(rng, "192.0.2.10", 43, ["/prodcts"])
        + customer(rng, "192.0.2.23", 30, ["/products/juice", "/sale"])
        + customer(rng, "198.51.100.7", 23, [])
        + customer(rng, "198.51.100.77", 16, [])
        + scanner(rng, "203.0.113.5", 10, 2)
        + scanner(rng, "198.51.100.42", 5, 2)
        + monitor("203.0.113.99", 20)
        + customer(rng, "192.0.2.55", 14, [])
        + customer(rng, "203.0.113.21", 11, [])
        + customer(rng, "198.51.100.3", 11, [])
        + customer(rng, "192.0.2.88", 10, [])
        + [failed_cart("192.0.2.10"), failed_cart("203.0.113.21"), failed_cart("198.51.100.3")]
    )
    return render(rng, requests, datetime(2026, 3, 10, 9, 0, 0), 40)


def mission(log: Path, answers: Path) -> None:
    rng = random.Random()
    prefix = rng.choice(["192.0.2.", "198.51.100.", "203.0.113."])
    last = rng.randint(2, 25)
    culprit = f"{prefix}{last}"
    sibling = f"{prefix}{last * 10 + rng.randint(0, 5)}"
    taken = {culprit, sibling}

    def stranger() -> str:
        while True:
            ip = rng.choice(["192.0.2.", "198.51.100.", "203.0.113."]) + str(rng.randint(26, 254))
            if ip not in taken and not ip.startswith(culprit):
                taken.add(ip)
                return ip

    hits = rng.randint(24, 36)
    runner_up, watcher, busiest = stranger(), stranger(), stranger()
    requests = (
        scanner(rng, culprit, hits, rng.randint(3, 8))
        + scanner(rng, runner_up, hits - rng.randint(4, 9), rng.randint(2, 6))
        + monitor(watcher, hits + rng.randint(10, 30))
        + customer(rng, sibling, rng.randint(40, 70), rng.sample(SCAN_PATHS, rng.randint(2, 5)))
        + customer(rng, busiest, rng.randint(250, 350), ["/prodcts"])
    )
    for _ in range(40):
        ip = stranger()
        typos = rng.sample(["/prodcts", "/sale", "/products/juice"], rng.randint(0, 2))
        requests += customer(rng, ip, rng.randint(15, 70), typos)
        if rng.random() < 0.1:
            requests.append(failed_cart(ip))
    yesterday = datetime.now() - timedelta(days=1)
    start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
    log.write_text(render(rng, requests, start, 50), encoding="utf-8")
    for name, value in [
        ("culprit", culprit),
        ("runner_up", runner_up),
        ("watcher", watcher),
        ("busiest", busiest),
        ("sibling", sibling),
    ]:
        (answers / name).write_text(value + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if argv == ["lesson"]:
        sys.stdout.write(lesson())
        return 0
    if len(argv) == 3 and argv[0] == "mission":
        mission(Path(argv[1]), Path(argv[2]))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
