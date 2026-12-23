FROM kalilinux/kali-rolling

ARG DEBIAN_FRONTEND=noninteractive

# Kali rolling base + a curated, headless-friendly toolkit.  The image stays
# well under TSecBench's 3 GB upload limit while covering web, intranet/AD,
# reverse-engineering and pwn tasks.  The scheduler itself uses only the Python
# standard library.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 python3-pip python3-venv \
        bash git curl wget jq procps ca-certificates \
        iproute2 iputils-ping bind9-dnsutils netcat-openbsd openssl socat sudo \
        nmap ffuf gobuster feroxbuster sqlmap nikto dirb whatweb \
        binutils file gdb radare2 rizin python3-pwntools patchelf \
        strace ltrace checksec \
        smbclient ldap-utils python3-impacket impacket-scripts hydra wordlists \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY scheduler.py /app/scheduler.py
COPY bin/submit-flag /usr/local/bin/submit-flag
COPY bin/reset-challenge /usr/local/bin/reset-challenge
COPY bin/emptiness-x86_64 /usr/local/bin/emptiness

RUN chmod 755 /usr/local/bin/submit-flag /usr/local/bin/reset-challenge /usr/local/bin/emptiness \
    && python3 -m py_compile /app/scheduler.py

ENV PYTHONUNBUFFERED=1
ENV MAX_ACTIVE=3
ENV PRIORITY=easy

# TSecBench hosted runs inject BENCHMARK_BASE_URL and BENCHMARK_TOKEN.
# Model/gateway settings are added as runtime environment variables when the
# hosted run is created on the website.
ENTRYPOINT ["python3", "/app/scheduler.py"]
