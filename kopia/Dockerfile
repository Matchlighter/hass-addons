ARG BUILD_FROM
FROM ${BUILD_FROM}

# Install bash and jq to process addon options
RUN apk add --no-cache bash jq

COPY run.sh /run.sh
RUN chmod +x /run.sh

ENTRYPOINT ["/run.sh"]
