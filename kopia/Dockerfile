ARG BUILD_FROM
FROM ${BUILD_FROM}

# Install bash, jq, python3 for micro-proxy
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash \
    jq \
    python3 \
    && rm -rf /var/lib/apt/lists/*

COPY auth-proxy.py /auth-proxy.py
COPY run.sh /run.sh
RUN chmod +x /auth-proxy.py /run.sh

ENTRYPOINT ["/run.sh"]
