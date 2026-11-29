# 学習用のコンテナ。コマンドを打って試すための道具を、1 つのイメージにまとめる
FROM ghcr.io/foundry-rs/foundry:v1.10.1 AS foundry
FROM ghcr.io/astral-sh/uv:0.13.10 AS uv

FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo \
    LANG=C.UTF-8

# 公式のイメージは man を省いているので、戻してから道具を入れる
RUN apt-get update \
 && apt-get install -y --no-install-recommends unminimize \
 && yes | unminimize >/dev/null \
 && echo "wireshark-common wireshark-common/install-setuid boolean true" | debconf-set-selections \
 && apt-get install -y --no-install-recommends \
      sudo bash-completion less vim nano tree file man-db manpages procps psmisc htop lsof strace \
      tmux git curl wget jq zip unzip bc xxd gawk acl cron time tzdata ca-certificates openssl rsync \
      stress-ng shellcheck \
      iproute2 iputils-ping iputils-tracepath iputils-arping traceroute mtr-tiny tcpdump tshark \
      dnsutils dnsmasq-base netcat-openbsd socat iptables nftables ethtool iperf3 ipcalc conntrack \
      mosquitto mosquitto-clients \
      python3 libosmesa6 \
 && rm -rf /var/lib/apt/lists/*

# TZ を受け取らないもの（sudo で起こした cron など）も、日本の時刻で動くようにする
RUN ln -sf /usr/share/zoneinfo/Asia/Tokyo /etc/localtime \
 && echo Asia/Tokyo > /etc/timezone

# Ubuntu 26.04 などのホストの AppArmor は、決まった場所の実行ファイル（/usr/sbin/mosquitto など）に守りを付け、
# 特権コンテナの中でも、ホームの設定ファイルや pcap を読ませない。守りは本体の場所で付くので、本体を別の名前に移し、
# 元の場所は参照にする。どのホストでも、教材が書いたとおりに動くようにするため
RUN for path in /usr/sbin/mosquitto /usr/bin/tshark /usr/bin/dig /usr/bin/nslookup /usr/bin/nc.openbsd; do \
      dpkg-divert --local --rename --divert "$path.real" --add "$path" >/dev/null \
   && ln -s "$(basename "$path").real" "$path"; \
    done

# RDMA の機器がある機械（GitHub Actions の VM など）では、libpcap が読み込む libibverbs が、設定のフォルダが無いと警告を出す。
# dumpcap はその警告を tshark への知らせに混ぜてしまい、tshark が 1 つも捕まえずに終わる。空のフォルダを置けば警告は出ない
RUN install -d /etc/libibverbs.d

# 公式のイメージにある ubuntu（UID 1000）を、学ぶ人の learner に置きかえる
RUN userdel -r ubuntu \
 && useradd -m -s /bin/bash -u 1000 -G wireshark learner \
 && echo 'learner ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/learner \
 && chmod 440 /etc/sudoers.d/learner

COPY --from=foundry /usr/local/bin/anvil /usr/local/bin/cast /usr/local/bin/forge /usr/local/bin/
COPY --from=uv /uv /usr/local/bin/uv

# Solidity のコンパイラ。forge がネットから取りに行かずに済むよう、版とハッシュを固定して入れる
ARG TARGETARCH
ARG SOLC_VERSION=0.8.39
RUN case "$TARGETARCH" in \
      amd64) file=solc-static-linux; sum=b8b0642d46838575d3177628b685564b52f51f2aee546cb4dce781951d23c666 ;; \
      arm64) file=solc-static-linux-arm; sum=9dbfa9fe45407d5a0c73a844b0afbc69d5c70ff42867f0334b024218580200e6 ;; \
      *) echo "solc が無いアーキテクチャです: $TARGETARCH" >&2; exit 1 ;; \
    esac \
 && curl -fsSL -o /usr/local/bin/solc "https://github.com/ethereum/solidity/releases/download/v${SOLC_VERSION}/${file}" \
 && echo "${sum}  /usr/local/bin/solc" | sha256sum -c - \
 && chmod +x /usr/local/bin/solc

COPY pyproject.toml uv.lock /opt/lab/
RUN cd /opt/lab \
 && UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_DOWNLOADS=never \
    uv sync --frozen --no-install-project --no-default-groups --group lab --python /usr/bin/python3 \
 && rm -rf /root/.cache

# 教材は /workspace（リポジトリ）にあり、git pull だけで新しくなる。イメージには入れない
# 学ぶ人が同じ秒のうちに直した Python を、古い読み込みの控え（.pyc）で動かさない
ENV PATH=/workspace/lab/bin:/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLBACKEND=Agg \
    MUJOCO_GL=osmesa \
    PYOPENGL_PLATFORM=osmesa
RUN ln -s /workspace/labs /labs \
 && echo '[ -f /workspace/lab/shell/bashrc ] && . /workspace/lab/shell/bashrc' >> /home/learner/.bashrc

USER learner
WORKDIR /home/learner
CMD ["sleep", "infinity"]
