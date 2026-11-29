# パケットの旅

PC のブラウザで `http://shop.lab/` を開いてから、ページが届くまでの旅を、1 歩ずつ進めて見る図です。

<div class="playground" data-playground="network">
<p>この図は、サイトで開くと動きます。<a href="https://ihideck.github.io/tech-quest/network/playground/">サイトで開く</a></p>
</div>

## 見どころ

| 見るところ | 何が分かるか | 学ぶ回 |
|---|---|---|
| パケットの中身 | 送る側が封筒（ヘッダー）を重ね、受け取る側が外から順に開ける | [01 層とパケット](01-layers.md) |
| 最初の ARP | 別のサブネットへ送る前に、ゲートウェイの MAC アドレスを聞く | [02 IP アドレスとサブネット](02-ip-address.md) |
| ルーターを通るところ | TTL が 1 減り、MAC アドレスは付けかわる。IP の宛先は変わらない | [03 ルーティング](03-routing.md) |
| SYN・SYN + ACK・ACK | TCP の 3 ウェイハンドシェイクと、seq と ack の数 | [04 TCP と UDP](04-tcp-udp.md) |
| DNS と HTTP | 名前を IP アドレスに直してから、ページを頼む | [05 DNS と HTTP](05-dns-http.md) |

> [!TIP]
> 「自動で進む」を押すと、最後まで続けて進みます。キーボードの `←` と `→` でも進めます。
