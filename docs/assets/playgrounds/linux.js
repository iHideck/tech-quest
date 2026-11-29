// 遊べる図「パイプラインを組み立てる」。アクセスログに grep・cut・sort などを順につなぎ、各段の出力をその場で見せる

// labs/linux/data/access.log と同じ中身にする。ターミナルで同じコマンドを打つと、同じ結果が出るように
const LOG = `203.0.113.99 - - [10/Mar/2026:09:00:21 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.21 - - [10/Mar/2026:09:00:53 +0900] "GET /products/tea HTTP/1.1" 200 6312
203.0.113.21 - - [10/Mar/2026:09:01:03 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.7 - - [10/Mar/2026:09:01:22 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:02:02 +0900] "POST /api/cart HTTP/1.1" 200 64
198.51.100.7 - - [10/Mar/2026:09:02:12 +0900] "POST /api/cart HTTP/1.1" 200 64
203.0.113.5 - - [10/Mar/2026:09:02:15 +0900] "GET /.env HTTP/1.1" 404 162
198.51.100.3 - - [10/Mar/2026:09:02:48 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.3 - - [10/Mar/2026:09:03:16 +0900] "GET /about HTTP/1.1" 200 2911
192.0.2.23 - - [10/Mar/2026:09:03:49 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:03:58 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:04:32 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:05:05 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.7 - - [10/Mar/2026:09:05:42 +0900] "GET /products HTTP/1.1" 200 8240
203.0.113.99 - - [10/Mar/2026:09:05:44 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.23 - - [10/Mar/2026:09:06:22 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.42 - - [10/Mar/2026:09:06:37 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.88 - - [10/Mar/2026:09:06:43 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
203.0.113.99 - - [10/Mar/2026:09:06:45 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.55 - - [10/Mar/2026:09:06:48 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.10 - - [10/Mar/2026:09:06:57 +0900] "GET /products HTTP/1.1" 200 8240
203.0.113.99 - - [10/Mar/2026:09:07:21 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.88 - - [10/Mar/2026:09:07:28 +0900] "GET /cart HTTP/1.1" 200 3022
192.0.2.10 - - [10/Mar/2026:09:07:53 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.10 - - [10/Mar/2026:09:08:22 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.77 - - [10/Mar/2026:09:08:58 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.7 - - [10/Mar/2026:09:09:02 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.10 - - [10/Mar/2026:09:09:04 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.23 - - [10/Mar/2026:09:09:39 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.3 - - [10/Mar/2026:09:09:55 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.23 - - [10/Mar/2026:09:10:27 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.77 - - [10/Mar/2026:09:10:44 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.21 - - [10/Mar/2026:09:10:45 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:11:15 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.23 - - [10/Mar/2026:09:11:20 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.7 - - [10/Mar/2026:09:11:53 +0900] "GET /css/style.css HTTP/1.1" 200 1873
198.51.100.77 - - [10/Mar/2026:09:12:28 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.88 - - [10/Mar/2026:09:12:34 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.99 - - [10/Mar/2026:09:13:08 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.99 - - [10/Mar/2026:09:13:13 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.21 - - [10/Mar/2026:09:13:44 +0900] "POST /api/cart HTTP/1.1" 500 512
192.0.2.10 - - [10/Mar/2026:09:14:01 +0900] "GET /prodcts HTTP/1.1" 404 162
192.0.2.55 - - [10/Mar/2026:09:14:06 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:14:23 +0900] "GET /products/coffee HTTP/1.1" 200 6577
192.0.2.23 - - [10/Mar/2026:09:14:39 +0900] "GET /products/coffee HTTP/1.1" 200 6577
192.0.2.10 - - [10/Mar/2026:09:14:53 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.7 - - [10/Mar/2026:09:15:08 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:15:38 +0900] "GET /cart HTTP/1.1" 200 3022
192.0.2.23 - - [10/Mar/2026:09:16:10 +0900] "GET /products HTTP/1.1" 200 8240
203.0.113.99 - - [10/Mar/2026:09:16:35 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.10 - - [10/Mar/2026:09:16:40 +0900] "GET /css/style.css HTTP/1.1" 200 1873
203.0.113.99 - - [10/Mar/2026:09:17:11 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.99 - - [10/Mar/2026:09:17:30 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.99 - - [10/Mar/2026:09:17:33 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.5 - - [10/Mar/2026:09:18:13 +0900] "GET /server-status HTTP/1.1" 404 162
198.51.100.77 - - [10/Mar/2026:09:18:26 +0900] "GET /css/style.css HTTP/1.1" 200 1873
198.51.100.77 - - [10/Mar/2026:09:18:31 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.5 - - [10/Mar/2026:09:19:10 +0900] "GET /robots.txt HTTP/1.1" 200 68
192.0.2.10 - - [10/Mar/2026:09:19:20 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.5 - - [10/Mar/2026:09:19:42 +0900] "GET /config.php HTTP/1.1" 404 162
192.0.2.10 - - [10/Mar/2026:09:19:59 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.55 - - [10/Mar/2026:09:20:19 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:20:59 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.7 - - [10/Mar/2026:09:21:36 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.10 - - [10/Mar/2026:09:21:45 +0900] "GET /products/coffee HTTP/1.1" 200 6577
203.0.113.5 - - [10/Mar/2026:09:21:46 +0900] "GET /admin.php HTTP/1.1" 404 162
203.0.113.5 - - [10/Mar/2026:09:22:17 +0900] "GET /xmlrpc.php HTTP/1.1" 404 162
198.51.100.77 - - [10/Mar/2026:09:22:21 +0900] "GET /cart HTTP/1.1" 200 3022
198.51.100.7 - - [10/Mar/2026:09:22:53 +0900] "GET /about HTTP/1.1" 200 2911
192.0.2.23 - - [10/Mar/2026:09:23:11 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.42 - - [10/Mar/2026:09:23:18 +0900] "GET /robots.txt HTTP/1.1" 200 68
198.51.100.3 - - [10/Mar/2026:09:23:32 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.88 - - [10/Mar/2026:09:24:04 +0900] "GET /products/coffee HTTP/1.1" 200 6577
192.0.2.10 - - [10/Mar/2026:09:24:23 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:24:57 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.77 - - [10/Mar/2026:09:25:16 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.7 - - [10/Mar/2026:09:25:46 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.3 - - [10/Mar/2026:09:26:16 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.55 - - [10/Mar/2026:09:26:46 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.23 - - [10/Mar/2026:09:26:54 +0900] "GET /cart HTTP/1.1" 200 3022
192.0.2.23 - - [10/Mar/2026:09:27:30 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:27:43 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.77 - - [10/Mar/2026:09:28:03 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.42 - - [10/Mar/2026:09:28:09 +0900] "GET /phpmyadmin/ HTTP/1.1" 404 162
192.0.2.23 - - [10/Mar/2026:09:28:40 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.23 - - [10/Mar/2026:09:28:42 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.88 - - [10/Mar/2026:09:29:01 +0900] "GET /products/tea HTTP/1.1" 200 6312
203.0.113.5 - - [10/Mar/2026:09:29:31 +0900] "GET /cart HTTP/1.1" 200 3022
203.0.113.21 - - [10/Mar/2026:09:29:36 +0900] "GET /products HTTP/1.1" 200 8240
203.0.113.21 - - [10/Mar/2026:09:30:09 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.42 - - [10/Mar/2026:09:30:38 +0900] "GET /.env HTTP/1.1" 404 162
203.0.113.99 - - [10/Mar/2026:09:30:56 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.10 - - [10/Mar/2026:09:31:21 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.10 - - [10/Mar/2026:09:31:35 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:31:49 +0900] "GET /sale HTTP/1.1" 404 162
192.0.2.88 - - [10/Mar/2026:09:31:54 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.99 - - [10/Mar/2026:09:32:32 +0900] "GET /status HTTP/1.1" 200 404
203.0.113.21 - - [10/Mar/2026:09:32:38 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.88 - - [10/Mar/2026:09:32:48 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.3 - - [10/Mar/2026:09:33:22 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.10 - - [10/Mar/2026:09:33:39 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.55 - - [10/Mar/2026:09:34:03 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.77 - - [10/Mar/2026:09:34:12 +0900] "POST /api/cart HTTP/1.1" 200 64
203.0.113.5 - - [10/Mar/2026:09:34:51 +0900] "GET /phpmyadmin/ HTTP/1.1" 404 162
198.51.100.77 - - [10/Mar/2026:09:35:24 +0900] "GET /products/coffee HTTP/1.1" 200 6577
198.51.100.7 - - [10/Mar/2026:09:35:42 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.10 - - [10/Mar/2026:09:35:50 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.10 - - [10/Mar/2026:09:36:14 +0900] "GET /products/tea HTTP/1.1" 200 6312
203.0.113.21 - - [10/Mar/2026:09:36:29 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.10 - - [10/Mar/2026:09:37:01 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.99 - - [10/Mar/2026:09:37:33 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.10 - - [10/Mar/2026:09:37:59 +0900] "GET /products/coffee HTTP/1.1" 200 6577
203.0.113.99 - - [10/Mar/2026:09:38:01 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.10 - - [10/Mar/2026:09:38:12 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:38:13 +0900] "GET /cart HTTP/1.1" 200 3022
198.51.100.42 - - [10/Mar/2026:09:38:45 +0900] "GET /config.php HTTP/1.1" 404 162
192.0.2.10 - - [10/Mar/2026:09:39:14 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.55 - - [10/Mar/2026:09:39:40 +0900] "GET /products/coffee HTTP/1.1" 200 6577
198.51.100.7 - - [10/Mar/2026:09:40:00 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:40:10 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.10 - - [10/Mar/2026:09:40:37 +0900] "POST /api/cart HTTP/1.1" 500 512
203.0.113.5 - - [10/Mar/2026:09:41:00 +0900] "GET /backup.zip HTTP/1.1" 404 162
192.0.2.23 - - [10/Mar/2026:09:41:25 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.23 - - [10/Mar/2026:09:41:46 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:41:54 +0900] "GET /products/juice HTTP/1.1" 404 162
192.0.2.10 - - [10/Mar/2026:09:42:16 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.55 - - [10/Mar/2026:09:42:17 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:42:38 +0900] "GET /cart HTTP/1.1" 200 3022
192.0.2.55 - - [10/Mar/2026:09:43:00 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:43:26 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.88 - - [10/Mar/2026:09:43:34 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.55 - - [10/Mar/2026:09:43:47 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
203.0.113.99 - - [10/Mar/2026:09:43:48 +0900] "GET /status HTTP/1.1" 200 404
198.51.100.3 - - [10/Mar/2026:09:44:07 +0900] "GET /products HTTP/1.1" 200 8240
203.0.113.21 - - [10/Mar/2026:09:44:24 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.23 - - [10/Mar/2026:09:44:48 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.10 - - [10/Mar/2026:09:44:53 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.99 - - [10/Mar/2026:09:45:19 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.55 - - [10/Mar/2026:09:45:44 +0900] "GET /about HTTP/1.1" 200 2911
192.0.2.10 - - [10/Mar/2026:09:46:22 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:46:27 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.10 - - [10/Mar/2026:09:46:51 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.7 - - [10/Mar/2026:09:47:19 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.42 - - [10/Mar/2026:09:47:37 +0900] "GET /admin.php HTTP/1.1" 404 162
192.0.2.55 - - [10/Mar/2026:09:47:41 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
203.0.113.99 - - [10/Mar/2026:09:47:59 +0900] "GET /status HTTP/1.1" 200 404
192.0.2.10 - - [10/Mar/2026:09:48:06 +0900] "GET /products/coffee HTTP/1.1" 200 6577
198.51.100.3 - - [10/Mar/2026:09:48:10 +0900] "POST /api/cart HTTP/1.1" 500 512
192.0.2.23 - - [10/Mar/2026:09:48:29 +0900] "GET /products/coffee HTTP/1.1" 200 6577
198.51.100.77 - - [10/Mar/2026:09:48:39 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.10 - - [10/Mar/2026:09:48:55 +0900] "GET /products/coffee HTTP/1.1" 200 6577
192.0.2.55 - - [10/Mar/2026:09:49:13 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.23 - - [10/Mar/2026:09:49:41 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:50:14 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.23 - - [10/Mar/2026:09:50:35 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:50:48 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.10 - - [10/Mar/2026:09:51:12 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.10 - - [10/Mar/2026:09:51:40 +0900] "GET /about HTTP/1.1" 200 2911
192.0.2.23 - - [10/Mar/2026:09:51:42 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.10 - - [10/Mar/2026:09:52:08 +0900] "GET /products HTTP/1.1" 200 8240
192.0.2.10 - - [10/Mar/2026:09:52:44 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.3 - - [10/Mar/2026:09:53:20 +0900] "GET /cart HTTP/1.1" 200 3022
198.51.100.7 - - [10/Mar/2026:09:53:34 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.55 - - [10/Mar/2026:09:53:40 +0900] "POST /api/cart HTTP/1.1" 200 64
203.0.113.99 - - [10/Mar/2026:09:53:44 +0900] "GET /status HTTP/1.1" 200 404
198.51.100.7 - - [10/Mar/2026:09:54:11 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.77 - - [10/Mar/2026:09:54:40 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.21 - - [10/Mar/2026:09:55:20 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.5 - - [10/Mar/2026:09:55:29 +0900] "GET /wp-login.php HTTP/1.1" 404 162
203.0.113.5 - - [10/Mar/2026:09:55:48 +0900] "GET /.git/config HTTP/1.1" 404 162
203.0.113.99 - - [10/Mar/2026:09:56:20 +0900] "GET /status HTTP/1.1" 200 404
198.51.100.3 - - [10/Mar/2026:09:56:24 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:57:00 +0900] "POST /api/cart HTTP/1.1" 200 64
192.0.2.88 - - [10/Mar/2026:09:57:09 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.10 - - [10/Mar/2026:09:57:20 +0900] "GET /cart HTTP/1.1" 200 3022
198.51.100.7 - - [10/Mar/2026:09:57:51 +0900] "GET /css/style.css HTTP/1.1" 200 1873
198.51.100.7 - - [10/Mar/2026:09:58:18 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:09:58:40 +0900] "GET /css/style.css HTTP/1.1" 200 1873
198.51.100.77 - - [10/Mar/2026:09:58:59 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.7 - - [10/Mar/2026:09:59:19 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
198.51.100.77 - - [10/Mar/2026:09:59:36 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.99 - - [10/Mar/2026:09:59:53 +0900] "GET /status HTTP/1.1" 200 404
198.51.100.77 - - [10/Mar/2026:10:00:19 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.3 - - [10/Mar/2026:10:00:35 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.88 - - [10/Mar/2026:10:00:55 +0900] "GET /products/tea HTTP/1.1" 200 6312
192.0.2.23 - - [10/Mar/2026:10:01:26 +0900] "GET / HTTP/1.1" 200 5120
203.0.113.21 - - [10/Mar/2026:10:02:02 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.10 - - [10/Mar/2026:10:02:28 +0900] "GET / HTTP/1.1" 200 5120
198.51.100.42 - - [10/Mar/2026:10:02:36 +0900] "GET /wp-login.php HTTP/1.1" 404 162
198.51.100.77 - - [10/Mar/2026:10:02:47 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
192.0.2.10 - - [10/Mar/2026:10:02:58 +0900] "GET / HTTP/1.1" 200 5120
192.0.2.23 - - [10/Mar/2026:10:03:03 +0900] "GET /products/tea HTTP/1.1" 200 6312
203.0.113.5 - - [10/Mar/2026:10:03:17 +0900] "GET /wp-admin/ HTTP/1.1" 404 162
192.0.2.10 - - [10/Mar/2026:10:03:50 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.23 - - [10/Mar/2026:10:04:22 +0900] "GET /cart HTTP/1.1" 200 3022
192.0.2.10 - - [10/Mar/2026:10:04:58 +0900] "GET /products/tea HTTP/1.1" 200 6312
198.51.100.7 - - [10/Mar/2026:10:05:13 +0900] "GET /cart HTTP/1.1" 200 3022
203.0.113.21 - - [10/Mar/2026:10:05:42 +0900] "GET /css/style.css HTTP/1.1" 200 1873
192.0.2.55 - - [10/Mar/2026:10:06:04 +0900] "GET /products HTTP/1.1" 200 8240
198.51.100.3 - - [10/Mar/2026:10:06:33 +0900] "GET /images/logo.png HTTP/1.1" 200 15360
`;

export const LOG_LINES = LOG.trimEnd().split("\n");

// ---- 計算（画面に触らない） ----

class StageError extends Error {}

function stripQuotes(text) {
  const match = text.match(/^(['"])(.*)\1$/s);
  return match ? match[2] : text;
}

// GNU grep の拡張のうち、図では扱わない書き方（\| \+ \( \{ \< \b \w や、後方参照の \1 など）
const UNSUPPORTED = new Set([..."|+?(){}<>bBwWsS`'0123456789"]);

// [ ] の中を読む。1 文字を受け取って真偽を返す test と、] の次の位置を返す
function bracket(chars, start) {
  let i = start + 1;
  const negate = chars[i] === "^";
  if (negate) i++;
  const ranges = [];
  for (let first = true; i < chars.length && (chars[i] !== "]" || first); first = false) {
    if (chars[i] === "[" && [":", "=", "."].includes(chars[i + 1])) {
      throw new StageError("図の grep では [[:digit:]] のような書き方は使えません。[0-9] のように書きます");
    }
    if (chars[i + 1] === "-" && i + 2 < chars.length && chars[i + 2] !== "]") {
      ranges.push([chars[i], chars[i + 2]]);
      i += 3;
    } else {
      ranges.push([chars[i], chars[i]]);
      i += 1;
    }
  }
  if (i >= chars.length) throw new StageError("[ を ] で閉じましょう");
  const test = (ch) => ranges.some(([low, high]) => ch >= low && ch <= high) !== negate;
  return { test, next: i + 1 };
}

// grep の基本の正規表現のうち ^ $ . * [ ] \ だけを読み、1 行を左から 1 回なめて判定する関数を返す。
// JavaScript の正規表現に渡すと、.*.*.* のような入力で何十秒も固まるので、自分で状態をたどる
export function grepMatcher(pattern) {
  const chars = [...pattern];
  const atoms = [];
  let anchoredStart = false;
  let anchoredEnd = false;
  for (let i = 0; i < chars.length; i++) {
    const c = chars[i];
    if (c === "^" && i === 0) {
      anchoredStart = true;
    } else if (c === "$" && i === chars.length - 1) {
      anchoredEnd = true;
    } else if (c === "*" && atoms.length > 0) {
      atoms.at(-1).star = true;
    } else if (c === "\\") {
      const next = chars[++i];
      if (next === undefined) throw new StageError("最後の \\ の後ろに、文字が要ります");
      if (UNSUPPORTED.has(next)) throw new StageError(`図の grep では \\${next} は使えません`);
      atoms.push({ test: (ch) => ch === next, star: false });
    } else if (c === ".") {
      atoms.push({ test: () => true, star: false });
    } else if (c === "[") {
      const { test, next } = bracket(chars, i);
      atoms.push({ test, star: false });
      i = next - 1;
    } else {
      atoms.push({ test: (ch) => ch === c, star: false });
    }
  }
  const end = atoms.length;
  const close = (states) => {
    const out = new Set(states);
    for (const s of out) if (s < end && atoms[s].star) out.add(s + 1);
    return out;
  };
  return (line) => {
    let current = close([0]);
    if (!anchoredEnd && current.has(end)) return true;
    for (const ch of line) {
      const moved = [];
      for (const s of current) if (s < end && atoms[s].test(ch)) moved.push(atoms[s].star ? s : s + 1);
      current = close(anchoredStart ? moved : [...moved, 0]);
      if (!anchoredEnd && current.has(end)) return true;
      if (current.size === 0) return false;
    }
    return current.has(end);
  };
}

function quote(text) {
  if (/^[A-Za-z0-9._/-]+$/.test(text)) return text;
  return `'${text.replace(/'/g, `'\\''`)}'`;
}

// cut の -f の書き方（1、1,9、2-4、3-）を、欄の番号を受け取って真偽を返す関数にする
function fieldPicker(spec) {
  const ranges = spec.split(",").map((part) => {
    const match = part.match(/^(\d*)(-?)(\d*)$/);
    if (!match || (!match[1] && !match[3])) throw new StageError("欄の番号を、1 や 1,9 のように書きます");
    const from = match[1] ? Number(match[1]) : 1;
    const to = match[2] ? (match[3] ? Number(match[3]) : Infinity) : from;
    if (from < 1 || to < from) throw new StageError("欄の番号は 1 から数えます");
    return [from, to];
  });
  return (n) => ranges.some(([from, to]) => n >= from && n <= to);
}

const fieldsOf = (s) => s.fields.replace(/\s+/g, "");

// sort -n と同じく、行の頭の数（空白は飛ばす）で比べる。数が無い行は 0
function leadingNumber(line) {
  const match = line.match(/^\s*(-?\d+(?:\.\d+)?)/);
  return match ? Number(match[1]) : 0;
}

const byText = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

function count(value) {
  if (!/^\d+$/.test(String(value).trim())) throw new StageError("行の数を、0・3・10 のような数で書きます");
  return Number(value);
}

// コマンドの表。shell はターミナルでの書き方、run は「行の並び → 行の並び」
export const COMMANDS = {
  grep: {
    shell: (s) => {
      const pattern = stripQuotes(s.pattern);
      return `grep ${s.invert ? "-v " : ""}${pattern.startsWith("-") ? "-e " : ""}${quote(pattern)}`;
    },
    run: (lines, s) => {
      const matches = grepMatcher(stripQuotes(s.pattern));
      return lines.filter((line) => matches(line) !== s.invert);
    },
  },
  cut: {
    shell: (s) => `cut -d' ' -f${fieldsOf(s)}`,
    run: (lines, s) => {
      const pick = fieldPicker(fieldsOf(s));
      return lines.map((line) =>
        line.includes(" ")
          ? line
              .split(" ")
              .filter((_, i) => pick(i + 1))
              .join(" ")
          : line,
      );
    },
  },
  sort: {
    shell: (s) => `sort${s.flags ? ` ${s.flags}` : ""}`,
    run: (lines, s) => {
      const numeric = s.flags.includes("n");
      const reverse = s.flags.includes("r");
      const compare = (a, b) =>
        (numeric ? leadingNumber(a) - leadingNumber(b) : 0) || byText(a, b);
      return [...lines].sort((a, b) => (reverse ? -compare(a, b) : compare(a, b)));
    },
  },
  uniq: {
    shell: (s) => `uniq${s.count ? " -c" : ""}`,
    run: (lines, s) => {
      const groups = [];
      for (const line of lines) {
        const last = groups.at(-1);
        if (last && last.line === line) last.n += 1;
        else groups.push({ line, n: 1 });
      }
      return groups.map(({ line, n }) => (s.count ? `${String(n).padStart(7)} ${line}` : line));
    },
  },
  head: {
    shell: (s) => `head -${String(s.n).trim()}`,
    run: (lines, s) => lines.slice(0, count(s.n)),
  },
  tail: {
    shell: (s) => `tail -${String(s.n).trim()}`,
    run: (lines, s) => {
      const n = count(s.n);
      return n === 0 ? [] : lines.slice(-n);
    },
  },
  wc: {
    shell: () => "wc -l",
    run: (lines) => [String(lines.length)],
  },
};

// 段ごとの出力。とちゅうで失敗した段は、本物のシェルと同じく、次の段に何も渡さない
export function runPipeline(lines, stages) {
  const results = [];
  let input = lines;
  for (const stage of stages) {
    try {
      input = COMMANDS[stage.cmd].run(input, stage.settings);
      results.push({ lines: input, error: null });
    } catch (error) {
      if (!(error instanceof StageError)) throw error;
      input = [];
      results.push({ lines: input, error: error.message });
    }
  }
  return results;
}

export function commandLine(stages) {
  return ["cat access.log", ...stages.map((s) => COMMANDS[s.cmd].shell(s.settings))].join(" | ");
}

const stage = (cmd, settings = {}) => ({ cmd, settings });

export const PALETTE = [
  { label: "grep", make: () => stage("grep", { pattern: "", invert: false }) },
  { label: "grep -v", make: () => stage("grep", { pattern: "", invert: true }) },
  { label: "cut", make: () => stage("cut", { fields: "1" }) },
  { label: "sort", make: () => stage("sort", { flags: "" }) },
  { label: "sort -rn", make: () => stage("sort", { flags: "-rn" }) },
  { label: "uniq", make: () => stage("uniq", { count: false }) },
  { label: "uniq -c", make: () => stage("uniq", { count: true }) },
  { label: "head", make: () => stage("head", { n: "10" }) },
  { label: "tail", make: () => stage("tail", { n: "10" }) },
  { label: "wc -l", make: () => stage("wc") },
];

const grep = (pattern) => stage("grep", { pattern, invert: false });
const cut = (fields) => stage("cut", { fields });
const sortBy = (flags) => stage("sort", { flags });
const uniq = (counted) => stage("uniq", { count: counted });
const head = (n) => stage("head", { n: String(n) });

// お題。答えは、answer のパイプラインを同じ道具で流して作る。kind で、比べ方を決める
//   count   数を答える。wc -l で数えたか、uniq -c の「数 key」の 1 行なら正解
//   ranking 上から順に比べる。uniq -c の数は、付けても付けなくてもよい
//   set     中身がそろえば、順と重なりは問わない
export const CHALLENGES = [
  {
    kind: "count",
    title: "ログは全部で何行？",
    hint: "行を数えるコマンドは wc -l です。",
    answer: [stage("wc")],
  },
  {
    kind: "count",
    key: "404",
    title: "404（ページが無い）は何回？",
    hint: "grep で 404 の行に絞ってから、wc -l で数えます。大きさの欄にも 404 があるので、前後に空白を付けて「 404 」で探します。",
    answer: [grep(" 404 "), stage("wc")],
  },
  {
    kind: "ranking",
    title: "アクセスが多い IP の上位 3 つは？",
    hint: "cut で 1 番目の欄（IP）を切り出し、sort → uniq -c → sort -rn と並べて、head で 3 行にします。",
    answer: [cut("1"), sortBy(""), uniq(true), sortBy("-rn"), head(3)],
  },
  {
    kind: "ranking",
    title: "404 を多く出した IP の上位 3 つは？",
    hint: "404 の行に絞ってから、IP を数えます。お題 2 と 3 の組み合わせです。",
    answer: [grep(" 404 "), cut("1"), sortBy(""), uniq(true), sortBy("-rn"), head(3)],
  },
  {
    kind: "ranking",
    title: "よく見られたページの上位 3 つは？",
    hint: "ページの道すじは、7 番目の欄です。お題 3 の欄を変えます。",
    answer: [cut("7"), sortBy(""), uniq(true), sortBy("-rn"), head(3)],
  },
  {
    kind: "set",
    title: "500（サーバーの失敗）を受けた IP は？",
    hint: "grep で 500 の行に絞り、1 番目の欄（IP）を切り出します。",
    answer: [grep(" 500 "), cut("1"), sortBy(""), uniq(false)],
  },
];

export function expectedAnswer(challenge) {
  return runPipeline(LOG_LINES, challenge.answer).at(-1).lines;
}

const normalize = (line) => line.trim().replace(/\s+/g, " ");
const withoutCount = (line) => normalize(line).replace(/^\d+ (?=\S)/, "");

export function isSolved(challenge, stages, actual) {
  const expected = expectedAnswer(challenge);
  if (challenge.kind === "count") {
    if (actual.length !== 1) return false;
    const line = normalize(actual[0]);
    if (line === expected[0] && stages.some((s) => s.cmd === "wc")) return true;
    return challenge.key !== undefined && line === `${expected[0]} ${challenge.key}`;
  }
  if (challenge.kind === "set") {
    const values = (lines) => [...new Set(lines.map(withoutCount))].sort().join("\n");
    return actual.length > 0 && values(actual) === values(expected);
  }
  return actual.length === expected.length && actual.every((line, i) => withoutCount(line) === withoutCount(expected[i]));
}

// ---- 画面 ----

const STYLE = `
.lxp { position: relative; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
.lxp p { margin: 0; }
.lxp .lxp-lead { font-weight: 700; }
.lxp .lxp-panel { display: grid; grid-template-columns: minmax(0, 1fr); gap: .6rem; min-width: 0; padding: .7rem; border: 1px solid var(--md-default-fg-color--lightest); border-radius: .6rem; }
.lxp .lxp-label { color: var(--md-default-fg-color--light); font-size: .85em; font-weight: 700; }
.lxp .lxp-row { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem; }
.lxp button, .lxp input, .lxp select { font: inherit; color: var(--md-default-fg-color); background: var(--md-default-bg-color); border: 1px solid var(--md-default-fg-color--lighter); border-radius: .4rem; }
.lxp button { min-height: 2.2em; padding: .2em .7em; cursor: pointer; }
.lxp button:hover { border-color: var(--md-accent-fg-color); }
.lxp button:focus-visible, .lxp input:focus-visible, .lxp select:focus-visible { outline: 2px solid var(--md-accent-fg-color); outline-offset: 2px; }
.lxp .lxp-chip[aria-pressed="true"] { border-color: var(--md-primary-fg-color); box-shadow: inset 0 0 0 1px var(--md-primary-fg-color); font-weight: 700; }
.lxp .lxp-chip.is-solved { background: var(--md-accent-fg-color--transparent); }
.lxp .lxp-question { font-size: 1.1em; font-weight: 700; }
.lxp .lxp-note { padding: .5rem .7rem; border-left: 3px solid var(--md-accent-fg-color); background: var(--md-code-bg-color); }
.lxp code, .lxp .lxp-mono, .lxp input[type="text"], .lxp input[type="number"], .lxp select { font-family: var(--md-code-font-family, monospace); }
.lxp .lxp-stages { display: grid; grid-template-columns: minmax(0, 1fr); gap: .5rem; }
.lxp .lxp-stage { display: grid; grid-template-columns: minmax(0, 1fr); gap: .4rem; min-width: 0; padding: .45rem; border: 1px solid var(--md-default-fg-color--lightest); border-radius: .5rem; }
.lxp .lxp-num { display: inline-grid; place-items: center; min-width: 1.7em; height: 1.7em; border-radius: 1em; background: var(--md-primary-fg-color); color: var(--md-primary-bg-color); font-size: .85em; font-weight: 700; }
.lxp .lxp-cmd { font-weight: 700; }
.lxp input[type="text"] { width: 9em; max-width: 100%; padding: .2em .4em; }
.lxp input[type="number"] { width: 4.5em; padding: .2em .4em; }
.lxp select { padding: .2em .3em; }
.lxp .lxp-tools { display: flex; gap: .25rem; margin-left: auto; }
.lxp .lxp-tools button { min-width: 2.1em; padding: .1em .4em; }
.lxp .lxp-count { color: var(--md-default-fg-color--light); font-size: .85em; }
.lxp .lxp-error { font-weight: 700; }
.lxp .lxp-out { max-width: 100%; margin: 0; padding: .4rem .6rem; overflow-x: auto; border-radius: .3rem; background: var(--md-code-bg-color); color: var(--md-code-fg-color); font-size: .75em; line-height: 1.5; white-space: pre; }
.lxp .lxp-palette button { font-family: var(--md-code-font-family, monospace); }
.lxp .lxp-line { padding: .5rem .7rem; border-radius: .4rem; background: var(--md-code-bg-color); color: var(--md-code-fg-color); font-family: var(--md-code-font-family, monospace); font-size: .8em; white-space: pre-wrap; overflow-wrap: anywhere; }
.lxp .lxp-cheer { padding: .8rem 1rem; border: 2px solid var(--md-accent-fg-color); border-radius: .6rem; background: var(--md-accent-fg-color--transparent); font-weight: 700; animation: lxp-pop .5s ease-out; }
.lxp .lxp-confetti { position: absolute; inset: 0; overflow: hidden; pointer-events: none; }
.lxp .lxp-confetti span { position: absolute; left: 50%; top: 60%; width: .5rem; height: .8rem; border-radius: 2px; animation: lxp-fly 1.4s ease-out forwards; }
@keyframes lxp-pop { from { transform: scale(.9); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes lxp-fly { to { transform: translate(var(--dx), var(--dy)) rotate(var(--rot)); opacity: 0; } }
@media (prefers-reduced-motion: reduce) {
  .lxp .lxp-cheer { animation: none; }
  .lxp .lxp-confetti { display: none; }
}
`;

const PREVIEW = 6;
const CONFETTI_COLORS = ["#2563eb", "#16a34a", "#ea580c", "#7c3aed", "#dc2626", "#0d9488"];

function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key === "class") node.className = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key in node && !key.startsWith("aria") && !key.startsWith("data")) node[key] = value;
    else node.setAttribute(key, value);
  }
  node.append(...children.filter((c) => c !== null && c !== undefined));
  return node;
}

function addStyle() {
  if (document.getElementById("lxp-style")) return;
  document.head.append(el("style", { id: "lxp-style", textContent: STYLE }));
}

function preview(lines) {
  const shown = lines.slice(0, PREVIEW).join("\n");
  const rest = lines.length - PREVIEW;
  return rest > 0 ? `${shown}\n…ほか ${rest} 行` : shown || "（出力なし）";
}

export function mount(element) {
  addStyle();
  const state = { stages: [], current: 0, solved: new Set(), nextKey: 1, open: null };
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const live = el("p", { class: "lxp-sr", "aria-live": "polite", style: "position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);" });
  const chips = el("div", { class: "lxp-row", role: "group", "aria-label": "お題を選ぶ" });
  const question = el("p", { class: "lxp-question", tabindex: "-1" });
  const note = el("p", { class: "lxp-note", hidden: true });
  const hintButton = el("button", { type: "button", "aria-expanded": "false" }, "ヒント");
  const answerButton = el("button", { type: "button", "aria-expanded": "false" }, "答えを見る");
  const stagesList = el("div", { class: "lxp-stages", role: "list", "aria-label": "パイプラインの段" });
  const palette = el("div", { class: "lxp-row lxp-palette", role: "group", "aria-label": "コマンドを足す" });
  const line = el("div", { class: "lxp-line" });
  const broken = el("p", { class: "lxp-count lxp-error", hidden: true }, "⚠ エラーの出ている段を直すと、ターミナルと同じ結果になります。");
  const copyButton = el("button", { type: "button" }, "コピー");
  const resetButton = el("button", { type: "button" }, "はじめから");
  const result = el("p", { class: "lxp-count" });
  const cheer = el("div", { class: "lxp-cheer", hidden: true });
  const confetti = el("div", { class: "lxp-confetti", "aria-hidden": "true" });

  const root = el(
    "div",
    { class: "lxp" },
    el("p", { class: "lxp-lead" }, "下の「＋」ボタンでコマンドをつなぎ、アクセスログからお題の答えを出しましょう。"),
    el("section", { class: "lxp-panel", "aria-label": "お題" }, el("span", { class: "lxp-label" }, "お題"), chips, question, el("div", { class: "lxp-row" }, hintButton, answerButton), note),
    el(
      "section",
      { class: "lxp-panel", "aria-label": "パイプライン" },
      el("span", { class: "lxp-label" }, "パイプライン（上から順に流れる）"),
      stagesList,
      el("span", { class: "lxp-label" }, "コマンドを足す"),
      palette,
    ),
    el(
      "section",
      { class: "lxp-panel", "aria-label": "いまのコマンド" },
      el("span", { class: "lxp-label" }, "いまのコマンド"),
      line,
      el("p", { class: "lxp-count" }, "練習用の Linux で cd /labs/linux/data してから打つと、同じ結果になります。"),
      broken,
      el("div", { class: "lxp-row" }, copyButton, resetButton, result),
    ),
    cheer,
    live,
    confetti,
  );
  element.append(root);

  for (const index of CHALLENGES.keys()) {
    chips.append(
      el("button", { type: "button", class: "lxp-chip", "aria-pressed": "false", onclick: () => choose(index) }, String(index + 1)),
    );
  }
  for (const item of PALETTE) {
    palette.append(el("button", { type: "button", "aria-label": `${item.label} を足す`, onclick: () => add(item.make()) }, `＋ ${item.label}`));
  }

  hintButton.addEventListener("click", () => toggleNote("hint"));
  answerButton.addEventListener("click", () => toggleNote("answer"));
  copyButton.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(commandLine(state.stages));
      announce("コマンドをコピーしました");
    } catch {
      announce("コピーできませんでした。いまのコマンドを選んで写してください");
    }
  });
  resetButton.addEventListener("click", () => {
    state.stages = [];
    renderStages();
    palette.querySelector("button").focus();
  });

  function announce(text) {
    live.textContent = text;
  }

  function toggleNote(kind) {
    state.open = state.open === kind ? null : kind;
    renderChallenge();
  }

  function choose(index) {
    state.current = index;
    state.open = null;
    cheer.hidden = true;
    renderChallenge();
    refresh();
  }

  function add(newStage) {
    state.stages.push({ ...newStage, settings: { ...newStage.settings }, key: state.nextKey++ });
    renderStages();
    const last = stagesList.lastElementChild;
    (last.querySelector("input, select") || last.querySelector("button")).focus();
  }

  function move(key, step) {
    const i = state.stages.findIndex((s) => s.key === key);
    const j = i + step;
    if (j < 0 || j >= state.stages.length) return;
    [state.stages[i], state.stages[j]] = [state.stages[j], state.stages[i]];
    renderStages();
    stagesList.querySelector(`[data-key="${key}"] [data-move="${step}"]`)?.focus();
  }

  function remove(key) {
    const i = state.stages.findIndex((s) => s.key === key);
    state.stages.splice(i, 1);
    renderStages();
    const next = stagesList.children[Math.min(i + 1, stagesList.children.length - 1)];
    (next?.querySelector("button[data-remove]") || palette.querySelector("button")).focus();
  }

  function settingsControls(s) {
    const set = (key, value) => {
      s.settings[key] = value;
      refresh();
    };
    const id = (name) => `lxp-${s.key}-${name}`;
    switch (s.cmd) {
      case "grep":
        return [
          el("label", { for: id("p"), class: "lxp-count" }, "探す文字"),
          el("input", { type: "text", id: id("p"), value: s.settings.pattern, placeholder: "例: 404", spellcheck: false, oninput: (e) => set("pattern", e.target.value) }),
          el("label", { class: "lxp-count" }, el("input", { type: "checkbox", checked: s.settings.invert, onchange: (e) => set("invert", e.target.checked) }), " -v（ふくまない行）"),
        ];
      case "cut":
        return [
          el("label", { for: id("f"), class: "lxp-count" }, "欄（-f）"),
          el("input", { type: "text", id: id("f"), value: s.settings.fields, inputmode: "numeric", spellcheck: false, oninput: (e) => set("fields", e.target.value) }),
        ];
      case "sort": {
        const select = el("select", { id: id("s"), onchange: (e) => set("flags", e.target.value) });
        for (const [value, label] of [["", "そのまま（文字の順）"], ["-n", "-n（数として）"], ["-r", "-r（逆の順）"], ["-rn", "-rn（数の大きい順）"]]) {
          select.append(el("option", { value, selected: value === s.settings.flags }, label));
        }
        return [el("label", { for: id("s"), class: "lxp-count" }, "並べ方"), select];
      }
      case "uniq":
        return [el("label", { class: "lxp-count" }, el("input", { type: "checkbox", checked: s.settings.count, onchange: (e) => set("count", e.target.checked) }), " -c（数を付ける）")];
      case "head":
      case "tail":
        return [
          el("label", { for: id("n"), class: "lxp-count" }, "行の数"),
          el("input", { type: "number", id: id("n"), min: "0", value: s.settings.n, oninput: (e) => set("n", e.target.value) }),
        ];
      default:
        return [];
    }
  }

  function stageCard(s, index) {
    const label = s.cmd === "wc" ? "wc -l" : s.cmd;
    const controls = settingsControls(s);
    return el(
      "div",
      { class: "lxp-stage", role: "listitem", "data-key": String(s.key) },
      el(
        "div",
        { class: "lxp-row" },
        el("span", { class: "lxp-num", "aria-hidden": "true" }, String(index + 2)),
        el("span", { class: "lxp-cmd lxp-mono" }, label),
        el(
          "span",
          { class: "lxp-tools" },
          el("button", { type: "button", "data-move": "-1", "aria-label": `${index + 2} 段目を上へ`, onclick: () => move(s.key, -1) }, "↑"),
          el("button", { type: "button", "data-move": "1", "aria-label": `${index + 2} 段目を下へ`, onclick: () => move(s.key, 1) }, "↓"),
          el("button", { type: "button", "data-remove": "", "aria-label": `${index + 2} 段目を消す`, onclick: () => remove(s.key) }, "✕"),
        ),
      ),
      controls.length ? el("div", { class: "lxp-row" }, ...controls) : null,
      el("p", { class: "lxp-count", "data-count": "" }),
      el("pre", { class: "lxp-out", "data-out": "", tabindex: "0", role: "group", "aria-label": `${index + 2} 段目の出力` }),
    );
  }

  function renderStages() {
    const source = el(
      "div",
      { class: "lxp-stage", role: "listitem" },
      el("div", { class: "lxp-row" }, el("span", { class: "lxp-num", "aria-hidden": "true" }, "1"), el("span", { class: "lxp-cmd lxp-mono" }, "cat access.log")),
      el("p", { class: "lxp-count" }, `→ ${LOG_LINES.length} 行`),
      el("pre", { class: "lxp-out", tabindex: "0", role: "group", "aria-label": "1 段目の出力" }, preview(LOG_LINES)),
    );
    stagesList.replaceChildren(source, ...state.stages.map(stageCard));
    refresh();
  }

  function renderChallenge() {
    const challenge = CHALLENGES[state.current];
    for (const [i, chip] of [...chips.children].entries()) {
      const solved = state.solved.has(i);
      chip.setAttribute("aria-pressed", String(i === state.current));
      chip.classList.toggle("is-solved", solved);
      chip.textContent = solved ? `${i + 1} ✓` : String(i + 1);
      chip.setAttribute("aria-label", `お題 ${i + 1}${solved ? "（解けた）" : ""}`);
    }
    question.textContent = `お題 ${state.current + 1}：${challenge.title}`;
    hintButton.setAttribute("aria-expanded", String(state.open === "hint"));
    answerButton.setAttribute("aria-expanded", String(state.open === "answer"));
    note.hidden = state.open === null;
    if (state.open === "hint") note.textContent = challenge.hint;
    if (state.open === "answer") note.textContent = `答えの例: ${commandLine(challenge.answer)}`;
  }

  function celebrate() {
    const challenge = CHALLENGES[state.current];
    const allSolved = state.solved.size === CHALLENGES.length;
    const next = CHALLENGES.findIndex((_, i) => !state.solved.has(i));
    cheer.replaceChildren(
      el("p", {}, allSolved ? "🏆 すべてのお題を解きました！" : `🎉 正解！ お題 ${state.current + 1} クリア`),
      el("p", { class: "lxp-count" }, allSolved ? "いまのコマンドを、練習用の Linux でも打ってみましょう。" : `「${challenge.title}」の答えが出ました。`),
      next === -1
        ? null
        : el("button", { type: "button", onclick: () => { choose(next); question.focus(); } }, `つぎのお題（${next + 1}）へ`),
    );
    cheer.hidden = false;
    announce(allSolved ? "すべてのお題を解きました" : `正解です。お題 ${state.current + 1} をクリアしました`);
    renderChallenge();
    if (!reduceMotion) burst();
  }

  function burst() {
    const pieces = Array.from({ length: 28 }, (_, i) => {
      const angle = (Math.PI * 2 * i) / 28;
      const distance = 120 + Math.random() * 120;
      const piece = el("span");
      piece.style.background = CONFETTI_COLORS[i % CONFETTI_COLORS.length];
      piece.style.setProperty("--dx", `${Math.cos(angle) * distance}px`);
      piece.style.setProperty("--dy", `${Math.sin(angle) * distance - 80}px`);
      piece.style.setProperty("--rot", `${Math.round(Math.random() * 720 - 360)}deg`);
      return piece;
    });
    confetti.replaceChildren(...pieces);
    setTimeout(() => confetti.replaceChildren(), 1600);
  }

  function refresh() {
    const results = runPipeline(LOG_LINES, state.stages);
    for (const [i, s] of state.stages.entries()) {
      const card = stagesList.querySelector(`[data-key="${s.key}"]`);
      const { lines, error } = results[i];
      card.querySelector("[data-count]").replaceChildren(error ? el("span", { class: "lxp-error" }, `⚠ ${error}`) : `→ ${lines.length} 行`);
      card.querySelector("[data-out]").textContent = preview(lines);
    }
    line.textContent = commandLine(state.stages);
    broken.hidden = !results.some((r) => r.error);
    const final = results.at(-1)?.lines ?? LOG_LINES;
    result.textContent = `結果は ${final.length} 行`;
    const challenge = CHALLENGES[state.current];
    if (!state.solved.has(state.current) && state.stages.length > 0 && isSolved(challenge, state.stages, final)) {
      state.solved.add(state.current);
      celebrate();
    }
  }

  renderChallenge();
  renderStages();
}
